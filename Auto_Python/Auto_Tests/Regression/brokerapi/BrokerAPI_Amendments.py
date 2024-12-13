# A pyapi implementation of QTP Process Sheet: c:\Perforce\testing\MarkitWire_QTP\TestProcesses\BAPI_API2API_Biamend.xls - Done
# A pyapi implementation of QTP Process Sheet: c:\Perforce\testing\MarkitWire_QTP\TestProcesses\BAPI_API2API_Uniamend.xls - Done
# A pyapi implementation of QTP Process Sheet: c:\Perforce\testing\MarkitWire_QTP\TestProcesses\BAPI_API2API_Revise_Processes.xls - Done

from pyapi.util import *
from pyapi.swxml import GetValue
from pyapi.deal import CompleteBrokeredDeal, CompleteAmendment
from pyapi.mwxml.mwPrivateData import *
from pyapi.mwxml.mwSinkUpdate import *
from auto_testbase import *
from auto_tradedata import *

class Test__BrokerAPI_Amendments(AutoTestBase):
    """ These tests correspond to ALM tests root\QTPTests\00 RegressionTestsByStream\Rates\Dealsink\Dealsink_Rates
    """
    auto_community_id = 'SRT'
    users = {'broker':            'brokerAbr1_baamend',
             'receiverA':         'bankAdapi1_baamend',
             'receiverA2':        'bankAdapi2_baamend',
             'ds_receiverA':      'bankAds1_baamend',
             'receiverB':         'bankBdapi1_baamend',
             'ds_receiverB':      'bankBds1_baamend',
             'receiverB2':        'bankBdapi2_baamend'}
    les = {'receiverALE':         'BKLEA1',
           'receiverBLE':         'BKLEB1',}

    permissionFiles = [os.path.join(MARKITWIRE_QTP_PATH, 'TestPermissions', 'Regression', 'pyapi', 'BrokerAPI_Amendments_PartSetup.txt'),]
    permissionDelay = 30

    rates_trades = getattr(TradeFiles, 'rates_swbml')

    amendments = {'SingleCurrencyInterestRateSwap': {'//fpml:fixedRateSchedule/fpml:initialValue': 0.0156},
                  'OIS' :                           {'//fpml:fixedRateSchedule/fpml:initialValue': 0.02262},
                  'Single Currency Basis Swap':     {'//fpml:swapStream[1]//fpml:notionalStepSchedule/fpml:initialValue': 120000001,
                                                     '//fpml:swapStream[2]//fpml:notionalStepSchedule/fpml:initialValue': 120000001},
                  'CapFloor':                       {'//fpml:notionalStepSchedule/fpml:initialValue': 120000001},
                  'Swaption':                       {'//fpml:fixedRateSchedule/fpml:initialValue': 0.0156},
                  'FRA':                            {'//fpml:notional/fpml:amount': 1999999999.99}}

    @gen_curried_tests(trade=rates_trades)
    def testBrokerAPI_Revise_ARevise_BReject_BrTerm(self, trade):
        """
        MWTestName = BAPI_D2SS_Revise2
        MWTestProcess = Exported\Broker\BAPI_D2SS_Broker_Revise2.txt
        
        """
        self.log.info(self)
        self.receiverA.defaultLE, self.receiverB.defaultLE = self.les['receiverALE'], self.les['receiverBLE']
        self.receiverA.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiverB.pd = PrivateData(swTradingBookId='Book1').toxml()
        deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, trade, submitOnly=True)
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
        self.log.info('%s --> brokerId: %s dealId: %s' % (trade, deal['brokerId'], deal['dealId']))

    @gen_curried_tests(trade=rates_trades)
    def testBrokerAPI_Revise_ARevise_BrTerm(self, trade):
        """
        MWTestName = 
        MWTestProcess = Exported\Broker\BAPI_D2SS_Broker_Revise5.txt
        
        """
        self.log.info(self)
        self.receiverA.defaultLE, self.receiverB.defaultLE = self.les['receiverALE'], self.les['receiverBLE']
        self.receiverA.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiverB.pd = PrivateData(swTradingBookId='Book1').toxml()
        deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, trade, submitOnly=True)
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
        self.log.info('%s --> brokerId: %s dealId: %s' % (trade, deal['brokerId'], deal['dealId']))

    @gen_curried_tests(trade=rates_trades)
    def testBrokerAPI_Revise_ARevise_BrResubmit(self, trade):
        """
        MWTestName = Broker_Revise6
        MWTestProcess = Exported\Broker\BAPI_D2SS_Broker_Revise6.txt
        
        """
        self.log.info(self)
        self.receiverA.defaultLE, self.receiverB.defaultLE = self.les['receiverALE'], self.les['receiverBLE']
        self.receiverA.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiverB.pd = PrivateData(swTradingBookId='Book1').toxml()
        deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, trade, submitOnly=True)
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
                                        acceptAffirm=True, resubmit=True, brokerId=deal['brokerId'], order=order)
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
        self.log.info('%s --> brokerId: %s dealId: %s' % (trade, deal['brokerId'], deal['dealId']))

    @gen_curried_tests(trade=rates_trades)
    def testBrokerAPI_Revise_ARevise_BrResubmit_AccThenAff(self, trade):
        """
        MWTestName = Broker_Revise7
        MWTestProcess = Exported\Broker\BAPI_D2SS_Broker_Revise7.txt
        
        """
        self.log.info(self)
        self.receiverA.defaultLE, self.receiverB.defaultLE = self.les['receiverALE'], self.les['receiverBLE']
        self.receiverA.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiverB.pd = PrivateData(swTradingBookId='Book1').toxml()
        deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, trade, submitOnly=True)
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
                                        acceptAffirm=True, resubmit=True, brokerId=deal['brokerId'], order=order)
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
        self.log.info('%s --> brokerId: %s dealId: %s' % (trade, deal['brokerId'], deal['dealId']))

    @gen_curried_tests(trade=rates_trades)
    def testBrokerAPI_Revise_ARevise_BrResubmitDiffRec_AccThenAff(self, trade):
        """
        MWTestName = Broker_Revise8
        MWTestProcess = Exported\Broker\BAPI_D2SS_Broker_Revise8.txt
        
        """
        self.log.info(self)
        self.receiverA.defaultLE, self.receiverB.defaultLE = self.les['receiverALE'], self.les['receiverBLE']
        self.receiverA.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiverB.pd = PrivateData(swTradingBookId='Book1').toxml()
        deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, trade, submitOnly=True)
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
                                        acceptAffirm=True, resubmit=True, brokerId=deal['brokerId'], order=order)
        self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Accepted'})
        self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'newStateStr': 'AcceptedWithThirdParty'})
        self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Done'})
        self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Released'})
        self.ds_receiverB.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Accepted'})
        self.ds_receiverB.waitFor({'dealId': deal['dealId'], 'newStateStr': 'AcceptedWithThirdParty'})
        self.ds_receiverB.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Done'})
        self.ds_receiverB.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Released'})
        self.log.info('%s --> brokerId: %s dealId: %s' % (trade, deal['brokerId'], deal['dealId']))

    @gen_curried_tests(trade=rates_trades)
    def testBrokerAPI_Revise_ARevise_BrResubmitWithdraw(self, trade):
        """
        MWTestName = Broker_Revise8
        MWTestProcess = Exported\Broker\BAPI_D2SS_Broker_Revise11.txt
        
        """
        self.log.info(self)
        self.receiverA.defaultLE, self.receiverB.defaultLE = self.les['receiverALE'], self.les['receiverBLE']
        self.receiverA.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiverB.pd = PrivateData(swTradingBookId='Book1').toxml()
        deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, trade, submitOnly=True)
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
                                        resubmit=True, submitOnly=True, brokerId=deal['brokerId'])

        order = [self.receiverA.DealAccept, self.broker.DealWithdraw, self.broker.DealTerminate]

        deal['receiverA'] = self.receiverA.DealAccept(deal['receiverA'], self.receiverA.pd)
        self.broker.DealWithdraw(deal['brokerId'])
        self.broker.DealTerminate(deal['brokerId'])

        self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'newStateStr': 'ResubmitPickedUp'})
        self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Accepted'})
        self.ds_receiverB.waitFor({'dealId': deal['dealId'], 'newStateStr': 'ResubmitPickedUp'})
        self.ds_receiverB.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Cancelled'})
        self.log.info('%s --> brokerId: %s dealId: %s' % (trade, deal['brokerId'], deal['dealId']))

    @gen_curried_tests(trade=rates_trades)
    def testBrokerAPI_Biamend_MultipleBiamends(self, trade):
        """
        MWTestName = Brk_ABimd_BWithdr_ABiamd_Rel
        MWTestProcess = Exported\Migration\Brk_ABimd_BWithdr_ABiamd_Rel.txt
        
        """
        self.log.info(self)
        self.receiverA.defaultLE, self.receiverB.defaultLE = self.les['receiverALE'], self.les['receiverBLE']
        self.receiverA.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiverB.pd = PrivateData(swTradingBookId='Book1').toxml()
        order = [self.receiverA.DealPickup, self.receiverB.DealPickup, self.receiverB.DealAcceptAffirm, self.receiverA.DealAcceptAffirm]
        deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, trade, order=order)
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
        deal = CompleteAmendment(self.receiverA, self.receiverB, deal['receiverA'], '', submitOnly=True, override=amendArgs)
        self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'contractState': 'Amended', 'newStateStr': 'Sent'})

        deal['receiver'] = self.receiverB.DealPickup(deal['receiver'], self.receiverB.pd)
        self.ds_receiverB.waitFor({'dealId': deal['dealId'], 'contractState': 'Amended', 'newStateStr': 'PickedUp'})
        deal['sender'] = self.receiverA.waitFor({'dealId': deal['dealId'], 'newState': swig_pyapi.SWDS_AwaitingCptyAction})['dvh']

        deal['receiver'] = self.receiverB.DealWithdraw(deal['receiver'])
        deal['sender'] = self.receiverA.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Cancelled'})['dvh']
        self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'contractState': 'Amended', 'newStateStr': 'Cancelled'})
        deal['sender'] = self.receiverA.DealAcknowledge(deal['sender'])
        self.ds_receiverB.waitFor({'dealId': deal['dealId'], 'contractState': 'Amended', 'newStateStr': 'Withdrawn'})

        deal = CompleteAmendment(self.receiverA, self.receiverB, deal['sender'], '', override=amendArgs)
        self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'contractState': 'Amended', 'newStateStr': 'Done'})
        self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'contractState': 'Amended', 'newStateStr': 'Released'})
        self.ds_receiverB.waitFor({'dealId': deal['dealId'], 'contractState': 'Amended', 'newStateStr': 'PickedUp'})
        self.ds_receiverB.waitFor({'dealId': deal['dealId'], 'contractState': 'Amended', 'newStateStr': 'Done'})
        self.ds_receiverB.waitFor({'dealId': deal['dealId'], 'contractState': 'Amended', 'newStateStr': 'Released'})

        # Checks
        swml = self.receiverA.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
        self.assertEqual(GetValue(swml, '//swml:swTradeStatus'), "Amended")
        # FIXME: Check amendments XPaths and values

        self.log.info('%s --> brokerId: %s dealId: %s' % (trade, brokerId, deal['dealId']))

    @gen_curried_tests(trade=rates_trades)
    def testBrokerAPI_Uniamend_AUniPostRelease(self, trade):
        """
        MWTestName = SideAUniamend
        MWTestProcess = Exported\Migration\SideAUniamend_D2SS.txt
        
        """
        self.log.info(self)
        self.receiverA.defaultLE, self.receiverB.defaultLE = self.les['receiverALE'], self.les['receiverBLE']
        self.receiverA.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiverB.pd = PrivateData(swTradingBookId='Book1').toxml()
        order = [self.receiverA.DealPickup, self.receiverB.DealPickup, self.receiverB.DealAcceptAffirm, self.receiverA.DealAcceptAffirm]
        deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, trade, order=order)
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

        self.log.info('%s --> brokerId: %s dealId: %s' % (trade, deal['brokerId'], deal['dealId']))

    @gen_curried_tests(trade=rates_trades)
    def testBrokerAPI_Uniamend_AEachStep(self, trade):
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
        self.log.info(self)
        self.receiverA.defaultLE, self.receiverB.defaultLE = self.les['receiverALE'], self.les['receiverBLE']
        self.receiverA.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiverB.pd = PrivateData(swTradingBookId='Book1').toxml()
        deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, trade, submitOnly=True)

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

        self.log.info('%s --> brokerId: %s dealId: %s' % (trade, deal['brokerId'], deal['dealId']))
            
            
if __name__ == "__main__":
    run_autotest()
