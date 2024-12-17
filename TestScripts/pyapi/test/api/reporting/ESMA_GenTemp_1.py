__author__ = 'Stephen.Swannell'
""" Generic Template workflows """

from auto_reporting_base import *
from test_common import *
from pyapi.util import *
from pyapi.deal import CompleteDirectDeal
from pyapi.mwxml.mwPrivateData import *
from Trades import *

class ESMA_GenTemp_1(AutoReportingBase):
    users = {'sender':     'SRTbankAdapi1_ES6',
             'receiver':   'SRTbankBdapi1_ES6'}
    les =   {'senderLE':   'SRTBKLEA_ES6',
             'receiverLE': 'SRTBKLEB_ES6'}

    cases = make_test_cases(
        fields = ["trade", "assetClass"],
        cases =  [(getattr(TradeFiles, 'gt_rates_swdml'),  'RATES'),
                  (getattr(TradeFiles, 'gt_equity_swdml'), 'EQUITY'),
                  (getattr(TradeFiles, 'gt_credit_swdml'), 'CREDIT')])

    permissionFiles = [os.path.join(MARKITWIRE_QTP_PATH, r'TestPermissions\Reporting\pyapi\ESMA\ESMA_PartSetup_GenTemp.txt'),
                       os.path.join(MARKITWIRE_QTP_PATH, r'TestPermissions\Reporting\pyapi\ESMA\ESMA_RepSetup_GenTemp.txt'),]
    permissionDelay = 30

    @gen_curried_tests(case=cases)
    def test_ESMA_GenTemp_DirectDeal(self, case):
        """
        TSF-6209: ESMA - New Deal Generic Template - Interest Rate Asset Class
        TSF-5760: ESMA Equities - New Deal Generic Template - Equities Asset Class
        TSF-6210: ESMA - New Deal Generic Template - Credit Asset Class
        """
        try:
            trade, assetClass = case
            """Setup reporting"""
            self.sender.defaultLE = self.sender.bic = self.les['senderLE']
            self.receiver.defaultLE = self.receiver.bic = self.les['receiverLE']
            self.sender.pd = PrivateData(swTradingBookId='Book1').toxml()
            self.receiver.pd = PrivateData(swTradingBookId='Book1').toxml()

            """New deal to released"""
            deal = CompleteDirectDeal(self.sender, self.receiver, trade[0], submitOnly=True)

            """check reports"""
            self.waitForReportInfoNotification(self.sender, {'dealId': deal['dealId']}, (ESMA), 'STATE:PTC', reportStatus='Requested')
            self.assertESMAReports(self.sender, deal['dealId'], ['NTR'], 'STATE:PTC', reportStatus='Requested')
            self.assertESMAReports(self.receiver, deal['dealId'], [], 'STATE:PTC', reportStatus='Requested')

            """Receiver Picksup"""
            deal['receiver'] = self.receiver.DealPickup(deal['receiver'], self.receiver.pd)

            """Receiver Affirms"""
            deal['receiver'] = self.receiver.DealAffirm(deal['receiver'], '', self.receiver.pd, '')
            deal['sender'] = self.sender.waitFor({'dealId':deal['dealId'], 'newStateStr':'Done', 'contractState':'New', 'newState':swig_pyapi.SWDS_AffirmedDeal})['dvh']

            """Complete the workflow"""
            deal['sender'] = self.sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})['dvh']
            deal['sender'] = self.sender.DealRelease(deal['sender'], self.sender.pd)
            deal['receiver'] = self.receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})['dvh']
            deal['receiver'] = self.receiver.DealRelease(deal['receiver'], self.receiver.pd)

            """waitFor completed notifications"""
            self.waitForReportInfoNotification(self.sender, {'dealId': deal['dealId']}, (ESMA), 'STATE:PTC')

            """baseline comparisons"""
            kwargs = {'venues': [ESMA]}
            kwargs.update({'baseline': os.path.join(REP_BASELINE_FILES_PATH, assetClass, r'pyapi\test_ESMA_GenTemp_DirectDeal\Sender_DirectDeal.csv')})
            self.compareESMAReportingDetails(self.sender, deal['dealId'], **kwargs)
            kwargs.update({'baseline': os.path.join(REP_BASELINE_FILES_PATH, assetClass, r'pyapi\test_ESMA_GenTemp_DirectDeal\Receiver_DirectDeal.csv')})
            self.compareESMAReportingDetails(self.receiver, deal['dealId'], **kwargs)

        except RepCompException, e:
            print 'RepCompException: %s' % str(e)
            pass
        finally:
            self.outputRepCompFailures()

if __name__ == "__main__":
    main_test()