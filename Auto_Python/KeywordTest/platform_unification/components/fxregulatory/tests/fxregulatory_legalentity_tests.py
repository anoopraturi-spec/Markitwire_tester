from nose.tools import istest
from requests import PreparedRequest

from core.test_decorators import test_level, log_per_test, timed
from platform_unification.common.pu_test_decorators import (epic, story, disabled, scenario_type, service_name,
                                                            jira_issue)
from platform_unification.common.base import ComponentLevelBase
from platform_unification.common.env_config import env_config


@istest
class FXRegulatory_LegalEntityServiceTests(ComponentLevelBase):

    def __init__(self):
        serviceName = 'fxregulatory'
        serviceType = 'legalEntity'
        super(FXRegulatory_LegalEntityServiceTests, self).__init__()
        self.rest.host = self.rest.host % (serviceName, env_config.kubernetes_namespace, env_config.aws_cluster_id)
        self.rest.url = '/legalentity/legalEntity'
        self.testUrl = '/legalentity/legalEntityTest'
        self.url = self.rest.url
        self.testData = 'ASSET,LEGALENTITYID,REGIME,REPOSITORY\nFX,MSERV_BIC00001111,ESMA,AAAA\nFX,MSERV_BIC00001111,ESMA,BBBB\nCredit,MSERV_BIC00002222,ESMA,CCCC\nCredit,MSERV_BIC00002222,ESMA,DDDD'

    def debug_response(self, r):
        self.log.info('----------------------------------------------------------')
        self.log.info('URL: {0}'.format(r.url))
        self.log.info('Request Headers: {0}'.format(r.request.headers))
        self.log.info('Request body: {0}'.format(r.request.body))
        self.log.info('Response Headers: {0}'.format(r.headers))
        self.log.info('Response Content: {0}'.format(r.content))
        self.log.info('----------------------------------------------------------')

    #
    # Load Test Data to REST service
    #
    def init_data(self):
        self.teardown_data
        # files = {'file': ('FXRegulatory LegalEntities.csv', open('data/FXRegulatory LegalEntities.csv', 'rb'), 'application/vnd.ms-excel')}
        files = {'file': ('FXRegulatory Legal Entities.csv', self.testData, 'application/vnd.ms-excel')}

        r = self.rest.post(url=self.testUrl+'/testInitialize', files=files)

        self.rest.assertOk(r)

    #
    # Assert whether the list in the response is the same as the given list
    #
    def assert_list(self, response, list):
        diff = filter(lambda x : not x in list, response.json())
        if not len(diff) == 0:
            raise AssertionError("%r != %r" % (response.json(), list))

    #
    # Remove Data from REST service cache
    #
    def teardown_data(self):
        r = self.rest.delete(url=self.testUrl+'/testTeardown')
        self.rest.assertOk(r)

    #@disabled
    @istest
    @test_level('Component')
    @scenario_type('Positive')
    @epic(['MCPD-122'])
    @story(['MCPD-660'])
    @service_name('FXRegulatory')
    @log_per_test
    @timed
    def get_no_content(self):
        self.teardown_data
        r = self.rest.get(url=self.url)
        self.rest.assertHttpCode(r, 204)
        self.rest.assertContentType(r)

    #@disabled
    @istest
    @test_level('Component')
    @scenario_type('Positive')
    @epic(['MCPD-122'])
    @story(['MCPD-660'])
    @service_name('FXRegulatory')
    @log_per_test
    @timed
    def get_all(self):
        self.init_data()

        try:
            """ Get all products from the system """
            r = self.rest.get(url=self.url)

            # Check we have the correct number of results
            #self.check_cache_size(4)
            self.rest.assertContentLength(r, 4)

            # check data
            self.assert_list(r, [{"asset":"FX","legalEntityId":"MSERV_BIC00001111","regime":"ESMA","classification":"AAAA"},
                                 {"asset":"FX","legalEntityId":"MSERV_BIC00001111","regime":"ESMA","classification":"BBBB"},
                                 {"asset":"Credit","legalEntityId":"MSERV_BIC00002222","regime":"ESMA","classification":"CCCC"},
                                 {"asset":"Credit","legalEntityId":"MSERV_BIC00002222","regime":"ESMA","classification":"DDDD"}])

        except Exception as exc:
            raise exc
        finally:
            # Clean up
            self.teardown_data()

    #@disabled
    @istest
    @test_level('Component')
    @scenario_type('Positive')
    @epic(['MCPD-122'])
    @story(['MCPD-660'])
    @service_name('FXRegulatory')
    @log_per_test
    @timed
    def get_legalEntity(self):
        self.init_data()
        try:
            r = self.rest.get(url=self.url, params={"asset": "FX","legalEntityId":"MSERV_BIC00001111","regime":"ESMA"})

            # Check we have the correct number of results
            self.rest.assertContentLength(r, 2)

            # check data
            self.assert_list(r, [{"asset":"FX","legalEntityId":"MSERV_BIC00001111","regime":"ESMA","classification":"AAAA"},
                                 {"asset":"FX","legalEntityId":"MSERV_BIC00001111","regime":"ESMA","classification":"BBBB"}])
        except Exception as exc:
            raise exc
        finally:
            # Clean up
            self.teardown_data()

    #@disabled
    @istest
    @test_level('Component')
    @scenario_type('Positive')
    @epic(['MCPD-122'])
    @story(['MCPD-660'])
    @service_name('Platform')
    @log_per_test
    @timed
    def post_new_legalEntity_to_existing_key(self):
        self.init_data()
        try:
            r = self.rest.post(url=self.url, data={
                "asset":"FX",
                "legalEntityId":"MSERV_BIC00001111",
                "regime":"ESMA",
                "classification":"TEST"
            })
            # Check call succeeded
            self.rest.assertOk(r)
            self.rest.assertContentType(r)

            # Check that we actually added it to the right thing
            r = self.rest.get(url=self.url)
            self.rest.assertContentLength(r, 5)
            r = self.rest.get(url=self.url, params={"asset": "FX","legalEntityId":"MSERV_BIC00001111","regime":"ESMA"})
            self.rest.assertContentLength(r, 3)
            self.assert_list(r, [{"asset":"FX","legalEntityId":"MSERV_BIC00001111","regime":"ESMA","classification":"AAAA"},
                                 {"asset":"FX","legalEntityId":"MSERV_BIC00001111","regime":"ESMA","classification":"BBBB"},
                                 {"asset":"FX","legalEntityId":"MSERV_BIC00001111","regime":"ESMA","classification":"TEST"}])
            r = self.rest.get(url=self.url, params={"asset": "Credit","legalEntityId":"MSERV_BIC00002222","regime":"ESMA"})
            self.rest.assertContentLength(r, 2)
            self.assert_list(r, [{"asset":"Credit","legalEntityId":"MSERV_BIC00002222","regime":"ESMA","classification":"CCCC"},
                                 {"asset":"Credit","legalEntityId":"MSERV_BIC00002222","regime":"ESMA","classification":"DDDD"}])

        except Exception as exc:
            raise exc
        finally:
            # Clean up
            self.teardown_data()

    #@disabled
    @istest
    @test_level('Component')
    @scenario_type('Positive')
    @epic(['MCPD-122'])
    @story(['MCPD-660'])
    @service_name('Platform')
    @log_per_test
    @timed
    def post_new_legalEntity_to_new_key(self):
        self.init_data()
        try:
            r = self.rest.post(url=self.url, data={
                "asset":"TEST",
                "legalEntityId":"MSERV_BIC0000TEST",
                "regime":"TEST",
                "classification":"TEST"
            })
            # Check call succeeded
            self.rest.assertOk(r)
            self.rest.assertContentType(r)

            # Check that we actually added it to the right thing
            r = self.rest.get(url=self.url)
            self.rest.assertContentLength(r, 5)
            r = self.rest.get(url=self.url, params={"asset": "TEST","legalEntityId":"MSERV_BIC0000TEST","regime":"TEST"})
            self.rest.assertContentLength(r, 1)
            self.assert_list(r, [{"asset":"TEST","legalEntityId":"MSERV_BIC0000TEST","regime":"TEST","classification":"TEST"}])
            r = self.rest.get(url=self.url, params={"asset": "FX","legalEntityId":"MSERV_BIC00001111","regime":"ESMA"})
            self.rest.assertContentLength(r, 2)
            self.assert_list(r, [{"asset":"FX","legalEntityId":"MSERV_BIC00001111","regime":"ESMA","classification":"AAAA"},
                                 {"asset":"FX","legalEntityId":"MSERV_BIC00001111","regime":"ESMA","classification":"BBBB"}])
            r = self.rest.get(url=self.url, params={"asset": "Credit","legalEntityId":"MSERV_BIC00002222","regime":"ESMA"})
            self.rest.assertContentLength(r, 2)
            self.assert_list(r, [{"asset":"Credit","legalEntityId":"MSERV_BIC00002222","regime":"ESMA","classification":"CCCC"},
                                 {"asset":"Credit","legalEntityId":"MSERV_BIC00002222","regime":"ESMA","classification":"DDDD"}])

        except Exception as exc:
            raise exc
        finally:
            # Clean up
            self.teardown_data()

    #@disabled
    @istest
    @test_level('Component')
    @scenario_type('Negative')
    @epic(['MCPD-122'])
    @story(['MCPD-660'])
    @service_name('Platform')
    @log_per_test
    @timed
    def post_existing_legalEntity(self):
        self.init_data()
        try:
            r = self.rest.post(url=self.url, data={
                "asset":"FX",
                "legalEntityId":"MSERV_BIC00001111",
                "regime":"ESMA",
                "classification":"AAAA"
            })
            # Check call failed correctly
            self.rest.assertHttpCode(r, 405)
            self.rest.assertContentType(r)

            # Check that we didn't actually add it
            r = self.rest.get(url=self.url)
            self.rest.assertContentLength(r, 4)
            r = self.rest.get(url=self.url, params={"asset": "FX","legalEntityId":"MSERV_BIC00001111","regime":"ESMA"})
            self.rest.assertContentLength(r, 2)
            self.assert_list(r, [{"asset":"FX","legalEntityId":"MSERV_BIC00001111","regime":"ESMA","classification":"AAAA"},
                                 {"asset":"FX","legalEntityId":"MSERV_BIC00001111","regime":"ESMA","classification":"BBBB"}])
            r = self.rest.get(url=self.url, params={"asset": "Credit","legalEntityId":"MSERV_BIC00002222","regime":"ESMA"})
            self.rest.assertContentLength(r, 2)
            self.assert_list(r, [{"asset":"Credit","legalEntityId":"MSERV_BIC00002222","regime":"ESMA","classification":"CCCC"},
                                 {"asset":"Credit","legalEntityId":"MSERV_BIC00002222","regime":"ESMA","classification":"DDDD"}])

        except Exception as exc:
            raise exc
        finally:
            # Clean up
            self.teardown_data()

    #@disabled
    @istest
    @test_level('Component')
    @scenario_type('Positive')
    @epic(['MCPD-122'])
    @story(['MCPD-660'])
    @service_name('Platform')
    @log_per_test
    @timed
    def delete_legalEntity(self):
        self.init_data()
        try:
            r = self.rest.delete(url=self.url, params={"asset":"FX","legalEntityId":"MSERV_BIC00001111","regime":"ESMA","classification":"AAAA"})
            # self.debug_response(r)
            self.rest.assertOk(r)

            # Check that we actually deleted it
            r = self.rest.get(url=self.url)
            self.rest.assertContentLength(r, 3)
            r = self.rest.get(url=self.url, params={"asset": "FX","legalEntityId":"MSERV_BIC00001111","regime":"ESMA"})
            self.rest.assertContentLength(r, 1)
            self.assert_list(r, [{"asset":"FX","legalEntityId":"MSERV_BIC00001111","regime":"ESMA","classification":"BBBB"}])
            r = self.rest.get(url=self.url, params={"asset": "Credit","legalEntityId":"MSERV_BIC00002222","regime":"ESMA"})
            self.rest.assertContentLength(r, 2)
            self.assert_list(r, [{"asset":"Credit","legalEntityId":"MSERV_BIC00002222","regime":"ESMA","classification":"CCCC"},
                                 {"asset":"Credit","legalEntityId":"MSERV_BIC00002222","regime":"ESMA","classification":"DDDD"}])
        except Exception as exc:
            raise exc
        finally:
            # Clean up
            self.teardown_data()

    #@disabled
    @istest
    @test_level('Component')
    @scenario_type('Negative')
    @epic(['MCPD-122'])
    @story(['MCPD-660'])
    @service_name('Platform')
    @log_per_test
    @timed
    def delete_nonexistant_legalEntity(self):
        self.init_data()
        try:
            r = self.rest.delete(url=self.url, params={"asset": "FX","legalEntityId":"MSERV_BIC00001111","regime":"ESMA","classification":"TEST"})

            self.rest.assertHttpCode(r, 405)
            self.rest.assertContentType(r)

            # Check that we didn't actually delete anything
            r = self.rest.get(url=self.url)
            self.rest.assertContentLength(r, 4)
            r = self.rest.get(url=self.url, params={"asset": "FX","legalEntityId":"MSERV_BIC00001111","regime":"ESMA"})
            self.rest.assertContentLength(r, 2)
            self.assert_list(r, [{"asset":"FX","legalEntityId":"MSERV_BIC00001111","regime":"ESMA","classification":"AAAA"},
                                 {"asset":"FX","legalEntityId":"MSERV_BIC00001111","regime":"ESMA","classification":"BBBB"}])
            r = self.rest.get(url=self.url, params={"asset": "Credit","legalEntityId":"MSERV_BIC00002222","regime":"ESMA"})
            self.rest.assertContentLength(r, 2)
            self.assert_list(r, [{"asset":"Credit","legalEntityId":"MSERV_BIC00002222","regime":"ESMA","classification":"CCCC"},
                                 {"asset":"Credit","legalEntityId":"MSERV_BIC00002222","regime":"ESMA","classification":"DDDD"}])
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
    @service_name('Platform')
    @log_per_test
    @timed
    def check_readiness(self):
        """ Get readiness object for the requested key """
        serviceType = 'legalentity'
        self.rest.url = '/{0}/readiness'.format(serviceType)
        self.url = self.rest.url
        r = self.rest.get(url=self.url, params={})
        self.rest.assertOk(r)
        self.rest.assertContentType(r)
        self.rest.assertContentLength(r, 3)