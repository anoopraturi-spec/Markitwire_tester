"""API test script for rates DTCC GTR reporting eligibility."""

from rates_gtr import *
from pyapi.swxml import Parse, GetValue, SetValue
from pyapi.mwxml.mwcancellation import cancellation
from pyapi.mwxml.mwExercise import GetPhysicalExerciseXml, swaptionExerciseReportingDetails, swUniqueTransactionId
from pyapi.mwxml.mwadditionalPayment import MakeAdditionalPayment
from pyapi.mwxml.mwcancellationFee import MakeCancellationFee
from test_common import disabled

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


class TestRatesGTR_1(RatesReportingBase):

    community_id = 20
    users_config = {
        'participant_attributes': {'GTRReportable': 'T'},
        'permissions': ['SingleSidedDeal.Trade'],
        'reporting_les': True,
    }
    users = { 'sender'      : 'bankAdapi1',
              'receiver_ss' : 'singlesidedAssu1',
              'receiver'    : 'bankBdapi1',
              'receiver2'   : 'bankBdapi2',
              'incoming'    : 'bankCdapi1',
              'clearer'     : 'clearinghouseAch1' }


    # Note this test covers both direct and cancel cases
    @gen_curried_tests(case=cases)
    def testCancel(self, case):
        """Test a direct deal which is then cancelled for all LE combinations"""
        path = rates_deals[0]
        self.sender.bic, self.receiver.bic, isReported = case
        self.setRCP(self.sender, self.receiver)

        with SetDFData(self, every='Yes if RCP', everyESMA='Yes if ESMA', everyHKMA='Yes if HKMA', everyJFSA='Yes if JFSA', voluntary=True, opv='Electronic',reportableHKMA=True):
            deal = CompleteDirectDeal(self.sender, self.receiver, path, **self.fnArgs())
            # FIXME: Neither party can set PFE to true or false here
            cancelFee = MakeCancellationFee(123, 'GBP', '2013-01-21', 'GBLO')
            deal = CompleteCancellation(self.sender, self.receiver, deal['sender'], cancelFee, **self.fnArgs())
        # In ODRF, we send Snapshot, Terminate for major 1 & 2 respectively.
        self.assertBilateralLEReportingState(self.sender, self.receiver, deal['dealId'], "ST", isReported, GTR)
        # In DF, the original deal (major 1) sends RT|PET|CONF NEW TRADE. The cancel (full termination)
        # sends RT NEW TERMINATION on submission, and STATE NEW EXIT on done.
        # Note: RT and STATE transaction modes differ in this case!
        # When voluntary reporting, only PET, CONF and STATE are sent.
        for who in (self.sender, self.receiver):
            reporting = who.reporting or who.voluntary
            self.assertDFReportingState(who, deal['dealId'], ['NTR','NTE'] if who.reporting else [], 'RT')
            expected = ['NTR','NTR'] if who == self.sender and not self.sender.voluntary else ['NTR']
            self.assertDFReportingState(who, deal['dealId'], expected if reporting else [], 'PET')
            self.assertDFReportingState(who, deal['dealId'], ['NTR'] if reporting else [], 'CONF')
            self.assertDFReportingState(who, deal['dealId'], ['NEX'] if reporting else [], 'STATE')

            self.assertESMAReportingState(who, deal['dealId'], ['NTR'] if who.isVisible() and who == self.sender else [], 'STATE:PTC')
            self.assertESMAReportingState(who, deal['dealId'], ['NTR', 'NEX'] if who.isVisible() else [], 'STATE:CONF')
            self.assertHKMAReportingState(who, deal['dealId'], ['NTR'] if who.isVisible() and who == self.sender else [], 'STATE:PTC')
            self.assertHKMAReportingState(who, deal['dealId'], ['NTR', 'NEX'] if who.isVisible() else [], 'STATE:CONF')
            self.assertJFSAReportingState(who, deal['dealId'], ['NTR'] if who.isVisible() and who == self.sender else [], 'STATE:PTC')
            self.assertJFSAReportingState(who, deal['dealId'], ['NTR', 'NEX'] if who.isVisible() else [], 'STATE:CONF')

    @gen_curried_tests(case=cases)
    def testCancelBookedInError(self, case):
        """Test a direct deal which is then amended and cancelled as booked in error for all and LE combinations"""
        path = rates_deals[0]
        self.sender.bic, self.receiver.bic, isReported = case
        self.setRCP(self.sender, self.receiver)

        cXml = cancellation(swCancellationType='BookedInError',
                            swModificationTradeDate='2012-01-24', swModificationEffectiveDate='2012-01-24')
        with SetDFData(self, every='Yes if RCP', everyESMA='Yes if ESMA', everyHKMA='Yes if HKMA', everyJFSA='Yes if JFSA',reportableHKMA=True):
            deal = CompleteDirectDeal(self.sender, self.receiver, path, **self.fnArgs())
            deal = CompleteAmendment(self.sender, self.receiver, deal['sender'], path, **self.fnArgs(makeId=False))
        with SetDFData(self, every='Yes if RCP', everyESMA='Yes if ESMA', everyHKMA='Yes if HKMA', everyJFSA='Yes if JFSA', pfe=None,reportableHKMA=True):
            deal = CompleteCancellation(self.sender, self.receiver, deal['sender'], cXml.toxml(), **self.fnArgs())

        # In ODRF, we send Snapshot for major 1 and the amendment, then Terminate the cancel.
        self.assertBilateralLEReportingState(self.sender, self.receiver, deal['dealId'], "SST", isReported, GTR)
        # In DF, the original deal (major 1) sends RT|PET|CONF NEW TRADE.
        # The amendment sends RT NEW AMEND plus STATE NEW AMEND twice (once at pending, once at done).
        # The cancel (booked in error) sends RT CANCEL AMEND and RT CANCEL TRADE to
        # remove majors 2 & 1 respectively, plus STATE NEW GLOBALCANCEL at done.
        for who in (self.sender, self.receiver):
            self.assertDFReportingState(who, deal['dealId'], ['NTR','CTR','NAM','CAM'] if who.reporting else [], 'RT')
            self.assertDFReportingState(who, deal['dealId'], ['NTR'] if who.reporting else [], 'PET')
            self.assertDFReportingState(who, deal['dealId'], ['NTR'] if who.reporting else [], 'CONF')
            expected = ['NAM','NAM','NEX'] if who.reporting else []
            if who.reporting and who != self.sender:
                expected = expected[1:]
            self.assertDFReportingState(who, deal['dealId'], expected, 'STATE')

            self.assertESMAReportingState(who, deal['dealId'], ['NTR', 'NTR'] if who.isVisible() and who == self.sender else [], 'STATE:PTC')
            self.assertESMAReportingState(who, deal['dealId'], ['NTR', 'NTR', 'NEX'] if who.isVisible() else [], 'STATE:CONF')
            self.assertHKMAReportingState(who, deal['dealId'], ['NTR', 'NTR'] if who.isVisible() and who == self.sender else [], 'STATE:PTC')
            self.assertHKMAReportingState(who, deal['dealId'], ['NTR', 'NTR', 'NEX'] if who.isVisible() else [], 'STATE:CONF')
            self.assertJFSAReportingState(who, deal['dealId'], ['NTR', 'NTR'] if who.isVisible() and who == self.sender else [], 'STATE:PTC')
            self.assertJFSAReportingState(who, deal['dealId'], ['NTR', 'NTR', 'NEX'] if who.isVisible() else [], 'STATE:CONF')


    def testMWDEV_35829(self):
        " A NON-JFSA, B rep to JFSA"
        # B initiates self.sender
        path = rates_deals[0]
        self.sender.bic = "A_REP" # PARTY B in bug
        self.receiver.bic = "B1" # PARTY A in bug
        self.setRCP(self.sender, self.receiver)

        with SetDFData(self, every='Yes if RCP', everyJFSA='Yes if JFSA'):
            deal = CompleteDirectDeal(self.sender, self.receiver, path, **self.extArgs({'submitOnly': True}))
            deal['receiver'] = self.receiver.DealPickup(deal['receiver'], self.receiver.pd)
            deal['receiver'] = self.receiver.DealAffirm(deal['receiver'],'',self.receiver.pd,'')
            deal['receiver'] = self.receiver.DealRelease(deal['receiver'],self.receiver.pd)
            dvh = self.sender.waitFor({'dealId': deal['dealId'], 'newState': swig_pyapi.SWDS_DealUpdated, 'newStateStr':'Done'})['dvh']
            deal['sender'] = self.sender.DealRelease(dvh, self.sender.pd)
            cXml = cancellation(swCancellationType='BookedInError',
                            swModificationTradeDate='2012-01-24', swModificationEffectiveDate='2012-01-24')
        with SetDFData(self, every='Yes if RCP', everyJFSA='Yes if JFSA', pfe=None):
            deal = CompleteCancellation(self.sender, self.receiver, deal['sender'], cXml.toxml(), **self.fnArgs())
        for who in (self.sender, self.receiver):
            self.assertJFSAReportingState(who, deal['dealId'], ['NTR',] if who.isVisible() and who == self.sender else [], 'STATE:PTC')
            self.assertJFSAReportingState(who, deal['dealId'], ['NTR', 'NEX'] if who.isVisible() else [], 'STATE:CONF')


    def testMWDEV_30940(self):
        # FIXME: testAmend would cover this if ASSUME_SYMMETRIC is always set
        self.sender.bic, self.receiver.bic = 'A_MASK', 'B_REP'
        self.setRCP(self.sender, self.receiver)

        with SetDFData(self, every='Yes if RCP', voluntary=True):
            # Non RCP initiates a bi-amend as a voluntary reporting.
            deal = CompleteDirectDeal(self.sender, self.receiver, rates_deals[0], **self.fnArgs())
            deal = CompleteAmendment(self.sender, self.receiver, deal['sender'], '')
            # We expect STATE NEW TRADE for the voluntary reporter on submit, then
            # STATE NEW TRADE for the RCP and the voluntary reporter again on the RCPs
            # affirm taking the amend to done.
            for who in (self.sender, self.receiver):
                expected = ['NAM','NAM'] if who.voluntary else ['NAM'] if who.reporting else []
                self.assertDFReportingState(who, deal['dealId'], expected, 'STATE')

    @gen_curried_tests(case=cases, amendCase=cases, previousAmend=[False, True])
    def testAmendErrorCorrection(self, case, amendCase, previousAmend):
        """Test amendment (ErrorCorrection) for all LE combinations.
           As ODRF treats all rates amends the same, only check DF reporting here"""
        # Error correction sends the same report types, transaction type and mode of the previous action.
        path = rates_deals[0]

        # Amendment of LE's/Amendment of economics (when case == amendCase)
        self.sender.bic, self.receiver.bic, _ = case
        self.setRCP(self.sender, self.receiver)
        prefix = self.community_prefix
        self.sender.les = (prefix+'BK'+case[0], prefix+'BK'+amendCase[0])
        self.receiver.les = (prefix+'BK'+case[1], prefix+'BK'+amendCase[1])

        def AddStateAmend(who):
            if who.reporting:
                who.expected['STATE'] += ['NAM']
                if who == self.sender:
                    who.expected['STATE'] += ['NAM'] # Sender sends STATE on submit as well

        with SetDFData(self, every='Yes if RCP'):
            deal = CompleteDirectDeal(self.sender, self.receiver, path, **self.fnArgs())
            # In DF, the original deal sends RT|PET|CONF NEW TRADE for the RCP
            for who in (self.sender, self.receiver):
                who.reportedInitial = who.reporting
                who.expected = {'RT':[], 'PET':[], 'CONF':[], 'STATE':[]}
                for rt in ('RT','PET','CONF'):
                    who.expected[rt] = ['NTR'] if who.reporting else []
            if previousAmend:
                # Perform an Amend (Restructuring) prior to the error correction
                # In DF this sends RT|STATE NEW AMEND
                deal = CompleteAmendment(self.sender, self.receiver, deal['sender'], path, **self.fnArgs(makeId=False))
                for who in (self.sender, self.receiver):
                    who.expected['RT'] += ['NAM'] if who.reporting else []
                    AddStateAmend(who)
        self.sender.bic, self.receiver.bic, amendIsReported = amendCase
        self.setRCP(self.sender, self.receiver)
        with SetDFData(self, every='Yes if RCP'):
            amendArgs = self.extArgs({'override': SetEC}, makeId=False)
            # Perform the error correction.
            deal = CompleteAmendment(self.sender, self.receiver, deal['sender'], path, **amendArgs)
            for who in (self.sender, self.receiver):
                if previousAmend:
                    who.expected['RT'] += ['NAM'] if who.reporting else []
                    if who.reportedInitial and not who.reporting:
                        who.expected['RT'] += ['CAM']
                    AddStateAmend(who)
                else:
                    for rt in ('RT','PET','CONF'):
                        who.expected[rt] += ['NTR'] if who.reporting else []
                    if who.reportedInitial and not who.reporting:
                        who.expected['RT'] += ['CTR']

        for who in (self.sender, self.receiver):
            for rt in ('RT','PET','CONF','STATE'):
                self.assertDFReportingState(who, deal['dealId'], who.expected[rt], rt, who.les)

        for who in (self.sender, self.receiver):
            del who.les, who.expected

    def testSingleSided(self):
        """Test single sided deal """
        path = '{{sample_trades/valid/swdml/4.2/SingleCurrencyInterestRateSwap/o_STUB_FLOAT_ONLY.xml.swdml.xml}}'

        self.receiver.bic, self.receiver_ss.bic = 'B_REP', 'A_REP'
        self.setRCP(self.receiver, self.receiver_ss)
        with SetDFData(self, every='Yes if RCP', everyESMA='Yes if ESMA', everyHKMA='Yes if HKMA', everyJFSA='Yes if JFSA',reportableHKMA=True):
            # Submit with OPV/OPC unset: We expect RT NEW TRADE only
            deal = CompleteDirectDeal(self.receiver, self.receiver_ss, path, **self.extArgs({'override': SetManualConf}))
            # Uni-amend to set OPC - we expect another RT NEW TRADE and a CONF NEW TRADE
            deal['sender'] = self.receiver.DealUpdate(deal['sender'], SinkUpdate(swPrivateData(swOffPlatformConfirmationType='Electronic')))
            # Uni-amend to set OPV - we expect another RT|CONF NEW TRADE and a PET NEW TRADE
            deal['sender'] = self.receiver.DealUpdate(deal['sender'], SinkUpdate(swPrivateData(swOffPlatformVerificationType='Electronic')))
            for rt, expected in (('RT', ['NTR','NTR','NTR']), ('PET', ['NTR']), ('CONF', ['NTR', 'NTR']), ('STATE', [])):
                self.assertDFReportingState(self.receiver, deal['dealId'], expected, rt)

            self.assertESMAReportingState(self.receiver, deal['dealId'], ['NTR'], 'STATE:PTC')
            self.assertESMAReportingState(self.receiver, deal['dealId'], ['NTR', 'NTR'], 'STATE:CONF')
            self.assertHKMAReportingState(self.receiver, deal['dealId'], ['NTR'], 'STATE:PTC')
            self.assertHKMAReportingState(self.receiver, deal['dealId'], ['NTR', 'NTR'], 'STATE:CONF')
            self.assertJFSAReportingState(self.receiver, deal['dealId'], ['NTR'], 'STATE:PTC')
            self.assertJFSAReportingState(self.receiver, deal['dealId'], ['NTR', 'NTR'], 'STATE:CONF')

        self.receiver.bic, self.receiver_ss.bic = 'B_REP', 'A_REP'
        self.setRCP(self.receiver, self.receiver_ss)
        with SetDFData(self, every='Yes if RCP', everyESMA='Yes if ESMA', everyHKMA='Yes if HKMA', everyJFSA='Yes if JFSA', opv='Electronic',reportableHKMA=True):
            # Submit with OPV set/OPC unset: We expect RT|(verified)PET NEW TRADE
            deal = CompleteDirectDeal(self.receiver, self.receiver_ss, path, **self.extArgs({'override': SetManualConf}))
            # Update to set OPC, we now expect CONF NEW TRADE.
            # FIXME: Shouldn't this resend RT/PET?
            self.receiver.pd.swOffPlatformConfirmationType='Electronic'
            deal = CompleteDirectDeal(self.receiver, self.receiver_ss, path, **self.extArgs({'override': SetManualConf}))
            for rt in ('RT', 'PET', 'CONF'):
                self.assertDFReportingState(self.receiver, deal['dealId'], ['NTR'], rt)

            self.assertESMAReportingState(self.receiver, deal['dealId'], ['NTR'], 'STATE:PTC')
            self.assertESMAReportingState(self.receiver, deal['dealId'], ['NTR'], 'STATE:CONF')
            self.assertHKMAReportingState(self.receiver, deal['dealId'], ['NTR'], 'STATE:PTC')
            self.assertHKMAReportingState(self.receiver, deal['dealId'], ['NTR'], 'STATE:CONF')
            self.assertJFSAReportingState(self.receiver, deal['dealId'], ['NTR'], 'STATE:PTC')
            self.assertJFSAReportingState(self.receiver, deal['dealId'], ['NTR'], 'STATE:CONF')

    # this test is currently failing because when it hits the conf which is out of jurisdiction
    # it goes and cancels the STATE:PTC
    # old behaviour was that if there was a STATE:PTC and the STATE:CONF was taken out of jurisdiction
    # then the STATE:PTC would remain. On the other hand if an affirm with changes then next time round
    # the STATE:PTC would be cancelled. The reason is to do with STATE:PTC and STATE:CONF being treated
    # as different when in terms of messaging they aren't.
    # neither ideal but feeling is that I'd rather have the issue below than keep reports after you
    # remove a jurisdiction
    @disabled('Pending MJ work - see comments above test and MWDEV=39212')
    def testMWDEV35398(self):
        path = '{{sample_trades/valid/swdml/4.2/SingleCurrencyInterestRateSwap/o_STUB_FLOAT_ONLY.xml.swdml.xml}}'

        self.sender.bic, self.receiver.bic = 'A_JFRS', 'B_JFRS'
        self.setRCP(self.sender, self.receiver)
        with SetDFData(self, every='Do Not Report', everyJFSA='Yes if JFSA'):
            self.sender.pd.swJFSAReporting.swReportCONF = 'Do Not Report'
            deal = CompleteDirectDeal(self.sender, self.receiver, path, **self.fnArgs())
            for rt in ['STATE:PTC', 'STATE:CONF']:
                self.assertJFSAReportingState(self.sender, deal['dealId'], ['NTR'] if rt == 'STATE:PTC' else [], rt)
                self.assertJFSAReportingState(self.receiver, deal['dealId'], ['NTR'] if rt == 'STATE:CONF' else [], rt)

if __name__ == "__main__":
    RunTestsIfEnabled()

