import unittest
import core.parameters
from core.utils import AutoAssertionError


class ParametersTest(unittest.TestCase):
    def setUp(self):
        self.parameters = core.parameters.Parameters()
        self.parameters.add_parameter('Param1', '1234')
        self.parameters.add_parameter('Param2', '5678')
        self.base_path = self.parameters.get_parameter('BasePath')

    def test_replace_one_parameter(self):
        self.assertEqual(self.parameters.replace_parameter('$param#Param1#'), '1234')

    def test_replace_one_parameter_different_case(self):
        self.assertEqual(self.parameters.replace_parameter('$param#param1#'), '1234')

    def test_replace_one_parameter_twice(self):
        self.assertEqual(self.parameters.replace_parameter('Z$param#Param1#Z$param#Param1#Z'),
                         'Z1234Z1234Z')

    def test_replace_two_parameters(self):
        self.assertEqual(self.parameters.replace_parameter('Z$param#Param1#Z$param#Param2#Z$param#Param1#Z'),
                         'Z1234Z5678Z1234Z')

    def test_replace_unknown_parameter(self):
        with self.assertRaisesRegexp(AutoAssertionError, 'Parameter not found in dictionary'):
            self.assertEqual(self.parameters.replace_parameter('$param#Unknown#'), '$param#Unknown#')

    def test_parameter_exists(self):
        self.assertTrue(self.parameters.parameter_exists('Param1'))

    def test_parameter_exists_upper_case(self):
        self.assertTrue(self.parameters.parameter_exists('PARAM1'))

    def test_parameter_exists_lower_case(self):
        self.assertTrue(self.parameters.parameter_exists('param1'))

    def test_parameter_does_not_exist(self):
        self.assertFalse(self.parameters.parameter_exists('Unknown'))

if __name__ == '__main__':
    unittest.main()