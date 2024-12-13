"""
Field Format and Length Validation Tests specific for Fx pte Termination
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
class Termination_FieldValidation_Fx_CommonFields(FunctionalLevelBase):
    fx_trade_data = [
        {'tradeIndex': 'FXDigitalOption_1',
         'tradeFile': os.path.join(base_dir, 'fxdigital', 'py_FXDIGITALOPTION_TRADE_New_A_To_MarkitSERV_Submit_American.xml')},
        {'tradeIndex': 'FXDigitalOption_2',
         'tradeFile': os.path.join(base_dir, 'fxdigital', 'py_FXDIGITALOPTION_TRADE_New_A_To_MarkitSERV_Submit_European.xml')},
    ]

    fields_commonfields = [
        {'dataIndex': 'TransactionType_Invalid', 'dataUpdates':
            {'Transaction Type': 'InvalidData'},
            'error_details': [
             {
                   #[TODO : add error code and details]
                   # u'code': u'2A002',
                   # u'detail': u'TransactionType failed field validation',
                   # u'message': u'TransactionType failed field validation',
                   # u'normalisedField': u'TransactionType'
             }
        ]
        },
        {'dataIndex': 'TransactionType_Spaces', 'dataUpdates':
            {'Transaction Type': '       '},
            'error_details': [
             {
                    #[TODO : add error code and details]
                    # u'code': u'2A002',
                    # u'detail': u'TransactionType failed field validation',
                    # u'message': u'TransactionType failed field validation',
                    # u'normalisedField': u'TransactionType'
             }

        ]
        }
    ]


    commonfields_combinations = DataCombinations(fx_trade_data, fields_commonfields)

    @istest
    @story(['MCPD-559'])
    @epic (['MCPD-556'])
    @system_type('Matching')
    @system_workflow('Matching')
    @log_per_test
    @timed
    @data(*commonfields_combinations.combinations)
    def Field_CommonFields(self, data_):
        """
        Updates specific matching fields with invalid data and validates the error message.
        """
        self.log.info('Step 1: Applying data update to trade and submitting cancellation on a confirmed Fx trade via MQ')
        #[TODO : ]
        self.log.info('Expected Result: Error Message outputted')
        #[TODO : ]

@istest
@matching_data
class Termination_FieldValidation_Fx_PTEEconomics(FunctionalLevelBase):
    fx_trade_data = [
        {'tradeIndex': 'FXDigitalOption_1',
         'tradeFile': os.path.join(base_dir, 'fxdigital', 'py_FXDIGITALOPTION_TRADE_New_A_To_MarkitSERV_Submit_American.xml')},
        {'tradeIndex': 'FXDigitalOption_2',
         'tradeFile': os.path.join(base_dir, 'fxdigital', 'py_FXDIGITALOPTION_TRADE_New_A_To_MarkitSERV_Submit_European.xml')},
    ]

    fields_pteeconomics = [
        {'dataIndex': 'EffectiveDate_Format', 'dataUpdates':
            {'Effective Date': '11-04-2016'},
            'error_details': [
            {
                    #[TODO : add error code and details]
                    # u'code': u'2A002',
                    # u'detail': u'Effectivedate failed field validation',
                    # u'message': u'Effectivedate failed field validation',
                    # u'normalisedField': u'Effectivedate'
            }
        ]
        },
        {'dataIndex': 'EffectiveDate_Year_1', 'dataUpdates':
            {'Effective Date': '0000-04-11'},
            'error_details': [
             {
                    #[TODO : add error code and details]
                    # u'code': u'2A002',
                    # u'detail': u'Effectivedate failed field validation',
                    # u'message': u'Effectivedate failed field validation',
                    # u'normalisedField': u'Effectivedate'
             }
        ]
        },
        {'dataIndex': 'EffectiveDate_Year_2', 'dataUpdates':
            {'Effective Date': '9999-04-11'},
            'error_details': [
             {
                    #[TODO : add error code and details]
                    # u'code': u'2A002',
                    # u'detail': u'Effectivedate failed field validation',
                    # u'message': u'Effectivedate failed field validation',
                    # u'normalisedField': u'Effectivedate'
             }
        ]
        },
        {'dataIndex': 'EffectiveDate_Month_1', 'dataUpdates':
            {'Effective Date': '2016-13-11'},
            'error_details': [
            {
                    #[TODO : add error code and details]
                    # u'code': u'2A002',
                    # u'detail': u'Effectivedate failed field validation',
                    # u'message': u'Effectivedate failed field validation',
                    # u'normalisedField': u'Effectivedate'
            }
        ]
        },
        {'dataIndex': 'EffectiveDate_Month_2', 'dataUpdates':
            {'Effective Date': '2016-00-11'},
            'error_details': [
            {
                    #[TODO : add error code and details]
                    # u'code': u'2A002',
                    # u'detail': u'Effectivedate failed field validation',
                    # u'message': u'Effectivedate failed field validation',
                    # u'normalisedField': u'Effectivedate'
            }
        ]
        },
        {'dataIndex': 'EffectiveDate_Day_1', 'dataUpdates':
            {'Effective Date': '2016-12-32'},
            'error_details': [
            {
                    #[TODO : add error code and details]
                    # u'code': u'2A002',
                    # u'detail': u'Effectivedate failed field validation',
                    # u'message': u'Effectivedate failed field validation',
                    # u'normalisedField': u'Effectivedate'
            }
        ]
        },
        {'dataIndex': 'EffectiveDate_Day_2', 'dataUpdates':
            {'Effective Date': '2016-12-00'},
            'error_details': [
            {
                    #[TODO : add error code and details]
                    # u'code': u'2A002',
                    # u'detail': u'Effectivedate failed field validation',
                    # u'message': u'Effectivedate failed field validation',
                    # u'normalisedField': u'Effectivedate'
            }
        ]
        },

        {'dataIndex': 'TransactionDate_Format', 'dataUpdates':
            {'Transaction Date': '11-04-2016'},
            'error_details': [
            {
                    #[TODO : add error code and details]
                    # u'code': u'2A002',
                    # u'detail': u'Transactiondate failed field validation',
                    # u'message': u'Transaction failed field validation',
                    # u'normalisedField': u'Transactiondate'
            }
        ]
        },
        {'dataIndex': 'TransactionDate_Year_1', 'dataUpdates':
            {'Transaction Date': '0000-04-11'},
            'error_details': [
             {
                    #[TODO : add error code and details]
                    # u'code': u'2A002',
                    # u'detail': u'Transactiondate failed field validation',
                    # u'message': u'Transactiondate failed field validation',
                    # u'normalisedField': u'Transactiondate'
             }
        ]
        },
        {'dataIndex': 'TransactionDate_Year_2', 'dataUpdates':
            {'Transaction Date': '9999-04-11'},
            'error_details': [
             {
                    #[TODO : add error code and details]
                    # u'code': u'2A002',
                    # u'detail': u'Transactiondate failed field validation',
                    # u'message': u'Transactiondate failed field validation',
                    # u'normalisedField': u'Transactiondate'
             }
        ]
        },
        {'dataIndex': 'EffectiveDate_Month_1', 'dataUpdates':
            {'Effective Date': '2016-13-11'},
            'error_details': [
            {
                    #[TODO : add error code and details]
                    # u'code': u'2A002',
                    # u'detail': u'Transactiondate failed field validation',
                    # u'message': u'Transactiondate failed field validation',
                    # u'normalisedField': u'Transactiondate'
            }
        ]
        },
        {'dataIndex': 'Transaction_Month_2', 'dataUpdates':
            {'Transaction Date': '2016-00-11'},
            'error_details': [
            {
                    #[TODO : add error code and details]
                    # u'code': u'2A002',
                    # u'detail': u'Transactiondate failed field validation',
                    # u'message': u'Transactiondate failed field validation',
                    # u'normalisedField': u'Transactiondate'
            }
        ]
        },
        {'dataIndex': 'TransactionDate_Day_1', 'dataUpdates':
            {'Transaction Date': '2016-12-32'},
            'error_details': [
            {
                    #[TODO : add error code and details]
                    # u'code': u'2A002',
                    # u'detail': u'Transactiondate failed field validation',
                    # u'message': u'Transactiondate failed field validation',
                    # u'normalisedField': u'Transactiondate'
            }
        ]
        },
        {'dataIndex': 'TransactionDate_Day_2', 'dataUpdates':
            {'Transaction Date': '2016-12-00'},
            'error_details': [
            {
                    #[TODO : add error code and details]
                    # u'code': u'2A002',
                    # u'detail': u'Transactiondate failed field validation',
                    # u'message': u'Transactiondate failed field validation',
                    # u'normalisedField': u'Transactiondate'
            }
        ]
        },

        {'dataIndex': 'AffectedPayoutCurrency_Invalid', 'dataUpdates':
            {'Affected Payout Currency_1': 'ABC'},
         'error_details': [
               {
                  #[TODO : add error code and details]
                  # u'code': u'2A002',
                  # u'detail': u'PayoutCurrency failed field validation',
                  # u'message': u'PayoutCurrency failed field validation',
                  # u'normalisedField': u'PayoutCurrency'
               }
        ]
        },

        {'dataIndex': 'AffectedPayoutCurrency_Spaces', 'dataUpdates':
            {'Affected Payout Currency_1': '   '},
         'error_details': [
               {
                   #[TODO : add error code and details]
                   # u'code': u'2A002',
                   # u'detail': u'PayoutCurrency failed field validation',
                   # u'message': u'PayoutCurrency failed field validation',
                   # u'normalisedField': u'PayoutCurrency'
               }
        ]
        },
        {'dataIndex': 'AffectedPayoutAmount_Zeroes', 'dataUpdates':
            {'Affected Payout Amount_1': '00000000'},
         'error_details': [
               {
                   #[TODO : add error code and details]
                   # u'code': u'2A002',
                   # u'detail': u'PayoutAmount failed field validation',
                   # u'message': u'PayoutAmount failed field validation',
                   # u'normalisedField': u'PayoutAmount'
               }
        ]
        },
        {'dataIndex': 'AffectedPayoutAmount_Negative', 'dataUpdates':
            {'Affected Payout Amount_1': '-1123.45'},
         'error_details': [
               {
                   #[TODO : add error code and details]
                   # u'code': u'2A002',
                   # u'detail': u'PayoutAmount failed field validation',
                   # u'message': u'PayoutAmount failed field validation',
                   # u'normalisedField': u'PayoutAmount'
               }
        ]
        },

        {'dataIndex': 'AffectedPayoutCurrency_Invalid', 'dataUpdates':
            {'Affected Payout Currency_2': 'ABC'},
         'error_details': [
               {
                  #[TODO : add error code and details]
                  # u'code': u'2A002',
                  # u'detail': u'PayoutCurrency failed field validation',
                  # u'message': u'PayoutCurrency failed field validation',
                  # u'normalisedField': u'PayoutCurrency'
               }
        ]
        },
        {'dataIndex': 'AffectedPayoutCurrency_Spaces', 'dataUpdates':
            {'Affected Payout Currency_2': '   '},
         'error_details': [
               {
                   #[TODO : add error code and details]
                   # u'code': u'2A002',
                   # u'detail': u'PayoutCurrency failed field validation',
                   # u'message': u'PayoutCurrency failed field validation',
                   # u'normalisedField': u'PayoutCurrency'
               }
        ]
        },
        {'dataIndex': 'AffectedPayoutAmount_Zeroes', 'dataUpdates':
            {'Affected Payout Amount_2': '00000000'},
         'error_details': [
               {
                   #[TODO : add error code and details]
                   # u'code': u'2A002',
                   # u'detail': u'PayoutAmount failed field validation',
                   # u'message': u'PayoutAmount failed field validation',
                   # u'normalisedField': u'PayoutAmount'
               }
        ]
        },
        {'dataIndex': 'AffectedPayoutAmount_Negative', 'dataUpdates':
            {'Affected Payout Amount_2': '-1123.45'},
         'error_details': [
               {
                   #[TODO : add error code and details]
                   # u'code': u'2A002',
                   # u'detail': u'PayoutAmount failed field validation',
                   # u'message': u'PayoutAmount failed field validation',
                   # u'normalisedField': u'PayoutAmount'
               }
        ]
        },

         {'dataIndex': 'OutstandingPayoutCurrency_Spaces', 'dataUpdates':
            {'Outstanding Payout Currency_1': '   '},
         'error_details': [
               {
                   #[TODO : add error code and details]
                   # u'code': u'2A002',
                   # u'detail': u'PayoutCurrency failed field validation',
                   # u'message': u'PayoutCurrency failed field validation',
                   # u'normalisedField': u'PayoutCurrency'
               }
        ]
        },
        {'dataIndex': 'OutstandingPayoutAmount_Zeroes', 'dataUpdates':
            {'Outstanding Payout Amount_1': '00000000'},
         'error_details': [
               {
                   #[TODO : add error code and details]
                   # u'code': u'2A002',
                   # u'detail': u'PayoutAmount failed field validation',
                   # u'message': u'PayoutAmount failed field validation',
                   # u'normalisedField': u'PayoutAmount'
               }
        ]
        },
        {'dataIndex': 'OutstandingPayoutAmount_Negative', 'dataUpdates':
            {'Outstanding Payout Amount_1': '-1123.45'},
         'error_details': [
               {
                   #[TODO : add error code and details]
                   # u'code': u'2A002',
                   # u'detail': u'PayoutAmount failed field validation',
                   # u'message': u'PayoutAmount failed field validation',
                   # u'normalisedField': u'PayoutAmount'
               }
        ]
        },

        {'dataIndex': 'OutstandingPayoutCurrency_Invalid', 'dataUpdates':
            {'Outstanding Payout Currency_2': 'ABC'},
         'error_details': [
               {
                  #[TODO : add error code and details]
                  # u'code': u'2A002',
                  # u'detail': u'PayoutCurrency failed field validation',
                  # u'message': u'PayoutCurrency failed field validation',
                  # u'normalisedField': u'PayoutCurrency'
               }
        ]
        },
        {'dataIndex': 'OutstandingPayoutCurrency_Spaces', 'dataUpdates':
            {'Outstanding Payout Currency_2': '   '},
         'error_details': [
               {
                   #[TODO : add error code and details]
                   # u'code': u'2A002',
                   # u'detail': u'PayoutCurrency failed field validation',
                   # u'message': u'PayoutCurrency failed field validation',
                   # u'normalisedField': u'PayoutCurrency'
               }
        ]
        },
        {'dataIndex': 'OutstandingPayoutAmount_Zeroes', 'dataUpdates':
            {'Outstanding Payout Amount_2': '00000000'},
         'error_details': [
               {
                   #[TODO : add error code and details]
                   # u'code': u'2A002',
                   # u'detail': u'PayoutAmount failed field validation',
                   # u'message': u'PayoutAmount failed field validation',
                   # u'normalisedField': u'PayoutAmount'
               }
        ]
        },
        {'dataIndex': 'OutstandingPayoutAmount_Negative', 'dataUpdates':
            {'Outstanding Payout Amount_2': '-1123.45'},
         'error_details': [
               {
                   #[TODO : add error code and details]
                   # u'code': u'2A002',
                   # u'detail': u'PayoutAmount failed field validation',
                   # u'message': u'PayoutAmount failed field validation',
                   # u'normalisedField': u'PayoutAmount'
               }
        ]
        },
        ]

    fields_pteeconomics_combinations = DataCombinations(fx_trade_data, fields_pteeconomics)

    @istest
    @story(['MCPD-559'])
    @epic (['MCPD-556'])
    @system_type('Matching')
    @system_workflow('Matching')
    @log_per_test
    @timed
    @data(*fields_pteeconomics.combinations)
    def Field_PTEEconomics(self, data_):
        """
        Updates specific matching fields with invalid data and validates the error message.
        """
        self.log.info('Step 1: Applying data update to trade and submitting cancellation on a confirmed Fx trade via MQ')
        #[TODO : ]
        self.log.info('Expected Result: Error Message outputted')
        #[TODO : ]




@istest
@matching_data
class Termination_FieldValidation_Fx_PTEFee(FunctionalLevelBase):
    fx_trade_data = [
        {'tradeIndex': 'FXDigitalOption_1',
         'tradeFile': os.path.join(base_dir, 'fxdigital', 'py_FXDIGITALOPTION_TRADE_New_A_To_MarkitSERV_Submit_American.xml')},
        {'tradeIndex': 'FXDigitalOption_2',
         'tradeFile': os.path.join(base_dir, 'fxdigital', 'py_FXDIGITALOPTION_TRADE_New_A_To_MarkitSERV_Submit_European.xml')},
    ]

    fields_ptefee = [
        {'dataIndex': 'PostTradePayoutAmount_Zeroes', 'dataUpdates':
            {'Outstanding Payout Amount_2': '00000000'},
         'error_details': [
               {
                   #[TODO : add error code and details]
                   # u'code': u'2A002',
                   # u'detail': u'PostTradePayoutAmount failed field validation',
                   # u'message': u'PostTradePayoutAmount failed field validation',
                   # u'normalisedField': u'PostTradePayoutAmount'
               }
        ]
        },
        {'dataIndex': 'PostTradePayoutAmount_Negative', 'dataUpdates':
            {'Outstanding Payout Amount_2': '-1123.45'},
         'error_details': [
               {
                   #[TODO : add error code and details]
                   # u'code': u'2A002',
                   # u'detail': u'PostTradePayoutAmount failed field validation',
                   # u'message': u'PostTradePayoutAmount failed field validation',
                   # u'normalisedField': u'PostTradePayoutAmount'
               }
        ]
        },
        {'dataIndex': 'PostTradePayoutCurrency_Invalid', 'dataUpdates':
            {'Outstanding Payout Currency_2': 'ABC'},
         'error_details': [
               {
                  #[TODO : add error code and details]
                  # u'code': u'2A002',
                  # u'detail': u'PostTradePayoutCurrency failed field validation',
                  # u'message': u'PostTradePayoutCurrency failed field validation',
                  # u'normalisedField': u'PostTradePayoutCurrency'
               }
        ]
        },
        {'dataIndex': 'PostTradePayoutCurrency_Spaces', 'dataUpdates':
            {'Outstanding Payout Currency_2': '   '},
         'error_details': [
               {
                   #[TODO : add error code and details]
                   # u'code': u'2A002',
                   # u'detail': u'PayoutCurrency failed field validation',
                   # u'message': u'PayoutCurrency failed field validation',
                   # u'normalisedField': u'PostTradePayoutCurrency'
               }
        ]
        },
    ]


    ptefee_combinations = DataCombinations(fx_trade_data, fields_ptefee)

    @istest
    @story(['MCPD-559'])
    @epic (['MCPD-556'])
    @system_type('Matching')
    @system_workflow('Matching')
    @log_per_test
    @timed
    @data(*ptefee_combinations.combinations)
    def Field_PTEFee(self, data_):
        """
        Updates specific matching fields with invalid data and validates the error message.
        """
        self.log.info('Step 1: Applying data update to trade and submitting cancellation on a confirmed Fx trade via MQ')
        #[TODO : ]
        self.log.info('Expected Result: Error Message outputted')
        #[TODO : ]
