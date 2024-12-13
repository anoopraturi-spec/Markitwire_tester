#!/usr/bin/env python
import re
import sys

# Superceeded functions
ObsoleteFunctions = {
    'SW_BrokeredDealGetPickupIdentityByRecipient' : '',
    'SW_BrokeredDealGetRecipientIDs' : '',
    'SW_BrokeredDealGetRejectReasonByRecipient' : '',
    'SW_BrokeredDealGetState' : '',
    'SW_BrokeredDealGetStatusByRecipient' : '',
    'SW_DealAllowDeClearing' : '',
    'SW_DealCheckClearingEligibility' : '',
    'SW_DealGetBrokerContractVersionNumber' : '',
    'SW_DealGetBrokerRevisionNumber' : '',
    'SW_DealGetClearingXML' : '',
    'SW_DealGetInfo' : '',
    'SW_DealGetSWML2' : '',
    'SW_DealSinkUpdatePrivateData' : '',
    'SW_DealUpdateClearing' : '',
    'SW_DealUpdateClearingEx' : '',
    'SW_DealUpdatePrivateData' : '',
    'SW_DealUpdatePrivateDataEx' : '',
    'SW_ErrorStr' : '',
    'SW_ExtractDeals' : '',
    'SW_ExtractGetColumns' : '',
    'SW_GetActiveDealCount' : '',
    'SW_GetLastErrorSpecifics' : '',
    'SW_GetLibraryVersion' : '',
    'SW_GetLongFromShortSWDML' : '',
    'SW_GetSwapsWireIDfromBrokerID' : '',
    'SW_QueryREROSubmissions': '',
    'SW_REROGetSWRML': '',
    'SW_REROGetSubmissionState': '',
    'SW_REROSubmissionStateStr': '',
    'SW_ReSubmitNewBrokeredDeal' : '',
    'SW_RegisterDealNotifyCallback' : '',
    'SW_SubmitCancellation' : '',
    'SW_SubmitExit' : '',
    'SW_SubmitMatchCancellation' : '',
    'SW_SubmitNewBrokeredDeal' : '',
    'SW_SubmitREROBatchUpdate': '',
    'SW_SubmitREROUpdate': '',
}

# Functions that return integers, not error codes
ReturnIntegers = {
    'SW_DealGetBrokerRevisionNumber' : '',
    'SW_GetLibraryVersion' : '',
    'SW_GetActiveDealCount' : '',
    'SW_DealGetBrokerContractVersionNumber' : '',
}

# Name of parameters that may be optional
OptionalParameterNames = {
    'addressListQueryXML' : '',
    'messageText' : '',
    'cancellationFeeXML' : '',
    'participantQueryXML' : '',
    'queryResultXML_out' : '',
    'dealID_out' : '',
    'contractVersion_out' : '',
    'privateVersion_out' : '',
    'side_out' : '',
    'batchName' : '',
    'newValue' : '',
}
# Finer control over per-function optional parameters
OptionalFuncParameterNames = {
    'SW_Connect.server' : '',
    'SW_DealWithdraw.newDealVersionHandle_out' : '',
    'SW_SubmitNewBrokeredDeal.newDealVersionHandle_out' : '',
    'SW_ReSubmitNewBrokeredDeal.newDealVersionHandle_out' : '',
    'SW_SubmitNewBrokeredDealEx.newDealVersionHandle_out' : '',
    'SW_ReSubmitNewBrokeredDealEx.newDealVersionHandle_out' : '',
    'SW_DealTerminate.newDealVersionHandle_out' : '',
    'SW_DealAmendDraft.recipientXML' : '',
    'SW_SubmitDraftNewDeal.recipientXML' : '',
    'SW_SubmitDraftNewPrimeBrokerDeal.recipientsXML' : '',
    'SW_SubmitDraftCancellation.recipientXML' : '',
    'SW_SubmitDraftAmendment.recipientXML' : '',
    'SW_DealAmendDraftPrimeBroker.recipientsXML' : '',
    'SW_DealAffirm.SWDML' : '',
    'SW_MatchUpdate.SWDML' : '',
    'SW_CSVToXML.xmlVersion': ''
}

# Base types of arguments. Anything else is 'integer'
base_types = {
    'const char*' : 'string',
    'const void*' : 'string',
    'SW_XML' : 'string',
    'void*' : 'string',
    'SW_REROSubmissionID' : 'string',
    'SW_BrokerRecipientID' : 'string',
    'SW_BrokerDealID' : 'string',
    'SW_DealVersionHandle' : 'dvh',
    'PDSQUERYHANDLER' : 'callback',
    'SW_BatchCallbackPtr' : 'callback',
    'SW_SessionStateCallbackPtr' : 'callback',
    'SW_DealNotifyCallbackPtr' : 'callback',
    'SW_DealNotifyExCallbackPtr' : 'callback',
}

class Function(object):
    """ Class representing a function"""
    pass

class Argument(object):
    """ Class representing a single function argument"""
    def __repr__(self):
        return "<Arg {}({})>: {}".format(self.name, self.type, self.docs)

tag_re = re.compile(r'<.*?>') # Matches anything between <>
ref_re = re.compile(r'see @ref .+', re.IGNORECASE)
msp_re = re.compile(r'\s+') # multiple whitespace

def clean_docs(s):
    """ Remove doxygen formatting from argument documentation"""
    s = tag_re.sub('', s)
    s = ref_re.sub('', s)
    for marker in ['@c ', '@a ', '@ref ']:
        s = s.replace(marker, '')
    s = s.strip()
    if s[-1] == ',':
        s = s[:-1]
        s = s.strip()
    if s[-1] != '.':
        s = s + '.'
    return msp_re.sub(' ', s) # Remove multiple spaces


def functions_gen(api_headers):
    in_func = False
    deprecated = ''
    func = ''
    brief = ''
    param = None
    paramdocs = {}

    for h in api_headers:
        for line in open(h):
            line = line.rstrip(' \r\n')

            if param is not None:
                if not line.startswith(' * '):
                    param = None
                elif line.startswith(' * @'):
                    param = None
                else:
                    paramdocs[param] += line[2:]
                    continue

            if not in_func and line.startswith('SW_CLIENT_API'):
                in_func = True;
                func = line[14:]
            elif not in_func and line.startswith(' * @deprecated '):
                deprecated = line[15:]
            elif not in_func and line.startswith(' * @ingroup '):
                ingroup = line[12:]
            elif not in_func and line.startswith(' * @brief '):
                brief = line[10:]
            elif not in_func and line.startswith(' * @param'):
                line = line[10:]
                if line.startswith('out]'):
                    line = line[4:]
                param, paramdoc = line.split(None, 1)
                paramdocs[param] = paramdoc

            elif in_func:
                func += line
                if line.endswith(');'):
                    #func = msp_re.sub(' ', func) # Remove multiple spaces

                    if func.startswith('SW_ErrCode STDAPICALLTYPE ') \
                            or func.startswith('const char* STDAPICALLTYPE '):
                        yield func.replace(' STDAPICALLTYPE', ''), brief, paramdocs, ingroup, deprecated

                    in_func = False
                    deprecated = ''
                    func = ''
                    brief = ''
                    ingroup = ''
                    paramdocs = {}


def parse(api_headers):

    # Convert function parameter list into args.name|type]
    def fix_args(args, f, docs):
        new_args = []
        i = 0
        f.callback = None
        while i + 1 < len(args):
            arg = Argument()
            if args[i] in ['const', 'enum', 'unsigned'] or (args[i] == 'long' and args[i + 1] == 'long'):
                arg.name = args[i + 2]
                arg.type = args[i] + ' ' + args[i + 1]
                i += 3
            else:
                arg.name = args[i + 1]
                arg.type = args[i]
                i += 2
            arg.output = arg.name.find('_out') != -1
            arg.xml = arg.name.endswith('XML');
            arg.optional = arg.name in OptionalParameterNames or \
                           f.name + '.' + arg.name in OptionalFuncParameterNames
            if arg.type in base_types:
                arg.base_type = base_types[arg.type]
            else:
                arg.base_type = 'integer'
            if arg.base_type == 'callback':
                f.callback = arg.type
            if arg.name in docs:
                arg.docs = clean_docs(docs[arg.name])
            else:
                arg.docs = ''
            new_args.append(arg)
        return new_args

    sep_re = re.compile(r'[\s,;()]+')
    # Parse the 1 line function prototypes into the data structure to return
    for line, brief, paramdocs, ingroup, deprecated in functions_gen(api_headers):
        line = [word for word in sep_re.split(line)]
        if len(line) >= 2:
            f = Function()
            f.briefdoc = brief
            if line[0] == 'SW_ErrCode':
                f.name = line[1]
                f.returnType = 'SW_ErrCode'
                index = 2
            else:
                f.name = line[2]
                f.returnType = 'const char*'
                index = 3
            f.obsolete = f.name in ObsoleteFunctions
            f.returnsInteger = f.name in ReturnIntegers
            f.arguments = fix_args(line[index:], f, paramdocs)
            f.ingroup = ingroup
            f.deprecated = deprecated
            size = len(f.arguments)
            f.output = size > 0 and f.arguments[-1].output
            f.takesDVH = size > 1 and f.arguments[1].type == 'SW_DealVersionHandle'
            if f.takesDVH:
                f.dvhName = f.arguments[1].name
            f.returnsDVH = size > 0 and f.arguments[-1].type == 'SW_DealVersionHandle*'

            try:
                first_arg_type = f.arguments[0].type
                f.sh = (first_arg_type == 'SW_SessionID')
                f.lh = (first_arg_type == 'SW_LoginID')
            except IndexError:
                f.sh = f.lh = False

            yield f


def parse_const(api_constants):
    """Parses constants from header files and returns dict of them.
    WARNING provide headers in correct order (as in dependecy)

    >>> constants = parse_const(['sw_api_inc/sw_api_errorcodes.h',
                                 'sw_api_inc/sw_api_constants.h'])
    """

    comment = re.compile(r'\s*/\*.+\*/$')

    constants = {}
    for c in api_constants:
        for i, line in enumerate(open(c)):
            line = line.rstrip(' \r\n')

            if line.startswith('#define '):
                try:
                    name, rest = msp_re.split(line[8:], maxsplit=1)
                except ValueError:
                    continue
                raw_val = comment.sub('', rest)

                try:
                    constants[name] = eval(raw_val, {}, constants)
                except SyntaxError:
                    print >> sys.stderr, 'ERROR Cannot parse {}:{}:{}'.format(c, i, line)
                    raise

    return constants


# If called as a stand alone script, we print out a summary of the parsed functions.
if __name__ == "__main__":
    api_headers = ['sw_api_inc/sw_api.h', 'sw_api/api_private.h']
    if len(sys.argv) > 1:
        api_headers = sys.argv[1:len(sys.argv)]

    for f in parse(api_headers):
        print f.name + ': ' + f.briefdoc
        for a in f.arguments:
            print '    %s(%s) : %s' % (a.type, a.name, a.docs)

