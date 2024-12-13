import unittest

from core.json_functions import (get_json_repr, get_python_repr, pretty_print_json, get_value_from_json,
                                 perform_json_checks)
from core.utils import get_checklist


class JSONTest(unittest.TestCase):
    def test_get_json(self):
        """
        Verifies JSON can be loaded from dict
        """
        input = [{
            'key1': {
                'key1-1': 'value1-1',
                'key1-2': 'value1-2'
            },
            'key2': {
                'key2-1': 21,
                'key2-2': 22
            }
        }]
        expected = '[{"key2": {"key2-1": 21, "key2-2": 22}, "key1": {"key1-2": "value1-2", "key1-1": "value1-1"}}]'

        output = get_json_repr(input)
        self.assertEqual(output, expected)

    def test_set_json(self):
        """
        Verifies encoding a dict to JSON then back to dict returns same data
        """
        input = [{
            'key1': {
                'key1-1': 'value1-1',
                'key1-2': 'value1-2'
            },
            'key2': {
                'key2-1': 21,
                'key2-2': 22
            }
        }]

        output = get_json_repr(input)
        output = get_python_repr(output)
        self.assertEqual(output, input)

    def test_pretty_print_json(self):
        """
        Pretty prints JSON output
        """
        input = [{
            'key1': {
                'key1-1': 'value1-1',
                'key1-2': 'value1-2'
            },
            'key2': {
                'key2-1': 21,
                'key2-2': 22
            }
        }]
        expected = '"[{\\"key2\\": {\\"key2-1\\": 21, \\"key2-2\\": 22}, \\"key1\\": {\\"key1-2\\": \\"value1-2\\", ' \
                   '\\"key1-1\\": \\"value1-1\\"}}]"'

        output = get_json_repr(input)
        output = pretty_print_json(output)
        self.assertEqual(output, expected)

    def test_get_json_value(self):
        """
        Verifies access to any key within nested dictionary returned by conversion from JSON to Python representation
        """
        test_json = {
            'key1': {
                'key2': {
                    'key3': 'deep',
                    'key4': {
                        'key5': 'deeper'
                    }
                }
            }
        }

        #          lookup keys              expected value
        lookup = [['key1/key2/key3',        'deep'],
                  ['key1/key2/key4/key5',   'deeper'],
                  ['key1',                  {'key2': {'key3': 'deep', 'key4': {'key5': 'deeper'}}}],
                  ['key1/key2',             {'key3': 'deep', 'key4': {'key5': 'deeper'}}]]

        test_json = get_json_repr(test_json)
        for item, expected in lookup:
            actual = get_value_from_json(test_json, item)
            self.assertEqual(actual, expected)

    def test_get_json_value_list(self):
        """
        Verifies access to any key within nested dictionary returned by conversion from JSON to Python representation
        """
        test_json = {
            "apiVersion": "1",
            "meta": {
                "paged": True
            },
            "success": True,
            "actions": [],
            "data": [{
                "destinationId":"Notify",
                "mservStrategyId": "FXWEBmUEJBDUMFVAJBUXNotifye57abba3edaf42c19a4502b72b6d6e",
                "externalStrategyId": "mEAXCV7MNDAXCUU"
            }]
        }

        #          lookup keys                      expected value
        lookup = [['data/list/externalStrategyId',  'mEAXCV7MNDAXCUU'],]

        test_json = get_json_repr(test_json)
        for item, expected in lookup:
            actual = get_value_from_json(test_json, item)
            self.assertEqual(actual, expected)

    def test_api_call(self):
        """
        Test getting data out of actual api call return value
        """
        test_json = {
            "apiVersion": "1",
            "meta": {
                "paged": True,
                "start": 1,
                "limit": 25,
                "count": 1,
                "total": 1
            },
            "success": True,
            "responseMessage": "Results for search executed @ Wed Nov 12 15:39:23 GMT 2014",
            "actions": [],
            "data": [{
                "sourceId": "mUEJBDUMFVAJBUX",
                "destinationId": "Notify",
                "environment": "FXWEB",
                "mservStrategyId": "FXWEBmUEJBDUMFVAJBUXNotify32f21dfbf39c46668641b1dc4df072",
                "externalStrategyId": "mEALBFROZ5QLBEO",
                "party1MarkitSERVEntityId": "mUEGA7WQSTIGB42",
                "party2MarkitSERVEntityId": "mUEQCH5R6WYQDQM",
                "deal": [{
                    "revision": 1,
                    "dealId": "32f21dfbf39c46668641b1dc4df072",
                    "mservDealId": "mEADAFVOJ7QDAI3-:-32f21dfbf39c46668641b1dc4df072",
                    "leg": [{
                        "sourceId": "mUEJBDUMFVAJBUX",
                        "messageId": "32f21dfbf39c46668641b1dc4df072",
                        "legUniqueId": "32f21dfbf39c46668641b1dc4df072",
                        "mservLegId": "mEADAFVOJ7QDAI3-:-32f21dfbf39c46668641b1dc4df072",
                        "sequenceNumber": 1,
                    }]
                }],
                "mSERVTraderUserId": "mUUZDMDOSYAZIY2",
                "actions": [{
                    "href": "https://fxweb-test.mserv.local/fxweb-server/api/strategies/mEALBFROZ5QLBEO",
                    "rel": "self"
                }, {
                    "href": "https://fxweb-test.mserv.local/fxweb-server/api/strategies/mEALBFROZ5QLBEO/events",
                    "rel": "events"
                }]
            }]
        }
        lookup = [['data/list/externalStrategyId',             'mEALBFROZ5QLBEO'],
                  ['data/list/deal/list/dealId',               '32f21dfbf39c46668641b1dc4df072'],
                  ['data/list/deal/list/leg/list/legUniqueId', '32f21dfbf39c46668641b1dc4df072']]

        test_json = get_json_repr(test_json)
        for item, expected in lookup:
            actual = get_value_from_json(test_json, item)
            self.assertEqual(actual, expected)

    def test_fails_to_get_json(self):
        """
        Verify error when cannot convert Python representation to JSON representation
        """
        py_repr = r'C:\Some\Roads\Are\Never\Walked.txt'
        with self.assertRaises(TypeError):
            get_json_repr(input)

    def test_invalid_key(self):
        """
        Verify error when requested key doesnt exist in Python representation of JSON
        """
        test_json = {'key': 'value'}
        test_json = get_json_repr(test_json)
        test_json = get_value_from_json(test_json, 'key1')
        self.assertEquals(test_json, '<<FIELD_VALUE_BLANK>>')
            

    def test_get_json_repr_with_none(self):
        """
        verify if None is passed in then None is returned
        """
        test_json = get_value_from_json(None)
        self.assertIsNone(test_json)

    def test_simple_json(self):
        """
        Verifies getting a value from a simple json (no lists or dicts)
        """
        test_json = 'simple'
        lookup = [['simple', 'simple'], ]
        test_json = get_json_repr(test_json)
        for item, expected in lookup:
            test_json = get_value_from_json(test_json, item)
            self.assertEqual(test_json, expected)

    def test_check_json_from_file(self):
        """

        """
        check_file = r'N:\Perforce\testing\MarkitWire_QTP\TradeData\TradeChecks\FX\UnitTests\Check_JSON.txt'
        checklist = get_checklist(check_file)
        test_json = {
            'key1': {
                'key2': False
            },
            'key6': True
        }
        expected = ["Performing comparison of [<type 'str'>]True to [<type 'str'>]True from json lookup key6"]
        test_json = get_json_repr(test_json)
        passed, failed = perform_json_checks(test_json, checklist)
        self.assertEqual(failed, [])
        self.assertEqual(passed, expected)

    def test_check_json_from_file_fail(self):
        """

        """
        check_file = r'N:\Perforce\testing\MarkitWire_QTP\TradeData\TradeChecks\FX\UnitTests\Check_JSON.txt'
        checklist = get_checklist(check_file)
        test_json = {
            'key1': {
                'key2': True
            },
            'key6': False
        }
        expected = ["Performing comparison of [<type 'str'>]False to [<type 'str'>]True from json lookup key6"]
        test_json = get_json_repr(test_json)
        passed, failed = perform_json_checks(test_json, checklist)
        self.assertEqual(failed, expected)
        self.assertEqual(passed, [])

    def test_something_wonderful(self):
        """

        """
        test_json = {
            "apiVersion": "1",
            "meta": {
                "start": 1,
                "limit": 25,
                "count": 2,
                "total": 2,
                "params": {
                    "externalStrategyId": "mEADAGDRHMADAE3"
                }
            },
            "responseMessage": "successfully returned paged data (2 items)",
            "actions": [{
                "href": "https://fxweb-test.mserv.local/fxweb-server/api/strategies/mEADAGDRHMADAE3/events",
                "rel": "self"
            }],
            "data": [{
                "dealId": "111111",
                "tradeId": "67f12c4a6d234fea954c29fd6ec5b1",
                "instrument": "FXDIGITALOPTION",
                "receivedTimestamp": "2014-12-02T11:50:59.822Z",
                "status": "New"
            },{
                "dealId": "222222",
                "tradeId": "67f12c4a6d234fea954c29fd6ec5b1",
                "instrument": "FXDIGITALOPTION",
                "receivedTimestamp": "2014-12-02T11:52:31.224Z",
                "status": "New",
                "actionedBy": "FXAUTObankAuser2 FXAUTObankAuser2",
                "affirmationState": "Rejected",
                "actionedTimestamp": "2014-12-02T11:52:31.224Z",
                "affirmationType": "Manual",
                "rejectReason": "Unilateral Update"
            }]
        }

        lookup = [['data/list/dealId',             '111111'],
                  ['data/list[1]/dealId',          '222222']]

        test_json = get_json_repr(test_json)
        for item, expected in lookup:
            actual = get_value_from_json(test_json, item)
            self.assertEqual(actual, expected)


if __name__ == '__main__':
    unittest.main()
