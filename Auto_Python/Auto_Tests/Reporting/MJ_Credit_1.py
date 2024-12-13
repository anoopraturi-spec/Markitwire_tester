__author__ = 'stephen.swannell'

from auto_testbase import AutoTestCase, runAutoTest, ESMA, DF
from auto_tradedata import TradeFiles
from pyapi.mwxml.mwPrivateData import PrivateData
from pyapi.deal import CompleteDirectDeal
from test_common import gen_curried_tests
import os


class MJ_Credit_1(AutoTestCase):
    auto_community_id = 'MJ2'
    communityFile = os.path.join(os.environ['AUTOPYTHON_TEST_BASEPATH'], 'TestUserMappings', 'ExternalCommunity',
                                 'Reporting', 'MJ', 'MJ_Credit_1_Community_MJ2.xls')
    userMap = {'sender_1_1':          'p1da1_1',
               'senderLE_1_1':        'p1le1_1',
               'receiver_1_1':        'p2da1_1',
               'receiverLE_1_1':      'p2le1_1'}

    @gen_curried_tests(trade=getattr(TradeFiles, 'cix_swdml'))
    def test_ESMA_AutoMatch_MJ_ESMA_CFTC(self, trade):
        """
        TSF-6279: ESMA: Create Matching test - Create Credit CDS Index matching trade Scenario 5
        """
        self.processFns.ExecutePermissionFile([os.path.join('Reporting', 'pyapi', 'MultiJ', 'MJ_Credit_1',
                                                            'test_ESMA_AutoMatch_MJ_ESMA_CFTC.txt')])

        """Setup user le details"""
        self.log.info('setting up LE and PD')
        self.sender_1_1.bic = self.sender_1_1.defaultLE = self.senderLE_1_1.LEBIC
        self.receiver_1_1.bic = self.receiver_1_1.defaultLE = self.receiverLE_1_1.LEBIC
        self.sender_1_1.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiver_1_1.pd = PrivateData(swTradingBookId='Book1').toxml()

        self.processFns.Login('sender_1_1')
        self.processFns.Login('receiver_1_1')

        """New deal to released"""
        self.log.info('Submitting new match deal')
        notional = self.matchingFns._generateNotional()
        deal_a = CompleteDirectDeal(self.sender_1_1, self.receiver_1_1, trade,
                                    override=lambda swdml: self.matchingFns._updateNotional(swdml, notional))
        self.log.info('Submitted deal details: {0}'.format(deal_a))

        """check report triggers"""
        self.log.info('Testing ESMA STATE:PTC report triggers')
        self.reportingFns.waitForReportInfoNotification(self.sender_1_1, {'dealId': deal_a['dealId']}, venue=ESMA,
                                                        reportType='STATE:PTC', reportStatus='Requested')
        self.reportingFns.assertReports(self.sender_1_1, deal_a['dealId'], ['NTR'], reportType='STATE:PTC',
                                        venue=ESMA, reportStatus='Requested')
        self.log.info('Testing DF RT report triggers')
        self.reportingFns.waitForReportInfoNotification(self.sender_1_1, {'dealId': deal_a['dealId']}, venue=DF,
                                                        reportType='RT', reportStatus='Requested')
        self.reportingFns.assertReports(self.sender_1_1, deal_a['dealId'], ['NTR'], reportType='RT', venue=DF,
                                        reportStatus='Requested')
        #Wait for senderMatcher's STATE:PTC New:Trade to go to Completed
        self.log.info('Wait for ESMA STATE:PTC and DF RT reports to go to Completed')
        self.reportingFns.waitForReportInfoNotification(self.sender_1_1, {'dealId': deal_a['dealId']}, venue=ESMA,
                                                        reportType='STATE:PTC')
        self.reportingFns.waitForReportInfoNotification(self.sender_1_1, {'dealId': deal_a['dealId']}, venue=DF,
                                                        reportType='RT')

        """Submit second deal to match"""
        self.log.info('Submitting new match deal')
        deal_b = CompleteDirectDeal(self.receiver_1_1, self.sender_1_1, trade,
                                    override=lambda swdml: self.matchingFns._updateNotionalAndSwitchDir(swdml,
                                                                                                        notional))
        self.log.info('Submitted deal details: {0}'.format(deal_b))

        """check report triggers"""
        self.log.info('Testing ESMA STATE:PTC report triggers')
        self.reportingFns.waitForReportInfoNotification(self.receiver_1_1, {'dealId': deal_b['dealId']}, venue=ESMA,
                                                        reportType='STATE:PTC', reportStatus='Requested')
        self.reportingFns.assertReports(self.receiver_1_1, deal_b['dealId'], ['NTR'], reportType='STATE:PTC',
                                        venue=ESMA, reportStatus='Requested')
        self.reportingFns.assertReports(self.receiver_1_1, deal_b['dealId'], [], reportType='RT', venue=DF,
                                        reportStatus='Requested')

        """get surviving/withdrawn deals and check xml"""
        deal = {}
        withdrawn = {}
        deal['dealId'], withdrawn['dealId'] = self.matchingFns.getMatchResult((self.sender_1_1, 'sender', deal_a),
                                                                              (self.receiver_1_1, 'receiver', deal_b)
        )
        self.matchingFns.checkMatch((self.sender_1_1,), deal, withdrawn)

        """check report triggers"""
        self.log.info('Testing ESMA STATE:PTC report triggers')
        self.reportingFns.waitForReportInfoNotification(self.sender_1_1, {'dealId': deal['dealId']}, venue=ESMA,
                                                        reportType='STATE:PTC', reportStatus='Requested')
        self.reportingFns.assertReports(self.sender_1_1, deal['dealId'], ['NTR', 'NTR'], reportType='STATE:PTC',
                                        venue=ESMA, reportStatus='Requested')
        self.reportingFns.assertReports(self.receiver_1_1, deal['dealId'], ['NTR'], reportType='STATE:PTC',
                                        venue=ESMA, reportStatus='Requested')
        #Wait for senderMatcher's second STATE:PTC New:Trade to go to Completed
        self.log.info('Wait for ESMA STATE:PTC reports to go to Completed')
        self.reportingFns.waitForReportInfoNotification(self.sender_1_1, {'dealId': deal['dealId']}, venue=ESMA,
                                                        reportType='STATE:PTC')

        self.log.info('Testing DF RT report triggers')
        self.reportingFns.waitForReportInfoNotification(self.sender_1_1, {'dealId': deal['dealId']}, venue=DF,
                                                        reportType='RT', reportStatus='Requested')
        self.reportingFns.assertReports(self.sender_1_1, deal['dealId'], ['NTR', 'NTR'], reportType='RT', venue=DF,
                                        reportStatus='Requested')
        self.reportingFns.assertReports(self.receiver_1_1, deal['dealId'], [], reportType='RT', venue=ESMA,
                                        reportStatus='Requested')
        #Wait for senderMatcher's second RT New:Trade to go to Completed
        self.log.info('Wait for DF RT reports to go to Completed')
        self.reportingFns.waitForReportInfoNotification(self.sender_1_1, {'dealId': deal['dealId']}, venue=DF,
                                                        reportType='RT')

        self.log.info('Testing DF PET report triggers')
        self.reportingFns.waitForReportInfoNotification(self.sender_1_1, {'dealId': deal['dealId']}, venue=DF,
                                                        reportType='PET', reportStatus='Requested')
        self.reportingFns.assertReports(self.sender_1_1, deal['dealId'], ['NTR'], reportType='PET', venue=DF,
                                        reportStatus='Requested')
        self.reportingFns.assertReports(self.receiver_1_1, deal['dealId'], [], reportType='PET', venue=DF,
                                        reportStatus='Requested')
        #Wait for senderMatcher's second RT New:Trade to go to Completed
        self.log.info('Wait for DF PET reports to go to Completed')
        self.reportingFns.waitForReportInfoNotification(self.sender_1_1, {'dealId': deal['dealId']}, venue=DF,
                                                        reportType='PET')

        self.log.info('Testing ESMA STATE:PTC report triggers')
        self.reportingFns.waitForReportInfoNotification(self.receiver_1_1, {'dealId': withdrawn['dealId']},
                                                        venue=ESMA, reportType='STATE:PTC', reportStatus='Requested')
        self.reportingFns.assertReports(self.receiver_1_1, withdrawn['dealId'], ['NTR', 'NEX'],
                                        reportType='STATE:PTC', venue=ESMA, reportStatus='Requested')
        self.reportingFns.assertReports(self.sender_1_1, withdrawn['dealId'], [], reportType='STATE:PTC', venue=ESMA,
                                        reportStatus='Requested')
        #Wait for receiverMatcher's STATE:PTC for New:Trade to go to Completed
        self.log.info('Wait for ESMA STATE:PTC reports to go to Completed')
        self.reportingFns.waitForReportInfoNotification(self.receiver_1_1, {'dealId': withdrawn['dealId']},
                                                        venue=ESMA, reportType='STATE:PTC', assetClass='Credit',
                                                        transType='Trade', transMode='New')
        self.reportingFns.waitForReportInfoNotification(self.receiver_1_1, {'dealId': withdrawn['dealId']},
                                                        venue=ESMA, reportType='STATE:PTC', assetClass='Credit',
                                                        transType='Exit', transMode='New')

        """baseline comparisons"""
        self.log.info('Baseline comparisons')
        basePath = os.path.join('CREDIT', 'pyapi', 'test_ESMA_AutoMatch_MJ_ESMA_CFTC')
        for name, who in [('SenderMatcher', self.sender_1_1),
                          ('ReceiverMatcher', self.receiver_1_1)]:
            baseline = os.path.join(basePath, '{0}_AutoMatch.csv'.format(name))
            self.reportingFns.compareReportingDetails(who, deal['dealId'], venue=[ESMA, DF], baseline=baseline)
            baseline = os.path.join(basePath, '{0}_AutoMatch_Withdrawn.csv'.format(name))
            self.reportingFns.compareReportingDetails(who, withdrawn['dealId'], venue=[ESMA, DF], baseline=baseline)

        self.processFns.CloseProgram('sender_1_1')
        self.processFns.CloseProgram('receiver_1_1')

if __name__ == "__main__":
    runAutoTest()
