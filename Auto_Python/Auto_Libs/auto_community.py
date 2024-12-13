"""
for all things community related

# TODO List:
2. Additional code required for SingleSided LE (_SSP)
"""

import os
import sys
import cx_Oracle
import xlrd
import swig_pyapi
from time import time, sleep
from datetime import datetime
from collections import deque
from threading import Condition
from pyapi.session import APISession, ERRCODE_2_STR, APIError, DealState
from pyapi.util import get_last_timed_call, set_last_sw_call, PyAPIError, last_lock, last_timed_call, last_sw_calls, \
    format_last_sw_calls
from auto_db import DBConnection
from uuid import uuid4
from auto_logger import AutoLogger, fnInfo
from auto_testbase import assertKeyExists, assertFileExists, assertNotEqual
from auto_permissions import PermissionFns


class APIUserSession(APISession):
    @fnInfo()
    def __init__(self, alias):
        APISession.__init__(self, verbose=True)
        self.dealCondition = Condition()
        self.log = AutoLogger().getAutoLogger()
        self.alias = alias
        self.timeout = 240

    def __repr__(self):
        return '<{0} {1}:{2}>'.format(self.__class__.__name__, getattr(self, 'alias', ''), getattr(self, 'userName', ''))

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
    def waitFor(self, criteria, maxtime=240, timeout=240, **kwargs):
        t0 = datetime.now()
        origCriteria = criteria.copy()
        try:
            return self.waitForNotification(criteria, maxtime, timeout, **kwargs)
        except PyAPIError:
            print 'PyAPIError: {}[{}] {}.waitFor {} failed\n  {}'.format(
                    datetime.now(), t0, self.userId, origCriteria, format_last_sw_calls())
            raise

    @fnInfo()
    def waitForNotification(self, criteria, maxtime=100, timeout=100, **kwargs):
        """Wait for the notification described, and return it.
           You may pass a set() of values to match in critera; the first matching notification will be returned.
           Prior notifications for the deal(s) that you are waiting on that do not match are always discarded,
           while unrelated deals are left in order in the notitifcations queue."""

        DEAL_IDS = ('dealId', 'brokerId', 'dvh')
        SWML_IDS = ('linkId', 'swReplacedTradeId', 'swReplacedByTradeId')
        INFO_IDS = ('swAllocatedParentTradeId', 'swPrimeBrokerTradeId')
        CXML_IDS = ('swGroupId',)
        LINK_IDS = SWML_IDS + INFO_IDS + CXML_IDS + ('matchUpdates',)
        ALL_IDS = DEAL_IDS + LINK_IDS

        assert any(field in criteria for field in ALL_IDS), ('criteria must include one of: %s' % ','.join(ALL_IDS))
        extra_criteria = { k: criteria[k] for k in LINK_IDS if k in criteria}
        criteria = { k: criteria[k] for k in criteria.keys() if k not in LINK_IDS}
        saved = deque()
        attempt = maxtime
        while True:
            # attempt to avoid continuous poll
            if attempt > 0:
                attempt -= 1    # reduce number of remaining attempts
                sleep(1)        # sleep for a second
                self.log.debug('waitForNotification attempt#{0}'.format(attempt))
            else:
                raise PyAPIError('Internal pyapi error: notification poll loop exceeded timeout ({}s)'.format(
                    maxtime))

            for n in self.popNotifications(attempt, timeout, justOne=True):
                def check(key, value):
                    if isinstance(value, set):
                        return n[key] in value
                    return n[key] == value

                mismatches = [key for key, value in criteria.iteritems() if not check(key, value)]
                if not mismatches:
                    if n['newState'] == swig_pyapi.SWDS_MatchInfo:
                        n['matchUpdates'] = self._parseMatchInfo(n)
                    # No mismatches so far. Check extra criteria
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
                        else:
                            dealInfo = self.DealGetXML(n['dvh'], swig_pyapi.SW_DEAL_STATE_INFO_1_0, swig_pyapi.SWX_DealStateInfo)
                            for v in value:
                                if  dealInfo.find('<associatedTrade name="%s">%s</associatedTrade>' % (key, str(v))) != -1:
                                    dest[key] = v
                                    return True
                        return False
                    matched_extra = {}
                    mismatches = [key for key, value in extra_criteria.iteritems() if not extra_check(key, value, matched_extra)]
                    if not mismatches:
                        # Matched both criteria, return the notification
                        n.update(matched_extra) # Give the caller the extra criteria that matched
                        keep, discarded = self.waitForFilter(criteria, saved, n)
                        self._pushNotifications(keep)
                        if kwargs.get('returnDiscarded'):
                            return n, discarded
                        return n
                saved.appendleft(n)

    @fnInfo()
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


class CommunityFns(object):
    def __init__(self, parent):
        self.log = AutoLogger().getAutoLogger()
        self.parent = parent
        self.basePath = self.parent.basePath
        self.permissionFns = PermissionFns(self)
        self.defaultCommunityFile = os.path.join(self.basePath, 'TestUserMappings', 'ExternalCommunity',
                                                 'DefaultCommunity.xls')

        self.community = {}
        self.auto_community_id = getattr(self.parent, 'auto_community_id', None)
        self.communityFile = getattr(self.parent, 'communityFile', None)
        self.userMap = getattr(self.parent, 'userMap', None)
        self.users = getattr(self.parent, 'users', None)
        self.les = getattr(self.parent, 'les', None)
        self.setupAutoCommunityId()
        self.checkUserPrefix()
        self.checkLEPrefix()
        self.setupUserMap()
        self.dbConnection = None

    # UserMap Section
    @fnInfo()
    def setupUserMap(self, loadCommunity=True):
        """
        Initialises attribute userMap. This includes:
        - Creating the userMap attribute from user mapping file if no userMap attribute is supplied.
        - Creating the community attribute from a community file.
        - Initialising each user specified in userMap as an APIUserSession class.
        - Adding additional user information as attributes to the user session class.
        """
        if self.userMap is None:
            # If no userMap attribute specified create it from user mapping file
            setattr(self, 'userMap', self.createUserMap())

        if self.userMap:
            if loadCommunity:
                self.loadCommunity()
            for alias in self.userMap.keys():
                # TODO: Only if they are actually users
                # I think this needs to be separated out. as we need to create attr on parent class
                APISession.api_is_initialised = False
                setattr(self.parent, alias, APIUserSession(alias))
                user = self.parent.__dict__[alias]
                if alias in self.userMap and self.userMap[alias] in self.community:
                    userDetails = self.community[self.userMap[alias]]
                    for attr in userDetails.keys():
                        setattr(user, attr,  userDetails[attr])  # Add user detail as an attribute to the user session
                # Some additional setup required for dev's code to be compatible
                user.userName = getattr(user, 'LongUserName', None)
                user.type = getattr(user, 'TradeInputType', 'PI')
                user.participantId = getattr(user, 'PartName', None)
                if getattr(user, 'UserType', None) == '3301.0':
                    user.singleSided = True

    @fnInfo()
    def createUserMap(self):
        """
        Returns a dictionary created from the User Mapping file specified in envVar AUTOPYTHON_TEST_USERMAP
        """
        d = {}
        userMapFile = os.getenv('AUTOPYTHON_TEST_USERMAP', '')
        if userMapFile:
            basePath = os.path.join(os.environ['AUTOPYTHON_TEST_BASEPATH'], 'TestUserMappings')
            userMapFile = os.path.join(basePath, os.environ['AUTOPYTHON_TEST_USERMAP'])
            self.log.info('Using User Mapping file: {0}'.format(userMapFile))
            with open(userMapFile) as f:
                for line in f:
                    if '[' not in line and line.strip():
                        (key, val) = line.split()
                        d[key] = val
        return d

    @fnInfo()
    def GetCommunityCodeFromAlias(self, alias):
        assertKeyExists(self.userMap, alias)
        return self.userMap[alias]

    # Community Section
    @fnInfo()
    def setupAutoCommunityId(self, forcePrefix=None):
        """
        Initialises auto_community_id attribute from TestCommunity.txt file if auto_community_id is not supplied.
        """
        if forcePrefix:
            setattr(self, 'auto_community_id', forcePrefix)
            self.community_prefix = self.auto_community_id
            return
        if self.auto_community_id is None:
            setattr(self, 'auto_community_id', self.lookupAutoCommunityId())
        self.CreateCommunityIfNotExist(self.auto_community_id)
        self.community_prefix = self.auto_community_id

    @fnInfo()
    def CreateCommunityIfNotExist(self, communityPrefix):
        assertNotEqual(communityPrefix, '', msg='communityPrefix cannot be an empty string')

        self.log.debug('Creating standard community with prefix {0}'.format(communityPrefix))
        try:
            self.CreateCommunity(communityPrefix)
        except cx_Oracle.DatabaseError, e:
            if e.args[0].code == 20002:
                self.log.debug('Community {0} already exists'.format(communityPrefix))
            else:
                raise e

    @fnInfo()
    def CreateCommunity(self, communityPrefix):
        if not communityPrefix:
            self.log.debug('communityPrefix is empty. Cannot create community.')
            return

        self.log.debug('Creating community {0}'.format(communityPrefix))
        with DBConnection(username='SWROBOT', password='SWROBOT') as dbConnection:
            kwargs = {}
            sql = ("declare "
                   "result_out NUMBER;"
                   "begin " +
                   ''.join(self.ParticipantSQL(gst, communityPrefix, partcount, kwargs) for (gst, partcount) in (
                         ("bank", 5),
                         ("broker", 5),
                         ("enduser", 5),
                         ("dataprovider", 5),
                         ("singlesided", 5),
                         # See bug 8401 - clearing houses are sort of global and not part of communities
                         ("clearinghouse", 2))) +
                   ' end;')
            self.log.debug(sql)
            dbConnection.cursor.execute(sql, **kwargs)

    @fnInfo()
    def lookupAutoCommunityId(self, machineId=os.getenv('COMPUTERNAME', None)):
        """
        Returns the community id (prefix) for current computer name from TestCommunity.txt
        """
        val = ''
        communityIdFile = os.path.join(os.environ['AUTOPYTHON_TEST_BASEPATH'], 'TestCommunity', 'TESTCOMMUNITY.txt')
        with open(communityIdFile) as f:
            for line in f:
                if machineId in line:
                    (key, val) = line.split()
                    self.log.info('Looking up machine id {0} in CommunityId file: {1} resulted in {2}'.format(
                                  machineId,
                                  communityIdFile,
                                  val))
        return val

    @fnInfo()
    def loadCommunity(self):
        """
        Populates the attribute 'community' with data from the specified community file.
        Community File can be specified as:
        - environment variable: AUTOPYTHON_TEST_COMMUNITY > Used primarily by process tests run from ALM.
        - attribute: communityFile > Used primarily in python scripts.
        - empty: Default community file will be loaded.
        Note: Order of precedence is EnvVar > Attribute > Empty.
        """
        communityFile = None
        basePath = os.path.join(os.environ['AUTOPYTHON_TEST_BASEPATH'], 'TestUserMappings')
        if os.getenv('AUTOPYTHON_TEST_COMMUNITY', '') != '':
            communityFile = os.path.join(basePath, os.environ['AUTOPYTHON_TEST_COMMUNITY'])
            replacePrefix = True
        if getattr(self, 'communityFile', None) is not None:
            #TODO: FIXME: Not working.
            # Works when loading External Community file from process sheet
            communityFile = os.path.join(basePath, self.communityFile)
            replacePrefix = False
        if not communityFile:
            self.log.info('No community file specified. Applying default community file: {0}'.format(
                self.defaultCommunityFile))
            communityFile = self.defaultCommunityFile
            replacePrefix = True

        ### Temp Code For Demo purposes ###
        if '$Param#TestName#' in communityFile:
            communityFile = communityFile.replace('$Param#TestName#', os.getenv('AUTOPYTHON_TEST_TESTNAME', ''))
        #################

        self.log.info('Using community file: {0}'.format(communityFile))
        assertFileExists(communityFile)
        wb = xlrd.open_workbook(communityFile)
        ## TODO: Error checking for worksheet names
        self.loadWorkSheetIntoCommunity(wb, 'Participant', replacePrefix=replacePrefix)
        self.loadWorkSheetIntoCommunity(wb, 'IG', replacePrefix=replacePrefix)
        self.loadWorkSheetIntoCommunity(wb, 'BrokerCode', replacePrefix=replacePrefix)
        self.loadWorkSheetIntoCommunity(wb, 'Users', replacePrefix=replacePrefix)
        self.createUsersFromCommunityWorksheet(wb, 'Users', replacePrefix=replacePrefix)
        self.loadWorkSheetIntoCommunity(wb, 'LE_Name', replacePrefix=replacePrefix)
        self.createLegalEntitiesFromCommunityWorksheet(wb, 'LE_Name', replacePrefix=replacePrefix)

    @fnInfo()
    def loadWorkSheetIntoCommunity(self, workBook, workSheet, replacePrefix=False):
        """
        Load the specified workSheet from specified workBook into the community attribute.
        replacePrefix is used to replace [PREFIX] with required community id if default community file is used.
        Note: It is assumed row 1 contains headers
        """
        ws = workBook.sheet_by_name(workSheet)
        for rNum in xrange(1, ws.nrows):
            wsInfo = {}
            for cNum in xrange(0, ws.ncols):
                cellValue = str(ws.cell_value(rNum, cNum))
                if replacePrefix and '[PREFIX]' in cellValue:
                    cellValue = cellValue.replace('[PREFIX]', getattr(self, 'auto_community_id', None))
                wsInfo[ws.cell_value(0, cNum)] = cellValue
            self.community[wsInfo['CommunityCode']] = wsInfo

    @fnInfo()
    def GetPropertyFromCommunityCode(self, communityCode, property_):
        assertKeyExists(self.community, communityCode)
        if property_ in self.community[communityCode]:
            return self.community[communityCode][property_]
        else:
            self.log.debug(self.community)
            raise Exception('Property {0} was not found in the community dictionary for code {1}'.format(property_, communityCode))

    @fnInfo()
    def SetPropertyForCommunityCode(self, communityCode, property_, value):
        assertKeyExists(self.community, communityCode)
        setattr(self.community[communityCode], property_, value)

    # Participant Section
    @fnInfo()
    def ParticipantSQL(self, gst, prefix, partcount, kwargs_out):
        uuid = str(uuid4()).replace('-', '_')
        for k, a in {'gst': gst,
                     'prefix': prefix,
                     'partcount': partcount}.iteritems():
            kwargs_out[k + uuid] = a
        return ("SWREF_OWNER.swcommunity.ins("
                    "gst_in => :gstUUID,"
                    "gst_prefix_in => :prefixUUID,"
                    "gst_name_in => '',"
                    "gst_suffix_in => '',"
                    "gst_shortname_in => '',"
                    "num_gst_in => :partcountUUID,"
                    "num_le_in => 5,"
                    "num_int_in => 5,"
                    "num_dealsink_in => 5,"
                    "num_dealerapi_in => 5,"
                    "num_reroapi_in => 5,"
                    "num_tracker_in => 5,"
                    "num_trader1_in => 5,"
                    "num_trader2_in => 5,"
                    "num_viewer_in => 5,"
                    "num_brokerapi_in => 5,"
                    "num_brokergui_in => 5,"
                    "num_eu_trader_in => 5,"
                    "num_eu_viewer_in => 5,"
                    "num_eu_administrator_in => 5,"
                    "num_eu_admin_auth_only_in => 5,"
                    "num_ss_user_in => 1,"
                    "num_ss_viewer_in => 1,"
                    "num_clearinghouse_users_in => 2,"
                    "num_books_in => 5,"
                    "num_brokercodes_in => 5,"
                    "result_out => result_out);").replace('UUID', uuid)

    @fnInfo()
    def GetShortPartNameFromPartCommunityCode(self, partCommunityCode):
        return self.GetPropertyFromCommunityCode(partCommunityCode, 'ShortPartName')

    @fnInfo()
    def GetLongPartNameFromUserCommunityCode(self, userCommunityCode):
        return self.GetPropertyFromCommunityCode(userCommunityCode, 'LongPartName')

    @fnInfo()
    def GetLongPartTypeFromPartCommunityCode(self, partCommunityCode):
        return self.GetPropertyFromCommunityCode(partCommunityCode, 'LongPartType')

    # User Section
    @fnInfo()
    def checkUserPrefix(self):
        """
        Add auto_community_id prefix to users specified in users dict if auto_community_id is specified
        """
        if self.auto_community_id and self.users:
            for key in self.users:
                self.users[key] = '{0}{1}'.format(self.auto_community_id, self.users[key])

    @fnInfo()
    def createUsersFromCommunityWorksheet(self, workBook, workSheet='Users', replacePrefix=False):
        with DBConnection(username='SWROBOT', password='SWROBOT') as self.dbConnection:
            ws = workBook.sheet_by_name(workSheet)
            for rNum in xrange(1, ws.nrows):
                wsInfo = {}
                for cNum in xrange(0, ws.ncols):
                    cellValue = str(ws.cell_value(rNum, cNum))
                    if replacePrefix and '[PREFIX]' in cellValue:
                        cellValue = cellValue.replace('[PREFIX]', getattr(self, 'auto_community_id', None))
                    wsInfo[ws.cell_value(0, cNum)] = cellValue
                self.CreateUser(wsInfo['PartName'], wsInfo['ShortUserName'], wsInfo['LongUserName'])
        self.dbConnection = None

    @fnInfo()
    def CreateUser(self, participantName, userName, userLongName):
        with DBConnection(username='SWROBOT', password='SWROBOT', useConnection=self.dbConnection) as dbConnection:
            if not self.UserExists('{0}'.format(userName)):
                self.log.debug('Creating User {0} in participant {1}'.format(userName, participantName))
                try:
                    sql = self.CreateUserSQL(participantName, userName, userLongName)
                    self.log.debug(sql)
                    dbConnection.cursor.execute(sql)
                except cx_Oracle.DatabaseError, e:
                    if e.args[0].code == 00001:
                        self.log.debug('User {0} already exists'.format(userName))
                    else:
                        raise e
            else:
                self.log.debug('Existing User {0} in participant {1}'.format(userName, participantName))

    @fnInfo()
    def UserExists(self, userName):
        with DBConnection(username='SWROBOT', password='SWROBOT', useConnection=self.dbConnection) as dbConnection:
            su_id = dbConnection.cursor.callproc('SWREF_OWNER.swsu.get_pky_by_username', [userName, ' ' * 256])[1]
            return bool(su_id)

    def CreateUserSQL(self, participant, username, userlongname):
        return ("""
            declare
                c_fpl_trader_1            CONSTANT swref_owner.object_sets.NAME%TYPE := 'Trader1';
                c_fpl_sat_name            CONSTANT swref_owner.system_attribute_types.NAME%TYPE := 'CommunityFPLName';
                c_default_password_expiry_date CONSTANT DATE := to_date('31/12/9999' ,'DD/MM/YYYY');

            TYPE fpl_tab_type IS TABLE OF swref_owner.object_sets.id%TYPE INDEX BY swref_owner.object_sets.NAME%TYPE;
                pv_fpl_tab fpl_tab_type;

            v_username swref_owner.system_users.username%type;
            v_fullname swref_owner.system_users.full_name%type;
            v_gro_name swref_owner.groups.name%type;
            v_gro_id swref_owner.groups.id%type;
            v_su_id swref_owner.system_users.id%type;

            --------------------------------------------------------------------------------
            PROCEDURE get_common_ids IS
                PROCEDURE fpl_add(sav_fpl_name_in IN swref_owner.object_sets.NAME%TYPE) IS
                    v_fpl_rec swref_owner.object_sets%ROWTYPE;
                BEGIN
                    swref_owner.swos.get_one_row_for_uk1(os_gro_id_in => NULL
                        ,os_name_in   => 'ROBOT' ||
                            swref_owner.swsav_ops.get_global_name_attr_value(sat_name_in => c_fpl_sat_name
                                                                             ,sav_name_in => sav_fpl_name_in)
                        ,os_ot_id_in  => swref_owner.swot_ops.get_functional_permissions_id
                        ,os_rec_out   => v_fpl_rec);

                    pv_fpl_tab(sav_fpl_name_in) := v_fpl_rec.id;
                END fpl_add;

            BEGIN
                fpl_add(sav_fpl_name_in => c_fpl_trader_1);
            END get_common_ids;
            --------------------------------------------------------------------------------
            PROCEDURE create_permission_su_ple
            (
                part_gro_id_in IN swref_owner.groups.id%TYPE
                ,username_in    IN swref_owner.system_users.username%TYPE
            ) IS
                CURSOR c_le IS
                    SELECT gro.id,rownum
                    FROM swref_owner.groups            gro
                        ,swref_owner.group_type_groups gtg
                        ,swref_owner.group_types       gt
                    WHERE gro.gro_id = part_gro_id_in
                        AND gro.id = gtg.gro_id
                        AND gt.id = gtg.gt_id
                        AND gt.short_name = swgt_ops.c_sn_le;

                v_su_rec     swref_owner.system_users%ROWTYPE;
                v_so_removed BOOLEAN;
                v_success    swboolean.boolean_chr_type;
                v_mt_rec     swref_owner.swmt_ops.mt_rec_type;
                v_message    swtype.sw_long_string;
            BEGIN
                swref_owner.swsu.get_one_row_for_uk1(su_username_in => username_in
                                                     ,su_rec_out     => v_su_rec);

                IF v_su_rec.id IS NOT NULL
                THEN
                    swref_owner.swso_sos_ops.clear_temp_tabs;

                    FOR r_le IN c_le
                    LOOP
                        swref_owner.swso_ops.ins_soi(soi_rec_num_in   => r_le.rownum
                            ,soi_su_id_in     => v_su_rec.id
                            ,soi_object_id_in => r_le.id
                            ,soi_so_id_in     => NULL);
                    END LOOP;

                    swref_owner.swso_sos_ops.bulk_apply(content_level_in => swref_owner.swso_sos_ops.get_so_only_content
                        ,action_in        => swref_owner.swieu.get_action_upload
                        ,mode_in          => swref_owner.swieu.get_mode_merge
                        ,ot_id_in         => swref_owner.swot_ops.get_legal_entities_id
                        ,so_removed_out   => v_so_removed
                        ,success_ind_out  => v_success
                        ,mt_rec_out       => v_mt_rec);
                    --
                    IF v_success != swboolean.c_bln_true
                    THEN
                        --
                        swref_owner.swmt_ops.get_message_text(mt_number_in           => v_mt_rec.mt_number
                            ,substitution_values_in => v_mt_rec.subst_vals
                            ,message_text_out       => v_message);
                        raise_application_error(-20001
                                                ,v_message);
                        --
                    END IF;
                    swref_owner.swso_sos_ops.clear_temp_tabs;
                END IF;
            END create_permission_su_ple;
            --------------------------------------------------------------------------------
            PROCEDURE create_permission_sngp
            (
                part_gro_id_in IN swref_owner.groups.id%TYPE
                ,su_id_in       IN swref_owner.system_users.id%TYPE
            ) IS
                CURSOR c_ngp(classification_in swref_owner.named_entity_types.classification%TYPE) IS
                    SELECT ngp.id,net.id net_id,rownum
                    FROM swref_owner.net_gro_permissions ngp
                        ,swref_owner.named_entity_types  net
                    WHERE ngp.gro_id = part_gro_id_in
                        AND net.id = ngp.net_id;

                v_so_removed BOOLEAN;
                v_sngp_id    swref_owner.su_net_gro_permissions.id%TYPE;
                v_success    swboolean.boolean_chr_type;
                v_mt_rec     swref_owner.swmt_ops.mt_rec_type;
                v_message    swtype.sw_long_string;
            BEGIN
                -- process BLK
                FOR r_ngp IN c_ngp('BLK')
                LOOP
                    swref_owner.swsngp.ins(sngp_ngp_id_in => r_ngp.id
                        ,sngp_su_id_in  => su_id_in
                        ,sngp_id_out    => v_sngp_id);
                END LOOP;

                -- process PRO
                swref_owner.swso_sos_ops.clear_temp_tabs;

                FOR r_ngp IN c_ngp('PRO')
                LOOP
                    swref_owner.swso_ops.ins_soi(soi_rec_num_in   => r_ngp.rownum
                        ,soi_su_id_in     => su_id_in
                        ,soi_object_id_in => r_ngp.net_id
                        ,soi_so_id_in     => NULL);
                END LOOP;

                swref_owner.swso_sos_ops.bulk_apply(content_level_in => swref_owner.swso_sos_ops.get_so_only_content
                    ,action_in        => swref_owner.swieu.get_action_upload
                    ,mode_in          => swref_owner.swieu.get_mode_merge
                    ,ot_id_in         => swref_owner.swot_ops.get_products_id
                    ,so_removed_out   => v_so_removed
                    ,success_ind_out  => v_success
                    ,mt_rec_out       => v_mt_rec);
                --
                IF v_success != swboolean.c_bln_true
                THEN
                    --
                    swref_owner.swmt_ops.get_message_text(mt_number_in           => v_mt_rec.mt_number
                        ,substitution_values_in => v_mt_rec.subst_vals
                        ,message_text_out       => v_message);
                    raise_application_error(-20001,v_message);
                    --
                END IF;
                swref_owner.swso_sos_ops.clear_temp_tabs;
            END create_permission_sngp;
            --------------------------------------------------------------------------------
            PROCEDURE create_permission_ig
            (
                gro_id_in  IN swref_owner.groups.id%TYPE
                ,su_id_in   IN swref_owner.system_users.id%TYPE
                ,ugm_id_out OUT swref_owner.user_group_members.id%TYPE
            ) IS
                v_ugm_id_out swref_owner.user_group_members.id%TYPE;
            BEGIN
                swref_owner.swugm.ins(ugm_gro_id_in => gro_id_in
                    ,ugm_su_id_in  => su_id_in
                    ,ugm_id_out    => v_ugm_id_out);
                ugm_id_out := v_ugm_id_out;
            END create_permission_ig;
            --------------------------------------------------------------------------------
            PROCEDURE create_subscription_ig(ugm_id_in IN swref_owner.user_group_members.id%TYPE) IS
                ugmh_id_out swref_owner.user_group_member_history.id%TYPE;
            BEGIN
                swref_owner.swugmh.ins(ugmh_joined_date_time_in => SYSDATE
                    ,ugmh_left_date_time_in   => NULL
                    ,ugmh_ugm_id_in           => ugm_id_in
                    ,ugmh_id_out              => ugmh_id_out);
            END create_subscription_ig;

            --------------------------------------------------------------------------------
            PROCEDURE create_a_user
            (
                 username_in                 IN swref_owner.system_users.username%TYPE
                 ,full_name_in                IN swref_owner.system_users.full_name%TYPE
                 ,fpl_id_in                   IN swref_owner.object_sets.id%TYPE
                 ,num_brokercodes_in          IN NUMBER
                 ,num_books_in                IN NUMBER
                 ,create_default_books_ind_in IN swtype.sw_boolean_type DEFAULT swboolean.c_bln_true
                 ,part_gro_id_in              IN swref_owner.groups.id%TYPE
                 ,ts_name_in                  IN swref_owner.trade_sources.NAME%TYPE
                 ,default_ss_ind_in           IN swtype.sw_boolean_type DEFAULT swboolean.c_bln_false
                 ,hide_name_ind_in            IN swtype.sw_boolean_type DEFAULT swboolean.c_bln_false
                 ,su_id_out                   OUT swref_owner.system_users.id%TYPE
            ) IS
                CURSOR c_int IS
                    SELECT gro.id
                        FROM swref_owner.groups            gro
                            ,swref_owner.group_type_groups gtg
                            ,swref_owner.group_types       gt
                    WHERE gro.gro_id = part_gro_id_in
                        AND gro.id = gtg.gro_id
                        AND gt.id = gtg.gt_id
                        AND gt.short_name = swref_owner.swgt_ops.c_sn_int_group;

                v_spg_id     swref_owner.su_participant_groups.id%TYPE;
                v_ugm_id     swref_owner.user_group_members.id%TYPE;
                v_so_removed BOOLEAN;
                v_sad_rec    swref_owner.su_auth_data%ROWTYPE;
            BEGIN
                swref_owner.swsu.ins(su_username_in                => username_in
                    ,su_full_name_in               => full_name_in
                    ,su_activated_ind_in           => swboolean.c_bln_true
                    ,su_enabled_ind_in             => swboolean.c_bln_true
                    ,su_description_in             => 'Auto-created by SWcommunity - ' ||
                                                to_char(SYSDATE,'DD-MON-YYYY HH24:MI:SS')
                    ,su_auth_data_exp_date_time_in => c_default_password_expiry_date
                    ,su_locked_until_date_time_in  => to_date('01/01/2000','DD/MM/YYYY')
                    ,su_auth_failed_count_in       => 0
                    ,su_trade_input_type_in        => 'PI'
                    ,su_default_ss_user_ind_in     => default_ss_ind_in
                    ,su_hide_name_ind_in           => hide_name_ind_in
                    ,su_id_out                     => su_id_out);

                --su password
                v_sad_rec.su_id                    := su_id_out;
                v_sad_rec.authentication_data_type := 430;
                v_sad_rec.authentication_data      := swref_owner.swsec.pbkdf2_hash(string_in        => swref_owner.swsec.hash(string_in => username_in)
                                                             ,iterations_inout => v_sad_rec.iterations
                                                             ,salt_inout       => v_sad_rec.salt);
                swref_owner.swsad.ins(sad_rec_in => v_sad_rec, id_out => v_sad_rec.id);

                swref_owner.swspg.ins(spg_gro_id_in => part_gro_id_in
                    ,spg_su_id_in  => su_id_out
                    ,spg_id_out    => v_spg_id);
                swref_owner.swugm.ins(ugm_gro_id_in => part_gro_id_in
                    ,ugm_su_id_in  => su_id_out
                    ,ugm_id_out    => v_ugm_id);
                swref_owner.swso_sos_ops.single_su_os_action(su_id_in       => su_id_out
                    ,os_id_in       => fpl_id_in
                    ,ot_id_in       => swref_owner.swot_ops.get_functional_permissions_id
                    ,so_removed_out => v_so_removed);

                FOR sw_l IN 1 .. num_brokercodes_in
                LOOP
                    swref_owner.swgbr_ops.grant_brokercode(grantee_name_in => username_in
                        ,gbr_code_in     => 'BrokerCode' || sw_l);
                END LOOP;

                FOR sw_l IN 1 .. num_books_in
                LOOP
                    swref_owner.swrobot.grant_book_to_user(username_in => username_in
                        ,book_id_in  => 'Book' || sw_l);

                    IF sw_l = 1
                        AND create_default_books_ind_in = swboolean.c_bln_true
                    THEN
                        swref_owner.swsdb_ops.insert_su_by_name_def_books(sdb_su_username_in => username_in
                            ,sdb_book_name_in   => 'Book' || sw_l);
                    END IF;
                END LOOP;

                create_permission_su_ple(username_in    => username_in
                    ,part_gro_id_in => part_gro_id_in);
                create_permission_sngp(su_id_in       => su_id_out
                    ,part_gro_id_in => part_gro_id_in);
                swref_owner.swrobot.grant_ts_to_user(username_in => username_in
                    ,ts_name_in  => ts_name_in);

                BEGIN
                    FOR r_int IN c_int
                    LOOP
                        create_permission_ig(gro_id_in  => r_int.id
                            ,su_id_in   => su_id_out
                            ,ugm_id_out => v_ugm_id);
                        create_subscription_ig(ugm_id_in => v_ugm_id);
                    END LOOP;
                END;
            END create_a_user;
            --------------------------------------------------------------------------------

        BEGIN
            get_common_ids;

            select id into v_gro_id from swref_owner.groups where short_name='{participant}';
            v_username := '{username}';
            v_fullname := '{userlongname}';

            create_a_user(username_in        => v_username
                ,full_name_in       => v_fullname
                ,fpl_id_in          => pv_fpl_tab(c_fpl_trader_1)
                ,num_brokercodes_in => 0
                ,num_books_in       => 0
                ,part_gro_id_in     => v_gro_id
                ,ts_name_in         => 'Voice'
                ,su_id_out          => v_su_id);
            commit;
        END;
        """).format(participant=participant, username=username, userlongname=userlongname)

    @fnInfo()
    def GetLongUserNameFromUserCommunityCode(self, userCommunityCode):
        return self.GetPropertyFromCommunityCode(userCommunityCode, 'LongUserName')

    @fnInfo()
    def GetShortUserNameFromUserCommunityCode(self, userCommunityCode):
        return self.GetPropertyFromCommunityCode(userCommunityCode, 'ShortUserName')

    # Legal Entity Section
    @fnInfo()
    def checkLEPrefix(self):
        """
        Add auto_community_id prefix to legal entities specified in les dict if auto_community_id is specified
        """
        if self.auto_community_id and self.les:
            for key in self.les:
                self.les[key] = '{0}{1}'.format(self.auto_community_id, self.les[key])

    @fnInfo()
    def createLegalEntitiesFromCommunityWorksheet(self, workBook, workSheet='LE_Name', replacePrefix=False):
        with DBConnection(username='SWROBOT', password='SWROBOT') as self.dbConnection:
            ws = workBook.sheet_by_name(workSheet)
            for rNum in xrange(1, ws.nrows):
                wsInfo = {}
                for cNum in xrange(0, ws.ncols):
                    cellValue = str(ws.cell_value(rNum, cNum))
                    if replacePrefix and '[PREFIX]' in cellValue:
                        cellValue = cellValue.replace('[PREFIX]', getattr(self, 'auto_community_id', None))
                    wsInfo[ws.cell_value(0, cNum)] = cellValue
                self.CreateLegalEntity(wsInfo['PartName'], wsInfo['LEName'], wsInfo['LEBIC'],
                                       wsInfo['LEBIC'])
                self.permissionFns.ChangeLESubType(wsInfo['LEName'], wsInfo['LESubType'])
                # Get participant type for LE
                participant_type = self.GetLongPartTypeFromPartCommunityCode(wsInfo['PartCommunityCode'])
                self.log.debug(participant_type)
                if participant_type != 'broker' or participant_type != 'singlesided':
                    self.log.debug(wsInfo['LEBIC'])
                    self.setLegalEntityNamespace(wsInfo['LEBIC'])
        self.dbConnection = None

    @fnInfo()
    def setLegalEntityNamespace(self, bic, reportingNS=None):
        self.log.debug(reportingNS)
        if reportingNS is None:
            reportingNS = self.parent.reportingFns.generateNamespace(bic)
        self.permissionFns.SetLEAttribute(bic, 'USINamespace', reportingNS)

    @fnInfo()
    def CreateLegalEntity(self, participantName, leLongName, leShortName, leBIC):
        with DBConnection(username='SWROBOT', password='SWROBOT', useConnection=self.dbConnection) as dbConnection:
            try:
                sql = self.CreateLegalEntitySQL(participantName, leLongName, leShortName, leBIC)
                self.log.debug(sql)
                dbConnection.cursor.execute(sql)
            except cx_Oracle.DatabaseError, e:
                if e.args[0].code == 00001:
                    self.log.debug('LE {0} already exists'.format(leBIC))
                elif e.args[0].code == 20001:
                    self.log.debug('LE {0} already exists'.format(leBIC))
                else:
                    raise e

    def CreateLegalEntitySQL(self, participant, lename, leshortname, lebic):
        return ("""
            begin
               swref_owner.swgro_ops.create_legal_entity('%(participant)s',
                                                         '%(lename)s',
                                                         '%(leshortname)s',
                                                         '%(lebic)s');
               commit;
            end;""") % {'participant': participant,
                        'lename': lename,
                        'leshortname': leshortname,
                        'lebic': lebic}

    @fnInfo()
    def GetLEBICFromLECommunityCode(self, leCommunityCode):
        return self.GetPropertyFromCommunityCode(leCommunityCode, 'LEBIC')

    @fnInfo()
    def GetLENameFromLECommunityCode(self, leCommunityCode):
        return self.GetPropertyFromCommunityCode(leCommunityCode, 'LEName')

    @fnInfo()
    def GetLEShortNameFromLECommunityCode(self, leCommunityCode):
        return self.GetPropertyFromCommunityCode(leCommunityCode, 'LEBIC')

    @fnInfo()
    def GetNamespaceFromLECommunityCode(self, leCommunityCode):
        return self.GetPropertyFromCommunityCode(leCommunityCode, 'Namespace')

    # Interest Group Section
    @fnInfo()
    def GetIGNameFromIGCommunityCode(self, igCommunityCode):
        return self.GetPropertyFromCommunityCode(igCommunityCode, 'IGName')

    @fnInfo()
    def GetIGLongNameFromIGCommunityCode(self, igCommunityCode):
        return self.GetPropertyFromCommunityCode(igCommunityCode, 'LongIGName')




