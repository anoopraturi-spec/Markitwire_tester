# A pyapi implementation of QTP Process Sheet: c:\Perforce\testing\MarkitWire_QTP\TestProcesses\BAPI_Accept_Process Sheet.xls - Done
# A pyapi implementation of QTP Process Sheet: c:\Perforce\testing\MarkitWire_QTP\TestProcesses\BAPI_API2API_Accept.xls - Done
# A pyapi implementation of QTP Process Sheet: c:\Perforce\testing\MarkitWire_QTP\TestProcesses\BAPI_API2API_Pull_Processes.xls - Done
# A pyapi implementation of QTP Process Sheet: c:\Perforce\testing\MarkitWire_QTP\TestProcesses\BAPI_API2API_Reject_Process.xls - Done

import __builtin__
from pyapi.util import *
from pyapi.deal import CompleteBrokeredDeal
from pyapi.mwxml.mwPrivateData import *
import sys
from StringIO import StringIO

class NullIO(StringIO):
    def write(self, txt):
        pass

class Test__BrokerAPI_NewDeal(PyAPITestCase):
    """ These tests correspond to ALM tests root\QTPTests\00 RegressionTestsByStream\Rates\BAPI\BAPI_Rates
    """
    users = {'broker':           'SRTbrokerAbr1',
             'receiverA':        'SRTbankAdapi1',
             'receiverA2':       'SRTbankAdapi2',
             'ds_receiverA':     'SRTbankAds1',
             'receiverB':        'SRTbankBdapi1',
             'ds_receiverB':     'SRTbankBds1'}

    print '\nTest__BrokerAPI_NewDeal'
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



    def showNotifications(self, dealId):
        for who in self.users.keys():
            session = self.__dict__[who]
            #print'User:' + who
            for i in xrange(1,5):
                try:
                    sys.stdout = NullIO()
                    notif = session.waitFor({'dealId':dealId})
                    sys.stdout = sys.__stdout__
                    print 'self.' + who + '.waitFor(', notif, ')'
                except PyAPIError:
                    #print 'No more found'
                    pass

    def waitFor(self):
        print 'using local waitFor'

    def testBrokerAPI_NewDeal_Accept_Affirm(self):
        """
        MWTestName = Br_A_AccAff_B_Pick_A_PullAff_B_Aff_Both_Rel
        MWTestProcess = Exported\Migration\BAPI_API2API_Accept1.txt

        MWTestName = Br_A_AccAff_LatRel_B_AccAff_LatRel_a
        MWTestProcess = Exported\Migration\BAPI_API2API_Accept5.txt

        MWTestName = Br_A_B_AccAffRel_RepeatedDeals
        MWTestProcess = Exported\Migration\BAPI_API2API_Accept8.txt
        
        """
        print "\ntestBrokerAPI_NewDeal_Accept_Affirm"
        for trade in self.trades:
            #self.ds_receiverB.verbose = True
            self.receiverA.defaultLE, self.receiverB.defaultLE = 'SRTBKLEA1', 'SRTBKLEB1'
            self.receiverA.pd = PrivateData(swTradingBookId='Book1').toxml()
            self.receiverB.pd = PrivateData(swTradingBookId='Book1').toxml()
            deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, trade, submitOnly=True)[0]
            deal['receiverA'] = self.receiverA.DealPickup(deal['receiverA'], self.receiverA.pd)
            #self.showMeNotifications(deal['dealId'])

            self.showNotifications(deal['dealId'])

            deal['receiverA'] = self.receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})['dvh']
            #deal['ds_receiverA'] = self.ds_receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})['dvh']
            deal['receiverA'] = self.receiverA.DealAccept(deal['receiverA'], self.receiverA.pd)
            deal['receiverB'] = self.receiverB.DealPickup(deal['receiverB'], self.receiverB.pd)
            deal['receiverB'] = self.receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})['dvh']
            #deal['ds_receiverB'] = self.ds_receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})['dvh']
            deal['receiverB'] = self.receiverB.DealAccept(deal['receiverB'], self.receiverB.pd)
            deal['receiverB'] = self.receiverB.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Accepted'})['dvh']
            deal['receiverB'] = self.receiverB.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'AcceptedWithThirdParty'})['dvh']
            #deal['ds_receiverB'] = self.ds_receiverB.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Accepted'})['dvh']
            #deal['ds_receiverB'] = self.ds_receiverB.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'AcceptedWithThirdParty'})['dvh']

            deal['receiverA'] = self.receiverA.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Accepted'})['dvh']
            deal['receiverA'] = self.receiverA.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'AcceptedWithThirdParty'})['dvh']
            #deal['ds_receiverA'] = self.ds_receiverA.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Accepted'})['dvh']
            #deal['ds_receiverA'] = self.ds_receiverA.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'AcceptedWithThirdParty'})['dvh']
            deal['receiverB'] = self.receiverB.DealAffirm(deal['receiverB'], '', self.receiverB.pd, '')
            self.receiverB.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Affirm'})
            #self.ds_receiverB.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Affirm'})
            deal['receiverA'] = self.receiverA.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
            deal['receiverA'] = self.receiverA.DealAffirm(deal['receiverA'], '', self.receiverA.pd, '')
            self.receiverA.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'CptyAffirm'})
            self.receiverA.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})
            deal['receiverB'] = self.receiverB.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})['dvh']
            self.ds_receiverA.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})
            self.ds_receiverB.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})
            deal['receiverA'] = self.receiverA.DealRelease(deal['receiverA'], self.receiverA.pd)
            self.receiverA.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
            #self.ds_receiverA.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
            deal['receiverB'] = self.receiverB.DealRelease(deal['receiverB'], self.receiverB.pd)
            self.receiverB.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
            #self.ds_receiverB.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
            print '--',trade,'->','brokerId:',deal['brokerId'],'dealId:',deal['dealId']




if __name__ == "__main__":
    main_test()
