import os
import json
import requests
from ddt import data
from core.test_decorators import test_level, timed, log_per_test
from core.utils import assertEqual
from nose.tools import istest
from platform_unification.common.base import FunctionalLevelBase
from platform_unification.common.matching_tools import matching_data, DataCombinations
from platform_unification.common.pu_test_decorators import (story, epic, system_type, system_function, submission,
                                                            system_workflow, validation, disabled, subtask, scenario_type)
from platform_unification.common.env_config import env_config


base_dir = os.path.join(env_config.trade_msg_base_path, 'fx')


@istest
@matching_data
class EntitlementsSubmissionValidation(FunctionalLevelBase):
    trade_data_fxoption = [
        {'tradeIndex': 'FxOption_1',
         'tradeFile': os.path.join(base_dir, 'fxoption', 'py_FXOPTION_TRADE_New_A_To_MarkitSERV_Submit_European.xml')},
        {'tradeIndex': 'FxOption_2',
         'tradeFile': os.path.join(base_dir, 'fxoption', 'py_FXOPTION_TRADE_New_A_To_MarkitSERV_Submit_American.xml')}]

    trade_data_ndf = [
        {'tradeIndex': 'FxForward_1',
         'tradeFile': os.path.join(base_dir, 'fxforward', 'py_FXFORWARD_TRADE_New_A_To_MarkitSERV_Submit.xml')},
        {'tradeIndex': 'FxNDForward_1',
         'tradeFile': os.path.join(base_dir, 'fxndf', 'py_FXNDF_TRADE_New_A_To_MarkitSERV_Submit.xml')}]

    trade_updates = [
        {'dataIndex': 1, 'dataUpdates': {}},
    ]

    permitted_combined_ = DataCombinations(trade_data_fxoption, trade_updates)
    nonpermitted_combined_ = DataCombinations(trade_data_ndf, trade_updates)


    def __init__(self):
        super(EntitlementsSubmissionValidation, self).__init__()
        serviceName = 'identity'
        serviceType = 'entity'
        self.rest.host = self.rest.host % (serviceName, env_config.kubernetes_namespace, env_config.aws_cluster_id)
        self.rest.url = '/{0}/{0}'.format(serviceType)
        self.url = self.rest.url
        self.data_MSERV_PARTYA_12_ = { "marketEntityId": "MSERV_PARTYA_12",
                                       "active": "Yes",
                                       "leName": "QABank1LEA12",
                                       "leClassification": "Dealer",
                                       "dtccAccountNumber": "OOOOO012",
                                       "fundName": "Unification Test Fund Name QA 00000012",
                                       "swift": "",
                                       "billingAccount": "OOOOO012",
                                       "productPermissions": "FxOption",
                                       "outQueueName": "{id}.{ns}.OUT.2".format(id=env_config.aws_cluster_id, ns=env_config.kubernetes_namespace),
                                       "outMessageVersion": "v10 (FpML 4.9), v11 (FpML 4.9)",
                                       "regReporting": {},
                                       "FXExtAccountId": "QA12"}

        self.data_MSERV_PARTYA_13_ = { "marketEntityId": "MSERV_PARTYA_13",
                                       "active": "Yes",
                                       "leName": "QABank1LEA13",
                                       "leClassification": "Dealer",
                                       "dtccAccountNumber": "OOOOO013",
                                       "fundName": "Unification Test Fund Name QA 00000013",
                                       "swift": "",
                                       "billingAccount": "OOOOO013",
                                       "productPermissions": "FxOption",
                                       "outQueueName": "",
                                       "outMessageVersion": "v10 (FpML 4.9), v11 (FpML 4.9)","regReporting": {},
                                       "FXExtAccountId": "QA13"}

    @istest
    @test_level('Functional')
    @epic(['MCPD-307'])
    @story(['MCPD-100'])
    @subtask(['MCPD-666'])
    @scenario_type('Negative')
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('Bilateral Trade')
    @submission('MQ')
    @validation('Schema-v1.2(FX)')
    @log_per_test
    @timed
    @data(*permitted_combined_.combinations)
    def Validation_Entitlement_PermittedProduct(self, data_):
        """
        Pre-requisites:
        User - MSERV_PARTYA_13 should be entitled with
                outQueueName : A1.qamaster.OUT.1
                productPermissions: FXOption
        """
        self.log.info('Pre-Requisite: Party A should be entitled to trade on FXOption')
        response = self.rest.get(url=self.url)

        if "MSERV_PARTYA_13" not in response.text:
            post_data = json.dumps(self.data_MSERV_PARTYA_13_)
            response = requests.post(url=self.url, data=post_data)
            assertEqual(response, '200')

        self.log.info('Step 1: Party A submits a new trade T1 via MQ')
        t1 = self.Submit_New_Trade_To_MQ(data_['tradeFile'], data_['dataUpdates'], forceId='13')
        self.log.info('Expected Result: Trade is submitted successfully')

        self.log.info('Step 2: Party A: Check the trade status')
        self.log.info('Expected Result: Trade state is updated to Unconfirmed')
        response_data = {'status':              'Unconfirmed',
                         'sendTo':              self.Get_Value_From_Message(t1, 'SentBy'),
                         'tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}
        r1 = self.Get_Response_Message_From_MQ(**response_data)
        self.log.info('Test Complete')

    @istest
    @test_level('Functional')
    @epic(['MCPD-307'])
    @story(['MCPD-100'])
    @subtask(['MCPD-666'])
    @scenario_type('Negative')
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('Bilateral Trade')
    @submission('MQ')
    @validation('Schema-v1.2(FX)')
    @log_per_test
    @timed
    @data(*nonpermitted_combined_.combinations)
    def Validation_Entitlement_NotPermittedProduct(self, data_):
        """
        Pre-requisites:
        User - MSERV_PARTYA_13 should be entitled with
                outQueueName : A1.qamaster.OUT.1
                productPermissions: FXOption
        """
        self.log.info('Pre-Requisite: Party A should be entitled to trade on FXOption')
        response = self.rest.get(url=self.url)

        if "MSERV_PARTYA_13" not in response.text:
            post_data = json.dumps(self.data_MSERV_PARTYA_13_)
            response = requests.post(url=self.url, data=post_data)
            assertEqual(response, '200')

        self.log.info('Step 1: Party A submits a new trade T1 via MQ for product which the user is not entitled to trade on')
        t1 = self.Submit_New_Trade_To_MQ(data_['tradeFile'], data_['dataUpdates'], forceId='13')
        self.log.info('Expected Result: Trade is submitted successfully')

        self.log.info('Step 2: Party A: Check the trade status')
        self.log.info('Expected Result: The trade status should be Error')
        response_data = {'Reason Code':      '2A002',
                         'Description':      'BusinessValidationError'}
        r1 = self.Get_Error_Response_From_MQ(**response_data)
        self.log.info('Test Complete')

    @disabled
    @istest
    @test_level('Functional')
    @epic(['MCPD-307'])
    @story(['MCPD-99'])
    @subtask(['MCPD-666'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('Bilateral Trade')
    @submission('MQ')
    @validation('Schema-v1.2(FX)')
    @log_per_test
    @timed
    @data(*permitted_combined_.combinations)
    def Validation_Entitlement_DifferAccount(self, data_):
       """
        Verify that system produces error if the submitter identified in the message differs from the account that is configured for the queue on which the message was received.
        User - MSERV_PARTYA_12 should be entitled with
                outQueueName : A1.qamaster.OUT.2
                productPermissions: FXOption
        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) An initial Normalised trade FpML is required with different submitter account
        """
       self.log.info('Pre-Requisite: Party A should be entitled to use {id}.{ns}.OUT.2'.format(id=env_config.aws_cluster_id, ns=env_config.kubernetes_namespace))
       response = self.rest.get(url=self.url)
       if "MSERV_PARTYA_12" not in response.text:
           post_data = json.dumps(self.data_MSERV_PARTYA_12_)
           response = requests.post(url=self.url, data=post_data)
           assertEqual(response, '200')

       self.log.info('Step 1: API User submits the required FpML to the system')
       t1 = self.Submit_New_Trade_To_MQ(data_['tradeFile'], data_['dataUpdates'], forceId='12')
       self.log.info('Expected Result: System produces error as the submitter identified in the message differs from the account that is configured for the queue on which the message was received')

       self.log.info('Step 2: Party A: Check the trade status')
       self.log.info('Expected Result: The trade status should be Error')
       response_data = {'Reason Code':      '2A002',
                        'Description':      'BusinessValidationError'}
       r1 = self.Get_Error_Response_From_MQ(**response_data)
       self.log.info('Test Complete')

    @disabled
    @istest
    @test_level('Functional')
    @epic(['MCPD-307'])
    @story(['MCPD-99'])
    @subtask(['MCPD-666'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('Bilateral Trade')
    @submission('MQ')
    @validation('Schema-v1.2(FX)')
    @log_per_test
    @timed
    @data(*permitted_combined_.combinations)
    def Validation_Entitlement_SameAccount(self, data_):
       """
        Verify that system produces error if the submitter identified in the message differs from the account that is configured for the queue on which the message was received.
        Pre-Requisites:
        User - MSERV_PARTYA_12 should be entitled with
                outQueueName : A1.qamaster.OUT.2
                productPermissions: FXOption
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) An initial Normalised trade FpML is required with different submitter account
        """
       self.log.info('Pre-Requisite: Party A should be entitled to use {id}.{ns}.OUT.2'.format(id=env_config.aws_cluster_id, ns=env_config.kubernetes_namespace))
       response = self.rest.get(url=self.url)
       if "MSERV_PARTYA_12" not in response.text:
           post_data = json.dumps(self.data_MSERV_PARTYA_12_)
           response = requests.post(url=self.url, data=post_data)
           assertEqual(response, '200')

       self.log.info('Step 1: API User submits the required FpML to the system')
       t1 = self.Submit_New_Trade_To_MQ(data_['tradeFile'], data_['dataUpdates'], forceId='12', queue='entitlement')
       self.log.info('Expected Result: Trade is submitted successfully')

       self.log.info('Step 2: Party A: Check the trade status')
       self.log.info('Expected Result: Trade state is updated to Unconfirmed')
       response_data = {'status':              'Unconfirmed',
                        'sendTo':              self.Get_Value_From_Message(t1, 'SentBy'),
                        'tradeId_TradeRefNbr': self.Get_Value_From_Message(t1, 'tradeId_TradeRefNbr')}
       r1 = self.Get_Response_Message_From_MQ(**response_data)
       self.log.info('Test Complete')

    @disabled
    @istest
    @test_level('Functional')
    @epic(['MCPD-307'])
    @scenario_type('Negative')
    @story(['MCPD-99'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('Bilateral Trade')
    @submission('MQ')
    @validation('Schema-v1.2(FX)')
    @log_per_test
    @timed
    @data(*permitted_combined_.combinations)
    def Validation_Entitlement_NotPermissioned(self, data_):
       """
        Verify that system produces error if the submitter identified in the message differs from the account that is configured for the queue on which the message was received.

        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) An initial Normalised trade FpML is required with different submitter account
        """
       self.log.info('Step 1: API User submits the required FpML to the system')
       self.log.info('Expected Result: System produces error as the submitter identified in the message differs from the account that is configured for the queue on which the message was received')

       self.log.info('Step 2: Capture the error returned by the system and verify that correct Reason code, Field Location, Error Description and Validation Rule ID are returned.')
       self.log.info('Expected Result: The system should return correct Reason code, Field Location, Error Description and Validation Rule ID as expected.')