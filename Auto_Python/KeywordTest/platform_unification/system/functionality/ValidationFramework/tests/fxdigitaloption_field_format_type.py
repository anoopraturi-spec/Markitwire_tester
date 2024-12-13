"""
Field Format and Length Validation Tests specific for FXDigitalOption asset class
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
class FieldValidation_FXDigitalOption_BasicEconomics(FunctionalLevelBase):
    fx_trade_data = [
        {'tradeIndex': 'FXDigitalOption_1',
         'tradeFile': os.path.join(base_dir, 'fxdigital', 'py_FXDIGITALOPTION_TRADE_New_A_To_MarkitSERV_Submit_American.xml')},
        {'tradeIndex': 'FXDigitalOption_2',
         'tradeFile': os.path.join(base_dir, 'fxdigital', 'py_FXDIGITALOPTION_TRADE_New_A_To_MarkitSERV_Submit_European.xml')},
    ]

    fields_basiceconomics = [
        {'dataIndex': 'ProductType_Invalid', 'dataUpdates':
            {'Product Type': 'FxPost'},
            'error_details': [
             {
                    u'code': u'2A002',
                    u'detail': u'ProductType failed field validation',
                    u'message': u'ProductType failed field validation',
                    u'normalisedField': u'ProductType'
             }
        ]
        },
        {'dataIndex': 'ProductType_Spaces', 'dataUpdates':
            {'Product Type': '       '},
            'error_details': [
             {
                    u'code': u'2A002',
                    u'detail': u'ProductType failed field validation',
                    u'message': u'ProductType failed field validation',
                    u'normalisedField': u'ProductType'
             }
        ]
        },
        {'dataIndex': 'TradeDate_Format', 'dataUpdates':
            {'Trade Date': '11-04-2016'},
            'error_details': [
            {
                    u'code': u'2A002',
                    u'detail': u'Tradedate failed field validation',
                    u'message': u'Tradedate failed field validation',
                    u'normalisedField': u'Tradedate'
            }
        ]
        },
        {'dataIndex': 'TradeDate_Year_1', 'dataUpdates':
            {'Trade Date': '0000-04-11'},
            'error_details': [
             {
                    u'code': u'2A002',
                    u'detail': u'Tradedate failed field validation',
                    u'message': u'Tradedate failed field validation',
                    u'normalisedField': u'Tradedate'
             }
        ]
        },
        {'dataIndex': 'TradeDate_Year_2', 'dataUpdates':
            {'Trade Date': '9999-04-11'},
            'error_details': [
             {
                    u'code': u'2A002',
                    u'detail': u'Tradedate failed field validation',
                    u'message': u'Tradedate failed field validation',
                    u'normalisedField': u'Tradedate'
             }
        ]
        },
        {'dataIndex': 'TradeDate_Month_1', 'dataUpdates':
            {'Trade Date': '2016-13-11'},
            'error_details': [
            {
                    u'code': u'2A002',
                    u'detail': u'Tradedate failed field validation',
                    u'message': u'Tradedate failed field validation',
                    u'normalisedField': u'Tradedate'
            }
        ]
        },
        {'dataIndex': 'TradeDate_Month_2', 'dataUpdates':
            {'Trade Date': '2016-00-11'},
            'error_details': [
            {
                    u'code': u'2A002',
                    u'detail': u'Tradedate failed field validation',
                    u'message': u'Tradedate failed field validation',
                    u'normalisedField': u'Tradedate'
            }
        ]
        },
        {'dataIndex': 'TradeDate_Day_1', 'dataUpdates':
            {'Trade Date': '2016-12-32'},
            'error_details': [
            {
                    u'code': u'2A002',
                    u'detail': u'Tradedate failed field validation',
                    u'message': u'Tradedate failed field validation',
                    u'normalisedField': u'Tradedate'
            }
        ]
        },
        {'dataIndex': 'TradeDate_Day_2', 'dataUpdates':
            {'Trade Date': '2016-12-00'},
            'error_details': [
            {
                    u'code': u'2A002',
                    u'detail': u'Tradedate failed field validation',
                    u'message': u'Tradedate failed field validation',
                    u'normalisedField': u'Tradedate'
            }
        ]
        },
        {'dataIndex': 'SettlementDate_format', 'dataUpdates':
            {'Settlement Date': '11-04-2016'},
            'error_details': [
             {
                    u'code': u'2A002',
                    u'detail': u'SettlementDate failed field validation',
                    u'message': u'SettlementDate failed field validation',
                    u'normalisedField': u'SettlementDate'
             }
        ]
        },
        {'dataIndex': 'SettlementDate_Year_1', 'dataUpdates':
            {'Settlement Date': '0000-04-11'},
            'error_details': [
            {
                    u'code': u'2A002',
                    u'detail': u'SettlementDate failed field validation',
                    u'message': u'SettlementDate failed field validation',
                    u'normalisedField': u'SettlementDate'
            }
        ]
        },
        {'dataIndex': 'SettlementDate_Year_2', 'dataUpdates':
            {'Settlement Date': '9999-04-11'},
            'error_details': [
            {
                    u'code': u'2A002',
                    u'detail': u'SettlementDate failed field validation',
                    u'message': u'SettlementDate failed field validation',
                    u'normalisedField': u'SettlementDate'
            }
        ]
        },
        {'dataIndex': 'SettlementDate_Month_1', 'dataUpdates':
            {'Settlement Date': '2016-13-11'},
            'error_details': [
             {
                    u'code': u'2A002',
                    u'detail': u'SettlementDate failed field validation',
                    u'message': u'SettlementDate failed field validation',
                    u'normalisedField': u'SettlementDate'
             }
        ]
        },
        {'dataIndex': 'SettlementDate_Month_2', 'dataUpdates':
            {'Settlement Date': '2016-00-11'},
            'error_details': [
             {
                    u'code': u'2A002',
                    u'detail': u'SettlementDate failed field validation',
                    u'message': u'SettlementDate failed field validation',
                    u'normalisedField': u'SettlementDate'
             }
        ]
        },
        {'dataIndex': 'SettlementDate_Day_1', 'dataUpdates':
            {'Settlement Date': '2016-04-00'},
            'error_details': [
             {
                    u'code': u'2A002',
                    u'detail': u'SettlementDate failed field validation',
                    u'message': u'SettlementDate failed field validation',
                    u'normalisedField': u'SettlementDate'
             }
        ]
        },
        {'dataIndex': 'SettlementDate_Day_2', 'dataUpdates':
            {'Settlement Date': '2016-04-32'},
            'error_details': [
             {
                    u'code': u'2A002',
                    u'detail': u'SettlementDate failed field validation',
                    u'message': u'SettlementDate failed field validation',
                    u'normalisedField': u'SettlementDate'
             }
        ]
        },
        {'dataIndex': 'CurrencyPair_Put_Invalid', 'dataUpdates':
            {'Option Quote Basis': 'PutCurrencyPerCallCurrency',
             'Put Currency Currency': 'ABC',
             'Call Currency Currency': 'DEF'},
            'error_details': [
            {
                    u'code': u'2A002',
                    u'message': u'CallCurrency failed field validation',
                    u'detail': u'CallCurrency failed field validation',
                    u'normalisedField': u'CallCurrency'
            },
            {
                    u'code': u'2A002',
                    u'message': u'PutCurrency failed field validation',
                    u'detail': u'PutCurrency failed field validation',
                    u'normalisedField': u'PutCurrency'
            },
            {
                    u'code': u'2A002',
                    u'message': u'CurrencyPair failed field validation',
                    u'detail': u'CurrencyPair failed field validation',
                    u'normalisedField': u'CurrencyPair'
            }
        ]
        },
        {'dataIndex': 'CurrencyPair_Call_Invalid', 'dataUpdates':
            {'Option Quote Basis': 'CallCurrencyPerPutCurrency',
             'Put Currency Currency': 'STU',
             'Call Currency Currency': 'VWX'},
            'error_details': [
            {
                    u'code': u'2A002',
                    u'message': u'CallCurrency failed field validation',
                    u'detail': u'CallCurrency failed field validation',
                    u'normalisedField': u'CallCurrency'
            },
            {
                    u'code': u'2A002',
                    u'message': u'PutCurrency failed field validation',
                    u'detail': u'PutCurrency failed field validation',
                    u'normalisedField': u'PutCurrency'
            },
            {
                    u'code': u'2A002',
                    u'message': u'CurrencyPair failed field validation',
                    u'detail': u'CurrencyPair failed field validation',
                    u'normalisedField': u'CurrencyPair'
            }
        ]
        },
        {'dataIndex': 'BaseCurrency_Call_Invalid', 'dataUpdates':
            {'Option Quote Basis': 'PutCurrencyPerCallCurrency',
             'Call Currency': 'ABC'},
            'error_details': [
            {
                    u'code': u'2A002',
                    u'message': u'CallCurrency failed field validation',
                    u'detail': u'CallCurrency failed field validation',
                    u'normalisedField': u'CallCurrency'
            },
            {
                    u'code': u'2A002',
                    u'message': u'BaseCurrency failed field validation',
                    u'detail': u'BaseCurrency failed field validation',
                    u'normalisedField': u'BaseCurrency'
            }
        ]
        },
        {'dataIndex': 'BaseCurrency_Call_Spaces', 'dataUpdates':
            {'Option Quote Basis': 'PutCurrencyPerCallCurrency',
             'Call Currency': '   '},
            'error_details': [
                {
                    u'code': u'2A002',
                    u'message': u'CallCurrency failed field validation',
                    u'detail': u'CallCurrency failed field validation',
                    u'normalisedField': u'CallCurrency'
                },
                {
                    u'code': u'2A002',
                    u'message': u'BaseCurrency failed field validation',
                    u'detail': u'BaseCurrency failed field validation',
                    u'normalisedField': u'BaseCurrency'
                }
        ]
        },
        {'dataIndex': 'BaseCurrency__Put_Invalid', 'dataUpdates':
            {'Option Quote Basis': 'CallCurrencyPerPutCurrency',
             'Put Currency Currency': 'ABC'},
            'error_details': [
                {
                    u'code': u'2A002',
                    u'message': u'CallCurrency failed field validation',
                    u'detail': u'CallCurrency failed field validation',
                    u'normalisedField': u'CallCurrency'
                },
                {
                    u'code': u'2A002',
                    u'message': u'BaseCurrency failed field validation',
                    u'detail': u'BaseCurrency failed field validation',
                    u'normalisedField': u'BaseCurrency'
                }
        ]
        },
        {'dataIndex': 'BaseCurrency__Put_Spaces', 'dataUpdates':
            {'Option Quote Basis': 'CallCurrencyPerPutCurrency',
             'Put Currency Currency': '   '},
            'error_details': [
                {
                    u'code': u'2A002',
                    u'message': u'CallCurrency failed field validation',
                    u'detail': u'CallCurrency failed field validation',
                    u'normalisedField': u'CallCurrency'
                },
                {
                    u'code': u'2A002',
                    u'message': u'BaseCurrency failed field validation',
                    u'detail': u'BaseCurrency failed field validation',
                    u'normalisedField': u'BaseCurrency'
                }
        ]
        },
        {'dataIndex': 'ReferenceCurrency_Put_Invalid',
            'dataUpdates': {'Option Quote Basis': 'PutCurrencyPerCallCurrency',
                            'Put Currency Currency': 'ABC'},
            'error_details': [
                {
                    u'code': u'2A002',
                    u'detail': u'PutCurrency failed field validation',
                    u'message': u'PutCurrency failed field validation',
                    u'normalisedField': u'PutCurrency'
                }, {
                    u'code': u'2A002',
                    u'detail': u'ReferenceCurrency failed field validation',
                    u'message': u'ReferenceCurrency failed field validation',
                    u'normalisedField': u'ReferenceCurrency'
                }
            ]
        },
        {'dataIndex': 'ReferenceCurrency_Put_Spaces',
            'dataUpdates': {'Option Quote Basis': 'PutCurrencyPerCallCurrency',
            'Put Currency Currency': 'ABC'},
            'error_details': [
                {
                    u'code': u'2A002',
                    u'detail': u'PutCurrency failed field validation',
                    u'message': u'PutCurrency failed field validation',
                    u'normalisedField': u'PutCurrency'
                }, {
                    u'code': u'2A002',
                    u'detail': u'ReferenceCurrency failed field validation',
                    u'message': u'ReferenceCurrency failed field validation',
                    u'normalisedField': u'ReferenceCurrency'
                }
            ]
        },
        {'dataIndex': 'ReferenceCurrency_Call_Invalid',
         'dataUpdates': {'Option Quote Basis': 'CallCurrencyPerPutCurrency',
                         'Call Currency': 'ABC'},
         'error_details': [
                {
                    u'code': u'2A002',
                    u'message': u'CallCurrency failed field validation',
                    u'detail': u'CallCurrency failed field validation',
                    u'normalisedField': u'CallCurrency'
                }, {
                    u'code': u'2A002',
                    u'message': u'ReferenceCurrency failed field validation',
                    u'detail': u'ReferenceCurrency failed field validation',
                    u'normalisedField': u'ReferenceCurrency'
                }
            ]
        },
        {'dataIndex': 'ReferenceCurrency_Call_Spaces',
         'dataUpdates': {'Option Quote Basis': 'CallCurrencyPerPutCurrency',
                         'Call Currency': '   '},
         'error_details': [
                {
                    u'code': u'2A002',
                    u'message': u'CallCurrency failed field validation',
                    u'detail': u'CallCurrency failed field validation',
                    u'normalisedField': u'CallCurrency'
                }, {
                    u'code': u'2A002',
                    u'message': u'ReferenceCurrency failed field validation',
                    u'detail': u'ReferenceCurrency failed field validation',
                    u'normalisedField': u'ReferenceCurrency'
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
        response_data = {'Reason Code':      '3A002',
                         'Description':      'Unable to handle the request Trade Event : Trade with ID : {0}'.format(m_id)}
        r1 = self.Get_Error_Response_From_MQ(**response_data)
        if 'error_details' in data_:
            self.Verify_JSON_Error_Details(r1, expected_error=data_['error_details'])
        else:
            raise Exception('Need to populate error details')


@istest
@matching_data
class FieldValidation_FXDigitalOption_CashFields(FunctionalLevelBase):
    fx_trade_data = [
        {'tradeIndex': 'FXDigitalOption_1',
         'tradeFile': os.path.join(base_dir, 'fxdigital', 'py_FXDIGITALOPTION_TRADE_New_A_To_MarkitSERV_Submit_American.xml')},
        {'tradeIndex': 'FXDigitalOption_2',
         'tradeFile': os.path.join(base_dir, 'fxdigital', 'py_FXDIGITALOPTION_TRADE_New_A_To_MarkitSERV_Submit_European.xml')},
    ]

    fields_cashfields = [
        {'dataIndex': 'Currency1_Invalid', 'dataUpdates':
            {'Currency 1': 'ABC'},
            'error_details': [
             {
                    u'code': u'2A002',
                    u'detail': u'Currency1 failed field validation',
                    u'message': u'Currency1 failed field validation',
                    u'normalisedField': u'Currency1'
             }
        ]
        },
        {'dataIndex': 'Currency1_Spaces', 'dataUpdates':
            {'Currency 1': '   '},
            'error_details': [
             {
                    u'code': u'2A002',
                    u'detail': u'Currency1 failed field validation',
                    u'message': u'Currency1 failed field validation',
                    u'normalisedField': u'Currency1'
             }
        ]
        },
        {'dataIndex': 'Currency2_Invalid', 'dataUpdates':
            {'Currency 2': 'ABC'},
            'error_details': [
             {
                    u'code': u'2A002',
                    u'detail': u'Currency2 failed field validation',
                    u'message': u'Currency2 failed field validation',
                    u'normalisedField': u'Currency2'
             }
        ]
        },
        {'dataIndex': 'Currency2_Spaces', 'dataUpdates':
            {'Currency 2': '   '},
            'error_details': [
             {
                    u'code': u'2A002',
                    u'detail': u'Currency2 failed field validation',
                    u'message': u'Currency2 failed field validation',
                    u'normalisedField': u'Currency2'
             }
        ]
        },
        {'dataIndex': 'CashQuoteBasis_Invalid', 'dataUpdates':
            {'Cash QuoteBasis': 'Currency2PerCurrency2'},
            'error_details': [
             {
                    u'code': u'2A002',
                    u'detail': u'CashQuoteBasis failed field validation',
                    u'message': u'CashQuoteBasis failed field validation',
                    u'normalisedField': u'CashQuoteBasis'
             }
        ]
        },
        {'dataIndex': 'CashQuoteBasis_Spaces', 'dataUpdates':
            {'Cash QuoteBasis': '         '},
            'error_details': [
             {
                    u'code': u'2A002',
                    u'detail': u'CashQuoteBasis failed field validation',
                    u'message': u'CashQuoteBasis failed field validation',
                    u'normalisedField': u'CashQuoteBasis'
             }
        ]
        },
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
        response_data = {'Reason Code':      '3A002',
                         'Description':      'Unable to handle the request Trade Event : Trade with ID : {0}'.format(m_id)}
        r1 = self.Get_Error_Response_From_MQ(**response_data)
        if 'error_details' in data_:
            self.Verify_JSON_Error_Details(r1, expected_error=data_['error_details'])
        else:
            raise Exception('Need to populate error details')


@istest
@matching_data
class FieldValidation_FXDigitalOption_OptionsFields(FunctionalLevelBase):
    fx_trade_data = [
        {'tradeIndex': 'FXDigitalOption_1',
         'tradeFile': os.path.join(base_dir, 'fxdigital', 'py_FXDIGITALOPTION_TRADE_New_A_To_MarkitSERV_Submit_American.xml')},
        {'tradeIndex': 'FXDigitalOption_2',
         'tradeFile': os.path.join(base_dir, 'fxdigital', 'py_FXDIGITALOPTION_TRADE_New_A_To_MarkitSERV_Submit_European.xml')},
    ]

    fields_optionsfields = [
        {'dataIndex': 'OptionBuyer_Invalid', 'dataUpdates':
            {'Option Buyer': 'something'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'OptionBuyer failed field validation',
                 u'message': u'OptionBuyer failed field validation',
                  u'normalisedField': u'OptionBuyer'
               }
        ]
        },
        {'dataIndex': 'OptionBuyer_Spaces', 'dataUpdates':
            {'Option Buyer': '                    '},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'OptionBuyer failed field validation',
                 u'message': u'OptionBuyer failed field validation',
                  u'normalisedField': u'OptionBuyer'
               }
        ]
        },
        {'dataIndex': 'OptionSeller_Invalid', 'dataUpdates':
            {'Option Seller': 'something'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'OptionSeller failed field validation',
                 u'message': u'OptionSeller failed field validation',
                  u'normalisedField': u'OptionSeller'
               }
        ]
        },
        {'dataIndex': 'OptionSeller_Spaces', 'dataUpdates':
            {'Option Seller': '                    '},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'OptionSeller failed field validation',
                 u'message': u'OptionSeller failed field validation',
                  u'normalisedField': u'OptionSeller'
               }
        ]
        },
        {'dataIndex': 'CommencementDate_Format', 'dataUpdates':
            {'Commencement Date': '11-04-2016'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'CommencementDate failed field validation',
                  u'message': u'CommencementDate failed field validation',
                  u'normalisedField': u'CommencementDate'
               }
        ]
         },
        {'dataIndex': 'CommencementDate_Year_1', 'dataUpdates':
            {'Commencement Date': '0000-11-04'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'CommencementDate failed field validation',
                  u'message': u'CommencementDate failed field validation',
                  u'normalisedField': u'CommencementDate'
               }
        ]
         },
        {'dataIndex': 'CommencementDate_Year_2', 'dataUpdates':
            {'Commencement Date': '9999-11-04'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'CommencementDate failed field validation',
                  u'message': u'CommencementDate failed field validation',
                  u'normalisedField': u'CommencementDate'
               }
        ]
         },
        {'dataIndex': 'CommencementDate_Month_1', 'dataUpdates':
            {'Commencement Date': '2016-13-04'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'CommencementDate failed field validation',
                  u'message': u'CommencementDate failed field validation',
                  u'normalisedField': u'CommencementDate'
               }
        ]
         },
        {'dataIndex': 'CommencementDate_Month_2', 'dataUpdates':
            {'Commencement Date': '2016-00-04'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'CommencementDate failed field validation',
                  u'message': u'CommencementDate failed field validation',
                  u'normalisedField': u'CommencementDate'
               }
        ]
         },
        {'dataIndex': 'CommencementDate_Day_1', 'dataUpdates':
            {'Commencement Date': '2016-11-32'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'CommencementDate failed field validation',
                  u'message': u'CommencementDate failed field validation',
                  u'normalisedField': u'CommencementDate'
               }
        ]
         },
        {'dataIndex': 'CommencementDate_Day_2', 'dataUpdates':
            {'Commencement Date': '2016-05-00'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'CommencementDate failed field validation',
                  u'message': u'CommencementDate failed field validation',
                  u'normalisedField': u'CommencementDate'
               }
        ]
         },
        {'dataIndex': 'ExpirationDate_Format', 'dataUpdates':
            {'Expiration Date': '04-11-2015'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'ExpirationDate failed field validation',
                  u'message': u'ExpirationDate failed field validation',
                  u'normalisedField': u'ExpirationDate'
               }
        ]
         },
        {'dataIndex': 'ExpirationDate_Year_1', 'dataUpdates':
            {'Expiration Date': '0000-11-04'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'ExpirationDate failed field validation',
                  u'message': u'ExpirationDate failed field validation',
                  u'normalisedField': u'ExpirationDate'
               }
        ]
        },
        {'dataIndex': 'ExpirationDate_Year_2', 'dataUpdates':
            {'Expiration Date': '9999-11-04'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'ExpirationDate failed field validation',
                  u'message': u'ExpirationDate failed field validation',
                  u'normalisedField': u'ExpirationDate'
               }
        ]
        },
        {'dataIndex': 'ExpirationDate_Month_1', 'dataUpdates':
            {'Expiration Date': '2016-13-04'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'ExpirationDate failed field validation',
                  u'message': u'ExpirationDate failed field validation',
                  u'normalisedField': u'ExpirationDate'
               }
        ]
        },
        {'dataIndex': 'ExpirationDate_Month_2', 'dataUpdates':
            {'Expiration Date': '2016-00-04'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'ExpirationDate failed field validation',
                  u'message': u'ExpirationDate failed field validation',
                  u'normalisedField': u'ExpirationDate'
               }
        ]
        },
        {'dataIndex': 'ExpirationDate_Day_1', 'dataUpdates':
            {'Expiration Date': '2016-11-32'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'ExpirationDate failed field validation',
                  u'message': u'ExpirationDate failed field validation',
                  u'normalisedField': u'ExpirationDate'
               }
        ]
        },
        {'dataIndex': 'ExpirationDate_Day_2', 'dataUpdates':
            {'Expiration Date': '2016-11-00'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'ExpirationDate failed field validation',
                  u'message': u'ExpirationDate failed field validation',
                  u'normalisedField': u'ExpirationDate'
               }
        ]
        },
        {'dataIndex': 'ExpirationTime_Format', 'dataUpdates':
            {'Expiration Time': '30;45;17'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'ExpirationTime failed field validation',
                  u'message': u'ExpirationTime failed field validation',
                  u'normalisedField': u'ExpirationTime'
               }
        ]
        },
        {'dataIndex': 'ExpirationTime_Hour', 'dataUpdates':
            {'Expiration Time': '25:45:17'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'ExpirationTime failed field validation',
                  u'message': u'ExpirationTime failed field validation',
                  u'normalisedField': u'ExpirationTime'
               }
        ]
        },
        {'dataIndex': 'ExpirationTime_Minutes', 'dataUpdates':
            {'Expiration Time': '25:61:17'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'ExpirationTime failed field validation',
                  u'message': u'ExpirationTime failed field validation',
                  u'normalisedField': u'ExpirationTime'
               }
        ]
        },
        {'dataIndex': 'ExpirationTime_Seconds', 'dataUpdates':
            {'Expiration Time': '25:06:61'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'ExpirationTime failed field validation',
                  u'message': u'ExpirationTime failed field validation',
                  u'normalisedField': u'ExpirationTime'
               }
        ]
        },
        {'dataIndex': 'ExpirationTimeBusinessCenter_Spaces', 'dataUpdates':
            {'Expiration Time Business Center': '    '},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'ExpirationTimeBusinessCentre failed field validation',
                  u'message': u'ExpirationTimeBusinessCentre failed field validation',
                  u'normalisedField': u'ExpirationTimeBusinessCentre'
               }
        ]
        },
        {'dataIndex': 'ExerciseStyle_Invalid', 'dataUpdates':
            {'Exercise Style': 'Canadian'},      # Depends on trade data
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'ExerciseStyle failed field validation',
                  u'message': u'ExerciseStyle  failed field validation',
                  u'normalisedField': u'ExerciseStyle'
               }
        ]
         },
        {'dataIndex': 'ExerciseStyle_Spaces', 'dataUpdates':
            {'Exercise Style': '        '},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'ExerciseStyle failed field validation',
                  u'message': u'ExerciseStyle  failed field validation',
                  u'normalisedField': u'ExerciseStyle'
               }
            ]
         },
        {'dataIndex': 'AutomaticExercise_Invalid', 'dataUpdates':
            {'Automatic Exercise': 'Inappplicable'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'AutomaticExercise failed field validation',
                  u'message': u'AutomaticExercise failed field validation',
                  u'normalisedField': u'AutomaticExercise'
               }
        ]
        },
        {'dataIndex': 'AutomaticExercise_Spaces', 'dataUpdates':
            {'Automatic Exercise': '       '},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'AutomaticExercise failed field validation',
                  u'message': u'AutomaticExercise failed field validation',
                  u'normalisedField': u'AutomaticExercise'
               }
        ]
        }
    ]

    optionsfields_combinations = DataCombinations(fx_trade_data, fields_optionsfields)

    @istest
    @story(['MCPD-551'])
    @log_per_test
    @timed
    @data(*optionsfields_combinations.combinations)
    def Field_OptionsFields(self, data_):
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
class FieldValidation_FXDigitalOption_DigitalPayout(FunctionalLevelBase):
    fx_trade_data = [
        {'tradeIndex': 'FXDigitalOption_1',
         'tradeFile': os.path.join(base_dir, 'fxdigital', 'py_FXDIGITALOPTION_TRADE_New_A_To_MarkitSERV_Submit_American.xml')},
        {'tradeIndex': 'FXDigitalOption_2',
         'tradeFile': os.path.join(base_dir, 'fxdigital', 'py_FXDIGITALOPTION_TRADE_New_A_To_MarkitSERV_Submit_European.xml')},
    ]

    fields_digitalpayout = [
        {'dataIndex': 'PayoutCurrency_Invalid', 'dataUpdates':
            {'Payout Currency': 'ABC'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'PayoutCurrency failed field validation',
                 u'message': u'PayoutCurrency failed field validation',
                  u'normalisedField': u'PayoutCurrency'
               }
        ]
        },
        {'dataIndex': 'PayoutCurrency_Spaces', 'dataUpdates':
            {'Payout Currency': '   '},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'PayoutCurrency failed field validation',
                 u'message': u'PayoutCurrency failed field validation',
                  u'normalisedField': u'PayoutCurrency'
               }
        ]
        },
        {'dataIndex': 'PayoutAmount_Zeroes', 'dataUpdates':
            {'Payout Amount': '00000000'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'PayoutAmount failed field validation',
                  u'message': u'PayoutAmount failed field validation',
                  u'normalisedField': u'PayoutAmount'
               }
        ]
        },
        {'dataIndex': 'PayoutAmount_Negative', 'dataUpdates':
            {'Payout Amount': '-1123.45'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'PayoutAmount failed field validation',
                  u'message': u'PayoutAmount failed field validation',
                  u'normalisedField': u'PayoutAmount'
               }
        ]
        },
        {'dataIndex': 'PayoutStyle_Invalid', 'dataUpdates':
            {'Payout Style': 'Indeferred'},      # Depends on trade data
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'PayoutStyle failed field validation',
                  u'message': u'PayoutStyle  failed field validation',
                  u'normalisedField': u'PayoutStyle'
               }
        ]
         },
        {'dataIndex': 'PayoutStyle_Spaces', 'dataUpdates':
            {'Payout Style': '        '},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'PayoutStyle failed field validation',
                  u'message': u'PayoutStyle  failed field validation',
                  u'normalisedField': u'PayoutStyle'
               }
            ]
         },
    ]

    digitalpayout_combinations = DataCombinations(fx_trade_data, fields_digitalpayout)

    @istest
    @story(['MCPD-551'])
    @log_per_test
    @timed
    @data(*digitalpayout_combinations.combinations)
    def Field_DigitalPayout(self, data_):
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
class FieldValidation_FXDigitalOption_Premium(FunctionalLevelBase):
    fx_trade_data = [
        {'tradeIndex': 'FXDigitalOption_1',
         'tradeFile': os.path.join(base_dir, 'fxdigital', 'py_FXDIGITALOPTION_TRADE_New_A_To_MarkitSERV_Submit_American.xml')},
        {'tradeIndex': 'FXDigitalOption_2',
         'tradeFile': os.path.join(base_dir, 'fxdigital', 'py_FXDIGITALOPTION_TRADE_New_A_To_MarkitSERV_Submit_European.xml')},
    ]

    fields_premium = [
        {'dataIndex': 'PremiumAmount_Negative', 'dataUpdates':
            {'Premium Amount': '-123456.78'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'PremiumAmount failed field validation',
                  u'message': u'PremiumAmount failed field validation',
                  u'normalisedField': u'PremiumAmount'
               }
            ]
         },
        {'dataIndex': 'PremiumCurrency_Spaces', 'dataUpdates':
            {'Premium Currency': '    '},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'PremiumCurrency failed field validation',
                  u'message': u'PremiumCurrency failed field validation',
                  u'normalisedField': u'PremiumCurrency'
               }
            ]
         },
        {'dataIndex': 'PremiumCurrency_Length', 'dataUpdates':
            {'Premium Currency': 'USSD'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'PremiumCurrency failed field validation',
                  u'message': u'PremiumCurrency failed field validation',
                  u'normalisedField': u'PremiumCurrency'
               }
            ]
         },
        {'dataIndex': 'PremiumPaymentDate_Format', 'dataUpdates':
            {'Premium Payment Date': '12-04-2016'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'PremiumPaymentDate failed field validation',
                  u'message': u'PremiumPaymentDate failed field validation',
                  u'normalisedField': u'PremiumPaymentDate'
               }
            ]
         },
        {'dataIndex': 'PremiumPaymentDate_Year_1', 'dataUpdates':
            {'Premium Payment Date': '0000-01-31'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'PremiumPaymentDate failed field validation',
                  u'message': u'PremiumPaymentDate failed field validation',
                  u'normalisedField': u'PremiumPaymentDate'
               }
            ]
         },
        {'dataIndex': 'PremiumPaymentDate_Year_2', 'dataUpdates':
            {'Premium Payment Date': '9999-01-31'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'PremiumPaymentDate failed field validation',
                  u'message': u'PremiumPaymentDate failed field validation',
                  u'normalisedField': u'PremiumPaymentDate'
               }
            ]
         },
        {'dataIndex': 'PremiumPaymentDate_Month_1', 'dataUpdates':
            {'Premium Payment Date': '2016-13-02'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'PremiumPaymentDate failed field validation',
                  u'message': u'PremiumPaymentDate failed field validation',
                  u'normalisedField': u'PremiumPaymentDate'
               }
            ]
         },
        {'dataIndex': 'PremiumPaymentDate_Month_2', 'dataUpdates':
            {'Premium Payment Date': '2016-00-02'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'PremiumPaymentDate failed field validation',
                  u'message': u'PremiumPaymentDate failed field validation',
                  u'normalisedField': u'PremiumPaymentDate'
               }
            ]
         },
        {'dataIndex': 'PremiumPaymentDate_Day_1', 'dataUpdates':
            {'Premium Payment Date': '2016-05-32'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'PremiumPaymentDate failed field validation',
                  u'message': u'PremiumPaymentDate failed field validation',
                  u'normalisedField': u'PremiumPaymentDate'
               }
            ]
         },
        {'dataIndex': 'PremiumPaymentDate_Day_2', 'dataUpdates':
            {'Premium Payment Date': '2016-05-00'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'PremiumPaymentDate failed field validation',
                  u'message': u'PremiumPaymentDate failed field validation',
                  u'normalisedField': u'PremiumPaymentDate'
               }
            ]
         },
        {'dataIndex': 'PremiumPayer_Invalid_1', 'dataUpdates':
            {'Premium Payer': 'MSERV_PARTYC_03'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'PremiumPayer failed field validation',
                  u'message': u'PremiumPayer failed field validation',
                  u'normalisedField': u'PremiumPayer'
               }
            ]
         },
        {'dataIndex': 'PremiumPayer_Invalid_2', 'dataUpdates':
            {'Premium Payer': 'MSERV_PARTYC_11'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'PremiumPayer failed field validation',
                  u'message': u'PremiumPayer failed field validation',
                  u'normalisedField': u'PremiumPayer'
               }
            ]
         },
        {'dataIndex': 'PremiumPayer_Spaces', 'dataUpdates':
            {'Premium Payer': '           '},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'PremiumPayer failed field validation',
                  u'message': u'PremiumPayer failed field validation',
                  u'normalisedField': u'PremiumPayer'
               }
            ]
         },
        {'dataIndex': 'PremiumReceiver_Invalid_1', 'dataUpdates':
            {'Premium Receiver': 'MSERV_PARTYD_03'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'PremiumReceiver failed field validation',
                  u'message': u'PremiumReceiver failed field validation',
                  u'normalisedField': u'PremiumReceiver'
               }
            ]
         },
        {'dataIndex': 'PremiumReceiver_Invalid_2', 'dataUpdates':
            {'Premium Receiver': 'MSERV_PARTYD_11'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'PremiumReceiver failed field validation',
                  u'message': u'PremiumReceiver failed field validation',
                  u'normalisedField': u'PremiumReceiver'
               }
            ]
         },
        {'dataIndex': 'PremiumReceiver_Spaces', 'dataUpdates':
            {'Premium Receiver': '         '},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'PremiumReceiver failed field validation',
                  u'message': u'PremiumReceiver failed field validation',
                  u'normalisedField': u'PremiumReceiver'
               }
            ]
         },
        {'dataIndex': 'PremiumPaymentDateBusinessCenters_Invalid', 'dataUpdates':
            {'Premium Payment Date Business Center': 'ABCD'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'PremiumPaymentDateBusinessCenters failed field validation',
                  u'message': u'PremiumPaymentDateBusinessCenters failed field validation',
                  u'normalisedField': u'PremiumPaymentDateBusinessCenters'
               }
            ]
         },
        {'dataIndex': 'PremiumPaymentDateBusinessCenters_Spaces', 'dataUpdates':
            {'Premium Payment Date Business Center': '    '},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'PremiumPaymentDateBusinessCenters failed field validation',
                  u'message': u'PremiumPaymentDateBusinessCenters failed field validation',
                  u'normalisedField': u'PremiumPaymentDateBusinessCenters'
               }
            ]
         },
        {'dataIndex': 'PremiumPaymentDateBusinessDayConvention_Invalid', 'dataUpdates':
            {'Premium Payment Date Business Day Convention': 'Something'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'PremiumPaymentDateBusinessDayConvention failed field validation',
                  u'message': u'PremiumPaymentDateBusinessDayConvention failed field validation',
                  u'normalisedField': u'PremiumPaymentDateBusinessDayConvention'
               }
            ]
         },
        {'dataIndex': 'PremiumPaymentDateBusinessDayConvention_Spaces', 'dataUpdates':
            {'Premium Payment Date Business Day Convention': '      '},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'PremiumPaymentDateBusinessDayConvention failed field validation',
                  u'message': u'PremiumPaymentDateBusinessDayConvention failed field validation',
                  u'normalisedField': u'PremiumPaymentDateBusinessDayConvention'
               }
            ]
         },
    ]

    premium_combinations = DataCombinations(fx_trade_data, fields_premium)

    @istest
    @story(['MCPD-551'])
    @log_per_test
    @timed
    @data(*premium_combinations.combinations)
    def Field_Premium(self, data_):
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
class FieldValidation_FXDigitalOption_Barrier1(FunctionalLevelBase):
    fx_trade_data = [
        {'tradeIndex': 'FXDigitalOption_1',
         'tradeFile': os.path.join(base_dir, 'fxdigital', 'py_FXDIGITALOPTION_TRADE_New_A_To_MarkitSERV_Submit_American.xml')},
        {'tradeIndex': 'FXDigitalOption_2',
         'tradeFile': os.path.join(base_dir, 'fxdigital', 'py_FXDIGITALOPTION_TRADE_New_A_To_MarkitSERV_Submit_European.xml')},
    ]

    fields_barrier1 = [
        {'dataIndex': 'Barrier1Type_Invalid', 'dataUpdates':
            {'Barrier 1 Type': 'Knock out'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'Barrier1Type failed field validation',
                  u'message': u'Barrier1Type failed field validation',
                  u'normalisedField': u'Barrier1Type'
               }
            ]
         },
        {'dataIndex': 'Barrier1Type_Spaces', 'dataUpdates':
            {'Barrier 1 Type': '      '},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'Barrier1Type failed field validation',
                  u'message': u'Barrier1Type failed field validation',
                  u'normalisedField': u'Barrier1Type'
               }
            ]
         },
        {'dataIndex': 'Barrier1Level_Zeroes', 'dataUpdates':
            {'Barrier 1 Level': '000000'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'Barrier1Level failed field validation',
                  u'message': u'Barrier1Level failed field validation',
                  u'normalisedField': u'Barrier1Level'
               }
            ]
         },
        {'dataIndex': 'Barrier1Level_Negative', 'dataUpdates':
            {'Barrier 1 Level': '-123456.521'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'Barrier1Level failed field validation',
                  u'message': u'Barrier1Level failed field validation',
                  u'normalisedField': u'Barrier1Level'
               }
            ]
         },
        {'dataIndex': 'Barrier1WindowStartDate_Year_1', 'dataUpdates':
            {'Barrier 1 Window Start Date': '0000-04-30'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'Barrier1WindowStartDate failed field validation',
                  u'message': u'Barrier1WindowStartDate failed field validation',
                  u'normalisedField': u'Barrier1WindowStartDate'
               }
            ]
         },
        {'dataIndex': 'Barrier1WindowStartDate_Year_2', 'dataUpdates':
            {'Barrier 1 Window Start Date': '9999-04-30'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'Barrier1WindowStartDate failed field validation',
                  u'message': u'Barrier1WindowStartDate failed field validation',
                  u'normalisedField': u'Barrier1WindowStartDate'
               }
            ]
         },
        {'dataIndex': 'Barrier1WindowStartDate_Month_1', 'dataUpdates':
            {'Barrier 1 Window Start Date': '2016-00-30'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'Barrier1WindowStartDate failed field validation',
                  u'message': u'Barrier1WindowStartDate failed field validation',
                  u'normalisedField': u'Barrier1WindowStartDate'
               }
            ]
         },
        {'dataIndex': 'Barrier1WindowStartDate_Month_2', 'dataUpdates':
            {'Barrier 1 Window Start Date': '2016-13-30'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'Barrier1WindowStartDate failed field validation',
                  u'message': u'Barrier1WindowStartDate failed field validation',
                  u'normalisedField': u'Barrier1WindowStartDate'
               }
            ]
         },
        {'dataIndex': 'Barrier1WindowStartDate_Day_1', 'dataUpdates':
            {'Barrier 1 Window Start Date': '2016-04-00'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'Barrier1WindowStartDate failed field validation',
                  u'message': u'Barrier1WindowStartDate failed field validation',
                  u'normalisedField': u'Barrier1WindowStartDate'
               }
            ]
         },
        {'dataIndex': 'Barrier1WindowStartDate_Day_2', 'dataUpdates':
            {'Barrier 1 Window Start Date': '2016-04-32'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'Barrier1WindowStartDate failed field validation',
                  u'message': u'Barrier1WindowStartDate failed field validation',
                  u'normalisedField': u'Barrier1WindowStartDate'
               }
            ]
         },
        {'dataIndex': 'Barrier1WindowStartTime_Format', 'dataUpdates':
            {'Barrier 1 Window Start Time': '58:45:15'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'Barrier1WindowStartTime failed field validation',
                  u'message': u'Barrier1WindowStartTime failed field validation',
                  u'normalisedField': u'Barrier1WindowStartTime'
               }
            ]
         },
        {'dataIndex': 'Barrier1WindowStartTime_Hour', 'dataUpdates':
            {'Barrier 1 Window Start Time': '25:42:15'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'Barrier1WindowStartTime failed field validation',
                  u'message': u'Barrier1WindowStartTime failed field validation',
                  u'normalisedField': u'Barrier1WindowStartTime'
               }
            ]
         },
        {'dataIndex': 'Barrier1WindowStartTime_Minute', 'dataUpdates':
            {'Barrier 1 Window Start Time': '17:62:15'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'Barrier1WindowStartTime failed field validation',
                  u'message': u'Barrier1WindowStartTime failed field validation',
                  u'normalisedField': u'Barrier1WindowStartTime'
               }
            ]
         },
        {'dataIndex': 'Barrier1WindowStartTime_Seconds', 'dataUpdates':
            {'Barrier 1 Window Start Time': '17:15:62'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'Barrier1WindowStartTime failed field validation',
                  u'message': u'Barrier1WindowStartTime failed field validation',
                  u'normalisedField': u'Barrier1WindowStartTime'
               }
            ]
         },
        {'dataIndex': 'Barrier1WindowStartTimeBusinessCentre_Invalid', 'dataUpdates':
            {'Barrier 1 Window Start Time Business Centre': 'ABCD'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'Barrier1WindowStartTimeBusinessCentre failed field validation',
                  u'message': u'Barrier1WindowStartTimeBusinessCentre failed field validation',
                  u'normalisedField': u'Barrier1WindowStartTimeBusinessCentre'
               }
            ]
         },
        {'dataIndex': 'Barrier1WindowStartTimeBusinessCentre_Spaces', 'dataUpdates':
            {'Barrier 1 Window Start Time Business Centre': '    '},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'Barrier1WindowStartTimeBusinessCentre failed field validation',
                  u'message': u'Barrier1WindowStartTimeBusinessCentre failed field validation',
                  u'normalisedField': u'Barrier1WindowStartTimeBusinessCentre'
               }
            ]
         },
        {'dataIndex': 'Barrier1WindowEndDate_Format', 'dataUpdates':
            {'Barrier 1 Window End Date': '11-02-2016'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'Barrier1WindowEndDate failed field validation',
                  u'message': u'Barrier1WindowEndDate failed field validation',
                  u'normalisedField': u'Barrier1WindowEndDate'
               }
            ]
         },
        {'dataIndex': 'Barrier1WindowEndDate_Year_1', 'dataUpdates':
            {'Barrier 1 Window End Date': '0000-04-30'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'Barrier1WindowEndDate failed field validation',
                  u'message': u'Barrier1WindowEndDate failed field validation',
                  u'normalisedField': u'Barrier1WindowEndDate'
               }
            ]
         },
        {'dataIndex': 'Barrier1WindowEndDate_Year_2', 'dataUpdates':
            {'Barrier 1 Window End Date': '9999-04-30'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'Barrier1WindowEndDate failed field validation',
                  u'message': u'Barrier1WindowEndDate failed field validation',
                  u'normalisedField': u'Barrier1WindowEndDate'
               }
            ]
         },
        {'dataIndex': 'Barrier1WindowEndDate_Month_1', 'dataUpdates':
            {'Barrier 1 Window End Date': '2016-00-30'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'Barrier1WindowEndDate failed field validation',
                  u'message': u'Barrier1WindowEndDate failed field validation',
                  u'normalisedField': u'Barrier1WindowEndDate'
               }
            ]
         },
        {'dataIndex': 'Barrier1WindowEndDate_Month_2', 'dataUpdates':
            {'Barrier 1 Window End Date': '2016-13-30'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'Barrier1WindowEndDate failed field validation',
                  u'message': u'Barrier1WindowEndDate failed field validation',
                  u'normalisedField': u'Barrier1WindowStartDate'
               }
            ]
         },
        {'dataIndex': 'Barrier1WindowEndDate_Day_1', 'dataUpdates':
            {'Barrier 1 Window End Date': '2016-04-00'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'Barrier1WindowEndDate failed field validation',
                  u'message': u'Barrier1WindowEndDate failed field validation',
                  u'normalisedField': u'Barrier1WindowEndDate'
               }
            ]
         },
        {'dataIndex': 'Barrier1WindowEndDate_Day_2', 'dataUpdates':
            {'Barrier 1 Window End Date': '2016-04-32'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'Barrier1WindowEndDate failed field validation',
                  u'message': u'Barrier1WindowEndDate failed field validation',
                  u'normalisedField': u'Barrier1WindowEndDate'
               }
            ]
         },
        {'dataIndex': 'Barrier1WindowEndTime_Format', 'dataUpdates':
            {'Barrier 1 Window End Time': '58:45:15'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'Barrier1WindowEndTime failed field validation',
                  u'message': u'Barrier1WindowEndTime failed field validation',
                  u'normalisedField': u'Barrier1WindowEndTime'
               }
            ]
         },
        {'dataIndex': 'Barrier1WindowEndTime_Hour', 'dataUpdates':
            {'Barrier 1 Window End Time': '25:42:15'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'Barrier1WindowEndTime failed field validation',
                  u'message': u'Barrier1WindowEndTime failed field validation',
                  u'normalisedField': u'Barrier1WindowEndTime'
               }
            ]
         },
        {'dataIndex': 'Barrier1WindowEndTime_Minute', 'dataUpdates':
            {'Barrier 1 Window End Time': '17:62:15'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'Barrier1WindowEndTime failed field validation',
                  u'message': u'Barrier1WindowEndTime failed field validation',
                  u'normalisedField': u'Barrier1WindowEndTime'
               }
            ]
         },
        {'dataIndex': 'Barrier1WindowEndTime_Seconds', 'dataUpdates':
            {'Barrier 1 Window End Time': '17:15:62'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'Barrier1WindowEndTime failed field validation',
                  u'message': u'Barrier1WindowEndTime failed field validation',
                  u'normalisedField': u'Barrier1WindowEndTime'
               }
            ]
         },
         {'dataIndex': 'Barrier1WindowStartTimeBusinessCentre_Invalid', 'dataUpdates':
            {'Barrier 1 Window End Time Business Centre': 'ABCD'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'Barrier1WindowEndTimeBusinessCentre failed field validation',
                  u'message': u'Barrier1WindowEndTimeBusinessCentre failed field validation',
                  u'normalisedField': u'Barrier1WindowEndTimeBusinessCentre'
               }
            ]
         },
        {'dataIndex': 'Barrier1WindowEndTimeBusinessCentre_Spaces', 'dataUpdates':
            {'Barrier 1 Window End Time Business Centre': '    '},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'Barrier1WindowEndTimeBusinessCentre failed field validation',
                  u'message': u'Barrier1WindowEndTimeBusinessCentre failed field validation',
                  u'normalisedField': u'Barrier1WindowEndTimeBusinessCentre'
               }
            ]
         },
        {'dataIndex': 'Barrier1EventRateSource_Invalid', 'dataUpdates':
            {'Barrier 1 Event Rate Source': 'ABCDEFGHIJ'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'Barrier1EventRateSource failed field validation',
                  u'message': u'Barrier1EventRateSource failed field validation',
                  u'normalisedField': u'Barrier1EventRateSource'
               }
            ]
         },
        {'dataIndex': 'Barrier1EventRateSource_Spaces', 'dataUpdates':
            {'Barrier 1 Event Rate Source': '         '},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'Barrier1EventRateSource failed field validation',
                  u'message': u'Barrier1EventRateSource failed field validation',
                  u'normalisedField': u'Barrier1EventRateSource'
               }
            ]
         }
    ]

    barrier1_combinations = DataCombinations(fx_trade_data, fields_barrier1)

    @istest
    @story(['MCPD-551'])
    @log_per_test
    @timed
    @data(*barrier1_combinations.combinations)
    def Field_Barrier1(self, data_):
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
class FieldValidation_FXDigitalOption_Barrier2(FunctionalLevelBase):
    fx_trade_data = [
        {'tradeIndex': 'FXDigitalOption_1',
         'tradeFile': os.path.join(base_dir, 'fxdigital', 'py_FXDIGITALOPTION_TRADE_New_A_To_MarkitSERV_Submit_American.xml')},
        {'tradeIndex': 'FXDigitalOption_2',
         'tradeFile': os.path.join(base_dir, 'fxdigital', 'py_FXDIGITALOPTION_TRADE_New_A_To_MarkitSERV_Submit_European.xml')},
    ]

    fields_barrier2 = [
        {'dataIndex': 'Barrier2Type_Invalid', 'dataUpdates':
            {'Barrier 2 Type': 'Knock out'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'Barrier2Type failed field validation',
                  u'message': u'Barrier2Type failed field validation',
                  u'normalisedField': u'Barrier2Type'
               }
            ]
         },
        {'dataIndex': 'Barrier2Type_Spaces', 'dataUpdates':
            {'Barrier 2 Type': '      '},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'Barrier2Type failed field validation',
                  u'message': u'Barrier2Type failed field validation',
                  u'normalisedField': u'Barrier2Type'
               }
            ]
         },
        {'dataIndex': 'Barrier2Level_Zeroes', 'dataUpdates':
            {'Barrier 2 Level': '000000'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'Barrier2Level failed field validation',
                  u'message': u'Barrier2Level failed field validation',
                  u'normalisedField': u'Barrier2Level'
               }
            ]
         },
        {'dataIndex': 'Barrier1Leve2_Negative', 'dataUpdates':
            {'Barrier 2 Level': '-123456.521'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'Barrier2Level failed field validation',
                  u'message': u'Barrier2Level failed field validation',
                  u'normalisedField': u'Barrier2Level'
               }
            ]
         },
        {'dataIndex': 'Barrier2WindowStartDate_Format', 'dataUpdates':
            {'Barrier 2 Window Start Date': '11-02-2016'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'Barrier2WindowStartDate failed field validation',
                  u'message': u'Barrier2WindowStartDate failed field validation',
                  u'normalisedField': u'Barrier2WindowStartDate'
               }
            ]
         },
        {'dataIndex': 'Barrier2WindowStartDate_Year_1', 'dataUpdates':
            {'Barrier 2 Window Start Date': '0000-04-30'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'Barrier2WindowStartDate failed field validation',
                  u'message': u'Barrier2WindowStartDate failed field validation',
                  u'normalisedField': u'Barrier2WindowStartDate'
               }
            ]
         },
        {'dataIndex': 'Barrier2WindowStartDate_Year_2', 'dataUpdates':
            {'Barrier 2 Window Start Date': '9999-04-30'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'Barrier2WindowStartDate failed field validation',
                  u'message': u'Barrier2WindowStartDate failed field validation',
                  u'normalisedField': u'Barrier2WindowStartDate'
               }
            ]
         },
        {'dataIndex': 'Barrier2WindowStartDate_Month_1', 'dataUpdates':
            {'Barrier 2 Window Start Date': '2016-00-30'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'Barrier2WindowStartDate failed field validation',
                  u'message': u'Barrier2WindowStartDate failed field validation',
                  u'normalisedField': u'Barrier2WindowStartDate'
               }
            ]
         },
        {'dataIndex': 'Barrier2WindowStartDate_Month_2', 'dataUpdates':
            {'Barrier 2 Window Start Date': '2016-13-30'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'Barrier2WindowStartDate failed field validation',
                  u'message': u'Barrier2WindowStartDate failed field validation',
                  u'normalisedField': u'Barrier2WindowStartDate'
               }
            ]
         },
        {'dataIndex': 'Barrier2WindowStartDate_Day_1', 'dataUpdates':
            {'Barrier 2 Window Start Date': '2016-04-00'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'Barrier2WindowStartDate failed field validation',
                  u'message': u'Barrier2WindowStartDate failed field validation',
                  u'normalisedField': u'Barrier2WindowStartDate'
               }
            ]
         },
        {'dataIndex': 'Barrier2WindowStartDate_Day_2', 'dataUpdates':
            {'Barrier 2 Window Start Date': '2016-04-32'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'Barrier2WindowStartDate failed field validation',
                  u'message': u'Barrier2WindowStartDate failed field validation',
                  u'normalisedField': u'Barrier2WindowStartDate'
               }
            ]
         },
        {'dataIndex': 'Barrier2WindowStartTime_Format', 'dataUpdates':
            {'Barrier 2 Window Start Time': '58:45:15'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'Barrier2WindowStartTime failed field validation',
                  u'message': u'Barrier2WindowStartTime failed field validation',
                  u'normalisedField': u'Barrier2WindowStartTime'
               }
            ]
         },
        {'dataIndex': 'Barrier2WindowStartTime_Hour', 'dataUpdates':
            {'Barrier 2 Window Start Time': '25:42:15'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'Barrier2WindowStartTime failed field validation',
                  u'message': u'Barrier2WindowStartTime failed field validation',
                  u'normalisedField': u'Barrier2WindowStartTime'
               }
            ]
         },
        {'dataIndex': 'Barrier2WindowStartTime_Minute', 'dataUpdates':
            {'Barrier 2 Window Start Time': '17:62:15'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'Barrier2WindowStartTime failed field validation',
                  u'message': u'Barrier2WindowStartTime failed field validation',
                  u'normalisedField': u'Barrier2WindowStartTime'
               }
            ]
         },
        {'dataIndex': 'Barrier2WindowStartTime_Seconds', 'dataUpdates':
            {'Barrier 2 Window Start Time': '17:15:62'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'Barrier2WindowStartTime failed field validation',
                  u'message': u'Barrier2WindowStartTime failed field validation',
                  u'normalisedField': u'Barrier2WindowStartTime'
               }
            ]
         },
        {'dataIndex': 'Barrier2WindowStartTimeBusinessCentre_Invalid', 'dataUpdates':
            {'Barrier 2 Window Start Time Business Centre': 'ABCD'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'Barrier2WindowStartTimeBusinessCentre failed field validation',
                  u'message': u'Barrier2WindowStartTimeBusinessCentre failed field validation',
                  u'normalisedField': u'Barrier2WindowStartTimeBusinessCentre'
               }
            ]
         },
        {'dataIndex': 'Barrier2WindowStartTimeBusinessCentre_Spaces', 'dataUpdates':
            {'Barrier 2 Window Start Time Business Centre': '    '},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'Barrier2WindowStartTimeBusinessCentre failed field validation',
                  u'message': u'Barrier2WindowStartTimeBusinessCentre failed field validation',
                  u'normalisedField': u'Barrier2WindowStartTimeBusinessCentre'
               }
            ]
         },
        {'dataIndex': 'Barrier2WindowEndDate_Format', 'dataUpdates':
            {'Barrier 2 Window End Date': '11-02-2016'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'Barrier2WindowEndDate failed field validation',
                  u'message': u'Barrier2WindowEndDate failed field validation',
                  u'normalisedField': u'Barrier2WindowEndDate'
               }
            ]
         },
        {'dataIndex': 'Barrier2WindowEndDate_Year_1', 'dataUpdates':
            {'Barrier 2 Window End Date': '0000-04-30'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'Barrier2WindowEndDate failed field validation',
                  u'message': u'Barrier2WindowEndDate failed field validation',
                  u'normalisedField': u'Barrier2WindowEndDate'
               }
            ]
         },
        {'dataIndex': 'Barrier2WindowEndDate_Year_2', 'dataUpdates':
            {'Barrier 2 Window End Date': '9999-04-30'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'Barrier2WindowEndDate failed field validation',
                  u'message': u'Barrier2WindowEndDate failed field validation',
                  u'normalisedField': u'Barrier2WindowEndDate'
               }
            ]
         },
        {'dataIndex': 'Barrier2WindowEndDate_Month_1', 'dataUpdates':
            {'Barrier 2 Window End Date': '2016-00-30'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'Barrier2WindowEndDate failed field validation',
                  u'message': u'Barrier2WindowEndDate failed field validation',
                  u'normalisedField': u'Barrier2WindowEndDate'
               }
            ]
         },
        {'dataIndex': 'Barrier2WindowEndDate_Month_2', 'dataUpdates':
            {'Barrier 2 Window End Date': '2016-13-30'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'Barrier2WindowEndDate failed field validation',
                  u'message': u'Barrier2WindowEndDate failed field validation',
                  u'normalisedField': u'Barrier2WindowStartDate'
               }
            ]
         },
        {'dataIndex': 'Barrier2WindowEndDate_Day_1', 'dataUpdates':
            {'Barrier 2 Window End Date': '2016-04-00'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'Barrier2WindowEndDate failed field validation',
                  u'message': u'Barrier2WindowEndDate failed field validation',
                  u'normalisedField': u'Barrier2WindowEndDate'
               }
            ]
         },
        {'dataIndex': 'Barrier2WindowEndDate_Day_2', 'dataUpdates':
            {'Barrier 2 Window End Date': '2016-04-32'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'Barrier2WindowEndDate failed field validation',
                  u'message': u'Barrier2WindowEndDate failed field validation',
                  u'normalisedField': u'Barrier2WindowEndDate'
               }
            ]
         },
        {'dataIndex': 'Barrier2WindowEndTime_Format', 'dataUpdates':
            {'Barrier 2 Window End Time': '58:45:15'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'Barrier2WindowEndTime failed field validation',
                  u'message': u'Barrier2WindowEndTime failed field validation',
                  u'normalisedField': u'Barrier2WindowEndTime'
               }
            ]
         },
        {'dataIndex': 'Barrier2WindowEndTime_Hour', 'dataUpdates':
            {'Barrier 2 Window End Time': '25:42:15'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'Barrier2WindowEndTime failed field validation',
                  u'message': u'Barrier2WindowEndTime failed field validation',
                  u'normalisedField': u'Barrier2WindowEndTime'
               }
            ]
         },
        {'dataIndex': 'Barrier2WindowEndTime_Minute', 'dataUpdates':
            {'Barrier 2 Window End Time': '17:62:15'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'Barrier2WindowEndTime failed field validation',
                  u'message': u'Barrier2WindowEndTime failed field validation',
                  u'normalisedField': u'Barrier2WindowEndTime'
               }
            ]
         },
        {'dataIndex': 'Barrier2WindowEndTime_Seconds', 'dataUpdates':
            {'Barrier 2 Window End Time': '17:15:62'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'Barrier2WindowEndTime failed field validation',
                  u'message': u'Barrier2WindowEndTime failed field validation',
                  u'normalisedField': u'Barrier2WindowEndTime'
               }
            ]
         },
        {'dataIndex': 'Barrier2WindowStartTimeBusinessCentre_Invalid', 'dataUpdates':
            {'Barrier 2 Window End Time Business Centre': 'ABCD'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'Barrier2WindowEndTimeBusinessCentre failed field validation',
                  u'message': u'Barrier2WindowEndTimeBusinessCentre failed field validation',
                  u'normalisedField': u'Barrier2WindowEndTimeBusinessCentre'
               }
            ]
         },
        {'dataIndex': 'Barrier2WindowEndTimeBusinessCentre_Spaces', 'dataUpdates':
            {'Barrier 2 Window End Time Business Centre': '    '},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'Barrier2WindowEndTimeBusinessCentre failed field validation',
                  u'message': u'Barrier2WindowEndTimeBusinessCentre failed field validation',
                  u'normalisedField': u'Barrier2WindowEndTimeBusinessCentre'
               }
            ]
         },
        {'dataIndex': 'Barrier2EventRateSource_Invalid', 'dataUpdates':
            {'Barrier 2 Event Rate Source': 'ABCDEFGHIJ'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'Barrier2EventRateSource failed field validation',
                  u'message': u'Barrier2EventRateSource failed field validation',
                  u'normalisedField': u'Barrier2EventRateSource'
               }
            ]
         },
        {'dataIndex': 'Barrier2EventRateSource_Spaces', 'dataUpdates':
            {'Barrier 2 Event Rate Source': '         '},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'Barrier2EventRateSource failed field validation',
                  u'message': u'Barrier2EventRateSource failed field validation',
                  u'normalisedField': u'Barrier2EventRateSource'
               }
            ]
         }
    ]

    barrier2_combinations = DataCombinations(fx_trade_data, fields_barrier2)

    @istest
    @story(['MCPD-551'])
    @log_per_test
    @timed
    @data(*barrier2_combinations.combinations)
    def Field_Barrier2(self, data_):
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
class FieldValidation_FXDigitalOption_LegalConfirmations(FunctionalLevelBase):
    fx_trade_data = [
        {'tradeIndex': 'FXDigitalOption_1',
         'tradeFile': os.path.join(base_dir, 'fxdigital', 'py_FXDIGITALOPTION_TRADE_New_A_To_MarkitSERV_Submit_American.xml')},
        {'tradeIndex': 'FXDigitalOption_2',
         'tradeFile': os.path.join(base_dir, 'fxdigital', 'py_FXDIGITALOPTION_TRADE_New_A_To_MarkitSERV_Submit_European.xml')},
    ]

    fields_legalconfirmations = [
        {'dataIndex': 'MasterAgreementDate_Format', 'dataUpdates':
            {'Master Agreement Date': '12-04-2016'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'MasterAgreementDate failed field validation',
                  u'message': u'MasterAgreementDate failed field validation',
                  u'normalisedField': u'MasterAgreementDate'
               }
            ]
         },
        {'dataIndex': 'MasterAgreementDate_Year_1', 'dataUpdates':
            {'Master Agreement Date': '0000-01-31'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'MasterAgreementDate failed field validation',
                  u'message': u'MasterAgreementDate failed field validation',
                  u'normalisedField': u'MasterAgreementDate'
               }
            ]
         },
        {'dataIndex': 'MasterAgreementDate_Year_2', 'dataUpdates':
            {'Master Agreement Date': '9999-01-31'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'MasterAgreementDate failed field validation',
                  u'message': u'MasterAgreementDate failed field validation',
                  u'normalisedField': u'MasterAgreementDate'
               }
            ]
         },
        {'dataIndex': 'MasterAgreementDate_Month_1', 'dataUpdates':
            {'Master Agreement Date': '2016-13-02'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'MasterAgreementDate failed field validation',
                  u'message': u'MasterAgreementDate failed field validation',
                  u'normalisedField': u'MasterAgreementDate'
               }
            ]
         },
        {'dataIndex': 'MasterAgreementDate_Month_2', 'dataUpdates':
            {'Master Agreement Date': '2016-00-02'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'MasterAgreementDate failed field validation',
                  u'message': u'MasterAgreementDate failed field validation',
                  u'normalisedField': u'MasterAgreementDate'
               }
            ]
         },
        {'dataIndex': 'MasterAgreementDate_Day_1', 'dataUpdates':
            {'Master Agreement Date': '2016-05-32'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'MasterAgreementDate failed field validation',
                  u'message': u'MasterAgreementDate failed field validation',
                  u'normalisedField': u'MasterAgreementDate'
               }
            ]
         },
        {'dataIndex': 'MasterAgreementDate_Day_2', 'dataUpdates':
            {'Master Agreement Date': '2016-05-00'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'MasterAgreementDate failed field validation',
                  u'message': u'MasterAgreementDate failed field validation',
                  u'normalisedField': u'MasterAgreementDate'
               }
            ]
         },
        {'dataIndex': 'MasterAgreementType_Invalid', 'dataUpdates':
            {'Master Agreement Type': 'ABCDE'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'MasterAgreementType failed field validation',
                  u'message': u'MasterAgreementType failed field validation',
                  u'normalisedField': u'MasterAgreementType'
               }
            ]
         },
        {'dataIndex': 'MasterAgreementType_Spaces', 'dataUpdates':
            {'Master Agreement Type': '        '},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'MasterAgreementType failed field validation',
                  u'message': u'MasterAgreementType failed field validation',
                  u'normalisedField': u'MasterAgreementType'
               }
            ]
         },
        {'dataIndex': 'MasterAgreementVersion_Invalid', 'dataUpdates':
            {'Master Agreement Version': '1993'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'MasterAgreementVersion failed field validation',
                  u'message': u'MasterAgreementVersion failed field validation',
                  u'normalisedField': u'MasterAgreementVersion'
               }
            ]
         },
        {'dataIndex': 'MasterAgreementVersion_Spaces', 'dataUpdates':
            {'Master Agreement Version': '    '},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'MasterAgreementVersion failed field validation',
                  u'message': u'MasterAgreementVersion failed field validation',
                  u'normalisedField': u'MasterAgreementVersion'
               }
            ]
         },
        {'dataIndex': 'ContractualDefinitions_Invalid', 'dataUpdates':
            {'Contractual Definitions': 'ABCD'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'ContractualDefinitions failed field validation',
                  u'message': u'ContractualDefinitions failed field validation',
                  u'normalisedField': u'ContractualDefinitions'
               }
            ]
         },
        {'dataIndex': 'ContractualDefinitions_Spaces', 'dataUpdates':
            {'Contractual Definitions': '    '},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'ContractualDefinitions failed field validation',
                  u'message': u'ContractualDefinitions failed field validation',
                  u'normalisedField': u'ContractualDefinitions'
               }
            ]
         },
        {'dataIndex': 'CalculationAgent_Invalid', 'dataUpdates':
            {'Calculation Agent': 'Something'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'CalculationAgent failed field validation',
                  u'message': u'CalculationAgent failed field validation',
                  u'normalisedField': u'CalculationAgent'
               }
            ]
         },
        {'dataIndex': 'CalculationAgent_Spaces', 'dataUpdates':
            {'Calculation Agent': '      '},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'CalculationAgent failed field validation',
                  u'message': u'CalculationAgent failed field validation',
                  u'normalisedField': u'CalculationAgent'
               }
            ]
         },
    ]

    legalconfirmations_combinations = DataCombinations(fx_trade_data, fields_legalconfirmations)

    @istest
    @story(['MCPD-551'])
    @log_per_test
    @timed
    @data(*legalconfirmations_combinations.combinations)
    def Field_legalconfirmations(self, data_):
        """
        Updates legal confirmations matching fields with invalid data and validates the error message.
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