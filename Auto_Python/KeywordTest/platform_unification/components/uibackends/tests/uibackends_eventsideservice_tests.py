from nose.tools import istest
from core.test_decorators import test_level, log_per_test, timed
from platform_unification.common.pu_test_decorators import (epic, story, disabled, scenario_type, service_name,
                                                            jira_issue)
from platform_unification.common.base import ComponentLevelBase
from platform_unification.common.env_config import env_config

# from core.json_functions import get_value_from_json, get_json_repr, get_python_repr


@istest
class EventSideServiceTests(ComponentLevelBase):
    def __init__(self):
        serviceName = 'uibackends'
        serviceType = 'eventsideservice'
        super(EventSideServiceTests, self).__init__()
        self.rest.host = self.rest.host % (serviceName, env_config.kubernetes_namespace, env_config.aws_cluster_id)
        self.rest.url = '/{0}'.format(serviceType)
        self.url = self.rest.url

    @istest
    @test_level('Component')
    @scenario_type('Positive')
    @epic(['MCPC-143'])
    @story(['MCPC-147'])
    @service_name('UIBackends')
    @log_per_test
    @timed
    def get_permissions(self):
        serviceType = 'eventsideservice'
        methodName = 'permissions'
        self.rest.url = '/{0}/{1}'.format(serviceType, methodName)
        self.url = self.rest.url
        """ Get all permissions object for the requested key """
        r = self.rest.get(url=self.url, params={
            "userId": "Test",
        })
        self.rest.assertOk(r)
        self.rest.assertContentType(r)
        self.rest.assertContentLength(r, 2)
        rsp = r.json()
        assert rsp['userId'] == "Test"

    @istest
    @test_level('Component')
    @scenario_type('Positive')
    @epic(['MCPC-143'])
    @story(['MCPC-147'])
    @service_name('UIBackends')
    @log_per_test
    @timed
    def get_summary(self):
        serviceType = 'eventsideservice'
        methodName = 'summary'
        self.rest.url = '/{0}/{1}'.format(serviceType, methodName)
        self.url = self.rest.url
        """ Get all permissions object for the requested key """
        r = self.rest.get(url=self.url, params={
            "assetClass": "FX",
            "activityType":"AllOpen",
        })
        self.rest.assertOk(r)
        self.rest.assertContentType(r)
        self.rest.assertContentLength(r, 5)
        rsp = r.json()
        assert rsp['assetClass'] == "FX"
        assert rsp['activityType'] == "AllOpen"


    @istest
    @test_level('Component')
    @scenario_type('Positive')
    @epic(['MCPC-143'])
    @story(['MCPC-147'])
    @service_name('UIBackends')
    @log_per_test
    @timed
    def post_filter(self):
        rsp = self.get_filter_call()
        assert len(rsp['tradeReferences']) == 1
        assert rsp['activityType'] == 'AllOpen'
        assert rsp['assetClass'] == 'FX'
        assert rsp['size'] == 1

    @istest
    @test_level('Component')
    @scenario_type('Positive')
    @epic(['MCPC-143'])
    @story(['MCPC-147'])
    @service_name('UIBackends')
    @log_per_test
    @timed
    def post_filter_no_trades(self):
        serviceType = 'eventsideservice'
        methodName = 'filter'
        self.rest.url = '/{0}/{1}'.format(serviceType, methodName)
        self.url = self.rest.url
        """ Get all permissions object for the requested key """
        r = self.rest.post(url=self.url, data={
            "assetClass": "FX",
            "activityType": "AllOpen",
            "pageLimit": 0,
            "pageNumber": 2,
            "filterSelections": [
                "FX.Events.All.AllOpen"
            ],
        })
        self.rest.assertOk(r)
        self.rest.assertContentType(r)
        self.rest.assertContentLength(r, 6)
        rsp = r.json()
        assert len(rsp['tradeReferences']) == 0
        assert rsp['activityType'] == 'AllOpen'
        assert rsp['assetClass'] == 'FX'
        assert rsp['size'] == 0

    @istest
    @test_level('Component')
    @scenario_type('Positive')
    @epic(['MCPC-143'])
    @story(['MCPC-147'])
    @service_name('UIBackends')
    @log_per_test
    @timed
    def post_trades(self):
        rsp = self.get_filter_call()
        assert len(rsp['tradeReferences']) == 1
        tradeId = rsp['tradeReferences'][0]['id']
        serviceType = 'eventsideservice'
        methodName = 'trades'
        self.rest.url = '/{0}/{1}'.format(serviceType, methodName)
        self.url = self.rest.url
        listData =  [ tradeId ]
        """ Get all permissions object for the requested key """
        r = self.rest.post(url=self.url, data=listData)
        self.rest.assertOk(r)
        self.rest.assertContentType(r)
        self.rest.assertContentLength(r, 1)
        tradeRsp = r.json()
        assert tradeRsp[0]['id']  == tradeId

    @istest
    @test_level('Component')
    @scenario_type('Positive')
    @epic(['MCPC-143'])
    @story(['MCPC-147'])
    @service_name('UIBackends')
    @log_per_test
    @timed
    def post_trades_no_data(self):
        serviceType = 'eventsideservice'
        methodName = 'trades'
        self.rest.url = '/{0}/{1}'.format(serviceType, methodName)
        self.url = self.rest.url
        listData = ['1a23', '2abc']
        """ Get all permissions object for the requested key """
        r = self.rest.post(url=self.url, data=listData)
        self.rest.assertOk(r)
        self.rest.assertContentType(r)
        self.rest.assertContentLength(r, 0)

    def get_filter_call(self):
        serviceType = 'eventsideservice'
        methodName = 'filter'
        self.rest.url = '/{0}/{1}'.format(serviceType, methodName)
        self.url = self.rest.url
        """ Get all permissions object for the requested key """
        r = self.rest.post(url=self.url, data={
            "assetClass": "FX",
            "activityType": "AllOpen",
            "pageLimit": 1,
            "pageNumber": 2,
            "filterSelections": [
                "FX.Events.All.AllOpen"
            ],
        })
        self.rest.assertOk(r)
        self.rest.assertContentType(r)
        self.rest.assertContentLength(r, 6)
        return r.json()