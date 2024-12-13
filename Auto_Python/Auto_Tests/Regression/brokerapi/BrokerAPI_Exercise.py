# A pyapi implementation of QTP Process Sheet: c:\Perforce\testing\MarkitWire_QTP\TestProcesses\Broker_SwaptionExercise.xls - Done

from pyapi.util import *
from pyapi.deal import CompleteBrokeredDeal, CompleteSwaptionCashExercise, CompleteSwaptionPhysicalExercise
from pyapi.mwxml.mwPrivateData import *
from auto_testbase import *
from auto_tradedata import *

class Test__BrokerAPI_Exercise(AutoTestBase):
    """ These tests correspond to ALM tests root\QTPTests\00 RegressionTestsByStream\Rates\BAPI\BAPI_Rates
    """
    auto_community_id = 'SRT'
    users = {'broker':           'brokerAbr1_baexer',
             'receiverA':        'bankAdapi1_baexer',
             'ds_receiverA':     'bankAds1_baexer',
             'receiverB':        'bankBdapi1_baexer',
             'ds_receiverB':     'bankBds1_baexer'}
    les = {'receiverALE':        'BKLEA1',
           'receiverBLE':        'BKLEB1',}

    permissionFiles = [os.path.join(MARKITWIRE_QTP_PATH, 'TestPermissions', 'Regression', 'pyapi', 'BrokerAPI_Exercise_PartSetup.txt'),]
    permissionDelay = 30

    swp_trades = getattr(TradeFiles, 'swp_swbml')

    @gen_curried_tests(trade=swp_trades)
    def testBrokerAPI_Exercise_SwaptionCashExercise(self, trade):
        """
        MWTestName = SwaptionCashExercise_A
        MWTestProcess = Exported\Migration\SwaptionCashExercise_A.txt
        """
        self.log.info(self)
        self.receiverA.defaultLE, self.receiverB.defaultLE = self.les['receiverALE'], self.les['receiverBLE']
        self.receiverA.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiverB.pd = PrivateData(swTradingBookId='Book1').toxml()
        deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, trade)
        brokerId = deal['brokerId']
        self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Accepted'})
        self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'newStateStr': 'AcceptedWithThirdParty'})
        self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Done'})
        self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Released'})
        self.ds_receiverB.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Accepted'})
        self.ds_receiverB.waitFor({'dealId': deal['dealId'], 'newStateStr': 'AcceptedWithThirdParty'})
        self.ds_receiverB.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Done'})
        self.ds_receiverB.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Released'})

        deal = CompleteSwaptionCashExercise(self.receiverA, self.receiverB, deal['receiverA'])
        self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'contractState': 'Exercised-Cash', 'newStateStr': 'Sent'})
        self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'contractState': 'Exercised-Cash', 'newStateStr': 'Done'})
        self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'contractState': 'Exercised-Cash', 'newStateStr': 'Released'})
        self.ds_receiverB.waitFor({'dealId': deal['dealId'], 'contractState': 'Exercised-Cash', 'newStateStr': 'PickedUp'})
        self.ds_receiverB.waitFor({'dealId': deal['dealId'], 'contractState': 'Exercised-Cash', 'newStateStr': 'Done'})
        self.ds_receiverB.waitFor({'dealId': deal['dealId'], 'contractState': 'Exercised-Cash', 'newStateStr': 'Released'})
        self.log.info('%s --> brokerId: %s dealId: %s' % (trade, brokerId, deal['dealId']))

    @gen_curried_tests(trade=swp_trades)
    def testBrokerAPI_Exercise_SwaptionPhysicalExercise(self, trade):
        """
        MWTestName = 
        MWTestProcess = Exported\Migration\SwaptionPhysicalExercise_A.txt
        """
        self.log.info(self)
        self.receiverA.defaultLE, self.receiverB.defaultLE = self.les['receiverALE'], self.les['receiverBLE']
        self.receiverA.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiverB.pd = PrivateData(swTradingBookId='Book1').toxml()
        deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, trade)
        brokerId = deal['brokerId']
        self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Accepted'})
        self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'newStateStr': 'AcceptedWithThirdParty'})
        self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Done'})
        self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Released'})
        self.ds_receiverB.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Accepted'})
        self.ds_receiverB.waitFor({'dealId': deal['dealId'], 'newStateStr': 'AcceptedWithThirdParty'})
        self.ds_receiverB.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Done'})
        self.ds_receiverB.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Released'})

        deal = CompleteSwaptionPhysicalExercise(self.receiverA, self.receiverB, deal['receiverA'])
        self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'contractState': 'Exercised-Physical', 'newStateStr': 'Sent'})
        self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'contractState': 'Exercised-Physical', 'newStateStr': 'Done'})
        self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'contractState': 'Exercised-Physical', 'newStateStr': 'Released'})
        self.ds_receiverB.waitFor({'dealId': deal['dealId'], 'contractState': 'Exercised-Physical', 'newStateStr': 'PickedUp'})
        self.ds_receiverB.waitFor({'dealId': deal['dealId'], 'contractState': 'Exercised-Physical', 'newStateStr': 'Done'})
        self.ds_receiverB.waitFor({'dealId': deal['dealId'], 'contractState': 'Exercised-Physical', 'newStateStr': 'Released'})

        irs = {}
        irs['dealId'] = self.receiverA.waitFor({'contractState' : 'New', 'linkId': deal['dealId']})['dealId']
        self.log.info('%s --> brokerId: %s dealId: %s' % (trade, brokerId, deal['dealId']))
            
if __name__ == "__main__":
    run_autotest()
