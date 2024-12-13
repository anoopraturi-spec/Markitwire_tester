from nose.tools import istest
from core.test_decorators import test_level, log_per_test, timed
from platform_unification.common.pu_test_decorators import (epic, story, disabled, scenario_type, service_name,
                                                            jira_issue)
from platform_unification.common.base import ComponentLevelBase
from platform_unification.common.env_config import env_config


@istest
class UiSearchFields_ServiceTests(ComponentLevelBase):
    def __init__(self):
        serviceName = 'platform'
        serviceType = 'uisearchfields'
        super(UiSearchFields_ServiceTests, self).__init__()
        self.rest.host = self.rest.host % (serviceName, env_config.kubernetes_namespace, env_config.aws_cluster_id)
        self.rest.url = '/{0}/availableSearch'.format(serviceType)
        self.url = self.rest.url
        self.searchData = {"searchType" : "TestSearchType","fields" : ["test1","Test2","Test3", "Test4"]}
        self.updatedData = {"searchType" : "TestSearchType","fields" : ["test1","Test3"]}
        self.searthType = "TestSearchType"

    @istest
    @test_level('Component')
    @scenario_type('Positive')
    @epic(['MCPD-245'])
    @story(['MCPD-277'])
    @service_name('Platform')
    @log_per_test
    @timed
    def get_serchAvaiableTest(self):
        """ Get all available search from the system """
        r = self.rest.get(url=self.url)
       # self.rest.assertOk(r)
        self.rest.assertContentType(r)

    @istest
    @test_level('Component')
    @scenario_type('Negative')
    @epic(['MCPD-245'])
    @story(['MCPD-277'])
    @service_name('Platform')
    @log_per_test
    @timed
    def get_serchAvaiableNegativeTest(self):
        """ Get all available search from the system """
        r = self.rest.get(url=self.url, params={
                "searchType": "TestSearchType"
            })
        self.rest.assertContentType(r)
        self.rest.assertHttpCode(r, 204)


    @istest
    @test_level('Component')
    @scenario_type('Positive')
    @epic(['MCPD-245'])
    @story(['MCPD-277'])
    @service_name('Platform')
    @log_per_test
    @timed
    def post_new_searchService(self):
        """ Add new search type object """
        try:
            r = self.rest.post(url=self.url, data=self.searchData)
            self.rest.assertOk(r)
            self.rest.assertContentType(r)
        except Exception as exc:
            raise exc
        finally:
            # Clean up
            r = self.rest.delete(url=self.url, params={
                "searchType": "TestSearchType"
            })

    @istest
    @test_level('Component')
    @scenario_type('Negative')
    @epic(['MCPD-245'])
    @story(['MCPD-277'])
    @service_name('Platform')
    @log_per_test
    @timed
    def get_serchAvaiableDeleteNegativeTest(self):
        """ Get all available search from the system """
        r = self.rest.delete(url=self.url, params={
                "searchType": "TestSearchType"
            })
        self.rest.assertContentType(r)
        self.rest.assertHttpCode(r, 405)

    @istest
    @test_level('Component')
    @scenario_type('Positive')
    @epic(['MCPD-245'])
    @story(['MCPD-277'])
    @service_name('Platform')
    @log_per_test
    @timed
    def post_new_get_searchService(self):
        """ Add new search type object """
        try:
            r = self.rest.post(url=self.url, data=self.searchData)
            self.rest.assertOk(r)
            self.rest.assertContentType(r)
            r = self.rest.get(url=self.url, params={
                "searchType": self.searthType
            })
            self.rest.assertContentType(r)
            self.rest.assertHttpCode(r, 200)
            self.rest.assertContentLength(r, 1)

        except Exception as exc:
            raise exc
        finally:
            # Clean up
            r = self.rest.delete(url=self.url, params={
                "searchType": self.searthType
            })


    @istest
    @test_level('Component')
    @scenario_type('Positive')
    @epic(['MCPD-245'])
    @story(['MCPD-277'])
    @service_name('Platform')
    @log_per_test
    @timed
    def put_new_get_searchService(self):
        """ Add new search type object """
        try:
            r = self.rest.post(url=self.url, data=self.searchData)
            self.rest.assertOk(r)
            self.rest.assertContentType(r)

            r = self.rest.put(url=self.url, data=self.updatedData)
            self.rest.assertContentType(r)
            self.rest.assertHttpCode(r, 200)

            r = self.rest.get(url=self.url, params={
                "searchType": self.searthType
            })
            self.rest.assertOk(r)
            assert self.searthType in r.text

        except Exception as exc:
            raise exc
        finally:
            # Clean up
            r = self.rest.delete(url=self.url, params={
                "searchType": self.searthType
            })

    @istest
    @test_level('Component')
    @scenario_type('Positive')
    @epic(['MCPC-352'])
    @story(['MCPC-352'])
    @service_name('Platform')
    @log_per_test
    @timed
    def check_readiness(self):
        """ Get readiness object for the requested key """
        serviceType = 'uisearchfields'
        self.rest.url = '/{0}/readiness'.format(serviceType)
        self.url = self.rest.url
        r = self.rest.get(url=self.url, params={})
        self.rest.assertOk(r)
        self.rest.assertContentType(r)
        self.rest.assertContentLength(r, 3)