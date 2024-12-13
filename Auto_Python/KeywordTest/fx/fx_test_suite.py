import ConfigParser

from core.test_suite import TestSuite, TestSuites
from core.logs import Logger, logged


class FXTestSuites(TestSuites):
    """
    Implementation of TestSuites class specific for FX Tests
    """
    def __init__(self, config=None):
        """
        Initialisation method
        """
        if not config:
            config = r'C:\MSTestConfig\FXConf.ini'
        super(FXTestSuites, self).__init__(config)

    @logged()
    def create_qc_test_suite(self):
        """
        Create a test suite based on a QCPROCESSPREFIX base test suite
        """

        test_id, process, product, data, user_mapping = self.test_suite.replace(self.QCPROCESSPREFIX, '').split('#')

        return [FXTestSuite(process, data, user_mapping, test_id, product)]

    @logged()
    def build_excel_test_suite_list(self, rows):
        suites = []
        for row in rows:
            suites.append(FXTestSuite(row['Process'],
                                      row['Data'],
                                      row['UserMapping'],
                                      row['TestId'],
                                      row['Product']))
        return suites


class FXTestSuite(TestSuite):
    """
    Implementation of TestSuite specific to FX Tests
    """
    def __init__(self, process, data, user_mapping, test_id, product):
        """
        Initialisation method
        """
        super(FXTestSuite, self).__init__(process, data, user_mapping)

        self.test_id = test_id
        self.product = product
        self.reporting = False