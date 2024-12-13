import unittest

from core import utils


class TestUtils(unittest.TestCase):
    def test_check_value_bool_true_pass(self):
        utils.check_value('Check result', True, True)

    def test_check_value_bool_false_pass(self):
        utils.check_value('Check result', False, False)

    def test_check_value_bool_fail(self):
        text = '^Assertion failed: True and False - Check result Expected: True Actual: False$'
        with self.assertRaisesRegexp(AssertionError, text):
            utils.check_value('Check result', True, False)

    def test_check_value_string_true_pass(self):
        utils.check_value('Check result', 'True', 'True')

    def test_check_value_string_false_pass(self):
        utils.check_value('Check result', 'False', 'False')

    def test_check_value_string_case_true(self):
        utils.check_value('Check result', 'TRUE', 'true')

    def test_check_value_string_case_false(self):
        utils.check_value('Check result', 'FALSE', 'false')

    def test_check_value_string_vs_bool_fail(self):
        text = '^Assertion failed: True and False - Check result Expected: True Actual: False$'
        with self.assertRaisesRegexp(AssertionError, text):
            utils.check_value('Check result', True, 'False')

    def test_check_value_string_vs_bool_true_pass(self):
        utils.check_value('Check result', True, 'True')

    def test_check_value_string_vs_bool_false_pass(self):
        utils.check_value('Check result', False, 'False')

    def test_check_value_empty_string_false_pass(self):
        text = '^Assertion failed:  and False - Check result Expected:  Actual: False$'

        with self.assertRaisesRegexp(AssertionError, text):
            utils.check_value('Check result', '', 'False')

    def test_check_value_string_fail(self):
        text = '^Assertion failed: True and False - Check result Expected: True Actual: False$'

        with self.assertRaisesRegexp(AssertionError, text):
            utils.check_value('Check result', 'True', 'False')

    def test_check_value_number_(self):
        utils.check_value('Check result', 1.234567, 1.234567)

    def test_check_value_rounded_number(self):
        utils.check_value('Check result', 1.23456789, 1.234568)

    def test_check_value_number_vs_string(self):
        utils.check_value('Check result', 1.234567, '1.234567')

    def test_check_value_rounded_number_vs_string(self):
        utils.check_value('Check result', 1.2345678, '1.234568')

    def test_find_two_items_in_list_of_dictionary(self):
        items = [
            {
                "objectName": "BookTest",
                "listName": "Direct",
                "objectID": "10E2D1484B9E7609E05350FA020A353C"
            },
            {
                "objectName": "CloneBk1",
                "listName": "Direct",
                "objectID": "10E2E36E68E9760FE05350FA020AA4D9"
            }
            ]
        result = utils.find_in_list_of_dictionaries(items, objectName="CloneBk1", listName='Direct')

        self.assertEqual(result['objectID'], '10E2E36E68E9760FE05350FA020AA4D9', msg='Are not equal')

    def test_find_one_item_in_list_of_dictionary(self):
        items = [
            {
                "objectName": "BookTest",
                "listName": "Direct",
                "objectID": "10E2D1484B9E7609E05350FA020A353C"
            },
            {
                "objectName": "CloneBk1",
                "listName": "Direct",
                "objectID": "10E2E36E68E9760FE05350FA020AA4D9"
            }
            ]
        result = utils.find_in_list_of_dictionaries(items, objectName="CloneBk1")

        self.assertEqual(result['objectID'], '10E2E36E68E9760FE05350FA020AA4D9', msg='Are not equal')

    def test_find_no_items_in_list_of_dictionary(self):
        items = [
            {
                "objectName": "BookTest",
                "listName": "Direct",
                "objectID": "10E2D1484B9E7609E05350FA020A353C"
            },
            {
                "objectName": "CloneBk1",
                "listName": "Direct",
                "objectID": "10E2E36E68E9760FE05350FA020AA4D9"
            }
            ]
        result = utils.find_in_list_of_dictionaries(items, objectName="ZZZZ")

        self.assertIsNone(result)

    def test_find_no_keys_in_list_of_dictionary(self):
        items = [
            {
                "objectName": "BookTest",
                "listName": "Direct",
                "objectID": "10E2D1484B9E7609E05350FA020A353C"
            },
            {
                "objectName": "CloneBk1",
                "listName": "Direct",
                "objectID": "10E2E36E68E9760FE05350FA020AA4D9"
            }
            ]
        result = utils.find_in_list_of_dictionaries(items, ZZZZZ="CloneBk1")

        self.assertIsNone(result)

    def test_all_items_matches_in_list(self):
        items = ['b', 'd']
        list_ = ['a', 'b', 'c', 'd']
        utils.assertAllInList(items, list_)

    def test_all_items_not_matches_in_list(self):
        items = ['Z', 'ZZ']
        list_ = ['a', 'b', 'c', 'd']

        error_msg = "These items were missing from the first list. \['Z', 'ZZ'\]"

        with self.assertRaisesRegexp(utils.AutoAssertionError, error_msg):
            utils.assertAllInList(items, list_)

    def test_only_some_items_matches_in_list(self):
        items = ['a', 'b', 'c', 'Z']
        list_ = ['a', 'b', 'c', 'd']

        error_msg = "These items were missing from the first list. \['Z'\]"

        with self.assertRaisesRegexp(utils.AutoAssertionError, error_msg):
            utils.assertAllInList(items, list_)

    def test_dict_compare_match(self):
        """
        compare 2 dictionaries that are the same
        """
        dict1 = {'1': 'Rock',
                 '2': 'Paper',
                 '3': 'Scissors'}
        comparison = utils.DictCompare(dict1, dict1)
        self.assertTrue(comparison.result, msg='Dictionaries are the same')

    def test_dict_compare_extra_key_in_one(self):
        """
        compare 2 dictionaries with first dictionary containing an extra key
        """
        dict1 = {'1': 'Rock',
                 '2': 'Paper',
                 '3': 'Scissors',
                 '4': 'Kryptonite'}
        dict2 = {'1': 'Rock',
                 '2': 'Paper',
                 '3': 'Scissors'}
        error_msg = "Differences found between dictionaries"
        with self.assertRaisesRegexp(utils.AutoAssertionError, error_msg):
            utils.DictCompare(dict1, dict2)

    def test_dict_compare_extra_key_in_two(self):
        """
        compare 2 dictionaries with second dictionary containing an extra key
        """
        dict1 = {'1': 'Rock',
                 '2': 'Paper',
                 '3': 'Scissors'}
        dict2 = {'1': 'Rock',
                 '2': 'Paper',
                 '3': 'Scissors',
                 '4': 'Kryptonite'}
        error_msg = "Differences found between dictionaries"
        with self.assertRaisesRegexp(utils.AutoAssertionError, error_msg):
            utils.DictCompare(dict1, dict2)

    def test_dict_compare_different_keys(self):
        """
        compare 2 dictionaries with different keys
        """
        dict1 = {'1': 'Rock',
                 '2': 'Paper',
                 '3': 'Scissors'}
        dict2 = {'1': 'Rock',
                 '2': 'Paper',
                 '4': 'Scissors'}
        error_msg = "Differences found between dictionaries"
        with self.assertRaisesRegexp(utils.AutoAssertionError, error_msg):
            utils.DictCompare(dict1, dict2)

    def test_dict_compare_different_values(self):
        """
        compare 2 dictionaries with same key but different values
        """
        dict1 = {'1': 'Rock',
                 '2': 'Paper',
                 '3': 'Scissors'}
        dict2 = {'1': 'Rock',
                 '2': 'Sword',
                 '3': 'Kryptonite'}
        error_msg = "Differences found between dictionaries"
        with self.assertRaisesRegexp(utils.AutoAssertionError, error_msg):
            utils.DictCompare(dict1, dict2)

        with self.assertRaisesRegexp(utils.AutoAssertionError, error_msg):
            utils.DictCompare(dict2, dict1)

    def test_csv_compare_match(self):
        """

        """
        basepath = r'M:\MarkitWire_QTP\Auto_Python\KeywordTest\tests\Files\test_utils'
        #basepath = r'C:\Perforce\Testing\MarkitWire_QTP\Auto_Python\KeywordTest\tests\Files\test_utils'
        csv1 = utils.path_join(basepath, 'csv1.csv')
        csv2 = utils.path_join(basepath, 'csv1.csv')
        result = utils.CSVCompare(csv1, csv2)
        self.assertEqual(result.summary, [], msg='CSV Data is not the same')

    def test_csv_compare_csv1_extra_columns(self):
        """

        """
        basepath = r'M:\MarkitWire_QTP\Auto_Python\KeywordTest\tests\Files\test_utils'
        #basepath = r'C:\Perforce\Testing\MarkitWire_QTP\Auto_Python\KeywordTest\tests\Files\test_utils'
        csv1 = utils.path_join(basepath, 'csv1.csv')
        csv2 = utils.path_join(basepath, 'csv2.csv')
        error_msg = 'Differences found between csv data'
        with self.assertRaisesRegexp(utils.AutoAssertionError, error_msg):
            utils.CSVCompare(csv1, csv2)

    def test_csv_compare_csv2_extra_columns(self):
        """

        """
        basepath = r'M:\MarkitWire_QTP\Auto_Python\KeywordTest\tests\Files\test_utils'
        #basepath = r'C:\Perforce\Testing\MarkitWire_QTP\Auto_Python\KeywordTest\tests\Files\test_utils'
        csv1 = utils.path_join(basepath, 'csv1.csv')
        csv2 = utils.path_join(basepath, 'csv3.csv')
        error_msg = 'Differences found between csv data'
        with self.assertRaisesRegexp(utils.AutoAssertionError, error_msg):
            utils.CSVCompare(csv1, csv2)

    def test_csv_compare_diff_values(self):
        """

        """
        basepath = r'M:\MarkitWire_QTP\Auto_Python\KeywordTest\tests\Files\test_utils'
        #basepath = r'C:\Perforce\Testing\MarkitWire_QTP\Auto_Python\KeywordTest\tests\Files\test_utils'
        csv1 = utils.path_join(basepath, 'csv1.csv')
        csv2 = utils.path_join(basepath, 'csv4.csv')
        error_msg = 'Differences found between csv data'
        with self.assertRaisesRegexp(utils.AutoAssertionError, error_msg):
            utils.CSVCompare(csv1, csv2)

    def test_csv_compare_extra_rows(self):
        """

        """
        basepath = r'M:\MarkitWire_QTP\Auto_Python\KeywordTest\tests\Files\test_utils'
        #basepath = r'C:\Perforce\Testing\MarkitWire_QTP\Auto_Python\KeywordTest\tests\Files\test_utils'
        csv1 = utils.path_join(basepath, 'csv1.csv')
        csv2 = utils.path_join(basepath, 'csv5.csv')
        error_msg = 'CSV files are not the same size'
        with self.assertRaisesRegexp(utils.AutoAssertionError, error_msg):
            utils.CSVCompare(csv1, csv2)

    def test_csv_compare_sort_columns(self):
        """
        test compare different csvs but expect them to pass by sorting columns first
        """
        basepath = r'M:\MarkitWire_QTP\Auto_Python\KeywordTest\tests\Files\test_utils'
        #basepath = r'C:\Perforce\Testing\MarkitWire_QTP\Auto_Python\KeywordTest\tests\Files\test_utils'
        csv1 = utils.path_join(basepath, 'csv1.csv')
        csv2 = utils.path_join(basepath, 'csv6.csv')
        result = utils.CSVCompare(csv1, csv2, sort_by='ColumnA')
        self.assertEqual(result.summary, [], msg='CSV Data is not the same')

    def test_csv_compare_diff_row_order(self):
        """
        test compare csvs that contain same data but in a different row order
        """
        basepath = r'M:\MarkitWire_QTP\Auto_Python\KeywordTest\tests\Files\test_utils'
        #basepath = r'C:\Perforce\Testing\MarkitWire_QTP\Auto_Python\KeywordTest\tests\Files\test_utils'
        csv1 = utils.path_join(basepath, 'csv1.csv')
        csv2 = utils.path_join(basepath, 'csv6.csv')
        error_msg = 'Differences found between csv data'
        with self.assertRaisesRegexp(utils.AutoAssertionError, error_msg):
            utils.CSVCompare(csv1, csv2)

    def test_csv_compare_diff_column_order(self):
        """
        test compare csvs that contain same data but in a different column order
        """
        basepath = r'M:\MarkitWire_QTP\Auto_Python\KeywordTest\tests\Files\test_utils'
        #basepath = r'C:\Perforce\Testing\MarkitWire_QTP\Auto_Python\KeywordTest\tests\Files\test_utils'
        csv1 = utils.path_join(basepath, 'csv1.csv')
        csv2 = utils.path_join(basepath, 'csv7.csv')
        result = utils.CSVCompare(csv1, csv2)
        self.assertEqual(result.summary, [], msg='CSV Data is not the same')


if __name__ == '__main__':
    unittest.main()