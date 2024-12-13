"""API test script for rates DTCC GTR reporting eligibility."""

from rates_gtr import *
from pyapi.swxml import Parse, GetValue, GetNode, GetNodes, SetValue, AddOutsideNovationXML, ReverseDealReceiverPayer
from pyapi.mwxml.mwcancellation import cancellation
from pyapi.mwxml.mwExercise import GetPhysicalExerciseXml, swaptionExerciseReportingDetails, swUniqueTransactionId
from pyapi.mwxml.mwadditionalPayment import MakeAdditionalPayment
from pyapi.mwxml.mwcancellationFee import MakeCancellationFee
from pyapi.deal import CompleteSwaptionExercise, CompleteSwaptionCashExercise, CompleteUnderlyingDeal, CompleteSubmittedDeal
from test_common import disabled

from lxml.builder import E
from datetime import date

cases = make_test_cases(
    fields=[  'Sender', 'Receiver', 'isReported' ],
    cases=[ ( 'A_REP',  'B_REP',     True  ), # NB: Must be first case
            ( 'A_REP',  'B1',        False ),
            ( 'A_REP',  'B_MASK',    True  ),
            ( 'A1',     'B1',        False ),
            ( 'A_MASK', 'B_MASK',    False ),
            ( 'A1',     'B_REP',     False ),
            ( 'A1',     'B_MASK',    False ),
            ( 'A_MASK', 'B_REP',     True  ),
            ( 'A_MASK', 'B1',        False ) ])

exercise_cases = make_test_cases(
    fields=[  'Sender', 'Receiver', 'isReported' ],
    cases=[ ( 'A_REP',  'B_REP',     True  ), # NB: Must be first case
            ( 'A_REP',  'B1',        False ),
            ( 'A_REP',  'B_MASK',    True  ),
            ( 'A1',     'B1',        False ),
            ( 'A_MASK', 'B_MASK',    False ),
          # ( 'A1',     'B_REP',     False ), # MWDEV-32524, cover with separate test
            ( 'A1',     'B_MASK',    False ),
          # ( 'A_MASK', 'B_REP',     True  ), # MWDEV-32524, cover with separate test
            ( 'A_MASK', 'B1',        False ) ])


# FIXME: We need C1 (non-reporting) to fill out the cases
# FIXME: _REP manually set up in admin with CCP Leg = 'Yes if ESMA' which controls reporting of beta and gamma trades for ESMA,
# and LEA1 hardcoded for CH LE which has no CCP Leg preference set.
clearing_cases=[
            ( 'A_REP',  'B_REP',   'A_REP',  True,       True,        True  ),
            ( 'A_REP',  'B1',      'A_REP',  False,      True,        False ),
            ( 'A_REP',  'B_REP',   'LEA1',   False,      False,       False ) ]
if not ASSUME_SYMMETRIC:
    clearing_cases += [
            ( 'A1',     'B_REP',   'A_REP',  False,      False,       True  ),
            ( 'A1',     'B1',      'A_REP',  False,      False,       False ),
            ( 'A1',     'B1',      'LEA1',   False,      False,       False ) ]
clearing_cases = make_test_cases(
    fields=[  'Sender', 'Receiver','CH',    'Reported', 'ReportSCH', 'ReportRCH' ],
    cases=clearing_cases)


internal_cases = make_test_cases(
    fields=[   'Sender', 'Receiver', 'ODRF',     'DF_RT',    'DF_CONF' ],
    # DF Note: The trade SWDML sets 'DF Jurisdiction' to true, so PET/CONF always report.
    # Needs better test cases - got RT supression working by not always setting 'PF' flag in private data.
    # (ie. pfe=None below.  In this case P43Internal flag defaults PF flag to false and no RTs are sent.)
    cases = [ ( 'B_REP',  'B1',       False,      False,      True ),
              ( 'B_REP',  'B_MASK',   False,      False,      True ),  # B_MASK/B_REP has P45Internal = FALSE. ie. reports PET/CONF/STATE
              ( 'B_MASK', 'B_MASK',   False,      False,      True ),  # FIXME: You really shouldn't be able to do this
              ( 'B1',     'B_REP',    False,      False,      True ),
              ( 'B1',     'B_MASK',   False,      True,       True ),  # B1/B_MASK has P43Internal = FALSE. ie. reports RT
              ( 'B_MASK', 'B_REP',    False,      False,      True ),  # B_MASK/B_REP has P45Internal = FALSE. ie. reports PET/CONF/STATE
              ( 'B_MASK', 'B1',       False,      True,       True ),  # B1/B_MASK has P43Internal = FALSE. ie. reports RT
              # FIXME: Need to get the following test case working, for LEs in different participants which
              # have declared themselves to be sufficiently related that for DF reporting purposes they are
              # considered 'internal'.  Having SWAdmin issues atm so will come back to this case later.
            # ( 'B_MASK', 'C2',       True,         False,        False ) ]  # C2/B_MASK has P43Internal and P45Internal = TRUE.  ie. does not report DF
              ])

block_cases = make_test_cases(
    fields=[  'Sender', 'Receiver', 'isReported' ],
    cases=[ ( 'ABLOCK', 'B_REP',     False ),
            ( 'ABLOCK', 'B_MASK',    False ),
            ( 'ABLOCK', 'B1',        False ) ])

esma_exercise_cases = make_test_cases(
    fields=[  'Sender', 'Receiver', 'isReported' ],
    cases=[ ( 'A_ESUTI',  'B_REP', True  ),
            ( 'A_REP',  'B_REP', True ),
            ( 'A_ESRS', 'B_ESUTI', False ),
            ( 'A1',     'B_ESUTI', False )])

jfsa_exercise_cases = make_test_cases(
    fields=[  'Sender', 'Receiver', 'isReported' ],
    cases=[ ( 'A_JFUTI',  'B_REP', True  ),
            ( 'A_REP',  'B_REP', True ),
            ( 'A_JFRS', 'B_JFUTI', False ),
            ( 'A1',     'B_JFUTI', False )])

class TestRatesGTR_7(RatesReportingBase):

    # watch out if changing the id, some static data was manually added for clearing_cases.
    community_id = 128
    users_config = {
        'participant_attributes': {'GTRReportable': 'T', 'AllowsActionOnClearedTrade': 'Both'},
        'permissions': ['Clear', 'Trade.Exercise', 'Trade.OutsideNovate', 'OneStepPhysicalExercise', 'ReportingAll.Edit.ClearingFields'],
        'reporting_les': True,
    }
    users = { 'sender'      : 'bankAdapi1',
              'receiver_ss' : 'singlesidedAssu1',
              'receiver'    : 'bankBdapi1',
              'receiver2'   : 'bankBdapi2',
              'incoming'    : 'bankCdapi1',
              'clearer'     : 'clearinghouseAch1' }


    @gen_curried_tests(case=cases, amendCase=cases)
    def testAmend(self, case, amendCase):
        """Test amendment (Restructure) for all LE combinations"""
        path = rates_deals[0]

        # Create a payment so that we can check that amendments generate payment info in the reporting fpml
        pmt = MakeAdditionalPayment(56900, 'USD', '2010-09-09', ['GBLO','USNY'], 'MODFOLLOWING', 'UnclassifiedFee')

        self.sender.bic, self.receiver.bic, isReported = case
        self.setRCP(self.sender, self.receiver)

        # Bilateral amendment.
        # Amendment of LE's/Amendment of economics (when case == amendCase)
        self.sender.bic, self.receiver.bic, _ = case
        self.setRCP(self.sender, self.receiver)
        with SetDFData(self, every='Yes if RCP'):
            deal = CompleteDirectDeal(self.sender, self.receiver, path, **self.fnArgs())

            for who in (self.sender, self.receiver):
                who.expected = 'S' if isReported and who.isVisible() else ''
                who.df_expected = {rt: ['NTR'] if who.reporting and rt != 'STATE' else []
                                   for rt in ['RT', 'PET', 'CONF', 'STATE']}
            original_rcp = self.sender if self.sender.reporting else self.receiver if self.receiver.reporting else ''

        self.sender.bic, self.receiver.bic, amendIsReported = amendCase
        self.setRCP(self.sender, self.receiver)

        with SetDFData(self, every='Yes if RCP'):
            def override(swdml):
                return ImportFragmentAfter(swdml, '(//fpml:swapStream)[2]', str(pmt), namespace='fpml')
            deal = CompleteAmendment(self.sender, self.receiver, deal['sender'], path, **self.extArgs({'override': override}, makeId=False))

            # If the original deal was not reported, we send RT|STATE NEW AMEND
            # on submission, and STATE NEW AMEND at done.
            amend_rcp = self.sender if self.sender.reporting else self.receiver if self.receiver.reporting else ''
            for who in (self.sender, self.receiver):
                exp_exits = []
                if who.reporting:
                    who.df_expected['RT'].extend(['NAM'])
                if original_rcp != amend_rcp:
                    # If the RCP has changed and we reported originally, we send
                    # RT NEW CANCEL for any RTs sent if we are now not reportable,
                    # and STATE NEW EXIT for the original deal at done.
                    if original_rcp != '' and amend_rcp == '' and len(who.df_expected['RT']):
                        who.df_expected['RT'].extend(['CTR'])
                    if len(who.df_expected['CONF']) > 0:
                        who.df_expected['STATE'].extend(['NEX'])
                if who.reporting:
                    who.df_expected['STATE'].extend(['NAM','NAM'] if who == self.sender else ['NAM'])

            if amendIsReported:
                self.sender.expected += ('','S')[self.sender.isVisible()]
                self.receiver.expected += ('','S')[self.receiver.isVisible()]
            elif isReported:
                self.sender.bic, self.receiver.bic, _ = case
                self.sender.expected += ('','T')[self.sender.isVisible()]
                self.receiver.expected += ('','T')[self.receiver.isVisible()]

            # In DF, we expect the inital deal to be RT|PET|CONF NEW TRADE reported if eligible.
            # If amended, we expect RT|STATE NEW AMEND at pending and STATE NEW AMEND on done.
            for who, idx in ((self.sender, 0), (self.receiver, 1)):
                self.assertReportingState(who, deal['dealId'], self.getReportSequence(who.expected), GTR)
                for rt in ('RT','PET','CONF', 'STATE'):
                    leFilter = (self.community_prefix+'BK'+case[idx], self.community_prefix+'BK'+amendCase[idx])
                    self.assertDFReportingState(who, deal['dealId'], who.df_expected[rt], rt, leFilter)

    def doPhysicalExercise(self, case, oneStep, venues=[DF]):
        """Perform a physical exercise and verify that the resulting swap reports correctly"""
        path = '{{sample_trades/valid/swdml/4.2/Swaption/o_SWAPTION_USD_BUY_PAYERS.xml.swdml.xml}}'

        xpathPPRI = "//swml:swPrivateTradeEventReportingDetails/swml:swPartyReportingRegimeInformation[swml:swJurisdiction='%s']"
        xpathPriorUTI = xpathPPRI + "/swml:swRelatedTradeId[swml:swRelationshipType='PriorUTI']"

        def getSwaptionExerciseReportingDetails(venues):
            peUSI = []
            for venue in venues:
                if venue == DF or (self.sender.isVisible() and not self.sender.isJFSAUTI() and not self.sender.isESMAUTI()):
                    peUSI.append(swaptionExerciseReportingDetails(swJurisdiction=venue.longName, swUniqueTransactionId=swUniqueTransactionId('101ABCDEFG', self._generateUSI())))
            return peUSI

        self.sender.bic, self.receiver.bic, isReported = case
        self.setRCP(self.sender, self.receiver)

        # Physical Exercise (one and two step)
        pExercise = GetPhysicalExerciseXml(self.sender, oneStep=oneStep)
        regulatoryReportable = None if DF in venues else False
        with SetDFData(self, every='Yes if RCP', regulatoryReportable=regulatoryReportable, everyESMA='Yes if ESMA', everyJFSA='Yes if JFSA'):
            deal = CompleteDirectDeal(self.sender, self.receiver, path, **self.fnArgs(addESMAUTI=ESMA in venues and not self.sender.isESMAUTI(), addJFSAUTI=JFSA in venues and not self.sender.isJFSAUTI(), venues=venues))

        with SetDFData(self, every='Yes if RCP', regulatoryReportable=regulatoryReportable, everyESMA='Yes if ESMA', everyJFSA='Yes if JFSA', pfe=False):
            # Give the swap a unique USI
            peUSI = getSwaptionExerciseReportingDetails(venues)
            pExercise.Swaption.swaptionExerciseType.physicalExercise.swaptionExerciseReportingDetails = peUSI
            deal = CompleteSwaptionExercise(self.sender, self.receiver, deal['sender'], pExercise)
            self.assertBilateralLEReportingState(self.sender, self.receiver, deal['dealId'], "S", isReported, GTR)
            if oneStep:
                # Wait for the auto affirmed/released swap
                n = self.receiver.waitFor({'productType': 'IRS', 'majorVer': 1,
                                            'contractState': 'New', 'newStateStr': 'Released',
                                            'linkId': deal['dealId']})
            else:
                # Create the underlying swap
                swdml = self.sender.DealGetUnderlyingDealSWDML(swig_pyapi.SWML_4_2, deal['sender'])
                self.sender.pd.swTradingBookId = self.sender.books[0]
                n = CompleteUnderlyingDeal(self.sender, self.receiver, deal['sender'], swdml)
                n['dvh'] = n['receiver']

           # Check the swap created by the exercise.
            self.assertBilateralLEReportingState(self.sender, self.receiver, n['dealId'], "S", isReported, GTR)
            # In DF, the swap is not price forming and so is not RT reported. We expect
            # PET|CONF NEW TRADE as per a normal direct deal though.
            if JFSA not in venues and ESMA not in venues: # don't test DF eligibility when doing JFSA swml exercise testing
                for who in (self.sender, self.receiver):
                    for rt in ('RT','STATE'):
                        self.assertDFReportingState(who, n['dealId'], [], rt)

                    self.assertDFReportingState(who, n['dealId'], ['NTR', 'NTR'] if who.reporting else [], 'PET') # extra PET - MWDEV-30898
                    self.assertDFReportingState(who, n['dealId'], ['NTR'] if who.reporting else [], 'CONF')

            self.assertESMAReportingState(self.sender, n['dealId'], ['NTR'] if self.sender.isVisible() else [], 'STATE:PTC')
            self.assertESMAReportingState(self.sender, n['dealId'], ['NTR'] if self.sender.isVisible() else [], 'STATE:CONF')
            self.assertESMAReportingState(self.receiver, n['dealId'], [] if self.receiver.isVisible() else [], 'STATE:PTC')
            self.assertESMAReportingState(self.receiver, n['dealId'], ['NTR'] if self.receiver.isVisible() else [], 'STATE:CONF')
            self.assertJFSAReportingState(self.sender, n['dealId'], ['NTR'] if self.sender.isVisible() else [], 'STATE:PTC')
            self.assertJFSAReportingState(self.sender, n['dealId'], ['NTR'] if self.sender.isVisible() else [], 'STATE:CONF')
            self.assertJFSAReportingState(self.receiver, n['dealId'], [] if self.receiver.isVisible() else [], 'STATE:PTC')
            self.assertJFSAReportingState(self.receiver, n['dealId'], ['NTR'] if self.receiver.isVisible() else [], 'STATE:CONF')

            # First time around, verify the underlying XML has the correct USI

            if case == cases[0] or DF not in venues:
                for i, venue in enumerate(venues):
                    for ver in (swig_pyapi.SWML_3_1, swig_pyapi.SWML_4_2):
                        swml = Parse(self.receiver.DealGetSWML(ver, n['dvh']))
                        if ESMA in venues:
                            esmaAutoGenerate = self.sender.isESMAUTI() or not self.sender.isVisible()
                            for k,v in (('swIssuer', ESMA_GLOBAL_UTI_NAMESPACE if esmaAutoGenerate else peUSI[i].swUniqueTransactionId.swIssuer),
                                    ('swTradeId', 'MARKITWIRE%d' % n['dealId'] if esmaAutoGenerate else peUSI[i].swUniqueTransactionId.swTradeId)):
                                self.assertEqual(GetValue(swml, ('//swml:swReportingRegimeInformation[swml:swJurisdiction="%s"]/swml:swUniqueTransactionId/fpml:'+k) % venue.longName), v)
                        if JFSA in venues:
                            jfsaAutoGenerate = self.sender.isJFSAUTI() or not self.sender.isVisible()
                            for k,v in (('swIssuer', JFSA_GLOBAL_UTI_NAMESPACE if jfsaAutoGenerate else peUSI[i].swUniqueTransactionId.swIssuer),
                                    ('swTradeId', 'MARKITWIRE%d' % n['dealId'] if jfsaAutoGenerate else peUSI[i].swUniqueTransactionId.swTradeId)):
                                self.assertEqual(GetValue(swml, ('//swml:swReportingRegimeInformation[swml:swJurisdiction="%s"]/swml:swUniqueTransactionId/fpml:'+k) % venue.longName), v)

                        if venue is not DF:
                            swapSWML = Parse(self.receiver.DealGetSWML(ver, deal['receiver']))
                            for k,v in (('swIssuer', GetValue(swml, xpathPPRI % venue.longName + '/swml:swRelatedTradeId[swml:swRelationshipType="PriorUTI"]/swml:swIssuer')),
                                    ('swTradeId', GetValue(swml, xpathPPRI % venue.longName + '/swml:swRelatedTradeId[swml:swRelationshipType="PriorUTI"]/swml:swTradeId'))):
                                self.assertEqual(GetValue(swapSWML, '//swml:swReportingRegimeInformation[swml:swJurisdiction="' + venue.longName + '"]/swml:swUniqueTransactionId/fpml:'+k), v)

            return deal, n

    @gen_curried_tests(case=exercise_cases, oneStep=[True, False])
    def testExercise(self, case, oneStep):
        """Test cash and physical exercise for all LE combinations"""
        path = '{{sample_trades/valid/swdml/4.2/Swaption/o_SWAPTION_USD_BUY_PAYERS.xml.swdml.xml}}'

        deal, n = self.doPhysicalExercise(case, oneStep)

        # Check the initial swaption
        # For DF, we expect the initial deal to be RT|PET|CONF reported.
        # The exercise action is not reported at all according to the spec.
        for who in (self.sender, self.receiver):
            for rt in ('RT','PET','CONF'):
                self.assertDFReportingState(who, deal['dealId'], ['NTR'] if who.reporting else [], rt)
            self.assertDFReportingState(who, deal['dealId'], [], 'STATE')

            for rt in ('STATE:PTC', 'STATE:CONF'):
                self.assertESMAReportingState(who, deal['dealId'], ['NTR'] if who.isVisible() and (who == self.sender or rt == 'STATE:CONF') else [], rt)
                self.assertJFSAReportingState(who, deal['dealId'], ['NTR'] if who.isVisible() and (who == self.sender or rt == 'STATE:CONF') else [], rt)

        # Cash Exercise
        # ESMA/JFSA requires the visibility calculation to be rerun so this is here.
        self.sender.bic, self.receiver.bic, isReported = case
        self.setRCP(self.sender, self.receiver)
        # HKMA doesn't support swaption
        with SetDFData(self, every='Yes if RCP', everyESMA='Yes if ESMA', everyJFSA='Yes if JFSA', reportableHKMA=False):
            deal = CompleteDirectDeal(self.sender, self.receiver, path, **self.fnArgs())
        with SetDFData(self, every='Yes if RCP', everyESMA='Yes if ESMA', everyJFSA='Yes if JFSA', pfe=False):
            deal = CompleteSwaptionCashExercise(self.sender, self.receiver, deal['sender'])
            self.assertBilateralLEReportingState(self.sender, self.receiver, deal['dealId'], "S", case[2], GTR)
            # For DF, we expect the initial deal to be RT|PET|CONF reported.
            # The exercise action is not reported at all according to the spec.
            for who in (self.sender, self.receiver):
                for rt in ('RT','PET','CONF'):
                    self.assertDFReportingState(who, deal['dealId'], ['NTR'] if who.reporting else [], rt)
                self.assertDFReportingState(who, deal['dealId'], [], 'STATE')

                for rt in ('STATE:PTC', 'STATE:CONF'):
                    self.assertESMAReportingState(who, deal['dealId'], ['NTR'] if who.isVisible() and (who == self.sender or rt == 'STATE:CONF') else [], rt)
                    self.assertJFSAReportingState(who, deal['dealId'], ['NTR'] if who.isVisible() and (who == self.sender or rt == 'STATE:CONF') else [], rt)

        # No swap created

    @gen_curried_tests(case=esma_exercise_cases, oneStep=[True, False], regimes=[[ESMA], [ESMA,DF]])
    def testESMASWML(self, case, oneStep, regimes):
        path = '{{sample_trades/valid/swdml/4.2/Swaption/o_SWAPTION_USD_BUY_PAYERS.xml.swdml.xml}}'
        self.doPhysicalExercise(case, oneStep, venues=regimes)

    @gen_curried_tests(case=jfsa_exercise_cases, oneStep=[True, False], regimes=[[JFSA], [JFSA,DF]])
    def testJFSASWML(self, case, oneStep, regimes):
        path = '{{sample_trades/valid/swdml/4.2/Swaption/o_SWAPTION_USD_BUY_PAYERS.xml.swdml.xml}}'
        self.doPhysicalExercise(case, oneStep, venues=regimes)

    @gen_curried_tests(oneStep=[True, False])
    def testExerciseHistorical(self, oneStep):
        """ MWDEV-34443 Ensure physical exercise of a historic swaption reports PET/CONF, not STATE"""
        path = '{{sample_trades/valid/swdml/4.2/Swaption/o_SWAPTION_USD_BUY_PAYERS.xml.swdml.xml}}'

        with SetCapability(self.sender, 'MW_CreateHistoricalTrades'): # Undocumented, for testing only!
            deal, n = self.doPhysicalExercise(('A_REP', 'B1', False), oneStep)

        # Check the initial swaption
        # For DF, we expect the initial historic deal to send RT NEW TRADE
        # on submit, and STATE NEW BACKLOAD on submit and when done.
        # The exercise action is not reported at all according to the spec.
        for who in (self.sender, self.receiver):
            for rt in ('RT','PET','CONF'):
                expected = ['NTR'] if who.reporting and rt == 'RT' else []
                self.assertDFReportingState(who, deal['dealId'], expected, rt)
            self.assertDFReportingState(who, deal['dealId'], ['NBK','NBK'] if who.reporting else [], 'STATE')

    @gen_curried_tests(case=clearing_cases)
    def testClearingNew(self, case):
        """Test clearing/declearing scenarios for a single deal type and all LE combinations"""
        path = rates_deals[0]

        self.sender.bic, self.receiver.bic, self.clearer.bic, isReported, reportSCH, reportRCH = case
        self.setRCP(self.sender, self.receiver)
        with SetDFData(self, every='Yes if RCP', everyJFSA='Yes if JFSA', everyESMA='Yes if ESMA', everyHKMA='Yes if HKMA', reportableHKMA=True):
            deal = CompleteDirectDeal(self.sender, self.receiver, path, **self.fnArgs())
            CHECK_SWML = case == clearing_cases[0]
            venues = [GTR, DF, JFSA, ESMA, HKMA] if not self.clearer.bic.endswith('A1') else [ESMA]
            self.assertClearDeclear(self.sender, self.receiver, self.clearer, deal, isReported, reportSCH, reportRCH, venues, CHECK_SWML)
        del self.clearer.bic

    @gen_curried_tests(venues=[ [DF], [DF, HKMA], [HKMA] ])
    def testClearedTradeUTI(self, venues):
        """Test Cleared Trade UTI copyover/generation"""
        path = rates_deals[0]

        # DF only: Cleared USI isn't copied into Cleared UTI
        # DF + HKMA: Cleared USI copied into Cleared UTI
        self.sender.bic, self.receiver.bic, self.clearer.bic, isReported, reportSCH, reportRCH = clearing_cases[0]
        self.setRCP(self.sender, self.receiver)
        with SetDFData(self, every='Yes if RCP', everyHKMA='Yes if HKMA' if HKMA in venues else None, reportableHKMA=True if HKMA in venues else False):
            for who in (self.sender, self.receiver):
                who.pd.swESMAReporting.swObligatoryReporting = False
                who.pd.swJFSAReporting.swObligatoryReporting = False
                if DF not in venues:
                    del who.pd.swDFReporting.swRegulatoryReportable
            deal = CompleteDirectDeal(self.sender, self.receiver, path, **self.fnArgs(venues=venues))
            CHECK_SWML = True
            self.assertClearDeclear(self.sender, self.receiver, self.clearer, deal, isReported, reportSCH, reportRCH, venues, CHECK_SWML, addUTI=False)
        del self.clearer.bic

    def testClearingNewUTIOutsideESMA(self):
        """Check behaviour of UTI for trades outside of ESMA jurisdiction."""
        path = rates_deals[0]

        self.sender.bic, self.receiver.bic, self.clearer.bic, isReported, reportSCH, reportRCH = (
            'A_REP',  'B_REP',   'A_REP',  True,       True,        True  )

        self.setRCP(self.sender, self.receiver)
        with SetDFData(self, every='Yes if RCP', everyJFSA='Yes if JFSA'):
            deal = CompleteDirectDeal(self.sender, self.receiver, path, **self.fnArgs())
            self.assertClearDeclear(self.sender, self.receiver, self.clearer, deal, isReported, reportSCH, reportRCH, (GTR,DF,JFSA), True)
        del self.clearer.bic

    def testMJPrivateData(self):
        """Multi jurisdiction clearing fields."""
        path = rates_deals[0]

        self.sender.bic, self.receiver.bic, self.clearer.bic, isReported, reportSCH, reportRCH = (
            'A_REP',  'B_REP',   'A_REP',  True,       True,        True  )

        self.setRCP(self.sender, self.receiver)
        with SetDFData(self, every='Yes if RCP', everyJFSA='Yes if JFSA'):
            deal = CompleteDirectDeal(self.sender, self.receiver, path, **self.fnArgs())

            swml = Parse(self.receiver.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['receiver']))

            swObligatoryReporting = '//swml:swClearedTradePrivateReportingDetails/swml:swPartyReportingRegimeInformation[swml:swJurisdiction="%s"]/swml:swObligatoryReporting'

            self.assertEqual(GetValue(swml, swObligatoryReporting % 'HKMA'), 'false')
            self.assertEqual(GetValue(swml, swObligatoryReporting % 'ESMA'), 'true')

            clearedUSINamespace = '101NOTHING'
            clearedUSI = 'LOTSANDLOTSOFCHARACTERS'

            clearedUTINamespace = '101NOWTING'
            clearedUTI = 'LOTSANDLOTSOFOTHERCHARACTERS'

            cbNonMemberUTINamespace = '101DICKALL'
            cbNonMemberUTI = 'SOMERANDOMSTUFF'

            deal['receiver'] = self.receiver.DealUpdate(deal['receiver'],
                E.SinkUpdate(
                    E.swPrivateData(
                        E.swClearedTradeReporting(
                            E.swClearedUSINamespace(clearedUSINamespace),
                            E.swClearedUSI(clearedUSI),
                            E.swClearedUTINamespace(clearedUTINamespace),
                            E.swClearedUTI(clearedUTI),
                            E.swCBNonMemberUTINamespace(cbNonMemberUTINamespace),
                            E.swCBNonMemberUTI(cbNonMemberUTI),
                            E.swClearedTimeStamp(date.today().isoformat()),
                            E.swReportingPreferences(
                                E.swJurisdiction('HKMA'),
                                E.swObligatoryReporting('true')),
                            E.swReportingPreferences(
                                E.swJurisdiction('ESMA'),
                                E.swObligatoryReporting('false'))))))

            swml = Parse(self.receiver.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['receiver']))
            xpath = '//swml:swClearedTradePrivateReportingDetails//swml:swRelatedTradeId[swRelationshipType="%s"]/swml:%s'
            for node, swRelationshipType, value in [
                    ('swIssuer', 'ClearedTradeUTI', clearedUTINamespace),
                    ('swTradeId', 'ClearedTradeUTI', clearedUTI),
                    ('swIssuer', 'CBNonMemberUTI', cbNonMemberUTINamespace),
                    ('swTradeId', 'CBNonMemberUTI', cbNonMemberUTI)]:
                self.assertEqual(GetValue(swml, xpath % (swRelationshipType, node)), value)

            self.assertEqual(GetValue(swml, swObligatoryReporting % 'HKMA'), 'true')
            self.assertEqual(GetValue(swml, swObligatoryReporting % 'ESMA'), 'false')

        del self.clearer.bic


    @gen_curried_tests(case=clearing_cases, uniamend=[True, False])
    def testClearingHistorical(self, case, uniamend):
        """Test clearing/declearing scenarios for a single deal type and all LE combinations"""
        path = rates_deals[0]

        with SetCapability([self.sender, self.receiver, self.clearer], 'MW_CreateHistoricalTrades'):
            self.sender.bic, self.receiver.bic, self.clearer.bic, isReported, reportSCH, reportRCH = case
            if self.clearer.bic.endswith('A1'):
                return # skip ESMA-specific case
            self.setRCP(self.sender, self.receiver)
            with SetDFData(self, every='Yes if RCP', everyJFSA='Yes if JFSA', everyESMA='Yes if ESMA'):
                deal = CompleteDirectDeal(self.sender, self.receiver, path, **self.fnArgs())
                CHECK_SWML = case == clearing_cases[0]
                HISTORICAL = True
                self.assertClearDeclear(self.sender, self.receiver, self.clearer, deal, isReported, reportSCH, reportRCH, (GTR,DF,JFSA,ESMA), CHECK_SWML, HISTORICAL)
                if uniamend:
                    self.sender.DealUpdate(deal['sender'], SinkUpdate(swPrivateData(swCollateralized="Fully")))
                self.assertDFReportingState(self.sender, deal['dealId'], ['NTR','NEX'] if uniamend else ['NTR'], 'RT')
                self.assertDFReportingState(self.sender, deal['dealId'], [], 'PET')
                self.assertDFReportingState(self.sender, deal['dealId'], [], 'CONF', facets=['Beta'], skipNotifications=True)
                self.assertDFReportingState(self.sender, deal['dealId'], [], 'CONF', facets=['Gamma'], skipNotifications=True)
                self.assertDFReportingState(self.sender, deal['dealId'], [], 'CONF', facets=[''])
                self.assertDFReportingState(self.sender, deal['dealId'], ['NBK', 'NBK'] if uniamend else ['NBK'], 'STATE', facets=['Beta'], skipNotifications=True)
                self.assertDFReportingState(self.sender, deal['dealId'], [], 'STATE', facets=['Gamma'], skipNotifications=True)
                self.assertDFReportingState(self.sender, deal['dealId'], ['NBK','NBK','NEX','NEX'] if uniamend else ['NBK','NBK','NEX'], 'STATE', facets=[''])
            del self.clearer.bic

    def testClearingUpdateWithUSI(self):
        """Test that a clearing status update can be used to trigger beta/gamma reporting (DF)"""
        path = rates_deals[0]

        self.sender.bic, self.receiver.bic, self.clearer.bic = 'A_REP', 'B1', 'A_REP'
        self.setRCP(self.sender, self.receiver)
        with SetDFData(self, every='Yes if RCP'):
            # Direct deal between A+B is cleared, CH provides no DF info.
            deal = CompleteDirectDeal(self.sender, self.receiver, path, **self.fnArgs())
            sinkXml = SinkUpdate(swPrivateData(swSendForClearing=True, swClearingHouseId=self.clearer.bic, swPriceFormingEvent=True))
            chXml = SCML(Accept(LchMatchedTradeReference=deal['dealId']), MatchingServiceTradeReference=deal['dealId'])
            deal = CompleteBilateralClearingDeal(self.sender, self.receiver, self.clearer, deal, sinkXml, chXml)
            # CH updates the deal to add Beta/Gamma USI's
            chXml = SCML(self._makeClearingRRU(self.sender, self.receiver, venues=[DF]), MatchingServiceTradeReference=deal['dealId'])
            deal['clearer'] = self.clearer.DealUpdate(deal['clearer'], chXml)

            # DF: For the initial deal, we expect RT|PET|CONF NEW TRADE then STATE NEW EXIT when cleared.
            # Clearing results in no report for Beta/Gamma as there was no USI then.
            # The CH's status update adding the USIs results in CONF NEW TRADE for Beta.
            self.assertDFReportingState(self.sender, deal['dealId'], ['NTR'], 'RT')
            self.assertDFReportingState(self.sender, deal['dealId'], ['NTR'], 'PET')
            self.assertDFReportingState(self.sender, deal['dealId'], ['NTR'], 'CONF')
            self.assertDFReportingState(self.sender, deal['dealId'], ['NTR'], 'CONF', facets=['Beta'])
            self.assertDFReportingState(self.sender, deal['dealId'], ['NEX'], 'STATE')
        del self.clearer.bic

    def testClearingUpdateWithUTI(self):
        """Test that a clearing status update can be used to trigger beta/gamma reporting on UTI requiring jurisdictions"""
        path = rates_deals[0]

        self.sender.bic, self.receiver.bic, self.clearer.bic = 'A_REP', 'B1', 'A_REP'
        self.setRCP(self.sender, self.receiver)
        with SetDFData(self, every='Do Not Report', everyJFSA='Yes if JFSA', everyESMA='Yes if ESMA'):
            # Direct deal between A+B is cleared, CH provides no DF info.
            deal = CompleteDirectDeal(self.sender, self.receiver, path, **self.fnArgs())
            sinkXml = SinkUpdate(swPrivateData(swSendForClearing=True, swClearingHouseId=self.clearer.bic, swPriceFormingEvent=True))
            chXml = SCML(Accept(LchMatchedTradeReference=deal['dealId']), MatchingServiceTradeReference=deal['dealId'])
            deal = CompleteBilateralClearingDeal(self.sender, self.receiver, self.clearer, deal, sinkXml, chXml)
            # CH updates the deal to add Beta/Gamma USI's
            chXml = SCML(self._makeClearingRRU(self.sender, self.receiver, venues=[JFSA, ESMA]), MatchingServiceTradeReference=deal['dealId'])
            deal['clearer'] = self.clearer.DealUpdate(deal['clearer'], chXml)

            # No DF reports
            for rt in ('RT','PET','CONF','STATE'):
                self.assertDFReportingState(self.sender, deal['dealId'], [], rt)
            # No DF reports of beta/gamma
            self.assertDFReportingState(self.sender, deal['dealId'], [], 'CONF', facets=['Beta'])
            # JFSA: For the initial deal, we expect PTC|CONF NEW TRADE then CONF NEW EXIT when cleared.
            # We don't report Beta and Gamma trades for JFSA.
            self.assertJFSAReportingState(self.sender, deal['dealId'], ['NTR'], 'STATE:PTC')
            self.assertJFSAReportingState(self.sender, deal['dealId'], ['NTR','NEX'], 'STATE:CONF')
            self.assertJFSAReportingState(self.sender, deal['dealId'], [], 'STATE:CONF', facets=['Beta'])
            # ESMA: For the initial deal, we expect PTC|CONF NEW TRADE then CONF NEW TRADE and CONF NEW EXIT when cleared.
            # Clearing results in report of Beta/Gamma with the generated UTI.
            # The CH's status update adding the UTI results in cancel + re-report with the new Cleared UTI.
            self.assertESMAReportingState(self.sender, deal['dealId'], ['NTR'], 'STATE:PTC')
            self.assertESMAReportingState(self.sender, deal['dealId'], ['NTR','NTR','NEX'], 'STATE:CONF')
            self.assertESMAReportingState(self.sender, deal['dealId'], ['NTR','CTR','NTR'], 'STATE:CONF', facets=['Beta'])
        del self.clearer.bic

    def testMWDEV37087(self):
        path = rates_deals[0]

        self.sender.bic, self.receiver.bic, self.clearer.bic = 'A_REP', 'B_JFUTI', 'A_REP'
        self.setRCP(self.sender, self.receiver)
        with SetDFData(self, every='Yes if RCP', regulatoryReportable=True):
            # Enable reports for B when RCP
            self.receiver.pd.swPriceFormingEvent = True
            self.receiver.pd.swDFReporting.swRegulatoryReportable = True
            for rt in ('RT', 'PET', 'CONF', 'LIFECYCLE'):
                setattr(self.receiver.pd.swDFReporting, 'swReport'+rt, 'Yes if RCP')
            deal = CompleteDirectDeal(self.sender, self.receiver, path, **self.extArgs({'isDraft':True}, addUSI=False))
            swdml = Parse(self.sender.DealGetSWDML(swig_pyapi.SWML_4_2, deal['sender']))
            swdml = self.changeRCPFn(self.sender, deal['sender'], swdml, False)
            deal['sender'] = self.sender.DealAffirm(deal['sender'], swdml, PrivateData(), '')
            deal = CompleteSubmittedDeal(self.sender, self.receiver, deal['sender'])
            sinkXml = SinkUpdate(swPrivateData(swSendForClearing=True, swClearingHouseId=self.clearer.bic, swPriceFormingEvent=True))
            chXml = SCML(Accept(LchMatchedTradeReference=deal['dealId']), MatchingServiceTradeReference=deal['dealId'])
            deal = CompleteBilateralClearingDeal(self.sender, self.receiver, self.clearer, deal, sinkXml, chXml)
            swdml = Parse(self.sender.DealGetSWDML(swig_pyapi.SWML_4_2, deal['sender']))
            swdml = ReverseDealReceiverPayer(swdml)
            def declear(deal, dvh):
                self.clearer.waitFor({'dealId':deal['dealId'], 'newStateStr': 'SentForClearingUpdate'})
                self.clearer.DealUpdate(deal['clearer'], SCML(AcceptDeclear='', MatchingServiceTradeReference=deal['dealId']))
                return dvh
            args = self.extArgs({'afterAffirm': lambda who, dvh, **kwargs: declear(deal, dvh)}, addUSI=False)
            deal = CompleteAmendment(self.sender, self.receiver, deal['sender'], path, **args)

    def testMWDEV38758(self):
        path = rates_deals[0]

        self.sender.bic, self.receiver.bic, self.clearer.bic = 'A_REP', 'B_JFUTI', 'A_REP'
        self.setRCP(self.sender, self.receiver)
        with SetDFData(self, every='Yes if RCP', regulatoryReportable=True):
            # Enable reports for B when RCP
            self.receiver.pd.swPriceFormingEvent = True
            self.receiver.pd.swDFReporting.swRegulatoryReportable = True
            for rt in ('RT', 'PET', 'CONF', 'LIFECYCLE'):
                setattr(self.receiver.pd.swDFReporting, 'swReport'+rt, 'Yes if RCP')
            deal = CompleteDirectDeal(self.sender, self.receiver, path, **self.fnArgs())
            sinkXml = SinkUpdate(swPrivateData(swSendForClearing=True, swClearingHouseId=self.clearer.bic, swPriceFormingEvent=True))
            chXml = SCML(Accept(LchMatchedTradeReference=deal['dealId']), MatchingServiceTradeReference=deal['dealId'])
            deal = CompleteBilateralClearingDeal(self.sender, self.receiver, self.clearer, deal, sinkXml, chXml)
            chXml = SCML(RegulatoryReportingUpdate = self._makeClearingRRU(self.sender, self.receiver, (DF,)), MatchingServiceTradeReference=deal['dealId'])
            deal['clearer'] = self.clearer.DealUpdate(deal['clearer'], chXml)
            deal['sender'] = self.sender.waitFor({'dealId' : deal['dealId'], 'newStateStr':'UpdatedForClearing'})['dvh']
            self.sender.DealUpdate(deal['sender'], SinkUpdate(swPrivateData(swSalesCredit="20")))

    @gen_curried_tests(cancel=[False, True])
    def testDeclearPostPTE(self, cancel):
        """Test that a Declear/De-reclear on a raised PTE reports correctly"""
        path = '{{sample_trades/valid/swdml/4.2/SingleCurrencyInterestRateSwap/o_USD_AUTOCLEAR.xml.swdml.xml}}'

        self.sender.bic, self.receiver.bic, self.clearer.bic = 'A_REP', 'B1', 'A_REP'
        self.setRCP(self.sender, self.receiver)
        with SetDFData(self, every='Yes if RCP', everyJFSA='Yes if JFSA', everyESMA='Yes if ESMA'):
            # Direct auto-clear deal between A+B is cleared
            self.sender.pd.swClearingHouseId, self.receiver.pd.swClearingHouseId = [self.clearer.bic] * 2
            deal = CompleteDirectDeal(self.sender, self.receiver, path, **self.fnArgs())
            chXml = SCML(Accept(self._makeClearingRRU(self.sender, self.receiver, venues=[GTR, DF, JFSA, ESMA]), LchMatchedTradeReference=deal['dealId']),
                         MatchingServiceTradeReference=deal['dealId'])
            deal = CompleteBilateralClearingDeal(self.sender, self.receiver, self.clearer, deal, ['',''], chXml, isAutoClear=True)
            # Sender submits PTE, receiver affirms, CH de(re)clears, PTE completes.
            def dereclear(deal, dvh):
                self.clearer.waitFor({'dealId':deal['dealId'], 'newStateStr': 'SentForClearingUpdate'})
                scml = SCML(AcceptDeclear='') if cancel else SCML(AcceptDereclear(LchMatchedTradeReference=deal['dealId']))
                scml.MatchingServiceTradeReference=deal['dealId']
                self.clearer.DealUpdate(deal['clearer'], scml)
                return dvh
            args = self.extArgs({'afterAffirm': lambda who, dvh, **kwargs: dereclear(deal, dvh)}, makeId=False)
            if cancel:
                cancelFee = MakeCancellationFee(123, 'GBP', '2013-01-21', 'GBLO')
                deal = CompleteCancellation(self.sender, self.receiver, deal['sender'], cancelFee, **args)
            else:
                deal = CompleteAmendment(self.sender, self.receiver, deal['sender'], path, **args)

            # DF: for the initial deal, we expect RT|PET|CONF NEW TRADE on submission,
            # STATE NEW EXIT when cleared, STATE NEW TRADE when decleared, RT|STATE NEW AMEND
            # or RT|STATE NEW TERMINATION when the PTE completes. If the PTE isn't terminal,
            # then we expect STATE NEW EXIT when the still-live deal is recleared.
            self.assertDFReportingState(self.sender, deal['dealId'], ['NTR','NTE' if cancel else 'NAM'], 'RT')
            self.assertDFReportingState(self.sender, deal['dealId'], ['NTR'], 'PET')
            self.assertDFReportingState(self.sender, deal['dealId'], ['NTR'], 'CONF')
            expected = ['NEX','NTR','NEX'] if cancel else ['NEX','NTR','NAM','NEX']
            self.assertDFReportingState(self.sender, deal['dealId'], expected, 'STATE')
            # JFSA: for the initial deal, we expect PTC|CONF on submission,
            # CONF NEW EXIT when cleared, CONF NEW TRADE when decleared,
            # then we expect CONF NEW EXIT when on cancellation or reclear.
            self.assertJFSAReportingState(self.sender, deal['dealId'], ['NTR'] if cancel else ['NTR','NTR'], 'STATE:PTC')
            self.assertJFSAReportingState(self.sender, deal['dealId'], ['NTR','NEX','NTR','NEX'], 'STATE:CONF')
            # ESMA: for the initial deal, we expect PTC|CONF on submission,
            # CONF NEW TRADE (Clearing Status=Yes) and CONF NEW EXIT when cleared, CONF NEW TRADE when decleared,
            # then we expect CONF NEW EXIT on cancellation or CONF NEW TRADE|EXIT on reclear.
            self.assertESMAReportingState(self.sender, deal['dealId'], ['NTR'] if cancel else ['NTR','NTR'], 'STATE:PTC')
            expected = ['NTR','NTR','NEX','NTR','NEX'] if cancel else ['NTR','NTR','NEX','NTR','NTR','NEX']
            self.assertESMAReportingState(self.sender, deal['dealId'], expected, 'STATE:CONF')
        del self.clearer.bic

    @gen_curried_tests(case=internal_cases)
    def testInternal(self, case):
        """Test deal actions for internal trades (between same participant, different non single sided LE's"""
        # As above, product agnostic so do this for one deal only
        path = rates_deals[0]

        self.receiver.bic, self.receiver2.bic, isReported, rtr, conf = case
        self.setRCP(self.receiver, self.receiver2)
        with SetDFData(self, every='Yes if RCP', pfe=None):
            deal = self.assertDirectDeal(path, self.receiver, self.receiver2, isReported, GTR)

        # FIXME: With no book controls, we get the same deal back twice in DF
        for who in (self.receiver, self.receiver2):
            self.assertDFReportingState(who, deal['dealId'], ['NTR','NTR'] if rtr and who.reporting else [], 'RT')
        for who in (self.receiver, self.receiver2):
            self.assertDFReportingState(who, deal['dealId'], ['NTR','NTR'] if conf and who.reporting else [], 'CONF')

        del self.receiver2.bic

    @gen_curried_tests(case=block_cases)
    def testBlock(self, case):
        """Test deal actions for Block LE's"""
        # As above, product agnostic so do this for one deal only
        path = '{{sample_trades/valid/swdml/4.2/SingleCurrencyInterestRateSwap/o_STUB_FLOAT_ONLY.xml.swdml.xml}}'

        self.sender.bic, self.receiver.bic, isReported = case
        self.setRCP(self.sender, self.receiver)
        with SetDFData(self, every='Do Not Report'):
            self.assertDirectDeal(path, self.sender, self.receiver, isReported, GTR)

    @gen_curried_tests(case=cases)
    def testAmendPartialTermination(self, case):
        """Test amendment (PartialTermination) for all LE combinations.
           As ODRF treats all rates amends the same, only check DF reporting here"""
        path = rates_deals[0]

        self.sender.bic, self.receiver.bic, _ = case
        self.setRCP(self.sender, self.receiver)

        # Note that LE's cannot be changed during a partial termination
        with SetDFData(self, every='Yes if RCP', voluntary=True):
            deal = CompleteDirectDeal(self.sender, self.receiver, path, **self.fnArgs())

            # For part.term notionals must be less than original
            values = { '//fpml:swapStream[1]//fpml:notionalStepSchedule/fpml:initialValue': 10000,
                        '//fpml:swapStream[2]//fpml:notionalStepSchedule/fpml:initialValue': 10000,
                        '//swml:swStructuredTradeDetails/swml:swExtendedTradeDetails/swml:swAmendmentType': 'PartialTermination' }

            deal = CompleteAmendment(self.sender, self.receiver, deal['sender'], path, override=values)
            for who in (self.sender, self.receiver):
                # In DF, the original deal sends RT|PET|CONF NEW TRADE for the RCP, while
                # the partial termination sends RT NEW TERMINATION on RCP submission/affirmation
                self.assertDFReportingState(who, deal['dealId'], ['NTR','NTE'] if who.reporting else [], 'RT')
                self.assertDFReportingState(who, deal['dealId'], ['NTR'] if who.reporting or who.voluntary else [], 'PET')
                self.assertDFReportingState(who, deal['dealId'], ['NTR'] if who.reporting  or who.voluntary else [], 'CONF')
                # The partial termination sends two STATE NEW TERMINATION messages,
                # one on submit, the other on done. If the receiver is the RCP, we
                # don't get STATE NEW TERMINATION on submit.
                expected = ['NTE'] if who.reporting or who.voluntary else []
                if len(expected) and who == self.sender:
                    expected += ['NTE']
                self.assertDFReportingState(who, deal['dealId'], expected, 'STATE')

    @gen_curried_tests(case=cases)
    def testOutsideNovation(self, case):
        """Test outside novation workflow"""
        path = '{{sample_trades/valid/swdml/4.2/SingleCurrencyInterestRateSwap/o_USD_VANILLA_PAY.xml.swdml.xml}}'
        def override(swdml):
            return AddOutsideNovationXML(swdml, self.incoming.getALegalEntity())

        self.sender.bic, self.receiver.bic, isReported = case
        self.setRCP(self.sender, self.receiver)
        with SetDFData(self, every='Do Not Report', pfe=False):
            self.assertDirectDeal(path, self.sender, self.receiver, isReported, GTR,
                                  ext={'override': override})

    @gen_curried_tests(case=cases)
    def testExit(self, case):
        """Test a direct deal which is then exited for all deal types and LE combinations"""
        path = rates_deals[0]
        self.sender.bic, self.receiver.bic, isReported = case
        self.setRCP(self.sender, self.receiver)

        with SetDFData(self, every='Yes if RCP', everyESMA='Yes if ESMA', everyJFSA='Yes if JFSA', voluntary=True):
            deal = CompleteDirectDeal(self.sender, self.receiver, path, **self.fnArgs())
        with SetDFData(self, every='Yes if RCP', everyESMA='Yes if ESMA', everyJFSA='Yes if JFSA', pfe=False, voluntary=True):
            deal = CompleteExit(self.sender, self.receiver, deal['sender'], 'noreason', **self.fnArgs())
            # In ODRF, we send Snapshot, Exit for maj 1 & 2 respectively.
            self.assertBilateralLEReportingState(self.sender, self.receiver, deal['dealId'], "SE", isReported, GTR)
            # In DF, the original deal (major 1) sends RT|PET|CONF NEW TRADE.
            # The exit sends a STATE NEW EXIT - only once the deal goes to done.
            for who in (self.sender, self.receiver):
                self.assertDFReportingState(who, deal['dealId'], ['NTR'] if who.reporting else [], 'RT')
                for rt in ('PET','CONF'):
                    self.assertDFReportingState(who, deal['dealId'], ['NTR'] if who.reporting or who.voluntary else [], rt)
                expected =  ['NEX'] if who.reporting or who.voluntary else []
                self.assertDFReportingState(who, deal['dealId'], expected, 'STATE')
                self.assertESMAReportingState(who, deal['dealId'], ['NTR'] if who.isVisible() and who == self.sender else [], 'STATE:PTC')
                self.assertESMAReportingState(who, deal['dealId'], ['NTR', 'NEX'] if who.isVisible() else [], 'STATE:CONF')
                self.assertJFSAReportingState(who, deal['dealId'], ['NTR'] if who.isVisible() and who == self.sender else [], 'STATE:PTC')
                self.assertJFSAReportingState(who, deal['dealId'], ['NTR', 'NEX'] if who.isVisible() else [], 'STATE:CONF')

    def testMWDEV36929(self):
        path = rates_deals[0]
        self.sender.bic, self.receiver.bic, self.clearer.bic = 'A_REP', 'B_REP', 'A_REP'
        self.setRCP(self.sender, self.receiver)
        with SetDFData(self, every='Yes if RCP', everyJFSA='Yes if JFSA', opv='Electronic'):
            deal = CompleteDirectDeal(self.sender, self.receiver, path, **self.extArgs({'submitOnly': True}))
            deal['sender'] = self.sender.DealPull(deal['sender'])
            swdml = self.sender.DealGetSWDML(swig_pyapi.SWML_4_2, deal['sender'])
            swdml = self.changeUSIFn(self.sender, deal['sender'], swdml)
            swdml = self.changeRCPFn(self.receiver, deal['receiver'], swdml)
            pdItems = ('swReportRT', 'swReportPET', 'swReportCONF', 'swReportLIFECYCLE')
            for k in pdItems:
                setattr(self.sender.pd.swDFReporting, k, 'Do Not Report')
                setattr(self.receiver.pd.swDFReporting, k, 'Yes if RCP')
            setattr(self.receiver.pd.swDFReporting, 'swRegulatoryReportable', True)
            deal['sender'] = self.sender.DealAffirm(deal['sender'], swdml, self.sender.pd, '')
            # Deal is taken to released
            deal = CompleteSubmittedDeal(self.sender, self.receiver, deal['sender'])
            sinkXml = SinkUpdate(swPrivateData(swSendForClearing=True, swClearingHouseId=self.clearer.bic, swPriceFormingEvent=True))
            chXml = SCML(Accept(LchMatchedTradeReference=deal['dealId']), MatchingServiceTradeReference=deal['dealId'])
            deal = CompleteBilateralClearingDeal(self.sender, self.receiver, self.clearer, deal, sinkXml, chXml)
            self.sender.DealUpdate(deal['sender'], SinkUpdate(swPrivateData(swPrivateTradeId="21362")))

    def changeUSI(self, who, dvh, swdml):
        return self.changeUSIFn(who, dvh, swdml, venues=[ESMA])

    def testMWDEV40261(self):
        path = rates_deals[0]
        self.sender.bic, self.receiver.bic, self.clearer.bic = 'A_REP', 'B_REP', 'A_REP'
        self.setRCP(self.sender, self.receiver)
        with SetDFData(self, everyESMA='Yes if ESMA'):
            args = self.extArgs({'affirmWithSwdml': self.changeUSI})
            deal = CompleteDirectDeal(self.sender, self.receiver, path, **args)
        self.assertESMAReportingState(self.sender, deal['dealId'], ['NTR', 'CTR', 'NTR'], 'STATE:PTC')
        self.assertESMAReportingState(self.sender, deal['dealId'], ['NTR'], 'STATE:CONF')

if __name__ == "__main__":
    RunTestsIfEnabled()
