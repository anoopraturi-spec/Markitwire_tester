__author__ = 'Stephen.Swannell'
""" Generic Template workflows """

from auto_testbase import AutoTestCase, runAutoTest, ESMA
from auto_tradedata import TradeFiles
from test_common import gen_curried_tests, make_test_cases
from pyapi.util import *
from pyapi.deal import CompleteDirectDeal
from pyapi.mwxml.mwPrivateData import PrivateData


class ESMA_GenTemp_1(AutoTestCase):
    auto_community_id = 'SRT'
    users = {'sender':   'bankAdapi1_ES6',
             'receiver': 'bankBdapi1_ES6'}
    les = {'senderLE':   'BKLEA_ES6',
           'receiverLE': 'BKLEB_ES6'}

    cases = make_test_cases(
        fields=["trade", "assetClass"],
        cases=[(getattr(TradeFiles, 'gt_rates_swdml'),  'RATES'),
               (getattr(TradeFiles, 'gt_equity_swdml'), 'EQUITY'),
               (getattr(TradeFiles, 'gt_credit_swdml'), 'CREDIT')])

    permissionFiles = [os.path.join('Reporting', 'pyapi', 'ESMA', 'ESMA_GenTemp_1', 'ESMA_PartSetup_GenTemp.txt'),
                       os.path.join('Reporting', 'pyapi', 'ESMA', 'ESMA_GenTemp_1', 'ESMA_RepSetup_GenTemp.txt'), ]
    permissionDelay = 30

    @gen_curried_tests(case=cases)
    def test_ESMA_GenTemp_DirectDeal(self, case):
        """
        TSF-6209: ESMA - New Deal Generic Template - Interest Rate Asset Class
        TSF-5760: ESMA Equities - New Deal Generic Template - Equities Asset Class
        TSF-6210: ESMA - New Deal Generic Template - Credit Asset Class
        """

        ## Setup user le details
        self.log.info('setting up LE and PD')
        self.sender.bic = self.sender.defaultLE = self.les['senderLE']
        self.receiver.bic = self.receiver.defaultLE = self.les['receiverLE']
        self.sender.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiver.pd = PrivateData(swTradingBookId='Book1').toxml()

        # Submit New deal
        self.log.info('Submitting new direct deal')
        trade, assetClass = case
        deal = CompleteDirectDeal(self.sender, self.receiver, trade[0], submitOnly=True)
        self.log.info('Deal Details: {0}'.format(deal))

        """check reports"""
        self.log.info('Checking for ESMA STATE:PTC report triggers')
        self.reportingFns.waitForReportInfoNotification(self.sender, {'dealId': deal['dealId']}, venue=ESMA,
                                                        reportType='STATE:PTC', reportStatus='Requested')
        self.reportingFns.assertReports(self.sender, deal['dealId'], ['NTR'], reportType='STATE:PTC', venue=ESMA,
                                        reportStatus='Requested')
        self.reportingFns.assertReports(self.receiver, deal['dealId'], [], reportType='STATE:PTC', venue=ESMA,
                                        reportStatus='Requested')

        """Receiver Completes workflow"""
        self.log.info('Receiver completes workflow')
        deal['receiver'] = self.receiver.DealPickup(deal['receiver'], self.receiver.pd)
        deal['receiver'] = self.receiver.DealAffirm(deal['receiver'], '', self.receiver.pd, '')
        deal['sender'] = self.sender.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Done', 'contractState': 'New',
                                              'newState': swig_pyapi.SWDS_AffirmedDeal})['dvh']

        #FIXME: Are STATE:CONF reports generated here?

        deal['sender'] = self.sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New',
                                              'newStateStr': 'Done'})['dvh']
        deal['sender'] = self.sender.DealRelease(deal['sender'], self.sender.pd)
        deal['receiver'] = self.receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New',
                                                  'newStateStr': 'Done'})['dvh']
        deal['receiver'] = self.receiver.DealRelease(deal['receiver'], self.receiver.pd)

        """baseline comparisons"""
        self.log.info('Comparing report baselines')
        notifCrit = {'dealId':   deal['dealId'],
                     'majorVer': 1}
        self.reportingFns.waitForReportInfoNotification(self.sender, notifCrit, venue=ESMA, reportType='STATE:PTC')
        self.reportingFns.waitForReportInfoNotification(self.sender, notifCrit, venue=ESMA, reportType='STATE:PTC')
        self.reportingFns.waitForReportInfoNotification(self.receiver, notifCrit, venue=ESMA, reportType='STATE:PTC')
        self.reportingFns.waitForReportInfoNotification(self.receiver, notifCrit, venue=ESMA, reportType='STATE:PTC')

        for name, who in [('Sender', self.sender),
                          ('Receiver', self.receiver)]:
            baseline = os.path.join(assetClass, 'pyapi', 'test_ESMA_GenTemp_DirectDeal',
                                    '{0}_DirectDeal.csv'.format(name))
            self.reportingFns.compareReportingDetails(who, deal['dealId'], venue=ESMA, baseline=baseline)

if __name__ == "__main__":
    runAutoTest()
