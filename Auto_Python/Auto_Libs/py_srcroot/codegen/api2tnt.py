import inspect
import re
import sys
import xml.dom.minidom

import apipatterns

def urlname(f):
    return re.sub('^SW_', '', f).lower()

def fileName(f):
    return urlname(f) + ".ecppc"

class BaseGenerator(object):

    def userGet0(self, f):
        return self.getCodeString('GET', f[0], '*login', 'ReplyString(&reply)')

    def userGet1(self, f):
        return self.getCodeString('POST', f[0], '*login', 'Part(request, "%s")' % f[3], 'ReplyString(&reply)')

    def dealGet(self, f):
        return self.getCodeString('GET', f[0], '*login', 'getDVH(request)', 'ReplyString(&reply)')

    def dealUpdate(self, f):
        return self.getCodeString('POST', f[0], '*login', 'getDVH(request)', 'Part(request, "%s")' % f[5])

    def dealXML_v_h(self, f):
        return self.getCodeString('GET', f[0], '*login', 'version.c_str()', 'getDVH(request)', 'ReplyString(&reply)')

    def dealXML_h_v(self, f):
        return self.getCodeString('GET', f[0], '*login', 'getDVH(request)', 'version.c_str()', 'ReplyString(&reply)')

    def actionN(self, n):
        def fn(f):
            args = ['*login', 'getDVH(request)',] + ['Part(request, "%s")' % x for x in f[5:4 + 2 * n: 2]] + ['NewDVH(*login)',]
            return self.getCodeString('POST', f[0], *args)
        return fn

    def submitN(self, n):
        def fn(f):
            args = ['*login',] + ['Part(request, "%s")' % x for x in f[3:2 + 2 * n: 2]] + ['NewDVH(*login)',]
            return self.getCodeString('POST', f[0], *args)
        return fn

class TntGenerator(BaseGenerator):

    def getCodeString(self, http_method, api_fn_name, *args):
        retval = "<%include>http_api/login.ecpph</%include>\n"
        if 'version.c_str()' in args:
            retval += "<%args>\nversion = SWML_RECOMMENDED;\n</%args>\n"
        retval += "<%cpp>\n"
        if http_method == 'POST':
            retval += "checkPOST(request);\n"
        retval += "Ex::check(\n"
        retval += "    %s(\n        " % api_fn_name
        retval += ',\n        '.join(args)
        retval += "\n    )\n"
        retval += ");\n"
        retval += "</%cpp>\n";
        return retval

class StylesheetGenerator(BaseGenerator):

    def __init__(self):
        self.dom = xml.dom.minidom.getDOMImplementation().createDocument(None, 'http_api', None)

    def getCodeString(self, http_method, api_fn_name, *args):
        newElem = self.dom.createElement('method')
        newElem.setAttribute('api_fn_name', api_fn_name)
        newElem.setAttribute('http_method', http_method)
        newElem.setAttribute('url_name', urlname(api_fn_name))

        # Every API function starts with a login handle, which
        # isn't interesting
        assert args[0] == '*login'
        args = args[1:]

        # Most API functions end with a return value
        retval_type = {
            'ReplyString(&reply)': 'string',
            'NewDVH(*login)': 'dvh',
            }.get(args[-1], None)
        if retval_type:
            retvalElem = self.dom.createElement('return_value')
            retvalElem.setAttribute('type', retval_type)
            newElem.appendChild(retvalElem)
            args = args[:-1]
        for arg in args:
            argElem = self.dom.createElement('argument')
            argElem.appendChild(self.dom.createTextNode(arg))
            newElem.appendChild(argElem)
            if arg == 'getDVH(request)':
                argElem.setAttribute('type', 'dvh')
            if arg == 'version.c_str()':
                argElem.setAttribute('type', 'version')
            match = re.match('Part\(request, "(.*)"\)', arg)
            if match:
                argElem.setAttribute('name', match.group(1))
                argElem.setAttribute('type', 'part')
        self.dom.documentElement.appendChild(newElem)
        return '%s %s %s %s' % (api_fn_name, http_method, urlname(api_fn_name), args)

if __name__ == "__main__":
    from optparse import OptionParser, make_option
    import os

    options, args = OptionParser(
        option_list=[
            make_option("-d", "--directory", help="write files to dir"),
            make_option("-H", "--header", help="header file to scan", action="append", default=['sw_api_inc/sw_api.h', 'sw_api/api_private.h']),
            make_option("--generatemetadata", action="store_true", help="generate meta-data in xml format"),
            ]
        ).parse_args()

    if options.generatemetadata:
        generator = StylesheetGenerator()
        for f, t in apipatterns.generate(options.header, generator):
            t(f)
        print generator.dom.toprettyxml(indent="    ", encoding='utf-8')

    if options.directory:
        if not os.path.exists(options.directory):
            print "output directory %s does not exist" % options.directory
            exit(-1)

        for f, t in apipatterns.generate(options.header, TntGenerator()):
            with open(os.path.join(options.directory, fileName(f[0])), 'w') as file:
                file.write(t(f))

