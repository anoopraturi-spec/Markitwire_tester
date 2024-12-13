import os
from ddt import data
from core.test_decorators import test_level, timed, log_per_test
from core.utils import assertEqual
from nose.tools import istest
from platform_unification.common.base import FunctionalLevelBase
from platform_unification.common.matching_tools import matching_data, DataCombinations, generate_deal_rate
from platform_unification.common.pu_test_decorators import (story, epic, system_type, system_function, submission,
                                                            system_workflow, debug, disabled)
from platform_unification.common.env_config import env_config


base_dir = os.path.join(env_config.trade_msg_base_path, 'fx')


@istest
@matching_data
class ProcessStateTransition(FunctionalLevelBase):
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
        super(ProcessStateTransition, self).__init__()

    @istest
    @test_level('Functional')
    @epic(['MCPD-75'])
    @story(['MCPD-373'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('Bilateral Trade')
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def NT_NewtoUnconf_D2D_MQ(self, data_):
        """
        Verify target status (Unconfirmed )for a new trade submitted

        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) A new trade is available for submission
        """
        self.log.info('Step 1: Submit a new trade via MQ from Party A')
        t1 = self.Submit_New_Trade_To_MQ(data_['tradeFile'], data_['dataUpdates'])

        self.log.info('Expected Result: Trade Submitted')
        # TODO: Verify trade made it into system

        self.log.info('Step 2: Check for the trade submitted by Party A for which no match exists. Status is displayed as unconfirmed.')
        # TODO: Verify no match was found from pod logs

        self.log.info('Expected Result: Unconfirmed message status is displayed to Party A')
        response_data = {'status':              'Unconfirmed',
                         'sendto':              self.Get_Value_From_Message(t1, 'SentBy'),
                         'tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}
        r1 = self.Get_Response_Message_From_MQ(**response_data)

        self.log.info('Step 3: Check trade details are updated like status details')
        self.log.info('Expected Result: Trade details are updated')
        # TODO: Verify all specified trade details updated

    @istest
    @test_level('Functional')
    @epic(['MCPD-75'])
    @story(['MCPD-373'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('Bilateral Trade')
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def NT_UnconftoConf_D2D_MQ(self, data_):
        """
        Verify target status (confirmed) for a Unconfirmed trade available and match found for that trade from Match pool

        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) A new trade is available for submission
        """
        self.log.info('Step 1: Submit a new trade via MQ from Party A a) Ensure the new trade creates an unconfirmed message for which no match exists')
        t1 = self.Submit_New_Trade_To_MQ(data_['tradeFile'], data_['dataUpdates'])
        response_data = {'status':      'Unconfirmed',
                         'sendTo':      self.Get_Value_From_Message(t1, 'SentBy'),
                         'tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}
        r1 = self.Get_Response_Message_From_MQ(**response_data)

        self.log.info('Expected Result: Trade Submitted')
        # TODO: Verify trade made into System
        # TODO: Verify no match found from POD logs

        self.log.info('Step 2: Check for the trade submitted by Party A for which matching trade exists from Party B(Match pool) status is displayed as confirmed')
        t2 = self.Submit_New_Trade_To_MQ(t1, switch_party_=True)

        self.log.info('Expected Result: confirmed message status is displayed to Party A and Party B')
        response_data = {'status':                            'Confirmed',
                         'sendTo':                            self.Get_Value_From_Message(t1, 'SentBy'),
                         'assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr'),
                         'proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(t2, 'tradeId_TradeRefNbr')}
        r2 = self.Get_Response_Message_From_MQ(**response_data)

        response_data = {'status':                            'Confirmed',
                         'sendTo':                            self.Get_Value_From_Message(t2, 'SentBy'),
                         'assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t2, 'tradeId_TradeRefNbr'),
                         'proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}
        r3 = self.Get_Response_Message_From_MQ(**response_data)

        self.log.info('Step 3: Check trade details are updated like status details')
        self.log.info('Trade details are updated')
        # TODO : Verify Trade details updated

        self.log.info('Step 4: Check that Trade is linked to matching allege trade by a common Match ID')
        self.log.info('Expected Result: Match ID assigned to matching trades')
        assertEqual(self.Get_Value_From_Message(r2, 'assertedEvent_tradeId_MatchID'),
                    self.Get_Value_From_Message(r3, 'assertedEvent_tradeId_MatchID'))

    @istest
    @test_level('Functional')
    @epic(['MCPD-75'])
    @story(['MCPD-373'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('Bilateral Trade')
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def NT_NewtoConf_D2D_MQ(self ,data_):
        """
        Verify target status (confirmed) for a new Initial trade submitted and match found for that trade from Match pool

        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) A new trade is available for submission
        """
        self.log.info('Step 0: Initial trade must exist in system from Party A')
        t0 = self.Submit_New_Trade_To_MQ(data_['tradeFile'], data_['dataUpdates'])

        self.log.info('Step 1: Submit a new trade via MQ from Party B')
        t1 = self.Submit_New_Trade_To_MQ(t0, data_['dataUpdates'], switch_party_=True)

        self.log.info('Expected Result: Trade Submitted')
        # TODO: Verify trade made into System

        self.log.info('Step 2: Check for the trade submitted by Party A for which matching trade exists from Party B status is displayed as confirmed directly')
        self.log.info('Expected Result: Confirmed message status is displayed to Party A and Party B')
        response_data = {'status':                            'Confirmed',
                         'sendTo':                            self.Get_Value_From_Message(t0, 'SentBy'),
                         'assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t0, 'tradeId_TradeRefNbr'),
                         'proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}
        r1 = self.Get_Response_Message_From_MQ(**response_data)

        response_data = {'status':                            'Confirmed',
                         'sendTo':                            self.Get_Value_From_Message(t1, 'SentBy'),
                         'assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr'),
                         'proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(t0, 'tradeId_TradeRefNbr')}
        r2 = self.Get_Response_Message_From_MQ(**response_data)

        self.log.info('Step 3: Check trade details are updated like status details')
        self.log.info('Expected Result: Trade details are updated')
        # TODO: Verify from pod logs

        self.log.info('Step 4: Check that Trade is linked to matching allege trade by a common Match ID')
        self.log.info('Expected Result: Match ID assigned to matching trades')
        assertEqual(self.Get_Value_From_Message(r1, 'assertedEvent_tradeId_MatchID'),
                    self.Get_Value_From_Message(r2, 'assertedEvent_tradeId_MatchID'))

    @istest
    @test_level('Functional')
    @epic(['MCPD-75'])
    @story(['MCPD-373'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('Bilateral Trade')
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def NT_UnconftoCancelled_D2D_MQ(self, data_):
        """
        Verify target status(cancelled) for a unconfirmed trade for which cancel Action is received

        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) A new Cancel trade is available for submission
        """
        self.log.info('Step 1: Submit a new trade from Party A')
        t1 = self.Submit_New_Trade_To_MQ(data_['tradeFile'], data_['dataUpdates'])

        self.log.info('Expected Result: Trade Submitted')
        # TODO: Verify trade made into the system

        self.log.info('Step 2: Perform a cancel action for new unconfirmed trade available from PARTY A')
        self.log.info('Expected Result: Cancel Trade Submitted')
        t2 = self.Submit_Cancelled_Trade_To_MQ(t1)

        self.log.info('Step 3: Check that trade state gets updated from Unconfirmed to cancelled for party A')
        self.log.info('Expected Result: State updated to cancelled')
        response_data = {'status':                            'Cancelled',
                         'sendTo':                            self.Get_Value_From_Message(t1, 'SentBy'),
                         'assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}
        r1 = self.Get_Response_Message_From_MQ(**response_data)

    @istest
    @test_level('Functional')
    @epic(['MCPD-75'])
    @story(['MCPD-373'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('Bilateral Trade')
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def NT_ModifytoUnConf_D2D_MQ(self, data_):
        """
        Verify target status unconfirmed for a unconfirmed trade when modify action is received for that trade and no match found

        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) A new  trade is available for submission
        """
        self.log.info('Step 1: Submit a new trade from Party A')
        t1 = self.Submit_New_Trade_To_MQ(data_['tradeFile'], data_['dataUpdates'])
        response_data = {'status':      'Unconfirmed',
                         'sendTo':      self.Get_Value_From_Message(t1, 'SentBy'),
                         'tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}
        r1 = self.Get_Response_Message_From_MQ(**response_data)

        self.log.info('Expected Result: Trade Submitted')
        # TODO: Verify trade made into the system

        self.log.info('Step 2: Perform a Modify action for new unconfirmed trade available from PARTY A')
        modifications={'Rate': generate_deal_rate()}
        self.log.info('Expected Result: Modify Trade Submitted')
        t2 = self.Submit_Modified_Trade_To_MQ(t1, modifications)

        self.log.info('Step 3: Check that trade state gets updated to Unconfirmed again for party A when no match exists')
        # TODO: Verify no match from pod logs
        self.log.info('Expected Result: State updated to Unconfirmed')
        response_data = {'status':      'Unconfirmed',
                         'sendTo':      self.Get_Value_From_Message(t2, 'SentBy'),
                         'tradeId_TradeRefNbr': self.Get_Value_From_Message(t2, 'tradeId_TradeRefNbr')}
        r2 = self.Get_Response_Message_From_MQ(**response_data)

        self.log.info('Step 4: Check trade details are updated like status details')
        self.log.info('Expected Result: Trade details are updated')
        # TODO: Verify trade status updated

    @istest
    @test_level('Functional')
    @epic(['MCPD-75'])
    @story(['MCPD-373'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('Bilateral Trade')
    @submission('MQ')
    @debug()
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def NT_ModifytoConf_D2D_MQ(self, data_):
        """
        Verify target status confirmed for a unconfirmed trade when modify action is received for that trade and match found

        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) A new  trade is available for submission
        """
        self.log.info('Step 1: Submit a new trade from Party A')
        t1 = self.Submit_New_Trade_To_MQ(data_['tradeFile'], data_['dataUpdates'])
        response_data = {'status':      'Unconfirmed',
                         'sendTo':      self.Get_Value_From_Message(t1, 'SentBy'),
                         'tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}
        r1 = self.Get_Response_Message_From_MQ(**response_data)

        self.log.info('Expected Result: Trade Submitted')
        # TODO : Verify trade made into System

        self.log.info('Step 2: Perform a Modify action for new unconfirmed trade available from PARTY A')
        modifications={'Rate': generate_deal_rate()}
        self.log.info('Expected Result: Modify Trade Submitted')
        t2 = self.Submit_Modified_Trade_To_MQ(t1, modifications)

        self.log.info('Step 3: Check that trade state gets updated to Unconfirmed again for party A')
        self.log.info('Expected Result: State updated to Unconfirmed')
        response_data = {'status':      'Unconfirmed',
                         'sendTo':      self.Get_Value_From_Message(t2, 'SentBy'),
                         'tradeId_TradeRefNbr': self.Get_Value_From_Message(t2, 'tradeId_TradeRefNbr')}
        r2 = self.Get_Response_Message_From_MQ(**response_data)

        self.log.info('Step 4: Check that when a match is found in match pool for modified trade by Party A confirmed trade status is displayed')
        t3 = self.Submit_New_Trade_To_MQ(t2, switch_party_=True)

        self.log.info('Expected Result: Confirmed trade status is updated for Party A and Party B')
        response_data = {'status':                            'Confirmed',
                         'sendTo':                            self.Get_Value_From_Message(t2, 'SentBy'),
                         'assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t2, 'tradeId_TradeRefNbr'),
                         'proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(t3, 'tradeId_TradeRefNbr')}
        r3 = self.Get_Response_Message_From_MQ(**response_data)

        self.log.info('Expected Result: Trades should be in Confirmed state.')
        response_data = {'status':                            'Confirmed',
                         'sendTo':                            self.Get_Value_From_Message(t3, 'SentBy'),
                         'assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t3, 'tradeId_TradeRefNbr'),
                         'proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(t2, 'tradeId_TradeRefNbr')}
        r4 = self.Get_Response_Message_From_MQ(**response_data)

        self.log.info('Step 5: Check trade details are updated like status details')
        self.log.info('Expected Result: Trade details are updated')
        # TODO : Verify trade status details updated

        self.log.info('Step 6: Check that Trade is linked to matching allege trade by assigning a common Match ID')
        self.log.info('Expected Result: Match ID assigned to matching trades')
        assertEqual(self.Get_Value_From_Message(r3, 'assertedEvent_tradeId_MatchID'),
                    self.Get_Value_From_Message(r4, 'assertedEvent_tradeId_MatchID'))

    @istest
    @disabled    #Disabled due to D2B
    @test_level('Functional')
    @epic(['MCPD-75'])
    @story(['MCPD-373'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('Bilateral Trade')
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def NT_NewtoUnconf_D2B_MQ(self, data_):
        """
        Verify target status (Unconfirmed )for a new trade submitted

        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) A new trade is available for submission
        """
        self.log.info('Step 1: Submit a new trade via MQ from Party A')
        t1 = self.Submit_New_Trade_To_MQ(data_['tradeFile'], data_['dataUpdates'])

        self.log.info('Expected Result: Trade Submitted')
        # TODO: Verify trade made it into system

        self.log.info('Step 2: Check for the trade submitted by Party A for which no match exists. Status is displayed as unconfirmed.')
        # TODO: Verify no match was found from pod logs

        self.log.info('Expected Result: Unconfirmed message status is displayed to Party A')
        response_data = {'status':              'Unconfirmed',
                         'sendto':              self.Get_Value_From_Message(t1, 'SentBy'),
                         'tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}
        r1 = self.Get_Response_Message_From_MQ(**response_data)

        self.log.info('Step 3: Check trade details are updated like status details')
        self.log.info('Expected Result: Trade details are updated')
        # TODO: Verify all specified trade details updated

    @istest
    @disabled    #Disabled due to D2B
    @test_level('Functional')
    @epic(['MCPD-75'])
    @story(['MCPD-373'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('Bilateral Trade')
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def NT_UnconftoConf_D2B_MQ(self, data_):
        """
        Verify target status (confirmed) for a Unconfirmed trade available and match found for that trade from Match pool

        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) A new trade is available for submission
        """
        self.log.info('Step 1: Submit a new trade via MQ from Party A a) Ensure the new trade creates an unconfirmed message for which no match exists')
        t1 = self.Submit_New_Trade_To_MQ(data_['tradeFile'], data_['dataUpdates'])
        response_data = {'status':      'Unconfirmed',
                         'sendTo':      self.Get_Value_From_Message(t1, 'SentBy'),
                         'tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}
        r1 = self.Get_Response_Message_From_MQ(**response_data)

        self.log.info('Expected Result: Trade Submitted')
        # TODO: Verify trade made into System
        # TODO: Verify no match found from POD logs

        self.log.info('Step 2: Check for the trade submitted by Party A for which matching trade exists from Party B(Match pool) status is displayed as confirmed')
        t2 = self.Submit_New_Trade_To_MQ(t1, switch_party_=True)

        self.log.info('Expected Result: confirmed message status is displayed to Party A and Party B')
        response_data = {'status':                            'Confirmed',
                         'sendTo':                            self.Get_Value_From_Message(t1, 'SentBy'),
                         'assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr'),
                         'proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(t2, 'tradeId_TradeRefNbr')}
        r2 = self.Get_Response_Message_From_MQ(**response_data)

        response_data = {'status':                            'Confirmed',
                         'sendTo':                            self.Get_Value_From_Message(t2, 'SentBy'),
                         'assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t2, 'tradeId_TradeRefNbr'),
                         'proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}
        r3 = self.Get_Response_Message_From_MQ(**response_data)

        self.log.info('Step 3: Check trade details are updated like status details')
        self.log.info('Trade details are updated')
        # TODO : Verify Trade details updated

        self.log.info('Step 4: Check that Trade is linked to matching allege trade by a common Match ID')
        self.log.info('Expected Result: Match ID assigned to matching trades')
        assertEqual(self.Get_Value_From_Message(r2, 'assertedEvent_tradeId_MatchID'),
                    self.Get_Value_From_Message(r3, 'assertedEvent_tradeId_MatchID'))

    @istest
    @disabled    #Disabled due to D2B
    @test_level('Functional')
    @epic(['MCPD-75'])
    @story(['MCPD-373'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('Bilateral Trade')
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def NT_NewtoConf_D2B_MQ(self ,data_):
        """
        Verify target status (confirmed) for a new Initial trade submitted and match found for that trade from Match pool

        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) A new trade is available for submission
        """
        self.log.info('Step 0: Initial trade must exist in system from Party A')
        t0 = self.Submit_New_Trade_To_MQ(data_['tradeFile'], data_['dataUpdates'])

        self.log.info('Step 1: Submit a new trade via MQ from Party B')
        t1 = self.Submit_New_Trade_To_MQ(t0, data_['dataUpdates'], switch_party_=True)

        self.log.info('Expected Result: Trade Submitted')
        # TODO: Verify trade made into System

        self.log.info('Step 2: Check for the trade submitted by Party A for which matching trade exists from Party B status is displayed as confirmed directly')
        self.log.info('Expected Result: Confirmed message status is displayed to Party A and Party B')
        response_data = {'status':                            'Confirmed',
                         'sendTo':                            self.Get_Value_From_Message(t0, 'SentBy'),
                         'assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t0, 'tradeId_TradeRefNbr'),
                         'proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}
        r1 = self.Get_Response_Message_From_MQ(**response_data)

        response_data = {'status':                            'Confirmed',
                         'sendTo':                            self.Get_Value_From_Message(t1, 'SentBy'),
                         'assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr'),
                         'proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(t0, 'tradeId_TradeRefNbr')}
        r2 = self.Get_Response_Message_From_MQ(**response_data)

        self.log.info('Step 3: Check trade details are updated like status details')
        self.log.info('Expected Result: Trade details are updated')
        # TODO: Verify from pod logs

        self.log.info('Step 4: Check that Trade is linked to matching allege trade by a common Match ID')
        self.log.info('Expected Result: Match ID assigned to matching trades')
        assertEqual(self.Get_Value_From_Message(r1, 'assertedEvent_tradeId_MatchID'),
                    self.Get_Value_From_Message(r2, 'assertedEvent_tradeId_MatchID'))

    @istest
    @disabled    #Disabled due to D2B
    @test_level('Functional')
    @epic(['MCPD-75'])
    @story(['MCPD-373'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('Bilateral Trade')
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def NT_UnconftoCancelled_D2B_MQ(self, data_):
        """
        Verify target status(cancelled) for a unconfirmed trade for which cancel Action is received

        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) A new Cancel trade is available for submission
        """
        self.log.info('Step 1: Submit a new trade from Party A')
        t1 = self.Submit_New_Trade_To_MQ(data_['tradeFile'], data_['dataUpdates'])

        self.log.info('Expected Result: Trade Submitted')
        # TODO: Verify trade made into the system

        self.log.info('Step 2: Perform a cancel action for new unconfirmed trade available from PARTY A')
        self.log.info('Expected Result: Cancel Trade Submitted')
        t2 = self.Submit_Cancelled_Trade_To_MQ(t1)

        self.log.info('Step 3: Check that trade state gets updated from Unconfirmed to cancelled for party A')
        self.log.info('Expected Result: State updated to cancelled')
        response_data = {'status':                            'Cancelled',
                         'sendTo':                            self.Get_Value_From_Message(t1, 'SentBy'),
                         'assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}
        r1 = self.Get_Response_Message_From_MQ(**response_data)

    @istest
    @disabled    #Disabled due to D2B
    @test_level('Functional')
    @epic(['MCPD-75'])
    @story(['MCPD-373'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('Bilateral Trade')
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def NT_ModifytoUnConf_D2B_MQ(self, data_):
        """
        Verify target status unconfirmed for a unconfirmed trade when modify action is received for that trade and no match found

        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) A new  trade is available for submission
        """
        self.log.info('Step 1: Submit a new trade from Party A')
        t1 = self.Submit_New_Trade_To_MQ(data_['tradeFile'], data_['dataUpdates'])
        response_data = {'status':      'Unconfirmed',
                         'sendTo':      self.Get_Value_From_Message(t1, 'SentBy'),
                         'tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}
        r1 = self.Get_Response_Message_From_MQ(**response_data)

        self.log.info('Expected Result: Trade Submitted')
        # TODO: Verify trade made into the system

        self.log.info('Step 2: Perform a Modify action for new unconfirmed trade available from PARTY A')
        modifications={'Rate': generate_deal_rate()}
        self.log.info('Expected Result: Modify Trade Submitted')
        t2 = self.Submit_Modified_Trade_To_MQ(t1, modifications)

        self.log.info('Step 3: Check that trade state gets updated to Unconfirmed again for party A when no match exists')
        # TODO: Verify no match from pod logs
        self.log.info('Expected Result: State updated to Unconfirmed')
        response_data = {'status':      'Unconfirmed',
                         'sendTo':      self.Get_Value_From_Message(t2, 'SentBy'),
                         'tradeId_TradeRefNbr': self.Get_Value_From_Message(t2, 'tradeId_TradeRefNbr')}
        r2 = self.Get_Response_Message_From_MQ(**response_data)

        self.log.info('Step 4: Check trade details are updated like status details')
        self.log.info('Expected Result: Trade details are updated')
        # TODO: Verify trade status updated

    @istest
    @disabled    #Disabled due to D2B
    @test_level('Functional')
    @epic(['MCPD-75'])
    @story(['MCPD-373'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('Bilateral Trade')
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def NT_ModifytoConf_D2B_MQ(self, data_):
        """
        Verify target status confirmed for a unconfirmed trade when modify action is received for that trade and match found

        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) A new  trade is available for submission
        """
        self.log.info('Step 1: Submit a new trade from Party A')
        t1 = self.Submit_New_Trade_To_MQ(data_['tradeFile'], data_['dataUpdates'])
        response_data = {'status':      'Unconfirmed',
                         'sendTo':      self.Get_Value_From_Message(t1, 'SentBy'),
                         'tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}
        r1 = self.Get_Response_Message_From_MQ(**response_data)

        self.log.info('Expected Result: Trade Submitted')
        # TODO : Verify trade made into System

        self.log.info('Step 2: Perform a Modify action for new unconfirmed trade available from PARTY A')
        rate = generate_deal_rate(decimal_places=4)
        modifications={'Rate': rate}
        self.log.info('Expected Result: Modify Trade Submitted')
        t2 = self.Submit_Modified_Trade_To_MQ(t1, modifications)

        self.log.info('Step 3: Check that trade state gets updated to Unconfirmed again for party A')
        self.log.info('Expected Result: State updated to Unconfirmed')
        response_data = {'status':              'Unconfirmed',
                         'sendTo':              self.Get_Value_From_Message(t2, 'SentBy'),
                         'tradeId_TradeRefNbr': self.Get_Value_From_Message(t2, 'tradeId_TradeRefNbr'),
                         'Rate':                rate}
        r2 = self.Get_Response_Message_From_MQ(**response_data)

        self.log.info('Step 4: Check that when a match is found in match pool for modified trade by Party A confirmed trade status is displayed')
        t3 = self.Submit_New_Trade_To_MQ(t1, switch_party_=True)

        self.log.info('Expected Result: Confirmed trade status is updated for Party A and Party B')
        response_data = {'status':                            'Confirmed',
                         'sendTo':                            self.Get_Value_From_Message(t2, 'SentBy'),
                         'assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t2, 'tradeId_TradeRefNbr'),
                         'proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(t3, 'tradeId_TradeRefNbr')}
        r3 = self.Get_Response_Message_From_MQ(**response_data)

        self.log.info('Expected Result: Trades should be in Confirmed state.')
        response_data = {'status':                            'Confirmed',
                         'sendTo':                            self.Get_Value_From_Message(t3, 'SentBy'),
                         'assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t3, 'tradeId_TradeRefNbr'),
                         'proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(t2, 'tradeId_TradeRefNbr')}
        r4 = self.Get_Response_Message_From_MQ(**response_data)

        self.log.info('Step 5: Check trade details are updated like status details')
        self.log.info('Expected Result: Trade details are updated')
        # TODO : Verify trade status details updated

        self.log.info('Step 6: Check that Trade is linked to matching allege trade by assigning a common Match ID')
        self.log.info('Expected Result: Match ID assigned to matching trades')
        assertEqual(self.Get_Value_From_Message(r3, 'assertedEvent_tradeId_MatchID'),
                    self.Get_Value_From_Message(r4, 'assertedEvent_tradeId_MatchID'))
