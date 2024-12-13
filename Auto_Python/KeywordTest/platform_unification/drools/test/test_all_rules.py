__author__ = 'joshua.john'

from platform_unification.common.base import ComponentLevelBase
from platform_unification.drools.drools_base import Drools_Base
from platform_unification.drools.add_test import ddt_drools, data
from core.test_decorators import test_level, timed, log_per_test
from platform_unification.common.env_config import env_config
from nose.tools import istest, nottest
import os

base_dir = os.path.join(env_config.pu_base_path, 'drools', 'rules_spreadsheet_sample_files')

@istest
@ddt_drools
class DroolsRulesTestCases(ComponentLevelBase):

    drools = Drools_Base(env_config.kie_server_url)

    def __init__(self):
        super(DroolsRulesTestCases, self).__init__()

    @istest
    @test_level('Component')
    @log_per_test
    @timed
    @data(*(drools.read_rules_data(os.path.join(base_dir, 'mcp_direct_flow.xls'))))
    def mcp_direct_flow_rules(self, rule):
        """ Test each rule in the spread sheet and verify the condition & actions
        Each row is considered as a separate test, and it is achieved by @ddt_drools decorator

        Note : There is some sync issue between Pycharm & docker so the test would
        terminate early when we run locally

        Follow the below steps for workaround
        1. Add @istest to the below 'zzz_dummy_test_to_resolve_pycharm_docker_issue'
        2. Keep debug at print statement
        3. Run your test in Debug mode
        4. Skip the results of 'test_dummy_test_to_resolve_pycharm_debug_issue'
        5. Once you are happy with the results revert the test as @nottest"""

        self.drools.execute_rule_in_rule_engine(rule, '/mcpdirectflow')

    @nottest
    def zzz_dummy_test_to_resolve_pycharm_docker_issue(self):
        print "Test Completed"

    @nottest
    def test_only_specifc_rule(self):
        """Test specific rule in a spread sheet by providing excel row number example :19"""

        rule = self.drools.read_rules_data(os.path.join(base_dir, 'mcp_direct_flow.xls'), row_index=18)
        self.excute_rule_in_rule_engine(rule, '/mcpdirectflow')


