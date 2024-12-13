"""
Field Format and Length Validation Tests specific for FXCash asset class
Instances of field values that result in XML Schema Validation and generate an InvalidXMLError by the system
"""


import os
from nose.tools import istest, nottest
from ddt import data
from core.test_decorators import test_level, timed, log_per_test
from platform_unification.common.base import FunctionalLevelBase
from platform_unification.common.pu_test_decorators import (story, epic, system_type, system_function, submission,
    system_workflow, transaction_lifecycle)
from platform_unification.common.env_config import env_config
from platform_unification.common.matching_tools import matching_data, DataCombinations


base_dir = os.path.join(env_config.trade_msg_base_path, 'fx')


@istest
@matching_data
class FieldValidation_FXCash_BasicEconomics(FunctionalLevelBase):
    fx_trade_data = [
        {'tradeIndex': 'FXSpot_1',
         'tradeFile': os.path.join(base_dir, 'fxspot', 'py_FXSPOT_TRADE_New_A_To_MarkitSERV_Submit.xml')},
        {'tradeIndex': 'FXForward_1',
         'tradeFile': os.path.join(base_dir, 'fxforward', 'py_FXFORWARD_TRADE_New_A_To_MarkitSERV_Submit.xml')},
        {'tradeIndex': 'FXNDForward_1',
         'tradeFile': os.path.join(base_dir, 'fxndf', 'py_FXNDF_TRADE_New_A_To_MarkitSERV_Submit.xml')},
    ]

    fields_basiceconomics = [
        {'dataIndex': 'TradeDate_Format',
         'dataUpdates':
             {
                 'Trade Date': '11-04-2016'
             },
         'error_details': [
             {
                 u'code': u'2A002',
                 u'detail': u'Tradedate failed field validation',
                 u'message': u'Tradedate failed field validation',
                 u'normalisedField': u'Tradedate'
             }
         ]
        },
        {'dataIndex': 'TradeDate_Year_1',
         'dataUpdates':
             {
                 'Trade Date': '0000-04-11'
             },
         'error_details': [
             {
                 u'code': u'2A002',
                 u'detail': u'Tradedate failed field validation',
                 u'message': u'Tradedate failed field validation',
                 u'normalisedField': u'Tradedate'
             }
         ]
        },
        {'dataIndex': 'TradeDate_Month_1',
         'dataUpdates':
             {
                 'Trade Date': '2016-13-11'
             },
         'error_details': [
             {
                 u'code': u'2A002',
                 u'detail': u'Tradedate failed field validation',
                 u'message': u'Tradedate failed field validation',
                 u'normalisedField': u'Tradedate'
             }
         ]
        },
        {'dataIndex': 'TradeDate_Month_2',
         'dataUpdates':
             {
                 'Trade Date': '2016-00-11'
             },
         'error_details': [
             {
                 u'code': u'2A002',
                 u'detail': u'Tradedate failed field validation',
                 u'message': u'Tradedate failed field validation',
                 u'normalisedField': u'Tradedate'
             }
         ]
        },
        {'dataIndex': 'TradeDate_Day_1',
         'dataUpdates':
             {
                 'Trade Date': '2016-12-32'
             },
         'error_details': [
             {
                 u'code': u'2A002',
                 u'detail': u'Tradedate failed field validation',
                 u'message': u'Tradedate failed field validation',
                 u'normalisedField': u'Tradedate'
             }
         ]
        },
        {'dataIndex': 'TradeDate_Day_2',
         'dataUpdates':
             {
                 'Trade Date': '2016-12-00'
             },
         'error_details': [
             {
                 u'code': u'2A002',
                 u'detail': u'Tradedate failed field validation',
                 u'message': u'Tradedate failed field validation',
                 u'normalisedField': u'Tradedate'
             }
         ]
        },
        {'dataIndex': 'SettlementDate_format',
         'dataUpdates':
             {
                 'Settlement Date': '11-04-2016'
             },
         'error_details': [
             {
                 u'code': u'2A002',
                 u'detail': u'SettlementDate failed field validation',
                 u'message': u'SettlementDate failed field validation',
                 u'normalisedField': u'SettlementDate'
             }
         ]
        },
        {'dataIndex': 'SettlementDate_Year_1',
         'dataUpdates':
             {
                 'Settlement Date': '0000-04-11'
             },
         'error_details': [
             {
                 u'code': u'2A002',
                 u'detail': u'SettlementDate failed field validation',
                 u'message': u'SettlementDate failed field validation',
                 u'normalisedField': u'SettlementDate'
             }
         ]
        },
        {'dataIndex': 'SettlementDate_Month_1',
         'dataUpdates':
             {
                 'Settlement Date': '2016-13-11'
             },
         'error_details': [
             {
                 u'code': u'2A002',
                 u'detail': u'SettlementDate failed field validation',
                 u'message': u'SettlementDate failed field validation',
                 u'normalisedField': u'SettlementDate'
             }
         ]
        },
        {'dataIndex': 'SettlementDate_Month_2',
         'dataUpdates':
             {
                 'Settlement Date': '2016-00-11'
             },
         'error_details': [
             {
                 u'code': u'2A002',
                 u'detail': u'SettlementDate failed field validation',
                 u'message': u'SettlementDate failed field validation',
                 u'normalisedField': u'SettlementDate'
             }
         ]
        },
        {'dataIndex': 'SettlementDate_Day_1',
         'dataUpdates':
             {
                 'Settlement Date': '2016-04-00'
             },
         'error_details': [
             {
                 u'code': u'2A002',
                 u'detail': u'SettlementDate failed field validation',
                 u'message': u'SettlementDate failed field validation',
                 u'normalisedField': u'SettlementDate'
             }
         ]
        },
        {'dataIndex': 'SettlementDate_Day_2',
         'dataUpdates':
             {
                 'Settlement Date': '2016-04-32'
             },
         'error_details': [
             {
                 u'code': u'2A002',
                 u'detail': u'SettlementDate failed field validation',
                 u'message': u'SettlementDate failed field validation',
                 u'normalisedField': u'SettlementDate'
             }
         ]
        },
        {'dataIndex': 'BaseCurrencyAmount_2_Negative',
         'dataUpdates':
             {
                 'Quote Basis': 'Currency1PerCurrency2',
                 'Currency 2 Amount': '-123.054'
             },
         'error_details': [
             {
                 u'code': u'2A002',
                 u'message': u'Currency2Amount failed field validation',
                 u'detail': u'Currency2Amount failed field validation',
                 u'normalisedField': u'Currency2Amount'
             },
             {
                 u'code': u'2A002',
                 u'message': u'BaseCurrencyAmount failed field validation',
                 u'detail': u'BaseCurrencyAmount failed field validation',
                 u'normalisedField': u'BaseCurrencyAmount'
             }
         ]
        },
        {'dataIndex': 'BaseCurrencyAmount_1_Negative',
         'dataUpdates':
             {
                 'Quote Basis': 'Currency2PerCurrency1',
                 'Currency 1 Amount': '-123.054'
             },
         'error_details': [
             {
                 u'code': u'2A002',
                 u'message': u'Currency1Amount failed field validation',
                 u'detail': u'Currency1Amount failed field validation',
                 u'normalisedField': u'Currency1Amount'
             },
             {
                 u'code': u'2A002',
                 u'message': u'BaseCurrencyAmount failed field validation',
                 u'detail': u'BaseCurrencyAmount failed field validation',
                 u'normalisedField': u'BaseCurrencyAmount'
             }
         ]
        },
        {'dataIndex': 'ReferenceCurrencyAmount_1_Negative',
         'dataUpdates':
             {
                 'Quote Basis': 'Currency1PerCurrency2',
                 'Currency 1 Amount': '-123.45'
             },
         'error_details': [
             {
                 u'code': u'2A002',
                 u'message': u'Currency1Amount failed field validation',
                 u'detail': u'Currency1Amount failed field validation',
                 u'normalisedField': u'Currency1Amount'
             },
             {
                 u'code': u'2A002',
                 u'message': u'ReferenceCurrencyAmount failed field validation',
                 u'detail': u'ReferenceCurrencyAmount failed field validation',
                 u'normalisedField': u'ReferenceCurrencyAmount'
             }
         ]
        },
        {'dataIndex': 'ReferenceCurrencyAmount_2_Negative',
         'dataUpdates':
             {
                 'Quote Basis': 'Currency2PerCurrency1',
                 'Currency 2 Amount': '-123.45'
             },
         'error_details': [
             {
                 u'code': u'2A002',
                 u'message': u'Currency2Amount failed field validation',
                 u'detail': u'Currency2Amount failed field validation',
                 u'normalisedField': u'Currency2Amount'
             },
             {
                 u'code': u'2A002',
                 u'message': u'ReferenceCurrencyAmount failed field validation',
                 u'detail': u'ReferenceCurrencyAmount failed field validation',
                 u'normalisedField': u'ReferenceCurrencyAmount'
             }
         ]
        },
        {'dataIndex': 'BaseCurrencyBuyer_Receiver_Invalid',
         'dataUpdates':
             {
                 'Quote Basis': 'Currency1PerCurrency2',
                 'Currency 2 Receiver': 'something'
             },
         'error_details': [
             {
                 u'code': u'2A002',
                 u'detail': u'Currency2Receiver failed field validation',
                 u'message': u'Currency2Receiver failed field validation',
                 u'normalisedField': u'Currency2Receiver'
             },
             {
                 u'code': u'2A002',
                 u'detail': u'BaseCurrencyBuyer failed field validation',
                 u'message': u'BaseCurrencyBuyer failed field validation',
                 u'normalisedField': u'BaseCurrencyBuyer'
             }
         ]
        },
        {'dataIndex': 'BaseCurrencyBuyer_Receiver_Spaces',
         'dataUpdates':
             {
                 'Quote Basis': 'Currency1PerCurrency2',
                 'Currency 2 Receiver': '       '
             },
         'error_details': [
             {
                 u'code': u'2A002',
                 u'detail': u'Currency2Receiver failed field validation',
                 u'message': u'Currency2Receiver failed field validation',
                 u'normalisedField': u'Currency2Receiver'
             },
             {
                 u'code': u'2A002',
                 u'detail': u'BaseCurrencyBuyer failed field validation',
                 u'message': u'BaseCurrencyBuyer failed field validation',
                 u'normalisedField': u'BaseCurrencyBuyer'
             }
         ]
        },
        {'dataIndex': 'BaseCurrencyBuyer_Payer_Invalid',
         'dataUpdates':
             {
                 'Quote Basis': 'Currency1PerCurrency2',
                 'Currency 2 Payer': 'something'
             },
         'error_details': [
             {
                 u'code': u'2A002',
                 u'detail': u'Currency2Payer failed field validation',
                 u'message': u'Currency2Payer failed field validation',
                 u'normalisedField': u'Currency2Payer'
             },
             {
                 u'code': u'2A002',
                 u'detail': u'BaseCurrencyBuyer failed field validation',
                 u'message': u'BaseCurrencyBuyer failed field validation',
                 u'normalisedField': u'BaseCurrencyBuyer'
             }
         ]
        },
        {'dataIndex': 'BaseCurrencyBuyer_Payer_Spaces',
         'dataUpdates':
             {
                 'Quote Basis': 'Currency1PerCurrency2',
                 'Currency 2 Payer': '   '
             },
         'error_details': [
             {
                 u'code': u'2A002',
                 u'detail': u'Currency2Payer failed field validation',
                 u'message': u'Currency2Payer failed field validation',
                 u'normalisedField': u'Currency2Payer'
             },
             {
                 u'code': u'2A002',
                 u'detail': u'BaseCurrencyBuyer failed field validation',
                 u'message': u'BaseCurrencyBuyer failed field validation',
                 u'normalisedField': u'BaseCurrencyBuyer'
             }
         ]
        },
        {'dataIndex': 'BaseCurrencySeller_Payer_Invalid',
         'dataUpdates':
             {
                 'Quote Basis': 'Currency1PerCurrency2',
                 'Currency 2 Payer': 'something'
             },
         'error_details': [
             {
                 u'code': u'2A002',
                 u'detail': u'Currency2Payer failed field validation',
                 u'message': u'Currency2Payer failed field validation',
                 u'normalisedField': u'Currency2Payer'
             },
             {
                 u'code': u'2A002',
                 u'detail': u'BaseCurrencySeller failed field validation',
                 u'message': u'BaseCurrencySeller failed field validation',
                 u'normalisedField': u'BaseCurrencySeller'
             }
         ]
        },
        {'dataIndex': 'BaseCurrencySeller_Payer_Spaces',
         'dataUpdates':
             {
                 'Quote Basis': 'Currency1PerCurrency2',
                 'Currency 2 Payer': '    '
             },
         'error_details': [
             {
                 u'code': u'2A002',
                 u'detail': u'Currency2Payer failed field validation',
                 u'message': u'Currency2Payer failed field validation',
                 u'normalisedField': u'Currency2Payer'
             },
             {
                 u'code': u'2A002',
                 u'detail': u'BaseCurrencySeller failed field validation',
                 u'message': u'BaseCurrencySeller failed field validation',
                 u'normalisedField': u'BaseCurrencySeller'
             }
         ]
        },
        {'dataIndex': 'BaseCurrencySeller_Receiver_Invalid',
         'dataUpdates':
             {
                 'Quote Basis': 'Currency2PerCurrency1',
                 'Currency 2 Receiver': 'something'
             },
         'error_details': [
             {
                 u'code': u'2A002',
                 u'detail': u'Currency2Receiver failed field validation',
                 u'message': u'Currency2Receiver failed field validation',
                 u'normalisedField': u'Currency2Receiver'
             },
             {
                 u'code': u'2A002',
                 u'detail': u'BaseCurrencySeller failed field validation',
                 u'message': u'BaseCurrencySeller failed field validation',
                 u'normalisedField': u'BaseCurrencySeller'
             }
         ]
        },
        {'dataIndex': 'BaseCurrencySeller_Receiver_Spaces',
         'dataUpdates':
             {
                 'Quote Basis': 'Currency2PerCurrency1',
                 'Currency 2 Receiver': '    '
             },
         'error_details': [
             {
                 u'code': u'2A002',
                 u'detail': u'Currency2Receiver failed field validation',
                 u'message': u'Currency2Receiver failed field validation',
                 u'normalisedField': u'Currency2Receiver'
             },
             {
                 u'code': u'2A002',
                 u'detail': u'BaseCurrencySeller failed field validation',
                 u'message': u'BaseCurrencySeller failed field validation',
                 u'normalisedField': u'BaseCurrencySeller'
             }
         ]
        },
        {'dataIndex': 'ReferenceCurrencyBuyer_Receiver_Invalid',
         'dataUpdates':
             {
                 'Quote Basis': 'Currency1PerCurrency2',
                 'Currency 1 Receiver': 'something'
             },
         'error_details': [
             {
                 u'code': u'2A002',
                 u'detail': u'Currency1Receiver failed field validation',
                 u'message': u'Currency1Receiver failed field validation',
                 u'normalisedField': u'Currency1Receiver'
             },
             {
                 u'code': u'2A002',
                 u'detail': u'ReferenceCurrencyBuyer failed field validation',
                 u'message': u'ReferenceCurrencyBuyer failed field validation',
                 u'normalisedField': u'ReferenceCurrencyBuyer'
             }
         ]
        },
        {'dataIndex': 'ReferenceCurrencyBuyer_Receiver_Spaces',
         'dataUpdates':
             {
                 'Quote Basis': 'Currency1PerCurrency2',
                 'Currency 1 Receiver': '     '
             },
         'error_details': [
             {
                 u'code': u'2A002',
                 u'detail': u'Currency1Receiver failed field validation',
                 u'message': u'Currency1Receiver failed field validation',
                 u'normalisedField': u'Currency1Receiver'
             },
             {
                 u'code': u'2A002',
                 u'detail': u'ReferenceCurrencyBuyer failed field validation',
                 u'message': u'ReferenceCurrencyBuyer failed field validation',
                 u'normalisedField': u'ReferenceCurrencyBuyer'
             }
         ]
        },
        {'dataIndex': 'ReferenceCurrencyBuyer_Payer_Invalid',
         'dataUpdates':
             {
                 'Quote Basis': 'Currency2PerCurrency1',
                 'Currency 1 Payer': 'something'
             },
         'error_details': [
             {
                 u'code': u'2A002',
                 u'detail': u'Currency1Payer failed field validation',
                 u'message': u'Currency1Payer failed field validation',
                 u'normalisedField': u'Currency1Payer'
             },
             {
                 u'code': u'2A002',
                 u'detail': u'ReferenceCurrencyBuyer failed field validation',
                 u'message': u'ReferenceCurrencyBuyer failed field validation',
                 u'normalisedField': u'ReferenceCurrencyBuyer'
             }
         ]
        },
        {'dataIndex': 'ReferenceCurrencyBuyer_Payer_Spaces',
         'dataUpdates':
             {
                 'Quote Basis': 'Currency2PerCurrency1',
                 'Currency 1 Payer': '    '
             },
         'error_details': [
             {
                 u'code': u'2A002',
                 u'detail': u'Currency1Payer failed field validation',
                 u'message': u'Currency1Payer failed field validation',
                 u'normalisedField': u'Currency1Payer'
             },
             {
                 u'code': u'2A002',
                 u'detail': u'ReferenceCurrencyBuyer failed field validation',
                 u'message': u'ReferenceCurrencyBuyer failed field validation',
                 u'normalisedField': u'ReferenceCurrencyBuyer'
             }
         ]
        },
        {'dataIndex': 'ReferenceCurrencySeller_Payer_Invalid',
         'dataUpdates':
             {
                 'Quote Basis': 'Currency1PerCurrency2',
                 'Currency 1 Payer': 'something'
             },
         'error_details': [
             {
                 u'code': u'2A002',
                 u'detail': u'Currency1Payer failed field validation',
                 u'message': u'Currency1Payer failed field validation',
                 u'normalisedField': u'Currency1Payer'
             },
             {
                 u'code': u'2A002',
                 u'detail': u'ReferenceCurrencySeller failed field validation',
                 u'message': u'ReferenceCurrencySeller failed field validation',
                 u'normalisedField': u'ReferenceCurrencySeller'
             }
         ]
        },
        {'dataIndex': 'ReferenceCurrencySeller_Payer_Spaces',
         'dataUpdates':
             {
                 'Quote Basis': 'Currency1PerCurrency2',
                 'Currency 1 Payer': '    '
             },
         'error_details': [
             {
                 u'code': u'2A002',
                 u'detail': u'Currency1Payer failed field validation',
                 u'message': u'Currency1Payer failed field validation',
                 u'normalisedField': u'Currency1Payer'
             },
             {
                 u'code': u'2A002',
                 u'detail': u'ReferenceCurrencySeller failed field validation',
                 u'message': u'ReferenceCurrencySeller failed field validation',
                 u'normalisedField': u'ReferenceCurrencySeller'
             }
         ]
        },
        {'dataIndex': 'ReferenceCurrencySeller_Receiver_Invalid',
         'dataUpdates':
             {
                 'Quote Basis': 'Currency2PerCurrency1',
                 'Currency 1 Receiver': 'something'
             },
         'error_details': [
             {
                 u'code': u'2A002',
                 u'detail': u'Currency1Receiver failed field validation',
                 u'message': u'Currency1Receiver failed field validation',
                 u'normalisedField': u'Currency1Receiver'
             },
             {
                 u'code': u'2A002',
                 u'detail': u'ReferenceCurrencySeller failed field validation',
                 u'message': u'ReferenceCurrencySeller failed field validation',
                 u'normalisedField': u'ReferenceCurrencySeller'
             }
         ]
        },
        {'dataIndex': 'ReferenceCurrencySeller_Receiver_Spaces',
         'dataUpdates':
             {
                 'Quote Basis': 'Currency2PerCurrency1',
                 'Currency 1 Receiver': '    '
             },
         'error_details': [
             {
                 u'code': u'2A002',
                 u'detail': u'Currency1Receiver failed field validation',
                 u'message': u'Currency1Receiver failed field validation',
                 u'normalisedField': u'Currency1Receiver'
             },
             {
                 u'code': u'2A002',
                 u'detail': u'ReferenceCurrencySeller failed field validation',
                 u'message': u'ReferenceCurrencySeller failed field validation',
                 u'normalisedField': u'ReferenceCurrencySeller'
             }
         ]
        },
    ]

    basiceconomics_combinations = DataCombinations(fx_trade_data, fields_basiceconomics)

    @istest
    @story(['MCPD-551'])
    @log_per_test
    @timed
    @data(*basiceconomics_combinations.combinations)
    def Field_BasicEconomics(self, data_):
        """
        Updates specific matching fields with invalid data and validates the error message.
        """
        self.log.info('Step 1: Applying data update to trade and submitting via MQ')
        t1 = self.Submit_New_Trade_To_MQ(data_['tradeFile'], data_['dataUpdates'])
        self.log.info('Expected Result: Error Message outputted')
        m_id = self.Get_Value_From_Message(t1, 'Message Id')

        if 'response_data' in data_:
            if 'CDATA Message Id' in data_['response_data']:
                data_['response_data']['CDATA Message Id'] = m_id
            response_data = data_['response_data']
        else:
            response_data = {'Reason Code':      '3A002',
                             'Description':      'Unable to handle the request Trade Event : Trade with ID : {0}'.format(m_id)}

        r1 = self.Get_Error_Response_From_MQ(**response_data)
        self.log.info('Test Complete')


@istest
@matching_data
class FieldValidation_FXCash_CashFields(FunctionalLevelBase):
    fx_trade_data = [
        {'tradeIndex': 'FXSpot_1',
         'tradeFile': os.path.join(base_dir, 'fxspot', 'py_FXSPOT_TRADE_New_A_To_MarkitSERV_Submit.xml')},
        {'tradeIndex': 'FXForward_1',
         'tradeFile': os.path.join(base_dir, 'fxforward', 'py_FXFORWARD_TRADE_New_A_To_MarkitSERV_Submit.xml')},
        {'tradeIndex': 'FXNDForward_1',
         'tradeFile': os.path.join(base_dir, 'fxndf', 'py_FXNDF_TRADE_New_A_To_MarkitSERV_Submit.xml')},
    ]

    fields_cashfields = [
        {'dataIndex': 'Currency1Amount_Negative',
         'dataUpdates':
             {
                 'Currency 1 Amount': '-12345.01'
             },
         'error_details': [
             {
                 u'code': u'2A002',
                 u'detail': u'Currency1Amount failed field validation',
                 u'message': u'Currency1Amount failed field validation',
                 u'normalisedField': u'Currency1Amount'
             }
         ]
        },
        {'dataIndex': 'Currency1Payer_Invalid',
         'dataUpdates':
             {
                 'Currency 1 Payer': 'something'
             },
         'error_details': [
             {
                 u'code': u'2A002',
                 u'detail': u'Currency1Payer failed field validation',
                 u'message': u'Currency1Payer failed field validation',
                 u'normalisedField': u'Currency1Payer'
             }
         ]
        },
        {'dataIndex': 'Currency1Payer_Spaces',
         'dataUpdates':
             {
                 'Currency 1 Payer': '      '
             },
         'error_details': [
             {
                 u'code': u'2A002',
                 u'detail': u'Currency1Payer failed field validation',
                 u'message': u'Currency1Payer failed field validation',
                 u'normalisedField': u'Currency1Payer'
             }
         ]
        },
        {'dataIndex': 'Currency1Receiver_Invalid',
         'dataUpdates':
             {
                 'Currency 1 Receiver': 'something'
             },
         'error_details': [
             {
                 u'code': u'2A002',
                 u'detail': u'Currency1Receiver failed field validation',
                 u'message': u'Currency1Receiver failed field validation',
                 u'normalisedField': u'Currency1Receiver'
             }
         ]
        },
        {'dataIndex': 'Currency1Receiver_Spaces',
         'dataUpdates':
             {
                 'Currency 1 Receiver': '     '
             },
         'error_details': [
             {
                 u'code': u'2A002',
                 u'detail': u'Currency1Receiver failed field validation',
                 u'message': u'Currency1Receiver failed field validation',
                 u'normalisedField': u'Currency1Receiver'
             }
         ]
        },
        {'dataIndex': 'Currency2Payer_Invalid',
         'dataUpdates':
             {
                 'Currency 2 Payer': 'something'
             },
         'error_details': [
             {
                 u'code': u'2A002',
                 u'detail': u'Currency2Payer failed field validation',
                 u'message': u'Currency2Payer failed field validation',
                 u'normalisedField': u'Currency2Payer'
             }
         ]
        },
        {'dataIndex': 'Currency2Payer_Spaces',
         'dataUpdates':
             {
                 'Currency 2 Payer': '   '
             },
         'error_details': [
             {
                 u'code': u'2A002',
                 u'detail': u'Currency2Payer failed field validation',
                 u'message': u'Currency2Payer failed field validation',
                 u'normalisedField': u'Currency2Payer'
             }
         ]
        },
        {'dataIndex': 'Currency2Receiver_Invalid',
         'dataUpdates':
             {
                 'Currency 2 Receiver': 'something'
             },
         'error_details': [
             {
                 u'code': u'2A002',
                 u'detail': u'Currency2Receiver failed field validation',
                 u'message': u'Currency2Receiver failed field validation',
                 u'normalisedField': u'Currency2Receiver'
             }
         ]
        },
        {'dataIndex': 'Currency2Receiver_Spaces',
         'dataUpdates':
             {
                 'Currency 2 Receiver': '       '
             },
         'error_details': [
             {
                 u'code': u'2A002',
                 u'detail': u'Currency2Receiver failed field validation',
                 u'message': u'Currency2Receiver failed field validation',
                 u'normalisedField': u'Currency2Receiver'
             }
         ]
        },
        {'dataIndex': 'CashQuoteBasis_Invalid',
         'dataUpdates':
             {
                 'Quote Basis': 'Currency1PerCurrency1'
             },
         'error_details': [
             {
                 u'code': u'2A002',
                 u'detail': u'CashQuoteBasis failed field validation',
                 u'message': u'CashQuoteBasis failed field validation',
                 u'normalisedField': u'CashQuoteBasis'
             }
         ]
        },
        {'dataIndex': 'CashQuoteBasis_Spaces',
         'dataUpdates':
             {
                 'Quote Basis': '     '
             },
         'error_details': [
             {
                 u'code': u'2A002',
                 u'detail': u'CashQuoteBasis failed field validation',
                 u'message': u'CashQuoteBasis failed field validation',
                 u'normalisedField': u'CashQuoteBasis'
             }
         ]
        },
        # {'dataIndex': 'DealtCurrency_Invalid', 'dataUpdates':    # TODO: Requires specific trade data
        #     {'Dealt Currency': 'ExchangedCurrency'},
        #  'error_details': [
        #        {
        #           u'code': u'2A002',
        #           u'detail': u'DealtCurrency failed field validation',
        #           u'message': u'DealtCurrency failed field validation',
        #           u'normalisedField': u'DealtCurrency'
        #        }
        #     ]
        #  },
        # {'dataIndex': 'DealtCurrency_Spaces', 'dataUpdates':    # TODO: Requires specific trade data
        #     {'Dealt Currency': '     '},
        #  'error_details': [
        #        {
        #           u'code': u'2A002',
        #           u'detail': u'DealtCurrency failed field validation',
        #           u'message': u'DealtCurrency failed field validation',
        #           u'normalisedField': u'DealtCurrency'
        #        }
        #     ]
        #  },
    ]

    cashfields_combinations = DataCombinations(fx_trade_data, fields_cashfields)

    @istest
    @story(['MCPD-551'])
    @log_per_test
    @timed
    @data(*cashfields_combinations.combinations)
    def Field_CashFields(self, data_):
        """
        Updates specific matching fields with invalid data and validates the error message.
        """
        self.log.info('Step 1: Applying data update to trade and submitting via MQ')
        t1 = self.Submit_New_Trade_To_MQ(data_['tradeFile'], data_['dataUpdates'])
        self.log.info('Expected Result: Error Message outputted')
        m_id = self.Get_Value_From_Message(t1, 'Message Id')

        if 'response_data' in data_:
            if 'CDATA Message Id' in data_['response_data']:
                data_['response_data']['CDATA Message Id'] = m_id
            response_data = data_['response_data']
        else:
            response_data = {'Reason Code':      '3A002',
                             'Description':      'Unable to handle the request Trade Event : Trade with ID : {0}'.format(m_id)}

        r1 = self.Get_Error_Response_From_MQ(**response_data)
        self.log.info('Test Complete')


@istest
@matching_data
class FieldValidation_FXCash_CashSettlement(FunctionalLevelBase):
    fx_trade_data = [
        {'tradeIndex': 'FXNDForward_1',
         'tradeFile': os.path.join(base_dir, 'fxndf', 'py_FXNDF_TRADE_New_A_To_MarkitSERV_Submit.xml')},
    ]

    fields_cashsettlement = [
        {'dataIndex': 'SettlementCurrency_Invalid', 'dataUpdates':
            {'Settlement Currency': 'ABC'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'SettlementCurrency failed field validation',
                  u'message': u'SettlementCurrency failed field validation',
                  u'normalisedField': u'SettlementCurrency'
               }
            ]
         },
        {'dataIndex': 'SettlementCurrency_Spaces', 'dataUpdates':
            {'Settlement Currency': '   '},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'SettlementCurrency failed field validation',
                  u'message': u'SettlementCurrency failed field validation',
                  u'normalisedField': u'SettlementCurrency'
               }
            ]
         },
        {'dataIndex': 'SettlementRateOptionforReferenceCurrency_Invalid', 'dataUpdates':
            {'Settlement Rate Option for Reference Currency': 'ABCDEFGHIJ'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'SettlementRateOptionforReferenceCurrency failed field validation',
                  u'message': u'SettlementRateOptionforReferenceCurrency failed field validation',
                  u'normalisedField': u'SettlementRateOptionforReferenceCurrency'
               }
            ]
         },
        {'dataIndex': 'SettlementRateOptionforReferenceCurrency_Spaces', 'dataUpdates':
            {'Settlement Rate Option for Reference Currency': 'ABCDEFGHIJ'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'SettlementRateOptionforReferenceCurrency failed field validation',
                  u'message': u'SettlementRateOptionforReferenceCurrency failed field validation',
                  u'normalisedField': u'SettlementRateOptionforReferenceCurrency'
               }
            ]
         },
        {'dataIndex': 'ValuationDate_Format', 'dataUpdates':
            {'Valuation Date': '01-02-2013'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'ValuationDate failed field validation',
                  u'message': u'ValuationDate failed field validation',
                  u'normalisedField': u'ValuationDate'
               }
            ]
         },
        {'dataIndex': 'ValuationDate_Invalid_Year_1', 'dataUpdates':
            {'Valuation Date': '0000-04-03'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'ValuationDate failed field validation',
                  u'message': u'ValuationDate failed field validation',
                  u'normalisedField': u'ValuationDate'
               }
            ]
         },
        {'dataIndex': 'ValuationDate_Invalid_Year_2', 'dataUpdates':
            {'Valuation Date': '9999-04-03'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'ValuationDate failed field validation',
                  u'message': u'ValuationDate failed field validation',
                  u'normalisedField': u'ValuationDate'
               }
            ]
         },
        {'dataIndex': 'ValuationDate_Invalid_Month_1', 'dataUpdates':
            {'Valuation Date': '2016-00-03'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'ValuationDate failed field validation',
                  u'message': u'ValuationDate failed field validation',
                  u'normalisedField': u'ValuationDate'
               }
            ]
         },
        {'dataIndex': 'ValuationDate_Invalid_Month_2', 'dataUpdates':
            {'Valuation Date': '2016-13-03'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'ValuationDate failed field validation',
                  u'message': u'ValuationDate failed field validation',
                  u'normalisedField': u'ValuationDate'
               }
            ]
         },
        {'dataIndex': 'ValuationDate_Invalid_Day_1', 'dataUpdates':
            {'Valuation Date': '2016-04-00'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'ValuationDate failed field validation',
                  u'message': u'ValuationDate failed field validation',
                  u'normalisedField': u'ValuationDate'
               }
            ]
         },
        {'dataIndex': 'ValuationDate_Invalid_Day_2', 'dataUpdates':
            {'Valuation Date': '2016-04-32'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'ValuationDate failed field validation',
                  u'message': u'ValuationDate failed field validation',
                  u'normalisedField': u'ValuationDate'
               }
            ]
         },
        {'dataIndex': 'ValuationDateBusinessCenters_Invalid', 'dataUpdates':
            {'Valuation Date Business Center': 'ABCD'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'ValuationDateBusinessCenters failed field validation',
                  u'message': u'ValuationDateBusinessCenters failed field validation',
                  u'normalisedField': u'ValuationDateBusinessCenters'
               }
            ]
         },
        {'dataIndex': 'ValuationDateBusinessCenters_Spaces', 'dataUpdates':
            {'Valuation Date Business Center': '    '},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'ValuationDateBusinessCenters failed field validation',
                  u'message': u'ValuationDateBusinessCenters failed field validation',
                  u'normalisedField': u'ValuationDateBusinessCenters'
               }
            ]
         },
        {'dataIndex': 'ValuationDateBusinessDayConvention_Invalid', 'dataUpdates':
            {'Valuation Date Business Day Convention': 'Something'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'ValuationDateBusinessDayConvention failed field validation',
                  u'message': u'ValuationDateBusinessDayConvention failed field validation',
                  u'normalisedField': u'ValuationDateBusinessDayConvention'
               }
            ]
         },
        {'dataIndex': 'ValuationDateBusinessDayConvention_Spaces', 'dataUpdates':
            {'Valuation Date Business Day Convention': '      '},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'ValuationDateBusinessDayConvention failed field validation',
                  u'message': u'ValuationDateBusinessDayConvention failed field validation',
                  u'normalisedField': u'ValuationDateBusinessDayConvention'
               }
            ]
         }
    ]

    cashsettlement_combinations = DataCombinations(fx_trade_data, fields_cashsettlement)

    @istest
    @story(['MCPD-551'])
    @log_per_test
    @timed
    @data(*cashsettlement_combinations.combinations)
    def Field_CashSettlement(self, data_):
        """
        Updates specific matching fields with invalid data and validates the error message.
        """
        self.log.info('Step 1: Applying data update to trade and submitting via MQ')
        t1 = self.Submit_New_Trade_To_MQ(data_['tradeFile'], data_['dataUpdates'])
        self.log.info('Expected Result: Error Message outputted')
        m_id = self.Get_Value_From_Message(t1, 'Message Id')
        response_data = {'Reason Code':      '3A002',
                         'Description':      'Unable to handle the request Trade Event : Trade with ID : {0}'.format(m_id)}
        r1 = self.Get_Error_Response_From_MQ(**response_data)
        if 'error_details' in data_:
            self.Verify_JSON_Error_Details(r1, expected_error=data_['error_details'])
        else:
            raise Exception('Need to populate error details')


@istest
@matching_data
class FieldValidation_FXCash_CrossCurrencySettlement(FunctionalLevelBase):
    fx_trade_data = [
        {'tradeIndex': 'FXNDForward_1',
         'tradeFile': os.path.join(base_dir, 'fxndf', 'py_FXNDF_TRADE_Submit_CrossCurrency.xml')},
    ]

    fields_crosscurrencysettlement = [
        {'dataIndex': 'SettlementRateOptionforSettlementCurrency2_Invalid', 'dataUpdates':
            {'Settlement Rate Option for Reference Currency 2': 'ABCDEFGHIJ'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'SettlementRateOptionforSettlementCurrency2 failed field validation',
                  u'message': u'SettlementRateOptionforSettlementCurrency2 failed field validation',
                  u'normalisedField': u'SettlementRateOptionforSettlementCurrency2'
               }
            ]
         },
        {'dataIndex': 'SettlementRateOptionforSettlementCurrency2_Spaces', 'dataUpdates':
            {'Settlement Rate Option for Reference Currency 2': 'ABCDEFGHIJ'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'SettlementRateOptionforSettlementCurrency2 failed field validation',
                  u'message': u'SettlementRateOptionforSettlementCurrency2 failed field validation',
                  u'normalisedField': u'SettlementRateOptionforSettlementCurrency2'
               }
            ]
         },
        {'dataIndex': 'ValuationDate2_Format', 'dataUpdates':
            {'Valuation Date 2': '01-02-2013'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'ValuationDate2 failed field validation',
                  u'message': u'ValuationDate2 failed field validation',
                  u'normalisedField': u'ValuationDate2'
               }
            ]
         },
        {'dataIndex': 'ValuationDate2_Invalid_Year_1', 'dataUpdates':
            {'Valuation Date 2': '0000-04-03'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'ValuationDate2 failed field validation',
                  u'message': u'ValuationDate2 failed field validation',
                  u'normalisedField': u'ValuationDate2'
               }
            ]
         },
        {'dataIndex': 'ValuationDate2_Invalid_Year_2', 'dataUpdates':
            {'Valuation Date 2': '9999-04-03'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'ValuationDate2 failed field validation',
                  u'message': u'ValuationDate2 failed field validation',
                  u'normalisedField': u'ValuationDate2'
               }
            ]
         },
        {'dataIndex': 'ValuationDate2_Invalid_Month_1', 'dataUpdates':
            {'Valuation Date 2': '2016-00-03'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'ValuationDate2 failed field validation',
                  u'message': u'ValuationDate2 failed field validation',
                  u'normalisedField': u'ValuationDate2'
               }
            ]
         },
        {'dataIndex': 'ValuationDate2_Invalid_Month_2', 'dataUpdates':
            {'Valuation Date 2': '2016-13-03'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'ValuationDate2 failed field validation',
                  u'message': u'ValuationDate2 failed field validation',
                  u'normalisedField': u'ValuationDate2'
               }
            ]
         },
        {'dataIndex': 'ValuationDate2_Invalid_Day_1', 'dataUpdates':
            {'Valuation Date 2': '2016-04-00'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'ValuationDate2 failed field validation',
                  u'message': u'ValuationDate2 failed field validation',
                  u'normalisedField': u'ValuationDate2'
               }
            ]
         },
        {'dataIndex': 'ValuationDate2_Invalid_Day_2', 'dataUpdates':
            {'Valuation Date 2': '2016-04-32'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'ValuationDate2 failed field validation',
                  u'message': u'ValuationDate2 failed field validation',
                  u'normalisedField': u'ValuationDate2'
               }
            ]
         },
        {'dataIndex': 'ValuationDate2BusinessCenters_Invalid', 'dataUpdates':
            {'Valuation Date 2 Business Center': 'ABCD'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'ValuationDate2BusinessCenters failed field validation',
                  u'message': u'ValuationDate2BusinessCenters failed field validation',
                  u'normalisedField': u'ValuationDate2BusinessCenters'
               }
            ]
         },
        {'dataIndex': 'ValuationDate2BusinessCenters_Spaces', 'dataUpdates':
            {'Valuation Date 2 Business Center': '    '},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'ValuationDate2BusinessCenters failed field validation',
                  u'message': u'ValuationDate2BusinessCenters failed field validation',
                  u'normalisedField': u'ValuationDate2BusinessCenters'
               }
            ]
         },
        {'dataIndex': 'ValuationDate2BusinessDayConvention_Invalid', 'dataUpdates':
            {'Valuation Date 2 Business Day Convention': 'Something'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'ValuationDate2BusinessDayConvention failed field validation',
                  u'message': u'ValuationDate2BusinessDayConvention failed field validation',
                  u'normalisedField': u'ValuationDate2BusinessDayConvention'
               }
            ]
         },
        {'dataIndex': 'ValuationDate2BusinessDayConvention_Spaces', 'dataUpdates':
            {'Valuation Date 2 Business Day Convention': '      '},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'ValuationDate2BusinessDayConvention failed field validation',
                  u'message': u'ValuationDate2BusinessDayConvention failed field validation',
                  u'normalisedField': u'ValuationDate2BusinessDayConvention'
               }
            ]
         }
    ]

    crosscurrencysettlement_combinations = DataCombinations(fx_trade_data, fields_crosscurrencysettlement)

    @istest
    @story(['MCPD-551'])
    @log_per_test
    @timed
    @data(*crosscurrencysettlement_combinations.combinations)
    def Field_CrossCurrencySettlement(self, data_):
        """
        Updates specific matching fields with invalid data and validates the error message.
        """
        self.log.info('Step 1: Applying data update to trade and submitting via MQ')
        t1 = self.Submit_New_Trade_To_MQ(data_['tradeFile'], data_['dataUpdates'])
        self.log.info('Expected Result: Error Message outputted')
        m_id = self.Get_Value_From_Message(t1, 'Message Id')
        response_data = {'Reason Code':      '3A002',
                         'Description':      'Unable to handle the request Trade Event : Trade with ID : {0}'.format(m_id)}
        r1 = self.Get_Error_Response_From_MQ(**response_data)
        if 'error_details' in data_:
            self.Verify_JSON_Error_Details(r1, expected_error=data_['error_details'])
        else:
            raise Exception('Need to populate error details')