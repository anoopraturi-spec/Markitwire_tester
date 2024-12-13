"""
Field Format and Length Validation Tests specific for Fx pte Cancellation
"""


import os
from nose.tools import istest, nottest
from ddt import data
from core.test_decorators import test_level, timed, log_per_test
from platform_unification.common.base import FunctionalLevelBase
from platform_unification.common.pu_test_decorators import (story, epic, system_type, system_function, submission,
    system_workflow, transaction_lifecycle,disabled,validation,scenario_type,jira_issue)
from platform_unification.common.matching_tools import matching_data, DataCombinations
from platform_unification.common.env_config import env_config


base_dir = os.path.join(env_config.trade_msg_base_path, 'fx')


@istest
@matching_data
class Cancellation_FieldValidation_Fx_CommonFields(FunctionalLevelBase):
    fx_trade_data = [
        {'tradeIndex': 'FXOption_1',
         'tradeFile': os.path.join(base_dir, 'fxoption', 'py_FXOPTION_TRADE_New_A_To_MarkitSERV_Submit_European.xml')},
        # {'tradeIndex': 'FXOption_2',
        #  'tradeFile': os.path.join(base_dir, 'fxoption', 'py_FXOPTION_TRADE_New_A_To_MarkitSERV_Submit_American.xml')},
        # {'tradeIndex': 'FXNDO_1',
        #  'tradeFile': os.path.join(base_dir, 'fxndo', 'py_FXNDOPTION_TRADE_New_A_To_MarkitSERV_Submit_American.xml')},
        # {'tradeIndex': 'FXNDO_2',
        #  'tradeFile': os.path.join(base_dir, 'fxndo', 'py_FXNDOPTION_TRADE_New_A_To_MarkitSERV_Submit_European.xml')},
        # {'tradeIndex': 'FXBarrier_1',
        #  'tradeFile': os.path.join(base_dir, 'fxbarrier', 'py_FXBARRIEROPTION_TRADE_New_A_To_MarkitSERV_Submit_American.xml')},
        # {'tradeIndex': 'FXBarrier_2',
        #  'tradeFile': os.path.join(base_dir, 'fxbarrier', 'py_FXBARRIEROPTION_TRADE_New_A_To_MarkitSERV_Submit_European.xml')},
        # {'tradeIndex': 'FXNDBarrier_1',
        #  'tradeFile': os.path.join(base_dir, 'fxndbarrier', 'py_FXNDBARRIEROPTION_TRADE_New_A_To_MarkitSERV_Submit_American.xml')},
        # {'tradeIndex': 'FXNDBarrier_2',
        #  'tradeFile': os.path.join(base_dir, 'fxndbarrier', 'py_FXNDBARRIEROPTION_TRADE_New_A_To_MarkitSERV_Submit_European.xml')},
        # {'tradeIndex': 'FXDigitalOption_1',
        #  'tradeFile': os.path.join(base_dir, 'fxdigital', 'py_FXDIGITALOPTION_TRADE_New_A_To_MarkitSERV_Submit_American.xml')},
        # {'tradeIndex': 'FXDigitalOption_2',
        #  'tradeFile': os.path.join(base_dir, 'fxdigital', 'py_FXDIGITALOPTION_TRADE_New_A_To_MarkitSERV_Submit_European.xml')},
        # {'tradeIndex': 'FXSpot_1',
        #  'tradeFile': os.path.join(base_dir, 'fxspot', 'py_FXSPOT_TRADE_New_A_To_MarkitSERV_Submit.xml')},
        # {'tradeIndex': 'FXForward_1',
        #  'tradeFile': os.path.join(base_dir, 'fxforward', 'py_FXFORWARD_TRADE_New_A_To_MarkitSERV_Submit.xml')},
        # {'tradeIndex': 'FXNDForward_1',
        # 'tradeFile': os.path.join(base_dir, 'fxndf', 'py_FXNDF_TRADE_New_A_To_MarkitSERV_Submit.xml')},
    ]

    fields_ptecommonfields_Invalid = [
        {'dataIndex': 'TransactionType_1',
         'dataUpdates':{'Transaction Type Amendment': 'something'},
         'response_data': {
             'Reason Code': '2A001',
             'Description': 'InvalidXmlError',
             'CDATA Message Id': ''}},

        {'dataIndex': 'TradeReferenceNumber_1', 'dataUpdates':
            {'tradeId_TradeRefNbr': 'something123'},
         'response_data': {
             'Reason Code': '3A002',
             'Description': 'Unable to handle the request Trade Event : Amendment with ID : something123',
             'CDATA Message Id': ''}},
        {'dataIndex': 'EffectiveDate_Format', 'dataUpdates':
            {'Effective Date': '11-04-2016'},
            'response_data': {
             'Reason Code': '2A001',
             'Description': 'InvalidXmlError',
             'CDATA Message Id': ''}},
        {'dataIndex': 'EffectiveDate_Year_1', 'dataUpdates':
            {'Effective Date': '0000-04-11'},
            'response_data': {
             'Reason Code': '2A001',
             'Description': 'InvalidXmlError',
             'CDATA Message Id': ''}},
        {'dataIndex': 'EffectiveDate_Year_2', 'dataUpdates':
            {'Effective Date': '9999-04-11'},
            'response_data': {
             'Reason Code': '2A001',
             'Description': 'InvalidXmlError',
             'CDATA Message Id': ''}},
        {'dataIndex': 'EffectiveDate_Month_1', 'dataUpdates':
            {'Effective Date': '2016-13-11'},
            'response_data': {
             'Reason Code': '2A001',
             'Description': 'InvalidXmlError',
             'CDATA Message Id': ''}},
        {'dataIndex': 'EffectiveDate_Month_2', 'dataUpdates':
            {'Effective Date': '2016-00-11'},
            'response_data': {
             'Reason Code': '2A001',
             'Description': 'InvalidXmlError',
             'CDATA Message Id': ''}},
        {'dataIndex': 'EffectiveDate_Day_1', 'dataUpdates':
            {'Effective Date': '2016-12-32'},
           'response_data': {
             'Reason Code': '2A001',
             'Description': 'InvalidXmlError',
             'CDATA Message Id': ''}},
        {'dataIndex': 'EffectiveDate_Day_2', 'dataUpdates':
            {'Effective Date': '2016-12-00'},
            'response_data': {
             'Reason Code': '2A001',
             'Description': 'InvalidXmlError',
             'CDATA Message Id': ''}}
        ]

    trade_updates = [
        {'dataIndex': 1, 'dataUpdates': {}},
    ]

    combined_ = DataCombinations(fx_trade_data, trade_updates)
    ptecommonfields_Invalid_combinations = DataCombinations(fx_trade_data, fields_ptecommonfields_Invalid)

    @istest
    @test_level('Functional')
    @story(['MCPD-559'])
    @epic(['MCPD-556'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('PTE: Cancellation')
    @submission('MQ')
    @validation('Data Fields')
    @scenario_type(['Negative'])
    @log_per_test
    @timed
    @data(*ptecommonfields_Invalid_combinations.combinations)
    def Field_PTECommonFields_Invalid(self, data_):
        """
        Updates specific  fields with invalid data and validates the error message.
        """
        self.log.info('Step 1: PartyA submits the required Amendment FpML to the system')
        t1, t2, c1, c2 = self.Submit_Confirmed_New_Trade(data_['tradeFile'])
        c3 = self.Submit_Cancellation_PTE_To_MQ(t1, self.Get_Trade_Ref_Number(c1), self.Get_Match_id(c1), updates=data_['dataUpdates'])
        self.log.info('Expected Result: Submitted ')

        self.log.info('Step 2: Capture the error returned by the system and verify ')
        m_id = self.Get_Value_From_Message(c3, 'Message Id')
        if 'response_data' in data_:
            if 'CDATA Message Id' in data_['response_data']:
                data_['response_data']['CDATA Message Id'] = m_id
            response_data = data_['response_data']
        else:
            response_data = {'Reason Code': '3A002',
                             'Description': 'Unable to handle the request Trade Event : Trade with ID : {0}'.format(
                                 m_id)}

        r1 = self.Get_Error_Response_From_MQ(**response_data)

        self.log.info('Expected Result: The system should return correct Error')
