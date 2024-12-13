# A pyapi implementation of QTP Process Sheet: d:\Perforce\testing\MarkitWire_QTP\TestProcesses\DealSink_Processes.xls

from pyapi.util import *
from pyapi.swxml import GetValue
from pyapi.deal import CompleteDirectDeal, CompleteAmendment
from pyapi.mwxml.mwPrivateData import *
from auto_testbase import *
from auto_tradedata import *

class Test__DealerAPI_Amendments(AutoTestBase):
    """ These tests correspond to ALM tests root\QTPTests\00 RegressionTestsByStream\Rates\Dealsink\Dealsink_Rates
    """
    auto_community_id = 'SRT'
    users = {'sender':           'bankAdapi1_daamend',
             'sender2':          'bankAdapi2_daamend',
             'ds_sender':        'bankAds1_daamend',
             'receiver':         'bankBdapi1_daamend',
             'ds_receiver':      'bankBds1_daamend',
             'receiverTransfer': 'bankBdapi2_daamend'}
    les = {'senderLE':           'BKLEA1',
           'receiverLE':         'BKLEB1'}

    permissionFiles = [os.path.join(MARKITWIRE_QTP_PATH, 'TestPermissions', 'Regression', 'pyapi', 'DealerAPI_Amendments_PartSetup.txt'),]
    permissionDelay = 30

    rates_trades = getattr(TradeFiles, 'rates_swdml')

    amendments = {'SingleCurrencyInterestRateSwap': {'//fpml:fixedRateSchedule/fpml:initialValue': 0.0156},
                  'OIS' :                           {'//fpml:fixedRateSchedule/fpml:initialValue': 0.02262},
                  'Single Currency Basis Swap':     {'//fpml:swapStream[1]//fpml:notionalStepSchedule/fpml:initialValue': 120000001,
                                                     '//fpml:swapStream[2]//fpml:notionalStepSchedule/fpml:initialValue': 120000001},
                  'CapFloor':                       {'//fpml:notionalStepSchedule/fpml:initialValue': 120000001},
                  'Swaption':                       {'//fpml:fixedRateSchedule/fpml:initialValue': 0.0156},
                  'FRA':                            {'//fpml:notional/fpml:amount': 1999999999.99}}

    @gen_curried_tests(trade=rates_trades)
    def testDealerAPI_Biamend_Test1(self, trade):
        """
        MWTestName = DS_A2A_Sender_BiAmend_Affirm
        MWTestProcess = Exported\Dealsink\API2API_DealSink_BiAmend_01.txt
        """
        self.log.info(self)
        self.sender.defaultLE, self.receiver.defaultLE = self.les['senderLE'], self.les['receiverLE']
        self.receiver.pd = PrivateData(swTradingBookId='Book1').toxml()
        deal = CompleteDirectDeal(self.sender, self.receiver, trade)
        self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Sent'})
        self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})
        self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
        self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'PickedUp'})
        self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})
        self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
        # Perform biamendment
        swml = self.sender.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
        amendArgs = self.amendments[GetValue(swml, '//swml:swProductType')]
        deal = CompleteAmendment(self.sender, self.receiver, deal['sender'], trade, override=amendArgs)
        self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'Amended', 'newStateStr': 'Sent'})
        self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'Amended', 'newStateStr': 'Done'})
        self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'Amended', 'newStateStr': 'Released'})
        self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'Amended', 'newStateStr': 'PickedUp'})
        self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'Amended', 'newStateStr': 'Done'})
        self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'Amended', 'newStateStr': 'Released'})
        # Checks
        swml = self.sender.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
        self.assertEqual(GetValue(swml, '//swml:swTradeStatus'), "Amended")
        # FIXME: Check amendments XPaths and values
        self.log.info('%s --> %s' % (trade, deal['dealId']))

    @gen_curried_tests(trade=rates_trades)
    def testDealerAPI_Biamend_AWithdrawAfterBPickup(self, trade):
        """
        MWTestName = DS_A2A_Sender_BiAmend_Affirm
        MWTestProcess = Exported\Dealsink\API2API_DealSink_BiAmend_02.txt
        """
        self.log.info(self)
        self.sender.defaultLE, self.receiver.defaultLE = self.les['senderLE'], self.les['receiverLE']
        self.receiver.pd = PrivateData(swTradingBookId='Book1').toxml()
        deal = CompleteDirectDeal(self.sender, self.receiver, trade)
        self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Sent'})
        self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})
        self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
        self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'PickedUp'})
        self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})
        self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
        # Perform biamendment
        swml = self.sender.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
        amendArgs = self.amendments[GetValue(swml, '//swml:swProductType')]
        deal = CompleteAmendment(self.sender, self.receiver, deal['sender'], trade, submitOnly=True, override=amendArgs)
        self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'Amended', 'newStateStr': 'Sent'})
        deal['receiver'] = self.receiver.DealPickup(deal['receiver'], self.receiver.pd)
        self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'Amended', 'newStateStr': 'PickedUp'})
        deal['sender'] = self.sender.waitFor({'dealId': deal['dealId'], 'newState': swig_pyapi.SWDS_AwaitingCptyAction})['dvh']
        deal['sender'] = self.sender.DealWithdraw(deal['sender'])
        deal['receiver'] = self.receiver.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Cancelled'})['dvh']
        deal['receiver'] = self.receiver.DealAcknowledge(deal['receiver'])
        self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'Amended', 'newStateStr': 'Withdrawn'})
        self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'Amended', 'newStateStr': 'Cancelled'})

        # Checks
        swml = self.sender.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
        self.assertEqual(GetValue(swml, '//swml:swTradeStatus'), "Amended")
        # FIXME: Check amendments XPaths and values
        self.log.info('%s --> %s' % (trade, deal['dealId']))

    @gen_curried_tests(trade=rates_trades)
    def testDealerAPI_Biamend_BReject(self, trade):
        """
        MWTestName = DS_A2A_Sender_BiAmend_Affirm
        MWTestProcess = Exported\Dealsink\API2API_DealSink_BiAmend_03.txt
        """
        self.log.info(self)
        self.sender.defaultLE, self.receiver.defaultLE = self.les['senderLE'], self.les['receiverLE']
        self.receiver.pd = PrivateData(swTradingBookId='Book1').toxml()
        deal = CompleteDirectDeal(self.sender, self.receiver, trade)
        self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Sent'})
        self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})
        self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
        self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'PickedUp'})
        self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})
        self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
        # Perform biamendment
        swml = self.sender.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
        amendArgs = self.amendments[GetValue(swml, '//swml:swProductType')]
        deal = CompleteAmendment(self.sender, self.receiver, deal['sender'], trade, submitOnly=True, override=amendArgs)
        self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'Amended', 'newStateStr': 'Sent'})
        deal['receiver'] = self.receiver.DealReject(deal['receiver'], 'Rejected')
        self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'Amended', 'newStateStr': 'Cancelled'})
        deal['sender'] = self.sender.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Cancelled'})['dvh']
        deal['sender'] = self.sender.DealAcknowledge(deal['sender'])
        self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'Amended', 'newStateStr': 'CancelAcknowledged'})

        # Checks
        swml = self.sender.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
        self.assertEqual(GetValue(swml, '//swml:swTradeStatus'), "Amended")
        # FIXME: Check amendments XPaths and values
        self.log.info('%s --> %s' % (trade, deal['dealId']))

    @gen_curried_tests(trade=rates_trades)
    def testDealerAPI_Biamend_APullWithdraw(self, trade):
        """
        MWTestName = DS_A2A_Sender_BiAmend_Affirm
        MWTestProcess = Exported\Dealsink\API2API_DealSink_BiAmend_04.txt
        """
        self.log.info(self)
        self.sender.defaultLE, self.receiver.defaultLE = self.les['senderLE'], self.les['receiverLE']
        self.receiver.pd = PrivateData(swTradingBookId='Book1').toxml()
        deal = CompleteDirectDeal(self.sender, self.receiver, trade)
        self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Sent'})
        self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})
        self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
        self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'PickedUp'})
        self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})
        self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
        # Perform biamendment
        swml = self.sender.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
        amendArgs = self.amendments[GetValue(swml, '//swml:swProductType')]
        deal = CompleteAmendment(self.sender, self.receiver, deal['sender'], trade, submitOnly=True, override=amendArgs)
        self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'Amended', 'newStateStr': 'Sent'})
        deal['sender'] = self.sender.DealPull(deal['sender'])
        deal['sender'] = self.sender.DealWithdraw(deal['sender'])
        self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'Amended', 'newStateStr': 'Withdrawn'})
        deal['receiver'] = self.receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'Amended', 'newStateStr': 'Withdrawn'})['dvh']

        # Checks
        swml = self.sender.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
        self.assertEqual(GetValue(swml, '//swml:swTradeStatus'), "Amended")
        # FIXME: Check amendments XPaths and values
        self.log.info('%s --> %s' % (trade, deal['dealId']))

    @gen_curried_tests(trade=rates_trades)
    def testDealerAPI_Biamend_BPickupWithdraw(self, trade):
        """
        MWTestName = D2E_Test5
        MWTestProcess = Exported\Dealsink\D2E_Test5.txt
        """
        self.log.info(self)
        self.sender.defaultLE, self.receiver.defaultLE = self.les['senderLE'], self.les['receiverLE']
        self.receiver.pd = PrivateData(swTradingBookId='Book1').toxml()
        deal = CompleteDirectDeal(self.sender, self.receiver, trade)
        self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Sent'})
        self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})
        self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
        self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'PickedUp'})
        self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})
        self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
        # Perform biamendment
        swml = self.sender.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
        amendArgs = self.amendments[GetValue(swml, '//swml:swProductType')]
        deal = CompleteAmendment(self.sender, self.receiver, deal['sender'], trade, submitOnly=True, override=amendArgs)
        self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'Amended', 'newStateStr': 'Sent'})
        deal['receiver'] = self.receiver.DealPickup(deal['receiver'], self.receiver.pd)
        self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'Amended', 'newStateStr': 'PickedUp'})
        deal['receiver'] = self.receiver.DealWithdraw(deal['receiver'])
        self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'Amended', 'newStateStr': 'Withdrawn'})
        deal['sender'] = self.sender.waitFor({'dealId': deal['dealId'], 'contractState': 'Amended', 'newStateStr': 'Cancelled'})['dvh']
        deal['sender'] = self.sender.DealAcknowledge(deal['sender'])
        self.sender.waitFor({'dealId': deal['dealId'], 'contractState': 'Amended', 'newStateStr': 'CancelAcknowledged'})

        # FIXME: Check amendments XPaths and values
        self.log.info('%s --> %s' % (trade, deal['dealId']))

    @gen_curried_tests(trade=rates_trades)
    def testDealerAPI_Biamend_APullWithdrawAfterBPickup(self, trade):
        """
        MWTestName = DS_A2A_Sender_BiAmend_Affirm
        MWTestProcess = Exported\Dealsink\API2API_DealSink_BiAmend_05.txt
        """
        self.log.info(self)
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
        # Perform biamendment
        swml = self.sender.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
        amendArgs = self.amendments[GetValue(swml, '//swml:swProductType')]
        deal = CompleteAmendment(self.sender, self.receiver, deal['sender'], trade, submitOnly=True, override=amendArgs)
        self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'Amended', 'newStateStr': 'Sent'})
        deal['receiver'] = self.receiver.DealPickup(deal['receiver'], self.receiver.pd)
        self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'Amended', 'newStateStr': 'PickedUp'})
        deal['sender'] = self.sender.waitFor({'dealId': deal['dealId'], 'contractState': 'Amended', 'newState': swig_pyapi.SWDS_AwaitingCptyAction})['dvh']
        deal['sender'] = self.sender.DealPull(deal['sender'])
        deal['sender'] = self.sender.DealWithdraw(deal['sender'])
        self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'Amended', 'newStateStr': 'Withdrawn'})
        self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'Amended', 'newStateStr': 'Cancelled'})
        deal['receiver'] = self.receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'Amended', 'newStateStr': 'Cancelled'})['dvh']
        deal['receiver'] = self.receiver.DealAcknowledge(deal['receiver'])
        self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'Amended', 'newStateStr': 'CancelAcknowledged'})

        # Checks
        swml = self.sender.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
        self.assertEqual(GetValue(swml, '//swml:swTradeStatus'), "Amended")
        # FIXME: Check amendments XPaths and values
        self.log.info('%s --> %s' % (trade, deal['dealId']))

    @gen_curried_tests(trade=rates_trades)
    def testDealerAPI_Biamend_BTransfersPostPickupAndPostAffirm(self, trade):
        """
        MWTestName = 
        MWTestProcess = Exported\Dealsink\API2API_DealSink_BiAmend_06.txt
        """
        self.log.info(self)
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
        # Perform biamendment
        swml = self.sender.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
        amendArgs = self.amendments[GetValue(swml, '//swml:swProductType')]
        deal = CompleteAmendment(self.sender, self.receiver, deal['sender'], trade, submitOnly=True, override=amendArgs)
        deal['ds_sender'] = self.ds_sender.waitFor({'dealId':deal['dealId'], 'contractState': 'Amended', 'newStateStr': 'Sent'})['dvh']
        deal['receiver'] = self.receiver.DealPickup(deal['receiver'], self.receiver.pd)
        deal['ds_receiver'] = self.ds_receiver.waitFor({'dealId':deal['dealId'], 'contractState': 'Amended', 'newStateStr': 'PickedUp'})['dvh']
        deal['receiver'] = self.receiver.DealTransfer(deal['receiver'], self.receiver.pd, self.receiverTransfer, 'Please take this deal')
        deal['ds_receiver'] = self.ds_receiver.waitFor({'dealId':deal['dealId'], 'contractState': 'Amended', 'newStateStr': 'Transferred'})['dvh']
        deal['receiverTransfer'] = self.receiverTransfer.waitFor({'dealId':deal['dealId'], 'contractState': 'Amended', 'newStateStr': 'Transferred'})['dvh']
        deal['receiverTransfer'] = self.receiverTransfer.DealPickup(deal['receiverTransfer'], self.receiverTransfer.pd)
        deal['ds_receiver'] = self.ds_receiver.waitFor({'dealId':deal['dealId'], 'contractState': 'Amended', 'newStateStr': 'TransferPickUp'})['dvh']
        deal['receiverTransfer'] = self.receiverTransfer.DealAffirm(deal['receiverTransfer'], '', self.receiverTransfer.pd, 'pyapi affirm')
        deal['ds_receiver'] = self.ds_receiver.waitFor({'dealId':deal['dealId'], 'contractState': 'Amended', 'newStateStr': 'Done'})['dvh']
        deal['ds_sender'] = self.ds_sender.waitFor({'dealId':deal['dealId'], 'contractState': 'Amended', 'newStateStr': 'Done'})['dvh']
        deal['receiverTransfer'] = self.receiverTransfer.DealTransfer(deal['receiverTransfer'], self.receiver.pd, self.receiver, 'Please take this deal')
        deal['ds_receiver'] = self.ds_receiver.waitFor({'dealId':deal['dealId'], 'contractState': 'Amended', 'newStateStr': 'Transferred'})['dvh']
        deal['receiver'] = self.receiver.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
        deal['receiver'] = self.receiver.DealPickup(deal['receiver'], self.receiver.pd)
        deal['ds_receiver'] = self.ds_receiver.waitFor({'dealId':deal['dealId'], 'contractState': 'Amended', 'newStateStr': 'TransferPickUp'})['dvh']
        deal['receiver'] = self.receiver.DealRelease(deal['receiver'], self.receiver.pd)
        deal['ds_receiver'] = self.ds_receiver.waitFor({'dealId':deal['dealId'], 'contractState': 'Amended', 'newStateStr': 'Released'})['dvh']
        deal['sender'] = self.sender.waitFor({'dealId':deal['dealId'], 'contractState': 'Amended', 'newStateStr': 'Done'})['dvh']
        deal['sender'] = self.sender.DealRelease(deal['sender'], self.sender.pd)
        deal['ds_sender'] = self.ds_sender.waitFor({'dealId':deal['dealId'], 'contractState': 'Amended', 'newStateStr': 'Released'})['dvh']
        self.log.info('%s --> %s' % (trade, deal['dealId']))

    @gen_curried_tests(trade=rates_trades)
    def testDealerAPI_Biamend_BTransfersPostPickupAWithdraws(self, trade):
        """
        MWTestName = 
        MWTestProcess = Exported\Dealsink\API2API_DealSink_BiAmend_07.txt
        """
        self.log.info(self)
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
        # Perform biamendment
        swml = self.sender.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
        amendArgs = self.amendments[GetValue(swml, '//swml:swProductType')]
        deal = CompleteAmendment(self.sender, self.receiver, deal['sender'], trade, submitOnly=True, override=amendArgs)
        deal['ds_sender'] = self.ds_sender.waitFor({'dealId':deal['dealId'], 'contractState': 'Amended', 'newStateStr': 'Sent'})['dvh']
        deal['receiver'] = self.receiver.DealPickup(deal['receiver'], self.receiver.pd)
        deal['ds_receiver'] = self.ds_receiver.waitFor({'dealId':deal['dealId'], 'contractState': 'Amended', 'newStateStr': 'PickedUp'})['dvh']
        deal['receiver'] = self.receiver.DealTransfer(deal['receiver'], self.receiver.pd, self.receiverTransfer, 'Please take this deal')
        deal['ds_receiver'] = self.ds_receiver.waitFor({'dealId':deal['dealId'], 'contractState': 'Amended', 'newStateStr': 'Transferred'})['dvh']
        deal['receiverTransfer'] = self.receiverTransfer.waitFor({'dealId':deal['dealId'], 'contractState': 'Amended', 'newStateStr': 'Transferred'})['dvh']
        deal['receiverTransfer'] = self.receiverTransfer.DealPickup(deal['receiverTransfer'], self.receiverTransfer.pd)
        deal['ds_receiver'] = self.ds_receiver.waitFor({'dealId':deal['dealId'], 'contractState': 'Amended', 'newStateStr': 'TransferPickUp'})['dvh']
        deal['sender'] = self.sender.waitFor({'dealId':deal['dealId'], 'contractState': 'Amended', 'newStateStr': 'Pending'})['dvh']
        deal['sender'] = self.sender.DealWithdraw(deal['sender'])
        deal['ds_sender'] = self.ds_sender.waitFor({'dealId':deal['dealId'], 'contractState': 'Amended', 'newStateStr': 'Withdrawn'})['dvh']
        deal['ds_receiver'] = self.ds_receiver.waitFor({'dealId':deal['dealId'], 'contractState': 'Amended', 'newStateStr': 'Cancelled'})['dvh']
        self.log.info('%s --> %s' % (trade, deal['dealId']))
            
if __name__ == "__main__":
    run_autotest()
