import ConfigParser
import xlrd
import os
from core.logs import Logger


class TestSuites(object):
    """ A class to represent all of the test suites to be executed in this test run.

        Each item in the test suite represents one test to be executed.
    """
    def __init__(self, config_filename=r'C:\MSTestConfig\MWQTPConf.ini'):
        self.log = Logger().get_logger()

        self.QCPROCESSPREFIX = '[QCProcess]'

        config = ConfigParser.ConfigParser()

        config.read(config_filename)

        self.base_path = config.get('TestData', 'BasePath')
        
        self.log.info('BasePath: {s}'.format(s=self.base_path))

        self.test_suite = config.get('TestData', 'TestSuite')
        
        self.log.info('TestSuite: {s}'.format(s=self.test_suite))
        
        if self.test_suite[:len(self.QCPROCESSPREFIX)] == self.QCPROCESSPREFIX:
            self.suites = self.create_qc_test_suite()
        else:
            self.suites = self.create_excel_test_suite()

    def create_qc_test_suite(self):
        """ Create a test suite based on a QCPROCESSPREFIX base test suite. """

        try:
            process, data, user_mapping = self.test_suite.replace(self.QCPROCESSPREFIX, '').split('#')
        except ValueError:
            raise ValueError('Invalid test suite string: {test_suite}'.format(test_suite=self.test_suite))

        return [TestSuite(process, data, user_mapping)]

    def create_excel_test_suite(self):
        """ Create a test suite base on an Excel test suite file. """

        try:
            test_suite_file, test_suite_sheet = self.test_suite.split('#')
        except ValueError:
            raise ValueError('Invalid test suite string: {test_suite}'.format(test_suite=self.test_suite))

        test_suite_file = os.path.join(self.base_path, 'TestSuites', test_suite_file)

        rows = []
        with xlrd.open_workbook(test_suite_file) as workbook:
            sheet = workbook.sheet_by_name(test_suite_sheet)

            keys = [sheet.cell(0, col_index).value for col_index in xrange(sheet.ncols)]

            for row_index in xrange(1, sheet.nrows):
                row = {}
                for col_index in xrange(sheet.ncols):
                    row[keys[col_index]] = sheet.cell(row_index, col_index).value

                if row['RunTest'] == 'Yes':
                    rows.append(row)

        return self.build_excel_test_suite_list(rows)

    def build_excel_test_suite_list(self, rows):
        """ Create a list of test suites for each row in an Excel test suite file. """

        suites = []
        for row in rows:
            suites.append(TestSuite(row['Process'],
                                    row['Data'],
                                    row['UserMapping']))
        return suites


class TestSuite(object):
    """ A class to represent one test suite within the current set of test suites. """

    def __init__(self, process, data, user_mapping):
        self.process = process
        self.data = data
        self.user_mapping = user_mapping

        self.test_suite_name = self.get_suite_test_name()

    @staticmethod
    def format_filename(name):
        """ Format a test suite filename with no path or extension so it can be included in the name of the test.

            Example:
            For the file 'Exported\Smoke\V31\UniAmend_API2SS.txt' this function would return 'UniAmend_API2SS'
        """
        if '\\' in name:
            name = name.rsplit('\\', 1)[1]
        return name.split('.')[0]

    def get_suite_test_name(self):
        """ Return the name of the test to be used to identify the test when it's added to the KeywordTest class. """

        return 'test_{process}_{data}_{user_mapping}'.format(process=self.format_filename(self.process),
                                                             data=self.format_filename(self.data),
                                                             user_mapping=self.format_filename(self.user_mapping))