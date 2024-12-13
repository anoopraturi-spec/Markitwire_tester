__author__ = 'Stephen.Swannell'

import json
import re
import utils

from logs import Logger, logged

log = Logger().get_logger()


@logged()
def get_json_repr(py_repr):
    """
    Returns a JSON encoding representation of Python
    """
    return json.dumps(py_repr)


@logged()
def get_python_repr(json_repr):
    """
    Returns a Python representation of JSON
    """
    return json.loads(json_repr)


def pretty_print_json(json_repr):
    """
    Returns a pretty indented view of a JSON representation
    """
    return json.dumps(json_repr, ensure_ascii=True, sort_keys=True, indent=4, separators=(',', ': '))


@logged()
def get_value_from_json(json_repr=None, lookup=None):
    """
    Converts supplied JSON representation to a python representation then looks up required value
    """
    try:
        if json_repr is None:
            return json_repr
        py_repr = get_python_repr(json_repr)
        lookup = lookup.split('/')
        for item in lookup:
            if isinstance(py_repr, dict):
                py_repr = py_repr[item]
            elif isinstance(py_repr, list):
                item_number = 0
                rx_split_on_delimiters = re.compile(r'[\[\]]')
                splits = rx_split_on_delimiters.split(item)
                if len(splits) > 1:
                    item_number = int(splits[1])
                py_repr = py_repr[item_number]
        return py_repr
    except KeyError:
        return '<<FIELD_VALUE_BLANK>>'

@logged()
def perform_json_checks(json_repr, checklist=None):
    """
    Perform all the checks in checklist against json_repr then report success/fail
    """
    passed = []
    failed = []
    # TODO: Better code for looping through checks and splitting them
    for check in checklist:
        log.info('Performing json check {check} against {json}'.format(check=check, json=json_repr))
        lookup, expected = check.split('==')
        # TODO: What if check doesnt contain ==
        actual = get_value_from_json(json_repr, lookup)
        result, message = utils.compare_values(str(actual), str(expected))
        message = '{}{}'.format(message, ' from json lookup {}'.format(lookup))
        if result:
            passed.append(message)
        else:
            failed.append(message)
    return passed, failed



