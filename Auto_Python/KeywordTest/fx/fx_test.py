import os
import sys
import uuid
import traceback
import socket
from datetime import datetime
from core import utils
from core.test import KeywordTest, KeywordTestProgram
from core.parameters import Parameters

from fx_community import FXCommunity
from fx_test_suite import FXTestSuites
from fx_process_sheet import FXProcessSheet
from fx_process_functions import FXProcessFunctions
from fx.fx_database_connection import FXDatabaseConnection
from fx.fx_elastic_search import FXElasticSearch


def keyword_test_generator(test_suite, config=None):
    """
    Dynamically build a test method for the KeywordTest class based on the provided test_suite dictionary.
    The test_suite dictionary represents one test run.

    :param test_suite: An instance of the TestSuite class
    :return: a test method based on the test suite
    """

    def test(self, test_suite=test_suite, config=config):
        """
        A template for the test method for this test_suite row.
        Processes the data in the test suite dictionary and then starts the test running.

        :param test_suite: An instance of the TestSuite class
        """
        self.log.info('Start test case ' + self._testMethodName)

        parameters = Parameters(config_file=r'C:\MSTestConfig\FXConf.ini')

        es = FXElasticSearch(parameters, index='fxba_test_results')

        parameters.load_csv_into_parameters(utils.path_join('SupportFiles',
                                                            'ErrorCodes',
                                                            'FX_ErrorCodes.csv'))
        parameters.add_parameter('TestName', test_suite.test_id)

        base_path = parameters.get_parameter('BasePath')

        database = parameters.get_parameter('Database')

        filename = os.path.join(base_path, 'TestUserMappings', test_suite.user_mapping)

        parameters.add_parameter('UserMapping', filename)

        process_sheet_name = utils.path_join(base_path, 'TestProcesses', test_suite.process)
        parameters.add_parameter('TestProcess', process_sheet_name)
        parameters.add_parameter('TestName', test_suite.test_id)

        parameters.add_parameter('DealData', os.path.join(parameters.get_parameter('BasePath'),
                                                          'TradeData',
                                                          test_suite.data))

        self.testrun_id = str(uuid.uuid4()).replace('-', '')

        results = {
                        "test_name": parameters.get_parameter('TestName'),
                        "test_path": process_sheet_name,
                        "hostname": socket.gethostname(),
                        "trade_data": parameters.get_parameter('DealData'),
                        "namespace": parameters.get_parameter('platform').replace("&", "n").replace(" ",  ""),
                        "testrun_id": os.getenv("TEST_RUN_ID", self.testrun_id),
                        "user_mapping": parameters.get_parameter('usermapping'),
                        "server": parameters.get_parameter('fxwebui'),
                        "test_start": datetime.utcnow().isoformat(),
                        "test_area" : parameters.get_parameter('testarea'),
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

        parameters.add_parameter('json_result', {"testresult": results})

        try:
            community = FXCommunity(parameters=parameters)

            # TODO: Populate products
            products = ''
            process_functions = FXProcessFunctions(community, products, parameters)

            process_sheet = FXProcessSheet(process_sheet_name,
                                           community,
                                           products,
                                           parameters,
                                           process_functions)
            process_sheet.execute()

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
    """
    Adds tests to the KeywordTest class base on the test suite
    """
    test_suites = FXTestSuites(config)

    # Add a new test case to KeywordTest for each row in the test suite
    for test_suite in test_suites.suites:
        test_name = test_suite.test_suite_name
        test = keyword_test_generator(test_suite, config)
        test.__name__ = test_name
        setattr(KeywordTest, test.__name__, test)


if __name__ == '__main__':

    if "CONFIG_FILE" in os.environ.keys():
        config_file = os.environ["CONFIG_FILE"]
    else:
        config_file = None

    add_tests_to_keyword_test(config_file)

    KeywordTestProgram()