# A pyapi implementation of QTP Process Sheet: d:\Perforce\testing\MarkitWire_QTP\TestProcesses\DealSink_Processes.xls

import __builtin__
from pyapi.util import *
from datetime import date, timedelta
import calendar
from pyapi.swxml import SetValue, GetValue, Parse
from pyapi.deal import CompleteDirectDeal, CompleteAmendment
from pyapi.mwxml.mwPrivateData import *
from pyapi.mwxml.mwSinkQuery import *
from pyapi.mwxml.mwSinkUpdate import *

class Test__DealerAPI_Amendments(PyAPITestCase):
    """ These tests correspond to ALM tests root\QTPTests\00 RegressionTestsByStream\Rates\Dealsink\Dealsink_Rates
    """
    users = {'sender':           'SRTbankAdapi1_daamend',
             'ds_sender':        'SRTbankAds1_daamend',
             'receiver':         'SRTbankBdapi1_daamend',
             'ds_receiver':      'SRTbankBds1_daamend',
             'receiverTransfer': 'SRTbankBdapi2_daamend'}

    print '\nTest__DealerAPI_Amendments'
    try:
        trades = __builtin__.test_trades
    except AttributeError, e:
        print 'WARNING: Using local trade data file'
        trades = ('{{M:\MarkitWire_QTP\TradeData\SWDML\OIS\01_30_18119_Regression.xml.swdml.xml}}',)

    amendments = {'SingleCurrencyInterestRateSwap': {'//fpml:fixedRateSchedule/fpml:initialValue': 0.0156},
                  'OIS' :                           {'//fpml:fixedRateSchedule/fpml:initialValue': 0.02262},
                  'Single Currency Basis Swap':     {'//fpml:swapStream[1]//fpml:notionalStepSchedule/fpml:initialValue': 120000001,
                                                     '//fpml:swapStream[2]//fpml:notionalStepSchedule/fpml:initialValue': 120000001},
                  'CapFloor':                       {'//fpml:notionalStepSchedule/fpml:initialValue': 120000001},
                  'Swaption':                       {'//fpml:fixedRateSchedule/fpml:initialValue': 0.0156},
                  'FRA':                            {'//fpml:notional/fpml:amount': 1999999999.99}}
    
    def testDealerAPI_Biamend_Test1(self):
        """
        MWTestName = DS_A2A_Sender_BiAmend_Affirm
        MWTestProcess = Exported\Dealsink\API2API_DealSink_BiAmend_01.txt
        """
        print "\ntestDealerAPI_Biamend_Test1"
        for trade in self.trades:
            self.sender.defaultLE, self.receiver.defaultLE = 'SRTBKLEA1', 'SRTBKLEB1'
            self.receiver.pd = PrivateData(swTradingBookId='Book1').toxml()
            deal = CompleteDirectDeal(self.sender, self.receiver, trade)[0]
            self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Sent'})
            self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})
            self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
            self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'PickedUp'})
            self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})
            self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
            # Perform biamendment
            swml = self.sender.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
            amendArgs = self.amendments[GetValue(swml, '//swml:swProductType')]
            deal = CompleteAmendment(self.sender, self.receiver, deal['sender'], trade, override=amendArgs)[0]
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
            print trade, '-->', deal['dealId']
            
    def testDealerAPI_Biamend_AWithdrawAfterBPickup(self):
        """
        MWTestName = DS_A2A_Sender_BiAmend_Affirm
        MWTestProcess = Exported\Dealsink\API2API_DealSink_BiAmend_02.txt
        """
        print "\ntestDealerAPI_Biamend_AWithdrawAfterBPickup"
        for trade in self.trades:
            self.sender.defaultLE, self.receiver.defaultLE = 'SRTBKLEA1', 'SRTBKLEB1'
            self.receiver.pd = PrivateData(swTradingBookId='Book1').toxml()
            deal = CompleteDirectDeal(self.sender, self.receiver, trade)[0]
            self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Sent'})
            self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})
            self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
            self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'PickedUp'})
            self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})
            self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
            # Perform biamendment
            swml = self.sender.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
            amendArgs = self.amendments[GetValue(swml, '//swml:swProductType')]
            deal = CompleteAmendment(self.sender, self.receiver, deal['sender'], trade, submitOnly=True, override=amendArgs)[0]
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
            print trade, '-->', deal['dealId']
            
    def testDealerAPI_Biamend_BReject(self):
        """
        MWTestName = DS_A2A_Sender_BiAmend_Affirm
        MWTestProcess = Exported\Dealsink\API2API_DealSink_BiAmend_03.txt
        """
        print "\ntestDealerAPI_Biamend_BReject"
        for trade in self.trades:
            self.sender.defaultLE, self.receiver.defaultLE = 'SRTBKLEA1', 'SRTBKLEB1'
            self.receiver.pd = PrivateData(swTradingBookId='Book1').toxml()
            deal = CompleteDirectDeal(self.sender, self.receiver, trade)[0]
            self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Sent'})
            self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})
            self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
            self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'PickedUp'})
            self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})
            self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
            # Perform biamendment
            swml = self.sender.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
            amendArgs = self.amendments[GetValue(swml, '//swml:swProductType')]
            deal = CompleteAmendment(self.sender, self.receiver, deal['sender'], trade, submitOnly=True, override=amendArgs)[0]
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
            print trade, '-->', deal['dealId']
            
    def testDealerAPI_Biamend_APullWithdraw(self):
        """
        MWTestName = DS_A2A_Sender_BiAmend_Affirm
        MWTestProcess = Exported\Dealsink\API2API_DealSink_BiAmend_04.txt
        """
        print "\ntestDealerAPI_Biamend_APullWithdraw"
        for trade in self.trades:
            self.sender.defaultLE, self.receiver.defaultLE = 'SRTBKLEA1', 'SRTBKLEB1'
            self.receiver.pd = PrivateData(swTradingBookId='Book1').toxml()
            deal = CompleteDirectDeal(self.sender, self.receiver, trade)[0]
            self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Sent'})
            self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})
            self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
            self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'PickedUp'})
            self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})
            self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
            # Perform biamendment
            swml = self.sender.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
            amendArgs = self.amendments[GetValue(swml, '//swml:swProductType')]
            deal = CompleteAmendment(self.sender, self.receiver, deal['sender'], trade, submitOnly=True, override=amendArgs)[0]
            self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'Amended', 'newStateStr': 'Sent'})
            deal['sender'] = self.sender.DealPull(deal['sender'])
            deal['sender'] = self.sender.DealWithdraw(deal['sender'])
            self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'Amended', 'newStateStr': 'Withdrawn'})
            deal['receiver'] = self.receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'Amended', 'newStateStr': 'Withdrawn'})['dvh']
            
            # Checks
            swml = self.sender.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
            self.assertEqual(GetValue(swml, '//swml:swTradeStatus'), "Amended")
            # FIXME: Check amendments XPaths and values
            print trade, '-->', deal['dealId']

    def testDealerAPI_Biamend_BPickupWithdraw(self):
        """
        MWTestName = D2E_Test5
        MWTestProcess = Exported\Dealsink\D2E_Test5.txt
        """
        print "\ntestDealerAPI_Biamend_BPickupWithdraw"
        for trade in self.trades:
            self.sender.defaultLE, self.receiver.defaultLE = 'SRTBKLEA1', 'SRTBKLEB1'
            self.receiver.pd = PrivateData(swTradingBookId='Book1').toxml()
            deal = CompleteDirectDeal(self.sender, self.receiver, trade)[0]
            self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Sent'})
            self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})
            self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
            self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'PickedUp'})
            self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})
            self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
            # Perform biamendment
            swml = self.sender.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
            amendArgs = self.amendments[GetValue(swml, '//swml:swProductType')]
            deal = CompleteAmendment(self.sender, self.receiver, deal['sender'], trade, submitOnly=True, override=amendArgs)[0]
            self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'Amended', 'newStateStr': 'Sent'})
            deal['receiver'] = self.receiver.DealPickup(deal['receiver'], self.receiver.pd)
            self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'Amended', 'newStateStr': 'PickedUp'})
            deal['receiver'] = self.receiver.DealWithdraw(deal['receiver'])
            self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'Amended', 'newStateStr': 'Withdrawn'})
            deal['sender'] = self.sender.waitFor({'dealId': deal['dealId'], 'contractState': 'Amended', 'newStateStr': 'Cancelled'})['dvh']
            deal['sender'] = self.sender.DealAcknowledge(deal['sender'])
            self.sender.waitFor({'dealId': deal['dealId'], 'contractState': 'Amended', 'newStateStr': 'CancelAcknowledged'})
            
            # FIXME: Check amendments XPaths and values
            print trade, '-->', deal['dealId']
            
    def testDealerAPI_Biamend_APullWithdrawAfterBPickup(self):
        """
        MWTestName = DS_A2A_Sender_BiAmend_Affirm
        MWTestProcess = Exported\Dealsink\API2API_DealSink_BiAmend_05.txt
        """
        print "\ntestDealerAPI_Biamend_APullWithdrawAfterBPickup"
        for trade in self.trades:
            self.sender.defaultLE, self.receiver.defaultLE = 'SRTBKLEA1', 'SRTBKLEB1'
            self.sender.pd = PrivateData(swTradingBookId='Book1').toxml()
            self.receiver.pd = PrivateData(swTradingBookId='Book1').toxml()
            deal = CompleteDirectDeal(self.sender, self.receiver, trade)[0]
            self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Sent'})
            self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})
            self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
            self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'PickedUp'})
            self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})
            self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
            # Perform biamendment
            swml = self.sender.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
            amendArgs = self.amendments[GetValue(swml, '//swml:swProductType')]
            deal = CompleteAmendment(self.sender, self.receiver, deal['sender'], trade, submitOnly=True, override=amendArgs)[0]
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
            print trade, '-->', deal['dealId']
            
    def testDealerAPI_Biamend_BTransfersPostPickupAndPostAffirm(self):
        """
        MWTestName = 
        MWTestProcess = Exported\Dealsink\API2API_DealSink_BiAmend_06.txt
        """
        print "\ntestDealerAPI_Biamend_BTransfersPostPickupAndPostAffirm"
        for trade in self.trades:
            self.sender.defaultLE, self.receiver.defaultLE = 'SRTBKLEA1', 'SRTBKLEB1'
            self.sender.pd = PrivateData(swTradingBookId='Book1').toxml()
            self.receiver.pd = PrivateData(swTradingBookId='Book1').toxml()
            self.receiverTransfer.pd = PrivateData(swTradingBookId='Book1').toxml()
            deal = CompleteDirectDeal(self.sender, self.receiver, trade)[0]
            self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Sent'})
            self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})
            self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
            self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'PickedUp'})
            self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})
            self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
            # Perform biamendment
            swml = self.sender.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
            amendArgs = self.amendments[GetValue(swml, '//swml:swProductType')]
            deal = CompleteAmendment(self.sender, self.receiver, deal['sender'], trade, submitOnly=True, override=amendArgs)[0]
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
            print trade, '-->', deal['dealId']
            
    def testDealerAPI_Biamend_BTransfersPostPickupAWithdraws(self):
        """
        MWTestName = 
        MWTestProcess = Exported\Dealsink\API2API_DealSink_BiAmend_07.txt
        """
        print "\ntestDealerAPI_Biamend_BTransfersPostPickupAWithdraws"
        for trade in self.trades:
            self.sender.defaultLE, self.receiver.defaultLE = 'SRTBKLEA1', 'SRTBKLEB1'
            self.sender.pd = PrivateData(swTradingBookId='Book1').toxml()
            self.receiver.pd = PrivateData(swTradingBookId='Book1').toxml()
            self.receiverTransfer.pd = PrivateData(swTradingBookId='Book1').toxml()
            deal = CompleteDirectDeal(self.sender, self.receiver, trade)[0]
            self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Sent'})
            self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})
            self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
            self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'PickedUp'})
            self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})
            self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
            # Perform biamendment
            swml = self.sender.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
            amendArgs = self.amendments[GetValue(swml, '//swml:swProductType')]
            deal = CompleteAmendment(self.sender, self.receiver, deal['sender'], trade, submitOnly=True, override=amendArgs)[0]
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
            print trade, '-->', deal['dealId']
            
if __name__ == "__main__":
    main_test()
