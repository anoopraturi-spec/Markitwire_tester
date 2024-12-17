# A pyapi implementation of QTP Process Sheet: c:\Perforce\testing\MarkitWire_QTP\TestProcesses\BAPI_API2API_Withdraw.xls - Done
# A pyapi implementation of QTP Process Sheet: c:\Perforce\testing\MarkitWire_QTP\TestProcesses\BAPI_API2API_Terminate.xls - Done

import __builtin__
from pyapi.util import *
from datetime import date, timedelta
import calendar
from pyapi.swxml import SetValue, GetValue, Parse
from pyapi.deal import CompleteBrokeredDeal, CompleteAmendment
from pyapi.mwxml.mwPrivateData import *
from pyapi.mwxml.mwSinkQuery import *
from pyapi.mwxml.mwSinkUpdate import *

class Test__BrokerAPI_Withdraw(PyAPITestCase):
    """ These tests correspond to ALM tests root\QTPTests\00 RegressionTestsByStream\Rates\Dealsink\Dealsink_Rates
    """
    users = {'broker':           'SRTbrokerAbr1',
             'receiverA':        'SRTbankAdapi1',
             'ds_receiverA':     'SRTbankAds1',
             'receiverA2':       'SRTbankAdapi2',
             'receiverB':        'SRTbankBdapi1',
             'ds_receiverB':     'SRTbankBds1',
             'receiverB2':       'SRTbankBdapi2'}

    print '\nTest__BrokerAPI_Withdraw'
    try:
        trades = __builtin__.test_trades
    except AttributeError, e:
        print 'WARNING: Using local trade data file'
        trades = ('{{M:\MarkitWire_QTP\TradeData\SWBML\IRS\4.2\Valid\IRS_USD_TRADINGBOOK_SWBML_42.xml.swbml.xml}}',)

    amendments = {'SingleCurrencyInterestRateSwap': {'//fpml:fixedRateSchedule/fpml:initialValue': 0.0156},
                  'OIS' :                           {'//fpml:fixedRateSchedule/fpml:initialValue': 0.02262},
                  'Single Currency Basis Swap':     {'//fpml:swapStream[1]//fpml:notionalStepSchedule/fpml:initialValue': 120000001,
                                                     '//fpml:swapStream[2]//fpml:notionalStepSchedule/fpml:initialValue': 120000001},
                  'CapFloor':                       {'//fpml:notionalStepSchedule/fpml:initialValue': 120000001},
                  'Swaption':                       {'//fpml:fixedRateSchedule/fpml:initialValue': 0.0156},
                  'FRA':                            {'//fpml:notional/fpml:amount': 1999999999.99}}
    
    def testBrokerAPI_Withdraw_BrResubmitWithdraw(self):
        """
        MWTestName = BAPI_API2API_Withdraw2
        MWTestProcess = Exported\Migration\BAPI_API2API_Withdraw2.txt
        
        """
        print "\ntestBrokerAPI_Withdraw_BrResubmitWithdraw"
        for trade in self.trades:            
            self.receiverA.defaultLE, self.receiverA2.defaultLE, self.receiverB.defaultLE, self.receiverB.defaultLE = 'SRTBKLEA1', 'SRTBKLEA1', 'SRTBKLEB1', 'SRTBKLEB1'
            self.receiverA.pd = PrivateData(swTradingBookId='Book1').toxml()
            self.receiverB.pd = PrivateData(swTradingBookId='Book1').toxml()
            self.receiverA2.pd = PrivateData(swTradingBookId='Book1').toxml()
            self.receiverB2.pd = PrivateData(swTradingBookId='Book1').toxml()
            deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, trade, submitOnly=True)[0]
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
                                            resubmit=True, submitOnly=True, brokerId=deal['brokerId'])[0]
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
            print '--',trade,'->','brokerId:',deal['brokerId'],'dealId:',deal['dealId']

    def testBrokerAPI_Withdraw_AAcc_BrWithdrawTerminate(self):
        """
        MWTestName = SideAPicksUpAccepts
        MWTestProcess = Exported\Migration\SideAPicksUpAccepts.txt
        
        """
        print "\ntestBrokerAPI_Withdraw_AAcc_BrWithdrawTerminate"
        for trade in self.trades:
            self.receiverA.defaultLE, self.receiverB.defaultLE = 'SRTBKLEA1', 'SRTBKLEB1'
            self.receiverA.pd = PrivateData(swTradingBookId='Book1').toxml()
            self.receiverB.pd = PrivateData(swTradingBookId='Book1').toxml()
            deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, trade, submitOnly=True)[0]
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
            print '--',trade,'->','brokerId:',deal['brokerId'],'dealId:',deal['dealId']
            
    def testBrokerAPI_Withdraw_APickup_BrWithdrawTerminate(self):
        """
        MWTestName = SideAPicksUp
        MWTestProcess = Exported\Migration\SideAPicksUp.txt
        
        """
        print "\ntestBrokerAPI_Withdraw_APickup_BrWithdrawTerminate"
        for trade in self.trades:
            self.receiverA.defaultLE, self.receiverB.defaultLE = 'SRTBKLEA1', 'SRTBKLEB1'
            self.receiverA.pd = PrivateData(swTradingBookId='Book1').toxml()
            self.receiverB.pd = PrivateData(swTradingBookId='Book1').toxml()
            deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, trade, submitOnly=True)[0]
            deal['receiverA'] = self.receiverA.DealPickup(deal['receiverA'], self.receiverA.pd)
            self.receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})
            self.ds_receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})
            self.broker.waitFor({'brokerId': deal['brokerId'], 'newStateStr': 'Active'})
            self.broker.DealWithdraw(deal['brokerId'])
            self.broker.DealTerminate(deal['brokerId'])
            self.receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr': 'Withdrawn'})
            self.receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr': 'Cancelled'})
            self.ds_receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr': 'Cancelled'})
            print '--',trade,'->','brokerId:',deal['brokerId'],'dealId:',deal['dealId']
            
    def testBrokerAPI_Withdraw_BrWithdrawTerminate(self):
        """
        MWTestName = SideAPicksUpAccepts
        MWTestProcess = Exported\Migration\SideAPicksUpAccepts.txt
        
        """
        print "\ntestBrokerAPI_Withdraw_BrWithdrawTerminate"
        for trade in self.trades:
            self.receiverA.defaultLE, self.receiverB.defaultLE = 'SRTBKLEA1', 'SRTBKLEB1'
            self.receiverA.pd = PrivateData(swTradingBookId='Book1').toxml()
            self.receiverB.pd = PrivateData(swTradingBookId='Book1').toxml()
            deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, trade, submitOnly=True)[0]
            self.broker.DealWithdraw(deal['brokerId'])
            self.broker.DealTerminate(deal['brokerId'])
            self.receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr': 'Withdrawn'})
            self.receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr': 'Withdrawn'})
            print '--',trade,'->','brokerId:',deal['brokerId'],'dealId:',deal['dealId']
            
if __name__ == "__main__":
    main_test()
