import os
from ddt import data
from core.test_decorators import test_level, timed, log_per_test
from core.utils import assertEqual
from nose.tools import istest
from platform_unification.common.base import FunctionalLevelBase
from platform_unification.common.matching_tools import matching_data, DataCombinations, generate_deal_rate
from platform_unification.common.pu_test_decorators import (story, epic, system_type, system_function, submission,
                                                            system_workflow, validation, disabled, scenario_type, jira_issue,
                                                            subtask)
from platform_unification.common.env_config import env_config


base_dir = os.path.join(env_config.trade_msg_base_path, 'fx')


@istest
@matching_data
class FpMLRequestMessageValidation_FXDigital(FunctionalLevelBase):
    trade_data = [
        {'tradeIndex': 'FxDigital',
         'tradeFile': os.path.join(base_dir, 'fxdigital', 'py_FXDIGITALOPTION_TRADE_New_A_To_MarkitSERV_OTCMathcingEnvelopeError.xml')},
    ]

    trade_updates = [
        {'dataIndex': 1,'dataUpdates': {},
         'response_data':{'Reason Code': '1A002',
                         'Description': 'ProductTypeNotSupported',
                         'CDATA Message Id': ''}}
    ]

    combined_ = DataCombinations(trade_data, trade_updates)

    def __init__(self):
        super(FpMLRequestMessageValidation_FXDigital, self).__init__()

    @istest
    @jira_issue('MCPD-1142')
    @test_level('Functional')
    @epic(['MCPD-307'])
    @story(['MCPD-99'])
    @subtask(['MCPC-181'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('Bilateral Trade')
    @submission('MQ')
    @validation('Schema-v1.2(FX)')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def Validation_FPML_MessageVersion(self, data_):
        """
        System correctly validates the FpML with FpML schema dtermined from OTC_matchin/OTC_RM message version not supported and produce the error response

        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) Initial trade FpML required for submission is available
        """

        self.log.info('Step 1: PartyA submits the required FpML to the system')
        t1 = self.Submit_New_Trade_To_MQ(data_['tradeFile'], data_['dataUpdates'])
        m_id = self.Get_Value_From_Message(t1, 'Message Id')

        if 'response_data' in data_:
            if 'CDATA Message Id' in data_['response_data']:
                data_['response_data']['CDATA Message Id'] = m_id
            response_data = data_['response_data']
        else:
            response_data = {'Reason Code':      '3A002',
                             'Description':      'Unable to handle the request Trade Event : Trade with ID : {0}'.format(m_id)}

        r1 = self.Get_Error_Response_From_MQ(**response_data)
        self.log.info('Expected Result: System produces the error as the request FpML message references an unsupported schema')

@istest
@matching_data
class Validation_Normalise_FXDigital(FunctionalLevelBase):
    trade_data = [
        {'tradeIndex': 'FxDigital_1',
         'tradeFile': os.path.join(base_dir, 'fxdigital', 'py_FXDIGITALOPTION_TRADE_New_A_To_MarkitSERV_Submit_European.xml')},
    ]

    trade_updates = [
        {'dataIndex': 1,'dataUpdates': {'isCorrection': '12345'},
         'response_data':{'Reason Code': '2A001',
                         'Description': 'InvalidXmlError',
                         'CDATA Message Id': ''}},
        {'dataIndex': 2, 'dataUpdates': {'Creation Timestamp': '20110202'},
         'response_data':{'Reason Code': '2A001',
                         'Description': 'InvalidXmlError',
                         'CDATA Message Id': ''}},
        {'dataIndex': 3, 'dataUpdates': {'sequenceNumber': 'A'},
         'response_data':{'Reason Code': '2A001',
                         'Description': 'InvalidXmlError',
                         'CDATA Message Id': ''}},
        {'dataIndex': 4, 'dataUpdates': {'partyTradeIdentifier_partyReference': '123'},
         'response_data':{'Reason Code': '2A001',
                         'Description': 'InvalidXmlError',
                         'CDATA Message Id': ''}},
    ]

    combined_ = DataCombinations(trade_data, trade_updates)

    def __init__(self):
        super(Validation_Normalise_FXDigital, self).__init__()

    @istest
    @jira_issue('MCPD-1190')
    @test_level('Functional')
    @epic(['MCPD-307'])
    @story(['MCPD-99'])
    @subtask(['MCPC-181'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('Bilateral Trade')
    @submission('MQ')
    @validation('Schema-v1.2(FX)')
    @scenario_type(['Negative'])
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def Validation_Normalise(self, data_):
        """
        Verify that system produces error for field values that aren't the type as expected and key fields are missing.

        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) Initial trade FpML required for submission is available with  missing valid field type and key fields
        """
        self.log.info('Step 1: PartyA submits the required FpML to the system')
        t1 = self.Submit_New_Trade_To_MQ(data_['tradeFile'], data_['dataUpdates'])
        self.log.info('Expected Result: System produces the error as it does contain error for Normalisation(key fileds are missing and field values are of unexpected type)')

        self.log.info('Step 2: Capture the error returned by the system and verify that correct Reason code, Field Location, Error Description and Validation Rule ID are returned.')
        m_id = self.Get_Value_From_Message(t1, 'Message Id')

        if 'response_data' in data_:
            if 'CDATA Message Id' in data_['response_data']:
                data_['response_data']['CDATA Message Id'] = m_id
            response_data = data_['response_data']
        else:
            response_data = {'Reason Code':      '3A002',
                             'Description':      'Unable to handle the request Trade Event : Trade with ID : {0}'.format(m_id)}

        r1 = self.Get_Error_Response_From_MQ(**response_data)
        self.log.info('Expected Result: The system should return correct Reason code, Field Location, Error Description and Validation Rule ID as expected.')


@istest
@matching_data
class Validation_XML_Schema_FXDigital(FunctionalLevelBase):
    trade_data = [
        {'tradeIndex': 'FxDigital_1',
         'tradeFile': os.path.join(base_dir, 'fxdigital', 'py_FXDIGITAL_TRADE_New_A_To_MarkitSERV_FPMLStructureError.xml')},
    ]

    trade_updates = [
        {'dataIndex': 1,'dataUpdates': {},
         'response_data':{'Reason Code': '2A001',
                         'Description': 'InvalidXmlError',
                         'CDATA Message Id': ''}}
    ]

    combined_ = DataCombinations(trade_data, trade_updates)

    def __init__(self):
        super(Validation_XML_Schema_FXDigital, self).__init__()

    @istest
    @jira_issue('MCPD-1231')
    @test_level('Functional')
    @epic(['MCPD-307'])
    @story(['MCPD-99'])
    @subtask(['MCPC-181'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('Bilateral Trade')
    @submission('MQ')
    @validation('Schema-v1.2(FX)')
    @scenario_type(['Negative'])
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def Validation_XML_Schema(self, data_):
        """
        System accepts the FpML with correct FpML schema, validates the FpML against supported XML schema and produces the error.

        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) Initial trade FpML required for submission is available with correct FpML schema determined from OTC_Matchin/OTC_RM message version
        """
        self.log.info('Step 1: PartyA submits the required FpML to the system')
        t1 = self.Submit_New_Trade_To_MQ(data_['tradeFile'], data_['dataUpdates'])

        m_id = self.Get_Value_From_Message(t1, 'Message Id')

        if 'response_data' in data_:
            if 'CDATA Message Id' in data_['response_data']:
                data_['response_data']['CDATA Message Id'] = m_id
            response_data = data_['response_data']
        else:
            response_data = {'Reason Code':      '3A002',
                             'Description':      'Unable to handle the request Trade Event : Trade with ID : {0}'.format(m_id)}

        r1 = self.Get_Error_Response_From_MQ(**response_data)
        self.log.info('Expected Result: The system should return correct Reason code, Field Location, Error Description and Validation Rule ID as expected.')

        self.log.info('Expected Result: System produces the error as the request FpML message fails the XML schema validation')


@istest
@matching_data
class Validation_BusinessLogic_Enrichments_NoError_FXDigital(FunctionalLevelBase):
    trade_data = [
        {'tradeIndex': 'FxDigital_1',
         'tradeFile': os.path.join(base_dir, 'fxdigital', 'py_FXDIGITALOPTION_TRADE_New_A_To_MarkitSERV_Submit_European.xml')},
        {'tradeIndex': 'FxDigital_2',
         'tradeFile': os.path.join(base_dir, 'fxdigital', 'py_FXDIGITALOPTION_TRADE_New_A_To_MarkitSERV_Submit_American.xml')},
    ]

    trade_updates = [
        {'dataIndex': 1, 'dataUpdates': {}}
    ]

    combined_ = DataCombinations(trade_data, trade_updates)

    def __init__(self):
        super(Validation_BusinessLogic_Enrichments_NoError_FXDigital, self).__init__()

    @istest
    @test_level('Functional')
    @epic(['MCPD-307'])
    @story(['MCPD-99'])
    @subtask(['MCPC-181'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('Bilateral Trade')
    @submission('MQ')
    @validation('Schema-v1.2(FX)')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def Validation_BusinessLogic_Enrichments_NoError(self, data_):
        """
        Verify that system produces no error if the FpML submitted to the system passed all the validations meant for FpML requests

        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) An initial Valid trade FpML is required which satisfies all the validations.
        """
        self.log.info('Step 1: PartyA submits the required FpML to the system')
        self.log.info('Expected Result: System produces no error for FpML validations ')
        t1 = self.Submit_New_Trade_To_MQ(data_['tradeFile'], data_['dataUpdates'])

        self.log.info('Step 2: Check that no Reason code, Field Location, Error Description and Validation Rule ID are returned.')

        #Positive test, hence no error message should be found
        response_data = {'status':      'Unconfirmed',
                         'sendTo':      self.Get_Value_From_Message(t1, 'SentBy'),
                         'tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}
        r1 = self.Get_Response_Message_From_MQ(**response_data)
        self.log.info('Expected Result: No Reason code, Field Location, Error Description and Validation Rule ID are returned as expected')


@istest
@matching_data
class BusinessValidateRequest_FieldOptionalityError_FXDigital_American(FunctionalLevelBase):
    trade_data = [
        {'tradeIndex': 'FxDigital_1',
         'tradeFile': os.path.join(base_dir, 'fxdigital', 'py_FXDIGITALOPTION_TRADE_New_A_To_MarkitSERV_Submit_American.xml')}
    ]

    trade_updates = [
        {'dataIndex': 1, 'dependentfield': ['Commencement Date'],
         'remove_node':['Commencement Date'],
         'response_data':{'Reason Code': '2A001',
                         'Description': 'InvalidXmlError',
                         'CDATA Message Id': ''}},
       {'dataIndex': 2, 'dependentfield': ['Barrier 1 Window Start Time', 'Barrier 1 Window End Date'],
        'remove_node':['Barrier 1 Window Start Date'],
        'response_data':{'Reason Code': '2A001',
                         'Description': 'InvalidXmlError',
                         'CDATA Message Id': ''}},
        {'dataIndex': 3, 'dependentfield': ['Barrier 1 Window Start Time Business Centre', 'Barrier 1 Window End Time Business Centre'],
         'remove_node':['Barrier 1 Window Start Time'],
         'response_data':{'Reason Code': '2A001',
                         'Description': 'InvalidXmlError',
                         'CDATA Message Id': ''}},
        {'dataIndex': 4, 'dependentfield': ['Barrier 1 Window End Time'],
         'remove_node':['Barrier 1 Window End Date'],
         'response_data':{'Reason Code': '2A001',
                          'Description': 'InvalidXmlError',
                          'CDATA Message Id': ''}},
        {'dataIndex': 5, 'dependentfield': ['Barrier 2 Level','Barrier 2 Window Start Date','Barrier 2 Event Rate Source'],
         'remove_node':['Barrier 2 Type'],
         'response_data':{'Reason Code': '2A001',
                          'Description': 'InvalidXmlError',
                          'CDATA Message Id': ''}},
        {'dataIndex': 6, 'dependentfield': ['Barrier 2 Window Start Time', 'Barrier 2 Window End Date'],
         'remove_node':['Barrier 2 Window Start Date'],
         'response_data':{'Reason Code': '2A001',
                          'Description': 'InvalidXmlError',
                          'CDATA Message Id': ''}},
        {'dataIndex': 7, 'dependentfield': ['Barrier 2 Window Start Time Business Centre'],
         'remove_node':['Barrier 2 Window Start Time'],
         'response_data':{'Reason Code': '2A001',
                          'Description': 'InvalidXmlError',
                          'CDATA Message Id': ''}},
        {'dataIndex': 8, 'dependentfield': ['Barrier 2 Window End Time'],
         'remove_node':['Barrier 2 Window End Date'],
         'response_data':{'Reason Code': '2A001',
                          'Description': 'InvalidXmlError',
                          'CDATA Message Id': ''}},
        {'dataIndex': 9, 'dependentfield': ['Barrier 2 Window End Time Business Centre'],
         'remove_node':['Barrier 2 Window End TIme'],
         'response_data':{'Reason Code': '2A001',
                          'Description': 'InvalidXmlError',
                          'CDATA Message Id': ''}}
        ]

    combined_ = DataCombinations(trade_data, trade_updates)

    def __init__(self):
        super(BusinessValidateRequest_FieldOptionalityError_FXDigital_American, self).__init__()

    @istest
    @test_level('Functional')
    @epic(['MCPD-307'])
    @story(['MCPD-99'])
    @subtask(['MCPC-185'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('Bilateral Trade')
    @submission('MQ')
    @validation('Business')
    @scenario_type('Negative')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def BusinessValidateRequest_FieldOptionalityError(self,data_):
        """
        Verify that
        - Field Values valdiation successful
        - Enrichment with Static Data successful
        - Field Optionality checks generates error

        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) An initial trade FpML is required with correct entitlements
        """
        #Remove a node from the trade data
        trade_data = self.Remove_Node_From_Message(data_['tradeFile'], data_['remove_node'])
        self.log.info('Step 1: PartyA submits the required FpML to the system')
        t1 = self.Submit_New_Trade_To_MQ(trade_data)
        self.log.info('Expected Result: System produces the error as it does contain error for Normalisation(key fileds are missing and field values are of unexpected type)')

        self.log.info('Step 2: Capture the error returned by the system and verify that correct Reason code, Field Location, Error Description and Validation Rule ID are returned.')

        m_id = self.Get_Value_From_Message(t1, 'Message Id')

        if 'response_data' in data_:
            if 'CDATA Message Id' in data_['response_data']:
                data_['response_data']['CDATA Message Id'] = m_id
            response_data = data_['response_data']
        else:
            response_data = {'Reason Code':      '3A002',
                             'Description':      'Unable to handle the request Trade Event : Trade with ID : {0}'.format(m_id)}

        r1 = self.Get_Error_Response_From_MQ(**response_data)
        self.log.info('Expected Result: The system should return correct Reason code, Field Location, Error Description and Validation Rule ID as expected.')


@istest
@matching_data
class BusinessValidateRequest_FieldOptionalityError_FXDigital_European(FunctionalLevelBase):
    trade_data = [
        {'tradeIndex': 'FxDigital_1',
         'tradeFile': os.path.join(base_dir, 'fxdigital', 'py_FXDIGITALOPTION_TRADE_INVALID_New_A_To_MarkitSERV_Submit_European.xml')}
    ]

    trade_updates = [
        {'dataIndex': 1, 'dependentfield': ['Barrier 1 Window Start Date'],
         'response_data':{'Reason Code': '2A001',
                          'Description': 'InvalidXmlError',
                          'CDATA Message Id': ''}},
        {'dataIndex': 2, 'dependentfield': ['Barrier 2 Window Start Date'],
         'response_data':{'Reason Code': '2A001',
                          'Description': 'InvalidXmlError',
                          'CDATA Message Id': ''}}
        ]

    combined_ = DataCombinations(trade_data, trade_updates)

    def __init__(self):
        super(BusinessValidateRequest_FieldOptionalityError_FXDigital_European, self).__init__()

    @istest
    @test_level('Functional')
    @epic(['MCPD-307'])
    @story(['MCPD-99'])
    @subtask(['MCPC-185'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('Bilateral Trade')
    @submission('MQ')
    @validation('Business')
    @scenario_type('Negative')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def BusinessValidateRequest_FieldOptionalityError(self,data_):
        """
        Verify that
        - Field Values valdiation successful
        - Enrichment with Static Data successful
        - Field Optionality checks generates error

        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) An initial trade FpML is required with correct entitlements
        """
        self.log.info('Step 1: PartyA submits the required FpML to the system')
        t1 = self.Submit_New_Trade_To_MQ(data_['tradeFile'])
        self.log.info('Expected Result: System produces the error as it does contain error for Normalisation(key fileds are missing and field values are of unexpected type)')

        self.log.info('Step 2: Capture the error returned by the system and verify that correct Reason code, Field Location, Error Description and Validation Rule ID are returned.')

        m_id = self.Get_Value_From_Message(t1, 'Message Id')

        if 'response_data' in data_:
            if 'CDATA Message Id' in data_['response_data']:
                data_['response_data']['CDATA Message Id'] = m_id
            response_data = data_['response_data']
        else:
            response_data = {'Reason Code':      '3A002',
                             'Description':      'Unable to handle the request Trade Event : Trade with ID : {0}'.format(m_id)}

        r1 = self.Get_Error_Response_From_MQ(**response_data)
        self.log.info('Expected Result: The system should return correct Reason code, Field Location, Error Description and Validation Rule ID as expected.')


@istest
@matching_data
class BusinessValidateRequest_FieldValue_FieldOptionalityError_FXDigital(FunctionalLevelBase):
    trade_data = [
        {'tradeIndex': 'FxDigital_1',
         'tradeFile': os.path.join(base_dir, 'fxdigital', 'py_FXDIGITALOPTION_TRADE_New_A_To_MarkitSERV_Submit_European.xml')}
    ]

    trade_updates = [
        {'dataIndex': 1, 'dataUpdates': {'Settlement Date': '2016-04-00'},
         'remove_node':['Barrier 2 Window End TIme'],
         'response_data':{'Reason Code': '2A001',
                          'Description': 'InvalidXmlError',
                          'CDATA Message Id': ''}}]
    combined_ = DataCombinations(trade_data, trade_updates)

    def __init__(self):
        super(BusinessValidateRequest_FieldValue_FieldOptionalityError_FXDigital, self).__init__()

    @istest
    @test_level('Functional')
    @epic(['MCPD-307'])
    @story(['MCPD-99'])
    @subtask(['MCPC-185'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('Bilateral Trade')
    @submission('MQ')
    @validation('Business')
    @scenario_type('Negative')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def BusinessValidateRequest_FieldValue_FieldOptionalityError(self,data_):
        """
        Verify that
        - Field Values valdiation generates error
        - Enrichment with Static Data successful
        - Field Optionality checks generates error

        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) An initial trade FpML is required with correct entitlements
        """
        #Remove a node from the trade data
        trade_data = self.Remove_Node_From_Message(data_['tradeFile'], data_['remove_node'])
        self.log.info('Step 1: PartyA submits the required FpML to the system')
        t1 = self.Submit_New_Trade_To_MQ(trade_data, data_['dataUpdates'])

        self.log.info('Step 2: Capture the error returned by the system and verify that correct Reason code, Field Location, Error Description and Validation Rule ID are returned.')

        m_id = self.Get_Value_From_Message(t1, 'Message Id')

        if 'response_data' in data_:
            if 'CDATA Message Id' in data_['response_data']:
                data_['response_data']['CDATA Message Id'] = m_id
            response_data = data_['response_data']
        else:
            response_data = {'Reason Code':      '3A002',
                             'Description':      'Unable to handle the request Trade Event : Trade with ID : {0}'.format(m_id)}

        r1 = self.Get_Error_Response_From_MQ(**response_data)
        self.log.info('Expected Result: The system should return correct Reason code, Field Location, Error Description and Validation Rule ID as expected.')

@istest
@matching_data
class BusinessValidateRequest_Enrichment_FXDigital_Positive(FunctionalLevelBase):
    trade_data = [
        {'tradeIndex': 'FxDigital',
         'tradeFile': os.path.join(base_dir, 'fxdigital',
                                   'py_FXDIGITALOPTION_TRADE_New_A_To_MarkitSERV_Submit_European.xml')}
    ]

    trade_updates = [

         {'dataIndex': 1, 'dataUpdates': '',
          'remove_node': ['Contractual Definitions'],
          'field': 'Contractual Definitions',
          'compare_value': 'ISDA1998FX'
         },

        {'dataIndex': 2, 'dataUpdates': '',
         'remove_node': [],
         'field': 'Premium Payment Date Business Center',
         'compare_value': 'GBLO'
         },

        {'dataIndex': 3, 'dataUpdates': '',
         'remove_node': [],
         'field': 'Premium Payment Date Business Center 2',
         'compare_value': 'USNY'
         },

        {'dataIndex': 4, 'dataUpdates': {},
         'remove_node': ['Automatic Exercise'],
         'field': 'Threshold Rate',
         'compare_value': '0.01'
         },

        # TODO - Will work once we have CCP trades
        # {'dataIndex': 5, 'dataUpdates': {},
        # 'remove_node': ['Premium Payment Date Business Day Convention'],
        # 'field': '',
        # 'compare_value': ''
        # },
        # TODO- Will work once we have CCP trades
        # {'dataIndex': 6, 'dataUpdates': {},
        # 'remove_node': ['Premium Payment Date Business Day Centers'],
        # 'field': '',
        # 'compare_value': ''
        # },

    ]

    combined_ = DataCombinations(trade_data, trade_updates)

    def __init__(self):
        super(BusinessValidateRequest_Enrichment_FXDigital_Positive, self).__init__()

    @istest
    @test_level('Functional')
    @epic(['MCPD-307'])
    @story(['MCPD-99'])
    @subtask(['MCPC-186'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('Bilateral Trade')
    @submission('MQ')
    @validation('Business')
    @scenario_type('Positive')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def BusinessValidateRequest_Enrichments_Positive(self, data_):
        """
        Verify that
        - Field Values valdiation generates error
        - Enrichment with Static Data successful
        - Field Optionality checks generates error

        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) An initial trade FpML is required with correct entitlements
        """

        # Remove a node from the trade data
        trade_data = self.Remove_Node_From_Message(data_['tradeFile'], data_['remove_node'])
        self.log.info('Step 1: PartyA submits the required FpML to the system')
        t1 = self.Submit_New_Trade_To_MQ(trade_data, data_['dataUpdates'])

        self.log.info('Step 2: Check for Unocnfirmed message')

        response_data = {'status': 'Unconfirmed',
                         'sendTo': self.Get_Value_From_Message(t1, 'SentBy'),
                         'tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr'),
                         }

        r1 = self.Get_Response_Message_From_MQ(**response_data)

        self.log.info('Step 3: Check the Enrichment value in the response message')

        field_value = self.Get_Value_From_Message(r1, data_['field'])
        assertEqual(field_value, data_['compare_value'])

        self.log.info('Step 4: Test Successfull')

@istest
@matching_data
class BusinessValidateRequest_FieldOptionality_ManditoryFieldError_FXDigital(FunctionalLevelBase):
    trade_data = [
        {'tradeIndex': 'FxDigital_1',
         'tradeFile': os.path.join(base_dir, 'fxdigital',
                                   'py_FXDIGITALOPTION_TRADE_New_A_To_MarkitSERV_Submit_European.xml')}
    ]

    trade_updates = [
        {'dataIndex': 1,
         'remove_node': ['Trade Date'],
         'response_data': {'Reason Code': '2A001',
                           'Description': 'InvalidXmlError',
                           'CDATA Message Id': ''}},
        {'dataIndex': 2,
         'remove_node': ['Settlement Date'],
         'response_data': {'Reason Code': '2A001',
                           'Description': 'InvalidXmlError',
                           'CDATA Message Id': ''}},
        {'dataIndex': 3,
         'remove_node': ['Buyer Party Reference'],
         'response_data': {'Reason Code': '2A001',
                           'Description': 'InvalidXmlError',
                           'CDATA Message Id': ''}},
        {'dataIndex': 4,
         'remove_node': ['Seller Party Reference'],
         'response_data': {'Reason Code': '2A001',
                           'Description': 'InvalidXmlError',
                           'CDATA Message Id': ''}},
        {'dataIndex': 5,
         'remove_node': ['Currency 1'],
         'response_data': {'Reason Code': '2A001',
                           'Description': 'InvalidXmlError',
                           'CDATA Message Id': ''}},
        {'dataIndex': 6,
         'remove_node': ['Currency 2'],
         'response_data': {'Reason Code': '2A001',
                           'Description': 'InvalidXmlError',
                           'CDATA Message Id': ''}},
        {'dataIndex': 7,
         'remove_node': ['Expiration Date'],
         'response_data': {'Reason Code': '2A001',
                           'Description': 'InvalidXmlError',
                           'CDATA Message Id': ''}},
        {'dataIndex': 8,
         'remove_node': ['Expiration Time'],
         'response_data': {'Reason Code': '2A001',
                           'Description': 'InvalidXmlError',
                           'CDATA Message Id': ''}},
        {'dataIndex': 9,
         'remove_node': ['Expiration Time Business Center'],
         'response_data': {'Reason Code': '2A001',
                           'Description': 'InvalidXmlError',
                           'CDATA Message Id': ''}},
        {'dataIndex': 10,
         'remove_node': ['Exercise Style - European'],
         'response_data': {'Reason Code': '2A001',
                           'Description': 'InvalidXmlError',
                           'CDATA Message Id': ''}},
        {'dataIndex': 11,
         'remove_node': ['Payout Currency'],
         'response_data': {'Reason Code': '2A001',
                           'Description': 'InvalidXmlError',
                           'CDATA Message Id': ''}},
        {'dataIndex': 12,
         'remove_node': ['Payout Amount'],
         'response_data': {'Reason Code': '2A001',
                           'Description': 'InvalidXmlError',
                           'CDATA Message Id': ''}},
        {'dataIndex': 13,
         'remove_node': ['Payout Style'],
         'response_data': {'Reason Code': '2A001',
                           'Description': 'InvalidXmlError',
                           'CDATA Message Id': ''}},
        {'dataIndex': 14,
         'remove_node': ['Premium Amount'],
         'response_data': {'Reason Code': '2A001',
                           'Description': 'InvalidXmlError',
                           'CDATA Message Id': ''}},
        {'dataIndex': 15,
         'remove_node': ['Premium Currency'],
         'response_data': {'Reason Code': '2A001',
                           'Description': 'InvalidXmlError',
                           'CDATA Message Id': ''}},
        {'dataIndex': 16,
         'remove_node': ['Premium Payment Date'],
         'response_data': {'Reason Code': '2A001',
                           'Description': 'InvalidXmlError',
                           'CDATA Message Id': ''}},
        {'dataIndex': 17,
         'remove_node': ['Premium Payer Party Reference'],
         'response_data': {'Reason Code': '2A001',
                           'Description': 'InvalidXmlError',
                           'CDATA Message Id': ''}},
        {'dataIndex': 18,
         'remove_node': ['Premium Receiver Party Reference'],
         'response_data': {'Reason Code': '2A001',
                           'Description': 'InvalidXmlError',
                           'CDATA Message Id': ''}},
        {'dataIndex': 19,
         'remove_node': ['Barrier 1 Type'],
         'response_data': {'Reason Code': '2A001',
                           'Description': 'InvalidXmlError',
                           'CDATA Message Id': ''}},
        # cannot check for Barrier 1 Level as auto code over rides trigger rate with a unique value
        # {'dataIndex': 20,
        # 'remove_node': ['Barrier 1 Level'],
        # 'response_data': {'Reason Code': '2A001',
        # 'Description': 'InvalidXmlError',
        # 'CDATA Message Id': ''}},
    ]

    combined_ = DataCombinations(trade_data, trade_updates)

    def __init__(self):
        super(BusinessValidateRequest_FieldOptionality_ManditoryFieldError_FXDigital, self).__init__()

    @istest
    @test_level('Functional')
    @epic(['MCPD-307'])
    @story(['MCPD-99'])
    @subtask(['MCPC-185'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('Bilateral Trade')
    @submission('MQ')
    @validation('Business')
    @scenario_type('Negative')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def BusinessValidateRequest_FieldOptionalityError(self, data_):
        """
        Verify that
        - Field Values valdiation successful
        - Enrichment with Static Data successful
        - Field Optionality checks generates error

        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) An initial trade FpML is required with correct entitlements
        """
        # Remove a node from the trade data
        trade_data = self.Remove_Node_From_Message(data_['tradeFile'], data_['remove_node'])
        self.log.info('Step 1: PartyA submits the required FpML to the system')
        t1 = self.Submit_New_Trade_To_MQ(trade_data)
        self.log.info('Expected Result: System produces the error as it does contain error for Normalisation(key fileds are missing and field values are of unexpected type)')

        self.log.info('Step 2: Capture the error returned by the system and verify that correct Reason code, Field Location, Error Description and Validation Rule ID are returned.')

        m_id = self.Get_Value_From_Message(t1, 'Message Id')

        if 'response_data' in data_:
            if 'CDATA Message Id' in data_['response_data']:
                data_['response_data']['CDATA Message Id'] = m_id
            response_data = data_['response_data']
        else:
            response_data = {'Reason Code': '3A002',
                             'Description': 'Unable to handle the request Trade Event : Trade with ID : {0}'.format(
                                 m_id)}

        r1 = self.Get_Error_Response_From_MQ(**response_data)
        self.log.info('Expected Result: The system should return correct Reason code, Field Location, Error Description and Validation Rule ID as expected.')


#TODO - Skeletons needs to be fleshed out
@istest
@disabled
@matching_data
class BussinessValidation_Enrichments_FieldValues(FunctionalLevelBase):

    trade_data = [
        {'tradeIndex': 'FxOption_1',
         'tradeFile': os.path.join(base_dir, 'fxoption', 'py_FXOPTION_TRADE_New_A_To_MarkitSERV_Submit_American.xml')}
    ]

    trade_updates = [
        {'dataIndex': 1, 'dataUpdates': {'Trade Date': '0000-04-11'},
         'remove_node':['Commencement Date'],
         'response_data':{'Reason Code': '2A001',
                          'Description': 'InvalidXmlError',
                          'CDATA Message Id': ''}}]
    combined_ = DataCombinations(trade_data, trade_updates)

    def __init__(self):
        super(BussinessValidation_Enrichments_FieldValues, self).__init__()

    # TODO - covered for Credits only
    @istest
    @test_level('Functional')
    @epic(['MCPD-307'])
    @story(['MCPD-99'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('Bilateral Trade')
    @submission('MQ')
    @validation('Business')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def BusinessValidateRequest_StaticDataEnrichmentError(self,data_):
        """
        Verify that
        - Field Values valdiation successful
        - Enrichment with Static Data generates error
        - Field Optionality checks successful

        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) An initial trade FpML is required with correct entitlements
        """
        self.log.info('Step 1: User submits the required FpML to the system')
        self.log.info('Expected Result: System should produce errors for Enrichment with Static Data')

        self.log.info('Step 2: Capture the error returned by the system and verify that correct Reason code, Field Location, Error Description and Validation Rule ID are returned.')
        self.log.info('Expected Result: The system should return correct Reason code, Field Location, Error Description and Validation Rule ID as expected.')

    # TODO - Can be checked when Enrichments Error case is covered
    @istest
    @test_level('Functional')
    @epic(['MCPD-307'])
    @story(['MCPD-99'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('Bilateral Trade')
    @submission('MQ')
    @validation('Business')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def BusinessValidateRequest_MultipleErrors(self,data_):
        """
        Verify that
        - Field Values valdiation generates error
        - Enrichment with Static Data generates errors
        - Field Optionality checks generates error

        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) An initial trade FpML is required with correct entitlements
        """
        self.log.info('Step 1: User submits the required FpML to the system')
        self.log.info('Expected Result: System produces no error as all the business validations were successful as expected'
                                                                                 '- Field Values valdiation generates error'
                                                                                 '- Enrichment with Static Data generates errors'
                                                                                 '- Field Optionality checks generates error')

        self.log.info('Step 2: Capture the error returned by the system and verify that correct Reason code, Field Location, Error Description and Validation Rule ID are returned.')
        self.log.info('Expected Result: The system should return correct Reason code, Field Location, Error Description and Validation Rule ID as expected.')

    # TODO - Can be checked when Enrichments Error case is covered
    @istest
    @test_level('Functional')
    @epic(['MCPD-307'])
    @story(['MCPD-99'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('Bilateral Trade')
    @submission('MQ')
    @validation('Business')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def BusinessValidateRequest_Enrichment_FieldOptionalityError(self,data_):
        """
        Verify that
        - Field Values valdiation successful
        - Enrichment with Static Data generates errors
        - Field Optionality checks generates error

        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) An initial trade FpML is required with correct entitlements
        """
        self.log.info('Step 1: User submits the required FpML to the system')
        self.log.info('Expected Result: System produces no error as all the business validations were successful as expected'
                                                                                 '- Field Values valdiation successful'
                                                                                 '- Enrichment with Static Data generates errors'
                                                                                 '- Field Optionality checks generates error')

        self.log.info('Step 2: Capture the error returned by the system and verify that correct Reason code, Field Location, Error Description and Validation Rule ID are returned.')
        self.log.info('Expected Result: The system should return correct Reason code, Field Location, Error Description and Validation Rule ID as expected.')

    # TODO - Can be checked when Enrichments Error case is covered
    @istest
    @test_level('Functional')
    @epic(['MCPD-307'])
    @story(['MCPD-99'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('Bilateral Trade')
    @submission('MQ')
    @validation('Business')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def BusinessValidateRequest_FieldValue_EnrichmentError(self,data_):
        """
        Verify that
        - Field Values valdiation generates error
        - Enrichment with Static Data generates errors
        - Field Optionality checks successful

        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) An initial trade FpML is required with correct entitlements
        """
        self.log.info('Step 1: User submits the required FpML to the system')
        self.log.info('Expected Result: System produces no error as all the business validations were successful as expected'
                                                                                 '- Field Values valdiation generates error'
                                                                                 '- Enrichment with Static Data generates errors'
                                                                                 '- Field Optionality checks successful')

        self.log.info('Step 2: Capture the error returned by the system and verify that correct Reason code, Field Location, Error Description and Validation Rule ID are returned.')
        self.log.info('Expected Result: The system should return correct Reason code, Field Location, Error Description and Validation Rule ID as expected.')

@istest
@disabled
@matching_data
class WorkflowValidation(FunctionalLevelBase):
    trade_data = [
        {'tradeIndex': 'FxOption_1',
         'tradeFile': os.path.join(base_dir, 'fxoption', 'py_FXOPTION_TRADE_New_A_To_MarkitSERV_Submit_European.xml')}]
    trade_updates = [
        {'dataIndex': 1, 'dataUpdates': {}},
    ]

    combined_ = DataCombinations(trade_data, trade_updates)

    def __init__(self):
        super(WorkflowValidation, self).__init__()

    @istest
    @test_level('Functional')
    @epic(['MCPD-307'])
    @story(['MCPD-99'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('Bilateral Trade')
    @submission('MQ')
    @validation('Workflow')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def WorkflowValidateRequest_ValidateAction_ExistingTransactionError(self, data_):
        """
        Verify that system handles the request as invalid when it initiates a new transaction, which is not applicable given the previous transaction

        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) An initial trade FpML is required which has passed through Business Validate Request
        """
        self.log.info('Step 1: User submits the required FpML to the system')
        self.log.info('Expected Result: System handles the request as invalid which is expected for initiating a new transaction, which is not applicable given the previous transaction')

        self.log.info('Step 2: Capture the error returned by the system and verify that correct Reason code, Field Location, Error Description and Validation Rule ID are returned.')
        self.log.info('Expected Result: The system should return correct Reason code, Field Location, Error Description and Validation Rule ID as expected.')

    @istest
    @test_level('Functional')
    @epic(['MCPD-307'])
    @story(['MCPD-99'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('Bilateral Trade')
    @submission('MQ')
    @validation('Workflow')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def WorkflowValidateRequest_ValidateAction_NewTransactionError(self, data_):
        """
        Verify that system handles the request as invalid when it represents an action against an existing transaction which is not applicable given current transaction state

        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) An initial trade FpML is required which has passed through Business Validate Request
        """
        self.log.info('Step 1: User submits the required FpML to the system')
        self.log.info('Expected Result: System handles the request as invalid which is expected for an action against an existing transaction which is not applicable given current transaction state ')

        self.log.info('Step 2: Capture the error returned by the system and verify that correct Reason code, Field Location, Error Description and Validation Rule ID are returned.')
        self.log.info('Expected Result: The system should return correct Reason code, Field Location, Error Description and Validation Rule ID as expected.')

    @istest
    @test_level('Functional')
    @epic(['MCPD-307'])
    @story(['MCPD-99'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('Bilateral Trade')
    @submission('MQ')
    @validation('Workflow')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def WorkflowValidateRequest_TradeState_Error(self, data_):
        """
        Verify that system accepts a request in error when it fails validation rules associated with the transition from one event to another

        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) An initial trade FpML is required which has passed through Business Validate Request
        """
        self.log.info('Step 1: User submits the required FpML to the system')
        self.log.info('Expected Result: System should give the business errors when request is invalid from business perspective with reference to trade state.')

        self.log.info('Step 2: Check the request submitted is enriched with Trade State')
        self.log.info('Expected Result: The request should be enriched with trade state.')

    @istest
    @test_level('Functional')
    @epic(['MCPD-307'])
    @story(['MCPD-99'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('Bilateral Trade')
    @submission('MQ')
    @validation('Workflow')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def WorkflowValidateRequest_NoError(self, data_):
        """
        Verify that system produces no errors when business validation against trade state is passed and Enriched with trade state

        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) An initial trade FpML is required which is Valid from Business perspective
        """
        self.log.info('Step 1: User submits the required FpML to the system')
        self.log.info('Expected Result: System should not produce any error for a request successfully validated from business perspective and enriched with trade state')

        self.log.info('Step 2: Check the request submitted is enriched with Trade State')
        self.log.info('Expected Result: The request should be enriched with trade state.')
