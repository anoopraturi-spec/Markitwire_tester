__author__ = 'stephen.swannell'
# CN4

from auto_testbase import AutoTestCase, runAutoTest, CAN
from auto_tradedata import TradeFiles
from pyapi.util import *
from pyapi.deal import CompleteBrokeredDeal
from pyapi.mwxml.mwPrivateData import PrivateData
from test_common import gen_curried_tests


class CAN_Broker_Rates_1(AutoTestCase):
    doExecuteThisBit = False
    checkMSOErrors = True

    auto_community_id = 'CN4'
    communityFile = os.path.join(os.environ['AUTOPYTHON_TEST_BASEPATH'], 'TestUserMappings', 'ExternalCommunity',
                                 'Reporting', 'CAN', 'CAN_Rates_2_Community.xls')
    userMap = {'receiverA1_1':   'p1da1_1',
               'receiverA1LE1':  'p1le1_1',
               'receiverA1_2':   'p1da1_2',
               'receiverA1LE2':  'p1le1_2',
               'receiverA1_3':   'p1da1_3',
               'receiverA1LE3':  'p1le1_3',
               'receiverB1_1':   'p2da1_1',
               'receiverB1LE1':  'p2le1_1',
               'receiverB1_2':   'p2da1_2',
               'receiverB1LE2':  'p2le1_2',
               'receiverB1_3':   'p2da1_3',
               'receiverB1LE3':  'p2le1_3',
               'brokerA1_1':     'b1u1_1',
               'brokerA1LE1':    'b1le1_1',
               'brokerA1_2':     'b1u1_2',
               'brokerA1_3':     'b1u1_3'}

    @gen_curried_tests(trade=getattr(TradeFiles, 'irs_swbml_42'))
    def test_CAN_BrokerAccept_Affirm(self, trade):
        """
        Test broker new deal workflow accept affirm
        """
        # Setup Static for Test
        self.processFns.ExecutePermissionFile([os.path.join('Reporting', 'pyapi', 'CAN', 'CAN_Rates_2',
                                                            'test_CAN_BrokerAccept_Affirm.txt')])

        # Setup user le details
        self.log.info('setting up LE and PD')
        self.receiverA1_1.bic = self.receiverA1_1.defaultLE = self.receiverA1LE1.LEBIC
        self.receiverB1_1.bic = self.receiverB1_1.defaultLE = self.receiverB1LE1.LEBIC
        self.receiverA1_1.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiverB1_1.pd = PrivateData(swTradingBookId='Book1').toxml()

        self.processFns.Login('brokerA1_1')
        self.processFns.Login('receiverA1_1')
        self.processFns.Login('receiverB1_1')

        """Broker submits new deal"""
        self.log.info('Submitting new brokered deal')
        deal = CompleteBrokeredDeal(self.brokerA1_1, self.receiverA1_1, self.receiverB1_1, trade, submitOnly=True)
        self.log.info('Trade Details: {0}'.format(deal))

        """ReceiverA1 picks up broker deal and accepts trade"""
        self.log.info('receiverA1_1 picks up broker deal and accepts trade')
        deal['receiverA1_1'] = self.receiverA1_1.DealPickup(deal['receiverA'], self.receiverA1_1.pd)
        deal['receiverA1_1'] = self.receiverA1_1.waitFor({'dealId': deal['dealId'], 'newStateStr': 'PickedUp'})['dvh']
        deal['receiverA1_1'] = self.receiverA1_1.DealAccept(deal['receiverA1_1'], self.receiverA1_1.pd)

        """ReceiverB1 picks up broker deal and accepts trade"""
        self.log.info('receiverB1_1 picks up broker deal and accepts trade')
        deal['receiverB1_1'] = self.receiverB1_1.DealPickup(deal['receiverB'], self.receiverB1_1.pd)
        deal['receiverB1_1'] = self.receiverB1_1.waitFor({'dealId': deal['dealId'], 'newStateStr': 'PickedUp'})['dvh']
        deal['receiverB1_1'] = self.receiverB1_1.DealAccept(deal['receiverB1_1'], self.receiverB1_1.pd)
        self.receiverB1_1.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Accepted'})
        deal['receiverB1_1'] = self.receiverB1_1.waitFor({'dealId': deal['dealId'], 'contractState': 'New',
                                                          'newStateStr': 'AcceptedWithThirdParty'})['dvh']

        """ReceiverA1 affirms"""
        self.log.info('receiverA1_1 affirms')
        self.receiverA1_1.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Accepted'})
        deal['receiverA1_1'] = self.receiverA1_1.waitFor({'dealId': deal['dealId'], 'contractState': 'New',
                                                          'newStateStr': 'AcceptedWithThirdParty'})['dvh']
        deal['receiverA1_1'] = self.receiverA1_1.DealAffirm(deal['receiverA1_1'], '', self.receiverA1_1.pd, '')
        deal['receiverA1_1'] = self.receiverA1_1.waitFor({'dealId': deal['dealId'], 'contractState': 'New',
                                                          'newStateStr': 'Affirm'})['dvh']

        """check reports PTC generated at first affirm"""
        if self.doExecuteThisBit:
            self.log.info('Check CAN STATE:PTC report triggered at first affirm')
            notifCrit = {'dealId': deal['dealId'], 'majorVer': 1}
            self.reportingFns.waitForReportInfoNotification(self.receiverA1_1, notifCrit, venue=CAN,
                                                            reportType='STATE:PTC', reportStatus='Requested')
            self.reportingFns.assertReports(self.receiverA1_1, deal['dealId'], ['NTR'], reportType='STATE:PTC',
                                            venue=CAN, reportChecks={'MajorVersion': ['1']}, reportStatus='Requested')

        """ ReceiverB1 affirms"""
        self.log.info('receiverB1_1 affirms')
        deal['receiverB1_1'] = self.receiverB1_1.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION,
                                                                      swig_pyapi.SWS_LATESTVERSION,
                                                                      swig_pyapi.SWS_MYSIDE)
        deal['receiverB1_1'] = self.receiverB1_1.DealAffirm(deal['receiverB1_1'], '', self.receiverB1_1.pd, '')
        self.receiverB1_1.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'CptyAffirm'})
        self.receiverB1_1.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})
        deal['receiverA1_1'] = self.receiverA1_1.waitFor({'dealId': deal['dealId'], 'contractState': 'New',
                                                          'newStateStr': 'Done'})['dvh']

        """Check CAN STATE:CONF report triggered at second affirm"""
        self.log.info('Check CAN STATE:CONF report triggered at second affirm')
        for who in [self.receiverA1_1, self.receiverB1_1]:
            notifCrit = {'dealId': deal['dealId'], 'majorVer': 1}
            self.reportingFns.waitForReportInfoNotification(who, notifCrit, venue=CAN, reportType='STATE:CONF',
                                                            reportStatus='Requested')
            self.reportingFns.assertReports(who, deal['dealId'], ['NTR'], reportType='STATE:CONF', venue=CAN,
                                            reportChecks={'MajorVersion': ['1']}, reportStatus='Requested',
                                            checkMSOForErrors=self.checkMSOErrors)
            self.reportingFns.waitForReportInfoNotification(who, notifCrit, venue=CAN, reportType='STATE:CONF',
                                                            reportStatus='Generated')

        """ReceiverA1 releases"""
        self.log.info('receiverA1_1 releases')
        deal['receiverA1_1'] = self.receiverA1_1.DealRelease(deal['receiverA1_1'], self.receiverA1_1.pd)
        self.receiverA1_1.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})

        """ReceiverB1 releases"""
        self.log.info('receiverB1_1 releases')
        deal['receiverB1_1'] = self.receiverB1_1.DealRelease(deal['receiverB1_1'], self.receiverB1_1.pd)
        self.receiverB1_1.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})

        """Give reports a chance to go to Completed before proceeding"""
        if self.doExecuteThisBit:
            self.log.info('Give reports a chance to go to Completed before proceeding')
            notifCrit = {'dealId':   deal['dealId'],
                         'majorVer': 1}
            self.reportingFns.waitForReportInfoNotification(self.receiverA1_1, notifCrit, venue=CAN,
                                                            reportType='STATE:PTC')
            self.reportingFns.waitForReportInfoNotification(self.receiverA1_1, notifCrit, venue=CAN,
                                                            reportType='STATE:CONF')
            self.reportingFns.waitForReportInfoNotification(self.receiverA1_1, notifCrit, venue=CAN,
                                                            reportType='STATE:CONF')
            self.reportingFns.waitForReportInfoNotification(self.receiverA1_1, notifCrit, venue=CAN,
                                                            reportType='STATE:CONF')
            self.reportingFns.waitForReportInfoNotification(self.receiverA1_1, notifCrit, venue=CAN,
                                                            reportType='STATE:CONF')

            """MSO XML baseline comparison"""
            self.log.info('Check MSO XML Baselines for CAN Reports')
            basePath = os.path.join('PyAPI', 'test_CAN_Broker_Accept_Affirm')
            for expected, reportType, onBehalfOf in [('New_PTC.xml',       'STATE:PTC',  ''),
                                                     ('New_CONF_ptyA.xml', 'STATE:CONF', 'partyA'),
                                                     ('New_CONF_ptyB.xml', 'STATE:CONF', 'partyB')]:
                expected = os.path.join(basePath, expected)
                actual = expected + '.Actual.xml'
                self.msoFns.compareMSOXML(deal['dealId'], expected, actual, regime='CAN', reportType=reportType,
                                          onBehalfOf=onBehalfOf)

            """baseline comparisons"""
            self.log.info('Comparing report baselines')
            for name, who in [('ReceiverA', self.receiverA1_1),
                              ('ReceiverB', self.receiverB1_1)]:
                baseline = os.path.join('RATES', 'pyapi', 'test_CAN_Broker_Accept_Affirm', 'CAN_{0}.csv'.format(name))
                self.reportingFns.compareReportingDetails(who, deal['dealId'], venue=CAN, baseline=baseline)

        self.processFns.CloseProgram('brokerA1_1')
        self.processFns.CloseProgram('receiverA1_1')
        self.processFns.CloseProgram('receiverB1_1')

    @gen_curried_tests(trade=getattr(TradeFiles, 'irs_swbml_42'))
    def test_CAN_BrokerAcceptAffirm(self, trade):
        """
        Test broker new deal workflow acceptaffirm
        Known Issues:
        MWDEV-40433
        MWDEV-40185
        """
        # Setup Static for Test
        self.processFns.ExecutePermissionFile([os.path.join('Reporting', 'pyapi', 'CAN', 'CAN_Rates_2',
                                                            'test_CAN_BrokerAcceptAffirm.txt')])

        """Setup user le details"""
        self.log.info('setting up LE and PD')
        self.receiverA1_2.bic = self.receiverA1_2.defaultLE = self.receiverA1LE2.LEBIC
        self.receiverB1_2.bic = self.receiverB1_2.defaultLE = self.receiverB1LE2.LEBIC
        self.receiverA1_2.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiverB1_2.pd = PrivateData(swTradingBookId='Book1').toxml()

        self.processFns.Login('brokerA1_2')
        self.processFns.Login('receiverA1_2')
        self.processFns.Login('receiverB1_2')

        """Broker submits new deal"""
        self.log.info('Submitting new brokered deal')
        deal = CompleteBrokeredDeal(self.brokerA1_2, self.receiverA1_2, self.receiverB1_2, trade, submitOnly=True)
        self.log.info('Trade Details: {}'.format(deal))

        """ReceiverA1 picks up brokered deal"""
        self.log.info('receiverA1_2 picks up brokered deal')
        self.receiverA1_2.DealPickup(deal['receiverA'], self.receiverA1_2.pd)
        deal['receiverA1_2'] = self.receiverA1_2.waitFor({'dealId': deal['dealId'], 'newStateStr': 'PickedUp'})['dvh']

        """check reports - no PTC exists"""
        """https://msjira.markitserv.com/browse/MWDEV-40185"""
        #FIXME: Actually check no PTC reports
        self.log.info('Check no CAN STATE:PTC report exists. MWDEV-40185')

        """ReceiverA1 AcceptAffirms"""
        self.log.info('receiverA1_2 AcceptAffirms')
        self.receiverA1_2.DealAcceptAffirm(deal['receiverA1_2'], self.receiverA1_2.pd)

        """ReceiverB1 picks up brokered deal"""
        self.log.info('receiverB1_2 picks up brokered deal')
        self.receiverB1_2.DealPickup(deal['receiverB'], self.receiverB1_2.pd)
        deal['receiverB1_2'] = self.receiverB1_2.waitFor({'dealId': deal['dealId'], 'newStateStr': 'PickedUp'})['dvh']

        """ReceiverB1 AcceptAffirms"""
        self.log.info('receiverB1_2 AcceptAffirms')
        self.receiverB1_2.DealAcceptAffirm(deal['receiverB1_2'], self.receiverB1_2.pd)
        self.receiverB1_2.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Accepted'})
        self.receiverB1_2.waitFor({'dealId': deal['dealId'], 'contractState': 'New',
                                 'newStateStr': 'AcceptedWithThirdParty'})
        self.receiverA1_2.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Accepted'})
        self.receiverA1_2.waitFor({'dealId': deal['dealId'], 'contractState': 'New',
                                   'newStateStr': 'AcceptedWithThirdParty'})
        deal['receiverB1_2'] = self.receiverB1_2.waitFor({'dealId': deal['dealId'], 'contractState': 'New',
                                                          'newStateStr': 'Done'})['dvh']
        deal['receiverA1_2'] = self.receiverA1_2.waitFor({'dealId': deal['dealId'], 'contractState': 'New',
                                                          'newStateStr': 'Done'})['dvh']

        """check reports"""
        self.log.info('Checking for CAN STATE:CONF Requested ReportInfo notifications')
        notifCrit = {'dealId': deal['dealId'], 'majorVer': 1}
        self.reportingFns.waitForReportInfoNotification(self.receiverA1_2, notifCrit, venue=CAN,
                                                        reportType='STATE:CONF', reportStatus='Requested')
        self.reportingFns.waitForReportInfoNotification(self.receiverB1_2, notifCrit, venue=CAN, reportType='STATE:CONF',
                                                        reportStatus='Requested')

        self.reportingFns.assertReports(self.receiverA1_2, deal['dealId'], ['NTR'], reportType='STATE:CONF', venue=CAN,
                                        reportChecks={'MajorVersion': ['1']}, reportStatus='Requested',
                                        checkMSOForErrors=self.checkMSOErrors)
        self.reportingFns.assertReports(self.receiverB1_2, deal['dealId'], ['NTR'], reportType='STATE:CONF', venue=CAN,
                                        reportChecks={'MajorVersion': ['1']}, reportStatus='Requested',
                                        checkMSOForErrors=self.checkMSOErrors)

        """ReceiverA1 releases"""
        self.log.info('receiverA1_2 releases')
        self.receiverA1_2.DealRelease(deal['receiverA1_2'], self.receiverA1_2.pd)

        """ReceiverB1 releases"""
        self.log.info('receiverB1_2 releases')
        self.receiverB1_2.DealRelease(deal['receiverB1_2'], self.receiverB1_2.pd)

        """Checkig Requested Reports"""
        self.log.info('Checking CAN STATE:CONF Requested reports')
        self.reportingFns.waitForReportInfoNotification(self.receiverA1_2, notifCrit, venue=CAN,
                                                        reportType='STATE:CONF', reportStatus='Requested')
        self.reportingFns.assertReports(self.receiverA1_2, deal['dealId'], ['NTR'], reportType='STATE:CONF', venue=CAN,
                                        reportChecks={'MajorVersion': ['1']}, reportStatus='Requested',
                                        checkMSOForErrors=self.checkMSOErrors)

        """Give reports a chance to go to Completed before proceeding"""
        if self.doExecuteThisBit:
            self.log.info('Waiting for reports to go to Completed')
            notifCrit = {'dealId':   deal['dealId'],
                         'majorVer': 1}
            self.reportingFns.waitForReportInfoNotification(self.receiverA1_2, notifCrit, venue=CAN,
                                                            reportType='STATE:CONF')
            self.reportingFns.waitForReportInfoNotification(self.receiverB1_2, notifCrit, venue=CAN, reportType='STATE:CONF')

            """MSO XML baseline comparison"""
            self.log.info('Check MSO XML Baselines for CAN STATE:CONF for Parties')
            basePath = os.path.join('PyAPI', 'test_CAN_Broker_AcceptAffirm')
            for expected, reportType, onBehalfOf in [('New_CONF_ptyA.xml', 'STATE:CONF', 'partyA'),
                                                     ('New_CONF_ptyB.xml', 'STATE:CONF', 'partyB')]:
                expected = os.path.join(basePath, expected)
                actual = expected + '.Actual.xml'
                self.msoFns.compareMSOXML(deal['dealId'], expected, actual, regime='CAN', reportType=reportType,
                                      onBehalfOf=onBehalfOf)

            """baseline comparisons"""
            self.log.info('Comparing report baselines')
            for name, who in [('ReceiverA', self.receiverA1_2),
                              ('ReceiverB', self.receiverB1_2)]:
                baseline = os.path.join('RATES', 'pyapi', 'test_CAN_Broker_AcceptAffirm', 'CAN_{0}.csv'.format(name))
                self.reportingFns.compareReportingDetails(who, deal['dealId'], venue=CAN, baseline=baseline)

        self.processFns.CloseProgram('brokerA1_2')
        self.processFns.CloseProgram('receiverA1_2')
        self.processFns.CloseProgram('receiverB1_2')

    @gen_curried_tests(trade=getattr(TradeFiles, 'irs_swbml_42'))
    def test_CAN_BrokerRejectResubmit_PtyBPullsReAffirms(self, trade):
        """
        Test broker new deal workflow reject resubmit
        """
        # Setup Static for Test
        self.processFns.ExecutePermissionFile([os.path.join('Reporting', 'pyapi', 'CAN', 'CAN_Rates_2',
                                                            'test_CAN_BrokerRejectResubmit_PtyBPullsReAffirms.txt')])

        """Setup user le details"""
        self.log.info('setting up LE and PD')
        self.receiverA1_3.bic = self.receiverA1_3.defaultLE = self.receiverA1LE3.LEBIC
        self.receiverB1_3.bic = self.receiverB1_3.defaultLE = self.receiverB1LE3.LEBIC
        self.receiverA1_3.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiverB1_3.pd = PrivateData(swTradingBookId='Book1').toxml()

        self.processFns.Login('brokerA1_3')
        self.processFns.Login('receiverA1_3')
        self.processFns.Login('receiverB1_3')

        """Broker submits new deal"""
        self.log.info('Submitting new brokered deal')
        deal = CompleteBrokeredDeal(self.brokerA1_3, self.receiverA1_3, self.receiverB1_3, trade, submitOnly=True)
        self.log.info('Trade Details: {}'.format(deal))

        """ReceiverB1 picks up broker deal and acceptaffirms trade"""
        self.log.info('receiverB1_3 picks up broker deal and acceptaffirms trade')
        self.receiverB1_3.DealPickup(deal['receiverB'], self.receiverB1_3.pd)
        deal['receiverB1_3'] = self.receiverB1_3.waitFor({'dealId': deal['dealId'], 'newStateStr': 'PickedUp'})['dvh']
        self.receiverB1_3.DealAcceptAffirm(deal['receiverB1_3'], self.receiverB1_3.pd)

        """ReceiverA1 picks up"""
        self.log.info('receiverA1_3 picks up')
        deal['receiverA1_3'] = self.receiverA1_3.DealPickup(deal['receiverA'], self.receiverA1_3.pd)

        """Broker Withdraws and Resubmits deal"""
        self.log.info('Broker withdraws and resubmits deal')
        deal['brokerA1_3'] = self.brokerA1_3.DealWithdraw(deal['brokerId'])
        deal = CompleteBrokeredDeal(self.brokerA1_3, self.receiverA1_3, self.receiverB1_3, trade,
                                    resubmit=True, brokerId=deal['brokerId'], submitOnly=True)
        self.log.info('Trade Details: {}'.format(deal))

        """ReceiverB1 re-affirms trade"""
        self.log.info('receiverB1_3 re-affirms trade')
        deal['receiverB1_3'] = self.receiverB1_3.waitFor({'dealId': deal['dealId'],
                                                          'newState': swig_pyapi.SWDS_BrokeredPickedUp,
                                                          'newStateStr': 'Pending'})['dvh']
        self.receiverB1_3.DealAcceptAffirm(deal['receiverB1_3'], self.receiverB1_3.pd)
        self.receiverB1_3.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Accepted'})

        """ReceiverA1 accepts"""
        self.log.info('receiverA1_3 accepts')
        deal['receiverA1_3'] = self.receiverA1_3.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION,
                                                                      swig_pyapi.SWS_LATESTVERSION,
                                                                      swig_pyapi.SWS_MYSIDE)
        self.receiverA1_3.DealAccept(deal['receiverA1_3'], self.receiverA1_3.pd)
        self.receiverA1_3.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Accepted'})

        """ReceiverB1 pulls trade and re-affirms"""
        self.log.info('receiverB1_3 pulls trade and re-affirms')
        deal['receiverB1_3'] = self.receiverB1_3.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION,
                                                                      swig_pyapi.SWS_LATESTVERSION,
                                                                      swig_pyapi.SWS_MYSIDE)
        deal['receiverB1_3'] = self.receiverB1_3.DealPull(deal['receiverB1_3'])
        deal['receiverB1_3'] = self.receiverB1_3.DealAffirm(deal['receiverB1_3'], '', self.receiverB1_3.pd, '')

        """check reports"""
        if self.doExecuteThisBit:
            self.log.info('Checking for CAN STATE:PTC Requested ReportInfo notifications')
            notifCrit = {'dealId':   deal['dealId'],
                         'majorVer': 1}
            self.reportingFns.waitForReportInfoNotification(self.receiverB1_3, notifCrit, venue=CAN,
                                                            reportType='STATE:PTC', reportStatus='Requested')
            self.reportingFns.waitForReportInfoNotification(self.receiverB1_3, notifCrit, venue=CAN,
                                                            reportType='STATE:PTC', reportStatus='Requested')
            self.reportingFns.assertReports(self.receiverA1_3, deal['dealId'], [], reportType='STATE:PTC', venue=CAN,
                                            reportStatus='Requested')
            self.reportingFns.assertReports(self.receiverB1_3, deal['dealId'], ['NTR', 'NTR'], reportType='STATE:PTC',
                                            venue=CAN, reportStatus='Requested')

        """ReceiverA1 affirms"""
        self.log.info('receiverA1_3 affirms')
        self.receiverA1_3.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'CptyAffirm'})
        deal['receiverA1_3'] = self.dealFns.GetLatestDVH(self.receiverA1_3, deal['dealId'])
        self.receiverA1_3.DealAffirm(deal['receiverA1_3'], '', self.receiverA1_3.pd, '')
        deal['receiverB1_3'] = self.receiverB1_3.waitFor({'dealId': deal['dealId'], 'contractState': 'New',
                                                          'newStateStr': 'Done'})['dvh']
        deal['receiverA1_3'] = self.receiverA1_3.waitFor({'dealId': deal['dealId'], 'contractState': 'New',
                                                          'newStateStr': 'Done'})['dvh']

        """check CONF generated"""
        self.log.info('Checking for CAN STATE:CONF Requested ReportInfo notifications')
        notifCrit = {'dealId':   deal['dealId'],
                     'majorVer': 1}
        self.reportingFns.waitForReportInfoNotification(self.receiverA1_3, notifCrit, venue=CAN,
                                                        reportType='STATE:CONF', reportStatus='Requested')
        self.reportingFns.waitForReportInfoNotification(self.receiverB1_3, notifCrit, venue=CAN,
                                                        reportType='STATE:CONF', reportStatus='Requested')
        self.reportingFns.assertReports(self.receiverA1_3, deal['dealId'], ['NTR'], reportType='STATE:CONF', venue=CAN,
                                        reportChecks={'MajorVersion': ['1']}, reportStatus='Requested',
                                        checkMSOForErrors=self.checkMSOErrors)
        self.reportingFns.assertReports(self.receiverB1_3, deal['dealId'], ['NTR'], reportType='STATE:CONF', venue=CAN,
                                        reportStatus='Requested', checkMSOForErrors=self.checkMSOErrors)

        """ReceiverA1 releases"""
        self.log.info('receiverA1_3 releases')
        self.receiverA1_3.DealRelease(deal['receiverA1_3'], self.receiverA1_3.pd)

        """ReceiverB1 releases"""
        self.log.info('receiverB1_3 releases')
        self.receiverB1_3.DealRelease(deal['receiverB1_3'], self.receiverB1_3.pd)

        """Give reports a chance to go to Completed before proceeding"""
        if self.doExecuteThisBit:
            self.log.info('Give reports a chance to go to Completed before proceeding')
            notifCrit = {'dealId':   deal['dealId'],
                         'majorVer': 1}
            self.reportingFns.waitForReportInfoNotification(self.receiverA1_3, notifCrit, venue=CAN,
                                                            reportType='STATE:PTC')
            self.reportingFns.waitForReportInfoNotification(self.receiverA1_3, notifCrit, venue=CAN,
                                                            reportType='STATE:PTC')
            self.reportingFns.waitForReportInfoNotification(self.receiverA1_3, notifCrit, venue=CAN,
                                                            reportType='STATE:CONF')
            self.reportingFns.waitForReportInfoNotification(self.receiverA1_3, notifCrit, venue=CAN,
                                                            reportType='STATE:CONF')
            self.reportingFns.waitForReportInfoNotification(self.receiverB1_3, notifCrit, venue=CAN,
                                                            reportType='STATE:CONF')
            self.reportingFns.waitForReportInfoNotification(self.receiverB1_3, notifCrit, venue=CAN,
                                                            reportType='STATE:CONF')

            """mso xml baseline comparison"""
            self.log.info('Comparing MSOXML baselines for CAN STATE:PTC')
            basePath = os.path.join('PyAPI', 'test_CAN_BrokerRejectResubmit_PtyBPullsReAffirms')
            for expected, reportType, onBehalfOf in [('New_PTC.xml',       'STATE:PTC',  ''),
                                                     ('New_CONF_ptyA.xml', 'STATE:CONF', 'partyA'),
                                                     ('New_CONF_ptyB.xml', 'STATE:CONF', 'partyB')]:
                expected = os.path.join(basePath, expected)
                actual = expected + '.Actual.xml'
                self.msoFns.compareMSOXML(deal['dealId'], expected, actual, regime='CAN', reportType=reportType,
                                          onBehalfOf=onBehalfOf)

            """baseline comparisons"""
            self.log.info('Comparing report baselines')
            for name, who in [('ReceiverA1', self.receiverA1_3),
                              ('ReceiverB1', self.receiverB1_3)]:
                baseline = os.path.join('RATES', 'pyapi', 'test_CAN_BrokerRejectResubmit_PtyBPullsReAffirms',
                                        '{0}_Reports.csv'.format(name))
                self.reportingFns.compareReportingDetails(who, deal['dealId'], venue=CAN, baseline=baseline)

        self.processFns.CloseProgram('brokerA1_3')
        self.processFns.CloseProgram('receiverA1_3')
        self.processFns.CloseProgram('receiverB1_3')

if __name__ == "__main__":
    runAutoTest()
