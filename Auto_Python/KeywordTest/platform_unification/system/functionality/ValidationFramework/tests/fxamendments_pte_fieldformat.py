"""
Field Format and Length Validation Tests specific for FX PTE Amendment Actions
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
class AmendmentFieldValidation_FX_PTECommonFields(FunctionalLevelBase):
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


        {'dataIndex': 'MatchId_1', 'dataUpdates':
            {'Match Id': 'something123456789012345678'},
         'response_data': {
             'Reason Code': '2A006',
            'Description': 'BusinessValidationError',
            'CDATA Message Id': ''}},

     #TODO : Check Match_ID >24 characters once MCPC-430 implemented
    ]



    trade_updates = [
        {'dataIndex': 1, 'dataUpdates': {}},
    ]

    combined_ = DataCombinations(fx_trade_data, trade_updates)
    ptecommonfields_Invalid_combinations = DataCombinations(fx_trade_data, fields_ptecommonfields_Invalid)


    @istest
    @disabled
    @test_level('Functional')
    @story(['MCPD-559'])
    @epic(['MCPD-556'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('PTE: Amendment')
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
        a1 = self.Submit_Amendment_Trade_To_MQ(t1, self.Get_Trade_Ref_Number(c1), self.Get_Match_id(c1), updates=data_['dataUpdates'])
        self.log.info('Expected Result: Submitted ')

        self.log.info('Step 2: Capture the error returned by the system and verify ')
        m_id = self.Get_Value_From_Message(a1, 'Message Id')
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



    #TODO: Need to be modified or removed based on BA Analysis for MCPC-434
    @istest
    @test_level('Functional')
    @story(['MCPD-559'])
    @epic(['MCPD-556'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('PTE: Amendment')
    @submission('MQ')
    @validation('Data Fields')
    @scenario_type(['Positive'])
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def Field_PTECommonFields_TRNSupplementUnique(self, data_):
        """
        Check for unique value in TRN Field
        """
        self.log.info('Step 1: Applying data update to Amendment trade and submitting via MQ and make it confirmed')
        self.log.info('Expected Result : Trade Submitted')
        t1, t2, c1, c2 = self.Submit_Confirmed_New_Trade(data_['tradeFile'])

        a1 = self.Submit_Amendment_Trade_To_MQ(t1, self.Get_Trade_Ref_Number(c1), self.Get_Match_id(c1))
        a2 = self.Submit_Amendment_Trade_To_MQ(a1,self.Get_Trade_Ref_Number(c2), self.Get_Match_id(c2),switch_party=True)

        self.log.info('Step 2 : Submit same value for TRN Supplement again for Party B ')
        modifications={'data_updates':{'Trade Reference Number Supplement' : self.Get_Value_From_Message(a1,'Trade Reference Number Supplement')},
                     'response_data':
                      { 'Reason Code': '2A001',
                        'Description': 'InvalidXmlError',
                        'CDATA Message Id': ''}}
        a3 = self.Submit_Amendment_Trade_To_MQ(a1, self.Get_Trade_Ref_Number(c1),self.Get_Match_id(c1))
        a4 = self.Submit_Modified_Trade_To_MQ(a3,modifications['data_updates'])

        m_id = self.Get_Value_From_Message(a1, 'Message Id')
        if 'response_data' in modifications:
            if 'CDATA Message Id' in modifications['response_data']:
                modifications['response_data']['CDATA Message Id'] = m_id
            response_data = modifications['response_data']
        else:
            response_data = {'Reason Code': '3A002',
                             'Description': 'Unable to handle the request Trade Event : Trade with ID : {0}'.format(m_id)}

        r1 = self.Get_Error_Response_From_MQ(**response_data)

    @istest
    @disabled
    @test_level('Functional')
    @story(['MCPD-559'])
    @epic(['MCPD-556'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('PTE: Amendment')
    @submission('MQ')
    @validation('Data Fields')
    @scenario_type(['Positive'])
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def Field_PTECommonFields_TransactionType_numberInvalidValue(self, data_):
        """
        Check for if we change transaction type from text to integer it should throw validation error
        """
        self.log.info('Step 1: Applying data update to Amendment trade and submitting via MQ')
        self.log.info('Expected Result : Trade Submitted')
        t1, t2, c1, c2 = self.Submit_Confirmed_New_Trade(data_['tradeFile'])
        a1 = self.Submit_Amendment_Trade_To_MQ(t1, self.Get_Trade_Ref_Number(c1), self.Get_Match_id(c1))

        xml = self.get_msg(from_=a1)
        xml.rename_node('//fpml:amendment', 'amendment1')
        m1=xml.to_xml()

        modifications= {'response_data':
                            {'Reason Code': '2A001',
                            'Description': 'InvalidXmlError',
                            'CDATA Message Id': ''}}
        a2 = self.Submit_Modified_Trade_To_MQ(m1)



        self.log.info('Step 2: Check that validation error is thrown for transaction type')
        m_id = self.Get_Value_From_Message(a2, 'Message Id')
        if 'response_data' in modifications:
            if 'CDATA Message Id' in modifications['response_data']:
                    modifications['response_data']['CDATA Message Id'] = m_id
            response_data = modifications['response_data']
        else:
            response_data = {'Reason Code': '3A002',
                             'Description': 'Unable to handle the request Trade Event : Trade with ID : {0}'.format(
                                 m_id)}

        r1 = self.Get_Error_Response_From_MQ(**response_data)
        self.log.info('Expected Result: validation error is thrown for transaction type')


    @istest
    @disabled
    @jira_issue('MCPC-58')
    @test_level('Functional')
    @epic(['MCPD-556'])
    @story(['MCPD-559'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('PTE: Amendment')
    @submission('MQ')
    @scenario_type('Negative')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def MCPC_58_Amendment_Submit_Full_TradeRefNbrSupplement_invalidLength(self,data_):
        """
        On PTE, Submit invalid TRNSupplement value

        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) Initial trade FpML required for submission is available
        d) Confirmed matched FX Option trades should be available
        """

        self.log.info('Step 1: PartyA and Party B submits a Confirmed trade.')

        t1, t2, c1, c2 = self.Submit_Confirmed_New_Trade(data_['tradeFile'])

        #Fetch the Trade Id [Alphanumeric (30)] from t1
        trade_id = self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')

        modifications = {'dataupdates':{'Trade Reference Number Supplement': trade_id[::-1]},
                         'response_data':
                                 {'Reason Code': '2A007',
                                  'Description': 'BusinessValidationError',
                                 'CDATA Message Id': ''}}

        self.log.info('Step 2: PartyA: Submit an Amendment on Confirmed FX Option trade to PartyB.')

        a1 = self.Submit_Amendment_Trade_To_MQ(t1, self.Get_Trade_Ref_Number(c1) , self.Get_Match_id(c1))

        self.log.info('Step 3: PartyA: Submit an Modified Amendment and updates the Trade RefNbr Supplement to be more than 16 in length .')

        a2 = self.Submit_Modified_Trade_To_MQ(a1, modifications['dataupdates'])

        m_id = self.Get_Value_From_Message(a2, 'Message Id')
        if 'response_data' in  modifications:
                if 'CDATA Message Id' in  modifications['response_data']:
                    modifications['response_data']['CDATA Message Id'] = m_id
                response_data =  modifications['response_data']
        else:
               response_data = {'Reason Code': '3A002',
                                'Description': 'Unable to handle the request Trade Event : Trade with ID : {0}'.format(m_id)}

        r1 = self.Get_Error_Response_From_MQ(**response_data)



@istest
@matching_data
class FieldValidation_FX_PTEEconomics(FunctionalLevelBase):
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
         'tradeFile': os.path.join(base_dir, 'fxbarrier','py_FXBARRIEROPTION_TRADE_New_A_To_MarkitSERV_Submit_American.xml')},
        {'tradeIndex': 'FXBarrier_2',
         'tradeFile': os.path.join(base_dir, 'fxbarrier','py_FXBARRIEROPTION_TRADE_New_A_To_MarkitSERV_Submit_European.xml')},
        {'tradeIndex': 'FXNDBarrier_1',
         'tradeFile': os.path.join(base_dir, 'fxndbarrier','py_FXNDBARRIEROPTION_TRADE_New_A_To_MarkitSERV_Submit_American.xml')},
        {'tradeIndex': 'FXNDBarrier_2',
         'tradeFile': os.path.join(base_dir, 'fxndbarrier','py_FXNDBARRIEROPTION_TRADE_New_A_To_MarkitSERV_Submit_European.xml')},
        {'tradeIndex': 'FXDigitalOption_1',
         'tradeFile': os.path.join(base_dir, 'fxdigital','py_FXDIGITALOPTION_TRADE_New_A_To_MarkitSERV_Submit_American.xml')},
        {'tradeIndex': 'FXDigitalOption_2',
         'tradeFile': os.path.join(base_dir, 'fxdigital','py_FXDIGITALOPTION_TRADE_New_A_To_MarkitSERV_Submit_European.xml')},
        {'tradeIndex': 'FXSpot_1',
         'tradeFile': os.path.join(base_dir, 'fxspot', 'py_FXSPOT_TRADE_New_A_To_MarkitSERV_Submit.xml')},
        {'tradeIndex': 'FXForward_1',
         'tradeFile': os.path.join(base_dir, 'fxforward', 'py_FXFORWARD_TRADE_New_A_To_MarkitSERV_Submit.xml')},
        {'tradeIndex': 'FXNDForward_1',
         'tradeFile': os.path.join(base_dir, 'fxndf', 'py_FXNDF_TRADE_New_A_To_MarkitSERV_Submit.xml')},
    ]

    fields_pteeconomics_Invalid = [

        {'dataIndex': '1_1', 'dataUpdates':
            {'Post Trade Transaction Date': '11-04-2016'},
         'response_data': {
             'Reason Code': '2A001',
             'Description': 'InvalidXmlError',
             'CDATA Message Id': ''}},

        {'dataIndex': '1_2', 'dataUpdates':
            {'Post Trade Transaction Date': '0000-11-04'},
         'response_data': {
             'Reason Code': '2A001',
             'Description': 'InvalidXmlError',
             'CDATA Message Id': ''}},

        {'dataIndex': '1_3', 'dataUpdates':
            {'Post Trade Transaction Date': '2016-13-04'},
         'response_data': {
             'Reason Code': '2A001',
             'Description': 'InvalidXmlError',
             'CDATA Message Id': ''}},

        {'dataIndex': '1_4', 'dataUpdates':
            {'Post Trade Transaction Date': '2016-00-04'},
         'response_data': {
             'Reason Code': '2A001',
             'Description': 'InvalidXmlError',
             'CDATA Message Id': ''}},

        {'dataIndex': '1_5', 'dataUpdates':
            {'Post Trade Transaction Date': '2016-11-32'},
         'response_data': {
             'Reason Code': '2A001',
             'Description': 'InvalidXmlError',
             'CDATA Message Id': ''}},

        {'dataIndex': '1_6', 'dataUpdates':
            {'Post Trade Transaction Date': '2016-05-00'},
         'response_data': {
             'Reason Code': '2A001',
             'Description': 'InvalidXmlError',
             'CDATA Message Id': ''}},

        {'dataIndex': '2_1', 'dataUpdates':
            {'Post Trade Effective Date': '11-04-2016'},
         'response_data': {
             'Reason Code': '2A001',
             'Description': 'InvalidXmlError',
             'CDATA Message Id': ''}},

        {'dataIndex': '2_2', 'dataUpdates':
            {'Post Trade Effective Date': '0000-11-04'},
         'response_data': {
             'Reason Code': '2A001',
             'Description': 'InvalidXmlError',
             'CDATA Message Id': ''}},

        {'dataIndex': '2_3', 'dataUpdates':
           {'Post Trade Effective Date': '2016-13-04'},
         'response_data': {
             'Reason Code': '2A001',
             'Description': 'InvalidXmlError',
             'CDATA Message Id': ''}},

        {'dataIndex': '2_4', 'dataUpdates':
            {'Post Trade Effective Date': '2016-00-04'},
         'response_data': {
             'Reason Code': '2A001',
             'Description': 'InvalidXmlError',
             'CDATA Message Id': ''}},

        {'dataIndex': '2_5', 'dataUpdates':
           {'Post Trade Effective Date': '2016-11-32'},
         'response_data': {
             'Reason Code': '2A001',
             'Description': 'InvalidXmlError',
             'CDATA Message Id': ''}},

        {'dataIndex': '2_6', 'dataUpdates':
            {'Post Trade Effective Date': '2016-05-00'},
         'response_data': {
             'Reason Code': '2A001',
             'Description': 'InvalidXmlError',
            'CDATA Message Id': ''}},

    ]



    pteeconomics_Invalid_combinations = DataCombinations(fxoptions_trade_data, fields_pteeconomics_Invalid)


    @istest
    @test_level('Functional')
    @story(['MCPD-559'])
    @epic(['MCPD-556'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('PTE: Amendment')
    @submission('MQ')
    @validation('Data Fields')
    @scenario_type(['Negative'])
    @log_per_test
    @timed
    @data(*pteeconomics_Invalid_combinations.combinations)
    def Field_PTEEconomics(self, data_):
        """
        Updates specific  fields with invalid data and validates the error message.
        """
        self.log.info('Step 1: PartyA submits the required Amendment FpML to the system')
        t1, t2, c1, c2 = self.Submit_Confirmed_New_Trade(data_['tradeFile'])
        a1 = self.Submit_Amendment_Trade_To_MQ(t1, self.Get_Trade_Ref_Number(c1), self.Get_Match_id(c1), updates=data_['dataUpdates'])
        self.log.info('Expected Result: Submitted ')

        self.log.info('Step 2: Capture the error returned by the system and verify ')
        m_id = self.Get_Value_From_Message(a1, 'Message Id')
        if 'response_data' in data_:
            if 'CDATA Message Id' in data_['response_data']:
                data_['response_data']['CDATA Message Id'] = m_id
            response_data = data_['response_data']
        else:
            response_data = {'Reason Code': '3A002',
                             'Description': 'Unable to handle the request Trade Event : Trade with ID : {0}'.format(
                                 m_id)}

        r1 = self.Get_Error_Response_From_MQ(**response_data)



@istest
@matching_data
class FieldValidation_FXOption_PTEFee(FunctionalLevelBase):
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
         'tradeFile': os.path.join(base_dir, 'fxbarrier','py_FXBARRIEROPTION_TRADE_New_A_To_MarkitSERV_Submit_American.xml')},
        {'tradeIndex': 'FXBarrier_2',
         'tradeFile': os.path.join(base_dir, 'fxbarrier','py_FXBARRIEROPTION_TRADE_New_A_To_MarkitSERV_Submit_European.xml')},
        {'tradeIndex': 'FXNDBarrier_1',
         'tradeFile': os.path.join(base_dir, 'fxndbarrier','py_FXNDBARRIEROPTION_TRADE_New_A_To_MarkitSERV_Submit_American.xml')},
        {'tradeIndex': 'FXNDBarrier_2',
         'tradeFile': os.path.join(base_dir, 'fxndbarrier','py_FXNDBARRIEROPTION_TRADE_New_A_To_MarkitSERV_Submit_European.xml')},
        {'tradeIndex': 'FXDigitalOption_1',
         'tradeFile': os.path.join(base_dir, 'fxdigital','py_FXDIGITALOPTION_TRADE_New_A_To_MarkitSERV_Submit_American.xml')},
        {'tradeIndex': 'FXDigitalOption_2',
         'tradeFile': os.path.join(base_dir, 'fxdigital','py_FXDIGITALOPTION_TRADE_New_A_To_MarkitSERV_Submit_European.xml')},
        {'tradeIndex': 'FXSpot_1',
         'tradeFile': os.path.join(base_dir, 'fxspot', 'py_FXSPOT_TRADE_New_A_To_MarkitSERV_Submit.xml')},
        {'tradeIndex': 'FXForward_1',
         'tradeFile': os.path.join(base_dir, 'fxforward', 'py_FXFORWARD_TRADE_New_A_To_MarkitSERV_Submit.xml')},
        {'tradeIndex': 'FXNDForward_1',
         'tradeFile': os.path.join(base_dir, 'fxndf', 'py_FXNDF_TRADE_New_A_To_MarkitSERV_Submit.xml')},
    ]

    fields_ptefee_Invalid = [
        {'dataIndex': '1_1',
         'dataUpdates':{'Post Trade Payment Amount': -123456},
         'response_data': {
                'Reason Code': '2A001',
                'Description': 'InvalidXmlError',
                'CDATA Message Id': ''}},


      #TODO : Bug MCPC-388
     #   {'dataIndex': '1_2',
     #    'dataUpdates': {'Post Trade Payment Amount': 12345678901234561},
     #    'response_data': {
     #        'Reason Code': '2A001',
     #        'Description': 'InvalidXmlError',
     #        'CDATA Message Id': ''}},

        {'dataIndex': '1_3', 'dataUpdates':
            {'Post Trade Payment Amount': 123456789012345.123456},
         'response_data': {
             'Reason Code': '2A001',
             'Description': 'InvalidXmlError',
             'CDATA Message Id': ''}},


       #TODO : Bug MCPC-388
       # {'dataIndex': '2_1', 'dataUpdates':
        #    {'Post Trade Payment Currency': 'ABC'},
        # 'response_data': {
        #      'Reason Code': '2A001',
        #       'Description': 'InvalidXmlError',
        #      'CDATA Message Id': ''}},

      # TODO : Bug MCPC-388
      #  {'dataIndex': '2_2', 'dataUpdates':
       #     {'Post Trade Payment Currency': ' '},
       #  'response_data': {
      #         'Reason Code': '2A001',
      #          'Description': 'InvalidXmlError',
      #         'CDATA Message Id': ''}},

        {'dataIndex': '3_1', 'dataUpdates':
            {'Post Trade Payment Date': '11-04-2016'},
         'response_data': {
               'Reason Code': '2A001',
                'Description': 'InvalidXmlError',
               'CDATA Message Id': ''}},

        {'dataIndex': '3_2', 'dataUpdates':
            {'Post Trade Payment Date': '0000-11-04'},
         'response_data': {
             'Reason Code': '2A001',
             'Description': 'InvalidXmlError',
             'CDATA Message Id': ''}},

        {'dataIndex': '3_3', 'dataUpdates':
            {'Post Trade Payment Date': '2016-13-04'},
         'response_data': {
             'Reason Code': '2A001',
             'Description': 'InvalidXmlError',
             'CDATA Message Id': ''}},

        {'dataIndex': '3_4', 'dataUpdates':
            {'Post Trade Payment Date': '2016-00-04'},
         'response_data': {
             'Reason Code': '2A001',
             'Description': 'InvalidXmlError',
             'CDATA Message Id': ''}},

        {'dataIndex': '3_5', 'dataUpdates':
            {'Post Trade Payment Date': '2016-11-32'},
         'response_data': {
             'Reason Code': '2A001',
             'Description': 'InvalidXmlError',
             'CDATA Message Id': ''}},

        {'dataIndex': '3_6', 'dataUpdates':
            {'Post Trade Payment Date': '2016-05-00'},
         'response_data': {
             'Reason Code': '2A001',
            'Description': 'InvalidXmlError',
             'CDATA Message Id': ''}},

        {'dataIndex': '4_1', 'dataUpdates':
            {'Post Trade Payment Payer': 'something'},
         'response_data': {
              'Reason Code': '2A001',
             'Description': 'InvalidXmlError',
             'CDATA Message Id': ''}},

        {'dataIndex': '4_2', 'dataUpdates':
            {'Post Trade Payment Payer': '   '},
         'response_data': {
             'Reason Code': '2A001',
             'Description': 'InvalidXmlError',
             'CDATA Message Id': ''}},


        {'dataIndex': '5_1', 'dataUpdates':
            {'Post Trade Payment Receiver': 'something'},
         'response_data': {
             'Reason Code': '2A001',
             'Description': 'InvalidXmlError',
             'CDATA Message Id': ''}},

        {'dataIndex': '5_2', 'dataUpdates':
            {'Post Trade Payment Receiver': '  '},
         'response_data': {
             'Reason Code': '2A001',
             'Description': 'InvalidXmlError',
             'CDATA Message Id': ''}},



    ]

    fields_ptefee_valid = [

        {'dataIndex': '1_1', 'dataUpdates':{'Post Trade Payment Amount': 123456789012345}},
        {'dataIndex': '1_2', 'dataUpdates':{'Post Trade Payment Amount': 123456789012345.12345}},
        {'dataIndex': '1_3', 'dataUpdates':{'Post Trade Payment Amount': 0}},
    ]

    trade_updates = [
        {'dataIndex': 1, 'dataUpdates': {}},
    ]

    combined_ = DataCombinations(fxoptions_trade_data, trade_updates)
    ptefee_combinations_valid = DataCombinations(fxoptions_trade_data, fields_ptefee_valid)
    ptefee_combinations_Invalid = DataCombinations(fxoptions_trade_data, fields_ptefee_Invalid)

    @istest
    @test_level('Functional')
    @story(['MCPD-559'])
    @epic(['MCPD-556'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('PTE: Amendment')
    @submission('MQ')
    @validation('Data Fields')
    @scenario_type(['Positive'])
    @log_per_test
    @timed
    @data(*ptefee_combinations_valid.combinations)
    def Field_PTEFee_valid(self, data_):
        """
        Updates specific  fields with valid data and validates the error message.
        """
        self.log.info('Step 1: Applying data update to Amendment trade and submitting via MQ')
        self.log.info('Expected Result : Trade Submitted')
        t1, t2, c1, c2 = self.Submit_Confirmed_New_Trade(data_['tradeFile'])

        a1 = self.Submit_Amendment_Trade_To_MQ(t1, self.Get_Trade_Ref_Number(c1), self.Get_Match_id(c1), updates=data_['dataUpdates'])

        self.log.info('Step 2: Check that trade goes in Unconfirmed state')
        self.log.info('Expected Result: Trade should be in Unconfirmed state with no Error')
        response_data = {'Status': 'Unconfirmed',
                         'SendTo': self.Get_Value_From_Message(a1, 'SentBy'),
                         'amendment_assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(a1, 'tradeId_TradeRefNbr'),
                         'trade_type':'amendment'
                         }

        r1 = self.Get_Response_Message_From_MQ(**response_data)

    @istest
    @test_level('Functional')
    @story(['MCPD-559'])
    @epic(['MCPD-556'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('PTE: Amendment')
    @submission('MQ')
    @validation('Data Fields')
    @scenario_type(['Negative'])
    @log_per_test
    @timed
    @data(*ptefee_combinations_Invalid.combinations)
    def Field_PTEFee_Invalid(self, data_):
        """
        Updates specific  fields with invalid data and validates the error message.
        """
        self.log.info('Step 1: PartyA submits the required Amendment FpML to the system')
        t1, t2, c1, c2 = self.Submit_Confirmed_New_Trade(data_['tradeFile'])
        a1 = self.Submit_Amendment_Trade_To_MQ(t1, self.Get_Trade_Ref_Number(c1), self.Get_Match_id(c1), updates=data_['dataUpdates'])
        self.log.info('Expected Result: Submitted ')

        self.log.info('Step 2: Capture the error returned by the system and verify ')
        m_id = self.Get_Value_From_Message(a1, 'Message Id')
        if 'response_data' in data_:
            if 'CDATA Message Id' in data_['response_data']:
                data_['response_data']['CDATA Message Id'] = m_id
            response_data = data_['response_data']
        else:
            response_data = {'Reason Code': '3A002',
                             'Description': 'Unable to handle the request Trade Event : Trade with ID : {0}'.format(m_id)}

        r1 = self.Get_Error_Response_From_MQ(**response_data)

    @istest
    @test_level('Functional')
    @story(['MCPD-559'])
    @epic(['MCPD-556'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('PTE: Amendment')
    @submission('MQ')
    @validation('Data Fields')
    @scenario_type(['Negative'])
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def Field_PTEFee_Invalid_PostTradePayerEqualsReceiver(self, data_):
        """
        Updates specific  fields with invalid data and validates the error message.
        """
        self.log.info('Step 1: PartyA submits the required Amendment FpML to the system with same value in Post trade payment payer and receiver field')
        t1, t2, c1, c2 = self.Submit_Confirmed_New_Trade(data_['tradeFile'])
        modifications={'data_updates': {'Post Trade Payment Payer': self.Get_Value_From_Message(t1,'SendTo')},
            'response_data': {
            'Reason Code': '2A001',
            'Description': 'InvalidXmlError',
            'CDATA Message Id': ''}}
        a1 = self.Submit_Amendment_Trade_To_MQ(t1, self.Get_Trade_Ref_Number(c1), self.Get_Match_id(c1),updates=modifications['data_updates'])
        self.log.info('Expected Result: Submitted ')

        self.log.info('Step 2: Capture the error returned by the system and verify ')
        m_id = self.Get_Value_From_Message(a1, 'Message Id')
        if 'response_data' in data_:
            if 'CDATA Message Id' in data_['response_data']:
                data_['response_data']['CDATA Message Id'] = m_id
            response_data = data_['response_data']
        else:
            response_data = {'Reason Code': '3A002',
                             'Description': 'Unable to handle the request Trade Event : Trade with ID : {0}'.format(
                                 m_id)}

        r1 = self.Get_Error_Response_From_MQ(**response_data)
