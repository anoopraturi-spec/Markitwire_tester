from __future__ import with_statement
import re
import inspect
import itertools
import functools
import unittest
import collections
import sys
import logging
import os
from lxml import etree

def disabled(reason):
    """Decorator for disabling a test """
    def disabled_decorator(func):
        print "warning - Function %s disabled in %s:%s, Reason - %s" % \
            (func.func_name, func.__code__.co_filename, func.__code__.co_firstlineno, reason)
        return unittest.skip(reason)(func)
    return disabled_decorator


def profile(num_lines=50, use_hpy=False):
    """Decorator for profiling. Put @profile() in front of the function you want to profile."""
    def profile_decorator(func):
        import pstats
        import cProfile

        def profile_runner(*args, **kwargs):
            if args and isinstance(args[0], unittest.TestProgram):
                # otherwise TestProgram does a sys.exit() before we can print
                args[0].exit = False
            if use_hpy:
                from guppy import hpy
                hp = hpy()
                hp.setrelheap()
            profiler = cProfile.Profile()
            profiler.runcall(func, *args, **kwargs)
            stats = pstats.Stats(profiler)
            stats.strip_dirs()
            stats.sort_stats("cumulative")
            stats.print_stats(num_lines)
            if use_hpy:
                hp = hp.heap().byrcs
                for i in range(0, 5):
                    print hp
                    hp = hp.more
        profile_runner.__name__ = func.__name__
        return profile_runner
    return profile_decorator


class _CurriedArgument(object):
    class Meta(type):
        def __repr__(cls):
            return '<Arg %s>' % cls.name
    __metaclass__ = Meta

    def __init__(self, value):
        self.value = value

    def __get__(self, obj, type=None):
        return self.value

    def __repr__(self):
        return '%s=%s' % (self.name, self.value)

    def __len__(self):
        return len(str(self))

    def _clean(self, part):
        part = str(part)
        part = re.sub('^[iI]s', '', part)
        part = part[:1].upper() + part[1:]
        if part.startswith('{{'):
            part = re.sub(r'-1D', r'_minus_1D', str(part))
            part = re.sub(r'{{.*/([^/]+).xml.*.xml}}', r'\1', part)
        return re.sub(r'[^\w]', r'_', str(part))

    def __str__(self):
        name = self._clean(self.name)
        value = self.value
        # General cases - just print the value in the function name.
        if (value not in [True, False, '', None]
                # 1 == True and 0 == False in Python 2.x so exclude the numbers
                or (isinstance(value, int) and not isinstance(value, bool))):
            return self._clean(value)
        # Special cases: for booleans we want to print the argument
        # name rather than True/False
        if len(self.possibleNegatives) <= 1:
            # assume any negative == "don't do something"
            return name if value else ''
        elif value is None:
            # otherwise assume None == "don't do something",
            # False == "set value to False", and '' == "set value to ''"
            return ''
        elif value == '':
            return '%s_Empty' % name
        else:
            # True or False
            return '%s_%s' % (name, value)


def _makeArgClass(argname, values):
    class CurriedArgument(_CurriedArgument):
        name = argname
        possibleNegatives = {False, '', None}.intersection(
            {value for value in values if isinstance(value, collections.Hashable)})
    return CurriedArgument


def make_test_cases(fields, cases, fields_in_test_name=None):
    class Case(collections.Sequence):
        _fields = [_makeArgClass(field, values)
                   for field, values in zip(fields, zip(*cases))]

        def __init__(self, args):
            assert len(args) == len(self._fields)
            self._args = [field(arg) for field, arg in zip(self._fields, args)]
            if fields_in_test_name is None:
                self._test_name_args = self._args
            else:
                args = {field.name: arg for field, arg in zip(self._fields, self._args)}
                self._test_name_args = [args[field] for field in fields_in_test_name]
            return super(collections.Sequence, self).__init__()

        def __getitem__(self, index):
            ret = self._args[index]
            try:
                return ret.__get__(self)
            except AttributeError:
                return [item.__get__(self) for item in ret]

        def __len__(self):
            return len(self._args)

        def __str__(self):
            return '__'.join(str(arg) for arg in self._test_name_args if arg)

        def __repr__(self):
            return '<Case %s>' % ' '.join(repr(arg) for arg in self._args)

    return [Case(case) for case in cases]


def gen_curried_tests(getTestName=None, **kwargs):
    """ Decorator to create new test functions from the cartesian product of kwargs. """

    def curryDecorator(func):
        if getattr(func, '__unittest_skip__', False):
            return func
        func._curryCases = {}
        spec_args = inspect.getargspec(func).args[1:]
        if sorted(spec_args) != sorted(kwargs.keys()):
            raise ValueError('kwargs for curried test function %s must match the names of the listed cases and args (%s, %s)' % (func.func_name, spec_args, kwargs.keys()))
        fields = spec_args
        cases = [kwargs[field] for field in fields]
        cases = list(itertools.product(*cases))
        cases = make_test_cases(fields, cases)
        for case in cases:
            newname = '__'.join([x for x in [func.__name__, str(case)] if x])
            if newname in func._curryCases:
                raise ValueError('Duplicated test name: %s' % newname)
            # Imprint func and case into newfunc.
            newfunc = lambda self, func=func, case=case: func(self, **dict(zip(fields, case)))
            newfunc = functools.wraps(func)(newfunc)
            newfunc.__name__ = newname
            func._curryCases[newname] = newfunc
        return func
    return curryDecorator

class CurryingTestMaker(type):
    """ Metaclass for PyAPITestCase/PyscalTestCase to create curried test methods. """
    def __new__(cls, name, bases, attrs):
        curried_tests = [(fname, func) for (fname, func) in attrs.items()
                         if hasattr(func, '_curryCases')]
        for fname, func in curried_tests:
            del attrs[fname]
            for newname, newfunc in func._curryCases.items():
                attrs[newname] = newfunc
        return type.__new__(cls, name, bases, attrs)


class TestProgramEx(unittest.TestProgram):
    """ Extended unittest.TestProgram which handles saving test results and some extra cmdline options """

    def getTestFuncs(self, module):
        tests = self.testLoader.loadTestsFromModule(self.module)
        tests = sorted(itertools.chain(*tests))
        for test in tests:
            yield test.id().split('.', 1)[1]

    def getTestFuncsByPattern(self, module, pattern):
        return [name for name in self.getTestFuncs(module) if pattern in name]

    def printTestFuncsAndExit(self, module):
        print("Tests found in %s:" % module.__file__)
        for name in self.getTestFuncs(module):
            print(name)
        sys.exit(0)

    def printTestUsersAndExit(self, module):
        # PyAPITestProgram overrides this
        raise Exception("--users/-u only valid for PyAPI tests")

    def wrapRunner(self, runner):
        """ Derived classes (PyAPITestProgram) use this to decorate the runner for session cleanup """
        return runner

    #@profile(num_lines=500)
    def runTests(self, *args, **kwargs):
        if not self.testRunner:
            self.testRunner = unittest.TextTestRunner(verbosity=self.verbosity,
                                                      failfast=self.failfast,
                                                      buffer=self.buffer,
                                                      resultclass=XMLTestResults)
        self.testRunner = self.wrapRunner(self.testRunner)
        # Save old exit flag so base runTests() won't exit
        oldExit = self.exit
        self.exit = False
        super(TestProgramEx, self).runTests(*args, **kwargs)
        self.exit = oldExit

        # Save results to file
        if self.outputFile:
            self.result.saveAsXML(self.outputFile)
        # Old exit behaviour
        if self.exit:
            sys.exit(not self.result.wasSuccessful())

    def parseArgs(self, argv):
        self.pattern = None
        self.outputFile = None

        """ Over-ride of parseArgs to handle extra options - ripped off from base class """
        if len(argv) > 1 and argv[1].lower() == 'discover':
            self._do_discovery(argv[2:])
            return

        # Handle new options : --pattern/-p, --users/-u, --list/-l, --output/-o
        # and build collection of existing options to pass to base impl.
        newArgs = [argv[0]]
        import getopt
        long_opts = ['help', 'verbose', 'quiet', 'failfast', 'catch', 'buffer', 'list', 'users', 'pattern=', 'output=']
        try:
            options, args = getopt.getopt(argv[1:], 'hHvqfcblup:o:', long_opts)
            for opt, value in options:
                if opt in ('-l','--list'):
                    self.printTestFuncsAndExit(self.module)
                elif opt in ('-u','--users'):
                    self.printTestUsersAndExit(self.module)
                elif opt in ('-p','--pattern'):
                    self.pattern = value
                elif opt in ('-o','--output'):
                    self.outputFile = value
                else:
                    newArgs.append(opt)
                    if value:
                        newArgs.append(value)
            newArgs.extend(args)
        except getopt.error, msg:
            self.usageExit(msg)
        super(TestProgramEx, self).parseArgs(newArgs)

    def createTests(self):
        # If we have a pattern defined, build test list from that
        if self.pattern:
            self.testNames = self.getTestFuncsByPattern(self.module, self.pattern)
        return super(TestProgramEx, self).createTests()


class XMLTestResults(unittest.runner.TextTestResult):
    """ TestResult class which saves *all* tests run (even successes) and offers ability to save to an XML file """
    def __init__(self, stream, descriptions, verbosity):
        super(XMLTestResults, self).__init__(stream, descriptions, verbosity)
        self.__successes = []

    # Normally successes aren't tracked, but we want them
    def addSuccess(self, test):
        "Called when a test has completed successfully"
        self.__successes.append(test)
        super(XMLTestResults, self).addSuccess(test)

    def saveAsXML(self, outputFile):
        """ Save results as XML to nominated file """
        with open(outputFile, "w") as hfile:
            results = []
            results += [('P', test, None, None) for test in self.__successes]
            results += [('U', test, None, None) for test in self.unexpectedSuccesses]
            results += [('E', test, ex, None) for (test,ex) in self.errors]
            results += [('F', test, ex, None) for (test,ex) in self.failures]
            results += [('X', test, ex, None) for (test,ex) in self.expectedFailures]
            results += [('S', test, None, reason) for (test, reason) in self.skipped]
            # Sort results by test name - make easier to compare diferent runs.
            results.sort(key=lambda result: result[1])
            rootXML = etree.Element('tests')
            for (status, test, ex, reason) in results:
                testXML = etree.SubElement(rootXML, 'test')
                testXML.set("status", status)
                testXML.set('script', inspect.getfile(test.__class__))
                testXML.set('class', test.__class__.__name__)
                # Don't access _testMethodName directly - suite failures supply an _ErrorHandler proxy which doesn't have this member
                testXML.set('method', getattr(test, '_testMethodName', ""))

                #testXML.set("name", str(test)
                description = self.getDescription(test)
                if description != str(test):
                    etree.SubElement(testXML, "description").text = description
                if ex:
                    etree.SubElement(testXML, "exception").text = ex
                if reason:
                    etree.SubElement(testXML, "reason").text = reason
            hfile.write(etree.tostring(rootXML, pretty_print=True, xml_declaration=True, encoding="utf-8"))

def getLogger(name, level=logging.ERROR, format='%(message)s'):
    logger = logging.getLogger(name)
    if len(logger.handlers) == 0:
        formatter = logging.Formatter(fmt=format)
        handler = logging.StreamHandler()
        handler.setLevel(level)
        handler.setFormatter(formatter)
        logger.addHandler(handler)
        logger.setLevel(level)
        logger.propagate = False
    return logger
	
class TestEnv(object):
    @staticmethod
    def srcFilePath(path):
        return os.path.join(os.getenv('SW_UNIT_TEST_SRCROOT', os.getenv('SW_UNIT_TEST_BLDROOT')), *(path.split('/')))

    @staticmethod
    def readSrcFile(path):
        return open(TestEnv.srcFilePath(path)).read()

    @staticmethod
    def parseSampleTrade(path):
        return swxml.Parse(TestEnv.readSrcFile(path.strip('{}')))

    @classmethod
    def filePath(cls, path):
        return os.path.join(os.path.dirname(sys.modules[cls.__module__].__file__), *(path.split('/')))

    @classmethod
    def readFile(cls, path):
        return open(cls.filePath(path)).read()
