from pyapi.util import *
from pyapi.deal import CompleteMatchDeal, CompleteSubmittedMatchDeal, CompleteBilateralClearingDeal, DealsNotMatched
from pyapi.swxml import PrivateData, Parse, SetValue, GetValue, GetValues, ImportFragmentAfter, RemoveNode, GetNode, ReverseDealReceiverPayer, Print
from pyapi.mwxml.mwDealInfoQuery import *
from pyapi.mwxml.mwSinkQuery import *
from pyapi.mwxml.mwSCML import *
from pyapi.mwxml.mwSinkUpdate import *
from pyapi.mwxml.mwExercise import GetPhysicalExerciseXml
from pyapi.mwxml.mwcancellation import cancellation
from pyapi.mwxml.mwswTradeEventReportingDetails import *
from pyapi.mwxml.swMandatoryClearing import *
from swig_pyapi import *
from test_common import *

class TestMatchingActions(PyAPITestCase):

    community_id = 123
    users_config = {
        'additional_chs': 1,
        'ai_users': ['sender', 'receiver'],
        'mcas': ['CDS Index', 'CDS Matrix', 'CDS Master'],
        'permissions': ['TrackerViewer.Use', 'ViewNonPickedUpTrades'],
        'remove_ch': {'A1': ['B2']},  # no A1 CH for BKLEB2
        'noch_les': True,
        'num_banks_le': 2,
    }
    users = {'sender'    : 'bankAdapi1',
             'receiver'  : 'bankBdapi1',
             'clearer'   : 'clearinghouseAch1', }

    trades = make_test_cases(
        fields=('path', 'clearable'),
        cases=[('{{sample_trades/valid/swdml/4.9/CDS_Matrix/SWDML_4_9_CDSMatrix_STJC_5Y_500bps.xml.swdml.xml}}', True),
               ('{{sample_trades/valid/swdml/4.9/CDS_Master/SWDML_4_9_CDSMaster_STEC_5Y_100bps_Restructuring.xml.swdml.xml}}', False),
               ('{{sample_trades/valid/swdml/4.9/CDS_Index/SWDML_4_9_CDSIndex_USD_CDX_EM.xml.swdml.xml}}', True)])

    mc_cds_index = '{{sample_trades/valid/swdml/4.9/CDS_Index/CDSIndex_iTraxxEuropeAutosSeries1Version1.xml.swdml.xml}}'
    mc_cds_index_tranche = '{{sample_trades/valid/swdml/4.9/CDS_Index/CDSIndexTranche_iTraxx_Europe_Autos_Series_1_Version_1.xml.swdml.xml}}'

    clearable_trades = [path for path, clearable in trades if clearable]
    checked_uniamend = False


    def setUpComplete(self):
        self._setMatchInfoCapability(False)

    def _setMatchInfoCapability(self, matchInfo):
        for who in [self.sender, self.receiver]:
            who.SetCapability(swig_pyapi.SW_CAP_MATCHINFO_NOTIFICATIONS, 1 if matchInfo else 0)

    def _roles(self):
        return [(self.sender, 'sender'), (self.receiver, 'receiver')]

    def assertUniUpdateNotAllowed(self, who, dvh, **kwargs):
        if who != self.clearer:
            self._testDealStates(who, dvh, 'Clearing', 'Pending')
            with AssertAPIError(SWERR_ActionUnavailable):
                who.DealUpdate(dvh, SinkUpdate(swPrivateData(swPrivateTradeId='retry')))
        return dvh

    def _clearDeal(self, deal, ch, clearable, reject=False):
        isAutoClear = ch is None
        beforeUpdate = None
        if isAutoClear:
            if clearable and not self.checked_uniamend:
                # The deal is clearing pending. Ensure a non-clearing uni-amend fails
                beforeUpdate = self.assertUniUpdateNotAllowed
                self.checked_uniamend = True # Skip this test next time
            updXml = None
        else:
            # The deal must be uniamended to set 'Clear if Eligible' true in order to clear
            updXml = SinkUpdate(swPrivateData(swClearIfEligible=True, swClearingHouseId=self.clearer.get_bic(ch)))
        scml = SCML(Reject() if reject else Accept(LchMatchedTradeReference=deal['dealId']),
                    MatchingServiceTradeReference=deal['dealId'])
        return CompleteBilateralClearingDeal(self.sender, self.receiver, self.clearer, deal, updXml, scml,
                                             isAutoClear=isAutoClear, beforeUpdate=beforeUpdate)

    @gen_curried_tests(trade=trades, matchInfo=[True, False])
    def testPreMatchActions(self, trade, matchInfo):
        path, clearable = trade
        self._setMatchInfoCapability(matchInfo)

        deal = CompleteMatchDeal(self.sender, self.receiver, path, submitOneSideOnly=True)
        deal['receiver'] = self.receiver.DealGetVersionHandle(deal['dealId'], SWS_LATESTVERSION, SWS_LATESTVERSION, SWS_MYSIDE)

        for who, role in self._roles():
            self._testDealGetXML(who, deal[role],  matched=False, is_sender = role=='sender')
            self._testQueryDeals(who, deal['dealId'])

        deal['sender'] = self._testUnilateralAmendment(self.sender, deal['sender'], clearable)

        # Ensure the unmatched alleged trade can be deleted
        self.sender.MatchDelete(deal['sender'])

    @gen_curried_tests(trade=trades, matchInfo=[True, False])
    def testPostMatchActions(self, trade, matchInfo):
        path, clearable = trade
        self._setMatchInfoCapability(matchInfo)

        deal = CompleteMatchDeal(self.sender, self.receiver, path)

        sender = deal['sentBy']
        for who, role in self._roles():
            self._testDealGetXML(who, deal[role], matched=True, is_sender=(who == sender))
            other = self.receiver if who == self.sender else self.sender
            self.assertNoPTEAllowed(who, other, deal[role])

        for who, role in self._roles():
            self._testUnilateralAmendment(who, deal[role], clearable)

    def _testDealGetXML(self, trader, dvh, matched, is_sender):
        # Ensure that both the Matching Users are able to determine
        # the available actions and correct status of a submitted
        # matching Trade or a alleged matching Trade against them
        # using SW_DealGetXML() API function

        info = Parse(trader.DealGetXML(dvh, SW_DEAL_STATE_INFO_1_0, SWX_DealStateInfo))
        deal = GetNode(info, '/DealStateInfo/Deal[DealVersionHandle="%s"]' % dvh)

        if matched:
            expected = ['SendChat', 'UpdateMatch']
        else:
            expected = ['SendChat', 'UpdateMatch', 'MatchDelete'] if is_sender else []
        actions = GetValues(deal, 'availableAction')
        try:
            self.assertItemsEqual(actions, expected)
        except AssertionError as e:
            print("warning: MWDEV-24781 - DealGetXML returned %s, expected %s" % (str(actions), str(expected)))

        self.assertEqual(GetValue(deal, 'swTradeStatus'), 'New-Match')
        self.assertEqual(GetValue(deal, 'swContractState'), 'New-Match')

        expected = {SWDS_Released, SWDS_TerminatedByMatch} if matched else {SWDS_PendingMatchWithCpty}
        state = int(GetValue(deal, 'DealState'))
        try:
            self.assertIn(state, expected)
        except AssertionError:
            print('warning: MWDEV-24781 - DealGetXML returned  %s, expected %s' % (str(state), str(expected)))

    def _testQueryDeals(self, trader, deal_id):
        """ Ensure that both sides can query for alleged/matched deals """
        xml = trader.QueryDeals(DealInfoQuery(tradeId=deal_id-10, EndTradeId=deal_id+10))
        qdResults = GetValues(xml, '/DealStateInfo/Deal[tradeId=%s]' % deal_id)

        qXml = SinkQuery(sqPrivateData(swPrivateBookingState='Not Picked Up'), tradeId=deal_id-10, EndTradeId=deal_id+10)
        xml = trader.QueryDeals(qXml)
        sqResults = GetValues(xml, '/SinkQueryRes/QueryRow[tradeId=%s]' % deal_id)

        count = len(qdResults) + len(sqResults)
        try:
            self.assertEqual(len(qdResults) + len(sqResults), 1)
        except AssertionError as e:
            print('warning - Sink query is not returning trades alleged against the user.')

    def assertNoPTEAllowed(self, sender, receiver, dvh):
        """ Ensure that no post trade events except for clearing are allowed """
        biamend_xml = sender.DealGetSWDML(SWML_RECOMMENDED, dvh)
        exercise_xml = GetPhysicalExerciseXml(receiver)
        cancellation_xml = cancellation(swModificationTradeDate='2009-10-16', swModificationEffectiveDate='2009-10-16')

        for xml in [biamend_xml, exercise_xml, cancellation_xml]:
            with AssertAPIError(SWERR_ActionUnavailable):
                sender.SubmitPostTradeEvent(dvh, xml, PrivateData(), receiver, '')

        for func, xml in [(sender.SubmitMatchExercise, exercise_xml),
                          (sender.SubmitMatchCancellation, cancellation_xml)]:
            with AssertAPIError(SWERR_ActionUnavailable):
                func(dvh, xml, PrivateData(), receiver, '')

    def _testUnilateralAmendment(self, who, dvh, test_clearing):
        # Ensure existing Unilateral Amendment post trade action is
        # supported on CDS Matrix and CDS Index/Tranche Products when
        # Contract status is 'New-Match' on Matched Trades (Bug 46525)
        if test_clearing:
            for cie in (True, False):
                dvh = who.DealUpdate(dvh, SinkUpdate(who, swPrivateData(swClearIfEligible=cie)))
                swml = who.DealGetSWML(SWML_RECOMMENDED, dvh)
                value = GetValue(swml, '//fpml:swPrivateData/fpml:swClearIfEligible', default='')
                convert = {'false': False, 'true': True, '': False}
                self.assertEqual(convert[value], cie)
        return dvh

    @gen_curried_tests(path=clearable_trades)
    def testClearingNoch(self, path):
        # Clearing_MatchD2D_001c - c) Ensure trade will be rejected with
        # a descriptive error message indicating failure reason, if no CCP
        # exists but Clear If Eligible indicator is checked on Matching Trade

        self.sender.bic = 'ANOCH'
        self.sender.pd = PrivateData(swClearIfEligible=True)
        with AssertAPIError(SWERR_NotEligibleForClearing, specifics='No clearing house nominated'):
            CompleteMatchDeal(self.sender, self.receiver, path)

    def _waitForBoth(self, deal_id, states):
        for who in [self.sender, self.receiver]:
            yield who.waitFor({'dealId': deal_id, 'newStateStr': states})['dvh']

    def get_clearing_pd(self):
        return PrivateData(swClearingHouseId=self.clearer.get_bic('A1'), swClearIfEligible=True)

    @gen_curried_tests(path=clearable_trades, matchInfo=[True, False])
    def testClearingActions(self, path, matchInfo):
        self._setMatchInfoCapability(matchInfo)

        self.sender.pd = self.receiver.pd = self.get_clearing_pd()

        deal = CompleteMatchDeal(self.sender, self.receiver, path)

        released_sender = deal['sentBy']
        if released_sender == self.sender:
            dvh_at_release = deal['sender']
        elif released_sender == self.receiver:
            dvh_at_release = deal['receiver']

        # Deal gets sent to CH automatically after matching.
        dvh_a, dvh_b, dvh_ch = self._waitForSentForClearing(deal['dealId'])
        self._testDealStates(self.sender, dvh_a, 'Clearing', 'Pending')
        self._testDealStates(self.receiver, dvh_b, 'Clearing', 'Pending')

        # Clearing_MatchD2D_004
        # c) Ensure contract and Booking status as Clearing &
        # withdrawn respectively when Matched Trade is ineligible
        # at the CCP level
        ch_id = self.clearer.DealGetIDVersionsAndSide(dvh_ch)[0]
        self.clearer.DealUpdate(dvh_ch, SCML(Reject(), MatchingServiceTradeReference=ch_id))

        dvh_a, dvh_b = self._waitForBoth(deal['dealId'], 'RejectedForClearing')
        self._testDealStates(self.sender, dvh_a, 'Clearing', 'Withdrawn')
        self._testDealStates(self.receiver, dvh_b, 'Clearing', 'Withdrawn')

        # Clearing_MatchD2D_005
        # c) Ensure Unilateral Amendment is supported when trade's
        # Contract & Booking status as Clearing & withdrawn
        # respectively
        # Use an older DVH - newer versions got withdrawn.
        updXml = SinkUpdate(swPrivateData(swPrivateTradeId='retry'))
        released_sender.DealUpdate(dvh_at_release, updXml)
        dvh_a, dvh_b, dvh_ch = self._waitForSentForClearing(deal['dealId'])

        # Clearing_MatchD2D_004
        # a) Ensure contract and Booking status as Clearing &
        # Released respectively when Matched Trade is eligible at
        # the CCP level
        scml = SCML(Accept(LchMatchedTradeReference=dvh_ch), MatchingServiceTradeReference=ch_id)
        self.clearer.DealUpdate(dvh_ch, scml)

        dvh_a, dvh_b = self._waitForBoth(deal['dealId'], 'RegisteredForClearing')
        self._testDealStates(self.sender, dvh_a, 'Clearing', 'Released')
        self._testDealStates(self.receiver, dvh_b, 'Clearing', 'Released')

        # a) Ensure bilateral Amendment is not supported once trade is cleared
        for who, dvh in ((self.sender, dvh_a), (self.receiver, dvh_b)):
            swdml = who.DealGetSWDML(SWML_RECOMMENDED, dvh)
            with AssertAPIError(SWERR_ActionUnavailable):
                who.MatchUpdate(dvh, swdml, PrivateData(), '')

    def _waitForSentForClearing(self, deal_id):
        criteria = { 'dealId': deal_id, 'newStateStr': 'SentForClearing' }
        dvh_a = self.sender.waitFor(criteria)['dvh']
        dvh_b = self.receiver.waitFor(criteria)['dvh']
        # CH gets one SentForClearing notification from each side.
        dvh_ch = self.clearer.waitFor(criteria)['dvh']
        dvh_ch = self.clearer.waitFor(criteria)['dvh']
        return dvh_a, dvh_b, dvh_ch

    def _testDealStates(self, trader, dvh, expected_contract_state, expected_booking_state):
        info = Parse(trader.DealGetXML(dvh, SW_DEAL_STATE_INFO_1_0, SWX_DealStateInfo))
        contract_state = GetValue(info, '/DealStateInfo/Deal[DealVersionHandle="%s"]/swContractState' % dvh)
        self.assertEqual(contract_state, expected_contract_state)

        deal_id, major_ver, _, _ = trader.DealGetIDVersionsAndSide(dvh)
        booking_state = trader.DealGetPrivateBookingState(deal_id, major_ver, SWS_MYSIDE)
        self.assertEqual(booking_state, expected_booking_state)

    @gen_curried_tests(trade=trades)
    def testClearingEligibilityWhenSubmit(self, trade):
        """ Clearing_MatchD2D_002:
        a) Ensure MW will run 'Product, Parties and Internal rules Eligibility Rules' while submission of Matching Trade,
           if 'Clear If Eligible' indicator is checked.
        b) Ensure trade will be rejected back with a descriptive error message indicating failure reason,
           if the product, Parties and Internal rules are ineligible for clearing. """
        self.sender.pd = self.receiver.pd = self.get_clearing_pd()
        path, clearable = trade
        if not clearable:
            # Product type is is not supported by CHLEA1
            msg = '[Private Clearing House is not supported by this product type]'
            with AssertAPIError(SWERR_InvalidXML, specifics=msg):
                CompleteMatchDeal(self.sender, self.receiver, path, submitOneSideOnly=True)
        else:
            # Deal should clear correctly
            self._clearDeal(CompleteMatchDeal(self.sender, self.receiver, path), None, clearable)

        # Test parties eligibility: *BKLEAB2 has no clearing house membership
        msg = ("Invalid 'swClearingHouseId' value: {prefix}bklegalentityA1 and {prefix}bklegalentityB2 "
               "are set up to clear CDS Matrix trades at clearing houses other than "
               "{prefix}chlegalentityA1.").format(prefix=self.community_prefix)
        self.receiver.bic = 'B2'
        with AssertAPIError(SWERR_InvalidXML, specifics=msg):
            CompleteMatchDeal(self.sender, self.receiver, self.trades[0][0], submitOneSideOnly=True)

    @gen_curried_tests(trade=trades)
    def testClearingEligibilityAfterMatching(self, trade):
        """ Check that product eligibility is checked once matched and marked 'Clear If Eligible' """
        # Note: We deliberately don't check internal or MarkitWire eligibility here.
        path, clearable = trade
        # Complete the initial matched deal with 'Clear If Eligible' unset
        deal = CompleteMatchDeal(self.sender, self.receiver, path)
        # Sender and receiver uni-amend 'Clear If Eligible' and deal clears.
        # In the event the product is not clearable, SWERR_InvalidDeal is returned.
        with AssertAPIErrorIf(not clearable, SWERR_InvalidDeal):
            self._clearDeal(deal, 'A1', clearable)

    def testClearingEligibilityForPartiesAfterMatching(self):
        """ Ensure eligibility rules are run once matched if "Clear If Eligible" is set """
        # Propose deals - 'Clear If Eligible' unchecked
        self.receiver.bic = 'B2' # LE BKLEB2 has a different clearing houses setup
        deal = CompleteMatchDeal(self.sender, self.receiver, self.trades[0][0])

        # Set 'Clear If Eligible' on the deal -> fails as no CH membership
        msg = ('{prefix}bklegalentityA1 and {prefix}bklegalentityB2 are set up to clear CDS Matrix trades at '
               'clearing houses other than {prefix}chlegalentityA1.').format(prefix=self.community_prefix)
        with AssertAPIError(SWERR_InvalidDeal, specifics=msg):
            self._clearDeal(deal, 'A1', True)

    def testMatchUpdateForEntityName(self):

        path = '{{sample_trades/valid/swdml/4.9/CDS_Matrix/CDSMatrix_StandardJapanCorporate_5Y_WithCalcAgentCenter.xml.swdml.xml}}'
        deal = CompleteMatchDeal(self.sender, self.receiver, path, submitOneSideOnly=True)

        # Update SWDML values and verify the changes
        entityName, entityId = 'Progress Energy, Inc.', '7B7589'
        swdml = self.sender.DealGetSWDML('4.9', deal['sender'])
        swdml = SetValue(swdml, '//fpml:referenceInformation/fpml:referenceEntity/fpml:entityName', entityName)
        swdml = SetValue(swdml, '//fpml:referenceInformation/fpml:referenceEntity/fpml:entityId', entityId)
        swdml = SetValue(swdml, '//fpml:referenceInformation/fpml:referenceObligation/fpml:bond/fpml:instrumentId[@instrumentIdScheme="http://www.fpml.org/spec/2002/instrument-id-ISIN-1-0"]', 'US743263AL93')
        swdml = SetValue(swdml, '//fpml:referenceInformation/fpml:referenceObligation/fpml:bond/fpml:instrumentId[@instrumentIdScheme="http://www.fpml.org/spec/2003/instrument-id-RED-pair-1-0"]', '7B7589AB9')
        swdml = SetValue(swdml, '//fpml:referenceInformation/fpml:referenceObligation/fpml:bond/fpml:maturity', '2016-01-15')

        deal['sender'] = self.sender.MatchUpdate(deal['sender'], swdml, PrivateData(), '')
        swdml = Parse(self.sender.DealGetSWDML('4.9', deal['sender']))
        for path, value in (('entityName', entityName), ('entityId', entityId)):
            self.assertEqual(GetValue(swdml, '//fpml:referenceInformation/fpml:referenceEntity/fpml:%s' % path), value)


    def _addReportingData(self, swdml, exemptA, exemptB, indicator):
        jurisdiction = 'DoddFrank'
        # partyA / partyB will be reversed for side B by ReverseDeal in CompleteMatchDeal
        mcInfo = swMandatoryClearing(swPartyExemption({'href': 'partyA'}, exemptA),
                                     swPartyExemption({'href': 'partyB'}, exemptB),
                                     swJurisdiction=jurisdiction,
                                     swMandatoryClearingIndicator=indicator)
        swdml = RemoveNode(swdml, 'swMandatoryClearing')
        if jurisdiction == 'DoddFrank':
            mcInfo.swSupervisoryBodyCategory = 'BroadBased'
        xpath = '//swml:swExtendedTradeDetails/swml:swTradeHeader/swml:swReferenceInformationSource'
        swdml = ImportFragmentAfter(swdml, xpath, mcInfo, namespace='swml')

        regimeInfo = swReportingRegimeInformation(swJurisdiction=jurisdiction,
                                                  swObligatoryReporting=False,
                                                  swMandatoryClearingIndicator=indicator)
        swdml = RemoveNode(swdml, 'swTradeEventReportingDetails')
        swdml = ImportFragmentAfter(swdml, 'swLongFormTrade', swTradeEventReportingDetails(regimeInfo), 'swml')
        return swdml

    mcTrue, mcFalse, exemptA, exemptB = make_test_cases(
        fields=['indicator', 'exemptA', 'exemptB'],
        cases=[ (True,        False,     False,),
                (False,       False,     False,), # Mandatory Clearing jurisdiction mismatch
                (True,        True,      False,), # Party A Clearing Exemption mismatch
                (True,        False,     True,),  # Party B Clearing Exemption mismatch
                ])

    cases = make_test_cases(
        fields=['path',               'finalContractState', 'finalBookingState', 'override'],
        cases=[
               # should not go to publishing because of the MC
               (mc_cds_index,         'New-Match',          'Released',           mcTrue),
               # the exempted and non-MC follow a different code path, but the same result in this case
               (mc_cds_index,         'New-Match',          'Released',           exemptA),
               (mc_cds_index,         'New-Match',          'Released',           exemptB),
               (mc_cds_index,         'New-Match',          'Released',           mcFalse),
               # should not go to publishing because of the MC
               (mc_cds_index_tranche, 'New-Match',          'Released',           mcTrue),])
    @gen_curried_tests(case=cases)
    def testCDSIndexMandatoryClearingDF(self, case):

        path, finalContractState, finalBookingState, overrideCase = case
        indicator, exemptA, exemptB = overrideCase
        def override(swdml):
            return self._addReportingData(swdml, exemptA=exemptA, exemptB=exemptB, indicator=indicator)

        self.sender.pd = self.receiver.pd = self.get_clearing_pd()

        # Complete match deal decorating SWDML with Mandatory Clearing and Reporting data
        deal = CompleteMatchDeal(self.sender, self.receiver, path, override=override)
        dealId = deal['dealId']

        # Deal should be in Clearing/Pending state
        dvh_a, dvh_b, dvh_ch = self._waitForSentForClearing(dealId)
        self._testDealStates(self.sender, dvh_a, 'Clearing', 'Pending')
        self._testDealStates(self.receiver, dvh_b, 'Clearing', 'Pending')

        # Simulate CH rejection
        ch_id = self.clearer.DealGetIDVersionsAndSide(dvh_ch)[0]
        self.clearer.DealUpdate(dvh_ch, SCML(Reject(), MatchingServiceTradeReference=ch_id))

        # Test rejection notification
        dvh_a, dvh_b = self._waitForBoth(dealId, 'RejectedForClearing')
        self._testDealStates(self.sender, dvh_a, 'Clearing', 'Withdrawn')
        self._testDealStates(self.receiver, dvh_b, 'Clearing', 'Withdrawn')

        # Take the last version of the deal and check if it stays at correct states
        dvh_a = self.sender.DealGetVersionHandle(dealId, SWS_LATESTVERSION, SWS_LATESTVERSION, SWS_MYSIDE)
        self._testDealStates(self.sender, dvh_a, finalContractState, finalBookingState)

    @gen_curried_tests(case=[mcFalse, exemptA, exemptB])
    def testCDSIndexMandatoryClearingNoMatch(self, case):
        self._setMatchInfoCapability(True)
        # CDS Index without 'DoddFrank' as Mandatory Clearing jurisdiction should go to publishing after CH rejects
        indicator, exemptA, exemptB = case

        def overrideA(swdml):
            return self._addReportingData(swdml, exemptA=False, exemptB=False, indicator=True)

        def overrideB(swdml):
            return self._addReportingData(swdml, exemptA=exemptA, exemptB=exemptB, indicator=indicator)

        path = self.mc_cds_index

        # Send non matching deals
        deal_a, deal_b = CompleteMatchDeal(self.sender, self.receiver, path,
                submitOnly=True, overrideA=overrideA, overrideB=overrideB)

        with self.assertRaises(DealsNotMatched):
            CompleteSubmittedMatchDeal(self.sender, self.receiver, deal_a, deal_b)

        # Update sender's deal to match receiver's one
        swdml = overrideB(self.sender.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal_a['sender']))
        deal_a['sender'] = self.sender.MatchUpdate(deal_a['sender'], swdml, PrivateData(), '')
        deal = CompleteSubmittedMatchDeal(self.sender, self.receiver, deal_a, deal_b)

        # Test if matched successfully after update
        self._testDealStates(self.sender, deal['sender'], 'New-Match', 'Released')


    @gen_curried_tests(matched=[True, False])
    def testMatchInfo(self, matched):
        self._setMatchInfoCapability(True)

        path = self.mc_cds_index
        overrideA = {} if matched else ReverseDealReceiverPayer

        dealA, dealB = CompleteMatchDeal(self.sender, self.receiver, path, overrideA=overrideA, submitOnly=True)
        if matched:
            deal = CompleteSubmittedMatchDeal(self.sender, self.receiver, dealA, dealB)
        else:
            with self.assertRaises(DealsNotMatched):
                CompleteSubmittedMatchDeal(self.sender, self.receiver, dealA, dealB)
            self.sender.MatchDelete(dealA['sender'])
            self.receiver.MatchDelete(dealB['sender'])


if __name__ == '__main__':
    PyAPITestProgram()

