import os
import random
from nose.tools import istest
from ddt import data
from core.test_decorators import test_level, timed, log_per_test
from platform_unification.common.base import FunctionalLevelBase
from platform_unification.common.pu_test_decorators import (story, epic, system_type, system_function, submission,
    system_workflow, transaction_lifecycle, disabled, jira_issue)
from platform_unification.common.matching_tools import matching_data, DataCombinations, generate_deal_rate
from platform_unification.common.env_config import env_config
from core.utils import read_file_contents, AutoAssertionError


base_dir = os.path.join(env_config.trade_msg_base_path, 'fx')


@istest
@disabled
@matching_data
class MatchingFramework_SecondPassMatchingFramework(FunctionalLevelBase):
    trade_data = [
        {'tradeIndex': '1',
         'tradeFile': os.path.join(base_dir, 'fxoption', 'py_FXOPTION_TRADE_New_A_To_MarkitSERV_Submit.xml')},
    ]

    fx_option_trade_data_updates_without_matching = [
       {'dataIndex': 1, 'dataUpdates': {'Master Agreement Version':   1992}}
    ]

    combined_non_match = DataCombinations(trade_data, fx_option_trade_data_updates_without_matching)

    #TODO: Applicable for FXCredits Product
    @istest
    @test_level('Functional')
    @epic(['MCPD-41'])
    @story(['MCPD-794'])
    @system_type('Matching')
    @system_function('Bilateral Trade')
    @system_workflow('Matching')
    @transaction_lifecycle('New')
    @submission('MQ')
    @log_per_test
    @timed
    def NT_SecondPassMatching_ToleranceMatch(self):
        """
        Parties submit trade with one party's without Tolerence level, modified trade to be within tolerence and matched.

        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) Initial trade FpML required for submission is available
        """

        self.log.info('Step 1: Party A submits a trade via MQ')
        self.log.info('Expected Result: Trade is submitted successfully')

        self.log.info('Step 2: PartyB submits a trade same as PartyA but with PaymentAmount outside of tolerence')
        self.log.info('Expected Result: Trade is submitted successfully')

        self.log.info('Step 3: Both trades should not match')
        self.log.info('Expected Result: Trades are Unmatched')

        self.log.info('Step 4: PartyA submits a modifcation to with PaymentAmount inside of tolorence')
        self.log.info('Expected Result: New trade is created which is within PaymentAmount tolerence')

        self.log.info('Step 5: New Trade and PartyB trade should automatch')
        self.log.info('Expected Result: Trades are Automatched')


    #TODO will be covered once the functionality is available
    @istest
    @test_level('Functional')
    @epic(['MCPD-41'])
    @story(['MCPD-794'])
    @system_type('Matching')
    @system_function('Bilateral Trade')
    @system_workflow('Matching')
    @transaction_lifecycle('New')
    @submission('MQ')
    @log_per_test
    @timed
    def NT_SecondPassMatching_InverseMatch(self):
        """
        Parties submit trade with same Directional fields, modified trade with Inverse directional fields and matched.
        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) Initial trade FpML required for submission is available
        """

        self.log.info('Step 1: PartyA submits a Trade via MQ')
        self.log.info('Expected Result: Trade is submitted successfully')

        self.log.info('Step 2: PartyB submits a trade same as PartyA but with same Directional fields')
        self.log.info('Expected Result: Trade is submitted successfully')

        self.log.info('Step 3: Both trades should not match')
        self.log.info('Expected Result: Trades are Unmatched')

        self.log.info('Step 4: PartyA submits a modification trade with inversing the Directional fields value as that'
                      ' of PartyB')
        self.log.info('Expected Result: New Trade is created with inversed Directional fields as that of PartyB')

        self.log.info('Step 5: New Trade and PartyB trade should automatch')
        self.log.info('Expected Result: Trades are Automatched')

    #TODO waiting for implementation
    @istest
    @test_level('Functional')
    @epic(['MCPD-41'])
    @story(['MCPD-794'])
    @system_type('Matching')
    @system_function('Bilateral Trade')
    @system_workflow('Matching')
    @transaction_lifecycle('New')
    @submission('MQ')
    @log_per_test
    @timed
    def NT_SecondPassMatch_CrossMatch(self):
        """
        Parties submit trade with different Cross Match field values to be automatched.

        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) Initial trade FpML required for submission is available
        """

        self.log.info('Step 1: PartyA submits a trade with ClearingBroker field value')
        self.log.info('Expected Result: Trade is submitted successfully')

        self.log.info('Step 2: PartyB submits a trade with a different Clearing Broker value')
        self.log.info('Expected Result: Trade is submitted successfully')

        self.log.info('Step 3: Both trades should match')
        self.log.info('Expected Result: Trades are automatched')


@istest
@matching_data
class MatchingFramework_SecondPassMatchingFramework_MatchField_FXOption(FunctionalLevelBase):
    trade_data = [
        {'tradeIndex': 'FxOption_1',
         'tradeFile': os.path.join(base_dir, 'fxoption', 'py_FXOPTION_TRADE_New_A_To_MarkitSERV_Submit.xml')},
        {'tradeIndex': 'FxOption_2',
         'tradeFile': os.path.join(base_dir, 'fxoption', 'py_FXOPTION_TRADE_New_A_To_MarkitSERV_Submit_American.xml')},
    ]

    fx_option_trade_data_updates_matching_fields = [
        {'dataIndex': 1, 'dataUpdates': {'Put Currency Amount': 150000}},
        {'dataIndex': 2, 'dataUpdates': {'Put Currency Currency': 'EUR'}},
        {'dataIndex': 3, 'dataUpdates': {'Premium Amount':   5000}},
        {'dataIndex': 4, 'dataUpdates': {'Premium Currency': 'EUR'}},
        {'dataIndex': 5, 'dataUpdates': {'Trade Date': '2011-05-02'}},
        {'dataIndex': 6, 'dataUpdates': {'Expiration Time': '14:15:00'}},
        {'dataIndex': 7, 'dataUpdates': {'Call Currency Amount': 200000}},
        {'dataIndex': 8, 'dataUpdates': {'Call Currency Currency': 'USD'}},
        {'dataIndex': 9, 'dataUpdates': {'Option Quote Basis': 'PutCurrencyPerCallCurrency'}},
        {'dataIndex': 10, 'dataUpdates': {'Strike Price': 12345130.91751235}},
        {'dataIndex': 11, 'dataUpdates': {'Premium Payment Date': '2011-02-06'}},
        {'dataIndex': 12, 'dataUpdates': {'Expiration Date': '2012-02-04'}},
        {'dataIndex': 13, 'dataUpdates': {'Expiration Time Business Center': 'EUTA'}},
        {'dataIndex': 14, 'dataUpdates': {'Settlement Date': '2012-04-20'}},
        # Mandatory Fields according to schema but marked as Optional in the Unifield_fields.xls
        {'dataIndex': 15, 'dataUpdates': {'Premium Payment Date Business Center': 'FOLLOWING'}}
    ]

    combined_match = DataCombinations(trade_data, fx_option_trade_data_updates_matching_fields)

    @istest
    @test_level('Functional')
    @epic(['MCPD-41'])
    @story(['MCPD-794'])
    @system_type('Matching')
    @system_function('Bilateral Trade')
    @system_workflow('Matching')
    @transaction_lifecycle('New')
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_match.combinations)
    def NT_SecondPassMatching_MatchField(self, data_):
        """
        Parties should be able to submit trades with different matching fields value and then modified to be matched

        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) Initial trade FpML required for submission is available
        """

        self.log.info('Step 1: PartyA submits a trade via MQ')
        t1 = self.Submit_New_Trade_To_MQ(data_['tradeFile'])
        response_data = {'status':      'Unconfirmed',
                         'sendTo':      self.Get_Value_From_Message(t1, 'SentBy'),
                         'tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}
        r1 = self.Get_Response_Message_From_MQ(**response_data)
        self.log.info('Expected Result: Trade is submitted successfully and status in Unconfirmed')

        self.log.info('Step 2: PartyB submits a different trade as PartyA with Matching fields value modified')
        t2 = self.Submit_New_Trade_To_MQ(t1, data_['dataUpdates'], switch_party_=True)
        response_data = {'status':      'Unconfirmed',
                         'sendTo':      self.Get_Value_From_Message(t2, 'SentBy'),
                         'tradeId_TradeRefNbr': self.Get_Value_From_Message(t2, 'tradeId_TradeRefNbr')}
        r2 = self.Get_Response_Message_From_MQ(**response_data)
        self.log.info('Expected Result: Trade is submitted successfully and status in Unconfirmed')

        self.log.info('Step 3: PartyA submits a modified trade to match PartyB trade')
        t3 = self.Submit_Modified_Trade_To_MQ(t1, data_['dataUpdates'])
        self.log.info('Expected Result: Modified trade is created which matches PartyB trade')

        self.log.info('Step 4: Modified Trade and PartyB trade should automatch')
        response_data = {'status':                            'Confirmed',
                         'sendTo':                            self.Get_Value_From_Message(t2, 'SentBy'),
                         'assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t2, 'tradeId_TradeRefNbr'),
                         'proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(t3, 'tradeId_TradeRefNbr')}
        r3 = self.Get_Response_Message_From_MQ(**response_data)

        response_data = {'status':                            'Confirmed',
                         'sendTo':                            self.Get_Value_From_Message(t3, 'SentBy'),
                         'assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t3, 'tradeId_TradeRefNbr'),
                         'proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(t2, 'tradeId_TradeRefNbr')}
        r4 = self.Get_Response_Message_From_MQ(**response_data)
        self.log.info('Expected Result: Trades are Automatched')


@istest
@matching_data
class MatchingFramework_SecondPassMatchingFramework_NonMatchField_FXOption(FunctionalLevelBase):
    trade_data = [
        {'tradeIndex': 'FxOption_1',
         'tradeFile': os.path.join(base_dir, 'fxoption', 'py_FXOPTION_TRADE_New_A_To_MarkitSERV_Submit.xml')},
        {'tradeIndex': 'FxOption_2',
         'tradeFile': os.path.join(base_dir, 'fxoption', 'py_FXOPTION_TRADE_New_A_To_MarkitSERV_Submit_American.xml')},
    ]

    fx_option_trade_data_updates_non_matching = [
        {'dataIndex': 1, 'dataUpdates': {'Master Agreement Version':   1992}}
        # Sold As field not available in the FX Option trade data
    ]

    combined_non_match = DataCombinations(trade_data, fx_option_trade_data_updates_non_matching)

    @istest
    @test_level('Functional')
    @epic(['MCPD-41'])
    @story(['MCPD-794'])
    @system_type('Matching')
    @system_function('Bilateral Trade')
    @system_workflow('Matching')
    @transaction_lifecycle('New')
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_non_match.combinations)
    def NT_SecondPassMatching_NonMatchField(self, data_):
        """
        Parties should be able to submit trade with different Non Matching field values and Match them

        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) Initial trade FpML required for submission is available
        """
        self.log.info('Step 1: PartyA submits a trade via MQ')
        t1 = self.Submit_New_Trade_To_MQ(data_['tradeFile'])
        response_data = {'status':      'Unconfirmed',
                         'sendTo':      self.Get_Value_From_Message(t1, 'SentBy'),
                         'tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}
        r1 = self.Get_Response_Message_From_MQ(**response_data)
        self.log.info('Expected Result: Trade is in Unconfirmed State')

        self.log.info('Step2 2: Party B submits a trade with different values of non matching fields')
        t2 = self.Submit_New_Trade_To_MQ(t1,data_['dataUpdates'], switch_party_=True)
        self.log.info('Expected Result: Trades are in Confirmed State')

        self.log.info('Step 3: PartyA checks for Confirmed State')
        response_data = {'status':                            'Confirmed',
                         'sendTo':                            self.Get_Value_From_Message(t1, 'SentBy'),
                         'assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr'),
                         'proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(t2, 'tradeId_TradeRefNbr')}
        r2 = self.Get_Response_Message_From_MQ(**response_data)

        self.log.info('Step 4: PartyB checks for Confirmed State')
        response_data = {'status':                            'Confirmed',
                         'sendTo':                            self.Get_Value_From_Message(t2, 'SentBy'),
                         'assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t2, 'tradeId_TradeRefNbr'),
                         'proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}
        r3 = self.Get_Response_Message_From_MQ(**response_data)
        self.log.info('Expected Result: Trades are Automatched')


@istest
@matching_data
class MatchingFramework_SecondPassMatchingFramework_WithoutMatchFields_FXOption(FunctionalLevelBase):
    trade_data = [
        {'tradeIndex': 'FxOption_1',
         'tradeFile': os.path.join(base_dir, 'fxoption', 'py_FXOPTION_BLANKFIELDS_TRADE_New_A_To_MarkitSERV_Submit.xml')},
        {'tradeIndex': 'FxOption_2',
         'tradeFile': os.path.join(base_dir, 'fxoption', 'py_FXOPTION_TRADE_BLANKFIELDS_New_A_To_MarkitSERV_Submit_American.xml')},
    ]

    fx_option_trade_data_updates_matching_fields = [
        {'dataIndex': 1, 'dataUpdates': {'Premium Payment Date Business Center': 'HKHK'}},
        {'dataIndex': 2, 'dataUpdates': {'Master Agreement Type': 'ISDA'}},
        #we cannot set ContractualDefinition to Blank as enrichments defaults it to ISDA1998FX.
        #Hence data Index 3 cannot be tested for this scenario
        #{'dataIndex': 3, 'dataUpdates': {'Contractual Definitions': 'ISDA1998FX'}}
    ]

    combined_non_match = DataCombinations(trade_data, fx_option_trade_data_updates_matching_fields)

    @istest
    @test_level('Functional')
    @epic(['MCPD-41'])
    @story(['MCPD-794'])
    @jira_issue(['MCPC-329'])
    @system_type('Matching')
    @system_function('Bilateral Trade')
    @system_workflow('Matching')
    @transaction_lifecycle('New')
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_non_match.combinations)
    def NT_SecondPassMatching_WithoutMatchField(self, data_):
        """
        Parties submit trade with and without match field values and then modified to be matched.

        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) Initial trade FpML required for submission is available
        """
        self.log.info('Step 1: PartyA submits a trade without manditory Matching fields')
        t1 = self.Submit_New_Trade_To_MQ(data_['tradeFile'])
        response_data = {'status':      'Unconfirmed',
                         'sendTo':      self.Get_Value_From_Message(t1, 'SentBy'),
                         'tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}
        r1 = self.Get_Response_Message_From_MQ(**response_data)
        self.log.info('Expected Result: Trade is submitted successfully and is in Unconfirmed state')

        self.log.info('Step 2: PartyB submits a new trade same as PartyA but with Matching fields value')
        t2 = self.Submit_New_Trade_To_MQ(t1, data_['dataUpdates'], switch_party_=True)

        response_data = {'status':      'Unconfirmed',
                         'sendTo':      self.Get_Value_From_Message(t2, 'SentBy'),
                         'tradeId_TradeRefNbr': self.Get_Value_From_Message(t2, 'tradeId_TradeRefNbr')}
        r2 = self.Get_Response_Message_From_MQ(**response_data)
        self.log.info('Expected Result: Trade is submitted successfully and is in Unconfirmed state')

        self.log.info('Step 3: PartyA submits a modified trade same as PartyB to include Matching Field values')
        t3 = self.Submit_Modified_Trade_To_MQ(t1, data_['dataUpdates'])
        self.log.info('Expected Result: Modified trade is created which matches PartyB trade')

        self.log.info('Step 4: Modified Trade and PartyB trade should automatch')
        response_data = {'status':                            'Confirmed',
                         'sendTo':                            self.Get_Value_From_Message(t2, 'SentBy'),
                         'assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t2, 'tradeId_TradeRefNbr'),
                         'proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(t3, 'tradeId_TradeRefNbr')}
        r3 = self.Get_Response_Message_From_MQ(**response_data)

        response_data = {'status':                            'Confirmed',
                         'sendTo':                            self.Get_Value_From_Message(t3, 'SentBy'),
                         'assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t3, 'tradeId_TradeRefNbr'),
                         'proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(t2, 'tradeId_TradeRefNbr')}
        r4 = self.Get_Response_Message_From_MQ(**response_data)
        self.log.info('Expected Result: Trades are Automatched')


@istest
@matching_data
class MatchingFramework_SecondPassMatchingFramework_ConditionalMatchFields_FXOption_European(FunctionalLevelBase):
    trade_data = [
        {'tradeIndex': 'FxOption_1',
         'tradeFile': os.path.join(base_dir, 'fxoption', 'py_FXOPTION_TRADE_New_A_To_MarkitSERV_Submit_European.xml')}
    ]

    fx_option_trade_data_updates_conditional_matching_fields = [
        {'dataIndex': 1, 'dataUpdates': {'Master Agreement Date': '2010-12-12'}}
    ]

    combined_condition_match = DataCombinations(trade_data, fx_option_trade_data_updates_conditional_matching_fields)

    @istest
    @test_level('Functional')
    @epic(['MCPD-41'])
    @story(['MCPD-794'])
    @system_type('Matching')
    @system_function('Bilateral Trade')
    @system_workflow('Matching')
    @transaction_lifecycle('New')
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_condition_match.combinations)
    def NT_SecondPassMatching_ConditionalMatchField(self, data_):
        """
        Parties submit trade with and without match field values and then modified to be matched.

        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) Initial trade FpML required for submission is available
        """
        self.log.info('Step 1: PartyA submits a trade without conditional Matching fields')
        t1 = self.Submit_New_Trade_To_MQ(data_['tradeFile'])
        response_data = {'status':      'Unconfirmed',
                         'sendTo':      self.Get_Value_From_Message(t1, 'SentBy'),
                         'tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}
        r1 = self.Get_Response_Message_From_MQ(**response_data)
        self.log.info('Expected Result: Trade is submitted successfully and is in Unconfirmed state')

        self.log.info('Step 2: PartyB submits a new trade same as PartyA but with Conditional Matching fields value')
        t2 = self.Submit_New_Trade_To_MQ(t1, data_['dataUpdates'], switch_party_=True)

        response_data = {'status':      'Unconfirmed',
                         'sendTo':      self.Get_Value_From_Message(t2, 'SentBy'),
                         'tradeId_TradeRefNbr': self.Get_Value_From_Message(t2, 'tradeId_TradeRefNbr')}
        r2 = self.Get_Response_Message_From_MQ(**response_data)
        self.log.info('Expected Result: Trade is submitted successfully and is in Unconfirmed state')

        self.log.info('Step 3: PartyA submits a modified trade same as PartyB to include Conditional Field values')
        t3 = self.Submit_Modified_Trade_To_MQ(t1, data_['dataUpdates'])
        self.log.info('Expected Result: Modified trade is created which matches PartyB trade')

        self.log.info('Step 4: Modified Trade and PartyB trade should automatch')
        response_data = {'status':                            'Confirmed',
                         'sendTo':                            self.Get_Value_From_Message(t2, 'SentBy'),
                         'assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t2, 'tradeId_TradeRefNbr'),
                         'proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(t3, 'tradeId_TradeRefNbr')}
        r3 = self.Get_Response_Message_From_MQ(**response_data)

        response_data = {'status':                            'Confirmed',
                         'sendTo':                            self.Get_Value_From_Message(t3, 'SentBy'),
                         'assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t3, 'tradeId_TradeRefNbr'),
                         'proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(t2, 'tradeId_TradeRefNbr')}
        r4 = self.Get_Response_Message_From_MQ(**response_data)
        self.log.info('Expected Result: Trades are Automatched')


@istest
@matching_data
class MatchingFramework_SecondPassMatchingFramework_ConditionalMatchFields_FXOption_American(FunctionalLevelBase):
    trade_data = [
        {'tradeIndex': 'FxOption_1',
         'tradeFile': os.path.join(base_dir, 'fxoption', 'py_FXOPTION_TRADE_New_A_To_MarkitSERV_Submit_American.xml')},
    ]

    fx_option_trade_data_updates_conditional_matching_fields = [
        {'dataIndex': 1, 'dataUpdates': {'Master Agreement Date': '2010-12-12'}},
        {'dataIndex': 2, 'dataUpdates': {'Commencement Date': '2011-02-01'}}
    ]

    combined_condition_match = DataCombinations(trade_data, fx_option_trade_data_updates_conditional_matching_fields)

    @istest
    @test_level('Functional')
    @epic(['MCPD-41'])
    @story(['MCPD-794'])
    @system_type('Matching')
    @system_function('Bilateral Trade')
    @system_workflow('Matching')
    @transaction_lifecycle('New')
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_condition_match.combinations)
    def NT_SecondPassMatching_ConditionalMatchField(self, data_):
        """
        Parties submit trade with and without match field values and then modified to be matched.

        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) Initial trade FpML required for submission is available
        """
        self.log.info('Step 1: PartyA submits a trade without conditional Matching fields')
        t1 = self.Submit_New_Trade_To_MQ(data_['tradeFile'])
        response_data = {'status':      'Unconfirmed',
                         'sendTo':      self.Get_Value_From_Message(t1, 'SentBy'),
                         'tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}
        r1 = self.Get_Response_Message_From_MQ(**response_data)
        self.log.info('Expected Result: Trade is submitted successfully and is in Unconfirmed state')

        self.log.info('Step 2: PartyB submits a new trade same as PartyA but with Conditional Matching fields value')
        t2 = self.Submit_New_Trade_To_MQ(t1, data_['dataUpdates'], switch_party_=True)

        response_data = {'status':      'Unconfirmed',
                         'sendTo':      self.Get_Value_From_Message(t2, 'SentBy'),
                         'tradeId_TradeRefNbr': self.Get_Value_From_Message(t2, 'tradeId_TradeRefNbr')}
        r2 = self.Get_Response_Message_From_MQ(**response_data)
        self.log.info('Expected Result: Trade is submitted successfully and is in Unconfirmed state')

        self.log.info('Step 3: PartyA submits a modified trade same as PartyB to include Conditional Field values')
        t3 = self.Submit_Modified_Trade_To_MQ(t1, data_['dataUpdates'])
        self.log.info('Expected Result: Modified trade is created which matches PartyB trade')

        self.log.info('Step 4: Modified Trade and PartyB trade should automatch')
        response_data = {'status':                            'Confirmed',
                         'sendTo':                            self.Get_Value_From_Message(t2, 'SentBy'),
                         'assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t2, 'tradeId_TradeRefNbr'),
                         'proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(t3, 'tradeId_TradeRefNbr')}
        r3 = self.Get_Response_Message_From_MQ(**response_data)

        response_data = {'status':                            'Confirmed',
                         'sendTo':                            self.Get_Value_From_Message(t3, 'SentBy'),
                         'assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t3, 'tradeId_TradeRefNbr'),
                         'proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(t2, 'tradeId_TradeRefNbr')}
        r4 = self.Get_Response_Message_From_MQ(**response_data)
        self.log.info('Expected Result: Trades are Automatched')

@istest
@matching_data
class MatchingFramework_SecondPassMatchingFramework_ConditionalMatchFields_FXOption_MasterAgreementDate(FunctionalLevelBase):
    trade_data = [
        {'tradeIndex': 'FxOption_1',
         'tradeFile': os.path.join(base_dir, 'fxoption', 'py_FXOPTION_TRADE_New_A_To_MarkitSERV_Submit_European.xml')},
        {'tradeIndex': 'FxOption_2',
         'tradeFile': os.path.join(base_dir, 'fxoption', 'py_FXOPTION_TRADE_New_A_To_MarkitSERV_Submit_American.xml')},
    ]

    fx_option_trade_data_updates_conditional_matching_fields = [
        {'dataIndex': 1, 'dataUpdates': {},'remove_node':['Master Agreement Date']}
    ]

    combined_condition_match = DataCombinations(trade_data, fx_option_trade_data_updates_conditional_matching_fields)

    @istest
    @test_level('Functional')
    @epic(['MCPD-41'])
    @story(['MCPD-794'])
    @system_type('Matching')
    @system_function('Bilateral Trade')
    @system_workflow('Matching')
    @transaction_lifecycle('New')
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_condition_match.combinations)
    def NT_SecondPassMatching_ConditionalMatchField_MasterAgreementDate(self, data_):
        """
        PartyB removes MasterAgreementDate from fpml to perform Conditional Match

        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) Initial trade FpML required for submission is available
        """
        self.log.info('Step 1: PartyA submits a trade without conditional Matching fields')

        t1 = self.Submit_New_Trade_To_MQ(data_['tradeFile'])
        response_data = {'status':      'Unconfirmed',
                         'sendTo':      self.Get_Value_From_Message(t1, 'SentBy'),
                         'tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}
        r1 = self.Get_Response_Message_From_MQ(**response_data)
        self.log.info('Expected Result: Trade is submitted successfully and is in Unconfirmed state')

        self.log.info('Step 2: PartyB submits a new trade same as PartyA but with Conditional Matching fields value')

        trade_data = self.Remove_Node_From_Message(t1, data_['remove_node'])
        self.log.info('Step 1: PartyA submits the required FpML to the system')
        t2 = self.Submit_New_Trade_To_MQ(trade_data, data_['dataUpdates'], switch_party_=True)

        self.log.info('Step 4: PartyA Trade and PartyB trade should automatch')

        response_data = {'status':                            'Confirmed',
                         'sendTo':                            self.Get_Value_From_Message(t2, 'SentBy'),
                         'assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t2, 'tradeId_TradeRefNbr'),
                         'proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}
        r2 = self.Get_Response_Message_From_MQ(**response_data)

        response_data = {'status':                            'Confirmed',
                         'sendTo':                            self.Get_Value_From_Message(t1, 'SentBy'),
                         'assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr'),
                         'proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(t2, 'tradeId_TradeRefNbr')}
        r3 = self.Get_Response_Message_From_MQ(**response_data)
        self.log.info('Expected Result: Trades are Automatched')

@istest
@matching_data
class MatchingFramework_SecondPassMatchingFramework_ConditionalMatchFields_FXOption_CalculationAgent(FunctionalLevelBase):

    trade_data = [
        {'tradeIndex': 'FxOption_1',
         'tradeFile': os.path.join(base_dir, 'fxoption', 'py_FXOPTION_TRADE_New_A_To_MarkitSERV_Submit_European.xml')},
        {'tradeIndex': 'FxOption_2',
         'tradeFile': os.path.join(base_dir, 'fxoption', 'py_FXOPTION_TRADE_New_A_To_MarkitSERV_Submit_American.xml')},
    ]

    fx_option_trade_data_updates_conditional_matching_fields = [
        {'dataIndex': 1, 'dataUpdates': {}, 'remove_node':['Calculation Agent']}
    ]

    combined_condition_match = DataCombinations(trade_data, fx_option_trade_data_updates_conditional_matching_fields)

    @istest
    @test_level('Functional')
    @epic(['MCPD-41'])
    @story(['MCPD-794'])
    @system_type('Matching')
    @system_function('Bilateral Trade')
    @system_workflow('Matching')
    @transaction_lifecycle('New')
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_condition_match.combinations)
    def NT_SecondPassMatching_ConditionalMatchField_CalculationAgent_AutoMatch(self, data_):
        """
        PartyB removes MasterAgreementDate from fpml to perform Conditional Match

        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) Initial trade FpML required for submission is available
        """
        self.log.info('Step 1: PartyA submits a trade without conditional Matching fields')

        t1 = self.Submit_New_Trade_To_MQ(data_['tradeFile'])
        response_data = {'status':      'Unconfirmed',
                         'sendTo':      self.Get_Value_From_Message(t1, 'SentBy'),
                         'tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}
        r1 = self.Get_Response_Message_From_MQ(**response_data)
        self.log.info('Expected Result: Trade is submitted successfully and is in Unconfirmed state')

        self.log.info('Step 2: PartyB submits a new trade same as PartyA but with Conditional Matching fields value')

        trade_data = self.Remove_Node_From_Message(t1, data_['remove_node'])
        t2 = self.Submit_New_Trade_To_MQ(trade_data, data_['dataUpdates'], switch_party_=True)

        self.log.info('Step 4: PartyA Trade and PartyB trade should automatch')

        response_data = {'status':                            'Confirmed',
                         'sendTo':                            self.Get_Value_From_Message(t2, 'SentBy'),
                         'assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t2, 'tradeId_TradeRefNbr'),
                         'proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}
        r2 = self.Get_Response_Message_From_MQ(**response_data)

        response_data = {'status':                            'Confirmed',
                         'sendTo':                            self.Get_Value_From_Message(t1, 'SentBy'),
                         'assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr'),
                         'proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(t2, 'tradeId_TradeRefNbr')}
        r3 = self.Get_Response_Message_From_MQ(**response_data)
        self.log.info('Expected Result: Trades are Automatched')

    @istest
    @test_level('Functional')
    @epic(['MCPD-41'])
    @story(['MCPD-794'])
    @system_type('Matching')
    @system_function('Bilateral Trade')
    @system_workflow('Matching')
    @transaction_lifecycle('New')
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_condition_match.combinations)
    def NT_SecondPassMatching_ConditionalMatchField_CalculationAgent_ModifyToMatch(self, data_):
        """
        PartyB removes MasterAgreementDate from fpml to perform Conditional Match

        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) Initial trade FpML required for submission is available
        """
        self.log.info('Step 1: PartyA submits a trade without conditional Matching fields')

        t1 = self.Submit_New_Trade_To_MQ(data_['tradeFile'])
        response_data = {'status':      'Unconfirmed',
                         'sendTo':      self.Get_Value_From_Message(t1, 'SentBy'),
                         'tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}
        r1 = self.Get_Response_Message_From_MQ(**response_data)
        self.log.info('Expected Result: Trade is submitted successfully and is in Unconfirmed state')

        self.log.info('Step 2: PartyB submits a new trade same as PartyA but with Conditional Matching fields value')

        partyA = self.Get_Value_From_Message(t1, 'SentBy')
        modification = {'Calculation Agent Party Reference': partyA}
        t2 = self.Submit_New_Trade_To_MQ(t1, modification, switch_party_=True)

        self.log.info('Step 3: PartyA submits a modified trade same as PartyB to include Conditional Field values')
        t3 = self.Submit_Modified_Trade_To_MQ(t1, modification)
        self.log.info('Expected Result: Modified trade is created which matches PartyB trade')

        self.log.info('Step 4: Modified Trade and PartyB trade should automatch')
        response_data = {'status':                            'Confirmed',
                         'sendTo':                            self.Get_Value_From_Message(t2, 'SentBy'),
                         'assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t2, 'tradeId_TradeRefNbr'),
                         'proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(t3, 'tradeId_TradeRefNbr')}
        r3 = self.Get_Response_Message_From_MQ(**response_data)

        response_data = {'status':                            'Confirmed',
                         'sendTo':                            self.Get_Value_From_Message(t3, 'SentBy'),
                         'assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t3, 'tradeId_TradeRefNbr'),
                         'proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(t2, 'tradeId_TradeRefNbr')}
        r4 = self.Get_Response_Message_From_MQ(**response_data)
        self.log.info('Expected Result: Trades are Automatched')