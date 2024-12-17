# A pyapi implementation of QTP Process Sheet: d:\Perforce\testing\MarkitWire_QTP\TestProcesses\DealSink_Uniamends.xls

# In Development

import __builtin__
from pyapi.util import *
from datetime import date, timedelta
import calendar
from pyapi.swxml import SetValue, GetValue, Parse, GetRecipientXml
from pyapi.deal import CompleteDirectDeal, CompleteCancellation
from pyapi.mwxml.mwPrivateData import *
from pyapi.mwxml.mwSinkQuery import *
from pyapi.mwxml.mwSinkUpdate import *

class Test__DealSink_Uniamendments(PyAPITestCase):
    """ These tests correspond to ALM tests root\QTPTests\00 RegressionTestsByStream\Rates\Dealsink\Dealsink_Rates
    """
    users = {'sender':              'SRTbankAdapi1_dsuniamend',
             'ds_sender':           'SRTbankAds1_dsuniamend',
             'ds_sender_nouniperm': 'SRTbankAds2_dsuniamend',
             'receiver':            'SRTbankBdapi1_dsuniamend',
             'ds_receiver':         'SRTbankBds1_dsuniamend',
             'receiverTransfer':    'SRTbankBdapi2_dsuniamend'}

    print '\nTest__DealSink_Uniamendments'
    try:
        trades = __builtin__.test_trades
        clearingElig_trades = __builtin__.clearingElig_trades
    except AttributeError, e:
        print 'WARNING: Using local trade data file'
        trades = ('{{M:\MarkitWire_QTP\TradeData\SWDML\OIS\01_30_18119_Regression.xml.swdml.xml}}',)
        clearingElig_trades = ('{{M:\MarkitWire_QTP\TradeData\SWDML\ClearingEligibilityRules\LCH\Positive\LCH_IRS_GBP.xml}}',)

    amendments = {'SingleCurrencyInterestRateSwap': {'//fpml:fixedRateSchedule/fpml:initialValue': 0.0156},
                  'OIS' :                           {'//fpml:fixedRateSchedule/fpml:initialValue': 0.02262},
                  'Single Currency Basis Swap':     {'//fpml:swapStream[1]//fpml:notionalStepSchedule/fpml:initialValue': 120000001,
                                                     '//fpml:swapStream[2]//fpml:notionalStepSchedule/fpml:initialValue': 120000001},
                  'CapFloor':                       {'//fpml:notionalStepSchedule/fpml:initialValue': 120000001},
                  'Swaption':                       {'//fpml:fixedRateSchedule/fpml:initialValue': 0.0156},
                  'FRA':                            {'//fpml:notional/fpml:amount': 1999999999.99}}

    def testDealSink_Uniamend_BMultiUniamendsPostTransfer(self):
        """
        MWTestName = DS_A2A_Uniamend_pick_trf
        MWTestProcess = Exported\Dealsink\DealSinkUniamend01.txt
        """
        print "\ntestDealSink_Uniamend_BMultiUniamendsPostTransfer"
        for trade in self.trades:
            salesCredit = '40000'
            privTradeId = 'TEST12'
            self.sender.defaultLE, self.receiver.defaultLE = 'SRTBKLEA1', 'SRTBKLEB1'
            self.sender.pd = PrivateData(swTradingBookId='Book1').toxml()
            self.receiver.pd = PrivateData(swTradingBookId='Book1').toxml()
            self.receiverTransfer.pd = PrivateData(swTradingBookId='Book1').toxml()
            deal = CompleteDirectDeal(self.sender, self.receiver, trade, submitOnly=True)[0]
            self.sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Sent'})
            self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Sent'})
            deal['receiver'] = self.receiver.DealPickup(deal['receiver'], self.receiver.pd)
            self.receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'PickedUp'})
            self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'PickedUp'})
            self.sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Pending'})
            deal['receiver'] = self.receiver.DealTransfer(deal['receiver'], self.receiver.pd, self.receiverTransfer, 'Pickup this deal please')
            self.receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Transferred'})
            deal['receiverTransfer'] = self.receiverTransfer.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Transferred'})['dvh']
            deal['ds_receiver'] = self.ds_receiver.waitFor({'dealId': deal['dealId'], 'newState': swig_pyapi.SWDS_DealUpdated, 'newStateStr': 'Transferred'})['dvh']
            self.ds_receiver.DealUpdatePrivateData(deal['ds_receiver'], SinkUpdate(swPrivateData(swSalesCredit=salesCredit, swPrivateTradeId=privTradeId)))
            self.ds_receiver.waitFor({'dealId': deal['dealId'], 'newState': swig_pyapi.SWDS_DealUpdated, 'newStateStr': 'Pending'})
            self.receiverTransfer.waitFor({'dealId': deal['dealId'], 'newState': swig_pyapi.SWDS_IncomingTransfer, 'newStateStr': 'Pending'})
            deal['receiverTransfer'] = self.receiverTransfer.waitFor({'dealId': deal['dealId'], 'newState': swig_pyapi.SWDS_DealUpdated, 'newStateStr': 'Pending'})['dvh']
            deal['receiverTransfer'] = self.receiverTransfer.DealPickup(deal['receiverTransfer'], self.receiverTransfer.pd)
            self.receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'TransferPickUp'})
            deal['ds_receiver'] = self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'TransferPickUp'})['dvh']
            self.receiverTransfer.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'TransferPickUp'})
            #Check
            swml = self.receiverTransfer.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['receiverTransfer'])
            self.assertEqual(GetValue(swml, '//swml:swPrivateData/swml:swSalesCredit'), salesCredit)
            self.assertEqual(GetValue(swml, '//swml:swPrivateData/swml:swPrivateTradeId'), privTradeId)
            #Second uniamend
            salesCredit = '0'
            privTradeId = 'TEST13'
            self.ds_receiver.DealUpdatePrivateData(deal['ds_receiver'], SinkUpdate(swPrivateData(swSalesCredit=salesCredit, swPrivateTradeId=privTradeId)))
            self.receiver.waitFor({'dealId': deal['dealId'], 'newState': swig_pyapi.SWDS_DealUpdated, 'newStateStr': 'Pending'})
            self.ds_receiver.waitFor({'dealId': deal['dealId'], 'newState': swig_pyapi.SWDS_DealUpdated, 'newStateStr': 'Pending'})
            deal['receiverTransfer'] = self.receiverTransfer.waitFor({'dealId': deal['dealId'], 'newState': swig_pyapi.SWDS_DealUpdated, 'newStateStr': 'Pending'})['dvh']
            #Check
            swml = self.receiverTransfer.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['receiverTransfer'])
            self.assertEqual(GetValue(swml, '//swml:swPrivateData/swml:swSalesCredit'), salesCredit)
            self.assertEqual(GetValue(swml, '//swml:swPrivateData/swml:swPrivateTradeId'), privTradeId)
            deal['receiverTransfer'] = self.receiverTransfer.DealAffirm(deal['receiverTransfer'], '', self.receiverTransfer.pd, '')
            self.receiver.waitFor({'dealId': deal['dealId'], 'newState': swig_pyapi.SWDS_DealUpdated, 'newStateStr': 'Done'})
            deal['receiverTransfer'] = self.receiverTransfer.waitFor({'dealId': deal['dealId'], 'newState': swig_pyapi.SWDS_DealUpdated, 'newStateStr': 'Done'})['dvh']
            self.ds_receiver.waitFor({'dealId': deal['dealId'], 'newState': swig_pyapi.SWDS_DealUpdated, 'newStateStr': 'Done'})
            self.sender.waitFor({'dealId': deal['dealId'], 'newState': swig_pyapi.SWDS_AffirmedDeal, 'newStateStr': 'Done'})
            deal['sender'] = self.sender.waitFor({'dealId': deal['dealId'], 'newState': swig_pyapi.SWDS_DealUpdated, 'newStateStr': 'Done'})['dvh']
            self.ds_sender.waitFor({'dealId': deal['dealId'], 'newState': swig_pyapi.SWDS_DealUpdated, 'newStateStr': 'Done'})
            self.sender.DealRelease(deal['sender'], self.sender.pd)
            self.sender.waitFor({'dealId': deal['dealId'], 'newState': swig_pyapi.SWDS_DealUpdated, 'newStateStr': 'Released'})
            self.ds_sender.waitFor({'dealId': deal['dealId'], 'newState': swig_pyapi.SWDS_DealUpdated, 'newStateStr': 'Released'})
            self.receiverTransfer.DealRelease(deal['receiverTransfer'], self.receiverTransfer.pd)
            self.receiverTransfer.waitFor({'dealId': deal['dealId'], 'newState': swig_pyapi.SWDS_DealUpdated, 'newStateStr': 'Released'})
            self.receiver.waitFor({'dealId': deal['dealId'], 'newState': swig_pyapi.SWDS_DealUpdated, 'newStateStr': 'Released'})
            self.ds_receiver.waitFor({'dealId': deal['dealId'], 'newState': swig_pyapi.SWDS_DealUpdated, 'newStateStr': 'Released'})
            print trade, '-->', deal['dealId']
            
    def testDealSink_Uniamend_ErrorChecking(self):
        """
        MWTestName = DS_A2A_Uniamend_Vrfy_err_cde
        MWTestProcess = Exported\Dealsink\DealSinkUniamend02.txt
        and
        MWTestProcess = Exported\Dealsink\DealSinkUniamend03.txt
        and
        MWTestProcess = Exported\Dealsink\DealSinkUniamend04.txt
        """
        print "\ntestDealSink_Uniamend_ErrorChecking"
        for trade in self.trades:
            self.sender.defaultLE, self.receiver.defaultLE = 'SRTBKLEA1', 'SRTBKLEB1'
            self.sender.pd = PrivateData(swTradingBookId='Book1').toxml()
            self.receiver.pd = PrivateData(swTradingBookId='Book1').toxml()
            deal = CompleteDirectDeal(self.sender, self.receiver, trade, submitOnly=True)[0]
            self.sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Sent'})
            self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Sent'})

            deal['sender'] = self.sender.DealUpdate(deal['sender'], SinkUpdate(swPrivateData(swSalesCredit="40000", swPrivateTradeId="TEST11")))
            old_dvh = self.sender.DealGetVersionHandle(deal['dealId'], 1, 1, swig_pyapi.SWS_MYSIDE)
            with AssertAPIError(swig_pyapi.SWERR_HandleNotLatest):
                self.sender.DealUpdate(old_dvh, SinkUpdate(swPrivateData(swSalesCredit="40000", swPrivateTradeId="TEST12")))
            with AssertAPIError(swig_pyapi.SWERR_BadParameter):
                self.sender.DealUpdate(None, SinkUpdate(swPrivateData(swSalesCredit="40000", swPrivateTradeId="TEST13")))
                self.sender.DealUpdate("", SinkUpdate(swPrivateData(swSalesCredit="40000", swPrivateTradeId="TEST14")))
                self.sender.DealUpdate(deal['dealId'], SinkUpdate(swPrivateData(swSalesCredit="40000", swPrivateTradeId="TEST15")))
                self.sender.DealUpdate("ABCDE01234567890", SinkUpdate(swPrivateData(swSalesCredit="40000", swPrivateTradeId="TEST16")))
                self.sender.DealUpdate(deal['sender'], None)
                self.sender.DealUpdate(deal['sender'], "")
                self.sender.DealUpdate(deal['sender'], "<?xml version=\"1.0\"?><SinkUpdate>")
                self.sender.DealUpdate(deal['sender'], "<?xml version=\"1.0\"?><BadXml></BadXml>")
            with AssertAPIError(swig_pyapi.SWERR_InvalidXML):
                self.sender.DealUpdate(deal['receiver'], "<")
            with AssertAPIError(swig_pyapi.SWERR_ActionUnavailable):
                self.receiver.DealUpdate(deal['receiver'], SinkUpdate(swPrivateData(swSalesCredit="40000", swPrivateTradeId="TEST17")))
            with AssertAPIError(swig_pyapi.SWERR_InvalidSide):
                self.sender.DealUpdate(deal['receiver'], SinkUpdate(swPrivateData(swSalesCredit="40000", swPrivateTradeId="TEST18")))
            with AssertAPIError(swig_pyapi.SWERR_UnknownDeal):                                
                self.ds_sender.DealUpdate(deal['receiver'], SinkUpdate(swPrivateData(swSalesCredit="40000", swPrivateTradeId="TEST18")))
            with AssertAPIError(swig_pyapi.SWERR_PermissionError):
                self.ds_sender_nouniperm.DealUpdate(deal['sender'], SinkUpdate(swPrivateData(swSalesCredit="40000", swPrivateTradeId="TEST18")))
            deal['receiver'] = self.receiver.DealPickup(deal['receiver'], self.receiver.pd)
            self.receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'PickedUp'})
            self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'PickedUp'})
            self.sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Pending'})
            self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Pending'})
            deal['receiver'] = self.receiver.DealAffirm(deal['receiver'], '', self.receiver.pd, '')
            self.receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})
            self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})
            deal['sender'] = self.sender.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})['dvh']
            self.ds_sender.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})
            deal['sender'] = self.sender.DealRelease(deal['sender'], self.sender.pd)
            self.sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
            deal['ds_sender'] = self.ds_sender.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})['dvh']
            deal['ds_sender'] = self.ds_sender.DealUpdate(deal['ds_sender'], SinkUpdate(swPrivateData(swSalesCredit="40000", swPrivateTradeId="TEST18")))
            self.ds_sender.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
            self.sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
            deal['ds_sender'] = self.ds_sender.DealUpdate(deal['ds_sender'], SinkUpdate(swPrivateData(swSalesCredit="40000", swPrivateTradeId="TEST19")))
            self.ds_sender.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
            self.sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
            deal['ds_sender'] = self.ds_sender.DealUpdate(deal['ds_sender'], SinkUpdate(swPrivateData(swSalesCredit="40000", swPrivateTradeId="TEST20")))
            self.ds_sender.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
            self.sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
            deal['receiver'] = self.receiver.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
            deal['receiver'] = self.receiver.DealRelease(deal['receiver'], self.receiver.pd)
            self.receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
            self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
            print trade, '-->', deal['dealId']

    def testDealSink_Uniamend_SendForClearing(self):
        """
        MWTestName = 
        MWTestProcess = Exported\Dealsink\DealSinkUniamend04.txt
        """
        print "\ntestDealSink_Uniamend_SendForClearing"
        for trade in self.clearingElig_trades:
            self.sender.defaultLE, self.receiver.defaultLE = 'SRTBKLEA3', 'SRTBKLEB3'
            self.sender.pd = PrivateData(swTradingBookId='Book1').toxml()
            self.receiver.pd = PrivateData(swTradingBookId='Book1').toxml()
            deal = CompleteDirectDeal(self.sender, self.receiver, trade, submitOnly=True)[0]
            self.sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Sent'})
            self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Sent'})
            deal['receiver'] = self.receiver.DealPickup(deal['receiver'], self.receiver.pd)
            self.receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'PickedUp'})
            self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'PickedUp'})
            self.sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Pending'})
            with AssertAPIError(swig_pyapi.SWERR_ActionUnavailable):
                self.receiver.DealUpdate(deal['receiver'], SinkUpdate(swPrivateData(swSendForClearing="yes")))
                self.receiver.DealUpdate(deal['receiver'], SinkUpdate(swPrivateData(swSendForClearing="true")))
                self.receiver.DealUpdate(deal['receiver'], SinkUpdate(swPrivateData(swSendForClearing="1")))
            deal['receiver'] = self.receiver.DealAffirm(deal['receiver'], '', self.receiver.pd, '')
            self.receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})
            self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})
            deal['sender'] = self.sender.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})['dvh']
            self.ds_sender.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})
            self.receiver.DealUpdate(deal['receiver'], SinkUpdate(swPrivateData(swSendForClearing="yes")))
            deal['sender'] = self.sender.DealRelease(deal['sender'], self.sender.pd)
            self.sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
            deal['ds_sender'] = self.ds_sender.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})['dvh']
            deal['receiver'] = self.receiver.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
            deal['receiver'] = self.receiver.DealRelease(deal['receiver'], self.receiver.pd)
            self.receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
            self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
            print trade, '-->', deal['dealId']

    def testDealSink_Uniamend_MultipleAmends(self):
        """
        MWTestName = DS_A2A_Uniamend_uni_post_pickup
        MWTestProcess = Exported\Dealsink\DealSinkUniamend05.txt
        """
        print "\ntestDealSink_Uniamend_MultipleAmends"
        for trade in self.trades:
            self.sender.defaultLE, self.receiver.defaultLE = 'SRTBKLEA1', 'SRTBKLEB1'
            self.sender.pd = PrivateData(swTradingBookId='Book1').toxml()
            self.receiver.pd = PrivateData(swTradingBookId='Book1').toxml()

            deal = CompleteDirectDeal(self.sender, self.receiver, trade, submitOnly=True)[0]
            self.sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Sent'})
            self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Sent'})
            deal['receiver'] = self.receiver.DealPickup(deal['receiver'], self.receiver.pd)
            self.receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'PickedUp'})
            self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'PickedUp'})
            deal['ds_sender'] = self.ds_sender.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
            deal['ds_sender'] = self.ds_sender.DealUpdate(deal['ds_sender'], SinkUpdate(swPrivateData(swSalesCredit="40000", swPrivateTradeId="TEST16")))
            self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Pending'})
            deal['ds_receiver'] = self.ds_receiver.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
            deal['ds_receiver'] = self.ds_receiver.DealUpdate(deal['ds_receiver'], SinkUpdate(swPrivateData(swSalesCredit="50000")))
            self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Pending'})
            deal['receiver'] = self.receiver.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
            swml = self.receiver.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['receiver'])
            self.assertEqual(GetValue(swml, '//swml:swPrivateData/swml:swSalesCredit'), "50000")
            deal['ds_receiver'] = self.ds_receiver.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
            deal['ds_receiver'] = self.ds_receiver.DealUpdate(deal['ds_receiver'], SinkUpdate(swPrivateData(swPrivateTradeId="TEST16B")))
            self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Pending'})
            deal['receiver'] = self.receiver.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
            swml = self.receiver.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['receiver'])
            self.assertEqual(GetValue(swml, '//swml:swPrivateData/swml:swSalesCredit'), "50000")
            self.assertEqual(GetValue(swml, '//swml:swPrivateData/swml:swPrivateTradeId'), "TEST16B")
            deal['receiver'] = self.receiver.DealAffirm(deal['receiver'], '', self.receiver.pd, '')
            self.receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})
            self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})
            self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})
            deal['sender'] = self.sender.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
            swml = self.sender.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
            self.assertEqual(GetValue(swml, '//swml:swPrivateData/swml:swSalesCredit'), "40000")
            self.assertEqual(GetValue(swml, '//swml:swPrivateData/swml:swPrivateTradeId'), "TEST16")
            deal['ds_receiver'] = self.ds_receiver.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
            deal['ds_receiver'] = self.ds_receiver.DealUpdate(deal['ds_receiver'], SinkUpdate(swPrivateData(swSalesCredit="0", swPrivateTradeId="TEST16B")))
            self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})
            deal['receiver'] = self.receiver.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
            swml = self.receiver.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['receiver'])
            self.assertEqual(GetValue(swml, '//swml:swPrivateData/swml:swSalesCredit'), "0")
            self.assertEqual(GetValue(swml, '//swml:swPrivateData/swml:swPrivateTradeId'), "TEST16B")
            deal['sender'] = self.sender.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
            self.sender.DealRelease(deal['sender'], self.sender.pd)
            self.sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
            self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
            deal['receiver'] = self.receiver.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
            self.receiver.DealRelease(deal['receiver'], self.receiver.pd)
            self.receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
            self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
            print trade, '-->', deal['dealId']

    def testDealSink_Uniamend_PrePickup(self):
        """
        MWTestName = DS_A2D_Uniamend_uni_pre_pickup
        MWTestProcess = Exported\Dealsink\DealSinkUniamend06.txt
        """
        print "\ntestDealSink_Uniamend_PrePickup"
        for trade in self.trades:
            self.sender.verbose = True
            self.sender.defaultLE, self.receiver.defaultLE = 'SRTBKLEA1', 'SRTBKLEB1'
            self.sender.pd = PrivateData(swTradingBookId='Book1').toxml()
            self.receiver.pd = PrivateData(swTradingBookId='Book1').toxml()

            deal = CompleteDirectDeal(self.sender, self.receiver, trade, submitOnly=True)[0]
            self.sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Sent'})
            self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Sent'})
            deal['ds_sender'] = self.ds_sender.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
            deal['ds_sender'] = self.ds_sender.DealUpdate(deal['ds_sender'], SinkUpdate(swPrivateData(swSalesCredit="600", swPrivateTradeId="TEST12")))
            self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Pending'})
            deal['sender'] = self.sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Pending'})['dvh']
            swml = self.sender.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
            self.assertEqual(GetValue(swml, '//swml:swPrivateData/swml:swSalesCredit'), "600")
            self.assertEqual(GetValue(swml, '//swml:swPrivateData/swml:swPrivateTradeId'), "TEST12")
            deal['receiver'] = self.receiver.DealPickup(deal['receiver'], self.receiver.pd)
            self.receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'PickedUp'})
            self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'PickedUp'})
            deal['receiver'] = self.receiver.DealAffirm(deal['receiver'], '', self.receiver.pd, '')
            self.receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})
            self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})
            self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})
            deal['sender'] = self.sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})['dvh']
            self.sender.DealRelease(deal['sender'], self.sender.pd)
            self.sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
            self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
            self.receiver.DealRelease(deal['receiver'], self.receiver.pd)
            self.receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
            self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
            print trade, '-->', deal['dealId']

    def testDealSink_Uniamend_UserChecksUniamends(self):
        """
        MWTestName = DS_D2D_Uniamend_uni_withdraw
        MWTestProcess = Exported\Dealsink\DealSinkUniamend07.txt
        """
        print "\ntestDealSink_Uniamend_UserChecksUniamends"
        for trade in self.trades:
            self.sender.defaultLE, self.receiver.defaultLE = 'SRTBKLEA1', 'SRTBKLEB1'
            self.sender.pd = PrivateData(swTradingBookId='Book1').toxml()
            self.receiver.pd = PrivateData(swTradingBookId='Book1').toxml()
            deal = CompleteDirectDeal(self.sender, self.receiver, trade, submitOnly=True)[0]
            self.sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Sent'})
            self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Sent'})
            deal['receiver'] = self.receiver.DealPickup(deal['receiver'], self.receiver.pd)
            self.receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'PickedUp'})
            self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'PickedUp'})
            deal['receiver'] = self.receiver.DealWithdraw(deal['receiver'])
            self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Cancelled'})
            self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Withdrawn'})
            deal['ds_receiver'] = self.ds_receiver.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
            deal['ds_receiver'] = self.ds_receiver.DealUpdate(deal['ds_receiver'], SinkUpdate(swPrivateData(swSalesCredit="40000", swPrivateTradeId="TEST7B")))
            self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Withdrawn'})
            deal['ds_sender'] = self.ds_sender.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
            deal['ds_sender'] = self.ds_sender.DealUpdate(deal['ds_sender'], SinkUpdate(swPrivateData(swSalesCredit="40099", swPrivateTradeId="TEST7A")))
            self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Withdrawn'})
            deal['receiverTransfer'] = self.receiverTransfer.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
            swml = self.receiverTransfer.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['receiverTransfer'])
            self.assertEqual(GetValue(swml, '//swml:swPrivateData/swml:swSalesCredit'), "40000")
            self.assertEqual(GetValue(swml, '//swml:swPrivateData/swml:swPrivateTradeId'), "TEST7B")
            deal['ds_receiver'] = self.ds_receiver.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
            deal['ds_receiver'] = self.ds_receiver.DealUpdate(deal['ds_receiver'], SinkUpdate(swPrivateData(swSalesCredit="0", swPrivateTradeId="TEST7B")))
            self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Withdrawn'})
            deal['ds_receiver'] = self.ds_receiver.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
            deal['ds_receiver'] = self.ds_receiver.DealUpdate(deal['ds_receiver'], SinkUpdate(swPrivateData(swSalesCredit="0.01", swPrivateTradeId="TEST7B")))
            self.ds_receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Withdrawn'})
            deal['sender'] = self.sender.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
            swml = self.sender.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
            self.assertEqual(GetValue(swml, '//swml:swPrivateData/swml:swSalesCredit'), "40099")
            self.assertEqual(GetValue(swml, '//swml:swPrivateData/swml:swPrivateTradeId'), "TEST7A")
            deal['receiver'] = self.receiver.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
            swml = self.receiver.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['receiver'])
            self.assertEqual(GetValue(swml, '//swml:swPrivateData/swml:swSalesCredit'), "0.01")
            self.assertEqual(GetValue(swml, '//swml:swPrivateData/swml:swPrivateTradeId'), "TEST7B")
            deal['receiverTransfer'] = self.receiverTransfer.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
            swml = self.receiverTransfer.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['receiverTransfer'])
            self.assertEqual(GetValue(swml, '//swml:swPrivateData/swml:swSalesCredit'), "0.01")
            self.assertEqual(GetValue(swml, '//swml:swPrivateData/swml:swPrivateTradeId'), "TEST7B")

            deal['sender'] = self.sender.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
            deal['sender'] = self.sender.DealAcknowledge(deal['sender'])
            self.ds_sender.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'CancelAcknowledged'})
            
            print trade, '-->', deal['dealId']
            
if __name__ == "__main__":
    main_test()
