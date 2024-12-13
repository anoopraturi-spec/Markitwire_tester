from nose.tools import istest, assert_equals
from core.jmes_path import get_value_using_jmes


@istest
class JMESPath_NoseTests():
    """
    Class containing methods for performing different queries in a JSON using JMESPath
    """
    input = {
                    "apiVersion": "1",
                    "meta": {
                        "paged": "TRUE",
                        "start": 1,
                        "limit": 25,
                        "count": 1,
                        "total": 1
                    },
                    "success": "TRUE",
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
                                "sequenceNumber": 1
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

    def test_get_nested_value(self):
        """
        Verifies JMESPath return value from nested JSON using simple sub-expression
        """
        expression = 'meta.start'

        expected = 1
        output = get_value_using_jmes(expression, self.input)
        assert_equals(output, expected)

    def test_get_value_by_filters_and_multiselect(self):
        """
        Using filters and conditional expression to extract elements from complex JSON
        Here we want only those actions where rel key has value "events"
        """

        expression = "data[].actions[?rel=='events']"
        expected = [
                      [
                        {
                          "href": "https://fxweb-test.mserv.local/fxweb-server/api/strategies/mEALBFROZ5QLBEO/events",
                          "rel": "events"
                        }
                      ]
                    ]
        output = get_value_using_jmes(expression, self.input)
        assert_equals(output, expected)

        # Now we update our expression to get the sub-list with updated keys as we define

        expression = "data[].actions[?rel=='events'].{URL: href, Relevance: rel}"
        expected = [
                      [
                        {
                          "URL": "https://fxweb-test.mserv.local/fxweb-server/api/strategies/mEALBFROZ5QLBEO/events",
                          "Relevance": "events"
                        }
                      ]
                    ]
        output = get_value_using_jmes(expression, self.input)
        assert_equals(output, expected)

    def test_get_value_using_projection_expression(self):
        """
        Using wildcard expression to create projections of JSON
        A wildcard expression can return multiple elements,
        and the remaining expressions are evaluated against each returned element from a wildcard expression
        """

        # A wildcard expression creates a list projection, which is a projection over a JSON array
        #List Projection
        expression = "data[*].actions[*]"
        expected = [
                      [
                        {
                          "href": "https://fxweb-test.mserv.local/fxweb-server/api/strategies/mEALBFROZ5QLBEO",
                          "rel": "self"
                        },
                        {
                          "href": "https://fxweb-test.mserv.local/fxweb-server/api/strategies/mEALBFROZ5QLBEO/events",
                          "rel": "events"
                        }
                      ]
                    ]
        output = get_value_using_jmes(expression, self.input)
        assert_equals(output, expected)

        # If we notice for above JSON, the expression "meta[*].start" will return null
        # as "meta" key is a JSON object not an array
        expression = "meta[*].start"
        expected = None

        output = get_value_using_jmes(expression, self.input)
        assert_equals(output, expected)

        # so if we want access any element in "meta", we simply give "meta.keyname"
        expression = "meta.start"
        expected = 1

        output = get_value_using_jmes(expression, self.input)
        assert_equals(output, expected)

        # Flattening the projection: it will not preserve the original JSON document structure
        # so if for above expression = "data[*].actions[*]" was giving list of list of dictionaries
        # Flattening will give only a list of dictionaries

        expression = "data[].actions[]"
        expected = [
                      {
                        "href": "https://fxweb-test.mserv.local/fxweb-server/api/strategies/mEALBFROZ5QLBEO",
                        "rel": "self"
                      },
                      {
                        "href": "https://fxweb-test.mserv.local/fxweb-server/api/strategies/mEALBFROZ5QLBEO/events",
                        "rel": "events"
                      }
                    ]

        output = get_value_using_jmes(expression, self.input)
        assert_equals(output, expected)

        # Pipe Expression: This is used when we want to operate on the result of projection
        # projecting an expression onto each element in the array

        # expression not using Pipe expression
        expression = "data[].actions[].rel"
        expected = [
                      "self",
                      "events"
                    ]
        output = get_value_using_jmes(expression, self.input)
        assert_equals(output, expected)

        # expression now is using Pipe expression, so it will stop the projection and ge the desired result out of that
        # returns the value out of projection in he form of string and not a list as above
        expression = "data[].actions[].rel|[1]"
        expected = "events"

        output = get_value_using_jmes(expression, self.input)
        assert_equals(output, expected)

    def test_get_value_using_function_expression(self):
        """
        JMESPath supports function expressions where it uses built in functions
        Overriding the input here for better understanding of the use of function expression
        """
        input = {
                      "success": "TRUE",
                      "version": "fxoe-2.5-1",
                      "alerts": [],
                      "cutTimeCount": 34,
                      "cutTimes": [
                        {
                          "id": 4,
                          "cutName": "CNBE 09:15",
                          "utcCutTime": "2015-11-17T01:15:00.000",
                          "utcRollTime": "2015-11-17T16:00:00.000"
                        },
                        {
                          "id": 21,
                          "cutName": "NZWE 15:00",
                          "utcCutTime": "2015-11-17T02:00:00.000",
                          "utcRollTime": "2015-11-17T11:00:00.000"
                        },
                        {
                          "id": 11,
                          "cutName": "HKHK 11:00",
                          "utcCutTime": "2015-11-17T03:00:00.000",
                          "utcRollTime": "2015-11-17T16:00:00.000"
                        },
                        {
                          "id": 3,
                          "cutName": "BRSP 18:00",
                          "utcCutTime": "2015-11-17T20:00:00.000",
                          "utcRollTime": "2015-11-18T02:00:00.000"
                        },
                        {
                          "id": 31,
                          "cutName": "USNY 15:00",
                          "utcCutTime": "2015-11-17T20:00:00.000",
                          "utcRollTime": "2015-11-18T05:00:00.000"
                        }
                      ]
                    }

        # using length function
        expression = "length(cutTimes)"
        expected = 5

        output = get_value_using_jmes(expression, input)
        assert_equals(output, expected)

        # using max_by function
        expression = "max_by(cutTimes, &id)"
        expected = {
                      "id": 31,
                      "cutName": "USNY 15:00",
                      "utcCutTime": "2015-11-17T20:00:00.000",
                      "utcRollTime": "2015-11-18T05:00:00.000"
                    }

        output = get_value_using_jmes(expression, input)
        assert_equals(output, expected)

        # using sort_by function
        expression = "sort_by(cutTimes, &id)[].id"
        expected = [
                      3,
                      4,
                      11,
                      21,
                      31
                    ]

        output = get_value_using_jmes(expression, input)
        assert_equals(output, expected)

        # using sort function, here @ in the expression denotes the current node
        expression = "cutTimes[].cutName|sort(@)"
        expected = [
                      "BRSP 18:00",
                      "CNBE 09:15",
                      "HKHK 11:00",
                      "NZWE 15:00",
                      "USNY 15:00"
                    ]

        output = get_value_using_jmes(expression, input)
        assert_equals(output, expected)

        # using to_array function
        expression = "to_array(length(cutTimes))"
        expected = [5]

        output = get_value_using_jmes(expression, input)
        assert_equals(output, expected)

        # using type function
        expression = "type(length(cutTimes))"
        expected = "number"

        output = get_value_using_jmes(expression, input)
        assert_equals(output, expected)

