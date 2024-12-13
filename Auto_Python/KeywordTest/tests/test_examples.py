__author__ = 'Stephen.Swannell'

# -------------------------------------------------------------------------
# Installation Requirements
#   pip install nose
#   pip install nose-selecttests

import time
import random

from nose.tools import istest, with_setup, raises, assert_raises_regexp
from nose.util import ln
from core.test_decorators import wip, test_level, timed, log_per_test
from platform_unification.common.pu_test_decorators import story, service_name, service_function
from core.utils import AutoAssertionError, assertTrue
from core.logs import Logger, logged
from platform_unification.common.base import calculate_unique_id
from platform_unification.matching import MatchingData

# -------------------------------------------------------------------------
#   Example of various useful items relating to nose
# -------------------------------------------------------------------------
# Usage: C:\Perforce\testing\MarkitWire_QTP\Auto_Python\KeywordTest>
#   To run all tests in this file:
#       c:\python27\scripts\nosetests -vs tests\test_examples.py
# -------------------------------------------------------------------------

# -------------------------------------------------------------------------
#   Example of using test decorators to better define a test
# -------------------------------------------------------------------------
# Usage: C:\Perforce\testing\MarkitWire_QTP\Auto_Python\KeywordTest>
#   To run all tests in class:
#       c:\python27\scripts\nosetests -vs tests\test_examples.py:ExampleDecorators
#   To run tests marked as testing a specific story:
#       c:\python27\scripts\nosetests -vs tests\test_examples.py:ExampleDecorators -a story=MCPD-44
#   To run tests marked as testing a specific component:
#       c:\python27\scripts\nosetests -vs tests\test_examples.py:ExampleDecorators -a component=Audit
#   To run tests marked as testing a specific type of test level:
#       c:\python27\scripts\nosetests -vs tests\test_examples.py:ExampleDecorators -a level=Component
#   To run tests marked as wip:
#       c:\python27\scripts\nosetests -vs tests\test_examples.py:ExampleDecorators -a wip
#   To collect tests for story MCPD-44
#       c:\python27\scripts\nosetests -vs tests\test_examples.py:ExampleDecorators -a story=MCPD-44 --collect-only
# -------------------------------------------------------------------------
@istest
class ExampleDecorators():
    def test_assert_true(self):
        assertTrue(True)

    @istest
    def marked_as_a_t_est(self):
        assertTrue(True)

    @story('MCPD-44')
    def test_feature_x(self):
        assertTrue(True)

    @service_name('Audit')
    def test_component_audit_x(self):
        assertTrue(True)

    @test_level('Component')
    def test_component_audit_y(self):
        assertTrue(True)

    @wip
    def t_x_est_failure_to_warning(self):
        assertTrue(False)

    @istest
    @story(['MCPD-44', 'MCPD-43'])
    @service_name(['Audit', 'Logging', 'Authentication'])
    @test_level(['Component', 'Integration', 'Functional'])
    def all_combined(self):
        assertTrue(True)

    @service_function('Logging')
    def test_sample_component_function(self):
        assertTrue(True)

    @service_function('Validation')
    def test_simple_component_function(self):
        assertTrue(True)

    @service_function(['Logging', 'Validation','Cache', 'Dashboard'])
    def test_all_possible_component_functions(self):
        assertTrue(True)

    @story('MCPD-45')
    @service_name('Audit')
    def test_traceability_content(self):
        assertTrue(True)

    @story(['MCPD-46', 'MCPD-45'])
    @service_name('Audit')
    def test_populate_traceability(self):
        assertTrue(True)

    @story('MCPD-47')
    @service_name('Audit')
    def test_populate_content_traceability(self):
        assertTrue(True)


# -------------------------------------------------------------------------
#   Example of checking exceptions inside of a class
# -------------------------------------------------------------------------
# Usage: C:\Perforce\testing\MarkitWire_QTP\Auto_Python\KeywordTest>
#   To run all tests in class:
#       c:\python27\scripts\nosetests -vs tests\test_examples.py:ExampleExceptions
# -------------------------------------------------------------------------
@istest
class ExampleExceptions():
    @raises(AutoAssertionError)
    def test_passes(self):
        assertTrue(False)

    def test_assert_exception(self):
        with assert_raises_regexp(AutoAssertionError, 'Assertion failed: False and True - Is not True'):
            assertTrue(False)


# -------------------------------------------------------------------------
#   Example of using test fixtures inside of a class
# -------------------------------------------------------------------------
# Usage: C:\Perforce\testing\MarkitWire_QTP\Auto_Python\KeywordTest>
#   To run all tests in class:
#       c:\python27\scripts\nosetests -vs tests\test_examples.py:ExampleFixtures
# -------------------------------------------------------------------------
@istest
class ExampleFixtures():
    def setup(self):
        print ("")
        print ("ExampleFixtures:setup() before each test method")

    def teardown(self):
        print ("ExampleFixtures:teardown() after each test method")

    @classmethod
    def setup_class(cls):
        print ("setup_class() before any methods in this class")

    @classmethod
    def teardown_class(cls):
        print ("teardown_class() after any methods in this class")

    def test_fixtures_1(self):
        print ln('running test_fixtures_1')
        assertTrue(True)

    def test_fixtures_2(self):
        print ln('running test_fixtures_2')
        assertTrue(True)


# -------------------------------------------------------------------------
#   Example of using test fixtures outside of a class
# -------------------------------------------------------------------------
# Usage: C:\Perforce\testing\MarkitWire_QTP\Auto_Python\KeywordTest>
#   To run the specific test:
#       c:\python27\scripts\nosetests -vs tests\test_examples.py:test_outside_class
# -------------------------------------------------------------------------
def setup_function():
    print ("setup_function() before the test")


def teardown_function():
    print ("teardown_function() after the test")


@with_setup(setup_function, teardown_function)
def test_outside_class():
    print ln('running test_outside_class')
    assertTrue(True)

# -------------------------------------------------------------------------
#   Example of using NFT decorators for metric capturing
# -------------------------------------------------------------------------
# Usage: C:\Perforce\testing\MarkitWire_QTP\Auto_Python\KeywordTest>
#   To run the specific test:
#       c:\python27\scripts\nosetests -vs tests\test_examples.py:MetricDecorators
# -------------------------------------------------------------------------
@istest
class MetricDecorators(object):
    @staticmethod
    @timed
    def delayed_function():
        time.sleep(0.00354)
        time.sleep(random.randint(0,9))

    def test_timing(self):
        self.delayed_function()

# -------------------------------------------------------------------------
#   Example of using additional log file specific for testname
# -------------------------------------------------------------------------
# Usage: C:\Perforce\testing\MarkitWire_QTP\Auto_Python\KeywordTest>
#   To run the specific test:
#       c:\python27\scripts\nosetests -vs tests\test_examples.py:LoggedTest
# -------------------------------------------------------------------------
class BaseTest(object):
    @classmethod
    def setup_class(cls):
        # Initial setup of default Logger
        cls.log = Logger().get_logger()


@istest
class LoggedTest(BaseTest):
    @log_per_test
    def test_logging1(self):
        self.log.info('Doing something special')
        self.log.debug('Doing nothing in particular')
        #self.anything()

    @log_per_test
    def test_logging2(self):
        self.log.info('Drinking coffee')
        self.log.debug('Eating doughnut')

    @log_per_test
    def test_anything(self):
        self.log.info('anything')

# -------------------------------------------------------------------------
#   Example of logging test_names to stdout
# -------------------------------------------------------------------------
# Usage: C:\Perforce\testing\MarkitWire_QTP\Auto_Python\KeywordTest>
#   To run the specific test:
#       c:\python27\scripts\nosetests -vs tests\test_examples.py:StreamTest
# -------------------------------------------------------------------------
class StreamStandardOut(object):
    @classmethod
    def setup_class(cls):
        #setting up the stream logger
        cls.log = Logger().get_logger()

@istest
class TestingStandardOut(StreamStandardOut):
    def __init__(self):
        self.m = MatchingData()

    @log_per_test
    def test_stream_logging1(self):
        self.log.info('This is the first test')

        self.log.debug('Calling method from core library')
        unique_message_id = calculate_unique_id()
        self.log.info('The unique id is {}'.format(unique_message_id))
        self.log.debug('Done calling')

    @log_per_test
    def test_stream_logging2(self):
        self.log.info('This is the second test')
        self.log.debug('Calling the matching method - generate_match_id')
        match_id = self.m.generate_match_id()
        self.log.info('The match id is = {}'.format(match_id))

    @log_per_test
    def test_stream_logging3(self):
        self.log.info('This is the third test')
        self.log.debug('Calling the matching method - generate_deal_rate')
        deal_rate = self.m.generate_deal_rate()
        self.log.debug('The deal rate is = {}'.format(deal_rate))