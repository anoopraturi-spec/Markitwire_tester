import os
from ddt import data
from core.test_decorators import test_level, timed, log_per_test
from core.utils import assertEqual
from nose.tools import istest
from platform_unification.common.base import FunctionalLevelBase
from platform_unification.common.matching_tools import matching_data, DataCombinations, generate_deal_rate
from platform_unification.common.pu_test_decorators import (story, epic, system_type, system_function, submission,
                                                            system_workflow, validation, disabled, scenario_type)
from platform_unification.common.env_config import env_config


base_dir = os.path.join(env_config.trade_msg_base_path, 'Credit')


@istest
@disabled
@matching_data
class FpMLRequestMessageValidation(FunctionalLevelBase):
    trade_data = []

    trade_updates = [
        {'dataIndex': 1, 'dataUpdates': {}},
    ]

    combined_ = DataCombinations(trade_data, trade_updates)

    def __init__(self):
        super(FpMLRequestMessageValidation, self).__init__()


    @istest
    @test_level('Functional')
    @epic(['MCPD-307'])
    @story(['MCPD-99'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('Bilateral Trade')
    @submission('MQ')
    @validation('Schema-v1.2(FX)')
    @scenario_type(['Negative'])
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def Validation_SOAP_and_Normalise(self, data_):
        """
        Verify that system produces error for  inconsistency of soap header with soap body, field values aren't type as expected and key fields are missing.

        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c) Initial trade FpML required for submission is available with inconsistent soap envelope and missing valid field type and key fields
        """
        self.log.info('Step 1: PartyA submits the required FpML to the system')
        self.log.info('Expected Result: System produces the error for the fields in soap envelope that are inconsistent with corresponding fields in soap body, also field values are not of expected type and key fields are missing')
        #TODO: FX  header tag is empty so can't verify

        self.log.info('Step 2: Capture the error returned by the system and verify that correct Reason code, Field Location, Error Description and Validation Rule ID are returned.')
        self.log.info('Expected Result: The system should return correct Reason code, Field Location, Error Description and Validation Rule ID as expected.')
        #TODO: Normalisation code

    @istest
    @test_level('Functional')
    @epic(['MCPD-307'])
    @story(['MCPD-99'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('Bilateral Trade')
    @submission('MQ')
    @validation('Schema-v1.2(FX)')
    @scenario_type(['Negative'])
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def Validation_SOAP(self, data_):
        """
        Verify that system produces error for  inconsistency of soap header with soap body only

        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for submission
        c)  Initial trade FpML required for submission is available with inconsistent soap envelope
        """
        self.log.info('Step 1: PartyA submits the required FpML to the system')
        self.log.info('Expected Result: System produces the error as fileds in soap envelope are inconsistent with corresponding fields in soap body And does not contain error for Normalisation(key fileds are missing and field values are of unexpected type)')

        self.log.info('Step 2: Capture the error returned by the system and verify that correct Reason code, Field Location, Error Description and Validation Rule ID are returned.')
        self.log.info('Expected Result: The system should return correct Reason code, Field Location, Error Description and Validation Rule ID as expected.')