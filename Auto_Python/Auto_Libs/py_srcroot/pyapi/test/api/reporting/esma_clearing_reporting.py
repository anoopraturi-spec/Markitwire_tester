"""API test script for MWDEV-39398 ESMA reporting test for D2D and Agency Model."""

from rates_gtr import *
from pyapi.test.api.clearing.util import QueryDealIdsByBookingState, GenCHRef, GenMWRef, WaitForDoneThenRelease
from pyapi.test.api.clearing.AmendClearedTrade2 import GetLatestDVH
from test_common import disabled
from pyapi.util import PyAPITestCase
from pyapi.deal import CompleteMatchDeal, CompleteSubmittedMatchDeal
from pyapi.swxml import Parse, GetValue, SetValue, GeneratePositionChangeXML, EvalXPath, GetAttribute, GetNode, ImportFragmentAfter
from lxml import objectify
from pyapi.mwxml.mwswTradeHeader import swClearingHouse

IRS = '{{sample_trades/valid/swdml/4.2/SingleCurrencyInterestRateSwap/o_USD_AUTOCLEAR.xml.swdml.xml}}'
CDS_INDEX =  '{{sample_trades/valid/swdml/4.9/CDS_Index/CDSIndexTranche_iTraxx_Asia_ex-Japan_Series_Number_2_Version_1.xml.swdml.xml}}'
#CDS_MATRIX = '{{sample_trades/valid/swdml/4.9/CDS_Matrix/SWDML_4_9_CDSMatrix_SSEIC_10Y_500bps_Spread_Pref_SubInsurer.xml.swdml.xml}}'
#CDS_MASTER = '{{sample_trades/valid/swdml/4.9/CDS_Master/CDSMaster_StandardNorthAmericanCorporate_WithAddTerm.xml.swdml.xml}}'

def VerifyClearingXML(self, clearingXML, dealId):
    self.assertEqual(dealId, clearingXML.swTradeId)
    self.assertEqual('Clearing', clearingXML.swContractState)
    self.assertEqual('Clear', clearingXML.swClearingAction)

def DeclearDeal(session, dvh):
    id, major, private, side = session.DealGetIDVersionsAndSide(dvh)
    return session.DealUpdate(dvh, SCML(AcceptDeclear='', MatchingServiceTradeReference=GenMWRef(id, major)))

def assertClearingXml(self, who, dvh, deal, expectedCS='Clearing', expectedAction='Clear'):
    clearingXml = objectify.fromstring(who.DealGetXML(dvh, swig_pyapi.FpML_4_2, swig_pyapi.SWX_Clearing))
    self.assertEqual(deal['dealId'], clearingXml.swTradeId)
    self.assertEqual(expectedCS, clearingXml.swContractState)
    return clearingXml

def DeduceDeclearDVH(self, who, dvh, deal, expectedCS, expectedAction, clearedDealId=None):
    # Clearer gets 'Clearing XML', and deduces the dvh to declear
    clearingXml = assertClearingXml(self, who, dvh, deal, expectedCS, expectedAction)

    #Get the declear trade/version and verify it
    if clearedDealId == None:
        clearedDealId = deal['dealId']

    self.assertEqual(clearedDealId, clearingXml.swClearedTradeId)
    cMajor = int(clearingXml.swClearedContractVersion)
    #for node in clearingXml.swClearingHouseTradeId:
    #    self.assertEqual(node, GenCHRef(clearedDealId, cMajor))

    return GetLatestDVH(who, clearedDealId, cMajor)

def PickupAndAffirm(receiver, dealId, cState, clientClear = False, clearerBic = None, sender = None):
    """Wait for, then Pickup and Affirm a deal with no changes"""
    dvh = receiver.waitFor({'dealId':dealId, 'contractState':cState,
                            'newState':swig_pyapi.SWDS_PendingDirectDealWithMe})['dvh']
    # have to set up the reporting settings
    pd = receiver.pd
    if not clientClear and clearerBic is not None:
        pd.swClearingHouseId = clearerBic
    dvh = receiver.DealPickup(dvh, pd)
    if sender:
        sender.waitFor({'dealId': dealId, 'contractState': cState, 'newStateStr': 'Pending'})
    swdml = ''
    if clientClear:
        swdml = receiver.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, dvh)
        swdml = AddClearingInfo(swdml, clientClear, True, clearerBic if clientClear else None)
    dvh = receiver.DealAffirm(dvh, swdml, PrivateData(), '')
    return dvh

def BiAmendDeal(sender, receiver, dealId):
    # Sender starts a biamend to make the deal look like its v1
    dvh = sender.DealGetVersionHandle(dealId, 1, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
    swdml = sender.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, dvh)
    # have to use the reporting settings
    return sender.SubmitAmendment(dvh, Parse(swdml), sender.pd, receiver, '')

def DeclearImpl(self, sender, receiver, clearer, cleared_deal, checkCHRef = True, inLoop = False):
    dealId = cleared_deal['dealId']
    # Sender initiates biamend
    dvh = BiAmendDeal(sender, receiver, dealId)

    # Receiver affirms with no changes
    dvh = PickupAndAffirm(receiver, dealId, 'Amended')

    # clearer gets a notification about this trade
    for i in range(2):
        dvh = clearer.waitFor({'dealId':dealId, 'contractState':'Amended', 'newStateStr':'SentForClearingUpdate'})['dvh']

    # Check the ClearingXML and then deduce the dvh to declear.
    # Check it's the same as the one we saved previously.
    # When running in a loop our DVH will be from the last released CH side and may not match what DeduceDeclear returns
    if not inLoop:
        dvhCleared = DeduceDeclearDVH(self, clearer, dvh, cleared_deal, 'Amended', 'Declear')

    with AssertAPIError(swig_pyapi.SWERR_TradeIsNotCleared):
        DeclearDeal(clearer, dvh)
    dvhCleared = DeclearDeal(clearer, dvhCleared)

    # Main parties go to Done & Release
    for session in (sender, receiver):
        WaitForDoneThenRelease(session, dealId)

    # Fetch the clearing xml, and check the state of Clearing-Released
    dvhCleared = GetLatestDVH(clearer, dealId)
    VerifyClearingXML(self, objectify.fromstring(clearer.DealGetXML(dvhCleared, swig_pyapi.FpML_4_2, swig_pyapi.SWX_Clearing)), dealId)
    # Trigger Point 4, Booking State = 'Pending'
    # print "Trigger Point: check 4, DeClear is accepted"
    self.assertEqual(clearer.DealGetPrivateBookingState(dealId, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE), "Pending")

    return dvhCleared

class TestESMAReportTriggerPoint(RatesReportingBase):

    # watch out if changing the id, some static data was manually added for clearing_cases.
    # for 0138BKA_REP and 0138BKB_REP Reporting Preferences the CCP Leg was set to "Yes if ESMA" for credit and interest rate products
    # for 0138BKB_REP Clearing Broker Mapping to 0138CHA_REP with allowed broker 0138BKC_REP
    # for 0138BKC1 Reporting Configuration add the attribute CBAgentWithinPriuncipal to T
    community_id = 138
    users_config = {
        'participant_attributes': {
            'GTRReportable': 'T',
            'AllowsActionOnClearedTrade': 'Both',
            'ClientClearingWorkflow': 'BilateralBrokerHidden',
            'PartiesWhichFaceClearingHouse': 'PrincipalModel',
        },
        'permissions': ['Clear', 'Trade.Exercise', 'Trade.OutsideNovate', 'OneStepPhysicalExercise', 'SingleSidedDeal.Trade'],
        'reporting_les': True,
        'ai_users': [ 'sender_ai', 'receiver_ai' ],
        'mcas': ['CDS Index','CDS Matrix','CDS Master'],
    }
    users = { 'sender'      : 'bankAdapi1',
              'sender_ai'   : 'bankAdapi2',
              'receiver_ss' : 'singlesidedAssu1',
              'receiver'    : 'bankBdapi1',
              'receiver2'   : 'bankBdapi2',
              'receiver_ai' : 'bankBdapi3',
              'incoming'    : 'bankCdapi1',
              'clearer'     : 'clearinghouseAch1' }

    # Test Cleared Trade in Rates on Reporting Trigger Points
    def testRates(self):
        """Test all rates ESMA Reporting trigger points, from a initial deal to Declear to accept, which will trigger alpha, beta/gamma reportings"""
        self.sender.bic, self.receiver.bic, self.clearer.bic = 'A_REP', 'B_REP', 'A_REP'
        self.setRCP(self.sender, self.receiver)
        with SetDFData(self, every='Do Not Report', everyESMA='Yes if ESMA'):
            # Direct deal between A+B is cleared, CH provides no DF info.
            self.sender.pd.swClearingHouseId, self.receiver.pd.swClearingHouseId = [self.clearer.bic] * 2
            deal = CompleteDirectDeal(self.sender, self.receiver, IRS, **self.fnArgs())
            dvhCleared = GetLatestDVH(self.clearer, deal['dealId'])
            VerifyClearingXML(self, objectify.fromstring(self.clearer.DealGetXML(dvhCleared, swig_pyapi.FpML_4_2, swig_pyapi.SWX_Clearing)), deal['dealId'])
            # Trigger Point 1, Booking State = 'Pending' for clearing deal from Party A
            self.assertEqual(self.sender.DealGetPrivateBookingState(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE), "Pending")
            chXml = SCML(Accept(LchMatchedTradeReference=deal['dealId']), MatchingServiceTradeReference=deal['dealId'])
            deal = CompleteBilateralClearingDeal(self.sender, self.receiver, self.clearer, deal, ['',''], chXml, isAutoClear=True)

            # Trigger Point 2, Booking State = 'Released' for clearing by CH
            self.assertEqual(self.clearer.DealGetPrivateBookingState(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE), "Released")

            # CH updates the deal to add Beta/Gamma UTI's
            chXml = SCML(self._makeClearingRRU(self.sender, self.receiver, venues=[JFSA, ESMA]), MatchingServiceTradeReference=deal['dealId'])
            deal['clearer'] = self.clearer.DealUpdate(deal['clearer'], chXml)
            # Trigger Point 3, Booking State = 'Released' for clearing by CH after Upadting UTI
            self.assertEqual(self.clearer.DealGetPrivateBookingState(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE), "Released")

            # Bilateral Amendment / Declear
            dvhCleared = DeclearImpl(self, self.sender, self.receiver, self.clearer, deal)
            deal['clearer'] = dvhCleared
            chXml = SCML(Accept(ClearingServicePartyATradeReference=deal['dealId'], ClearingServicePartyBTradeReference=deal['dealId']), MatchingServiceTradeReference=deal['dealId'])
            self.clearer.DealUpdate(deal['clearer'], chXml)

            # Trigger point 5 check. BookingState = 'Released'
            self.assertEqual(self.clearer.DealGetPrivateBookingState(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE), "Released")

            # Check all the Triggered Reports.
            #No DF reports
            for rt in ('RT','PET','CONF','STATE'):
                self.assertDFReportingState(self.sender, deal['dealId'], [], rt)
            # No DF reports of beta/gamma
            self.assertDFReportingState(self.sender, deal['dealId'], [], 'CONF', facets=['Beta'])
            # ESMA: For the initial deal, we expect PTC|CONF NEW TRADE then CONF NEW TRADE and CONF NEW EXIT when cleared.
            # Clearing results in no report for Beta/Gamma as there was no UTI then.
            # The CH's status update adding the UTI results in CONF NEW TRADE for Beta.
            self.assertESMAReportingState(self.sender, deal['dealId'], ['NTR','NTR'], 'STATE:PTC')
            self.assertESMAReportingState(self.receiver, deal['dealId'], ['NTR'], 'STATE:PTC')
            self.assertESMAReportingState(self.clearer, deal['dealId'], [], 'STATE:PTC')
            self.assertESMAReportingState(self.sender, deal['dealId'], ['NTR','NTR','NEX','NTR','NTR','NTR','NEX'], 'STATE:CONF')
            self.assertESMAReportingState(self.receiver, deal['dealId'], ['NTR','NTR','NEX','NTR','NTR','NTR','NEX'], 'STATE:CONF')
            # if this fails, check the manually set community config has been done for CCP Leg
            self.assertESMAReportingState(self.sender, deal['dealId'], ['NTR','CTR','NTR','NEX','NTR'], 'STATE:CONF', facets=['Beta'], skipNotifications=True)
            self.assertESMAReportingState(self.receiver, deal['dealId'], ['NTR','CTR','NTR','NEX','NTR'], 'STATE:CONF', facets=['Gamma'], skipNotifications=True)
        del self.clearer.bic


    # Test Cleared Trade in Credit on Reporting Trigger Points
    def testCredit(self):
        """Test all credit ESMA Reporting trigger points, from a initial deal to Declear to accept, which will trigger alpha, beta/gamma reportings"""
        path = CDS_INDEX
        self.sender_ai.bic, self.receiver_ai.bic, self.clearer.bic = 'A_REP', 'B_REP', 'A_REP'
        self.setRCP(self.sender_ai, self.receiver_ai)
        with SetDFData(self, every='Do Not Report', ptcESMA='Yes if ESMA', reportableHKMA=False):
            for pd in [self.sender_ai.pd, self.receiver_ai.pd]:
                # set the private clearing hosue
                pd.swClearingHouseId = self.clearer.bic
                # mark as wanting clearing
                pd.swClearIfEligible = True
            # matching deal
            kwargs = self.extArgs({'submitOnly': True})
            deal_a, deal_b = CompleteMatchDeal(self.sender_ai, self.receiver_ai, path, **kwargs)
            deal = CompleteSubmittedMatchDeal(self.sender_ai, self.receiver_ai, deal_a, deal_b)
            dvhCleared = GetLatestDVH(self.clearer, deal['dealId'])
            withdrawn_deal = deal_a if deal == deal_b else deal_b
            # check we're in state clearing/pending
            self.assertEqual(self.sender_ai.DealGetPrivateBookingState(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE), "Pending")

            # accept clearing
            chXml = SCML(Accept(LchMatchedTradeReference=deal['dealId']), MatchingServiceTradeReference=deal['dealId'])
            deal = CompleteBilateralClearingDeal(self.sender_ai, self.receiver_ai, self.clearer, deal, ['',''], chXml, isAutoClear=True)
            # check we're in state clearing/released
            self.assertEqual(self.clearer.DealGetPrivateBookingState(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE), "Released")

            # CH updates the deal to alter Beta/Gamma UTI's
            chXml = SCML(self._makeClearingRRU(self.sender_ai, self.receiver_ai, venues=[JFSA, ESMA]), MatchingServiceTradeReference=deal['dealId'])
            deal['clearer'] = self.clearer.DealUpdate(deal['clearer'], chXml)
            self.assertEqual(self.clearer.DealGetPrivateBookingState(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE), "Released")

            # Check all the Triggered Reports.
            #No DF reports
            for rt in ('RT','PET','CONF','STATE'):
                self.assertDFReportingState(self.sender_ai, deal['dealId'], [], rt)
            # No DF reports of beta/gamma
            self.assertDFReportingState(self.sender_ai, deal['dealId'], [], 'CONF', facets=['Beta'])
            # alpha trade reports
            self.assertESMAReportingState(self.sender_ai, deal['dealId'], [], 'STATE:CONF')
            self.assertESMAReportingState(self.receiver_ai, deal['dealId'], [], 'STATE:CONF')
            self.assertESMAReportingState(self.clearer, deal['dealId'], [], 'STATE:PTC')
            self.assertESMAReportingState(self.sender_ai, deal['dealId'], ['NTR','NTR','NTR','NEX'], 'STATE:PTC')
            self.assertESMAReportingState(self.receiver_ai, deal['dealId'], ['NTR','NTR','NEX'], 'STATE:PTC')
            # the beta and gamma reports (do we need to test if the match is in the opposite order?)
            self.assertESMAReportingState(self.sender_ai, deal['dealId'], ['NTR','CTR','NTR'], 'STATE:CONF', facets=['Beta'], skipNotifications=True) # check CCP Leg config
            self.assertESMAReportingState(self.receiver_ai, deal['dealId'], ['NTR','CTR','NTR'], 'STATE:CONF', facets=['Gamma'], skipNotifications=True)
            # we don't report for the CCP
            self.assertESMAReportingState(self.clearer, deal['dealId'], [], 'STATE:CONF', facets=['Beta'])

        del self.clearer.bic

    # Test Cleared Trade in Credit on Reporting Trigger Points
    def testCreditMatchWithdraw(self):
        """Test all credit ESMA Reporting trigger points, from a initial deal to Declear to accept, which will trigger alpha, beta/gamma reportings"""
        path = CDS_INDEX
        self.sender_ai.bic, self.receiver_ai.bic = 'A_REP', 'B_REP'
        self.setRCP(self.sender_ai, self.receiver_ai)
        with SetDFData(self, every='Do Not Report', ptcESMA='Yes if ESMA', reportableHKMA=False):
            # the initial submission causes a STATE:PTC
            deal = CompleteMatchDeal(self.sender_ai, self.receiver_ai, path, **self.extArgs({'submitOneSideOnly': True}))
            swdml = self.sender_ai.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
            # the update will create a new STATE:PTC even though no data has changed
            deal['sender'] = self.sender_ai.MatchUpdate(deal['sender'], swdml, PrivateData(), '')
            # the delete sends a cancel
            deal['sender'] = self.sender_ai.MatchDelete(deal['sender'])
            self.assertESMAReportingState(self.sender_ai, deal['dealId'], ['NTR', 'NTR', 'CTR'], 'STATE:PTC')

    # test rates deal with clearing broker for either principal or agency model
    @gen_curried_tests(clearingModel=['Principal', 'Agent'])
    def testRatesClearingBroker(self, clearingModel):
        """ Rates deal with clearing broker. One of agency or principal model """
        self.sender.bic, self.receiver.bic, self.clearer.bic = 'A_REP', 'B_REP', 'A_REP'
        self.setRCP(self.sender, self.receiver)
        with SetDFData(self, every='Do Not Report', everyESMA='Yes if ESMA'):
            # turn on clearing broker for the client only. the agency version has CbAgentWithinPrincipal=T
            self.receiver.pd.swClearingBrokerId = {'Agent': '0138BKC1', 'Principal': '0138BKC_REP'}[clearingModel]
            # turn on client clearing and set the clearing house in the bilateral field
            self.swClearingHouse = swClearingHouse(self.clearer.bic, 'Clearing house')
            def override(swdml):
                xpath = '//swml:swAutoSendForClearing'
                swdml = ImportFragmentAfter(swdml, xpath, self.swClearingHouse, namespace='swml')
                swdml = ImportFragmentAfter(swdml, xpath, '<swClientClearing>true</swClientClearing>', namespace='swml')
                return swdml
            deal = CompleteDirectDeal(self.sender, self.receiver, IRS, **self.extArgs({'override':override})) # error here may mean broker mapping needs to be manually configured
            dvhCleared = GetLatestDVH(self.clearer, deal['dealId'])
            VerifyClearingXML(self, objectify.fromstring(self.clearer.DealGetXML(dvhCleared, swig_pyapi.FpML_4_2, swig_pyapi.SWX_Clearing)), deal['dealId'])
            # Trigger Point 1, Booking State = 'Pending' for clearing deal from Party A
            self.assertEqual(self.sender.DealGetPrivateBookingState(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE), "Pending")
            # clear the deal
            chXml = SCML(Accept(LchMatchedTradeReference=deal['dealId']), MatchingServiceTradeReference=deal['dealId'])
            deal = CompleteBilateralClearingDeal(self.sender, self.receiver, self.clearer, deal, ['',''], chXml, isAutoClear=True)

            # Trigger Point 2, Booking State = 'Released' for clearing by CH
            self.assertEqual(self.clearer.DealGetPrivateBookingState(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE), "Released")

            # CH updates the deal to add Beta/Gamma UTI's
            chXml = SCML(self._makeClearingRRU(self.sender, self.receiver, venues=[JFSA, ESMA]), MatchingServiceTradeReference=deal['dealId'])
            deal['clearer'] = self.clearer.DealUpdate(deal['clearer'], chXml)
            # Trigger Point 3, Booking State = 'Released' for clearing by CH after Upadting UTI
            self.assertEqual(self.clearer.DealGetPrivateBookingState(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE), "Released")

            # Bilateral Amendment / Declear
            dvhCleared = DeclearImpl(self, self.sender, self.receiver, self.clearer, deal)
            deal['clearer'] = dvhCleared
            chXml = SCML(Accept(ClearingServicePartyATradeReference=deal['dealId'], ClearingServicePartyBTradeReference=deal['dealId']), MatchingServiceTradeReference=deal['dealId'])
            self.clearer.DealUpdate(deal['clearer'], chXml)

            # Trigger point 5 check. BookingState = 'Released'
            self.assertEqual(self.clearer.DealGetPrivateBookingState(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE), "Released")

            # Check all the Triggered Reports.
            #No DF reports
            for rt in ('RT','PET','CONF','STATE'):
                self.assertDFReportingState(self.sender, deal['dealId'], [], rt)
            # No DF reports of beta/gamma
            self.assertDFReportingState(self.sender, deal['dealId'], [], 'CONF', facets=['Beta'])
            # ESMA: For the initial deal, we expect PTC|CONF NEW TRADE then CONF NEW TRADE and CONF NEW EXIT when cleared.
            # Clearing results in no report for Beta/Gamma as there was no UTI then.
            # The CH's status update adding the UTI results in CONF NEW TRADE for Beta.
            self.assertESMAReportingState(self.sender, deal['dealId'], ['NTR','NTR'], 'STATE:PTC')
            self.assertESMAReportingState(self.receiver, deal['dealId'], ['NTR'], 'STATE:PTC')
            self.assertESMAReportingState(self.clearer, deal['dealId'], [], 'STATE:PTC')
            self.assertESMAReportingState(self.sender, deal['dealId'], ['NTR','NTR','NEX','NTR','NTR','NTR','NEX'], 'STATE:CONF')
            self.assertESMAReportingState(self.receiver, deal['dealId'], ['NTR','NTR','NEX','NTR','NTR','NTR','NEX'], 'STATE:CONF')
            self.assertESMAReportingState(self.sender, deal['dealId'], ['NTR','CTR','NTR','NEX','NTR'], 'STATE:CONF', facets=['Beta'], skipNotifications=True) # missing CCP leg config?
            self.assertESMAReportingState(self.receiver, deal['dealId'], ['NTR','CTR','NTR','NEX','NTR'], 'STATE:CONF', facets=['Gamma'], skipNotifications=True) # We-CB code is missing?

    def makeCBSSDTagFn(self, swdml, tradetype):
        swdml = SetValue(swdml, '//fpml:swTradeHeader/fpml:swCBClearedTimestamp', '2014-01-24T17:08:36Z')
        swdml = SetValue(swdml, '//fpml:swTradeHeader/fpml:swCBTradeType', tradetype)
        swdml = SetValue(swdml, '//swml:swManualConfirmationRequired', 'true')
        swdml = SetValue(swdml, '//swml:swTradeEventReportingDetails/swml:swReportingRegimeInformation/swml:swJurisdiction', 'ESMA')
        return swdml

    CBSSDcases = make_test_cases(
            fields = ['tradetype',    'ssdbicA', 'bicB'],
            cases = [('NonMember-CB', 'A_REP',   'B_UREP'),
                     ('CB-CCP',       'A6_REP',  'B_ESUTI')])

    """DB permission is manually set to allow STATE:CONF reporting between A_REP (SSD) and B_UREP"""
    """DB permission is manually set to allow Beta STATE:CONF reporting between A6_REP (SSD) and B_ESUTI"""

    # Test CB SSD deal Reporting for ESMA
    @gen_curried_tests(case=CBSSDcases)
    def testCBSSD(self, case):
        """Test CB single sided deals of NonMember-CB and CB-CCP"""
        path = '{{sample_trades/valid/swdml/4.2/SingleCurrencyInterestRateSwap/o_STUB_FLOAT_ONLY.xml.swdml.xml}}'

        tradetype, ssdbicA, bicB = case

        #self.receiver.bic, self.receiver_ss.bic = 'B_ESUTI', 'A6_REP'
        self.receiver.bic, self.receiver_ss.bic = bicB, ssdbicA
        self.setRCP(self.receiver, self.receiver_ss)
        with SetDFData(self, everyESMA='Yes if ESMA'):
            # only ESMA is required
            self.DFINFO.swReportingRegimeInformation.swObligatoryReporting = False
            del self.receiver.pd.swDFReporting.swRegulatoryReportable
            del self.receiver_ss.pd.swDFReporting.swRegulatoryReportable
            # Add CB SSD attr and set manualconfirm as true
            setCBSSDTag = lambda swdml: self.makeCBSSDTagFn(swdml, tradetype)

            # Submit with OPV/OPC unset: We expect RT NEW TRADE only
            deal = CompleteDirectDeal(self.receiver, self.receiver_ss, path, **self.extArgs({'override':setCBSSDTag}))
            # MWDEV-40348 check we can actually the get the SWDML of this trade without validation errors
            swdml42 = self.receiver.DealGetSWDML(swig_pyapi.SWDML_4_2, deal['sender'])
            swdml30 = self.receiver.DealGetSWDML(swig_pyapi.SWDML_3_0, deal['sender'])
            # !! not for BETA triggering, otherwise it will trigger some canceling report
            # Uni-amend to set OPC - we expect another RT NEW TRADE and a CONF NEW TRADE
            if tradetype == 'NonMember-CB':
                deal['sender'] = self.receiver.DealUpdate(deal['sender'], SinkUpdate(swPrivateData(swOffPlatformConfirmationType='Electronic')))
                conf = ['NTR']
                beta = []
            else:
                conf = []
                beta = ['NTR']
            # Uni-amend to set OPV - we expect another RT|CONF NEW TRADE and a PET NEW TRADE
            #deal['sender'] = self.receiver.DealUpdate(deal['sender'], SinkUpdate(swPrivateData(swOffPlatformVerificationType='Electronic')))

            self.assertESMAReportingState(self.receiver, deal['dealId'], [], 'STATE:PTC')
            self.assertESMAReportingState(self.receiver, deal['dealId'], [], 'STATE:PTC', leFilter=self.receiver_ss.bic)
            self.assertESMAReportingState(self.receiver, deal['dealId'], conf, 'STATE:CONF')
            self.assertESMAReportingState(self.receiver, deal['dealId'], conf, 'STATE:CONF', leFilter=self.receiver_ss.bic, skipNotifications=True)
            self.assertESMAReportingState(self.receiver, deal['dealId'], beta, 'STATE:CONF', facets=['Beta'], skipNotifications=True)
            self.assertESMAReportingState(self.receiver, deal['dealId'], beta, 'STATE:CONF', facets=['Beta'], skipNotifications=True, leFilter=self.receiver_ss.bic)


if __name__ == "__main__":
    RunTestsIfEnabled()
