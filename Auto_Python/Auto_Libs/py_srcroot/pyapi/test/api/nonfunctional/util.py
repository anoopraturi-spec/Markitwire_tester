"""Utilities used by various nonfunctional tests"""

from pyapi.util import GetConfigFilePath, PyAPITestProgram, session_backend
from pyapi.mwxml.mwTelemetryCommand import TelemetryCommand
from pyapi.deal import listArg
from swig_pyapi import SW_Initialise

import os
import shutil
import sys
import subprocess
from contextlib import contextmanager
from ConfigParser import RawConfigParser

def GetClientLoggingDict():
    return {'[/Log/Facilities]' : {'PERFSTATS' : 'n',
                                   'TMR': 'n',
                                   'TMRINFO' : 'n',
                                   'TCL-DEAL' : 'y',
                                   'TCL-DEAL-CACHE' : 'y',
                                   'API-CALL' : 'y',
                                   'API-SCOPE' : 'y',
                                   'API-RETURN' : 'y',
                                   'WFM' : 'y',
                                   'CLNT' : 'y',
                                   'CONN' : 'y',
                                   'CTX' : 'y',
                                   'DBG' : 'y',
                                   'POLL' : 'n',
                                   'SCK' : 'y',
                                   'SCK-DATA' : 'y',
                                   'SSL' : 'y',
                                   'TCP' : 'y',
                                   'TELEM' : 'y',
                                   'TRNS' : 'y'}}


def run_test_processes(TestCase):
    """Run test methods from TestCase serially in separate processes
    - useful for tests that modify .ini file"""

    name = TestCase.__name__

    # check if running with standard swig pyapi sessions
    if session_backend != 'swig':
        print >> sys.stderr, 'SKIPPING - Backend specific test.'
        exit(0)

    if len([arg for arg in sys.argv if not arg.startswith('--output')]) < 2:
        ret_sum = 0
        for method in TestCase.__dict__:
            if method.startswith('test'):
                p = subprocess.Popen((sys.executable, os.path.realpath(sys.argv[0]), '%s.%s'%(name, method)))
                p.wait()
                ret_sum += abs(p.returncode)
        if ret_sum > 0:
            exit(1)
    else:
        PyAPITestProgram()

class Cork(object):
    """Class to cork/uncork a session to prevent notifications being delivered to tc_lib (using undocumented telemetry call)"""
    def __init__(self, users, noop=False):
        self.users = listArg(users)
        self.noop = noop

    def __enter__(self):
        if not self.noop:
            for who in self.users:
                who.SendTelemetry(TelemetryCommand('Cork'))

    def __exit__(self, exc_type, exc_val, exc_tb):
        if not self.noop:
            for who in self.users:
                who.SendTelemetry(TelemetryCommand('Uncork'))

def PurgeDealFromCaches(session, dvhs):
    """Purge the client and server cache of one or more deals"""
    if type(dvhs) == dict:
        dvhs = dvhs.keys()
    if type(dvhs) != list:
        dvhs = [ dvhs ]
    if not session.singleSided:
        data = ''
        for d in dvhs:
            data += '<Data>%s</Data>' % d
        if len(data) > 0:
            session.SendTelemetry('<TelemetryCommand><Command>Purge</Command>%s</TelemetryCommand>' % data)

