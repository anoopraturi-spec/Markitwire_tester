"""API test script for rates DTCC GTR reporting eligibility."""

from rates_gtr import *
from pyapi.swxml import Parse, GetValue, SetValue, Print
from pyapi.mwxml.mwcancellation import cancellation
from pyapi.mwxml.mwExercise import GetPhysicalExerciseXml, swaptionExerciseReportingDetails, swUniqueTransactionId
from pyapi.mwxml.mwadditionalPayment import MakeAdditionalPayment
from pyapi.deal import CompleteSwaptionExercise, CompleteSwaptionCashExercise, CompleteUnderlyingDeal, CompletePostTradeEvent
from test_common import disabled


class TestEURatesGTR_1(RatesReportingBase):

    community_id = 14
    users_config = {
        'permissions': ['SingleSidedDeal.Trade', 'ReportingESMATab.Nothing', 'TrackerViewer.Use'],
        'reporting_les': True,
    }

    users = {
        'receiver_ss': 'singlesidedAssu1',
        'receiver': 'bankAdapi1',
        'enduser2': 'enduserBeut1',
        'enduser': 'enduserAeut1',
        }

    path = '{{sample_trades/valid/swdml/4.2/SingleCurrencyInterestRateSwap/o_STUB_FLOAT_ONLY.xml.swdml.xml}}'

    ## temp this is need to pick up correct LE visibility
    def isVisible(self,le):
        return super(TestEURatesGTR_1, self).isVisible(le) or le.endswith("REP_SSP")

    def testSingleSided(self):
        """Test EU -->single sided deal """
        self.enduser.bic, self.receiver_ss.bic = 'A6_REP', 'A6_REP'
        self.setRCP(self.enduser, self.receiver_ss)
        with SetDFData(self, every='Yes if RCP'):
            deal = CompleteDirectDeal(self.enduser, self.receiver_ss, self.path, **self.extArgs({'override': SetManualConf}))
            for rt in ('RT', 'PET', 'CONF', 'STATE'):
                self.assertDFReportingState(self.enduser, deal['dealId'], ['NTR',] if rt == 'RT' else [], rt)

        with SetDFData(self, every='Yes if RCP', opv='Electronic'):
            # Submit with OPV set/OPC unset: We expect RT|(verified)PET NEW TRADE
            deal = CompleteDirectDeal(self.enduser, self.receiver_ss, self.path, **self.extArgs({'override': SetManualConf}))
            # Update to set OPC, we now expect CONF NEW TRADE.
            # FIXME: Shouldn't this resend RT/PET?
            self.enduser.pd.swOffPlatformConfirmationType='Electronic'
            deal = CompleteDirectDeal(self.enduser, self.receiver_ss, self.path, **self.extArgs({'override': SetManualConf}))
            for rt in ('RT', 'PET', 'CONF'):
                self.assertDFReportingState(self.enduser, deal['dealId'], ['NTR'], rt)


    def testSingleSidedConfirmationTime(self):
        """Test EU -->single sided deal """
        self.enduser.bic, self.receiver_ss.bic = 'A1', 'A6_REP'
        self.setRCP(self.enduser, self.receiver_ss)

        le_filter = (self.receiver_ss.bic,) if self.receiver_ss.reporting else (self.enduser.bic,)

        with SetDFData(self, every='Yes if RCP'):
            self.enduser.pd.swOffPlatformVerificationType='Electronic'
            self.enduser.pd.swOffPlatformConfirmationType='Electronic'
            deal = CompleteDirectDeal(self.enduser, self.receiver_ss, self.path, **self.extArgs({'override': SetManualConf}))
            for rt, expected in (('RT',['NTR']), ('PET', ['NTR']), ('CONF',['NTR'])):
                self.assertDFReportingState(self.enduser, deal['dealId'], expected, rt, leFilter=le_filter)
            swml = self.enduser.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
            confTSPath = '//swml:swTimestamps/swml:swConfirmed'
            self.assertTrue(GetValue(swml, confTSPath) is not None)

    def testDoubleSidedOK(self):
        """Test EU (with TI)--> double sided deal (should succeed) """
        self._checkAPIStatus(self.enduser, 'A5',self.receiver, 'A1', False, None, self.path)

    def testEndUser(self):
        """Test End User --> End User (should fail) """
        self._checkAPIStatus(self.enduser, 'A6_REP',self.enduser2, 'B1', True, swig_pyapi.SWERR_ActionUnavailable, self.path)

    def _checkAPIStatus(self, sender, senderLE, receiver, receiverLE, shouldFail, expectedError, path):
        sender.bic, receiver.bic = senderLE, receiverLE
        self.setRCP(sender, receiver)
        deal = None
        with AssertAPIErrorIf(shouldFail, expectedError):
            with SetDFData(self, every='Yes if RCP'):
                deal = CompleteDirectDeal(sender, receiver, path, **self.fnArgs())#{'override': SetManualConf}))
        return deal

    def testSingleSidedNotRCP(self):
        """Test single sided deal SS not RCP"""
        #the single sided users get "_SSP" appended to the LE by framework
        self._testSingleSidedImpl(self.enduser, 'A6_REP', self.receiver_ss, 'A6_REP')

    def testSingleSidedAsRCP(self):
        """Test single sided deal SS is RCP"""
        #the single sided users get "_SSP" appended to the LE by framework
        self._testSingleSidedImpl(self.enduser, 'A1', self.receiver_ss, 'A6_REP')

    ## bank case MWDEV-34258
    def testSingleSidedBankVsSSP(self):
        """Test single sided deal SS not RCP"""
        #the single sided users get "_SSP" appended to the LE by framework
        self._testSingleSidedImpl(self.receiver, 'A_REP', self.receiver_ss, 'A_REP')

    ## bank case MWDEV-34258
    def testSingleSidedBankVsSSPAsRCP(self):
        """Test single sided deal with SS as RCP"""
        #the single sided users get "_SSP" appended to the LE by framework
        self._testSingleSidedImpl(self.receiver, 'A1', self.receiver_ss, 'A6_REP')

    def _testSingleSidedImpl(self, sender, senderLE, receiver, receiverLE):
        sender.bic, receiver.bic = senderLE, receiverLE
        self.setRCP(sender, receiver)

        le_filter = (receiver.bic,) if receiver.reporting else (sender.bic,)

        with SetDFData(self, every='Yes if RCP'):
            # Submit with OPV/OPC unset: We expect RT NEW TRADE only
            deal = CompleteDirectDeal(sender, receiver, self.path, **self.extArgs({'override': SetManualConf}))

            # Uni-amend to set OPC - we expect another RT NEW TRADE and a CONF NEW TRADE
            deal['sender'] = sender.DealUpdate(deal['sender'], SinkUpdate(swPrivateData(swOffPlatformConfirmationType='Electronic')))
            # Uni-amend to set OPV - we expect another RT|CONF NEW TRADE and a PET NEW TRADE
            deal['sender'] = sender.DealUpdate(deal['sender'], SinkUpdate(swPrivateData(swOffPlatformVerificationType='Electronic')))
            for rt, expected in (('RT', ['NTR','NTR','NTR']), ('PET', ['NTR']), ('CONF', ['NTR', 'NTR']), ('STATE', [])):
                self.assertDFReportingState(sender, deal['dealId'], expected, rt, leFilter=le_filter)

        with SetDFData(self, every='Yes if RCP'):
            sender.pd.swOffPlatformVerificationType='Electronic'
            sender.pd.swOffPlatformConfirmationType='Electronic'
            deal = CompleteDirectDeal(sender, receiver, self.path, **self.extArgs({'override': SetManualConf}))
            for rt, expected in (('RT',['NTR']), ('PET', ['NTR']), ('CONF',['NTR'])):
                self.assertDFReportingState(sender, deal['dealId'], expected, rt, leFilter=le_filter)

    @gen_curried_tests(case=[('A_REP', 'A6_REP'),('A1', 'A6_REP')])
    def testAmendErrorCorrectUSI(self, case):
        """Test amendment (ErrorCorrection) where USI is changed (MWDEV-35986) """

        # Error correct a new deal to change the USI
        self.receiver.bic, self.receiver_ss.bic = case
        self.setRCP(self.receiver, self.receiver_ss)
        with SetDFData(self, every='Yes if RCP', voluntary=True):
            self.receiver.pd.swOffPlatformVerificationType='Electronic'
            self.receiver.pd.swOffPlatformConfirmationType='Electronic'
            deal = CompleteDirectDeal(self.receiver, self.receiver_ss, self.path, **self.extArgs({'override': SetManualConf}))
            amendArgs = self.extArgs({'override': SetEC, 'affirmWithSwdml': self.changeUSIFn}, makeId=True) # Note a new USI is used
            deal = CompleteAmendment(self.receiver, self.receiver_ss, deal['sender'], '', **amendArgs)

            # We expect RT|PET|CONF NEW TRADE for the initial deal, then RT|PET|CONF CANCEL TRADE
            # for the major 1 deal due to the error correction, then RT|PET|CONF NEW TRADE for the
            # error corrections with new USI.
            le_filter = (self.receiver_ss.bic,) if self.receiver_ss.reporting else (self.receiver.bic,)
            for rt in ('RT','PET','CONF'):
                expected = ['NTR','CTR','NTR']
                self.assertDFReportingState(self.receiver, deal['dealId'], expected, rt, leFilter=le_filter)
            self.assertDFReportingState(self.receiver, deal['dealId'], [], 'STATE', leFilter=le_filter)

if __name__ == "__main__":
    RunTestsIfEnabled()
