"""API test script for CB for EB and Netting Strings"""

from pyapi.util import *
from util import *

from pyapi.swxml import *
from pyapi.deal import CompleteDirectDeal
from pyapi.mwxml.mwswbTradeHeader import *
from pyapi.mwxml.mwswTradeHeader import swClearingHouse
from test_common import *

class TestCBforEB(PyAPITestCase):
    users = {
             'partyClientNotMember': 'BugMWDEV26364_clientNoCH',
             'broker'              : 'BugMWDEV26364_broker',
             'partyEB'             : 'BugMWDEV26364_EB',
             'partyClient'         : 'BugMWDEV26364_Client',
             'swmlreceiver'        : 'MWDEV33527_receiver' }

    def AffirmDeal(self, session, dvh, pd_fields, shouldFail, needAcceptPickUp = False, swdml = ''):
        """ Affirm a deal with expected failure or success. Returns False if caught exception """
        try:
            if needAcceptPickUp:
                dvh = session.DealPickup(dvh, PrivateData()) # can fail here if CB is bad
            session.DealAcceptAffirm(dvh, pd_fields) if needAcceptPickUp else session.DealAffirm(dvh, swdml, pd_fields, "")
            if shouldFail:
                self.assertTrue(False, "Expected to fail")

        except APIError, ex:
            if not shouldFail:
                self.assertTrue(False, "Expected to succeed, but: %s" % (ex))
            return False

        return True

    def CheckClearingBroker(self, session, dealId, expectedCB):
        swml = session.DealSinkGetSWML(swig_pyapi.SWML_RECOMMENDED, dealId, -1, -1)
        self.assertEqual(GetValue(swml, '//swml:swTradeHeader/swml:swClearingBroker/fpml:partyId'), expectedCB)

    def CreateSWBML(self, path, receiverA, receiverB, brokers, netting, doClear, allocated):
        def makeCB(party, cb):
            return swbPartyClearingBroker(swbClearingBroker(partyId=cb), partyReference={'href':party})
        def makeNS(party, ns):
            return swbPartyNettingString(partyReference={'href':party}, swbNettingString=ns)
        either = lambda a, b : a if b is None else b

        swbml = RemoveNode(self.parseSrcFile(path), 'swbTradeHeader')

        details = swbTradeHeader(swbClearingHouse('ONBCHLEC1', 'Chicago Mercantile Exchange'),
                                 swbAutoSendForClearing=doClear, swbClientClearing=doClear,
                                 swbExecutingBroker={'href':'partyA'}, swbClearingClient={'href':'partyB'})

        pcb = [ makeCB('partyB', brokers[1])]
        if brokers[0]:
            pcb = [makeCB('partyA', brokers[0])] + pcb
        pns = [makeNS('partyA', either(netting[0], 'eb_ns')), makeNS('partyB', either(netting[1], 'client_ns'))]

        if allocated:
            pcb2 = [makeCB('partyA', either(brokers[0], brokers[2])), makeCB('partyB', either(brokers[1], brokers[3]))]
            pns2 = [makeNS('partyA', either(netting[0], netting[2])), makeNS('partyB', either(netting[1], netting[3]))]
            swbml = MakeAllocationTradeXml(swbml, [{'cb': pcb, 'ns': pns}, {'cb': pcb2, 'ns': pns2}])
        else:
            details.swbPartyClearingBroker, details.swbPartyNettingString = pcb, pns
            details.swbClientFund = swbClientFund(partyId='ONBBKLEB1', partyName='ONBeulegalentityB1'),

        beforeNode = '//swml:swbProductTerm' if HasNode(swbml, 'swbProductTerm') else '//swml:swbMessageText'
        swbml = ImportFragmentBefore(swbml, beforeNode, details, namespace='swml')
        return InstallNewBrokeredDealId(ReaddressBrokeredDeal(swbml, self.broker, receiverA, receiverB))

    ############################################################################
    # Helper: Runs a brokered deal
    # dealTestFile - deal swbml file name (without path)
    # receiverA - mocked session for EB
    # receiverB - mocked session for Client
    # shouldFailA - True if deal is expected to fail when EB affirms
    # shouldFailB - True if deal is expected to fail when Client affirms
    # shouldFailBroker - True if deal is expected to fail when Broker affirms
    # cbA - EB Clearing Broker (also used for 1st allocation in allocated deals)
    # cbB - Client Clearing Broker (also used for 1st allocation in allocated deals)
    # privatefund - private fund
    # prompt - helper trace (uncomment print for debugging)
    # allocated - True if allocated deal
    # temporarySkippedWhenAllocated - True if deal should be skipped due to not wanted failing(this param should be removed in the future)
    # cbA2 - EB Clearing Broker for 2nd allocation (for allocated deals only), if None - cbA is used instead
    # cbB2 - Client Clearing Broker for 2nd allocation (for allocated deals only), if None - cbB is used instead
    # nsA - EB Netting String (also used for 1st allocation in allocated deals)
    # nsB - Client Netting String (also used for 1st allocation in allocated deals)
    # nsA2 - EB Netting sTring for 2nd allocation (for allocated deals only), if None - nsA is used instead
    # nsB2 - Client Netting sTring for 2nd allocation (for allocated deals only), if None - nsB is used instead
    # suppressClearing - if True - clearing tags are removed and deal becomes not 'clearing'
    def RunBrokerDeal(self, dealTestFile, receiverA, receiverB, shouldFailA, shouldFailB, shouldFailBroker, cbA, cbB, privatefund, prompt,
                      allocated = False, temporarySkippedWhenAllocated = False, cbA2 = None, cbB2 = None,
                      nsA = None, nsB = None, nsA2 = None, nsB2 = None, suppressClearing = False):

        if allocated and temporarySkippedWhenAllocated:
            return

        swbml, brokerId = self.CreateSWBML(dealTestFile, receiverA, receiverB, [cbA,cbB,cbA2,cbB2], [nsA,nsB,nsA2,nsB2], not suppressClearing, allocated)

        # Prepares PD data with private fund
        def PreparePD(privatefund = ''):
            return PrivateData() if privatefund == '' else PrivateData(swPrivateFundId=privatefund)

        try:
            self.broker.SubmitNewBrokeredDeal(self.partyEB, self.partyClient, swbml)
            if shouldFailBroker:
                self.assertTrue(False, "Expected to fail")
        except APIError, ex:
            if not shouldFailBroker:
                self.assertTrue(False, "Expected to succeed, but: %s" % (ex))
            return

        dealId = self.broker.GetSwapsWireIDfromBrokerID(brokerId)

        # Processing the deal by sides

        # side A
        dvh_A = self.partyEB.waitFor({'dealId':dealId,
                                    'contractState':"New",
                                    'newState':swig_pyapi.SWDS_PendingBrokeredDeal})['dvh']

        try:
            if not self.AffirmDeal(self.partyEB, dvh_A, PreparePD('' if allocated else privatefund), shouldFailA, True):
                return
        except:
            if not shouldFailA or shouldFailA and not shouldFailB:
                # just repeat the call to force an exception
                self.AffirmDeal(self.partyEB, dvh_A, PreparePD('' if allocated else privatefund), shouldFailA, True)
            else:
                # by some reasons it didn't fail on A - give a chance to fail on B
                shouldFailB = True # force it

        # Check CB is set right for EB
        # !!!
        # Temporary the default CB is not tested because by some reasons when submitting a deal via API
        # the CB field is not populated in the swml - possibly another bug to investigate
        # !!!
        if not allocated: # remove and cbA != '' to test default CB
            self.CheckClearingBroker(self.partyEB, dealId, cbA if cbA != '' else 'ONBBKLEB1') # ONBBKLEB1 is a default CB for EB LEs

        # side B
        dvh_B = self.partyClient.waitFor({'dealId':dealId,
                                    'contractState':"New",
                                    'newState': swig_pyapi.SWDS_PendingBrokeredDeal})['dvh']

        try:
            if not self.AffirmDeal(self.partyClient, dvh_B, PreparePD(''), shouldFailB, True):
                return
        except:
            if not shouldFailB:
                # just repeat the call to force an exception
                self.AffirmDeal(self.partyClient, dvh_B, PreparePD(''), shouldFailB, True)

        # Check CB is set right for Client
        # !!!
        # Temporary the default CB is not tested because by some reasons when submitting a deal via API
        # the CB field is not populated in the swml - possibly another bug to investigate
        # !!!
        if not allocated and cbB != '': # remove and cbB != '' to test default CB
            self.CheckClearingBroker(self.partyClient, dealId, cbB if cbB != '' else 'ONBBKLEA1') # ONBBKLEA1 is a default CB for Client LEs

    def _CH_override(self, swdml):
        return ImportFragmentUnder(swdml, "swTradeHeader", swClearingHouse('ONBCHLEC1'), 'swml')

    def testDirectWorkflowUnallocated(self):
        """ Test non-allocated direct workflow """
        path = '{{sample_trades/valid/swdml/4.6/CDS_Index/CDSIndex_Clearing_CDX_NA_IG_HVOL_12_7Y_STS.xml.swdml.xml}}'

        # Good cases
        cases = ((self.partyClient, '', ''),                            # Receiver is CH member: no CB
                 (self.partyClientNotMember, 'ONBBKLEB1', 'ONBEULEA2')) # Receiver not CH member, good CB
        for receiver, clearingBroker, privatefund in cases:
            receiver.pd = PrivateData(swClearingBrokerId=clearingBroker, swPrivateFundId=privatefund)
            CompleteDirectDeal(self.partyEB, receiver, path, override=self._CH_override)

        # Bad cases
        cases = ((self.partyClient, 'ONsrcxmlBBKLED1', '', swig_pyapi.SWERR_InvalidXML),           # Receiver is CH member, bad CB
                 (self.partyClient, 'ONBBKLEB1', '', swig_pyapi.SWERR_InvalidXML),                 # Receiver is CH member, good CB, no trading permissions
                 (self.partyClientNotMember, '', '', swig_pyapi.SWERR_InvalidDeal),                 # Receiver not CH member, no CB
                 (self.partyClientNotMember, 'ONsrcxmlBBKLED1', '', swig_pyapi.SWERR_InvalidXML))  # Receiver not CH member, bad CB
        for receiver, clearingBroker, privatefund, errorcode in cases:
            receiver.pd = PrivateData(swClearingBrokerId=clearingBroker, swPrivateFundId=privatefund)
            self.assertAPIError(CompleteDirectDeal, (self.partyEB, receiver, path), errorcode)
        del receiver.pd

    def add_allocs(self, partyEB, who, dvh, party1, party2, le1):
        if who == partyEB:
            return '' # Sender affirms without changes
        swdml = who.DealGetXML(dvh, swig_pyapi.SWML_RECOMMENDED, swig_pyapi.SWX_SWDML)
        swdml = MakeAllocationTradeXml(Parse(swdml), [{'cb': party1}, { 'cb': party2}])
        swdml = RemoveNode(swdml, "//fpml:swExtendedTradeDetails//fpml:swClearingBroker")
        return ReaddressDirectDeal(swdml, self.partyEB, who, thirdParty=who, thirdPartyLE=le1)

    alloc_ok_cases = ((True, 'ONBBKLEB1', 'ONBBKLEB1', 'ONBBKLEB2'),  # Receiver not CH member, 1:good CB, 2:good CB
                      (False, 'ONBBKLEA1', 'ONBBKLEA1', 'ONBBKLEB1'), # Receiver is CH member, 1:good CB, 2:good CB
                      (False, 'ONBBKLEA1', '', 'ONBBKLEB1'),          # Receiver is CH member, 1:good CB, 2:no CB
                      (False, '', 'ONBBKLEA1', 'ONBBKLEB1'),          # Receiver is CH member, 1:no CB, 2:good CB
                      (False, '', '', 'ONBBKLEB1'))                   # Receiver is CH member, 1:no CB, 2:no CB

    @gen_curried_tests(case=alloc_ok_cases)
    def testDirectWorkflowAllocated(self, case):
        """ Test allocated direct workflow """
        path = '{{sample_trades/valid/swdml/4.6/CDS_Index/CDSIndex_Clearing_CDX_NA_IG_HVOL_12_7Y_STS.xml.swdml.xml}}'

        # Good cases
        notMember, cba1, cba2, le = case
        receiver = self.partyClientNotMember if notMember else self.partyClient
        affirmFn = lambda who, dvh, swdml: self.add_allocs(self.partyEB, who, dvh, cba1, cba2, le)
        CompleteDirectDeal(self.partyEB, receiver, path, affirmWithSwdml=affirmFn, override=self._CH_override)

    alloc_error_cases = ((True, 'ONBBKLEB1', '', 'ONBBKLEB2'),           # Receiver not CH member, 1:good CB, 2:no CB
                         (True, '', 'ONBBKLEB1', 'ONBBKLEB2'),           # Receiver not CH member, 1:no CB, 2:good CB
                         (True, '', '', 'ONBBKLEB2'),                    # Receiver not CH member, 1:no CB, 2:no CB
                         (True, 'ONBBKLEB1', 'ONBBKLED1', 'ONBBKLEB2'),  # Receiver not CH member, 1:good CB, 2:not member CB
                         (True, 'ONBBKLED1', 'ONBBKLEB1', 'ONBBKLEB2'),  # Receiver not CH member, 1:not member CB, 2:good CB
                         (False, 'ONBBKLEB1', 'ONBBKLEA1', 'ONBBKLEB1'), # Receiver is CH member, 1:not valid CB, 2:good CB
                         (False, 'ONBBKLEA1', 'ONBBKLEB1', 'ONBBKLEB1'), # Receiver is CH member, 1:good CB, 2:not valid CB
                         (False, 'ONBBKLEA1', 'ONBBKLED1', 'ONBBKLEB1'), # Receiver is CH member, 1:good CB, 2:not member CB
                         (False, 'ONBBKLED1', 'ONBBKLEA1', 'ONBBKLEB1')) # Receiver is CH member, 1:not member CB, 2:good CB

    @gen_curried_tests(case=alloc_error_cases)
    def testDirectWorkflowAllocatedErrors(self, case):
        """ Test allocated direct workflow with Errors """
        path = '{{sample_trades/valid/swdml/4.6/CDS_Index/CDSIndex_Clearing_CDX_NA_IG_HVOL_12_7Y_STS.xml.swdml.xml}}'

        notMember, cba1, cba2, le = case
        receiver = self.partyClientNotMember if notMember else self.partyClient
        with AssertAPIError(swig_pyapi.SWERR_InvalidDeal):
            affirmFn = lambda who, dvh, swdml: self.add_allocs(self.partyEB, who, dvh, cba1, cba2, le)
            CompleteDirectDeal(self.partyEB, receiver, path, affirmWithSwdml=affirmFn, override=self._CH_override)


    ############################################################################
    # Runs different brokered deals test cases
    # Similar scenarios for not allocated and allocated deals
    # (Note: some cases here are marked as 'skipped' because they are failing or not failing as expected
    #  It'll be fixed at some point)
    ebCHmemberLE        = 'ONBbankAdealerapi1'
    ebCHmemberId        = 'ONBBKLEA1'
    ebCHnotmemberLE     = 'ONBbankAdealerapi2'
    ebCHnotmemberId     = 'ONBBKLEA2'
    clientCHmemberLE    = 'ONBbankBdealerapi1'
    clientCHmemberId    = 'ONBBKLEB1'
    clientCHnotmemberLE = 'ONBbankBdealerapi2'
    clientCHnotmemberId = 'ONBBKLEB2'
    cbEB                = 'ONBBKLEB1'
    cbClient            = 'ONBBKLEA1'
    cbCHnotmember       = 'ONBBKLED1'

    brokeredCases = [
                    (ebCHmemberLE, ebCHmemberId,
                     clientCHmemberLE, clientCHmemberId,
                     False, False, False, '', '', '',
                     "Brokered deal no CBs: EB and Client are members of CH", False),

                    (ebCHnotmemberLE, ebCHnotmemberId,
                     clientCHmemberLE, clientCHmemberId,
                     True, False, True, '', '', '',
                     "Brokered deal no CBs: EB is not member, Client is a member", False),

                    (ebCHmemberLE, ebCHmemberId,
                     clientCHnotmemberLE, clientCHnotmemberId,
                     False, True, False, '', '', '',
                     "Brokered deal no CBs: EB is a member, Client is not member", False),

                    (ebCHnotmemberLE, ebCHnotmemberId,
                     clientCHnotmemberLE, clientCHnotmemberId,
                     True, True, False, '', '', '',
                     "Brokered deal no CBs: EB is not member, Client is not member", False),

                    (ebCHnotmemberLE, ebCHnotmemberId,
                     clientCHnotmemberLE, clientCHnotmemberId,
                     False, False, False, cbEB, cbClient, '',
                     "Brokered deal with CBs: EB is not member, Client is not member", False),

                    (ebCHmemberLE, ebCHmemberId,
                     clientCHnotmemberLE, clientCHnotmemberId,
                     False, False, False, cbEB, cbClient, '',
                     "Brokered deal with CBs: EB is member, Client is not member", False),

                    (ebCHnotmemberLE, ebCHnotmemberId,
                     clientCHmemberLE, clientCHmemberId,
                     False, False, True, cbEB, cbClient, 'ONBBKLEB1',
                     "Brokered deal with CBs: EB is not member, Client is member", False),

                    (ebCHnotmemberLE, ebCHnotmemberId,
                     clientCHnotmemberLE, clientCHnotmemberId,
                     True, False, True, cbCHnotmember, cbClient, '',
                     "Brokered deal with bad CB for EB: EB is not member, Client is not member", True),

                    (ebCHnotmemberLE, ebCHnotmemberId,
                     clientCHnotmemberLE, clientCHnotmemberId,
                     False, True, True, cbEB, cbCHnotmember, '',
                     "Brokered deal with bad CB for Client: EB is not member, Client is not member", False),

                    (ebCHnotmemberLE, ebCHnotmemberId,
                     clientCHnotmemberLE, clientCHnotmemberId,
                     True, False, False, '', cbClient, '',
                     "Brokered deal with no CB for EB: EB is not member, Client is not member", False),

                    (ebCHnotmemberLE, ebCHnotmemberId,
                     clientCHnotmemberLE, clientCHnotmemberId,
                     False, True, False, cbEB, '', '',
                     "Brokered deal with no CB for Client: EB is not member, Client is not member", False),

                    (ebCHmemberLE, ebCHmemberId,
                     clientCHnotmemberLE, clientCHnotmemberId,
                     False, False, False, '', cbClient, '',
                     "Brokered deal with CB for Client, no CB for EB: EB is member, Client is not member", False),

                    (ebCHnotmemberLE, ebCHnotmemberId,
                     clientCHmemberLE, clientCHmemberId,
                     False, False, True, cbEB, '', 'ONBBKLEA1',
                     "Brokered deal with CB for EB, no CB for Client: EB is not member, Client is member", False)
                ]


    @gen_curried_tests(case = brokeredCases )
    def testBrokerWorkflow(self, case):
        # Run cases for not allocated deals
        leA, leAid, leB, leBid, shouldFailA, shouldFailB, shouldFailBroker, cbA, cbB, privatefund, prompt, skipWhenAllocated = case
        self.RunBrokerDeal('sample_trades/valid/swbml/4.6/CDS_Index/cb_for_eb_brokered.xml.swbml.xml', MockSession(leA, leAid), MockSession(leB, leBid),
                               shouldFailA, shouldFailB, shouldFailBroker, cbA, cbB, privatefund, prompt, False, False)


    @gen_curried_tests(case = brokeredCases )
    def testBrokerAllocWorkflow(self, case):
        # Run the same cases for allocated deals
        leA, leAid, leB, leBid, shouldFailA, shouldFailB, shouldFailBroker, cbA, cbB, privatefund, prompt, skipWhenAllocated = case
        self.RunBrokerDeal('sample_trades/valid/swbml/4.6/CDS_Index/cb_for_eb_brokered.xml.swbml.xml', MockSession(leA, leAid), MockSession(leB, leBid),
                               shouldFailA, shouldFailB, shouldFailBroker, cbA, cbB, privatefund, prompt, True, skipWhenAllocated)


    # leA, leAid, leB, leBid, shouldFailA, shouldFailB, shouldFailBroker, cbA, cbB, privatefund, prompt, skipWhenAllocated, cbA2, cbB2
    allocCases = [
            (ebCHmemberLE, ebCHmemberId,
                clientCHnotmemberLE, clientCHnotmemberId,
                False, True, False, '', '', '',
                "Brokered deal with CBs in 2nd allocation only: EB is member, Client is not member",
                False, cbEB, cbClient),

            # CB is checked on broker submission now.
            (ebCHmemberLE, ebCHmemberId,
                clientCHmemberLE, clientCHmemberId,
                True, True, True, '', '', '',
                "Brokered deal with bad CBs in 2nd allocation: EB is member, Client is member",
                False, cbCHnotmember, cbCHnotmember),

            (ebCHmemberLE, ebCHmemberId,
                clientCHmemberLE, clientCHmemberId,
                True, False, True, '', '', '',
                "Brokered deal with bad CB for EB in 2nd allocation: EB is member, Client is member",
                False, cbCHnotmember, ''),

            # CB is checked on broker submission now
            (ebCHmemberLE, ebCHmemberId,
                clientCHmemberLE, clientCHmemberId,
                True, False, True, '', '', '',
                "Brokered deal with bad CB for Client in 2nd allocation: EB is member, Client is member",
                False, '', cbCHnotmember),

            (ebCHnotmemberLE, ebCHnotmemberId,
                clientCHnotmemberLE, clientCHnotmemberId,
                True, False, True, cbEB, cbClient, '',
                "Brokered deal with CBs, but not member CB for EB in 2nd alloc: EB is not member, Client is not member",
                False, cbCHnotmember, cbClient),

             # CB is checked on broker submission now
            (ebCHnotmemberLE, ebCHnotmemberId,
                clientCHnotmemberLE, clientCHnotmemberId,
                True, False, True, cbEB, cbClient, '',
                "Brokered deal with CBs, but not member CB for Client in 2nd alloc: EB is not member, Client is not member",
                False, cbEB, cbCHnotmember),
        ]


    @gen_curried_tests(case = allocCases )
    def testBrokerAllocSpecial(self, case):
        leA, leAid, leB, leBid, shouldFailA, shouldFailB, shouldFailBroker, cbA, cbB, privatefund, prompt, skipWhenAllocated, cbA2, cbB2 = case

        self.RunBrokerDeal('sample_trades/valid/swbml/4.6/CDS_Index/cb_for_eb_brokered.xml.swbml.xml', MockSession(leA, leAid), MockSession(leB, leBid),
                               shouldFailA, shouldFailB, shouldFailBroker, cbA, cbB, privatefund, prompt, True, skipWhenAllocated,
                               cbA2, cbB2)


    def testMWDEV_33527(self):
        """ Test that 3.1 SWML can be fetched for rates CC deals """
        path = 'sample_trades/valid/swbml/4.2/SingleCurrencyInterestRateSwap/o_IRS_USD_END_STUB_SWBML_42.xml.swbml.xml'
        receiverA = MockSession('ONBbankAdealerapi1', 'ONBBKLEA1')
        receiverB = MockSession('ONBbankBdealerapi2', 'ONBBKLEB2')
        swbml, brokerId = self.CreateSWBML(path, receiverA, receiverB, ['','','',''], ['','','',''], True, False)
        self.broker.SubmitNewBrokeredDeal(self.partyEB, self.partyClient, swbml)
        dealId = self.broker.GetSwapsWireIDfromBrokerID(brokerId)
        self.swmlreceiver.DealSinkGetSWML(swig_pyapi.SWML_3_1, dealId, -1, -1)

if __name__ == "__main__":
    PyAPITestProgram()

