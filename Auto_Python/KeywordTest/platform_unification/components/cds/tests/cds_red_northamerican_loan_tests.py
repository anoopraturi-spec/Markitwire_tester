from nose.tools import istest
from requests import PreparedRequest

from core.test_decorators import test_level, log_per_test, timed
from platform_unification.common.pu_test_decorators import (epic, story, disabled, scenario_type, service_name,
                                                            jira_issue)
from platform_unification.common.base import ComponentLevelBase
from platform_unification.common.env_config import env_config
import unittest


@istest
class CDS_NorthAmericanLoan_ServiceTests(ComponentLevelBase):

    def __init__(self):
        serviceName = 'cds'
        serviceType = 'rednorthusaloan'
        super(CDS_NorthAmericanLoan_ServiceTests, self).__init__()
        self.rest.host = self.rest.host % (serviceName, env_config.kubernetes_namespace, env_config.aws_cluster_id)
        self.rest.url = '/{0}/NorthAmericanLoan'.format(serviceType)
        self.configUrl = '/{0}/NorthAmericanLoanConfig'.format(serviceType)
        self.testUrl = '/{0}/NorthAmericanLoanConfigTest'.format(serviceType)
        self.url = self.rest.url
        self.data = {'threshold': '10','minArchivalDays':'30'}


    def debug_response(self, r):
        self.log.info('----------------------------------------------------------')
        self.log.info('URL: {0}'.format(r.url))
        self.log.info('Request Headers: {0}'.format(r.request.headers))
        self.log.info('Request body: {0}'.format(r.request.body))
        self.log.info('Response Headers: {0}'.format(r.headers))
        self.log.info('Response Content: {0}'.format(r.content))
        self.log.info('----------------------------------------------------------')


    # Clear and Load Test Data to REST service
    def init_data(self):
        self.teardown_data()
        self.initialize_data()

    # Load Test Data to REST Services
    def initialize_data(self):
        files = {'file': open('data/V6_RED_Loans_North_America.xml', 'rb')}
        r = self.rest.post(url=self.testUrl+'/testInitialize', files=files)
        self.rest.assertOk(r)

    #
    # Remove Data from REST service cache
    #
    def teardown_data(self):
        r = self.rest.delete(url=self.testUrl+'/testTeardown')
        self.rest.assertOk(r)

    #
    # Assert whether the list in the response is the same as the given list
    #
    def assert_list(self, response, list):
        diff = filter(lambda x : not x in list, response.json())
        if not len(diff) == 0:
            raise AssertionError("%r != %r" % (response.json(), list))

    #@disabled
    @istest
    @test_level('Component')
    @scenario_type('Positive')
    @epic(['MCPC-63'])
    @story(['MCPC-145'])
    @service_name('CDS')
    @log_per_test
    @timed
    def get_config_status(self):
        """ Get all cache status from the system """
        r = self.rest.get(url=self.configUrl + '/status')
        self.rest.assertHttpCode(r, 200)
        self.rest.assertContentType(r)
        json_response = r.json()
        assert json_response['version'] == '6'
        assert json_response['reportType'] == 'redloansssl'


    #@disabled
    @istest
    @test_level('Component')
    @scenario_type('Positive')
    @epic(['MCPC-63'])
    @story(['MCPC-145'])
    @service_name('CDS')
    @log_per_test
    @timed
    def set_config_status(self):
        """ Set all status from the system """
        r = self.rest.put(url=self.configUrl, params={
                "threshold": self.data['threshold'],
                "minArchivalDays" : self.data['minArchivalDays']
        })
        self.rest.assertHttpCode(r, 200)
        self.rest.assertContentType(r)
        r = self.rest.get(url=self.configUrl + '/status')
        self.rest.assertHttpCode(r, 200)
        self.rest.assertContentType(r)
        json_response = r.json()
        self.log.info(self.data['minArchivalDays'])
        assert json_response['threshold'] == self.data['threshold']
        assert json_response['minArchivalDays'] == self.data['minArchivalDays']

    #@disabled
    @istest
    @test_level('Component')
    @scenario_type('Positive')
    @epic(['MCPC-63'])
    @story(['MCPC-145'])
    @service_name('CDS')
    @log_per_test
    @timed
    def set_config(self):
        """ Get all cache status from the system """
        r = self.rest.get(url=self.configUrl, params={
                "isEnable":'true'
        })
        self.rest.assertHttpCode(r, 200)
        self.rest.assertContentType(r)
        json_response = r.json()


    #@disabled
    @istest
    @test_level('Component')
    @scenario_type('Positive')
    @epic(['MCPC-63'])
    @story(['MCPC-145'])
    @service_name('CDS')
    @log_per_test
    @timed
    def get_config(self):
        """ Set all status from the system """
        r = self.rest.put(url=self.configUrl)
        self.rest.assertHttpCode(r, 200)
        self.rest.assertContentType(r)

    #@disabled
    @istest
    @test_level('Component')
    @scenario_type('Positive')
    @epic(['MCPC-63'])
    @story(['MCPC-145'])
    @service_name('CDS')
    @log_per_test
    @timed
    def get_rednorth_usaloan(self):
        """ Set all status from the system """
        self.init_data()
        """ Get all usa loan from the system """
        try:
            r = self.rest.get(url=self.url)
            self.rest.assertHttpCode(r, 200)
            self.rest.assertContentLength(r, 2)

        except Exception as exc:
            raise exc
        finally:
            # Clean up
            self.teardown_data()

    #@disabled
    @istest
    @test_level('Component')
    @scenario_type('Positive')
    @epic(['MCPC-63'])
    @story(['MCPC-145'])
    @service_name('CDS')
    @log_per_test
    @timed
    def get_rednorth_usaloan_entity(self):
        """ Set all status from the system """
        self.init_data()
        """ Get all usa loan from the system """
        try:
            r = self.rest.get(url=self.url + '/entity',  params={
                'entityCode' : '3BA7A5'
            })
            self.rest.assertHttpCode(r, 200)

        except Exception as exc:
            raise exc
        finally:
            # Clean up
            self.teardown_data()

    #@disabled
    @istest
    @test_level('Component')
    @scenario_type('Negative')
    @epic(['MCPC-63'])
    @story(['MCPC-145'])
    @service_name('CDS')
    @log_per_test
    @timed
    def get_rednorth_usaloan_entity_fail(self):
        """ Set all status from the system """
        self.init_data()
        """ Get all usa loan from the system """
        try:
            r = self.rest.get(url=self.url + '/entity',  params={
                'entityCode' : 'TEBOD'
            })
            self.rest.assertHttpCode(r, 204)

        except Exception as exc:
            raise exc
        finally:
            # Clean up
            self.teardown_data()

    #@disabled
    @istest
    @test_level('Component')
    @scenario_type('Negative')
    @epic(['MCPC-63'])
    @story(['MCPC-145'])
    @service_name('CDS')
    @log_per_test
    @timed
    def get_rednorth_usaloan_with_sourcedate(self):
        """ Set all status from the system """
        self.init_data()
        """ Get all usa loan from the system """
        try:
            r = self.rest.get(url=self.url,  params={
                'sourceDate' : '20160302'
            })
            self.rest.assertHttpCode(r, 200)
            self.rest.assertContentLength(r, 2)
        except Exception as exc:
            raise exc
        finally:
            # Clean up
            self.teardown_data()

    @istest
    @test_level('Component')
    @scenario_type('Positive')
    @epic(['MCPC-352'])
    @story(['MCPC-352'])
    @service_name('CDS')
    @log_per_test
    @timed
    def check_readiness(self):
        """ Get readiness object for the requested key """
        serviceType = 'rednorthusaloan'
        self.rest.url = '/{0}/readiness'.format(serviceType)
        self.url = self.rest.url
        r = self.rest.get(url=self.url, params={})
        self.rest.assertOk(r)
        self.rest.assertContentType(r)
        self.rest.assertContentLength(r, 3)