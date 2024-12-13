"""API test script for CME clearing"""

from pyapi.util import *
from pyapi.swxml import ReaddressDirectDeal, PrivateData, Parse, EvalXPath, GetValue, RemoveNode, MakeAllocationTradeXml, Print, ImportFragmentUnder
from pyapi.deal import CompleteDirectDeal, CompleteBilateralClearingDeal
from pyapi.mwxml.mwSCML import *
from pyapi.mwxml.mwSinkUpdate import *
from pyapi.mwxml.mwswTradeHeader import swClearingHouse
from test_common import *
from util import QueryDealIdsByBookingState
from lxml import objectify

class TestCMEClearing(PyAPITestCase):

    users = {'sender':   'ONBbankAdapi10',
             'receiver': 'ONBenduserAeut10',
             'clearer':  'ONBclearinghouseCch1'}

    clearingbroker = 'ONBBKLEB1'
    privatefund = 'ONBEULEA2'
    sinkupdate = SinkUpdate(swPrivateData(swPrivateTradeId='retry'))

    path = '{{sample_trades/valid/swdml/4.6/CDS_Index/CDSIndex_Clearing_CDX_NA_IG_HVOL_12_7Y_STS.xml.swdml.xml}}'

    def _releaseCMEDeal(self, pd=None):
        self.receiver.pd = pd if pd is not None else PrivateData(swClearingBrokerId=self.clearingbroker,
                                                                 swPrivateFundId=self.privatefund)
        deal = CompleteDirectDeal(self.sender, self.receiver, self.path, override=self._CH_override)
        del self.receiver.pd
        deal['sender_maj1'], deal['receiver_maj1'] = (deal['sender'], deal['receiver'])
        deal = CompleteBilateralClearingDeal(self.sender, self.receiver, self.clearer, deal, ['',''], '', isAutoClear=True)
        self._verifyClearingXml(deal['clearer'], deal['dealId'])
        return deal

    def _verifyClearingXml(self, dvh, dealId):
        clearingXML = objectify.fromstring(self.clearer.DealGetXML(dvh, swig_pyapi.FpML_4_2, swig_pyapi.SWX_Clearing))
        self.assertEqual(dealId, clearingXML.swTradeId)
        self.assertEqual('Clearing', clearingXML.swContractState)
        self.assertEqual('Clear', clearingXML.swClearingAction)
        self.assertEqual(self.clearingbroker, clearingXML.swClient.swClearingBrokerId)
        parties = [p.partyId for p in clearingXML['{http://www.fpml.org/2005/FpML-4-2}FpML'].party]
        self.assertIn(self.privatefund, parties)
        self.assertEqual(self.privatefund, clearingXML.swClient.partyId)

    def _CH_override(self, swdml):
        return ImportFragmentUnder(swdml, "swTradeHeader", swClearingHouse('ONBCHLEC1'), 'swml')

    def assertClearingStatus(self, deal, scml, newStateStr, statuses):
        scml.MatchingServiceTradeReference = deal['dealId']
        CompleteBilateralClearingDeal(self.sender, self.receiver, self.clearer, deal, ['', ''], scml)
        for who, msg in zip(('sender', 'receiver'), statuses):
            swml = Parse(self.users[who].DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal[who]))
            self.assertEqual(long(GetValue(swml, 'swClearingTradeId')), deal['dealId'])
            self.assertEqual(msg, GetValue(swml, 'swClearingStatus'))

    def assertBICVisibile(self, who, dvh, bic, shouldBeFound):
        swml = who.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, dvh)
        found = bic in EvalXPath(swml, '//fpml:party//fpml:partyId/text()')
        self.assertEqual(shouldBeFound, found)

    def testClearerQueryAndUpdate(self):
        deal = self._releaseCMEDeal()
        # Deal should be present in CH's 'Not Picked Up' and traders 'Clearing/Pending' queries
        self.assertIn(deal['dealId'], QueryDealIdsByBookingState(self.clearer, swig_pyapi.SWS_XMLTAG_BKSTATE_NOTPICKEDUP))
        for session in (self.sender, self.receiver):
            self.assertIn(deal['dealId'], QueryDealIdsByBookingState(session, swig_pyapi.SWS_XMLTAG_BKSTATE_PENDING))

        # CH accepts the deal for clearing, traders get accept mesasges
        CH_MSG = "Clearing Request Accepted"
        scml = SCML(Accept(LchMatchedTradeReference=deal['dealId'], AcceptText=CH_MSG))
        self.assertClearingStatus(deal, scml, 'RegisteredForClearing', (CH_MSG, CH_MSG))
        # The deal should be gone from the CH 'Not Picked Up' query
        self.assertNotIn(deal['dealId'], QueryDealIdsByBookingState(self.clearer, swig_pyapi.SWS_XMLTAG_BKSTATE_NOTPICKEDUP))

    def _clearerStatusUpdateImpl(self, fundLEAsPartyB):
        deal = self._releaseCMEDeal()
        dealId = deal['dealId']

        # 1) Submit a status update to everyone, every one gets notified
        CH_MSG = "Clearing status: updated."
        scml = SCML(StatusUpdate(ClearingServiceTradeReference=dealId, ClearingServiceStatusUpdate=CH_MSG))
        self.assertClearingStatus(deal, scml, 'UpdatedForClearing', (CH_MSG, CH_MSG))

        # Deal should be in everyone's 'Pending' query
        for session in (self.sender, self.receiver, self.clearer):
            self.assertTrue(dealId in QueryDealIdsByBookingState(session, swig_pyapi.SWS_XMLTAG_BKSTATE_PENDING))

        # Submit a status update per party/BIC
        for le1, le2 in [(None, None),                                                        # 2) Per party
                         ('ONBBKLEA1', self.privatefund if fundLEAsPartyB else 'ONBEULEA1')]: # 3) Per BIC
            MSG_A = "%s status." % (le1 or "Party A")
            MSG_B = "%s status." % (le2 or "Party B")
            scml = SCML(StatusUpdate(ClearingServicePartyAStatusUpdate=MSG_A, ClearingServicePartyBStatusUpdate=MSG_B))
            if le1 and le2:
                scml.StatusUpdate = StatusUpdate(ClearingServiceLEStatusUpdate(LegalEntityID=le1, StatusMessage=MSG_A),
                                                 ClearingServiceLEStatusUpdate(LegalEntityID=le2, StatusMessage=MSG_B))
            scml.StatusUpdate.ClearingServiceTradeReference = dealId
            self.assertClearingStatus(deal, scml, 'UpdatedForClearing', (MSG_A, MSG_B))

        # CH rejects. Reject message appears in clearing status as concat(code, msg)
        CH_MSG = "Status Update: rejected."
        scml = SCML(Reject(RejectReason(ReasonCode=13, ReasonText=CH_MSG)))
        self.assertClearingStatus(deal, scml, 'RejectedForClearing', ("13: " + CH_MSG,)*2)

        # Receiver updates major 1, making it clearing pending again, everyone is notified
        deal['receiver'] = deal['receiver_maj1']
        CompleteBilateralClearingDeal(self.sender, self.receiver, self.clearer, deal, ['', self.sinkupdate], '')
        self._verifyClearingXml(deal['clearer'], dealId)

        # CH accepts the deal for clearing, client status is updated
        CH_MSG = "Status Update: accepted." if fundLEAsPartyB else "Registered"
        scml = SCML(Accept(LchMatchedTradeReference=dealId, AcceptText=CH_MSG))
        if fundLEAsPartyB:
            scml.Accept = Accept(ClearingServiceLETradeReference(LegalEntityID=le1, TradeReference=dealId),
                                 ClearingServiceLETradeReference(LegalEntityID=le2, TradeReference=dealId), AcceptText=CH_MSG)
        self.assertClearingStatus(deal, scml, 'RegisteredForClearing', (CH_MSG,CH_MSG))

    def testClearerStatusUpdate(self):
        self._clearerStatusUpdateImpl(False)

    def testClearerStatusUpdate_FundLE_As_PartyB(self):
        self._clearerStatusUpdateImpl(True)

    def testEBNoFunc(self):
        """ receiver should get an error when they affirm with no fund """
        self.assertAPIError(self._releaseCMEDeal, (PrivateData(),), swig_pyapi.SWERR_InvalidDeal)

    @disabled('MWDEV-35221 - Prod Issue - CCP rejection of trade using "BilateralBrokerHidden" workflow may cause trade to become ineligible for clearing when the EB is using a CB')
    def testRevealFundToEB(self):
        """ Standard unallocated workflow plus revealing the fund to the EB """
        # Submitted clearing pending deal does not have the fund visible
        deal = self._releaseCMEDeal()
        self.assertBICVisibile(self.sender, deal['sender_maj1'], self.privatefund, False)

        # CH rejects the deal for clearing, maj 1 is updated and sender can see the fund
        scml = SCML(Reject(), MatchingServiceTradeReference=deal['dealId'])
        self.clearer.DealUpdate(deal['clearer'], scml)
        deal['sender_maj1'] = self.sender.waitFor({'dealId':deal['dealId'], 'newStateStr': 'Released'})['dvh']
        self.assertBICVisibile(self.sender, deal['sender_maj1'], self.privatefund, True)

        # Receiver updates the deal, making it clearing pending again
        deal['receiver_maj1'] = self.receiver.DealUpdate(deal['receiver_maj1'], self.sinkupdate)

        # CH accepts the deal and the sender can once again not see see the fund
        scml = SCML(Accept(LchMatchedTradeReference=deal['clearer']), MatchingServiceTradeReference=deal['dealId'])
        deal = CompleteBilateralClearingDeal(self.sender, self.receiver, self.clearer, deal, ['',''], scml, isAutoClear=True)
        self.assertBICVisibile(self.sender, deal['sender'], self.privatefund, False)


    def testClientAddsAllocations(self):
        # Submit an unallocated deal. Receivers affirms back with allocations
        def addAllocs(who, dvh, swdml):
            swdml =  MakeAllocationTradeXml(swdml, [{'cb':'ONBBKLEB1'}]*2)
            swdml = RemoveNode(swdml, "//fpml:swExtendedTradeDetails//fpml:swClearingBroker")
            return swdml
        deal = CompleteDirectDeal(self.sender, self.receiver, self.path, affirmWithSwdml=addAllocs,
                                  override=self._CH_override)

        # Sender cannot see the fund before affirm
        dvh = self.sender.DealGetVersionHandle(deal['dealId'], 1, 1, swig_pyapi.SWS_MYSIDE)
        self.assertBICVisibile(self.sender, dvh, self.privatefund, False)

        # Receiver waits for the 2 children to be released
        criteria = { 'productType': 'CDS Index', 'contractState': 'New-Allocation',
                     'newStateStr': 'Released', 'swAllocatedParentTradeId': deal['dealId'] }
        nfs = [self.receiver.waitFor(criteria) for i in xrange(2)]

        # CH rejects the 1st alloction, accepts the second. Sender and receiver
        # are notified on the parent deal
        for n, scml in zip(nfs, (SCML(Reject()), SCML(Accept(LchMatchedTradeReference=deal['dealId'])))):
            scml.MatchingServiceTradeReference = n['dealId']
            CompleteBilateralClearingDeal(self.sender, self.receiver, self.clearer, n, ['',''], scml, isAutoClear=True)
            # Traders are notified on the parent
            for who in (self.sender, self.receiver):
                who.waitFor({'dealId': deal['dealId'], 'newStateStr': 'AllocationsCountUpdate'})

        # Receiver uniamends the rejected split to send it back to clearing
        self.receiver.DealUpdate(nfs[0]['dvh'], self.sinkupdate)

        # CH accepts the split and both parties get notified of all cleared on the parent
        scml = SCML(Accept(LchMatchedTradeReference=nfs[0]['dealId']), MatchingServiceTradeReference = nfs[0]['dealId'])
        CompleteBilateralClearingDeal(self.sender, self.receiver, self.clearer, nfs[0], ['',''], scml, isAutoClear=True)
        for who in (self.sender, self.receiver):
            who.waitFor({'dealId': deal['dealId'], 'newStateStr':'AllAllocationsCleared'})

    def testEBNonMember(self):
        """ Trade where a split has EB as non-member should fail if he doesn't supply a Clearing Broker """
        addAllocs = lambda swdml: MakeAllocationTradeXml(self._CH_override(swdml), [{},{}])
        with AssertAPIError(swig_pyapi.SWERR_InvalidDeal):
            CompleteDirectDeal(self.sender, self.receiver, self.path, override=addAllocs)

    def addClientAllocs(self, who, dvh, swdml):
        if who != self.sender:
            allocs = [{'payerLE':'ONBEULEA2', 'receiverLE':'ONBBKLEA1', 'cb':'ONBBKLEB1'},
                      {'payerLE':'ONBEULEA2', 'receiverLE':'ONBBKLEA2', 'cb':'ONBBKLEB1'}]
            swdml = MakeAllocationTradeXml(swdml, allocs)
        return swdml

    # FIXME: Once the allocation xml was corrected above, this test started failing.
    #        Looks like it what never testing what it properted to originally
    @disabled("FIXME: ONBbklegalentityA2 does not have a master confirmation with ONBeulegalentityA1")
    def testClientSideAllocation(self):
        """  EB Sends Bilateral Broker Hidden CC deal, Client affirms with hidden data (same as EB + CB) """
        addAllocs = lambda swdml: MakeAllocationTradeXml(self._CH_override(swdml), [{'cb':'ONBBKLEB1'}]*2)
        deal = CompleteDirectDeal(self.sender, self.receiver, self.path, override=addAllocs, affirmWithSwdml=self.addClientAllocs)
        # MWDEV-24919: All children should be released regardless of clearing eligibility
        for i in xrange(2):
            self.sender.waitFor({'productType': 'CDS Index', 'contractState': 'New-Allocation',
                                 'newStateStr': 'Released', 'swAllocatedParentTradeId': deal['dealId']})

    def testMWDEV_23009(self):
        """ CME rejections not being reflected in MW """
        deal = self._releaseCMEDeal()
        # Connector acting as CME gets a notification and touches the deal
        scml = SCML(StatusUpdate(ClearingServiceTradeReference='SENT_CME'), MatchingServiceTradeReference=deal['dealId'])
        ch_dvh = self.clearer.DealUpdate(deal['clearer'], scml)
        # Sender updates the deal
        self.sender.DealUpdate(deal['sender_maj1'], self.sinkupdate)
        # CH then rejects deal after the sender has uniamended
        self.clearer.DealUpdate(ch_dvh, SCML(Reject(), MatchingServiceTradeReference=deal['dealId']))

    def testTRIRename(self):
        """ Test that a TRI-rename updates SWML correctly """
        # Complete and clearing accept a CME deal
        self.receiver.pd = PrivateData(swClearingBrokerId=self.clearingbroker, swPrivateFundId=self.privatefund)
        deal = CompleteDirectDeal(self.sender, self.receiver, self.path, override=self._CH_override)
        del self.receiver.pd

        chTradeId = '00123_CH_%s' % deal['dealId']
        scml = SCML(Accept(ClearingServiceLEStatusUpdate(LegalEntityID='ONBBKLEA1', StatusMessage='Status_Sender'),
                           ClearingServiceLEStatusUpdate(LegalEntityID='ONBEULEA1', StatusMessage='Status_Receiver'),
                           ClearingServicePartyATradeReference=chTradeId, ClearingServicePartyBTradeReference=chTradeId,
                           ClearingHouseUpfrontFeeSettlementDate='12 DEC 2009', ClearingHousePreferredISIN='XS12345'),
                    MatchingServiceTradeReference=deal['dealId'])

        deal = CompleteBilateralClearingDeal(self.sender, self.receiver, self.clearer, deal, ['',''], scml, isAutoClear=True)

        # Verify the private data accept tags are correct
        for who, role, index in ((self.sender, 'sender', 0), (self.receiver, 'receiver', 1)):
            swml = Parse(who.DealGetSWML("4.9", deal[role]))
            self.assertEqual(GetValue(swml, '//fpml:swPrivateData/fpml:swClearing/fpml:swClearingHouseUpfrontFeeSettlementDate'), '2009-12-12')
            self.assertEqual(GetValue(swml, '//fpml:swPrivateData/fpml:swClearing/fpml:swClearingHousePreferredISIN'), scml.Accept.ClearingHousePreferredISIN)
            self.assertEqual(GetValue(swml, '//fpml:swPrivateData/fpml:swClearingStatus'), scml.Accept.ClearingServiceLEStatusUpdate[index].StatusMessage)
            if who == self.sender:
                oldPrivateTradeId = GetValue(swml, '//fpml:swPrivateData/fpml:swPrivateTradeId')

        # Sender performs a TRI-Update. Their SWML should contain the new pid in a pending status
        updXml = SinkUpdate(swPrivateData(swPrivateTradeId='2345'))
        deal['sender'] = self.sender.DealUpdate(deal['sender'], updXml)
        swml = Parse(self.sender.DealGetSWML(swig_pyapi.SWML_4_9, deal['sender']))
        self.assertEqual(GetValue(swml, '//fpml:swPrivateData/fpml:swPrivateTradeId[1]'), oldPrivateTradeId)
        self.assertEqual(GetValue(swml, '//fpml:swPrivateData/fpml:swPrivateTradeId[2]'), updXml.swPrivateData.swPrivateTradeId)
        self.assertEqual(EvalXPath(swml, '//fpml:swPrivateData/fpml:swPrivateTradeId[2]/@status'), ['pending'])

if __name__ == "__main__":
    PyAPITestProgram()
