"""Unit test for parameter validation.
This test is intended to exhaustively test the invalid parameter inputs
for the boilerplate generation code."""

from operator import attrgetter
from new import instancemethod
import copy
import itertools

# Bring in the api wrappers and pyapi.*
from pyapi.util import *
from pyapi.swxml import *
from pyapi.deal import CompleteDirectDeal, CompleteNovationDeal
from pyapi.mwxml.mwSCML import *
from pyapi.mwxml.mwDealInfoQuery import *
from pyapi.mwxml.mwSinkQuery import *
from pyapi.mwxml.mwSinkUpdate import *
from pyapi.mwxml.mwTransferRecipient import *
from pyapi.mwxml.mwExercise import GetPhysicalExerciseXml
from pyapi.mwxml.mwTelemetryCommand import TelemetryCommand
import pyapi.mwxml.mwReportingStatusUpdate as rsu
from pyapi.mwxml.mwReportingStatusQuery import *

tms_config = LoadConfigFile("tms_server.ini")


class AIMIPITestCase(PyAPITestCase):
    """
    Test case subclass implementing testing if SWERR_WrongUserType is returned
    in right places.

    It's not perfect because it's based on overriding assertAPIError to check
    that other user types return SWERR_WrongUserType, so in some cases the
    original error might be returned instead, which isn't necessarily incorrect.
    But succesfully doing actions on deals changes their state so it would
    require difficult test modifications.
    """

    _revAIPI = {'AI': 'PI', 'PI': 'AI'}
    _GENERATE_AIMIPI = (os.getenv('SW_UNIT_TEST_GENERATE_AIMIPI') == '1')
    _user_types_allowed = {'AI': [], 'PI': [], 'both': []}
    _mi_replace_args = {}

    # some actions can't be performed by other user if he's not participating in
    # the deal, so we allow returning ActionUnavailable
    _otheruser_ActionUnavailable = ('DealAccept', 'DealAcceptAffirm',
                                    'DealRelease', 'DealTransfer',
                                    'DealAmendDraft', 'DealAmendDraftPrimeBroker')

    def _readAIMIPI(self):
        lines = filter(lambda line: line.strip(),
                       self.readFile('param_check_aimipi.txt').split('\n'))
        header = None
        for line in lines:
            if not line.startswith(' ') and line.endswith(':'):
                header = line[:-1].split(' ')[0]
            else:
                self._user_types_allowed[header].append(line.strip())

    def _getAllAIPINames(self):
        return [a for l in self._user_types_allowed.itervalues() for a in l]

    def assertFunctionDisallowedAIPI(self, type, name):
        # allowed for MI = allowed for PI?
        orig_type = type
        if type == 'MI':
            type = 'PI'

        if self._GENERATE_AIMIPI and \
           name not in self._user_types_allowed[self._revAIPI[type]]:
            self._user_types_allowed['both'].remove(name)
            self._user_types_allowed[self._revAIPI[type]].append(name)

        # It failed for this type (AI/PI) - check if it should:
        self.assertNotIn(name, self._user_types_allowed[type])
        self.assertNotIn(name, self._user_types_allowed['both'])

        # No functions should fail for both types
        # - it has to be allowed for opposite type
        self.assertIn(name, self._user_types_allowed[self._revAIPI[type]])

        # Check message (see bug 34375)
        self.assertIn('[%s]' % orig_type, self.last_exception.specifics)

        # Register failure for final checking
        self._failed_aipi.add((type, name))

    _not_failed_aipi = set()
    _failed_aipi = set()

    def _addNotFailedAIPI(self, type, name):
        # allowed for MI = allowed for PI?
        if type == 'MI':
            type = 'PI'

        if (type, name) not in self._not_failed_aipi:
            self._not_failed_aipi.add((type, name))

    def _finalVerifyAIPI(self):
        for (type, name) in self._not_failed_aipi.difference(self._failed_aipi):
            # Didn't fail - check if it's correct
            self.assertIn(name, self._user_types_allowed[type] + \
                                self._user_types_allowed['both'])
            # No functions should be both AI-only and PI-only:
            self.assertNotIn(name, self._user_types_allowed[self._revAIPI[type]])

        # Each of listed functions should've passed at least once
        seen_calls = {name for _, name in self._not_failed_aipi}
        for name in self._getAllAIPINames():
            if session_backend == 'swig' or name != 'BulkCancelCSV':
                self.assertIn(name, seen_calls)

        if self._GENERATE_AIMIPI:
            for type in ('AI only', 'PI only', 'both'):
                print '%s:' % type
                print '\n'.join('  %s' % fun
                                for fun in self._user_types_allowed[type.split(' ')[0]])
                print

    def setUp(self):
        super(AIMIPITestCase, self).setUp()
        if not self._GENERATE_AIMIPI:
            self._readAIMIPI()

    def _doAIMIPICheck(self, fun, correct_args, original_code,
                       assert_args=(), assert_kwargs={}):
        if isinstance(fun, instancemethod) and fun.im_self.userName:
            if self._GENERATE_AIMIPI and \
               fun.im_self.userName in self._AIPI_other_users and \
               fun.__name__ not in self._getAllAIPINames():
                # generating list of allowed calls
                # - add to 'both' first time a function is encountered
                # - names are later moved to AI/PI if WrongUserType occurs
                self._user_types_allowed['both'].append(fun.__name__)

            for type, user in \
              self._AIPI_other_users.get(fun.im_self.userName, {}).iteritems():
                kwargs_aimi = assert_kwargs.copy()
                kwargs_aimi['_usertype_recursion'] = True  # don't recurse twice
                try:
                    pass_args = list(correct_args)
                    # Replace things like per-user DVH
                    for i, arg in enumerate(correct_args):
                        if type == 'MI' and arg in self._mi_replace_args:
                            pass_args[i] = self._mi_replace_args[arg]

                    self.assertAPIError(getattr(getattr(self, user), fun.__name__),
                                        pass_args, original_code,
                                        *assert_args, **kwargs_aimi)
                    failed = False
                except AssertionError, e:
                    if getattr(e, 'no_fail', False):
                        # Did not fail at all
                        raise

                    failed = True

                    if self.last_exception.return_code_str == 'SWERR_ActionUnavailable'\
                        and fun.__name__ in self._otheruser_ActionUnavailable:
                        # Seems valid - see comment above _otheruser_ActionUnavailable
                        failed = False

                    if failed:
                        # Other than in cases above, it has to be wrong user type
                        self.assertExceptionCode(self.last_exception,
                                                 swig_pyapi.SWERR_WrongUserType,
                                                 fun, pass_args)

                        # Verify that this call should fail with WrongUserType
                        self.assertFunctionDisallowedAIPI(type, fun.__name__)

                if not failed:
                    # Delayed checking of names that never failed for AI/PI
                    self._addNotFailedAIPI(type, fun.__name__)

    def assertAPIError(self, fun, pass_args, err, *args, **kwargs):
        if '_usertype_recursion' in kwargs:
            usertype_recursion = kwargs.pop('_usertype_recursion')
        else:
            usertype_recursion = False

        super(AIMIPITestCase, self).assertAPIError(fun, pass_args, err,
                                               *args, **kwargs)

        if not usertype_recursion:
            # Also check each call with other user types - should return either
            # the same error or SWERR_WrongUserType
            self._doAIMIPICheck(fun, pass_args, err)


class TestParams(AIMIPITestCase):
    # make users invisible to PyAPITestCase so that we can log them in later
    __users = {'receiver': 'bug31540recv',
               'receiver_nobook': 'bug31540recv_nobook',
               'sender': 'bug31540send',
               'sender_nobook': 'bug31540send_nobook',
               'incoming': 'bug31540incoming',
               'incoming_nobook': 'bug31540inc_nobook',
               'clearinghouse': 'bug31540ch',
               'recv_AI': 'bug31540ai',
               'send_AI': 'bug31540send_ai',
               'incoming_AI': 'bug31540incoming_ai',
               'send_MI': 'bug31540send_mi',
               'incoming_MI': 'bug31540incoming_mi',
               'broker': 'bug31540broker',
               'batchClearing': 'bug31540bc',
               'sender_eu': 'bug31540send_eu',
               'receiver_eu': 'bug31540recv_eu',
               'reporting': 'bug31540reporting'}

    __no_data_sources_users = {'sender': 'ONBNDSbankAdapi1',
                               'receiver': 'ONBNDSbankBdapi1',
                               'sender_with_ds': 'bug31540send'}
                               # assertAPIError is called only for sender and
                               # receiver so AI+MI can be skipped here

    _AIPI_other_users = {
        'bug31540send': {'AI': 'send_AI', 'MI': 'send_MI'},
        'bug31540send_ai': {'PI': 'sender', 'MI': 'send_MI'},
        'bug31540recv': {'AI': 'recv_AI'},
        'bug31540ai': {'PI': 'receiver'},
        'bug31540incoming': {'AI': 'incoming_AI', 'MI': 'incoming_MI'},
        'bug31540incoming_ai': {'PI': 'incoming', 'MI': 'incoming_MI'},
        }

    def genericParamTest(self, fun, correct_args, *incorrect_args, **kwargs):
        for i, args_spec in enumerate(incorrect_args):
            err = swig_pyapi.SWERR_BadParameter
            for args in args_spec:
                if isinstance(args, int):
                    # int on list means next arguments should expect specified error code
                    err = args
                    continue
                else:
                    for arg in args:
                        current_args = tuple(correct_args[:i]) + (arg,) + tuple(correct_args[i + 1:])
                        self.assertAPIError(fun, current_args, err)

        if kwargs.get('check_correct'):
            # make sure correct args are indeed correct
            return fun(*correct_args)

    invalid_exit_reasons = ['', 'a' * 2001]

    def genericPostTradeEventTest(self, fun, l):
        l = ObjDict(l)
        name = fun.__name__
        invalid_xmls = l.invalid_xmls[:]

        def MakeExitXML(reason):
            return (('<Exit><swModificationTradeDate>%s</swModificationTradeDate>'
                           '<swModificationEffectiveDate>%s</swModificationEffectiveDate>'
                           '<swExitReason>%s</swExitReason></Exit>') % (GetValue(l.swaptionXml, '//fpml:tradeDate'),
                                                                        datetime.datetime.now().strftime('%Y-%m-%d'),
                                                                        reason))
        for k, v, _x  in (('Cancel', [l.cf_cases.keys()], ''),
                          ('Exercise', [['<Exercise/>']], GetPhysicalExerciseXml(self.recv_AI, oneStep=False)),
                          ('Exit', [l.exit_cases.keys() + map(MakeExitXML, self.invalid_exit_reasons)], MakeExitXML('reason')),
                          ('Amend', [[l.shortXml], swig_pyapi.SWERR_InvalidDeal, [l.otherTypeXml]], l.swaptionXml)):
            if k in name or 'PostTrade' in name:  # SubmitPostTradeEvent should accept all types
                invalid_xmls += v
                x = _x  # keep matching valid xml; for SubmitPostTradeEvent we just keep dealXml - it's last one on list
        invalid_dvhs = l.invalid_dvhs
        if len(str(x)) == 0:  # currently just Cancellation
            # xml is optional, don't test empty values
            invalid_xmls[0] = []
        if 'Exit' in name:
            # SubmitExit doesn't accept Exit XML, just a reason
            x = 'reason'
            # skip XML values from above when testing SubmitExit - XML is accepted only by SubmitPostTradeEvent
            invalid_xmls = [[None] + self.invalid_exit_reasons]
        if 'Match' in name:
            dvh = l.match_swaption_dvh
            recipient = l.sender
        else:
            dvh = l.draft_dvh if name.endswith('Draft') else l.swaption_dvh
            if name.endswith('Draft'):
                x = l.dealXml
            recipient = None if ('Draft' in name) else l.receiver  # draft doesn't need recipients (empty useful for testing bug 40707)
        if name.endswith('AmendDraft'):
            invalid_dvhs = invalid_dvhs[:]  # copy
            invalid_dvhs += [swig_pyapi.SWERR_ActionUnavailable, (l.pb_draft_dvh,),
                             swig_pyapi.SWERR_ActionUnavailable, (l.brokered_dvh,)]
        if name.endswith('DraftCancellation'):
            add_args = (0,)
        else:
            add_args = tuple()
        dvh = self.genericParamTest(l.postTradeFun, (dvh, x, PrivateData(), recipient, '') + add_args,
                              invalid_dvhs, invalid_xmls, l.invalid_xmls,
                              l.invalid_xmls[0 if recipient else 1:],  # skip empty recipient when it's optional
                              check_correct=('Draft' in name))  # testing bug 40707 (cancellation not possible after amendment, so skip it here)
        if dvh:
            l.sender.DealDeleteDraft(dvh)

    def _testDealGetVersionHandle(self, realDealId, sender, receiver, stranger):
        senderSide = self.sender.DealGetMySide(realDealId, 1)
        receiverSide = self.receiver.DealGetMySide(realDealId, 1)

        for dealId in [-2, -1, realDealId]: # -1 is a "magic" deal id
            for major in range(-2, 4):
                for private in range(-2, 4):
                    for side in range(-2, 4):
                        for who in [sender, receiver, stranger]:
                            try:
                                who.DealGetVersionHandle(dealId, major, private, side)
                                if who == self.sender:
                                    self.assertEqual(side == senderSide or side == -1, True)
                                elif who == self.receiver:
                                    self.assertEqual(side == receiverSide or side == -1, True)
                                else:
                                    self.assertEqual(True, False)
                                self.assertEqual(dealId, realDealId)
                                self.assertEqual(major == 1 or major == -1, True)
                                self.assertEqual((private == 0 and who == self.receiver) or private == 1 or private == -1, True)
                            except APIError,ex:
                                if dealId < 0 or major == 0 or major < -1 or private < -1 or side == 0 or side < -1:
                                    self.assertEqual(ex.return_code, swig_pyapi.SWERR_BadParameter)
                                elif (major == 1 or major == -1) and (private == 0 or private > 1) and who == self.sender and (side == -1 or side == senderSide):
                                    # There is no non-picked up version for the sender
                                    # This is only checked if the side is valid
                                    self.assertEqual(ex.return_code, swig_pyapi.SWERR_InvalidPrivateVersion)
                                elif (major == 1 or major == -1) and private >= 1 and who == self.receiver and (side == -1 or side == receiverSide):
                                    # There is no picked up version for the receiver
                                    # This is only checked if the side is valid
                                    self.assertEqual(ex.return_code, swig_pyapi.SWERR_InvalidPrivateVersion)
                                else:
                                    self.assertEqual(ex.return_code, swig_pyapi.SWERR_UnknownDeal)

    def testParams(self):
        try:
            serverValidation = tms_config['/swml/validate/swml'].lower() in ['t', 'true', '1', 'y', 'yes']
        except KeyError:
            serverValidation = False

        # SW_Initialise
        self.assertEqual(swig_pyapi.SW_Initialise(None, 0), swig_pyapi.SWERR_BadParameter)
        self.assertEqual(swig_pyapi.SW_Initialise('', 0), swig_pyapi.SWERR_BadParameter)
        self.assertEqual(swig_pyapi.SW_Initialise('no_such_ini_file_exists', 0), swig_pyapi.SWERR_BadParameter)

        # Correct SW_Initialise is called by APITestSession constructor:
        sender = APITestSession()

        # SW_GetLibraryVersion, SW_GetLibraryVersionEx
        version = swig_pyapi.SW_GetLibraryVersion()
        version2 = swig_pyapi.SW_GetLibraryVersionEx()

        # SW_ErrorStr
        ret = swig_pyapi.SW_ErrorStr(swig_pyapi.SWERR_Success)
        self.assertEqual(ret, 'No error occurred')
        # Invalid error code
        ret = swig_pyapi.SW_ErrorStr(12345)
        self.assertEqual(ret, None)

        # SW_DealStateStr
        # Invalid deal state
        self.assertEqual(swig_pyapi.SW_DealStateStr(38), None)

        # SW_DealerDealStateStr
        # Invalid dealer deal state
        self.assertEqual(swig_pyapi.SW_DealerDealStateStr(5), None)

        # SW_AllocateString/SW_ReleaseString
        swig_pyapi.SW_ReleaseString(None)  # Null string should be OK

        s = swig_pyapi.SW_AllocateString(10)
        swig_pyapi.SW_ReleaseString(s)
        swig_pyapi.SW_ReleaseString(s)  # Double free should be OK (silently ignored)

        # SW_Connect
        # host length limit = 255
        self.assertEqual(swig_pyapi.SW_Connect('a' * 256 + ':99999', 123, None), [swig_pyapi.SWERR_BadParameter, 0])

        # Register a session state callback that throws (see bug 37851)
        def sscb(k):
            raise Exception("This shouldn't crash")
        sscb.silent_swapi_callback_exceptions = True

        sender.RegisterSessionStateCallback(sscb)

        # SW_SetApplicationInfo
        self.assertAPIError(sender.SetApplicationInfo, (None,), swig_pyapi.SWERR_BadParameter)
        self.assertAPIError(sender.SetApplicationInfo, ('x' * 201,), swig_pyapi.SWERR_BadParameter)

        # SW_SetCallbackMode
        self.assertEqual(swig_pyapi.SW_SetCallbackMode(2), swig_pyapi.SWERR_BadParameter)

        # SW_Login
        # user_iuser.h defines MaxUsernameOrPasswordLength = 40
        for bad_id in [None, '', 'a' * 41]:
            self.assertAPIError(sender.Login, (bad_id, 'password'), swig_pyapi.SWERR_BadParameter)

        for bad_pwd in [None, '', 'a' * 41]:
            self.assertAPIError(sender.Login, ('bug31540send', bad_pwd), swig_pyapi.SWERR_BadParameter)

        for id, password in {'no_such_user': 'bug31540send',
                             # This case fails when the clone doesn't run,
                             # But otherwise passes
                             #'bug31540send': 'bad password'
                             }.iteritems():
            self.assertAPIError(sender.Login, (id, password), swig_pyapi.SWERR_WrongUsernameOrPassword)

        # SW_LoginOnBehalf
        self.genericParamTest(sender.LoginOnBehalf, ('InteroperabilitySuperUser', 'password', 'bug29322'),
                              [(None, '', 'a' * 41)],
                              [(None, '')],
                              [(None, '')])

        # check capabilities for Reporting Notifications
        # clear all off before
        # log out user before doing test
        TESTCAPS=(swig_pyapi.SW_CAP_REPORTINFO_NOTIFICATIONS,)
        sender.Login('bug31540send', 'bug31540send')

        for capability in TESTCAPS:
            sender.SetCapability(capability,0)
        caps = sender.GetCapabilities()
        self.assertEqual(caps, '')
        sender.Logout()
        sender.Login('bug31540send', 'bug31540send')
        sender.SetCapability(swig_pyapi.SW_CAP_REPORTINFO_NOTIFICATIONS,True)
        caps_before = sender.GetCapabilities().split(',')
        sender.Logout()
        sender.Login('bug31540send', 'bug31540send')
        caps_after = sender.GetCapabilities().split(',')
        for capability in TESTCAPS:
            sender.SetCapability(capability,0)
        sender.Logout()
        self.assertEqual(caps_before, caps_after)
        for capability, on_or_off in itertools.product(TESTCAPS,(True, False)):
            sender.Login('bug31540send', 'bug31540send')
            sender.SetCapability(capability,on_or_off)
            caps_before = sender.GetCapabilities().split(',')
            if on_or_off:
                self.assertIn(capability, caps_before)
            else:
                self.assertNotIn(capability, caps_before)
            sender.Logout()
            sender.Login('bug31540send', 'bug31540send')
            caps_after = sender.GetCapabilities().split(',')
            self.assertEqual(caps_before, caps_after)
            sender.Logout()

         # These are commented out as the bad login count doesn't seem to reset
         # following a successful login.
#        for bad_pwd in [ None, '', 'a' * 41 ]:
#            self.assertAPIError(sender.LoginOnBehalf, ('InteroperabilitySuperUser', bad_pwd, 'bug29322'), swig_pyapi.SWERR_BadParameter)

#        for bad_id in [ None, '', 'a' * 41 ]:
#            self.assertAPIError(sender.LoginOnBehalf, ('InteroperabilitySuperUser', 'InteroperabilitySuperUser', bad_id), swig_pyapi.SWERR_BadParameter)

#        for id,password in { 'no_such_user': 'InteroperabilitySuperUser',
#                             'InteroperabilitySuperUser': 'bad password' }.iteritems():
#            self.assertAPIError(sender.LoginOnBehalf, (id, password, 'bug29322'), swig_pyapi.SWERR_WrongUsernameOrPassword)

        ### Now do a regular login for the rest of the tests...

        self.loginUsers(self.__users)
        sender, receiver, clearinghouse = attrgetter('sender', 'receiver', 'clearinghouse')(self)

        # SW_SetCapability/SW_GetCapabilities
        self.assertAPIError(sender.SetCapability, ('bad,name', 1), swig_pyapi.SWERR_BadParameter)
        sender.SetCapability('something', 1)
        self.assertEqual(sender.GetCapabilities(), 'something')
        sender.SetCapability('something', 0)
        self.assertEqual(sender.GetCapabilities(), '')


        # SW_ChangePassword
        self.genericParamTest(sender.ChangePassword, (sender.userName, sender.userName, 'xy1' * 3),
                              ((None, ''),), ((None, ''), swig_pyapi.SWERR_WrongUsernameOrPassword, ('certainly_invalid_password_1',)),
                              # The password must be at least 8 characters long and contain some letters or numbers
                              ((None, ''), swig_pyapi.SWERR_PasswordInvalid, ('x', 'x1' * 3, 'x' * 8),))

        if session_backend == 'swig':
            # Bug 41042 (only for swig_pyapi backend, not provided for java)
            self.genericParamTest(sender.BulkCancelCSV, ('batch name', 'cancellation csv'), tuple(), ((None, '', 'a,a,a'),))
                                                                  # batch name is optional -^
            self.assertAPIError(self.sender.BulkCancelCSV, (None, ''), swig_pyapi.SWERR_BadParameter)

        # SW_GetStaticData
        self.genericParamTest(sender.GetStaticData, (swig_pyapi.SW_SD_CATEGORY_XML_VERSIONS, swig_pyapi.SW_SD_TYPE_FPML_VERSIONS),
                              [(None, '', 'Unknown')],
                              [(None, '', 'Unknown')])

        # Check the results here as well while we are at it.
        valid_sd_cases = [(swig_pyapi.SW_SD_CATEGORY_CSV_HEADER, swig_pyapi.SW_SD_TYPE_CSV_FAMILY_BACKLOAD),
                          (swig_pyapi.SW_SD_CATEGORY_CSV_HEADER, swig_pyapi.SW_SD_TYPE_CSV_FAMILY_MATCH),
                          (swig_pyapi.SW_SD_CATEGORY_CURRENCIES, swig_pyapi.SW_SD_TYPE_CURRENCIES),
                          (swig_pyapi.SW_SD_CATEGORY_XML_VERSIONS, swig_pyapi.SW_SD_TYPE_SWML_VERSIONS),
                          (swig_pyapi.SW_SD_CATEGORY_XML_VERSIONS, swig_pyapi.SW_SD_TYPE_SWDML_VERSIONS),
                          (swig_pyapi.SW_SD_CATEGORY_XML_VERSIONS, swig_pyapi.SW_SD_TYPE_FPML_VERSIONS),
                          (swig_pyapi.SW_SD_CATEGORY_CSV_REPORTING_COLUMNS, swig_pyapi.SW_SD_TYPE_CSV_REPORTING_COLUMNS),
                          (swig_pyapi.SW_SD_CATEGORY_ELIGIBILITY, swig_pyapi.SW_SD_TYPE_ELIGIBILITY_TYPES),
                          (swig_pyapi.SW_SD_CATEGORY_XML, swig_pyapi.SW_SD_TYPE_XML_TYPES),
                          (swig_pyapi.SW_SD_CATEGORY_TRADEID, swig_pyapi.SW_SD_TYPE_TRADEID_TYPES),
                          # Undocumented cases
                          ('CALENDAR', 'GBLO'),
                          ('HOLIDAYCENTRE', 'USD'),
                          ('SPOTDAYS', 'USD'),
                          ('SERVERTIME', 'Unused'),
                          ]
        no_ws = re.compile(r'[ \t]+')
        for cat, typ in valid_sd_cases:
            sd = sender.GetStaticData(cat, typ)
            sd_no_ws = no_ws.sub('', sd)
            self.assertEqual(sd, sd_no_ws)  # Sould be no whitespace

        # SW_GetErrorDescription
        self.assertAPIError(sender.GetErrorDescription, (7,), swig_pyapi.SWERR_BadParameter)  # Unknown code
        sender.GetErrorDescription(swig_pyapi.SWERR_Success)  # Should work OK

        txml = self.readSrcFile('sample_trades/valid/swdml/4.2/SingleCurrencyInterestRateSwap/o_USD_CLIENTCLEAR.xml.swdml.xml')
        txml_otc = self.readSrcFile('sample_trades/valid/swdml/4.9/Offline_Trade_Credit/NC_MW_019A_Detail_OR_CDS-Single-Name_SNAC.xml.swdml.xml')
        txml_other_type = self.readSrcFile('sample_trades/valid/swdml/4.2/CapFloor/o_CAP_JPY_BUY.xml.swdml.xml')
        txml_short = self.readSrcFile('sample_trades/valid/sf_swdml/4.2/Irs/sfBug26997.xml.swdml.xml')
        txml_swaption = self.readSrcFile('sample_trades/valid/swdml/4.2/Swaption/o_SWAPTION_USD_BUY_PAYERS.xml.swdml.xml')
        txml_cds = self.readSrcFile('sample_trades/valid/swdml/4.6/CDS_Master/CDSMaster_STEC_10Y_25bps_Upfront_SubRO.xml.swdml.xml')
        txml_brokered = self.readSrcFile('sample_trades/valid/swbml/4.2/Swaption/o_SWAPTION_USD_PAYERS_SWBML_42.xml.swbml.xml')
        brokeredXml = ReaddressBrokeredDeal(txml_brokered, self.broker, sender, receiver)
        brokeredXml, brokerId = InstallNewBrokeredDealId(brokeredXml)
        dealXml = ReaddressDirectDeal(txml, sender, receiver)
        otherTypeXml = ReaddressDirectDeal(txml_other_type, sender, receiver)
        swaptionXml = ReaddressDirectDeal(txml_swaption, sender, receiver)
        eqdXml = ReaddressDirectDeal(txml_cds, sender, receiver)
        eqShSwpXml = self.readSrcFile('sample_trades/valid/swdml/4.9/Equity_Share_Swap/1859273_SWDML.xml.swdml.xml')

        unknown_dvh = '1234567890123456789012345678901234567890123456789012345678901234'
        invalid_dvhs = [[None, '', 'not hex'],
                        swig_pyapi.SWERR_UnknownDeal, [unknown_dvh]]
        not_xmls = [[None, ''],
                    swig_pyapi.SWERR_InvalidXML, ['not xml', '<PrivateData>']]
        invalid_xmls = not_xmls + [['<WrongType/>']]

        # Hmm. Unlike broker recipient xml, user and group ids are both
        # optional in the dealer recipient xml dtd. Except if you don't pass
        # either the c++ returns SWERR_NoRecipients. So they are actually
        # exactly the same, except the code to process each is different.
        noOneRXml = '<Recipient id="_0"><ParticipantId>ONBBKB</ParticipantId></Recipient>'
        badPartRXml = '<Recipient id="_0"><ParticipantId>IDontExist</ParticipantId></Recipient>'
        badUserRXml = '<Recipient id="_0"><ParticipantId>ONBBKB</ParticipantId><UserId>IDontExist</UserId></Recipient>'
        badGroupRXml = '<Recipient id="_0"><ParticipantId>ONBBKB</ParticipantId><GroupId>IDontExist</GroupId></Recipient>'

        pbXml = Print(dealXml)
        pbXml = ReaddressDirectDeal(pbXml, sender, receiver, self.incoming)
        pbXml = AddGiveUpXML(pbXml)

        shortXml = Parse(txml_short)

        novationXml = Print(dealXml)
        novationXml = ReaddressNovationDeal(novationXml, sender, self.incoming, receiver)
        recipXml = GetNovationRecipientsXml(novationXml, sender, self.incoming, receiver)

        novationXmlOtc = ReaddressNovationDeal(txml_otc, sender, self.incoming, receiver)

        # SW_SubmitBackloadDeal, SW_SubmitNewDirectDeal
        submit_rxml_cases = [swig_pyapi.SWERR_NoRecipients, (noOneRXml,),
                             swig_pyapi.SWERR_UnknownParticipant, (badPartRXml,),
                             swig_pyapi.SWERR_UnknownUserOrGroup, (badUserRXml, badGroupRXml)]
        dealXml_AI = ReaddressDirectDeal(txml, self.send_AI, self.recv_AI)
        for fun in (self.send_AI.SubmitBackloadDeal, sender.SubmitNewDirectDeal):
            direct = 'Direct' in fun.__name__
            dvh = self.genericParamTest(fun, (dealXml if direct else dealXml_AI,
                                              PrivateData(sender, swPrivateTradeId=GenerateNewBrokeredDealId()),
                                              receiver if direct else self.recv_AI, ""),
                                        invalid_xmls + [(pbXml, novationXml, shortXml)],
                                        invalid_xmls + [(PrivateData(sender, swAdditionalField={'sequence':51, 'text':''}).toxml()),  # 51st additional field can't be empty - it's T/F only
                                                      swig_pyapi.SWERR_InvalidDeal,  # not client clearing deal - this field is not allowed
                                                      (PrivateData(sender, swClearingBrokerId='ONBBKLEB1'),)],
                                        invalid_xmls + submit_rxml_cases,
                                        check_correct=True)  # Need a direct deal to work on, so store dvh

        swPD_AI = PrivateData(self.send_AI, swPrivateTradeId=GenerateNewBrokeredDealId())
        self.send_AI.SubmitBackloadDeal(dealXml_AI, swPD_AI, self.recv_AI, '')
        self.assertAPIError(self.send_AI.SubmitBackloadDeal, (dealXml_AI, swPD_AI, self.recv_AI, ''), swig_pyapi.SWERR_BackloadedTradeAlreadyExists)
        self.assertAPIError(self.send_AI.SubmitBackloadDeal, (dealXml_AI, swPD_AI, receiver, ''), swig_pyapi.SWERR_CanOnlySubmitToMatcher)

        # SW_SubmitNewDirectDeal for Equity Share Swap with PrivateData attributes that are not present in Equity Share Swaps
        txml_ess = self.readSrcFile('sample_trades/valid/swdml/4.9/Equity_Share_Swap/1859273_SWDML.xml.swdml.xml')
        essXml = ReaddressDirectDeal(txml_ess, sender, receiver)

        def MakeNormalisation(a, b, c, d):
            return swNormalisation(swNormalisationDate=a, swOriginalTradeDate=b, swOriginalEffectiveDate=c, swOriginalTerminationDate=d)
        self.genericParamTest(sender.SubmitNewDirectDeal, (essXml, PrivateData(), receiver, ''), [],
                              (swig_pyapi.SWERR_InvalidXML, (PrivateData(sender, swNormalisation=MakeNormalisation('2010-01-01', '2010-01-02', '2010-01-03', '2010-01-04')),
                                                             PrivateData(sender, swNormalisation=MakeNormalisation('', '2010-01-02', '2010-01-03', '2010-01-04')),
                                                             PrivateData(sender, swBatchId="37415"),
                                                             # additional fields: "maximum length: 2000":
                                                                 PrivateData(sender, swAdditionalField={'sequence': 1, 'text': 'a' * 2001}).toxml(),)))

        # Empty values should be allowed...
        sender.SubmitNewDirectDeal(essXml, PrivateData(sender, swPrivateTradeId=''), receiver, '')
        # ... unless unsupported by the product type
        self.assertAPIError(sender.SubmitNewDirectDeal, (essXml, PrivateData(sender, swNormalisation=MakeNormalisation('', '', '', '')), receiver, ''), swig_pyapi.SWERR_InvalidXML)

        # Bug 44300 Users/groups should only be present in UserId/GroupId.
        userAsGroupRXml = '<Recipient id="_0"><ParticipantId>ONBBKB</ParticipantId><GroupId>bug31540recv</GroupId></Recipient>'
        groupAsUserRXml = '<Recipient id="_0"><ParticipantId>ONBBKB</ParticipantId><UserId>ONBbkintB1</UserId></Recipient>'
        for bug44300_xml in [userAsGroupRXml, groupAsUserRXml]:
            self.assertAPIError(sender.SubmitNewDirectDeal, (essXml, PrivateData(), bug44300_xml, ''), swig_pyapi.SWERR_UnknownUserOrGroup)

        # SW_SubmitNewBackloadAndNovateDeal
        self.genericParamTest(self.sender.SubmitNewBackloadAndNovateDeal, (novationXmlOtc, PrivateData(), recipXml, ''),
                              invalid_xmls + [(shortXml, dealXml),
                                              # FIXME?: NoTradeProductPerm is a bit misleading here..
                                              swig_pyapi.SWERR_NoTradeProductPerm, (novationXml,)],
                              invalid_xmls, invalid_xmls,
                              check_correct=True)

        # needed for exercise etc.
        swaption_dvh = sender.SubmitNewDirectDeal(swaptionXml, PrivateData(), receiver, "")
        # Test purging a deal using the telemetry purge call.
        sender.SendTelemetry(TelemetryCommand('Purge', swaption_dvh))

        # MWDEV-27235
        self.assertAPIError(getattr(sender, 'DealUpdate'),
                            (swaption_dvh, SinkUpdate(swPrivateData(swBatchId='42')).toxml()),
                            swig_pyapi.SWERR_InvalidDeal,
                            lambda ex: ('Private Batch ID is not supported for Swaption' in ex.specifics))

        # SW_SubmitNewMatchDeal
        # Swaption Match Deal needed for SubmitMatch* tests
        swaptionXml_AI = ReaddressDirectDeal(txml_swaption, self.recv_AI, sender)
        match_swaption_dvh = self.genericParamTest(self.recv_AI.SubmitNewMatchDeal, (swaptionXml_AI, PrivateData(), sender, ""),
                                    # SWDT_Match && ShortFormInput && SWML is not allowed:
                                    invalid_xmls + [(txml_short,)],
                                    invalid_xmls, invalid_xmls + submit_rxml_cases,
                                    check_correct=True)

        # SW_MatchUpdate
        self.genericParamTest(self.recv_AI.MatchUpdate, (match_swaption_dvh, None, PrivateData(), ''),
                                  invalid_dvhs,
                                  # don't check empty xml - it's optional:
                                  invalid_xmls[1:] + \
                                  # SWDT_Match && ShortFormInput && SWML is not allowed
                                  [swig_pyapi.SWERR_InvalidXML, (txml_short,)],
                                  invalid_xmls,
                                  # Bug 34482: Empty SWML should return input DVH
                                  check_correct=True)

        # SW_SubmitDraftNewDeal
        self.genericParamTest(sender.SubmitDraftNewDeal, (dealXml, PrivateData(), None, ""),
                              invalid_xmls, invalid_xmls,
                              invalid_xmls[1:] + submit_rxml_cases,  # empty recipient is allowed for draft - don't test here
                              check_correct=True)
        # Addressed draft deal needed for draft actions testing
        draft_dvh = sender.SubmitDraftNewDeal(dealXml, PrivateData(), receiver, "")
        draft_dvh_mi = self.send_MI.SubmitDraftNewDeal(dealXml, PrivateData(), receiver, "")
        self._mi_replace_args[draft_dvh] = draft_dvh_mi

        # various other deals needed for tests later
        cds_dvh = sender.SubmitNewDirectDeal(eqdXml, PrivateData(), receiver, "")
        brokered_dvh = self.broker.SubmitNewBrokeredDeal(sender, receiver, brokeredXml)

        recXml = GetRecipientsXml( \
                            [GetRecipientXml("partyB", receiver.participantId, receiver.userName),
                             GetRecipientXml("partyC", self.incoming.participantId, self.incoming.userName)])
        pb_draft_dvh = sender.SubmitDraftNewPrimeBrokerDeal(pbXml, PrivateData(), recXml, "")
        pb_draft_dvh_mi = self.send_MI.SubmitDraftNewPrimeBrokerDeal(pbXml, PrivateData(), recXml, "")
        self._mi_replace_args[pb_draft_dvh] = pb_draft_dvh_mi
        pb_dvh = sender.SubmitNewPrimeBrokerDeal(pbXml, PrivateData(), recXml, "")
        pbId, _, _, _ = sender.DealGetIDVersionsAndSide(pb_dvh)
        appId, major, private, side = sender.DealGetIDVersionsAndSide(dvh)
        cdsId = sender.DealGetIDVersionsAndSide(cds_dvh)[0]
        swaptionId = sender.DealGetIDVersionsAndSide(swaption_dvh)[0]
        brokeredId = self.broker.GetSwapsWireIDfromBrokerID(brokerId)
        rec_dvh = receiver.waitFor({'dealId': appId, 'newState': swig_pyapi.SWDS_PendingDirectDealWithMe})['dvh']
        rec_pb_dvh = self.receiver.waitFor({'dealId': pbId, 'newState': swig_pyapi.SWDS_PendingDirectDealWithMe})['dvh']
        inc_pb_dvh = self.incoming.waitFor({'dealId': pbId, 'newState': swig_pyapi.SWDS_PendingDirectDealWithMe})['dvh']

        # Bug 40642 add some checking for more sensible error code here when it's implemented
        swaption_rec_dvh = receiver.waitFor({'dealId': swaptionId, 'newState': swig_pyapi.SWDS_PendingDirectDealWithMe})['dvh']
        self.assertAPIError(self.recv_AI.SubmitMatchExercise,
                            (swaption_rec_dvh, GetPhysicalExerciseXml(self.recv_AI), PrivateData(), sender, ''),
                            swig_pyapi.SWERR_ActionUnavailable)

        self.assertAPIError(sender.SubmitExercise, (swaption_dvh, GetPhysicalExerciseXml(receiver, oneStep=False),
                                                    PrivateData(), receiver, ''),
                            swig_pyapi.SWERR_ActionUnavailable)

        # two PBs - needed to test RecipientMismatch
        pbXml_4 = Print(dealXml)
        pbXml_4 = ReaddressDirectDeal(pbXml_4, sender, receiver, self.incoming, self.incoming)
        pbXml_4 = AddGiveUpXML(pbXml_4, dealerPB='D')

        _recXml_4 = lambda partyD: GetRecipientsXml(
            [GetRecipientXml("partyB", receiver.participantId, receiver.userName),
             GetRecipientXml("partyC", self.incoming.participantId, self.incoming.userName),
             GetRecipientXml("partyD", partyD.participantId, partyD.userName)])
        recXml_4 = _recXml_4(self.incoming)
        recXml_4_mm = _recXml_4(sender)  # wrong recipients (_mm -> mismatch) - also for amending

        for fun in (sender.SubmitNewPrimeBrokerDeal, sender.SubmitDraftNewPrimeBrokerDeal,
                    sender.SubmitPrimeBrokerAmendment, sender.DealAmendDraftPrimeBroker):
            invalid_recs = invalid_xmls[1:] if ('Draft' in fun.__name__) else invalid_xmls
                           # ^- remove empty cases for draft - recXml is optional for draft
            action = 'Amend' if ('Amend' in fun.__name__) else 'Submit'
            valid = (pbXml_4, PrivateData(), recXml_4, "")
            invalid = (invalid_xmls + [[txml_short], swig_pyapi.SWERR_InvalidXML, [dealXml]],
                                                     # ^- try submitting/amending PB deal using plain direct deal
                       invalid_xmls,
                       invalid_recs + [swig_pyapi.SWERR_RecipientMismatch, [recXml_4_mm]])
            if action == 'Amend':
                # amend requires DVH
                valid = (pb_draft_dvh if ('Draft' in fun.__name__) else pb_dvh,) + valid
                invalid = (invalid_dvhs + ([swig_pyapi.SWERR_ActionUnavailable, [draft_dvh]] \
                                           if ('Draft' in fun.__name__) else []),) + invalid
            self.genericParamTest(fun, valid, *invalid,
                                  check_correct=(action == 'Submit'))  # submitting to make sure args are correct here shouldn't hurt

        self.genericParamTest(sender.SubmitUnderlying, (swaption_dvh, dealXml, PrivateData(), receiver, ''),
                              invalid_dvhs + [[dvh]],  # dvh is not a swaption's dvh
                              invalid_xmls + [[txml_short]],
                              invalid_xmls, invalid_xmls)

        # SW_DealTransferAffirm
        self.genericParamTest(receiver.DealTransferAffirm, (dvh,), invalid_dvhs)

        # SinkUpdate XMLs (used below)
        def PDSU(*args, **kwargs):
            return SinkUpdate(swPrivateData(*args, **kwargs)).toxml()

        def BASU(*args, **kwargs):
            return PDSU(swBrokerageAmount(*args, **kwargs))

        good_su_xml = PDSU(swSendForClearing=True)
        bad_su_xml_1 = PDSU(swSendForClearing='foo')
        bad_su_xml_2 = PDSU(swNettingString='x' + 'x' * swig_pyapi.NETTINGSTRING_MAXLEN)
        bad_su_xml_3 = PDSU(swClearingBrokerId='x' + 'x' * swig_pyapi.PARTYID_MAXLEN)
        bad_su_xml_4 = PDSU(swPrivateFundId='x' + 'x' * swig_pyapi.PARTYID_MAXLEN)
        bad_su_xml_5 = PDSU(swClearingBatchId='x' + 'x' * swig_pyapi.PARTYID_MAXLEN)
        bad_su_xml_6 = PDSU(swMarginRunPreference='x' + 'x' * swig_pyapi.PARTYID_MAXLEN)
        bad_su_xml_7 = PDSU(swPrivateBookingState='x' + 'x' * swig_pyapi.BKSTATE_MAXLEN)
        bad_su_xml_8 = PDSU(swPrivateBookingState='Pending')
        bad_su_xml_9 = PDSU(swPrivateBookingState='Withdrawn')
        bad_su_xml_A = PDSU(swPrivateBookingState='Done')
        bad_su_xml_B = PDSU(swPrivateBookingState='Not Picked Up')
        bad_su_xml_C = PDSU(swPrivateDealSinkConfirmation='x' + 'x' * swig_pyapi.SINKCONF_MAXLEN)
        bad_su_xml_D = PDSU(swTradingBookId='x' + 'x' * swig_pyapi.BOOKID_MAXLEN)
        bad_su_xml_E = PDSU(swBrokerPartyId='x' + 'x' * swig_pyapi.PARTYID_MAXLEN)
        bad_su_xml_F = PDSU(swPrivateTradeId='x' + 'x' * swig_pyapi.TRADEID_MAXLEN)
        bad_su_xml_G = PDSU(swPrivateDealSinkComment='x' + 'x' * swig_pyapi.COMMENT_MAXLEN)
        bad_su_xml_H = PDSU(swInterOpTradeId='x' + 'x' * swig_pyapi.INTEROPID_MAXLEN)
        bad_su_xml_I = PDSU(swOtherPartyInterOpTradeId='x' + 'x' * swig_pyapi.INTEROPID_MAXLEN)
        bad_su_xml_J = PDSU(swSalesCredit='x' + 'x' * swig_pyapi.SALESCREDIT_MAXLEN)
        bad_su_xml_K = PDSU(swSalesCredit=' ')
        bad_su_xml_L = PDSU(swSalesCredit='-1')
        bad_su_xml_M = PDSU(swBatchId=';')
        bad_su_xml_Q = PDSU(swAdditionalField={'sequence': 1, 'text': 'x' + 'x' * swig_pyapi.ADDITIONALFIELD_MAXLEN})
        bad_su_xml_R = PDSU(swAdditionalField={'sequence': 0, 'text': ''})
        bad_su_xml_S = PDSU(swAdditionalField={'sequence': 60, 'text': ''})  # empty boolean values not allowed - only T/F (F means clear)
        bad_su_xml_N = BASU(currency='x' + 'x' * swig_pyapi.BRCURR_MAXLEN)
        bad_su_xml_O = BASU(currency='foo', amount='1' + '0' * swig_pyapi.BRAMOUNT_MAXLEN)
        bad_su_xml_P = BASU(currency='foo', amount=' ')

        # this is valid as per schema, just not valid in business logic terms
        valid_xmls = set([bad_su_xml_S])

# commented out since the DB is now returning PasswordInHistory for some tests
        # SW_ChangePassword
#        for bad_user in [ None, '' ]:
#            self.assertAPIError(sender.ChangePassword, (bad_user, 'bug31540send', 'bug31540send'), swig_pyapi.SWERR_BadParameter)
#
#        for bad_pwd in [ None, '', 'a' * 41 ]:
#            self.assertAPIError(sender.ChangePassword, (sender.userId, bad_pwd, 'bug31540send'), swig_pyapi.SWERR_BadParameter)

#        for id,password in { 'no_such_user': 'bug31540send',
#                             'bug31540send': 'bad password' }.iteritems():
#            self.assertAPIError(sender.ChangePassword, (sender.userId, 'not my password', 'bug31540send'), swig_pyapi.SWERR_WrongUsernameOrPassword)

#        for bad_pwd in [ None, '', 'a' * 41 ]:
#            self.assertAPIError(sender.ChangePassword, (sender.userId, 'bug31540send', bad_pwd), swig_pyapi.SWERR_BadParameter)

        su_cases = {None: swig_pyapi.SWERR_BadParameter,
                     '': swig_pyapi.SWERR_BadParameter,
                     'not xml': swig_pyapi.SWERR_InvalidXML,
                     '<WrongType/>': swig_pyapi.SWERR_InvalidXML,
                     '<SinkUpdate/>': swig_pyapi.SWERR_InvalidXML,
                     '<SinkUpdate>': swig_pyapi.SWERR_InvalidXML,
                     bad_su_xml_1: swig_pyapi.SWERR_InvalidXML,
                     bad_su_xml_2: swig_pyapi.SWERR_InvalidXML,
                     bad_su_xml_3: swig_pyapi.SWERR_InvalidXML,
                     bad_su_xml_4: swig_pyapi.SWERR_InvalidXML,
                     bad_su_xml_5: swig_pyapi.SWERR_InvalidXML,
                     bad_su_xml_6: swig_pyapi.SWERR_InvalidXML,
                     bad_su_xml_7: swig_pyapi.SWERR_InvalidXML,
                     bad_su_xml_8: swig_pyapi.SWERR_InvalidXML,
                     bad_su_xml_9: swig_pyapi.SWERR_InvalidXML,
                     bad_su_xml_A: swig_pyapi.SWERR_InvalidXML,
                     bad_su_xml_B: swig_pyapi.SWERR_InvalidXML,
                     bad_su_xml_C: swig_pyapi.SWERR_InvalidXML,
                     bad_su_xml_D: swig_pyapi.SWERR_InvalidXML,
                     bad_su_xml_E: swig_pyapi.SWERR_InvalidXML,
                     bad_su_xml_F: swig_pyapi.SWERR_InvalidXML,
                     bad_su_xml_G: swig_pyapi.SWERR_InvalidXML,
                     bad_su_xml_H: swig_pyapi.SWERR_InvalidXML,
                     bad_su_xml_I: swig_pyapi.SWERR_InvalidXML,
                     bad_su_xml_J: swig_pyapi.SWERR_InvalidXML,
                     bad_su_xml_K: swig_pyapi.SWERR_InvalidXML,
                     bad_su_xml_L: swig_pyapi.SWERR_InvalidXML,
                     bad_su_xml_M: swig_pyapi.SWERR_InvalidXML,
                     bad_su_xml_N: swig_pyapi.SWERR_InvalidXML,
                     bad_su_xml_O: swig_pyapi.SWERR_InvalidXML,
                     bad_su_xml_P: swig_pyapi.SWERR_InvalidXML,
                     bad_su_xml_Q: swig_pyapi.SWERR_InvalidXML,
                     bad_su_xml_R: swig_pyapi.SWERR_InvalidXML,
                     bad_su_xml_S: swig_pyapi.SWERR_InvalidDeal, }

        # SW_DealUpdate
        # SW_DealUpdatePrivateDataEx - deprecated
        # SW_DealUpdatePrivateData - deprecated
        for fun in ('DealUpdate', 'DealUpdatePrivateDataEx', 'DealUpdatePrivateData'):
            for bad_dvh in [None, '', 'not hex']:
                self.assertAPIError(getattr(sender, fun), (bad_dvh, good_su_xml), swig_pyapi.SWERR_BadParameter)

            self.assertAPIError(getattr(sender, fun), (unknown_dvh, good_su_xml), swig_pyapi.SWERR_UnknownDeal)

            for pdxml, err in su_cases.iteritems():
                self.assertAPIError(getattr(sender, fun), (dvh, pdxml), err)

            self.assertAPIError(getattr(self.broker, fun),
                                (brokered_dvh, good_su_xml),
                                swig_pyapi.SWERR_WrongUserType)

        id, major_exact, private, side = sender.DealGetIDVersionsAndSide(dvh)
        major = private = swig_pyapi.SWS_LATESTVERSION

        invalid_dealids = (swig_pyapi.SWERR_BadParameter, (-1,),
                           swig_pyapi.SWERR_UnknownDeal, (99999999999999999,))
        invalid_majors = (swig_pyapi.SWERR_BadParameter, (-10,),
                          swig_pyapi.SWERR_UnknownDeal, (100, 9999999))
        invalid_update_majors = (swig_pyapi.SWERR_BadParameter, (-10, swig_pyapi.SWS_LATESTVERSION),
                                 swig_pyapi.SWERR_UnknownDeal, (100, 9999999))
        invalid_privates = (swig_pyapi.SWERR_BadParameter, (-10,),
                            swig_pyapi.SWERR_InvalidPrivateVersion, (100,))
        invalid_sides = ((-20, swig_pyapi.SWS_ALLSIDES), swig_pyapi.SWERR_InvalidSide, (100,))

        # SW_DealSinkUpdatePrivateData - deprecated
        # Note that swig_pyapi.SWS_LATESTVERSION is not valid for this function
        self.genericParamTest(sender.DealSinkUpdatePrivateData, (id, major_exact, private, side, good_su_xml),
                              invalid_dealids, invalid_update_majors, invalid_privates, invalid_sides)

        for pdxml, err in su_cases.iteritems():
            self.assertAPIError(sender.DealSinkUpdatePrivateData, (id, major_exact, private, side, pdxml), err)

        # SW_DealSinkUpdatePrivateData with a brokered deal - deprecated
        self.assertAPIError(self.broker.DealSinkUpdatePrivateData,
                            (brokeredId, 1, 1, swig_pyapi.SWS_MYSIDE, good_su_xml),
                            swig_pyapi.SWERR_WrongUserType)

        # SW_GetBrokerClearingStatus
        # Invalid XML which should have brokeredId in it as tradeId
        self.assertAPIError(self.broker.GetBrokerClearingStatus,
                            ("<BrokerClearingStatusQuery><tradeId></tradeId></BrokerClearingStatusQuery>",),
                            swig_pyapi.SWERR_InvalidXML)

        # SW_BatchGetOutstanding
        # batchName is optional, but must be <= 240 chars
        self.assertAPIError(sender.BatchGetOutstanding, ('a' * 241,), swig_pyapi.SWERR_BadParameter)

        # SW_BatchGetDetails
        ret = sender.BatchGetDetails(-1)  # Note this doesn't return SWERR_InvalidBatchID
        self.assertEqual(ret, '<?xml version="1.0" encoding="iso-8859-1" standalone="no" ?><BulkActions/>')

        # SW_BatchAck
        self.assertAPIError(sender.BatchAck, (-1,), swig_pyapi.SWERR_InvalidBatchID)

        # SW_RegisterBatchCallback has no bad inputs possible
        ret = sender.RegisterBatchCallback(None)

        # SW_DealGetPrivateBookingState, SW_DealGetAllVersionHandles
        # FIXME: DealGetAllVersionHandles looks the deal up in the cache and thus it
        # can't return SWERR_InvalidSide for side=100. Thats a bit rubbish.
        for fun in (sender.DealGetPrivateBookingState,
                    sender.DealGetAllVersionHandles):
            self.genericParamTest(fun, (id, major, side),
                                  invalid_dealids, invalid_majors,
                                  ((-20,) + (() if 'AllV' in fun.__name__
                                             # only DealGetAllVersionHandles
                                             # accepts SWS_ALLSIDES
                                             else (swig_pyapi.SWS_ALLSIDES,)),
                                   swig_pyapi.SWERR_UnknownDeal, (100,)))

        # SW_DealGetVersionHandle - comprehensive id/version/side testing
        self._testDealGetVersionHandle(id, sender, receiver, self.incoming)
        # FIXME: This looks the deal up in the cache and thus it
        # can't return SWERR_InvalidSide for side=100. Thats a bit rubbish.
        self.genericParamTest(sender.DealGetVersionHandle, (id, major, private, side),
                              invalid_dealids, invalid_majors, invalid_privates,
                              [(-20, swig_pyapi.SWS_ALLSIDES),
                               swig_pyapi.SWERR_UnknownDeal, (100,)])

        # SW_DealSinkGetSWML, SW_DealGetSWML2
        for fun in (sender.DealSinkGetSWML, sender.DealGetSWML2):
            self.genericParamTest(fun, ('9999.0', id, major, side),
                                   ((None, '', '55.5'),
                                    # Valid but unsupported version:
                                    swig_pyapi.SWERR_UnsupportedXmlVersion, ('5.0',)),
                                   invalid_dealids, invalid_majors, invalid_sides)

        # Invalid deal ids, see bug 35702
        for bad_id, err in {0: swig_pyapi.SWERR_UnknownDeal,
                            -1: swig_pyapi.SWERR_BadParameter}.iteritems():
            self.assertAPIError(sender.DealSinkGetSWML, ('9999.0', bad_id, -1, -1), err)

        # SW_DealGetSWDML, SW_DealGetUnderlyingDealSWDML
        for fn in [sender.DealGetSWDML, sender.DealGetUnderlyingDealSWDML]:
            for bad_ver in [None, '', '55.5']:
                self.assertAPIError(fn, (bad_ver, dvh), swig_pyapi.SWERR_BadParameter)

            # Valid but unsupported version
            err = swig_pyapi.SWERR_UnsupportedXmlVersion
            # FIXME test DealGetUnderlyingDealSWDML with an exercised swaption.
            if fn.__name__ == 'DealGetUnderlyingDealSWDML':
                # FIXME: This doesn't seem right, the deal is valid, theres just
                # no underlying deal. Maybe unsupported product type would be better?
                err = swig_pyapi.SWERR_UnknownDeal
            elif serverValidation:
                # If server validation is enabled, an internal error is thrown.
                err = swig_pyapi.SWERR_InternalError
            self.assertAPIError(fn, ('4.7', dvh), err)

            for bad_dvh in [None, '', 'not hex']:
                self.assertAPIError(fn, (swig_pyapi.SWDML_3_0, bad_dvh), swig_pyapi.SWERR_BadParameter)

            self.assertAPIError(fn, (swig_pyapi.SWDML_3_0, unknown_dvh), swig_pyapi.SWERR_UnknownDeal)

        # SW_DealGetSWML, SW_DealSinkDVHGetSWML
        for fn in [sender.DealGetSWML, sender.DealSinkDVHGetSWML]:
            for bad_ver in [None, '', '55.5']:
                self.assertAPIError(fn, (bad_ver, dvh), swig_pyapi.SWERR_BadParameter)

            # Valid but unsupported version
            self.assertAPIError(fn, (swig_pyapi.SWML_5_0, dvh), swig_pyapi.SWERR_UnsupportedXmlVersion)

            for bad_dvh in [None, '', 'not hex']:
                self.assertAPIError(fn, ('9999.0', bad_dvh), swig_pyapi.SWERR_BadParameter)

            self.assertAPIError(fn, ('9999.0', unknown_dvh), swig_pyapi.SWERR_UnknownDeal)

        # SW_DealSendChatMessage, SW_DealRequestRevision, SW_DealReject,
        # SW_DealRejectDK
        for fn in [sender.DealSendChatMessage, sender.DealRequestRevision,
                    sender.DealReject, sender.DealRejectDK]:
            for bad_dvh in [None, '', 'not hex']:
                self.assertAPIError(fn, (bad_dvh, 'random text'), swig_pyapi.SWERR_BadParameter)

            self.assertAPIError(fn, (unknown_dvh, 'ramdom text'), swig_pyapi.SWERR_UnknownDeal)

        # message text is optional, only test this for SW_DealSendChatMessage
        dvh = sender.DealSendChatMessage(dvh, None)

        # SW_SubmitValuationReport/SW_RequestValuationReport have their own tests

        # SW_MatchDelete/SW_DealDeleteDraft/SW_Pull/SW_DealAcknowledge/
        # SW_DealContinueWithNoPrimeBroker, SW_DealGetInfo, SW_DealGetDealState,
        # SW_QueryDefaultMisMatch, SW_DealGetIDVersionsAndSide, SW_DealCompareClosestMatch
        # SW_DealWithdraw (takes a dvh when the user is a dealer)
        for fn in [sender.MatchDelete, sender.DealDeleteDraft, sender.DealPull,
                   sender.DealAcknowledge, sender.DealContinueWithNoPrimeBroker,
                   sender.DealGetInfo, sender.DealGetDealState,
                   sender.QueryDefaultMisMatch, sender.DealGetIDVersionsAndSide,
                   sender.DealWithdraw, sender.DealCompareClosestMatch,
                   sender.MatchPull, sender.MatchPush, ]:
            for bad_dvh in [None, '', 'not hex']:
                self.assertAPIError(fn, (bad_dvh,), swig_pyapi.SWERR_BadParameter)
            if fn.__name__ not in ['MatchDelete']:
                self.assertAPIError(fn, (unknown_dvh,), swig_pyapi.SWERR_UnknownDeal)

        # SW_DealCompare
        for bad_dvh in [None, '', 'not hex']:
            self.assertAPIError(sender.DealCompare, (bad_dvh, cds_dvh), swig_pyapi.SWERR_BadParameter)
            self.assertAPIError(sender.DealCompare, (cds_dvh, bad_dvh), swig_pyapi.SWERR_BadParameter)
        self.assertAPIError(sender.DealCompare, (unknown_dvh, cds_dvh), swig_pyapi.SWERR_UnknownDeal)
        self.assertAPIError(sender.DealCompare, (cds_dvh, unknown_dvh), swig_pyapi.SWERR_UnknownDeal)

        # SW_DealSuggestMatch
        eqShSwpXML_AI = ReaddressDirectDeal(eqShSwpXml, self.send_AI, self.recv_AI )
        suggest_match_dvh = self.genericParamTest(self.send_AI.SubmitNewMatchDeal, (eqShSwpXML_AI, PrivateData(), self.recv_AI, ""),
                                    # SWDT_Match && ShortFormInput && SWML is not allowed:
                                    invalid_xmls + [(txml_short,)],
                                    invalid_xmls, invalid_xmls + submit_rxml_cases,
                                    check_correct=True)

        for bad_dvh in [None, '', 'not hex']:
            self.assertAPIError(sender.DealSuggestMatch, (bad_dvh, suggest_match_dvh), swig_pyapi.SWERR_BadParameter)
            self.assertAPIError(sender.DealSuggestMatch, (suggest_match_dvh, bad_dvh), swig_pyapi.SWERR_BadParameter)
        self.assertAPIError(sender.DealSuggestMatch, (unknown_dvh, suggest_match_dvh), swig_pyapi.SWERR_UnknownDeal)
        self.assertAPIError(sender.DealSuggestMatch, (suggest_match_dvh, unknown_dvh), swig_pyapi.SWERR_UnknownDeal)

        self.assertAPIError(self.send_AI.MatchDelete, (unknown_dvh,), swig_pyapi.SWERR_UnknownDeal)
        self.assertAPIError(self.send_AI.MatchDelete, (dvh,), swig_pyapi.SWERR_ActionUnavailable)

        # MatchInfo
        self.assertAPIError(self.sender.DealGetMatchInfo, (unknown_dvh,), swig_pyapi.SWERR_InvalidPermissions)
        self.assertAPIError(self.sender.GetMatchInfo, (), swig_pyapi.SWERR_InvalidPermissions)

        # DealSetReportingStatus
        self.assertAPIError(self.sender.DealSetReportingStatus,
                (rsu.ReportingStatusUpdate(rsu.deal(dvh=dvh, reportTo='DTCC GTR', reportRegime='ODRF', regulator='Credit', requestType='DSMatch',
                                                    messageType='', status='Completed', bicFrom=self.sender.getALegalEntity(),
                                                    bicTo=self.receiver.getALegalEntity(), idValue='2', reportType='CONF',
                                                    transactionMode='New', transactionType='Trade')) , 0), swig_pyapi.SWERR_InvalidPermissions)

        self.assertAPIError(self.reporting.DealSetReportingStatus,
                (rsu.ReportingStatusUpdate(rsu.deal(dvh=dvh, reportTo='DTCC GTR', reportRegime='ODRF', regulator='Credit', requestType='DSMatch',
                                                    messageType='', status='Completed', bicFrom=self.reporting.getALegalEntity(),
                                                    bicTo=self.receiver.getALegalEntity(), idValue='2', reportType='CONF',
                                                    transactionMode='New', transactionType='Trade')) , 1), swig_pyapi.SWERR_BadParameter)

        for fn in [sender.DealDeleteDraft, sender.DealPull, sender.DealAcknowledge,
                    sender.DealContinueWithNoPrimeBroker, sender.DealGetInfo,
                    sender.DealGetDealState]:
            self.assertAPIError(fn, (unknown_dvh,), swig_pyapi.SWERR_UnknownDeal)

        # SW_GetActiveDealIds|DealInfo|Count have no parameters, so
        # just make sure calling them returns sensible values.
        orig_deal_count = sender.GetActiveDealCount()
        orig_deal_info = Parse(sender.GetActiveDealInfo())
        orig_deal_ids = sender.GetActiveDealIDs()[:-1].split('\n')
        self.assertEqual(len(orig_deal_info.xpath('//Deal')), orig_deal_count)
        self.assertEqual(len(orig_deal_ids), orig_deal_count)
        sender.SubmitNewDirectDeal(dealXml, PrivateData(), receiver, "")
        new_deal_count = sender.GetActiveDealCount()
        new_deal_info = Parse(sender.GetActiveDealInfo())
        new_deal_ids = sender.GetActiveDealIDs()[:-1].split('\n')
        self.assertEqual(len(new_deal_info.xpath('//Deal')), new_deal_count)
        self.assertEqual(new_deal_count, orig_deal_count + 1)
        self.assertEqual(len(new_deal_ids), orig_deal_count + 1)

        # SW_GetMyUserInfo has no parameters

        # SW_DealGetMySide
        self.genericParamTest(sender.DealGetMySide, (id, major),
                              invalid_dealids, invalid_majors)

        # SW_GetSWDMLfromSWML
        def MakeSWML(product=None, version=None):
            v = ''
            if version is not None:
                v = ' version="%s"' % version
            pt = ''
            if product is not None:
                pt = '<swProductType>%s</swProductType>' % product
            return '<SWML%s><swStructuredTradeDetails>%s</swStructuredTradeDetails></SWML>' % (v, pt)

        for swml, err in {
            None: swig_pyapi.SWERR_BadParameter,
            '': swig_pyapi.SWERR_BadParameter,
            'not xml': swig_pyapi.SWERR_InvalidXML,
            '<WrongType/>': swig_pyapi.SWERR_InvalidXML,
            MakeSWML(None, '4.2'): swig_pyapi.SWERR_InvalidXML,        # No product
            MakeSWML('', '4.2'): swig_pyapi.SWERR_InvalidXML,          # Empty product
            MakeSWML('invalid', '4.2'): swig_pyapi.SWERR_InvalidXML,   # Invalid product
            MakeSWML('Equity Index Option', None): swig_pyapi.SWERR_InvalidXML,  # No version
            MakeSWML('Equity Index Option', ''): swig_pyapi.SWERR_InvalidXML,   # Empty version
            MakeSWML('Equity Index Option', '4.2'): swig_pyapi.SWERR_UnsupportedXmlVersion,  # Unsupported version
            }.iteritems():
            self.assertAPIError(sender.GetSWDMLfromSWML, (swml,), err)

        # SW_GetLongFromShortSWDML
        for sfxml, err in {None: swig_pyapi.SWERR_BadParameter,
                           '': swig_pyapi.SWERR_BadParameter,
                           'not xml': swig_pyapi.SWERR_InvalidXML}.iteritems():
            self.assertAPIError(sender.GetLongFromShortSWDML, (sfxml, receiver), err)

        sfxml = self.readSrcFile("sample_trades/valid/sf_swdml/4.2/Irs/sfBug26997.xml.swdml.xml")
        for rxml, err in {None: swig_pyapi.SWERR_BadParameter,
                         '': swig_pyapi.SWERR_BadParameter,
                         'not xml': swig_pyapi.SWERR_InvalidXML}.iteritems():
            self.assertAPIError(sender.GetLongFromShortSWDML, (sfxml, rxml), err)

        # Note: succeeds with correct rxml
        lfxml = sender.GetLongFromShortSWDML(sfxml, receiver)

        # SW_GetLongFromShortSWDMLEx
        for sfxml, err in {None: swig_pyapi.SWERR_BadParameter,
                          '': swig_pyapi.SWERR_BadParameter,
                          'not xml': swig_pyapi.SWERR_InvalidXML,
                          dealXml: swig_pyapi.SWERR_InvalidXML}.iteritems():
            self.assertAPIError(sender.GetLongFromShortSWDMLEx, (sfxml, receiver, swig_pyapi.SWML_4_2), err)

        sfxml = self.readSrcFile("sample_trades/valid/sf_swdml/3.0/Irs/GBP.xml.swdml.xml")
        sfxml = ReaddressDirectDeal(sfxml, sender, receiver)
        for rxml, err in {None: swig_pyapi.SWERR_BadParameter,
                         '': swig_pyapi.SWERR_BadParameter,
                         'not xml': swig_pyapi.SWERR_InvalidXML}.iteritems():
            self.assertAPIError(sender.GetLongFromShortSWDMLEx, (sfxml, rxml, swig_pyapi.SWML_4_2), err)

        for swdmlV, err in {None: swig_pyapi.SWERR_BadParameter,
                            '': swig_pyapi.SWERR_BadParameter,
                            '1.9': swig_pyapi.SWERR_BadParameter,
                            # Valid but unsupported version
                            '4.7': swig_pyapi.SWERR_InternalError if serverValidation else swig_pyapi.SWERR_UnsupportedXmlVersion
                          }.iteritems():
            self.assertAPIError(sender.GetLongFromShortSWDMLEx, (sfxml, receiver, swdmlV), err)

        # Note: succeeds with correct swdmlVersion
        lxml = sender.GetLongFromShortSWDMLEx(sfxml, receiver, swig_pyapi.SWML_4_2)

        # SW_GetLegalEntities, SW_SetMyInterestGroups
        for fn in [sender.GetLegalEntities, sender.SetMyInterestGroups]:
            for lxml, err in {None: swig_pyapi.SWERR_BadParameter,
                              '': swig_pyapi.SWERR_BadParameter,
                              'not xml': swig_pyapi.SWERR_InvalidXML}.iteritems():
                self.assertAPIError(fn, (lxml,), err)

        # SW_GetMyInterestGroups/SW_GetMyBooks have no parameters

        # SW_QueryDeals
        # see loop below for comments describing expected contents of this tuple
        qd_cases = \
            ((None, swig_pyapi.SWERR_BadParameter),
             ('', swig_pyapi.SWERR_BadParameter),
             ('not xml',),
             ('<WrongType/>',),
             ('<DealInfoQuery><UnknownElement/></DealInfoQuery>',),
             ('<SinkQuery><UnknownElement/></SinkQuery>',),

             # End date before start date
             (SinkQuery(ActivityStartDate='20100215', ActivityEndDate='20100214'),),
             (DealInfoQuery(StartTimestamp='20100215', EndTimestamp='20100214'),),
             (DealInfoQuery(StartTimestamp='2010-02-15T00:00:00Z', EndTimestamp='2010-02-14T00:00:00Z'),),
             # Trade id type given with deal range
             (SinkQuery(tradeId=5000, EndTradeId=5001, TradeIdType='PTEParent'),),
             # Private trade id given with tradeId
             (SinkQuery(sqPrivateData(swPrivateTradeId=101), tradeId=5000),),

             # Generated XMLs (first el is tuple -> generate xml from this)
             ((('ActivityStartDate',  # SinkQuery
                'ExpiryOptionStartDate',
                'ExpiryOptionEndDate'),
               'StartTimestamp'),  # DealInfoQuery
              ('20100230', '20100101999999', '20100101000000123456789', 'not an int')),
             (('tradeId',), ('not an int', '9' * 39, '-1')),
             (('EndTradeId',), ('not an int', '9' * 39, '-1')),
             (('ContractState', 'DealState'),
              ('invalid', 'New;invalid', ';'.join(['New'] * 300))),
             # SinkQuery-only tags
             (('AllVersions', None), ('1', )),  # no tradeId
             (('activityType', None), (' ', 'Invalid')),
             (('NonDeliverable', None), ('invalid',)),
             (('ClientClearing', None), ('invalid',)),
             (('ResultBatchSize', None), ('not an int',)),)

        for spec in qd_cases:
            arg = spec[0]
            if isinstance(arg, tuple):
                # first el is tuple, we have 2 tuples:
                #        ((tag_name[1..2]), (test_values[1..n]))
                # -> generate [n] xmls <tag_name[1|2]>value[1...n]</tag_name>
                # tag_name[1] is for SinkQuery, tag_name[2] is for DealInfoQuery
                # tag_name[1] can be iterable for multiple tests
                if len(arg) < 2:
                    # just one tag name given - use for both sink and dealinfo
                    arg = arg * 2
                sink, dealinfo = arg
                xmls = []
                for val in spec[1]:
                    if sink:
                        for _sink in hasattr(sink, '__iter__') and sink or [sink]:
                            xmls += [(SinkQuery(**{_sink: val}), swig_pyapi.SWERR_InvalidXML)]
                    if dealinfo:
                        def GetDealInfoQueryXML(params):
                            dealInfoXML = ''
                            for elemName in ["StartTimestamp", "EndTimestamp", "tradeId", "EndTradeId", "DealState"]:
                                if elemName in params:
                                    dealInfoXML += "<" + elemName + ">" + str(params[elemName]) + "</"+ elemName + ">"
                            return '<DealInfoQuery>%s</DealInfoQuery>' % dealInfoXML

                        xmls += [(GetDealInfoQueryXML({dealinfo:val}), swig_pyapi.SWERR_InvalidXML)]
            else:
                # simple case where we just submit bare string from the list
                if len(spec) > 1:
                    # if second el given, it's exception other than InvalidXML
                    err = spec[1]
                else:
                    err = swig_pyapi.SWERR_InvalidXML
                xmls = [(arg, err)]

            for qxml, err in xmls:
                self.assertAPIError(sender.QueryDeals, (qxml,), err)

        # Try a positive test
        ret = sender.QueryDeals(DealInfoQuery(tradeId=appId, EndTradeId=appId))
        self.assertEqual(EvalXPath(ret, 'count(//Deal)'), 1)

        # SW_DealGetXML (SWX_DealStateInfo)
        # Bug 39772
        ret = sender.DealGetXML(dvh, swig_pyapi.SW_DEAL_STATE_INFO_1_0, swig_pyapi.SWX_DealStateInfo)
        self.assertEqual(int(GetValue(ret, '//Deal[1]/swPrivateDataVersionId')), 1)
        #  Non picked up trade should have a PV of 0.
        ret = receiver.DealGetXML(rec_dvh, swig_pyapi.SW_DEAL_STATE_INFO_1_0, swig_pyapi.SWX_DealStateInfo)
        self.assertEqual(int(GetValue(ret, '//Deal[1]/swPrivateDataVersionId')), 0)

        self.genericParamTest(sender.DealGetXML, (dvh, swig_pyapi.SW_DEAL_STATE_INFO_1_0, swig_pyapi.SWX_DealStateInfo),
                              invalid_dvhs,
                              ('unknown version',),
                              ('unknown type',))

        # SW_DealTransfer
        for bad_dvh in [None, '', 'not hex']:
            self.assertAPIError(sender.DealTransfer, (bad_dvh, PrivateData(), receiver, ''), swig_pyapi.SWERR_BadParameter)

        for pd, err in {None: swig_pyapi.SWERR_BadParameter,
                        '': swig_pyapi.SWERR_BadParameter,
                        'not xml': swig_pyapi.SWERR_InvalidXML,
                        '<WrongType/>': swig_pyapi.SWERR_InvalidXML,
                        '<PrivateData>': swig_pyapi.SWERR_InvalidXML}.iteritems():
            self.assertAPIError(sender.DealTransfer, (dvh, pd, receiver, ''), err)

        # Bug 27879: Users given as groups and vice versa should fail
        txml_userAsGroup = TransferRecipient(GroupId='bug31540recv')
        txml_groupAsUser = TransferRecipient(UserId='ONBbkintB1')
        txml_toSelf = TransferRecipient(UserId='bug31540send')

        for txml, err in {None: swig_pyapi.SWERR_BadParameter,
                          '': swig_pyapi.SWERR_BadParameter,
                          # Note that a non xml string is treated as a single username
                          'not xml': swig_pyapi.SWERR_UnknownUserOrGroup,
                          '<WrongType/>': swig_pyapi.SWERR_InvalidXML,
                          '<TransferRecipient>': swig_pyapi.SWERR_InvalidXML,
                          TransferRecipient(): swig_pyapi.SWERR_InternalError, # FIXME: Should be something else
                          txml_userAsGroup: swig_pyapi.SWERR_UnknownUserOrGroup,
                          txml_groupAsUser: swig_pyapi.SWERR_UnknownUserOrGroup,
                          txml_toSelf: swig_pyapi.SWERR_DealTransferToSelf}.iteritems():
            self.assertAPIError(sender.DealTransfer, (dvh, PrivateData(), txml, ''), err)

        # SW_GetParticipants
        # participantQueryXml is optional, so these succeeed
        participants = sender.GetParticipants(None)
        participants = sender.GetParticipants('')
        pq_template = '<ParticipantQuery><LegalEntity><LegalEntityBIC>%s</LegalEntityBIC></LegalEntity></ParticipantQuery>'
        for pqxml, err in {'not xml': swig_pyapi.SWERR_InvalidXML,
                           '<WrongType/>': swig_pyapi.SWERR_InvalidXML,
                           pq_template % 'No such LE': swig_pyapi.SWERR_InvalidLegalEntity,
                           pq_template % 'LCH': swig_pyapi.SWERR_WrongUserType,  # FIXME: WTF?
                           # Exists, but we aren't allowed to see it.
                           pq_template % 'BIC1': swig_pyapi.SWERR_InvalidLegalEntity}.iteritems():
            # If given, the xml must be correct though
            self.assertAPIError(sender.GetParticipants, (pqxml,), err)

        # SW_SubmitExitEx
        for bad_dvh in [None, '', 'not hex']:
            self.assertAPIError(sender.SubmitExitEx, (bad_dvh, 'some text', PrivateData(), receiver, '', 0), swig_pyapi.SWERR_BadParameter)

        for bad_er in [None, '', 'a' * 2001]:
            self.assertAPIError(sender.SubmitExitEx, (dvh, bad_er, PrivateData(), receiver, '', 0), swig_pyapi.SWERR_BadParameter)

        for pd, err in {None: swig_pyapi.SWERR_BadParameter,
                        '': swig_pyapi.SWERR_BadParameter,
                        'not xml': swig_pyapi.SWERR_InvalidXML,
                        '<WrongType/>': swig_pyapi.SWERR_InvalidXML,
                        '<PrivateData>': swig_pyapi.SWERR_InvalidXML}.iteritems():
            self.assertAPIError(sender.SubmitExitEx, (dvh, 'some text', pd, receiver, '', 0), err)

        for rxml, err in {None: swig_pyapi.SWERR_BadParameter,
                          '': swig_pyapi.SWERR_BadParameter,
                          'not xml': swig_pyapi.SWERR_InvalidXML}.iteritems():
            self.assertAPIError(sender.SubmitExitEx, (dvh, 'some text', PrivateData(), rxml, '', 0), err)

        # SW_SubmitPositionChange
        self.genericParamTest(sender.SubmitPositionChange, (dvh, GeneratePositionChangeXML(self.readSrcFile(
                                                            'sample_trades/valid/swdml/4.9/Equity_Share_Swap/ESWLF_bmwDefault_FX.xml.swdml.xml'),
                                                            priceCurrency='EUR'), PrivateData(), receiver, ''),
                              invalid_dvhs, invalid_xmls, invalid_xmls, invalid_xmls)

        ### clearing

        # SW_DealCheckClearingEligibility
        self.genericParamTest(clearinghouse.DealCheckClearingEligibility, (dvh,),
                              invalid_dvhs)

        invalid_for_clearing_dvhs = [swig_pyapi.SWERR_DealNotEligibleToClear, (swaption_dvh,)]

        # SW_DealAllowDeClearing - deprecated
        self.genericParamTest(clearinghouse.DealAllowDeClearing, (dvh,),
                              invalid_dvhs + invalid_for_clearing_dvhs)

        # SW_DealAllowDeClearingEx
        dvh2xml = lambda dvh: '<deals><dvh>%s</dvh></deals>' % dvh
        self.genericParamTest(clearinghouse.DealAllowDeClearingEx, ('<deals><dvh>%s</dvh></deals>' % dvh,),
                              invalid_xmls + \
                                [swig_pyapi.SWERR_InvalidXML, ['<deals></deals>'],
                                 swig_pyapi.SWERR_InvalidXML, map(dvh2xml, invalid_dvhs[0])])

        # SW_DealGetXML (SWX_Clearing)
        # SW_DealGetClearingXML - deprecated
        for bad_ver in [None, '', '55.5']:
            self.assertAPIError(clearinghouse.DealGetClearingXML, (dvh, bad_ver), swig_pyapi.SWERR_BadParameter)
            self.assertAPIError(clearinghouse.DealGetXML, (dvh, bad_ver, swig_pyapi.SWX_Clearing), swig_pyapi.SWERR_BadParameter)

        for bad_dvh in [None, '', 'not hex']:
            self.assertAPIError(clearinghouse.DealGetClearingXML, (bad_dvh, swig_pyapi.FpML_4_2), swig_pyapi.SWERR_BadParameter)
            self.assertAPIError(clearinghouse.DealGetXML, (bad_dvh, swig_pyapi.FpML_4_2, swig_pyapi.SWX_Clearing), swig_pyapi.SWERR_BadParameter)

        self.assertAPIError(clearinghouse.DealGetClearingXML, (unknown_dvh, swig_pyapi.FpML_4_2), swig_pyapi.SWERR_UnknownDeal)
        self.assertAPIError(clearinghouse.DealGetXML, (unknown_dvh, swig_pyapi.FpML_4_2, swig_pyapi.SWX_Clearing), swig_pyapi.SWERR_UnknownDeal)

        # FIXME: Test for valid but unsupported version is in SW_DealAllowDeClearingEx.py

        # Can only be called by a clearing house
        self.assertAPIError(sender.DealGetClearingXML, (dvh, swig_pyapi.FpML_4_2), swig_pyapi.SWERR_InvalidPermissions)
        self.assertAPIError(sender.DealGetXML, (dvh, swig_pyapi.FpML_4_2, swig_pyapi.SWX_Clearing), swig_pyapi.SWERR_InvalidPermissions)

        self.genericParamTest(clearinghouse.DealGetClearingXML, (dvh, swig_pyapi.FpML_4_2), invalid_dvhs, ((None, '', 'xyz'),))
        self.genericParamTest(clearinghouse.DealGetXML, (dvh, swig_pyapi.FpML_4_2, swig_pyapi.SWX_Clearing), invalid_dvhs, ((None, '', 'xyz'),), tuple())

        # SW_SendTelemetry
        for txml, err in {None: swig_pyapi.SWERR_BadParameter,
                        '': swig_pyapi.SWERR_BadParameter,
                        'not xml': swig_pyapi.SWERR_InvalidXML,
                        '<WrongType/>': swig_pyapi.SWERR_InvalidXML}.iteritems():
            self.assertAPIError(sender.SendTelemetry, (txml,), err)

        # Cover the telem SetLocalConfig/DumpLocalExpressionCounts funcs
        sender.SendTelemetry(TelemetryCommand('DumpLocalExpressionCounts'))
        sender.setConfig({'/foo/bar': 'val1', '/foo/baz': 'val2'})

        # SW_GetAddressList
        ret = sender.GetAddressList(None)  # Succeeds, same as GetMyUserInfo()
        ret = sender.GetAddressList('')   # Ditto
        for axml, err in {'not xml': swig_pyapi.SWERR_InvalidXML,
                          '<AddressListQuery><ParticipantId>NONEXISTANT</ParticipantId></AddressListQuery>': swig_pyapi.SWERR_UnknownParticipant,
                          '<WrongType/>': swig_pyapi.SWERR_InvalidXML}.iteritems():
            self.assertAPIError(sender.GetAddressList, (axml,), err)

        #  SW_ValidateXML

        cf_cases = {'<foobar/>': swig_pyapi.SWERR_InvalidXML,
                     '<cancellationFee><payReceiveDirection/></cancellationFee>': swig_pyapi.SWERR_InvalidXML,
                     '<cancellationFee><swModificationEffectiveDate/></cancellationFee>': swig_pyapi.SWERR_InvalidXML}

        # NOTE: commented out ones fail because users and groups aren't checked.
        # This is documented behaviour.
        rxml_cases = {None: swig_pyapi.SWERR_BadParameter,
                       '': swig_pyapi.SWERR_BadParameter,
                       'Not xml': swig_pyapi.SWERR_InvalidXML,
                       '<WrongXmlType/>': swig_pyapi.SWERR_InvalidXML,
                       #noOneRXml: swig_pyapi.SWERR_NoRecipients,
                       #badPartRXml: swig_pyapi.SWERR_UnknownParticipant,
                       #badUserRXml: swig_pyapi.SWERR_UnknownUserOrGroup,
                       #badGroupRXml: swig_pyapi.SWERR_UnknownUserOrGroup
                      }

        exit_cases = {"<Exit/>": swig_pyapi.SWERR_InvalidXML,
                       "<Exit></Exit>": swig_pyapi.SWERR_InvalidXML,
                       "<Exit><swModificationTradeDate/></Exit>": swig_pyapi.SWERR_InvalidXML,
                       "<Exit><swModificationTradeDate>2009-01-01</swModificationTradeDate></Exit>": swig_pyapi.SWERR_InvalidXML,
                       """<Exit><swModificationTradeDate>2009-01-01</swModificationTradeDate>
                         <swModificationEffectiveDate>2009-01-01</swModificationEffectiveDate></Exit>""": swig_pyapi.SWERR_InvalidXML}

        # Note funny syntax below to get around the check for sample deals inside .py files
        swbml_cases = {"<SWBML><badelement/></%s>" % 'SWBML': swig_pyapi.SWERR_InvalidXML}

        swrml_cases = {"<SWRML><badelement/></SWRML>": swig_pyapi.SWERR_InvalidXML}

        deals_cases = {'<deals><badelement/></deals>': swig_pyapi.SWERR_InvalidXML}

        pc_cases = {'<PositionChange><badelement/></PositionChange>': swig_pyapi.SWERR_InvalidXML}

        al_cases = {'<AddressList><badelement/></AddressList>': swig_pyapi.SWERR_InvalidXML}

        alq_cases = {'<AddressListQuery><badelement/></AddressListQuery>': swig_pyapi.SWERR_InvalidXML}

        # SinkUpdate, CancellationFee, RecipientXML
        for cases in [su_cases, cf_cases, rxml_cases, exit_cases, swbml_cases, swrml_cases, deals_cases, pc_cases, al_cases, alq_cases]:
            for vxml, err in cases.iteritems():
                if vxml in valid_xmls:
                    continue
                self.assertAPIError(sender.ValidateXML, (vxml, ), err)

        dvh = sender.DealWithdraw(dvh)

        # Shouldn't be possible to cancel deal after withdraw
        self.assertAPIError(sender.SubmitCancellation, (dvh, '', PrivateData(), receiver, ''), swig_pyapi.SWERR_ActionUnavailable)

        # Submit again for further tests
        dvh = sender.SubmitNewDirectDeal(dealXml, PrivateData(), receiver, "")
        appId = sender.DealGetIDVersionsAndSide(dvh)[0]
        rec_dvh = receiver.DealGetVersionHandle(appId, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
        rec_cds_dvh = receiver.DealGetVersionHandle(cdsId, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
        rec_swaption_dvh = receiver.DealGetVersionHandle(swaptionId, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)

        def testChangeState(fn, correct_dvh=None):
            for bad_dvh in [None, '', 'not hex']:
                self.assertAPIError(fn, (bad_dvh, PrivateData()), swig_pyapi.SWERR_BadParameter)

            self.assertAPIError(fn, (unknown_dvh, PrivateData()), swig_pyapi.SWERR_UnknownDeal)

            # See comments above regarding SWERR_InvalidXML,
            for pd, err in {None: swig_pyapi.SWERR_BadParameter,
                            '': swig_pyapi.SWERR_BadParameter,
                            'not xml': swig_pyapi.SWERR_InvalidXML,
                            '<WrongType/>': swig_pyapi.SWERR_InvalidXML,
                            '<PrivateData>': swig_pyapi.SWERR_InvalidXML,
                            PrivateData(swAdditionalField={'sequence': 60, 'text': ''}).toxml(): swig_pyapi.SWERR_InvalidXML, }.iteritems():
                self.assertAPIError(fn, (correct_dvh or dvh, pd), err)

        # workflow below is needed for post trade events calls validation (cancellation, positionchange, exercise)
        # (Trade needs to be finished for them to do full parameters validation. Not for all of them, but it's a
        #  good measure to have deals in state that allows actions we are trying, and have just the parameters
        #  incorrect - so that changing the implementation's validation order won't break these tests)

        # SW_DealPickup
        testChangeState(receiver.DealPickup, rec_dvh)

        rec_dvh = receiver.DealPickup(rec_dvh, PrivateData())
        rec_cds_dvh = receiver.DealPickup(rec_cds_dvh, PrivateData())
        rec_swaption_dvh = receiver.DealPickup(rec_swaption_dvh, PrivateData())
        rec_pb_dvh = self.receiver.DealPickup(rec_pb_dvh, PrivateData())
        inc_pb_dvh = self.incoming.waitFor({'dealId': pbId, 'newState': swig_pyapi.SWDS_PendingDirectDealWithMe})['dvh']
        inc_pb_dvh = self.incoming.DealPickup(inc_pb_dvh, PrivateData())
        rec_pb_dvh = self.receiver.waitFor({'dealId': pbId, 'newState': swig_pyapi.SWDS_AwaitingMyAction})['dvh']

        # FIXME: ** WORKAROUND ** for Bug 40224 - please remove after fixing
        print 'param_check.py workaround - pending Bug 40224 fix'
        sender.waitFor({'dealId': appId, 'newState': swig_pyapi.SWDS_AwaitingCptyAction})

        # should fail withdrawing with old DVH
        self.assertAPIError(sender.DealWithdraw, (dvh, ), swig_pyapi.SWERR_HandleNotLatest)

        correct_dispute = '<Dispute><Type/><Message/></Dispute>'
        # Invalid dispute parameters
        self.genericParamTest(receiver.DealDispute, (rec_dvh, correct_dispute),
                              invalid_dvhs, invalid_xmls)
        self.assertAPIError(receiver.DealContinueWithNoPrimeBroker, (rec_dvh, ), swig_pyapi.SWERR_ActionUnavailable)

        snd_new_dvh = sender.DealGetVersionHandle(appId, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)

        # SW_DealAffirm
        self.genericParamTest(receiver.DealAffirm, (rec_dvh, '', PrivateData(), ''),
                              invalid_dvhs + [swig_pyapi.SWERR_HandleNotLatest, (dvh, ),  # FIXME Bug 40764: sender's dvh used by receiver - shouldn't it be UnknownDeal?
                                              swig_pyapi.SWERR_ActionUnavailable, (snd_new_dvh,)],
                              invalid_xmls[1:],  # xml not required, so skip empty tests
                              invalid_xmls)

        rec_dvh = receiver.DealAffirm(rec_dvh, '', PrivateData(), '')
        rec_cds_dvh = receiver.DealAffirm(rec_cds_dvh, '', PrivateData(), '')
        rec_swaption_dvh = receiver.DealAffirm(rec_swaption_dvh, '', PrivateData(), '')
        rec_pb_dvh = receiver.DealAffirm(rec_pb_dvh, '', PrivateData(), '')

        inc_pb_dvh = self.incoming.waitFor({'dealId': pbId, 'newState': swig_pyapi.SWDS_PrimeBrokerAgreed})['dvh']

        # SW_DealAccept, SW_DealAcceptAffirm
        for fn in [self.incoming.DealAccept, self.incoming.DealAcceptAffirm]:
            testChangeState(fn, inc_pb_dvh)

        # Dispute after affirm not allowed
        self.assertAPIError(receiver.DealDispute, (rec_dvh, correct_dispute), swig_pyapi.SWERR_ActionUnavailable)

        receiver.DealRelease(rec_dvh, PrivateData())
        receiver.DealRelease(rec_cds_dvh, PrivateData())
        receiver.DealRelease(rec_swaption_dvh, PrivateData())

        # finally release to allow cancellation validation
        dvh = sender.waitFor({'dealId': appId, 'newState': swig_pyapi.SWDS_AffirmedDeal})['dvh']
        cds_dvh = sender.waitFor({'dealId': cdsId, 'newState': swig_pyapi.SWDS_AffirmedDeal})['dvh']
        swaption_dvh = sender.waitFor({'dealId': swaptionId, 'newState': swig_pyapi.SWDS_AffirmedDeal})['dvh']

        # SW_DealRelease
        testChangeState(sender.DealRelease)

        dvh = sender.DealRelease(dvh, PrivateData())
        cds_dvh = sender.DealRelease(cds_dvh, PrivateData())
        swaption_dvh = sender.DealRelease(swaption_dvh, PrivateData())

        # SW_DealUpdate, SW_DealUpdateClearing, SW_DealUpdateClearingEx
        ch_dvh, rec_dvh = [u.waitFor({'dealId': appId,
                                      'newStateStr': 'SentForClearing'})['dvh']
                           for u in (clearinghouse, receiver)]
        non_ch_dvhs = [(rec_dvh,)]
        # FIXME Bug 40783: remove line below to reproduce
        non_ch_dvhs = []
        chXml = SCML(Accept(LchMatchedTradeReference="CHREF"), MatchingServiceTradeReference=appId)
        for i, fun in enumerate((clearinghouse.DealUpdate, clearinghouse.DealUpdateClearing, clearinghouse.DealUpdateClearingEx)):
            self.genericParamTest(fun, (ch_dvh, chXml),
                                  invalid_dvhs + non_ch_dvhs,
                                  invalid_xmls + [('<Accept></Accept>',)],
                                  [swig_pyapi.SWERR_InvalidXML, ''],
                                  check_correct=(i == 1))  # deal needs to be cleared for novation
        rec_dvh = receiver.waitFor({'dealId': appId, 'newStateStr': 'RegisteredForClearing'})['dvh']

        # SW_DealCheckEligibility
        self.assertAPIError(receiver.DealCheckEligibility, (rec_dvh, 'Invalid Eligibility Type'), swig_pyapi.SWERR_BadParameter)
        self.assertAPIError(receiver.DealCheckEligibility, (rec_dvh, swig_pyapi.SWE_Publishing), swig_pyapi.SWERR_ActionUnavailable)

        # SW_SubmitPostTradeEvent, SW_Submit(Match)Amendment, SW_Submit(Match)Cancellation, SW_Submit(Match)Exercise
        # SW_SubmitCancellationEx and SW_SubmitMatchCancellationEx are reserved for future use so not tested here
        for postTradeFun in (sender.SubmitPostTradeEvent,

                             sender.SubmitCancellation,
                             sender.SubmitExercise,
                             sender.SubmitAmendment,
                             sender.SubmitDraftAmendment,
                             sender.SubmitDraftCancellation,
                             sender.SubmitExit,

                             self.recv_AI.SubmitMatchCancellation,
                             self.recv_AI.SubmitMatchExercise,
                             self.recv_AI.SubmitMatchAmendment,

                             sender.DealAmendDraft):
            self.genericPostTradeEventTest(postTradeFun, locals())

        draft_dvh = sender.SubmitDraftAmendment(dvh, dealXml, PrivateData(), receiver, '')
        self.assertAPIError(sender.DealAmendDraft, (draft_dvh, dealXml, PrivateData(), self.incoming, ''), swig_pyapi.SWERR_InvalidDeal)
        sender.DealDeleteDraft(draft_dvh)

        # FIXME: make post-send draft when it's implemented
        # self.assertAPIError(sender.DealAmendDraft, (draft_dvh, dealXml, PrivateData(), self.receiver, ""), swig_pyapi.SWERR_RecipientsNotRequired)

        # case for GetOtherSideId(entity, dvh, pi) - sender's dvh used by receiver
        self.assertAPIError(receiver.SubmitCancellation, (dvh, '', PrivateData(), sender, ''), swig_pyapi.SWERR_UnknownParticipant)

        # SW_SubmitDraftNovation, SW_SubmitNovation
        for fun in (sender.SubmitDraftNovation, sender.SubmitNovation):
            nov_dvh = self.genericParamTest(fun, (dvh, novationXml, PrivateData(), recipXml, ''),
                                            invalid_dvhs,
                                            invalid_xmls + [(shortXml, dealXml)],
                                            invalid_xmls, invalid_xmls,
                                            check_correct=('Draft' not in fun.__name__))  # Successful novation needed for testing GetOtherSideId(entity, dvh) (see below)
        rec_nov_dvh = receiver.waitFor({'dealId': sender.DealGetIDVersionsAndSide(nov_dvh)[0],
                                        'newState': swig_pyapi.SWDS_PendingDirectDealWithMe})['dvh']

        # case for GetOtherSideId(entity, dvh) - remaining party shouldn't be able to novate novation confimation
        novationXml = ReaddressNovationDeal(novationXml, receiver, self.incoming, sender)
        recipXml = GetNovationRecipientsXml(novationXml, receiver, self.incoming, sender)

        self.genericParamTest(receiver.SubmitNovation,
                              ('DVH', novationXml, PrivateData(), recipXml, ''),
                              (swig_pyapi.SWERR_ActionUnavailable,
                               (rec_dvh, rec_nov_dvh)))

        novationXml = ImportFragmentUnder(novationXml, 'novation', "<swNovationInitiatorReference href='partyC'/>", namespace='swml')
        self.assertAPIError(receiver.SubmitNovation,
                              (rec_dvh, novationXml, PrivateData(), recipXml, ''),
                              swig_pyapi.SWERR_ActionUnavailable)

        # Positive tests
        result = sender.ValidateXML(PrivateData())
        self.assertIsNone(result)
        result = sender.ValidateXML("""<?xml version = "1.0"?>
                     <cancellationFee>
                     <payReceiveDirection>Pay</payReceiveDirection>
                     <paymentAmount>
                         <currency>EUR</currency>
                         <amount>10000</amount>
                     </paymentAmount>
                     <paymentDate>
                         <unadjustedDate>2003-06-09</unadjustedDate>
                         <dateAdjustments>
                         <businessDayConvention>MODFOLLOWING</businessDayConvention>
                         <businessCenters>
                             <businessCenter>EUTA</businessCenter>
                         </businessCenters>
                         </dateAdjustments>
                     </paymentDate>
                     </cancellationFee>""")
        self.assertIsNone(result)
        # TODO: Other inputs

        # TODO:
        # SW_SubmitDraftCancellation - email reply from Andrew S. pending

        # The following broker functions are tested in
        # py_srcroot/pyapi/test/api/broker/broker_actions.py:
        # SW_BrokeredDealGetInfo
        # SW_BrokeredDealGetPickupIdentityByRecipient
        # SW_BrokeredDealGetRecipientIDs
        # SW_BrokeredDealGetRecipientXML
        # SW_BrokeredDealGetRejectReasonByRecipient
        # SW_BrokeredDealGetState
        # SW_BrokeredDealGetStatusByRecipient
        # SW_BrokeredDealGetXML
        # SW_DealGetBrokerRevisionNumber
        # SW_DealGetBrokerContractVersionNumber
        # SW_DealTerminate
        # SW_DealWithdraw
        # SW_GetBrokerIDfromSwapsWireID
        # SW_GetEndedDealInfo
        # SW_GetSwapsWireIDfromBrokerID
        # SW_SubmitNewBrokeredDeal
        # SW_SubmitNewBrokeredDealEx
        # SW_ReSubmitNewBrokeredDeal
        # SW_ReSubmitNewBrokeredDealEx

        # SW_SubmitREROUpdate, SW_SubmitREROBatchUpdate
        for fn in [sender.SubmitREROUpdate, sender.SubmitREROBatchUpdate]:
            for uxml, err in {None: swig_pyapi.SWERR_BadParameter,
                              '': swig_pyapi.SWERR_BadParameter,
                              'not xml': swig_pyapi.SWERR_InvalidPermissions}.iteritems():
                self.assertAPIError(fn, (uxml,), err)

        for uxml, err in {None: swig_pyapi.SWERR_BadParameter,
                          '': swig_pyapi.SWERR_BadParameter,
                          'not xml': swig_pyapi.SWERR_InvalidXML}.iteritems():
            self.assertAPIError(sender.BatchUpdate, (uxml,), err)

        batchClearing = attrgetter('batchClearing')(self)
        self.assertAPIError(batchClearing.BatchUpdate, ('not xml',), swig_pyapi.SWERR_InvalidXML)
        # BatchUpdate withour permission
        self.assertAPIError(sender.BatchUpdate, ('<BulkActions/>',), swig_pyapi.SWERR_InvalidPermissions)

        # SW_REROGetSWRML, SW_REROGetSubmissionState
        for fn in [sender.REROGetSWRML, sender.REROGetSubmissionState]:
            for id, err in {None: swig_pyapi.SWERR_BadParameter,
                            '': swig_pyapi.SWERR_BadParameter,
                            'not numeric': swig_pyapi.SWERR_InvalidPermissions,
                            '1234567': swig_pyapi.SWERR_InvalidPermissions}.iteritems():
                self.assertAPIError(fn, (id,), err)

        if session_backend == 'swig':
            # SW_REROSubmissionStateStr
            # Invalid submission state
            self.assertEqual(sender.REROSubmissionStateStr(3), None)
            # Valid cases
            for s in [swig_pyapi.SWSS_Err, swig_pyapi.SWSS_PendingData, swig_pyapi.SWSS_Updated, swig_pyapi.SWSS_UpdateFailed]:
                self.assertIsNone(sender.REROSubmissionStateStr(s))

        # SW_QueryREROSubmissions
        for qxml, err in {None: swig_pyapi.SWERR_BadParameter,
                         '': swig_pyapi.SWERR_BadParameter,
                         'not xml': swig_pyapi.SWERR_InvalidXML,
                         '<SubmissionQuery><submissionID>foo</submissionID></SubmissionQuery>': swig_pyapi.SWERR_InvalidPermissions,
                         '<SubmissionQuery><submissionStartTimestamp>foo</submissionStartTimestamp></SubmissionQuery>': swig_pyapi.SWERR_InvalidPermissions,
                         '<SubmissionQuery><submissionStartTimestamp>99999999999999</submissionStartTimestamp></SubmissionQuery>': swig_pyapi.SWERR_InvalidPermissions,
                         '<SubmissionQuery><submissionEndTimestamp>foo</submissionEndTimestamp></SubmissionQuery>': swig_pyapi.SWERR_InvalidPermissions,
                         }.iteritems():
            self.assertAPIError(sender.QueryREROSubmissions, (qxml,), err)

        # SW_DealGetReportingStatus
        bad_reportXMLs = [ str(ReportingStatusQuery(deals(tradeId='not a number'))),
                           str(ReportingStatusQuery(deals(tradeId=-1))),
                           str(ReportingStatusQuery(deals(tradeId=''))),
                           str(ReportingStatusQuery(deals(dvh='bad dvh'))),
                           # No deal/USI given
                           str(ReportingStatusQuery()),
                           # No USI given with namespace
                           str(ReportingStatusQuery(reportIdContext='101ABCDEFG')) ]
        reportXml = str(ReportingStatusQuery(deals(tradeId=1)))
        self.genericParamTest(sender.DealGetReportingStatus, (reportXml, 0),
                              invalid_xmls + bad_reportXMLs, (1,), check_correct=False)

        self.assertAPIError(sender.DealGetReportingStatus, (reportXml, 1), swig_pyapi.SWERR_BadParameter)

        # SW_ExtractGetColumn/SW_ExtractDeals
        self.assertAPIError(sender.ExtractGetColumns, tuple(), swig_pyapi.SWERR_InvalidPermissions)

        self.assertAPIError(sender.ExtractDeals, ('3' * 64, 'foo', 1), swig_pyapi.SWERR_InvalidPermissions)
        # A user without permission cannot call
        self.assertAPIError(receiver.ExtractDeals, ('3' * 64, 'foo', 0), swig_pyapi.SWERR_InvalidPermissions)
        # Neither can a user with permission - MWDEV-34460
        self.assertAPIError(sender.ExtractDeals, ('3' * 64, 'foo', 0), swig_pyapi.SWERR_InvalidPermissions)

        # SW_TransformXML
        dotsXsl = self.srcFilePath('py_srcroot/pyapi/test/bugs/bug39765/dots.xsl')
        self.genericParamTest(sender.TransformXML, (dotsXsl, 'bug39765_dotsx', '<xml/>'),
                              ((None, ''),), ((None, ''),), not_xmls,
                              check_correct=True)

        # SW_CSVToXML
        # See bug 24072
        self.assertAPIError(sender.CSVToXML,
                ('invalidType', '3.0', 'templateFamily', 'ID,NAME', '5,Unit Test'),
                swig_pyapi.SWERR_BadParameter,
                lambda ex: not (ex.specifics is None or ex.specifics == ""))

        header = 'Version,ShortFormInput,InternalTradeId,TradeId,RecordType,ParticipantName,Users,Groups'
        valid_data = ',false,123,123,Trade,user,user,groups'
        CSVToXML_CASES = (
            (header, valid_data.replace('groups', '"user')),    # unmatched " in data
            (header, valid_data + ',xyz'),  # data cols count != header cols count
            # no Version column:
            (header.replace('Version,', ''), valid_data[1:]),
            # empty column name: // FIXME Bug 40337 Comment #1
            #(header+',', ',false,123,123,Trade,user,user,user,'),
            #(header.replace(',TradeId',',,TradeId'), ',false,123,bla,123,Trade,user,user,user'),
            (None, valid_data),
            (header, None),
            ('', valid_data),
            (header, '')
        )
        for hdr, data in CSVToXML_CASES:
            self.assertAPIError(sender.CSVToXML, (swig_pyapi.SW_XMLTYPE_RECIPIENT_XML, '', swig_pyapi.SW_CSV_FAMILY_MATCH, hdr, data),
                                swig_pyapi.SWERR_BadParameter)
            self.assertAPIError(sender.CSVGetColumn, (swig_pyapi.SW_CSV_FAMILY_MATCH, 'ShortFormInput', hdr, data),
                                swig_pyapi.SWERR_BadParameter)
            self.assertAPIError(sender.CSVSetColumn, (swig_pyapi.SW_CSV_FAMILY_MATCH, 'ShortFormInput', 'xyz', hdr, data),
                                swig_pyapi.SWERR_BadParameter)

        # Invalid csvFamily
        for fun in (lambda csvFamily: sender.CSVToXML(swig_pyapi.SW_XMLTYPE_RECIPIENT_XML, '', csvFamily, 'a', 'a'),
                    lambda csvFamily: sender.CSVGetColumn(csvFamily, 'a', 'a', 'a'),
                    lambda csvFamily: sender.CSVSetColumn(csvFamily, 'a', 'b', 'a', 'a')):
            for invalid in ('Invalid', '', None):
                self.assertAPIError(fun, (invalid,), swig_pyapi.SWERR_BadParameter)

        # Invalid column name in (Get/Set)Colum
        for fun in (lambda col: sender.CSVGetColumn(swig_pyapi.SW_CSV_FAMILY_MATCH, col, header, valid_data),
                    lambda col: sender.CSVSetColumn(swig_pyapi.SW_CSV_FAMILY_MATCH, col, 'x', header, valid_data),):
            self.assertAPIError(fun, ('',), swig_pyapi.SWERR_BadParameter)
            self.assertAPIError(fun, (None,), swig_pyapi.SWERR_BadParameter)

        # Non existent column for CSVGetColumn returns an empty string
        self.assertEqual(sender.CSVGetColumn(swig_pyapi.SW_CSV_FAMILY_MATCH, 'Invalid', header, valid_data), '')
        # Non existent column for CSVSetColumn returns data untouched
        self.assertEqual(sender.CSVSetColumn(swig_pyapi.SW_CSV_FAMILY_MATCH, 'Invalid', 'Foo', header, valid_data), valid_data)
        # CSVSetColumn value is optional
        for value in ('', None):
            sender.CSVSetColumn(swig_pyapi.SW_CSV_FAMILY_MATCH, 'Users', value, header, valid_data)

        # Invalid xmlType
        ok_data = ',false,123,123,Trade,user,user,user'
        for xmlType in [swig_pyapi.SW_CSV_FAMILY_MATCH, swig_pyapi.SW_CSV_FAMILY_BACKLOAD]:
            for invalid in ('Unknown', '', None):
                self.assertAPIError(sender.CSVToXML, (invalid, '', xmlType, header, ok_data),
                                    swig_pyapi.SWERR_BadParameter)
        # SW_XMLTYPE_LONG_SWDML is invalid for SW_CSV_FAMILY_MATCH
        self.assertAPIError(sender.CSVToXML, (swig_pyapi.SW_XMLTYPE_LONG_SWDML, '3.0', swig_pyapi.SW_CSV_FAMILY_MATCH, header, ok_data),
                            swig_pyapi.SWERR_BadParameter)

        # Backload does not allow multiple rows
        bl_header, bl_data = self.readSrcFile('sample_trades/csv/Backload/LongSWDML/LongSWDML.csv').strip().split('\n')[-2:]
        bl_doubledata = '\n'.join([bl_data.strip()] * 2)

        for data in [bl_doubledata, '\n', '\n\n']:
            self.assertAPIError(sender.CSVToXML, (swig_pyapi.SW_XMLTYPE_LONG_SWDML, '3.0',
                                                  swig_pyapi.SW_CSV_FAMILY_BACKLOAD, bl_header, data),
                                swig_pyapi.SWERR_BadParameter)

        # Bug 44906 - Fetching SWML without book access
        def check_visibility(who, whofrom, dvh, dealId, visible, novation=False):
            deals = who.QueryDeals(DealInfoQuery(tradeId=dealId))
            deals_range = who.QueryDeals(DealInfoQuery(tradeId=dealId, EndTradeId=dealId))
            deals = EvalXPath(deals, "//Deal[tradeId=%s]" % dealId)
            deals_range = EvalXPath(deals_range, "//Deal[tradeId=%s]" % dealId)
            dvh_funs = [who.DealGetSWML, who.DealGetSWDML]
            if novation:
                dvh_funs += [who.DealSinkDVHGetSWML]
            if visible:
                for fun in dvh_funs:
                    fun(swig_pyapi.SWML_RECOMMENDED, dvh)
                if novation:
                    who.DealSinkGetSWML(swig_pyapi.SWML_RECOMMENDED, dealId, -1, -1)
                self.assertEqual(len(deals), 1)
            else:
                for fun in dvh_funs:
                    self.assertAPIError(fun, (swig_pyapi.SWML_RECOMMENDED, dvh), swig_pyapi.SWERR_PermissionError)
                if novation:
                    self.assertAPIError(who.DealSinkGetSWML,
                                        (swig_pyapi.SWML_RECOMMENDED, dealId, -1, -1),
                                        swig_pyapi.SWERR_PermissionError)
                    if whofrom is not None:
                        # Without book permission, you should still be able to see an incoming
                        # transfer - you just cant pick it up unless you pass a new book.
                        whofrom.DealTransfer(dvh, PrivateData(), who, "")
                        transfer_dvh = who.waitFor({'dealId': dealId, 'contractState': 'New', 'newState': SWDS_IncomingTransfer})
                        for fun in dvh_funs:
                            fun(swig_pyapi.SWML_RECOMMENDED, dvh)  # Can see it now we are addressed
                        who.DealSinkGetSWML(swig_pyapi.SWML_RECOMMENDED, dealId, -1, -1)

                if len(deals) and MWDEV25625:
                    print ("warning MWDEV-25625 - deal shouldn't be visible for user %s "
                           "without book permission but is returned by QueryDeals: "
                           "num deals=%d" % (who.userName, len(deals)))
                else:
                    # FIXME: remove MWDEV25625 and this if/else statement when fixed
                    self.assertEqual(len(deals), 0)
                    self.assertEqual(len(deals_range), 0)

        MWDEV25625 = False # works fine for direct deals without novations
        # Direct cases
        book_dvh = sender.SubmitNewDirectDeal(dealXml, PrivateData(sender), self.receiver, '')
        dealId = sender.DealGetIDVersionsAndSide(book_dvh)[0]
        # 1 A) Sender without book should not be able to get SWML
        check_visibility(self.sender_nobook, self.sender, book_dvh, dealId, False)
        # 1 B) But normal sender can
        check_visibility(self.sender, self.sender_nobook, book_dvh, dealId, True)
        # 2 A) Receiver without book should not be able to get SWML
        recv_dvh = self.receiver.waitFor({'dealId': dealId})['dvh']
        recv_dvh = self.receiver.DealPickup(recv_dvh, PrivateData(swTradingBookId='Book1'))
        check_visibility(self.receiver_nobook, self.receiver, recv_dvh, dealId, False)
        # 2 B) But normal receiver can
        check_visibility(self.receiver, self.receiver_nobook, recv_dvh, dealId, True)

        # Novation cases
        x = self.readSrcFile("/sample_trades/valid/swdml/4.2/SingleCurrencyInterestRateSwap/o_IRS_EUR_2000_ISDA.xml.swdml.xml")
        x = ReaddressDirectDeal(x, sender, receiver)
        outgoing_dvh = CompleteDirectDeal(sender, receiver, x)['sender']
        novData = CompleteNovationDeal(sender, self.incoming, receiver, (outgoing_dvh, x))
        oldDealId = novData['olddeal']['dealId']
        newDealId = novData['newdeal']['dealId']

        # deals are incorrectly returned by QueryDeals for novations:
        MWDEV25625 = True
        # Check all 4 combinations for new/old trades
        for check_dvh, check_dealId, nobook, withbook in \
               ((novData['olddeal']['outgoing'], oldDealId, self.sender_nobook, sender),
                (novData['olddeal']['remaining'], oldDealId, self.receiver_nobook, receiver),
                (novData['newdeal']['remaining'], newDealId, self.receiver_nobook, receiver),
                (novData['newdeal']['incoming'], newDealId, self.incoming_nobook, self.incoming)):
            check_visibility(withbook, None, check_dvh, check_dealId, True, novation=True)
            check_visibility(nobook, None, check_dvh, check_dealId, False, novation=True)

        sender.Poll(100, 100)
        receiver.Poll(100, 100)
        clearinghouse.Poll(100, 100)

        self._finalVerifyAIPI()

    def _testDataSourcePermissions(self):
        """Bug 46380 - submitting CDS Index without permission for given
        data source"""

        self.loginUsers(self.__no_data_sources_users)
        x = self.readSrcFile("/sample_trades/valid/swdml/4.9/CDS_Index/CDSIndexTranche_iTraxx_Asia_ex-Japan_Series_Number_2_Version_1.xml.swdml.xml")

        def submitFrom(sender):
            x_readdressed = ReaddressDirectDeal(x, sender, self.receiver)
            return sender.SubmitNewDirectDeal(
                            x_readdressed, PrivateData(), self.receiver, '')

        # Sender without data source permission:
        self.assertAPIError(submitFrom, (self.sender,),
                            swig_pyapi.SWERR_InvalidPermissions)

        # Sender having data source allowed should be allowed to submit:
        dvh = submitFrom(self.sender_with_ds)

        # Receiver pickups to test affirming:
        dealId = self.sender_with_ds.DealGetIDVersionsAndSide(dvh)[0]
        dvh = self.receiver.waitFor({'dealId': dealId})['dvh']
        dvh = self.receiver.DealPickup(dvh, PrivateData())

        # Receiver without the permission affirming with and w/o swdml:
        # Currently it returns SWERR_InvalidDeal with
        # - "Something was wrong with the deal submitted [No Index data was
        #    found based on the supplied Index Id, Index Name and Tenor]"
        #    (same as SubmitNewDirectDeal)
        #       for affirming with swdml, and
        # - "Something was wrong with the deal submitted ['RED Index' is not
        #    a valid value for Source for Matching.] {1534@sw_api/da_product_base.cpp}"
        #       for affirming without swdml.
        for swdml in (x, ''):
            self.assertAPIError(self.receiver.DealAffirm,
                                (dvh, swdml, PrivateData(), ''),
                                swig_pyapi.SWERR_InvalidPermissions)

if __name__ == "__main__":
    PyAPITestProgram()
