# A pyapi implementation of QTP Process Sheet: c:\Perforce\testing\MarkitWire_QTP\TestProcesses\Broker_SwaptionExercise.xls - Done

import __builtin__
from pyapi.util import *
from datetime import date, timedelta
import calendar
from pyapi.swxml import SetValue, GetValue, Parse, Print
from pyapi.deal import CompleteBrokeredDeal, CompleteSwaptionCashExercise, CompleteSwaptionPhysicalExercise
from pyapi.mwxml.mwPrivateData import *
from pyapi.mwxml.mwSinkQuery import *
from pyapi.mwxml.mwSinkUpdate import *

class Test__BrokerAPI_Exercise(PyAPITestCase):
    """ These tests correspond to ALM tests root\QTPTests\00 RegressionTestsByStream\Rates\BAPI\BAPI_Rates
    """
    users = {'broker':           'SRTbrokerAbr1',
             'receiverA':        'SRTbankAdapi1',
             'ds_receiverA':     'SRTbankAds1',
             'receiverB':        'SRTbankBdapi1',
             'ds_receiverB':     'SRTbankBds1'}

    print '\nTest__BrokerAPI_Exercise'
    try:
        trades = __builtin__.test_trades
    except AttributeError, e:
        print 'WARNING: Using local trade data file'
        trades = ('{{M:\MarkitWire_QTP\TradeData\SWBML\Swaption\28200 Swaption_CHF_swbml_421.xml.swbml.xml}}',)

    amendments = {'SingleCurrencyInterestRateSwap': {'//fpml:fixedRateSchedule/fpml:initialValue': 0.0156},
                  'OIS' :                           {'//fpml:fixedRateSchedule/fpml:initialValue': 0.02262},
                  'Single Currency Basis Swap':     {'//fpml:swapStream[1]//fpml:notionalStepSchedule/fpml:initialValue': 120000001,
                                                     '//fpml:swapStream[2]//fpml:notionalStepSchedule/fpml:initialValue': 120000001},
                  'CapFloor':                       {'//fpml:notionalStepSchedule/fpml:initialValue': 120000001},
                  'Swaption':                       {'//fpml:fixedRateSchedule/fpml:initialValue': 0.0156},
                  'FRA':                            {'//fpml:notional/fpml:amount': 1999999999.99}}
    
    def testBrokerAPI_Exercise_SwaptionCashExercise(self):
        """
        MWTestName = SwaptionCashExercise_A
        MWTestProcess = Exported\Migration\SwaptionCashExercise_A.txt
        """
        print "\ntestBrokerAPI_Exercise_SwaptionCashExercise"
        for trade in self.trades:
            self.receiverA.defaultLE, self.receiverB.defaultLE = 'SRTBKLEA1', 'SRTBKLEB1'
            self.receiverA.pd = PrivateData(swTradingBookId='Book1').toxml()
            self.receiverB.pd = PrivateData(swTradingBookId='Book1').toxml()
            deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, trade)[0]
            brokerId = deal['brokerId']
            self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Accepted'})
            self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'newStateStr': 'AcceptedWithThirdParty'})
            self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Done'})
            self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Released'})
            self.ds_receiverB.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Accepted'})
            self.ds_receiverB.waitFor({'dealId': deal['dealId'], 'newStateStr': 'AcceptedWithThirdParty'})
            self.ds_receiverB.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Done'})
            self.ds_receiverB.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Released'})

            deal = CompleteSwaptionCashExercise(self.receiverA, self.receiverB, deal['receiverA'])[0]
            self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'contractState': 'Exercised-Cash', 'newStateStr': 'Sent'})
            self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'contractState': 'Exercised-Cash', 'newStateStr': 'Done'})
            self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'contractState': 'Exercised-Cash', 'newStateStr': 'Released'})
            self.ds_receiverB.waitFor({'dealId': deal['dealId'], 'contractState': 'Exercised-Cash', 'newStateStr': 'PickedUp'})
            self.ds_receiverB.waitFor({'dealId': deal['dealId'], 'contractState': 'Exercised-Cash', 'newStateStr': 'Done'})
            self.ds_receiverB.waitFor({'dealId': deal['dealId'], 'contractState': 'Exercised-Cash', 'newStateStr': 'Released'})
            print '--',trade,'->','brokerId:',brokerId,'dealId:',deal['dealId']

    def testBrokerAPI_Exercise_SwaptionPhysicalExercise(self):
        """
        MWTestName = 
        MWTestProcess = Exported\Migration\SwaptionPhysicalExercise_A.txt
        """
        print "\ntestBrokerAPI_Exercise_SwaptionPhysicalExercise"
        for trade in self.trades:
            self.receiverA.verbose = True
            self.receiverA.defaultLE, self.receiverB.defaultLE = 'SRTBKLEA1', 'SRTBKLEB1'
            self.receiverA.pd = PrivateData(swTradingBookId='Book1').toxml()
            self.receiverB.pd = PrivateData(swTradingBookId='Book1').toxml()
            deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, trade)[0]
            brokerId = deal['brokerId']
            self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Accepted'})
            self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'newStateStr': 'AcceptedWithThirdParty'})
            self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Done'})
            self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Released'})
            self.ds_receiverB.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Accepted'})
            self.ds_receiverB.waitFor({'dealId': deal['dealId'], 'newStateStr': 'AcceptedWithThirdParty'})
            self.ds_receiverB.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Done'})
            self.ds_receiverB.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Released'})

            deal = CompleteSwaptionPhysicalExercise(self.receiverA, self.receiverB, deal['receiverA'])[0]
            self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'contractState': 'Exercised-Physical', 'newStateStr': 'Sent'})
            self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'contractState': 'Exercised-Physical', 'newStateStr': 'Done'})
            self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'contractState': 'Exercised-Physical', 'newStateStr': 'Released'})
            self.ds_receiverB.waitFor({'dealId': deal['dealId'], 'contractState': 'Exercised-Physical', 'newStateStr': 'PickedUp'})
            self.ds_receiverB.waitFor({'dealId': deal['dealId'], 'contractState': 'Exercised-Physical', 'newStateStr': 'Done'})
            self.ds_receiverB.waitFor({'dealId': deal['dealId'], 'contractState': 'Exercised-Physical', 'newStateStr': 'Released'})

            irs = {}
            irs['dealId'] = self.receiverA.waitFor({'contractState' : 'New', 'linkId': deal['dealId']})['dealId']
            print '--',trade,'->','brokerId:',brokerId,'dealId:',deal['dealId'],'created IRS:',irs['dealId']
            
if __name__ == "__main__":
    main_test()
