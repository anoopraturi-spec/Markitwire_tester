from nose.tools import istest
from core.test_decorators import test_level, log_per_test, timed
from platform_unification.common.pu_test_decorators import (epic, story, disabled, scenario_type, service_name,
                                                            jira_issue)
from platform_unification.common.base import ComponentLevelBase
from platform_unification.common.env_config import env_config


@istest
class DataDictionary_UIFiltersServiceTests(ComponentLevelBase):
    def __init__(self):
        serviceName = 'platform'
        serviceType = 'datadictionary'
        super(DataDictionary_UIFiltersServiceTests, self).__init__()
        self.rest.host = self.rest.host % (serviceName, env_config.kubernetes_namespace, env_config.aws_cluster_id)
        self.rest.url = '/{0}/uifilters'.format(serviceType)
        self.url = self.rest.url

    #@disabled
    @istest
    @test_level('Component')
    @scenario_type('Positive')
    @epic(['MCPD-122'])
    @story(['MCPD-660'])
    @service_name('Platform')
    @log_per_test
    @timed
    def get_uifilters(self):
        """ Get all products from the system """
        r = self.rest.get(url=self.url)
        self.rest.assertOk(r)
        self.rest.assertContentType(r)
        self.rest.assertContentLength(r, 38)

    #@disabled
    @istest
    @test_level('Component')
    @scenario_type('Positive')
    @epic(['MCPD-122'])
    @story(['MCPD-660'])
    @service_name('Platform')
    @log_per_test
    @timed
    def get_uifilter(self):
        """ Get product object for the requested key """
        r = self.rest.get(url=self.url, params={
            "id": "Credit.Events.Increase",
        })
        self.rest.assertOk(r)
        self.rest.assertContentType(r)
        self.rest.assertContentLength(r, 1)

    #@disabled
    @istest
    @test_level('Component')
    @scenario_type('Negative')
    @epic(['MCPD-122'])
    @story(['MCPD-660'])
    @service_name('Platform')
    @log_per_test
    @timed
    def get_nonexistent_uifilter(self):
        """ Get product object for the requested key """
        r = self.rest.get(url=self.url, params={
            "id": "TestUIFilter1",
        })
        self.rest.assertHttpCode(r, 204)
        self.rest.assertContentType(r)

    #@disabled
    @istest
    @test_level('Component')
    @scenario_type('Positive')
    @epic(['MCPD-122'])
    @story(['MCPD-660'])
    @service_name('Platform')
    @log_per_test
    @timed
    def post_new_uifilter(self):
        """ Add new product object """
        try:
            r = self.rest.post(url=self.url, data={
                "allOpen": "true",
                "assetClass": "Credit",
                "category": "Events",
                "description": "All transactions with a type of Increase",
                "esQuery": "businessEvent",
                "fieldId": "TestUIFilter2",
                "fieldName": "Increase",
                "type": "Transaction"
            })
            self.rest.assertOk(r)
            self.rest.assertContentType(r)
        except Exception as exc:
            raise exc
        finally:
            # Clean up
            r = self.rest.delete(url=self.url, params={
                "id": "TestUIFilter2"
            })

    #@disabled
    @istest
    @test_level('Component')
    @scenario_type('Negative')
    @epic(['MCPD-122'])
    @story(['MCPD-660'])
    @service_name('Platform')
    @log_per_test
    @timed
    def post_existing_uifilter(self):
        """ Attempt to add an existing product object """
        try:
            r = self.rest.post(url=self.url, data={
                "allOpen": "true",
                "assetClass": "Credit",
                "category": "Events",
                "description": "All transactions with a type of Increase",
                "esQuery": "businessEvent",
                "fieldId": "TestUIFilter3",
                "fieldName": "Increase",
                "type": "Transaction"
            })
            self.rest.assertOk(r)

            r = self.rest.post(url=self.url, data={
                "allOpen": "true",
                "assetClass": "Credit",
                "category": "Events",
                "description": "All transactions with a type of Increase",
                "esQuery": "businessEvent",
                "fieldId": "TestUIFilter3",
                "fieldName": "Increase",
                "type": "Transaction"
            })
            self.rest.assertHttpCode(r, 405)
            self.rest.assertContentType(r)
        except Exception as exc:
            raise exc
        finally:
            # Clean up
            r = self.rest.delete(url=self.url, params={
                "id": "TestUIFilter3"
            })

    #@disabled
    @istest
    @test_level('Component')
    @scenario_type('Positive')
    @epic(['MCPD-122'])
    @story(['MCPD-660'])
    @service_name('Platform')
    @log_per_test
    @timed
    def update_uifilter(self):
        """ Update existing product object """
        try:
            r = self.rest.post(url=self.url, data={
                "allOpen": "true",
                "assetClass": "Credit",
                "category": "Events",
                "description": "All transactions with a type of Increase",
                "esQuery": "businessEvent",
                "fieldId": "TestUIFilter4",
                "fieldName": "Increase",
                "type": "Transaction"
            })
            self.rest.assertOk(r)

            r = self.rest.put(url=self.url, data={
                "allOpen": "true",
                "assetClass": "Credit",
                "category": "Events",
                "description": "All transactions with a type of Increase - modified",
                "esQuery": "businessEvent",
                "fieldId": "TestUIFilter4",
                "fieldName": "Increase",
                "type": "Transaction"
            })
            self.rest.assertOk(r)
            self.rest.assertContentType(r)
        except Exception as exc:
            raise exc
        finally:
            # Clean up
            r = self.rest.delete(url=self.url, params={
                "id": "TestUIFilter4"
            })

    #@disabled
    @istest
    @test_level('Component')
    @scenario_type('Negative')
    @epic(['MCPD-122'])
    @story(['MCPD-660'])
    @service_name('Platform')
    @log_per_test
    @timed
    def update_nonexistent_uifilter(self):
        """ Attempt to update a non-existent product object """
        r = self.rest.put(url=self.url, data={
                "allOpen": "true",
                "assetClass": "Credit",
                "category": "Events",
                "description": "All transactions with a type of Increase",
                "esQuery": "businessEvent",
                "fieldId": "TestUIFilter5",
                "fieldName": "Increase",
                "type": "Transaction"
        })
        self.rest.assertHttpCode(r, 405)

    #@disabled
    @istest
    @test_level('Component')
    @epic(['MCPD-122'])
    @story(['MCPD-660'])
    @service_name('Platform')
    @log_per_test
    @timed
    def delete_uifilter(self):
        """ Delete existing product object """
        try:
            r = self.rest.post(url=self.url, data={
                "allOpen": "true",
                "assetClass": "Credit",
                "category": "Events",
                "description": "All transactions with a type of Increase",
                "esQuery": "businessEvent",
                "fieldId": "TestUIFilter6",
                "fieldName": "Increase",
                "type": "Transaction"
            })
            self.rest.assertOk(r)
        except Exception as exc:
            raise exc
        finally:
            r = self.rest.delete(url=self.url, params={
                "id": "TestUIFilter6"
            })
            self.rest.assertOk(r)
            self.rest.assertContentType(r)

    #@disabled
    @istest
    @test_level('Component')
    @epic(['MCPD-122'])
    @story(['MCPD-660'])
    @service_name('Platform')
    @log_per_test
    @timed
    def delete_nonexistent_uifilter(self):
        """ Attempt to update a non-existent product object """
        r = self.rest.delete(url=self.url, params={
            "id": "TestUIFilter7"
        })
        self.rest.assertHttpCode(r, 405)
        self.rest.assertContentType(r)


    @disabled
    @istest
    def cleanup(self):
        r = self.rest.delete(url=self.url, params={"id": "TestUIFilter1"})
        r = self.rest.delete(url=self.url, params={"id": "TestUIFilter2"})
        r = self.rest.delete(url=self.url, params={"id": "TestUIFilter3"})
        r = self.rest.delete(url=self.url, params={"id": "TestUIFilter4"})
        r = self.rest.delete(url=self.url, params={"id": "TestUIFilter5"})
        r = self.rest.delete(url=self.url, params={"id": "TestUIFilter6"})
        r = self.rest.delete(url=self.url, params={"id": "TestUIFilter7"})
        r = self.rest.get(url=self.url)
