"""
base lib for all auto tests

# TODO List:
Q: Document when users get logged in! cos im not sure
"""
import sys
import os
import csv
import datetime
import random
import swig_pyapi
import unittest
import types
import re
import tempfile
from pyapi.util import PyAPITestProgram, PyAPITestCase, PyAPIError, session_mgr
from pyapi.session import ERRCODE_2_STR, APIError, DealState
from pyapi.swxml import GetPaymentXml, ImportFragmentUnder, EvalXPath, Parse, SetNovationFee, ReverseDeal, GetValue, GetAttribute, NodeDoesNotExist, GetValues
from pyapi.test.api.reporting.reporting_base import Venue
from test_common import gen_curried_tests
from pyapi.mwxml.mwadditionalPayment import additionalPayment
from pyapi.mwxml.mwReportingStatusQuery import ReportingStatusQuery, deals
from auto_logger import OutputRedirector, AutoLogger, fnInfo
from auto_csv import writeToCSV, str2bool
from auto_CompareRegReportCSVs import setupDefaultArgs, startComparison
from auto_db import DBConnection
from auto_xml import performXMLComparison, compareXMLError
import time


class AutoAssertionError(AssertionError):
    def __init__(self, a, b, msg):
        bInfo = ' and {0}'.format(b) if (b is not None) else ''
        super(AutoAssertionError, self).__init__("Assertion failed: {0}{1} - {2}".format(a, bInfo, msg))


@fnInfo()
def assertEqual(a, b, msg='Are not equal'):
    if not(a == b):
        raise AutoAssertionError(a, b, msg)
    return True


@fnInfo()
def assertNotEqual(a, b, msg='Are equal'):
    if a == b:
        raise AutoAssertionError(a, b, msg)
    return True

@fnInfo()
def assertKeyExists(dict_, key, msg='exists in dict'):
    if key not in dict_:
        raise AutoAssertionError(dict_.keys(), key, msg)
    return True

@fnInfo()
def assertIsNotNone(a, msg='Is None'):
    if a is None:
        raise AutoAssertionError(a, None, msg)
    return True


@fnInfo()
def assertTrue(a, msg='Is not True'):
    return assertEqual(a, True, msg)


@fnInfo()
def assertFileExists(filePath):
    return assertEqual(os.path.isfile(filePath), True)


@fnInfo()
def assertDirExists(dirPath):
    return assertEqual(os.path.exists(dirPath), True)


def delayFor(delay):
    time.sleep(delay)

from auto_permissions import PermissionFns
from auto_community import CommunityFns

class AutoPythonTestProgram(PyAPITestProgram):
    """Replacement for default TestProgram with additional functionality.
    - stdout is redirected to log file
    """
    def runTests(self, *args, **kwargs):
        with OutputRedirector():
            self.testRunner = unittest.TextTestRunner(sys.stdout,
                                                          verbosity=2,
                                                          failfast=self.failfast,
                                                          buffer=self.buffer)
            super(AutoPythonTestProgram, self).runTests()

runAutoTest = AutoPythonTestProgram


@fnInfo()
def waitForFilter(self, criteria, saved, n):
    """ Filter messages to keep reporting info notifications """
    keep, discarded = [], []
    for i in saved:
        if i['dealId'] != n['dealId'] or i['newState'] == swig_pyapi.SWDS_ReportInfo:
            keep.append(i)
        else:
            discarded.append(i)
    return keep, discarded


@fnInfo()
def checkedCallImpl(self, function, *args):
    name = function.__name__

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
            retstr = '0, {}'.format(str(retval))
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
        print '{userName}.{fnName}({fnArgs}) returned {ret}'.format(userName=self.userName,
                                                                       fnName=name,
                                                                       fnArgs=', '.join(map(self.formatArg, args)),
                                                                       ret=retstr)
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


class AutoTestCase(PyAPITestCase):
    """
    """
    @classmethod
    @fnInfo()
    def setUpClass(cls):
        """
        setup required items during class instantiation
        """
        # setup global(root) logger
        cls.log = AutoLogger().getAutoLogger()
        cls.log.debug('calling: AutoTestCase.setUpClass')

        # configure paths
        cls.basePath = os.getenv('AUTOPYTHON_TEST_BASEPATH')
        cls.log.debug('Base Path = {0}'.format(cls.basePath))
        assertDirExists(cls.basePath)

        cls.tradeDataPath = os.path.join(cls.basePath, 'TradeData')

        # load API return codes from file
        cls.setupAPIReturnCodes()

        cls.reportingFns = ReportingFns()

        # prepare community info
        cls.communityFns = CommunityFns(cls)
        cls.community = cls.communityFns.community
        cls.community_prefix = cls.communityFns.community_prefix

        # set permissions
        cls.permissionFns = PermissionFns(cls)
        if getattr(cls, 'permissionFiles', None):
            delay = getattr(cls, 'permissionDelay', None)
            cls.permissionFns.setupPermissions(cls.permissionFiles, delay)

        cls._tempdirs = set()
        cls._tempfiles = set()

    @classmethod
    @fnInfo()
    def setupAPIReturnCodes(cls):
        """
        Adds contents of API_ErrorCodes.csv as attributes to the test class
        """
        expectedResultFile = os.path.join(cls.basePath, 'SupportFiles', 'ErrorCodes', 'API_ErrorCodes.csv')
        for line in csv.DictReader(open(expectedResultFile)):
            setattr(cls, '%{0}%'.format(line['Key']), line['Code:Message'])

    @fnInfo()
    def setupUsers(self):
        """
        Iterates through attribute 'users' to set up user sessions.
        """
        if getattr(self, 'users', None):
            if callable(self.users):
                self._usernames = self.users().copy()
            else:
                self._usernames = self.users.copy()
            self.users = {}
            super(AutoTestCase, self).setUp()
            for name in self.users.keys():
                user = self.__dict__[name]
                user.verbose = True
                user.waitForFilter = types.MethodType(waitForFilter, user)
                user.checkedCallImpl = types.MethodType(checkedCallImpl, user)
                if not user.singleSided:
                    user.SetCapability(swig_pyapi.SW_CAP_REPORTINFO_NOTIFICATIONS, 1)
                    user.SetCapability(swig_pyapi.SW_CAP_INCLUDE_REPORTING_INFO_SWML, 1)

    @fnInfo()
    def setUp(self):
        """
        Called at start of each test.
        - Logs details of current test.
        - Includes support classes by composition for access via script.
        - Sets up required details relating to community.
        """
        self.log.info('TEST DETAILS: {test}'.format(test=self))

        # include classes by composition
        self.dealFns = DealFns()
        self.matchingFns = MatchingFns()
        self.novationFns = NovationFns()
        self.msoFns = MSOFns()
        self.processFns = ProcessFns(self)

        self.testFailures = []

        # Setup community
        self.setupUsers()

    @fnInfo()
    def processTestFailures(self):
        if self.permissionFns.permissionErrors:
            self.testFailures.append(self.permissionFns.permissionErrors)

        if self.msoFns.msoXMLComparisonFailures:
            self.testFailures.append(self.msoFns.msoXMLComparisonFailures)

        if self.msoFns.msoBadReportFailures:
            self.testFailures.append(self.msoFns.msoBadReportFailures)

        if self.reportingFns.reportCSVComparisonFailures:
            self.testFailures.append(self.reportingFns.reportCSVComparisonFailures)

        if self.reportingFns.msoBadReportFailures:
            self.testFailures.append(self.reportingFns.msoBadReportFailures)

        if self.processFns.unsupportedFunctions:
            self.testFailures.append(self.processFns.unsupportedFunctions)

        if self.testFailures:
            self.fail(self.testFailures)

    @fnInfo()
    def tearDown(self):
        self.processTestFailures()
        session_mgr.clear()
        os.environ['AUTOPYTHON_TEST_COMMUNITY'] = ''


class ExpectedResultManager(object):
    @fnInfo()
    def __init__(self, expectedResult=None, return_code=None, return_code_str=None, specifics=None):
        self._expectedResult = expectedResult
        if self.validExpectedResult():
            # Split expected Result out into code and str
            self._return_code = int(expectedResult.split(':')[0])
            self._return_code_str = return_code_str
            self._specifics = expectedResult.split(':')[1]
        else:
            # Else use supplied values
            self._return_code = return_code
            self._return_code_str = return_code_str
            self._specifics = specifics

    @fnInfo()
    def validExpectedResult(self):
        """
        Checks if a valid format string has been supplied as the Expected Result
        """
        if self._expectedResult and ':' in self._expectedResult:
            return True
        return False

    def __enter__(self):
        return self

    @fnInfo()
    def __exit__(self, exc_type, exc_val, exc_tb):
        if exc_type is None:
            if self._return_code is swig_pyapi.SWERR_Success:
                return True
            else:
                raise AssertionError("APIError {0} not raised.".format(ERRCODE_2_STR.get(self._return_code, '')))
        elif exc_type != APIError:
            return False

        self.e = self.exception = exc_val

        match = True
        if self._return_code:
            match = match and exc_val.return_code == self._return_code
        if self._return_code_str:
            match = match and self._return_code_str in exc_val.return_code_str
        if self._specifics:
            match = match and re.search(self._specifics, exc_val.specifics)
        return match


class ProcessFns(object):
    """
    Process sheet related functions exist in this class.
    """
    NonAPIParameter = None

    @fnInfo()
    def __init__(self, parent):
        self.log = AutoLogger().getAutoLogger()
        self.parent = parent
        self.unsupportedFunctions = []

    @fnInfo()
    def _getUserAPIFilesTempDir(self, clientVersion, rig, userName):
        return os.path.join(tempfile.gettempdir(),
                            'MarkitWire',
                            'SwapsWireAPI_{0}'.format(clientVersion),
                            '{0}'.format(rig),
                            '{0}'.format(userName))

    @fnInfo()
    def _getRigInfo(self, rigName, infoType):
        rigList = {'testvip01':
                       {'apiFilesDir': 'T_H_Rig_1',},
                   'testvip02':
                       {'apiFilesDir': 'T_H_Rig_2',},
                   'testvip03':
                       {'apiFilesDir': 'T_H_Rig_3',},
                   'testvip04':
                       {'apiFilesDir': 'T_H_Rig_4',},
                   'testvip05':
                       {'apiFilesDir': 'T_H_Rig_5',},
                   'testvip06':
                       {'apiFilesDir': 'T_H_Rig_6',},
                   }
        return rigList[rigName.split('.')[0]][infoType]

    @fnInfo()
    def convertFuncParams(self, func_params):
        """
        given a string in format arg1^val1,arg2^val2,arg3^val3 this func will convert it to a dict of format:
        {arg1: val1, arg2: val2, arg3: val3}
        """
        d = dict()
        items = func_params.split(',')
        pairs = [item.split('^', 1) for item in items]
        for k, v in pairs:
            #TODO: covert $Param values
            d[k] = v
        return d

    @fnInfo()
    def printProcessSheet(self, contents):
        """
        Outputs 'contents' to debug log as an INF message.
        """
        self.log.info(contents)

    @fnInfo()
    def setProcessLineSize(self, line, itemCount=5):
        """
        returns the line modified to include the number of items specified by ItemCount
        """
        line += [''] * (itemCount - len(line))
        return line

    @fnInfo()
    def processNonFuncSpec(self, nonFuncSpecs):
        """
        # TODO: Implement nonFuncSpec code
        """
        return True

    @fnInfo()
    def executeProcessSheet(self):
        """
        Executes each line in a process sheet.
        - Verifies file exists
        - Outputs process sheet contents to debug log.
        - For lines starting with 'Comment' logs as an INF message in debug log.
        - For lines starting with 'Action'
        -- Converts parameters to keyword dictionary to be passed into required function.
        -- Verifies required function has been implemented.
        -- Calls required function with converted parameters.
        """
        basePath = os.path.join(os.environ['AUTOPYTHON_TEST_BASEPATH'], 'TestProcesses')
        processSheet = os.path.join(basePath, os.environ['AUTOPYTHON_TEST_TESTPROCESS'])
        self.log.info('Executing process sheet file: {0}'.format(processSheet))
        assertFileExists(processSheet)
        contents = list(csv.reader(open(processSheet, 'rb'), delimiter='\t'))
        self.printProcessSheet(contents)
        for line in contents:
            commandType, functionReturn, functionName, functionArgs, nonFuncSpec = self.setProcessLineSize(line)

            if commandType == 'Comment':
                self.log.info(line)
            if commandType == 'Action':
                if nonFuncSpec:
                    if not self.processNonFuncSpec(nonFuncSpec):
                        continue
                functionArgs = self.convertFuncParams(functionArgs)
                try:
                    functionReturn = getattr(self, functionName)(**functionArgs)
                except AttributeError as e:
                    failMsg = '{0} has not been fully implemented yet!'.format(functionName)
                    self.log.error(failMsg)
                    self.unsupportedFunctions.append(failMsg)

    # Community Section
    @fnInfo()
    def ExternalCommunitySetup(self, Filename=None):
        os.environ['AUTOPYTHON_TEST_COMMUNITY'] = ''
        setattr(self.parent.communityFns, 'communityFile', Filename)
        self.parent.communityFns.setupUserMap()

    @fnInfo()
    def ReInitialiseUserMappings(self, User=None):
        self.parent.communityFns.setupUserMap(loadCommunity=False)

    @fnInfo()
    def SetCommunityPrefix(self, Prefix=None):
        if Prefix:
            self.parent.communityFns.setupAutoCommunityId(Prefix)
            self.parent.community_prefix = self.parent.auto_community_id = Prefix

    @fnInfo()
    def GetCommunityPrefixFromUsername(self, User):
        return self.parent.auto_community_id

    @fnInfo()
    def AddClearingHouseCommunity(self, Filename):
        """
        filename is a csv. ideally clearing data should be loaded with standard community file
        """
        pass

    @fnInfo()
    def GetLEDetailsFromLECommunityCode(self, LE=None, LEDetails=None):
        if 'LEBIC' in LEDetails:
            self.parent.communityFns.GetLEBICFromLECommunityCode(LE)
        if 'LEName' in LEDetails:
            self.parent.communityFns.GetLENameFromLECommunityCode(LE)
        if 'Namespace' in LEDetails:
            self.parent.communityFns.GetNamespaceFromLECommunityCode(LE)

    @fnInfo()
    def GetUserDetailsFromUserCommunityCode(self, User=None, UserDetails=None):
        if 'LongUserName' in UserDetails:
            return self.parent.communityFns.GetLongUserNameFromUserCommunityCode(User)
        if 'LongPartName' in UserDetails:
            return self.parent.communityFns.GetLongPartNameFromUserCommunityCode(User)
        if 'Book' in UserDetails:
            # FIXME: Should really perform an API call to get list of Books
            return self.parent.communityFns.GetPropertyFromCommunityCode(User, 'Book')

    @fnInfo()
    def SetUserUseTunnel(self, User=None, UseAppType=None):
        self.parent.communityFns.SetPropertyForCommunityCode(User, 'UserUseTunnel', True)

    @fnInfo()
    def SetUserAppType(self, User=None, AppType=None):
        self.parent.communityFns.SetPropertyForCommunityCode(User, 'AppType', AppType)

    @fnInfo()
    def CheckUserType(self, UserInfo=None):
        # CheckUserType	UserInfo^Sender=UT_DealerGUI
        User = UserInfo.split('=')[0]
        UserType = UserInfo.split('=')[1]
        if self.parent.communityFns.GetPropertyForCommunityCode(User, 'UserType') == UserType:
            return True
        return False

    @fnInfo()
    def CheckAppType(self, User, AppType):
        if self.parent.communityFns.GetPropertyForCommunityCode(User, 'AppType') == AppType:
            return True
        return False

    # Permission Section
    @fnInfo()
    def ExecutePermissionFile(self, RunPermFile=None, ConvertPermFile=None, PermLogOutput=None):
        self.parent.permissionFns.setupPermissions(RunPermFile, 30)

    @fnInfo()
    def GrantPermission(self, User=None, Permission=None):
        User = getattr(self.parent, User)
        self.parent.permissionFns.GrantPermissions(User.UserName, Permission)

    @fnInfo()
    def RevokePermission(self, User=None, Permission=None):
        User = getattr(self.parent, User)
        self.parent.permissionFns.RevokePermissions(User.UserName, Permission)

    # Connection Section
    @fnInfo()
    def Connect(self, User=None, host=os.environ['SW_UNIT_TEST_HOST'], timeout=240):
        user = getattr(self.parent, User)
        user.timeout = timeout
        return user.Connect(host, timeout, None)

    @fnInfo()
    def Disconnect(self, User=None):
        user = getattr(self.parent, User)
        return user.Disconnect()

    @fnInfo()
    def Login(self, User=None, Password=None):
        ## TODO: Maintain user sessions to they can be auto logged out if error happens?
        user = getattr(self.parent, User)
        self.host = os.environ['SW_UNIT_TEST_HOST']
        self.Connect(User)
        user.Login(user.UserName, user.UserName)
        user.SetCapability(swig_pyapi.SW_CAP_REPORTINFO_NOTIFICATIONS, 1)
        user.SetCapability(swig_pyapi.SW_CAP_INCLUDE_REPORTING_INFO_SWML, 1)
        user.SetCallbackMode(swig_pyapi.SWCM_Asynchronous)
        user.clientVersion = user.GetLibraryVersionEx().replace('SW_', '')
        user.apiFilesDir = self._getUserAPIFilesTempDir(clientVersion=user.clientVersion,
                                                        rig=self._getRigInfo(self.host.split(':')[0], 'apiFilesDir'),
                                                        userName=user.UserName)
        assertDirExists(user.apiFilesDir)

    @fnInfo()
    def Logout(self, User=None):
        user = getattr(self.parent, User)
        return user.Logout()

    @fnInfo()
    def CloseProgram(self, User=None):
        self.Logout(User)
        self.Disconnect(User)

    # Deal Section
    @fnInfo()
    def UniAmend(self, User=None, DealId=None, DVH=None, ContractVersion=-1, PrivateVersion=-1, Side=-1,
                 DSUpdateXML=None, AddDataString=None, AddDataFile=None, ExpectedResult='%APICODE0%', CallAPI=None,
                 Search=NonAPIParameter, Check=NonAPIParameter, ExpectedPopupText=NonAPIParameter,
                 CheckField=NonAPIParameter, CheckFieldFile=NonAPIParameter):
        user = getattr(self.parent, User)
        #TODO: Incomplete implementation.
        if not DVH:
            assertIsNotNone(DealId, msg='If DVH is not supplied then DealId must be supplied.')
            DVH = user.DealGetVersionHandle(DealId, ContractVersion, PrivateVersion, Side)
        with ExpectedResultManager(expectedResult=getattr(self.parent, ExpectedResult)):
            user.DealUpdate(DVH, DSUpdateXML)

    # Reporting Section
    @fnInfo()
    def CheckReportingHistory(self, User=None, Search=None, Check=None, CheckReportingHistory='',
                              ExpectedPopupText=None, ContractVersion=None, PrivateVersion=None, DealId=None,
                              queryXML=None, Export=None, Baseline=None, ChooseReport=None, ReportNotifications=None,
                              NotificationBaseline=None, ExpectError=None):
        pass

    @fnInfo()
    def GetReportingData(self, User=None, DealId=None, Item=None, Search=None, SWDML=None):
        pass

    @fnInfo()
    def ResetReportingPermissions(self, LEName=None, Regime=None):
        pass

    @fnInfo()
    def DealSetReportingStatus(self, User=None, DealId=None, FromLE=None, ToLE=None, SetReportingXML=None):
        pass

    @fnInfo()
    def GetGatewayStatus(self, Gateway=None):
        pass

    @fnInfo()
    def MSOCheckForLatestStatus(self, DealId=None, Status=None, ExpectedResult=None, ContractVersion=None):
        pass

    @fnInfo()
    def MSOGetXML(self, DealId=None, ContractVersion=None, Status=None, Regime=None, ReportType=None,
                  TransactionMode=None, ReportParty=None, AddQueryString=None):
        pass

    @fnInfo()
    def MSOCheckXML(self, DealId=None, ContractVersion=None, Status=None, Regime=None, ReportType=None, Xpath=None,
                    ExpectedResult=None, ReportParty=None, AddQueryString=None):
        pass

    @fnInfo()
    def CompareReportingXML(self, ReportingXMLFile=None, ExpectedResultFile=None):
        pass

    @fnInfo()
    def CheckInBoundQueueStatus(self, AssetClass=None, Regime=None):
        pass


class MatchingFns(object):
    @fnInfo()
    def __init__(self):
        self.log = AutoLogger().getAutoLogger()

    @fnInfo()
    def ReverseDealReceiverPayer(self, deal):
        return ReverseDeal(deal, (('receiverPartyReference', 'payerPartyReference'),))

    @fnInfo()
    def ReverseDealBuyerSeller(self, deal):
        return ReverseDeal(deal, (('sellerPartyReference', 'buyerPartyReference'),))

    @fnInfo()
    def ReverseCalcAgent(self, deal):
        return ReverseDeal(deal, (('calculationAgentPartyReference', None),))

    @fnInfo()
    def _generateNotional(self):
        return str(int(time.strftime('%Y%j%H%M%S')) - 2010000000000) + '.' + str(int(time.time() * 100) % 100)

    @fnInfo()
    def _updateNotional(self, swdml, notional):
        swdml = Parse(swdml)
        product = GetValue(swdml, 'swProductType')
        if product == 'CDS Index' or product == 'CDS Matrix':
            xpath = '//fpml:protectionTerms/fpml:calculationAmount/fpml:amount'
        else:
            raise ValueError('unhandled product type: {0}'.format(product))

        for node in EvalXPath(swdml, xpath):
            node.text = unicode(notional)
        return swdml

    @fnInfo()
    def _updateNotionalAndSwitchDir(self, swdml, notional):
        swdml = self._updateNotional(swdml, notional)
        swdml = self.ReverseDealReceiverPayer(swdml)
        swdml = self.ReverseDealBuyerSeller(swdml)
        swdml = self.ReverseCalcAgent(swdml)
        return swdml

    @fnInfo()
    def getMatchResult(self, deal_a_info, deal_b_info):
        """
        return tuple of surviving and withdrawn deal ids
        """
        deal = {}
        withdrawn = {}
        ignore, ignore, deal_a = (deal_a_info)
        ignore, ignore, deal_b = (deal_b_info)
        for who, role, candidate in (deal_a_info), (deal_b_info):
            n = who.waitFor({'dealId': set((deal_a['dealId'], deal_b['dealId'])), 'contractState': 'New-Match',
                             'newState': swig_pyapi.SWDS_DealUpdated, 'newStateStr': 'Released'})
            deal['dealId'] = n['dealId']
            deal['majorVer'] = n['majorVer']
            deal[role] = n['dvh']
            if deal['dealId'] != candidate['dealId']:
                withdrawn['dealId'] = candidate['dealId']
        self.log.debug('survivor: {0}'.format(deal['dealId']))
        self.log.debug('loser: {0}'.format(withdrawn['dealId']))
        return deal['dealId'], withdrawn['dealId']

    @fnInfo()
    def checkMatch(self, who, deal, withdrawn):
        """
        perform some checks on surviving and withdrawn deals
        """
        survivingChecks = (('//swml:swPrivateData/swml:swPrivateBookingState', 'Released'),
                           ('//swml:swHeader/swml:swTradeStatus', 'New-Match'),
                           ('//swml:swHeader/swml:swTradeVersionId', '1'),
                           ('//swml:swHeader/swml:swReplacedTradeId', str(withdrawn['dealId'])),)
        withdrawnChecks = (('//swml:swPrivateData/swml:swPrivateBookingState', 'Withdrawn'),
                           ('//swml:swHeader/swml:swTradeStatus', 'New-Match'),
                           ('//swml:swHeader/swml:swTradeVersionId', '1'),)

        for user in who:
            for adeal in (deal, withdrawn):
                adeal['dvh'] = user.DealGetVersionHandle(adeal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
                swml = user.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, adeal['dvh'])
                xmlChecks = survivingChecks if adeal['dealId'] == deal['dealId'] else withdrawnChecks
                for xpath, expected in xmlChecks:
                    assertEqual(GetValue(swml, xpath), expected)


class DealFns(object):
    @fnInfo()
    def GetLatestDVH(self, session, dealId, major=swig_pyapi.SWS_LATESTVERSION):
        return session.DealGetVersionHandle(dealId, major,
                                            swig_pyapi.SWS_LATESTVERSION,
                                            swig_pyapi.SWS_MYSIDE)

    @fnInfo()
    def WaitForDoneThenRelease(self, session, dealId):
        """Wait for a 'Done' notification, then release deal"""
        dvh = session.waitFor({'dealId': dealId, 'newState': swig_pyapi.SWDS_AffirmedDeal})['dvh']
        return session.DealRelease(dvh, session.pd)


class payment(additionalPayment):
    root = 'payment'


class NovationFns(object):
    @fnInfo()
    def __init__(self):
        self.log = AutoLogger().getAutoLogger()
        self.swdmlVersion = swig_pyapi.SWDML_4_2

    @staticmethod
    def FindOrAddPartiesToSwdml(swdml, partyLE, partyName=None, hash=''):
        existing = EvalXPath(swdml, "//fpml:party[fpml:partyId='{0}']/@id".format(partyLE))
        if existing:
            return hash + existing[0]

        if partyName is None:
            partyName = partyLE
        parties = EvalXPath(swdml, "//fpml:party/@id")
        print parties

        assert len(parties) < 26
        newPartyId = 'party' + chr(65 + len(parties))
        print newPartyId
        assert not newPartyId in parties

        newPartyXML = '<party id=\"{0}\"><partyId>{1}</partyId><partyName>{2}</partyName></party>'.format(newPartyId,
                                                                                                          partyLE,
                                                                                                          partyName)
        print newPartyXML

        swdml = ImportFragmentUnder(swdml, "FpML", newPartyXML, namespace='fpml')
        return hash + newPartyId

    def addNovFee(self, swdml, addFee, feeXml, feeLEs):
            if not addFee:
                return swdml
            swdml = Parse(swdml)
            if feeLEs is not None:
                # Allow the LE used for the Fee to be overridden
                # FeeLEs must be [bicA, bicB] for payer and receiver of the fee
                self.FindOrAddPartiesToSwdml(swdml, feeLEs[0])
                self.FindOrAddPartiesToSwdml(swdml, feeLEs[1])
            if feeXml is None:
                feeXml = GetPaymentXml("Novation", payer="partyB", receiver="partyA", useHash=False)
                assertEqual(feeLEs is None, True)
            return SetNovationFee(swdml, feeXml)

    def fnArgsNovation(self, outgoing, submitOnly=False, addFee=False, feeXml=None, feeLEs=None, earlyAffirm=False,
                       remainingAffirmWithChanges=False):
        # forcing remaining to affirm with changes means incoming has to re-affirm to take to Done
        self.remainingAffirmWithChanges = remainingAffirmWithChanges

        def overrideFn(swdml):
            swdml = self.addNovFee(swdml, addFee=addFee, feeXml=feeXml, feeLEs=feeLEs)
            return swdml

        # We use hackConfSWDML to poke in the correct df info for incoming & remaining when affirming
        return {'override': overrideFn,
                'swdmlVersion': self.swdmlVersion,
                'submitOnly': submitOnly,
                'earlyAffirm': earlyAffirm, }

DF = Venue('DF', 'CFTC', 'DTCC SDR', 'DoddFrank')
ESMA = Venue('EMIR', 'ESMA', 'DTCC ETR', 'ESMA')
HKMA = Venue('HKMA', 'HKMA', 'DTCC HKTR', 'HKMA')
JFSA = Venue('JFSA', 'JFSA', 'JTR', 'JFSA')
ASIC = Venue('ASIC', 'ASIC', 'DTCC AUTR', 'ASIC')
MAS = Venue('MAS', 'MAS', 'MASTR', 'MAS')
CAN = Venue('CAN', 'CAN', 'DTCC CTR', 'CAN')

class ReportingFns(object):
    @fnInfo()
    def __init__(self):
        self.log = AutoLogger().getAutoLogger()
        self.reportDelay = 80
        self.reportingActualPath = os.path.join(r'\\lnp6fas001dv01-cifs2\robots\Logs', os.environ['COMPUTERNAME'], 'Reports')
        if not os.path.exists(self.reportingActualPath):
            os.makedirs(self.reportingActualPath)
        self.reportingBaselinePath = os.path.join(os.getenv('AUTOPYTHON_TEST_BASEPATH'), 'SupportFiles', 'Reports',
                                                  'Reporting_Baseline', '10.0')
        self.reportCSVComparisonFailures = []
        self.msoBadReportFailures = []

        #TODO: Tidy up xpaths
        self.swPrivateTradeEventReportingDetails = '//swml:swPrivateData/swml:swPrivateTradeEventReportingDetails'
        self.swPartyReportingRegimeInformation = '/swml:swPartyReportingRegimeInformation[swml:swJurisdiction="{regime}"]'
        self.swReportingSpecification = '/swml:swReportingSpecification'
        self.swReportingInstruction = '/swml:swReportingInstruction'
        self.swJurisdiction = '//swml:swTradeEventReportingDetails/swml:swReportingRegimeInformation[swml:swJurisdiction="{regime}"]/swml:swJurisdiction'
        self.swReportingCounterpartyReference = '//swml:swTradeEventReportingDetails/swml:swReportingRegimeInformation[swml:swJurisdiction="{regime}"]/swml:swReportingCounterpartyReference'
        self.swReportableLocation = '//swml:swTradeEventReportingDetails/swml:swReportingRegimeInformation[swml:swJurisdiction="{regime}"]/swml:swReportableLocations[swml:swPartyReference[@href="#{partyRef}"]]/swml:swReportableLocation'
        self.swObligatoryReporting = '//swml:swTradeEventReportingDetails/swml:swReportingRegimeInformation[swml:swJurisdiction="{regime}"]/swml:swObligatoryReporting'
        self.swRegulatoryReportable = '//swml:swPrivateData/swml:swPrivateTradeEventReportingDetails/swml:swPartyReportingRegimeInformation[swJurisdiction="{regime}"]/swml:swRegulatoryReportable'

        self.USIUTIPATH = '//swml:swTradeEventReportingDetails/swml:swReportingRegimeInformation[swml:swJurisdiction='
        self.PRIORBLOCKPATH = '//swml:swPartyReportingRegimeInformation[swml:swJurisdiction='
        self.NOVFEEPATH = '//swml:swNovationFeeTradeReportingDetails/swml:swReportingRegimeInformation'

        self.SW_USIDF = self.USIUTIPATH + '"DoddFrank"]/swml:swUniqueTransactionId/'
        self.SW_USIESMA = self.USIUTIPATH + '"ESMA"]/swml:swUniqueTransactionId/'
        self.SW_USICAN = self.USIUTIPATH + '"CAN"]/swml:swUniqueTransactionId/'
        self.swRelatedTradeId = '/swml:swRelatedTradeId[swml:swRelationshipType='
        self.SW_PRIORUSI = self.PRIORBLOCKPATH + '"DoddFrank"]' + self.swRelatedTradeId + '"PriorUSI"]/'
        self.SW_BLOCKUSI = self.PRIORBLOCKPATH + '"DoddFrank"]' + self.swRelatedTradeId + '"BlockUSI"]/'
        self.SW_PRIORUTI_ES = self.PRIORBLOCKPATH + '"ESMA"]' + self.swRelatedTradeId + '"PriorUTI"]/'
        self.SW_BLOCKUTI_ES = self.PRIORBLOCKPATH + '"ESMA"]' + self.swRelatedTradeId + '"BlockUTI"]/'
        self.SW_PRIORUTI_CN = self.PRIORBLOCKPATH + '"CAN"]' + self.swRelatedTradeId + '"PriorUTI"]/'
        self.SW_BLOCKUTI_CN = self.PRIORBLOCKPATH + '"CAN"]' + self.swRelatedTradeId + '"BlockUTI"]/'
        self.SW_USINOVFEE_DF = self.NOVFEEPATH + '[swml:swJurisdiction="DoddFrank"]/swml:swUniqueTransactionId/'
        self.SW_PRIORUSINOVFEE_ESMA = self.NOVFEEPATH + self.PRIORBLOCKPATH + '"DoddFrank"]' + self.swRelatedTradeId + \
            '"PriorUSI"]/'
        self.SW_BLOCKUSINOVFEE = self.NOVFEEPATH + self.PRIORBLOCKPATH + '"DoddFrank"]' + self.swRelatedTradeId + \
            '"BlockUSI"]/'

        self.USIVALUE = 'swTradeId'
        self.USINAMESPACE = 'swIssuer'

        self.TransactionTypeMap = {
            'TR': 'Trade', 'AM': 'Amend', 'IN': 'Increase', 'TE': 'Termination',
            'GC': 'Global Cancel', 'NO': 'Novation', 'NT': 'NovationTrade',
            'FN': 'FullNovation', 'PN': 'PartialNovation', 'PB': 'PrimeBrokered',
            'NF': 'NovationFee', 'EX': 'Exit', 'CORP': 'Corporate-Action',
            'CA': 'Cancel', 'EC': 'Exercise', 'BK': 'Backload'}
        self.TransactionModeMap = {'N': 'New', 'C': 'Cancel'}

        self.reportHistoryColumns = None

    @fnInfo()
    def getReportingInstructionByRegimeXPath(self, regime):
        xpath = '{0}{1}{2}{3}'.format(self.swPrivateTradeEventReportingDetails,
                                      self.swPartyReportingRegimeInformation,
                                      self.swReportingSpecification,
                                      self.swReportingInstruction)
        return xpath.format(regime=regime)

    @fnInfo()
    def getPartyIdFromBIC(self, xml, bic):
        return GetAttribute(xml, '//fpml:party[fpml:partyId = "{bic}"]'.format(bic=bic), 'id')

    @fnInfo()
    def assertJurisdiction(self, xml, regime, expected=True):
        xpath = self.swJurisdiction.format(regime=regime)
        self.log.debug(xpath)
        try:
            jurisdiction = GetValue(xml, xpath)
            assertEqual(jurisdiction, regime)
        except NodeDoesNotExist:
            if expected:
                raise
            else:
                self.log.debug('Supplied xpath does not exist in xml')
        except Exception:
            raise

    @fnInfo()
    def assertRCP(self, xml, bic, regime, expected=True):
        try:
            partyId = '#' + self.getPartyIdFromBIC(xml, bic)
            xpath = self.swReportingCounterpartyReference.format(regime=regime)
            self.log.debug(xpath)
            assertEqual(GetAttribute(xml, xpath, 'href'), partyId)
        except NodeDoesNotExist:
            if expected:
                raise
            else:
                self.log.debug('Supplied xpath does not exist in xml')
        except Exception:
            raise

    @fnInfo()
    def assertReportableLocation(self, xml, bic, regime, location=None):
        try:
            partyId = self.getPartyIdFromBIC(xml, bic)
            xpath = self.swReportableLocation.format(regime=regime, partyRef=partyId)
            self.log.debug(xpath)
            repLocation = GetValue(xml, xpath)
            assertEqual(repLocation, location)
        except NodeDoesNotExist:
            if location:
                raise
            else:
                self.log.debug('Supplied xpath does not exist in xml')
        except Exception:
            raise

    @fnInfo()
    def assertObligatoryReporting(self, xml, regime, obligatory):
        xpath = self.swObligatoryReporting.format(regime=regime)
        self.log.debug(xpath)
        assertEqual(GetValue(xml, xpath), obligatory)

    @fnInfo()
    def assertRegulatoryReportable(self, xml, regime, reportable):
        try:
            xpath = self.swRegulatoryReportable.format(regime=regime)
            self.log.debug(xpath)
            assertEqual(GetValue(xml, xpath), reportable)
        except NodeDoesNotExist:
            if reportable:
                raise
            else:
                self.log.debug('Supplied xpath does not exist in xml')
        except Exception:
            raise

    @fnInfo()
    def generateNamespace(self, bic):
        """
        returns Namespace based on current month and year
        simplified - just takes last 3 characters from bic
        """
        rigNum = set(range(1, 6))
        hostNum = str(random.choice(list(rigNum)))
        month = str(datetime.datetime.now().strftime('%m'))
        year = str(datetime.datetime.now().strftime('%y'))
        leType = bic[-3:].upper()
        leType = re.sub(r'[^A-Z0-9]', '0', leType)
        return '10{hostNum}{leType}{month}{year}'.format(hostNum=hostNum,
                                                         leType=leType,
                                                         month=month,
                                                         year=year)

    @fnInfo()
    def waitForReportInfoNotification(self, who, criteria, venue=None, reportType=None,
                                      reportStatus=['Completed', 'Warning', 'Repository Returned Error', 'Error'],
                                      assetClass=None, transType=None, transMode=None):
        """
        @param reportStatus: If no value is provided then default it to list of known states. This is so when
            Completed is expected but Warning is found then the test will not continue polling until it times out.
        """
        assertIsNotNone(venue)
        assertIsNotNone(reportType)

        try:
            who.GetMyUserInfo()
            _timeout = who.timeout
            who.timeout = 580
            criteria.update({'newState': swig_pyapi.SWDS_ReportInfo,
                             'newStateStr': ReportCSVFilter(venue, reportType,
                                                            reportStatus=reportStatus,
                                                            assetClass=assetClass,
                                                            transType=transType,
                                                            transMode=transMode)})
            who.waitFor(criteria, maxtime=who.timeout, timeout=who.timeout)
            who.timeout = _timeout
        except PyAPIError, e:
            self.log.error('waitForReportInfoNotification(): {0}'.format(e))
            pass

    @fnInfo()
    def delayForReports(self, delay=None):
        if delay is None:
            delay = self.reportDelay
        self.delayFor(delay)

    #TODO: Nicer display of reports
    @fnInfo()
    def showReports(self, reports):
        self.log.debug('--- Reports ---')
        for report in reports:
            self.log.debug('{0}'.format(report))
        self.log.debug('---------------')

    @fnInfo()
    def assertReports(self, who, dealId, expected, reportType=None, venue=None, leFilter=None, facets=None,
                      matchTradeId=False, skipNotifications=True, reportChecks=None, showReports=True,
                      reportStatus=None, checkMSOForErrors=True):
        """Ensure the DF reported state(s) of a deal matches the expected state(s)
        Also supports additional report data checks"""
        assertIsNotNone(reportType)
        assertIsNotNone(venue)
        lines = self.assertReportingState(who, dealId, expected, reportType, venue, leFilter, facets, matchTradeId,
                                          skipNotifications, reportStatus)
        if showReports:
            self.showReports(lines)
        if reportChecks:
            for key in reportChecks.keys():
                actual = map(lambda l: '{0}'.format(l[key]), lines)
                try:
                    assertEqual(actual, reportChecks[key])
                except AssertionError:
                    self.log.error('assertReports {0} failed for {1} on deal {2}' %
                                   (reportType, who.userName, dealId))
                    raise
        if checkMSOForErrors:
            # Whenever a report is checked automatically check MSO for Errors and Warning
            msoFns = MSOFns()
            msoFns.checkMSOForBadReports(dealId)
            if msoFns.msoBadReportFailures:
                self.msoBadReportFailures.append(msoFns.msoBadReportFailures)

        return lines

    @fnInfo()
    def getReportSequence(self, sequence):
        """Return the expected list of DF message types from a short mapping string"""
        return ['{0} {1}'.format(self.TransactionModeMap[str[0]], self.TransactionTypeMap[str[1:]])
                for str in sequence]

    @fnInfo()
    def assertReportingState(self, who, dealId, expected, reportType, venue, leFilter=None, facets=None,
                             matchTradeId=False, skipNotifications=True, reportStatus=None):
        """Ensure the reported state(s) of a deal matches the expected state(s)"""
        if self.reportHistoryColumns is None:
            self.reportHistoryColumns = self.getReportHistoryCols(who)
        lines = self.getReportHistory(who, dealId, venue, reportType, facets=facets, reportStatus=reportStatus)

        # lines is a list of dictionaries, where each dict is a report
        # Filter reports to those generated by a given user
        if leFilter is None:
            leFilter = (who.bic,)

        def lineFilter(line):
            if (facets is None and line['Facet'] != '') or (facets is not None and line['Facet'] not in facets):
                return False
            else:
                if line['InitiatorLE'] != '':
                    if line['InitiatorLE'] not in leFilter:
                        return False  # Voluntary report
                elif line['ReporterLE'] not in leFilter:
                    return False  # RCP report
            return not matchTradeId or line['TradeID'] == str(dealId)
        lines = filter(lineFilter, lines)
        actual = map(lambda l: '{0} {1}'.format(l['TransactionMode'], l['TransactionType']), lines)
        try:
            assertEqual(actual, self.getReportSequence(expected))
        except AssertionError:
            self.log.error('assertReportingState(): {0} failed for {1} on deal {2}'.format(reportType, who.userName,
                                                                                           dealId))
            raise

        if not skipNotifications:
            # Wait for the matching reporting status notifications for this event, and
            # verify that they return the same info to the user as the reporting status call
            notifications = []
            for l in lines:
                line = []
                while len(line) == 0:
                    n = who.waitFor({'dealId': long(l['TradeID']), 'majorVer': long(l['MajorVersion']),
                                     'minorVer': long(l['MinorVersion']), 'newState': swig_pyapi.SWDS_ReportInfo,
                                     'newStateStr': ReportCSVFilter(venue, reportType, facets, reportStatus)})
                    line = filter(lineFilter, [i for i in csv.DictReader([n['newStateStr']],
                                                                         self.reportHistoryColumns)])
                # Check that the notification data is correct
                notifications.extend(line)
            self.assertQueryMatchesNotifications(lines, notifications)
        return lines

    @fnInfo()
    def assertQueryMatchesNotifications(self, lines, notifications):
        # Notifications can arrive in any order, so sort before comparing
        def compare(left, right):
            for k in self.reportHistoryColumns:
                if cmp(left[k], right[k]):
                    return cmp(left[k], right[k])
            return 0
        if sorted(lines, compare) != sorted(notifications, compare):
            self.log.error(sorted(lines, compare))
            self.log.error(sorted(notifications, compare))
        assertEqual(sorted(lines, compare), sorted(notifications, compare))

    @fnInfo()
    def getReportHistoryCols(self, who):
        """Returns the reporting history columns"""
        return who.GetStaticData(swig_pyapi.SW_SD_CATEGORY_CSV_REPORTING_COLUMNS,
                                             swig_pyapi.SW_SD_TYPE_CSV_REPORTING_COLUMNS).split(',')

    @fnInfo()
    def getReportHistory(self, who, appId, venue, reportType, basic=False, facets=None, reportStatus=None, filter=True):
        """Return the reporting history of a deal"""
        if self.reportHistoryColumns is None:
            self.reportHistoryColumns = self.getReportHistoryCols(who)

        args = {"reportRegime": venue.regime, "regulator": venue.regulator}
        qXml = ReportingStatusQuery(deals(tradeId=appId), **args)
        hist = who.DealGetReportingStatus(qXml, 0)

        if basic:
            return hist
        hist = hist.split('\n')
        if filter:
            # additionally don't process blank lines
            lines = [l for l in hist if l != '' and l in ReportCSVFilter(venue, reportType, facets, reportStatus)]
        else:
            lines = hist

        return [l for l in csv.DictReader(lines, self.reportHistoryColumns)]

    @fnInfo()
    def compareReportingDetails(self, who, dealId, venue=None, baseline=None, checkMSOForErrors=True):
        """Ensure the reported detail(s) of a deal matches the expected detail(s)"""
        assertIsNotNone(venue)
        assertIsNotNone(baseline)

        #FIXME: Test Notification baselines
        outHeader = True

        baseline = os.path.join(self.reportingBaselinePath, baseline)
        assertFileExists(baseline)

        actual = os.path.join(self.reportingActualPath, '{0}_Actual.csv'.format(
            datetime.datetime.now().strftime("%d-%m-%Y_%H_%M_%S.%f")))

        # Get all reports
        if not isinstance(venue, list):
            venue = [venue]
        for singleVenue in venue:
            self.log.debug('getting report history at: {0}'.format(str(datetime.datetime.now())))
            lines = self.getReportHistory(who, dealId, singleVenue, 'All', filter=False)
            # Only write header first time
            writeToCSV(actual, header=self.reportHistoryColumns, outHeader=outHeader, data=lines, mode='ab+')
            outHeader = None

        #TODO: Refactor gateway code
        repGatewayStates = ReportingGateway().getGatewayStates()

        #TODO: Refactor compare code
        compareArgs = {'csv1': baseline,
                       'csv2': actual,
                       'logFile': '{0}_ComparisonOutput'.format(datetime.datetime.now().strftime("%d-%m-%Y_%H_%M_%S.%f"))}
        compareArgs.update(repGatewayStates)
        compareArgs = setupDefaultArgs(**compareArgs)
        self.log.info('Report Comparison output: {0}'.format(compareArgs.defaultLogFile))
        exitCode = startComparison(compareArgs)

        try:
            assertEqual(0, exitCode)
            self.log.info('Report Comparison passed.')
        except AssertionError, ae:
            msg = 'Report Comparison Failed with code: {0} for file: {1}'.format(str(exitCode),
                                                                                 compareArgs.resultFileHTML)
            self.log.error(msg)
            self.reportCSVComparisonFailures.append(msg)
        if checkMSOForErrors:
            msoFns = MSOFns()
            msoFns.checkMSOForBadReports(dealId)
            if msoFns.msoBadReportFailures:
                self.msoBadReportFailures.append(msoFns.msoBadReportFailures)


class ReportCSVFilter(set):
    """ Class to filter reports to only those we are interested in, namely:
        Those for the reporting venue we are testing """

    @fnInfo()
    def __init__(self, venue, reportType, facets=None, reportStatus=None, assetClass=None, repMsgType='',
                 transType=None, transMode=None):
        self.venue = venue
        self.reportType = reportType
        self.facets = facets
        self.reportStatus = reportStatus if isinstance(reportStatus, list) else [reportStatus]
        self.assetClass = assetClass
        self.repMsgType = repMsgType
        self.transType = transType
        self.transMode = transMode

    @fnInfo()
    def __contains__(self, value):
        matched = False
        # special case for HKMA. the venue.venue can be either 'HKMA DIRECT' or 'DTCC HKTR'
        # so we match on only the regime, regulator and reportType instead
        if self.venue.regime == "HKMA":
            match1 = ',{0},{1},'.format(self.venue.regime, self.venue.regulator)
            match2 = ',{0},'.format(self.reportType)
            matched = (match1 in value) and (match2 in value)
        elif self.transMode is not None:
            match = ',{0},{1},{2},{3},{4},{5},{6},{7},'.format(self.venue.regime, self.venue.regulator,
                                                               self.venue.venue, self.reportType, self.assetClass,
                                                               self.repMsgType, self.transType, self.transMode)
            matched = match in value
        else:
            match = ',{0},{1},{2},{3},'.format(self.venue.regime, self.venue.regulator, self.venue.venue,
                                               self.reportType)
            matched = match in value
        if not matched:
            return False  # Different regime, venue or report type
        if (self.facets and not any((',{0},'.format(facet)) in value for facet in self.facets)) or \
                (not self.facets and any((',{0},'.format(facet)) in value for facet in ['Beta', 'Gamma'])):
            return False
        if any((',{0},'.format(status)) in value for status in self.reportStatus):
            return True
        if self.venue.regime == 'ODRF' and self.venue.regulator == 'Credit' and any(str in value for str in (
                'Sent,', 'Completed,', ',Error,')):
            return True  # Credit GTR
        return False


class ReportingGateway():
    """
    class for querying reporting gateways
    """
                         #gatewayAlias      gatewayName
    RepGatewayMapping = {'ODRF_RATES':      'GTR_LINK_OWNER.GTR_LINK_QUEUE_OUT',
                         'ODRF_DF_EQ_HI':   'GTR_LINK_OWNER.GTR_EQ_LINK_QUEUE_OUT',
                         'DF_RATES_HI':     'GTR_LINK_OWNER.GTR_RT_DF_HI_QUEUE_OUT',
                         'DF_RATES_STD':    'GTR_LINK_OWNER.GTR_RT_DF_STD_QUEUE_OUT',
                         'DF_EQ_STD':       'GTR_LINK_OWNER.GTR_EQ_DF_STD_QUEUE_OUT',
                         'ODRF_DF_CR_HI':   'GTR_LINK_OWNER.GTR_CR_HI_QUEUE_OUT',
                         'DF_CR_STD':       'GTR_LINK_OWNER.GTR_CR_DF_STD_QUEUE_OUT'}

    sqlIsGatewayMigrated = "select \'Gateway Migrated\' from all_users where username = \'GTR_LINK_OWNER\'"
    sqlGetGatewayStatus = '''select decode(source, '{gatewayName}', '{gatewayAlias}', source) source, decode(
                             SCHEDULE_DISABLED, 'Y', 'False', 'True') DTCC_enabled from {gatewayTable} where 1=1 and
                             source in ('{gatewayName}')'''
    sqlGet2GatewayStatus = '''select decode(source, '{gatewayName}', '{gatewayAlias}', '{secGatewayName}',
                              '{secGatewayAlias}', source) source, decode(SCHEDULE_DISABLED, 'Y', 'False', 'True')
                              DTCC_enabled from {gatewayTable} where 1=1 and source in ('{gatewayName}',
                              '{secGatewayName}')'''

    @fnInfo()
    def __init__(self):
        self.log = AutoLogger().getAutoLogger()
        self.gatewayMigrated = self.isGatewayMigrated()
        self.gatewayStates = None
        if self.gatewayStates is None:
            self.gatewayStates = self.__returnGatewayStatus()

    @fnInfo()
    def returnGatewayTableName(self):
        return 'mgw_schedules' if self.gatewayMigrated else 'swapp_owner.gtr_gtw_mgw_schedules'

    @fnInfo()
    def isGatewayMigrated(self):
        """
        Returns True if gateway is deemed to have been migrated else False
        """
        with DBConnection() as db:
            db.cursor.execute(self.sqlIsGatewayMigrated)
            result = db.cursor.fetchall()
            self.log.info(result)
            try:
                if 'Gateway Migrated' in result[0]:
                    return True
            except IndexError:
                return False
            else:
                return False

    @fnInfo()
    def getGatewayStates(self, forceUpdate=False):
        """
        returns the current state of all known gateways.
        """
        if forceUpdate:
            self.gatewayStates = self.__returnGatewayStatus()
        return self.gatewayStates

    @fnInfo()
    def __getRepGatewayStatus(self, gateway, secGateway=None, show=True):
        """
        Query DB for gateway state
        """
        if not gateway in self.RepGatewayMapping:
            raise Exception('Unrecognised gateway: [{0}]'.format(str(gateway)))
        if secGateway is not None:
            if not secGateway in self.RepGatewayMapping:
                raise Exception('Unrecognised second gateway: [{0}]'.format(str(secGateway)))

        with DBConnection() as db:
            sql = self.sqlGetGatewayStatus.format(gatewayName=self.RepGatewayMapping[gateway],
                                                  gatewayAlias=gateway,
                                                  gatewayTable=self.returnGatewayTableName())
            if secGateway is not None:
                sql = self.sqlGet2GatewayStatus.format(gatewayName=self.RepGatewayMapping[gateway],
                                                       gatewayAlias=gateway,
                                                       secGatewayName=self.RepGatewayMapping[secGateway],
                                                       secGatewayAlias=secGateway,
                                                       gatewayTable=self.returnGatewayTableName())
            self.log.debug(sql)
            db.cursor.execute(sql)
            result = db.cursor.fetchall()
            if show:
                self.log.debug(result)
            return str2bool(result[0][1]) if secGateway is None else str2bool(result[0][1]) and str2bool(result[1][1])

    @fnInfo()
    def __returnGatewayStatus(self):
        """
        Returns a dictionary where each key corresponds to a gateway and the value is the current state
        """
        return {'ODRFRatesGateway':  str(self.__getRepGatewayStatus('ODRF_RATES')),
                'ODRFEquityGateway': str(self.__getRepGatewayStatus('ODRF_DF_EQ_HI')),
                'ODRFCreditGateway': str(self.__getRepGatewayStatus('ODRF_DF_CR_HI')),
                'DFRatesGateway':    str(self.__getRepGatewayStatus('DF_RATES_HI', 'DF_RATES_STD')),
                'DFEquityGateway':   str(self.__getRepGatewayStatus('ODRF_DF_EQ_HI', 'DF_EQ_STD')),
                'DFCreditGateway':   str(self.__getRepGatewayStatus('ODRF_DF_CR_HI', 'DF_CR_STD')),
                'JFSARatesGateway':  str(self.__getRepGatewayStatus('DF_RATES_HI', 'DF_RATES_STD')),
                'ESMARatesGateway':  str(self.__getRepGatewayStatus('DF_RATES_HI', 'DF_RATES_STD')), }


class MSOFns(object):
    """
    FIXME: This sql seems to bring back every error for different Reporting Venues (e.g. JTR, DTCC ETR).
    We may want to specify specific venues
    """
    sqlGetMSOReports_QueryByWorkflowStatus = """
        SELECT rownum,  rr.application_id ,rr.report_type,To_Char(SUBSTR(xmltype.getClobVal(rrld.detail_data),
        instr(xmltype.getClobVal(rrld.detail_data),'Error'), 800)) XML ,rr.report_to,rr.asset_class,rrl_ws.name
        ,rr.transaction_type FROM swapp_owner.report_requests rr, swapp_owner.report_request_log rrl,
        swapp_owner.report_request_log_details rrld, swref_owner.workflow_statuses ws,
        swref_owner.workflow_statuses rrl_ws WHERE rrl.rr_id = rr.id AND rr.current_ws_id = ws.id
         AND rrl.ws_id = rrl_ws.id
         AND rrl.id = rrld.rrl_id
         AND application_id IN ('{dealId}')
         AND rrl.ws_id IN (SELECT id FROM swref_owner.workflow_statuses WHERE name IN ('{status}'))
         ORDER BY rrl.created_date_time
        """

    sqlMSOXML_GetLength = """
        SELECT LENGTH(rrld.detail_data.getclobval())
        FROM swapp_owner.report_requests rr, swapp_owner.report_request_log rrl,
        swapp_owner.report_request_log_details rrld, swref_owner.workflow_statuses ws,
        swref_owner.workflow_statuses rrl_ws,SWAPP_OWNER.message_entity_versions msgentv
        WHERE rrl.rr_id = rr.id
        AND rr.current_ws_id = ws.id
        AND rrl.ws_id = rrl_ws.id
        AND rrl.id = rrld.rrl_id
        AND application_id IN ('{dealId}')
        AND msgentv.id=rr.mev_id
        AND msgentv.major_version_number={majorVersion}
        AND report_regime='{regime}'
        {onBehalfOf}
        {transactionMode}
        AND report_type='{reportType}'
        AND rrl.ws_id IN (SELECT id FROM swref_owner.workflow_statuses WHERE rrl_ws.name IN ('{status}'))
        AND rownum = 1"""

    sqlMSOXML_GetPart = """
        SELECT To_Char(SUBSTR(rrld.detail_data.getclobval(),{start},{end}))
        FROM swapp_owner.report_requests rr, swapp_owner.report_request_log rrl,
        swapp_owner.report_request_log_details rrld, swref_owner.workflow_statuses ws,
        swref_owner.workflow_statuses rrl_ws,SWAPP_OWNER.message_entity_versions msgentv
        WHERE rrl.rr_id = rr.id
        AND rr.current_ws_id = ws.id
        AND rrl.ws_id = rrl_ws.id
        AND rrl.id = rrld.rrl_id
        AND application_id IN ('{dealId}')
        AND msgentv.id=rr.mev_id
        AND msgentv.major_version_number={majorVersion}
        AND report_regime='{regime}'
        {onBehalfOf}
        {transactionMode}
        AND report_type='{reportType}'
        AND rrl.ws_id IN (SELECT id FROM swref_owner.workflow_statuses WHERE rrl_ws.name IN ('{status}'))
        AND rownum = 1
        ORDER BY minor_version_number desc"""

    sqlMSOXML_OnBehalfOf = ' AND rrld.detail_data.extract(\'//*:onBehalfOf/*:partyReference/@href\') like \'{0}\''
    sqlMSOXML_TransactionMode = ' AND rr.transaction_mode=\'{0}\''

    def __init__(self):
        self.log = AutoLogger().getAutoLogger()
        self.queryResult = None
        self.msoXMLPath = os.path.join(os.getenv('AUTOPYTHON_TEST_BASEPATH'), 'SupportFiles', 'MSOXML')
        self.msoXMLExceptions = os.path.join(os.getenv('AUTOPYTHON_TEST_BASEPATH'), 'SupportFiles', 'XMLCompare',
                                             'MSOXMLCompare_XPathExceptions.txt')
        self.msoXMLActualPath = os.path.join(r'\\lnp6fas001dv01-cifs2\robots\Logs', os.environ['COMPUTERNAME'], 'Reports')
        if not os.path.exists(self.msoXMLActualPath):
            os.makedirs(self.msoXMLActualPath)
        self.msoXMLComparisonFailures = []
        self.msoBadReportFailures = []
        self.msoBadReportWarnings = []

    @fnInfo()
    def checkMSOForBadReports(self, dealId):
        for status in ['Error']:
            queryResult = self.checkMSOReports(dealId, status)
            for row in queryResult:
                if status in str(row):
                    msg = '{0}'.format(str(row))
                    self.msoBadReportFailures.append(msg)
                else:
                    msg = 'Query returned no bad reports for {0}'.format(str(dealId))
                self.log.info('MSOFns.checkMSOForBadReports: {0}'.format(msg))

        # Temporarily log Warnings but do not fail test until TSF-7415 has been implemented in python
        for status in ['Warning']:
            queryResult = self.checkMSOReports(dealId, status)
            for row in queryResult:
                if status in str(row):
                    msg = '{0}'.format(str(row))
                    self.msoBadReportWarnings.append(msg)
                else:
                    msg = 'Query returned no bad reports for {0}'.format(str(dealId))
                self.log.info('MSOFns.checkMSOForBadReports: {0}'.format(msg))

    @fnInfo()
    def checkMSOReports(self, dealId, workflowStatus):
        with DBConnection() as dbConnection:
            try:
                sql = self.sqlGetMSOReports_QueryByWorkflowStatus.format(dealId=dealId, status=workflowStatus)
                self.log.debug(sql)
                dbConnection.cursor.execute(sql)
                return dbConnection.cursor.fetchall()
            except Exception, e:
                self.log.error(e)

    @fnInfo()
    def MSOXMLGetLength(self, dealId, version, status, regime, reportType, onBehalfOf='', transactionMode=''):
        if onBehalfOf:
            onBehalfOf = self.sqlMSOXML_OnBehalfOf.format(onBehalfOf)
        if transactionMode:
            transactionMode = self.sqlMSOXML_TransactionMode.format(transactionMode)

        sql = self.sqlMSOXML_GetLength.format(dealId=dealId, majorVersion=version, regime=regime,
                                              reportType=reportType, status=status, onBehalfOf=onBehalfOf,
                                              transactionMode=transactionMode)
        row = self.ReadFirstRowFromCursor(sql)
        return int(row[0]) if row else None

    @fnInfo()
    def MSOXMLGetPart(self, dealId, version, status, num1, num2, regime, reportType, onBehalfOf='', transactionMode=''):
        if onBehalfOf:
            onBehalfOf = self.sqlMSOXML_OnBehalfOf.format(onBehalfOf)
        if transactionMode:
            transactionMode = self.sqlMSOXML_TransactionMode.format(transactionMode)

        sql = self.sqlMSOXML_GetPart.format(start=num1, end=num2, dealId=dealId, majorVersion=version,
                                            regime=regime, reportType=reportType, status=status, onBehalfOf=onBehalfOf,
                                            transactionMode=transactionMode)
        row = self.ReadFirstRowFromCursor(sql)
        return row[0] if row else None

    @fnInfo()
    def ReadFirstRowFromCursor(self, sql):
        with DBConnection() as db:
            try:
                self.log.debug(sql)
                db.cursor.execute(sql)
                results = db.cursor.fetchall()
                for row in results:
                    return row
            except TypeError, e:
                return None
            except Exception, e:
                self.log.error(e)

    @fnInfo()
    def GetMSOXML(self, dealId, version, status, regime, reportType, filename=None, onBehalfOf='', transactionMode=''):
        xmlLength = self.MSOXMLGetLength(dealId, version, status, regime, reportType, onBehalfOf, transactionMode)
        assertIsNotNone(xmlLength, msg='GetLength of MSOXML returned None')

        start = 1
        length = 2000
        result = ''

         # Read in the MSO XML in 2000 character long blocks as it's from a CLOB in the Database
        while start < xmlLength:
            if xmlLength - start < 2000:
                length = xmlLength - start + 1

            ret = self.MSOXMLGetPart(dealId, version, status, start, length, regime, reportType, onBehalfOf=onBehalfOf,
                                     transactionMode=transactionMode)
            assertIsNotNone(ret, msg='GetPart of MSOXML returned None')
            result += ret
            start += 2000

        if filename is not None:
            if not os.path.exists(os.path.dirname(filename)):
                os.makedirs(os.path.dirname(filename))
            with open(filename, "w") as f:
                f.write(result)
        return result

    @fnInfo()
    def compareMSOXML(self, dealId, expected=None, actual=None, regime=None, reportType=None, version=1,
                      status='Generated', exceptions=None, onBehalfOf='', transactionMode=''):
        #FIXME: test_ESMA_Transfer passes in additional sql within regime parameter
        assertIsNotNone(expected, msg='parameter [expected] is None')
        assertIsNotNone(regime, msg='parameter [regime] is None')
        assertIsNotNone(reportType, msg='parameter [reportType] is None')

        if exceptions is None:
            exceptions = self.msoXMLExceptions
        if actual is None:
            actual = expected + '.Actual.xml'

        expected = os.path.join(self.msoXMLPath, expected)
        self.log.debug('Expected Result File: {0}'.format(expected))
        assertFileExists(expected)

        actual = os.path.join(self.msoXMLActualPath, actual)
        self.log.debug('Actual Result File: {0}'.format(actual))

        self.GetMSOXML(dealId, version, status, regime, reportType, filename=actual, onBehalfOf=onBehalfOf,
                       transactionMode=transactionMode)

        try:
            performXMLComparison(expected, actual, exceptions)
            self.log.info('MSO XML Comparison passed')
        except compareXMLError as e:
            self.msoXMLComparisonFailures.append(e)

    @fnInfo()
    def assertMSOXMLContent(self, dealId, version=1, status='Generated', regime=None, reportType=None,
                            onBehalfOf='', transactionMode='', xPath=None, expected=None):
        assertIsNotNone(regime, msg='parameter [regime] is None')
        assertIsNotNone(reportType, msg='parameter [reportType] is None')
        assertIsNotNone(xPath, msg='parameter [xPath] is None')
        assertIsNotNone(expected, msg='parameter [expected] is None')

        msoXML = self.GetMSOXML(dealId, version, status, regime, reportType, onBehalfOf=onBehalfOf,
                       transactionMode=transactionMode)

        assertEqual(GetValue(msoXML, xPath), expected)
        # Unfinished
        # Q: Do we want to support multiple Xpath=Values ?
