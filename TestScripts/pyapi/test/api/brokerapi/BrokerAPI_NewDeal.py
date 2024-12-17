# A pyapi implementation of QTP Process Sheet: c:\Perforce\testing\MarkitWire_QTP\TestProcesses\BAPI_Accept_Process Sheet.xls - Done
# A pyapi implementation of QTP Process Sheet: c:\Perforce\testing\MarkitWire_QTP\TestProcesses\BAPI_API2API_Accept.xls - Done
# A pyapi implementation of QTP Process Sheet: c:\Perforce\testing\MarkitWire_QTP\TestProcesses\BAPI_API2API_Pull_Processes.xls - Done
# A pyapi implementation of QTP Process Sheet: c:\Perforce\testing\MarkitWire_QTP\TestProcesses\BAPI_API2API_Reject_Process.xls - Done

import __builtin__
from pyapi.util import *
from pyapi.deal import CompleteBrokeredDeal
from pyapi.mwxml.mwPrivateData import *

class Test__BrokerAPI_NewDeal(PyAPITestCase):
    """ These tests correspond to ALM tests root\QTPTests\00 RegressionTestsByStream\Rates\BAPI\BAPI_Rates
    """
    users = {'broker':           'SRTbrokerAbr1',
             'receiverA':        'SRTbankAdapi1',
             'receiverA2':        'SRTbankAdapi2',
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
            self.receiverA.defaultLE, self.receiverB.defaultLE = 'SRTBKLEA1', 'SRTBKLEB1'
            self.receiverA.pd = PrivateData(swTradingBookId='Book1').toxml()
            self.receiverB.pd = PrivateData(swTradingBookId='Book1').toxml()
            deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, trade, submitOnly=True)[0]
            deal['receiverA'] = self.receiverA.DealPickup(deal['receiverA'], self.receiverA.pd)
            deal['receiverA'] = self.receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})['dvh']
            deal['ds_receiverA'] = self.ds_receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})['dvh']
            deal['receiverA'] = self.receiverA.DealAccept(deal['receiverA'], self.receiverA.pd)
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
            deal['receiverA'] = self.receiverA.DealRelease(deal['receiverA'], self.receiverA.pd)
            self.receiverA.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
            self.ds_receiverA.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
            deal['receiverB'] = self.receiverB.DealRelease(deal['receiverB'], self.receiverB.pd)
            self.receiverB.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
            self.ds_receiverB.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
            print '--',trade,'->','brokerId:',deal['brokerId'],'dealId:',deal['dealId']

    def testBrokerAPI_NewDeal_AcceptAffirm(self):
        """
        MWTestName = Br_A_B_AccAffReleased
        MWTestProcess = Exported\Migration\BAPI_API2API_Accept2.txt

        MWTestName = Br_A_PickAcc_B_PickAccAff_A_AffRel_B_Rel
        MWTestProcess = Exported\Migration\BAPI_API2API_Accept3.txt

        MWTestName = Br_A_AccAff_B_AccAff_Both_Rel
        MWTestProcess = Exported\Migration\BAPI_API2API_Accept4.txt

        MWTestName = Br_A_AccAff_LatRel_B_AccAff_LatRel_b
        MWTestProcess = Exported\Migration\BAPI_API2API_Accept6.txt
        
        MWTestName = Br_A_AccAff_LatRel_B_AccAff_LatRel_c
        MWTestProcess = Exported\Migration\BAPI_API2API_Accept7.txt

        MWTestName = Br_A_AccAff_B_Mod_Acc_Aff
        MWTestProcess = Exported\Migration\BAPI_API2API_Accept9.txt
        
        """
        print "\ntestBrokerAPI_NewDeal_AcceptAffirm"
        for trade in self.trades:
            self.receiverA.defaultLE, self.receiverB.defaultLE = 'SRTBKLEA1', 'SRTBKLEB1'
            self.receiverA.pd = PrivateData(swTradingBookId='Book1').toxml()
            self.receiverB.pd = PrivateData(swTradingBookId='Book1').toxml()
            deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, trade, submitOnly=True)[0]
            deal['receiverA'] = self.receiverA.DealPickup(deal['receiverA'], self.receiverA.pd)
            deal['receiverA'] = self.receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})['dvh']
            deal['ds_receiverA'] = self.ds_receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})['dvh']
            deal['receiverA'] = self.receiverA.DealAcceptAffirm(deal['receiverA'], self.receiverA.pd)
            deal['receiverB'] = self.receiverB.DealPickup(deal['receiverB'], self.receiverB.pd)
            deal['receiverB'] = self.receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})['dvh']
            deal['ds_receiverB'] = self.ds_receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})['dvh']
            deal['receiverB'] = self.receiverB.DealAcceptAffirm(deal['receiverB'], self.receiverB.pd)
            deal['receiverB'] = self.receiverB.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Accepted'})['dvh']
            deal['receiverB'] = self.receiverB.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'AcceptedWithThirdParty'})['dvh']
            deal['ds_receiverB'] = self.ds_receiverB.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Accepted'})['dvh']
            deal['ds_receiverB'] = self.ds_receiverB.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'AcceptedWithThirdParty'})['dvh']
            deal['receiverA'] = self.receiverA.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Accepted'})['dvh']
            deal['receiverA'] = self.receiverA.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'AcceptedWithThirdParty'})['dvh']
            deal['ds_receiverA'] = self.ds_receiverA.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Accepted'})['dvh']
            deal['ds_receiverA'] = self.ds_receiverA.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'AcceptedWithThirdParty'})['dvh']
            deal['receiverA'] = self.receiverA.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})['dvh']
            deal['receiverB'] = self.receiverB.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})['dvh']
            self.ds_receiverA.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})
            self.ds_receiverB.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})
            with AssertAPIError(swig_pyapi.SWERR_ActionUnavailable):
                self.broker.DealWithdraw(deal['brokerId'])
                self.broker.DealTerminate(deal['brokerId'])
            deal['receiverA'] = self.receiverA.DealRelease(deal['receiverA'], self.receiverA.pd)
            self.receiverA.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
            self.ds_receiverA.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
            deal['receiverB'] = self.receiverB.DealRelease(deal['receiverB'], self.receiverB.pd)
            self.receiverB.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
            self.ds_receiverB.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
            print '--',trade,'->','brokerId:',deal['brokerId'],'dealId:',deal['dealId']

    def testBrokerAPI_NewDeal_AAcc_BAccAff_AAff(self):
        """
        MWTestName = Br_A_AccAff_B_AccAff_Both_Rel
        MWTestProcess = Exported\Migration\BAPI_API2API_Accept3.txt
        
        """
        print "\ntestBrokerAPI_NewDeal_AAcc_BAccAff_AAff"
        for trade in self.trades:
            self.receiverA.defaultLE, self.receiverB.defaultLE = 'SRTBKLEA1', 'SRTBKLEB1'
            self.receiverA.pd = PrivateData(swTradingBookId='Book1').toxml()
            self.receiverB.pd = PrivateData(swTradingBookId='Book1').toxml()
            deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, trade, submitOnly=True)[0]
            deal['receiverA'] = self.receiverA.DealPickup(deal['receiverA'], self.receiverA.pd)
            deal['receiverA'] = self.receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})['dvh']
            deal['ds_receiverA'] = self.ds_receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})['dvh']
            deal['receiverA'] = self.receiverA.DealAccept(deal['receiverA'], self.receiverA.pd)
            deal['receiverB'] = self.receiverB.DealPickup(deal['receiverB'], self.receiverB.pd)
            deal['receiverB'] = self.receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})['dvh']
            deal['ds_receiverB'] = self.ds_receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})['dvh']
            deal['receiverB'] = self.receiverB.DealAcceptAffirm(deal['receiverB'], self.receiverB.pd)
            deal['receiverB'] = self.receiverB.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Accepted'})['dvh']
            deal['receiverB'] = self.receiverB.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'AcceptedWithThirdParty'})['dvh']
            deal['ds_receiverB'] = self.ds_receiverB.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Accepted'})['dvh']
            deal['ds_receiverB'] = self.ds_receiverB.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'AcceptedWithThirdParty'})['dvh']
            deal['receiverA'] = self.receiverA.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Accepted'})['dvh']
            deal['receiverA'] = self.receiverA.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'AcceptedWithThirdParty'})['dvh']
            deal['ds_receiverA'] = self.ds_receiverA.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Accepted'})['dvh']
            deal['ds_receiverA'] = self.ds_receiverA.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'AcceptedWithThirdParty'})['dvh']
            deal['receiverA'] = self.receiverA.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
            deal['receiverA'] = self.receiverA.DealAffirm(deal['receiverA'], '', self.receiverA.pd, '')
            self.receiverA.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'CptyAffirm'})
            self.receiverA.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})
            deal['receiverB'] = self.receiverB.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})['dvh']
            self.ds_receiverA.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})
            self.ds_receiverB.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})
            deal['receiverA'] = self.receiverA.DealRelease(deal['receiverA'], self.receiverA.pd)
            self.receiverA.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
            self.ds_receiverA.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
            deal['receiverB'] = self.receiverB.DealRelease(deal['receiverB'], self.receiverB.pd)
            self.receiverB.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
            self.ds_receiverB.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
            print '--',trade,'->','brokerId:',deal['brokerId'],'dealId:',deal['dealId']

    def testBrokerAPI_NewDeal_APullPostAccept(self):
        """
        MWTestName = Br_A_AccAff_B_AccAff_Both_Rel
        MWTestProcess = Exported\Migration\BAPI_API2API_Accept3.txt
        
        """
        print "\ntestBrokerAPI_NewDeal_APullPostAccept"
        for trade in self.trades:
            self.receiverA.defaultLE, self.receiverB.defaultLE = 'SRTBKLEA1', 'SRTBKLEB1'
            self.receiverA.pd = PrivateData(swTradingBookId='Book1').toxml()
            self.receiverB.pd = PrivateData(swTradingBookId='Book1').toxml()
            deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, trade, submitOnly=True)[0]
            deal['receiverA'] = self.receiverA.DealPickup(deal['receiverA'], self.receiverA.pd)
            deal['receiverA'] = self.receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})['dvh']
            deal['ds_receiverA'] = self.ds_receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})['dvh']
            deal['receiverA'] = self.receiverA.DealAcceptAffirm(deal['receiverA'], self.receiverA.pd)
            self.receiverA.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Accepted'})
            self.ds_receiverA.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Accepted'})
            deal['receiverA'] = self.receiverA.DealPull(deal['receiverA'])
            deal['receiverB'] = self.receiverB.DealPickup(deal['receiverB'], self.receiverB.pd)
            deal['receiverB'] = self.receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})['dvh']
            deal['ds_receiverB'] = self.ds_receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})['dvh']
            deal['receiverB'] = self.receiverB.DealAcceptAffirm(deal['receiverB'], self.receiverB.pd)
            self.receiverB.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Accepted'})
            self.receiverB.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'AcceptedWithThirdParty'})
            self.receiverB.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Affirm'})
            self.ds_receiverB.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Accepted'})
            self.ds_receiverB.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'AcceptedWithThirdParty'})
            self.ds_receiverB.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Affirm'})
            self.receiverA.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'AcceptedWithThirdParty'})
            self.receiverA.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'CptyAffirm'})
            self.ds_receiverA.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'AcceptedWithThirdParty'})
            self.ds_receiverA.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'CptyAffirm'})
            deal['receiverA'] = self.receiverA.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
            deal['receiverA'] = self.receiverA.DealAffirm(deal['receiverA'], '', self.receiverA.pd, '')
            deal['receiverA'] = self.receiverA.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})['dvh']
            self.ds_receiverA.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})
            deal['receiverB'] = self.receiverB.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})['dvh']
            self.ds_receiverB.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})
            deal['receiverA'] = self.receiverA.DealRelease(deal['receiverA'], self.receiverA.pd)
            self.receiverA.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
            self.ds_receiverA.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
            deal['receiverB'] = self.receiverB.DealRelease(deal['receiverB'], self.receiverB.pd)
            self.receiverB.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
            self.ds_receiverB.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
            print '--',trade,'->','brokerId:',deal['brokerId'],'dealId:',deal['dealId']

    def testBrokerAPI_NewDeal_APullTransferPostAccept(self):
        """
        MWTestName = Br_A_AccAff_B_AccAff_Both_Rel
        MWTestProcess = Exported\Migration\BAPI_API2API_Accept3.txt
        
        """
        print "\ntestBrokerAPI_NewDeal_APullTransferPostAccept"
        for trade in self.trades:
            self.receiverA.defaultLE, self.receiverA2.defaultLE, self.receiverB.defaultLE = 'SRTBKLEA1', 'SRTBKLEA1', 'SRTBKLEB1'
            self.receiverA.pd = PrivateData(swTradingBookId='Book1').toxml()
            self.receiverA2.pd = PrivateData(swTradingBookId='Book1').toxml()
            self.receiverB.pd = PrivateData(swTradingBookId='Book1').toxml()
            deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, trade, submitOnly=True)[0]
            deal['receiverA'] = self.receiverA.DealPickup(deal['receiverA'], self.receiverA.pd)
            deal['receiverA'] = self.receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})['dvh']
            deal['ds_receiverA'] = self.ds_receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})['dvh']
            deal['receiverA'] = self.receiverA.DealAcceptAffirm(deal['receiverA'], self.receiverA.pd)
            self.receiverA.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Accepted'})
            self.ds_receiverA.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Accepted'})
            deal['receiverA'] = self.receiverA.DealPull(deal['receiverA'])
            deal['receiverA'] = self.receiverA.DealTransfer(deal['receiverA'], self.receiverA.pd, self.receiverA2, 'Please take this deal')
            self.receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr': 'Transferred'})
            deal['receiverA2'] = self.receiverA2.waitFor({'dealId':deal['dealId'], 'newStateStr': 'Transferred'})['dvh']
            deal['receiverB'] = self.receiverB.DealPickup(deal['receiverB'], self.receiverB.pd)
            deal['receiverB'] = self.receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})['dvh']
            deal['ds_receiverB'] = self.ds_receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})['dvh']
            deal['receiverB'] = self.receiverB.DealAcceptAffirm(deal['receiverB'], self.receiverB.pd)
            self.receiverB.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Accepted'})
            self.receiverB.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'AcceptedWithThirdParty'})
            self.receiverB.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Affirm'})
            self.ds_receiverB.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Accepted'})
            self.ds_receiverB.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'AcceptedWithThirdParty'})
            self.ds_receiverB.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Affirm'})
            self.receiverA2.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'AcceptedWithThirdParty'})
            self.receiverA2.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'CptyAffirm'})
            self.receiverA.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'AcceptedWithThirdParty'})
            self.receiverA.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'CptyAffirm'})
            self.ds_receiverA.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'AcceptedWithThirdParty'})
            self.ds_receiverA.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'CptyAffirm'})
            deal['receiverA2'] = self.receiverA2.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
            deal['receiverA2'] = self.receiverA2.DealPickup(deal['receiverA2'], self.receiverA2.pd)
            deal['receiverA2'] = self.receiverA2.DealAffirm(deal['receiverA2'], '', self.receiverA2.pd, '')
            self.receiverA2.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})
            self.receiverA.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})
            self.ds_receiverA.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})
            deal['receiverB'] = self.receiverB.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})['dvh']
            self.ds_receiverB.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})
            deal['receiverA2'] = self.receiverA2.DealRelease(deal['receiverA2'], self.receiverA2.pd)
            self.receiverA2.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
            self.receiverA.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
            self.ds_receiverA.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
            deal['receiverB'] = self.receiverB.DealRelease(deal['receiverB'], self.receiverB.pd)
            self.receiverB.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
            self.ds_receiverB.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
            print '--',trade,'->','brokerId:',deal['brokerId'],'dealId:',deal['dealId']

    
    def testBrokerAPI_NewDeal_ARejects_BrResubmits(self):
        """
        MWTestName = Broker_SideARejects_Resubmits
        MWTestProcess = Exported\Migration\BAPI_API2API_ARejects_Resubmits.txt
        
        """
        print "\ntestBrokerAPI_NewDeal_ARejects_BrResubmits"
        for trade in self.trades:
            self.receiverA.defaultLE, self.receiverB.defaultLE = 'SRTBKLEA1', 'SRTBKLEB1'
            self.receiverA.pd = PrivateData(swTradingBookId='Book1').toxml()
            self.receiverB.pd = PrivateData(swTradingBookId='Book1').toxml()
            deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, trade, submitOnly=True)[0]
            deal['receiverA'] = self.receiverA.DealRejectDK(deal['receiverA'], '')
            order = [self.receiverA.DealPickup, self.receiverA.DealAcceptAffirm, self.receiverB.DealPickup, self.receiverB.DealAcceptAffirm]
            deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, trade,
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
            
    def testBrokerAPI_NewDeal_ARejects_BrWithdrawResubmits(self):
        """
        MWTestName = Brk_ARejects_WithdrawResubmits
        MWTestProcess = Exported\Migration\BAPi_API2API_ARjt_WthdrwResubt.txt
        
        """
        print "\ntestBrokerAPI_NewDeal_ARejects_BrWithdrawResubmits"
        for trade in self.trades:
            self.receiverA.defaultLE, self.receiverB.defaultLE = 'SRTBKLEA1', 'SRTBKLEB1'
            self.receiverA.pd = PrivateData(swTradingBookId='Book1').toxml()
            self.receiverB.pd = PrivateData(swTradingBookId='Book1').toxml()
            deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, trade, submitOnly=True)[0]
            deal['receiverA'] = self.receiverA.DealRejectDK(deal['receiverA'], '')
            deal['broker'] = self.broker.DealWithdraw(deal['brokerId'])
            order = [self.receiverA.DealPickup, self.receiverA.DealAcceptAffirm, self.receiverB.DealPickup, self.receiverB.DealAcceptAffirm]
            deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, trade,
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

if __name__ == "__main__":
    main_test()
