__author__ = 'Stephen.Swannell'

from auto_testbase import AutoTestCase, runAutoTest, ESMA
from auto_tradedata import TradeFiles
from pyapi.util import *
from pyapi.deal import CompleteDirectDeal
from pyapi.mwxml.mwPrivateData import PrivateData
from test_common import gen_curried_tests


class ESMA_Credit_1(AutoTestCase):
    auto_community_id = 'ES5'
    communityFile = os.path.join(os.environ['AUTOPYTHON_TEST_BASEPATH'], 'TestUserMappings', 'ExternalCommunity',
                                 'Reporting', 'ESMA', 'ESMA_Credit_1_Community.xls')

    userMap = {'sender_1_1':       'p1da1_1',
               'senderLE_1_1':     'p1le1_1',
               'receiver_1_1':     'p2da1_1',
               'receiverLE_1_1':   'p2le1_1',
               'sender_2_1':       'p1da2_1',
               'senderLE_2_1':     'p1le2_1',
               'senderLE_2_2':     'p1le2_2',
               'receiver_2_1':     'p2da2_1',
               'receiverLE_2_1':   'p2le2_1',
               'receiverLE_2_2':   'p2le2_2'}

    trades = getattr(TradeFiles, 'credit_swdml')

    @gen_curried_tests(trade=trades)
    def test_ESMA_DirectDeal(self, trade):
        """TSF-6391: ESMA: Credit - Simple Generic Non-Matching"""
        self.processFns.ExecutePermissionFile([os.path.join('Reporting', 'pyapi', 'ESMA', 'ESMA_Credit_1',
                                                            'test_ESMA_DirectDeal.txt')])

        # Setup user le details
        self.log.info('setting up LE and PD')
        self.sender_1_1.bic = self.sender_1_1.defaultLE = self.senderLE_1_1.LEBIC
        self.receiver_1_1.bic = self.receiver_1_1.defaultLE = self.receiverLE_1_1.LEBIC
        self.sender_1_1.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiver_1_1.pd = PrivateData(swTradingBookId='Book1').toxml()

        self.processFns.Login('sender_1_1')
        self.processFns.Login('receiver_1_1')

        self.log.info('Submitting new direct deal')
        deal = CompleteDirectDeal(self.sender_1_1, self.receiver_1_1, trade, submitOnly=True)
        self.log.info('Trade Details: {0}'.format(deal))

        """check reports"""
        self.log.info('Testing for ESMA STATE:PTC report triggers')
        self.reportingFns.waitForReportInfoNotification(self.sender_1_1, {'dealId': deal['dealId']}, venue=ESMA,
                                                        reportType='STATE:PTC', reportStatus='Requested')
        self.reportingFns.assertReports(self.sender_1_1, deal['dealId'], ['NTR'], reportType='STATE:PTC', venue=ESMA,
                                        reportStatus='Requested')
        self.reportingFns.assertReports(self.receiver_1_1, deal['dealId'], [], reportType='STATE:PTC', venue=ESMA,
                                        reportStatus='Requested')

        """affirm deal"""
        self.log.info('Affirm new direct deal')
        deal['receiver_1_1'] = self.receiver_1_1.DealPickup(deal['receiver'], self.receiver_1_1.pd)
        deal['receiver_1_1'] = self.receiver_1_1.DealAffirm(deal['receiver_1_1'], '', self.receiver_1_1.pd, '')
        deal['sender_1_1'] = self.sender_1_1.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Done',
                                                      'newState': swig_pyapi.SWDS_AffirmedDeal})['dvh']
        deal['receiver_1_1'] = self.receiver_1_1.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Done'})['dvh']

        """release deal"""
        self.log.info('Release the deal')
        deal['sender_1_1'] = self.sender_1_1.DealRelease(deal['sender_1_1'], self.sender_1_1.pd)
        deal['receiver_1_1'] = self.receiver_1_1.DealRelease(deal['receiver_1_1'], self.receiver_1_1.pd)

        """waitFor completed notifications"""
        self.log.info('Waiting for ESMA STATE:PTC Completed Report Info Notification')
        for who in [self.sender_1_1, self.receiver_1_1]:
            self.reportingFns.waitForReportInfoNotification(who, {'dealId': deal['dealId']}, venue=ESMA,
                                                            reportType='STATE:PTC')
            self.reportingFns.waitForReportInfoNotification(who, {'dealId': deal['dealId']}, venue=ESMA,
                                                            reportType='STATE:PTC')
            self.reportingFns.waitForReportInfoNotification(who, {'dealId': deal['dealId']}, venue=ESMA,
                                                            reportType='STATE:PTC')

        """baseline comparisons"""
        self.log.info('Comparing report baselines')
        for name, who in [('Sender', self.sender_1_1),
                          ('Receiver', self.receiver_1_1)]:
            baseline = os.path.join('CREDIT', 'pyapi', 'test_ESMA_DirectDeal', '{0}_DirectDeal.csv'.format(name))
            self.reportingFns.compareReportingDetails(who, deal['dealId'], venue=ESMA, baseline=baseline)

        self.processFns.CloseProgram('sender_1_1')
        self.processFns.CloseProgram('receiver_1_1')

    @gen_curried_tests(trade=trades)
    def test_ESMA_AutoMatch_ANoRep_BRep(self, trade):
        """Known Issues
        MWDEV-40235: ESMA - "Confirmation Timestamp Code" warning is thrown, only for PTC on submitting the New deal.
        MWDEV-40444: RSCC-139-ESMA: PTC report for CDS Matrix product are moving to error queue with error
        "Code - CD10201 : Location - TCR : Description - Missing Field: UNDERLYING ASSET"
        """
        """Setup"""
        self.processFns.ExecutePermissionFile([os.path.join('Reporting', 'pyapi', 'ESMA', 'ESMA_Credit_1',
                                                            'test_ESMA_AutoMatch.txt')])

        # Setup user le details
        self.log.info('setting up LE and PD')
        self.sender_2_1.bic = self.sender_2_1.defaultLE = self.senderLE_2_2.LEBIC
        self.receiver_2_1.bic = self.receiver_2_1.defaultLE = self.receiverLE_2_1.LEBIC
        self.sender_2_1.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiver_2_1.pd = PrivateData(swTradingBookId='Book1').toxml()

        self.processFns.Login('sender_2_1')
        self.processFns.Login('receiver_2_1')

        """Submit New-Match deal"""
        self.log.info('Submit new-match deal')
        notional = self.matchingFns._generateNotional()
        deal_a = CompleteDirectDeal(self.sender_2_1, self.receiver_2_1, trade,
                                    override=lambda swdml: self.matchingFns._updateNotional(swdml, notional))
        self.log.info('Submitted deal details: {0}'.format(deal_a))

        """check report triggers"""
        self.log.info('Testing ESMA STATE:PTC report triggers')
        self.reportingFns.assertReports(self.sender_2_1, deal_a['dealId'], [], reportType='STATE:PTC',
                                        venue=ESMA, reportStatus='Requested')

        """Submit second deal to match"""
        self.log.info('Submit new-match deal')
        deal_b = CompleteDirectDeal(self.receiver_2_1, self.sender_2_1, trade,
                                    override=lambda swdml: self.matchingFns._updateNotionalAndSwitchDir(swdml,
                                                                                                        notional))
        self.log.info('Submitted deal details: {0}'.format(deal_b))

        """check report triggers"""
        self.log.info('Testing ESMA STATE:PTC report triggers')
        self.reportingFns.waitForReportInfoNotification(self.receiver_2_1, {'dealId': deal_b['dealId']},
                                                        venue=ESMA, reportType='STATE:PTC',
                                                        reportStatus='Requested')
        self.reportingFns.assertReports(self.receiver_2_1, deal_b['dealId'], ['NTR'], reportType='STATE:PTC',
                                        venue=ESMA, reportStatus='Requested')

        """get surviving/withdrawn deals and check xml"""
        self.log.info('Get surviving/withdrawn deal ids and check xml')
        deal = {}
        withdrawn = {}
        deal['dealId'], withdrawn['dealId'] = self.matchingFns.getMatchResult((self.sender_2_1, 'sender', deal_a),
                                                                              (self.receiver_2_1, 'receiver', deal_b))
        self.matchingFns.checkMatch((self.sender_2_1,), deal, withdrawn)

        """check report triggers"""
        self.log.info('Testing ESMA STATE:PTC report triggers for surviving trade')
        self.reportingFns.assertReports(self.sender_2_1, deal['dealId'], [], reportType='STATE:PTC',
                                        venue=ESMA, reportStatus='Requested')
        self.reportingFns.assertReports(self.receiver_2_1, deal['dealId'], ['NTR'], reportType='STATE:PTC',
                                        venue=ESMA, reportStatus='Requested')

        self.log.info('Testing ESMA STATE:PTC report triggers for withdrawn trade')
        self.reportingFns.waitForReportInfoNotification(self.receiver_2_1, {'dealId': withdrawn['dealId']},
                                                        venue=ESMA, reportType='STATE:PTC',
                                                        reportStatus='Requested')
        self.reportingFns.assertReports(self.receiver_2_1, withdrawn['dealId'], ['NTR'], reportType='STATE:PTC',
                                        venue=ESMA, reportStatus='Requested')
        self.reportingFns.assertReports(self.sender_2_1, withdrawn['dealId'], [], reportType='STATE:PTC',
                                        venue=ESMA, reportStatus='Requested')

        #Wait for receiver_2_1's STATE:PTC for New:Trade to go to Completed
        self.reportingFns.waitForReportInfoNotification(self.receiver_2_1, {'dealId': withdrawn['dealId']},
                                                        venue=ESMA, reportType='STATE:PTC', assetClass='Credit',
                                                        transType='Trade', transMode='New')
        #Wait for receiver_2_1's STATE:PTC for New:Exit to go to Completed
        self.reportingFns.waitForReportInfoNotification(self.receiver_2_1, {'dealId': withdrawn['dealId']},
                                                        venue=ESMA, reportType='STATE:PTC', assetClass='Credit',
                                                        transType='Exit', transMode='New')

        """baseline comparisons"""
        self.log.info('Baseline comparisons')
        basePath = os.path.join('CREDIT', 'pyapi', 'test_ESMA_AutoMatch')
        for name, who in [('Sender', self.sender_2_1),
                          ('Receiver', self.receiver_2_1)]:
            baseline = os.path.join(basePath, '{0}Matcher_AutoMatch_False_True.csv'.format(name))
            self.reportingFns.compareReportingDetails(who, deal['dealId'], venue=ESMA, baseline=baseline)
            baseline = os.path.join(basePath, '{0}Matcher_AutoMatch_Withdrawn_False_True.csv'.format(name))
            self.reportingFns.compareReportingDetails(who, withdrawn['dealId'], venue=ESMA, baseline=baseline)

        self.processFns.CloseProgram('sender_2_1')
        self.processFns.CloseProgram('receiver_2_1')

    @gen_curried_tests(trade=trades)
    def test_ESMA_AutoMatch_ARep_BRep(self, trade):
        """Known Issues
        MWDEV-40235: ESMA - "Confirmation Timestamp Code" warning is thrown, only for PTC on submitting the New deal.
        MWDEV-40444: RSCC-139-ESMA: PTC report for CDS Matrix product are moving to error queue with error
        "Code - CD10201 : Location - TCR : Description - Missing Field: UNDERLYING ASSET"
        """
        """Setup"""
        self.processFns.ExecutePermissionFile([os.path.join('Reporting', 'pyapi', 'ESMA', 'ESMA_Credit_1',
                                                            'test_ESMA_AutoMatch.txt')])

        # Setup user le details
        self.log.info('setting up LE and PD')
        self.sender_2_1.bic = self.sender_2_1.defaultLE = self.senderLE_2_1.LEBIC
        self.receiver_2_1.bic = self.receiver_2_1.defaultLE = self.receiverLE_2_1.LEBIC
        self.sender_2_1.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiver_2_1.pd = PrivateData(swTradingBookId='Book1').toxml()

        self.processFns.Login('sender_2_1')
        self.processFns.Login('receiver_2_1')

        """Submit New-Match deal"""
        self.log.info('Submit new-match deal')
        notional = self.matchingFns._generateNotional()
        deal_a = CompleteDirectDeal(self.sender_2_1, self.receiver_2_1, trade,
                                    override=lambda swdml: self.matchingFns._updateNotional(swdml, notional))
        self.log.info('Submitted deal details: {0}'.format(deal_a))

        """check report triggers"""
        self.log.info('Testing ESMA STATE:PTC report triggers')
        self.reportingFns.waitForReportInfoNotification(self.sender_2_1, {'dealId': deal_a['dealId']},
                                                        venue=ESMA, reportType='STATE:PTC',
                                                        reportStatus='Requested')
        self.reportingFns.assertReports(self.sender_2_1, deal_a['dealId'], ['NTR'], reportType='STATE:PTC',
                                        venue=ESMA, reportStatus='Requested')

        #Wait for senderMatcher's STATE:PTC New:Trade to go to Completed
        self.reportingFns.waitForReportInfoNotification(self.sender_2_1, {'dealId': deal_a['dealId']},
                                                        venue=ESMA, reportType='STATE:PTC')

        """Submit second deal to match"""
        self.log.info('Submit new-match deal')
        deal_b = CompleteDirectDeal(self.receiver_2_1, self.sender_2_1, trade,
                                    override=lambda swdml: self.matchingFns._updateNotionalAndSwitchDir(swdml,
                                                                                                        notional))
        self.log.info('Submitted deal details: {0}'.format(deal_b))

        """check report triggers"""
        self.log.info('Testing ESMA STATE:PTC report triggers')
        self.reportingFns.waitForReportInfoNotification(self.receiver_2_1, {'dealId': deal_b['dealId']},
                                                        venue=ESMA, reportType='STATE:PTC',
                                                        reportStatus='Requested')
        self.reportingFns.assertReports(self.receiver_2_1, deal_b['dealId'], ['NTR'], reportType='STATE:PTC',
                                        venue=ESMA, reportStatus='Requested')

        """get surviving/withdrawn deals and check xml"""
        self.log.info('Get surviving/withdrawn deal ids and check xml')
        deal = {}
        withdrawn = {}
        deal['dealId'], withdrawn['dealId'] = self.matchingFns.getMatchResult((self.sender_2_1, 'sender', deal_a),
                                                                              (self.receiver_2_1, 'receiver', deal_b))
        self.matchingFns.checkMatch((self.sender_2_1,), deal, withdrawn)

        """check report triggers"""
        self.log.info('Testing ESMA STATE:PTC report triggers for surviving trade')
        self.reportingFns.waitForReportInfoNotification(self.sender_2_1, {'dealId': deal['dealId']}, venue=ESMA,
                                                        reportType='STATE:PTC', reportStatus='Requested')
        self.reportingFns.assertReports(self.sender_2_1, deal['dealId'], ['NTR', 'NTR'], reportType='STATE:PTC',
                                        venue=ESMA, reportStatus='Requested')
        self.reportingFns.assertReports(self.receiver_2_1, deal['dealId'], ['NTR'], reportType='STATE:PTC',
                                        venue=ESMA, reportStatus='Requested')
        #Wait for sender_2_1's second STATE:PTC New:Trade to go to Completed
        self.reportingFns.waitForReportInfoNotification(self.sender_2_1, {'dealId': deal['dealId']}, venue=ESMA,
                                                        reportType='STATE:PTC', assetClass='Credit',
                                                        transType='Trade', transMode='New')

        self.log.info('Testing ESMA STATE:PTC report triggers for withdrawn trade')
        self.reportingFns.waitForReportInfoNotification(self.receiver_2_1, {'dealId': withdrawn['dealId']},
                                                        venue=ESMA, reportType='STATE:PTC',
                                                        reportStatus='Requested')

        # MWDEV-43141: If Sender is reportable then UTI does not get copied over so cancellation of
        # report generated for Withdrawn trade is necessary
        self.reportingFns.assertReports(self.receiver_2_1, withdrawn['dealId'], ['NTR', 'NEX'], reportType='STATE:PTC',
                                        venue=ESMA, reportStatus='Requested')
        self.reportingFns.assertReports(self.sender_2_1, withdrawn['dealId'], [], reportType='STATE:PTC',
                                        venue=ESMA, reportStatus='Requested')

        #Wait for receiver_2_1's STATE:PTC for New:Trade to go to Completed
        self.reportingFns.waitForReportInfoNotification(self.receiver_2_1, {'dealId': withdrawn['dealId']},
                                                        venue=ESMA, reportType='STATE:PTC', assetClass='Credit',
                                                        transType='Trade', transMode='New')
        #Wait for receiver_2_1's STATE:PTC for New:Exit to go to Completed
        self.reportingFns.waitForReportInfoNotification(self.receiver_2_1, {'dealId': withdrawn['dealId']},
                                                        venue=ESMA, reportType='STATE:PTC', assetClass='Credit',
                                                        transType='Exit', transMode='New')

        """baseline comparisons"""
        self.log.info('Baseline comparisons')
        basePath = os.path.join('CREDIT', 'pyapi', 'test_ESMA_AutoMatch')
        for name, who in [('Sender', self.sender_2_1),
                          ('Receiver', self.receiver_2_1)]:
            baseline = os.path.join(basePath, '{0}Matcher_AutoMatch_True_True.csv'.format(name))
            self.reportingFns.compareReportingDetails(who, deal['dealId'], venue=ESMA, baseline=baseline)
            baseline = os.path.join(basePath, '{0}Matcher_AutoMatch_Withdrawn_True_True.csv'.format(name))
            self.reportingFns.compareReportingDetails(who, withdrawn['dealId'], venue=ESMA, baseline=baseline)

        self.processFns.CloseProgram('sender_2_1')
        self.processFns.CloseProgram('receiver_2_1')

    @gen_curried_tests(trade=trades)
    def test_ESMA_AutoMatch_ANoRep_BNoRep(self, trade):
        """Known Issues
        MWDEV-40235: ESMA - "Confirmation Timestamp Code" warning is thrown, only for PTC on submitting the New deal.
        MWDEV-40444: RSCC-139-ESMA: PTC report for CDS Matrix product are moving to error queue with error
        "Code - CD10201 : Location - TCR : Description - Missing Field: UNDERLYING ASSET"
        """
        """Setup"""
        self.processFns.ExecutePermissionFile([os.path.join('Reporting', 'pyapi', 'ESMA', 'ESMA_Credit_1',
                                                            'test_ESMA_AutoMatch.txt')])

        # Setup user le details
        self.log.info('setting up LE and PD')
        self.sender_2_1.bic = self.sender_2_1.defaultLE = self.senderLE_2_2.LEBIC
        self.receiver_2_1.bic = self.receiver_2_1.defaultLE = self.receiverLE_2_2.LEBIC
        self.sender_2_1.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiver_2_1.pd = PrivateData(swTradingBookId='Book1').toxml()

        self.processFns.Login('sender_2_1')
        self.processFns.Login('receiver_2_1')

        """Submit New-Match deal"""
        self.log.info('Submit new-match deal')
        notional = self.matchingFns._generateNotional()
        deal_a = CompleteDirectDeal(self.sender_2_1, self.receiver_2_1, trade,
                                    override=lambda swdml: self.matchingFns._updateNotional(swdml, notional))
        self.log.info('Submitted deal details: {0}'.format(deal_a))

        """check report triggers"""
        self.log.info('Testing ESMA STATE:PTC report triggers')
        self.reportingFns.assertReports(self.sender_2_1, deal_a['dealId'], [], reportType='STATE:PTC',
                                        venue=ESMA, reportStatus='Requested')

        """Submit second deal to match"""
        self.log.info('Submit new-match deal')
        deal_b = CompleteDirectDeal(self.receiver_2_1, self.sender_2_1, trade,
                                    override=lambda swdml: self.matchingFns._updateNotionalAndSwitchDir(swdml,
                                                                                                        notional))
        self.log.info('Submitted deal details: {0}'.format(deal_b))

        """check report triggers"""
        self.log.info('Testing ESMA STATE:PTC report triggers')
        self.reportingFns.assertReports(self.receiver_2_1, deal_b['dealId'], [], reportType='STATE:PTC',
                                        venue=ESMA, reportStatus='Requested')

        """get surviving/withdrawn deals and check xml"""
        self.log.info('Get surviving/withdrawn deal ids and check xml')
        deal = {}
        withdrawn = {}
        deal['dealId'], withdrawn['dealId'] = self.matchingFns.getMatchResult((self.sender_2_1, 'sender', deal_a),
                                                                              (self.receiver_2_1, 'receiver', deal_b))
        self.matchingFns.checkMatch((self.sender_2_1,), deal, withdrawn)

        """check report triggers"""
        self.log.info('Testing ESMA STATE:PTC report triggers for surviving trade')
        self.reportingFns.assertReports(self.sender_2_1, deal['dealId'], [], reportType='STATE:PTC',
                                        venue=ESMA, reportStatus='Requested')
        self.reportingFns.assertReports(self.receiver_2_1, deal['dealId'], [], reportType='STATE:PTC',
                                        venue=ESMA, reportStatus='Requested')

        self.log.info('Testing ESMA STATE:PTC report triggers for withdrawn trade')
        self.reportingFns.assertReports(self.receiver_2_1, withdrawn['dealId'], [], reportType='STATE:PTC',
                                        venue=ESMA, reportStatus='Requested')
        self.reportingFns.assertReports(self.sender_2_1, withdrawn['dealId'], [], reportType='STATE:PTC',
                                        venue=ESMA, reportStatus='Requested')

        """baseline comparisons"""
        self.log.info('Baseline comparisons')
        basePath = os.path.join('CREDIT', 'pyapi', 'test_ESMA_AutoMatch')
        for name, who in [('Sender', self.sender_2_1),
                          ('Receiver', self.receiver_2_1)]:
            baseline = os.path.join(basePath, '{0}Matcher_AutoMatch_False_False.csv'.format(name))
            self.reportingFns.compareReportingDetails(who, deal['dealId'], venue=ESMA, baseline=baseline)
            baseline = os.path.join(basePath, '{0}Matcher_AutoMatch_Withdrawn_False_False.csv'.format(name))
            self.reportingFns.compareReportingDetails(who, withdrawn['dealId'], venue=ESMA, baseline=baseline)

        self.processFns.CloseProgram('sender_2_1')
        self.processFns.CloseProgram('receiver_2_1')

    @gen_curried_tests(trade=trades)
    def test_ESMA_AutoMatch_ARep_BNoRep(self, trade):
        """Known Issues
        MWDEV-40235: ESMA - "Confirmation Timestamp Code" warning is thrown, only for PTC on submitting the New deal.
        MWDEV-40444: RSCC-139-ESMA: PTC report for CDS Matrix product are moving to error queue with error
        "Code - CD10201 : Location - TCR : Description - Missing Field: UNDERLYING ASSET"
        """
        """Setup"""
        self.processFns.ExecutePermissionFile([os.path.join('Reporting', 'pyapi', 'ESMA', 'ESMA_Credit_1',
                                                            'test_ESMA_AutoMatch.txt')])

        # Setup user le details
        self.log.info('setting up LE and PD')
        self.sender_2_1.bic = self.sender_2_1.defaultLE = self.senderLE_2_1.LEBIC
        self.receiver_2_1.bic = self.receiver_2_1.defaultLE = self.receiverLE_2_2.LEBIC
        self.sender_2_1.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiver_2_1.pd = PrivateData(swTradingBookId='Book1').toxml()

        self.processFns.Login('sender_2_1')
        self.processFns.Login('receiver_2_1')

        """Submit New-Match deal"""
        self.log.info('Submit new-match deal')
        notional = self.matchingFns._generateNotional()
        deal_a = CompleteDirectDeal(self.sender_2_1, self.receiver_2_1, trade,
                                    override=lambda swdml: self.matchingFns._updateNotional(swdml, notional))
        self.log.info('Submitted deal details: {0}'.format(deal_a))

        """check report triggers"""
        self.log.info('Testing ESMA STATE:PTC report triggers')
        self.reportingFns.waitForReportInfoNotification(self.sender_2_1, {'dealId': deal_a['dealId']},
                                                        venue=ESMA, reportType='STATE:PTC',
                                                        reportStatus='Requested')
        self.reportingFns.assertReports(self.sender_2_1, deal_a['dealId'], ['NTR'], reportType='STATE:PTC',
                                        venue=ESMA, reportStatus='Requested')
        #Wait for senderMatcher's STATE:PTC New:Trade to go to Completed
        self.reportingFns.waitForReportInfoNotification(self.sender_2_1, {'dealId': deal_a['dealId']},
                                                        venue=ESMA, reportType='STATE:PTC')

        """Submit second deal to match"""
        self.log.info('Submit new-match deal')
        deal_b = CompleteDirectDeal(self.receiver_2_1, self.sender_2_1, trade,
                                    override=lambda swdml: self.matchingFns._updateNotionalAndSwitchDir(swdml,
                                                                                                        notional))
        self.log.info('Submitted deal details: {0}'.format(deal_b))

        """check report triggers"""
        self.log.info('Testing ESMA STATE:PTC report triggers')
        self.reportingFns.assertReports(self.receiver_2_1, deal_b['dealId'], [], reportType='STATE:PTC',
                                        venue=ESMA, reportStatus='Requested')

        """get surviving/withdrawn deals and check xml"""
        self.log.info('Get surviving/withdrawn deal ids and check xml')
        deal = {}
        withdrawn = {}
        deal['dealId'], withdrawn['dealId'] = self.matchingFns.getMatchResult((self.sender_2_1, 'sender', deal_a),
                                                                              (self.receiver_2_1, 'receiver', deal_b))
        self.matchingFns.checkMatch((self.sender_2_1,), deal, withdrawn)

        """check report triggers"""
        self.log.info('Testing ESMA STATE:PTC report triggers for surviving trade')
        self.reportingFns.waitForReportInfoNotification(self.sender_2_1, {'dealId': deal['dealId']}, venue=ESMA,
                                                        reportType='STATE:PTC', reportStatus='Requested')
        self.reportingFns.assertReports(self.sender_2_1, deal['dealId'], ['NTR', 'NTR'], reportType='STATE:PTC',
                                        venue=ESMA, reportStatus='Requested')
        self.reportingFns.assertReports(self.receiver_2_1, deal['dealId'], [], reportType='STATE:PTC',
                                        venue=ESMA, reportStatus='Requested')
        #Wait for sender_2_1's second STATE:PTC New:Trade to go to Completed
        self.reportingFns.waitForReportInfoNotification(self.sender_2_1, {'dealId': deal['dealId']}, venue=ESMA,
                                                        reportType='STATE:PTC', assetClass='Credit',
                                                        transType='Trade', transMode='New')

        self.log.info('Testing ESMA STATE:PTC report triggers for withdrawn trade')
        # MWDEV-43141: If Sender is reportable then UTI does not get copied over so cancellation of
        # report generated for Withdrawn trade is necessary
        self.reportingFns.assertReports(self.receiver_2_1, withdrawn['dealId'], [], reportType='STATE:PTC',
                                        venue=ESMA, reportStatus='Requested')
        self.reportingFns.assertReports(self.sender_2_1, withdrawn['dealId'], [], reportType='STATE:PTC',
                                        venue=ESMA, reportStatus='Requested')

        """baseline comparisons"""
        self.log.info('Baseline comparisons')
        basePath = os.path.join('CREDIT', 'pyapi', 'test_ESMA_AutoMatch')
        for name, who in [('Sender', self.sender_2_1),
                          ('Receiver', self.receiver_2_1)]:
            baseline = os.path.join(basePath, '{0}Matcher_AutoMatch_True_False.csv'.format(name))
            self.reportingFns.compareReportingDetails(who, deal['dealId'], venue=ESMA, baseline=baseline)
            baseline = os.path.join(basePath, '{0}Matcher_AutoMatch_Withdrawn_True_False.csv'.format(name))
            self.reportingFns.compareReportingDetails(who, withdrawn['dealId'], venue=ESMA, baseline=baseline)

        self.processFns.CloseProgram('sender_2_1')
        self.processFns.CloseProgram('receiver_2_1')

if __name__ == "__main__":
    runAutoTest()
