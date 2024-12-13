#!/usr/bin/env python
import xml.dom.minidom
import os
import sys
import xpath
from codegen.parse_api import Argument

MEMBER_KINDS = {}

class DocumentedMemberMetaClass(type):
    """Metaclass for storing classes of documented members for @kind values"""
    
    def __new__(self, name, bases, attrs):
        cls = type.__new__(self, name, bases, attrs)
        if attrs['kind']:
            MEMBER_KINDS[attrs['kind']] = cls
        return cls

class DocumentedMember(object):
    """Implements common member doc data extracting"""
    
    __metaclass__ = DocumentedMemberMetaClass
    kind = None
    
    @staticmethod
    def _extractText(name, dom):
        return ' '.join(t.data.strip() for t in xpath.find('%s//text()' % name, dom)).replace(' .', '.')
    
    def __init__(self, dom):
        self.name = self._extractText('name', dom)
        self.briefdoc = self._extractText('briefdescription', dom)
    
class DocumentedFunction(DocumentedMember):
    """Function documentation - includes arguments"""
    kind = 'function'
    
    def __init__(self, dom):
        super(DocumentedFunction, self).__init__(dom)
        self.arguments = []
        for param in xpath.find('param', dom):
            a = Argument()
            a.name = self._extractText('declname', param)
            a.type = self._extractText('type', param)
            a.docs = self._extractText('detaileddescription/para/parameterlist[@kind="param"]/'
                                       'parameteritem[parameternamelist/parametername="%s"]/'
                                       'parameterdescription' % a.name, dom)
            self.arguments.append(a)
    
class DocumentedDefine(DocumentedMember):
    """Define documentation - includes initializer (the value of define)"""
    
    kind = 'define'
    
    def __init__(self, dom):
        super(DocumentedDefine, self).__init__(dom)
        self.initializer = self._extractText('initializer', dom)
        
class DocumentedTypedef(DocumentedMember):
    """Typedef documentation - no extra data for now"""
    
    kind = 'typedef'
    
class DocumentedEnum(DocumentedMember):
    """Enum documentation - includes possible values"""
    
    kind = 'enum'
    
    def __init__(self, dom):
        super(DocumentedEnum, self).__init__(dom)
        self.values = map(lambda e: e.data, xpath.find('enumvalue/name/text()', dom))
    
    
SW_UNIT_TEST_BLDROOT = os.getenv('SW_UNIT_TEST_BLDROOT')
if not SW_UNIT_TEST_BLDROOT:
    raise Exception, 'SW_UNIT_TEST_BLDROOT not set, can\'t locate apidocdir'
_bldroot, _suffix = os.path.split(SW_UNIT_TEST_BLDROOT)
if not _suffix:
    _bldroot = os.path.dirname(_bldroot)
APIDOCXMLDIR = os.path.join(_bldroot, 'apidocs', 'xml')


def parse(headers):
    """Parses API docs of given headers, returns dict containing documented members"""
    
    members = {}
    for header in headers:
        if '/' in header:
            header = header.split('/')[-1]
        fname = os.path.join(APIDOCXMLDIR, header.replace('_', '__').replace('.h', '_8h') + '.xml')
        
        dom = xml.dom.minidom.parse(fname)
        for member in xpath.find('//memberdef', dom):
            member = MEMBER_KINDS[member.attributes['kind'].value](member)
            members[member.name] = member
    return members

# If called as a stand alone script, we print out a summary of the parsed members.
if __name__ == "__main__":
    api_headers = ['sw_api_inc/sw_api.h', 'sw_api/sw_api_errorcodes.h', 'sw_api/sw_api_constants.h', 'sw_api/sw_api_types.h']
    if len(sys.argv) > 1:
        api_headers = sys.argv[1:len(sys.argv)]

    for k, f in sorted(parse(api_headers).items()):
        if f.kind == 'define':
            summary = f.initializer
        else:
            summary = f.briefdoc
        print f.name + ': ' + summary
        if f.kind == 'function':
            for a in f.arguments:
                print '    %s(%s) : %s' % (a.type, a.name, a.docs)
        elif f.kind == 'enum':
            for v in f.values:
                print '    %s' % (v)

