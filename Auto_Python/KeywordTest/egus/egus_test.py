import os
import sys
sys.path.append(r'M:\MarkitWire_QTP\Auto_Python\KeywordTest')

from core import utils
from core.test import KeywordTest, KeywordTestProgram
from core.parameters import Parameters

from egus_community import EGUSCommunity
from egus_test_suite import EGUSTestSuites
from egus_process_sheet import EGUSProcessSheet
from egus_process_functions import EGUSProcessFunctions


def keyword_test_generator(test_suite):
    """
    Dynamically build a test method for the KeywordTest class based on the provided test_suite dictionary.
    The test_suite dictionary represents one test run.

    :param test_suite: An instance of the TestSuite class
    :return: a test method based on the test suite
    """

    def test(self, test_suite=test_suite):
        """
        A template for the test method for this test_suite row.
        Processes the data in the test suite dictionary and then starts the test running.

        :param test_suite: An instance of the TestSuite class
        """
        self.log.info('Start test case ' + self._testMethodName)

        parameters = Parameters(r'C:\MSTestConfig\EGUSConf.ini')

        parameters.add_parameter('TestName', test_suite.test_id)

        base_path = parameters.get_parameter('BasePath')

        #database = parameters.get_parameter('Database')

        filename = os.path.join(base_path, 'TestUserMappings', test_suite.user_mapping)

        parameters.add_parameter('UserMapping', filename)

        process_sheet_name = utils.path_join(base_path, 'TestProcesses', test_suite.process)

        community = EGUSCommunity(parameters=parameters)

        parameters.add_parameter('DealData', os.path.join(parameters.get_parameter('BasePath'),
                                                          'TradeData',
                                                          test_suite.data))

        process_functions = EGUSProcessFunctions(community, parameters)

        process_sheet = EGUSProcessSheet(process_sheet_name,
                                       community,
                                       parameters,
                                       process_functions
                                       )
        parameters.add_parameter('DealData', test_suite.data)
        
        parameters.add_parameter('TestSuiteInstance', test_suite)

        process_sheet.execute()

    return test


def add_tests_to_keyword_test():
    """
    Adds tests to the KeywordTest class base on the test suite
    """
    test_suites = EGUSTestSuites()

    # Add a new test case to KeywordTest for each row in the test suite
    for test_suite in test_suites.suites:
        test_name = test_suite.test_suite_name
        test = keyword_test_generator(test_suite)
        test.__name__ = test_name
        setattr(KeywordTest, test.__name__, test)


if __name__ == '__main__':
    add_tests_to_keyword_test()

    KeywordTestProgram()