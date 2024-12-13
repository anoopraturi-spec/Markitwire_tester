#!/usr/bin/python

""" Generate a C++ wrapper for the MarkitWire API."""

import sys
import parse_api

def generate(api_headers, ostream=sys.stdout):

    ostream.write( """
/**
 * Auto-generated file - do not edit!
 * Please derive from this class to override any methods behaviour.
 */
#ifndef SW_API_SESSION_H
#define SW_API_SESSION_H
#include <sw_api_inc/sw_api.h>
#include <stdexcept>
#include <string>
#include <cstring>
#include <vector>
#include <iostream>

#ifdef WIN32
#pragma warning( disable : 4100 ) // 'identifier' : unreferenced formal parameter
#endif

typedef std::string ret_t;

/**
 * The exception thrown when any API function returns an error.
 */
struct APIError : public std::exception
{
    APIError(const char* function, SW_ErrCode result, const ret_t& errorMessage, const ret_t& resultText = ret_t())
        : m_function(function),
        m_result(result),
        m_what(errorMessage),
        m_resultText(resultText)
    { }

    ~APIError() throw ()
    { }

    const char* what() const throw () { return m_what.c_str(); }

    ret_t m_function;
    SW_ErrCode m_result;
    ret_t m_what;
    ret_t m_resultText;
};

/**
 * Base class representing an API Session.
 */
class APISessionBase
{
    /// Allow transparent passing of various string types to API calls.
    struct StringConverter
    {
        StringConverter(const char* str) : m_str(str) { }
        StringConverter(const std::string& str) : m_str(str.c_str()) { }
        operator const char*() const { return m_str; }
        const char* m_str;
    };

    /// Calls OnBeginCall/OnEndCall for each function
    struct APIScoper
    {
        APIScoper(APISessionBase* session, const char* function)
            : m_session(session), m_function(function)
        {
            //std::cout << "-> " << m_function << std::endl;
            m_session->OnBeginCall(m_function);
        }
        ~APIScoper()
        {
            //std::cout << "<- " << m_function << std::endl;
            m_session->OnEndCall(m_function);
        }
        APISessionBase* m_session;
        ret_t m_function;
    };


public:
    /// Convert arguments for xml strings, regular strings and DVH's.
    typedef const StringConverter& xml_t;
    typedef const StringConverter& str_t;
    typedef const StringConverter& dvh_t;

    // Allow The user to provide a dummy API for offline testing.
#ifdef SW_FAKE_API
protected:
#include "fake_api.h"
public:
#endif

    APISessionBase()
        : m_sh(0), m_lh(0)
    {
    }

    virtual ~APISessionBase()
    {
    }
""")

    # Write the implementation of each method wrapping the API
    for f in parse_api.parse(api_headers):
        if f.name == 'SW_QueryDeals':
            continue
        f.stateless = not (f.lh or f.sh) and f.name not in ['SW_Connect', 'SW_Disconnect', 'SW_Login', 'SW_Logout']
        if f.obsolete:
            ostream.write('#ifdef SW_USE_OBSOLETE_API_FUNCTIONS\n')

        def get_output_param_type(f):
            """Return the type that should be returned from the class method"""
            if f.returnsInteger:
                return 'long'
            if f.returnType == 'const char*':
                return 'ret_t'
            if f.output and f.arguments[-1].type in ['SW_LoginID*', 'SW_SessionID*', 'SW_DealID*', 'SW_DealMajorVersion*',
                                                     'SW_DealPrivateVersion*', 'SW_DealSide*', 'enum SW_DealState*',
                                                     'enum SW_DealerDealState*', 'unsigned int*']:
                return f.arguments[-1].type.strip('*')
            return 'ret_t'if f.output else 'void'

        output_param_type = get_output_param_type(f)

        ostream.write('    /// %s\n    ' % f.name)
        ostream.write('%s ' % ('static' if f.stateless else 'virtual'))

        def get_proto(f):
            """"Print the prototype for an API method"""
            def get_param_str(arg):
                typemap = { 'SW_XML' : 'xml_t', 'const char*' : 'str_t', 'SW_BrokerDealID' : 'str_t',
                            'SW_DealVersionHandle' : 'dvh_t', 'SW_REROSubmissionID' : 'str_t' }
                if arg.type in typemap:
                    return typemap[arg.type] + ' ' + arg.name
                return arg.type + ' ' + arg.name

            start = 1 if f.lh or f.sh else 0 # Hide lh/sh
            end = -1 if f.output else len(f.arguments)
            return ', '.join(get_param_str(a) for a in f.arguments[start:end])

        ostream.write('%s %s(%s)\n' % (output_param_type, f.name.replace('SW_', '', 1), get_proto(f)))
        ostream.write('    {\n')
        if output_param_type == 'ret_t':
            if f.returnType != 'const char*':
                ostream.write('        const char* out = 0;\n')
        elif output_param_type not in [ 'void', 'long', 'std::string' ]:
            ostream.write('        %s out;\n' % output_param_type)
        ostream.write('        %s ret;\n' % f.returnType)
        if not f.stateless:
            ostream.write('        APIScoper scope(this, "%s");\n' % f.name)
            if f.returnType == 'SW_ErrCode':
                ostream.write('        std::string lastError;\n')
            ostream.write('        do {\n')

        def get_call(f):
            """Print the call to the underlying API function"""
            def get_arg_name(arg):
                return 'm_' + arg.name if arg.name in ['lh','sh'] else arg.name
            end = -1 if f.output else len(f.arguments)
            str = ', '.join(get_arg_name(a) for a in f.arguments[:end])
            if f.output and len(f.arguments) > 1:
                str += ', '
            return str + '&out' if f.output else str

        ostream.write('        ret = %s(%s);\n' % (f.name, get_call(f)))

        check_suffix = ""
        if not f.stateless and f.returnType == 'SW_ErrCode':
            ostream.write('        } while (ret < SWERR_Success && ShouldRetry("%s", ret, lastError));\n' % f.name)
            check_suffix = ", lastError"
        extra = { 'SW_Connect' : 'm_sh = out', 'SW_Disconnect' : 'm_sh = 0',
                  'SW_Login' : 'm_lh = out', 'SW_Logout' :  'm_lh = 0' }
        if f.name in extra:
            ostream.write('        %s;\n' % extra[f.name])
        if f.returnType == 'const char*':
            ostream.write('        return make_string(ret);\n');
        elif output_param_type == 'ret_t':
            ostream.write('        return check("%s", ret, out%s);\n' % (f.name, check_suffix));
        elif output_param_type == 'void':
            ostream.write('        (void)check("%s", ret%s);\n' % (f.name, check_suffix));
        elif output_param_type == 'long':
            ostream.write('        return static_cast<%s>(check("%s", ret%s));\n' % (output_param_type, f.name, check_suffix));
        else:
            ostream.write('        (void)check("%s", ret%s);\n        return out;\n' % (f.name, check_suffix));

        ostream.write('    }\n');
        if f.obsolete:
            ostream.write('#endif // SW_USE_OBSOLETE_API_FUNCTIONS\n')
        ostream.write('\n');

    ostream.write("""
    virtual std::vector<ret_t> QueryDeals(xml_t queryXML)
    {
        const char* out = 0;
        SW_ErrCode ret;
        APIScoper scope(this, "SW_QueryDeals");
        std::string lastError;
        do {
            m_queryDealsResults.clear();
            m_queryDealsResults.reserve(32); // Prevent some memory churn
            ret = SW_QueryDeals(m_lh, queryXML, &out, (void*)this, &QueryDealsThunk);
        } while (ret < SWERR_Success && ShouldRetry("SW_QueryDeals", ret, lastError));
        if (ret == SWERR_Success &&
            strstr((const char*)queryXML, "<SinkQuery>"))
        {
            // Sink Query XML was passed, so poll until we get the results back.
            // If a batch size was passed, we are done when ResultBatch=Complete.
            // If no batch size was passed, we are done when we get back one result.
            // This code assumes the user is in sync mode.
            bool expectMany = strstr((const char*)queryXML, "<ResultBatchSize>") != 0;
            const char* complete = "<ResultBatch>Complete</ResultBatch>";
            while (m_queryDealsResults.empty() ||
                   (expectMany && !strstr(m_queryDealsResults.back().c_str(), complete)))
            {
                Poll(1000, 1000);
            }
        }
        check("SW_QueryDeals", ret, lastError);
        return m_queryDealsResults;
    }

    virtual SW_ErrCode STDAPICALLTYPE OnQueryDeals(SW_XML resXML, SW_ErrCode retCode)
    {
        (void)retCode;
        m_queryDealsResults.push_back(resXML); // Stash away results for the caller
        return SWERR_Success;
    }

protected:

    SW_SessionID m_sh; ///< Our session handle
    SW_LoginID   m_lh; ///< Our login handle
    std::vector<ret_t> m_queryDealsResults; ///< Results of query deals

    /// Convert an API allocated string to a ret_t without leaking.
    static ret_t make_string(const char* str)
    {
        if (!str)
            return ret_t();
        ret_t text(str);
        SW_ReleaseString(str);
        return text;
    }

    /// Check the result of an API call, throw APIError if it failed.
    static SW_ErrCode check(const char* function, SW_ErrCode result,
                            const std::string& lastError = std::string())
    {
        std::string error(lastError.empty() ? GetLastErrorSpecificsEx() : lastError);
        if (result < SWERR_Success)
            throw APIError(function, result, error);
        return result;
    }

    /// Check the result of an API call returning an output string, throw APIError if it failed.
    static ret_t check(const char* function, SW_ErrCode result,
                       const char* output, const std::string& lastError = std::string())
    {
        if (result < SWERR_Success)
        {
            std::string error(lastError.empty() ? GetLastErrorSpecificsEx() : lastError);
            throw APIError(function, result, error, make_string(output));
        }
        return make_string(output);
    }

    /// Call the derived OnError to determine if we should retry.
    virtual bool ShouldRetry(const char* function, SW_ErrCode result, std::string& lastError)
    {
        if (lastError.empty())
            lastError = GetLastErrorSpecificsEx();
        APIError ex(function, result, lastError);
        return OnError(ex);
    }

    /// Override to handle errors. If @c true is returned, the call will be retried.
    virtual bool OnError(const APIError&)
    {
        return false; // By default, don't retry errors
    }

    // Override to perform an action before an API call is made
    virtual void OnBeginCall(const ret_t& /*function*/) { }

    // Override to perform an action once an API call completes.
    virtual void OnEndCall(const ret_t& /*function*/) { }

    static SW_ErrCode STDAPICALLTYPE QueryDealsThunk(SW_LoginID lh, void* tag, SW_XML resXML, SW_ErrCode retCode)
    {
        return reinterpret_cast<APISessionBase*>(tag)->OnQueryDeals(resXML, retCode);
    }

private:
    /// Disallow copying and assignment.
    APISessionBase(const APISessionBase& rhs);
    APISessionBase& operator=(const APISessionBase& rhs);
};
#endif // SW_API_SESSION_H
""")

# Takes an optional list of files on the cmdline.
# These files are assumed to be a list of API headers to parse.
# NOTE: If more than 1 file is supplied the last file is not parsed as an API header
# but treated as the output file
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

