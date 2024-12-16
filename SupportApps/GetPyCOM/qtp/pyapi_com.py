#FOR DEMO PURPOSES ONLY.
#THIS IS *ALL* DISPOSABLE. WE WILL NEED TO ENGAGE DEV IN THE BEST WAY TO WRITE THIS STUFF.

import io

import os
import sys
from datetime import datetime

#COM/Win32 Imports - Overkill at the moment (nicked from examples). Reduce Down.
import pythoncom
import pywintypes
import winerror
import types
from win32com.server.exception import COMException
from win32com.server.util import wrap, unwrap

#Import the Python API stuff required for the Demo.
#Straight rip from the Dev Examples - Cut down as needs be.
os.environ['PATH'] = os.environ['PATH'].replace(r'C:\Program Files (x86)\HP\Unified Functional Testing\bin', '')
from pyapi.util import *
import pyapi.swxml as swxml
import pyapi.deal as deal
import swig_pyapi
import parse_api

import csv_actions  # test team lib supporting csv to xml conversion and submission
from pyapi.swxml import PrivateData

try:
    from pyapi.util import APITestSession
    from pycom_notifications import *
except ImportError:
    print 'Old version of API does not have APITestSession class consequently we are not importing pycom_notifications lib'

from mwtest_libs.mw_xml import *

#And finally, import my hacky Demo support modules.
import xmlify
import traceback
import json
import inspect

class Unbuffered(io.TextIOBase):
    def __init__(self, stream):
        self.stream = stream
    def write(self, data):
        self.stream.write("\n" + data)
        self.stream.flush()
    def __getattr__(self, attr):
        return getattr(self.stream, attr)

gdebug = True

#And functionality ripped from the O'reilly book to allow us to debug 
# Although we are able to register our Parent object for debugging,
# our Child object is not registered, so this won't work. To get
# the debugging behavior for our wrapped objects, we must do it ourself.
if gdebug:
    from win32com.server.dispatcher import DefaultDebugDispatcher
    useDispatcher = DefaultDebugDispatcher
else:
    useDispatcher = None

def fix_return(func):
    def wrapper(*args, **kwargs):
        try:
            ret = func(*args, **kwargs)
            if ret == "": ret = "empty string"
            try:
                ret = ret.toxml()
            except AttributeError:
                pass
            ret = {
                'return_code': 0,
                'return_value': ret,
                }

        except APIError as e:
            tb = traceback.print_exc()
            ret = {
                'return_code': e.return_code,
                'return_code_str': e.return_code_str,
                'specifics': e.specifics,
                }

        except XMLError as e:
            ret = {
                'return_code': -999,
                'return_code_str': e.result,
                'specifics': e.criteria,
                }
            
        except Exception as e:
            tb = traceback.print_exc()
            err_msg = "%s\n%s" % (repr(e), tb)
            raise COMException(description=err_msg)
        
        ret = json.dumps(ret)
        return ret

    return wrapper


class PyapiCom(object):

    _public_methods_ = [ 'RegisterSession', 'RegisterMockSession', 'CallUtilFunction', 'CallAPIFunction', 'GetSession', 'GetMatchingNotifications', 'SubmitCSV', 'SubmitCSVAutoMatch']
    _reg_progid_ = "PyapiCom"
    _reg_clsctx_ = pythoncom.CLSCTX_LOCAL_SERVER

    # NEVER copy the following ID 
    # Use "print pythoncom.CreateGuid()" to make a new one.
    _reg_clsid_ = "{DBD621C1-E493-4C3B-B746-39CF58819CA5}"

    # Basically maintain a ref to the Sessions. We could have these as Remote Objects on Linux/Solaris boxes at some point.
    sessions = {}

    def RegisterSession(self, session_label, host, verbose, Redirect=False, timeout=240, UseAPISession=None ):
        if Redirect:
            print 'Output is being logged to:',Redirect
            # Make dir for log output
            logDir = os.path.dirname(Redirect)
            if not os.path.exists(logDir):
                os.makedirs(logDir)
            # Redirect stdout to our log file. Maybe delete file first?
            sys.stdout = sys.stderr = open(Redirect, 'a')
    
        Unbuffered(sys.stdout).write("ENTER RegisterSession")
        Unbuffered(sys.stdout).write("session_label: %s, %s" % (session_label, str(type(session_label))))

        self.sessions[session_label] = PyapiComSession(session_label, host, verbose, timeout, UseAPISession)
        wrapped = wrap( self.sessions[session_label] )
        Unbuffered(sys.stdout).write("EXIT RegisterSession")
        return wrapped


    def RegisterMockSession(self, session_label, participantId, legalEntity, userName=None):
        self.sessions[session_label] = PyapiMockSession(session_label, participantId, legalEntity, userName)
        wrapped = wrap( self.sessions[session_label] )
        return wrapped


    def _fix_util_func_arg(self, arg):
        try:
            return self.sessions[arg].session
        except:
            pass
        try:
            return json.loads(arg)
        except:
            pass
        try:
            return int(arg)
        except:
            pass
        return arg


    def _fix_util_func_args(self, func, args):
        spec = inspect.getargspec(func)

        max_nargs = len(spec.args)
        min_nargs = len(spec.args) - len(spec.defaults)

        if not min_nargs <= len(args) <= max_nargs:
            raise ValueError("Wrong number of arguments: %s, %s"
                             % (func.__name__, args))

        ret = []
        for arg, spec_arg_name in zip(args, spec.args):
            name, value = arg
            if name != spec_arg_name:
                raise ValueError("Wrong argument name: %s, expecting %s, got %s"
                                 % (func.__name__, spec_arg_name, name))
            value = self._fix_util_func_arg(value)
            ret.append(value)
        return ret


    @fix_return
    def CallUtilFunction(self, func_name, args_array):
        func = getattr(swxml, func_name, None)
        if not func:
            func = getattr(deal, func_name, None)
        if not callable(func):
            raise ValueError("Unknown function: %s" % func_name)

        args = self._fix_util_func_args(func, args_array)
        ret = func(*args)
        return ret


    @fix_return
    def CallAPIFunction(self, session_label, func_name, args_array):
        if not args_array:
            args_array = []
        session = self.sessions[session_label].session

        func = getattr(session, func_name, None)
        if not callable(func):
            raise AttributeError("Unknown function: %s" % func_name)

        if func_name == 'waitForWithMaxTime':
            args = [dict(args_array)]
            kwargs = {'dump': True}
        else:
            args = parse_api.convert_args(func_name, args_array)
            kwargs = {}
        ret = func(*args, **kwargs)
        if func_name == 'DealGetDealState':
            ret = str(ret)
        print 'return: %s' % str(ret)
        return ret

    @fix_return
    def GetMatchingNotifications(self, session_label, criteria, maxtime=100, timeout=100, justOne=False):
        """Wrapper to Session Method waitForWithMaxTime"""
        #Generator used in the Python method
        start = datetime.now()
        Unbuffered(sys.stdout).write("ENTER GetMatchingNotifications")
        ret = ''
        found = []
        session = self.sessions[session_label].session
        criteria = dict(criteria)
        try:
            # Trigger all notifications
            session.Poll(maxtime, timeout)
            n = session.waitFor(criteria, maxtime, timeout)
            found.append(n)
            ret = {
                'return_code': 0,
                'return_value': found,
                }
            
        except AttributeError:
            pass
            ret = {
                'return_code': 0,
                'return_value': ret,
                }
            
        except PyAPIError:
            ret = {
                'return_code': 0,
                'return_value': 'notification not found',
                }
            
        except APIError as e:
            tb = traceback.print_exc()
            ret = {
                'return_code': e.return_code,
                'return_code_str': e.return_code_str,
                'specifics': e.specifics,
                }
            
        except Exception as e:
            tb = traceback.print_exc()
            err_msg = "%s\n%s" % (repr(e), tb)
            raise COMException(description=err_msg)
        
        ret = json.dumps(ret)
        end = datetime.now()
        Unbuffered(sys.stdout).write("EXIT GetMatchingNotifications")
        diff = end - start
        Unbuffered(sys.stdout).write("TIME GetMatchingNotifications %s seconds" % str(diff.seconds))
        return ret

    @fix_return
    def SubmitCSV(self, sender_label, receiver_label, csvFile):
        Unbuffered(sys.stdout).write("ENTER SubmitCSV(%s,%s,%s)" % (str(sender_label), str(receiver_label), str(csvFile)))
        sender_session = self.sessions[sender_label].session
        receiver_session = self.sessions[receiver_label].session
        ret = csv_actions.SubmitAllCSVData(sender_session, receiver_session, csvFile)
        Unbuffered(sys.stdout).write("EXIT SubmitCSV")
        return ret

    @fix_return
    def SubmitCSVAutoMatch(self, sender_label, receiver_label, csvFile, senderLE, receiverLE):
        Unbuffered(sys.stdout).write("ENTER SubmitCSVAutoMatch(%s,%s,%s,%s,%s)" % (str(sender_label), str(receiver_label), str(csvFile),str(senderLE),str(receiverLE)))
        sender_session = self.sessions[sender_label].session
        receiver_session = self.sessions[receiver_label].session
        ret = csv_actions.SubmitAllCSVDataAutoMatch(sender_session, receiver_session, csvFile,senderLE,receiverLE)
        Unbuffered(sys.stdout).write("EXIT SubmitCSVAutoMatch")
        return ret

    @fix_return
    def GetXML(self, criteria):
        Unbuffered(sys.stdout).write("ENTER GetXML(%s)" % (str(criteria)))
        ret = GetXML(criteria)
        Unbuffered(sys.stdout).write("EXIT GetXML")
        return ret
    
    def GetSession(self, session_label):
        return wrap(self.sessions[session_label])

    

class PyapiComSession(object):
    _public_methods_ = [ 'Logout', 'Disconnect', 'GetNotifications' ]
    _public_attrs_ = ['session_label']
    _readonly_attrs_ = ['session_label']
    _reg_progid_ = "Pyapi.Session"
    # NEVER copy the following ID 
    # Use "print pythoncom.CreateGuid()" to make a new one.
    _reg_clsid_ = "{9AF50C74-1C60-4D05-9F36-EEAB82027E0F}"

    def __init__(self, label, host, verbose, timeout, UseAPISession=None):
        Unbuffered(sys.stdout).write("ENTER PyapiComSession CTOR")
        os.environ['SW_UNIT_TEST_BLDROOT'] = os.environ['SW_UNIT_TEST_SRCROOT']
        self.session_label  = label
        if UseAPISession is None:
            # From P4C#130248 we can use class APITestSession
            Unbuffered(sys.stdout).write('Using PyCOM_APITestSession(host, verbose)')
            self.session = PyCOM_APITestSession(host, verbose, timeout)
            # Older pyapi versions (E.g. SW_9_0_140650) set timeout to 5*timeout so we reset here
            self.session.timeout = timeout
        elif UseAPISession:
            # Older versions require class APISession
            Unbuffered(sys.stdout).write('Using APISession(iniFile)')
            self.session = APISession(iniFile=r'C:\PyCOM\py_srcroot\pyapi.ini')
        else:
            # Even older versions require class APISession with diff parameters
            Unbuffered(sys.stdout).write('Using APISession(host, verbose)')
            self.session = APISession(host, verbose)
        self.session.async = True
        Unbuffered(sys.stdout).write("dir(self.session): %s" % dir(self.session))
        Unbuffered(sys.stdout).write("EXIT PyapiComSession CTOR")


    def GetNotifications(self, maxtime, timeout, justOne=False):
        """Wrapper to Session Method popNotifications"""
        #Generator used in the Python method
        Unbuffered(sys.stdout).write("ENTER PopNotifications")
        ret = ["FAILURE"] #Should this be FAILURE?
        for n in self.session.popNotifications(maxtime, timeout, justOne):
            Unbuffered(sys.stdout).write("PopNotifications - Hit Append")
            ret.append(n)
        if len(ret) > 1: ret[0] = "SUCCESS"
        Unbuffered(sys.stdout).write("str(ret): %s" % str(ret))
        Unbuffered(sys.stdout).write("EXIT PopNotifications")
        return xmlify.xmlify( tuple(ret), "GetNotifications", True, False, False  ).toprettyxml()

#Constructor gets called when we Create the Object.
#I haven't worked out a neat way to handle directly inheriting from classes that have constructors requiring params.
class PyapiMockSession(object):
    _public_methods_ = [ 'GetALegalEntity' ]
    _public_attrs_ = ['session_label']
    _readonly_attrs_ = ['session_label']
    _reg_progid_ = "Pyapi.MockSession"
    # NEVER copy the following ID 
    # Use "print pythoncom.CreateGuid()" to make a new one.
    _reg_clsid_ = "{F58487D1-482E-4C87-A89E-3881C4B06861}"

    def __init__(self, label, participantId, legalEntity, userName=None):
        self.session_label = label
        self.session = swxml.MockSession(participantId, legalEntity, userName)

    def GetALegalEntity(self):
        return self.session.getALegalEntity()


# Add code so that when this script is run by
# Python.exe, it self-registers.
if __name__=='__main__':
    import win32com.server.register
#    print "Unregistering COM server..."
#    win32com.server.register.UnregisterServer(PyapiCom._reg_clsid_)
    Unbuffered(sys.stdout).write("Registering COM server...")
    win32com.server.register.UseCommandLine(PyapiCom)
    #win32com.server.register.UseCommandLine(PyapiComSession)
    #win32com.server.register.UseCommandLine(PyapiMockSession)
