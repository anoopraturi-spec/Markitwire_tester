"""
Field Format and Length Validation Tests specific for FXCash asset class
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
        {'dataIndex': 'CurrencyPair_1_Invalid', 'dataUpdates':  # No Response
            {'Quote Basis': 'Currency1PerCurrency2',
             'Currency 1': 'ABC',
             'Currency 2': 'DEF'},
            'error_details': [
            {
                    u'code': u'2A002',
                    u'message': u'Currency1 failed field validation',
                    u'detail': u'Currency1 failed field validation',
                    u'normalisedField': u'Currency1'
            },
            {
                    u'code': u'2A002',
                    u'message': u'Currency2 failed field validation',
                    u'detail': u'Currency2 failed field validation',
                    u'normalisedField': u'Currency2'
            },
            {
                    u'code': u'2A002',
                    u'message': u'CurrencyPair failed field validation',
                    u'detail': u'CurrencyPair failed field validation',
                    u'normalisedField': u'CurrencyPair'
            }
        ]
        },
        {'dataIndex': 'CurrencyPair_2_Invalid', 'dataUpdates':  # No Response
            {'Quote Basis': 'Currency2PerCurrency1',
             'Currency 1': 'ABC',
             'Currency 2': 'DEF'},
            'error_details': [
            {
                    u'code': u'2A002',
                    u'message': u'Currency1 failed field validation',
                    u'detail': u'Currency1 failed field validation',
                    u'normalisedField': u'Currency1'
            },
            {
                    u'code': u'2A002',
                    u'message': u'Currency2 failed field validation',
                    u'detail': u'Currency2 failed field validation',
                    u'normalisedField': u'Currency2'
            },
            {
                    u'code': u'2A002',
                    u'message': u'CurrencyPair failed field validation',
                    u'detail': u'CurrencyPair failed field validation',
                    u'normalisedField': u'CurrencyPair'
            }
        ]
        },
        {'dataIndex': 'BaseCurrency_2_Invalid', 'dataUpdates':  # No Response
            {'Quote Basis': 'Currency1PerCurrency2',
             'Currency 2': 'ABC'},
            'error_details': [
            {
                    u'code': u'2A002',
                    u'message': u'Currency2 failed field validation',
                    u'detail': u'Currency2 failed field validation',
                    u'normalisedField': u'Currency2'
            },
            {
                    u'code': u'2A002',
                    u'message': u'BaseCurrency failed field validation',
                    u'detail': u'BaseCurrency failed field validation',
                    u'normalisedField': u'BaseCurrency'
            }
        ]
        },
        {'dataIndex': 'BaseCurrency_2_Spaces', 'dataUpdates':   # No Response
            {'Quote Basis': 'Currency1PerCurrency2',
             'Currency 2': '   '},
            'error_details': [
            {
                    u'code': u'2A002',
                    u'message': u'Currency2 failed field validation',
                    u'detail': u'Currency2 failed field validation',
                    u'normalisedField': u'Currency2'
            },
            {
                    u'code': u'2A002',
                    u'message': u'BaseCurrency failed field validation',
                    u'detail': u'BaseCurrency failed field validation',
                    u'normalisedField': u'BaseCurrency'
            }
        ]
        },
        {'dataIndex': 'BaseCurrency_1_Invalid', 'dataUpdates':  # No Response
            {'Quote Basis': 'Currency2PerCurrency1',
             'Currency 1': 'ABC'},
            'error_details': [
                {
                    u'code': u'2A002',
                    u'message': u'Currency1 failed field validation',
                    u'detail': u'Currency1 failed field validation',
                    u'normalisedField': u'Currency1'
                },
                {
                    u'code': u'2A002',
                    u'message': u'BaseCurrency failed field validation',
                    u'detail': u'BaseCurrency failed field validation',
                    u'normalisedField': u'BaseCurrency'
                }
        ]
        },
        {'dataIndex': 'BaseCurrency__1_Spaces', 'dataUpdates':  # No Response
            {'Quote Basis': 'Currency2PerCurrency1',
             'Currency 1': '   '},
            'error_details': [
                {
                    u'code': u'2A002',
                    u'message': u'Currency1 failed field validation',
                    u'detail': u'Currency1 failed field validation',
                    u'normalisedField': u'Currency1'
                },
                {
                    u'code': u'2A002',
                    u'message': u'BaseCurrency failed field validation',
                    u'detail': u'BaseCurrency failed field validation',
                    u'normalisedField': u'BaseCurrency'
                }
        ]
        },
        {'dataIndex': 'BaseCurrencyAmount_2_Zero', 'dataUpdates':   # No Response
            {'Quote Basis': 'Currency1PerCurrency2',
             'Currency 2 Amount': '0000'},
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
        {'dataIndex': 'BaseCurrencyAmount_1_Zero', 'dataUpdates':   # No Response
            {'Quote Basis': 'Currency2PerCurrency1',
             'Currency 1 Amount': '0000'},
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
        {'dataIndex': 'ReferenceCurrency_1_Invalid',    # No Response
            'dataUpdates': {'Quote Basis': 'Currency1PerCurrency2',
                            'Currency 1': 'ABC'},
            'error_details': [
                {
                    u'code': u'2A002',
                    u'detail': u'Currency1 failed field validation',
                    u'message': u'Currency1 failed field validation',
                    u'normalisedField': u'Currency1'
                }, {
                    u'code': u'2A002',
                    u'detail': u'ReferenceCurrency failed field validation',
                    u'message': u'ReferenceCurrency failed field validation',
                    u'normalisedField': u'ReferenceCurrency'
                }
            ]
        },
        {'dataIndex': 'ReferenceCurrency_1_Spaces',     # No Response
            'dataUpdates': {'Quote Basis': 'Currency1PerCurrency2',
                            'Currency 1': '   '},
            'error_details': [
                {
                    u'code': u'2A002',
                    u'detail': u'Currency1 failed field validation',
                    u'message': u'Currency1 failed field validation',
                    u'normalisedField': u'Currency1'
                }, {
                    u'code': u'2A002',
                    u'detail': u'ReferenceCurrency failed field validation',
                    u'message': u'ReferenceCurrency failed field validation',
                    u'normalisedField': u'ReferenceCurrency'
                }
            ]
        },
        {'dataIndex': 'ReferenceCurrency_2_Invalid', 'dataUpdates': # No Response
            {'Quote Basis': 'Currency2PerCurrency1',
             'Currency 2': 'ABC'},
         'error_details': [
                {
                    u'code': u'2A002',
                    u'detail': u'Currency2 failed field validation',
                    u'message': u'Currency2 failed field validation',
                    u'normalisedField': u'Currency2'
                }, {
                    u'code': u'2A002',
                    u'detail': u'ReferenceCurrency failed field validation',
                    u'message': u'ReferenceCurrency failed field validation',
                    u'normalisedField': u'ReferenceCurrency'
                }
            ]
        },
        {'dataIndex': 'ReferenceCurrency_2_Spaces', # No Response
            'dataUpdates': {'Quote Basis': 'Currency1PerCurrency2',
                            'Currency 2': '   '},
            'error_details': [
                {
                    u'code': u'2A002',
                    u'detail': u'Currency2 failed field validation',
                    u'message': u'Currency2 failed field validation',
                    u'normalisedField': u'Currency2'
                }, {
                    u'code': u'2A002',
                    u'detail': u'ReferenceCurrency failed field validation',
                    u'message': u'ReferenceCurrency failed field validation',
                    u'normalisedField': u'ReferenceCurrency'
                }
            ]
         },
         {'dataIndex': 'ReferenceCurrencyAmount_1_Zero', 'dataUpdates': # No Response
            {'Quote Basis': 'Currency1PerCurrency2',
             'Currency 1 Amount': '0000'},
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
        {'dataIndex': 'ReferenceCurrencyAmount_2_Zero', 'dataUpdates':  # No Response
            {'Quote Basis': 'Currency2PerCurrency1',
             'Currency 2 Amount': '000'},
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
         {'dataIndex': 'Rate_Zeroes', 'dataUpdates': # No Response
             {'Rate': '000000'},
          'error_details': [
                {
                   u'code': u'2A002',
                   u'detail': u'Rate failed field validation',
                   u'message': u'Rate failed field validation',
                   u'normalisedField': u'Rate'
                }
             ]
          },
         {'dataIndex': 'Rate_Negative', 'dataUpdates':   # No Response
             {'Rate': '-123.015'},
          'error_details': [
                {
                   u'code': u'2A002',
                   u'detail': u'Rate failed field validation',
                   u'message': u'Rate failed field validation',
                   u'normalisedField': u'Rate'
                }
             ]
          },
        {'dataIndex': 'Currency1_Invalid', 'dataUpdates':   # No Response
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
        {'dataIndex': 'Currency1_Spaces', 'dataUpdates':    # No Response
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
        {'dataIndex': 'Currency1Amount_Zeroes', 'dataUpdates':  # No Response
            {'Currency 1 Amount': '00000'},
         'error_details': [
               {
                  u'code': u'2A002',
                  u'detail': u'Currency1Amount failed field validation',
                  u'message': u'Currency1Amount failed field validation',
                  u'normalisedField': u'Currency1Amount'
               }
            ]
         },
         {'dataIndex': 'Currency2_Invalid', 'dataUpdates':   # No Response
             {'Currency 2': 'ABC'},
          'error_details': [
                {
                   u'code': u'2A002',
                   u'detail': u'Currency1 failed field validation',
                   u'message': u'Currency1 failed field validation',
                   u'normalisedField': u'Currency1'
                }
             ]
          },
         {'dataIndex': 'Currency2_Spaces', 'dataUpdates':   # No Response
             {'Currency 2': ''},
          'error_details': [
                {
                   u'code': u'2A002',
                   u'detail': u'Currency1 failed field validation',
                   u'message': u'Currency1 failed field validation',
                   u'normalisedField': u'Currency1'
                }
             ]
          },
         {'dataIndex': 'Currency2Amount_Zeroes', 'dataUpdates':  # No Response
             {'Currency 2 Amount': '00000'},
          'error_details': [
                {
                   u'code': u'2A002',
                   u'detail': u'Currency2Amount failed field validation',
                   u'message': u'Currency2Amount failed field validation',
                   u'normalisedField': u'Currency2Amount'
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
        response_data = {'Reason Code':      '3A002',
                         'Description':      'Unable to handle the request Trade Event : Trade with ID : {0}'.format(m_id)}
        r1 = self.Get_Error_Response_From_MQ(**response_data)
        if 'error_details' in data_:
            self.Verify_JSON_Error_Details(r1, expected_error=data_['error_details'])
        else:
            raise Exception('Need to populate error details')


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