# A pyapi implementation of QTP Process Sheet: d:\Perforce\testing\MarkitWire_QTP\TestProcesses\DealerAPI_Processes.xls

from pyapi.util import *
from pyapi.deal import CompleteDirectDeal
from pyapi.mwxml.mwPrivateData import *
from auto_testbase import *
from auto_tradedata import *

class Test__DealerAPI_Withdraw(AutoTestBase):
    """ These tests correspond to ALM tests root\QTPTests\00 RegressionTestsByStream\Rates\DealerAPI\DealerAPI_Rates
    """
    # users should end in _dawithdraw
    auto_community_id = 'SRT'
    users = {'sender':      'bankAdapi1_dawith',
             'ds_sender':   'bankAds1_dawith',
             'receiver':    'bankBdapi1_dawith',
             'ds_receiver': 'bankBds1_dawith'}
    les = {'senderLE':      'BKLEA1',
           'receiverLE':    'BKLEB1'}

    permissionFiles = [os.path.join(MARKITWIRE_QTP_PATH, 'TestPermissions', 'Regression', 'pyapi', 'DealerAPI_Withdraw_PartSetup.txt'),]
    permissionDelay = 30

    rates_trades = getattr(TradeFiles, 'rates_swdml')

    @gen_curried_tests(trade=rates_trades)
    def testDealerAPI_Withdraw_BReject(self, trade):
        """
        MWTestName = DealerAPI_Test5
        """
        self.log.info(self)
        self.sender.defaultLE, self.receiver.defaultLE = self.les['senderLE'], self.les['receiverLE']
        self.sender.pd = PrivateData(swTradingBookId='Book1')
        self.receiver.pd = PrivateData(swTradingBookId='Book1')
        deal = CompleteDirectDeal(self.sender, self.receiver, trade, submitOnly=True)
        self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Sent'})
        deal['receiver'] = self.receiver.DealReject(deal['receiver'], 'Reject Message')
        self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Cancelled'})
        self.log.info('%s --> %s' % (trade, deal['dealId']))

    @gen_curried_tests(trade=rates_trades)
    def testDealerAPI_Withdraw_AWithdraw(self, trade):
        """
        MWTestName = DealerAPI_Test6
        """
        self.log.info(self)
        self.sender.defaultLE, self.receiver.defaultLE = self.les['senderLE'], self.les['receiverLE']
        deal = CompleteDirectDeal(self.sender, self.receiver, trade, submitOnly=True)
        self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Sent'})
        deal['sender'] = self.sender.DealWithdraw(deal['sender'])
        self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Withdrawn'})
        self.log.info('%s --> %s' % (trade, deal['dealId']))

    @gen_curried_tests(trade=rates_trades)
    def testDealerAPI_Withdraw_BWithdrawAfterBPickup(self, trade):
        """
        MWTestName = DealerAPI_Test7
        """
        self.log.info(self)
        self.receiver.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.sender.defaultLE, self.receiver.defaultLE = self.les['senderLE'], self.les['receiverLE']
        deal = CompleteDirectDeal(self.sender, self.receiver, trade, submitOnly=True)
        self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Sent'})
        deal['receiver'] = self.receiver.DealPickup(deal['receiver'], self.receiver.pd)
        self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'PickedUp'})
        deal['receiver'] = self.receiver.DealWithdraw(deal['receiver'])
        self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Cancelled'})
        self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Withdrawn'})
        deal['sender'] = self.sender.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Cancelled'})['dvh']
        deal['sender'] = self.sender.DealAcknowledge(deal['sender'])
        self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'CancelAcknowledged'})
        self.log.info('%s --> %s' % (trade, deal['dealId']))

    @gen_curried_tests(trade=rates_trades)
    def testDealerAPI_Withdraw_AWithdrawAfterBPickup(self, trade):
        """
        MWTestName = DealerAPI_Test8
        """
        self.log.info(self)
        self.receiver.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.sender.defaultLE, self.receiver.defaultLE = self.les['senderLE'], self.les['receiverLE']
        deal = CompleteDirectDeal(self.sender, self.receiver, trade, submitOnly=True)
        self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Sent'})
        deal['receiver'] = self.receiver.DealPickup(deal['receiver'], self.receiver.pd)
        self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'PickedUp'})
        deal['sender'] = self.sender.waitFor({'dealId': deal['dealId'], 'newState': swig_pyapi.SWDS_AwaitingCptyAction})['dvh']
        deal['sender'] = self.sender.DealWithdraw(deal['sender'])
        self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Withdrawn'})
        self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Cancelled'})
        deal['receiver'] = self.receiver.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Cancelled'})['dvh']
        deal['receiver'] = self.receiver.DealAcknowledge(deal['receiver'])
        self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'CancelAcknowledged'})
        self.log.info('%s --> %s' % (trade, deal['dealId']))

    @gen_curried_tests(trade=rates_trades)
    def testDealerAPI_Withdraw_APullWithdrawAfterBPickup(self, trade):
        """
        MWTestName = DealerAPI_Test10
        """
        self.log.info(self)
        self.sender.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiver.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.sender.defaultLE, self.receiver.defaultLE = self.les['senderLE'], self.les['receiverLE']
        deal = CompleteDirectDeal(self.sender, self.receiver, trade, submitOnly=True)
        self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Sent'})
        deal['receiver'] = self.receiver.DealPickup(deal['receiver'], self.receiver.pd)
        self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'PickedUp'})
        deal['sender'] = self.sender.waitFor({'dealId': deal['dealId'], 'newState': swig_pyapi.SWDS_AwaitingCptyAction})['dvh']
        deal['sender'] = self.sender.DealPull(deal['sender'])
        deal['sender'] = self.sender.DealWithdraw(deal['sender'])
        self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Withdrawn'})
        self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Cancelled'})
        deal['receiver'] = self.receiver.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Cancelled'})['dvh']
        deal['receiver'] = self.receiver.DealAcknowledge(deal['receiver'])
        self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'CancelAcknowledged'})
        self.log.info('%s --> %s' % (trade, deal['dealId']))
            
if __name__ == "__main__":
    run_autotest()
