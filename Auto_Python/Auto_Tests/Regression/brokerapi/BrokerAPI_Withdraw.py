# A pyapi implementation of QTP Process Sheet: c:\Perforce\testing\MarkitWire_QTP\TestProcesses\BAPI_API2API_Withdraw.xls - Done
# A pyapi implementation of QTP Process Sheet: c:\Perforce\testing\MarkitWire_QTP\TestProcesses\BAPI_API2API_Terminate.xls - Done

from pyapi.util import *
from pyapi.deal import CompleteBrokeredDeal
from pyapi.mwxml.mwPrivateData import *
from auto_testbase import *
from auto_tradedata import *

class Test__BrokerAPI_Withdraw(AutoTestBase):
    """ These tests correspond to ALM tests root\QTPTests\00 RegressionTestsByStream\Rates\Dealsink\Dealsink_Rates
    """
    auto_community_id = 'SRT'
    users = {'broker':           'brokerAbr1_bawith',
             'receiverA':        'bankAdapi1_bawith',
             'ds_receiverA':     'bankAds1_bawith',
             'receiverA2':       'bankAdapi2_bawith',
             'receiverB':        'bankBdapi1_bawith',
             'ds_receiverB':     'bankBds1_bawith',
             'receiverB2':       'bankBdapi2_bawith'}
    les = {'receiverALE':        'BKLEA1',
           'receiverBLE':        'BKLEB1'}

    permissionFiles = [os.path.join(MARKITWIRE_QTP_PATH, 'TestPermissions', 'Regression', 'pyapi', 'BrokerAPI_Withdraw_PartSetup.txt'),]
    permissionDelay = 30

    rates_trades = getattr(TradeFiles, 'rates_swbml')

    @gen_curried_tests(trade=rates_trades)
    def testBrokerAPI_Withdraw_BrResubmitWithdraw(self, trade):
        """
        MWTestName = BAPI_API2API_Withdraw2
        MWTestProcess = Exported\Migration\BAPI_API2API_Withdraw2.txt
        
        """
        self.log.info(self)
        self.receiverA.defaultLE = self.receiverA2.defaultLE = self.les['receiverALE']
        self.receiverB.defaultLE = self.receiverB.defaultLE = self.les['receiverBLE']
        self.receiverA.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiverB.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiverA2.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiverB2.pd = PrivateData(swTradingBookId='Book1').toxml()
        deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, trade, submitOnly=True)
        deal['receiverA'] = self.receiverA.DealPickup(deal['receiverA'], self.receiverA.pd)
        self.receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})
        self.ds_receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})
        self.broker.waitFor({'brokerId': deal['brokerId'], 'newStateStr': 'Active'})
        deal['receiverA'] = self.receiverA.DealAcceptAffirm(deal['receiverA'], self.receiverA.pd)
        self.receiverA.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Accepted'})
        self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Accepted'})
        deal['receiverB'] = self.receiverB.DealPickup(deal['receiverB'], self.receiverB.pd)
        self.receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})
        self.ds_receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})
        self.broker.waitFor({'brokerId': deal['brokerId'], 'newStateStr': 'Active'})
        deal['broker'] = self.broker.DealWithdraw(deal['brokerId'])
        self.broker.waitFor({'brokerId': deal['brokerId'], 'newStateStr': 'Active'})
        self.receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr': 'Pending'})
        self.receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr': 'Pending'})
        deal = CompleteBrokeredDeal(self.broker, self.receiverA2, self.receiverB2, trade,
                                        resubmit=True, submitOnly=True, brokerId=deal['brokerId'])
        deal['receiverB2'] = self.receiverB2.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
        deal['receiverB2'] = self.receiverB2.DealPickup(deal['receiverB2'], self.receiverB2.pd)
        self.receiverB2.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})
        self.ds_receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})
        self.broker.waitFor({'brokerId': deal['brokerId'], 'newStateStr': 'Active'})
        deal['receiverB2'] = self.receiverB2.DealAcceptAffirm(deal['receiverB2'], self.receiverB2.pd)
        self.receiverB2.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Accepted'})
        self.ds_receiverB.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Accepted'})
        deal['receiverA2'] = self.receiverA2.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
        deal['receiverA2'] = self.receiverA2.DealPickup(deal['receiverA2'], self.receiverA2.pd)
        self.receiverA2.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})
        self.ds_receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})
        self.broker.waitFor({'brokerId': deal['brokerId'], 'newStateStr': 'Active'})
        deal['receiverA2'] = self.receiverA2.DealRejectDK(deal['receiverA2'], '')
        self.receiverA2.waitFor({'dealId':deal['dealId'], 'newStateStr': 'Rejected'})
        self.ds_receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr': 'Rejected'})
        self.broker.DealTerminate(deal['brokerId'])
        self.broker.waitFor({'brokerId': deal['brokerId'], 'newStateStr': 'Withdrawn'})
        self.receiverB2.waitFor({'dealId':deal['dealId'], 'newStateStr': 'Withdrawn'})
        self.receiverB2.waitFor({'dealId':deal['dealId'], 'newStateStr': 'Cancelled'})
        self.log.info('%s --> brokerId: %s dealId: %s' % (trade, deal['brokerId'], deal['dealId']))

    @gen_curried_tests(trade=rates_trades)
    def testBrokerAPI_Withdraw_AAcc_BrWithdrawTerminate(self, trade):
        """
        MWTestName = SideAPicksUpAccepts
        MWTestProcess = Exported\Migration\SideAPicksUpAccepts.txt
        
        """
        self.log.info(self)
        self.receiverA.defaultLE, self.receiverB.defaultLE = self.les['receiverALE'], self.les['receiverBLE']
        self.receiverA.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiverB.pd = PrivateData(swTradingBookId='Book1').toxml()
        deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, trade, submitOnly=True)
        deal['receiverA'] = self.receiverA.DealPickup(deal['receiverA'], self.receiverA.pd)
        self.receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})
        self.ds_receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})
        self.broker.waitFor({'brokerId': deal['brokerId'], 'newStateStr': 'Active'})
        deal['receiverA'] = self.receiverA.DealAccept(deal['receiverA'], self.receiverA.pd)
        self.receiverA.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Accepted'})
        self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Accepted'})
        self.broker.DealWithdraw(deal['brokerId'])
        self.broker.DealTerminate(deal['brokerId'])
        self.receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr': 'Withdrawn'})
        self.receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr': 'Cancelled'})
        self.ds_receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr': 'Cancelled'})
        self.log.info('%s --> brokerId: %s dealId: %s' % (trade, deal['brokerId'], deal['dealId']))

    @gen_curried_tests(trade=rates_trades)
    def testBrokerAPI_Withdraw_APickup_BrWithdrawTerminate(self, trade):
        """
        MWTestName = SideAPicksUp
        MWTestProcess = Exported\Migration\SideAPicksUp.txt
        
        """
        self.log.info(self)
        self.receiverA.defaultLE, self.receiverB.defaultLE = self.les['receiverALE'], self.les['receiverBLE']
        self.receiverA.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiverB.pd = PrivateData(swTradingBookId='Book1').toxml()
        deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, trade, submitOnly=True)
        deal['receiverA'] = self.receiverA.DealPickup(deal['receiverA'], self.receiverA.pd)
        self.receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})
        self.ds_receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})
        self.broker.waitFor({'brokerId': deal['brokerId'], 'newStateStr': 'Active'})
        self.broker.DealWithdraw(deal['brokerId'])
        self.broker.DealTerminate(deal['brokerId'])
        self.receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr': 'Withdrawn'})
        self.receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr': 'Cancelled'})
        self.ds_receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr': 'Cancelled'})
        self.log.info('%s --> brokerId: %s dealId: %s' % (trade, deal['brokerId'], deal['dealId']))

    @gen_curried_tests(trade=rates_trades)
    def testBrokerAPI_Withdraw_BrWithdrawTerminate(self, trade):
        """
        MWTestName = SideAPicksUpAccepts
        MWTestProcess = Exported\Migration\SideAPicksUpAccepts.txt
        
        """
        self.log.info(self)
        self.receiverA.defaultLE, self.receiverB.defaultLE = self.les['receiverALE'], self.les['receiverBLE']
        self.receiverA.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiverB.pd = PrivateData(swTradingBookId='Book1').toxml()
        deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, trade, submitOnly=True)
        self.broker.DealWithdraw(deal['brokerId'])
        self.broker.DealTerminate(deal['brokerId'])
        self.receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr': 'Withdrawn'})
        self.receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr': 'Withdrawn'})
        self.log.info('%s --> brokerId: %s dealId: %s' % (trade, deal['brokerId'], deal['dealId']))
            
if __name__ == "__main__":
    run_autotest()
