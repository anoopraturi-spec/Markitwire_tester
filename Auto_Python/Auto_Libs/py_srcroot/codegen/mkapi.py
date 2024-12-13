#!/usr/bin/python
"""Generate boilerplate code for API functions from the API header file."""

from cStringIO import StringIO
import re
import sys
import parse_api

def generate(api_headers, ostream=sys.stdout):

    # List of functions to generate, with meta data
    # metadata[0] = Threading:
    #    _ = Normal (Full blocking)
    #    + = Per-session locking
    #    * = Per session locking, but pass the lock (so it can be un/relocked)
    # metadata[1] = Extended Reporting:
    #    _ = Normal (No extended reporting)
    #    + = Extended error reporting (APITrackingId is generated).
    whitelist = {
        'SW_BatchAck' : '+_',
        'SW_BatchGetDetails' : '+_',
        'SW_BatchGetOutstanding' : '+_',
        'SW_BatchUpdate' : '+_',
        'SW_BrokeredDealGetInfo' : '+_',
        'SW_GetBrokerClearingStatus' : '+_',
        'SW_BrokeredDealGetPickupIdentityByRecipient' : '+_',
        'SW_BrokeredDealGetRecipientIDs' : '+_',
        'SW_BrokeredDealGetRecipientXML' : '+_',
        'SW_BrokeredDealGetRejectReasonByRecipient' : '+_',
        'SW_BrokeredDealGetState' : '+_',
        'SW_BrokeredDealGetStatusByRecipient' : '+_',
        'SW_BrokeredDealGetXML' : '+_',
        'SW_CSVGetColumn' : '+_',
        'SW_CSVSetColumn' : '+_',
        'SW_CSVToXML' : '+_',
        'SW_ChangePassword' : '+_',
        'SW_Connect' : '+_',
        'SW_DealAccept' : '+_',
        'SW_DealAcceptAffirm' : '+_',
        'SW_DealAcknowledge' : '+_',
        'SW_DealAffirm' : '++',
        'SW_DealAllowDeClearing' : '+_',
        'SW_DealAllowDeClearingEx' : '+_',
        'SW_DealAmendDraft' : '++',
        'SW_DealAmendDraftPrimeBroker' : '++',
        'SW_DealCheckClearingEligibility' : '+_',
        'SW_DealCheckEligibility' : '+_',
        'SW_DealContinueWithNoPrimeBroker' : '+_',
        'SW_DealDeleteDraft' : '+_',
        'SW_DealDispute' : '++',
        'SW_DealDump' : '+_',
        'SW_DealGetAllVersionHandles' : '+_',
        'SW_DealGetBrokerContractVersionNumber' : '+_',
        'SW_DealGetBrokerRevisionNumber' : '+_',
        'SW_DealGetClearingXML' : '*_',
        'SW_DealGetXML' : '*_',
        'SW_DealGetDealState' : '+_',
        'SW_DealGetIDVersionsAndSide' : '+_',
        'SW_DealGetInfo' : '*_',
        'SW_DealGetMatchInfo' : '+_',
        'SW_DealGetMySide' : '+_',
        'SW_DealGetPrivateBookingState' : '+_',
        'SW_DealGetReportingStatus' : '*_',
        'SW_DealGetSWDML' : '*_',
        'SW_DealGetSWML' : '*_',
        'SW_DealGetSWML2' : '*_',
        'SW_DealGetUnderlyingDealSWDML' : '*_',
        'SW_DealGetVersionHandle' : '+_',
        'SW_DealPickup' : '+_',
        'SW_DealPull' : '+_',
        'SW_DealReject' : '+_',
        'SW_DealRejectDK' : '+_',
        'SW_DealRelease' : '+_',
        'SW_DealRequestRevision' : '+_',
        'SW_DealSendChatMessage' : '+_',
        'SW_DealSetReportingStatus' : '*_',
        'SW_DealSinkDVHGetSWML' : '*_',
        'SW_DealSinkGetSWML' : '*_',
        'SW_DealSinkUpdatePrivateData' : '+_',
        'SW_DealStateStr' : '+_', # No session, so no Lock is taken
        'SW_DealSuggestMatch' : '+_',
        'SW_DealTerminate' : '+_',
        'SW_DealTransfer' : '+_',
        'SW_DealUpdateClearing' : '+_',
        'SW_DealUpdateClearingEx' : '+_',
        'SW_DealUpdate' : '+_',
        'SW_DealUpdatePrivateData' : '+_',
        'SW_DealUpdatePrivateDataEx' : '+_',
        'SW_DealWithdraw' : '+_',
        'SW_DealWithdrawSuggestMatch' : '+_',
        'SW_DealerDealStateStr' : '+_', # No session, so no Lock is taken
        'SW_Disconnect' : '*_',
        'SW_ErrorStr' : '__',
        'SW_ExtractDeals' : '*_',
        'SW_ExtractGetColumns' : '+_',
        'SW_GetActiveDealCount' : '+_',
        'SW_GetActiveDealIDs' : '+_',
        'SW_GetActiveDealInfo' : '+_',
        'SW_GetAddressList' : '+_',
        'SW_GetBrokerIDfromSwapsWireID' : '+_',
        'SW_GetCapabilities' : '+_',
        'SW_GetEndedDealInfo' : '+_',
        'SW_GetEndedDealInfoEx' : '+_',
        'SW_GetErrorDescription' : '+_', # No session, so no Lock is taken
        'SW_GetLastErrorSpecifics' : '+_', # No session, so no Lock is taken
        'SW_GetLastErrorSpecificsEx' : '+_', # No session, so no Lock is taken
        'SW_GetLegalEntities' : '+_',
        'SW_GetLibraryVersion' : '+_',
        'SW_GetLibraryVersionEx' : '+_',
        'SW_GetLongFromShortSWDML' : '+_',
        'SW_GetLongFromShortSWDMLEx' : '+_',
        'SW_GetMatchInfo' : '+_',
        'SW_GetMyBooks' : '+_',
        'SW_GetMyInterestGroups' : '+_',
        'SW_GetMyUserInfo' : '+_',
        'SW_GetParticipants' : '+_',
        'SW_GetSWDMLfromSWML' : '*_',
        'SW_GetStaticData' : '+_',
        'SW_GetSwapsWireIDfromBrokerID' : '+_',
        'SW_Initialise' : '__',
        'SW_Login' : '*_',
        'SW_LoginOnBehalf' : '*_',
        'SW_Logout' : '*_',
        'SW_MatchDelete' : '+_',
        'SW_MatchPull' : '+_',
        'SW_MatchPush' : '+_',
        'SW_MatchUpdate' : '++',
        'SW_Poll' : '+_', # No session, so no Lock is taken
        'SW_QueryDeals' : '*_',
        'SW_QueryDefaultMisMatch' : '+_',
        'SW_DealCompare' : '+_',
        'SW_DealCompareClosestMatch' : '+_',
        'SW_QueryREROSubmissions' : '+_',
        'SW_REROGetSWRML' : '+_',
        'SW_REROGetSubmissionState' : '+_',
        'SW_REROSubmissionStateStr' : '+_', # No session, so no Lock is taken
        'SW_ReSubmitNewBrokeredDeal' : '+_',
        'SW_ReSubmitNewBrokeredDealEx' : '+_',
        'SW_RegisterBatchCallback' : '*_',
        'SW_RegisterDealNotifyCallback' : '*_',
        'SW_RegisterDealNotifyExCallback' : '*_',
        'SW_RegisterSessionStateCallback' : '__',
        'SW_RequestValuationReport' : '+_',
        'SW_SendTelemetry' : '+_',
        'SW_SetApplicationInfo' : '+_',
        'SW_SetCallbackMode' : '__',
        'SW_SetMyInterestGroups' : '+_',
        'SW_SetCapability' : '*_',
        'SW_SubmitAmendment' : '+_',
        'SW_SubmitBackloadDeal' : '++',
        'SW_SubmitCancellation' : '+_',
        'SW_SubmitCancellationEx' : '+_',
        'SW_SubmitDraftAmendment' : '+_',
        'SW_SubmitDraftCancellation' : '+_',
        'SW_SubmitDraftNewDeal' : '++',
        'SW_SubmitDraftNewPrimeBrokerDeal' : '+_', # FIXME: Why no extended reporting?
        'SW_SubmitDraftNovation' : '+_',
        'SW_SubmitExercise' : '+_',
        'SW_SubmitExit' : '+_',
        'SW_SubmitExitEx' : '+_',
        'SW_SubmitMatchAmendment' : '+_',
        'SW_SubmitMatchCancellation' : '+_',
        'SW_SubmitMatchCancellationEx' : '+_',
        'SW_SubmitMatchExercise' : '+_',
        'SW_SubmitNewBackloadAndNovateDeal' : '++',
        'SW_SubmitNewBrokeredDeal' : '+_',
        'SW_SubmitNewBrokeredDealEx' : '+_',
        'SW_SubmitNewDirectDeal' : '++',
        'SW_SubmitNewMatchDeal' : '++',
        'SW_SubmitNewPrimeBrokerDeal' : '++',
        'SW_SubmitNovation' : '+_',
        'SW_SubmitPositionChange' : '+_',
        'SW_SubmitPostTradeEvent' : '++',
        'SW_SubmitPrimeBrokerAmendment' : '+_',
        'SW_SubmitREROBatchUpdate' : '+_',
        'SW_SubmitREROUpdate' : '+_',
        'SW_SubmitUnderlying' : '+_',
        'SW_SubmitValuationReport' : '+_',
        'SW_TransformXML' : '+_',
        'SW_ValidateXML' : '+_',
        # Internal
        'SW_BulkCancelCSV' : '*_',
        'API_ValidateXML_XSD' : '__',
        'API_ValidateXML_DTD' : '__',
        'SW_DealTransferAffirm' : '+_',
    }

    # Functions to check parameters
    param_check_funcs = {
        'const char* swmlVersion'  : 'CheckSWMLVersion',
        'const char* swdmlVersion' : 'CheckSWDMLVersion',
        'const char* FpMLVersion'  : 'CheckFpMLVersion',
        'const char* userID'       : 'CheckUserNameOrPassword',
        'const char* adminID'      : 'CheckUserNameOrPassword',
        'const char* password'     : 'CheckUserNameOrPassword',
        'const char* newPassword'  : 'CheckUserNameOrPassword',
        'const char* infoString'   : 'CheckInfoString',
        'const char* exitReason'   : 'CheckManditoryFreeText',
        'SW_DealMinorVersion revisionNumber' : 'CheckRevisionNumber',
        'SW_DealMajorVersion contractVersion' : 'CheckContractVersion',
        'SW_DealSide side' : 'CheckSide',
        'SW_DealSide sides' : 'CheckSideAllowAll',
    }
    # Functions to check types
    check_funcs = {
        'SW_SessionID*' : 'CheckOutPointer',
        'SW_LoginID*' : 'CheckOutPointer',
        'SW_DealID' : 'CheckDealID',
        'SW_DealMajorVersion' : 'CheckMajorVersion',
        'SW_DealMinorVersion' : 'CheckMinorVersion',
        'SW_DealPrivateVersion' : 'CheckPrivateVersion',
        'SW_DealVersionHandle' : 'CheckDVH',
        'SW_XML' : 'CheckXml',
        'SW_XML*' : 'CheckOutPointer',
        'const char*' : 'CheckInString',
        'const char**' : 'CheckOutPointer',
        'SW_DealVersionHandle*' : 'CheckOutPointer',
        'SW_BrokerRecipientID' : 'CheckInString',
        'SW_REROSubmissionID' : 'CheckREROId',
        'SW_REROSubmissionID*' : 'CheckOutPointer',
        'const void*' : 'CheckInPointer',
    }

    # Meta data for validating input XML
    # parameter name -> [ root tag, validation file ]
    xml_types = {
        'addressListQueryXML' : [ 'AddressListQuery', 'AddressListQuery.dtd' ],
        'disputeXML' : [ 'Dispute', 'TradeDispute.dtd' ],
        'exerciseXML' : [ 'Exercise', 'Exercise.xsd' ],
        'interestGroupXML' : [ 'InterestGroups', 'InterestGroups.dtd' ],
        'legalEntityListQueryXML' : [ 'LegalEntityListQuery', 'LegalEntityListQuery.dtd' ],
        'participantQueryXML' : [ 'ParticipantQuery', 'ParticipantQuery.dtd' ],
        'privateDataXML' : [ 'PrivateData', 'PrivateData.dtd' ],
        'submissionQueryXML' : [ 'SubmissionQuery', 'SubmissionQuery.dtd' ],
        'BrokerUpdateXML' : [ 'BrokerUpdate', 'BrokerUpdate.dtd' ],
        'dealListXML' : [ 'deals', 'dealListXML.dtd' ],
        'reportingStatusUpdateXML' : [ 'ReportingStatusUpdate', 'ReportingStatusUpdate.dtd' ],
        # Not taken as parameters: Used for validation internally
        '_addressListXML' : [ 'AddressList', 'AddressList.dtd' ],
        '_clearingStatusXML' : [ 'SCML', 'clearingstatus.dtd' ],
        '_publishingStatusXML' : [ 'PML', 'PublishingStatus.xsd' ],
        '_postTradeXML' : [ 'Exit', 'Exit.xsd' ],
        '_MCAMappingsXML' : [ 'MCAMappings', 'MCAMappingQuery.dtd' ],
        '_reportingStatusQueryXML' : [ 'ReportingStatusQuery', 'ReportingStatusQuery.dtd' ],
        '_modXML' : [ 'SinkUpdate', 'sinkupdate.dtd' ],
        'EndedDealInfoXML' : ['EndedDealInfoQuery', 'EndedDealInfoQuery.dtd'],
    }

    # Print a list of values prettily (lined up like a function call)
    def pretty_list(vals, len, commaStr=','):
        str = ''
        space = ''
        comma = ''
        nl = ''
        for v in vals:
            str += '%s%s%s%s' % (comma, nl, space, v)
            comma = commaStr
            nl = '\n'
            space = ' ' * len
        return str

    # Boilerplate helpers

    def get_sessionid_def(f):
        if f.lh or f.sh:
            return '\n    Trns::SessionId sessionId;\n'
        return ''

    def get_typeandname(arg):
        return arg.type + ' ' + arg.name

    def get_name(arg):
        return arg.name

    def get_trace_args(f):
        args = ['"%s"' % f.name]
        if f.lh or f.sh:
            args.append('sessionId')
        return ', '.join(args)

    def get_proto(f):
        return pretty_list(map(lambda a: a.type + ' ' + a.name, f.arguments), len(f.name) + 27)

    def is_string_arg(f, arg):
        return arg.base_type == 'string' and arg.type.find('void') == -1 and f.name != 'SW_ReleaseString'

    def get_impl_proto(f):
        args = []
        index = 1 if whitelist[f.name][0] == '*' else 0
        if index:
            args.append('APILock& lock')
        for arg in f.arguments:
            if arg.name in xml_types:
                args.append('const API::XmlObject& ' + arg.name)
            elif arg.base_type == 'dvh':
                args.append('const PDF::Link& ' + arg.name)
            elif arg.type == 'SW_BrokerDealID':
                args.append('const BLL::MultiPartDealIdType& ' + arg.name)
            elif is_string_arg(f, arg):
                args.append('const std::string& ' + arg.name)
            else:
                args.append(get_typeandname(arg))
        if f.lh or f.sh:
            args[index] = "const Session::SharedPtr& session"
        return pretty_list(args, len(f.name) + 23)

    def get_call(f):
        args = []
        index = 1 if whitelist[f.name][0] == '*' else 0
        if index:
            args.append('lock')
        for arg in f.arguments:
            if arg.name in xml_types:
                args.append('*parsed_' + arg.name)
            elif arg.base_type == 'dvh':
                args.append('link_' + arg.name)
            elif arg.type == 'SW_BrokerDealID':
                args.append('multi_' + arg.name)
            elif is_string_arg(f, arg):
                args.append('str_' + arg.name)
            else:
                args.append(get_name(arg))
        if f.lh or f.sh:
            args[index] = "session"
        return pretty_list(args, len(f.name) + 37)

    def get_log(f):
        def fmt(a):
            if a.name.upper().find('PASSWORD') != -1:
                # Don't print passwords in the log
                return '<< ScopedTrace::ParameterCheck("' + a.name + '", "[PASSWORD]")'
            else:
                return '<< ScopedTrace::ParameterCheck("' + a.name + '", ' + a.name + ')'
        if len(f.arguments) == 0:
            return ''
        return 'logger ' + pretty_list(map(fmt, f.arguments), len('               '),'') + ';'

    def get_session_ptr(f):
        if not f.lh and not f.sh:
            return ''
        h = 'sh'
        if f.lh:
            h = 'lh'
        if whitelist[f.name][0] in ['+','*']:
            return """
        Session::SharedPtr session = lock.GetSession();
        sessionId = session->GetSessionId();\n"""
        return """
        Session::SharedPtr session = API::Session::Get(%s);
        sessionId = session->GetSessionId();\n""" % h

    def get_dvh_log(f):
        if not f.output:
            return ''
        n = f.arguments[-1].name
        t = f.arguments[-1].type
        return """
               << ScopedTrace::ParameterCheck("(%s)", %s ? *%s :(%s)0)""" % (n, n, n, t[:-1])

    def get_lh(f):
        if not f.lh:
            if not f.sh:
                return ''
            return 'sh'
        return 'lh'

    def get_exception_handler(f):
        sessid = 'sessionId' if f.lh or f.sh else 'Trns::SessionId()'
        dvh = f.dvhName if f.takesDVH else '0'
        ext = 'true' if whitelist[f.name][1] in ['+','*'] else 'false'
        return 'ErrorDecoder::ExceptionHandler(%s, %s, %s)' % (sessid, ext, dvh)

    def get_dvh_exception_handler(f):
        if not f.takesDVH:
            return ''
        return """
    catch (const PDF::CannotSaveObsoleteVersion& ex)
    {
        SW_LOGF("API-RETURN", "CannotSaveObsoleteVersion: " << ex.what() << " returning SWERR_HandleNotLatest");
        CommonError e(__FILE__ "[" SW_STRINGIFY(__LINE__) "] - ", __FILE__, __LINE__, SWERR_HandleNotLatest);
        e << %s;
        API::ErrorDecoder::SetLastErrorSpecifics(e.GetMessage());
        return SWERR_HandleNotLatest;
    }""" % f.arguments[1].name

    def get_lock_def(f):
        if whitelist[f.name][0] in ['+','*']:
            if not f.lh:
                if not f.sh:
                    return '\n'
                return 'APILock lock(sh, "%s");\n' % f.name
            return 'APILock lock(lh, "%s");\n' % f.name
        return 'APILock lock;\n'

    ostream.write('// File generated by mkapi.py - do not edit!\n')
    ostream.write('#include <comn_lib/comn_platform.h>\n')
    ostream.write('#include <comn_lib/comn_transaction.h>\n')

    for f in parse_api.parse(api_headers):
        if f.name not in whitelist:
            print "Function %s is not in the whitelist" % f.name
            sys.exit(-1)

        # Forward decl of implementation
        ostream.write('\nextern %s %sImpl(%s);\n\n' % (f.returnType, f.name, get_impl_proto(f)))
        # Function body
        ostream.write("""
extern "C"
SW_CLIENT_API
%s STDAPICALLTYPE %s(%s)
{%s
    try
    {
        %s%s
        // Print parameters
        ScopedTrace trace(%s);
        Comn::Logger logger;
        %s
        SW_LOGF("API-CALL", ScopedTrace::SetCallLog("API-CALL", trace, logger));

        // Verify parameters
""" % (f.returnType, f.name, get_proto(f), get_sessionid_def(f), get_lock_def(f),
       get_session_ptr(f), get_trace_args(f), get_log(f)))

        # Print code to clear all output args before checking them
        for arg in f.arguments:
            if arg.output:
                ostream.write('        if(%s) *%s = (%s)0;\n' % (arg.name, arg.name, arg.type[:-1]))

        for arg in f.arguments:
            if arg.optional:
                if not arg.output:
                    ostream.write('        %s = %s ? %s : "";\n' % (arg.name, arg.name, arg.name))
            elif arg.type + ' ' + arg.name in param_check_funcs:
                ostream.write('        %s(session, %s);\n' % (param_check_funcs[arg.type + ' ' + arg.name], arg.name))
            elif arg.type in check_funcs:
                ostream.write('        %s(%s);\n' % (check_funcs[arg.type], arg.name))

        for arg in f.arguments:
            if arg.name in xml_types:
                info = xml_types[arg.name]
                ostream.write('        std::auto_ptr<XmlObject> parsed_%s(GetValidatedXML(session, %s, "%s"));\n' % (arg.name, arg.name, info[0]))
            elif arg.type == 'SW_BrokerDealID':
                ostream.write('        const BLL::MultiPartDealIdType multi_%s(GetValidatedBrokerId(session, %s));\n' % (arg.name, arg.name))
            elif arg.base_type == 'dvh':
                ostream.write('        const PDF::Link link_%s(%s);\n' % (arg.name, arg.name))
            elif is_string_arg(f, arg):
                ostream.write('        const std::string str_%s(%s);\n' % (arg.name, arg.name))

        error_return = 'err' if f.returnType == 'SW_ErrCode' else '0'
        transact_decl = 'Comn::Transaction tran(Comn::DBTM_PERSISTENT);\n' if f.returnType == 'SW_ErrCode' else '';
        transact_ok = 'if (returnCode == SWERR_Success) tran.Commit();\n' if f.returnType == 'SW_ErrCode' else '';


        ostream.write("""
        %s
        // Call the implementation
        %s returnCode = %sImpl(%s);
        %s
        // Log and return the result
        logger.reset();
        logger << ScopedTrace::ParameterCheck("returnCode", returnCode)%s;
        SW_LOGF("API-RETURN", ScopedTrace::SetCallLog("API-RETURN", trace, logger));
        return returnCode;
    }
    catch (...)
    {
        SW_ErrCode err = %s;
        SW_LOGF("API-RETURN", "Unexpected exception: returning " << err);
        return %s;
    }
}

""" % (transact_decl, f.returnType, f.name, get_call(f), transact_ok,
       get_dvh_log(f), get_exception_handler(f), error_return))

    # Write the xml metadata
    ostream.write('static const XMLInfo xmlInfo[] = {\n')
    for n,v in xml_types.items():
        ostream.write('    { "%s", "%s", "%s" },\n' % (v[0], v[1], n))
    ostream.write('    { 0, 0, 0 }\n};\n')


if __name__ == "__main__":
    api_headers = [ 'sw_api_inc/sw_api.h', 'sw_api/api_private.h' ]
    if len(sys.argv) > 1:
        api_headers = sys.argv[1:len(sys.argv)-1]
    os = sys.stdout
    if len(sys.argv) > 3:
        import dependencies
        deps = api_headers + [__file__]
        if not dependencies.IsTargetOutOfDate([sys.argv[-1]], deps):
            print 'Source files unchanged, skipping generation of %s' % sys.argv[-1]
            sys.exit(0)
        os = StringIO()
    generate(api_headers, os)
    if len(sys.argv) > 3:
        f = open(sys.argv[-1], 'w')
        f.write(os.getvalue())
        f.close()
