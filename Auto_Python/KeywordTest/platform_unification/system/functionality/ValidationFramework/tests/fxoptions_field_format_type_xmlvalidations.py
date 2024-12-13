"""
Field Format and Length XML Schema Validation Tests specific for FXOption asset class
"""


import os
from nose.tools import istest, nottest
from ddt import data
from core.test_decorators import test_level, timed, log_per_test
from platform_unification.common.base import FunctionalLevelBase
from platform_unification.common.pu_test_decorators import (story, epic, system_type, system_function, submission,
                                                            system_workflow, validation, disabled, scenario_type, jira_issue,
                                                            subtask)
from platform_unification.common.matching_tools import matching_data, DataCombinations
from platform_unification.common.env_config import env_config


base_dir = os.path.join(env_config.trade_msg_base_path, 'fx')


@istest
@matching_data
class FieldValidation_FXOption_BasicEconomics_XML(FunctionalLevelBase):
    fx_trade_data = [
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
    ]

    fields_basiceconomics = [
        {'dataIndex': 'TradeDate_Format', 'dataUpdates':
            {'Trade Date': '11-04-2016'},
            'response_data': {
                'Reason Code': '2A001',
                'Description': 'InvalidXmlError',
                'CDATA Message Id': ''}
        },
        {'dataIndex': 'TradeDate_Year_1', 'dataUpdates':
            {'Trade Date': '0000-04-11'},
            'response_data': {
                'Reason Code': '2A001',
                'Description': 'InvalidXmlError',
                'CDATA Message Id': ''}
        },
        {'dataIndex': 'TradeDate_Month_1', 'dataUpdates':
            {'Trade Date': '2016-13-11'},
            'response_data': {
                'Reason Code': '2A001',
                'Description': 'InvalidXmlError',
                'CDATA Message Id': ''}
        },
        {'dataIndex': 'TradeDate_Month_2', 'dataUpdates':
            {'Trade Date': '2016-00-11'},
            'response_data': {
                'Reason Code': '2A001',
                'Description': 'InvalidXmlError',
                'CDATA Message Id': ''}
        },
        {'dataIndex': 'TradeDate_Day_1', 'dataUpdates':
            {'Trade Date': '2016-12-32'},
            'response_data': {
                'Reason Code': '2A001',
                'Description': 'InvalidXmlError',
                'CDATA Message Id': ''}
        },
        {'dataIndex': 'TradeDate_Day_2', 'dataUpdates':
            {'Trade Date': '2016-12-00'},
            'response_data': {
                'Reason Code': '2A001',
                'Description': 'InvalidXmlError',
                'CDATA Message Id': ''}
        },
        {'dataIndex': 'SettlementDate_format', 'dataUpdates':
            {'Settlement Date': '11-04-2016'},
            'response_data': {
                'Reason Code': '2A001',
                'Description': 'InvalidXmlError',
                'CDATA Message Id': ''},
        },
        {'dataIndex': 'SettlementDate_Year_1', 'dataUpdates':
            {'Settlement Date': '0000-04-11'},
            'response_data': {
                'Reason Code': '2A001',
                'Description': 'InvalidXmlError',
                'CDATA Message Id': ''}
         },
        {'dataIndex': 'SettlementDate_Month_1', 'dataUpdates':
            {'Settlement Date': '2016-13-11'},
            'response_data': {
                'Reason Code': '2A001',
                'Description': 'InvalidXmlError',
                'CDATA Message Id': ''}
        },
        {'dataIndex': 'SettlementDate_Month_2', 'dataUpdates':
            {'Settlement Date': '2016-00-11'},
            'response_data': {
                'Reason Code': '2A001',
                'Description': 'InvalidXmlError',
                'CDATA Message Id': ''}
        },
        {'dataIndex': 'SettlementDate_Day_1', 'dataUpdates':
            {'Settlement Date': '2016-04-00'},
            'response_data': {
                'Reason Code': '2A001',
                'Description': 'InvalidXmlError',
                'CDATA Message Id': ''}
        },
        {'dataIndex': 'SettlementDate_Day_2', 'dataUpdates':
            {'Settlement Date': '2016-04-32'},
            'response_data': {
                'Reason Code': '2A001',
                'Description': 'InvalidXmlError',
                'CDATA Message Id': ''}
         },
        ]

    basiceconomics_combinations = DataCombinations(fx_trade_data, fields_basiceconomics)


    @istest
    @test_level('Functional')
    @story(['MCPD-551'])
    @epic(['MCPD-307'])
    @subtask(['MCPC-199'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('Bilateral Trade')
    @submission('MQ')
    @scenario_type('Negative')
    @log_per_test
    @timed
    @data(*basiceconomics_combinations.combinations)
    def Field_BasicEconomics_Xml(self, data_):
        """
        Updates Basic economics fields with invalid data and validates the error message.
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
class FieldValidation_FXOption_OptionsFields_Xml(FunctionalLevelBase):
    fxoptions_trade_data = [
         {'tradeIndex': 'FXOption_1',
          'tradeFile': os.path.join(base_dir, 'fxoption', 'py_FXOPTION_TRADE_New_A_To_MarkitSERV_Submit_European_withSoldAs.xml')},
         {'tradeIndex': 'FXOption_2',
          'tradeFile': os.path.join(base_dir, 'fxoption', 'py_FXOPTION_TRADE_New_A_To_MarkitSERV_Submit_American_withSoldAs.xml')},
         {'tradeIndex': 'FXNDO_1',
          'tradeFile': os.path.join(base_dir, 'fxndo', 'py_FXNDOPTION_TRADE_New_A_To_MarkitSERV_Submit_American_withSoldAs.xml')},
         {'tradeIndex': 'FXNDO_2',
          'tradeFile': os.path.join(base_dir, 'fxndo', 'py_FXNDOPTION_TRADE_New_A_To_MarkitSERV_Submit_European_withSoldAs.xml')},
         {'tradeIndex': 'FXBarrier_1',
          'tradeFile': os.path.join(base_dir, 'fxbarrier', 'py_FXBARRIEROPTION_TRADE_New_A_To_MarkitSERV_Submit_American_withSoldAs.xml')},
         {'tradeIndex': 'FXBarrier_2',
          'tradeFile': os.path.join(base_dir, 'fxbarrier', 'py_FXBARRIEROPTION_TRADE_New_A_To_MarkitSERV_Submit_European_withSoldAs.xml')},
         {'tradeIndex': 'FXNDBarrier_1',
         'tradeFile': os.path.join(base_dir, 'fxndbarrier', 'py_FXNDBARRIEROPTION_TRADE_New_A_To_MarkitSERV_Submit_American_withSoldAs.xml')},
         {'tradeIndex': 'FXNDBarrier_2',
          'tradeFile': os.path.join(base_dir, 'fxndbarrier', 'py_FXNDBARRIEROPTION_TRADE_New_A_To_MarkitSERV_Submit_European_withSoldAs.xml')},
    ]

    fields_optionsfields = [
        {'dataIndex': 'OptionBuyer_Invalid', 'dataUpdates':
            {'Option Buyer': 'MSERV_PARTYH_11'},
         'response_data': {
                'Reason Code': '2A001',
                'Description': 'InvalidXmlError',
                'CDATA Message Id': ''}
         },
        {'dataIndex': 'OptionBuyer_Spaces', 'dataUpdates':
            {'Option Buyer': '                    '},
         'response_data': {
                'Reason Code': '2A001',
                'Description': 'InvalidXmlError',
                'CDATA Message Id': ''}
         },
        {'dataIndex': 'OptionSeller_Invalid', 'dataUpdates':
            {'Option Seller': 'MSERV_PARTYZ_12'},
         'response_data': {
                'Reason Code': '2A001',
                'Description': 'InvalidXmlError',
                'CDATA Message Id': ''}
         },
        {'dataIndex': 'OptionSeller_Spaces', 'dataUpdates':
            {'Option Seller': '                    '},
         'response_data': {
                'Reason Code': '2A001',
                'Description': 'InvalidXmlError',
                'CDATA Message Id': ''}
         },
        {'dataIndex': 'OptionSeller_OptionBuyer_Same', 'dataUpdates':
            {'Option Seller': 'MSERV_PARTYA_05',
             'Option Buyer': 'MSERV_PARTYA_05'},
         'response_data': {
                'Reason Code': '2A001',
                'Description': 'InvalidXmlError',
                'CDATA Message Id': ''}
         },
        {'dataIndex': 'PutAmount_Negative', 'dataUpdates':
            {'Put Currency Amount': '-1234.45'},
         'response_data': {
                'Reason Code': '2A001',
                'Description': 'InvalidXmlError',
                'CDATA Message Id': ''}
         },
        {'dataIndex': 'CallAmount_Negative', 'dataUpdates':
            {'Call Currency Amount': '-1123.45'},
         'response_data': {
                'Reason Code': '2A001',
                'Description': 'InvalidXmlError',
                'CDATA Message Id': ''}
         },
        {'dataIndex': 'OptionQuoteBasis_Invalid', 'dataUpdates':
            {'Option Quote Basis': 'PutCurrencyCallCurrency'},
         'response_data': {
                'Reason Code': '2A001',
                'Description': 'InvalidXmlError',
                'CDATA Message Id': ''}
         },
        {'dataIndex': 'OptionQuoteBasis_Spaces', 'dataUpdates':
            {'Option Quote Basis': '     '},
         'response_data': {
                'Reason Code': '2A001',
                'Description': 'InvalidXmlError',
                'CDATA Message Id': ''}
         },
        {'dataIndex': 'SoldAs_Invalid', 'dataUpdates':
            {'Sold As': 'All'},
         'response_data': {
                'Reason Code': '2A001',
                'Description': 'InvalidXmlError',
                'CDATA Message Id': ''}
         },
        {'dataIndex': 'SoldAs_Spaces', 'dataUpdates':
            {'Sold As': '   '},
         'response_data': {
                'Reason Code': '2A001',
                'Description': 'InvalidXmlError',
                'CDATA Message Id': ''}
         },
        {'dataIndex': 'StrikePrice_Zeroes', 'dataUpdates':
            {'Strike Price': '000000'},
         'response_data': {
                'Reason Code': '2A001',
                'Description': 'InvalidXmlError',
                'CDATA Message Id': ''}
         },
        {'dataIndex': 'StrikePrice_Negative', 'dataUpdates':
            {'Strike Price': '-1236.45'},
         'response_data': {
                'Reason Code': '2A001',
                'Description': 'InvalidXmlError',
                'CDATA Message Id': ''}
         },
        {'dataIndex': 'ExpirationDate_Format', 'dataUpdates':
            {'Expiration Date': '04-11-2015'},
         'response_data': {
                'Reason Code': '2A001',
                'Description': 'InvalidXmlError',
                'CDATA Message Id': ''}
         },
        {'dataIndex': 'ExpirationDate_Year_1', 'dataUpdates':
            {'Expiration Date': '0000-11-04'},
         'response_data': {
                'Reason Code': '2A001',
                'Description': 'InvalidXmlError',
                'CDATA Message Id': ''}
         },
        {'dataIndex': 'ExpirationDate_Month_1', 'dataUpdates':
            {'Expiration Date': '2016-13-04'},
         'response_data': {
                'Reason Code': '2A001',
                'Description': 'InvalidXmlError',
                'CDATA Message Id': ''}
         },
        {'dataIndex': 'ExpirationDate_Month_2', 'dataUpdates':
            {'Expiration Date': '2016-00-04'},
         'response_data': {
                'Reason Code': '2A001',
                'Description': 'InvalidXmlError',
                'CDATA Message Id': ''}
         },
        {'dataIndex': 'ExpirationDate_Day_1', 'dataUpdates':
            {'Expiration Date': '2016-11-32'},
         'response_data': {
                'Reason Code': '2A001',
                'Description': 'InvalidXmlError',
                'CDATA Message Id': ''}
         },
        {'dataIndex': 'ExpirationDate_Day_2', 'dataUpdates':
            {'Expiration Date': '2016-11-00'},
         'response_data': {
                'Reason Code': '2A001',
                'Description': 'InvalidXmlError',
                'CDATA Message Id': ''}
         },
        {'dataIndex': 'ExpirationTime_Format', 'dataUpdates':
            {'Expiration Time': '30;45;17'},
         'response_data': {
                'Reason Code': '2A001',
                'Description': 'InvalidXmlError',
                'CDATA Message Id': ''}
         },
        {'dataIndex': 'ExpirationTime_Hour', 'dataUpdates':
            {'Expiration Time': '25:45:17'},
         'response_data': {
                'Reason Code': '2A001',
                'Description': 'InvalidXmlError',
                'CDATA Message Id': ''}
         },
        {'dataIndex': 'ExpirationTime_Minutes', 'dataUpdates':
            {'Expiration Time': '25:61:17'},
         'response_data': {
                'Reason Code': '2A001',
                'Description': 'InvalidXmlError',
                'CDATA Message Id': ''}
         },
        {'dataIndex': 'ExpirationTime_Seconds', 'dataUpdates':
            {'Expiration Time': '25:06:61'},
         'response_data': {
                'Reason Code': '2A001',
                'Description': 'InvalidXmlError',
                'CDATA Message Id': ''}
         },
        {'dataIndex': 'AutomaticExercise_Invalid', 'dataUpdates':
            {'Automatic Exercise': 'Inappplicable'},
         'response_data': {
                'Reason Code': '2A001',
                'Description': 'InvalidXmlError',
                'CDATA Message Id': ''}
         },
    ]

    optionsfields_combinations = DataCombinations(fxoptions_trade_data, fields_optionsfields)

    @istest
    @test_level('Functional')
    @story(['MCPD-551'])
    @epic(['MCPD-307'])
    @subtask(['MCPC-199'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('Bilateral Trade')
    @submission('MQ')
    @scenario_type('Negative')
    @log_per_test
    @timed
    @data(*optionsfields_combinations.combinations)
    def Field_OptionsFields(self, data_):
        """
        Updates option fields with invalid data and validates the error message.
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
class FieldValidation_FXOption_OptionsFields_AmericanOnly_Xml(FunctionalLevelBase):
    fxoptions_trade_data = [
        {'tradeIndex': 'FXOption_1',
         'tradeFile': os.path.join(base_dir, 'fxoption', 'py_FXOPTION_TRADE_New_A_To_MarkitSERV_Submit_American.xml')},
        {'tradeIndex': 'FXNDO_1',
         'tradeFile': os.path.join(base_dir, 'fxndo', 'py_FXNDOPTION_TRADE_New_A_To_MarkitSERV_Submit_American.xml')},
        {'tradeIndex': 'FXBarrier_1',
         'tradeFile': os.path.join(base_dir, 'fxbarrier', 'py_FXBARRIEROPTION_TRADE_New_A_To_MarkitSERV_Submit_American.xml')},
        {'tradeIndex': 'FXNDBarrier_1',
         'tradeFile': os.path.join(base_dir, 'fxndbarrier', 'py_FXNDBARRIEROPTION_TRADE_New_A_To_MarkitSERV_Submit_American.xml')},
    ]

    fields_optionsfields = [
        {'dataIndex': 'CommencementDate_Format', 'dataUpdates':
            {'Commencement Date': '11-04-2016'},
         'response_data': {
                'Reason Code': '2A001',
                'Description': 'InvalidXmlError',
                'CDATA Message Id': ''}
         },
        {'dataIndex': 'CommencementDate_Year_1', 'dataUpdates':
            {'Commencement Date': '0000-11-04'},
        'response_data': {
                'Reason Code': '2A001',
                'Description': 'InvalidXmlError',
                'CDATA Message Id': ''}
         },
        {'dataIndex': 'CommencementDate_Month_1', 'dataUpdates':
            {'Commencement Date': '2016-13-04'},
         'response_data': {
                'Reason Code': '2A001',
                'Description': 'InvalidXmlError',
                'CDATA Message Id': ''}
         },
        {'dataIndex': 'CommencementDate_Month_2', 'dataUpdates':
            {'Commencement Date': '2016-00-04'},
         'response_data': {
                'Reason Code': '2A001',
                'Description': 'InvalidXmlError',
                'CDATA Message Id': ''}
         },
        {'dataIndex': 'CommencementDate_Day_1', 'dataUpdates':
            {'Commencement Date': '2016-11-32'},
         'response_data': {
                'Reason Code': '2A001',
                'Description': 'InvalidXmlError',
                'CDATA Message Id': ''}
         },
        {'dataIndex': 'CommencementDate_Day_2', 'dataUpdates':
            {'Commencement Date': '2016-05-00'},
         'response_data': {
                'Reason Code': '2A001',
                'Description': 'InvalidXmlError',
                'CDATA Message Id': ''}
         },
    ]

    optionsfields_combinations = DataCombinations(fxoptions_trade_data, fields_optionsfields)

    @istest
    @test_level('Functional')
    @story(['MCPD-551'])
    @epic(['MCPD-307'])
    @subtask(['MCPC-199'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('Bilateral Trade')
    @submission('MQ')
    @scenario_type('Negative')
    @log_per_test
    @timed
    @data(*optionsfields_combinations.combinations)
    def Field_OptionsFields_Xml(self, data_):
        """
        Updates options fields with invalid data and validates the error message.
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
class FieldValidation_FXOption_Premium_Xml(FunctionalLevelBase):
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
    ]

    fields_premium = [
        {'dataIndex': 'PremiumAmount_Negative', 'dataUpdates':
            {'Premium Amount': '-123456.78'},
         'response_data': {
                'Reason Code': '2A001',
                'Description': 'InvalidXmlError',
                'CDATA Message Id': ''}
         },
        {'dataIndex': 'PremiumPaymentDate_Format', 'dataUpdates':
            {'Premium Payment Date': '12-04-2016'},
         'response_data': {
                'Reason Code': '2A001',
                'Description': 'InvalidXmlError',
                'CDATA Message Id': ''}
         },
        {'dataIndex': 'PremiumPaymentDate_Year_1', 'dataUpdates':
            {'Premium Payment Date': '0000-01-31'},
         'response_data': {
                'Reason Code': '2A001',
                'Description': 'InvalidXmlError',
                'CDATA Message Id': ''}
         },
        {'dataIndex': 'PremiumPaymentDate_Month_1', 'dataUpdates':
            {'Premium Payment Date': '2016-13-02'},
         'response_data': {
                'Reason Code': '2A001',
                'Description': 'InvalidXmlError',
                'CDATA Message Id': ''}
         },
        {'dataIndex': 'PremiumPaymentDate_Month_2', 'dataUpdates':
            {'Premium Payment Date': '2016-00-02'},
         'response_data': {
                'Reason Code': '2A001',
                'Description': 'InvalidXmlError',
                'CDATA Message Id': ''}
         },
        {'dataIndex': 'PremiumPaymentDate_Day_1', 'dataUpdates':
            {'Premium Payment Date': '2016-05-32'},
         'response_data': {
                'Reason Code': '2A001',
                'Description': 'InvalidXmlError',
                'CDATA Message Id': ''}
         },
        {'dataIndex': 'PremiumPaymentDate_Day_2', 'dataUpdates':
            {'Premium Payment Date': '2016-05-00'},
         'response_data': {
                'Reason Code': '2A001',
                'Description': 'InvalidXmlError',
                'CDATA Message Id': ''}
         },
        {'dataIndex': 'PremiumPayer_Invalid_1', 'dataUpdates':
            {'Premium Payer': 'MSERV_PARTYC_03'},
         'response_data': {
                'Reason Code': '2A001',
                'Description': 'InvalidXmlError',
                'CDATA Message Id': ''}
         },
        {'dataIndex': 'PremiumPayer_Invalid_2', 'dataUpdates':
            {'Premium Payer': 'MSERV_PARTYC_11'},
         'response_data': {
                'Reason Code': '2A001',
                'Description': 'InvalidXmlError',
                'CDATA Message Id': ''}
         },
        {'dataIndex': 'PremiumPayer_Spaces', 'dataUpdates':
            {'Premium Payer': '           '},
         'response_data': {
                'Reason Code': '2A001',
                'Description': 'InvalidXmlError',
                'CDATA Message Id': ''}
         },
        {'dataIndex': 'PremiumReceiver_Invalid_1', 'dataUpdates':
            {'Premium Receiver': 'MSERV_PARTYD_03'},
         'response_data': {
                'Reason Code': '2A001',
                'Description': 'InvalidXmlError',
                'CDATA Message Id': ''}
         },
        {'dataIndex': 'PremiumReceiver_Invalid_2', 'dataUpdates':
            {'Premium Receiver': 'MSERV_PARTYD_11'},
         'response_data': {
                'Reason Code': '2A001',
                'Description': 'InvalidXmlError',
                'CDATA Message Id': ''}
         },
        {'dataIndex': 'PremiumReceiver_Spaces', 'dataUpdates':
            {'Premium Receiver': '         '},
         'response_data': {
                'Reason Code': '2A001',
                'Description': 'InvalidXmlError',
                'CDATA Message Id': ''}
         },
        {'dataIndex': 'PremiumReceiver_PremiumPayer_Same', 'dataUpdates':
            {'Premium Receiver': 'MSERV_PARTYA_04',
             'Premium Payer': 'MSERV_PARTYA_04'},
         'response_data': {
                'Reason Code': '2A001',
                'Description': 'InvalidXmlError',
                'CDATA Message Id': ''}
         },
        {'dataIndex': 'PremiumPaymentDateBusinessDayConvention_Invalid', 'dataUpdates':
            {'Premium Payment Date Business Day Convention': 'Something'},
         'response_data': {
                'Reason Code': '2A001',
                'Description': 'InvalidXmlError',
                'CDATA Message Id': ''}
         },
        {'dataIndex': 'PremiumPaymentDateBusinessDayConvention_Spaces', 'dataUpdates':
            {'Premium Payment Date Business Day Convention': '      '},
         'response_data': {
                'Reason Code': '2A001',
                'Description': 'InvalidXmlError',
                'CDATA Message Id': ''}
         },
    ]

    premium_combinations = DataCombinations(fxoptions_trade_data, fields_premium)

    @istest
    @test_level('Functional')
    @story(['MCPD-551'])
    @epic(['MCPD-307'])
    @subtask(['MCPC-199'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('Bilateral Trade')
    @submission('MQ')
    @scenario_type('Negative')
    @log_per_test
    @timed
    @data(*premium_combinations.combinations)
    def Field_Premium_Xml(self, data_):
        """
        Updates premium fields with invalid data and validates the error message.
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
class FieldValidation_FXOption_CashSettlement_Xml(FunctionalLevelBase):
    fxoptions_trade_data = [
        {'tradeIndex': 'FXNDO_1',
         'tradeFile': os.path.join(base_dir, 'fxndo', 'py_FXNDOPTION_TRADE_New_A_To_MarkitSERV_Submit_American.xml')},
        {'tradeIndex': 'FXNDO_2',
         'tradeFile': os.path.join(base_dir, 'fxndo', 'py_FXNDOPTION_TRADE_New_A_To_MarkitSERV_Submit_European.xml')},
        {'tradeIndex': 'FXNDBarrier_1',
         'tradeFile': os.path.join(base_dir, 'fxndbarrier', 'py_FXNDBARRIEROPTION_TRADE_New_A_To_MarkitSERV_Submit_American.xml')},
        {'tradeIndex': 'FXNDBarrier_2',
         'tradeFile': os.path.join(base_dir, 'fxndbarrier', 'py_FXNDBARRIEROPTION_TRADE_New_A_To_MarkitSERV_Submit_European.xml')},
    ]

    fields_cashsettlement = [
        {'dataIndex': 'ValuationDate_Format', 'dataUpdates':
            {'Valuation Date': '01-02-2013'},
         'response_data': {
             'Reason Code': '2A001',
             'Description': 'InvalidXmlError',
             'CDATA Message Id': ''}
         },
        {'dataIndex': 'ValuationDate_Invalid_Year_1', 'dataUpdates':
            {'Valuation Date': '0000-04-03'},
         'response_data': {
             'Reason Code': '2A001',
             'Description': 'InvalidXmlError',
             'CDATA Message Id': ''}
         },
        {'dataIndex': 'ValuationDate_Invalid_Month_1', 'dataUpdates':
            {'Valuation Date': '2016-00-03'},
         'response_data': {
             'Reason Code': '2A001',
             'Description': 'InvalidXmlError',
             'CDATA Message Id': ''}
         },
        {'dataIndex': 'ValuationDate_Invalid_Month_2', 'dataUpdates':
            {'Valuation Date': '2016-13-03'},
         'response_data': {
             'Reason Code': '2A001',
             'Description': 'InvalidXmlError',
             'CDATA Message Id': ''}
         },
        {'dataIndex': 'ValuationDate_Invalid_Day_1', 'dataUpdates':
            {'Valuation Date': '2016-04-00'},
         'response_data': {
             'Reason Code': '2A001',
             'Description': 'InvalidXmlError',
             'CDATA Message Id': ''}
         },
        {'dataIndex': 'ValuationDate_Invalid_Day_2', 'dataUpdates':
            {'Valuation Date': '2016-04-32'},
         'response_data': {
             'Reason Code': '2A001',
             'Description': 'InvalidXmlError',
             'CDATA Message Id': ''}
         },
        {'dataIndex': 'ValuationDateBusinessDayConvention_Invalid', 'dataUpdates':
            {'Valuation Date Business Day Convention': 'Something'},
         'response_data': {
             'Reason Code': '2A001',
             'Description': 'InvalidXmlError',
             'CDATA Message Id': ''}
         },
    ]

    cashsettlement_combinations = DataCombinations(fxoptions_trade_data, fields_cashsettlement)

    @istest
    @test_level('Functional')
    @story(['MCPD-551'])
    @epic(['MCPD-307'])
    @subtask(['MCPC-199'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('Bilateral Trade')
    @submission('MQ')
    @scenario_type('Negative')
    @log_per_test
    @timed
    @data(*cashsettlement_combinations.combinations)
    def Field_CashSettlement_Xml(self, data_):
        """
        Updates cash settlement fields with invalid data and validates the error message.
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
class FieldValidation_FXOption_CrossCurrencySettlement_Xml(FunctionalLevelBase):
    fxoptions_trade_data = [
        {'tradeIndex': 'FXNDO_1',
         'tradeFile': os.path.join(base_dir, 'fxndo', 'py_FXNDOPTION_TRADE_New_A_To_MarkitSERV_Submit_American.xml')},
        {'tradeIndex': 'FXNDO_2',
         'tradeFile': os.path.join(base_dir, 'fxndo', 'py_FXNDOPTION_TRADE_New_A_To_MarkitSERV_Submit_European.xml')},
        {'tradeIndex': 'FXNDBarrier_1',
         'tradeFile': os.path.join(base_dir, 'fxndbarrier', 'py_FXNDBARRIEROPTION_TRADE_New_A_To_MarkitSERV_Submit_American.xml')},
        {'tradeIndex': 'FXNDBarrier_2',
         'tradeFile': os.path.join(base_dir, 'fxndbarrier', 'py_FXNDBARRIEROPTION_TRADE_New_A_To_MarkitSERV_Submit_European.xml')},
    ]

    fields_crosscurrencysettlement = [
        {'dataIndex': 'ValuationDate2_Format', 'dataUpdates':
            {'Valuation Date 2': '01-02-2013'},
         'response_data': {
             'Reason Code': '2A001',
             'Description': 'InvalidXmlError',
             'CDATA Message Id': ''}
         },
        {'dataIndex': 'ValuationDate2_Invalid_Year_1', 'dataUpdates':
            {'Valuation Date 2': '0000-04-03'},
         'response_data': {
             'Reason Code': '2A001',
             'Description': 'InvalidXmlError',
             'CDATA Message Id': ''}
         },
        {'dataIndex': 'ValuationDate2_Invalid_Month_1', 'dataUpdates':
            {'Valuation Date 2': '2016-00-03'},
         'response_data': {
             'Reason Code': '2A001',
             'Description': 'InvalidXmlError',
             'CDATA Message Id': ''}
         },
        {'dataIndex': 'ValuationDate2_Invalid_Month_2', 'dataUpdates':
            {'Valuation Date 2': '2016-13-03'},
         'response_data': {
             'Reason Code': '2A001',
             'Description': 'InvalidXmlError',
             'CDATA Message Id': ''}
         },
        {'dataIndex': 'ValuationDate2_Invalid_Day_1', 'dataUpdates':
            {'Valuation Date 2': '2016-04-00'},
         'response_data': {
             'Reason Code': '2A001',
             'Description': 'InvalidXmlError',
             'CDATA Message Id': ''}
         },
        {'dataIndex': 'ValuationDate2_Invalid_Day_2', 'dataUpdates':
            {'Valuation Date 2': '2016-04-32'},
         'response_data': {
             'Reason Code': '2A001',
             'Description': 'InvalidXmlError',
             'CDATA Message Id': ''}
         },
        {'dataIndex': 'ValuationDate2BusinessDayConvention_Invalid', 'dataUpdates':
            {'Valuation Date 2 Business Day Convention': 'Something'},
         'response_data': {
             'Reason Code': '2A001',
             'Description': 'InvalidXmlError',
             'CDATA Message Id': ''}
         },
        {'dataIndex': 'ValuationDate2BusinessDayConvention_Spaces', 'dataUpdates':
            {'Valuation Date 2 Business Day Convention': '      '},
         'response_data': {
             'Reason Code': '2A001',
             'Description': 'InvalidXmlError',
             'CDATA Message Id': ''}
         },
    ]

    crosscurrencysettlement_combinations = DataCombinations(fxoptions_trade_data, fields_crosscurrencysettlement)

    @istest
    @test_level('Functional')
    @story(['MCPD-551'])
    @epic(['MCPD-307'])
    @subtask(['MCPC-199'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('Bilateral Trade')
    @submission('MQ')
    @scenario_type('Negative')
    @log_per_test
    @timed
    @data(*crosscurrencysettlement_combinations.combinations)
    def Field_CrossCurrencySettlement_Xml(self, data_):
        """
        Updates cross currency fields with invalid data and validates the error message.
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
class FieldValidation_FXOption_Barrier1_Xml(FunctionalLevelBase):
    fxoptions_trade_data = [
        {'tradeIndex': 'FXBarrier_1',
         'tradeFile': os.path.join(base_dir, 'fxbarrier', 'py_FXBARRIEROPTION_TRADE_New_A_To_MarkitSERV_Submit_American.xml')},
        {'tradeIndex': 'FXBarrier_2',
         'tradeFile': os.path.join(base_dir, 'fxbarrier', 'py_FXBARRIEROPTION_TRADE_New_A_To_MarkitSERV_Submit_European.xml')},
        {'tradeIndex': 'FXNDBarrier_1',
         'tradeFile': os.path.join(base_dir, 'fxndbarrier', 'py_FXNDBARRIEROPTION_TRADE_New_A_To_MarkitSERV_Submit_American.xml')},
        {'tradeIndex': 'FXNDBarrier_2',
         'tradeFile': os.path.join(base_dir, 'fxndbarrier', 'py_FXNDBARRIEROPTION_TRADE_New_A_To_MarkitSERV_Submit_European.xml')},
    ]
    fields_barrier1 = [
        {'dataIndex': 'Barrier1Type_Invalid', 'dataUpdates':
            {'Barrier 1 Type': 'Knock out'},
         'response_data': {
             'Reason Code': '2A001',
             'Description': 'InvalidXmlError',
             'CDATA Message Id': ''}
         },
        {'dataIndex': 'Barrier1Type_Spaces', 'dataUpdates':
            {'Barrier 1 Type': '      '},
         'response_data': {
             'Reason Code': '2A001',
             'Description': 'InvalidXmlError',
             'CDATA Message Id': ''}
         },
        {'dataIndex': 'Barrier1Level_Zeroes', 'dataUpdates':
            {'Barrier 1 Level': '000000'},
         'response_data': {
             'Reason Code': '2A001',
             'Description': 'InvalidXmlError',
             'CDATA Message Id': ''}
         },
        {'dataIndex': 'Barrier1Level_Negative', 'dataUpdates':
            {'Barrier 1 Level': '-123456.521'},
         'response_data': {
             'Reason Code': '2A001',
             'Description': 'InvalidXmlError',
             'CDATA Message Id': ''}
         },
        {'dataIndex': 'Barrier1Direction_Invalid', 'dataUpdates':
            {'Barrier 1 Direction': 'Side'},
         'response_data': {
             'Reason Code': '2A001',
             'Description': 'InvalidXmlError',
             'CDATA Message Id': ''}
         },
        {'dataIndex': 'Barrier1Direction_Spaces', 'dataUpdates':
            {'Barrier 1 Direction': '    '},
         'response_data': {
             'Reason Code': '2A001',
             'Description': 'InvalidXmlError',
             'CDATA Message Id': ''}
         },
        {'dataIndex': 'Barrier1WindowStartDate_Format', 'dataUpdates':
            {'Barrier 1 Window Start Date': '11-02-2016'},
         'response_data': {
             'Reason Code': '2A001',
             'Description': 'InvalidXmlError',
             'CDATA Message Id': ''}
         },
        {'dataIndex': 'Barrier1WindowStartDate_Year_1', 'dataUpdates':
            {'Barrier 1 Window Start Date': '0000-04-30'},
         'response_data': {
             'Reason Code': '2A001',
             'Description': 'InvalidXmlError',
             'CDATA Message Id': ''}
         },
        {'dataIndex': 'Barrier1WindowStartDate_Month_1', 'dataUpdates':
            {'Barrier 1 Window Start Date': '2016-00-30'},
         'response_data': {
             'Reason Code': '2A001',
             'Description': 'InvalidXmlError',
             'CDATA Message Id': ''}
         },
        {'dataIndex': 'Barrier1WindowStartDate_Month_2', 'dataUpdates':
            {'Barrier 1 Window Start Date': '2016-13-30'},
         'response_data': {
             'Reason Code': '2A001',
             'Description': 'InvalidXmlError',
             'CDATA Message Id': ''}
         },
        {'dataIndex': 'Barrier1WindowStartDate_Day_1', 'dataUpdates':
            {'Barrier 1 Window Start Date': '2016-04-00'},
         'response_data': {
             'Reason Code': '2A001',
             'Description': 'InvalidXmlError',
             'CDATA Message Id': ''}
         },
        {'dataIndex': 'Barrier1WindowStartDate_Day_2', 'dataUpdates':
            {'Barrier 1 Window Start Date': '2016-04-32'},
         'response_data': {
             'Reason Code': '2A001',
             'Description': 'InvalidXmlError',
             'CDATA Message Id': ''}
         },
        {'dataIndex': 'Barrier1WindowStartTime_Format', 'dataUpdates':
            {'Barrier 1 Window Start Time': '58:45:15'},
         'response_data': {
             'Reason Code': '2A001',
             'Description': 'InvalidXmlError',
             'CDATA Message Id': ''}
         },
        {'dataIndex': 'Barrier1WindowStartTime_Hour', 'dataUpdates':
            {'Barrier 1 Window Start Time': '25:42:15'},
         'response_data': {
             'Reason Code': '2A001',
             'Description': 'InvalidXmlError',
             'CDATA Message Id': ''}
         },
        {'dataIndex': 'Barrier1WindowStartTime_Minute', 'dataUpdates':
            {'Barrier 1 Window Start Time': '17:62:15'},
         'response_data': {
             'Reason Code': '2A001',
             'Description': 'InvalidXmlError',
             'CDATA Message Id': ''}
         },
        {'dataIndex': 'Barrier1WindowStartTime_Seconds', 'dataUpdates':
            {'Barrier 1 Window Start Time': '17:15:62'},
         'response_data': {
             'Reason Code': '2A001',
             'Description': 'InvalidXmlError',
             'CDATA Message Id': ''}
         },
         {'dataIndex': 'Barrier1WindowEndDate_Format', 'dataUpdates':
            {'Barrier 1 Window End Date': '11-02-2016'},
         'response_data': {
             'Reason Code': '2A001',
             'Description': 'InvalidXmlError',
             'CDATA Message Id': ''}
         },
        {'dataIndex': 'Barrier1WindowEndDate_Year_1', 'dataUpdates':
            {'Barrier 1 Window End Date': '0000-04-30'},
         'response_data': {
             'Reason Code': '2A001',
             'Description': 'InvalidXmlError',
             'CDATA Message Id': ''}
         },
        {'dataIndex': 'Barrier1WindowEndDate_Month_1', 'dataUpdates':
            {'Barrier 1 Window End Date': '2016-00-30'},
         'response_data': {
             'Reason Code': '2A001',
             'Description': 'InvalidXmlError',
             'CDATA Message Id': ''}
         },
        {'dataIndex': 'Barrier1WindowEndDate_Month_2', 'dataUpdates':
            {'Barrier 1 Window End Date': '2016-13-30'},
         'response_data': {
             'Reason Code': '2A001',
             'Description': 'InvalidXmlError',
             'CDATA Message Id': ''}
         },
        {'dataIndex': 'Barrier1WindowEndDate_Day_1', 'dataUpdates':
            {'Barrier 1 Window End Date': '2016-04-00'},
         'response_data': {
             'Reason Code': '2A001',
             'Description': 'InvalidXmlError',
             'CDATA Message Id': ''}
         },
        {'dataIndex': 'Barrier1WindowEndDate_Day_2', 'dataUpdates':
            {'Barrier 1 Window End Date': '2016-04-32'},
         'response_data': {
             'Reason Code': '2A001',
             'Description': 'InvalidXmlError',
             'CDATA Message Id': ''}
         },
        {'dataIndex': 'Barrier1WindowEndTime_Format', 'dataUpdates':
            {'Barrier 1 Window End Time': '58:45:15'},
         'response_data': {
             'Reason Code': '2A001',
             'Description': 'InvalidXmlError',
             'CDATA Message Id': ''}
         },
        {'dataIndex': 'Barrier1WindowEndTime_Hour', 'dataUpdates':
            {'Barrier 1 Window End Time': '25:42:15'},
         'response_data': {
             'Reason Code': '2A001',
             'Description': 'InvalidXmlError',
             'CDATA Message Id': ''}
         },
        {'dataIndex': 'Barrier1WindowEndTime_Minute', 'dataUpdates':
            {'Barrier 1 Window End Time': '17:62:15'},
         'response_data': {
             'Reason Code': '2A001',
             'Description': 'InvalidXmlError',
             'CDATA Message Id': ''}
         },
        {'dataIndex': 'Barrier1WindowEndTime_Seconds', 'dataUpdates':
            {'Barrier 1 Window End Time': '17:15:62'},
         'response_data': {
             'Reason Code': '2A001',
             'Description': 'InvalidXmlError',
             'CDATA Message Id': ''}
         },
    ]

    barrier1_combinations = DataCombinations(fxoptions_trade_data, fields_barrier1)

    @istest
    @test_level('Functional')
    @story(['MCPD-551'])
    @epic(['MCPD-307'])
    @subtask(['MCPC-199'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('Bilateral Trade')
    @submission('MQ')
    @scenario_type('Negative')
    @log_per_test
    @timed
    @data(*barrier1_combinations.combinations)
    def Field_Barrier1_Xml(self, data_):
        """
        Updates Barrier 1  fields with invalid data and validates the error message.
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
class FieldValidation_FXOption_Barrier2_Xml(FunctionalLevelBase):
    fxoptions_trade_data = [
        {'tradeIndex': 'FXBarrier_1',
         'tradeFile': os.path.join(base_dir, 'fxbarrier', 'py_FXBARRIEROPTION_TRADE_New_A_To_MarkitSERV_Submit_American.xml')},
        {'tradeIndex': 'FXBarrier_2',
         'tradeFile': os.path.join(base_dir, 'fxbarrier', 'py_FXBARRIEROPTION_TRADE_New_A_To_MarkitSERV_Submit_European.xml')},
        {'tradeIndex': 'FXNDBarrier_1',
         'tradeFile': os.path.join(base_dir, 'fxndbarrier', 'py_FXNDBARRIEROPTION_TRADE_New_A_To_MarkitSERV_Submit_American.xml')},
        {'tradeIndex': 'FXNDBarrier_2',
         'tradeFile': os.path.join(base_dir, 'fxndbarrier', 'py_FXNDBARRIEROPTION_TRADE_New_A_To_MarkitSERV_Submit_European.xml')},
    ]

    fields_barrier2 = [
        {'dataIndex': 'Barrier2Type_Invalid', 'dataUpdates':
            {'Barrier 2 Type': 'Knock out'},
         'response_data': {
             'Reason Code': '2A001',
             'Description': 'InvalidXmlError',
             'CDATA Message Id': ''}
         },
        {'dataIndex': 'Barrier2Type_Spaces', 'dataUpdates':
            {'Barrier 2 Type': '      '},
         'response_data': {
             'Reason Code': '2A001',
             'Description': 'InvalidXmlError',
             'CDATA Message Id': ''}
         },
        {'dataIndex': 'Barrier2Level_Zeroes', 'dataUpdates':
            {'Barrier 2 Level': '000000'},
         'response_data': {
             'Reason Code': '2A001',
             'Description': 'InvalidXmlError',
             'CDATA Message Id': ''}
         },
        {'dataIndex': 'Barrier1Leve2_Negative', 'dataUpdates':
            {'Barrier 2 Level': '-123456.521'},
         'response_data': {
             'Reason Code': '2A001',
             'Description': 'InvalidXmlError',
             'CDATA Message Id': ''}
         },
        {'dataIndex': 'Barrier2Direction_Invalid', 'dataUpdates':
            {'Barrier 2 Direction': 'Side'},
         'response_data': {
             'Reason Code': '2A001',
             'Description': 'InvalidXmlError',
             'CDATA Message Id': ''}
         },
        {'dataIndex': 'Barrier2Direction_Spaces', 'dataUpdates':
            {'Barrier 2 Direction': '     '},
         'response_data': {
             'Reason Code': '2A001',
             'Description': 'InvalidXmlError',
             'CDATA Message Id': ''}
         },
        {'dataIndex': 'Barrier2WindowStartDate_Format', 'dataUpdates':
            {'Barrier 2 Window Start Date': '11-02-2016'},
         'response_data': {
             'Reason Code': '2A001',
             'Description': 'InvalidXmlError',
             'CDATA Message Id': ''}
         },
        {'dataIndex': 'Barrier2WindowStartDate_Year_1', 'dataUpdates':
            {'Barrier 2 Window Start Date': '0000-04-30'},
         'response_data': {
             'Reason Code': '2A001',
             'Description': 'InvalidXmlError',
             'CDATA Message Id': ''}
         },
        {'dataIndex': 'Barrier2WindowStartDate_Month_1', 'dataUpdates':
            {'Barrier 2 Window Start Date': '2016-00-30'},
         'response_data': {
             'Reason Code': '2A001',
             'Description': 'InvalidXmlError',
             'CDATA Message Id': ''}
         },
        {'dataIndex': 'Barrier2WindowStartDate_Month_2', 'dataUpdates':
            {'Barrier 2 Window Start Date': '2016-13-30'},
         'response_data': {
             'Reason Code': '2A001',
             'Description': 'InvalidXmlError',
             'CDATA Message Id': ''}
         },
        {'dataIndex': 'Barrier2WindowStartDate_Day_1', 'dataUpdates':
            {'Barrier 2 Window Start Date': '2016-04-00'},
         'response_data': {
             'Reason Code': '2A001',
             'Description': 'InvalidXmlError',
             'CDATA Message Id': ''}
         },
        {'dataIndex': 'Barrier2WindowStartDate_Day_2', 'dataUpdates':
            {'Barrier 2 Window Start Date': '2016-04-32'},
         'response_data': {
             'Reason Code': '2A001',
             'Description': 'InvalidXmlError',
             'CDATA Message Id': ''}
         },
        {'dataIndex': 'Barrier2WindowStartTime_Format', 'dataUpdates':
            {'Barrier 2 Window Start Time': '58:45:15'},
         'response_data': {
             'Reason Code': '2A001',
             'Description': 'InvalidXmlError',
             'CDATA Message Id': ''}
         },
        {'dataIndex': 'Barrier2WindowStartTime_Hour', 'dataUpdates':
            {'Barrier 2 Window Start Time': '25:42:15'},
         'response_data': {
             'Reason Code': '2A001',
             'Description': 'InvalidXmlError',
             'CDATA Message Id': ''}
         },
        {'dataIndex': 'Barrier2WindowStartTime_Minute', 'dataUpdates':
            {'Barrier 2 Window Start Time': '17:62:15'},
         'response_data': {
             'Reason Code': '2A001',
             'Description': 'InvalidXmlError',
             'CDATA Message Id': ''}
         },
        {'dataIndex': 'Barrier2WindowStartTime_Seconds', 'dataUpdates':
            {'Barrier 2 Window Start Time': '17:15:62'},
         'response_data': {
             'Reason Code': '2A001',
             'Description': 'InvalidXmlError',
             'CDATA Message Id': ''}
         },
        {'dataIndex': 'Barrier2WindowEndDate_Format', 'dataUpdates':
            {'Barrier 2 Window End Date': '11-02-2016'},
         'response_data': {
             'Reason Code': '2A001',
             'Description': 'InvalidXmlError',
             'CDATA Message Id': ''}
         },
        {'dataIndex': 'Barrier2WindowEndDate_Year_1', 'dataUpdates':
            {'Barrier 2 Window End Date': '0000-04-30'},
         'response_data': {
             'Reason Code': '2A001',
             'Description': 'InvalidXmlError',
             'CDATA Message Id': ''}
         },
        {'dataIndex': 'Barrier2WindowEndDate_Month_1', 'dataUpdates':
            {'Barrier 2 Window End Date': '2016-00-30'},
         'response_data': {
             'Reason Code': '2A001',
             'Description': 'InvalidXmlError',
             'CDATA Message Id': ''}
         },
        {'dataIndex': 'Barrier2WindowEndDate_Month_2', 'dataUpdates':
            {'Barrier 2 Window End Date': '2016-13-30'},
         'response_data': {
             'Reason Code': '2A001',
             'Description': 'InvalidXmlError',
             'CDATA Message Id': ''}
         },
        {'dataIndex': 'Barrier2WindowEndDate_Day_1', 'dataUpdates':
            {'Barrier 2 Window End Date': '2016-04-00'},
         'response_data': {
             'Reason Code': '2A001',
             'Description': 'InvalidXmlError',
             'CDATA Message Id': ''}
         },
        {'dataIndex': 'Barrier2WindowEndDate_Day_2', 'dataUpdates':
            {'Barrier 2 Window End Date': '2016-04-32'},
         'response_data': {
             'Reason Code': '2A001',
             'Description': 'InvalidXmlError',
             'CDATA Message Id': ''}
         },
        {'dataIndex': 'Barrier2WindowEndTime_Format', 'dataUpdates':
            {'Barrier 2 Window End Time': '58:45:15'},
         'response_data': {
             'Reason Code': '2A001',
             'Description': 'InvalidXmlError',
             'CDATA Message Id': ''}
         },
        {'dataIndex': 'Barrier2WindowEndTime_Hour', 'dataUpdates':
            {'Barrier 2 Window End Time': '25:42:15'},
         'response_data': {
             'Reason Code': '2A001',
             'Description': 'InvalidXmlError',
             'CDATA Message Id': ''}
         },
        {'dataIndex': 'Barrier2WindowEndTime_Minute', 'dataUpdates':
            {'Barrier 2 Window End Time': '17:62:15'},
         'response_data': {
             'Reason Code': '2A001',
             'Description': 'InvalidXmlError',
             'CDATA Message Id': ''}
         },
        {'dataIndex': 'Barrier2WindowEndTime_Seconds', 'dataUpdates':
            {'Barrier 2 Window End Time': '17:15:62'},
         'response_data': {
             'Reason Code': '2A001',
             'Description': 'InvalidXmlError',
             'CDATA Message Id': ''}
         },
    ]

    barrier2_combinations = DataCombinations(fxoptions_trade_data, fields_barrier2)

    @istest
    @test_level('Functional')
    @story(['MCPD-551'])
    @epic(['MCPD-307'])
    @subtask(['MCPC-199'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('Bilateral Trade')
    @submission('MQ')
    @scenario_type('Negative')
    @log_per_test
    @timed
    @data(*barrier2_combinations.combinations)
    def Field_Barrier2_Xml(self, data_):
        """
        Updates the Barrier2 fields with invalid data and validates the error message.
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
class FieldValidation_FXDigitalOption_LegalConfirmations_Xml(FunctionalLevelBase):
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
    ]

    fields_legalconfirmations = [
        {'dataIndex': 'MasterAgreementDate_Format', 'dataUpdates':
            {'Master Agreement Date': '12-04-2016'},
         'response_data': {
                'Reason Code': '2A001',
                'Description': 'InvalidXmlError',
                'CDATA Message Id': ''}
         },
        {'dataIndex': 'MasterAgreementDate_Year_1', 'dataUpdates':
            {'Master Agreement Date': '0000-01-31'},
         'response_data': {
                'Reason Code': '2A001',
                'Description': 'InvalidXmlError',
                'CDATA Message Id': ''}
         },
        {'dataIndex': 'MasterAgreementDate_Month_1', 'dataUpdates':
            {'Master Agreement Date': '2016-13-02'},
         'response_data': {
                'Reason Code': '2A001',
                'Description': 'InvalidXmlError',
                'CDATA Message Id': ''}
         },
        {'dataIndex': 'MasterAgreementDate_Month_2', 'dataUpdates':
            {'Master Agreement Date': '2016-00-02'},
         'response_data': {
                'Reason Code': '2A001',
                'Description': 'InvalidXmlError',
                'CDATA Message Id': ''}
         },
        {'dataIndex': 'MasterAgreementDate_Day_1', 'dataUpdates':
            {'Master Agreement Date': '2016-05-32'},
         'response_data': {
                'Reason Code': '2A001',
                'Description': 'InvalidXmlError',
                'CDATA Message Id': ''}
         },
        {'dataIndex': 'MasterAgreementDate_Day_2', 'dataUpdates':
            {'Master Agreement Date': '2016-05-00'},
         'response_data': {
                'Reason Code': '2A001',
                'Description': 'InvalidXmlError',
                'CDATA Message Id': ''}
         },
        {'dataIndex': 'CalculationAgent_Invalid', 'dataUpdates':
            {'Calculation Agent': 'Something'},
         'response_data': {
                'Reason Code': '2A001',
                'Description': 'InvalidXmlError',
                'CDATA Message Id': ''}
         },
    ]

    legalconfirmations_combinations = DataCombinations(fxoptions_trade_data, fields_legalconfirmations)

    @istest
    @test_level('Functional')
    @story(['MCPD-551'])
    @epic(['MCPD-307'])
    @subtask(['MCPC-199'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('Bilateral Trade')
    @submission('MQ')
    @scenario_type('Negative')
    @log_per_test
    @timed
    @data(*legalconfirmations_combinations.combinations)
    def Field_legalconfirmations_Xml(self, data_):
        """
        Updates legal confirmations matching fields with invalid data and validates the error message.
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