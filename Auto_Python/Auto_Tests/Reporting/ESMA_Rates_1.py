__author__ = 'Stephen.Swannell'
""" ESMA tests for Rates Asset class """

#FIXME: Add in MSOXML checks into all tests

import os
import swig_pyapi
from auto_testbase import AutoTestCase, runAutoTest, ESMA
from auto_tradedata import TradeFiles
from pyapi.deal import CompleteDirectDeal, CompleteAmendment, CompleteAmendToPrimeBrokered
from pyapi.mwxml.mwcancellationFee import MakeCancellationFee
from pyapi.swxml import SetValue, GetValue
from pyapi.mwxml.mwSinkUpdate import *
from pyapi.mwxml.mwPrivateData import PrivateData
from test_common import gen_curried_tests
from uuid import uuid4


class ESMA_Rates_1(AutoTestCase):
    auto_community_id = 'ES2'
    communityFile = os.path.join(os.environ['AUTOPYTHON_TEST_BASEPATH'], 'TestUserMappings', 'ExternalCommunity',
                                 'Reporting', 'ESMA', 'ESMA_Rates_1_Community.xls')

    userMap = {'sender_1_1':       'p1da1_1',
               'senderLE_1_1':     'p1le1_1',
               'receiver_1_1':     'p2da1_1',
               'receiverLE_1_1':   'p2le1_1',
               'sender_2_1':       'p1da2_1',
               'senderLE_2_1':     'p1le2_1',
               'receiver_2_1':     'p2da2_1',
               'receiverLE_2_1':   'p2le2_1',
               'sender_3_1':       'p1da3_1',
               'senderLE_3_1':     'p1le3_1',
               'receiver_3_1':     'p2da3_1',
               'receiverLE_3_1':   'p2le3_1',
               'sender_4_1':       'p1da4_1',
               'senderLE_4_1':     'p1le4_1',
               'receiver_4_1':     'ss1u4_1',
               'receiverLE_4_1':   'ss1le4_1',
               'sender_5_1':       'p1da5_1',
               'senderLE_5_1':     'p1le5_1',
               'receiver_5_1':     'p2da5_1',
               'receiverLE_5_1':   'p2le5_1',
               'incoming_5_1':     'p3da5_1',
               'incomingLE_5_1':   'p3le5_1',
               'sender_6_1':       'p1da6_1',
               'senderLE_6_1':     'p1le6_1',
               'receiver_6_1':     'p2da6_1',
               'receiverLE_6_1':   'p2le6_1',
               'sender_7_1':       'p1da7_1',
               'sender_7_2':       'p1da7_2',
               'senderLE_7_1':     'p1le7_1',
               'receiver_7_1':     'p2da7_1',
               'receiver_7_2':     'p2da7_2',
               'receiverLE_7_1':   'p2le7_1',
               'sender_8_1':       'p1da8_1',
               'senderLE_8_1':     'p1le8_1',
               'receiver_8_1':     'p2da8_1',
               'receiverLE_8_1':   'p2le8_1',
               'sender_9_1':       'p1da9_1',
               'senderLE_9_1':     'p1le9_1',
               'receiver_9_1':     'p2da9_1',
               'receiverLE_9_1':   'p2le9_1',
               'sender_10_1':      'p1da10_1',
               'senderLE_10_1':    'p1le10_1',
               'receiver_10_1':    'p2da10_1',
               'receiverLE_10_1':  'p2le10_1',
               'receiverLE_10_2':  'p2le10_2'}

    #trades = getattr(TradeFiles, 'rates_swdml')
    trades = getattr(TradeFiles, 'irs_swdml')
    #trades = getattr(TradeFiles, 'ois_swdml')

    @gen_curried_tests(trade=trades)
    def test_ESMA_Cancel(self, trade):
        """Test a cancellation of a direct deal"""
        self.processFns.ExecutePermissionFile([os.path.join('Reporting', 'pyapi', 'ESMA', 'ESMA_Rates_1',
                                                            'test_ESMA_Cancel.txt')])

        # Setup user le details
        self.log.info('setting up LE and PD')
        self.sender_1_1.bic = self.sender_1_1.defaultLE = self.senderLE_1_1.LEBIC
        self.receiver_1_1.bic = self.receiver_1_1.defaultLE = self.receiverLE_1_1.LEBIC
        self.sender_1_1.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiver_1_1.pd = PrivateData(swTradingBookId='Book1').toxml()

        self.processFns.Login('sender_1_1')
        self.processFns.Login('receiver_1_1')

        # New deal to released
        self.log.info('Submitting new direct deal to released')
        deal = CompleteDirectDeal(self.sender_1_1, self.receiver_1_1, trade)
        self.log.info('Deal Details: {0}'.format(deal))

        # waitFor completed reports
        self.log.info('Waiting for completed reports for Major 1')
        notifCrit = {'dealId':   deal['dealId'],
                     'majorVer': 1}
        self.reportingFns.waitForReportInfoNotification(self.sender_1_1, notifCrit, venue=ESMA, reportType='STATE:PTC')
        self.reportingFns.waitForReportInfoNotification(self.sender_1_1, notifCrit, venue=ESMA, reportType='STATE:CONF')

        # cancellation
        self.log.info('Submitting cancellation of new direct deal')
        cancelFee = MakeCancellationFee(123, 'GBP', '2013-01-21', 'GBLO')
        deal['sender'] = self.sender_1_1.SubmitCancellation(deal['sender'], cancelFee, self.sender_1_1.pd,
                                                        self.receiver_1_1, 'cancel msg')

        # check reports
        self.log.info('Checking for ESMA STATE:PTC report triggers')
        notifCrit = {'dealId':   deal['dealId'],
                     'majorVer': 1}
        self.reportingFns.waitForReportInfoNotification(self.sender_1_1, notifCrit, venue=ESMA, reportType='STATE:PTC',
                                                        reportStatus='Requested')

        self.reportingFns.assertReports(self.sender_1_1, deal['dealId'], ['NTR'], reportType='STATE:PTC', venue=ESMA,
                                        reportChecks={'MajorVersion': ['1']}, reportStatus='Requested')
        self.reportingFns.assertReports(self.receiver_1_1, deal['dealId'], [], reportType='STATE:PTC', venue=ESMA,
                                        reportStatus='Requested')

        # affirm cancellation
        self.log.info('Affirming cancellation')
        deal['receiver'] = self.receiver_1_1.waitFor({'dealId': deal['dealId'], 'contractState': 'Cancelled',
                                                      'newState': swig_pyapi.SWDS_PendingDirectDealWithMe})['dvh']
        deal['receiver'] = self.receiver_1_1.DealPickup(deal['receiver'], self.receiver_1_1.pd)
        deal['receiver'] = self.receiver_1_1.DealAffirm(deal['receiver'], '', self.receiver_1_1.pd, '')
        deal['sender'] = self.sender_1_1.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Done',
                                                  'contractState': 'Cancelled',
                                                  'newState': swig_pyapi.SWDS_AffirmedDeal})['dvh']
        deal['receiver'] = self.receiver_1_1.waitFor({'dealId': deal['dealId'], 'contractState': 'Cancelled',
                                                      'newStateStr': 'Done'})['dvh']

        # check reports
        self.log.info('Checking for ESMA STATE:CONF triggers')
        notifCrit = {'dealId':   deal['dealId'],
                     'majorVer': 2}
        for who in [self.sender_1_1, self.receiver_1_1]:
            self.reportingFns.waitForReportInfoNotification(who, notifCrit, venue=ESMA, reportType='STATE:CONF',
                                                            reportStatus='Requested')
            self.reportingFns.waitForReportInfoNotification(who, notifCrit, venue=ESMA, reportType='STATE:CONF',
                                                            reportStatus='Requested')

            reportChecks = {'MajorVersion': ['1',            '2'],
                            'AssetClass':   ['InterestRate', 'InterestRate'],
                            'Verification': ['Electronic',   'Electronic'],
                            'EventID':      ['',             'MWMV2']}
            self.reportingFns.assertReports(who, deal['dealId'], ['NTR', 'NEX'], reportType='STATE:CONF',
                                            venue=ESMA, reportChecks=reportChecks, reportStatus='Requested')

        self.log.info('Releasing cancelled trade')
        deal['sender'] = self.sender_1_1.DealRelease(deal['sender'], self.sender_1_1.pd)
        deal['receiver'] = self.receiver_1_1.DealRelease(deal['receiver'], self.receiver_1_1.pd)

        self.log.info('Waiting for completed reports for Major 2')
        notifCrit = {'dealId':   deal['dealId'],
                     'majorVer': 2}
        for who in [self.sender_1_1, self.receiver_1_1]:
            self.reportingFns.waitForReportInfoNotification(who, notifCrit, venue=ESMA, reportType='STATE:CONF')
            self.reportingFns.waitForReportInfoNotification(who, notifCrit, venue=ESMA, reportType='STATE:CONF')

        # baseline comparisons
        self.log.info('Comparing report baselines')
        for name, who in [('Sender', self.sender_1_1),
                          ('Receiver', self.receiver_1_1)]:
            baseline = os.path.join('RATES', 'pyapi', 'test_ESMA_Cancel', '{0}_Cancel.csv'.format(name))
            self.reportingFns.compareReportingDetails(who, deal['dealId'], venue=ESMA, baseline=baseline)

        self.processFns.CloseProgram('sender_1_1')
        self.processFns.CloseProgram('receiver_1_1')

    @gen_curried_tests(trade=trades)
    def test_ESMA_AmendPartialTermination(self, trade):
        """Test amendment (PartialTermination)"""
        self.processFns.ExecutePermissionFile([os.path.join('Reporting', 'pyapi', 'ESMA', 'ESMA_Rates_1',
                                                            'test_ESMA_AmendPartialTermination.txt')])

        # Setup user le details
        self.log.info('setting up LE and PD')
        self.sender_2_1.bic = self.sender_2_1.defaultLE = self.senderLE_2_1.LEBIC
        self.receiver_2_1.bic = self.receiver_2_1.defaultLE = self.receiverLE_2_1.LEBIC
        self.sender_2_1.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiver_2_1.pd = PrivateData(swTradingBookId='Book1').toxml()

        self.processFns.Login('sender_2_1')
        self.processFns.Login('receiver_2_1')

        """New deal to released"""
        self.log.info('Submitting new direct deal to released')
        deal = CompleteDirectDeal(self.sender_2_1, self.receiver_2_1, trade)

        """waitFor completed reports"""
        self.log.info('Waiting for completed reports for Major 1')
        notifCrit = {'dealId':   deal['dealId'],
                     'majorVer': 1}
        self.reportingFns.waitForReportInfoNotification(self.sender_2_1, notifCrit, venue=ESMA, reportType='STATE:PTC')
        self.reportingFns.waitForReportInfoNotification(self.sender_2_1, notifCrit, venue=ESMA, reportType='STATE:CONF')
        self.reportingFns.waitForReportInfoNotification(self.receiver_2_1, notifCrit, venue=ESMA, reportType='STATE:CONF')

        """amendment (partial termination)"""
        values = {'//fpml:swapStream[1]//fpml:notionalStepSchedule/fpml:initialValue': 10000,
                  '//fpml:swapStream[2]//fpml:notionalStepSchedule/fpml:initialValue': 10000,
                  '//swml:swExtendedTradeDetails/swml:swAmendmentType': 'PartialTermination'}
        self.log.info('Submitting partial termination amendment')
        deal = CompleteAmendment(self.sender_2_1, self.receiver_2_1, deal['sender'], trade, submitOnly=True,
                                 override=values)

        """check reports"""
        self.log.info('Checking for ESMA STATE:PTC report triggers')
        notifCrit = {'dealId':   deal['dealId'],
                     'majorVer': 1}
        self.reportingFns.waitForReportInfoNotification(self.sender_2_1, notifCrit, venue=ESMA, reportType='STATE:PTC',
                                                        reportStatus='Requested')
        self.reportingFns.assertReports(self.sender_2_1, deal['dealId'], ['NTR', 'NTR'], reportType='STATE:PTC',
                                        venue=ESMA, reportChecks={'MajorVersion': ['1', '2']}, reportStatus='Requested')
        self.reportingFns.assertReports(self.receiver_2_1, deal['dealId'], [], reportType='STATE:PTC', venue=ESMA,
                                        reportStatus='Requested')

        """affirm amendment"""
        self.log.info('Affirming amendment')
        deal['receiver'] = self.receiver_2_1.DealPickup(deal['receiver'], self.receiver_2_1.pd)
        deal['receiver'] = self.receiver_2_1.DealAffirm(deal['receiver'], '', self.receiver_2_1.pd, '')
        deal['sender'] = self.sender_2_1.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Done',
                                                  'contractState': 'Amended',
                                                  'newState': swig_pyapi.SWDS_AffirmedDeal})['dvh']
        deal['receiver'] = self.receiver_2_1.waitFor({'dealId': deal['dealId'], 'contractState': 'Amended',
                                                  'newStateStr': 'Done'})['dvh']

        """check reports"""
        self.log.info('Checking for ESMA STATE:CONF report triggers')
        notifCrit = {'dealId':   deal['dealId'],
                     'majorVer': 2}
        reportChecks = {'MajorVersion': ['1',            '2'],
                        'AssetClass':   ['InterestRate', 'InterestRate'],
                        'Verification': ['Electronic',   'Electronic'],
                        'EventID':      ['',             'MWMV2']}
        for who in [self.sender_2_1, self.receiver_2_1]:
            self.reportingFns.waitForReportInfoNotification(who, notifCrit, venue=ESMA, reportType='STATE:CONF',
                                                            reportStatus='Requested')
            self.reportingFns.assertReports(who, deal['dealId'], ['NTR', 'NTR'], reportType='STATE:CONF', venue=ESMA,
                                            reportChecks=reportChecks, reportStatus='Requested')

        self.log.info('Releasing amended trade')
        deal['sender'] = self.sender_2_1.DealRelease(deal['sender'], self.sender_2_1.pd)
        deal['receiver'] = self.receiver_2_1.DealRelease(deal['receiver'], self.receiver_2_1.pd)

        self.log.info('Waiting for completed Reports for Major 2')
        notifCrit = {'dealId':   deal['dealId'],
                     'majorVer': 2}
        for who in [self.sender_2_1, self.receiver_2_1]:
            self.reportingFns.waitForReportInfoNotification(who, notifCrit, venue=ESMA, reportType='STATE:PTC')
            self.reportingFns.waitForReportInfoNotification(who, notifCrit, venue=ESMA, reportType='STATE:CONF')
            self.reportingFns.waitForReportInfoNotification(who, notifCrit, venue=ESMA, reportType='STATE:CONF')

        """baseline comparisons"""
        self.log.info('Comparing report baselines')
        for name, who in [('Sender', self.sender_2_1),
                          ('Receiver', self.receiver_2_1)]:
            baseline = os.path.join('RATES', 'pyapi', 'test_ESMA_AmendPartialTermination',
                                    '{0}_PartialTerm.csv'.format(name))
            self.reportingFns.compareReportingDetails(who, deal['dealId'], venue=ESMA, baseline=baseline)

        self.processFns.CloseProgram('sender_2_1')
        self.processFns.CloseProgram('receiver_2_1')

    @gen_curried_tests(trade=trades, action=['B_PkupWdraw', 'B_Reject', 'A_Wdraw'])
    def test_ESMA_RejectWithdraw(self, trade, action):
        """TSF-6346: ESMA: Rates - Reject/Withdraw test in pyapi"""
        self.processFns.ExecutePermissionFile([os.path.join('Reporting', 'pyapi', 'ESMA', 'ESMA_Rates_1',
                                                            'test_ESMA_RejectWithdraw.txt')])

        # Setup user le details
        self.log.info('setting up LE and PD')
        self.sender_3_1.bic = self.sender_3_1.defaultLE = self.senderLE_3_1.LEBIC
        self.receiver_3_1.bic = self.receiver_3_1.defaultLE = self.receiverLE_3_1.LEBIC
        self.sender_3_1.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiver_3_1.pd = PrivateData(swTradingBookId='Book1').toxml()

        self.processFns.Login('sender_3_1')
        self.processFns.Login('receiver_3_1')

        """New deal to released"""
        self.log.info('Submitting new direct deal')
        deal = CompleteDirectDeal(self.sender_3_1, self.receiver_3_1, trade, submitOnly=True)

        """check reports"""
        self.log.info('Checking for ESMA STATE:PTC report triggers')
        notifCrit = {'dealId':   deal['dealId'],
                     'majorVer': 1}
        self.reportingFns.waitForReportInfoNotification(self.sender_3_1, notifCrit, venue=ESMA, reportType='STATE:PTC',
                                                        reportStatus='Requested')
        self.reportingFns.assertReports(self.sender_3_1, deal['dealId'], ['NTR'], reportType='STATE:PTC', venue=ESMA,
                                        reportChecks={'MajorVersion': ['1']}, reportStatus='Requested')
        self.reportingFns.assertReports(self.receiver_3_1, deal['dealId'], [], reportType='STATE:PTC', venue=ESMA,
                                        reportStatus='Requested')

        """Reject/withdraw"""
        self.log.info('Performing action: {0}'.format(action))
        if action == 'B_PkupWdraw':
            deal['receiver'] = self.receiver_3_1.DealPickup(deal['receiver'], self.receiver_3_1.pd)
            deal['receiver'] = self.receiver_3_1.DealWithdraw(deal['receiver'])
            self.sender_3_1.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Withdrawn', 'contractState': 'New'})
            deal['sender'] = self.sender_3_1.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Cancelled'})['dvh']
            deal['sender'] = self.sender_3_1.DealAcknowledge(deal['sender'])
        if action == 'B_Reject':
            deal['receiver'] = self.receiver_3_1.DealReject(deal['receiver'], "Rejected")
            self.sender_3_1.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Withdrawn', 'contractState': 'New'})
            deal['sender'] = self.sender_3_1.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Cancelled'})['dvh']
            deal['sender'] = self.sender_3_1.DealAcknowledge(deal['sender'])
        if action == 'A_Wdraw':
            deal['sender'] = self.sender_3_1.DealWithdraw(deal['sender'])
            self.sender_3_1.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Withdrawn', 'contractState': 'New'})

        """check reports"""
        self.log.info('Checking for ESMA STATE:PTC report triggers')
        notifCrit = {'dealId':   deal['dealId'],
                     'majorVer': 1}
        self.reportingFns.waitForReportInfoNotification(self.sender_3_1, notifCrit, venue=ESMA, reportType='STATE:PTC',
                                                        reportStatus='Requested', assetClass='InterestRate',
                                                        transType='Trade', transMode='Cancel')
        self.reportingFns.assertReports(self.sender_3_1, deal['dealId'], ['NTR', 'CTR'], reportType='STATE:PTC',
                                        venue=ESMA, reportChecks={'MajorVersion': ['1', '1']}, reportStatus='Requested')
        self.reportingFns.assertReports(self.receiver_3_1, deal['dealId'], [], reportType='STATE:PTC', venue=ESMA,
                                        reportStatus='Requested')

        self.log.info('Checking for ESMA STATE:CONF report triggers')
        self.reportingFns.assertReports(self.sender_3_1, deal['dealId'], [], reportType='STATE:CONF', venue=ESMA,
                                        reportStatus='Requested')
        self.reportingFns.assertReports(self.receiver_3_1, deal['dealId'], [], reportType='STATE:CONF', venue=ESMA,
                                        reportStatus='Requested')

        self.log.info('Waiting for Completed reports before proceeding')
        notifCrit = {'dealId':   deal['dealId'],
                     'majorVer': 1}
        self.reportingFns.waitForReportInfoNotification(self.sender_3_1, notifCrit, venue=ESMA, reportType='STATE:PTC',
                                                        assetClass='InterestRate', transType='Trade', transMode='New')
        self.reportingFns.waitForReportInfoNotification(self.sender_3_1, notifCrit, venue=ESMA, reportType='STATE:PTC',
                                                        assetClass='InterestRate', transType='Trade',
                                                        transMode='Cancel')

        """baseline comparisons"""
        self.log.info('Comparing report baselines')
        for name, who in [('Sender', self.sender_3_1),
                          ('Receiver', self.receiver_3_1)]:
            baseline = os.path.join('RATES', 'pyapi', 'test_ESMA_RejectWithdraw', '{0}_RejectWithdraw.csv'.format(name))
            self.reportingFns.compareReportingDetails(who, deal['dealId'], venue=ESMA, baseline=baseline)

        self.processFns.CloseProgram('sender_3_1')
        self.processFns.CloseProgram('receiver_3_1')

    @gen_curried_tests(trade=trades)
    def test_ESMA_Direct2SingleSided(self, trade):
        """TSF-6351 ESMA: Rates - Direct Deal to SSP in pyapi"""
        self.processFns.ExecutePermissionFile([os.path.join('Reporting', 'pyapi', 'ESMA', 'ESMA_Rates_1',
                                                            'test_ESMA_Direct2SingleSided.txt')])

        # Setup user le details
        self.log.info('setting up LE and PD')
        self.sender_4_1.bic = self.sender_4_1.defaultLE = self.senderLE_4_1.LEBIC
        self.receiver_4_1.bic = self.receiver_4_1.defaultLE = self.receiverLE_4_1.LEBIC
        self.sender_4_1.pd = PrivateData(swTradingBookId='Book1', swOffPlatformConfirmationType='Electronic').toxml()
        self.receiver_4_1.pd = PrivateData(swTradingBookId='Book1', swOffPlatformConfirmationType='Electronic').toxml()

        self.processFns.Login('sender_4_1')
        self.processFns.Login('receiver_4_1')

        """New deal to released"""
        self.log.info('Submitting new direct deal')
        deal = CompleteDirectDeal(self.sender_4_1, self.receiver_4_1, trade, submitOnly=True,
                                  override=lambda swdml: SetValue(swdml, '//swml:swManualConfirmationRequired', 'true'))

        """check reports"""
        self.log.info('Checking for ESMA STATE:PTC report triggers')
        notifCrit = {'dealId':   deal['dealId'],
                     'majorVer': 1}
        self.reportingFns.waitForReportInfoNotification(self.sender_4_1, notifCrit, venue=ESMA, reportType='STATE:PTC',
                                                        reportStatus='Requested')
        self.reportingFns.assertReports(self.sender_4_1, deal['dealId'], ['NTR'], reportType='STATE:PTC', venue=ESMA,
                                        reportChecks={'MajorVersion': ['1']}, reportStatus='Requested')
        self.reportingFns.assertReports(self.sender_4_1, deal['dealId'], ['NTR'], reportType='STATE:CONF', venue=ESMA,
                                        reportChecks={'MajorVersion': ['1']}, reportStatus='Requested')

        self.log.info('Waiting for Completed reports before proceeding')
        notifCrit = {'dealId':   deal['dealId'],
                     'majorVer': 1}
        self.reportingFns.waitForReportInfoNotification(self.sender_4_1, notifCrit, venue=ESMA, reportType='STATE:PTC')
        self.reportingFns.waitForReportInfoNotification(self.sender_4_1, notifCrit, venue=ESMA, reportType='STATE:CONF')

        """baseline comparisons"""
        self.log.info('Comparing report baselines')
        for name, who in [('Sender', self.sender_4_1)]:
            baseline = os.path.join('RATES', 'pyapi', 'test_ESMA_Direct2SingleSided',
                                    '{0}_Direct2SingleSided.csv'.format(name))
            self.reportingFns.compareReportingDetails(who, deal['dealId'], venue=ESMA, baseline=baseline)

        self.processFns.CloseProgram('sender_4_1')
        self.processFns.CloseProgram('receiver_4_1')

    @gen_curried_tests(trade=trades)
    def test_ESMA_AmendToPB(self, trade):
        """TSF-6349: ESMA: Rates - Biamend to PB test in pyapi"""
        self.processFns.ExecutePermissionFile([os.path.join('Reporting', 'pyapi', 'ESMA', 'ESMA_Rates_1',
                                                            'test_ESMA_AmendToPB.txt')])

        # Setup user le details
        self.log.info('setting up LE and PD')
        self.sender_5_1.bic = self.sender_5_1.defaultLE = self.senderLE_5_1.LEBIC
        self.receiver_5_1.bic = self.receiver_5_1.defaultLE = self.receiverLE_5_1.LEBIC
        self.incoming_5_1.bic = self.incoming_5_1.defaultLE = self.incomingLE_5_1.LEBIC
        self.sender_5_1.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiver_5_1.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.incoming_5_1.pd = PrivateData(swTradingBookId='Book1').toxml()

        self.processFns.Login('sender_5_1')
        self.processFns.Login('receiver_5_1')
        self.processFns.Login('incoming_5_1')

        """New deal to released"""
        self.log.info('Submitting new direct deal to released')
        deal = CompleteDirectDeal(self.sender_5_1, self.receiver_5_1, trade)

        """waitFor completed reports"""
        self.log.info('Waiting for completed reports for Major 1')
        notifCrit = {'dealId':   deal['dealId'],
                     'majorVer': 1}
        self.reportingFns.waitForReportInfoNotification(self.sender_5_1, notifCrit, venue=ESMA, reportType='STATE:PTC')
        self.reportingFns.waitForReportInfoNotification(self.sender_5_1, notifCrit, venue=ESMA, reportType='STATE:CONF')
        self.reportingFns.waitForReportInfoNotification(self.receiver_5_1, notifCrit, venue=ESMA,
                                                        reportType='STATE:CONF')

        """amendment to primebrokered deal"""
        self.log.info('Submitting amendment to prime brokered deal')
        eb, pb, eu = self.sender_5_1, self.incoming_5_1, self.receiver_5_1
        deal = CompleteAmendToPrimeBrokered(eb, eu, pb, deal['sender'], trade, submitOnly=True)
        parent, ebchild, euchild = deal['parent'], deal['ebchild'], deal['euchild']

        """check reports"""
        self.log.info('Checking for ESMA STATE:PTC report triggers')
        notifCrit = {'dealId':   parent['dealId'],
                     'majorVer': 1}
        self.reportingFns.waitForReportInfoNotification(self.sender_5_1, notifCrit, venue=ESMA, reportType='STATE:PTC',
                                                        reportStatus='Requested')
        self.reportingFns.assertReports(eb, parent['dealId'], ['NTR'], reportType='STATE:PTC', venue=ESMA,
                                        reportChecks={'MajorVersion': ['1']}, reportStatus='Requested')
        self.reportingFns.assertReports(eu, parent['dealId'], [], reportType='STATE:PTC', venue=ESMA,
                                        reportStatus='Requested')
        self.reportingFns.assertReports(pb, parent['dealId'], [], reportType='STATE:PTC', venue=ESMA,
                                        reportStatus='Requested')

        self.log.info('Continuing PB trades')
        parent['primeBroker'] = pb.DealPickup(parent['primeBroker'], pb.pd)
        parent['endUser'] = eu.waitFor({'dealId': parent['dealId'],
                                        'newState': swig_pyapi.SWDS_PendingDirectDealWithMe})['dvh']
        parent['endUser'] = eu.DealPickup(parent['endUser'], eu.pd)
        parent['endUser'] = eu.DealAffirm(parent['endUser'], '', eu.pd, '')
        parent['primeBroker'] = pb.waitFor({'dealId': parent['dealId'],
                                            'newState': swig_pyapi.SWDS_PrimeBrokerAgreed})['dvh']
        parent['primeBroker'] = pb.DealAccept(parent['primeBroker'], pb.pd)
        #parent['primeBroker'] = pb.DealAffirm(parent['primeBroker'], '', pb.pd, '')
        ebchild['dealId'] = eb.waitFor({'swPrimeBrokerTradeId': parent['dealId'], 'contractState': 'New-PrimeBrokered',
                                        'newState': swig_pyapi.SWDS_AwaitingCptyAction,
                                        'newStateStr': 'Pending'})['dealId']
        euchild['dealId'] = eu.waitFor({'swPrimeBrokerTradeId': parent['dealId'], 'contractState': 'New-PrimeBrokered',
                                        'newState': swig_pyapi.SWDS_AwaitingCptyAction,
                                        'newStateStr': 'Pending'})['dealId']

        """check reports"""
        self.log.info('Checking for ESMA STATE:PTC and STATE:CONF report triggers for PB Trade')
        notifCrit = {'dealId':   parent['dealId'],
                     'majorVer': 2}
        self.reportingFns.waitForReportInfoNotification(eb, notifCrit, venue=ESMA, reportType='STATE:PTC',
                                                        reportStatus='Requested', assetClass='InterestRate',
                                                        transType='Trade', transMode='Cancel')
        self.reportingFns.assertReports(eb, parent['dealId'], ['NTR', 'NEX'], reportType='STATE:CONF', venue=ESMA,
                                        reportChecks={'MajorVersion': ['1', '1']}, reportStatus='Requested')
        self.reportingFns.assertReports(eu, parent['dealId'], ['NTR', 'NEX'], reportType='STATE:CONF', venue=ESMA,
                                        reportStatus='Requested')
        self.reportingFns.assertReports(pb, parent['dealId'], [], reportType='STATE:CONF', venue=ESMA,
                                        reportStatus='Requested')

        self.log.info('Checking for ESMA STATE:PTC report triggers for EB Child Trade')
        notifCrit = {'dealId':   ebchild['dealId'],
                     'majorVer': 1}
        self.reportingFns.waitForReportInfoNotification(pb, notifCrit, venue=ESMA, reportType='STATE:PTC',
                                                        reportStatus='Requested', assetClass='InterestRate',
                                                        transType='Trade', transMode='New')
        self.reportingFns.assertReports(eb, ebchild['dealId'], [], reportType='STATE:PTC', venue=ESMA,
                                        reportStatus='Requested')
        self.reportingFns.assertReports(pb, ebchild['dealId'], ['NTR'], reportType='STATE:PTC', venue=ESMA,
                                        reportStatus='Requested')

        self.log.info('Checking for ESMA STATE:PTC report triggers for EU Child Trade')
        notifCrit = {'dealId':   euchild['dealId'],
                     'majorVer': 1}
        self.reportingFns.waitForReportInfoNotification(pb, notifCrit, venue=ESMA, reportType='STATE:PTC',
                                                        reportStatus='Requested', assetClass='InterestRate',
                                                        transType='Trade', transMode='New')
        self.reportingFns.assertReports(eu, euchild['dealId'], [], reportType='STATE:PTC', venue=ESMA,
                                        reportStatus='Requested')
        self.reportingFns.assertReports(pb, euchild['dealId'], ['NTR'], reportType='STATE:PTC', venue=ESMA,
                                        reportStatus='Requested')

        """pb affirm child trades"""
        self.log.info('Affirming child trades')
        ebchild['primeBroker'] = self.dealFns.GetLatestDVH(pb, ebchild['dealId'], major=swig_pyapi.SWS_LATESTVERSION)
        ebchild['primeBroker'] = pb.DealAffirm(ebchild['primeBroker'], '', pb.pd, '')

        euchild['primeBroker'] = self.dealFns.GetLatestDVH(pb, euchild['dealId'], major=swig_pyapi.SWS_LATESTVERSION)
        euchild['primeBroker'] = pb.DealAffirm(euchild['primeBroker'], '', pb.pd, '')

        ebchild['execBroker'] = eb.waitFor({'dealId': ebchild['dealId'], 'contractState': 'New-PrimeBrokered',
                                            'newStateStr': 'Done'})['dvh']
        euchild['endUser'] = eu.waitFor({'dealId': euchild['dealId'], 'contractState': 'New-PrimeBrokered',
                                         'newStateStr': 'Done'})['dvh']

        """check reports"""
        self.log.info('Checking for ESMA STATE:CONF report triggers')
        notifCrit = {'dealId':   ebchild['dealId'],
                     'majorVer': 1}
        self.reportingFns.waitForReportInfoNotification(eb, notifCrit, venue=ESMA, reportType='STATE:CONF',
                                                        reportStatus='Requested')
        self.reportingFns.assertReports(eb, ebchild['dealId'], ['NTR'], reportType='STATE:CONF', venue=ESMA,
                                        reportStatus='Requested')
        self.reportingFns.assertReports(pb, ebchild['dealId'], ['NTR'], reportType='STATE:CONF', venue=ESMA,
                                        reportStatus='Requested')

        notifCrit = {'dealId':   euchild['dealId'],
                     'majorVer': 1}
        self.reportingFns.waitForReportInfoNotification(eu, notifCrit, venue=ESMA, reportType='STATE:CONF',
                                                        reportStatus='Requested')
        self.reportingFns.assertReports(eu, euchild['dealId'], ['NTR'], reportType='STATE:CONF', venue=ESMA,
                                        reportStatus='Requested')
        self.reportingFns.assertReports(pb, euchild['dealId'], ['NTR'], reportType='STATE:CONF', venue=ESMA,
                                        reportStatus='Requested')

        self.log.info('Waiting for Completed reports before proceeding')
        for who, dealId, majorVersion in [(eb, parent['dealId'], 2),
                                          (eb, ebchild['dealId'], 1),
                                          (eu, euchild['dealId'], 1)]:
            notifCriteria = {'dealId':   dealId,
                             'majorVer': majorVersion}
            self.reportingFns.waitForReportInfoNotification(who, notifCriteria, venue=ESMA, reportType='STATE:CONF')

        """baseline comparisons"""
        self.log.info('Comparing report baselines')
        for name, who in [('eb', eb),
                          ('eu', eu),
                          ('pb', pb)]:
            baseline = os.path.join('RATES', 'pyapi', 'test_ESMA_AmendToPB', '{0}_parent.csv'.format(name))
            self.reportingFns.compareReportingDetails(who, parent['dealId'], venue=ESMA, baseline=baseline)

        for name, who in [('eb', eb),
                          ('pb', pb)]:
            baseline = os.path.join('RATES', 'pyapi', 'test_ESMA_AmendToPB', '{0}_ebchild.csv'.format(name))
            self.reportingFns.compareReportingDetails(who, ebchild['dealId'], venue=ESMA, baseline=baseline)

        for name, who in [('eu', eu),
                          ('pb', pb)]:
            baseline = os.path.join('RATES', 'pyapi', 'test_ESMA_AmendToPB', '{0}_euchild.csv'.format(name))
            self.reportingFns.compareReportingDetails(who, euchild['dealId'], venue=ESMA, baseline=baseline)

        self.processFns.CloseProgram('sender_5_1')
        self.processFns.CloseProgram('receiver_5_1')
        self.processFns.CloseProgram('incoming_5_1')

    @gen_curried_tests(trade=trades)
    def test_ESMA_Uniamend(self, trade):
        """TSF-6348: ESMA: Rates - Uniamend test in pyapi"""
        self.processFns.ExecutePermissionFile([os.path.join('Reporting', 'pyapi', 'ESMA', 'ESMA_Rates_1',
                                                            'test_ESMA_Uniamend.txt')])

        # Setup user le details
        self.log.info('setting up LE and PD')
        self.sender_6_1.bic = self.sender_6_1.defaultLE = self.senderLE_6_1.LEBIC
        self.receiver_6_1.bic = self.receiver_6_1.defaultLE = self.receiverLE_6_1.LEBIC
        self.sender_6_1.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiver_6_1.pd = PrivateData(swTradingBookId='Book1').toxml()

        self.processFns.Login('sender_6_1')
        self.processFns.Login('receiver_6_1')

        def doAndCheckDealUpdate(who, whoText, deal, newStateStr, salesCredit, privTradeId):
            """do and check uniamend"""
            deal[whoText] = who.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION,
                                                     swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
            deal[whoText] = who.DealUpdate(deal[whoText], SinkUpdate(swPrivateData(swSalesCredit=salesCredit,
                                                                                   swPrivateTradeId=privTradeId)))
            who.waitFor({'dealId': deal['dealId'], 'newStateStr': newStateStr, 'newState': swig_pyapi.SWDS_DealUpdated})

            deal[whoText] = who.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION,
                                                     swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
            swml = who.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal[whoText])
            self.assertEqual(GetValue(swml, '//swml:swPrivateData/swml:swSalesCredit'), salesCredit)
            self.assertEqual(GetValue(swml, '//swml:swPrivateData/swml:swPrivateTradeId'), privTradeId)

        """New deal to released"""
        self.log.info('Submitting new direct deal')
        deal = CompleteDirectDeal(self.sender_6_1, self.receiver_6_1, trade, submitOnly=True)

        """check reports"""
        self.log.info('Checking for ESMA STATE:PTC report triggers')
        notifCrit = {'dealId':   deal['dealId'],
                     'majorVer': 1}
        self.reportingFns.waitForReportInfoNotification(self.sender_6_1, notifCrit, venue=ESMA, reportType='STATE:PTC',
                                                        reportStatus='Requested')
        self.reportingFns.assertReports(self.sender_6_1, deal['dealId'], ['NTR'], reportType='STATE:PTC', venue=ESMA,
                                        reportChecks={'MajorVersion': ['1']}, reportStatus='Requested')
        self.reportingFns.assertReports(self.receiver_6_1, deal['dealId'], [], reportType='STATE:PTC', venue=ESMA,
                                        reportStatus='Requested')

        """do and check uniamend"""
        self.log.info('Performing uniamendments and checking updates')
        doAndCheckDealUpdate(self.sender_6_1, 'sender', deal, 'Pending', '11', 'Uniamend_A1')

        """ receiver picksup """
        deal['receiver'] = self.receiver_6_1.DealPickup(deal['receiver'], self.receiver_6_1.pd)
        self.receiver_6_1.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'PickedUp'})

        """do and check uniamend"""
        self.log.info('Performing uniamendments and checking updates')
        doAndCheckDealUpdate(self.receiver_6_1, 'receiver', deal, 'Pending', '21', 'Uniamend_B1')

        """ receiver affirms """
        deal['receiver'] = self.receiver_6_1.DealAffirm(deal['receiver'], '', self.receiver_6_1.pd, '')
        self.receiver_6_1.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})

        """do and check uniamend"""
        self.log.info('Performing uniamendments and checking updates')
        doAndCheckDealUpdate(self.receiver_6_1, 'receiver', deal, 'Done', '22', 'Uniamend_B2')

        """ sender done """
        self.sender_6_1.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})

        """do and check uniamend"""
        self.log.info('Performing uniamendments and checking updates')
        doAndCheckDealUpdate(self.sender_6_1, 'sender', deal, 'Done', '12', 'Uniamend_A2')

        self.log.info('Waiting for Completed reports before proceeding')
        notifCrit = {'dealId':   deal['dealId'],
                     'majorVer': 1}
        self.reportingFns.waitForReportInfoNotification(self.sender_6_1, notifCrit, venue=ESMA, reportType='STATE:PTC')
        self.reportingFns.waitForReportInfoNotification(self.sender_6_1, notifCrit, venue=ESMA, reportType='STATE:CONF')
        self.reportingFns.waitForReportInfoNotification(self.sender_6_1, notifCrit, venue=ESMA, reportType='STATE:CONF')
        self.reportingFns.waitForReportInfoNotification(self.receiver_6_1, notifCrit, venue=ESMA,
                                                        reportType='STATE:CONF')

        """baseline comparisons"""
        self.log.info('Comparing report baselines')
        for name, who in [('Sender', self.sender_6_1),
                          ('Receiver', self.receiver_6_1)]:
            baseline = os.path.join('RATES', 'pyapi', 'test_ESMA_Uniamend', '{0}_Uniamend.csv'.format(name))
            self.reportingFns.compareReportingDetails(who, deal['dealId'], venue=ESMA, baseline=baseline)

        self.processFns.CloseProgram('sender_6_1')
        self.processFns.CloseProgram('receiver_6_1')

    @gen_curried_tests(trade=trades)
    def test_ESMA_Transfer(self, trade):
        """TSF-6347 - Test ESMA Rates Transfer """
        self.processFns.ExecutePermissionFile([os.path.join('Reporting', 'pyapi', 'ESMA', 'ESMA_Rates_1',
                                                            'test_ESMA_Transfer.txt')])

        # Setup user le details
        self.log.info('setting up LE and PD')
        self.sender_7_1.bic = self.sender_7_1.defaultLE = self.senderLE_7_1.LEBIC
        self.sender_7_2.bic = self.sender_7_2.defaultLE = self.senderLE_7_1.LEBIC
        self.receiver_7_1.bic = self.receiver_7_1.defaultLE = self.receiverLE_7_1.LEBIC
        self.receiver_7_2.bic = self.receiver_7_2.defaultLE = self.receiverLE_7_1.LEBIC
        self.sender_7_1.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.sender_7_2.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiver_7_1.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiver_7_2.pd = PrivateData(swTradingBookId='Book1').toxml()

        self.processFns.Login('sender_7_1')
        self.processFns.Login('sender_7_2')
        self.processFns.Login('receiver_7_1')
        self.processFns.Login('receiver_7_2')

        """New deal to released"""
        self.log.info('Submitting new direct deal')
        deal = CompleteDirectDeal(self.sender_7_1, self.receiver_7_1, trade, submitOnly=True)
        self.sender_7_1.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Sent'})

        """Sender transfers trade"""
        self.log.info('Sender transfers trade to SenderTransfer')
        deal['sender'] = self.sender_7_1.DealTransfer(deal['sender'], self.sender_7_1.pd, self.sender_7_2,
                                                      'Transfer')
        deal['senderTransfer'] = self.sender_7_2.waitFor({'dealId': deal['dealId'], 'contractState': 'New',
                                                              'newStateStr': 'Transferred'})['dvh']

        """check reports"""
        self.log.info('Checking for ESMA STATE:PTC Requested ReportInfo notifications')
        notifCrit = {'dealId':   deal['dealId'],
                     'majorVer': 1}
        self.reportingFns.waitForReportInfoNotification(self.sender_7_1, notifCrit, venue=ESMA, reportType='STATE:PTC',
                                                        reportStatus='Requested')
        #FIXME: checking for PTC report triggers?

        """SenderTransfer picks up transferred trade"""
        self.log.info('SenderTransfer picks up transferred trade')
        deal['senderTransfer'] = self.sender_7_2.DealPickup(deal['senderTransfer'], self.sender_7_2.pd)
        self.sender_7_2.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'TransferPickUp'})

        """ receiver picksup """
        self.log.info('Receiver picksup')
        deal['receiver'] = self.receiver_7_1.DealPickup(deal['receiver'], self.receiver_7_1.pd)
        self.receiver_7_1.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'PickedUp'})

        """Receiver transfers trade"""
        self.log.info('Receiver transfers trade to ReceiverTransfer')
        deal['receiver'] = self.receiver_7_1.DealTransfer(deal['receiver'], self.receiver_7_1.pd, self.receiver_7_2,
                                                          'Please take this deal')
        deal['receiverTransfer'] = self.receiver_7_2.waitFor({'dealId': deal['dealId'], 'contractState': 'New',
                                                              'newStateStr': 'Transferred'})['dvh']

        """ReceiverTransfer picks up transferred trade"""
        self.log.info('ReceiverTransfer picks up transferred trade')
        deal['receiverTransfer'] = self.receiver_7_2.DealPickup(deal['receiverTransfer'], self.receiver_7_2.pd)
        self.receiver_7_2.waitFor({'dealId': deal['dealId'], 'contractState': 'New',
                                   'newStateStr': 'TransferPickUp'})

        """ReceiverTransfer affirms trade"""
        self.log.info('ReceiverTransfer affirms trade')
        deal['receiverTransfer'] = self.receiver_7_2.DealAffirm(deal['receiverTransfer'], '', self.receiver_7_2.pd, '')

        """check reports"""
        self.log.info('Checking for ESMA STATE:CONF Requested ReportInfo notifications')
        self.reportingFns.waitForReportInfoNotification(self.sender_7_1, notifCrit, venue=ESMA, reportType='STATE:CONF',
                                                        reportStatus='Requested')
        self.reportingFns.waitForReportInfoNotification(self.receiver_7_1, notifCrit, venue=ESMA,
                                                        reportType='STATE:CONF', reportStatus='Requested')

        """ReceiverTransfer releases trade"""
        self.log.info('ReceiverTransfer releases trade')
        deal['receiverTransfer'] = self.receiver_7_2.DealRelease(deal['receiverTransfer'], self.receiver_7_2.pd)
        self.receiver_7_2.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})

        """SenderTransfer releases trade"""
        self.log.info('SenderTransfer affirms trade')
        deal['senderTransfer'] = self.sender_7_2.waitFor({'dealId': deal['dealId'], 'contractState': 'New',
                                                          'newStateStr': 'Done'})['dvh']
        deal['senderTransfer'] = self.sender_7_2.DealRelease(deal['senderTransfer'], self.sender_7_2.pd)

        """waitFor completed reports"""
        self.log.info('Waiting for completed reports')
        notifCrit = {'dealId':   deal['dealId'],
                     'majorVer': 1}
        self.reportingFns.waitForReportInfoNotification(self.sender_7_1, notifCrit, venue=ESMA, reportType='STATE:PTC')
        self.reportingFns.waitForReportInfoNotification(self.sender_7_1, notifCrit, venue=ESMA, reportType='STATE:CONF')
        self.reportingFns.waitForReportInfoNotification(self.sender_7_1, notifCrit, venue=ESMA, reportType='STATE:CONF')
        self.reportingFns.waitForReportInfoNotification(self.receiver_7_1, notifCrit, venue=ESMA,
                                                        reportType='STATE:CONF')

        """baseline comparisons"""
        self.log.info('Comparing report baselines')
        for name, who in [('Sender', self.sender_7_1),
                          ('Receiver', self.receiver_7_1)]:
            baseline = os.path.join('RATES', 'pyapi', 'test_ESMA_Transfer', '{0}_Transfer.csv'.format(name))
            self.reportingFns.compareReportingDetails(who, deal['dealId'], venue=ESMA, baseline=baseline)

        """mso xml baseline comparison"""
        self.log.info('Comparing MSOXML baselines for EMIR STATE:PTC')
        basePath = os.path.join('pyapi', 'test_ESMA_Transfer')

        expected = os.path.join(basePath, 'ESMA_PTC.xml')
        actual = expected + '.Actual.xml'
        self.msoFns.compareMSOXML(deal['dealId'], expected, actual, regime='EMIR', reportType='STATE:PTC')

        self.log.info('Comparing MSOXML baselines for EMIR STATE:CONF on BehalfOf partyA')
        expected = os.path.join(basePath, 'ESMA_CONF_PtyA.xml')
        actual = expected + '.Actual.xml'
        self.msoFns.compareMSOXML(deal['dealId'], expected, actual, regime='EMIR', reportType='STATE:CONF',
                                  onBehalfOf='partyA')

        self.log.info('Comparing MSOXML baselines for EMIR STATE:CONF on BehalfOf partyB')
        expected = os.path.join(basePath, 'ESMA_CONF_PtyB.xml')
        actual = expected + '.Actual.xml'
        self.msoFns.compareMSOXML(deal['dealId'], expected, actual, regime='EMIR', reportType='STATE:CONF',
                                  onBehalfOf='partyB')

        self.processFns.CloseProgram('sender_7_1')
        self.processFns.CloseProgram('sender_7_2')
        self.processFns.CloseProgram('receiver_7_1')
        self.processFns.CloseProgram('receiver_7_2')

    @gen_curried_tests(trade=trades)
    def test_ESMA_AmendErrorCorrection_UTIChange(self, trade):
        """Test amendment (ErrorCorrection UTI Change)"""
        self.processFns.ExecutePermissionFile([os.path.join('Reporting', 'pyapi', 'ESMA', 'ESMA_Rates_1',
                                                            'test_ESMA_AmendErrorCorrection_UTIChange.txt')])

        # Setup user le details
        self.log.info('setting up LE and PD')
        self.sender_8_1.bic = self.sender_8_1.defaultLE = self.senderLE_8_1.LEBIC
        self.receiver_8_1.bic = self.receiver_8_1.defaultLE = self.receiverLE_8_1.LEBIC
        self.sender_8_1.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiver_8_1.pd = PrivateData(swTradingBookId='Book1').toxml()

        self.processFns.Login('sender_8_1')
        self.processFns.Login('receiver_8_1')

        """New deal to released"""
        self.log.info('Submitting new direct deal to released')
        ecgenerateUTI = uuid4().hex.upper()
        deal = CompleteDirectDeal(self.sender_8_1, self.receiver_8_1, trade)

        deal['sender'] = self.sender_8_1.waitFor({'dealId': deal['dealId'], 'contractState': 'New',
                                                  'newStateStr': 'Released'})['dvh']
        deal['receiver'] = self.receiver_8_1.waitFor({'dealId': deal['dealId'], 'contractState': 'New',
                                                      'newStateStr': 'Released'})['dvh']
        swdml = self.sender_8_1.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])

        self.log.info('Testing for ESMA STATE:PTC report triggers')
        notifCrit = {'dealId': deal['dealId'], 'majorVer': 1}
        self.reportingFns.waitForReportInfoNotification(self.sender_8_1, notifCrit, venue=ESMA, reportType='STATE:PTC',
                                                        reportStatus='Requested')
        self.reportingFns.assertReports(self.sender_8_1, deal['dealId'], ['NTR'], reportType='STATE:PTC', venue=ESMA,
                                        reportChecks={'MajorVersion': ['1']}, reportStatus='Requested')

        self.log.info('Testing for ESMA STATE:CONF report triggers')
        notifCrit = {'dealId':   deal['dealId'],
                     'majorVer': 1}
        self.reportingFns.waitForReportInfoNotification(self.sender_8_1, notifCrit, venue=ESMA, reportType='STATE:CONF',
                                                        reportStatus='Requested')
        self.reportingFns.assertReports(self.sender_8_1, deal['dealId'], ['NTR'], reportType='STATE:CONF', venue=ESMA,
                                        reportChecks={'MajorVersion': ['1']}, reportStatus='Requested')

        """amendment Error Correction """
        self.log.info('Perform amendment error correction')
        ecgenerateUTI = uuid4().hex.upper()
        values = {'//fpml:swTradeEventReportingDetails//fpml:swReportingRegimeInformation//fpml:swUniqueTransactionId//fpml:swTradeId': ecgenerateUTI,
                  '//fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swAmendmentType': 'ErrorCorrection'}
        deal = CompleteAmendment(self.sender_8_1, self.receiver_8_1, deal['sender'], swdml, override=values)

        self.log.info('Testing for ESMA STATE:PTC Reports')
        notifCrit2 = {'dealId':   deal['dealId'],
                      'majorVer': 2}
        self.reportingFns.waitForReportInfoNotification(self.sender_8_1, notifCrit2, venue=ESMA, reportType='STATE:PTC',
                                                        reportStatus='Sent')
        self.reportingFns.assertReports(self.sender_8_1, deal['dealId'], ['NTR', 'CTR', 'NTR'], reportType='STATE:PTC',
                                        venue=ESMA, reportChecks={'MajorVersion': ['1', '1', '2']},
                                        reportStatus='Requested')
        self.reportingFns.assertReports(self.receiver_8_1, deal['dealId'], [], reportType='STATE:PTC', venue=ESMA,
                                        reportStatus='Requested')

        self.log.info('Testing for ESMA STATE:CONF Reports')
        self.reportingFns.waitForReportInfoNotification(self.sender_8_1, notifCrit2, venue=ESMA,
                                                        reportType='STATE:CONF', reportStatus='Sent')
        self.reportingFns.assertReports(self.sender_8_1, deal['dealId'], ['NTR', 'NEX', 'NTR'], reportType='STATE:CONF',
                                        venue=ESMA,
                                        reportChecks={'MajorVersion': ['1', '1', '2']}, reportStatus='Requested')
        self.reportingFns.assertReports(self.receiver_8_1, deal['dealId'], ['NTR', 'NEX', 'NTR'],
                                        reportType='STATE:CONF', venue=ESMA,
                                        reportChecks={'MajorVersion': ['1', '1', '2']}, reportStatus='Requested')

        self.log.info('Waiting for Completed Report Info Notifications')
        for reportType, transMode in [('STATE:PTC', 'New'),
                                      ('STATE:CONF', 'New'),
                                      ('STATE:PTC', 'Exit'),
                                      ('STATE:CONF', 'Exit'),
                                      ('STATE:CONF', 'Exit')]:
            self.reportingFns.waitForReportInfoNotification(self.sender_8_1, notifCrit, venue=ESMA,
                                                            reportType=reportType, assetClass='InterestRate',
                                                            transType='Trade', transMode=transMode)
        self.reportingFns.waitForReportInfoNotification(self.sender_8_1, notifCrit2, venue=ESMA, reportType='STATE:PTC')
        self.reportingFns.waitForReportInfoNotification(self.sender_8_1, notifCrit2, venue=ESMA,
                                                        reportType='STATE:CONF')

        """mso check baselines"""
        #Check cancelled CONF Party A
        self.log.info('Check MSO XML Baselines for ESMA STATE:CONF')
        basePath = os.path.join('pyapi', 'test_ESMA_AmendErrorCorrection_UTIChange')
        for reportType, version, expected, transactionMode in [('STATE:PTC',  1, 'PTC_Cancel.xml',   'Exit'),
                                                               ('STATE:CONF', 1, 'CONF_Cancel.xml',  'Exit'),
                                                               ('STATE:PTC',  2, 'PTC_ErrCorr.xml',  ''),
                                                               ('STATE:CONF', 2, 'CONF_ErrCorr.xml', '')]:
            expected = os.path.join(basePath, expected)
            actual = '{0}.Actual.xml'.format(expected)
            self.msoFns.compareMSOXML(deal['dealId'], expected, actual, regime='EMIR', reportType=reportType,
                                      onBehalfOf='partyA', version=version, transactionMode=transactionMode)

        """baseline comparisons"""
        self.log.info('Comparing report baselines')
        baseline = os.path.join('RATES', 'pyapi', 'test_ESMA_AmendErrorCorrection_UTIChange',
                                'UTIChangeErrorCorrection.csv')
        self.reportingFns.compareReportingDetails(self.sender_8_1, deal['dealId'], venue=ESMA, baseline=baseline)

        self.processFns.CloseProgram('sender_8_1')
        self.processFns.CloseProgram('receiver_8_1')

    @gen_curried_tests(trade=trades)
    def test_ESMA_AmendErrorCorrection_PtyADoNotReport(self, trade):
        """Test amendment (ErrorCorrection Party A changes reportPTC and reportCONF to Do Not Report)"""
        self.processFns.ExecutePermissionFile([os.path.join('Reporting', 'pyapi', 'ESMA', 'ESMA_Rates_1',
                                                            'test_ESMA_AmendErrorCorrection_PtyADoNotReport.txt')])

        # Setup user le details
        self.log.info('setting up LE and PD')
        self.sender_9_1.bic = self.sender_9_1.defaultLE = self.senderLE_9_1.LEBIC
        self.receiver_9_1.bic = self.receiver_9_1.defaultLE = self.receiverLE_9_1.LEBIC
        self.sender_9_1.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiver_9_1.pd = PrivateData(swTradingBookId='Book1').toxml()

        self.processFns.Login('sender_9_1')
        self.processFns.Login('receiver_9_1')

        """New deal to released"""
        self.log.info('Submitting new direct deal to released')
        deal = CompleteDirectDeal(self.sender_9_1, self.receiver_9_1, trade)
        self.log.info('Deal Details: {0}'.format(deal))
        swdml = self.sender_9_1.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])

        self.log.info('Testing for ESMA STATE:PTC report trigger')
        notifCrit = {'dealId': deal['dealId'], 'majorVer': 1}
        self.reportingFns.waitForReportInfoNotification(self.sender_9_1, notifCrit, venue=ESMA, reportType='STATE:PTC',
                                                        reportStatus='Requested')
        self.log.info('Testing for ESMA STATE:PTC Reports')
        self.reportingFns.assertReports(self.sender_9_1, deal['dealId'], ['NTR'], reportType='STATE:PTC', venue=ESMA,
                                        reportChecks={'MajorVersion': ['1']}, reportStatus='Requested')

        self.log.info('Testing for ESMA STATE:CONF report trigger')
        self.reportingFns.waitForReportInfoNotification(self.sender_9_1, notifCrit, venue=ESMA, reportType='STATE:CONF',
                                                        reportStatus='Requested')
        self.reportingFns.waitForReportInfoNotification(self.sender_9_1, notifCrit, venue=ESMA, reportType='STATE:CONF',
                                                        reportStatus='Requested')
        self.log.info('Testing for ESMA STATE:CONF Reports')
        self.reportingFns.assertReports(self.sender_9_1, deal['dealId'], ['NTR'], reportType='STATE:CONF', venue=ESMA,
                                        reportChecks={'MajorVersion': ['1']}, reportStatus='Requested')

        self.log.info('Verify reports have gone to completed before proceeding')
        self.reportingFns.waitForReportInfoNotification(self.sender_9_1, notifCrit, venue=ESMA, reportType='STATE:PTC')
        self.reportingFns.waitForReportInfoNotification(self.sender_9_1, notifCrit, venue=ESMA, reportType='STATE:CONF')
        self.reportingFns.waitForReportInfoNotification(self.sender_9_1, notifCrit, venue=ESMA, reportType='STATE:CONF')

        """amendment Error Correction """
        self.log.info('Completing Error Correction Amendment')
        values = {'//fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swAmendmentType': 'ErrorCorrection'}

        self.sender_9_1.pd = PrivateData(swESMAReporting(swReportPTC='Do Not Report',
                                                         swReportCONF='Do Not Report')).toxml()

        deal = CompleteAmendment(self.sender_9_1, self.receiver_9_1, deal['sender'], swdml, override=values)
        swdml = self.sender_9_1.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
        self.log.info('Deal Details: {0}'.format(deal))

        self.log.info('Testing for ESMA STATE:CONF report trigger')
        notifCrit = {'dealId': deal['dealId'], 'majorVer': 2}
        self.reportingFns.waitForReportInfoNotification(self.receiver_9_1, notifCrit, venue=ESMA,
                                                        reportType='STATE:CONF', reportStatus='Requested')
        self.log.info('Testing for ESMA STATE:CONF Reports')
        self.reportingFns.assertReports(self.receiver_9_1, deal['dealId'], ['NTR', 'NTR'], reportType='STATE:CONF',
                                        venue=ESMA, reportChecks={'MajorVersion': ['1', '2']}, reportStatus='Requested')
        self.reportingFns.assertReports(self.sender_9_1, deal['dealId'], ['NTR'], reportType='STATE:CONF', venue=ESMA,
                                        reportChecks={'MajorVersion': ['1']}, reportStatus='Requested')

        self.log.info('Verify reports have gone to completed before proceeding')
        self.reportingFns.waitForReportInfoNotification(self.sender_9_1, notifCrit, venue=ESMA, reportType='STATE:CONF')
        self.reportingFns.waitForReportInfoNotification(self.sender_9_1, notifCrit, venue=ESMA, reportType='STATE:CONF')

        """mso xml baseline comparison"""
        self.log.info('Check MSO XML Baselines for ESMA STATE:CONF onBehalfOf partyA')
        expected = os.path.join('PyAPI', 'test_ESMA_AmendErrorCorrection_PtyADoNotReport', 'ESMA_CONF.xml')
        actual = '{0}.Actual.xml'.format(expected)
        self.msoFns.compareMSOXML(deal['dealId'], expected, actual, regime='EMIR', reportType='STATE:CONF', version=2)

        """Check only reports are now sent from side B"""
        self.log.info('Check only reports are now sent from side B')
        baseline = os.path.join('RATES', 'pyapi', 'test_ESMA_AmendErrorCorrection_PtyADoNotReport',
                                'ErrorCorrec_OnlyPtyBReports.csv')
        self.reportingFns.compareReportingDetails(self.receiver_9_1, deal['dealId'], venue=ESMA, baseline=baseline)

        self.processFns.CloseProgram('sender_9_1')
        self.processFns.CloseProgram('receiver_9_1')

    @gen_curried_tests(trade=trades)
    def test_ESMA_AmendErrorCorrection_CounterpartyChange(self, trade):
        """Test amendment (ErrorCorrection to change counterparty )"""
        self.processFns.ExecutePermissionFile([os.path.join('Reporting', 'pyapi', 'ESMA', 'ESMA_Rates_1',
                                                            'test_ESMA_AmendErrorCorrection_CounterpartyChange.txt')])

        # Setup user le details
        self.log.info('setting up LE and PD')
        self.sender_10_1.bic = self.sender_10_1.defaultLE = self.senderLE_10_1.LEBIC
        self.receiver_10_1.bic = self.receiver_10_1.defaultLE = self.receiverLE_10_1.LEBIC
        self.sender_10_1.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiver_10_1.pd = PrivateData(swTradingBookId='Book1').toxml()

        self.processFns.Login('sender_10_1')
        self.processFns.Login('receiver_10_1')

        """New deal to released"""
        self.log.info('Submitting new direct deal to released')
        deal = CompleteDirectDeal(self.sender_10_1, self.receiver_10_1, trade)
        self.log.info('Deal Details: {0}'.format(deal))
        swdml = self.sender_10_1.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])

        self.log.info('Testing for ESMA STATE:PTC Sent report notification')
        notifCrit = {'dealId': deal['dealId'], 'majorVer': 1}
        self.reportingFns.waitForReportInfoNotification(self.sender_10_1, notifCrit, venue=ESMA, reportType='STATE:PTC',
                                                        reportStatus='Sent')
        self.log.info('Testing for ESMA STATE:CONF Sent report notification')
        self.reportingFns.waitForReportInfoNotification(self.sender_10_1, notifCrit, venue=ESMA,
                                                        reportType='STATE:CONF', reportStatus='Sent')

        self.log.info('Testing for ESMA STATE:PTC Requested reports')
        self.reportingFns.assertReports(self.sender_10_1, deal['dealId'], ['NTR'], reportType='STATE:PTC', venue=ESMA,
                                        reportChecks={'MajorVersion': ['1']}, reportStatus='Requested')
        self.log.info('Testing for ESMA STATE:PTC Requested reports')
        self.reportingFns.assertReports(self.sender_10_1, deal['dealId'], ['NTR'], reportType='STATE:CONF', venue=ESMA,
                                        reportChecks={'MajorVersion': ['1']}, reportStatus='Requested')

        """waitFor completed reports"""
        self.log.info('Waiting for completed reports for Major 1')
        notifCrit = {'dealId':   deal['dealId'],
                     'majorVer': 1}
        self.reportingFns.waitForReportInfoNotification(self.sender_10_1, notifCrit, venue=ESMA, reportType='STATE:PTC')
        self.reportingFns.waitForReportInfoNotification(self.sender_10_1, notifCrit, venue=ESMA,
                                                        reportType='STATE:CONF')

        """amendment Error Correction """
        self.log.info('Completing Error Correction Amendment')
        values = {'//fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swAmendmentType': 'ErrorCorrection',
                  '//fpml:party[@id=\'partyB\']/fpml:partyId': self.receiverLE_10_2.LEBIC,
                  '//fpml:party[@id=\'partyB\']/fpml:partyName': 'ES2bklegalentityB10_2',
        }
        """changing counterparty to counterparty within jurisdiction but is set to Do Not Report for ESMA"""
        deal = CompleteAmendment(self.sender_10_1, self.receiver_10_1, deal['sender'], swdml, override=values)
        self.log.info('Deal Details: {0}'.format(deal))

        swml = self.sender_10_1.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
        self.assertEqual(GetValue(swml, '//swml:party[@id=\'partyB\']/fpml:partyId'), self.receiverLE_10_2.LEBIC)

        self.log.info('Testing for ESMA STATE:PTC Sent report notifications')
        notifCrit = {'dealId':   deal['dealId'],
                     'majorVer': 2}
        self.reportingFns.waitForReportInfoNotification(self.sender_10_1, notifCrit, venue=ESMA, reportType='STATE:PTC',
                                                        reportStatus='Sent')
        self.log.info('Testing for ESMA STATE:CONF Sent report notifications')
        self.reportingFns.waitForReportInfoNotification(self.sender_10_1, notifCrit, venue=ESMA,
                                                        reportType='STATE:CONF', reportStatus='Sent')

        self.log.info('Testing for ESMA STATE:PTC Requested reports')
        self.reportingFns.assertReports(self.sender_10_1, deal['dealId'], ['NTR', 'NTR'], reportType='STATE:PTC',
                                        venue=ESMA, reportChecks={'MajorVersion': ['1', '2']}, reportStatus='Requested')
        self.log.info('Testing for ESMA STATE:CONF Requested reports')
        self.reportingFns.assertReports(self.sender_10_1, deal['dealId'], ['NTR', 'NTR'], reportType='STATE:CONF',
                                        venue=ESMA, reportChecks={'MajorVersion': ['1', '2']}, reportStatus='Requested')

        """Check mso """
        self.log.info('Check MSO XML Baselines for ESMA STATE:PTC')
        expected = os.path.join('PyAPI', 'test_ESMA_AmendErrorCorrection_CounterpartyChange', 'CptyChange_PTC.xml')
        actual = '{0}.Actual.xml'.format(expected)
        self.msoFns.compareMSOXML(deal['dealId'], expected, actual, regime='EMIR', reportType='STATE:PTC', version=2)

        self.log.info('Check MSO XML Baselines for ESMA STATE:CONF onBehalfOf partyA')
        expected = os.path.join('PyAPI', 'test_ESMA_AmendErrorCorrection_CounterpartyChange', 'CptyChange_CONF.xml')
        actual = '{0}.Actual.xml'.format(expected)
        self.msoFns.compareMSOXML(deal['dealId'], expected, actual, regime='EMIR', reportType='STATE:CONF', version=2)

        """Check only reports are now sent from side A"""
        self.log.info('Check only reports are now sent from side A')
        self.reportingFns.waitForReportInfoNotification(self.sender_10_1, notifCrit, venue=ESMA,
                                                        reportType='STATE:CONF', reportStatus='Completed')
        baseline = os.path.join('RATES', 'pyapi', 'test_ESMA_AmendErrorCorrection_CounterpartyChange',
                                'ErrorCorr_CptyChange.csv')
        self.reportingFns.compareReportingDetails(self.receiver_10_1, deal['dealId'], venue=ESMA, baseline=baseline)

        self.processFns.CloseProgram('sender_10_1')
        self.processFns.CloseProgram('receiver_10_1')

if __name__ == "__main__":
    runAutoTest()
