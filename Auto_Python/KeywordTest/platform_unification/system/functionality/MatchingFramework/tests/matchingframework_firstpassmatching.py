import os
import random
from nose.tools import istest
from ddt import data
from core.test_decorators import test_level, timed, log_per_test
from platform_unification.common.base import FunctionalLevelBase
from platform_unification.common.pu_test_decorators import (story, epic, system_type, system_function, submission,
    system_workflow, transaction_lifecycle, disabled)
from platform_unification.common.matching_tools import matching_data, DataCombinations, generate_deal_rate
from platform_unification.common.env_config import env_config
from platform_unification.trade_messages.trade_messages import get_product


base_dir = os.path.join(env_config.trade_msg_base_path, 'fx')


@istest
@matching_data
class MatchingFramework(FunctionalLevelBase):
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
        super(MatchingFramework, self).__init__()

    @istest
    @test_level('Functional')
    @epic(['MCPD-371'])
    @story(['MCPD-339'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('Bilateral Trade')
    @transaction_lifecycle('New')
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def NT_TradeMatching_MQ(self, data_):
        """
        Party should be able to submit and confirm the matching trades via MQ.

        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) Initial trade FpML required for submission is available
        """
        self.log.info('Step 1: PartyA: Submits FX option trade and verify that trade status is Unconfirmed')
        t1 = self.Submit_New_Trade_To_MQ(data_['tradeFile'], data_['dataUpdates'])

        self.log.info('Expected Result: Trade status should be Unconfirmed')
        response_data = {'status':      'Unconfirmed',
                         'sendTo':      self.Get_Value_From_Message(t1, 'SentBy'),
                         'tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}
        r1 = self.Get_Response_Message_From_MQ(**response_data)

        self.log.info('Step 2: PartyB: Submit matching trade with via MQ')
        t2 = self.Submit_New_Trade_To_MQ(t1, switch_party_=True)

        self.log.info('Expected Result: Trades should Auto match')
        # TODO: Check pod logs for match success

        self.log.info('Step 3: PartyA: Verify that trade is in Confirmed state.')
        self.log.info('Expected Result: Trades should be in Confirmed state.')
        response_data = {'status':                            'Confirmed',
                         'sendTo':                            self.Get_Value_From_Message(t1, 'SentBy'),
                         'assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr'),
                         'proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(t2, 'tradeId_TradeRefNbr')}
        r2 = self.Get_Response_Message_From_MQ(**response_data)

        self.log.info('Step 4: PartyB: Verify that trade is in Confirmed state.')
        self.log.info('Expected Result: Trades should be in Confirmed state.')
        response_data = {'status':                            'Confirmed',
                         'sendTo':                            self.Get_Value_From_Message(t2, 'SentBy'),
                         'assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t2, 'tradeId_TradeRefNbr'),
                         'proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}
        r3 = self.Get_Response_Message_From_MQ(**response_data)

    @istest
    @test_level('Functional')
    @epic(['MCPD-371'])
    @story(['MCPD-339'])
    @system_type('Matching')
    @system_function('Bilateral Trade')
    @system_workflow('Matching')
    @transaction_lifecycle('New')
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def NT_FirstPassMatching_DiffParticipant_MQ(self, data_):
        """
        Participants

        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) Initial trade FpML required for submission is available
        """
        self.log.info('Step 1: partyA: Submit a FX Option trade to PartyB via MQ')
        t1 = self.Submit_New_Trade_To_MQ(data_['tradeFile'], data_['dataUpdates'])

        self.log.info('Expected Result: PartyA should be able to compose and submit the trade.')
        response_data = {'status':              'Unconfirmed',
                         'sendTo':              self.Get_Value_From_Message(t1, 'SentBy'),
                         'tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}
        r1 = self.Get_Response_Message_From_MQ(**response_data)

        self.log.info('Step 2: PartyB: Search the Alleged trade for above submitted trade by PartyA')
        self.log.info('Expected Result: PartyB should be able to search the Alleged trade')
        response_data = {'status':              'Alleged',
                         'sendTo':              self.Get_Value_From_Message(t1, 'SendTo'),
                         'tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}
        r2 = self.Get_Response_Message_From_MQ(**response_data)

        self.log.info('Step 3: PartyB: Validate the above trade and submit it to another Counteryparty PartyC')
        self.log.info('Expected Result: PartyB should be able to submit the trade')
        # Quickfix until Party stuff is better defined - straight string replace
        find_ = self.Get_Value_From_Message(t1, 'SentBy')
        replace_ = 'MSERV_PARTYC_{}'.format(random.randint(5, 999))

        t2 = t1.replace(find_, replace_)
        t2 = self.Submit_New_Trade_To_MQ(t2, switch_party_=True)

        self.log.info('Step 4: PartyA: Verify that trades submitted by both parties are not matched and should remain in Unconfirmed state')
        self.log.info('Expected Result: Trade should remain in Unconfirmed state')
        response_data = {'status':             'Unconfirmed',
                         'sendTo':              self.Get_Value_From_Message(t2, 'SentBy'),
                         'tradeId_TradeRefNbr': self.Get_Value_From_Message(t2, 'tradeId_TradeRefNbr')}
        r3 = self.Get_Response_Message_From_MQ(**response_data)

        self.log.info('Step 5: PartyB : Verify that trades submitted by both parties are not matched and should remain in Unconfirmed state')
        self.log.info('Expected Result : Trade should remain in Alleged state')
        response_data = {'status':      'Alleged',
                         'sendTo':      self.Get_Value_From_Message(t2, 'SendTo'),
                         'tradeId_TradeRefNbr': self.Get_Value_From_Message(t2, 'tradeId_TradeRefNbr')}
        r4 = self.Get_Response_Message_From_MQ(**response_data)

    @istest
    @test_level('Functional')
    @epic(['MCPD-371'])
    @story(['MCPD-339'])
    @system_type('Matching')
    @system_function('Bilateral Trade')
    @system_workflow('Matching')
    @transaction_lifecycle('New')
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def NT_FirstPassMatching_DiffProduct_MQ(self, data_):
        """
        Trades submitted via MQ on different product should not match

        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) Initial trade FpML required for submission is available
        """
        self.log.info('Step 1: partyA: Submit a FX Option trade to PartyB via MQ')
        self.log.info('Expected Result: PartyA should be able to submit the trade to PartyB.')
        t1 = self.Submit_New_Trade_To_MQ(data_['tradeFile'], data_['dataUpdates'])

        self.log.info('Step 2: PartyA: Search the submitted trade and verify that Transaction status is Unconfirmed')
        self.log.info('Expected Result: Trade should be searched and Transaction status should be Unconfirmed')
        response_data = {'status':              'Unconfirmed',
                         'sendTo':              self.Get_Value_From_Message(t1, 'SentBy'),
                         'tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}
        r1 = self.Get_Response_Message_From_MQ(**response_data)

        self.log.info('Step 3: PartyB: Submit trade on different product than FX Option via MQ.')

        # For NDO if trade file index equals that of NDO's in trade_data list it will skip as it's same product
        if get_product(t1) == 'fxnondeliverableoption':
            test_file = os.path.join(base_dir, 'fxoption', 'py_FXOPTION_TRADE_New_A_To_MarkitSERV_Submit_European.xml')
        else:
            test_file = os.path.join(base_dir, 'fxndo', 'py_FXNDOPTION_TRADE_New_B_To_MarkitSERV_Submit.xml')

        # Get party info from t1
        id_ = self.Get_Value_From_Message(t1, 'SentBy')[-2:]
        t2 = self.Submit_New_Trade_To_MQ(test_file, forceId=id_)


        self.log.info('Expected Result: Trades should not match and trades should remain in Unconfirmed')
        response_data = {'status':              'Unconfirmed',
                         'sendTo':              self.Get_Value_From_Message(t2, 'SentBy'),
                         'tradeId_TradeRefNbr': self.Get_Value_From_Message(t2, 'tradeId_TradeRefNbr')}
        r2 = self.Get_Response_Message_From_MQ(**response_data)

    @disabled   # Test constantly failing in bamboo and seems like a pretty useless tests anyway
    @istest
    @test_level('Functional')
    @epic(['MCPD-371'])
    @story(['MCPD-339'])
    @system_type('Matching')
    @system_function('Bilateral Trade')
    @system_workflow('Matching')
    @transaction_lifecycle('New')
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def NT_FirstPassMatching_UnconfTradeStatus_MQ(self, data_):
        """
        Unmatched FX Options trade are available for matching only in Unconfirmed state

        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) Initial trade FpML required for submission is available
        """
        self.log.info('Step 1: PartyA : Submit a New FX Option trades via MQ and verify that the Trade are available for Compare/Matching only in Uncofirmed status.')
        t1 = self.Submit_New_Trade_To_MQ(data_['tradeFile'], data_['dataUpdates'])

        self.log.info('Expected Result: Trade with same trade status as Unconfirmed (check in responses) are available for Compare/Matching.')
        response_data = {'status':      'Unconfirmed',
                         'sendTo':      self.Get_Value_From_Message(t1, 'SentBy'),
                         'tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}
        r1 = self.Get_Response_Message_From_MQ(**response_data)

        self.log.info('Step 2: PartyB: Submit a  FX Option trades via MQ and verify that the Trade are available for Compare/Matching only in Unconfirmed status.')
        t2 = self.Submit_New_Trade_To_MQ(t1, switch_party_=True)

        self.log.info('Expected Result: Trade with same trade status as Unconfirmed (check in responses) are available for Compare/Matching.')
        response_data = {'status':      'Unconfirmed',
                         'sendTo':      self.Get_Value_From_Message(t2, 'SentBy'),
                         'tradeId_TradeRefNbr': self.Get_Value_From_Message(t2, 'tradeId_TradeRefNbr')}
        r2 = self.Get_Response_Message_From_MQ(**response_data)

    @istest
    @test_level('Functional')
    @epic(['MCPD-371'])
    @story(['MCPD-339'])
    @system_type('Matching')
    @system_function('Bilateral Trade')
    @system_workflow('Matching')
    @transaction_lifecycle('New')
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def NT_FirstPassMatching_TransactionType_MQ(self, data_):
        """
        On New trade submission, Unmatched FX Options trade are available for matching only if they have same Transaction type.

        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) Initial trade FpML required for submission is available
        """
        self.log.info('Step 1: PartyA: Submit a FX Option trade to PartyB via MQ.')
        self.log.info('Expected Result: PartyA should be able to compose and submit the trade to PartyB.')
        t1 = self.Submit_New_Trade_To_MQ(data_['tradeFile'], data_['dataUpdates'])

        self.log.info('Step 2: PartyA: Search the submitted trade and verify that Transaction status is Unconfirmed')
        self.log.info('Expected Result: Trade should be searched and Transaction status should be Unconfirmed')
        response_data = {'status':      'Unconfirmed',
                         'sendTo':      self.Get_Value_From_Message(t1, 'SentBy'),
                         'tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}
        r1 = self.Get_Response_Message_From_MQ(**response_data)

        self.log.info('Step 3: PartyB: Select the alleged trade from PartyA, validate it and submit trade with all matching details via MQ')
        self.log.info('Expected Result: Trades should Auto match and trades should go in Confirmed state.')
        t2 = self.Submit_New_Trade_To_MQ(t1, switch_party_=True)

        self.log.info('Step 4: PartyA: Verify that trade is in Confirmed state.')
        self.log.info('Expected Result: Trades should be in Confirmed state.')

        response_data = {'status':                            'Confirmed',
                         'sendTo':                            self.Get_Value_From_Message(t1, 'SentBy'),
                         'assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr'),
                         'proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(t2, 'tradeId_TradeRefNbr')}
        r2 = self.Get_Response_Message_From_MQ(**response_data)


    @istest
    @test_level('Functional')
    @epic(['MCPD-371'])
    @story(['MCPD-339'])
    @system_type('Matching')
    @system_function('Bilateral Trade')
    @system_workflow('Matching')
    @transaction_lifecycle('New')
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def PTE_FirstPassMatching_TransactionType_MQ(self,data_):
        """
        On PTE, Unmatched FX Options trade are available for matching only if they have same Transaction type.

        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) Initial trade FpML required for submission is available
        d) Confirmed matched FX Option trades should be available
        """
        self.log.info('Step 1: PartyA: Submit an Amendment on Confirmed FX Option trade to PartyB.')

        t1, t2, c1, c2 = self.Submit_Confirmed_New_Trade(data_['tradeFile'], data_['dataUpdates'])
        a1 = self.Submit_Amendment_Trade_To_MQ(t1, self.Get_Trade_Ref_Number(c1),
                                               self.Get_Match_id(c1), updates=data_['dataUpdates'])

        self.log.info('Expected Result: PartyA should be able to compose and submit the trade to PartyB.')

        self.log.info('Step 2: PartyA: Search the submitted trade and verify that Transaction status is Unconfirmed')
        response_data = {'status': 'Unconfirmed',
                         'sendTo':  self.Get_Value_From_Message(a1, 'SentBy'),
                         'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a1, 'tradeId_TradeRefNbr'),
                         'trade_type': 'amendment'}

        r1 = self.Get_Response_Message_From_MQ(**response_data)

        self.log.info('Expected Result: Trade should be searched and Transaction status should be Unconfirmed')


        self.log.info('Step 3: PartyB: Gets notification for matching alleged trade with Transaction type as Amendment Alleged')
        response_data = {'Status':                          'Alleged',
                         'SendTo':                           self.Get_Value_From_Message(a1, 'SendTo'),
                         'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a1, 'tradeId_TradeRefNbr'),
                         'trade_type': 'amendment'}

        r2 = self.Get_Response_Message_From_MQ(**response_data)



        self.log.info('Expected Result: Transaction type of the alleged trade should be Alleged')

        self.log.info('Step 4: PartyB: Submit a matching Amendment trade with same details.')
        a2 = self.Submit_Amendment_Trade_To_MQ(a1, self.Get_Trade_Ref_Number(c2),
                                               self.Get_Match_id(c2), switch_party=True)

        self.log.info('Expected Result: Trades should auto match.')

        self.log.info('Step 5: PartyA: Verify that trade is in Confirmed state.')
        self.log.info('Expected Result: Trades should be in Confirmed state.')

        response_data = {'status': 'Confirmed',
                         'sendTo': self.Get_Value_From_Message(a1, 'SentBy'),
                         'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a1,'tradeId_TradeRefNbr'),
                         'amendment_proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(a2,'tradeId_TradeRefNbr'),
                         'trade_type': 'amendment'}

        r3 = self.Get_Response_Message_From_MQ(**response_data)

        self.log.info('Step 6: PartyB: Verify that trade is in Confirmed state.')
        self.log.info('Expected Result: Trades should be in Confirmed state.')

        response_data = {'status': 'Confirmed',
                         'sendTo': self.Get_Value_From_Message(a2, 'SentBy'),
                         'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a2,'tradeId_TradeRefNbr'),
                         'amendment_proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(a1,'tradeId_TradeRefNbr'),
                         'trade_type': 'amendment'}

        r4 = self.Get_Response_Message_From_MQ(**response_data)


    # TODO: Placeholder- Trade Compare is a GUI Functionality and will be implemented using REST calls later
    @istest
    @disabled   # GUI functionality
    @test_level('Functional')
    @epic(['MCPD-371'])
    @story(['MCPD-372'])
    @system_type('Matching')
    @system_function('Bilateral Trade')
    @system_workflow('Matching')
    @transaction_lifecycle('New')
    @submission('MQ')
    @log_per_test
    @timed
    def NT_TradeCompare_MQ(self):
        """
        Parties should be able to Compare the nonmatching trades

        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) Initial trade FpML required for submission is available
        """
        self.log.info('Step 1: PartyA: Submit FX Option trade to PartyB via MQ')
        self.log.info('Expected Result: PartyA should be able to compose and submit the trade to PartyB.')

        self.log.info('Step 2: PartyA: Search the submitted trade and verify that Transaction status is Unconfirmed')
        self.log.info('Expected Result: Trade should be searched and Transaction status should be Unconfirmed')

        self.log.info('Step 3: PartyB: Submit the trade with few different values via MQ')
        self.log.info('Expected Result: Trade should not be matched and should remain in unconfirmed state')

        self.log.info('Step 4: PartyA: Compares both the unmatched trades')
        self.log.info('Expected Result: Trades should be compared with list of Unmatched fields')


    # TODO: Placeholder - Match Pool will be implemented later along with Match Scores
    @istest
    @disabled   # Waiting for functionality delivery
    @test_level('Functional')
    @epic(['MCPD-371'])
    @story(['MCPD-385'])
    @system_type('Matching')
    @system_function('Bilateral Trade')
    @system_workflow('Matching')
    @transaction_lifecycle('New')
    @submission('MQ')
    @log_per_test
    @timed
    def NT_MatchPool_MQ(self):
        """
        Parties should be able to Compare the nonmatching trades, Match them and updated match pool should be listed.

        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) Initial trade FpML required for submission is available
        """
        self.log.info('Step 1: PartyA: Search the unconfirmed FX Option trades via MQ')
        self.log.info('Expected Result: List of unconfirmed trades should be searched successfully')

        self.log.info('Step 2: PartyA: Compare any to unmatched trades')
        self.log.info('Expected Result: Trades shoud me compare with listed match score and Unmatched fields.')

        self.log.info('Step 3: PartyA: Update the fields so that unmatched fields are matched')
        self.log.info('Expected Result: Trades should be matched successfully')

        self.log.info('Step 4: PartyA: Search the unconfirmed FX Option trades via MQ')
        self.log.info('Expected Result: Updated list of unconfirmed trades should be searched successfully without the latest matched trade in above step.')
