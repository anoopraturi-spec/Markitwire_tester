# A pyapi implementation of QTP Process Sheet: c:\Perforce\testing\MarkitWire_QTP\TestProcesses\BAPI_API2API_Biamend.xls - Done
# A pyapi implementation of QTP Process Sheet: c:\Perforce\testing\MarkitWire_QTP\TestProcesses\BAPI_API2API_Uniamend.xls - Done
# A pyapi implementation of QTP Process Sheet: c:\Perforce\testing\MarkitWire_QTP\TestProcesses\BAPI_API2API_Revise_Processes.xls - Done

import __builtin__
from pyapi.util import *
from datetime import date, timedelta
import calendar
from pyapi.swxml import SetValue, GetValue, Parse
from pyapi.deal import CompleteBrokeredDeal, CompleteAmendment
from pyapi.mwxml.mwPrivateData import *
from pyapi.mwxml.mwSinkQuery import *
from pyapi.mwxml.mwSinkUpdate import *

class Test__BrokerAPI_Amendments(PyAPITestCase):
    """ These tests correspond to ALM tests root\QTPTests\00 RegressionTestsByStream\Rates\Dealsink\Dealsink_Rates
    """
    users = {'broker':            'SRTbrokerAbr1_baamend',
             'receiverA':         'SRTbankAdapi1_baamend',
             'receiverA2':        'SRTbankAdapi2_baamend',
             'ds_receiverA':      'SRTbankAds1_baamend',
             'receiverB':         'SRTbankBdapi1_baamend',
             'ds_receiverB':      'SRTbankBds1_baamend',
             'receiverB2':        'SRTbankBdapi2_baamend'}

    print '\nTest__BrokerAPI_Amendments'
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

    def testBrokerAPI_Revise_ARevise_BReject_BrTerm(self):
        """
        MWTestName = BAPI_D2SS_Revise2
        MWTestProcess = Exported\Broker\BAPI_D2SS_Broker_Revise2.txt
        
        """
        print "\ntestBrokerAPI_Revise_ARevise_BReject_BrTerm"
        for trade in self.trades:
            self.receiverA.defaultLE, self.receiverB.defaultLE = 'SRTBKLEA1', 'SRTBKLEB1'
            self.receiverA.pd = PrivateData(swTradingBookId='Book1').toxml()
            self.receiverB.pd = PrivateData(swTradingBookId='Book1').toxml()
            deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, trade, submitOnly=True)[0]
            deal['receiverA'] = self.receiverA.DealPickup(deal['receiverA'], self.receiverA.pd)
            deal['receiverA'] = self.receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})['dvh']
            deal['ds_receiverA'] = self.ds_receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})['dvh']
            self.broker.waitFor({'brokerId': deal['brokerId'], 'newStateStr': 'Active'})
            deal['receiverA'] = self.receiverA.DealRequestRevision(deal['receiverA'], 'I revise')
            self.broker.waitFor({'brokerId': deal['brokerId'], 'newStateStr': 'Withdrawn'})
            deal['receiverB'] = self.receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr': 'Pending'})['dvh']
            deal['receiverB'] = self.receiverB.DealRejectDK(deal['receiverB'], 'I reject')
            deal['broker'] = self.broker.DealTerminate(deal['brokerId'])
            self.receiverA.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Withdrawn'})
            self.receiverA.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Cancelled'})
            self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Cancelled'})
            self.broker.waitFor({'brokerId': deal['brokerId'], 'newStateStr': 'Withdrawn'})
            print '--',trade,'->','brokerId:',deal['brokerId'],'dealId:',deal['dealId']

    def testBrokerAPI_Revise_ARevise_BrTerm(self):
        """
        MWTestName = 
        MWTestProcess = Exported\Broker\BAPI_D2SS_Broker_Revise5.txt
        
        """
        print "\ntestBrokerAPI_Revise_ARevise_BrTerm"
        for trade in self.trades:
            self.receiverA.defaultLE, self.receiverB.defaultLE = 'SRTBKLEA1', 'SRTBKLEB1'
            self.receiverA.pd = PrivateData(swTradingBookId='Book1').toxml()
            self.receiverB.pd = PrivateData(swTradingBookId='Book1').toxml()
            deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, trade, submitOnly=True)[0]
            deal['receiverA'] = self.receiverA.DealPickup(deal['receiverA'], self.receiverA.pd)
            deal['receiverA'] = self.receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})['dvh']
            deal['ds_receiverA'] = self.ds_receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})['dvh']
            self.broker.waitFor({'brokerId': deal['brokerId'], 'newStateStr': 'Active'})
            deal['receiverA'] = self.receiverA.DealRequestRevision(deal['receiverA'], 'Message 1')
            self.broker.waitFor({'brokerId': deal['brokerId'], 'newStateStr': 'Withdrawn'})
            self.receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr': 'Pending'})
            deal['receiverA'] = self.receiverA.DealRequestRevision(deal['receiverA'], 'Message 2')
            deal['broker'] = self.broker.DealTerminate(deal['brokerId'])
            self.receiverA.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Withdrawn'})
            self.receiverA.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Cancelled'})
            self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Cancelled'})
            self.broker.waitFor({'brokerId': deal['brokerId'], 'newStateStr': 'Withdrawn'})
            print '--',trade,'->','brokerId:',deal['brokerId'],'dealId:',deal['dealId']

    def testBrokerAPI_Revise_ARevise_BrResubmit(self):
        """
        MWTestName = Broker_Revise6
        MWTestProcess = Exported\Broker\BAPI_D2SS_Broker_Revise6.txt
        
        """
        print "\ntestBrokerAPI_Revise_ARevise_BrResubmit"
        for trade in self.trades:
            self.receiverA.defaultLE, self.receiverB.defaultLE = 'SRTBKLEA1', 'SRTBKLEB1'
            self.receiverA.pd = PrivateData(swTradingBookId='Book1').toxml()
            self.receiverB.pd = PrivateData(swTradingBookId='Book1').toxml()
            deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, trade, submitOnly=True)[0]
            deal['receiverA'] = self.receiverA.DealPickup(deal['receiverA'], self.receiverA.pd)
            deal['receiverA'] = self.receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})['dvh']
            deal['ds_receiverA'] = self.ds_receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})['dvh']
            self.broker.waitFor({'brokerId': deal['brokerId'], 'newStateStr': 'Active'})
            deal['receiverB'] = self.receiverB.DealPickup(deal['receiverB'], self.receiverB.pd)
            deal['receiverB'] = self.receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})['dvh']
            deal['ds_receiverB'] = self.ds_receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})['dvh']
            self.broker.waitFor({'brokerId': deal['brokerId'], 'newStateStr': 'Active'})
            deal['receiverA'] = self.receiverA.DealRequestRevision(deal['receiverA'], 'I revise')
            self.broker.waitFor({'brokerId': deal['brokerId'], 'newStateStr': 'Withdrawn'})
            self.receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr': 'Pending'})
            order = [self.receiverA.DealAcceptAffirm, self.receiverB.DealAcceptAffirm]
            deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, trade,
                                            acceptAffirm=True, resubmit=True, brokerId=deal['brokerId'], order=order)[0]
            self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'newStateStr': 'ResubmitPickedUp'})
            self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Accepted'})
            self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'newStateStr': 'AcceptedWithThirdParty'})
            self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Done'})
            self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Released'})
            self.ds_receiverB.waitFor({'dealId': deal['dealId'], 'newStateStr': 'ResubmitPickedUp'})
            self.ds_receiverB.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Accepted'})
            self.ds_receiverB.waitFor({'dealId': deal['dealId'], 'newStateStr': 'AcceptedWithThirdParty'})
            self.ds_receiverB.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Done'})
            self.ds_receiverB.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Released'})
            print '--',trade,'->','brokerId:',deal['brokerId'],'dealId:',deal['dealId']

    def testBrokerAPI_Revise_ARevise_BrResubmit_AccThenAff(self):
        """
        MWTestName = Broker_Revise7
        MWTestProcess = Exported\Broker\BAPI_D2SS_Broker_Revise7.txt
        
        """
        print "\ntestBrokerAPI_Revise_ARevise_BrResubmit_AccThenAff"
        for trade in self.trades:
            self.receiverA.defaultLE, self.receiverB.defaultLE = 'SRTBKLEA1', 'SRTBKLEB1'
            self.receiverA.pd = PrivateData(swTradingBookId='Book1').toxml()
            self.receiverB.pd = PrivateData(swTradingBookId='Book1').toxml()
            deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, trade, submitOnly=True)[0]
            deal['receiverA'] = self.receiverA.DealPickup(deal['receiverA'], self.receiverA.pd)
            deal['receiverA'] = self.receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})['dvh']
            deal['ds_receiverA'] = self.ds_receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})['dvh']
            self.broker.waitFor({'brokerId': deal['brokerId'], 'newStateStr': 'Active'})
            deal['receiverB'] = self.receiverB.DealPickup(deal['receiverB'], self.receiverB.pd)
            deal['receiverB'] = self.receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})['dvh']
            deal['ds_receiverB'] = self.ds_receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})['dvh']
            self.broker.waitFor({'brokerId': deal['brokerId'], 'newStateStr': 'Active'})
            deal['receiverA'] = self.receiverA.DealRequestRevision(deal['receiverA'], 'I revise')
            self.broker.waitFor({'brokerId': deal['brokerId'], 'newStateStr': 'Withdrawn'})
            self.receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr': 'Pending'})
            order = [self.receiverB.DealAccept, self.receiverA.DealAccept, self.receiverB.DealAffirm, self.receiverA.DealAffirm]
            deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, trade,
                                            acceptAffirm=True, resubmit=True, brokerId=deal['brokerId'], order=order)[0]
            self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'newStateStr': 'ResubmitPickedUp'})
            self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Accepted'})
            self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'newStateStr': 'AcceptedWithThirdParty'})
            self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Done'})
            self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Released'})
            self.ds_receiverB.waitFor({'dealId': deal['dealId'], 'newStateStr': 'ResubmitPickedUp'})
            self.ds_receiverB.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Accepted'})
            self.ds_receiverB.waitFor({'dealId': deal['dealId'], 'newStateStr': 'AcceptedWithThirdParty'})
            self.ds_receiverB.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Done'})
            self.ds_receiverB.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Released'})
            print '--',trade,'->','brokerId:',deal['brokerId'],'dealId:',deal['dealId']

    def testBrokerAPI_Revise_ARevise_BrResubmitDiffRec_AccThenAff(self):
        """
        MWTestName = Broker_Revise8
        MWTestProcess = Exported\Broker\BAPI_D2SS_Broker_Revise8.txt
        
        """
        print "\ntestBrokerAPI_Revise_ARevise_BrResubmitDiffRec_AccThenAff"
        for trade in self.trades:
            self.receiverA.defaultLE, self.receiverB.defaultLE = 'SRTBKLEA1', 'SRTBKLEB1'
            self.receiverA.pd = PrivateData(swTradingBookId='Book1').toxml()
            self.receiverB.pd = PrivateData(swTradingBookId='Book1').toxml()
            deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, trade, submitOnly=True)[0]
            deal['receiverA'] = self.receiverA.DealPickup(deal['receiverA'], self.receiverA.pd)
            deal['receiverA'] = self.receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})['dvh']
            deal['ds_receiverA'] = self.ds_receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})['dvh']
            self.broker.waitFor({'brokerId': deal['brokerId'], 'newStateStr': 'Active'})
            deal['receiverB'] = self.receiverB.DealPickup(deal['receiverB'], self.receiverB.pd)
            deal['receiverB'] = self.receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})['dvh']
            deal['ds_receiverB'] = self.ds_receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})['dvh']
            self.broker.waitFor({'brokerId': deal['brokerId'], 'newStateStr': 'Active'})
            deal['receiverA'] = self.receiverA.DealRequestRevision(deal['receiverA'], 'I revise')
            self.broker.waitFor({'brokerId': deal['brokerId'], 'newStateStr': 'Withdrawn'})
            self.receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr': 'Pending'})
            order = [self.receiverB.DealAccept, self.receiverA.DealAccept, self.receiverB.DealAffirm, self.receiverA.DealAffirm]
            deal = CompleteBrokeredDeal(self.broker, self.receiverA2, self.receiverB2, trade,
                                            acceptAffirm=True, resubmit=True, brokerId=deal['brokerId'], order=order)[0]
            self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Accepted'})
            self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'newStateStr': 'AcceptedWithThirdParty'})
            self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Done'})
            self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Released'})
            self.ds_receiverB.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Accepted'})
            self.ds_receiverB.waitFor({'dealId': deal['dealId'], 'newStateStr': 'AcceptedWithThirdParty'})
            self.ds_receiverB.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Done'})
            self.ds_receiverB.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Released'})
            print '--',trade,'->','brokerId:',deal['brokerId'],'dealId:',deal['dealId']

    def testBrokerAPI_Revise_ARevise_BrResubmitWithdraw(self):
        """
        MWTestName = Broker_Revise8
        MWTestProcess = Exported\Broker\BAPI_D2SS_Broker_Revise11.txt
        
        """
        print "\ntestBrokerAPI_Revise_ARevise_BrResubmitWithdraw"
        for trade in self.trades:
            self.receiverA.defaultLE, self.receiverB.defaultLE = 'SRTBKLEA1', 'SRTBKLEB1'
            self.receiverA.pd = PrivateData(swTradingBookId='Book1').toxml()
            self.receiverB.pd = PrivateData(swTradingBookId='Book1').toxml()
            deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, trade, submitOnly=True)[0]
            deal['receiverA'] = self.receiverA.DealPickup(deal['receiverA'], self.receiverA.pd)
            deal['receiverA'] = self.receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})['dvh']
            deal['ds_receiverA'] = self.ds_receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})['dvh']
            self.broker.waitFor({'brokerId': deal['brokerId'], 'newStateStr': 'Active'})
            deal['receiverB'] = self.receiverB.DealPickup(deal['receiverB'], self.receiverB.pd)
            deal['receiverB'] = self.receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})['dvh']
            deal['ds_receiverB'] = self.ds_receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})['dvh']
            self.broker.waitFor({'brokerId': deal['brokerId'], 'newStateStr': 'Active'})
            deal['receiverA'] = self.receiverA.DealRequestRevision(deal['receiverA'], 'I revise')
            self.broker.waitFor({'brokerId': deal['brokerId'], 'newStateStr': 'Withdrawn'})
            self.receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr': 'Pending'})
            
            deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, trade,
                                            resubmit=True, submitOnly=True, brokerId=deal['brokerId'])[0]

            order = [self.receiverA.DealAccept, self.broker.DealWithdraw, self.broker.DealTerminate]

            deal['receiverA'] = self.receiverA.DealAccept(deal['receiverA'], self.receiverA.pd)
            self.broker.DealWithdraw(deal['brokerId'])
            self.broker.DealTerminate(deal['brokerId'])

            self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'newStateStr': 'ResubmitPickedUp'})
            self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Accepted'})
            self.ds_receiverB.waitFor({'dealId': deal['dealId'], 'newStateStr': 'ResubmitPickedUp'})
            self.ds_receiverB.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Cancelled'})
            print '--',trade,'->','brokerId:',deal['brokerId'],'dealId:',deal['dealId']

    def testBrokerAPI_Biamend_MultipleBiamends(self):
        """
        MWTestName = Brk_ABimd_BWithdr_ABiamd_Rel
        MWTestProcess = Exported\Migration\Brk_ABimd_BWithdr_ABiamd_Rel.txt
        
        """
        print "\ntestBrokerAPI_Biamend_MultipleBiamends"
        for trade in self.trades:
            self.receiverA.defaultLE, self.receiverB.defaultLE = 'SRTBKLEA1', 'SRTBKLEB1'
            self.receiverA.pd = PrivateData(swTradingBookId='Book1').toxml()
            self.receiverB.pd = PrivateData(swTradingBookId='Book1').toxml()
            order = [self.receiverA.DealPickup, self.receiverB.DealPickup, self.receiverB.DealAcceptAffirm, self.receiverA.DealAcceptAffirm]
            deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, trade, order=order)[0]
            brokerId = deal['brokerId']
            self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Accepted'})
            self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'newStateStr': 'AcceptedWithThirdParty'})
            self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'newStateStr': 'CptyAffirm'})
            self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Done'})
            self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Released'})
            self.ds_receiverB.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Accepted'})
            self.ds_receiverB.waitFor({'dealId': deal['dealId'], 'newStateStr': 'AcceptedWithThirdParty'})
            self.ds_receiverB.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Affirm'})
            self.ds_receiverB.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Done'})
            self.ds_receiverB.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Released'})
            
            # Perform biamendment
            swml = self.receiverA.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['receiverA'])
            amendArgs = self.amendments[GetValue(swml, '//swml:swProductType')]
            deal = CompleteAmendment(self.receiverA, self.receiverB, deal['receiverA'], '', submitOnly=True, override=amendArgs)[0]
            self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'contractState': 'Amended', 'newStateStr': 'Sent'})

            deal['receiver'] = self.receiverB.DealPickup(deal['receiver'], self.receiverB.pd)
            self.ds_receiverB.waitFor({'dealId': deal['dealId'], 'contractState': 'Amended', 'newStateStr': 'PickedUp'})
            deal['sender'] = self.receiverA.waitFor({'dealId': deal['dealId'], 'newState': swig_pyapi.SWDS_AwaitingCptyAction})['dvh']
            
            deal['receiver'] = self.receiverB.DealWithdraw(deal['receiver'])
            deal['sender'] = self.receiverA.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Cancelled'})['dvh']
            self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'contractState': 'Amended', 'newStateStr': 'Cancelled'})
            deal['sender'] = self.receiverA.DealAcknowledge(deal['sender'])
            self.ds_receiverB.waitFor({'dealId': deal['dealId'], 'contractState': 'Amended', 'newStateStr': 'Withdrawn'})

            deal = CompleteAmendment(self.receiverA, self.receiverB, deal['sender'], '', override=amendArgs)[0]
            self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'contractState': 'Amended', 'newStateStr': 'Done'})
            self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'contractState': 'Amended', 'newStateStr': 'Released'})
            self.ds_receiverB.waitFor({'dealId': deal['dealId'], 'contractState': 'Amended', 'newStateStr': 'PickedUp'})
            self.ds_receiverB.waitFor({'dealId': deal['dealId'], 'contractState': 'Amended', 'newStateStr': 'Done'})
            self.ds_receiverB.waitFor({'dealId': deal['dealId'], 'contractState': 'Amended', 'newStateStr': 'Released'})

            # Checks
            swml = self.receiverA.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
            self.assertEqual(GetValue(swml, '//swml:swTradeStatus'), "Amended")
            # FIXME: Check amendments XPaths and values
            
            print '--',trade,'->','brokerId:',brokerId,'dealId:',deal['dealId']

    def testBrokerAPI_Uniamend_AUniPostRelease(self):
        """
        MWTestName = SideAUniamend
        MWTestProcess = Exported\Migration\SideAUniamend_D2SS.txt
        
        """
        print "\ntestBrokerAPI_Uniamend_AUniPostRelease"
        for trade in self.trades:
            self.receiverA.defaultLE, self.receiverB.defaultLE = 'SRTBKLEA1', 'SRTBKLEB1'
            self.receiverA.pd = PrivateData(swTradingBookId='Book1').toxml()
            self.receiverB.pd = PrivateData(swTradingBookId='Book1').toxml()
            order = [self.receiverA.DealPickup, self.receiverB.DealPickup, self.receiverB.DealAcceptAffirm, self.receiverA.DealAcceptAffirm]
            deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, trade, order=order)[0]
            brokerId = deal['brokerId']
            self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Accepted'})
            self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'newStateStr': 'AcceptedWithThirdParty'})
            self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'newStateStr': 'CptyAffirm'})
            self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Done'})
            self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Released'})
            self.ds_receiverB.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Accepted'})
            self.ds_receiverB.waitFor({'dealId': deal['dealId'], 'newStateStr': 'AcceptedWithThirdParty'})
            self.ds_receiverB.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Affirm'})
            self.ds_receiverB.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Done'})
            self.ds_receiverB.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Released'})

            salesCredit = '40000'
            privTradeId = 'TEST12'
            self.receiverA.DealUpdatePrivateData(deal['receiverA'], SinkUpdate(swPrivateData(swSalesCredit=salesCredit, swPrivateTradeId=privTradeId)))
            dvh = self.receiverA.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
            swml = self.receiverA.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, dvh)
            self.assertEqual(GetValue(swml, '//swml:swPrivateData/swml:swSalesCredit'), salesCredit)
            self.assertEqual(GetValue(swml, '//swml:swPrivateData/swml:swPrivateTradeId'), privTradeId)
            
            print '--',trade,'->','brokerId:',brokerId,'dealId:',deal['dealId']

    def testBrokerAPI_Uniamend_AEachStep(self):
        """
        MWTestName = SidesUniamendPrePickupRelease
        MWTestProcess = Exported\Migration\SidesUniamendPrePickupRelease.txt

        MWTestName = SidesUniamendPostPickupRelease
        MWTestProcess = Exported\Migration\SidesUniamendPostPickupRelease.txt

        MWTestName = SideAUniamendEachStep
        MWTestProcess = Exported\Migration\SideAUniamendEachStep.txt

        MWTestName = SideADealSinkUpdatePostRelease
        MWTestProcess = Exported\Migration\SideADealSinkUpdatePostRelease.txt

        MWTestName = brk_SideAUpdateIntPrePickup
        MWTestProcess = Exported\Migration\BAPI_API2API_Misc1.txt
        
        """
        print "\ntestBrokerAPI_Uniamend_AEachStep"
        for trade in self.trades:
            self.receiverA.defaultLE, self.receiverB.defaultLE = 'SRTBKLEA1', 'SRTBKLEB1'
            self.receiverA.pd = PrivateData(swTradingBookId='Book1').toxml()
            self.receiverB.pd = PrivateData(swTradingBookId='Book1').toxml()
            deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, trade, submitOnly=True)[0]

            with AssertAPIError(swig_pyapi.SWERR_ActionUnavailable):
                self.receiverA.DealUpdatePrivateData(deal['receiverA'], SinkUpdate(swPrivateData(swSalesCredit=6420.19)))
            
            deal['receiverA'] = self.receiverA.DealPickup(deal['receiverA'], self.receiverA.pd)
            deal['receiverA'] = self.receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})['dvh']
            deal['ds_receiverA'] = self.ds_receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})['dvh']

            self.receiverA.DealUpdatePrivateData(deal['receiverA'], SinkUpdate(swPrivateData(swSalesCredit=6420.19)))
            deal['receiverA'] = self.receiverA.waitFor({'dealId':deal['dealId'], 'newState': swig_pyapi.SWDS_DealUpdated})['dvh']
            dvh = self.receiverA.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
            swml = self.receiverA.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, dvh)
            self.assertEqual(GetValue(swml, '//swml:swPrivateData/swml:swSalesCredit'), "6420.19")
            
            deal['receiverA'] = self.receiverA.DealAccept(deal['receiverA'], self.receiverA.pd)

            self.receiverA.DealUpdatePrivateData(deal['receiverA'], SinkUpdate(swPrivateData(swSalesCredit=6420.20)))
            dvh = self.receiverA.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
            swml = self.receiverA.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, dvh)
            self.assertEqual(GetValue(swml, '//swml:swPrivateData/swml:swSalesCredit'), "6420.2")
            
            deal['receiverB'] = self.receiverB.DealPickup(deal['receiverB'], self.receiverB.pd)
            deal['receiverB'] = self.receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})['dvh']
            deal['ds_receiverB'] = self.ds_receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})['dvh']
            
            deal['receiverB'] = self.receiverB.DealAccept(deal['receiverB'], self.receiverB.pd)
            deal['receiverB'] = self.receiverB.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Accepted'})['dvh']
            deal['receiverB'] = self.receiverB.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'AcceptedWithThirdParty'})['dvh']
            deal['ds_receiverB'] = self.ds_receiverB.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Accepted'})['dvh']
            deal['ds_receiverB'] = self.ds_receiverB.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'AcceptedWithThirdParty'})['dvh']
            deal['receiverA'] = self.receiverA.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Accepted'})['dvh']
            deal['receiverA'] = self.receiverA.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'AcceptedWithThirdParty'})['dvh']
            deal['ds_receiverA'] = self.ds_receiverA.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Accepted'})['dvh']
            deal['ds_receiverA'] = self.ds_receiverA.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'AcceptedWithThirdParty'})['dvh']
            
            deal['receiverB'] = self.receiverB.DealAffirm(deal['receiverB'], '', self.receiverB.pd, '')
            self.receiverB.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Affirm'})
            self.ds_receiverB.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Affirm'})
            
            deal['receiverA'] = self.receiverA.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
            deal['receiverA'] = self.receiverA.DealAffirm(deal['receiverA'], '', self.receiverA.pd, '')
            self.receiverA.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'CptyAffirm'})
            self.receiverA.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})
            deal['receiverB'] = self.receiverB.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})['dvh']
            self.ds_receiverA.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})
            self.ds_receiverB.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})

            self.receiverA.DealUpdatePrivateData(deal['receiverA'], SinkUpdate(swPrivateData(swSalesCredit=6420.21)))
            deal['receiverA'] = self.receiverA.waitFor({'dealId':deal['dealId'], 'newState': swig_pyapi.SWDS_DealUpdated})['dvh']
            dvh = self.receiverA.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
            swml = self.receiverA.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, dvh)
            self.assertEqual(GetValue(swml, '//swml:swPrivateData/swml:swSalesCredit'), "6420.21")
            
            deal['receiverA'] = self.receiverA.DealRelease(deal['receiverA'], self.receiverA.pd)
            self.receiverA.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
            self.ds_receiverA.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})

            self.receiverA.DealUpdatePrivateData(deal['receiverA'], SinkUpdate(swPrivateData(swSalesCredit=6420.22)))
            dvh = self.receiverA.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
            swml = self.receiverA.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, dvh)
            self.assertEqual(GetValue(swml, '//swml:swPrivateData/swml:swSalesCredit'), "6420.22")
            
            deal['receiverB'] = self.receiverB.DealRelease(deal['receiverB'], self.receiverB.pd)
            self.receiverB.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
            self.ds_receiverB.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})

            deal['receiverA'] = self.receiverA.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
            self.receiverA.DealUpdatePrivateData(deal['receiverA'], SinkUpdate(swPrivateData(swSalesCredit=6420.23)))
            deal['receiverA'] = self.receiverA.waitFor({'dealId':deal['dealId'], 'newState': swig_pyapi.SWDS_DealUpdated})['dvh']
            dvh = self.receiverA.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
            swml = self.receiverA.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, dvh)
            self.assertEqual(GetValue(swml, '//swml:swPrivateData/swml:swSalesCredit'), "6420.23")
            
            deal['ds_receiverA'] = self.ds_receiverA.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
            self.ds_receiverA.DealUpdatePrivateData(deal['ds_receiverA'], SinkUpdate(swPrivateData(swSalesCredit=6420.24)))
            deal['receiverA'] = self.receiverA.waitFor({'dealId':deal['dealId'], 'newState': swig_pyapi.SWDS_DealUpdated})['dvh']
            dvh = self.receiverA.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
            swml = self.receiverA.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, dvh)
            self.assertEqual(GetValue(swml, '//swml:swPrivateData/swml:swSalesCredit'), "6420.24")
            
            print '--',trade,'->','brokerId:',deal['brokerId'],'dealId:',deal['dealId']
            
            
if __name__ == "__main__":
    main_test()
