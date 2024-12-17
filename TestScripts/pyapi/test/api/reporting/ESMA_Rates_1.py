__author__ = 'Stephen.Swannell'
""" Enhance functionality from dev's rates_gtr_1.py"""

from mso_get_xml import *
from auto_reporting_base import *
from Trades import *
from pyapi.util import *
from pyapi.deal import CompleteDirectDeal, CompleteAmendment, CompleteAmendToPrimeBrokered
from pyapi.mwxml.mwcancellationFee import MakeCancellationFee
from pyapi.swxml import SetValue, GetValue
from pyapi.mwxml.mwSinkUpdate import *
from pyapi.mwxml.mwPrivateData import *


class ESMA_Rates_1(AutoReportingBase, PrimeBrokeredReportingBase):


    xmlExceptions = os.path.join(MARKITWIRE_QTP_PATH, r'SupportFiles\XMLCompare\MSOXMLCompare_XPathExceptions.txt')
    envName = os.environ.get('SW_UNIT_TEST_DB')
    mso = mso_get_xml(envName)

    print envName

    users = { 'sender'          : 'SRTbankAdapi1_ES3',
              'receiver'        : 'SRTbankBdapi1_ES3',
              'receiver_ss'     : 'SRTsinglesidedAssu1_ES3',
              'incoming'        : 'SRTbankCdapi1_ES3',
              'senderTransfer'  : 'SRTbankAdapi1_ESTransfer',
              'receiverTransfer': 'SRTbankBdapi1_ESTransfer'}


    #trades = getattr(TradeFiles, 'rates_swdml')
    trades = getattr(TradeFiles, 'irs_swdml')
    #trades = getattr(TradeFiles, 'ois_swdml')

    permissionFiles =[os.path.join(MARKITWIRE_QTP_PATH, r'TestPermissions\Reporting\pyapi\ESMA\ESMA_PartSetup_Rates.txt'),
                      os.path.join(MARKITWIRE_QTP_PATH, r'TestPermissions\Reporting\pyapi\ESMA\ESMA_RepSetup_Rates.txt'),
                      os.path.join(MARKITWIRE_QTP_PATH, r'TestPermissions\Reporting\pyapi\ESMA\ESMA_Cancel_Rates.txt'),
                      os.path.join(MARKITWIRE_QTP_PATH, r'TestPermissions\Reporting\pyapi\ESMA\ESMA_Direct2SingleSided_Rates.txt'),
                      os.path.join(MARKITWIRE_QTP_PATH, r'TestPermissions\Reporting\pyapi\ESMA\ESMA_AmendToPB_Rates.txt'),
                      os.path.join(MARKITWIRE_QTP_PATH, r'TestPermissions\Reporting\pyapi\ESMA\ESMA_Transfer_Rates.txt'),
                      ]

    permissionDelay = 20


    @gen_curried_tests(trade=trades)
    def test_ESMA_Cancel(self, trade):
        """Test a cancellation of a direct deal"""
        try:
            """Setup reporting"""
            self.sender.defaultLE, self.receiver.defaultLE = 'SRTBKLEA_ES3', 'SRTBKLEB_ES3'
            self.sender.bic, self.receiver.bic = self.sender.defaultLE, self.receiver.defaultLE
            self.sender.pd = self.receiver.pd = '<PrivateData/>'

            """New deal to released"""
            deal = CompleteDirectDeal(self.sender, self.receiver, trade)

            """cancellation"""
            cancelFee = MakeCancellationFee(123, 'GBP', '2013-01-21', 'GBLO')
            deal['sender'] = self.sender.SubmitCancellation(deal['sender'], cancelFee, self.sender.pd, self.receiver, 'cancel msg')

            """check reports"""
            notifCrit = {'dealId': deal['dealId'],
                         'majorVer': 1}
            self.waitForReportInfoNotification(self.sender, notifCrit, (ESMA), 'STATE:PTC', reportStatus='Requested')
            #FIXME: Shouldnt cancel create a PTC?
            self.assertESMAReports(self.sender, deal['dealId'], ['NTR'], 'STATE:PTC', reportChecks={'MajorVersion': ['1']}, reportStatus='Requested')
            self.assertESMAReports(self.receiver, deal['dealId'], [], 'STATE:PTC', reportStatus='Requested')

            """affirm cancellation"""
            deal['receiver'] = self.receiver.waitFor({'dealId':deal['dealId'], 'contractState':'Cancelled', 'newState':swig_pyapi.SWDS_PendingDirectDealWithMe})['dvh']
            deal['receiver'] = self.receiver.DealPickup(deal['receiver'], self.receiver.pd)
            deal['receiver'] = self.receiver.DealAffirm(deal['receiver'], '', self.receiver.pd, '')
            deal['sender'] = self.sender.waitFor({'dealId':deal['dealId'], 'newStateStr':'Done', 'contractState':'Cancelled', 'newState':swig_pyapi.SWDS_AffirmedDeal})['dvh']

            """check reports"""
            notifCrit = {'dealId': deal['dealId'],
                         'majorVer': 2}
            self.waitForReportInfoNotification(self.sender, notifCrit, (ESMA), 'STATE:CONF', reportStatus='Requested')
            reportChecks = {'MajorVersion': ['1',            '2'],
                            'AssetClass':   ['InterestRate', 'InterestRate'],
                            'Verification': ['Electronic',   'Electronic'],
                            'EventID':      ['',             'MWMV2']}
            self.assertESMAReports(self.sender, deal['dealId'], ['NTR', 'NEX'], 'STATE:CONF', reportChecks=reportChecks, reportStatus='Requested')
            self.assertESMAReports(self.receiver, deal['dealId'], ['NTR', 'NEX'], 'STATE:CONF', reportChecks=reportChecks, reportStatus='Requested')

            deal['sender'] = self.sender.waitFor({'dealId': deal['dealId'], 'contractState': 'Cancelled', 'newStateStr': 'Done'})['dvh']
            deal['sender'] = self.sender.DealRelease(deal['sender'], self.sender.pd)
            deal['receiver'] = self.receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'Cancelled', 'newStateStr': 'Done'})['dvh']
            deal['receiver'] = self.receiver.DealRelease(deal['receiver'], self.receiver.pd)

            """baseline comparisons"""
            notifCrit = {'dealId': deal['dealId'],
                         'majorVer': 1}
            self.waitForReportInfoNotification(self.sender, notifCrit, (ESMA), 'STATE:PTC')
            self.waitForReportInfoNotification(self.sender, notifCrit, (ESMA), 'STATE:CONF')
            notifCrit = {'dealId': deal['dealId'],
                         'majorVer': 2}
            self.waitForReportInfoNotification(self.sender, notifCrit, (ESMA), 'STATE:PTC')
            self.waitForReportInfoNotification(self.sender, notifCrit, (ESMA), 'STATE:CONF')

            kwargs = {'venues': [ESMA]}
            kwargs.update({'baseline': os.path.join(REP_BASELINE_FILES_PATH, r'RATES\pyapi\test_ESMA_Cancel\Sender_Cancel.csv')})
            self.compareESMAReportingDetails(self.sender, deal['dealId'], **kwargs)
            kwargs.update({'baseline': os.path.join(REP_BASELINE_FILES_PATH, r'RATES\pyapi\test_ESMA_Cancel\Receiver_Cancel.csv')})
            self.compareESMAReportingDetails(self.receiver, deal['dealId'], **kwargs)
        except RepCompException, e:
            print 'RepCompException: %s' % str(e)
            pass
        finally:
            self.outputRepCompFailures()

    @gen_curried_tests(trade=trades)
    def test_ESMA_AmendPartialTermination(self, trade):
        """Test amendment (PartialTermination)"""
        try:
            """Setup reporting"""
            self.sender.defaultLE, self.receiver.defaultLE = 'SRTBKLEA_ES3', 'SRTBKLEB_ES3'
            self.sender.bic, self.receiver.bic = self.sender.defaultLE, self.receiver.defaultLE
            self.sender.pd = self.receiver.pd = '<PrivateData/>'

            """New deal to released"""
            deal = CompleteDirectDeal(self.sender, self.receiver, trade, **self.fnArgs(venues=(ESMA)))

            """amendment (partial termination)"""
            values = { '//fpml:swapStream[1]//fpml:notionalStepSchedule/fpml:initialValue': 10000,
                       '//fpml:swapStream[2]//fpml:notionalStepSchedule/fpml:initialValue': 10000,
                       '//swml:swStructuredTradeDetails/swml:swExtendedTradeDetails/swml:swAmendmentType': 'PartialTermination' }

            deal = CompleteAmendment(self.sender, self.receiver, deal['sender'], trade, submitOnly=True, override=values)

            """check reports"""
            notifCrit = {'dealId': deal['dealId'],
                         'majorVer': 1}
            self.waitForReportInfoNotification(self.sender, notifCrit, (ESMA), 'STATE:PTC', reportStatus='Requested')
            self.assertESMAReports(self.sender, deal['dealId'], ['NTR', 'NTR'], 'STATE:PTC', reportChecks={'MajorVersion': ['1', '2']}, reportStatus='Requested')
            self.assertESMAReports(self.receiver, deal['dealId'], [], 'STATE:PTC', reportStatus='Requested')

            """affirm amendment"""
            deal['receiver'] = self.receiver.DealPickup(deal['receiver'], self.receiver.pd)
            deal['receiver'] = self.receiver.DealAffirm(deal['receiver'], '', self.receiver.pd, '')
            deal['sender'] = self.sender.waitFor({'dealId':deal['dealId'], 'newStateStr':'Done', 'contractState':'Amended', 'newState':swig_pyapi.SWDS_AffirmedDeal})['dvh']

            """check reports"""
            notifCrit = {'dealId': deal['dealId'],
                         'majorVer': 1}
            self.waitForReportInfoNotification(self.sender, notifCrit, (ESMA), 'STATE:CONF', reportStatus='Requested')
            reportChecks = {'MajorVersion': ['1',            '2'],
                            'AssetClass':   ['InterestRate', 'InterestRate'],
                            'Verification': ['Electronic',   'Electronic'],
                            'EventID':      ['',             'MWMV2']}
            self.assertESMAReports(self.sender, deal['dealId'], ['NTR', 'NTR'], 'STATE:CONF', reportChecks=reportChecks, reportStatus='Requested')
            self.assertESMAReports(self.receiver, deal['dealId'], ['NTR', 'NTR'], 'STATE:CONF', reportChecks=reportChecks, reportStatus='Requested')

            deal['sender'] = self.sender.waitFor({'dealId': deal['dealId'], 'contractState': 'Amended', 'newStateStr': 'Done'})['dvh']
            deal['sender'] = self.sender.DealRelease(deal['sender'], self.sender.pd)
            deal['receiver'] = self.receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'Amended', 'newStateStr': 'Done'})['dvh']
            deal['receiver'] = self.receiver.DealRelease(deal['receiver'], self.receiver.pd)

            """baseline comparisons"""
            notifCrit = {'dealId': deal['dealId'],
                         'majorVer': 1}
            self.waitForReportInfoNotification(self.sender, notifCrit, (ESMA), 'STATE:PTC')
            self.waitForReportInfoNotification(self.sender, notifCrit, (ESMA), 'STATE:CONF')
            notifCrit = {'dealId': deal['dealId'],
                         'majorVer': 2}
            self.waitForReportInfoNotification(self.sender, notifCrit, (ESMA), 'STATE:PTC')
            self.waitForReportInfoNotification(self.sender, notifCrit, (ESMA), 'STATE:CONF')
            kwargs = {'venues': [ESMA]}
            kwargs.update({'baseline': os.path.join(REP_BASELINE_FILES_PATH, r'RATES\pyapi\test_ESMA_AmendPartialTermination\Sender_PartialTerm.csv')})
            self.compareESMAReportingDetails(self.sender, deal['dealId'], **kwargs)
            kwargs.update({'baseline': os.path.join(REP_BASELINE_FILES_PATH, r'RATES\pyapi\test_ESMA_AmendPartialTermination\Receiver_PartialTerm.csv')})
            self.compareESMAReportingDetails(self.receiver, deal['dealId'], **kwargs)
        except RepCompException, e:
            print 'RepCompException: %s' % str(e)
            pass
        finally:
            self.outputRepCompFailures()

    @gen_curried_tests(trade=trades, action=['B_PkupWdraw', 'B_Reject', 'A_Wdraw'])
    def test_ESMA_RejectWithdraw(self, trade, action):
        """TSF-6346: ESMA: Rates - Reject/Withdraw test in pyapi"""
        try:
            """Setup reporting"""
            self.sender.defaultLE, self.receiver.defaultLE = 'SRTBKLEA_ES3', 'SRTBKLEB_ES3'
            self.sender.bic, self.receiver.bic = self.sender.defaultLE, self.receiver.defaultLE
            self.sender.pd = self.receiver.pd = '<PrivateData/>'

            self.sender.verbose = True

            """New deal to released"""
            deal = CompleteDirectDeal(self.sender, self.receiver, trade, submitOnly=True)
            print deal

            """check reports"""
            notifCrit = {'dealId': deal['dealId'],
                         'majorVer': 1}
            self.waitForReportInfoNotification(self.sender, notifCrit, (ESMA), 'STATE:PTC', reportStatus='Requested')
            self.assertESMAReports(self.sender, deal['dealId'], ['NTR'], 'STATE:PTC', reportChecks={'MajorVersion': ['1']}, reportStatus='Requested')
            self.assertESMAReports(self.receiver, deal['dealId'], [], 'STATE:PTC', reportStatus='Requested')

            """Reject/withdraw"""
            if action == 'B_PkupWdraw':
                deal['receiver'] = self.receiver.DealPickup(deal['receiver'], self.receiver.pd)
                deal['receiver'] = self.receiver.DealWithdraw(deal['receiver'])
                deal['sender'] = self.sender.waitFor({'dealId':deal['dealId'], 'newStateStr':'Withdrawn', 'contractState':'New'})['dvh']
                deal['sender'] = self.sender.waitFor({'dealId': deal['dealId'], 'newStateStr':'Cancelled'})['dvh']
                deal['sender'] = self.sender.DealAcknowledge(deal['sender'])
            if action == 'B_Reject':
                deal['receiver'] = self.receiver.DealReject(deal['receiver'], "Rejected")
                deal['sender'] = self.sender.waitFor({'dealId':deal['dealId'], 'newStateStr':'Withdrawn', 'contractState':'New'})['dvh']
                deal['sender'] = self.sender.waitFor({'dealId': deal['dealId'], 'newStateStr':'Cancelled'})['dvh']
                deal['sender'] = self.sender.DealAcknowledge(deal['sender'])
            if action == 'A_Wdraw':
                deal['sender'] = self.sender.DealWithdraw(deal['sender'])
                deal['sender'] = self.sender.waitFor({'dealId':deal['dealId'], 'newStateStr':'Withdrawn', 'contractState':'New'})['dvh']

            """check reports"""
            notifCrit = {'dealId': deal['dealId'],
                         'majorVer': 1}
            self.waitForReportInfoNotification(self.sender, notifCrit, (ESMA), 'STATE:PTC', reportStatus='Requested', assetClass='InterestRate', transType='Trade', transMode='Cancel')
            self.assertESMAReports(self.sender, deal['dealId'], ['NTR', 'CTR'], 'STATE:PTC', reportChecks={'MajorVersion': ['1', '1']}, reportStatus='Requested')
            self.assertESMAReports(self.receiver, deal['dealId'], [], 'STATE:PTC', reportStatus='Requested')

            self.assertESMAReports(self.sender, deal['dealId'], [], 'STATE:CONF', reportStatus='Requested')
            self.assertESMAReports(self.receiver, deal['dealId'], [], 'STATE:CONF', reportStatus='Requested')

            """baseline comparisons"""
            notifCrit = {'dealId': deal['dealId'],
                         'majorVer': 1}
            self.waitForReportInfoNotification(self.sender, notifCrit, (ESMA), 'STATE:PTC', assetClass='InterestRate', transType='Trade', transMode='New')
            self.waitForReportInfoNotification(self.sender, notifCrit, (ESMA), 'STATE:PTC', assetClass='InterestRate', transType='Trade', transMode='Cancel')
            kwargs = {'venues': [ESMA]}
            kwargs.update({'baseline': os.path.join(REP_BASELINE_FILES_PATH, r'RATES\pyapi\test_ESMA_RejectWithdraw\Sender_RejectWithdraw.csv')})
            self.compareESMAReportingDetails(self.sender, deal['dealId'], **kwargs)
            kwargs.update({'baseline': os.path.join(REP_BASELINE_FILES_PATH, r'RATES\pyapi\test_ESMA_RejectWithdraw\Receiver_RejectWithdraw.csv')})
            self.compareESMAReportingDetails(self.receiver, deal['dealId'], **kwargs)
        except RepCompException, e:
            print 'RepCompException: %s' % str(e)
            pass
        finally:
            self.outputRepCompFailures()

    @gen_curried_tests(trade=trades)
    def test_ESMA_Direct2SingleSided(self, trade):
        """TSF-6351 ESMA: Rates - Direct Deal to SSP in pyapi"""
        try:
            """Setup reporting"""
            self.sender.defaultLE, self.receiver_ss.defaultLE = 'SRTBKLEA_ES3', 'SRTSSLEA_ES3_SSP'
            self.sender.bic, self.receiver_ss.bic = self.sender.defaultLE, self.receiver_ss.defaultLE
            self.sender.pd = self.receiver_ss.pd = PrivateData(swOffPlatformConfirmationType='Electronic')

            """New deal to released"""
            deal = CompleteDirectDeal(self.sender, self.receiver_ss, trade, submitOnly=True, override=lambda swdml: SetValue(swdml, '//swml:swManualConfirmationRequired', 'true'))

            """check reports"""
            notifCrit = {'dealId': deal['dealId'],
                         'majorVer': 1}
            self.waitForReportInfoNotification(self.sender, notifCrit, (ESMA), 'STATE:PTC', reportStatus='Requested')
            self.assertESMAReports(self.sender, deal['dealId'], ['NTR'], 'STATE:PTC', reportChecks={'MajorVersion': ['1']}, reportStatus='Requested')
            self.assertESMAReports(self.sender, deal['dealId'], ['NTR'], 'STATE:CONF', reportChecks={'MajorVersion': ['1']}, reportStatus='Requested')

            """baseline comparisons"""
            notifCrit = {'dealId': deal['dealId'],
                         'majorVer': 1}
            self.waitForReportInfoNotification(self.sender, notifCrit, (ESMA), 'STATE:PTC')
            self.waitForReportInfoNotification(self.sender, notifCrit, (ESMA), 'STATE:CONF')
            kwargs = {'venues': [ESMA]}
            kwargs.update({'baseline': os.path.join(REP_BASELINE_FILES_PATH, r'RATES\pyapi\test_ESMA_Direct2SingleSided\Sender_Direct2SingleSided.csv')})
            self.compareESMAReportingDetails(self.sender, deal['dealId'], **kwargs)
        except RepCompException, e:
            print 'RepCompException: %s' % str(e)
            pass
        finally:
            self.outputRepCompFailures()

    @gen_curried_tests(trade=trades)
    def test_ESMA_AmendToPB(self, trade):
        """TSF-6349: ESMA: Rates - Biamend to PB test in pyapi"""
        try:
            """Setup reporting"""
            self.sender.defaultLE, self.receiver.defaultLE, self.incoming.defaultLE = 'SRTBKLEA_ES3', 'SRTBKLEB_ES3', 'SRTBKLEC_ES3'
            self.sender.bic, self.receiver.bic, self.incoming.bic = self.sender.defaultLE, self.receiver.defaultLE, self.incoming.defaultLE
            self.sender.pd = self.receiver.pd = self.incoming.pd = '<PrivateData/>'

            """New deal to released"""
            deal = CompleteDirectDeal(self.sender, self.receiver, trade)

            """amendment to primebrokered deal"""
            eb, pb, eu = self.sender, self.incoming, self.receiver
            eb.verbose = True
            pb.verbose = True
            eu.verbose = True
            deal = CompleteAmendToPrimeBrokered(eb, eu, pb, deal['sender'], trade, submitOnly=True)
            parent, ebchild, euchild = deal['parent'], deal['ebchild'], deal['euchild']

            """check reports"""
            notifCrit = {'dealId': parent['dealId'],
                         'majorVer': 1}
            self.waitForReportInfoNotification(self.sender, notifCrit, (ESMA), 'STATE:PTC', reportStatus='Requested')
            self.assertESMAReports(eb, parent['dealId'], ['NTR'], 'STATE:PTC', reportChecks={'MajorVersion': ['1']}, reportStatus='Requested')
            self.assertESMAReports(eu, parent['dealId'], [], 'STATE:PTC', reportStatus='Requested')
            self.assertESMAReports(pb, parent['dealId'], [], 'STATE:PTC', reportStatus='Requested')

            parent['primeBroker'] = pb.DealPickup(parent['primeBroker'], pb.pd)
            parent['endUser'] = eu.waitFor({'dealId':parent['dealId'], 'newState':swig_pyapi.SWDS_PendingDirectDealWithMe})['dvh']
            parent['endUser'] = eu.DealPickup(parent['endUser'], eu.pd)
            parent['endUser'] = eu.DealAffirm(parent['endUser'], '', eu.pd, '')
            parent['primeBroker'] = pb.waitFor({'dealId':parent['dealId'], 'newState':swig_pyapi.SWDS_PrimeBrokerAgreed})['dvh']
            parent['primeBroker'] = pb.DealAccept(parent['primeBroker'], pb.pd)
            #parent['primeBroker'] = pb.DealAffirm(parent['primeBroker'], '', pb.pd, '')
            ebchild['dealId'] = eb.waitFor({'swPrimeBrokerTradeId': parent['dealId'], 'contractState': 'New-PrimeBrokered', 'newState': swig_pyapi.SWDS_AwaitingCptyAction, 'newStateStr': 'Pending'})['dealId']
            euchild['dealId'] = eu.waitFor({'swPrimeBrokerTradeId': parent['dealId'], 'contractState': 'New-PrimeBrokered', 'newState': swig_pyapi.SWDS_AwaitingCptyAction, 'newStateStr': 'Pending'})['dealId']

            """check reports"""
            notifCrit = {'dealId': parent['dealId'],
                         'majorVer': 2}
            self.waitForReportInfoNotification(eb, notifCrit, (ESMA), 'STATE:PTC', reportStatus='Requested', assetClass='InterestRate', transType='Trade', transMode='Cancel')
            self.assertESMAReports(eb, parent['dealId'], ['NTR','NEX'], 'STATE:CONF', reportChecks={'MajorVersion': ['1', '1']}, reportStatus='Requested')
            self.assertESMAReports(eu, parent['dealId'], ['NTR','NEX'], 'STATE:CONF', reportStatus='Requested')
            self.assertESMAReports(pb, parent['dealId'], [], 'STATE:CONF', reportStatus='Requested')

            notifCrit = {'dealId': ebchild['dealId'],
                         'majorVer': 1}
            self.waitForReportInfoNotification(pb, notifCrit, (ESMA), 'STATE:PTC', reportStatus='Requested', assetClass='InterestRate', transType='Trade', transMode='New')
            self.assertESMAReports(eb, ebchild['dealId'], [], 'STATE:PTC', reportStatus='Requested')
            self.assertESMAReports(pb, ebchild['dealId'], ['NTR'], 'STATE:PTC', reportStatus='Requested')

            notifCrit = {'dealId': euchild['dealId'],
                         'majorVer': 1}
            self.waitForReportInfoNotification(pb, notifCrit, (ESMA), 'STATE:PTC', reportStatus='Requested', assetClass='InterestRate', transType='Trade', transMode='New')
            self.assertESMAReports(eu, euchild['dealId'], [], 'STATE:PTC', reportStatus='Requested')
            self.assertESMAReports(pb, euchild['dealId'], ['NTR'], 'STATE:PTC', reportStatus='Requested')

            """pb affirm child trades"""
            ebchild['primeBroker'] = GetLatestDVH(pb, ebchild['dealId'], major=swig_pyapi.SWS_LATESTVERSION)
            ebchild['primeBroker'] = pb.DealAffirm(ebchild['primeBroker'], '', pb.pd, '')

            euchild['primeBroker'] = GetLatestDVH(pb, euchild['dealId'], major=swig_pyapi.SWS_LATESTVERSION)
            euchild['primeBroker'] = pb.DealAffirm(euchild['primeBroker'], '', pb.pd, '')

            ebchild['execBroker'] = eb.waitFor({'dealId': ebchild['dealId'], 'contractState': 'New-PrimeBrokered', 'newStateStr': 'Done'})['dvh']
            euchild['endUser'] = eu.waitFor({'dealId': euchild['dealId'], 'contractState': 'New-PrimeBrokered', 'newStateStr': 'Done'})['dvh']

            """check reports"""
            notifCrit = {'dealId': ebchild['dealId'],
                         'majorVer': 1}
            self.waitForReportInfoNotification(eb, notifCrit, (ESMA), 'STATE:CONF', reportStatus='Requested')
            self.assertESMAReports(eb, ebchild['dealId'], ['NTR'], 'STATE:CONF', reportStatus='Requested')
            self.assertESMAReports(pb, ebchild['dealId'], ['NTR'], 'STATE:CONF', reportStatus='Requested')

            notifCrit = {'dealId': euchild['dealId'],
                         'majorVer': 1}
            self.waitForReportInfoNotification(eu, notifCrit, (ESMA), 'STATE:CONF', reportStatus='Requested')
            self.assertESMAReports(eu, euchild['dealId'], ['NTR'], 'STATE:CONF', reportStatus='Requested')
            self.assertESMAReports(pb, euchild['dealId'], ['NTR'], 'STATE:CONF', reportStatus='Requested')

            """baseline comparisons"""
            notifCrit = {'dealId': parent['dealId'],
                         'majorVer': 2}
            self.waitForReportInfoNotification(eb, notifCrit, (ESMA), 'STATE:CONF')

            kwargs = {'venues': [ESMA]}
            kwargs.update({'baseline': os.path.join(REP_BASELINE_FILES_PATH, r'RATES\pyapi\test_ESMA_AmendToPB\eb_parent.csv')})
            self.compareESMAReportingDetails(eb, parent['dealId'], **kwargs)
            kwargs.update({'baseline': os.path.join(REP_BASELINE_FILES_PATH, r'RATES\pyapi\test_ESMA_AmendToPB\pb_parent.csv')})
            self.compareESMAReportingDetails(pb, parent['dealId'], **kwargs)
            kwargs.update({'baseline': os.path.join(REP_BASELINE_FILES_PATH, r'RATES\pyapi\test_ESMA_AmendToPB\eu_parent.csv')})
            self.compareESMAReportingDetails(eu, parent['dealId'], **kwargs)

            notifCrit = {'dealId': ebchild['dealId'],
                         'majorVer': 1}
            self.waitForReportInfoNotification(eb, notifCrit, (ESMA), 'STATE:CONF')
            kwargs.update({'baseline': os.path.join(REP_BASELINE_FILES_PATH, r'RATES\pyapi\test_ESMA_AmendToPB\eb_ebchild.csv')})
            self.compareESMAReportingDetails(eb, ebchild['dealId'], **kwargs)
            kwargs.update({'baseline': os.path.join(REP_BASELINE_FILES_PATH, r'RATES\pyapi\test_ESMA_AmendToPB\pb_ebchild.csv')})
            self.compareESMAReportingDetails(pb, ebchild['dealId'], **kwargs)

            notifCrit = {'dealId': euchild['dealId'],
                         'majorVer': 1}
            self.waitForReportInfoNotification(eu, notifCrit, (ESMA), 'STATE:CONF')
            kwargs.update({'baseline': os.path.join(REP_BASELINE_FILES_PATH, r'RATES\pyapi\test_ESMA_AmendToPB\eu_euchild.csv')})
            self.compareESMAReportingDetails(eu, euchild['dealId'], **kwargs)
            kwargs.update({'baseline': os.path.join(REP_BASELINE_FILES_PATH, r'RATES\pyapi\test_ESMA_AmendToPB\pb_euchild.csv')})
            self.compareESMAReportingDetails(pb, euchild['dealId'], **kwargs)
        except RepCompException, e:
            print 'RepCompException: %s' % str(e)
            pass
        finally:
            self.outputRepCompFailures()

    @gen_curried_tests(trade=trades)
    def test_ESMA_Uniamend(self, trade):
        """TSF-6348: ESMA: Rates - Uniamend test in pyapi"""
        try:
            """Setup reporting"""
            self.sender.defaultLE, self.receiver.defaultLE = 'SRTBKLEA_ES3', 'SRTBKLEB_ES3'
            self.sender.bic, self.receiver.bic = self.sender.defaultLE, self.receiver.defaultLE
            self.sender.pd = self.receiver.pd = '<PrivateData/>'

            def doAndCheckDealUpdate(who, whoText, deal, newStateStr, salesCredit, privTradeId):
                """do and check uniamend"""
                deal[whoText] = who.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
                deal[whoText] = who.DealUpdate(deal[whoText], SinkUpdate(swPrivateData(swSalesCredit=salesCredit, swPrivateTradeId=privTradeId)))
                who.waitFor({'dealId': deal['dealId'], 'newStateStr': newStateStr, 'newState': swig_pyapi.SWDS_DealUpdated})

                deal[whoText] = who.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
                swml = who.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal[whoText])
                self.assertEqual(GetValue(swml, '//swml:swPrivateData/swml:swSalesCredit'), salesCredit)
                self.assertEqual(GetValue(swml, '//swml:swPrivateData/swml:swPrivateTradeId'), privTradeId)

            """New deal to released"""
            deal = CompleteDirectDeal(self.sender, self.receiver, trade, submitOnly=True)

            """check reports"""
            notifCrit = {'dealId': deal['dealId'],
                         'majorVer': 1}
            self.waitForReportInfoNotification(self.sender, notifCrit, (ESMA), 'STATE:PTC', reportStatus='Requested')
            self.assertESMAReports(self.sender, deal['dealId'], ['NTR'], 'STATE:PTC', reportChecks={'MajorVersion': ['1']}, reportStatus='Requested')
            self.assertESMAReports(self.receiver, deal['dealId'], [], 'STATE:PTC', reportStatus='Requested')

            """do and check uniamend"""
            doAndCheckDealUpdate(self.sender, 'sender', deal, 'Pending', '11', 'Uniamend_A1')

            """ receiver picksup """
            deal['receiver'] = self.receiver.DealPickup(deal['receiver'], self.receiver.pd)
            self.receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'PickedUp'})

            """do and check uniamend"""
            doAndCheckDealUpdate(self.receiver, 'receiver', deal, 'Pending', '21', 'Uniamend_B1')

            """ receiver affirms """
            deal['receiver'] = self.receiver.DealAffirm(deal['receiver'], '', self.receiver.pd, '')
            self.receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})

            """do and check uniamend"""
            doAndCheckDealUpdate(self.receiver, 'receiver', deal, 'Done', '22', 'Uniamend_B2')

            """ sender done """
            self.sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})

            """do and check uniamend"""
            doAndCheckDealUpdate(self.sender, 'sender', deal, 'Done', '12', 'Uniamend_A2')

            """baseline comparisons"""
            notifCrit = {'dealId': deal['dealId'],
                         'majorVer': 1}
            self.waitForReportInfoNotification(self.sender, notifCrit, (ESMA), 'STATE:PTC')
            self.waitForReportInfoNotification(self.sender, notifCrit, (ESMA), 'STATE:CONF')
            kwargs = {'venues': [ESMA]}
            kwargs.update({'baseline': os.path.join(REP_BASELINE_FILES_PATH, r'RATES\pyapi\test_ESMA_Uniamend\Sender_Uniamend.csv')})
            self.compareESMAReportingDetails(self.sender, deal['dealId'], **kwargs)
            kwargs.update({'baseline': os.path.join(REP_BASELINE_FILES_PATH, r'RATES\pyapi\test_ESMA_Uniamend\Receiver_Uniamend.csv')})
            self.compareESMAReportingDetails(self.receiver, deal['dealId'], **kwargs)
        except RepCompException, e:
            print 'RepCompException: %s' % str(e)
            pass
        finally:
            self.outputRepCompFailures()

    @gen_curried_tests(trade=trades)
    def test_ESMA_Transfer(self, trade):
        """TSF-6347 - Test ESMA Rates Transfer """

        try:
            """Setup reporting"""
            self.sender.defaultLE, self.receiver.defaultLE = 'SRTBKLEA_ES3', 'SRTBKLEB_ES3'
            self.sender.bic, self.receiver.bic = self.senderTransfer.bic, self.receiverTransfer.bic = self.sender.defaultLE, self.receiver.defaultLE

            self.sender.pd = self.senderTransfer.pd = self.receiver.pd = self.receiverTransfer.pd = '<PrivateData/>'


            """New deal to released"""
            deal = CompleteDirectDeal(self.sender, self.receiver, trade, submitOnly=True)
            self.sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Sent'})

            """Sender transfers trade"""
            deal['sender'] = self.sender.DealTransfer(deal['sender'], self.sender.pd, self.senderTransfer, 'Please take this deal')
            deal['senderTransfer'] = self.senderTransfer.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Transferred'})['dvh']

            """check reports"""
            notifCrit = {'dealId': deal['dealId'],
                         'majorVer': 1}
            self.waitForReportInfoNotification(self.sender, notifCrit, (ESMA), 'STATE:PTC', reportStatus='Requested')

            """SenderTransfer picks up transferred trade"""
            deal['senderTransfer'] = self.senderTransfer.DealPickup(deal['senderTransfer'], self.senderTransfer.pd)
            self.senderTransfer.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'TransferPickUp'})

            """ receiver picksup """
            deal['receiver'] = self.receiver.DealPickup(deal['receiver'], self.receiver.pd)
            self.receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'PickedUp'})

            """Receiver transfers trade"""
            deal['receiver'] = self.receiver.DealTransfer(deal['receiver'], self.receiver.pd, self.receiverTransfer, 'Please take this deal')
            deal['receiverTransfer'] = self.receiverTransfer.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Transferred'})['dvh']

            """ReceiverTransfer picks up transferred trade"""
            deal['receiverTransfer'] = self.receiverTransfer.DealPickup(deal['receiverTransfer'], self.receiverTransfer.pd)
            self.receiverTransfer.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'TransferPickUp'})

            """ReceiverTransfer affirms trade"""
            deal['receiverTransfer'] = self.receiverTransfer.DealAffirm(deal['receiverTransfer'], '', self.receiverTransfer.pd, '')

            """check reports"""

            self.waitForReportInfoNotification(self.sender, notifCrit, (ESMA), 'STATE:CONF', reportStatus='Requested')
            self.waitForReportInfoNotification(self.receiver, notifCrit, (ESMA), 'STATE:CONF', reportStatus='Requested')

            """ReceiverTransfer releases trade"""
            deal['receiverTransfer'] = self.receiverTransfer.DealRelease(deal['receiverTransfer'], self.receiverTransfer.pd)
            self.receiverTransfer.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})

            """SenderTransfer releases trade"""
            deal['senderTransfer'] = self.senderTransfer.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})['dvh']
            deal['senderTransfer'] = self.senderTransfer.DealRelease(deal['senderTransfer'], self.senderTransfer.pd)


            """mso xml baseline comparison"""

            self.delayForReports(30)

            expected = os.path.join(MARKITWIRE_QTP_PATH, r'SupportFiles\MSOXML\PyAPI\test_ESMA_Transfer\ESMA_PTC.xml')

            actual = os.path.join(MARKITWIRE_QTP_PATH, r'SupportFiles\MSOXML\PyAPI\test_ESMA_Transfer\ESMA_PTC_ACTUAL.xml')

            self.assertEqual(self.mso.CompareMSOXML(deal['dealId'],1,'Generated',expected,actual,
                                                    self.xmlExceptions,'STATE:PTC','EMIR'), 0)

            expected = os.path.join(MARKITWIRE_QTP_PATH, r'SupportFiles\MSOXML\PyAPI\test_ESMA_Transfer\ESMA_CONF_PtyA.xml')

            actual = os.path.join(MARKITWIRE_QTP_PATH,
                                  r'SupportFiles\MSOXML\PyAPI\test_ESMA_Transfer\ESMA_CONF_PtyA_ACTUAL.xml')

            sParty = "' AND rrld.detail_data.extract('//*:onBehalfOf/*:partyReference/@href') like 'partyA"
            sRegimeParty = 'EMIR' + sParty

            self.assertEqual(self.mso.CompareMSOXML(deal['dealId'],1,'Generated',expected,actual,
                                                    self.xmlExceptions,'STATE:CONF',sRegimeParty), 0)


            expected = os.path.join(MARKITWIRE_QTP_PATH, r'SupportFiles\MSOXML\PyAPI\test_ESMA_Transfer\ESMA_CONF_PtyB.xml')

            actual = os.path.join(MARKITWIRE_QTP_PATH,
                                  r'SupportFiles\MSOXML\PyAPI\test_ESMA_Transfer\ESMA_CONF_PtyB_ACTUAL.xml')

            sParty = "' AND rrld.detail_data.extract('//*:onBehalfOf/*:partyReference/@href') like 'partyB"
            sRegimeParty = 'EMIR' + sParty

            self.assertEqual(self.mso.CompareMSOXML(deal['dealId'],1,'Generated', expected, actual,
                                                    self.xmlExceptions,'STATE:CONF',sRegimeParty), 0)

            """baseline comparisons"""

            self.delayForReports(90)

            self.waitForReportInfoNotification(self.sender, notifCrit, (ESMA), 'STATE:CONF', reportStatus='Completed')

            kwargs = {'venues': [ESMA]}
            kwargs.update({'baseline': os.path.join(REP_BASELINE_FILES_PATH,
                                                    r'RATES\pyapi\test_ESMA_Transfer\Sender_Transfer.csv')})
            self.compareESMAReportingDetails(self.sender, deal['dealId'], **kwargs)
            kwargs.update({'baseline': os.path.join(REP_BASELINE_FILES_PATH,
                                                    r'RATES\pyapi\test_ESMA_Transfer\Receiver_Transfer.csv')})
            self.compareESMAReportingDetails(self.receiver, deal['dealId'], **kwargs)

        except RepCompException, e:
            print 'RepCompException: %s' % str(e)
            pass
        finally:
            self.outputRepCompFailures()

if __name__ == "__main__":
    main_test()