import os
from nose.tools import istest
from ddt import data
from core.test_decorators import test_level, timed, log_per_test
from platform_unification.common.base import FunctionalLevelBase
from platform_unification.common.pu_test_decorators import (story, epic, system_type, system_function, submission,system_workflow, transaction_lifecycle, disabled)
from platform_unification.common.matching_tools import matching_data, DataCombinations
from platform_unification.common.env_config import env_config

base_dir = os.path.join(env_config.trade_msg_base_path, 'fx')


@istest
@matching_data
class CommonRegulatoryFieldMatching(FunctionalLevelBase):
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
        {'dataIndex': 1, 'dataUpdates': {}},]
    combined_ = DataCombinations(trade_data, trade_updates)

    fx_RegReporting_updates_matching_fields_SubmittedUSIPrefix = [
        {'dataIndex': 1, 'dataUpdates': {'Submitted USI Prefix': 1027777779}},]
    combined_match1 = DataCombinations(trade_data, fx_RegReporting_updates_matching_fields_SubmittedUSIPrefix)


    fx_RegReporting_updates_matching_fields_SubmittedUSITradeId = [
        {'dataIndex': 1, 'dataUpdates': {'Submitted USI Trade Id': 12355678901234568890123456789013}}, ]
    combined_match2 = DataCombinations(trade_data, fx_RegReporting_updates_matching_fields_SubmittedUSITradeId)

    fx_RegReporting_updates_matching_fields_CFTCReportingJurisdiction = [
        {'dataIndex': 1, 'dataUpdates': {'CFTC Reporting Jurisdiction': 'CFTCA'}}, ]
    combined_match3 = DataCombinations(trade_data, fx_RegReporting_updates_matching_fields_CFTCReportingJurisdiction)

    fx_RegReporting_updates_matching_fields_CFTCTradeRepository = [
        {'dataIndex': 1, 'dataUpdates': {'CFTC Trade Repository': 'DTCCA'}}, ]
    combined_match4 = DataCombinations(trade_data, fx_RegReporting_updates_matching_fields_CFTCTradeRepository)

    fx_RegReporting_updates_matching_fields_ReportingCounterparty = [
        {'dataIndex': 1, 'dataUpdates': {'Reporting Counterparty': 'ReportingPartyabc'}}, ]
    combined_match5 = DataCombinations(trade_data, fx_RegReporting_updates_matching_fields_ReportingCounterparty)

    fx_RegReporting_updates_matching_fields_SubmittedUTIPrefix = [
        {'dataIndex': 1, 'dataUpdates': {'Submitted UTI Prefix': 1027777779}}, ]
    combined_match6 = DataCombinations(trade_data, fx_RegReporting_updates_matching_fields_SubmittedUTIPrefix)

    fx_RegReporting_updates_matching_fields_SubmittedUTITradeId = [
        {'dataIndex': 1, 'dataUpdates': {'Submitted UTI Trade Id': 12355678901234568890123456789013}}, ]
    combined_match7 = DataCombinations(trade_data, fx_RegReporting_updates_matching_fields_SubmittedUTITradeId)

    fx_RegReporting_updates_matching_fields_ReportingJurisdiction = [
        {'dataIndex': 1, 'dataUpdates': {'Reporting Jurisdiction': 'ESMAA'}}, ]
    combined_match8 = DataCombinations(trade_data, fx_RegReporting_updates_matching_fields_ReportingJurisdiction)

    fx_RegReporting_updates_matching_fields_TradeRepository = [
        {'dataIndex': 1, 'dataUpdates': {'Trade Repository': 'DTCCA'}}, ]
    combined_match9 = DataCombinations(trade_data, fx_RegReporting_updates_matching_fields_TradeRepository)




    def __init__(self):
        super(CommonRegulatoryFieldMatching, self).__init__()

    @istest
    @disabled
    @test_level('Functional')
    @epic(['MCPD-133'])
    @story(['MCPD-84'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('Bilateral Trade')
    @transaction_lifecycle('New')
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_match1.combinations)
    def NT_CommonRegFieldMatching_NonMatchField_SubmittedUSIPrefix(self, data_):
        """
        Parties should be able to submit trade with different Non Matching field value for Submitted USI Prefix and Match them

        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) Initial trade FpML required for submission is available
        """
        self.log.info('Step 1: PartyA submits a trade via MQ')
        t1 = self.Submit_New_Trade_To_MQ(data_['tradeFile'])

        self.log.info('Expected Result : Trade is submitted successfully and status is Unconfirmed')
        response_data = {'status': 'Unconfirmed',
                         'sendTo': self.Get_Value_From_Message(t1, 'SentBy'),
                         'tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}

        r1 = self.Get_Response_Message_From_MQ(**response_data)

        self.log.info('Step 2: Party B submits a trade with different value in non matching field -"Submitted USI Prefix" as compared to Party A')
        t2 = self.Submit_New_Trade_To_MQ(t1, data_['dataUpdates'], switch_party_=True)

        self.log.info('Expected Result : Trade should be submitted')
        response_data = {'status': 'Unconfirmed',
                         'sendTo': self.Get_Value_From_Message(t2, 'SentBy'),
                         'tradeId_TradeRefNbr': self.Get_Value_From_Message(t2, 'tradeId_TradeRefNbr')}

        r2 = self.Get_Response_Message_From_MQ(**response_data)

        self.log.info('Step 3: Party A , Party B :Verify trades are in Confirmed state as they will be automatched')
        response_data = {'status':                              'Confirmed',
                         'sendTo':                              self.Get_Value_From_Message(t2, 'SentBy'),
                         'assertedEvent_tradeId_TradeRefNbr':   self.Get_Value_From_Message(t2, 'tradeId_TradeRefNbr'),
                         'proposedMatch_tradeId_TradeRefNbr':   self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}

        r3 = self.Get_Response_Message_From_MQ(**response_data)

        response_data = {'status':                                'Confirmed',
                         'sendTo':                               self.Get_Value_From_Message(t1, 'SentBy'),
                         'assertedEvent_tradeId_TradeRefNbr':    self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr'),
                         'proposedMatch_tradeId_TradeRefNbr':    self.Get_Value_From_Message(t2, 'tradeId_TradeRefNbr')}
        r4 = self.Get_Response_Message_From_MQ(**response_data)
        self.log.info('Expected Result : Trades are in Confirmed state')

    @istest
    @disabled
    @test_level('Functional')
    @epic(['MCPD-133'])
    @story(['MCPD-84'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('Bilateral Trade')
    @transaction_lifecycle('New')
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_match2.combinations)
    def NT_CommonRegFieldMatching_NonMatchField_SubmittedUSITradeId(self, data_):
        """
        Parties should be able to submit trade with different Non Matching field value for Submitted  USI Trade Id and Match them
        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) Initial trade FpML required for submission is available
        """
        self.log.info('Step 1: PartyA submits a trade via MQ')
        t1 = self.Submit_New_Trade_To_MQ(data_['tradeFile'])

        self.log.info('Expected Result : Trade is submitted successfully and status is Unconfirmed')
        response_data = {'status': 'Unconfirmed',
                         'sendTo': self.Get_Value_From_Message(t1, 'SentBy'),
                         'tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}

        r1 = self.Get_Response_Message_From_MQ(**response_data)

        self.log.info('Step 2: Party B submits a trade with different value in non matching field -"Submitted USI Trade Id" as compared to Party A')
        t2 = self.Submit_New_Trade_To_MQ(t1, data_['dataUpdates'], switch_party_=True)

        self.log.info('Expected Result : Trade should be submitted')
        response_data = {'status': 'Unconfirmed',
                         'sendTo': self.Get_Value_From_Message(t2, 'SentBy'),
                         'tradeId_TradeRefNbr': self.Get_Value_From_Message(t2, 'tradeId_TradeRefNbr')}

        r2 = self.Get_Response_Message_From_MQ(**response_data)

        self.log.info('Step 3: Party A , Party B :Verify trades are in Confirmed state as they will be automatched')
        response_data = {'status': 'Confirmed',
                         'sendTo': self.Get_Value_From_Message(t2, 'SentBy'),
                         'assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t2, 'tradeId_TradeRefNbr'),
                         'proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}

        r3 = self.Get_Response_Message_From_MQ(**response_data)

        response_data = {'status': 'Confirmed',
                     'sendTo': self.Get_Value_From_Message(t1, 'SentBy'),
                     'assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr'),
                     'proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(t2, 'tradeId_TradeRefNbr')}
        r4 = self.Get_Response_Message_From_MQ(**response_data)
        self.log.info('Expected Result : Trades are in Confirmed state')


    @istest
    @disabled
    @test_level('Functional')
    @epic(['MCPD-133'])
    @story(['MCPD-84'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('Bilateral Trade')
    @transaction_lifecycle('New')
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_match3.combinations)
    def NT_CommonRegFieldMatching_NonMatchField_CFTCReportingJurisdiction(self, data_):
        """
        Parties should be able to submit trade with different Non Matching field value for Reporting Jurisdiction and Match them
        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) Initial trade FpML required for submission is available
        """
        self.log.info('Step 1: PartyA submits a trade via MQ')
        t1 = self.Submit_New_Trade_To_MQ(data_['tradeFile'])

        self.log.info('Expected Result : Trade is submitted successfully and status is Unconfirmed')
        response_data = {'status': 'Unconfirmed',
                         'sendTo': self.Get_Value_From_Message(t1, 'SentBy'),
                         'tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}

        r1 = self.Get_Response_Message_From_MQ(**response_data)

        self.log.info('Step 2: Party B submits a trade with different value in non matching field -"Reporting Jurisdiction" as compared to Party A')
        t2 = self.Submit_New_Trade_To_MQ(t1, data_['dataUpdates'], switch_party_=True)

        self.log.info('Expected Result : Trade should be submitted')
        response_data = {'status': 'Unconfirmed',
                         'sendTo': self.Get_Value_From_Message(t2, 'SentBy'),
                         'tradeId_TradeRefNbr': self.Get_Value_From_Message(t2, 'tradeId_TradeRefNbr')}

        r2 = self.Get_Response_Message_From_MQ(**response_data)

        self.log.info('Step 3: Party A , Party B :Verify trades are in Confirmed state as they will be automatched')
        response_data = {'status': 'Confirmed',
                         'sendTo': self.Get_Value_From_Message(t2, 'SentBy'),
                         'assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t2, 'tradeId_TradeRefNbr'),
                         'proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}

        r3 = self.Get_Response_Message_From_MQ(**response_data)

        response_data = {'status': 'Confirmed',
                     'sendTo': self.Get_Value_From_Message(t1, 'SentBy'),
                     'assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr'),
                     'proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(t2, 'tradeId_TradeRefNbr')}
        r4 = self.Get_Response_Message_From_MQ(**response_data)
        self.log.info('Expected Result : Trades are in Confirmed state')

    @istest
    @disabled
    @test_level('Functional')
    @epic(['MCPD-133'])
    @story(['MCPD-84'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('Bilateral Trade')
    @transaction_lifecycle('New')
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_match4.combinations)
    def NT_CommonRegFieldMatching_NonMatchField_CFTCTradeRepository(self, data_):
        """
        Parties should be able to submit trade with different Non Matching field value for Trade Repository and Match them
        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) Initial trade FpML required for submission is available
        """
        self.log.info('Step 1: PartyA submits a trade via MQ')
        t1 = self.Submit_New_Trade_To_MQ(data_['tradeFile'])

        self.log.info('Expected Result : Trade is submitted successfully and status is Unconfirmed')
        response_data = {'status': 'Unconfirmed',
                         'sendTo': self.Get_Value_From_Message(t1, 'SentBy'),
                         'tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}

        r1 = self.Get_Response_Message_From_MQ(**response_data)

        self.log.info('Step 2: Party B submits a trade with different value in non matching field -"Trade Repository" as compared to Party A')
        t2 = self.Submit_New_Trade_To_MQ(t1, data_['dataUpdates'], switch_party_=True)

        self.log.info('Expected Result : Trade should be submitted')
        response_data = {'status': 'Unconfirmed',
                         'sendTo': self.Get_Value_From_Message(t2, 'SentBy'),
                         'tradeId_TradeRefNbr': self.Get_Value_From_Message(t2, 'tradeId_TradeRefNbr')}

        r2 = self.Get_Response_Message_From_MQ(**response_data)

        self.log.info('Step 3: Party A , Party B :Verify trades are in Confirmed state as they will be automatched')
        response_data = {'status': 'Confirmed',
                         'sendTo': self.Get_Value_From_Message(t2, 'SentBy'),
                         'assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t2, 'tradeId_TradeRefNbr'),
                         'proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}

        r3 = self.Get_Response_Message_From_MQ(**response_data)

        response_data = {'status': 'Confirmed',
                     'sendTo': self.Get_Value_From_Message(t1, 'SentBy'),
                     'assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr'),
                     'proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(t2, 'tradeId_TradeRefNbr')}
        r4 = self.Get_Response_Message_From_MQ(**response_data)
        self.log.info('Expected Result : Trades are in Confirmed state')

    @istest
    @disabled
    @test_level('Functional')
    @epic(['MCPD-133'])
    @story(['MCPD-84'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('Bilateral Trade')
    @transaction_lifecycle('New')
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_match6.combinations)
    def NT_CommonRegFieldMatching_NonMatchField_SubmittedUTIPrefix(self, data_):
        """
        Parties should be able to submit trade with different Non Matching field value for Submitted UTI Prefix and Match them
        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) Initial trade FpML required for submission is available
        """
        self.log.info('Step 1: PartyA submits a trade via MQ')
        t1 = self.Submit_New_Trade_To_MQ(data_['tradeFile'])

        self.log.info('Expected Result : Trade is submitted successfully and status is Unconfirmed')
        response_data = {'status': 'Unconfirmed',
                         'sendTo': self.Get_Value_From_Message(t1, 'SentBy'),
                         'tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}

        r1 = self.Get_Response_Message_From_MQ(**response_data)

        self.log.info('Step 2: Party B submits a trade with different value in non matching field -"Submitted UTI Prefix" as compared to Party A')
        t2 = self.Submit_New_Trade_To_MQ(t1, data_['dataUpdates'], switch_party_=True)

        self.log.info('Expected Result : Trade should be submitted')
        response_data = {'status': 'Unconfirmed',
                         'sendTo': self.Get_Value_From_Message(t2, 'SentBy'),
                         'tradeId_TradeRefNbr': self.Get_Value_From_Message(t2, 'tradeId_TradeRefNbr')}

        r2 = self.Get_Response_Message_From_MQ(**response_data)

        self.log.info('Step 3: Party A , Party B :Verify trades are in Confirmed state as they will be automatched')
        response_data = {'status': 'Confirmed',
                         'sendTo': self.Get_Value_From_Message(t2, 'SentBy'),
                         'assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t2, 'tradeId_TradeRefNbr'),
                         'proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}

        r3 = self.Get_Response_Message_From_MQ(**response_data)

        response_data = {'status': 'Confirmed',
                     'sendTo': self.Get_Value_From_Message(t1, 'SentBy'),
                     'assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr'),
                     'proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(t2, 'tradeId_TradeRefNbr')}
        r4 = self.Get_Response_Message_From_MQ(**response_data)
        self.log.info('Expected Result : Trades are in Confirmed state')

    @istest
    @disabled
    @test_level('Functional')
    @epic(['MCPD-133'])
    @story(['MCPD-84'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('Bilateral Trade')
    @transaction_lifecycle('New')
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_match7.combinations)
    def NT_CommonRegFieldMatching_NonMatchField_SubmittedUTITradeId(self, data_):
        """
        Parties should be able to submit trade with different Non Matching field value for Submitted UTI Trade Id and Match them
        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) Initial trade FpML required for submission is available
        """
        self.log.info('Step 1: PartyA submits a trade via MQ')
        t1 = self.Submit_New_Trade_To_MQ(data_['tradeFile'])

        self.log.info('Expected Result : Trade is submitted successfully and status is Unconfirmed')
        response_data = {'status': 'Unconfirmed',
                         'sendTo': self.Get_Value_From_Message(t1, 'SentBy'),
                         'tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}

        r1 = self.Get_Response_Message_From_MQ(**response_data)

        self.log.info('Step 2: Party B submits a trade with different value in non matching field -"Submitted UTI Trade Id" as compared to Party A')
        t2 = self.Submit_New_Trade_To_MQ(t1, data_['dataUpdates'], switch_party_=True)

        self.log.info('Expected Result : Trade should be submitted')
        response_data = {'status': 'Unconfirmed',
                         'sendTo': self.Get_Value_From_Message(t2, 'SentBy'),
                         'tradeId_TradeRefNbr': self.Get_Value_From_Message(t2, 'tradeId_TradeRefNbr')}

        r2 = self.Get_Response_Message_From_MQ(**response_data)

        self.log.info('Step 3: Party A , Party B :Verify trades are in Confirmed state as they will be automatched')
        response_data = {'status': 'Confirmed',
                         'sendTo': self.Get_Value_From_Message(t2, 'SentBy'),
                         'assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t2, 'tradeId_TradeRefNbr'),
                         'proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}

        r3 = self.Get_Response_Message_From_MQ(**response_data)

        response_data = {'status': 'Confirmed',
                     'sendTo': self.Get_Value_From_Message(t1, 'SentBy'),
                     'assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr'),
                     'proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(t2, 'tradeId_TradeRefNbr')}
        r4 = self.Get_Response_Message_From_MQ(**response_data)
        self.log.info('Expected Result : Trades are in Confirmed state')

    @istest
    @disabled
    @test_level('Functional')
    @epic(['MCPD-133'])
    @story(['MCPD-84'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('Bilateral Trade')
    @transaction_lifecycle('New')
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_match8.combinations)
    def NT_CommonRegFieldMatching_NonMatchField_GenericReportingJurisdiction(self, data_):
        """
        Parties should be able to submit trade with different Non Matching field value for Reporting Jurisdiction and Match them
        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) Initial trade FpML required for submission is available
        """
        self.log.info('Step 1: PartyA submits a trade via MQ')
        t1 = self.Submit_New_Trade_To_MQ(data_['tradeFile'])

        self.log.info('Expected Result : Trade is submitted successfully and status is Unconfirmed')
        response_data = {'status': 'Unconfirmed',
                         'sendTo': self.Get_Value_From_Message(t1, 'SentBy'),
                         'tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}

        r1 = self.Get_Response_Message_From_MQ(**response_data)

        self.log.info(
            'Step 2: Party B submits a trade with different value in non matching field -"ReportingJurisdiction" as compared to Party A')
        t2 = self.Submit_New_Trade_To_MQ(t1, data_['dataUpdates'], switch_party_=True)

        self.log.info('Expected Result : Trade should be submitted')
        response_data = {'status': 'Unconfirmed',
                         'sendTo': self.Get_Value_From_Message(t2, 'SentBy'),
                         'tradeId_TradeRefNbr': self.Get_Value_From_Message(t2, 'tradeId_TradeRefNbr')}

        r2 = self.Get_Response_Message_From_MQ(**response_data)

        self.log.info('Step 3: Party A , Party B :Verify trades are in Confirmed state as they will be automatched')

        response_data = {'status': 'Confirmed',
                         'sendTo': self.Get_Value_From_Message(t2, 'SentBy'),
                         'assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t2, 'tradeId_TradeRefNbr'),
                         'proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}

        r3 = self.Get_Response_Message_From_MQ(**response_data)

        response_data = {'status': 'Confirmed',
                     'sendTo': self.Get_Value_From_Message(t1, 'SentBy'),
                     'assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr'),
                     'proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(t2, 'tradeId_TradeRefNbr')}
        r4 = self.Get_Response_Message_From_MQ(**response_data)
        self.log.info('Expected Result : Trades are in Confirmed state')

    @istest
    @disabled
    @test_level('Functional')
    @epic(['MCPD-133'])
    @story(['MCPD-84'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('Bilateral Trade')
    @transaction_lifecycle('New')
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_match9.combinations)
    def NT_CommonRegFieldMatching_NonMatchField_GenericTradeRepository(self, data_):
        """
        Parties should be able to submit trade with different Non Matching field value for Trade Repository and Match them
        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) Initial trade FpML required for submission is available
        """
        self.log.info('Step 1: PartyA submits a trade via MQ')
        t1 = self.Submit_New_Trade_To_MQ(data_['tradeFile'])

        self.log.info('Expected Result : Trade is submitted successfully and status is Unconfirmed')
        response_data = {'status': 'Unconfirmed',
                         'sendTo': self.Get_Value_From_Message(t1, 'SentBy'),
                         'tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}

        r1 = self.Get_Response_Message_From_MQ(**response_data)

        self.log.info('Step 2: Party B submits a trade with different value in non matching field -"Trade Repository" as compared to Party A')
        t2 = self.Submit_New_Trade_To_MQ(t1, data_['dataUpdates'], switch_party_=True)

        self.log.info('Expected Result : Trade should be submitted')
        response_data = {'status': 'Unconfirmed',
                         'sendTo': self.Get_Value_From_Message(t2, 'SentBy'),
                         'tradeId_TradeRefNbr': self.Get_Value_From_Message(t2, 'tradeId_TradeRefNbr')}

        r2 = self.Get_Response_Message_From_MQ(**response_data)

        self.log.info('Step 3: Party A , Party B :Verify trades are in Confirmed state as they will be automatched')

        response_data = {'status': 'Confirmed',
                         'sendTo': self.Get_Value_From_Message(t2, 'SentBy'),
                         'assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t2, 'tradeId_TradeRefNbr'),
                         'proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}

        r3 = self.Get_Response_Message_From_MQ(**response_data)

        response_data = {'status': 'Confirmed',
                     'sendTo': self.Get_Value_From_Message(t1, 'SentBy'),
                     'assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr'),
                     'proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(t2, 'tradeId_TradeRefNbr')}
        r4 = self.Get_Response_Message_From_MQ(**response_data)

        self.log.info('Expected Result : Trades are in Confirmed state')

    @istest
    @disabled
    @test_level('Functional')
    @epic(['MCPD-133'])
    @story(['MCPD-84'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('Bilateral Trade')
    @transaction_lifecycle('New')
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def NT_CommonRegFieldMatching_NonMatchField_CFTCSameValues(self, data_):
        """
        Parties should be able to submit trade with same value in  Non Matching fields for CFTC Jurisdiction and Match them
        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) Initial trade FpML required for submission is available
        """
        self.log.info('Step 1: PartyA submits a trade via MQ'
                            '1. Submitted USI Prefix'
                            '2.Submitted USI Trade Id'
                            '3.Reporting Jurisdiction'
                            '4.Trade Repository')
        self.log.info('Expected Result : Trade is submitted successfully and status is Unconfirmed')
        t1 = self.Submit_New_Trade_To_MQ(data_['tradeFile'], data_['dataUpdates'])
        response_data = {'status': 'Unconfirmed',
                         'sendTo': self.Get_Value_From_Message(t1, 'SentBy'),
                         'tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}
        r1 = self.Get_Response_Message_From_MQ(**response_data)

        self.log.info('Step 2: Party B submits a trade with same values in non matching fields '
                            '1.Submitted USI Prefix'
                            '2.Submitted USI Trade Id'
                            '3.Reporting Jurisdiction'
                            '4.Trade Repository')
        self.log.info('Expected Result : Trade should be submitted')
        t2 = self.Submit_New_Trade_To_MQ(t1, switch_party_=True)

        self.log.info('Step 3: Party A , Party B :Verify trades are in Confirmed state as they will be automatched')

        response_data = {'status': 'Confirmed',
                         'sendTo': self.Get_Value_From_Message(t1, 'SentBy'),
                         'assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr'),
                         'proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(t2, 'tradeId_TradeRefNbr')}

        r2 = self.Get_Response_Message_From_MQ(**response_data)

        response_data = {'status': 'Confirmed',
                     'sendTo': self.Get_Value_From_Message(t2, 'SentBy'),
                     'assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t2, 'tradeId_TradeRefNbr'),
                     'proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}
        r3 = self.Get_Response_Message_From_MQ(**response_data)
        self.log.info('Expected Result : Trades are in Confirmed state')

    @istest
    @disabled
    @test_level('Functional')
    @epic(['MCPD-133'])
    @story(['MCPD-84'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('Bilateral Trade')
    @transaction_lifecycle('New')
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def NT_CommonRegFieldMatching_NonMatchField_GenericSameValues(self, data_):
        """
        Parties should be able to submit trade with same value in  Non Matching fields for Generic Jurisdiction and Match them
        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) Initial trade FpML required for submission is available
        """
        self.log.info('Step 1: PartyA submits a trade via MQ  With fields : '
                      '1. Submitted UTI Prefix'
                      '2.Submitted UTI Trade Id'
                      '3. Reporting Jurisdiction'
                      '4. Trade Repository')
        self.log.info('Expected Result : Trade is submitted successfully and status is Unconfirmed')

        t1 = self.Submit_New_Trade_To_MQ(data_['tradeFile'], data_['dataUpdates'])
        response_data = {'status': 'Unconfirmed',
                         'sendTo': self.Get_Value_From_Message(t1, 'SentBy'),
                         'tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}
        r1 = self.Get_Response_Message_From_MQ(**response_data)

        self.log.info('Step 2: Party B submits a trade with same values in non matching fields '
                      '1. Submitted UTI Prefix'
                      '2.Submitted UTI Trade Id'
                      '3. Reporting Jurisdiction'
                      '4. Trade Repository')
        self.log.info('Expected Result : Trade should be submitted')
        t2 = self.Submit_New_Trade_To_MQ(t1, switch_party_=True)

        self.log.info('Step 3: Party A , Party B :Verify trades are in Confirmed state as they will be automatched')

        response_data = {'status': 'Confirmed',
                         'sendTo': self.Get_Value_From_Message(t1, 'SentBy'),
                         'assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr'),
                         'proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(t2, 'tradeId_TradeRefNbr')}

        r2 = self.Get_Response_Message_From_MQ(**response_data)

        response_data = {'status': 'Confirmed',
                     'sendTo': self.Get_Value_From_Message(t2, 'SentBy'),
                     'assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t2, 'tradeId_TradeRefNbr'),
                     'proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}
        r3 = self.Get_Response_Message_From_MQ(**response_data)
        self.log.info('Expected Result : Trades are in Confirmed state')

    @istest
    @disabled
    @test_level('Functional')
    @epic(['MCPD-133'])
    @story(['MCPD-84'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('Bilateral Trade')
    @transaction_lifecycle('New')
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_match5.combinations)
    def NT_CommonRegFieldMatching_MatchField_ReportingCounterparty(self, data_):
        """
        Parties should be able to submit trades with different matching fields value for "Reporting Counterparty" but it remains in Unconfirmed and then modification is required for trades to be matched
        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) Initial trade FpML required for submission is available
        """
        self.log.info('Step 1: PartyA submits a trade via MQ')
        t1 = self.Submit_New_Trade_To_MQ(data_['tradeFile'])
        response_data = {'status': 'Unconfirmed',
                         'sendTo': self.Get_Value_From_Message(t1, 'SentBy'),
                         'tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}
        r1 = self.Get_Response_Message_From_MQ(**response_data)
        self.log.info('Expected Result : Trade is in Unconfirmed state')

        self.log.info('Step 2: PartyB submits a different trade as PartyA with Matching field  value for -"Reporting Counterparty" modified')
        t2 = self.Submit_New_Trade_To_MQ(t1, data_['dataUpdates'], switch_party_=True)
        response_data = {'status': 'Unconfirmed',
                         'sendTo': self.Get_Value_From_Message(t2, 'SentBy'),
                         'tradeId_TradeRefNbr': self.Get_Value_From_Message(t2, 'tradeId_TradeRefNbr')}
        r2 = self.Get_Response_Message_From_MQ(**response_data)
        self.log.info('Expected Result : Trade is submitted successfully and the status is Unconfirmed')

        self.log.info('Step 3: PartyA submits a modified trade with same value in " Reporting counterparty " field  to match PartyB trade')
        self.log.info('Expected Result : New trade is created and submitted')
        t3 = self.Submit_Modified_Trade_To_MQ(t1, data_['dataUpdates'])

        self.log.info('Step 4: Party A Modified Trade and PartyB trade should automatch and be in Confirmed state')

        response_data = {'status': 'Confirmed',
                         'sendTo': self.Get_Value_From_Message(t2, 'SentBy'),
                         'assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t2, 'tradeId_TradeRefNbr'),
                         'proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(t3, 'tradeId_TradeRefNbr')}

        r3 = self.Get_Response_Message_From_MQ(**response_data)

        response_data = {'status': 'Confirmed',
                     'sendTo': self.Get_Value_From_Message(t3, 'SentBy'),
                     'assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(t3, 'tradeId_TradeRefNbr'),
                     'proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(t2, 'tradeId_TradeRefNbr')}
        r4 = self.Get_Response_Message_From_MQ(**response_data)
        self.log.info('Expected Result : Trades are Automatched and are in Confirmed state')

    # TODO: Change the Trade_data , add a new combination of Trade_Data
    @istest
    @disabled
    @test_level('Functional')
    @epic(['MCPD-133'])
    @story(['MCPD-84'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('Bilateral Trade')
    @transaction_lifecycle('New')
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def NT_CommonRegFieldMatching_MissingMatchField_ReportingCounterparty(self, data_):
        """
        Party A submit trade without field value for an optional field,but Party B submits trade with it's value and then Party A modified trade to be matched as it's matching field
        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) Initial trade FpML required for submission is available
        """
        self.log.info('Step 1: PartyA submits a trade without Matching field -Reporting Counterparty')
        self.log.info('Expected Result : Trade is submitted successfully and is in Unconfirmed state')

        self.log.info(
            'Step 2: PartyB submits a trade same as PartyA but with Matching field value for Reporting Counterparty ')
        self.log.info('Expected Result : Trade remains in Unconfirmed state')

        self.log.info(
            'Step 3: PartyA submits a modified trade same as PartyB to include Matching Field value for reporting counterparty')
        self.log.info('Expected Result : New trade is created which matches PartyB trade')

        self.log.info('Step 4: Party A New Trade and PartyB trade should automatch and be in Confirmed state')
        self.log.info('Expected Result : Trades are Automatched and are in Confirmed state')

    @istest
    @disabled
    @test_level('Functional')
    @epic(['MCPD-133'])
    @story(['MCPD-84'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('Bilateral Trade')
    @transaction_lifecycle('New')
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def NT_CommonRegFieldMatching_MissingMatchField_ReportingCounterparty(self, data_):
        """
        Party A submit trade without field value for an optional field,but Party B submits trade with it's value and then Party A modified trade to be matched as it's matching field
        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) Initial trade FpML required for submission is available
        """
        self.log.info('Step 1: PartyA submits a trade without Matching field -Reporting Counterparty')
        self.log.info('Expected Result : Trade is submitted successfully and is in Unconfirmed state')

        self.log.info(
            'Step 2: PartyB submits a trade same as PartyA but with Matching field value for Reporting Counterparty ')
        self.log.info('Expected Result : Trade remains in Unconfirmed state')

        self.log.info(
            'Step 3: PartyA submits a modified trade same as PartyB to include Matching Field value for reporting counterparty')
        self.log.info('Expected Result : New trade is created which matches PartyB trade')

        self.log.info('Step 4: Party A New Trade and PartyB trade should automatch and be in Confirmed state')
        self.log.info('Expected Result : Trades are Automatched and are in Confirmed state')

    @istest
    @disabled
    @test_level('Functional')
    @epic(['MCPD-133'])
    @story(['MCPD-84'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('Bilateral Trade')
    @transaction_lifecycle('New')
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def NT_CommonRegFieldMatching_ConditionalNonMatchField_CFTCJurisdiction(self, data_):
        """
        Party A Submits a trade without conditional fields ,Party B submits a  trade with conditional non matching fields and trades should match
        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) Initial trade FpML required for submission is available
        """
        self.log.info('Step 1: PartyA submits a trade via MQ without conditional non matching fields:'
                      '1. Submitted USI Prefix'
                      '2. Submitted USI Trade ID')
        self.log.info('Expected Result : Trade is submitted successfully and is in Unconfirmed state')

        self.log.info('Step 2: Party B submits a trade with conditional non matching fields:'
                            '1. Submitted USI Prefix'
                            '2. Submitted USI Trade ID ')
        self.log.info('Expected Result : Trade should be submitted')

        self.log.info('Step 3: Party A , Party B :Verify trades are in Confirmed state as they will be automatched')
        self.log.info('Expected Result : Trades are in Confirmed state')

    @istest
    @disabled
    @test_level('Functional')
    @epic(['MCPD-133'])
    @story(['MCPD-84'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('Bilateral Trade')
    @transaction_lifecycle('New')
    @submission('MQ')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def NT_CommonRegFieldMatching_ConditionalNonMatchField_GenericJurisdiction(self, data_):
        """
        Party A Submits a trade without conditional fields ,Party B submits a  trade with conditional non matching fields and trades should match
        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) Initial trade FpML required for submission is available
        """
        self.log.info('Step 1: PartyA submits a trade via MQ without conditional non matching fields:'
                      '1. Submitted UTI Prefix'
                      '2. Submitted UTI Trade ID')
        self.log.info('Expected Result : Trade is submitted successfully and is in Unconfirmed state')

        self.log.info('Step 2: Party B submits a trade with conditional non matching fields:'
                      '1. Submitted UTI Prefix'
                      '2. Submitted UTI Trade ID ')
        self.log.info('Expected Result : Trade should be submitted')

        self.log.info('Step 3: Party A , Party B :Verify trades are in Confirmed state as they will be automatched')
        self.log.info('Expected Result : Trades are in Confirmed state')


