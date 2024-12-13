"""
Field Format and Length Validation Tests specific for FX PTE Actions
"""


import os
from nose.tools import istest, nottest
from ddt import data
from core.test_decorators import test_level, timed, log_per_test
from platform_unification.common.base import FunctionalLevelBase
from platform_unification.common.pu_test_decorators import (story, epic, system_type, system_function, submission,
    system_workflow, transaction_lifecycle)
from platform_unification.common.matching_tools import matching_data, DataCombinations
from platform_unification.common.env_config import env_config


base_dir = os.path.join(env_config.trade_msg_base_path, 'fx')


@istest
@matching_data
class FieldValidation_FXOption_PTECommonFields(FunctionalLevelBase):
    fxoptions_trade_data = [
        {'tradeIndex': 'FXOption_1',
         'tradeFile': os.path.join(base_dir, 'fxoption', 'py_FXOPTION_TRADE_New_A_To_MarkitSERV_Submit_European.xml')},
        {'tradeIndex': 'FXOption_2',
         'tradeFile': os.path.join(base_dir, 'fxoption', 'py_FXOPTION_TRADE_New_A_To_MarkitSERV_Submit_American.xml')},
        {'tradeIndex': 'FXNDO_1',
         'tradeFile': os.path.join(base_dir, 'fxndo', 'py_FXNDOPTION_TRADE_New_A_To_MarkitSERV_Submit_American.xml')},
        {'tradeIndex': 'FXNDO_2',
         'tradeFile': os.path.join(base_dir, 'fxndo', 'py_FXNDOPTION_TRADE_New_A_To_MarkitSERV_Submit_European.xml')},
        {'tradeIndex': 'FXBarrier_1',
         'tradeFile': os.path.join(base_dir, 'fxbarrier', 'py_FXBARRIEROPTION_TRADE_New_A_To_MarkitSERV_Submit_American.xml')},
        {'tradeIndex': 'FXBarrier_2',
         'tradeFile': os.path.join(base_dir, 'fxbarrier', 'py_FXBARRIEROPTION_TRADE_New_A_To_MarkitSERV_Submit_European.xml')},
        {'tradeIndex': 'FXNDBarrier_1',
         'tradeFile': os.path.join(base_dir, 'fxndbarrier', 'py_FXNDBARRIEROPTION_TRADE_New_A_To_MarkitSERV_Submit_American.xml')},
        {'tradeIndex': 'FXNDBarrier_2',
         'tradeFile': os.path.join(base_dir, 'fxndbarrier', 'py_FXNDBARRIEROPTION_TRADE_New_A_To_MarkitSERV_Submit_European.xml')},
        {'tradeIndex': 'FXDigitalOption_1',
         'tradeFile': os.path.join(base_dir, 'fxdigital', 'py_FXDIGITALOPTION_TRADE_New_A_To_MarkitSERV_Submit_American.xml')},
        {'tradeIndex': 'FXDigitalOption_2',
         'tradeFile': os.path.join(base_dir, 'fxdigital', 'py_FXDIGITALOPTION_TRADE_New_A_To_MarkitSERV_Submit_European.xml')},
        {'tradeIndex': 'FXSpot_1',
         'tradeFile': os.path.join(base_dir, 'fxspot', 'py_FXSPOT_TRADE_New_A_To_MarkitSERV_Submit.xml')},
        {'tradeIndex': 'FXForward_1',
         'tradeFile': os.path.join(base_dir, 'fxforward', 'py_FXFORWARD_TRADE_New_A_To_MarkitSERV_Submit.xml')},
        {'tradeIndex': 'FXNDForward_1',
         'tradeFile': os.path.join(base_dir, 'fxndf', 'py_FXNDF_TRADE_New_A_To_MarkitSERV_Submit.xml')},
    ]

    fields_ptecommonfields = [
        {'dataIndex': 'TransactionType_1', 'dataUpdates':
            {'Transaction Type': 'something'}},
        {'dataIndex': 'TradeReferenceNumber_1', 'dataUpdates':
            {'Trade Reference Number': 'something'}},
        {'dataIndex': 'NewTradeReferenceNumber_1', 'dataUpdates':
            {'New Trade Reference Number': 'something'}},
        {'dataIndex': 'TradeReferenceNumberSupplement_1', 'dataUpdates':
            {'Trade Reference Number Supplement': 'something'}},
        {'dataIndex': 'MatchId_1', 'dataUpdates':
            {'Match Id': 'something'}},
        {'dataIndex': 'NewMatchId_1', 'dataUpdates':
            {'New Match Id': 'something'}},
        {'dataIndex': 'UnderlyingProductType_1', 'dataUpdates':
            {'Underlying Product Type': 'something'}},
        {'dataIndex': 'UnderlyingTradeEconomics_1', 'dataUpdates':
            {'Underlying Trade Economics': 'something'}},
        {'dataIndex': 'NewTradeEconomics_1', 'dataUpdates':
            {'New Trade Economics': 'something'}},
    ]

    ptecommonfields_combinations = DataCombinations(fxoptions_trade_data, fields_ptecommonfields)

    @nottest
    @story(['MCPD-999'])
    @log_per_test
    @timed
    @data(*ptecommonfields_combinations.combinations)
    def Field_PTECommonFields(self, data_):
        """
        Updates specific matching fields with invalid data and validates the error message.
        """
        self.log.info('Step 1: Applying data update to trade and submitting via MQ')


@istest
@matching_data
class FieldValidation_FXOption_PTEEconomics(FunctionalLevelBase):
    fxoptions_trade_data = [
        {'tradeIndex': '1',
         'tradeFile': os.path.join(base_dir, 'fxoption', 'py_FXOPTION_TRADE_New_A_To_MarkitSERV_Submit.xml')},
    ]

    fields_pteeconomics = [
        {'dataIndex': '1_1', 'dataUpdates':
            {'Post Trade Transaction Date': 'something'}},
        {'dataIndex': '2_1', 'dataUpdates':
            {'Post Trade Effective Date': 'something'}},
        {'dataIndex': '3_1', 'dataUpdates':
            {'Exercise Type': 'something'}},
        {'dataIndex': '4_1', 'dataUpdates':
            {'Exercise Time': 'something'}},
        {'dataIndex': '5_1', 'dataUpdates':
            {'Expiry Time': 'something'}},
        {'dataIndex': '6_1', 'dataUpdates':
            {'Affected Notional Amount 1': 'something'}},
        {'dataIndex': '7_1', 'dataUpdates':
            {'Affected Notional Currency 1': 'something'}},
        {'dataIndex': '8_1', 'dataUpdates':
            {'Affected Notional Amount 2': 'something'}},
        {'dataIndex': '9_1', 'dataUpdates':
            {'Affected Notional Currency 2': 'something'}},
        {'dataIndex': '10_1', 'dataUpdates':
            {'Outstanding Notional Amount 1': 'something'}},
        {'dataIndex': '11_1', 'dataUpdates':
            {'Outstanding Notional Currency 1': 'something'}},
        {'dataIndex': '12_1', 'dataUpdates':
            {'Outstanding Notional Amount 2': 'something'}},
        {'dataIndex': '13_1', 'dataUpdates':
            {'Outstanding Notional Currency 2': 'something'}},
        {'dataIndex': '14_1', 'dataUpdates':
            {'Affected Base Notional Amount': 'something'}},
        {'dataIndex': '15_1', 'dataUpdates':
            {'Affected Base Notional Currency': 'something'}},
        {'dataIndex': '16_1', 'dataUpdates':
            {'Affected Reference Notional Amount': 'something'}},
        {'dataIndex': '17_1', 'dataUpdates':
            {'Affected Reference Notional Currency': 'something'}},
        {'dataIndex': '18_1', 'dataUpdates':
            {'Outstanding Base Notional Amount': 'something'}},
        {'dataIndex': '19_1', 'dataUpdates':
            {'Outstanding Base Notional Currency': 'something'}},
        {'dataIndex': '20_1', 'dataUpdates':
            {'Outstanding Reference Notional Amount': 'something'}},
        {'dataIndex': '21_1', 'dataUpdates':
            {'Outstanding Reference Notional Currency': 'something'}},
        {'dataIndex': '22_1', 'dataUpdates':
            {'Affected Put Notional Amount': 'something'}},
        {'dataIndex': '23_1', 'dataUpdates':
            {'Affected Put Notional Currency': 'something'}},
        {'dataIndex': '24_1', 'dataUpdates':
            {'Affected Call Notional Amount': 'something'}},
        {'dataIndex': '25_1', 'dataUpdates':
            {'Affected Call Notional Currency': 'something'}},
        {'dataIndex': '26_1', 'dataUpdates':
            {'Outstanding Put Notional Amount': 'something'}},
        {'dataIndex': '27_1', 'dataUpdates':
            {'Outstanding Put Notional Currency': 'something'}},
        {'dataIndex': '28_1', 'dataUpdates':
            {'Outstanding Call Notional Amount': 'something'}},
        {'dataIndex': '29_1', 'dataUpdates':
            {'Outstanding Call Notional Currency': 'something'}},
    ]

    pteeconomics_combinations = DataCombinations(fxoptions_trade_data, fields_pteeconomics)

    @nottest
    @story(['MCPD-999'])
    @log_per_test
    @timed
    @data(*pteeconomics_combinations.combinations)
    def Field_PTEEconomics(self, data_):
        """
        Updates specific matching fields with invalid data and validates the error message.
        """
        self.log.info('Step 1: Applying data update to trade and submitting via MQ')


@istest
@matching_data
class FieldValidation_FXOption_PTEFee(FunctionalLevelBase):
    fxoptions_trade_data = [
        {'tradeIndex': '1',
         'tradeFile': os.path.join(base_dir, 'fxoption', 'py_FXOPTION_TRADE_New_A_To_MarkitSERV_Submit.xml')},
    ]

    fields_ptefee = [
        {'dataIndex': '1_1', 'dataUpdates':
            {'Post Trade Payment Amount': 'something'}},
        {'dataIndex': '2_1', 'dataUpdates':
            {'Post Trade Payment Currency': 'something'}},
        {'dataIndex': '3_1', 'dataUpdates':
            {'Post Trade Payment Date': 'something'}},
        {'dataIndex': '4_1', 'dataUpdates':
            {'Post Trade Payment Payer': 'something'}},
        {'dataIndex': '5_1', 'dataUpdates':
            {'Post Trade Payment Receiver': 'something'}},
        {'dataIndex': '6_1', 'dataUpdates':
            {'Payment Type': 'something'}},
    ]

    ptefee_combinations = DataCombinations(fxoptions_trade_data, fields_ptefee)

    @nottest
    @story(['MCPD-999'])
    @log_per_test
    @timed
    @data(*ptefee_combinations.combinations)
    def Field_PTEFee(self, data_):
        """
        Updates specific matching fields with invalid data and validates the error message.
        """
        self.log.info('Step 1: Applying data update to trade and submitting via MQ')
