from pyapi.swxml import ImportFragmentAfter, Print, Parse, HasNode
from publishing_base import *
from uuid import uuid4
from pyapi.mwxml.mwswTradeEventReportingDetails import *
from pyapi.mwxml.mwSCML import *

def getDirectScenariosD2C(scenario, genId, swMTMMessageId):
    accept, clientClearing, SFC = scenario
    otherSFC = not clientClearing

    return getDirectScenario(pd=(accept, False, SFC),
                             otherPd=(False, otherSFC),
                             genId=genId,
                             clientClearing=clientClearing,
                             swMTMMessageId=swMTMMessageId)


class TestPublishingD2C(PublishingBase):

    users = {'sender': 'onbhsub_d2cuser1',
             'receiver': 'onbeuh_user1', # this eu has Publish permission
             'receiverNoPub': 'onbeuh_user2', # this eu does not have Publish permission
             'subscriber': 'swapsub_user3',
             'clearer': 'd2c_clearer1'}

    paths = make_test_cases(
        fields=['path', 'canBeClientCleared'],
        cases=[('{{sample_trades/valid/swdml/4.9/CDS_Index/CDSIndexTranche_iTraxx_Asia_ex-Japan_Series_Number_2_Version_1.xml.swdml.xml}}', True),
               ('{{sample_trades/valid/swdml/4.9/CDS_Master/CDSMaster_StandardCreditEuropean_WithoutAddTerm.xml.swdml.xml}}', False),
               ('{{sample_trades/valid/swdml/4.9/CDS_Matrix/CDSMatrix_StandardJapanCorporate_5Y_WithCalcAgentCenter.xml.swdml.xml}}', True)])

    scenarios = make_test_cases(
        fields=['accept', 'clientClearing', 'swSendForConfirmation'],
        cases=[(True, True, None),
               (True, False, True),
               (False, False, True),])

    @gen_curried_tests(path=paths, scenario=scenarios, genId=[True, False])
    def testDirectDealScenarios(self, path, scenario, genId):
        path, canBeClientCleared = path
        self.swMTMMessageId = 'abc123'
        scenario = getDirectScenariosD2C(scenario, genId, swMTMMessageId=self.swMTMMessageId)
        if scenario['clientClearing'] and not canBeClientCleared:
            return

        self.sender.pd = mkpd(self.sender, scenario['pd'])
        o_pId = None
        if scenario['genId']:
            o_pId = self.sender.pd.swPrivateTradeId = str(uuid.uuid4())

        self.swClearingHouse = swClearingHouse('ONBCHLEC1', 'ONBchlegalentityC1')

        kwargs = {}
        if canBeClientCleared:
            xpath = '//swml:swReferenceInformationSource|//swml:swStandardSettlementInstructions'
            def override(swdml):
                swdml = ImportFragmentAfter(swdml, xpath, self.swClearingHouse, namespace='swml')
                swdml = ImportFragmentAfter(swdml, xpath, '<swClientClearing>true</swClientClearing>', namespace='swml')
                swdml = ImportFragmentAfter(swdml, xpath, '<swAutoSendForClearing>true</swAutoSendForClearing>', namespace='swml')
                return swdml
            kwargs['swdmlVersion'] = swig_pyapi.SWDML_4_9
            kwargs['override'] = override

        deal = CompleteDirectDeal(self.sender, self.receiver, path, submitOnly=True, **kwargs)
        del self.sender.pd
        r_pId = self.takeToClearingOrPublishingPending(deal, scenario, o_pId)
        if not scenario['clientClearing']:
            self.takeToPMLUpdated(deal['dealId'], scenario, o_pId, r_pId, path)

    @gen_curried_tests(euHasPublish=[True, False])
    def testCcdDoesntPublish(self, euHasPublish):
        """ make sure that client clearing deals can be resent to clearing after clearing reject """
        path = self.paths[0][0]
        if euHasPublish:
            rec = self.receiver
        else:
            rec = self.receiverNoPub
        rec.pd = PrivateData(swClearingBrokerId = 'ONBBKLEA1', swPrivateFundId = 'ONBEUHF1')
        self.swClearingHouse = swClearingHouse('ONBCHLEC1', 'ONBchlegalentityC1')

        kwargs = {}
        def override(swdml):
            xpath = '//swml:swReferenceInformationSource|//swml:swStandardSettlementInstructions'
            swdml = ImportFragmentAfter(swdml, xpath, self.swClearingHouse, namespace='swml')
            swdml = ImportFragmentAfter(swdml, xpath, '<swClientClearing>true</swClientClearing>', namespace='swml')
            swdml = ImportFragmentAfter(swdml, xpath, '<swAutoSendForClearing>true</swAutoSendForClearing>', namespace='swml')
            return swdml
        kwargs['override'] = override

        # complete the client clearing deal
        deal = CompleteDirectDeal(self.sender, rec, path, **kwargs)
        dealId = deal['dealId']

        # strange form of waitFor
        o_dvh, r_dvh, c_dvh_1, c_dvh_2 = self.waitFor(dealId, swig_pyapi.SWS_NEWSTATE_SENTFORCLEARING, self.clearer)
        clearing_xml = SCML(Reject(RejectReason(ReasonText='Test reject')), MatchingServiceTradeReference='{}'.format(dealId))
        # reject the clearing
        dvh = self.clearer.DealUpdate(c_dvh_1, clearing_xml)

        # check we can resend to clearing
        dvh = self.sender.waitFor({'dealId': dealId, 'newStateStr': 'RejectedForClearing'})['dvh']
        dvh = self.sender.DealGetVersionHandle(dealId, 1, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
        # in the old broken code there will be another minor in the way so this will give SWERR_HandleNotLatest
        dvh = self.sender.DealUpdate(dvh, SinkUpdate(swPrivateData(swPrivateTradeId=dealId))) # should be fixed by MWDEV-36857
        canClear = Parse(self.sender.DealCheckEligibility(dvh, swig_pyapi.SWE_Clearing))
        self.assertFalse(HasNode(canClear, "ErrorText"))

    def testMcDoesntPublish(self):
        """ make sure that client clearing deals can be resent to clearing after clearing reject """
        path = self.paths[0][0]
        rec = self.receiver
        rec.pd = PrivateData(swClearingBrokerId = 'ONBBKLEA1', swPrivateFundId = 'ONBEUHF1')
        self.swClearingHouse = swClearingHouse('ONBCHLEC1', 'ONBchlegalentityC1')

        kwargs = {}
        def override(swdml):
            xpath = '//swml:swReferenceInformationSource|//swml:swStandardSettlementInstructions'
            swdml = ImportFragmentAfter(swdml, xpath, self.swClearingHouse, namespace='swml')
            swdml = ImportFragmentAfter(swdml, xpath, '<swClientClearing>true</swClientClearing>', namespace='swml')
            swdml = ImportFragmentAfter(swdml, xpath, '<swAutoSendForClearing>true</swAutoSendForClearing>', namespace='swml')
            usi = uuid4().hex.upper()
            rep = swTradeEventReportingDetails(swReportingRegimeInformation(
                    swUniqueTransactionId('101ABCDEFG', usi),
                    swJurisdiction='DoddFrank',
                    swObligatoryReporting=True,
                    swReportingCounterpartyReference = {'href':'partyA'},
                    swMandatoryClearingIndicator=True))
            swdml = ImportFragmentAfter(swdml, '//swml:swLongFormTrade', rep, namespace='swml')
            return swdml
        kwargs['override'] = override

        # complete the client clearing deal
        deal = CompleteDirectDeal(self.sender, rec, path, **kwargs)
        dealId = deal['dealId']

        # reject from clearing
        o_dvh, r_dvh, c_dvh_1, c_dvh_2 = self.waitFor(dealId, swig_pyapi.SWS_NEWSTATE_SENTFORCLEARING, self.clearer)
        clearing_xml = SCML(Reject(RejectReason(ReasonText='Test reject')), MatchingServiceTradeReference='{}'.format(dealId))
        dvh = self.clearer.DealUpdate(c_dvh_1, clearing_xml)

        # resend for clearing
        dvh = self.sender.waitFor({'dealId': dealId, 'newStateStr': 'RejectedForClearing'})['dvh']
        dvh = self.sender.DealGetVersionHandle(dealId, 1, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
        dvh = self.sender.DealUpdate(dvh, SinkUpdate(swPrivateData(swPrivateTradeId=dealId)))

        # accept clearing
        o_dvh, r_dvh, c_dvh_1, c_dvh_2 = self.waitFor(dealId, swig_pyapi.SWS_NEWSTATE_SENTFORCLEARING, self.clearer)
        clearing_xml = SCML(Accept(LchMatchedTradeReference=dealId, AcceptText="AcceptText"), MatchingServiceTradeReference='{}'.format(dealId))
        dvh = self.clearer.DealUpdate(c_dvh_1, clearing_xml)
        dvh = self.sender.waitFor({'dealId': dealId, 'newStateStr': 'RegisteredForClearing'})['dvh']

if __name__ == "__main__":
    PyAPITestProgram()

