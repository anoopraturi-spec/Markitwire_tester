import unittest
import xmlrunner
from logs import OutputRedirector, Logger
import os
import sys


class KeywordTest(unittest.TestCase):
    """ This class is the unit test class for running keyword tests.

        It contains no test methods.

        This is because they are added at runtime based on what is in the test suite.
    """
    @classmethod
    def setUpClass(cls):
        cls.log = Logger().get_logger()


def keyword_test_generator(test_suite):
    """ Dynamically build a test method for the KeywordTest class based on the provided test_suite dictionary.

        The test_suite dictionary represents one test run.
    """

    def test(self):
        """ This function raises NotImplementedError because it must be implemented in a derived class. """
        raise NotImplementedError

    return test


def add_tests_to_keyword_test():
    """ This function raises NotImplementedError because it must be overridden in the test script for the product. """

    raise NotImplementedError


class KeywordTestProgram(unittest.TestProgram):
    """ A class which contains an overloaded version of the runTests method.

        This allows us to redirect the output of the test to a log file.
    """
    def runTests(self, *args, **kwargs):
        with OutputRedirector():
            output = Logger().instance.get_log_path()

            if os.getenv('AUTOPYTHON_TIMESTAMP', None):
                outsuffix = os.getenv('AUTOPYTHON_TIMESTAMP')
            else:
                outsuffix = Logger().instance.get_date()

            self.testRunner = xmlrunner.XMLTestRunner(output=output, outsuffix=outsuffix, stream=sys.stdout)

            super(KeywordTestProgram, self).runTests()


if __name__ == '__main__':
    """ First add the required tests to KeywordTest.

        Then start the test program.
    """
    add_tests_to_keyword_test()

    KeywordTestProgram()
