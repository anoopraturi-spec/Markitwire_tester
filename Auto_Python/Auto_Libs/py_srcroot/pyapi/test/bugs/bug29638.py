"""API test script for Bug 29638"""

from pyapi.util import *
from pyapi.swxml import ReaddressNovationDeal, Parse, PrivateData, GetValue, HasNode, GetNovationRecipientsXml
from pyapi.deal import CompleteDirectDeal


xpath_oldTradeId = '//oldTransactionReference/partyTradeIdentifier[1]/tradeId'
xpath_newTradeId = '//newTransactionReference/partyTradeIdentifier[1]/tradeId'

# MWDEV-18329 - Incoming SWML has <oldTransactionReference> prior to pickup
class TestBug29638(PyAPITestCase):

    community_id = 37
    users = {'outgoing': 'bankAdapi1',
             'remaining': 'bankBdapi1',
             'incoming': 'bankCdapi1'}


    def _getNewTradeId(self, dvh):
        """Called once only to retrieve the new trade id from SWML
        before incoming picks up."""
        swml = self.incoming.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, dvh)
        newTradeId = int(GetValue(swml, xpath_newTradeId))
        self.assertGreater(newTradeId, self.oldTradeId)
        return newTradeId

    def _checkTransactionReferences(self, dvh, session):
        swml = session.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, dvh)
        swml = Parse(swml)
        # check the novation id
        self.assertEqual(self.novId, int(GetValue(swml, 'eventId')))
        # outgoing and remaining can see the old trade details
        if session in [self.outgoing, self.remaining]:
            self.assertEqual(self.oldTradeId, int(GetValue(swml, xpath_oldTradeId)))
        else:
            self.assertFalse(HasNode(swml, xpath_oldTradeId))
        # remaining and incoming can see the new trade details
        if session in [self.remaining, self.incoming]:
            self.assertEqual(self.newTradeId, int(GetValue(swml, xpath_newTradeId)))
        else:
            # outgoing can't see the new trade details
            self.assertFalse(HasNode(swml, xpath_newTradeId))


    # simplified version of CompleteNovationDeal from deal.py for one deal, with additional checks on SWML
    def CompleteNovationDealWithChecks(self, outgoing, incoming, remaining, dvh, dealId, path):

        outgoing.pd  = PrivateData(outgoing)
        incoming.pd  = PrivateData(incoming)
        remaining.pd = PrivateData(remaining)
        dvhs = []
        released = {}
        released['confirmation'] = {}
        released['olddeal'] = {}
        released['newdeal'] = {}
        # store it as a string for SWML checks
        self.oldTradeId = dealId

        swdml = self.parseSampleTrade(path)
        # Address first and then outgoing submits all novation
        swdml = ReaddressNovationDeal(swdml, outgoing, incoming, remaining)
        recXml = GetNovationRecipientsXml(swdml, outgoing, incoming, remaining)

        dvh = outgoing.SubmitNovation(dvh, swdml, outgoing.pd, recXml, "By pyapi")
        # get the novation confirmation id that will be the reference for tests
        novId = outgoing.DealGetIDVersionsAndSide(dvh)[0]
        assert novId != None
        # store it as a string for SWML checks
        self.novId = novId
        # check SWML
        self._checkTransactionReferences(dvh, outgoing)

        remaining.toRelease = {} # remaining uses a dict to count notifications
        remaining.toRelease = 0

        # Incoming picks up and affirms the novation
        dvh = incoming.waitFor({'newState':swig_pyapi.SWDS_PendingDirectDealWithMe,'dealId':novId})['dvh']
        # get from SWML the new trade id that will be the reference for tests
        self.newTradeId = self._getNewTradeId(dvh)
        # Check SWML before pick up
        self._checkTransactionReferences(dvh, incoming)
        # Pick up and SWML check
        dvh = incoming.DealPickup(dvh, incoming.pd)
        self._checkTransactionReferences(dvh, incoming)
        # Affirm and SWML check
        dvh = incoming.DealAffirm(dvh, '', incoming.pd, 'By pyapi')
        self._checkTransactionReferences(dvh, incoming)

        # Remaining picks up, affirms and releases the novation (note that it needs 3 notifications)
        isReleased = {}
        isReleased['olddeal'] = {}
        isReleased['newdeal'] = {}
        oldTradeId = None
        newTradeId = None
        cont = True
        while cont:
            for n in remaining.popNotifications(1000, 100):
                dvh = n['dvh']
                id = n['dealId']
                if n['newState'] == swig_pyapi.SWDS_PendingDirectDealWithMe and id == novId:
                    remaining.toRelease = remaining.toRelease + 1
                    # Check SWML on each notification (before pick up)
                    self._checkTransactionReferences(dvh, remaining)
                    if remaining.toRelease == 3:
                        # Pick up and check SWML
                        dvh = remaining.DealPickup(dvh, remaining.pd)
                        self._checkTransactionReferences(dvh, remaining)
                        # Remaining has access to both old trade and new trade details
                        # parse SWML to get the old trade id and new trade id
                        swml = Parse(remaining.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, dvh))
                        oldTradeId = int(GetValue(swml, xpath_oldTradeId))
                        newTradeId = int(GetValue(swml, xpath_newTradeId))
                        # Affirm and check SWML
                        dvh = remaining.DealAffirm(dvh, '', remaining.pd, 'By pyapi')
                        self._checkTransactionReferences(dvh, remaining)
                        # Release the deal and check SWML
                        dvh = remaining.DealRelease(dvh, remaining.pd)
                        self._checkTransactionReferences(dvh, remaining)
                elif n['contractState'] == 'New-Novated' and n['newStateStr'] == 'Released' and id == newTradeId:
                    self._checkTransactionReferences(dvh, remaining)
                    # we're done if the old trade side was released
                    if 'remaining' in isReleased['olddeal']:
                        cont = False
                        break
                    isReleased['newdeal']['remaining'] = True
                elif n['contractState'] == 'Novated' and n['newStateStr'] == 'Released' and id == oldTradeId:
                    self._checkTransactionReferences(dvh, remaining)
                    # we're done if the new trade side was released
                    if 'remaining' in isReleased['newdeal']:
                        cont = False
                        break
                    isReleased['olddeal']['remaining'] = True

        # outgoing and incoming release all nov confirmations
        for session in [outgoing, incoming]:
            cont = True
            while cont:
                for n in session.popNotifications(1000, 100):
                    dvh = n['dvh']
                    id = n['dealId']
                    if n['contractState'] == 'New' and n['newState'] == swig_pyapi.SWDS_AffirmedDeal\
                            and n['newStateStr'] == 'Done' and id == novId:
                        # Check SWML before release
                        self._checkTransactionReferences(dvh, session)
                        # Release and check SWML
                        dvh = session.DealRelease(dvh, session.pd)
                        self._checkTransactionReferences(dvh, session)
                    elif n['contractState'] == 'New-Novated' and n['newStateStr'] == 'Released' and id == newTradeId:
                        # incoming released, we're done with this deal
                        self._checkTransactionReferences(dvh, session)
                        cont = False
                        break
                    elif n['contractState'] == 'Novated' and n['newStateStr'] == 'Released' and id == oldTradeId:
                        # outgoing released, we're done with this deal
                        self._checkTransactionReferences(dvh, session)
                        cont = False
                        break

    def testBug29638(self):
        """Check that the SWML retrieved for notifications involved in a novation
           contains the right transaction references in SWML. That is, tt checks
           presence and contents of <oldTransactionReference> and <newTransactionReference>
           blocks depending on whether the user is incoming, remaining or outgoing.
           In particular, the details before and after pick up should be consistent (bug 29638)"""
        path = '{{sample_trades/valid/swdml/4.2/SingleCurrencyInterestRateSwap/o_IRS_EUR_2000_ISDA.xml.swdml.xml}}'
        # first submit trade and take it to Released
        deal = CompleteDirectDeal(self.outgoing, self.remaining, path)
        # then novate the trade and perform checks on SWML output within the <novation> block
        self.CompleteNovationDealWithChecks(self.outgoing, self.incoming, self.remaining, deal['sender'], deal['dealId'], path)


if __name__ == "__main__":
    PyAPITestProgram()
