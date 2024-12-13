"""Stuff used by example scripts"""

import ConfigParser
import string
import re
import random
import os
import sys
import shutil
import itertools
import inspect
import functools
import types
import collections
import operator
import stat
from time import time
from datetime import datetime
import unittest
from new import classobj
from collections import deque, namedtuple
import difflib
from contextlib import contextmanager

import swig_pyapi # do not remove - used by from util import * in other files
import swxml # do not remove - used by from util import * in other files

from pyapi.session import APISession, ERRCODE_2_STR
from pyapi.session import APIError, APISessionError
from test_common import CurryingTestMaker, XMLTestResults, TestProgramEx
from threading import Lock
import os

def GetConfigFilePath(fileName):
    """Get the path to a .ini file"""
    # Allow an explicit overide of where INI files are (to support out of tree builds on windows)
    SW_UNIT_TEST_INIROOT = os.getenv('SW_UNIT_TEST_INIROOT')
    if SW_UNIT_TEST_INIROOT:
        path = os.path.join(SW_UNIT_TEST_INIROOT, fileName)
        if os.path.exists(path):
            return path
    # Handle windows where users have their ini in the bin directory
    windoze_ini_path = "/"
    if sys.platform == "win32":
        windoze_ini_path = "/bin/"
    SW_UNIT_TEST_BLDROOT = os.getenv('SW_UNIT_TEST_BLDROOT')
    if not SW_UNIT_TEST_BLDROOT:
        raise Exception, 'SW_UNIT_TEST_BLDROOT not set, can\'t locate %s' % fileName
    return SW_UNIT_TEST_BLDROOT + windoze_ini_path + fileName

configs = {}

def LoadConfigFile(fileName, forceRead = False):
    """Load a .ini file and return it as a dictionary of key,value pairs"""
    if fileName in configs:
        if forceRead:
            del configs[fileName]
        else:
            return configs[fileName]

    parser = ConfigParser.ConfigParser()
    parser.read(GetConfigFilePath(fileName))

    config = {}
    subst = {}
    regexp = re.compile('(\$\()(.*?)(\))') # Capture foo/bar from $(foo/bar)

    # Populate config with non-variable referenfces, put the rest in subst
    for sec in parser.sections():
        for opt in parser.options(sec):
            key = string.lower(sec) + "/" + string.lower(opt)
            value = parser.get(sec, opt)
            if string.find(value, "$(") != -1:
                subst[key] = value  # Contains $(foo/bar)
            else:
                config[key] = value # Regular value

    # Process a match for $(foo/bar) by returning config["foo/bar"]
    def SubstituteVars(match):
        target = string.lower(match.group(2))
        if target[0] != '/':
            target = '/' + target
        if target not in config and target in subst:
            config[target] = regexp.sub(SubstituteVars, subst[target])
        return config[target]
    # Populate config with the items that contain variable references
    for k,v in subst.iteritems():
        config[k] = regexp.sub(SubstituteVars, v)
    configs[fileName] = config
    return config

class PyAPIError(APISessionError):
    """Represents an internal error detected by the PyAPI framework"""
    def __init__(self, text):
        self.text = text

    def __str__(self):
        s = 'error: %s' % self.text
        return s

# Which API function was last called and when - used to detect scripts stuck in a poll loop
last_lock = Lock()
last_timed_call = None, None
last_sw_calls = deque([], 8)
def get_last_timed_call(session, function):
    global last_timed_call, last_lock
    with last_lock:
        if function.__name__ not in {'SW_Poll'}:
            last_timed_call = None, None
        elif last_timed_call[0] is None:
            last_timed_call = function.__name__, time()
        return last_timed_call

def set_last_sw_call(session, function, api_error=None):
    global last_sw_calls, last_lock
    with last_lock:
        if function.__name__ not in {'SW_Poll'}:
            last_sw_calls.append((getattr(session, 'userId', None), function.__name__, api_error))

# Reset timeout incase we actually want to test for a timeout
def reset_call():
    global last_timed_call, last_lock
    with last_lock:
        last_timed_call = None, None

def format_last_sw_calls():
    def _format(calls):
        for session, call, api_error in calls:
            if api_error:
                yield '    {}.{}()  {}'.format(session, call, api_error)
            else:
                yield '    {}.{}()'.format(session, call)
    return 'Last SW calls (most recent call last):\n{}'.format(
            '\n'.join(_format(last_sw_calls)))


# Support for running with multiple servers
api_hosts = []
api_host_number = 0
api_host_number_lock = Lock()
random.seed()
if os.getenv('SW_UNIT_TEST_HOST') is not None:
    # Create the list of hosts and start with a random one
    api_hosts = os.getenv('SW_UNIT_TEST_HOST').split(';')
elif os.getenv('SW_UNIT_TEST_NUM_HOSTS') is not None:
    # Run with SW_UNIT_TEST_NUM_HOSTS servers, in port number increments of 10
    port = int(LoadConfigFile("tms_server.ini")['/transport/external/port'])
    assert port > 0
    for p in range(int(os.getenv('SW_UNIT_TEST_NUM_HOSTS'))):
        api_hosts.append('localhost:%d' % (port + p * 10))
if len(api_hosts) > 0:
    # Start with a random host to prevent the first one getting overloaded
    api_host_number = random.randint(0, len(api_hosts) - 1)

class APITestSession(APISession):

    def checkedCall(self, function, *args, **kwargs):
        """Adds pyapi timeout to checkedCall"""
        # Only allow a continous poll loop for self.timeout
        # This prevents missing notifications from hanging tests.
        lcfunc, lctime = get_last_timed_call(self, function)
        if lctime is not None and time() - lctime > self.timeout:
            raise PyAPIError('Internal pyapi error: {} loop exceeded timeout ({}s)'.format(
                lcfunc, self.timeout))

        try:
            ret = APISession.checkedCall(self, function, *args, **kwargs)
            set_last_sw_call(self, function)
            return ret
        except APIError as ex:
            set_last_sw_call(self, function, ex)
            raise

    def setConfig(self, config):
        """ Change Comn::GConfig values for the local process """
        data = '<Data>%s</Data>' % (';'.join(['%s;%s' % (k,v) for k,v in config.items()]))
        self.SendTelemetry('<TelemetryCommand><Command>SetLocalConfig</Command>%s</TelemetryCommand>' % data)

    def waitFor(self, criteria, maxtime=100, timeout=100, **kwargs):
        t0 = datetime.now()
        origCriteria = criteria.copy()
        try:
            return super(APITestSession, self).waitFor(criteria, maxtime, timeout, **kwargs)
        except (PyAPIError):
            print 'PyAPIError: {}[{}] {}.waitFor {} failed\n  {}'.format(
                    datetime.now(), t0, self.userId, origCriteria, format_last_sw_calls())
            raise

    def __init__(self, host=None, verbose=None, timeout=240, singleSided=False):
        """Ctor for the APITestSession. The default arguments find the server to
           connect to via the servers config file. In the event that multiple
           servers are being used (i.e. $SW_UNIT_TEST_HOST contains more than
           one), setting host to False prevents the session from being
           assigned to any server. Otherwise, each session created is
           assigned the next server in the list in a round-robin fashion."""
        if host is None:
            global api_hosts
            if len(api_hosts) > 0:
                # Round-robin through the hosts in SW_UNIT_TEST_HOST, unless
                # host is False. In this case, keep the host number the same.
                # This allows sessions to be forced onto the same server.
                global api_host_number
                with api_host_number_lock:
                    api_host_number = (api_host_number + 1) % len(api_hosts)
                    host = api_hosts[api_host_number]
            else:
                host = 'localhost:%s' % LoadConfigFile("tms_server.ini")['/transport/external/port']

        # Record our host so sessions can be checked for whether they are
        # attached to the same server or not.
        self.host = host

        if verbose is None:
            verbose = os.getenv('SW_PYAPI_VERBOSE') is not None

        self.timeout = timeout

        APISession.__init__(self, verbose, singleSided, GetConfigFilePath('pyapi.ini'))
        self.Connect(host, timeout, None)

        if APISession.async is None and os.getenv('SW_PYAPI_ASYNC') is not None:
            self.SetCallbackMode(swig_pyapi.SWCM_Asynchronous)

        self._bic = None

    def get_bic(self, bic):
        if 'broker' in self.userId:
            return bic # Brokers use a code instead of BIC
        if not bic:
            return None
        les = [le for le in self.legalEntities
               if (le.bic.endswith(bic)
                   or (le.bic.endswith('_SSP') and le.bic[:-4].endswith(bic)))]
        if len(les) == 2: # Some participants have both xxxxBKLEA1 and xxxxBKA1
            le1, le2 = sorted(les, key=lambda le: len(le.bic))
            if le2.bic.replace('LE', '') == le1.bic:
                les = [le1]
        if not les:
            raise ValueError('Could not find a BIC for %s containing "%s". Available LEs: %s'
                             % (self.userId, bic, self.legalEntities))
        elif len(les) > 1:
            raise ValueError('Found more than 1 BICs for %s matching "%s": %s'
                             % (self.userId, bic, les))
        return les[0].bic

    @property
    def bic(self):
        return self._bic

    @bic.setter
    def bic(self, bic):
        self._bic = self.get_bic(bic)

    @bic.deleter
    def bic(self):
        self._bic = None

class SessionManager(object):

    def __init__(self, session_cls):
        self.session_cls = session_cls
        self.sessions = {}
        self.initiated = False

    def get(self, user, passwd=None, host=None):
        """Get logged-in session, lazily logging-in as required"""
        passwd = passwd or user
        if not self.initiated and hasattr(self.session_cls, '__enter__'):
            self.session_cls.__enter__()
            self.initiated = True

        session = self.sessions.get(user)
        if not session:
            session = self.session_cls(host=host)
            session.Login(user, passwd)
            self.sessions[user] = session

        return session

    def clear(self):
        """Log out, disconnect and delete all sessions created by self.get"""
        for key, val in self.sessions.items():
            try:
                val.Logout()
            except (APISessionError, APIError):
                pass

            try:
                val.Disconnect()
            except (APISessionError, APIError):
                pass

            del self.sessions[key]

        if self.initiated and hasattr(self.session_cls, '__exit__'):
            self.session_cls.__exit__()
            self.initiated = False

    def delete(self, user):
        del self.sessions[user]

    def __iter__(self):
        return self.sessions.iteritems()


if os.getenv('SW_PYAPI_HTTP'):
    from pyapi.http_session import HTTPSession
    session_mgr, session_backend = SessionManager(HTTPSession), 'http'
elif os.getenv('SW_PYAPI_JSESSION'):
    from pyapi.java_session import JSession
    session_mgr, session_backend = SessionManager(JSession), 'java'
else:
    session_mgr, session_backend = SessionManager(APITestSession), 'swig'

GetSession = session_mgr.get
CleanSessions = session_mgr.clear
sessions = session_mgr


@contextmanager
def AssertAPIErrorIf(should_fail, *args, **kwargs):
    if should_fail:
        with AssertAPIError(*args, **kwargs) as cm:
            yield cm
    else:
        yield


class AssertAPIError(object):
    def __init__(self, return_code=None, return_code_str=None, specifics=None):
        self._return_code = return_code
        self._return_code_str = return_code_str
        self._specifics = specifics

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if exc_type is None:
            raise AssertionError("APIError %s not raised."
                                 % ERRCODE_2_STR.get(self._return_code, ''))
        elif exc_type != APIError:
            return False

        self.e = self.exception = exc_val

        match = True
        if self._return_code:
            match = match and exc_val.return_code == self._return_code
        if self._return_code_str:
            match = match and self._return_code_str in exc_val.return_code_str
        if self._specifics:
            match = match and self._specifics in exc_val.specifics
        return match


@contextmanager
def SetCapability(sessions, capability, new_value=1, old_value=None):
    if old_value is None:
        old_value = 0 if new_value == 1 else 1
    if isinstance(sessions, APISession):
        sessions = [sessions]
    for who in sessions:
        who.SetCapability(capability, new_value)
    yield
    for who in sessions:
        who.SetCapability(capability, old_value)


class PyAPITestCase(unittest.TestCase):
    """Base class for TestCases using PyAPI functionality.

    Set 'users' attribute in derived classes to dictionary in the form
    {'attr1': 'username1', 'attr2': 'username2', ..., 'attr[n]': 'username[n]'}
    and the users will be logged in in setUp with sessions stored in attr[i]
    (i=1,2,...,n) attributes."""


    __metaclass__ = CurryingTestMaker
    users = {}
    community_id = None

    def __str__(self):
        return "%s %s.%s" % (inspect.getfile(self.__class__),
                             self.__class__.__name__,
                             self._testMethodName)

    @staticmethod
    def srcFilePath(path):
        return os.path.join(os.getenv('SW_UNIT_TEST_SRCROOT', os.getenv('SW_UNIT_TEST_BLDROOT')), *(path.split('/')))

    @staticmethod
    def readSrcFile(path):
        return open(PyAPITestCase.srcFilePath(path)).read()

    @staticmethod
    def parseSrcFile(path):
        return swxml.Parse(PyAPITestCase.readSrcFile(path))

    @staticmethod
    def parseSampleTrade(path):
        return swxml.Parse(PyAPITestCase.readSrcFile(path.strip('{}')))

    @classmethod
    def filePath(cls, path):
        return os.path.join(os.path.dirname(sys.modules[cls.__module__].__file__), *(path.split('/')))

    @classmethod
    def readFile(cls, path):
        return open(cls.filePath(path)).read()

    def assertXMLEqual(self, xml1, xml2, ignoreTags=[]):
        xml1 = swxml.Clone(xml1)
        xml2 = swxml.Clone(xml2)
        for tag in ignoreTags:
            for xml in [xml1, xml2]:
                for node in swxml.GetNodes(xml, tag):
                    node.getparent().remove(node)
        diff = swxml.DiffXml(xml1, xml2)
        if diff:
            raise AssertionError("XML not equal: %s" % diff)

    def assertExceptionCode(self, ex, code, fun, fun_args):
        if ex.return_code != code:
            fun_args = APISession.convertArgs(fun_args)
            if getattr(self, 'verboseExceptions', False):
                fun_args = '\n'.join(fun_args)
            else:
                fun_args = ', '.join(map(APISession.formatArg, fun_args))
            self.fail('%s: %s(%s) != %s(%s)\nspecifics="%s",args=\n%s' % (fun.__name__, ex.return_code, ex.return_code_str,
                      code, ERRCODE_2_STR.get(code, ''), ex and ex.specifics, fun_args))

    def assertAPIError(self, fun, fun_args, expect, ex_check=lambda ex: True):
        """Run given function and check that it fails with correct API error

        @param fun: function to be called, perhaps a bound APITestSession's method
        @param fun_args: arguments to pass as *args to fun
        @param expect: expected error code, will be checked for equality with
                       APIError instance's return_code
        @param ex_check: optional function that takes exception as argument and
                         returns True if it satisfies some additional checks"""
        ex, caught = False, False
        try:
            fun_ret = fun(*fun_args)
        except APIError, ex:
            caught = True

        if not caught:
            fun_args = APISession.convertArgs(fun_args)
            exc = AssertionError('Did not fail: %s%s' % (fun.__name__, fun_args))
            exc.no_fail = True
            raise exc
        self.last_exception = ex
        self.assertExceptionCode(ex, expect, fun, fun_args)
        if not ex_check(ex):
            self.fail('Additional exception check failed')

    def assertNoInterveningNotifications(self, session, dvh, sinkUpdate=None):
        """Update a deals private data to create a new notification, wait for it and
           verify that no intervening notifications are received for that deal. Provided
           you have waited for all notifications up to the one represented by dvh, this
           can be used to verify that no other notification has been sent."""
        if sinkUpdate == None:
            val = str(int(time() * 100000)) # Time in 1/10th ms
            xml = '<SinkUpdate><swPrivateData><swAdditionalField sequence="1">%s</swAdditionalField></swPrivateData></SinkUpdate>' % val
        new_dvh = session.DealUpdate(dvh, xml)
        n, discarded = session.waitFor({'dvh':new_dvh, 'newState':swig_pyapi.SWDS_DealUpdated}, returnDiscarded=True)
        if len(discarded) != 0:
            raise AssertionError("session %s received intervening notifications %s" % (session.userName, str(discarded)))
        return n

    def loginUsers(self, usernames):
        """Log in users from list of names

        @param users:   list of user names, their passwords should equal to names
        """
        for attr, username in usernames.items():
            if username:
                if self.community_id:
                    username = self.community_prefix + username
                user = session_mgr.get(username)
                user.community_prefix = self.community_prefix
            else:
                user = None
            setattr(self, attr, user)
            self.users[attr] = user

    def setUp(self):
        # Automatically log on users
        self.loginUsers(self._usernames)
        for user in self.users.values():
            for attr in ['pd', 'bic']:
                if hasattr(user, attr):
                    delattr(user, attr)
        self.setUpComplete()

    def setUpComplete(self):
        # To be overridden in tests.
        pass

    @classmethod
    def setUpClass(cls):
        if callable(cls.users):
            cls._usernames = cls.users().copy()
        else:
            cls._usernames = cls.users.copy()
        cls.users = {}
        cls._tempdirs = set()
        cls._tempfiles = set()
        cls.community_prefix = '%04d' % cls.community_id if cls.community_id else 'ONB'

    @classmethod
    def tearDownClass(cls):
        for d in cls._tempdirs:
            if os.path.isdir(d):
                shutil.rmtree(d, ignore_errors=True)
        for f in cls._tempfiles:
            if os.path.isfile(f):
                os.remove(f)


    def _getBldRoot(self):
        srcpath = GetConfigFilePath('pyapi.ini')
        destdir, foo = os.path.split(os.path.splitext(srcpath)[0])
        return destdir


    def _createBldRootDir(self, dir_suffix, create_level=2):
        tempdir = self._getBldRoot()
        for i, d in enumerate(['nonfunctional'+dir_suffix, 'corruption_test']):
            parent = tempdir
            tempdir = os.path.join(tempdir, d)
            if i < create_level:
                if not os.path.isdir(tempdir):
                    if i == 1:
                        os.chmod(parent, stat.S_IRWXU)
                    os.mkdir(tempdir)
            elif os.path.isdir(tempdir):
                # i >= create_level -> we don't want dir on this level
                shutil.rmtree(tempdir)

        return tempdir, parent


    def setupIniFile(self, suffix, tempdir_level=2, init_dir=None, dir_to_environ=None, client={}, sections={}):
        # Setup an ini file that forces us to load files from the server
        destpath = os.path.join(self._getBldRoot(), 'pyapi_nf%s.ini' % suffix)
        tempdir, tempdir_parent = self._createBldRootDir(suffix, tempdir_level)
        if init_dir:
            if tempdir_level < 2:
                # subdirectory not created - init parent
                init_dir(tempdir_parent)
            else:
                init_dir(tempdir)
        parser = ConfigParser.RawConfigParser()
        parser.read(GetConfigFilePath('pyapi.ini'))

        parser.set('/Client', 'CacheDataAcrossLogins', 'N')
        parser.set('/Client', 'ForceUseOfTempDir', 'Y')
        if dir_to_environ:
            os.environ['TMP'] = os.environ['TEMP'] = tempdir
        else:
            parser.set('/Client', 'TempDir', tempdir)

        if client:
            sections['[/Client]'] = client

        for i, values in sections.iteritems():
            section = i.strip('[]')
            if not parser.has_section(section):
                parser.add_section(section)
            for k, v in values.iteritems():
                parser.set(section, k, v)

        with open(destpath, 'w') as fh:
            parser.write(fh)

        # Initialise from this ini before pyapi uses its own.
        swig_pyapi.SW_Initialise(destpath, 0)
        self._tempdirs.add(tempdir_parent)
        self._tempfiles.add(destpath)
        return tempdir


def make_pyapi_testrunner(runner):
    """Converts any TestRunner into runner which cleans PyAPI sessions after running tests.

    Works for classes (subclasses them) as well as instances (monkey patches them)."""
    if isinstance(runner, (type, classobj)):
        # class - inherit from it (NOTE: not supported by py 2.5's unittest)
        class PyAPITestRunner(runner):
            def run(self, *args, **kwargs):
                ret = super(PyAPITestRunner, self).run(*args, **kwargs)
                session_mgr.clear()
                return ret
        return PyAPITestRunner
    else:
        # instance - just monkey patch
        old_run = runner.run
        def new_run(*args, **kwargs):
            ret = old_run(*args, **kwargs)
            session_mgr.clear()
            return ret
        runner.run = new_run
        return runner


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


class PyAPITestProgram(TestProgramEx):
    """Replacement for default TestProgram with additional PyAPI functionality.

    Handles logging users out before exiting, and more command line arguments."""

    def printTestUsersAndExit(self, module):
        print("Users found in %s:" % module.__file__)
        tests = self.testLoader.loadTestsFromModule(self.module)
        tests = itertools.chain(*tests)
        tests = set(type(t) for t in tests)
        all_users = {}
        for test in tests:
            users = test.users() if callable(test.users) else test.users
            for label, username in users.items():
                if username and test.community_id:
                    username = '%04d%s' % (test.community_id, username)
                all_users['%s.%s' % (test.__name__, label)] = username
        for label, username in sorted(all_users.items(), key=operator.itemgetter(1)):
            print label, ':', username
        sys.exit(0)

    def usageExit(self, msg=None):
        print "Pyapi special options: "
        print "  -u, --users     Print test users  "
        print "  -l, --list      List tests\n\n"
        print "  -p, --pattern   Run tests that match pattern\n\n"
        print "  -o, --output    Save test results as XML to output file\n\n"
        super(PyAPITestProgram, self).usageExit(msg)

    def wrapRunner(self, runner):
        return make_pyapi_testrunner(runner)

main_test = PyAPITestProgram

class ObjDict(object):
    """Wrapper for dictionary that emulates object. Example usage:

    o = ObjDict({'a': 1, 'b': 2})
    c = o.a + o.b"""

    def __init__(self, dct):
        self.__dict__.update(dct)


def gen_path_parse(type_):
    """Generates a function which will arguments staring with '@' treat as paths,
    reads the underlying file and converts it to a given type_.
    Otherwise convert arg to given type_.

    Used in rAPId generated scripts."""

    def path_parse(arg):
        if arg.startswith('@'):
            with open(arg[1:]) as f:
                return type_(f.read())
        return type_(arg)

    return path_parse
