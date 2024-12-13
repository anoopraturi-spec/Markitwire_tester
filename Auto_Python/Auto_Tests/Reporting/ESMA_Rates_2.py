__author__ = 'rachel.beth'
# ES4

import os
import swig_pyapi
from auto_testbase import AutoTestCase, runAutoTest, ESMA
from auto_tradedata import TradeFiles
from pyapi.util import *
from pyapi.deal import CompleteBrokeredDeal
from pyapi.mwxml.mwPrivateData import PrivateData
from test_common import gen_curried_tests


class ESMA_Broker_Rates(AutoTestCase):
    auto_community_id = 'ES4'
    communityFile = os.path.join(os.environ['AUTOPYTHON_TEST_BASEPATH'], 'TestUserMappings', 'ExternalCommunity',
                                 'Reporting', 'ESMA', 'ESMA_Rates_2_Community.xls')

    userMap = {'broker_1_1':        'b1u1_1',
               'receiver1_1_1':     'p1da1_1',
               'receiverLE1_1_1':   'p1le1_1',
               'receiver2_1_1':     'p2da1_1',
               'receiverLE2_1_1':   'p2le1_1',
               'broker_2_1':        'b1u2_1',
               'receiver1_2_1':     'p1da2_1',
               'receiverLE1_2_1':   'p1le2_1',
               'receiver2_2_1':     'p2da2_1',
               'receiverLE2_2_1':   'p2le2_1',
               'broker_3_1':        'b1u3_1',
               'receiver1_3_1':     'p1da3_1',
               'receiverLE1_3_1':   'p1le3_1',
               'receiver2_3_1':     'p2da3_1',
               'receiverLE2_3_1':   'p2le3_1'}


    @gen_curried_tests(trade=getattr(TradeFiles, 'irs_swbml_42'))
    def test_ESMA_BrokerAccept_Affirm(self, trade):
        """
        Test broker new deal workflow accept affirm
        """
        self.processFns.ExecutePermissionFile([os.path.join('Reporting', 'pyapi', 'ESMA', 'ESMA_Rates_2',
                                                            'test_ESMA_BrokerAccept_Affirm.txt')])

        """Setup user le details"""
        self.log.info('setting up LE and PD')
        self.receiver1_1_1.bic = self.receiver1_1_1.defaultLE = self.receiverLE1_1_1.LEBIC
        self.receiver2_1_1.bic = self.receiver2_1_1.defaultLE = self.receiverLE2_1_1.LEBIC
        self.receiver1_1_1.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiver2_1_1.pd = PrivateData(swTradingBookId='Book1').toxml()

        self.processFns.Login('broker_1_1')
        self.processFns.Login('receiver1_1_1')
        self.processFns.Login('receiver2_1_1')

        """Broker submits new deal"""
        self.log.info('Submitting new brokered deal')
        deal = CompleteBrokeredDeal(self.broker_1_1, self.receiver1_1_1, self.receiver2_1_1, trade, submitOnly=True)
        self.log.info('Trade Details: {0}'.format(deal))

        """ReceiverA1 picks up broker deal and accepts trade"""
        self.log.info('receiver1_1_1 picks up broker deal and accepts trade')
        deal['receiver1_1_1'] = self.receiver1_1_1.DealPickup(deal['receiverA'], self.receiver1_1_1.pd)
        deal['receiver1_1_1'] = self.receiver1_1_1.waitFor({'dealId': deal['dealId'], 'newStateStr': 'PickedUp'})['dvh']
        deal['receiver1_1_1'] = self.receiver1_1_1.DealAccept(deal['receiver1_1_1'], self.receiver1_1_1.pd)

        """ReceiverB1 picks up broker deal and accepts trade"""
        self.log.info('receiver2_1_1 picks up broker deal and accepts trade')
        deal['receiver2_1_1'] = self.receiver2_1_1.DealPickup(deal['receiverB'], self.receiver2_1_1.pd)
        deal['receiver2_1_1'] = self.receiver2_1_1.waitFor({'dealId': deal['dealId'], 'newStateStr': 'PickedUp'})['dvh']
        deal['receiver2_1_1'] = self.receiver2_1_1.DealAccept(deal['receiver2_1_1'], self.receiver2_1_1.pd)
        self.receiver2_1_1.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Accepted'})
        deal['receiver2_1_1'] = self.receiver2_1_1.waitFor({'dealId': deal['dealId'], 'contractState': 'New',
                                                            'newStateStr': 'AcceptedWithThirdParty'})['dvh']

        """ReceiverA1 affirms"""
        self.log.info('receiver1_1_1 affirms')
        self.receiver1_1_1.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Accepted'})
        deal['receiver1_1_1'] = self.receiver1_1_1.waitFor({'dealId': deal['dealId'], 'contractState': 'New',
                                                            'newStateStr': 'AcceptedWithThirdParty'})['dvh']
        deal['receiver1_1_1'] = self.receiver1_1_1.DealAffirm(deal['receiver1_1_1'], '', self.receiver1_1_1.pd, '')
        deal['receiver1_1_1'] = self.receiver1_1_1.waitFor({'dealId': deal['dealId'], 'contractState': 'New',
                                                            'newStateStr': 'Affirm'})['dvh']

        """check reports PTC generated at first affirm"""
        self.log.info('Check ESMA STATE:PTC report triggered at first affirm')
        notifCrit = {'dealId': deal['dealId'], 'majorVer': 1}
        self.reportingFns.waitForReportInfoNotification(self.receiver1_1_1, notifCrit, venue=ESMA,
                                                        reportType='STATE:PTC', reportStatus='Requested')
        self.reportingFns.assertReports(self.receiver1_1_1, deal['dealId'], ['NTR'], reportType='STATE:PTC', venue=ESMA,
                                        reportChecks={'MajorVersion': ['1']}, reportStatus='Requested')

        """ ReceiverB1 affirms"""
        self.log.info('receiver2_1_1 affirms')
        deal['receiver2_1_1'] = self.receiver2_1_1.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION,
                                                                        swig_pyapi.SWS_LATESTVERSION,
                                                                        swig_pyapi.SWS_MYSIDE)
        deal['receiver2_1_1'] = self.receiver2_1_1.DealAffirm(deal['receiver2_1_1'], '', self.receiver2_1_1.pd, '')
        self.receiver2_1_1.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'CptyAffirm'})
        self.receiver2_1_1.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})
        deal['receiver1_1_1'] = self.receiver1_1_1.waitFor({'dealId': deal['dealId'], 'contractState': 'New',
                                                            'newStateStr': 'Done'})['dvh']

        """Check ESMA STATE:CONF report triggered at second affirm"""
        self.log.info('Check ESMA STATE:CONF report triggered at second affirm')
        for who in [self.receiver1_1_1, self.receiver2_1_1]:
            self.reportingFns.waitForReportInfoNotification(who, notifCrit, venue=ESMA, reportType='STATE:CONF',
                                                            reportStatus='Requested')
            self.reportingFns.assertReports(who, deal['dealId'], ['NTR'], reportType='STATE:CONF', venue=ESMA,
                                            reportChecks={'MajorVersion': ['1']}, reportStatus='Requested')
            self.reportingFns.waitForReportInfoNotification(who, notifCrit, venue=ESMA, reportType='STATE:CONF',
                                                            reportStatus='Generated')

        """ReceiverA1 releases"""
        self.log.info('receiver1_1_1 releases')
        deal['receiver1_1_1'] = self.receiver1_1_1.DealRelease(deal['receiver1_1_1'], self.receiver1_1_1.pd)
        self.receiver1_1_1.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})

        """ReceiverB1 releases"""
        self.log.info('receiver2_1_1 releases')
        deal['receiver2_1_1'] = self.receiver2_1_1.DealRelease(deal['receiver2_1_1'], self.receiver2_1_1.pd)
        self.receiver2_1_1.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})

        """Give reports a chance to go to Completed before proceeding"""
        self.log.info('Give reports a chance to go to Completed before proceeding')
        notifCrit = {'dealId':   deal['dealId'],
                     'majorVer': 1}
        self.reportingFns.waitForReportInfoNotification(self.receiver1_1_1, notifCrit, venue=ESMA,
                                                        reportType='STATE:PTC')
        self.reportingFns.waitForReportInfoNotification(self.receiver1_1_1, notifCrit, venue=ESMA,
                                                        reportType='STATE:CONF')
        self.reportingFns.waitForReportInfoNotification(self.receiver1_1_1, notifCrit, venue=ESMA,
                                                        reportType='STATE:CONF')
        self.reportingFns.waitForReportInfoNotification(self.receiver2_1_1, notifCrit, venue=ESMA,
                                                        reportType='STATE:CONF')
        self.reportingFns.waitForReportInfoNotification(self.receiver2_1_1, notifCrit, venue=ESMA,
                                                        reportType='STATE:CONF')

        """MSO XML baseline comparison"""
        self.log.info('Check MSO XML Baselines for ESMA Reports')
        basePath = os.path.join('PyAPI', 'test_ESMA_Broker_Accept_Affirm')
        for expected, reportType, onBehalfOf in [('New_PTC.xml',       'STATE:PTC',  ''),
                                                 ('New_CONF_ptyA.xml', 'STATE:CONF', 'partyA'),
                                                 ('New_CONF_ptyB.xml', 'STATE:CONF', 'partyB')]:
            expected = os.path.join(basePath, expected)
            actual = expected + '.Actual.xml'
            self.msoFns.compareMSOXML(deal['dealId'], expected, actual, regime='EMIR', reportType=reportType,
                                      onBehalfOf=onBehalfOf)

        """baseline comparisons"""
        self.log.info('Comparing report baselines')
        for name, who in [('ReceiverA', self.receiver1_1_1),
                          ('ReceiverB', self.receiver2_1_1)]:
            baseline = os.path.join('RATES', 'pyapi', 'test_ESMA_Broker_Accept_Affirm', 'ESMA_{0}.csv'.format(name))
            self.reportingFns.compareReportingDetails(who, deal['dealId'], venue=ESMA, baseline=baseline)

        self.processFns.CloseProgram('broker_1_1')
        self.processFns.CloseProgram('receiver1_1_1')
        self.processFns.CloseProgram('receiver2_1_1')


    @gen_curried_tests(trade=getattr(TradeFiles, 'irs_swbml_42'))
    def test_ESMA_BrokerAcceptAffirm(self, trade):
        """
        Test broker new deal workflow acceptaffirm
        Known Issues:
        MWDEV-40433
        MWDEV-40185
        """
        self.processFns.ExecutePermissionFile([os.path.join('Reporting', 'pyapi', 'ESMA', 'ESMA_Rates_2',
                                                            'test_ESMA_BrokerAcceptAffirm.txt')])

        """Setup user le details"""
        self.log.info('setting up LE and PD')
        self.receiver1_2_1.bic = self.receiver1_2_1.defaultLE = self.receiverLE1_2_1.LEBIC
        self.receiver2_2_1.bic = self.receiver2_2_1.defaultLE = self.receiverLE2_2_1.LEBIC
        self.receiver1_2_1.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiver2_2_1.pd = PrivateData(swTradingBookId='Book1').toxml()

        self.processFns.Login('broker_2_1')
        self.processFns.Login('receiver1_2_1')
        self.processFns.Login('receiver2_2_1')

        """Broker submits new deal"""
        self.log.info('Submitting new brokered deal')
        deal = CompleteBrokeredDeal(self.broker_2_1, self.receiver1_2_1, self.receiver2_2_1, trade, submitOnly=True)
        self.log.info('Trade Details: {}'.format(deal))

        """ReceiverA1 picks up brokered deal"""
        self.log.info('receiver1_2_1 picks up brokered deal')
        self.receiver1_2_1.DealPickup(deal['receiverA'], self.receiver1_2_1.pd)
        deal['receiver1_2_1'] = self.receiver1_2_1.waitFor({'dealId': deal['dealId'], 'newStateStr': 'PickedUp'})['dvh']

        """check reports - no PTC exists"""
        """https://msjira.markitserv.com/browse/MWDEV-40185"""
        #FIXME: Actually check no PTC reports
        self.log.info('Check no ESMA STATE:PTC report exists. MWDEV-40185')

        """ReceiverA1 AcceptAffirms"""
        self.log.info('receiver1_2_1 AcceptAffirms')
        self.receiver1_2_1.DealAcceptAffirm(deal['receiver1_2_1'], self.receiver1_2_1.pd)

        """ReceiverB1 picks up brokered deal"""
        self.log.info('receiver2_2_1 picks up brokered deal')
        self.receiver2_2_1.DealPickup(deal['receiverB'], self.receiver2_2_1.pd)
        deal['receiver2_2_1'] = self.receiver2_2_1.waitFor({'dealId': deal['dealId'], 'newStateStr': 'PickedUp'})['dvh']

        """ReceiverB1 AcceptAffirms"""
        self.log.info('receiver2_2_1 AcceptAffirms')
        self.receiver2_2_1.DealAcceptAffirm(deal['receiver2_2_1'], self.receiver2_2_1.pd)
        self.receiver2_2_1.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Accepted'})
        self.receiver2_2_1.waitFor({'dealId': deal['dealId'], 'contractState': 'New',
                                    'newStateStr': 'AcceptedWithThirdParty'})
        self.receiver1_2_1.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Accepted'})
        self.receiver1_2_1.waitFor({'dealId': deal['dealId'], 'contractState': 'New',
                                    'newStateStr': 'AcceptedWithThirdParty'})
        deal['receiver2_2_1'] = self.receiver2_2_1.waitFor({'dealId': deal['dealId'], 'contractState': 'New',
                                                            'newStateStr': 'Done'})['dvh']
        deal['receiver1_2_1'] = self.receiver1_2_1.waitFor({'dealId': deal['dealId'], 'contractState': 'New',
                                                            'newStateStr': 'Done'})['dvh']

        """check reports"""
        self.log.info('Checking for ESMA STATE:CONF Requested ReportInfo notifications')
        notifCrit = {'dealId': deal['dealId'], 'majorVer': 1}
        self.reportingFns.waitForReportInfoNotification(self.receiver1_2_1, notifCrit, venue=ESMA,
                                                        reportType='STATE:CONF', reportStatus='Requested')
        self.reportingFns.waitForReportInfoNotification(self.receiver2_2_1, notifCrit, venue=ESMA,
                                                        reportType='STATE:CONF', reportStatus='Requested')

        self.reportingFns.assertReports(self.receiver1_2_1, deal['dealId'], ['NTR'], reportType='STATE:CONF',
                                        venue=ESMA, reportChecks={'MajorVersion': ['1']}, reportStatus='Requested')
        self.reportingFns.assertReports(self.receiver2_2_1, deal['dealId'], ['NTR'], reportType='STATE:CONF',
                                        venue=ESMA, reportChecks={'MajorVersion': ['1']}, reportStatus='Requested')

        """ReceiverA1 releases"""
        self.log.info('receiver1_2_1 releases')
        self.receiver1_2_1.DealRelease(deal['receiver1_2_1'], self.receiver1_2_1.pd)

        """ReceiverB1 releases"""
        self.log.info('receiver2_2_1 releases')
        self.receiver2_2_1.DealRelease(deal['receiver2_2_1'], self.receiver2_2_1.pd)

        """Checkig Sent Reports"""
        self.log.info('Checking ESMA STATE:CONF Sent reports')
        self.reportingFns.waitForReportInfoNotification(self.receiver1_2_1, notifCrit, venue=ESMA,
                                                        reportType='STATE:CONF', reportStatus='Sent')
        self.reportingFns.assertReports(self.receiver1_2_1, deal['dealId'], ['NTR'], reportType='STATE:CONF',
                                        venue=ESMA, reportChecks={'MajorVersion': ['1']}, reportStatus='Sent')

        """Give reports a chance to go to Completed before proceeding"""
        self.log.info('Waiting for reports to go to Completed')
        notifCrit = {'dealId':   deal['dealId'],
                     'majorVer': 1}
        self.reportingFns.waitForReportInfoNotification(self.receiver1_2_1, notifCrit, venue=ESMA,
                                                        reportType='STATE:CONF')
        self.reportingFns.waitForReportInfoNotification(self.receiver2_2_1, notifCrit, venue=ESMA,
                                                        reportType='STATE:CONF')

        """MSO XML baseline comparison"""
        self.log.info('Check MSO XML Baselines for ESMA STATE:CONF for Parties')
        basePath = os.path.join('PyAPI', 'test_ESMA_Broker_AcceptAffirm')
        for expected, reportType, onBehalfOf in [('New_CONF_ptyA.xml', 'STATE:CONF', 'partyA'),
                                                 ('New_CONF_ptyB.xml', 'STATE:CONF', 'partyB')]:
            expected = os.path.join(basePath, expected)
            actual = expected + '.Actual.xml'
            self.msoFns.compareMSOXML(deal['dealId'], expected, actual, regime='EMIR', reportType=reportType,
                                  onBehalfOf=onBehalfOf)

        """baseline comparisons"""
        self.log.info('Comparing report baselines')
        for name, who in [('ReceiverA', self.receiver1_2_1),
                          ('ReceiverB', self.receiver2_2_1)]:
            baseline = os.path.join('RATES', 'pyapi', 'test_ESMA_Broker_AcceptAffirm', 'ESMA_{0}.csv'.format(name))
            self.reportingFns.compareReportingDetails(who, deal['dealId'], venue=ESMA, baseline=baseline)

        self.processFns.CloseProgram('broker_2_1')
        self.processFns.CloseProgram('receiver1_2_1')
        self.processFns.CloseProgram('receiver2_2_1')

    @gen_curried_tests(trade=getattr(TradeFiles, 'irs_swbml_42'))
    def test_ESMA_BrokerRejectResubmit_PtyBPullsReAffirms(self, trade):
        """
        Test broker new deal workflow reject resubmit
        """
        self.processFns.ExecutePermissionFile([os.path.join('Reporting', 'pyapi', 'ESMA', 'ESMA_Rates_2',
                                                            'test_ESMA_BrokerRejectResubmit_PtyBPullsReAffirms.txt')])

        """Setup user le details"""
        self.log.info('setting up LE and PD')
        self.receiver1_3_1.bic = self.receiver1_3_1.defaultLE = self.receiverLE1_3_1.LEBIC
        self.receiver2_3_1.bic = self.receiver2_3_1.defaultLE = self.receiverLE2_3_1.LEBIC
        self.receiver1_3_1.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiver2_3_1.pd = PrivateData(swTradingBookId='Book1').toxml()

        self.processFns.Login('broker_3_1')
        self.processFns.Login('receiver1_3_1')
        self.processFns.Login('receiver2_3_1')

        """Broker submits new deal"""
        self.log.info('Submitting new brokered deal')
        deal = CompleteBrokeredDeal(self.broker_3_1, self.receiver1_3_1, self.receiver2_3_1, trade, submitOnly=True)
        self.log.info('Trade Details: {}'.format(deal))

        """receiver2_3_1 picks up broker deal and acceptaffirms trade"""
        self.log.info('receiver2_3_1 picks up broker deal and acceptaffirms trade')
        self.receiver2_3_1.DealPickup(deal['receiverB'], self.receiver2_3_1.pd)
        deal['receiver2_3_1'] = self.receiver2_3_1.waitFor({'dealId': deal['dealId'], 'newStateStr': 'PickedUp'})['dvh']
        self.receiver2_3_1.DealAcceptAffirm(deal['receiver2_3_1'], self.receiver2_3_1.pd)

        """ReceiverA1 picks up"""
        self.log.info('receiver1_3_1 picks up')
        deal['receiver1_3_1'] = self.receiver1_3_1.DealPickup(deal['receiverA'], self.receiver1_3_1.pd)

        """Broker Withdraws and Resubmits deal"""
        self.log.info('broker_3_1 withdraws and resubmits deal')
        deal['broker'] = self.broker_3_1.DealWithdraw(deal['brokerId'])
        deal = CompleteBrokeredDeal(self.broker_3_1, self.receiver1_3_1, self.receiver2_3_1, trade,
                                    resubmit=True, brokerId=deal['brokerId'], submitOnly=True)
        self.log.info('Trade Details: {}'.format(deal))

        """receiver2_3_1 re-affirms trade"""
        self.log.info('receiver2_3_1 re-affirms trade')
        deal['receiver2_3_1'] = self.receiver2_3_1.waitFor({'dealId': deal['dealId'],
                                                            'newState': swig_pyapi.SWDS_BrokeredPickedUp,
                                                            'newStateStr': 'Pending'})['dvh']
        self.receiver2_3_1.DealAcceptAffirm(deal['receiver2_3_1'], self.receiver2_3_1.pd)
        self.receiver2_3_1.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Accepted'})

        """receiver1_3_1 accepts"""
        self.log.info('receiver1_3_1 accepts')
        deal['receiver1_3_1'] = self.receiver1_3_1.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION,
                                                                        swig_pyapi.SWS_LATESTVERSION,
                                                                        swig_pyapi.SWS_MYSIDE)
        self.receiver1_3_1.DealAccept(deal['receiver1_3_1'], self.receiver1_3_1.pd)
        self.receiver1_3_1.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Accepted'})

        """receiver2_3_1 pulls trade and re-affirms"""
        self.log.info('receiver2_3_1 pulls trade and re-affirms')
        deal['receiver2_3_1'] = self.receiver2_3_1.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION,
                                                                        swig_pyapi.SWS_LATESTVERSION,
                                                                        swig_pyapi.SWS_MYSIDE)
        deal['receiver2_3_1'] = self.receiver2_3_1.DealPull(deal['receiver2_3_1'])
        deal['receiver2_3_1'] = self.receiver2_3_1.DealAffirm(deal['receiver2_3_1'], '', self.receiver2_3_1.pd, '')

        """check reports"""
        self.log.info('Checking for ESMA STATE:PTC Requested ReportInfo notifications')
        notifCrit = {'dealId':   deal['dealId'],
                     'majorVer': 1}
        self.reportingFns.waitForReportInfoNotification(self.receiver1_3_1, notifCrit, venue=ESMA,
                                                        reportType='STATE:PTC', reportStatus='Requested')
        self.reportingFns.waitForReportInfoNotification(self.receiver2_3_1, notifCrit, venue=ESMA,
                                                        reportType='STATE:PTC', reportStatus='Requested')
        self.reportingFns.assertReports(self.receiver1_3_1, deal['dealId'], [], reportType='STATE:PTC', venue=ESMA,
                                        reportStatus='Requested')
        self.reportingFns.assertReports(self.receiver2_3_1, deal['dealId'], ['NTR', 'NTR'], reportType='STATE:PTC',
                                        venue=ESMA, reportStatus='Requested')

        """receiver1_3_1 affirms"""
        self.log.info('receiver1_3_1 affirms')
        self.receiver1_3_1.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'CptyAffirm'})
        deal['receiver1_3_1'] = self.dealFns.GetLatestDVH(self.receiver1_3_1, deal['dealId'])
        self.receiver1_3_1.DealAffirm(deal['receiver1_3_1'], '', self.receiver1_3_1.pd, '')
        deal['receiver2_3_1'] = self.receiver2_3_1.waitFor({'dealId': deal['dealId'], 'contractState': 'New',
                                                            'newStateStr': 'Done'})['dvh']
        deal['receiver1_3_1'] = self.receiver1_3_1.waitFor({'dealId': deal['dealId'], 'contractState': 'New',
                                                            'newStateStr': 'Done'})['dvh']

        """check CONF generated"""
        self.log.info('Checking for ESMA STATE:CONF Requested ReportInfo notifications')
        self.reportingFns.waitForReportInfoNotification(self.receiver1_3_1, notifCrit, venue=ESMA,
                                                        reportType='STATE:CONF', reportStatus='Sent')
        self.reportingFns.waitForReportInfoNotification(self.receiver2_3_1, notifCrit, venue=ESMA,
                                                        reportType='STATE:CONF', reportStatus='Sent')
        self.reportingFns.assertReports(self.receiver1_3_1, deal['dealId'], ['NTR'], reportType='STATE:CONF',
                                        venue=ESMA, reportChecks={'MajorVersion': ['1']}, reportStatus='Sent')
        self.reportingFns.assertReports(self.receiver2_3_1, deal['dealId'], [], reportType='STATE:CONF', venue=ESMA,
                                        reportStatus='Sent')

        """receiver1_3_1 releases"""
        self.log.info('receiver1_3_1 releases')
        self.receiver1_3_1.DealRelease(deal['receiver1_3_1'], self.receiver1_3_1.pd)

        """receiver2_3_1 releases"""
        self.log.info('receiver2_3_1 releases')
        self.receiver2_3_1.DealRelease(deal['receiver2_3_1'], self.receiver2_3_1.pd)

        """Give reports a chance to go to Completed before proceeding"""
        self.log.info('Give reports a chance to go to Completed before proceeding')
        notifCrit = {'dealId':   deal['dealId'],
                     'majorVer': 1}
        self.reportingFns.waitForReportInfoNotification(self.receiver1_3_1, notifCrit, venue=ESMA,
                                                        reportType='STATE:PTC')
        self.reportingFns.waitForReportInfoNotification(self.receiver1_3_1, notifCrit, venue=ESMA,
                                                        reportType='STATE:PTC')
        self.reportingFns.waitForReportInfoNotification(self.receiver1_3_1, notifCrit, venue=ESMA,
                                                        reportType='STATE:CONF')
        self.reportingFns.waitForReportInfoNotification(self.receiver1_3_1, notifCrit, venue=ESMA,
                                                        reportType='STATE:CONF')
        self.reportingFns.waitForReportInfoNotification(self.receiver2_3_1, notifCrit, venue=ESMA,
                                                        reportType='STATE:CONF')
        self.reportingFns.waitForReportInfoNotification(self.receiver2_3_1, notifCrit, venue=ESMA,
                                                        reportType='STATE:CONF')

        """mso xml baseline comparison"""
        self.log.info('Comparing MSOXML baselines for EMIR STATE:PTC')
        basePath = os.path.join('PyAPI', 'test_ESMA_BrokerRejectResubmit_PtyBPullsReAffirms')
        for expected, reportType, onBehalfOf in [('New_PTC.xml',       'STATE:PTC',  ''),
                                                 ('New_CONF_ptyA.xml', 'STATE:CONF', 'partyA'),
                                                 ('New_CONF_ptyB.xml', 'STATE:CONF', 'partyB')]:
            expected = os.path.join(basePath, expected)
            actual = expected + '.Actual.xml'
            self.msoFns.compareMSOXML(deal['dealId'], expected, actual, regime='EMIR', reportType=reportType,
                                      onBehalfOf=onBehalfOf)

        """baseline comparisons"""
        self.log.info('Comparing report baselines')
        for name, who in [('ReceiverA1', self.receiver1_3_1),
                          ('ReceiverB1', self.receiver2_3_1)]:
            baseline = os.path.join('RATES', 'pyapi', 'test_ESMA_BrokerRejectResubmit_PtyBPullsReAffirms',
                                    '{0}_Reports.csv'.format(name))
            self.reportingFns.compareReportingDetails(who, deal['dealId'], venue=ESMA, baseline=baseline)

        self.processFns.CloseProgram('broker_3_1')
        self.processFns.CloseProgram('receiver1_3_1')
        self.processFns.CloseProgram('receiver2_3_1')


if __name__ == "__main__":
    runAutoTest()
