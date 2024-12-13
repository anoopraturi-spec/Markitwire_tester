# A pyapi implementation of QTP Process Sheet: c:\Perforce\testing\MarkitWire_QTP\TestProcesses\BAPI_API2API_Transfer.xls - Done
# A pyapi implementation of QTP Process Sheet: c:\Perforce\testing\MarkitWire_QTP\TestProcesses\BAPI_API2API_STUTransfer.xls

from pyapi.util import *
from pyapi.swxml import GetValue
from pyapi.deal import CompleteBrokeredDeal
from pyapi.mwxml.mwPrivateData import *
from pyapi.mwxml.mwSinkUpdate import *
from auto_testbase import *
from auto_tradedata import *

class Test__BrokerAPI_Transfer(AutoTestBase):
    """ These tests correspond to ALM tests root\QTPTests\00 RegressionTestsByStream\Rates\Dealsink\Dealsink_Rates
    """
    auto_community_id = 'SRT'
    users = {'broker':           'brokerAbr1_batransfer',
             'receiverA':        'bankAdapi1_batransfer',
             'receiverA2':       'bankAdapi2_batransfer',
             'receiverA_STU':    'bankAdapi5_batransfer',
             'ds_receiverA':     'bankAds1_batransfer',
             'receiverB':        'bankBdapi1_batransfer',
             'receiverB2':       'bankBdapi2_batransfer',
             'receiverB_STU':    'bankBdapi5_batransfer',
             'ds_receiverB':     'bankBds1_batransfer'}
    les = {'receiverALE':        'BKLEA1',
           'receiverBLE':        'BKLEB1',}

    permissionFiles = [os.path.join(MARKITWIRE_QTP_PATH, 'TestPermissions', 'Regression', 'pyapi', 'BrokerAPI_Transfer_PartSetup.txt'),]
    permissionDelay = 30

    rates_trades = getattr(TradeFiles, 'rates_swbml')

    @gen_curried_tests(trade=rates_trades)
    def testBrokerAPI_Transfer_ATransferEachStep(self, trade):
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
        self.log.info(self)
        salesCredit = '40000'
        privTradeId = 'TEST12'

        # set defaults and submit New-Brokered deal
        self.receiverA.defaultLE, self.receiverB.defaultLE = self.les['receiverALE'], self.les['receiverBLE']
        self.receiverA.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiverA2.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiverB.pd = PrivateData(swTradingBookId='Book1').toxml()
        deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, trade, submitOnly=True)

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
        self.log.info('%s --> brokerId: %s dealId: %s' % (trade, deal['brokerId'], deal['dealId']))

    @gen_curried_tests(trade=rates_trades)
    def testBrokerAPI_Transfer_ASTUTransfer(self, trade):
        """
        MWTestName = 
        MWTestProcess = 
        """
        self.log.info(self)
        salesCredit = '40000'
        privTradeId = 'TEST12'

        # set defaults and submit New-Brokered deal
        self.receiverA.defaultLE, self.receiverB.defaultLE = self.les['receiverALE'], self.les['receiverBLE']
        self.receiverA.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiverA2.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiverA_STU.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiverB.pd = PrivateData(swTradingBookId='Book1').toxml()
        deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, trade, submitOnly=True)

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
        self.log.info('%s --> brokerId: %s dealId: %s' % (trade, deal['brokerId'], deal['dealId']))

    @gen_curried_tests(trade=rates_trades)
    def testBrokerAPI_Transfer_BTransferEachStepAfterResubmit(self, trade):
        """
        MWTestName = 
        MWTestProcess = Exported\BAPI\Resubmit.txt

        MWTestName = 
        MWTestProcess = Exported\BAPI\ModifyInternal.txt
        """
        self.log.info(self)
        # set defaults and submit New-Brokered deal
        salesCredit = '50000'
        privTradeId = 'TEST13'
        self.receiverA.defaultLE, self.receiverB.defaultLE = self.les['receiverALE'], self.les['receiverBLE']
        self.receiverA.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiverB2.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiverB.pd = PrivateData(swTradingBookId='Book1').toxml()
        deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, trade, submitOnly=True)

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
                                        resubmit=True, submitOnly=True, brokerId=deal['brokerId'])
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
        self.log.info('%s --> brokerId: %s dealId: %s' % (trade, deal['brokerId'], deal['dealId']))

    @gen_curried_tests(trade=rates_trades)
    def testBrokerAPI_Transfer_APullTransferPostAccept(self, trade):
        """
        MWTestName = Br_A_AccAff_B_AccAff_Both_Rel
        MWTestProcess = Exported\Migration\BAPI_API2API_Accept3.txt

        """
        self.log.info(self)
        self.receiverA.defaultLE, self.receiverA2.defaultLE, self.receiverB.defaultLE = self.les['receiverALE'], self.les['receiverALE'], self.les['receiverBLE']
        self.receiverA.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiverA2.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiverB.pd = PrivateData(swTradingBookId='Book1').toxml()
        deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, trade, submitOnly=True)
        deal['receiverA'] = self.receiverA.DealPickup(deal['receiverA'], self.receiverA.pd)
        deal['receiverA'] = self.receiverA.waitFor({'dealId': deal['dealId'], 'newStateStr': 'PickedUp'})['dvh']
        deal['ds_receiverA'] = self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'newStateStr': 'PickedUp'})['dvh']
        deal['receiverA'] = self.receiverA.DealAcceptAffirm(deal['receiverA'], self.receiverA.pd)
        self.receiverA.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Accepted'})
        self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Accepted'})
        deal['receiverA'] = self.receiverA.DealPull(deal['receiverA'])
        deal['receiverA'] = self.receiverA.DealTransfer(deal['receiverA'], self.receiverA.pd, self.receiverA2, 'Please take this deal')
        self.receiverA.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Transferred'})
        deal['receiverA2'] = self.receiverA2.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Transferred'})['dvh']
        deal['receiverB'] = self.receiverB.DealPickup(deal['receiverB'], self.receiverB.pd)
        deal['receiverB'] = self.receiverB.waitFor({'dealId': deal['dealId'], 'newStateStr': 'PickedUp'})['dvh']
        deal['ds_receiverB'] = self.ds_receiverB.waitFor({'dealId': deal['dealId'], 'newStateStr': 'PickedUp'})['dvh']
        deal['receiverB'] = self.receiverB.DealAcceptAffirm(deal['receiverB'], self.receiverB.pd)
        self.receiverB.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Accepted'})
        self.receiverB.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'AcceptedWithThirdParty'})
        self.receiverB.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Affirm'})
        self.ds_receiverB.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Accepted'})
        self.ds_receiverB.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'AcceptedWithThirdParty'})
        self.ds_receiverB.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Affirm'})
        self.receiverA2.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'AcceptedWithThirdParty'})
        self.receiverA2.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'CptyAffirm'})
        self.receiverA.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'AcceptedWithThirdParty'})
        self.receiverA.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'CptyAffirm'})
        self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'AcceptedWithThirdParty'})
        self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'CptyAffirm'})
        deal['receiverA2'] = self.receiverA2.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION,
                                                                  swig_pyapi.SWS_LATESTVERSION,
                                                                  swig_pyapi.SWS_MYSIDE)
        deal['receiverA2'] = self.receiverA2.DealPickup(deal['receiverA2'], self.receiverA2.pd)
        deal['receiverA2'] = self.receiverA2.DealAffirm(deal['receiverA2'], '', self.receiverA2.pd, '')
        self.receiverA2.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})
        self.receiverA.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})
        self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})
        deal['receiverB'] = self.receiverB.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})['dvh']
        self.ds_receiverB.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})
        deal['receiverA2'] = self.receiverA2.DealRelease(deal['receiverA2'], self.receiverA2.pd)
        self.receiverA2.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
        self.receiverA.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
        self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
        deal['receiverB'] = self.receiverB.DealRelease(deal['receiverB'], self.receiverB.pd)
        self.receiverB.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
        self.ds_receiverB.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
        self.log.info('%s --> brokerId: %s dealId: %s' % (trade, deal['brokerId'], deal['dealId']))

if __name__ == "__main__":
    run_autotest()
