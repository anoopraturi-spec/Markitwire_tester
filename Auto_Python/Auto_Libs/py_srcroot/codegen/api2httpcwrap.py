import apipatterns
import re

def urlname(f):
    return re.sub('^SW_', '', f).lower()

def params(first, n = 1):
    return " ".join(
        ["<< Arg::%s(%s)" % (x, x) for x in f[first:(first - 1) + 2 * n: 2]])

def dvhUrl(pos = 3):
    return '<< %s' % f[pos]

class CWrapGenerator(object):

    def getCodeString(self, method, uri, params, outType):
        return """
#include "includes.h"

namespace
{
    static inline void impl(%(argDecl)s)
    {
        Uri uri;
        %(method)s request(Login(Login::get(lh)), uri %(uri)s);
        request %(params)s;
        cxxtools::HttpReply reply(request);
        %(result)s
    }
}

extern "C"
{
    SW_CLIENT_API
    SW_ErrCode STDAPICALLTYPE %(name)s(%(argDecl)s)
    {
        return wrap(impl, %(argNames)s);
    }
}
""" % { "argDecl"  : ", ".join(['%s %s' % (y, x) for x, y in zip(f[1 :: 2], f[2 :: 2])]),
        "method"   : method.capitalize(),
        "uri"      : '%s << "%s"' % (uri, urlname(f[0])),
        "params"   : params,
        "result"   : outType and "*%s = %s(reply);" % (f[-2], outType),
        "name"     : f[0],
        "argNames" : ", ".join(f[1 :: 2])
        }

    def userGet0(self, f):
        return self.getCodeString('GET', '', '', 'BodyResult')

    def dealGet(self, f):
        return self.getCodeString('GET', dvhUrl(), '', "BodyResult")

    def dealXML_v_h(self, f):
        return self.getCodeString("GET", dvhUrl(5), params(3), "BodyResult")

    def dealXML_h_v(self, f):
        return self.getCodeString("GET", dvhUrl(), params(5), "BodyResult")

    def userGet1(self, f):
        return self.getCodeString('POST', '', params(3), "BodyResult")

    def dealUpdate(self, f):
        return self.getCodeString('POST', dvhUrl(), params(5), '')

    def actionN(self, n):
        return lambda f : self.getCodeString(
            "POST", dvhUrl(), params(5, n), "DVHResult")

    def submitN(self, n):
        return lambda f : self.getCodeString(
            'POST', '', params(3, n), "DVHResult")

def emitArgs(filename):
    with open(filename, 'w') as f:
        f.write("""\
#ifndef http_api_client_api_args_h
#define http_api_client_api_args_h

#include "api_arg.h"

namespace SwapsWire
{
    namespace HttpApi
    {
        namespace Client
        {
            namespace Arg
            {
%s
            }
        }
    }
}

#endif
""" % '\n'.join(["            API_ARG(%s, %s);" % (a, t) for a, t in apipatterns.apiArgs.iteritems()]))

if __name__ == "__main__":
    from optparse import OptionParser, make_option
    import os

    options, args = OptionParser(
        option_list=[
            make_option(
                "-d",
                "--directory",
                help="write files to dir"),
            make_option(
                "-H",
                "--header",
                help="header file to scan",
                action="append",
                default=['sw_api_inc/sw_api.h', 'sw_api/api_private.h']),
            make_option(
                "-m",
                "--generatemetadata",
                help="generate meta-data in xml format",
                action="store_true"),
            ]
        ).parse_args()

    def filename(leaf):
        return os.path.join(options.directory, leaf)

    for f, t in apipatterns.generate(options.header, CWrapGenerator()):
        with open(filename(f[0].lower() + '.cpp'), 'w') as file:
            file.write(t(f))

    emitArgs(filename('api_args.h'))

    with open(filename("wrappers.mk"), 'w') as file:
        file.write("$(module).wrappers := \\\n")

        def matched(f):
            file.write(f[0].lower() + '.cpp \\\n')

        class Gen(object):
            def __getattr__(self, name): return matched
            def actionN(self, n):        return matched
            def submitN(self, n):        return matched

        for f, t in apipatterns.generate(options.header, Gen()):
            t(f)
