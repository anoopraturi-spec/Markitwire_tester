__author__ = 'Stephen.Swannell'

# How does all this help us?
#  1. The wip decorator allows us to mark tests currently under development and so it they fail they will not be
#       marked as a failure, instead they are marked as a skipped test.
#  2. The other decorators allow us to tailor which tests get executed. So if we are required (outside of the
#       continuous integration run) to execute all tests relating to a specific component or story then it is easy to
#       do so.
#  3. Using the --collect-only parameter to nose we can get a list of tests which cover a particular story.
#       This will enable the collection of test metrics.

import time
import os

from functools import wraps
from nose.util import tolist
from nose.tools import nottest
from nose.plugins.attrib import attr
from nose.plugins.skip import SkipTest
from core.utils import AutoAssertionError, assertAllInList
from core.logs import Logger


def wip(function):
    """ decorator for marking a test as work in progress """
    @wraps(function)
    def run_test(*args, **kwargs):
        try:
            function(*args, **kwargs)
        except Exception as e:
            raise SkipTest('WIP test failed: {e}'.format(e=e))
        raise AutoAssertionError(a=function.__name__, b=None, msg='test passed but marked as work in progress')

    return attr('wip')(run_test)


def set_test_attrib(name, value):
    """ decorator for setting an attribute for a test """
    def _set_test_attrib(function):
        @wraps(function)
        def run_test(*args, **kwargs):
            function(*args, **kwargs)

        return attr(**{name: value})(run_test)
    return _set_test_attrib


@nottest
def test_level(t_level):
    """ decorator for setting the test level attribute for a test """
    allowed = ['Unit', 'Component', 'Integration', 'Functional', 'System', 'Smoke', 'Integrity']
    t_level = tolist(t_level)
    assertAllInList(t_level, allowed)
    return set_test_attrib(name='test_level', value=t_level)


def timed(function):
    """ decorator for logging execution time of a function call """
    @wraps(function)
    def function_timer(*args, **kwargs):
        log = Logger().get_logger()
        t0 = time.time()
        result = function(*args, **kwargs)
        t1 = time.time()
        log.debug("Execution time for {fn}: {t}".format(fn=function.func_name, t=str(t1-t0)))
        log.debug('%r (%r, %r) %2.9f sec' % (function.func_name, args, kwargs, t1-t0))
        return result
    return function_timer


@nottest
def log_per_test(function):
    """
    decorator for pushing all log messages within a test to a file based on testname
    """
    log = Logger().get_logger()

    def add_logging():
        log_path = Logger().instance.get_log_path()
        log_file = '{ts}_{tn}.log'.format(ts=Logger().instance.get_date(), tn=function.func_name)
        return Logger().instance.add_file_handler(filename=os.path.join(log_path, log_file))

    def remove_logging(f_handler):
        Logger().instance.remove_file_handler(f_handler)

    @wraps(function)
    def log_to_testname_file(*args, **kwargs):
        f_handler = add_logging()
        testname = function.func_name
        try:
            args[0].log = Logger().get_logger()
        except (AttributeError, IndexError):
            pass

        log.info('Starting execution of test: {tn}'.format(tn=testname))
        Logger().instance.remove_master_debug_log()
        t0 = time.time()
        result = function(*args, **kwargs)
        t1 = time.time()
        Logger().instance.add_master_debug_log(handler=Logger().instance.master_file_hndl)
        log.info('Completed execution of {tn} in {tm} seconds'.format(tn=testname, tm=t1-t0))
        remove_logging(f_handler)
        return result
    return log_to_testname_file
