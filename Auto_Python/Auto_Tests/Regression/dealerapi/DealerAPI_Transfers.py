# A pyapi implementation of QTP Process Sheet: d:\Perforce\testing\MarkitWire_QTP\TestProcesses\DealSink_Transfers.xls

from pyapi.util import *
from pyapi.deal import CompleteDirectDeal
from pyapi.mwxml.mwPrivateData import *
from auto_testbase import *
from auto_tradedata import *

class Test__DealerAPI_Transfers(AutoTestBase):
    """ These tests correspond to ALM tests root\QTPTests\00 RegressionTestsByStream\Rates\Dealsink\Dealsink_Rates
    """
    auto_community_id = 'SRT'
    users = {'sender':           'bankAdapi1_datransfer',
             'senderTransfer':   'bankAdapi2_datransfer',
             'ds_sender':        'bankAds1_datransfer',
             'receiver':         'bankBdapi1_datransfer',
             'receiverTransfer': 'bankBdapi2_datransfer',
             'ds_receiver':      'bankBds1_datransfer'}
    les = {'senderLE':           'BKLEA1',
           'receiverLE':         'BKLEB1',}

    permissionFiles = [os.path.join(MARKITWIRE_QTP_PATH, 'TestPermissions', 'Regression', 'pyapi', 'DealerAPI_Transfers_PartSetup.txt'),]
    permissionDelay = 30

    rates_trades = getattr(TradeFiles, 'rates_swdml')

    @gen_curried_tests(trade=rates_trades)
    def testDealerAPI_Transfer_BTransferAfterPickup(self, trade):
        """
        MWTestName = DS_A2A_Rcr_Trf
        MWTestProcess = Exported\Dealsink\API2API_DealSink_Transfer_01.txt
        And
        MWTestName = DS_A2A_Rcr_Trf_Affirm
        MWTestProcess = Exported\Dealsink\API2API_DealSink_Transfer_03.txt
        """
        self.log.info(self)
        self.sender.defaultLE, self.receiver.defaultLE = self.les['senderLE'], self.les['receiverLE']
        self.sender.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiver.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiverTransfer.pd = PrivateData(swTradingBookId='Book1').toxml()
        deal = CompleteDirectDeal(self.sender, self.receiver, trade, submitOnly=True)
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
        self.log.info('%s --> %s' % (trade, deal['dealId']))

    @gen_curried_tests(trade=rates_trades)
    def testDealerAPI_Transfer_BTransferAfterPickupBWithdraw(self, trade):
        """
        MWTestName = DS_A2A_Rcr_Trf_Rcr_Withdraw
        MWTestProcess = Exported\Dealsink\API2API_DealSink_Transfer_02.txt
        """
        self.log.info(self)
        self.sender.defaultLE, self.receiver.defaultLE = self.les['senderLE'], self.les['receiverLE']
        self.sender.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiver.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiverTransfer.pd = PrivateData(swTradingBookId='Book1').toxml()
        deal = CompleteDirectDeal(self.sender, self.receiver, trade, submitOnly=True)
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
        self.log.info('%s --> %s' % (trade, deal['dealId']))

    @gen_curried_tests(trade=rates_trades)
    def testDealerAPI_Transfer_BTransferAfterPickupAWithdraw(self, trade):
        """
        MWTestName = DS_A2A_Rcr_Trf_Snd_Withdraw
        MWTestProcess = Exported\Dealsink\API2API_DealSink_Transfer_04.txt
        """
        self.log.info(self)
        self.sender.defaultLE, self.receiver.defaultLE = self.les['senderLE'], self.les['receiverLE']
        self.sender.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiver.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiverTransfer.pd = PrivateData(swTradingBookId='Book1').toxml()
        deal = CompleteDirectDeal(self.sender, self.receiver, trade, submitOnly=True)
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
        self.log.info('%s --> %s' % (trade, deal['dealId']))

    @gen_curried_tests(trade=rates_trades)
    def testDealerAPI_Transfer_ATransferAfterBPickup(self, trade):
        """
        MWTestName = DS_A2A_Snd_Trf_Affirm
        MWTestProcess = Exported\Dealsink\API2API_DealSink_Transfer_05.txt
        """
        self.log.info(self)
        self.sender.defaultLE, self.receiver.defaultLE = self.les['senderLE'], self.les['receiverLE']
        self.sender.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.senderTransfer.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiver.pd = PrivateData(swTradingBookId='Book1').toxml()
        deal = CompleteDirectDeal(self.sender, self.receiver, trade, submitOnly=True)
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
        self.log.info('%s --> %s' % (trade, deal['dealId']))
            
if __name__ == "__main__":
    run_autotest()
