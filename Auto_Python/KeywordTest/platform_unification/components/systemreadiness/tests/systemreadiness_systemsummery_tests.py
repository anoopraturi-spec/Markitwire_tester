from nose.tools import istest
from core.test_decorators import test_level, log_per_test, timed
from platform_unification.common.pu_test_decorators import (epic, story, disabled, scenario_type, service_name,
                                                            jira_issue)
from platform_unification.common.base import ComponentLevelBase
from platform_unification.common.env_config import env_config


@istest
class SystemReadiness_SystemSummeryServiceTests(ComponentLevelBase):
    def __init__(self):
        serviceName = 'systemreadiness'
        serviceType = 'readinessservice'
        super(SystemReadiness_SystemSummeryServiceTests, self).__init__()
        self.rest.host = self.rest.host % (serviceName, env_config.kubernetes_namespace, env_config.aws_cluster_id)
        self.rest.url = '/{0}/systemSummary'.format(serviceType)
        self.url = self.rest.url

    @istest
    @test_level('Component')
    @scenario_type('Positive')
    @epic(['MCPC-371'])
    @story(['MCPC-537'])
    @service_name('SystemReadiness')
    @log_per_test
    @timed
    def Get_SystemSummeryTest(self):
        """ Get all pod list from the system """
        r = self.rest.get(url=self.url)
        self.rest.assertOk(r)
        self.rest.assertContentType(r)
        podlist = len(r.json())
        """we should always get pod list more than 0"""
        assert podlist > 0