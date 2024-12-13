# A pyapi implementation of QTP Process Sheet: d:\Perforce\testing\MarkitWire_QTP\TestProcesses\DealSink_Cancellation.xls

from pyapi.util import *
from pyapi.swxml import GetValue
from pyapi.deal import CompleteDirectDeal, CompleteCancellation
from pyapi.mwxml.mwPrivateData import *
from auto_testbase import *
from auto_tradedata import *

class Test__DealerAPI_Cancellations(AutoTestBase):
    """ These tests correspond to ALM tests root\QTPTests\00 RegressionTestsByStream\Rates\Dealsink\Dealsink_Rates
    """
    auto_community_id = 'SRT'
    users = {'sender':           'bankAdapi1_dacancel',
             'sender2':          'bankAdapi2_dacancel',
             'ds_sender':        'bankAds1_dacancel',
             'receiver':         'bankBdapi1_dacancel',
             'ds_receiver':      'bankBds1_dacancel',
             'receiverTransfer': 'bankBdapi2_dacancel'}
    les = {'senderLE':           'BKLEA1',
           'receiverLE':         'BKLEB1'}

    permissionFiles = [os.path.join(MARKITWIRE_QTP_PATH, 'TestPermissions', 'Regression', 'pyapi', 'DealerAPI_Cancellations_PartSetup.txt'),]
    permissionDelay = 30

    rates_trades = getattr(TradeFiles, 'rates_swdml')

    amendments = {'SingleCurrencyInterestRateSwap': {'//fpml:fixedRateSchedule/fpml:initialValue': 0.0156},
                  'OIS' :                           {'//fpml:fixedRateSchedule/fpml:initialValue': 0.02262},
                  'Single Currency Basis Swap':     {'//fpml:swapStream[1]//fpml:notionalStepSchedule/fpml:initialValue': 120000001,
                                                     '//fpml:swapStream[2]//fpml:notionalStepSchedule/fpml:initialValue': 120000001},
                  'CapFloor':                       {'//fpml:notionalStepSchedule/fpml:initialValue': 120000001},
                  'Swaption':                       {'//fpml:fixedRateSchedule/fpml:initialValue': 0.0156},
                  'FRA':                            {'//fpml:notional/fpml:amount': 1999999999.99}}

    def _getCancellationXmlNoFee(self):
        return """<cancellation xmlns="http://www.fpml.org/2005/FpML-4-2" xmlns:dsig="http://www.w3.org/2000/09/xmldsig#" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:schemaLocation=" http://www.fpml.org/2005/FpML-4-2 Cancellation.xsd">
                      <swCancellationType>BookedInError</swCancellationType>
                      <swModificationTradeDate>2012-01-24</swModificationTradeDate>
                      <swModificationEffectiveDate>2012-01-24</swModificationEffectiveDate>
                  </cancellation>"""

    @gen_curried_tests(trade=rates_trades)
    def testDealerAPI_Cancel_BasicProcess(self, trade):
        """
        MWTestName = DS_A2A_Cancellations_basic_affirm
        MWTestProcess = Exported\Dealsink\DealSink_Cancellation1.txt
        """
        self.log.info(self)
        #FIXME: Add in cancellation Fee
        self.sender.defaultLE, self.receiver.defaultLE = self.les['senderLE'], self.les['receiverLE']
        self.receiver.pd = PrivateData(swTradingBookId='Book1').toxml()
        deal = CompleteDirectDeal(self.sender, self.receiver, trade)
        self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Sent'})
        self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})
        self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
        self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'PickedUp'})
        self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})
        self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
        # Perform cancellation
        deal = CompleteCancellation(self.sender, self.receiver, deal['sender'], self._getCancellationXmlNoFee())
        self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'Cancelled', 'newStateStr': 'Sent'})
        self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'Cancelled', 'newStateStr': 'Done'})
        self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'Cancelled', 'newStateStr': 'Released'})
        self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'Cancelled', 'newStateStr': 'PickedUp'})
        self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'Cancelled', 'newStateStr': 'Done'})
        self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'Cancelled', 'newStateStr': 'Released'})
        # Checks
        swml = self.sender.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
        self.assertEqual('BookedInError', GetValue(swml, "swCancellationType"))
        self.log.info('%s --> %s' % (trade, deal['dealId']))

    @gen_curried_tests(trade=rates_trades)
    def testDealerAPI_Cancel_AWithdrawsAfterPickup(self, trade):
        """
        MWTestName = DS_A2A_Cancellations_trf_before_pickup
        MWTestProcess = Exported\Dealsink\DealSink_Cancellation2.txt
        """
        self.log.info(self)
        #FIXME: Add in cancellation Fee
        self.sender.defaultLE, self.receiver.defaultLE = self.les['senderLE'], self.les['receiverLE']
        self.sender.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiver.pd = PrivateData(swTradingBookId='Book1').toxml()
        deal = CompleteDirectDeal(self.sender, self.receiver, trade)
        self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Sent'})
        self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})
        self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
        self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'PickedUp'})
        self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})
        self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
        # Perform cancellation
        #FIXME; Seems CompleteCancellation does not support SubmitOnly!
        #deal = CompleteCancellation(self.sender, self.receiver, deal['sender'], self._getCancellationXmlNoFee(), submitOnly=True)
        deal['sender'] = self.sender.SubmitCancellation(deal['sender'], self._getCancellationXmlNoFee(), self.sender.pd, self.receiver, '')
        self.sender.waitFor({'dealId': deal['dealId'], 'contractState': 'Cancelled', 'newStateStr': 'Sent'})
        self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'Cancelled', 'newStateStr': 'Sent'})
        deal['receiver'] = self.receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'Cancelled', 'newStateStr': 'Pending'})['dvh']
        deal['receiver'] = self.receiver.DealPickup(deal['receiver'], self.receiver.pd)
        self.receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'Cancelled', 'newStateStr': 'PickedUp'})
        self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'Cancelled', 'newStateStr': 'PickedUp'})
        deal['sender'] = self.sender.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Pending'})['dvh']
        deal['sender'] = self.sender.DealWithdraw(deal['sender'])
        self.sender.waitFor({'dealId': deal['dealId'], 'contractState': 'Cancelled', 'newStateStr': 'Withdrawn'})
        self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'Cancelled', 'newStateStr': 'Withdrawn'})
        deal['receiver'] = self.receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'Cancelled', 'newStateStr': 'Cancelled'})['dvh']
        self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'Cancelled', 'newStateStr': 'Cancelled'})
        deal['receiver'] = self.receiver.DealAcknowledge(deal['receiver'])
        self.receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'Cancelled', 'newStateStr': 'CancelAcknowledged'})
        self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'Cancelled', 'newStateStr': 'CancelAcknowledged'})
        self.log.info('%s --> %s' % (trade, deal['dealId']))

    @gen_curried_tests(trade=rates_trades)
    def testDealerAPI_Cancel_BReject(self, trade):
        """
        MWTestName = DS_A2A_Cancellations_trf_revision
        MWTestProcess = Exported\Dealsink\DealSink_Cancellation3.txt
        """
        self.log.info(self)
        #FIXME: Add in cancellation Fee
        self.sender.defaultLE, self.receiver.defaultLE = self.les['senderLE'], self.les['receiverLE']
        self.sender.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiver.pd = PrivateData(swTradingBookId='Book1').toxml()
        deal = CompleteDirectDeal(self.sender, self.receiver, trade)
        self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Sent'})
        self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})
        self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
        self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'PickedUp'})
        self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})
        self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
        # Perform cancellation
        #FIXME; Seems CompleteCancellation does not support SubmitOnly!
        #deal = CompleteCancellation(self.sender, self.receiver, deal['sender'], self._getCancellationXmlNoFee(), submitOnly=True)
        deal['sender'] = self.sender.SubmitCancellation(deal['sender'], self._getCancellationXmlNoFee(), self.sender.pd, self.receiver, '')
        self.sender.waitFor({'dealId': deal['dealId'], 'contractState': 'Cancelled', 'newStateStr': 'Sent'})
        self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'Cancelled', 'newStateStr': 'Sent'})
        deal['receiver'] = self.receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'Cancelled', 'newStateStr': 'Pending'})['dvh']
        deal['receiver'] = self.receiver.DealReject(deal['receiver'], '')
        self.sender.waitFor({'dealId': deal['dealId'], 'contractState': 'Cancelled', 'newStateStr': 'Withdrawn'})
        self.sender.waitFor({'dealId': deal['dealId'], 'contractState': 'Cancelled', 'newStateStr': 'Cancelled'})
        self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'Cancelled', 'newStateStr': 'Cancelled'})
        self.log.info('%s --> %s' % (trade, deal['dealId']))

    @gen_curried_tests(trade=rates_trades)
    def testDealerAPI_Cancel_APullWithdraw(self, trade):
        """
        MWTestName = DS_A2A_Cancellations_pull_withdraw_prePickup
        MWTestProcess = Exported\Dealsink\DealSink_Cancellation4.txt
        """
        self.log.info(self)
        #FIXME: Add in cancellation Fee
        self.sender.defaultLE, self.receiver.defaultLE = self.les['senderLE'], self.les['receiverLE']
        self.sender.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiver.pd = PrivateData(swTradingBookId='Book1').toxml()
        deal = CompleteDirectDeal(self.sender, self.receiver, trade)
        self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Sent'})
        self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})
        self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
        self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'PickedUp'})
        self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})
        self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
        # Perform cancellation
        deal['sender'] = self.sender.SubmitCancellation(deal['sender'], self._getCancellationXmlNoFee(), self.sender.pd, self.receiver, '')
        self.sender.waitFor({'dealId': deal['dealId'], 'contractState': 'Cancelled', 'newStateStr': 'Sent'})
        self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'Cancelled', 'newStateStr': 'Sent'})
        self.receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'Cancelled', 'newStateStr': 'Pending'})
        deal['sender'] = self.sender.DealPull(deal['sender'])
        self.receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'Cancelled', 'newStateStr': 'Pending'})
        deal['sender'] = self.sender.DealWithdraw(deal['sender'])
        self.sender.waitFor({'dealId': deal['dealId'], 'contractState': 'Cancelled', 'newStateStr': 'Withdrawn'})
        self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'Cancelled', 'newStateStr': 'Withdrawn'})
        self.receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'Cancelled', 'newStateStr': 'Withdrawn'})
        self.log.info('%s --> %s' % (trade, deal['dealId']))

    @gen_curried_tests(trade=rates_trades)
    def testDealerAPI_Cancel_APullWithdrawAfterPickup(self, trade):
        """
        MWTestName = DS_A2A_Cancellations_pull_withdraw_postPickup
        MWTestProcess = Exported\Dealsink\DealSink_Cancellation5.txt
        """
        self.log.info(self)
        #FIXME: Add in cancellation Fee
        self.sender.defaultLE, self.receiver.defaultLE = self.les['senderLE'], self.les['receiverLE']
        self.sender.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiver.pd = PrivateData(swTradingBookId='Book1').toxml()
        deal = CompleteDirectDeal(self.sender, self.receiver, trade)
        self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Sent'})
        self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})
        self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
        self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'PickedUp'})
        self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})
        self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
        # Perform cancellation
        deal['sender'] = self.sender.SubmitCancellation(deal['sender'], self._getCancellationXmlNoFee(), self.sender.pd, self.receiver, '')
        self.sender.waitFor({'dealId': deal['dealId'], 'contractState': 'Cancelled', 'newStateStr': 'Sent'})
        self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'Cancelled', 'newStateStr': 'Sent'})
        deal['receiver'] = self.receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'Cancelled', 'newStateStr': 'Pending'})['dvh']
        deal['receiver'] = self.receiver.DealPickup(deal['receiver'], self.receiver.pd)
        self.receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'Cancelled', 'newStateStr': 'PickedUp'})
        self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'Cancelled', 'newStateStr': 'PickedUp'})
        deal['sender'] = self.sender.waitFor({'dealId': deal['dealId'], 'contractState': 'Cancelled', 'newStateStr': 'Pending'})['dvh']
        deal['sender'] = self.sender.DealPull(deal['sender'])
        deal['sender'] = self.sender.DealWithdraw(deal['sender'])
        self.sender.waitFor({'dealId': deal['dealId'], 'contractState': 'Cancelled', 'newStateStr': 'Withdrawn'})
        self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'Cancelled', 'newStateStr': 'Withdrawn'})
        self.receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'Cancelled', 'newStateStr': 'Cancelled'})
        self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'Cancelled', 'newStateStr': 'Cancelled'})
        self.log.info('%s --> %s' % (trade, deal['dealId']))

    @gen_curried_tests(trade=rates_trades)
    def testDealerAPI_Cancel_BTransferPostPickupAndPostAffirm(self, trade):
        """
        MWTestName = DS_A2A_Cancellations_pick_trf
        MWTestProcess = Exported\Dealsink\DealSink_Cancellation6.txt
        """
        self.log.info(self)
        #FIXME: Add in cancellation Fee
        self.sender.defaultLE, self.receiver.defaultLE = self.les['senderLE'], self.les['receiverLE']
        self.sender.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiver.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiverTransfer.pd = PrivateData(swTradingBookId='Book1').toxml()
        deal = CompleteDirectDeal(self.sender, self.receiver, trade)
        self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Sent'})
        self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})
        self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
        self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'PickedUp'})
        self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})
        self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
        # Perform cancellation
        deal['sender'] = self.sender.SubmitCancellation(deal['sender'], self._getCancellationXmlNoFee(), self.sender.pd, self.receiver, '')
        self.sender.waitFor({'dealId': deal['dealId'], 'contractState': 'Cancelled', 'newStateStr': 'Sent'})
        self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'Cancelled', 'newStateStr': 'Sent'})
        deal['receiver'] = self.receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'Cancelled', 'newStateStr': 'Pending'})['dvh']
        deal['receiver'] = self.receiver.DealPickup(deal['receiver'], self.receiver.pd)
        self.receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'Cancelled', 'newStateStr': 'PickedUp'})
        self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'Cancelled', 'newStateStr': 'PickedUp'})
        deal['receiver'] = self.receiver.DealTransfer(deal['receiver'], self.receiver.pd, self.receiverTransfer, 'Pickup this deal please')
        self.receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'Cancelled', 'newStateStr': 'Transferred'})
        self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'Cancelled', 'newStateStr': 'Transferred'})
        deal['receiverTransfer'] = self.receiverTransfer.waitFor({'dealId': deal['dealId'], 'contractState': 'Cancelled', 'newStateStr': 'Transferred'})['dvh']
        deal['receiverTransfer'] = self.receiverTransfer.DealPickup(deal['receiverTransfer'], self.receiverTransfer.pd)
        self.receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'Cancelled', 'newStateStr': 'TransferPickUp'})
        self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'Cancelled', 'newStateStr': 'TransferPickUp'})
        deal['receiverTransfer'] = self.receiverTransfer.DealAffirm(deal['receiverTransfer'], '', self.receiverTransfer.pd, '')
        self.sender.waitFor({'dealId': deal['dealId'], 'contractState': 'Cancelled', 'newStateStr': 'Pending'})
        self.sender.waitFor({'dealId': deal['dealId'], 'contractState': 'Cancelled', 'newStateStr': 'Done', 'newState': swig_pyapi.SWDS_AffirmedDeal})
        self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'Cancelled', 'newStateStr': 'Done'})
        self.receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'Cancelled', 'newStateStr': 'Done', 'newState': swig_pyapi.SWDS_DealUpdated})
        self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'Cancelled', 'newStateStr': 'Done'})
        deal['receiverTransfer'] = self.receiverTransfer.DealTransfer(deal['receiverTransfer'], self.receiverTransfer.pd, self.receiver, 'transfering this deal back to you')
        self.receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'Cancelled', 'newStateStr': 'Transferred'})
        self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'Cancelled', 'newStateStr': 'Transferred'})
        deal['receiver'] = self.receiver.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
        deal['receiver'] = self.receiver.DealPickup(deal['receiver'], self.receiver.pd)
        self.receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'Cancelled', 'newStateStr': 'TransferPickUp'})
        self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'Cancelled', 'newStateStr': 'TransferPickUp'})
        deal['receiver'] = self.receiver.DealRelease(deal['receiver'], self.receiver.pd)
        self.receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'Cancelled', 'newStateStr': 'Released'})
        self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'Cancelled', 'newStateStr': 'Released'})
        deal['sender'] = self.sender.waitFor({'dealId': deal['dealId'], 'contractState': 'Cancelled', 'newStateStr': 'Done'})['dvh']
        deal['sender'] = self.sender.DealRelease(deal['sender'], self.sender.pd)
        self.sender.waitFor({'dealId': deal['dealId'], 'contractState': 'Cancelled', 'newStateStr': 'Released'})
        self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'Cancelled', 'newStateStr': 'Released'})
        self.log.info('%s --> %s' % (trade, deal['dealId']))

    @gen_curried_tests(trade=rates_trades)
    def testDealerAPI_Cancel_BTransferPostPickupAWithdrawsPostPickup(self, trade):
        """
        MWTestName = DS_A2A_Cancellations_pick_trf_withdraw
        MWTestProcess = Exported\Dealsink\DealSink_Cancellation7.txt
        """
        self.log.info(self)
        #FIXME: Add in cancellation Fee
        self.sender.defaultLE, self.receiver.defaultLE = self.les['senderLE'], self.les['receiverLE']
        self.sender.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiver.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiverTransfer.pd = PrivateData(swTradingBookId='Book1').toxml()
        deal = CompleteDirectDeal(self.sender, self.receiver, trade)
        self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Sent'})
        self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})
        self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
        self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'PickedUp'})
        self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})
        self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
        # Perform cancellation
        deal['sender'] = self.sender.SubmitCancellation(deal['sender'], self._getCancellationXmlNoFee(), self.sender.pd, self.receiver, '')
        self.sender.waitFor({'dealId': deal['dealId'], 'contractState': 'Cancelled', 'newStateStr': 'Sent'})
        self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'Cancelled', 'newStateStr': 'Sent'})
        deal['receiver'] = self.receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'Cancelled', 'newStateStr': 'Pending'})['dvh']
        deal['receiver'] = self.receiver.DealPickup(deal['receiver'], self.receiver.pd)
        self.receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'Cancelled', 'newStateStr': 'PickedUp'})
        self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'Cancelled', 'newStateStr': 'PickedUp'})
        deal['receiver'] = self.receiver.DealTransfer(deal['receiver'], self.receiver.pd, self.receiverTransfer, 'Pickup this deal please')
        self.receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'Cancelled', 'newStateStr': 'Transferred'})
        deal['receiverTransfer'] = self.receiverTransfer.waitFor({'dealId': deal['dealId'], 'contractState': 'Cancelled', 'newStateStr': 'Transferred'})['dvh']
        deal['receiverTransfer'] = self.receiverTransfer.DealPickup(deal['receiverTransfer'], self.receiverTransfer.pd)
        deal['sender'] = self.sender.waitFor({'dealId': deal['dealId'], 'contractState': 'Cancelled', 'newStateStr': 'Pending'})['dvh']
        self.receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'Cancelled', 'newStateStr': 'TransferPickUp'})
        self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'Cancelled', 'newStateStr': 'Transferred'})
        deal['sender'] = self.sender.DealWithdraw(deal['sender'])
        deal['sender'] = self.sender.waitFor({'dealId': deal['dealId'], 'contractState': 'Cancelled', 'newStateStr': 'Withdrawn'})['dvh']
        self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'Cancelled', 'newStateStr': 'Withdrawn'})
        self.receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'Cancelled', 'newStateStr': 'Cancelled'})
        self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'Cancelled', 'newStateStr': 'Cancelled'})
        self.log.info('%s --> %s' % (trade, deal['dealId']))
            
if __name__ == "__main__":
    run_autotest()
