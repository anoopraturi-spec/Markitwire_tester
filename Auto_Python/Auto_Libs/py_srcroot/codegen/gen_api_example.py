#!/usr/bin/python
""" Generate a set of callable commands for the MarkitWire API example."""

import sys
import parse_api
import textwrap

# map of arg names to default values
arg_defaults = {
    'FpMLVersion'          : ('4.2',            'FpML_4_2'),
    'enable'               : ('1',              '1 (Enable)'),
    'effectiveDate'        : ('0',              'Today'),
    'reportDate'           : ('0',              'Today'),
    'endedTimeStartSpan'   : ('0',              'Today'),
    'contractVersion'      : ('-1',             'SWS_LATESTVERSION'),
    'eligibilityType'      : ('clearing',       'SWE_Clearing'),
    'majorVersion'         : ('-1',             'SWS_LATESTVERSION'),
    'maxtime'              : ('60000',          '60 Seconds'),
    'messageText'          : ('',               'Empty'),
    'minorVersion'         : ('-1',             'SWS_LATESTVERSION'),
    'revisionNumber'       : ('1',              'Revision 1'),
    'privateDataXML'       : ('<PrivateData/>', 'Empty XML'),
    'privateVersion'       : ('-1',             'SWS_LATESTVERSION'),
    'reserved'             : ('0',              '0'),
    'side'                 : ('-1',             'SWS_MYSIDE'),
    'sides'                : ('-2',             'SWS_ALLSIDES'),
    'timeout'              : ('60000',          '60 Seconds'),
    'contractVersion'      : ('1',              '1'),
    'oldDealVersionHandle' : ('$?',             '$?'),
    'dealVersionHandle'    : ('$?',             '$?'),
    'xmltype'              : ('swdml',          'SWX_SWDML'),
}

def generateDefaultLookup(ostream):
    ostream.write('std::string GetDefaultArgumentValue(const std::string& name)\n{\n    ')
    for k,v in arg_defaults.iteritems():
        value, helpString = v
        ostream.write('if (name == "%s") { return "%s"; }\n    else ' % (k, value))
    ostream.write('return std::string();\n}\n\n')

def generateDefaultHelp(name, docs):
    if name in arg_defaults:
        docs += ' Default: %s.' % arg_defaults[name][1]
    return docs

def generate(api_headers, ostream=sys.stdout):

    ostream.write("""/* Auto-generated file - do not edit! */
#ifdef _WIN32
#pragma warning(disable : 4100) // 'Unreferenced formal parameter'
#endif
""")

    generateDefaultLookup(ostream)

    # Write the implementation of each method wrapping the API
    for f in parse_api.parse(api_headers):
        if f.name in ['SW_Connect', 'SW_Disconnect', 'SW_Login', 'SW_Logout']:
            continue
        if f.callback != None:
            continue
        if f.name in ['SW_DealGetIDVersionsAndSide', 'SW_ExtractDeals']:
            continue # FIXME

        classname = f.name.replace('SW_', '', 1)
        startarg = 1 if f.lh or f.sh else 0 # Hide lh/sh
        endarg = -1 if f.output else len(f.arguments)
        funcargs = f.arguments[startarg:endarg]

        helpsummary = '%s: %s\\n' % (classname, f.briefdoc)
        session_prefix = '[@session.]' if f.lh or f.sh else ''
        helpargs = 'Usage: %s%s %s\\n' % (session_prefix, classname, ', '.join(map(lambda a: a.name, funcargs)))
        if len(funcargs) > 0:
            helpargs += 'Where:\\n'
            for arg in funcargs:
                text = textwrap.dedent(generateDefaultHelp(arg.name, arg.docs).replace('"', '\\"')).strip()
                text = textwrap.fill(text, width=77 - len(arg.name), initial_indent='', subsequent_indent=' '*(len(arg.name)+2))
                helpargs += '%s: %s\\n' % (arg.name, text.replace('\n','\\n'))
        # FIXME: This is messy
        def is_void_type(f):
            """Return the type that should be returned from the class method"""
            if f.returnsInteger:
                return False
            if f.returnType == 'const char*':
                return False
            if f.output and f.arguments[-1].type in ['SW_LoginID*', 'SW_SessionID*', 'SW_DealID*', 'SW_DealMajorVersion*',
                                                     'SW_DealPrivateVersion*', 'SW_DealSide*', 'enum SW_DealState*',
                                                     'enum SW_DealerDealState*', 'unsigned int*']:
                return False
            return False if f.output else True

        ostream.write("""\
static struct %s : public Command
{
    %s() : Command("%s",
        "%s"
        "%s")
    { }
    std::string Call(APISessionBase* session, std::vector<std::string>& args) const
    {
""" % (classname, classname, classname, helpsummary, helpargs))

        calltext = 'APISessionBase::'
        if f.lh or f.sh:
            ostream.write('        CheckSession(session, "%s");\n' % classname)
            calltext = 'session->'
        ostream.write('CheckArgs("%s", %d, args);' % (classname, len(funcargs)))
        if is_void_type(f):
            ostream.write('        %s%s(' % (calltext, classname))
        else:
            ostream.write('        return Convert(%s%s(' % (calltext, classname))

        args = []
        i = 0
        for arg in funcargs:
            cast = ''
            c_str = ''
            conv_fn = arg.base_type.title()
            if arg.base_type == 'integer':
                cast = '(' + arg.type + ')'
            else:
                c_str = '.c_str()'
            def GetArgConversionFn(arg):
                if arg.name == 'privateDataXML':
                    return 'PrivateData'
                return arg.base_type.title();
            args.append('%s%sArg(session, "%s", args[%d])%s' % (cast, GetArgConversionFn(arg), arg.name, i, c_str))
            i = i + 1

        ostream.write('%s' % (',\n' + (' ' * 23)).join(args))
        if is_void_type(f):
            ostream.write(');\n        return "";\n')
        else:
            ostream.write('));\n')

        ostream.write("""\
    }
} %sCommand;

""" % classname)

if __name__ == "__main__":
    api_headers = [ 'sw_api_inc/sw_api.h' ]
    if len(sys.argv) > 1:
        api_headers = sys.argv[1:len(sys.argv)-1]
    os = sys.stdout
    if len(sys.argv) > 2:
        import dependencies
        deps = api_headers + [__file__]
        if not dependencies.IsTargetOutOfDate([sys.argv[-1]], deps):
            print 'Source files unchanged, skipping generation of %s' % sys.argv[-1]
            sys.exit(0)
        os = open(sys.argv[-1], 'w')
    generate(api_headers, os)

