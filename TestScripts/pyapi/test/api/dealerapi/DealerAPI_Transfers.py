# A pyapi implementation of QTP Process Sheet: d:\Perforce\testing\MarkitWire_QTP\TestProcesses\DealSink_Transfers.xls

import __builtin__
from pyapi.util import *
from datetime import date, timedelta
import calendar
from pyapi.swxml import SetValue, GetValue, Parse
from pyapi.deal import CompleteDirectDeal, CompleteAmendment
from pyapi.mwxml.mwPrivateData import *
from pyapi.mwxml.mwSinkQuery import *
from pyapi.mwxml.mwSinkUpdate import *

class Test__DealerAPI_Transfers(PyAPITestCase):
    """ These tests correspond to ALM tests root\QTPTests\00 RegressionTestsByStream\Rates\Dealsink\Dealsink_Rates
    """
    users = {'sender':           'SRTbankAdapi1_datransfer',
             'senderTransfer':   'SRTbankAdapi2_datransfer',
             'ds_sender':        'SRTbankAds1_datransfer',
             'receiver':         'SRTbankBdapi1_datransfer',
             'ds_receiver':      'SRTbankBds1_datransfer',
             'receiverTransfer': 'SRTbankBdapi2_datransfer'}

    print '\nTest__DealerAPI_Transfers'
    try:
        trades = __builtin__.test_trades
    except AttributeError, e:
        print 'WARNING: Using local trade data file'
        trades = ('{{M:\MarkitWire_QTP\TradeData\SWDML\OIS\01_30_18119_Regression.xml.swdml.xml}}',)
    
    def testDealerAPI_Transfer_BTransferAfterPickup(self):
        """
        MWTestName = DS_A2A_Rcr_Trf
        MWTestProcess = Exported\Dealsink\API2API_DealSink_Transfer_01.txt
        And
        MWTestName = DS_A2A_Rcr_Trf_Affirm
        MWTestProcess = Exported\Dealsink\API2API_DealSink_Transfer_03.txt
        """
        print "\ntestDealerAPI_Transfer_BTransferAfterPickup"
        for trade in self.trades:
            self.sender.defaultLE, self.receiver.defaultLE = 'SRTBKLEA1', 'SRTBKLEB1'
            self.sender.pd = PrivateData(swTradingBookId='Book1').toxml()
            self.receiver.pd = PrivateData(swTradingBookId='Book1').toxml()
            self.receiverTransfer.pd = PrivateData(swTradingBookId='Book1').toxml()
            deal = CompleteDirectDeal(self.sender, self.receiver, trade, submitOnly=True)[0]
            self.sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Sent'})
            self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Sent'})
            deal['receiver'] = self.receiver.DealPickup(deal['receiver'], self.receiver.pd)
            self.receiver.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'PickedUp'})
            self.ds_receiver.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'PickedUp'})
            deal['receiver'] = self.receiver.DealTransfer(deal['receiver'], self.receiver.pd, self.receiverTransfer, 'Please take this deal')
            self.ds_receiver.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Transferred'})
            deal['receiverTransfer'] = self.receiverTransfer.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Transferred'})['dvh']
            deal['receiverTransfer'] = self.receiverTransfer.DealPickup(deal['receiverTransfer'], self.receiverTransfer.pd)
            self.ds_receiver.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'TransferPickUp'})
            deal['receiverTransfer'] = self.receiverTransfer.DealAffirm(deal['receiverTransfer'], '', self.receiverTransfer.pd, 'pyapi affirm')
            self.ds_receiver.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})
            self.ds_sender.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})
            deal['receiverTransfer'] = self.receiverTransfer.DealRelease(deal['receiverTransfer'], self.receiverTransfer.pd)
            self.receiverTransfer.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
            self.receiver.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
            self.ds_receiver.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
            deal['sender'] = self.sender.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})['dvh']
            deal['sender'] = self.sender.DealRelease(deal['sender'], self.sender.pd)
            self.sender.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
            self.ds_sender.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
            print trade, '-->', deal['dealId']
            
    def testDealerAPI_Transfer_BTransferAfterPickupBWithdraw(self):
        """
        MWTestName = DS_A2A_Rcr_Trf_Rcr_Withdraw
        MWTestProcess = Exported\Dealsink\API2API_DealSink_Transfer_02.txt
        """
        print "\ntestDealerAPI_Transfer_BTransferAfterPickupBWithdraw"
        for trade in self.trades:
            self.sender.defaultLE, self.receiver.defaultLE = 'SRTBKLEA1', 'SRTBKLEB1'
            self.sender.pd = PrivateData(swTradingBookId='Book1').toxml()
            self.receiver.pd = PrivateData(swTradingBookId='Book1').toxml()
            self.receiverTransfer.pd = PrivateData(swTradingBookId='Book1').toxml()
            deal = CompleteDirectDeal(self.sender, self.receiver, trade, submitOnly=True)[0]
            self.sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Sent'})
            self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Sent'})
            deal['receiver'] = self.receiver.DealPickup(deal['receiver'], self.receiver.pd)
            self.receiver.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'PickedUp'})
            self.ds_receiver.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'PickedUp'})
            deal['receiver'] = self.receiver.DealTransfer(deal['receiver'], self.receiver.pd, self.receiverTransfer, 'Please take this deal')
            self.ds_receiver.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Transferred'})
            deal['receiverTransfer'] = self.receiverTransfer.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Transferred'})['dvh']
            deal['receiverTransfer'] = self.receiverTransfer.DealPickup(deal['receiverTransfer'], self.receiverTransfer.pd)
            self.receiverTransfer.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'TransferPickUp'})
            self.ds_receiver.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'TransferPickUp'})
            deal['receiverTransfer'] = self.receiverTransfer.DealWithdraw(deal['receiverTransfer'])
            self.receiverTransfer.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Withdrawn'})
            self.ds_receiver.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Withdrawn'})
            self.sender.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Withdrawn'})
            deal['sender'] = self.sender.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Cancelled'})['dvh']
            self.ds_sender.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Cancelled'})
            deal['sender'] = self.sender.DealAcknowledge(deal['sender'])
            self.sender.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'CancelAcknowledged'})
            self.ds_sender.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'CancelAcknowledged'})
            print trade, '-->', deal['dealId']
            
    def testDealerAPI_Transfer_BTransferAfterPickupAWithdraw(self):
        """
        MWTestName = DS_A2A_Rcr_Trf_Snd_Withdraw
        MWTestProcess = Exported\Dealsink\API2API_DealSink_Transfer_04.txt
        """
        print "\ntestDealerAPI_Transfer_BTransferAfterPickupAWithdraw"
        for trade in self.trades:
            self.sender.defaultLE, self.receiver.defaultLE = 'SRTBKLEA1', 'SRTBKLEB1'
            self.sender.pd = PrivateData(swTradingBookId='Book1').toxml()
            self.receiver.pd = PrivateData(swTradingBookId='Book1').toxml()
            self.receiverTransfer.pd = PrivateData(swTradingBookId='Book1').toxml()
            deal = CompleteDirectDeal(self.sender, self.receiver, trade, submitOnly=True)[0]
            self.sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Sent'})
            self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Sent'})
            deal['receiver'] = self.receiver.DealPickup(deal['receiver'], self.receiver.pd)
            self.receiver.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'PickedUp'})
            self.ds_receiver.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'PickedUp'})
            deal['receiver'] = self.receiver.DealTransfer(deal['receiver'], self.receiver.pd, self.receiverTransfer, 'Please take this deal')
            self.ds_receiver.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Transferred'})
            deal['receiverTransfer'] = self.receiverTransfer.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Transferred'})['dvh']
            deal['receiverTransfer'] = self.receiverTransfer.DealPickup(deal['receiverTransfer'], self.receiverTransfer.pd)
            self.receiverTransfer.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'TransferPickUp'})
            self.ds_receiver.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'TransferPickUp'})
            deal['sender'] = self.sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Pending'})['dvh']
            deal['sender'] = self.sender.DealWithdraw(deal['sender'])
            self.sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Withdrawn'})
            self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Withdrawn'})
            self.receiver.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Cancelled'})
            deal['receiverTransfer'] = self.receiverTransfer.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Cancelled'})['dvh']
            self.ds_receiver.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Cancelled'})

            deal['receiverTransfer'] = self.receiverTransfer.DealAcknowledge(deal['receiverTransfer'])
            self.receiver.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'CancelAcknowledged'})
            self.receiverTransfer.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'CancelAcknowledged'})
            self.ds_receiver.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'CancelAcknowledged'})
            print trade, '-->', deal['dealId']
            
    def testDealerAPI_Transfer_ATransferAfterBPickup(self):
        """
        MWTestName = DS_A2A_Snd_Trf_Affirm
        MWTestProcess = Exported\Dealsink\API2API_DealSink_Transfer_05.txt
        """
        print "\ntestDealerAPI_Transfer_ATransferAfterBPickup"
        for trade in self.trades:
            self.sender.defaultLE, self.receiver.defaultLE = 'SRTBKLEA1', 'SRTBKLEB1'
            self.sender.pd = PrivateData(swTradingBookId='Book1').toxml()
            self.senderTransfer.pd = PrivateData(swTradingBookId='Book1').toxml()
            self.receiver.pd = PrivateData(swTradingBookId='Book1').toxml()
            deal = CompleteDirectDeal(self.sender, self.receiver, trade, submitOnly=True)[0]
            self.sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Sent'})
            self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Sent'})
            deal['receiver'] = self.receiver.DealPickup(deal['receiver'], self.receiver.pd)
            self.receiver.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'PickedUp'})
            self.ds_receiver.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'PickedUp'})
            deal['sender'] = self.sender.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Pending'})['dvh']
            deal['sender'] = self.sender.DealTransfer(deal['sender'], self.sender.pd, self.senderTransfer, 'Please take this deal')
            self.sender.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Transferred'})
            self.ds_sender.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Transferred'})
            deal['senderTransfer'] = self.senderTransfer.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Transferred'})['dvh']
            deal['senderTransfer'] = self.senderTransfer.DealPickup(deal['senderTransfer'], self.senderTransfer.pd)
            self.sender.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'TransferPickUp'})
            self.senderTransfer.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'TransferPickUp'})
            self.ds_sender.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'TransferPickUp'})
            deal['receiver'] = self.receiver.DealAffirm(deal['receiver'], '', self.receiver.pd, 'pyapi affirm')
            self.ds_receiver.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})
            self.ds_sender.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})
            deal['receiver'] = self.receiver.DealRelease(deal['receiver'], self.receiver.pd)
            self.receiver.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
            self.ds_receiver.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
            deal['senderTransfer'] = self.senderTransfer.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})['dvh']
            deal['senderTransfer'] = self.senderTransfer.DealRelease(deal['senderTransfer'], self.sender.pd)
            self.sender.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
            self.senderTransfer.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
            self.ds_sender.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
            print trade, '-->', deal['dealId']
            
if __name__ == "__main__":
    main_test()
