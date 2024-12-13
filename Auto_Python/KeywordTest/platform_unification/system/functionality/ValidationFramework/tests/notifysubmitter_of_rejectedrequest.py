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
@disabled
@matching_data
class NotifySubmitter_of_RejectedRequest(FunctionalLevelBase):
    trade_data = [
        {'tradeIndex': 'FxOption_1',
         'tradeFile': os.path.join(base_dir, 'fxoption', 'py_FXOPTION_TRADE_New_A_To_MarkitSERV_Submit_European.xml')}]

    trade_updates = [
        {'dataIndex': 1, 'dataUpdates': {}},
    ]

    combined_ = DataCombinations(trade_data, trade_updates)

    def __init__(self):
        super(NotifySubmitter_of_RejectedRequest, self).__init__()

    @istest
    @test_level('Functional')
    @epic(['MCPD-307'])
    @story(['MCPD-144'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('Bilateral Trade')
    @submission('MQ')
    @validation('Data Fields')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def Notify_Submitter_RejectedRequest_MQ(self, data_):
        """
        The submitter is notified of a rejected request over MQ when a response queue can be determined.

        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for retrieval
        c) An initial trade FpML is required which has passed the Request Router validations
        """
        self.log.info('Step 1: User submits the required FpML to the system')
        self.log.info('Expected Result: System should produce a rejected request over MQ')

        self.log.info('Step 2: Capture the details of the error and verify them from expected, so that the submitter can remediate the problem')
        self.log.info('Expected Result: The MQ notification captures reason code, field location, error description and Validation Rule ID')

    @istest
    @test_level('Functional')
    @epic(['MCPD-307'])
    @story(['MCPD-144'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('Bilateral Trade')
    @submission('MQ')
    @validation('Data Fields')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def Notify_Submitter_RejectedRequest_Mail(self, data_):
        """
        Verify notifications when an invalid request is made and the submitter is notified of a rejected request via email when a response queue cannot be determined
        since Product Type and Account ID of submitter cannot be extracted from request.

        Pre-Requisites:
        a) An initial trade FpML is required which hasn't passed the Request Router validations
        b)
        """
        # TODO: Confirm the test case again from BA  or steve
        self.log.info('Step 1: User submits the required FpML to the system')
        self.log.info('Expected Result: System should produce a rejected request over MQ')

        self.log.info('Step 2: Capture the details of the error and verify them from expected, so that the submitter can remediate the problem')
        self.log.info('Expected Result: The MQ notification captures reason code, field location, error description and Validation Rule ID')

    @istest
    @test_level('Functional')
    @epic(['MCPD-307'])
    @story(['MCPD-144'])
    @system_type('Matching')
    @system_workflow('Matching')
    @system_function('Bilateral Trade')
    @submission('MQ')
    @validation('Business')
    @log_per_test
    @timed
    @data(*combined_.combinations)
    def Notify_Submitter_BusinessErrors(self, data_):
        """
         Verify that only the submitter is notified of the outcome when a request contains business errors

        Pre-Requisites:
        a) User should be able to access MQ
        b) User should have MQ details for retrieval
        c) An initial trade FpML is required which contains invalid business logic and fails business validation
        """
        self.log.info('Step 1: User submits the required FpML to the system')
        self.log.info('Expected Result: The system produces the error as expected')

        self.log.info('Step 2: Capture the details of the error and verify them from expected, so that the submitter can remediate the problem')
        self.log.info('Expected Result: The MQ notification captures reason code, field location, error description and Validation Rule ID')