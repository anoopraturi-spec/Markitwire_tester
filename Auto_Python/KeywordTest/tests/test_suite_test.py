import unittest
import ConfigParser
import core.test_suite


class TestSuiteTest(unittest.TestCase):
    def setUp(self):
        self.config_file = r'C:\MSTestConfig\MWQTPConf.ini'
        self.config = ConfigParser.ConfigParser()
        self.config.optionxform = str
        self.config.read(self.config_file)
        self.original_test_suite = self.config.get('TestData', 'TestSuite')

    def test_invalid_test_suite_value(self):
        test_suite_string = 'An invalid test suite string'

        self.config.set('TestData', 'TestSuite', test_suite_string)
        self.write_config()

        exception_text = 'Invalid test suite string: {test_suite}'.format(test_suite=test_suite_string)

        with self.assertRaisesRegexp(ValueError, exception_text):
            core.test_suite.TestSuites()

    def test_invalid_qc_test_suite_value(self):
        test_suite_string = '[QCProcess]An invalid test suite string'

        self.config.set('TestData', 'TestSuite', test_suite_string)
        self.write_config()

        test_suite_string = test_suite_string.replace('[QCProcess]', '\[QCProcess\]')

        exception_text = 'Invalid test suite string: {test_suite}'.format(test_suite=test_suite_string)

        with self.assertRaisesRegexp(ValueError, exception_text):
            core.test_suite.TestSuites()

    def test_qc_test_suite(self):
        process = 'Exported\Smoke\V31\D2D_Transfer.txt'
        data = 'Exported\BasicDealer\FRAData.txt'
        user_mapping = 'Smoke\V31\D2DGUI_Users.txt'

        test_suite_string = '[QCProcess]{process}#{data}#{user_mapping}'.format(process=process,
                                                                                data=data,
                                                                                user_mapping=user_mapping)
        self.config.set('TestData', 'TestSuite', test_suite_string)
        self.write_config()

        test_suite = core.test_suite.TestSuites()

        self.assertEqual(len(test_suite.suites), 1)
        self.assertEqual(test_suite.suites[0].process, process)
        self.assertEqual(test_suite.suites[0].data, data)
        self.assertEqual(test_suite.suites[0].user_mapping, user_mapping)

    def test_excel_test_suite(self):
        filename = r'N:\Perforce\testing\MarkitWire_QTP\TestSuites\UnitTests\KeywordTest\BasicTestSuite.xls#Sheet1'

        self.config.set('TestData', 'TestSuite', filename)
        self.write_config()

        test_suite = core.test_suite.TestSuites()

        self.assertEqual(len(test_suite.suites), 2)
        self.assertEqual(test_suite.suites[0].process, 'Exported\Process2.txt')
        self.assertEqual(test_suite.suites[0].data, 'Data2.txt')
        self.assertEqual(test_suite.suites[0].user_mapping, 'UserMappings2.txt')
        self.assertEqual(test_suite.suites[1].process, 'Exported\Process4.txt')
        self.assertEqual(test_suite.suites[1].data, 'Data4.txt')
        self.assertEqual(test_suite.suites[1].user_mapping, 'UserMappings4.txt')

    def tearDown(self):
        self.config.set('TestData', 'TestSuite', self.original_test_suite)
        self.write_config()

    def write_config(self):
        class EqualsSpaceRemover:
            """ Override the write method of the file object returned by open so it doesn't have spaces around "=". """

            def __init__(self, new_output_file):
                self.output_file = new_output_file

            def write(self, text):
                self.output_file.write(text.replace(" = ", "="))

        with open(self.config_file, 'w') as f:
            self.config.write(EqualsSpaceRemover(f))


if __name__ == '__main__':
    unittest.main()