import unittest
import inspect
import itertools
import sys

import _pyscal
from pyscal import util
from test_common import CurryingTestMaker, XMLTestResults, TestProgramEx

class Checker(object):
    """Mixin class adding some useful pooscal specific tests.

    Checker assumes the existence of an attribute called entity and that's all.
    So if you mix it with something that already has an entity attribute then
    you don't even need to bother initializing

    We use checkX() rather than assertX() to avoid collisions.
    """

    def __init__(self, entity = None):

        if entity:
            self.entity = entity

    def checkClean(self, attribute):
        """Check that an attribute has no errors"""
        errors = self.entity.errors(attribute)
        self.assertEqual(errors, [])

    def check(self, attribute, value, ignoreErrors = False):
        """Check that an attribute has a value"""
        if not ignoreErrors:
            self.checkClean(attribute)

        self.assertEqual(self.entity[attribute], value)

    def checkRange(self, attribute, values):
        """Check that an attribute can take a range of values"""
        for v in values:
            self.entity[attribute] = v
            self.check(attribute, v)

    def checkLowerLimitError(self, attribute):
        """Check that an attribute value is out of range of its min bound/limit"""
        self.checkError(attribute, "must not be less than")

    def checkUpperLimitError(self, attribute):
        """Check that an attribute value is out of range of its max bound/limit"""
        self.checkError(attribute, "must not be greater than")

    def checkRequired(self, attribute):
        """Check that a required error is raised because of a missing attribute"""
        errString = "is required"
        errors = [
            x for x in self.entity.errors(attribute) \
            if errString in x
        ]
        self.assert_(errors, "%s is not required" % attribute)

    def checkNotRequired(self, attribute):
        """Check that a required error is not raised because of a missing attribute"""
        errString = "is required"
        errors = [
            x for x in self.entity.errors(attribute) \
            if errString in x
        ]
        self.assert_(not errors, "%s is required" % attribute)

    def checkRelevant(self, name, cond = True):

        self.assertEqual(self.entity.isRelevant(name), cond, '"%s" is not (ir)relevant as expected' % name)

    def checkNotRelevant(self, name):

        self.checkRelevant(name, False)

    def checkMandatory(self, name, cond = True):

        self.assertEqual(self.entity.isMandatory(name), cond, '"%s" is (not) mandatory as expected' % name)

    def checkNotMandatory(self, name):

        self.checkMandatory(name, False)

    def checkEnabled(self, name, cond = True):

        self.assertEqual(self.entity.isEnabled(name), cond, '"%s" is not en-/dis-abled as expected' % name)

    def checkNotEnabled(self, name):
        self.checkEnabled(name, False)

    def checkError(self, name, rule, severity = _pyscal.ES_Error):
        """Check that a rule has applied to an attribute"""

        allErrors = self.entity.errors(name, severity)
        errors = [ e for e in allErrors if rule in e ]
        errMessage = 'Rule did not apply: %s, attribute = %s, value = %s, actual errors = %s' % (rule, name, self.entity[name], allErrors)
        self.assert_(errors, errMessage)

    def checkNotError(self, name, rule, severity = _pyscal.ES_Error):
        """Check that a rule does not apply to an attribute"""

        errors = [e for e in self.entity.errors(name, severity) if rule in e]
        errMessage = 'Rule applied: %s, attribute = %s, value = %s, error messages = %s' % (rule, name, self.entity[name], errors)
        self.assert_(not errors, errMessage)

    def checkRule(self, name, rule):
        self.checkError(name, rule)

    def checkNotRule(self, name, rule):
        self.checkNotError(name, rule)

    def checkWarning(self, name, rule):
        self.checkError(name, rule, _pyscal.ES_Warning)

    def checkNotWarning(self, name, rule):
        self.checkNotError(name, rule, _pyscal.ES_Warning)

    def checkInformation(self, name, rule):
        self.checkError(name, rule, _pyscal.ES_Information)

    def checkNotInformation(self, name, rule):
        self.checkNotError(name, rule, _pyscal.ES_Information)


class PyscalTestCase(unittest.TestCase):
    """Base class for TestCases using Pyscal functionality.
    """
    __metaclass__ = CurryingTestMaker

    def __str__(self):
        return "%s %s.%s" % (inspect.getfile(self.__class__),
                             self.__class__.__name__,
                             self._testMethodName)

class PyscalTestProgram(TestProgramEx):
    """Replacement for default TestProgram with additional Pyscal functionality.
    """

    def usageExit(self, msg=None):
        print "Pyscal special options: "
        print "  -p, --pattern   Run tests that match pattern\n\n"
        print "  -l, --list      List tests\n\n"
        print "  -o, --output    Save test results as XML to output file\n\n"
        super(PyscalTestProgram, self).usageExit(msg)

main_test = PyscalTestProgram
