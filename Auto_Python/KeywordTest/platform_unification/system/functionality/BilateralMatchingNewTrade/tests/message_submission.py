import os
from ddt import data
from core.test_decorators import test_level, timed, log_per_test
from nose.tools import istest
from platform_unification.common.base import FunctionalLevelBase
from platform_unification.common.matching_tools import matching_data, DataCombinations, generate_deal_rate
from platform_unification.common.pu_test_decorators import (story, epic, system_type, system_function, submission,
                                                            system_workflow, transaction_lifecycle, disabled)
from platform_unification.common.env_config import env_config

base_dir = os.path.join(env_config.trade_msg_base_path, 'fx')


@istest
@matching_data
class MessagingSubmission(FunctionalLevelBase):
    trade_data = [
        {'tradeIndex': 'FxOption_1',
         'tradeFile': os.path.join(base_dir, 'fxoption', 'py_FXOPTION_TRADE_New_A_To_MarkitSERV_Submit_European.xml')},
        {'tradeIndex': 'FxOption_2',
         'tradeFile': os.path.join(base_dir, 'fxoption', 'py_FXOPTION_TRADE_New_A_To_MarkitSERV_Submit_American.xml')},
        {'tradeIndex': 'FxNDO_1',
         'tradeFile': os.path.join(base_dir, 'fxndo', 'py_FXNDOPTION_TRADE_New_A_To_MarkitSERV_Submit_American.xml')},
        {'tradeIndex': 'FxNDO_2',
         'tradeFile': os.path.join(base_dir, 'fxndo', 'py_FXNDOPTION_TRADE_New_A_To_MarkitSERV_Submit_European.xml')},
        {'tradeIndex': 'FxBarrier_1',
         'tradeFile': os.path.join(base_dir, 'fxbarrier', 'py_FXBARRIEROPTION_TRADE_New_A_To_MarkitSERV_Submit_American.xml')},
        {'tradeIndex': 'FxBarrier_2',
         'tradeFile': os.path.join(base_dir, 'fxbarrier', 'py_FXBARRIEROPTION_TRADE_New_A_To_MarkitSERV_Submit_European.xml')},
        {'tradeIndex': 'FxNDBarrier_1',
         'tradeFile': os.path.join(base_dir, 'fxndbarrier', 'py_FXNDBARRIEROPTION_TRADE_New_A_To_MarkitSERV_Submit_American.xml')},
        {'tradeIndex': 'FxNDBarrier_2',
         'tradeFile': os.path.join(base_dir, 'fxndbarrier', 'py_FXNDBARRIEROPTION_TRADE_New_A_To_MarkitSERV_Submit_European.xml')},
        {'tradeIndex': 'FxDigital_1',
         'tradeFile': os.path.join(base_dir, 'fxdigital', 'py_FXDIGITALOPTION_TRADE_New_A_To_MarkitSERV_Submit_American.xml')},
        {'tradeIndex': 'FxDigital_2',
         'tradeFile': os.path.join(base_dir, 'fxdigital', 'py_FXDIGITALOPTION_TRADE_New_A_To_MarkitSERV_Submit_European.xml')},
        {'tradeIndex': 'FxSpot_1',
         'tradeFile': os.path.join(base_dir, 'fxspot', 'py_FXSPOT_TRADE_New_A_To_MarkitSERV_Submit.xml')},
        {'tradeIndex': 'FxForward_1',
         'tradeFile': os.path.join(base_dir, 'fxforward', 'py_FXFORWARD_TRADE_New_A_To_MarkitSERV_Submit.xml')},
        {'tradeIndex': 'FxNDForward_1',
         'tradeFile': os.path.join(base_dir, 'fxndf', 'py_FXNDF_TRADE_New_A_To_MarkitSERV_Submit.xml')},
    ]

    trade_updates = [
        {'dataIndex': 1, 'dataUpdates': {}},
    ]

    combined_ = DataCombinations(trade_data, trade_updates)

    def __init__(self):
        super(MessagingSubmission, self).__init__()

    @istest
    @test_level('Functional')
    @epic(['MCPD-75'])
    @story(['MCPD-378', 'MCPD-613'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('Bilateral Trade')
    @transaction_lifecycle('New')
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def NT_SubmitNew_D2D_MQ(self, data_):
        """
        Party A submits a trade to party B

        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) Initial trade FpML required for submission is available
        """
        self.log.info('Step 1: Submit a new trade via MQ from party A to party B')
        t1 = self.Submit_New_Trade_To_MQ(data_['tradeFile'], data_['dataUpdates'])

        self.log.info('Expected Result: Trade submitted')
        # TODO: Verify trade made it into system

        self.log.info('Step 2: Check that trade Submitted by Party A (FpML) is accepted and persisted')
        self.log.info('Expected Result: Trade accepted without errors and persisted')
        self.Verify_Raw_Message_Persisted(t1)

        self.log.info('Step 3: Check that trade request gets normalised correctly into JSON (xml format), a) Check in Logs b) Check in Database')
        self.log.info('Expected Result: All data fields should be taken off from incoming message and transformed to system internal format')
        # TODO: Verify trade gets normalised successfully

    @istest
    @test_level('Functional')
    @epic(['MCPD-75'])
    @story(['MCPD-378', 'MCPD-613'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('Bilateral Trade')
    @transaction_lifecycle('Modify')
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def NT_SubmitModify_D2D_MQ(self, data_):
        """
        Party A submit a modification for a previously submitted trade

        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) Initial trade FpML required for submission is available
        d) Modify trade FpML is available
        """
        self.log.info('Step 1: Submit a new trade via MQ from party A to party B')
        t1 = self.Submit_New_Trade_To_MQ(data_['tradeFile'], data_['dataUpdates'])

        self.log.info('Expected Result: Trade Submitted')
        # TODO: Verify trade made it into system

        self.log.info('Step 2: Check that trade Submitted by Party A (FpML) is accepted and persisted')
        self.log.info('Expected Result: Trade accepted without errors and persisted')
        self.Verify_Raw_Message_Persisted(t1)

        self.log.info('Step 3: Check that trade request gets normalised correctly into JSON (xml format), a) Check in Logs b) Check in Database')
        self.log.info('Expected Result: All data fields should be taken off from incoming message and transformed to systems internal format')
        # TODO: Verify trade gets normalised successfully

        self.log.info('Step 4: Party A submits a modify message')
        modifications={'Rate': generate_deal_rate()}
        t2 = self.Submit_Modified_Trade_To_MQ(t1, modifications)

        self.log.info('Expected Result: Modify trade message submitted')
        # TODO: Verify trade made it into system

        self.log.info('Step 5: Check that trade Submitted by Party A (FpML) is accepted and persisted (previous trade gets updated)')
        self.log.info('Expected Result: Trade accepted without errors and persisted')
        self.Verify_Raw_Message_Persisted(t2)

        self.log.info('Step 6: Check that trade request gets normalised correctly into JSON (xml format). a) Check in Logs b) Check in Database')
        self.log.info('Expected Result: All data fields should be taken off from incoming message and transformed to systems internal format')
        # TODO: Verify trade gets normalised successfully

    @istest
    @test_level('Functional')
    @epic(['MCPD-75'])
    @story(['MCPD-378', 'MCPD-613'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('Bilateral Trade')
    @transaction_lifecycle('Cancel')
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def NT_SubmitCancel_D2D_MQ(self , data_):
        """
        Party A submits a cancel for a previously submitted trade

        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) Initial trade FpML required for submission is available
        d) Cancel trade FpMl is available
        """
        self.log.info('Step 1: Submit a new trade via MQ from party A to party B')
        t1 = self.Submit_New_Trade_To_MQ(data_['tradeFile'], data_['dataUpdates'])

        self.log.info('Expected Result: Trade Submitted')
        # TODO: Verify trade made it into system

        self.log.info('Step 2: Check that trade Submitted by Party A (FpML) is accepted and persisted')
        self.log.info('Expected Result: Trade accepted without errors and persisted')
        self.Verify_Raw_Message_Persisted(t1)

        self.log.info('Step 3: Check that trade request gets normalised correctly into JSON (xml format), a) Check in Logs b) Check in Database')
        self.log.info('Expected Result: All data fields should be taken off from incoming message and transformed to systems internal format')
        # TODO: Verify trade gets normalised successfully

        self.log.info('Step 4: Party A submits a cancel trade via MQ')
        t2 = self.Submit_Cancelled_Trade_To_MQ(t1)

        self.log.info('Expected Result: Cancel trade Submitted successfully')
        # TODO: Verify trade made it into system

        self.log.info('Step 5: Check that trade Submitted by Party A (FpML) is accepted and persisted')
        self.log.info('Expected Result: Trade accepted without errors and persisted')
        self.Verify_Raw_Message_Persisted(t2)

        self.log.info('Step 6: Check that trade request gets normalised correctly into JSON (xml format), a) Check in Logs b) Check in Database')
        self.log.info('Expected Result: All data fields should be taken off from incoming message and transformed to systems internal format')
         # TODO: Verify trade gets normalised successfully

    @istest
    @test_level('Functional')
    @epic(['MCPD-75'])
    @story(['MCPD-378', 'MCPD-613'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('Bilateral Trade')
    @transaction_lifecycle(['Modify', 'Cancel'])
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def NT_SubmitModifyAndCancel_D2D_MQ(self, data_):
        """
        Party A submits a cancel for a modified trade.

        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) Initial trade FpML required for submission is available
        d) Cancel trade FpMl is available
        e) Modify trade FpML is available
        """
        self.log.info('Step 1: Submit a new trade via MQ from Party A')
        t1 = self.Submit_New_Trade_To_MQ(data_['tradeFile'], data_['dataUpdates'])

        self.log.info('Expected Result: Trade Submitted')
        # TODO: Verify trade made it into system

        self.log.info('Step 2: Check that trade Submitted by Party A (FpML) is accepted and persisted')
        self.log.info('Expected Result: Trade accepted without errors and persisted')
        self.Verify_Raw_Message_Persisted(t1)

        self.log.info('Step 3: Check that trade request gets normalised correctly into JSON (xml format), a) Check in Logs b) Check in Database')
        self.log.info('Expected Result: All data fields should be taken off from incoming message and transformed to systems internal format')
        # TODO: Verify trade gets normalised successfully

        self.log.info('Step 4: Party A submits a new modify to the previous trade')
        modifications={'Rate': generate_deal_rate()}
        t2 = self.Submit_Modified_Trade_To_MQ(t1, modifications)

        self.log.info('Expected Result: Modify successful')
        # TODO: Verify trade made it into system

        self.log.info('Step 5: Party A submits a cancel to the previous trade')
        t3 = self.Submit_Cancelled_Trade_To_MQ(t1)

        self.log.info('Expected Result: Cancel successful')
        # TODO: Verify trade made it into system

    @istest
    @disabled   #disabled as D2C test
    @test_level('Functional')
    @epic(['MCPD-75'])
    @story(['MCPD-378', 'MCPD-613'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('Bilateral Trade')
    @transaction_lifecycle('New')
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def NT_SubmitNew_D2C_MQ(self, data_):
        """
        Party A submits a trade to Party B

        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) Initial trade FpML required for submission is available
        """
        self.log.info('Step 1: Submit a new trade via MQ from party A to party B')
        t1 = self.Submit_New_Trade_To_MQ(data_['tradeFile'], data_['dataUpdates'])

        self.log.info('Expected Result: Trade Submitted')
        # TODO: Verify trade made it into system

        self.log.info('Step 2: Check that trade Submitted by Party A (FpML) is accepted and persisted')
        self.log.info('Expected Result: Trade accepted without errors and persisted')
        self.Verify_Raw_Message_Persisted(t1)

        self.log.info('Step 3: Check that trade request gets normalised correctly into JSON (xml format), a) Check in Logs b) Check in Database')
        self.log.info('Expected Result: All data fields should be taken off from incoming message and transformed to systems internal format')
        # TODO: Verify trade gets normalised successfully

    @istest
    @disabled   # disabled as D2C test
    @test_level('Functional')
    @epic(['MCPD-75'])
    @story(['MCPD-378', 'MCPD-613'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('Bilateral Trade')
    @transaction_lifecycle('Modify')
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def NT_SubmitModify_D2C_MQ(self, data_):
        """
        Party A submit a modification for a previously submitted  trade.

        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) Initial trade FpML required for submission is available
        d) Modify trade FpML is available
        """
        self.log.info('Step 1: Submit a new trade via MQ from party A to party B')
        t1 = self.Submit_New_Trade_To_MQ(data_['tradeFile'], data_['dataUpdates'])

        self.log.info('Expected Result: Trade Submitted')
        # TODO: Verify trade made it into system

        self.log.info('Step 2: Check that trade Submitted by Party A (FpML) is accepted and persisted')
        self.log.info('Expected Result: Trade accepted without errors and persisted')
        self.Verify_Raw_Message_Persisted(t1)

        self.log.info('Step 3: Check that trade request gets normalised correctly into JSON (xml format), a) Check in Logs, b) Check in Database')
        self.log.info('Expected Result: All data fields should be taken off from incoming message and transformed to systems internal format')
        # TODO: Verify trade gets normalised successfully

        self.log.info('Step 4: Party A submits a modify message')
        modifications={'Rate': generate_deal_rate()}
        t2 = self.Submit_Modified_Trade_To_MQ(t1, modifications)

        self.log.info('Expected Result: Modify trade message submitted')
        # TODO: Verify trade made it into system

        self.log.info('Step 5: Check that trade Submitted by Party A (FpML) is accepted and persisted (previous trade gets updated)')
        self.log.info('Expected Result: Trade accepted without errors and persisted')
        self.Verify_Raw_Message_Persisted(t2)

        self.log.info('Step 6: Check that trade request gets normalised correctly into JSON (xml format), a) Check in Logs, b) Check in Database')
        self.log.info('Expected Result: All data fields should be taken off from incoming message  and transformed to systems internal format')
        # TODO: Verify trade gets normalised successfully

    @istest
    @disabled   # disabled as D2C test
    @test_level('Functional')
    @epic(['MCPD-75'])
    @story(['MCPD-378', 'MCPD-613'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('Bilateral Trade')
    @transaction_lifecycle('Cancel')
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def NT_SubmitCancel_D2C_MQ(self, data_):
        """
        Party A submits a cancel for a previously submitted trade

        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) Initial trade FpML required for submission is available
        d) Cancel trade FpMl is available
        """
        self.log.info('Step 1: Submit a new trade via MQ from party A to party B')
        t1 = self.Submit_New_Trade_To_MQ(data_['tradeFile'], data_['dataUpdates'])

        self.log.info('Expected Result: Trade Submitted')
        # TODO: Verify trade made it into system

        self.log.info('Step 2: Check that trade Submitted by Party A (FpML) is accepted and persisted')
        self.log.info('Expected Result: Trade accepted without errors and persisted')
        self.Verify_Raw_Message_Persisted(t1)

        self.log.info('Step 3: Check that trade request gets normalised correctly into JSON (xml format), a) Check in Logs, b) Check in Database')
        self.log.info('Expected Result: All data fields should be taken off from incoming message and transformed to systems internal format')
        # TODO: Verify trade gets normalised successfully

        self.log.info('Step 4: Party A submits a cancel trade via MQ')
        t2 = self.Submit_Cancelled_Trade_To_MQ(t1)

        self.log.info('Expected Result: Cancel trade Submitted successfully')
        # TODO: Verify trade made it into system

        self.log.info('Step 5: Check that trade Submitted by Party A (FpML) is accepted and persisted')
        self.log.info('Expected Result: Trade accepted without errors and persisted')
        self.Verify_Raw_Message_Persisted(t2)

        self.log.info('Step 6: Check that trade request gets normalised correctly into JSON (xml format), a) Check in Logs, b) Check in Database')
        self.log.info('Expected Result: All data fields should be taken off from incoming message  and transformed to systems internal format')
        # TODO: Verify trade gets normalised successfully

    @istest
    @disabled   # disabled as D2C test
    @test_level('Functional')
    @epic(['MCPD-75'])
    @story(['MCPD-378', 'MCPD-613'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('Bilateral Trade')
    @transaction_lifecycle(['Modify', 'Cancel'])
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def NT_SubmitModifyAndCancel_D2C_MQ(self, data_):
        """
        Party A submits a cancel for a modified trade.

        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) Initial trade FpML required for submission is available
        d) Cancel trade FpMl is available
        e) Modify trade FpML is available
        """
        self.log.info('Step 1: Submit a new trade via MQ from Party A')
        t1 = self.Submit_New_Trade_To_MQ(data_['tradeFile'], data_['dataUpdates'])

        self.log.info('Expected Result: Trade Submitted')
        # TODO: Verify trade made it into system

        self.log.info('Step 2: Check that trade Submitted by Party A (FpML) is accepted and persisted')
        self.log.info('Expected Result: Trade accepted without errors and persisted')
        self.Verify_Raw_Message_Persisted(t1)

        self.log.info('Step 3: Check that trade request gets normalised correctly into JSON (xml format), a) Check in Logs, b) Check in Database')
        self.log.info('Expected Result: All data fields should be taken off from incoming message and transformed to systems internal format')
        # TODO: Verify trade gets normalised successfully

        self.log.info('Step 4: Party A submits a new modify to the previous trade')
        modifications={'Rate': generate_deal_rate()}
        t2 = self.Submit_Modified_Trade_To_MQ(t1, modifications)

        self.log.info('Expected Result: Modify successful')
        # TODO: Verify trade made it into system

        self.log.info('Step 5: Party A submits a cancel to the previous trade')
        t3 = self.Submit_Cancelled_Trade_To_MQ(t1)

        self.log.info('Expected Result: Cancel successful')
        # TODO: Verify trade made it into system

