# A pyapi implementation of QTP Process Sheet: c:\Perforce\testing\MarkitWire_QTP\TestProcesses\BAPI_API2API_Transfer.xls - Done
# A pyapi implementation of QTP Process Sheet: c:\Perforce\testing\MarkitWire_QTP\TestProcesses\BAPI_API2API_STUTransfer.xls

import __builtin__
from pyapi.util import *
from datetime import date, timedelta
import calendar
from pyapi.swxml import SetValue, GetValue, Parse
from pyapi.deal import CompleteBrokeredDeal
from pyapi.mwxml.mwPrivateData import *
from pyapi.mwxml.mwSinkQuery import *
from pyapi.mwxml.mwSinkUpdate import *

class Test__BrokerAPI_Transfer(PyAPITestCase):
    """ These tests correspond to ALM tests root\QTPTests\00 RegressionTestsByStream\Rates\Dealsink\Dealsink_Rates
    """
    users = {'broker':           'SRTbrokerAbr1',
             'receiverA':        'SRTbankAdapi1',
             'receiverA2':       'SRTbankAdapi2',
             'receiverA_STU':    'SRTbankAdapi5',
             'ds_receiverA':     'SRTbankAds1',
             'receiverB':        'SRTbankBdapi1',
             'receiverB2':       'SRTbankBdapi2',
             'receiverB_STU':    'SRTbankBdapi5',
             'ds_receiverB':     'SRTbankBds1'}

    print '\nTest__BrokerAPI_Transfer'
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
    
    def testBrokerAPI_Transfer_ATransferEachStep(self):
        """
        MWTestName = 
        MWTestProcess = Exported\BAPI\BrokerNotify.txt

        MWTestName = 
        MWTestProcess = Exported\BAPI\TransferPrePickup.txt
        
        MWTestName = 
        MWTestProcess = Exported\BAPI\ModifyInternal.txt

        MWTestName = 
        MWTestProcess = 
        """
        print "\ntestBrokerAPI_Transfer_ATransferEachStep"
        for trade in self.trades:
            salesCredit = '40000'
            privTradeId = 'TEST12'

            # set defaults and submit New-Brokered deal
            self.receiverA.defaultLE, self.receiverB.defaultLE = 'SRTBKLEA1', 'SRTBKLEB1'
            self.receiverA.pd = PrivateData(swTradingBookId='Book1').toxml()
            self.receiverA2.pd = PrivateData(swTradingBookId='Book1').toxml()
            self.receiverB.pd = PrivateData(swTradingBookId='Book1').toxml()
            deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, trade, submitOnly=True)[0]

            # receiverB picks up
            deal['receiverB'] = self.receiverB.DealPickup(deal['receiverB'], self.receiverB.pd)
            deal['receiverB'] = self.receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})['dvh']
            self.ds_receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})
            self.broker.waitFor({'brokerId': deal['brokerId'], 'newStateStr': 'Active'})

            # receiverB acceptaffirms
            deal['receiverB'] = self.receiverB.DealAcceptAffirm(deal['receiverB'], self.receiverB.pd)
            deal['receiverB'] = self.receiverB.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Accepted'})['dvh']
            self.ds_receiverB.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Accepted'})

            # receiverA transfers to receiverA2
            deal['receiverA'] = self.receiverA.DealTransfer(deal['receiverA'], self.receiverA.pd, self.receiverA2, 'Please take this deal')
            deal['receiverA2'] = self.receiverA2.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newState': swig_pyapi.SWDS_PendingBrokeredDeal})['dvh']

            # receiverA2 picks up
            deal['receiverA2'] = self.receiverA2.DealPickup(deal['receiverA2'], self.receiverA2.pd)
            deal['receiverA2'] = self.receiverA2.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})['dvh']
            self.ds_receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})
            self.broker.waitFor({'brokerId': deal['brokerId'], 'newStateStr': 'Active'})

            # receiverA2 updates private data
            self.receiverA2.DealUpdatePrivateData(deal['receiverA2'], SinkUpdate(swPrivateData(swSalesCredit=salesCredit, swPrivateTradeId=privTradeId)))
            deal['receiverA2'] = self.receiverA2.waitFor({'dealId': deal['dealId'], 'newState': swig_pyapi.SWDS_DealUpdated, 'newStateStr': 'Pending'})['dvh']

            # receiverA2 transfers to receiverA
            deal['receiverA2'] = self.receiverA2.DealTransfer(deal['receiverA2'], self.receiverA2.pd, self.receiverA, 'Please take this deal')
            deal['receiverA'] = self.receiverA.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Transferred'})['dvh']
            self.ds_receiverA.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Transferred'})

            # receiverA picks up
            deal['receiverA'] = self.receiverA.DealPickup(deal['receiverA'], self.receiverA.pd)
            self.receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr': 'TransferPickUp'})
            self.ds_receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr': 'TransferPickUp'})

            # receiverA check private data
            swml = self.receiverA.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['receiverA'])
            self.assertEqual(GetValue(swml, '//swml:swPrivateData/swml:swSalesCredit'), salesCredit)
            self.assertEqual(GetValue(swml, '//swml:swPrivateData/swml:swPrivateTradeId'), privTradeId)

            # receiverA accepts
            deal['receiverA'] = self.receiverA.DealAccept(deal['receiverA'], self.receiverA.pd)
            self.receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr': 'Accepted'})
            self.receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr': 'AcceptedWithThirdParty'})
            deal['receiverA'] = self.receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr': 'CptyAffirm'})['dvh']
            self.ds_receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr': 'Accepted'})
            self.receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr': 'AcceptedWithThirdParty'})
            self.ds_receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr': 'AcceptedWithThirdParty'})
            self.broker.waitFor({'brokerId': deal['brokerId'], 'newStateStr': 'Active'})

            # receiverA transfers to receiverA2
            deal['receiverA'] = self.receiverA.DealTransfer(deal['receiverA'], self.receiverA.pd, self.receiverA2, 'Please take this deal')
            deal['receiverA2'] = self.receiverA2.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Transferred'})['dvh']
            deal['receiverA2'] = self.receiverA2.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'CptyAffirm'})['dvh']
            self.ds_receiverA.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Transferred'})

            # receiverA2 picks up
            deal['receiverA2'] = self.receiverA2.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
            deal['receiverA2'] = self.receiverA2.DealPickup(deal['receiverA2'], self.receiverA2.pd)
            self.receiverA2.waitFor({'dealId':deal['dealId'], 'newStateStr': 'TransferPickUp'})
            self.ds_receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr': 'TransferPickUp'})

            # receiverA2 affirms
            deal['receiverA2'] = self.receiverA2.DealAffirm(deal['receiverA2'], '', self.receiverA2.pd, '')
            self.receiverA2.waitFor({'dealId':deal['dealId'], 'newStateStr': 'Done'})
            self.ds_receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr': 'Done'})
            self.receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr': 'Affirm'})
            deal['receiverB'] = self.receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr': 'Done'})['dvh']

            # receiverA2 transfers to receiverA
            deal['receiverA2'] = self.receiverA2.DealTransfer(deal['receiverA2'], self.receiverA2.pd, self.receiverA, 'Please take this deal')
            deal['receiverA'] = self.receiverA.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Transferred'})['dvh']
            self.ds_receiverA.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Transferred'})

            # receiverA picks up
            deal['receiverA'] = self.receiverA.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
            deal['receiverA'] = self.receiverA.DealPickup(deal['receiverA'], self.receiverA.pd)
            self.receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr': 'TransferPickUp'})
            self.ds_receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr': 'TransferPickUp'})

            # receiverA releases
            deal['receiverA'] = self.receiverA.DealRelease(deal['receiverA'], self.receiverA.pd)
            self.receiverA.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
            self.ds_receiverA.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})

            # receiverB releases
            deal['receiverB'] = self.receiverB.DealRelease(deal['receiverB'], self.receiverB.pd)
            self.receiverB.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
            self.ds_receiverB.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})

            # receiverA checks private data
            swml = self.receiverA.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['receiverA'])
            self.assertEqual(GetValue(swml, '//swml:swPrivateData/swml:swSalesCredit'), salesCredit)
            self.assertEqual(GetValue(swml, '//swml:swPrivateData/swml:swPrivateTradeId'), privTradeId)
            print '--',trade,'->','brokerId:',deal['brokerId'],'dealId:',deal['dealId']

    def testBrokerAPI_Transfer_ASTUTransfer(self):
        """
        MWTestName = 
        MWTestProcess = 
        """
        print "\ntestBrokerAPI_Transfer_ASTUTransfer"
        for trade in self.trades:
            salesCredit = '40000'
            privTradeId = 'TEST12'
            
            # set defaults and submit New-Brokered deal
            self.receiverA.defaultLE, self.receiverB.defaultLE = 'SRTBKLEA1', 'SRTBKLEB1'
            self.receiverA.pd = PrivateData(swTradingBookId='Book1').toxml()
            self.receiverA2.pd = PrivateData(swTradingBookId='Book1').toxml()
            self.receiverA_STU.pd = PrivateData(swTradingBookId='Book1').toxml()
            self.receiverB.pd = PrivateData(swTradingBookId='Book1').toxml()
            deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, trade, submitOnly=True)[0]

            # receiverB picks up
            deal['receiverB'] = self.receiverB.DealPickup(deal['receiverB'], self.receiverB.pd)
            deal['receiverB'] = self.receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})['dvh']
            self.ds_receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})
            self.broker.waitFor({'brokerId': deal['brokerId'], 'newStateStr': 'Active'})

            # receiverB acceptaffirms
            deal['receiverB'] = self.receiverB.DealAcceptAffirm(deal['receiverB'], self.receiverB.pd)
            deal['receiverB'] = self.receiverB.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Accepted'})['dvh']
            self.ds_receiverB.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Accepted'})

            # receiverA picks up
            deal['receiverA'] = self.receiverA.DealPickup(deal['receiverA'], self.receiverA.pd)
            deal['receiverA'] = self.receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})['dvh']
            self.ds_receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})
            self.broker.waitFor({'brokerId': deal['brokerId'], 'newStateStr': 'Active'})

            # receiverA_STU transfers to receiverA2
            deal['receiverA_STU'] = self.receiverA_STU.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
            deal['receiverA_STU'] = self.receiverA_STU.DealTransfer(deal['receiverA_STU'], self.receiverA_STU.pd, self.receiverA2, 'Transferred by STU')
            deal['receiverA2'] = self.receiverA2.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newState': swig_pyapi.SWDS_IncomingTransfer})['dvh']

            # receiverA2 updates privatedata
            self.receiverA2.DealUpdatePrivateData(deal['receiverA2'], SinkUpdate(swPrivateData(swSalesCredit=salesCredit, swPrivateTradeId=privTradeId)))
            deal['receiverA2'] = self.receiverA2.waitFor({'dealId': deal['dealId'], 'newState': swig_pyapi.SWDS_DealUpdated, 'newStateStr': 'Pending'})['dvh']

            # receiverA2 picks up
            deal['receiverA2'] = self.receiverA2.DealPickup(deal['receiverA2'], self.receiverA2.pd)
            self.receiverA2.waitFor({'dealId':deal['dealId'], 'newStateStr': 'TransferPickUp'})
            self.ds_receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr': 'TransferPickUp'})

            # receiverA2 checks private data updates
            swml = self.receiverA2.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['receiverA2'])
            self.assertEqual(GetValue(swml, '//swml:swPrivateData/swml:swSalesCredit'), salesCredit)
            self.assertEqual(GetValue(swml, '//swml:swPrivateData/swml:swPrivateTradeId'), privTradeId)

            # receiverA2 acceptaffirms
            deal['receiverA2'] = self.receiverA2.DealAcceptAffirm(deal['receiverA2'], self.receiverA2.pd)
            self.receiverA2.waitFor({'dealId':deal['dealId'], 'newStateStr': 'Accepted'})
            self.receiverA2.waitFor({'dealId':deal['dealId'], 'newStateStr': 'AcceptedWithThirdParty'})
            #deal['receiverA2'] = self.receiverA2.waitFor({'dealId':deal['dealId'], 'newStateStr': 'CptyAffirm'})['dvh']
            self.ds_receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr': 'Accepted'})
            self.receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr': 'AcceptedWithThirdParty'})
            self.ds_receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr': 'AcceptedWithThirdParty'})
            self.broker.waitFor({'brokerId': deal['brokerId'], 'newStateStr': 'Active'})

            self.receiverA2.waitFor({'dealId':deal['dealId'], 'newStateStr': 'Done'})
            self.ds_receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr': 'Done'})
            #self.receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr': 'Affirm'})
            deal['receiverB'] = self.receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr': 'Done'})['dvh']

            # receiverA releases
            deal['receiverA2'] = self.receiverA2.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
            deal['receiverA2'] = self.receiverA2.DealRelease(deal['receiverA2'], self.receiverA2.pd)
            self.receiverA2.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
            self.ds_receiverA.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
            
            # receiverB releases
            deal['receiverB'] = self.receiverB.DealRelease(deal['receiverB'], self.receiverB.pd)
            self.receiverB.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
            self.ds_receiverB.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
            
            # Check
            swml = self.receiverA2.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['receiverA2'])
            self.assertEqual(GetValue(swml, '//swml:swPrivateData/swml:swSalesCredit'), salesCredit)
            self.assertEqual(GetValue(swml, '//swml:swPrivateData/swml:swPrivateTradeId'), privTradeId)
            print '--',trade,'->','brokerId:',deal['brokerId'],'dealId:',deal['dealId']
            
    def testBrokerAPI_Transfer_BTransferEachStepAfterResubmit(self):
        """
        MWTestName = 
        MWTestProcess = Exported\BAPI\Resubmit.txt

        MWTestName = 
        MWTestProcess = Exported\BAPI\ModifyInternal.txt
        """
        print "\ntestBrokerAPI_Transfer_BTransferEachStepAfterResubmit"
        for trade in self.trades:
            # set defaults and submit New-Brokered deal
            salesCredit = '50000'
            privTradeId = 'TEST13'
            self.receiverA.defaultLE, self.receiverB.defaultLE = 'SRTBKLEA1', 'SRTBKLEB1'
            self.receiverA.pd = PrivateData(swTradingBookId='Book1').toxml()
            self.receiverB2.pd = PrivateData(swTradingBookId='Book1').toxml()
            self.receiverB.pd = PrivateData(swTradingBookId='Book1').toxml()
            deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, trade, submitOnly=True)[0]

            # receiverA picks up
            deal['receiverA'] = self.receiverA.DealPickup(deal['receiverA'], self.receiverA.pd)
            deal['receiverA'] = self.receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})['dvh']
            self.ds_receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})
            self.broker.waitFor({'brokerId': deal['brokerId'], 'newStateStr': 'Active'})

            # receiverB picks up
            deal['receiverB'] = self.receiverB.DealPickup(deal['receiverB'], self.receiverB.pd)
            deal['receiverB'] = self.receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})['dvh']
            self.ds_receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})
            self.broker.waitFor({'brokerId': deal['brokerId'], 'newStateStr': 'Active'})

            # broker withdraws
            deal['broker'] = self.broker.DealWithdraw(deal['brokerId'])
            self.receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr': 'Pending'})
            self.receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr': 'Pending'})

            # broker resubmits
            deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, trade,
                                            resubmit=True, submitOnly=True, brokerId=deal['brokerId'])[0]
            self.ds_receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr': 'ResubmitPickedUp'})
            self.ds_receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr': 'ResubmitPickedUp'})

            # receiverB transfers to receiverB2
            deal['receiverB'] = self.receiverB.DealTransfer(deal['receiverB'], self.receiverB.pd, self.receiverB2, 'Please take this deal')
            deal['receiverB2'] = self.receiverB2.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Transferred'})['dvh']
            self.ds_receiverB.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Transferred'})

            # receiverB2 picks up
            deal['receiverB2'] = self.receiverB2.DealPickup(deal['receiverB2'], self.receiverB2.pd)
            deal['receiverB2'] = self.receiverB2.waitFor({'dealId':deal['dealId'], 'newStateStr': 'TransferPickUp'})['dvh']
            self.ds_receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr': 'TransferPickUp'})
            self.broker.waitFor({'brokerId': deal['brokerId'], 'newStateStr': 'Active'})

            # receiverB2 transfers to receiverB
            deal['receiverB2'] = self.receiverB2.DealTransfer(deal['receiverB2'], self.receiverB2.pd, self.receiverB, 'Please take this deal')
            self.receiverB.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Transferred'})
            self.ds_receiverB.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Transferred'})

            # receiverB picks up
            deal['receiverB'] = self.receiverB.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
            deal['receiverB'] = self.receiverB.DealPickup(deal['receiverB'], self.receiverB.pd)
            self.receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr': 'TransferPickUp'})
            self.ds_receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr': 'TransferPickUp'})

            # receiverB accepts
            deal['receiverB'] = self.receiverB.DealAccept(deal['receiverB'], self.receiverB.pd)
            self.receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr': 'Accepted'})
            self.ds_receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr': 'Accepted'})
            self.broker.waitFor({'brokerId': deal['brokerId'], 'newStateStr': 'Active'})

            # receiverB updates private data
            self.receiverB.DealUpdatePrivateData(deal['receiverB'], SinkUpdate(swPrivateData(swSalesCredit=salesCredit, swPrivateTradeId=privTradeId)))
            deal['receiverB'] = self.receiverB.waitFor({'dealId': deal['dealId'], 'newState': swig_pyapi.SWDS_DealUpdated, 'newStateStr': 'Pending'})['dvh']

            # receiverA acceptaffirms
            deal['receiverA'] = self.receiverA.DealAcceptAffirm(deal['receiverA'], self.receiverA.pd)
            self.receiverA.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Accepted'})
            self.receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr': 'AcceptedWithThirdParty'})
            deal['receiverA'] = self.receiverA.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Affirm'})['dvh']
            self.ds_receiverA.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Accepted'})
            self.ds_receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr': 'AcceptedWithThirdParty'})
            self.receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr': 'AcceptedWithThirdParty'})
            deal['receiverB'] = self.receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr': 'CptyAffirm'})['dvh']
            self.broker.waitFor({'brokerId': deal['brokerId'], 'newStateStr': 'Active'})
            self.broker.waitFor({'brokerId': deal['brokerId'], 'newStateStr': 'Accepted'})

            # receiverB transfers to receiverB2
            deal['receiverB'] = self.receiverB.DealTransfer(deal['receiverB'], self.receiverB.pd, self.receiverB2, 'Please take this deal')
            deal['receiverB2'] = self.receiverB2.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Transferred'})['dvh']
            self.ds_receiverB.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Transferred'})

            # receiverB2 picks up
            deal['receiverB2'] = self.receiverB2.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
            deal['receiverB2'] = self.receiverB2.DealPickup(deal['receiverB2'], self.receiverB2.pd)
            self.receiverB2.waitFor({'dealId':deal['dealId'], 'newStateStr': 'TransferPickUp'})
            self.ds_receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr': 'TransferPickUp'})

            # receiverB affirms
            deal['receiverB2'] = self.receiverB2.DealAffirm(deal['receiverB2'], '', self.receiverB2.pd, '')
            self.receiverB2.waitFor({'dealId':deal['dealId'], 'newStateStr': 'Done'})
            self.ds_receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr': 'Done'})
            self.receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr': 'Done'})
            self.ds_receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr': 'Done'})

            # receiverB2 checks private data
            swml = self.receiverB2.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['receiverB2'])
            self.assertEqual(GetValue(swml, '//swml:swPrivateData/swml:swSalesCredit'), salesCredit)
            self.assertEqual(GetValue(swml, '//swml:swPrivateData/swml:swPrivateTradeId'), privTradeId)

            # receiverB2 transfers to receiverB
            deal['receiverB2'] = self.receiverB2.DealTransfer(deal['receiverB2'], self.receiverB2.pd, self.receiverB, 'Please take this deal')
            self.receiverB.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Transferred'})
            self.ds_receiverB.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Transferred'})

            # receiverB picks up
            deal['receiverB'] = self.receiverB.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
            deal['receiverB'] = self.receiverB.DealPickup(deal['receiverB'], self.receiverB.pd)
            self.receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr': 'TransferPickUp'})
            self.ds_receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr': 'TransferPickUp'})

            # receiverB releases
            deal['receiverB'] = self.receiverB.DealRelease(deal['receiverB'], self.receiverB.pd)
            self.receiverB.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
            self.ds_receiverB.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})

            # receiverA releases
            deal['receiverA'] = self.receiverA.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
            deal['receiverA'] = self.receiverA.DealRelease(deal['receiverA'], self.receiverA.pd)
            self.receiverA.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
            self.ds_receiverA.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})

            # receiverB checks private data
            swml = self.receiverB.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['receiverB'])
            self.assertEqual(GetValue(swml, '//swml:swPrivateData/swml:swSalesCredit'), salesCredit)
            self.assertEqual(GetValue(swml, '//swml:swPrivateData/swml:swPrivateTradeId'), privTradeId)
            print '--',trade,'->','brokerId:',deal['brokerId'],'dealId:',deal['dealId']
            
if __name__ == "__main__":
    main_test()
