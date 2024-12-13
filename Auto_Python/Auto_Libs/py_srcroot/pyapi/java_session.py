import os, sys, time, re, subprocess, socket, shlex, logging, new
from pyapi.session import APIError, APISessionAbstract, APISessionError, DealState, SWIGSessionWrap
from pyapi.util import LoadConfigFile
from collections import deque

from py4j.java_gateway import JavaGateway, GatewayClient, get_field
from py4j.protocol import Py4JError, Py4JJavaError

import swig_pyapi

logname = os.getenv("SW_PYAPI_JLOG")
if logname:
    logger = logging.getLogger("py4j")
    logger.setLevel(logging.WARNING)
    logger.addHandler(logging.FileHandler(logname + "py"))



class JSessionError(APISessionError):
    pass


netstat_re = re.compile("tcp\s+\d+\s+\d+\s+[a-f0-9.:]+:(\d+)\s+\S+\s+\S+\s+(\S+)")

def process_by_port(port):
    netstat = subprocess.Popen(['netstat', '-tnap'], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    out, err = netstat.communicate()

    for line in out.split('\n'):
        m = netstat_re.match(line)
        if m and int(m.group(1)) == port:
            return m.group(2)

@SWIGSessionWrap # TODO: it would be better to get functions list from java
class JSession(APISessionAbstract):

    uses_handles = False
    last_called_poll = None

    api_session_count = 0
    gw = None
    managed = False

    @classmethod
    def sessionCallback(cls, sh, tag, code):
        pass

    def dealNotifyExCallback(self, data):
        try:
            n = {'lh': data.getLh(),
                 'brokerId': data.getBrokerId(),
                 'dealId': data.getDealId(),
                 'majorVer': data.getMajorVer(),
                 'minorVer': data.getMinorVer(),
                 'privateVer': data.getPrivateVer(),
                 'side': data.getSide(),
                 'prevDVH': data.getPrevDVH(),
                 'dvh': data.getDvh(),
                 'newState': DealState(data.getNewState()),
                 # XML strings are expected to use iso-8859-1 encoding
                 'newStateStr': data.getNewStateStr().encode('iso-8859-1'),
                 'contractState': data.getContractState(),
                 'productType': data.getProductType(),
                }
            self.notifications.append(n)

            if self.verbose:
                print self.username, "got notification:", str(n)
        except BaseException as e:
            print e

    class Java(object):
        implements = ['com.swapswire.util.APISessionInterface$DealNotifyExCallback',
                      'com.swapswire.util.APISessionInterface$SessionCallback']

    @staticmethod
    def _check_port(port):
        s = socket.socket()
        try:
            s.bind(('0.0.0.0', port))
        except socket.error:
            return False
        s.close()
        return True

    @staticmethod
    def _acquire_port(start, max_attempts=50):
        port = start
        available = JSession._check_port(port)
        while not available and port - start < max_attempts:
            port += 1
            available = JSession._check_port(port)
        assert available, "Could not acquire port after %s attempts." % max_attempts
        return port

    @classmethod
    def __enter__(cls, managed=True):
        cls.managed = managed

        if cls.gw is None:
            TIMEOUT = 10
            try:
                jport = int(os.getenv("SW_PYAPI_JSESSION"))
                pport = jport + 1
            except ValueError:
                assert os.getenv("SW_PYAPI_JSESSION") == 'pid', "SW_PYAPI_JSESSION must be a port_number or 'pid' to autogenerate port number from pid"
                jport = cls._acquire_port((os.getpid() * 50) % 5000 + 55500)
                pport = cls._acquire_port(jport + 5000)

            java_tgt = os.getenv("SW_JAVA_TGT", "java")
            java_parmas = shlex.split('-Xcheck:jni -verbose:jni')

            cls.jvm = subprocess.Popen([java_tgt] + java_parmas
                    + ['com.swapswire.test.APISessionGateway', str(jport), str(pport)],
                    stdout=None if not logname else open(logname + 'jvm', 'w'))

            try:
                cls.gw = JavaGateway(gateway_client=GatewayClient(port=jport),
                        start_callback_server=True, python_proxy_port=pport)
            except socket.error as e:
                cls.jvm.terminate()
                raise JSessionError(str(e) + ' (port %d by process %s)' % (pport, process_by_port(pport)))

            time.sleep(1)
            # check the connection
            for x in xrange(TIMEOUT):

                if cls.jvm.poll() is not None:
                    cls.gw.close()
                    raise JSessionError("Java gateway is not running")
                try:
                    if cls.gw.entry_point.running():
                        return
                except socket.error:
                    pass

                time.sleep(1)

            cls.gw.close()
            if cls.jvm.poll() is None:
                cls.jvm.terminate()

            raise JSessionError('Unable to connect to java gateway (port %d used by process %s)' % (jport, process_by_port(jport)))


    @classmethod
    def __exit__(cls, *args):
        cls.gw.shutdown()
        cls.gw = None

    def __init__(self, host=None, verbose=False, timeout=240):
        # java gateway was not initialised by session manager
        if self.__class__.gw is None:
            self._class__.__enter__(managed=False)

        self.jsession = self.__class__.gw.entry_point.getSession()

        if self.__class__.api_session_count == 0:
            self.jsession.registerSessionStateCallback(self)
        self.__class__.api_session_count += 1

        self.session_errors = []
        self.notifications = deque()
        if host is None:
            host = 'localhost:%s' % LoadConfigFile("tms_server.ini")['/transport/external/port']

        inifile = os.path.join(os.getenv("SW_UNIT_TEST_BLDROOT"), 'pyapi.ini')
        self.jsession.initialise(inifile, 0)
        self.jsession.connect(host, timeout, None)

        self.host = host
        self.singleSided = False
        self.verbose = verbose
        self.timeout = 5 * timeout # last_called_poll timeout
        self.logged_in = False

    def popNotifications(self, maxtime, timeout, justOne=False):
        if len(self.notifications) == 0 and maxtime is not None:
            self.Poll(maxtime, timeout)

        while self.notifications:
            yield self.notifications.popleft()

    def clearNotifications(self):
        self.notifications.clear()

    def _pushNotifications(self, sequence):
        self.notifications.extendleft(sequence)

    def Disconnect(self):
        self.__class__.api_session_count -= 1

        try:
            self._Disconnect()
            if self.__class__.api_session_count == 0:
                self.jsession.registerSessionStateCallback(None)

        except socket.error:
            raise JSessionError('Java crashed on disconnect/deregister session callback')


        finally:
            if self.__class__.api_session_count == 0 and not self.__class__.managed:
                self.__class__.__exit__()

    def Login(self, username, password):
        self.username = username
        self._Login(username, password)

        self.jsession.registerDealNotifyExCallback(self)
        self.post_login(username)

        if self.singleSided:
            self.Logout()

    def Logout(self):
        self._Logout()
        self.jsession.registerDealNotifyExCallback(None)
        self.post_logout()

    def SetCapability(self, cap, value):
        return self._SetCapability(cap, 1 if value else 0)

    def DealGetIDVersionsAndSide(self, dvh):
        jobj = self._DealGetIDVersionsAndSide(dvh)
        return get_field(jobj, 'dealID'), get_field(jobj, 'majorVersion'), get_field(jobj, 'privateVersion'), get_field(jobj, 'side')

    def DealGetAllVersionHandles(self, *args):
        return [dvh for dvh in self._DealGetAllVersionHandles(*args).split('\n')
                    if dvh]

    def ExtractDeals(self, dvhs, cols, reserved):
        jobj = self._ExtractDeals(dvhs, cols, reserved)
        return get_field(jobj, 'csvResult'), get_field(jobj, 'failures')

    def QueryDeals(self, query_xml, cb=None):

        class QueryCallback(object):

            def __init__(self, cb):
                self.cb = cb

            def queryCallback(self, loginHandle, tag, result, code):
                try:
                    self.cb(result)
                except Exception, e:
                    print e
                return 0 # java expects it to return int

            class Java(object):
                implements = ['com.swapswire.util.APISessionInterface$QueryCallback']


        jcb = QueryCallback(cb) if cb is not None else None
        return self._QueryDeals(query_xml, jcb)

    def checkedCallImpl(self, function, *args):
        func_name = function.__name__[3:]
        javaname = func_name[0].lower() + func_name[1:] \
                if not func_name[:3].isupper() else func_name
        func = getattr(self.jsession, javaname)

        if 'Poll' == func_name:
            now = time.time()
            if self.last_called_poll is not None \
                    and self.last_called_poll + self.timeout < now:
                raise JSessionError('Poll loop exceeded expected timeout (%is)' % self.timeout)

            self.last_called_poll = now

        else:
            self.last_called_poll = None


        newargs = self.convertArgs(args)
        try:
            if self.verbose:
                print '>>>', self.username, func_name
            ret = func(*newargs)
            if isinstance(ret, unicode):
                # XML strings are expected to use iso-8859-1 encoding
                ret = ret.encode('iso-8859-1')
            return ret

        except Py4JJavaError as e:
            je = e.java_exception
            if je.getClass().getName() == 'com.swapswire.util.APISessionInterface$APIException':
                code = je.getErrorCode()
                specifics = je.getErrorMsg()
                raise APIError(func_name, args, code, None, specifics)
            else:
                raise

        except Py4JError as e:
            raise

        except socket.error as e:
            raise JSessionError(str(e) + ' (java gateway)')
