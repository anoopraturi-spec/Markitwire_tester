__author__ = 'apurv.gupta'

import jmespath

from logs import Logger, logged

log = Logger().get_logger()


@logged()
def get_value_using_jmes(expression,json_repr):
    """
    Returns the value that need to extracted from json using given expression
    """
    return jmespath.search(expression, json_repr, options=None)



