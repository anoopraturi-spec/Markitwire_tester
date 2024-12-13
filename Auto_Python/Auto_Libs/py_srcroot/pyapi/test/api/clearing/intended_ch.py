"""Intended Clearing House.

Very annoying to be encoding so much novation notification behaviour in here...
"""

from pyapi.util import PyAPITestCase, PyAPITestProgram
from pyapi.swxml import ReaddressDirectDeal, ReaddressNovationDeal, PrivateData, GetValue, SetValue, HasNode, ImportFragmentUnder, Parse, GetNovationRecipientsXml
from pyapi.deal import CompleteDirectDeal, CompleteNovationDeal
from pyapi.mwxml.mwSinkQuery import *
from test_common import gen_curried_tests
import swig_pyapi

deals = [
    '{{sample_trades/valid/swdml/4.2/SingleCurrencyInterestRateSwap/o_IRS_EUR_2000_ISDA.xml.swdml.xml}}',
    '{{sample_trades/valid/swdml/4.2/OIS/o_OIS_CAD_VANILLA_PAY.xml.swdml.xml}}',
    '{{sample_trades/valid/swdml/4.2/FRA/o_FRA_USD_VANILLA_PAY.xml.swdml.xml}}',
    # '{{sample_trades/valid/swdml/4.2/Single_Currency_Basis_Swap/o_BASIS_GBP_VANILLA_REC.xml.swdml.xml}}',
    # '{{sample_trades/valid/swdml/4.2/Cross_Currency_Basis_Swap/o_XCCY_BASIS_DKK_VS_IDR_NONMTM_SWDML.xml.swdml.xml}}',
    # '{{sample_trades/valid/swdml/4.2/Cross_Currency_IRS/XCCYIRS_Non_MTM_HKD_JPY_vanilla.xml.swdml.xml}}',
    ]



# states
PHASE1 = 1
PHASE2 = 2


class TestICH(PyAPITestCase):

    community_id = 97
    users = { 'outgoing':  'bankAdapi1',
              'remaining': 'bankBdapi1',
              'incoming' : 'bankCdapi1',
              'cha': 'clearinghouseAch1',
              'chb': 'clearinghouseBch1'}

    def _getIch(self, swml):
        return GetValue(swml, '//swml:swBilateralClearingHouse/swml:partyId', default=None)

    def _getPch(self, swml):
        return GetValue(swml, '//swml:swPrivateData/swml:swClearingHouse/swml:partyId', default=None)

    def _getQueryIch(self, query_xml_out):
        return GetValue(query_xml_out, '//swTemplatedField[@id="Intended Clearing House BIC"]', default=None)

    def _addIchToSwdml(self, swdml, ich):
        swdml = Parse(swdml)
        if HasNode(swdml, 'swBilateralClearingHouse'):
            swdml = SetValue(swdml, '//swml:novation/swml:swBilateralClearingHouse/swml:partyId', ich)
        else:
            swdml = ImportFragmentUnder(swdml, 'novation',
                    '''<swBilateralClearingHouse>
                         <partyId>%s</partyId>
                         <partyName>DONOTCARE</partyName>
                       </swBilateralClearingHouse>''' % ich, namespace='swml')
        return swdml

    def initialise(self):
        self.pickedUp = { self.outgoing : True, self.incoming : False, self.remaining : False }
        self.state = PHASE1

        self.dvhs = {
            'old' : { self.outgoing : None, self.remaining : None },
            'confirm' : { self.outgoing : None, self.remaining : None, self.incoming : None },
            'new' : { self.incoming : None, self.remaining : None } }

    def waitFor(self, session, newState):

        self.dvhs['confirm'][session] = session.waitFor({
                'dealId': self.confId,
                'contractState' : 'New',
                'newState' : newState})['dvh']

    def doDirect(self, path):
        deal = CompleteDirectDeal(self.outgoing, self.remaining, path)
        self.dvhs['old'][self.outgoing] = deal['sender']
        self.dvhs['old'][self.remaining] = deal['receiver']
        return self.outgoing.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])


    def check_with_query(self, session, dealId = None, ich = None):

        dealId = dealId or self.confId

        result = session.QueryDeals(SinkQuery(tradeId=dealId, EndTradeId=dealId, AllVersions=1, ExtendedInfo=1))

        found_ich = self._getQueryIch(result)

    def check(self, roles = ['incoming', 'outgoing', 'remaining'], ich = None, pch = None, ch = None):

        if ch:
            ich = pch = ch

        if not isinstance(roles, list):
            roles = [ roles ]

        for role in roles:

            session = self.users[role]
            dvh = self.dvhs['confirm'][session]

            if role != 'outgoing':
                self.check_with_query(session, ich = ich)

            swml = session.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, dvh)

            self.assertEqual(ich, self._getIch(swml))

            if role != 'outgoing' and pch:
                swml_pch = self._getPch(swml)
                self.assertEqual(
                    pch,
                    swml_pch,
                    'for role = %s, expected pch = %s, actual = %s' % (role, pch, swml_pch))

    def others(self, session):

        return [ s for s in (self.outgoing, self.incoming, self.remaining) if s != session ]

    def submit(self, swdml, ich = None):

        args = {}
        if ich:
            args['bilateral_clearing_house'] = ich
        swdml = ReaddressNovationDeal(swdml, self.outgoing, self.incoming, self.remaining, **args)
        recXml = GetNovationRecipientsXml(swdml, self.outgoing, self.incoming, self.remaining, **args)

        self.oldId = self.outgoing.DealGetIDVersionsAndSide(self.dvhs['old'][self.outgoing])[0]


        self.dvhs['confirm'][self.outgoing] = self.outgoing.SubmitNovation(
            self.dvhs['old'][self.outgoing],
            swdml,
            PrivateData(),
            recXml,
            "by mwdev27777 test")

        self.confId = self.outgoing.DealGetIDVersionsAndSide(self.dvhs['confirm'][self.outgoing])[0]

        # notifications

        # notification for the old trade to outgoing
        self.dvhs['old'][self.outgoing] = self.outgoing.waitFor({
                'dealId': self.oldId,
                'contractState': 'Novated',
                'newState': swig_pyapi.SWDS_DealUpdated,
                'newStateStr': 'Sent'})['dvh']

        # notifications for the other sides
        for session in self.remaining, self.incoming:
            self.dvhs['confirm'][session] = session.waitFor({
                    'dealId': self.confId,
                    'contractState': 'New',
                    'newState': swig_pyapi.SWDS_PendingDirectDealWithMe})['dvh']

    def pickup(self, session):

        # pickup with confirm dvh
        self.dvhs['confirm'][session] = session.DealPickup(
            self.dvhs['confirm'][session],
            PrivateData())

        self.pickedUp[session] = True

        if self.state == PHASE1:

            for session in self.others(session):

                if self.pickedUp[session]:
                    self.waitFor(session, swig_pyapi.SWDS_AwaitingCptyAction)
                else:
                    self.waitFor(session, swig_pyapi.SWDS_PendingDirectDealWithMe)
        else:
            # only remaining could be picking up in phase 2
            # in that case incoming and outgoing will be in their fee agreed states
            self.waitFor(self.incoming, swig_pyapi.SWDS_NovationFeeAgreedWithCounterparty)
            self.waitFor(self.outgoing, swig_pyapi.SWDS_IncomingRemainingAgreementPending)

    def affirm(self, session, ich = None):

        swml = session.DealGetSWML(
            swig_pyapi.SWML_RECOMMENDED,
            self.dvhs['confirm'][session])

        swdml = session.DealGetSWDML(
            swig_pyapi.SWML_RECOMMENDED,
            self.dvhs['confirm'][session])

        ich_old = self._getIch(swdml)

        if ich != None and ich_old != ich:
            swdml = self._addIchToSwdml(swdml, ich)

        self.dvhs['confirm'][session] = session.DealAffirm(
            self.dvhs['confirm'][session],
            swdml,
            PrivateData(),
            'Affirmed trade')

        if self.state == PHASE1:

            # incoming gets an end of phase1 notification on the confirm
            self.waitFor(self.incoming, swig_pyapi.SWDS_NovationFeeAgreedWithCounterparty)

            # outgoing gets an end of phase1 notification on the confirm
            # cannot see the new trade so no need for deal update there
            self.waitFor(self.outgoing, swig_pyapi.SWDS_IncomingRemainingAgreementPending)

            # remaining now gets awaiting my action or pending depending on whether has
            # picked up
            self.waitFor(self.remaining, self.pickedUp[self.remaining] and swig_pyapi.SWDS_AwaitingMyAction or swig_pyapi.SWDS_PendingDirectDealWithMe)

            self.state = PHASE2

        else:

            # phase 2
            unchanged = ich == None or ich == ich_old

            if unchanged:
                # outgoing
                self.waitFor(self.outgoing, swig_pyapi.SWDS_AffirmedDeal)

                # incoming
                if session != self.incoming:
                    self.waitFor(self.incoming, swig_pyapi.SWDS_AffirmedDeal)

                if session != self.remaining:
                    self.waitFor(self.remaining, swig_pyapi.SWDS_AffirmedDeal)

            else:

                # bilateral data changed on phase 2

                # outgoing gets told phase 2 still in progress
                self.waitFor(self.outgoing, swig_pyapi.SWDS_IncomingRemainingAgreementPending)

                if session != self.incoming:
                    self.waitFor(self.incoming, swig_pyapi.SWDS_AwaitingMyAction)

                if session != self.remaining:
                    self.waitFor(self.remaining, swig_pyapi.SWDS_AwaitingMyAction)

    def release(self, session = None):

        sessions = session and [ session ] or [ self.incoming, self.remaining, self.outgoing ]
        for session in sessions:
            self.dvhs['confirm'][session] = session.DealRelease(self.dvhs['confirm'][session], PrivateData())

    @gen_curried_tests(path=deals, ich=['cha', 'chb', None])
    def testHappyPathWithMyActions(self, path, ich):
        ich = getattr(self, ich).getALegalEntity() if ich else None

        self.initialise()
        swdml = self.doDirect(path)

        self.submit(swdml, ich)

        self.check(ich = ich)

        self.pickup(self.incoming)
        self.affirm(self.incoming)

        self.check(ich = ich)

        self.pickup(self.remaining)
        self.affirm(self.remaining)

        self.release()

        self.check(ch = ich)


    @gen_curried_tests(path=deals)
    def testRemainingCanSetDuringPhase2(self, path):

        self.initialise()
        swdml = self.doDirect(path)

        self.submit(swdml, ich = self.cha.getALegalEntity())

        self.pickup(self.incoming)
        self.affirm(self.incoming)

        # entering phase 2

        self.pickup(self.remaining)
        self.affirm(self.remaining, ich = self.chb.getALegalEntity())

        self.affirm(self.incoming)

        self.release()

        self.check(ch = self.chb.getALegalEntity())

    @gen_curried_tests(path=deals)
    def testIncomingCanSetDuringPhase2(self, path):

        self.initialise()
        swdml = self.doDirect(path)

        self.submit(swdml)

        self.pickup(self.incoming)
        self.affirm(self.incoming)

        self.pickup(self.remaining)
        self.affirm(self.remaining, ich = self.cha.getALegalEntity())

        self.affirm(self.incoming, ich = self.chb.getALegalEntity())

        self.affirm(self.remaining)

        self.release()

        self.check(ch = self.chb.getALegalEntity())

    @gen_curried_tests(path=deals)
    def testIncomingCanUnsetDuringPhase2(self, path):

        self.initialise()
        swdml = self.doDirect(path)

        self.submit(swdml, ich = self.cha.getALegalEntity())

        self.pickup(self.incoming)
        self.affirm(self.incoming)

        self.pickup(self.remaining)
        self.affirm(self.remaining, ich = "")

        self.affirm(self.incoming)

        self.release()

        self.check(ch = "")

if __name__ == "__main__":
    PyAPITestProgram()
