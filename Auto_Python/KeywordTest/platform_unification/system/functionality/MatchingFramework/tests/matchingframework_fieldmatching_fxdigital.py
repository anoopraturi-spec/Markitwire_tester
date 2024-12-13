import os
import random
from nose.tools import istest, nottest
from ddt import data
from core.test_decorators import test_level, timed, log_per_test
from platform_unification.common.base import FunctionalLevelBase
from platform_unification.common.pu_test_decorators import (story, epic, system_type, system_function, submission,
    system_workflow, transaction_lifecycle, jira_issue)
from platform_unification.common.matching_tools import matching_data, DataCombinations, generate_deal_rate
from platform_unification.common.env_config import env_config
from core.utils import read_file_contents, AutoAssertionError


base_dir = os.path.join(env_config.trade_msg_base_path, 'fx')


@istest
@matching_data
class MatchingFramework_SecondPassMatchingFramework_MatchField_FXDigital_European(FunctionalLevelBase):
    trade_data = [
        {'tradeIndex': 'FxDigital_1',
         'tradeFile': os.path.join(base_dir, 'fxdigital', 'py_FXDIGITALOPTION_TRADE_New_A_To_MarkitSERV_Submit_European.xml')}
    ]

    fx_digitaloption_updates_matching_fields = [
        {'dataIndex':1, 'dataUpdates': {'Settlement Date': '2012-04-20'}},
        {'dataIndex':2, 'dataUpdates': {'Trade Date': '2011-05-02'}},
        {'dataIndex':3, 'dataUpdates': {'Currency 1': 'GBP'}},
        {'dataIndex':4, 'dataUpdates': {'Currency 2': 'USD'}},
        {'dataIndex':5, 'dataUpdates': {'Quote Basis': 'Currency2PerCurrency1'}},
        {'dataIndex':6, 'dataUpdates': {'Expiration Time Business Center': 'EUTA'}},
        {'dataIndex':7, 'dataUpdates': {'Expiration Date': '2012-02-04'}},
        {'dataIndex':8, 'dataUpdates': {'Expiration Time': '14:15:00'}},
        {'dataIndex':9, 'dataUpdates': {'Payout Currency': 'EUR'}},
        {'dataIndex':10, 'dataUpdates': {'Payout Amount': 200000}},
        {'dataIndex':11, 'dataUpdates': {'Payout Style': 'Deferred'}},
        {'dataIndex':12, 'dataUpdates': {'Premium Payment Date': '2011-02-06'}},
        {'dataIndex':13, 'dataUpdates': {'Premium Currency': 'EUR'}},
        {'dataIndex':14, 'dataUpdates': {'Premium Amount':   5000}},
        {'dataIndex':15, 'dataUpdates': {'Barrier 1 Type': 'AtOrBelow'}},
        {'dataIndex':16, 'dataUpdates': {'Barrier 1 Level': 2.1}},
        # Mandatory fields as per Unified xls
        {'dataIndex': 17, 'dataUpdates': {'Barrier 2 Type': 'AtOrBelow'}},
        {'dataIndex': 18, 'dataUpdates': {'Premium Payment Date Business Day Convention': 'MODFOLLOWING'}},
    ]

    combined_match = DataCombinations(trade_data, fx_digitaloption_updates_matching_fields)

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
class MatchingFramework_SecondPassMatchingFramework_MatchField_FXDigital_American(FunctionalLevelBase):
    trade_data = [
        {'tradeIndex': 'FxDigital_1',
         'tradeFile': os.path.join(base_dir, 'fxdigital', 'py_FXDIGITALOPTION_TRADE_New_A_To_MarkitSERV_Submit_American.xml')},
    ]

    fx_digitaloption_updates_matching_fields = [
        {'dataIndex':1, 'dataUpdates': {'Settlement Date': '2012-04-20'}},
        {'dataIndex':2, 'dataUpdates': {'Trade Date': '2011-05-02'}},
        {'dataIndex':3, 'dataUpdates': {'Currency 1': 'EUR'}},
        {'dataIndex':4, 'dataUpdates': {'Currency 2': 'EUR'}},
        {'dataIndex':5, 'dataUpdates': {'Quote Basis': 'Currency2PerCurrency1'}},
        {'dataIndex':6, 'dataUpdates': {'Expiration Time Business Center': 'EUTA'}},
        {'dataIndex':7, 'dataUpdates': {'Expiration Date': '2012-02-04'}},
        {'dataIndex':8, 'dataUpdates': {'Expiration Time': '14:15:00'}},
        {'dataIndex':9, 'dataUpdates': {'Payout Currency': 'EUR'}},
        {'dataIndex':10, 'dataUpdates': {'Payout Amount': 200000}},
        {'dataIndex':11, 'dataUpdates': {'Payout Style': 'Deferred'}},
        {'dataIndex':12, 'dataUpdates': {'Premium Payment Date': '2011-02-06'}},
        {'dataIndex':13, 'dataUpdates': {'Premium Currency': 'EUR'}},
        {'dataIndex':14, 'dataUpdates': {'Premium Amount':   5000}},
        {'dataIndex':15, 'dataUpdates': {'Barrier 1 Type': 'Touch'}},
        {'dataIndex':16, 'dataUpdates': {'Barrier 1 Level': 2.1}},
        {'dataIndex':17, 'dataUpdates': {'Barrier 1 Window Start Date': '2015-01-02'}}
    ]

    combined_match = DataCombinations(trade_data, fx_digitaloption_updates_matching_fields)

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
class MatchingFramework_SecondPassMatchingFramework_NonMatchField_FXDigital(FunctionalLevelBase):
    trade_data = [
        {'tradeIndex': 'FxDigital_1',
         'tradeFile': os.path.join(base_dir, 'fxdigital', 'py_FXDIGITALOPTION_TRADE_New_A_To_MarkitSERV_Submit_European.xml')},
        {'tradeIndex': 'FxDigital_2',
         'tradeFile': os.path.join(base_dir, 'fxdigital', 'py_FXDIGITALOPTION_TRADE_New_A_To_MarkitSERV_Submit_American.xml')},
    ]

    fx_digitaloption_trade_data_updates_non_matching = [
        {'dataIndex': 1, 'dataUpdates': {'Master Agreement Version': 1992}}
    ]

    combined_non_match = DataCombinations(trade_data, fx_digitaloption_trade_data_updates_non_matching)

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
        self.log.info('Expected Result: Both trades are automatched')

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
        self.log.info('Trades are in Confirmed State')


@istest
@matching_data
class MatchingFramework_SecondPassMatchingFramework_WithoutMatchFields_FXDigital(FunctionalLevelBase):
    trade_data = [
        {'tradeIndex': 'FxDigital_1',
         'tradeFile': os.path.join(base_dir, 'fxdigital', 'py_FXDIGITALOPTION_BLANKFIELDS_TRADE_New_A_To_MarkitSERV_Submit_European.xml')},
        {'tradeIndex': 'FxDigital_2',
         'tradeFile': os.path.join(base_dir, 'fxdigital', 'py_FXDIGITALOPTION_TRADE_BLANKFIELDS_New_A_To_MarkitSERV_Submit_American.xml')},
    ]

    fx_digital_trade_data_updates_matching_fields = [
        {'dataIndex': 1, 'dataUpdates': {'Premium Payment Date Business Center': 'HKHK'}}, #Add field
        {'dataIndex': 2, 'dataUpdates': {'Barrier 1 Event Rate Source': 'EUR2'}},
        {'dataIndex': 3, 'dataUpdates': {'Master Agreement Type': 'ISDA'}},
        #we cannot set ContractualDefinition to Blank as enrichments defaults it to ISDA1998FX.
        #Hence data Index 3 cannot be tested for this scenario
        #{'dataIndex': 4, 'dataUpdates': {'Contractual Definitions': 'ISDA1998FX'}},
    ]

    combined_non_match = DataCombinations(trade_data, fx_digital_trade_data_updates_matching_fields)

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
class MatchingFramework_SecondPassMatchingFramework_ConditionalMatchFields_FXDigital_American(FunctionalLevelBase):
    trade_data = [
        {'tradeIndex': 'FxDigital_1',
         'tradeFile': os.path.join(base_dir, 'fxdigital', 'py_FXDIGITALOPTION_TRADE_New_A_To_MarkitSERV_Submit_American.xml')},
    ]

    fx_digital_trade_data_updates_conditional_matching_fields = [
        {'dataIndex': 1, 'dataUpdates': {'Master Agreement Date': '2010-12-12'}},
        {'dataIndex': 2, 'dataUpdates': {'Barrier 1 Window Start Time': '13:00:00'}},
        {'dataIndex': 3, 'dataUpdates': {'Barrier 1 Window Start Time Business Centre': 'AUSY'}},
        {'dataIndex': 4, 'dataUpdates': {'Barrier 1 Window End Date': '2015-12-12'}},
        {'dataIndex': 5, 'dataUpdates': {'Barrier 1 Window End Time': '12:00:00'}},
        {'dataIndex': 6, 'dataUpdates': {'Barrier 1 Window End Time Business Centre': 'INMU'}},
        {'dataIndex': 7, 'dataUpdates': {'Barrier 2 Level': '2.0'}},
        {'dataIndex': 8, 'dataUpdates': {'Barrier 2 Window Start Date': '2015-02-12'}},
        {'dataIndex': 9, 'dataUpdates': {'Barrier 2 Window Start Time': '12:00:00'}},
        {'dataIndex': 10, 'dataUpdates': {'Barrier 2 Window Start Time Business Centre': 'RUMO'}},
        {'dataIndex': 11, 'dataUpdates': {'Barrier 2 Window End Date': '2010-01-12'}},
        {'dataIndex': 12, 'dataUpdates': {'Barrier 2 Window End Time': '12:00:00'}},
        {'dataIndex': 13, 'dataUpdates': {'Barrier 2 Window End Time Business Centre': 'HKHK'}},
        {'dataIndex': 14, 'dataUpdates': {'Barrier 2 Event Rate Source': 'EUR2'}},
        {'dataIndex': 15, 'dataUpdates': {'Commencement Date': '2011-02-02'}}
    ]

    combined_condition_match = DataCombinations(trade_data, fx_digital_trade_data_updates_conditional_matching_fields)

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
class MatchingFramework_SecondPassMatchingFramework_ConditionalMatchFields_FXDigital_European(FunctionalLevelBase):
    trade_data = [
        {'tradeIndex': 'FxDigital_1',
         'tradeFile': os.path.join(base_dir, 'fxdigital', 'py_FXDIGITALOPTION_TRADE_New_A_To_MarkitSERV_Submit_European.xml')},
    ]

    fx_digital_trade_data_updates_conditional_matching_fields = [
        {'dataIndex': 1, 'dataUpdates': {'Master Agreement Date': '2010-12-12'}},
        {'dataIndex': 2, 'dataUpdates': {'Barrier 2 Level': '2.0'}},
        {'dataIndex': 3, 'dataUpdates': {'Barrier 2 Event Rate Source': 'EUR2'}}

    ]

    combined_condition_match = DataCombinations(trade_data, fx_digital_trade_data_updates_conditional_matching_fields)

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
class MatchingFramework_SecondPassMatchingFramework_ConditionalMatchFields_FXDigital_MasterAgreementDate(FunctionalLevelBase):

    trade_data = [
        {'tradeIndex': 'FxDigital_1',
         'tradeFile': os.path.join(base_dir, 'fxdigital', 'py_FXDIGITALOPTION_TRADE_New_A_To_MarkitSERV_Submit_American.xml')},
        {'tradeIndex': 'FxDigital_2',
         'tradeFile': os.path.join(base_dir, 'fxdigital', 'py_FXDIGITALOPTION_TRADE_New_A_To_MarkitSERV_Submit_European.xml')},

       ]

    fx_digital_trade_data_updates_conditional_matching_fields = [
        {'dataIndex': 1, 'dataUpdates': {},'remove_node':['Master Agreement Date']}
    ]

    combined_condition_match = DataCombinations(trade_data, fx_digital_trade_data_updates_conditional_matching_fields)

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
class MatchingFramework_SecondPassMatchingFramework_ConditionalMatchFields_FXDigital_CalculationAgent(FunctionalLevelBase):

    trade_data = [
        {'tradeIndex': 'FxDigital_1',
         'tradeFile': os.path.join(base_dir, 'fxdigital', 'py_FXDIGITALOPTION_TRADE_New_A_To_MarkitSERV_Submit_American.xml')},
        {'tradeIndex': 'FxDigital_2',
         'tradeFile': os.path.join(base_dir, 'fxdigital', 'py_FXDIGITALOPTION_TRADE_New_A_To_MarkitSERV_Submit_European.xml')},

       ]

    fx_digital_trade_data_updates_conditional_matching_fields = [
        {'dataIndex': 1, 'dataUpdates': {}, 'remove_node':['Calculation Agent']}
    ]

    combined_condition_match = DataCombinations(trade_data, fx_digital_trade_data_updates_conditional_matching_fields)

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


