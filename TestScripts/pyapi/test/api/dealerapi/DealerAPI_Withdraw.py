# A pyapi implementation of QTP Process Sheet: d:\Perforce\testing\MarkitWire_QTP\TestProcesses\DealerAPI_Processes.xls

import __builtin__
from pyapi.util import *
from datetime import date, timedelta
import calendar
from pyapi.swxml import SetValue, GetValue
from pyapi.deal import CompleteDirectDeal
from pyapi.mwxml.mwPrivateData import *
from pyapi.mwxml.mwSinkQuery import *
from pyapi.mwxml.mwSinkUpdate import *

class Test__DealerAPI_Withdraw(PyAPITestCase):
    """ These tests correspond to ALM tests root\QTPTests\00 RegressionTestsByStream\Rates\DealerAPI\DealerAPI_Rates
    """
    users = {'sender':     'SRTbankAdapi1_dawithdraw',
             'ds_sender':  'SRTbankAds1_dawithdraw',
             'receiver':   'SRTbankBdapi1_dawithdraw',
             'ds_receiver':'SRTbankBds1_dawithdraw'}

    print '\nTest__DealerAPI_Withdraw'
    try:
        trades = __builtin__.test_trades
    except AttributeError, e:
        print 'WARNING: Using local trade data file'
        trades = ('{{M:\MarkitWire_QTP\TradeData\SWDML\OIS\01_30_18119_Regression.xml.swdml.xml}}',)
        
    def testDealerAPI_Withdraw_BReject(self):
        """
        MWTestName = DealerAPI_Test5
        """
        print "\ntestDealerAPI_Withdraw_BReject"
        for trade in self.trades:
            self.sender.defaultLE, self.receiver.defaultLE = 'SRTBKLEA1', 'SRTBKLEB1'
            deal = CompleteDirectDeal(self.sender, self.receiver, trade, submitOnly=True)[0]
            self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Sent'})
            deal['receiver'] = self.receiver.DealReject(deal['receiver'], 'Reject Message')
            self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Cancelled'})
            print trade, '-->', deal['dealId']
            
    def testDealerAPI_Withdraw_AWithdraw(self):
        """
        MWTestName = DealerAPI_Test6
        """
        print "\ntestDealerAPI_Withdraw_AWithdraw"
        for trade in self.trades:
            self.sender.defaultLE, self.receiver.defaultLE = 'SRTBKLEA1', 'SRTBKLEB1'
            deal = CompleteDirectDeal(self.sender, self.receiver, trade, submitOnly=True)[0]
            self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Sent'})
            deal['sender'] = self.sender.DealWithdraw(deal['sender'])
            self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Withdrawn'})
            print trade, '-->', deal['dealId']
            
    def testDealerAPI_Withdraw_BWithdrawAfterBPickup(self):
        """
        MWTestName = DealerAPI_Test7
        """
        print "\ntestDealerAPI_Withdraw_BWithdrawAfterBPickup"
        for trade in self.trades:
            self.receiver.pd = PrivateData(swTradingBookId='Book1').toxml()
            self.sender.defaultLE, self.receiver.defaultLE = 'SRTBKLEA1', 'SRTBKLEB1'
            deal = CompleteDirectDeal(self.sender, self.receiver, trade, submitOnly=True)[0]
            self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Sent'})
            deal['receiver'] = self.receiver.DealPickup(deal['receiver'], self.receiver.pd)
            self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'PickedUp'})
            deal['receiver'] = self.receiver.DealWithdraw(deal['receiver'])
            self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Cancelled'})
            self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Withdrawn'})
            deal['sender'] = self.sender.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Cancelled'})['dvh']
            deal['sender'] = self.sender.DealAcknowledge(deal['sender'])
            self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'CancelAcknowledged'})
            print trade, '-->', deal['dealId']
            
    def testDealerAPI_Withdraw_AWithdrawAfterBPickup(self):
        """
        MWTestName = DealerAPI_Test8
        """
        print "\ntestDealerAPI_Withdraw_AWithdrawAfterBPickup"
        for trade in self.trades:
            self.receiver.pd = PrivateData(swTradingBookId='Book1').toxml()
            self.sender.defaultLE, self.receiver.defaultLE = 'SRTBKLEA1', 'SRTBKLEB1'
            deal = CompleteDirectDeal(self.sender, self.receiver, trade, submitOnly=True)[0]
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
            print trade, '-->', deal['dealId']
            
    def testDealerAPI_Withdraw_APullWithdrawAfterBPickup(self):
        """
        MWTestName = DealerAPI_Test10
        """
        print "\ntestDealerAPI_Withdraw_APullWithdrawAfterBPickup"
        for trade in self.trades:
            self.receiver.pd = PrivateData(swTradingBookId='Book1').toxml()
            self.sender.defaultLE, self.receiver.defaultLE = 'SRTBKLEA1', 'SRTBKLEB1'
            deal = CompleteDirectDeal(self.sender, self.receiver, trade, submitOnly=True)[0]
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
            print trade, '-->', deal['dealId']
            
if __name__ == "__main__":
    main_test()
