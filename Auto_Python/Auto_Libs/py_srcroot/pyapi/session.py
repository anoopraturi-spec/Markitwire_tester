from time import time
from lxml import etree
from threading import Condition, Lock

import swig_pyapi
import swxml
import atexit
import os
import re
import sys
from collections import deque, defaultdict

import logging

logger = logging.getLogger(__name__)

ERRCODE_2_STR = dict([(v, k) for k, v in swig_pyapi.__dict__.items() if k.startswith('SWERR')])


class DealState(int):
    STR_2_STATE = dict((k, v) for k, v in swig_pyapi.__dict__.items() if k.startswith('SWDS_'))
    STATE_2_STR = dict((v, k) for k, v in STR_2_STATE.items())

    def __new__(cls, value):
        return int.__new__(cls, cls.STR_2_STATE.get(value, value))

    def __str__(self):
        return str(DealState.STATE_2_STR.get(int(self), int(self)))

    def __unicode__(self):
        return unicode(self.__str__())

    def __repr__(self):
        return self.__str__()


class HandleWrapper(object):

    def __init__(self, value=None):
        self.value = value

    def __int__(self):
        if self.value is not None:
            return int(self.value)
        raise APISessionError(self._err_msg)

    def __repr__(self):
        return '<{} {}>'.format(self.__class__.__name__, repr(self.value))


class SessionHandle(HandleWrapper):
    _err_msg = 'Session is not connected.'


class LoginHandle(HandleWrapper):
    _err_msg = 'Session is not logged in.'


class APIError(Exception):
    """Represents an error code being returned from an API call"""

    def __init__(self, fn_name, arglist, return_code, return_values, specifics, session=None):
        self.fn_name = fn_name
        self.arglist = arglist
        self.return_code = return_code
        self.return_code_str = ERRCODE_2_STR.get(return_code, return_code)
        self.return_values = return_values
        self.specifics = specifics
        self.userName = ''
        if session is not None and hasattr(session, 'userName'):
            self.userName = session.userName

    def __repr__(self):
        return '<%s %s, "%s">' % (self.__class__.__name__, self.return_code_str, self.specifics)

    def __str__(self):
        by_who = '' if len(self.userName) == 0 else ' by %s' % self.userName
        return '%s: "%s" %s\n  on call to %s%s' % \
                (self.return_code_str, self.specifics, by_who,
                 self.fn_name, tuple(self.arglist))


class SessionStateCallbackError(APIError):
    """Represents an error code being returned from a session state callback"""

    def __init__(self, errors, session):
        data, self.specifics = errors[0]
        self.other_errors = errors[1:]
        self.return_code = data['errorCode']
        self.return_code_str = ERRCODE_2_STR.get(self.return_code, self.return_code)
        self.userName = ''
        if session is not None and hasattr(session, 'userName'):
            self.userName = session.userName

    def __str__(self):
        by_who = '' if len(self.userName) == 0 else ' by %s' % self.userName
        other_errors = '\n'.join('%s, "%s"' % (data, specifics)
                for data, specifics in self.other_errors)
        if other_errors:
            other_errors = 'Other errors:\n' + other_errors

        return '%s: "%s" %s\n%s' % (self.return_code_str,
                self.specifics, by_who, other_errors)


class APISessionError(Exception):
    pass


class _LEWrapper(object):
    def __init__(self, leElem):
        self.longName = swxml.GetValue(leElem, 'LegalEntityLongName')
        self.bic = swxml.GetValue(leElem, 'LegalEntityBIC')
        for extra in ('Default', 'Active', 'SingleSided'):
            value = swxml.GetValue(leElem, 'LegalEntityIs%s' % extra)
            setattr(self, 'is%s' % extra, value.lower() == 'true')

    def __repr__(self):
        items = [('LE',),
                 ('bic', self.bic)]
        for extra in ['isDefault', 'isActive', 'isSingleSided']:
            if getattr(self, extra):
                if extra != 'isActive':
                    items += [(extra,)]
            else:
                if extra == 'isActive':
                    items += [(extra, 'False')]
        return '<%s>' % (' '.join('='.join(i) for i in items))


class APISessionAbstract(swxml.RecXMLInterface):

    def waitForFilter(self, criteria, saved, n):
        """ Filter the returned notifications for a user following a match of the critera.
            The default behaviour is to remove all prior notifications for the deal that matched. """
        keep = [i for i in saved if i['dealId'] != n['dealId']]
        discarded = [i for i in saved if i['dealId'] == n['dealId']]
        return keep, discarded

    def _parseMatchInfo(self, ntf):
        matchInfo = swxml.Parse(ntf['newStateStr'])
        dealIds = swxml.GetValues(matchInfo, '//tradeIdentifier/fpml:tradeId[contains(@tradeIdScheme, "/trade-id")]')
        updates = defaultdict(list)
        for dealId in dealIds:
            updates[int(dealId)] = swxml.EvalXPath(matchInfo, '//updatedTrade[@tradeRef="MW-%s"]/@action' % dealId)
        return updates

    #
    # Pull the alpha parent deal id from a trade division notification.
    #
    alphaParentRegexp = re.compile("PreAgreed - AlphaCleared;MW Id: ([0-9]+);.*").match
    nettingBatchIdRegexp = re.compile("(.*) - Netting Batch ID: (.*)").match

    def waitFor(self, criteria, maxtime=100, timeout=100, **kwargs):
        """Wait for the notification described, and return it.
           You may pass a set() of values to match in critera; the first matching notification will be returned.
           Prior notifications for the deal(s) that you are waiting on that do not match are always discarded,
           while unrelated deals are left in order in the notitifcations queue."""

        DEAL_IDS = ('dealId', 'brokerId', 'dvh')
        STATE_IDS = ('AlphaCleared', 'NettingBatchId')
        SWML_IDS = ('linkId', 'swReplacedTradeId', 'swReplacedByTradeId', 'swStrategyParent', 'swBreakBlockTradeId', 'swClearingTradeId', 'ClearingHouseTradeId')
        INFO_IDS = ('swAllocatedParentTradeId', 'swPrimeBrokerTradeId')
        CXML_IDS = ('swGroupId',)
        LINK_IDS = SWML_IDS + INFO_IDS + CXML_IDS + ('matchUpdates',) + STATE_IDS
        ALL_IDS = DEAL_IDS + LINK_IDS

        assert any(field in criteria for field in ALL_IDS), ('criteria must include one of: %s' % ','.join(ALL_IDS))
        linked_criteria = {k: criteria[k] for k in LINK_IDS if k in criteria}
        set_criteria = {k: v for k, v in criteria.iteritems() if k not in LINK_IDS and isinstance(v, set)}
        value_criteria = {k: v for k, v in criteria.iteritems() if k not in LINK_IDS and not isinstance(v, set)}
        assert(set(criteria.keys()) == set(linked_criteria.keys() + set_criteria.keys() + value_criteria.keys()))

        # No mismatches so far. Check extra/linked criteria
        def extra_check(key, value, dest):
            if not isinstance(value, set):
                value = {value}
            if key in SWML_IDS:
                swml = self.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, n['dvh'])
                for v in value:
                    if swml.find('<%s>%s</%s>' % (key, str(v), key)) != -1:
                        dest[key] = v
                        return True
            elif key in CXML_IDS:
                cxml = self.DealGetXML(n['dvh'], swig_pyapi.FpML_2_0, swig_pyapi.SWX_Clearing)
                for v in value:
                    if cxml.find('<%s>%s</%s>' % (key, str(v), key)) != -1:
                        dest[key] = v
                        return True
            elif key == 'matchUpdates':
                return value == set(n['matchUpdates'][criteria['dealId']])
            elif key == 'AlphaCleared':
                #
                # A the moment we only have AlphaCleared.
                #
                m = self.alphaParentRegexp(n["newStateStr"])
                alpha = int(m.group(1)) if (m is not None) else None
                for v in value:
                    if v == alpha:
                        dest[key] = v
                        return True

            elif key == 'NettingBatchId':
                #
                # A the moment we only have AlphaCleared.
                #
                m = self.nettingBatchIdRegexp(n["newStateStr"])
                batchId = m.group(2) if (m is not None) else None
                for v in value:
                    if v == batchId:
                        dest[key] = v
                        return True

            else:
                dealInfo = self.DealGetXML(n['dvh'], swig_pyapi.SW_DEAL_STATE_INFO_1_0, swig_pyapi.SWX_DealStateInfo)
                for v in value:
                    if  dealInfo.find('<associatedTrade name="%s">%s</associatedTrade>' % (key, str(v))) != -1:
                        dest[key] = v
                        return True
            return False

        saved = deque()
        while True:
            for n in self.popNotifications(maxtime, timeout, justOne=True):
                # Check value fields (if any) before going onto sets, and finally the 'swml' based fields
                # (because some 'sets' are in fact dodgy objects with __contains__() overridden, and we want
                # to ensure we only start testing those once the simple criteria have matched.
                # Flaky functions may be inefficient or may assume something about the field values ...)
                if not any(key for key, value in value_criteria.iteritems() if n[key] != value) and \
                   not any(key for key, value in set_criteria.iteritems() if n[key] not in value):

                    if n['newState'] == swig_pyapi.SWDS_MatchInfo:
                        n['matchUpdates'] = self._parseMatchInfo(n)

                    matched_extra = {}
                    if not any(key for key, value in linked_criteria.iteritems()
                               if not extra_check(key, value, matched_extra)):
                        # Matched both criteria, return the notification
                        n.update(matched_extra)  # Give the caller the extra criteria that matched
                        keep, discarded = self.waitForFilter(criteria, saved, n)

                        # if len(discarded) > 0:
                        #     print "discarding: ", discarded
                        self._pushNotifications(keep)
                        if kwargs.get('returnDiscarded'):
                            return n, discarded

                        return n

                saved.appendleft(n)

    def getALegalEntity(self):
        if hasattr(self, 'bic') and self.bic:
            return self.bic
        if self.legalEntities:
            return self.legalEntities[0].bic
        # Brokers might not have any LEs
        return 'BrokerCode1'

    def post_login(self, username):
        self.userId = username

        # Get participant and long/short username from SW_GetMyUserInfo:
        userInfo = swxml.Parse(self.GetMyUserInfo())
        self.participantId = swxml.GetAttribute(userInfo, "ParticipantAddressList", "id")
        self.userName = swxml.GetValue(userInfo, "UserId")
        self.groupSubType = swxml.GetValue(userInfo, "GroupSubType")
        self.singleSided = (self.groupSubType == "Single Sided")
        self.type = swxml.GetAttribute(userInfo, "UserId", 'type')
        self.isEndUser = (self.groupSubType == "End User")
        # Get our list of books from SW_GetMyBooks()
        self.books = swxml.GetValues(self.GetMyBooks(), "Book")
        # Get our list of legal entities from SW_GetLegalEntities
        self.legalEntities = self._getLegalEntites()
        self.logged_in = True

    def _getLegalEntites(self):
        self.SetCapability(swig_pyapi.SW_CAP_EXTENDED_LE_RESULT_XML, 1)
        info = self.GetLegalEntities(swxml.GetLegalEntityQueryXml(self.participantId))
        LEs = [_LEWrapper(node) for node in swxml.GetNodes(info, "LegalEntity")]
        LEs = [le for le in LEs if le.isActive and (le.isSingleSided == self.singleSided or le.isSingleSided == le.isDefault or (le.bic is not None and le.bic.endswith('BLOCK_SS')))]
        LEs = [le for le in LEs if le.isDefault] + [le for le in LEs if not le.isDefault]
        self.SetCapability(swig_pyapi.SW_CAP_EXTENDED_LE_RESULT_XML, 0)
        return LEs

    def post_logout(self):
        self.logged_in = False

    @staticmethod
    def convertArgs(args):
        def convertArg(arg, **kwargs):
            if etree.iselement(arg):
                return etree.tostring(arg)
            if hasattr(arg, "getRecipientXml") and callable(arg.getRecipientXml):
                name = '_%d' % kwargs['rXmlCounter'][0]
                kwargs['rXmlCounter'][0] += 1
                return etree.tostring(arg.getRecipientXml(name))
            if hasattr(arg, "toxml") and callable(arg.toxml):
                return arg.toxml('UTF-8')
            if isinstance(arg, unicode):
                return arg.encode('UTF-8')
            return arg

        kwargs = {'rXmlCounter': [1]}
        return [convertArg(a, **kwargs) for a in args]

    def checkedCall(self, function, *args, **kwargs):
        """Call an API function with the given args.

        Performs processing on both the input and output parameters as necessary.
        Error codes are translated into exceptions. Session handles are passed
        automatically. Clients should call the generated function wrappers
        rather than calling this function directly.
        """
        if self.session_errors:
            # If an assert has fired in a background thread and been reported
            # via the session state callback, the internal state of the api is undefined
            # so later tests may fail, but lets clear the session_error as they
            # may pass (if they don't touch the same deals or call any of the
            # global deal functions such as GetActiveDeals, they probably will pass)
            with self.sessionLock:
                errors, self.session_errors = self.session_errors, []
                # Filter out any Success callbacks
                while len(errors) > 0 and errors[0][0]["errorCode"] == swig_pyapi.SWERR_Connected:
                    errors.pop(0)
                if (errors):
                    raise SessionStateCallbackError(errors, self)

        while True:
            try:
                return self.checkedCallImpl(function, *args)
            except APIError, ex:
                retryErrors = tuple()
                if kwargs.get('retryWithLatest'):
                    if type(kwargs.get('retryWithLatest')) != bool:
                        retryErrors = kwargs.get('retryWithLatest')
                    else:
                        retryErrors = (swig_pyapi.SWERR_HandleNotLatest,)
                if ex.return_code in retryErrors:
                    # Retry the call with the latest DVH from this major
                    args = list(args)
                    dvh_i = 1 if self.uses_handles else 0
                    dealId, major, minor, side = self.DealGetIDVersionsAndSide(args[dvh_i])
                    dvh = self.DealGetVersionHandle(dealId, major, swig_pyapi.SWS_LATESTVERSION, side)
                    if dvh == args[dvh_i]:
                        from time import sleep
                        sleep(1)
                    args[dvh_i] = dvh
                elif ex.return_code != swig_pyapi.SWERR_TradeBusyOrOutOfDate:
                    # Retry indefinitely while we receive SWERR_TradeBusyOrOutOfDate.
                    raise


def SWIGSessionWrap(cls):

    for fn in dir(swig_pyapi):
        if fn.startswith('SW_') and callable(getattr(swig_pyapi, fn)):
            # Dynamically create a function that calls checkedCall to
            # call the swig_pyapi function and bind it to this class
            # The name is the name of the API function without the leading 'SW_'
            prettyName = fn[3:]

            def closure(fn, prettyName):
                func = getattr(swig_pyapi, fn)

                if cls.uses_handles:
                    # Automatically prepend the session/login handles
                    # to any non-strange function
                    if fn not in cls.OddFunctions:
                        function = lambda self, *args, **kwargs: self.checkedCall(func, self.lh, *args, **kwargs)
                    elif cls.OddFunctions[fn] is True:
                        function = lambda self, *args, **kwargs: self.checkedCall(func, self.sh, *args, **kwargs)
                    else:
                        function = lambda self, *args, **kwargs: self.checkedCall(func, *args, **kwargs)
                else:
                    # JSession
                    function = lambda self, *args, **kwargs: self.checkedCall(func, *args, **kwargs)

                function.__name__ = prettyName
                function.__doc__ = func.__doc__
                return function

            if not hasattr(cls, prettyName):
                setattr(cls, prettyName, closure(fn, prettyName))
            else:
                setattr(cls, '_' + prettyName, closure(fn, '_' + prettyName))

    return cls


@SWIGSessionWrap
class APISession(APISessionAbstract):
    """Wrapper around an SWIG API session.

    This class should make it easier to use pyapi than the raw swig
    generated interface. Essentially it keeps hold of the session
    handles and passes them to the API functions where necessary, as
    well as processing the return values. It iterates through all
    of the functions in pyapi and generates member functions for
    each one.

    Example:

    >>> session = APISession()
    >>> session.Connect('myserver:666', 240, None)
    >>> session.sh
    1234
    >>> session.Login('myuser', 'mypassword')
    >>> session.lh
    432
    >>> # Now I can call the API functions naturally
    >>> dvh = session.SubmitNewBrokeredDeal("recipxml", "recipxml2", "dealxml")

    etc. etc.
    """

    uses_handles = True
    OddFunctions = {
        # List of functions that don't take handles. Value is True if
        # the function takes a session handle.
        'SW_Initialise': False,
        'SW_Connect': False,
        'SW_Login': True,
        'SW_LoginOnBehalf': True,
        'SW_SetApplicationInfo': True,
        'SW_SetCallbackMode': False,
        'SW_Poll': False,
        'SW_RegisterSessionStateCallback': False,
        'SW_ErrorStr': False,
        'SW_GetErrorDescription': False,
        'SW_GetLastErrorSpecifics': False,
        'SW_GetLastErrorSpecificsEx': False,
        'SW_DealerDealStateStr': False,
        'SW_GetLibraryVersion': False,
        'SW_GetLibraryVersionEx': False,
        'SW_ChangePassword': True,
        'SW_DealStateStr': False,
        'SW_Disconnect': True,
    }

    # Functions that return counts in their return value (if positive)
    NoOutputParamFunctions = {
        'SW_GetActiveDealCount',
        'SW_GetLibraryVersion',
        'SW_DealGetBrokerRevisionNumber',
        'SW_DealGetBrokerContractVersionNumber',
    }

    # Track one time initialisation of API
    api_is_initialised = False

    # Count of number of active sessions - when it returns to zero, the session state callback is deregistered
    api_session_count = 0

    sessions = {}
    _lock = Lock()

    async = None

    @classmethod
    def sessionStateCBdispatcher(cls, k):
        """Callback dispatcher"""
        with cls._lock:
            try:
                session = cls.sessions[k["sh"]]
            except KeyError:
                return  # this session was disconnected already

        session._sessionStateCB(k)

    def _sessionStateCB(self, data):
        # copy dict to avoid client cb alters the data
        self.sessionStateCB(dict(data))

        with self.sessionLock:
            if data["errorCode"] == swig_pyapi.SWERR_UserLoggedOut:
                self.lh.value = None
                self.logged_in = False
            # You can't throw Python Exceptions through the callback - so use session_errors
            # as a flag on the session and make the next call throw (usually the return from Poll).
            ret, specifics = swig_pyapi.SW_GetLastErrorSpecificsEx()
            if ret != swig_pyapi.SWERR_Success:
                specifics = 'GetLastErrorSpecificsEx failed with %s' % ERRCODE_2_STR.get(ret, '(Unknown)')
            self.session_errors.append((data, specifics))

    def sessionStateCB(self, data):
        pass

    def waitForSessionNotification(self):
        # Wait for session state callback for the connected notification
        while True:
            while not self.session_errors:
                self.Poll(100, 100)
            with self.sessionLock:
                if self.session_errors:
                    return self.session_errors.pop()[0]['errorCode']

    def dealStateCB(self, data):
        """Default callback appends the deal information to self.notifications"""
        data['newState'] = DealState(data['newState'])

#        print "dealStateCB: ", self, str(data)
        with self.dealCondition:
            self.notifications.append(data)
            self.dealCondition.notifyAll()

    @staticmethod
    def formatArg(arg, maxArgLen=80):
        """ Format an argument to an API call for display """
        filler = ' ... '
        endLength = (maxArgLen - len(filler)) / 2
        arg = str(arg).replace('\n', '\\n')
        if len(arg) > maxArgLen:
            return arg[:endLength] + filler + arg[-endLength:]
        return arg

    def checkedCallImpl(self, function, *args):
        name = function.__name__

        import api_call_collector
        with api_call_collector.record_call(name):

            # Auto convert objects into strings
            args = self.convertArgs(args)

            # Invoke the real API function
            retval = function(*args)

            # Process the return value(s)

            if name == 'SW_DealGetDealState':
                retval[1] = DealState(retval[1])

            if type(retval) != list:
                if type(retval) != int or (name in self.NoOutputParamFunctions and retval >= 0):
                    # A function that returns a string/None directly, or that returns a number (that succeeded)
                    return_code, return_values = 0, retval
                    retstr = '0, %s' % str(retval)
                else:
                    # A function that returns an error code
                    return_code, return_values = retval, None
                    retstr = ERRCODE_2_STR.get(retval, str(retval))
            else:
                return_code, return_values = retval[0], retval[1:]

            # In verbose mode describe what happened
            if self.verbose and not getattr(self, 'disable_verbose_calls', False):
                if type(retval) == list:
                    retstr = ', '.join(map(self.formatArg, [ERRCODE_2_STR.get(retval[0], str(retval[0])), retval[1:]]))
                if name != "SW_Poll":
                    logger.debug('%s.%s( %s ) returned  %s', self.userName, name, ', '.join(map(self.formatArg, args)), retstr)
                    sys.stdout.flush()

            # If an error code was returned, raise an exception
            if return_code != 0:
                if not self.verboseExceptions and type(args) != str:
                    args = map(self.formatArg, args)
                raise APIError(name, [self.formatArg(arg) for arg in args], return_code, return_values, self.GetLastErrorSpecificsEx(), self)

            # Return the results
            if type(return_values) == list and len(return_values) == 1:
                return return_values[0]
            return return_values

    def popNotifications(self, maxtime, timeout, justOne=False):
        """ Generator function to poll for notifications and return a popped notification from a given session. """
        if len(self.notifications) == 0 and maxtime is not None:
            if APISession.async:
                prev_len = 0
                t0 = time()
                # try to get further notifications for (maxtime)ms
                # waiting at most (timeout)ms for each next notification
                # (or remaining part of (maxtime)ms, whichever is less)
                while True:
                    self.dealCondition.acquire()
                    if maxtime > -1:
                        dt = float(maxtime) / 1000 - (time() - t0)  # remaining maxtime
                        if dt < 0:
                            # no time left - don't try processing any further notifications
                            break
                        if timeout > -1:
                            # timeout not -1 - limit time for each notification
                            dt = min(dt, float(timeout) / 1000)
                        self.dealCondition.wait(dt)
                    else:
                        # no timeouts
                        self.dealCondition.wait()
                    new_len = len(self.notifications)
                    self.dealCondition.release()
                    if new_len > prev_len:
                        if justOne:
                            # this argument is supported only by async mode
                            break
                        prev_len = new_len
                    else:
                        break

            else:
                self.Poll(maxtime, timeout)

        def hasAny():
            self.dealCondition.acquire()
            return len(self.notifications)
        while hasAny():
            cur = self.notifications.popleft()
            self.dealCondition.release()
            if self.verbose:
                logger.debug('notification for %s %s', self.userName, str(cur))
            yield cur
        self.dealCondition.release()

    def _pushNotifications(self, sequence):
        with self.dealCondition:
            self.notifications.extendleft(sequence)
            self.dealCondition.notifyAll()

    def clearNotifications(self):
        with self.dealCondition:
            self.notifications.clear()

    ### overloaded API calls
    def LoginOnBehalf(self, *args):
        return self.Login_wrapper(swig_pyapi.SW_LoginOnBehalf, *args)

    def Login(self, *args):
        return self.Login_wrapper(swig_pyapi.SW_Login, *args)

    def SetCallbackMode(self, mode):
        APISession.async = mode
        return self.checkedCall(swig_pyapi.SW_SetCallbackMode, mode)

    def Login_wrapper(self, sw_login_func, *args):
        # Login handle
        self.lh.value = retval = self.checkedCall(sw_login_func, self.sh, *args)

        # After a successful call to SW_Login, collect the login handle
        # and other useful information
        self.RegisterDealNotifyExCallback(self.dealStateCB)

        self.post_login(args[0])

        if self.singleSided:
            self.Logout()

        return retval

    def Logout(self, *args):
        if self.lh.value is None:
            # already logged out
            return

        retval = self.checkedCall(swig_pyapi.SW_Logout, self.lh, *args)

        try:
            self.RegisterDealNotifyExCallback(None)
        except APIError as e:
            if re.match('SWERR_InvalidHandle: "(The handle [0-9]+ passed to the function was invalid)?"', str(e)):
                print "Ignored APIError: {e}".format(e=e)
            else:
                raise

        self.lh.value = None
        self.post_logout()

        return retval

    def Disconnect(self, *args):
        self.checkedCall(swig_pyapi.SW_Poll, 60000, 0)

        retval = self.checkedCall(swig_pyapi.SW_Disconnect, self.sh, *args)

        with APISession._lock:
            del APISession.sessions[self.sh.value]

        return retval

    def __init__(self, verbose=False, singleSided=False, iniFile=None):
        # Last error in session state callback
        self.session_errors = []
        self.sessionLock = Lock()
        self.singleSided = singleSided
        self.sh = SessionHandle()
        self.lh = LoginHandle()
        self.userId = ''
        self.userName = ''
        self.verbose = verbose
        self.verboseExceptions = verbose
        self.notifications = deque()
        self.logged_in = False

        if not APISession.api_is_initialised and iniFile is not None:
            self.Initialise(iniFile, 0)
            APISession.api_is_initialised = True

        APISession.api_session_count += 1
        if APISession.api_session_count == 1:
            self.RegisterSessionStateCallback(APISession.sessionStateCBdispatcher)

        self.dealCondition = Condition()

    def Connect(self, *args):
        self.sh.value = self.checkedCall(swig_pyapi.SW_Connect, *args)
        with APISession._lock:
            APISession.sessions[self.sh.value] = self

    def __del__(self):
        APISession.api_session_count -= 1
        if APISession.api_session_count == 0:
            self.RegisterSessionStateCallback(None)

    def __str__(self):
        return self.userId

    def __repr__(self):
        items = [(self.__class__.__name__,),
                 ('user', self.userId)]
        if hasattr(self, 'bic') and self.bic:
            items += [('le', self.bic)]
        return '<%s>' % (' '.join('='.join(i) for i in items))
