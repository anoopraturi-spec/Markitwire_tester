import uuid
import os
import sys
import traceback
from datetime import datetime
import mw_community
import mw_process_sheet
import mw_process_functions
import mw_test_suite
from mw_products import Products
from mw_permissions import MWPermissions
from mw_database_connection import MWDatabaseConnection
from core.test import KeywordTest, KeywordTestProgram
from mw_elastic_search import MWElasticSearch
import core.parameters
import json



def keyword_test_generator(test_suite, config=None):
    """ Dynamically build a test method for the KeywordTest class based on the provided test_suite dictionary.

        The test_suite dictionary represents one test run.
    """

    def test(self, test_suite=test_suite, config=config):
        """ A template for the test method for this test_suite row. """

        self.log.info('Start test case ' + self._testMethodName)

        parameters = core.parameters.Parameters(config_file=config)
        es = MWElasticSearch(parameters)

        parameters.add_parameter('TestFramework', 'KeywordTest')
        parameters.add_parameter('TestName', test_suite.test_id)

        base_path = parameters.get_parameter('BasePath')

        products = Products(base_path)

        parameters.add_parameter('Product', products.get_or_product_name(test_suite.product))
        parameters.add_parameter('ProductName', products.get_standard_product_name(test_suite.product))
        parameters.add_parameter('ProductCode', products.get_short_code(test_suite.product))
        parameters.add_parameter('Reporting', test_suite.reporting)
        parameters.add_parameter('UserMapping', test_suite.user_mapping)
        parameters.add_parameter('TestProcess', test_suite.process)
        parameters.add_parameter('InternalComment', test_suite.internal_comment)
        parameters.add_parameter('ClearingHouse', test_suite.clearinghouse)
        #Fetching the value of Legacy from test runner i.e postman parameters
        # if 'Legacy' in os.environ:
        #     parameters.add_parameter('Legacy', os.environ['Legacy'])

        parameters.add_parameter('DealData', test_suite.data)

        parameters.add_parameter('TestSuiteInstance', test_suite)
        parameters.add_parameter("TradeInputFilePath", os.path.dirname(parameters.get_parameter('DealData')))
        parameters.add_parameter("TradeInputFileName", os.path.basename(parameters.get_parameter('DealData')))
        parameters.add_parameter('RigNum', parameters.get_parameter('platform')[-1:] )
        self.testrun_id = str(uuid.uuid4()).replace('-', '')

        results = {
                        "test_name": parameters.get_parameter('TestName'),
                        "test_path": parameters.get_parameter('TestProcess'),
                        "hostname": parameters.get_parameter('pcname'),
                        "trade_data": parameters.get_parameter('DealData'),
                        "namespace": parameters.get_parameter('platform').replace("&", "n").replace(" ",  ""),
                        "testrun_id": os.getenv("TEST_RUN_ID", self.testrun_id),
                        "user_mapping": parameters.get_parameter('usermapping'),
                        "tms_server_version": parameters.get_parameter('tmsserverversion'),
                        "tms_server": parameters.get_parameter('tmsserver'),
                        "thin_api_server": parameters.get_parameter('thinapiserver'),
                        "tc_web_server": parameters.get_parameter('tcwebserver'),
                        "test_area" : parameters.get_parameter('testarea'),
                        "test_start": datetime.utcnow().isoformat(),
                        #"serverbuild": parameters.get_parameter('serverbuild'),
                        "attributes": {},
                        "test_end": "",
                        "time_taken": "",
                        "reason": "",
                        "result": "",
                        "test_steps": [],
                        "test_log_file": parameters.get_parameter('debuglog'),
                        "test_type": "smoke" if "Smoke" in parameters.get_parameter('TestProcess') else "regression",
                        "database": parameters.get_parameter('Database')
        }
        results["attributes"]["product"] = products.get_broker_notification_name(test_suite.product)

        parameters.add_parameter('json_result', {"testresult": results})

        database = parameters.get_parameter('Database')

        try:
            if database:
                read_db = MWDatabaseConnection(database, parameters)
                permissions_db = MWPermissions(database)
            else:
                read_db = None
                permissions_db = None

            community = mw_community.DefaultMWCommunity(parameters, permissions_db, read_db)

            process_functions = mw_process_functions.MWProcessFunctions(community,
                                                                        products,
                                                                        parameters,
                                                                        read_db,
                                                                        permissions_db)

            process_sheet = mw_process_sheet.MWProcessSheet(test_suite.process,
                                                            community,
                                                            products,
                                                            parameters,
                                                            process_functions,
                                                            read_db,
                                                            permissions_db)

            process_sheet.execute()

            process_sheet.end_user_sessions()

            parameters.get_parameter("json_result")['testresult']['result'] = 'Passed'
            print "kkr"+str(parameters)

        except Exception as e:
            if sys.exc_info()[0]:
                parameters.get_parameter("json_result")['testresult']['result'] = 'Failed'
                stack_trace = "{e}".format(e=traceback.extract_tb(sys.exc_info()[2]))
                parameters.get_parameter("json_result")['testresult']['reason'] = "{st} {er}".format(st=stack_trace,
                                                                                                    er=sys.exc_info()[1])
                es.add_additional_details_and_push_to_es()
            raise

        es.add_additional_details_and_push_to_es()

    return test


def add_tests_to_keyword_test(config=None):
    """ Adds tests to the KeywordTest class base on the test suite. """

    test_suites = mw_test_suite.MWTestSuites(config=config)

    # Add a new test case to KeywordTest for each row in the test suite
    for test_suite in test_suites.suites:
        test_name = test_suite.test_suite_name
        test = keyword_test_generator(test_suite, config)
        test.__name__ = test_name
        setattr(KeywordTest, test.__name__, test)


if __name__ == '__main__':
    """ First add the required tests to KeywordTest.

        Then start the test program.
    """
    if "CONFIG_FILE" in os.environ.keys():
        config_file = os.environ["CONFIG_FILE"]
    else:
        config_file = None

    add_tests_to_keyword_test(config_file)

    KeywordTestProgram()
