#! /usr/bin/env python

"""Generate set of fixed attributes used by PDF for compressed serialisation of entities
"""

import os
import sys
from cStringIO import StringIO
from gen_storm_binding import MakePDFIdentifier
from parse_templates import GetProductList, GetProductAttributes
from difflib import context_diff
import argparse

srcroot = os.getenv('SW_UNIT_TEST_SRCROOT')
assert srcroot is not None, 'SW_UNIT_TEST_SRCROOT must be set'

def IsTransientEntity(productName):
    for p in [ 'templates/src', 'templates']:
        try:
            f = open('%s%s/%s;1.entity_type' % (srcroot, p, productName))
            for l in f:
                if l.startswith('classification:'):
                    return l.find('TRNS') != -1
            return False
        except IOError:
            pass
    raise Exception('cannot open product file %s' % productName)

def main(srcroot, ostream, attrVersion):
    # Seperate the unilateral attributes from the bilaterals
    unis, bis = {}, {}
    for productName in GetProductList():
        if IsTransientEntity(productName):
            continue
        for attr in GetProductAttributes(productName):
            if attr.get('unilateral') == 'true':
                unis[attr['name']] = attr
            else:
                bis[attr['name']] = attr

    # Sort by type then name. Not sure if this is the optimal approach.
    # Keeping the types together allows longer RLE runs and thus shorter
    # serialised entities before serialisation. Sorting by name first
    # means we always move forward in the entitys attributes and also have
    # less churn in the generated source file.
    def sort(d):
        keys = sorted(d.keys())
        # link should be last
        return sorted([d[k] for k in keys], key=lambda k: k['type'].replace('link', 'zlink'))

    # Spit out code
    ostream.write("""\
// AUTOMATICALLY GENERATED FILE - DO NOT EDIT MANUALLY
// Use gen_pdf_fixedattributes.py to update
//---------------------------------------------------------------------
// Copyright MarkitSERV 2002-2011. All rights reserved.
//---------------------------------------------------------------------
//
#include <comn_lib/comn_platform.h>

#include "pdf_attributeconstants.h"
#include "pdf_fixedattributes.h"

using namespace SwapsWire::PDF;

namespace
{
""")

    for description, attributes in (('bilaterals', sort(bis)), ('unilaterals', sort(unis))):
        ostream.write('    static const AttributeId* %s[] = {\n' % description)
        for attr in attributes:
            ostream.write('        &%s,\n' % MakePDFIdentifier(attr['name'], ns=''))
        ostream.write('        0\n')
        ostream.write("    };\n")

    ostream.write("""
    static const int s_version =
/**/ %s
    ;
} // namespace

namespace SwapsWire
{
    namespace PDF
    {
        int GetFixedAttributesVersion()
        {
            return s_version;
        }

        const AttributeId** GetFixedBilaterals()
        {
            return bilaterals;
        }

        const AttributeId** GetFixedUnilaterals()
        {
            return unilaterals;
        }
    }
}
""" % attrVersion)

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", default=False, help="check only")
    args = parser.parse_args(sys.argv[1:])

    cpp = os.path.join(srcroot, 'pdf_lib', 'pdf_fixedattributes.cpp')

    src = [l for l in open(cpp, 'r')]

    version = [l for l in src if l.startswith('/**/')]
    assert len(version) == 1, 'Error parsing version, got %s' % str(version)
    version = version[0][4:]
    assert version is not None, 'Unable to parse version'
    attrVersion = str(int(version) + 1)
    assert version != attrVersion, 'Failed to generate new fixed attributes version'

    src = [l for l in src if not l.startswith('/**/')]

    ostream = StringIO()
    main(srcroot, ostream, attrVersion)

    dest = [l + '\n' for l in ostream.getvalue().split('\n') if not l.startswith('/**/')]
    dest = dest[0:-1]

    if src == dest:
        if not args.check:
            print 'pdf_fixedattributes.cpp unchanged'
    else:
        if args.check:
            print 'error: pdf_fixedattributes.cpp needs to be regenerated, please run "make pdf.generated" to update'
            for l in context_diff(src, dest, fromfile='pdf_lib/pdf_fixedattributes.cpp', tofile='<generated>'):
                sys.stdout.write('error: ' + l)
            sys.exit(1)
        out = open(cpp, 'w')
        out.write(ostream.getvalue())
        out.close()
