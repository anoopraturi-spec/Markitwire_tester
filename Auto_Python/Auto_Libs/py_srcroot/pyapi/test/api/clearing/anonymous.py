
from swig_pyapi import *
from pyapi.util import *
from pyapi.swxml import *
from pyapi.deal import CompleteBrokeredDeal, CompleteSubmittedDeal, CompleteAmendment
from pyapi.mwxml.mwSCML import *
from pyapi.mwxml.mwSinkUpdate import *
from pyapi.mwxml.mwswbTradeHeader import *
from pyapi.mwxml.mwswbTradeEventReportingDetails import *
from test_common import *
from uuid import uuid4
from util import *
from datetime import date

mwBic = 'SWAPSWIRE'
ccpBic = 'ONBCHLEA1'
anonBic = 'NDLEXXXX'
emptyPd = PrivateData().toxml()
unknownRecipXml = '<Recipient id="unknown"><ParticipantId/></Recipient>'
xpath_swml_anon_trade = '/swml:SWML/swml:swStructuredTradeDetails/swml:swExtendedTradeDetails/swml:swTradeHeader/swml:swAnonymousTrade'
xpath_swml_otv_trade = '/swml:SWML/swml:swStructuredTradeDetails/swml:swExtendedTradeDetails/swml:swTradeHeader/swml:swOTVConfirmation'

def _addDFUSI(swbml):
    usi = uuid4().hex.upper()
    dfUSI = swbTradeEventReportingDetails(swbReportingRegimeInformation(swbUniqueTransactionId('101ABCDEFG', usi),
                                          swbJurisdiction='DoddFrank', swbObligatoryReporting=False))
    return ImportFragmentAfter(swbml, '//swml:swbStructuredTradeDetails', dfUSI, namespace='swml')

def _addSEFbyEV(swbml):
    swbml = SetValue(swbml, 'swbTradeSource', 'SEF - Pre-accepted')
    sef = swbPrivatePartyTradeEventReportingDetails(swbPartyTradeInformation(swbExecutionVenueType='SEF'))
    return ImportFragmentAfter(swbml, '//swml:swbStructuredTradeDetails', sef, namespace='swml')

def _addSEFbyBC(swbml):
    swbml = SetValue(swbml, 'swbTradeSource', 'SEF - Pre-accepted')
    return SetValue(swbml, "//fpml:party[@id='broker']/fpml:partyId", 'BrokerCodeSEF')

def _addSEFbyBCButNonSEFbyEV(swbml):
    swbml = _addSEFbyBC(swbml)
    offFac = swbPrivatePartyTradeEventReportingDetails(swbPartyTradeInformation(swbExecutionVenueType='OffFacility'))
    return ImportFragmentAfter(swbml, '//swml:swbStructuredTradeDetails', offFac, namespace='swml')


def _makeAnonymousTrade(swbml):
    hdr = swbTradeHeader(swbClearingHouse(ccpBic),
                         swbAutoProcessing=True,
                         swbClientClearing=False,
                         swbAnonymousTrade=True)
    return ImportFragmentBefore(swbml, 'swbProductTerm', hdr, namespace='swml')

def _makeNonSEFTradeWithSEFBC(swbml):
    swbml = _makeAnonymousTrade(swbml)
    return _addSEFbyBCButNonSEFbyEV(swbml)

def _makeSEFTradeEV(swbml):
    swbml = _makeAnonymousTrade(swbml)
    swbml = _addSEFbyEV(swbml)
    return _addDFUSI(swbml)

def _makeSEFTradeBC(swbml):
    swbml = _makeAnonymousTrade(swbml)
    swbml = _addSEFbyBC(swbml)
    return _addDFUSI(swbml)

def _makeOTVTrade(swbml):
    hdr = swbTradeHeader(swbOTVConfirmation=True)
    swbml = ImportFragmentBefore(swbml, 'swbProductTerm', hdr, namespace='swml')
    return swbml

def _makeNonSEFOTVTradeWithSEFBC(swbml):
    swbml = _makeOTVTrade(swbml)
    return _addSEFbyBCButNonSEFbyEV(swbml)

def _makeSEFOTVTradeEV(swbml):
    swbml = _makeOTVTrade(swbml)
    swbml = _addSEFbyEV(swbml)
    return _addDFUSI(swbml)

def _makeSEFOTVTradeBC(swbml):
    swbml = _makeOTVTrade(swbml)
    swbml = _addSEFbyBC(swbml)
    return _addDFUSI(swbml)

def _makeAnonymousSEFOTVTradeEV(swbml):
    hdr = swbTradeHeader(swbClearingHouse(ccpBic),
                         swbAutoProcessing=True,
                         swbClientClearing=False,
                         swbAnonymousTrade=True,
                         swbOTVConfirmation=True)
    swbml = ImportFragmentBefore(swbml, 'swbProductTerm', hdr, namespace='swml')
    swbml = _addSEFbyEV(swbml)
    return _addDFUSI(swbml)

def getNumDeals(broker, xml_query):
    xml = swxml.Parse(xml_query)
    result_xml = broker.GetEndedDealInfoEx(xml)
    return len( GetNodes(result_xml, '//DealInfo/Deal'))

class TestBrokerAnonymousTrading(PyAPITestCase):

    users = { 'broker' : 'ONBbrokerAbr5',
              'receiverA' : 'ONBbankAdapi5',
              'receiverB' : 'ONBbankBdapi5',
              'clearer' : 'ONBclearinghouseAch5',
              'sspA' : 'ONBsinglesidedAssu5',
              'sspB' : 'ONBsinglesidedBssu5'
            }

    # Test trades
    brokerTrades = ['{{sample_trades/valid/swbml/4.2/SingleCurrencyInterestRateSwap/o_IRS_GBP_VANILLA_PAY_SWBML_42.xml.swbml.xml}}',
                    '{{sample_trades/valid/swbml/4.2/SingleCurrencyInterestRateSwap/bug10692_allocated.xml.swbml.xml}}']
    capFloor = '{{sample_trades/valid/swbml/4.2/CapFloor/o_CAPFLOOR_USD_CAP_NO_MASTER_SWBML_42.xml.swbml.xml}}'
    swaption = '{{sample_trades/valid/swbml/4.2/Swaption/o_SWAPTION_USD_PAYERS_SWBML_42.xml.swbml.xml}}'

    otvBml = [brokerTrades[0], capFloor, swaption]


    # Test with LEs that are properly set up with each other, with the broker and with the CCP,
    # but also with LEs that are not set up with each other, the broker or the CCP.
    # Both cases are supposed to work for anonymous trades.
    LECombinations       = [ ('ONBBKLEA1', 'ONBBKLEB1', ccpBic ),           # static/permissions set up
                            ('ONBBKLEA_ANON', 'ONBBKLEB_ANON', ccpBic ) ]  # no static/permissions at all

    # Same where ptyB is a Single-Sided participant
    BisSSLECombinations  = [ ('ONBBKLEA1', 'ONBSSLEB1', ccpBic),           # static/permissions set up
                            ('ONBBKLEA_ANON', 'ONBSSLEB1', ccpBic) ]      # no static/permissions at all

    # SEFs can send trades where BOTH traders are SSPs !
    BothSSLECombinations = [ ('ONBSSLEA1', 'ONBSSLEB1', ccpBic) ]          # SSP vs SSP (!)

    # Different methods of flagging a trade as non-SEF Trade
    fnsToMakeNonSEFTrade = [_makeAnonymousTrade.__name__, _makeNonSEFTradeWithSEFBC.__name__]

    # Different methods of flagging a trade as SEF Trade
    fnsToMakeSEFTrade    = [_makeSEFTradeEV.__name__, _makeSEFTradeBC.__name__]

    # Invalid OTV trades
    fnsToMakeInvalidOTVTrade = [_makeOTVTrade.__name__, _makeNonSEFOTVTradeWithSEFBC.__name__]

    # Valid OTV trades
    fnsToMakeValidOTVTrade = [_makeSEFOTVTradeEV.__name__, _makeSEFOTVTradeBC.__name__]

    # Valid Anonymous OTV trade
    fnsToMakeAnonymousOTVTrade = [_makeAnonymousSEFOTVTradeEV.__name__]

    def _TestSWMLParties(self, xml, expectedParties, hiddenValues):

        # Use string search to ensure the hidden parties are not anywhere in the message
        for val in hiddenValues:
            self.assertTrue(val not in xml)

        # Now check the expected parties
        partyNodes = GetNodes(xml, '//fpml:FpML/fpml:party')
        self.assertEqual(expectedParties, [GetValue(pty, 'fpml:partyId') for pty in partyNodes])

    def _TestUniAmend(self, deal, amenders, ptid):

        # Uniamend should be fine for either party
        sinkupdate = SinkUpdate(swPrivateData(swPrivateTradeId=ptid))
        for who, bics, hidden in amenders:
            deal[who.dvhtag] = who.DealUpdatePrivateDataEx(deal[who.dvhtag], sinkupdate)

    def _TestBiAmendNotAllowed(self, deal, amenders):

        # Trying to BiAmend an anonymous trade should error
        for who, bics, hidden in amenders:
            swdml = who.DealGetSWDML(SWML_RECOMMENDED, deal[who.dvhtag])
            with AssertAPIError(SWERR_ActionUnavailable):
                who.SubmitAmendment(deal[who.dvhtag], swdml, emptyPd, unknownRecipXml, '')

    def _TestCancellation(self, deal, ptyA, ptyB, dblSideds):

        # Cancel should work
        sender = dblSideds[0][0]
        receiver = ptyB if sender == ptyA else ptyA
        dvh = sender.SubmitCancellation(deal[sender.dvhtag], '', emptyPd, unknownRecipXml, 'Cancelling SEF trade without addressees')
        deal = CompleteSubmittedDeal(sender, receiver, dvh)

        # Verify that cpty is anonymous for both dealers
        for who, bics, hidden in dblSideds:
            dvhtag = 'sender' if who == sender else 'receiver'
            swml = who.DealGetSWML(SWML_4_2, deal[dvhtag])
            self.assertEqual(GetValue(swml, xpath_swml_anon_trade), 'true')
            self._TestSWMLParties(swml, bics, hidden)

    def _CollectClearingDVHs(self, clearer, idKey, idValue, nExpected, dealsById):
        seen = {}
        while len(seen) < nExpected:
            # Wait for matching notification and get the deal id.
            dealId = clearer.waitFor({idKey:idValue,
                                      'contractState':'Clearing',
                                      'newStateStr':'SentForClearing'})['dealId']

            # Wait for the second notification for that exact deal, and get the dvh
            dvh = clearer.waitFor({'dealId':dealId,
                                   'contractState':'Clearing',
                                   'newStateStr':'SentForClearing'})['dvh']
            # Collect
            seen[dealId] = dvh
            if dealId not in dealsById:
                dealsById[dealId] = {'dealId': dealId, 'clearer': dvh}
            else:
                dealsById[dealId]['clearer'] = dvh

        return seen

    def _ClearDeal(self, deal, ptyA, ptyB, clearer, acceptIntoClearing):

        # Parties and what they see in SWML
        partiesAndBics = [ (ptyA, [ptyA.bic, clearer.bic, anonBic], [ptyB.bic] ),
                           (ptyB, [clearer.bic, ptyB.bic, anonBic], [ptyA.bic] ) ]
        dblSideds = [ pty for pty in partiesAndBics if not pty[0].singleSided ]

        # Dealers see deal go to clearing
        origdvhs = {}
        for who, bics, hidden in dblSideds:
            origdvhs[who.dvhtag] = deal[who.dvhtag]
            deal[who.dvhtag] = who.waitFor({'dealId':deal['dealId'],
                                            'contractState':'Clearing',
                                            'newStateStr':'SentForClearing'})['dvh']

            # Verify that cpty is anonymous for both dealers still
            swml = who.DealGetSWML(SWML_4_2, deal[who.dvhtag])
            self.assertEqual(len(GetNodes(swml, xpath_swml_otv_trade)), 0)
            self.assertEqual(GetValue(swml, xpath_swml_anon_trade), 'true')
            self._TestSWMLParties(swml, bics, hidden)

        # Fetch the clearing xml and verify it - specifically that the CCP can see the parties and not the anonymous bic
        clearingXML = clearer.DealGetXML(deal['clearer'], FpML_4_2, SWX_Clearing)
        self._TestSWMLParties(clearingXML, [ptyA.bic, ptyB.bic, mwBic], [anonBic])

        if acceptIntoClearing:
            newStateStr = 'RegisteredForClearing'
            scml = SCML(Accept(LchMatchedTradeReference=GenCHRef(deal['dealId'], 2)),
                        MatchingServiceTradeReference=deal['dealId'])
        else:
            newStateStr = 'RejectedForClearing'
            scml = SCML(Reject(RejectReason(ReasonCode=10, ReasonText="green bottles")),
                        MatchingServiceTradeReference=deal['dealId'])

        # Clear/Reject the deal
        deal['clearer'] = clearer.DealUpdate(deal['clearer'], scml)

        # Dealers get notifications about the deal
        for who, bics, hidden in dblSideds:
            deal[who.dvhtag] = who.waitFor({'dealId': deal['dealId'],
                                            'contractState':'Clearing',
                                            'newStateStr':newStateStr})['dvh']

            # Verify that cpty is anonymous for both dealers still
            swml = who.DealGetSWML(SWML_4_2, deal[who.dvhtag])
            self.assertEqual(len(GetNodes(swml, xpath_swml_otv_trade)), 0)
            self.assertEqual(GetValue(swml, xpath_swml_anon_trade), 'true')
            self._TestSWMLParties(swml, bics, hidden)

            # If rejected, reinstate original dvh
            if not acceptIntoClearing:
                deal[who.dvhtag] = origdvhs[who.dvhtag]

    def _ProcessAnonymousDeal(self, deal, broker, ptyA, ptyB, clearer, acceptIntoClearing):

        # Parties and what they see in SWML
        partiesAndBics = [ (ptyA, [ptyA.bic, anonBic], [ptyB.bic] ),
                           (ptyB, [anonBic, ptyB.bic], [ptyA.bic] ) ]
        dblSideds = [ pty for pty in partiesAndBics if not pty[0].singleSided ]

        # Verify that the broker can see both parties, and not the anonymous cpty
        dvh = broker.DealGetVersionHandle(deal['dealId'], SWS_LATESTVERSION, SWS_LATESTVERSION, SWS_MYSIDE)
        swml = broker.DealGetSWML(SWML_4_2, dvh)
        self.assertEqual(len(GetNodes(swml, xpath_swml_otv_trade)), 0)
        self.assertEqual(GetValue(swml, '//swml:swTradeSource'), 'SEF - Pre-accepted')
        self._TestSWMLParties(swml, [ptyA.bic, ptyB.bic], [anonBic])

        # See if it contains allocations as we'll need to know that later
        nAllocs = len(GetNodes(swml, '//swml:SWML/swml:swAllocations/swml:swAllocation'))

        # Verify that cpty is anonymous for both dealers
        for who, bics, hidden in dblSideds:
            swml = who.DealGetSWML(SWML_4_2, deal[who.dvhtag])
            self.assertEqual(GetValue(swml, xpath_swml_anon_trade), 'true')
            self.assertEqual(GetValue(swml, '//swml:swTradeSource'), 'SEF - Pre-accepted')
            self._TestSWMLParties(swml, bics, hidden)

        # Deals should go to clearing, gather the clearer's dvhs
        deals = {}
        if nAllocs == 0:
            deals[deal['dealId']] = deal
            self._CollectClearingDVHs(clearer, 'dealId', deal['dealId'], 1, deals)
        else:
            self._CollectClearingDVHs(clearer, 'swGroupId', deal['dealId'], nAllocs, deals)

            # Parent deal should go through to Allocated Done/Released and remain anonymised
            # Children should go though New-Allocation/Released (initially...)
            for who, bics, hidden in dblSideds:
                deal[who.dvhtag] = who.waitFor({'dealId':deal['dealId'],
                                                'contractState':'Allocated',
                                                'newStateStr':'Released'})['dvh']

                swml = who.DealGetSWML(SWML_4_2, deal[who.dvhtag])
                self.assertEqual(GetValue(swml, xpath_swml_anon_trade), 'true')

                self._TestSWMLParties(swml, bics, hidden)

                for child in deals.values():
                    child[who.dvhtag] = who.waitFor({'dealId':child['dealId'],
                                                     'contractState':'New-Allocation',
                                                     'newStateStr':'Released'})['dvh']
        # Clear whatever deals we have ...
        for dealToClear in deals.values():
            if not dblSideds:
                self._ClearDeal(dealToClear, ptyA, ptyB, clearer, acceptIntoClearing)
            else:
                # Reject deal from clearing
                self._ClearDeal(dealToClear, ptyA, ptyB, clearer, False)

                if acceptIntoClearing:
                    # Verify that uniamends work ...
                    self._TestUniAmend(dealToClear, dblSideds, 'first change')

                    # ... and send deal back to clearing
                    self._CollectClearingDVHs(clearer, 'dealId', dealToClear['dealId'], 1, deals)

                    # This time accept deal into clearing
                    self._ClearDeal(dealToClear, ptyA, ptyB, clearer, True)

                    # Verify that uniamends work on the cleared version
                    self._TestUniAmend(dealToClear, dblSideds, 'second amendment' )
                else:
                    # If it didn't go to clearing, we have a bilateral anonymous trade
                    # Check biamends are banned but that cancellation works
                    self._TestBiAmendNotAllowed(dealToClear, dblSideds)
                    self._TestCancellation(dealToClear, ptyA, ptyB, dblSideds)

    def _SubmitAndProcessAnonymousSEFTrade(self, path, fnName, broker, ptyA, ptyB, clearer, acceptIntoClearing):

        # Submit deal - should be anonymous, SEF, no-hands and auto-clearing ...
        deal = CompleteBrokeredDeal(broker, ptyA, ptyB, path, submitOnly=True, override=globals()[fnName])
        deal['broker'] = broker.DealGetVersionHandle(deal['dealId'], SWS_LATESTVERSION, SWS_LATESTVERSION, SWS_MYSIDE)
        ptyA.dvhtag, ptyB.dvhtag = 'receiverA', 'receiverB'

        # Deal should go straight to Done/Released and then straight to clearing, thanks to 'auto' flags
        for who in [ pty for pty in [ ptyA, ptyB ] if not pty.singleSided ]:
            deal[who.dvhtag] = who.waitFor({'dealId':deal['dealId'],
                                            'contractState':'New',
                                            'newStateStr':'Released'})['dvh']

        # Check deal is anonymous as appropriate and clear the deal
        self._ProcessAnonymousDeal(deal, broker, ptyA, ptyB, clearer, acceptIntoClearing)


    @gen_curried_tests(path=brokerTrades, LEs=LECombinations, fnName=fnsToMakeNonSEFTrade) #, acceptIntoClearing=[True,False])
    def testAnonymousBrokerTrade(self, path, LEs, fnName): #, acceptIntoClearing):
        """Test normal anonymous broker trade - verify these are not allowed (yet)"""
        broker, ptyA, ptyB, clearer = self.broker, self.receiverA, self.receiverB, self.clearer
        ptyA.bic, ptyB.bic, clearer.bic = LEs

        ## TEMPORARY - initially non-SEF trades cannot do anonymous no-hands trades
        with AssertAPIError(SWERR_InvalidDeal): # eg: 'Only SEF Trades can be flagged as anonymous'
            CompleteBrokeredDeal(broker, ptyA, ptyB, path, submitOnly=True, override=globals()[fnName])

        ## When they are allowed, remove the above - code below should be a good start at this test case ...

        # Submit deal - should be anonymous and auto-clearing
        #deal = CompleteBrokeredDeal(broker, ptyA, ptyB, path, preAccepted=True, override=globals()[fnName])

        # Check deal is anonymous as appropriate and clear the deal
        #ptyA.dvhtag, ptyB.dvhtag = 'receiverA', 'receiverB'
        #self._ProcessAnonymousDeal(deal, broker, ptyA, ptyB, clearer, acceptIntoClearing)

    @gen_curried_tests(path=brokerTrades, LEs=LECombinations, fnName=fnsToMakeSEFTrade, acceptIntoClearing=[True,False])
    def testAnonymousSEFNoHandsTrade(self, path, LEs, fnName, acceptIntoClearing):
        """Test SEF/no-hands-flow anonymous broker trade"""
        broker, ptyA, ptyB, clearer = self.broker, self.receiverA, self.receiverB, self.clearer
        ptyA.bic, ptyB.bic, clearer.bic = LEs

        # Walk deal through workflow, continually checking anonymity
        self._SubmitAndProcessAnonymousSEFTrade(path, fnName, broker, ptyA, ptyB, clearer, acceptIntoClearing)

    @gen_curried_tests(path=brokerTrades, LEs=BisSSLECombinations, fnName=fnsToMakeSEFTrade, acceptIntoClearing=[True,False])
    def testAnonymousSingleSidedSEFNoHandsTrade(self, path, LEs, fnName, acceptIntoClearing):
        """Test SEF/no-hands-flow anonymous broker trade"""
        broker, ptyA, ptyB, clearer = self.broker, self.receiverA, self.sspB, self.clearer
        ptyA.bic, ptyB.bic, clearer.bic = LEs

        # Walk deal through workflow, continually checking anonymity
        self._SubmitAndProcessAnonymousSEFTrade(path, fnName, broker, ptyA, ptyB, clearer, acceptIntoClearing)

    @gen_curried_tests(path=brokerTrades, LEs=BothSSLECombinations, fnName=fnsToMakeSEFTrade, acceptIntoClearing=[True,False])
    def testAnonymousDoublySingleSidedSEFNoHandsTrade(self, path, LEs, fnName, acceptIntoClearing):
        """Test SEF/no-hands-flow anonymous broker trade where BOTH parties are single-sided"""
        broker, ptyA, ptyB, clearer = self.broker, self.sspA, self.sspB, self.clearer
        ptyA.bic, ptyB.bic, clearer.bic = LEs

        # Walk deal through workflow, continually checking anonymity
        self._SubmitAndProcessAnonymousSEFTrade(path, fnName, broker, ptyA, ptyB, clearer, acceptIntoClearing)

## OTV Tests

    @gen_curried_tests(path=brokerTrades, fnName=fnsToMakeInvalidOTVTrade)
    def testOTVConfirmationTradeFails(self, path, fnName):
        with AssertAPIError(SWERR_InvalidDeal): # eg: 'Only SEF Trades can be flagged as OTV'
            CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, path, preAccepted=True, override=globals()[fnName])

    @gen_curried_tests(swbml=otvBml, fnName=fnsToMakeValidOTVTrade)
    def testOTVConfirmationTrades(self, swbml, fnName):
#        deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, self.brokerTrades[0], preAccepted=True, override=globals()[fnName])

        deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, swbml, preAccepted=True, override=globals()[fnName])
        # Ensure OTC flag set
        deal['broker'] = self.broker.DealGetVersionHandle(deal['dealId'], SWS_LATESTVERSION, SWS_LATESTVERSION, SWS_MYSIDE)
        swml = self.broker.DealGetSWML(SWML_4_2, deal['broker'])
        self.assertEqual(GetValue(swml, xpath_swml_otv_trade), 'true')

        # Check it disappears on Biamend
        swdml = self.receiverA.DealGetSWDML(SWML_RECOMMENDED, deal['receiverA'])
        deal = CompleteAmendment(self.receiverA, self.receiverB, deal['receiverA'], swdml)
        swml = self.receiverA.DealGetSWML(SWML_4_2, deal['sender'])
        self.assertEqual(len(GetNodes(swml, xpath_swml_otv_trade)), 0)


    @gen_curried_tests(path=brokerTrades, fnName=fnsToMakeAnonymousOTVTrade, LEs=LECombinations)
    def testOTVAnonymousTradeWithAllocationAndClearing(self, path, fnName, LEs):
        ptyA, ptyB, clearer = self.receiverA, self.receiverB, self.clearer
        ptyA.bic, ptyB.bic, clearer.bic = LEs
        ptyA.dvhtag, ptyB.dvhtag = 'receiverA', 'receiverB'

        deal = CompleteBrokeredDeal(self.broker, ptyA, ptyB, path, submitOnly=True, override=globals()[fnName])

        deal['broker'] = self.broker.DealGetVersionHandle(deal['dealId'], SWS_LATESTVERSION, SWS_LATESTVERSION, SWS_MYSIDE)
        swml = self.broker.DealGetSWML(SWML_4_2, deal['broker'])
        self.assertEqual(GetValue(swml, xpath_swml_otv_trade), 'true')

        # See if it contains allocations
        deals = {}
        nAllocs = len(GetNodes(swml, '//swml:SWML/swml:swAllocations/swml:swAllocation'))
        if nAllocs == 0:
            deals[deal['dealId']] = deal
            self._CollectClearingDVHs(clearer, 'dealId', deal['dealId'], 1, deals)
        else:
            self._CollectClearingDVHs(clearer, 'swGroupId', deal['dealId'], nAllocs, deals)

            # Parent deal should go through to Allocated Done/Released
            # Children should go though New-Allocation/Released (initially...)
            # OTV flag should persist through to the child trades
            for who in [ptyA, ptyB]:
                deal[who.dvhtag] = who.waitFor({'dealId':deal['dealId'],
                                                'contractState':'Allocated',
                                                'newStateStr':'Released'})['dvh']

                swml = who.DealGetSWML(SWML_4_2, deal[who.dvhtag])
                self.assertEqual(GetValue(swml, xpath_swml_otv_trade), 'true')

                for child in deals.values():
                    child[who.dvhtag] = who.waitFor({'dealId':child['dealId'],
                                                     'contractState':'New-Allocation',
                                                     'newStateStr':'Released'})['dvh']
                    swml = who.DealGetSWML(SWML_4_2, deal[who.dvhtag])
                    self.assertEqual(GetValue(swml, xpath_swml_otv_trade), 'true')

        # Clear whatever deals we have ...
        for dealToClear in deals.values():
            self._ClearDeal(dealToClear, ptyA, ptyB, self.clearer, True)

            # No longer OTV so node no longer present
            swml = self.receiverA.DealGetSWML(SWML_4_2, dealToClear['receiverA'])
            self.assertEqual(len(GetNodes(swml, xpath_swml_otv_trade)), 0)

#
# Broker Search
#

    @gen_curried_tests(fnName=fnsToMakeValidOTVTrade)
    def testBrokerSearch(self, fnName):
        start_date = date.today().strftime("%d %b %Y") + " 00:00:00"
        end_date = date.today().strftime("%d %b %Y") + " 23:59:59"
        xml_string = """<?xml version = "1.0"?>
<EndedDealInfoQuery>
    <StartTimestamp>%s</StartTimestamp>
    <EndTimestamp>%s</EndTimestamp>
    <AutoProcessed>false</AutoProcessed>
    <ExecutionVenue>SEF</ExecutionVenue>
</EndedDealInfoQuery>
""" % (start_date, end_date)
        num_deals_non_auto_sef = getNumDeals(self.broker, Parse(xml_string))
        num_deals_auto_sef = getNumDeals(self.broker, SetValue(xml_string, 'AutoProcessed', 'true'))
        num_deals_non_auto_non_sef = getNumDeals(self.broker, SetValue(xml_string, 'ExecutionVenue', 'Off-Facility'))
        deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, self.brokerTrades[0], preAccepted=True, override=globals()[fnName])
        self.assertEqual(getNumDeals(self.broker, Parse(xml_string)), num_deals_non_auto_sef + 1)
        self.assertEqual(getNumDeals(self.broker, SetValue(xml_string, 'AutoProcessed', 'true')), num_deals_auto_sef)
        self.assertEqual(getNumDeals(self.broker, SetValue(xml_string, 'ExecutionVenue', 'Off-Facility')), num_deals_non_auto_non_sef)

if __name__ == "__main__":
    PyAPITestProgram()
