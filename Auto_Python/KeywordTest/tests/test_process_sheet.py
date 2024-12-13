import unittest
import core.process_sheet
import core.parameters
import core.process_functions
import core.utils


class ProcessSheetTest(unittest.TestCase):
    def setUp(self):
        self.parameters = core.parameters.Parameters()
        self.parameters.add_parameter('TrueValue', 'True')
        self.parameters.add_parameter('FalseValue', 'False')
        self.base_path = self.parameters.get_parameter('BasePath')

    def test_execute_if_true(self):
        process_functions = core.process_functions.ProcessFunctions(self.parameters)

        filename = core.utils.path_join(self.base_path,
                                        'TestProcesses',
                                        'Exported',
                                        'UnitTest',
                                        'KeywordTest',
                                        'KeywordTestExecuteIfTrue.txt')

        process_sheet = core.process_sheet.ProcessSheet(filename, self.parameters, process_functions)
        process_sheet.execute()

    def test_user(self):
        process_functions = core.process_functions.ProcessFunctions(self.parameters)

        filename = core.utils.path_join(self.base_path,
                                        'TestProcesses',
                                        'Exported',
                                        'UnitTest',
                                        'KeywordTest',
                                        'KeywordTestUser.txt')

        process_sheet = core.process_sheet.ProcessSheet(filename, self.parameters, process_functions)

        with self.assertRaisesRegexp(NotImplementedError, 'get_user_object'):
            process_sheet.execute()

if __name__ == '__main__':
    unittest.main()