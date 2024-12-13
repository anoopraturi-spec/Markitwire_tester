"""Generate constants for pdf_lib/pdf_attributes.keywords"""

import os.path, argparse
from cStringIO import StringIO

from parse_templates import GetProductList, GetProductAttributes
from pdf_extra_attributes import extra_attrs
from gen_storm_binding import MakePDFIdentifier

# From the gperf documentation:
# ---
# "5 Known Bugs and Limitations with gperf"
#
# The size of the generate static keyword array can get extremely large if the input keyword file
# is large or if the keywords are quite similar. This tends to slow down the compilation of the
# generated C code, and greatly inflates the object code size. If this situation occurs, consider
# using the `-S' option to reduce data size, potentially increasing keyword recognition time a
# negligible amount. Since many C compilers cannot correctly generate code for large switch statements
# it is important to qualify the -S option with an appropriate numerical argument that controls the
# number of switch statements generated.
# ---
# As of writing the gcc on linux creates a 7MB obj file for the perfect hash driven by tables and
# only reduces this by about 0.4MB for the -S option.  However Solaris generates a 70MB obj file
# (for a later gcc) for the table method.  On linux the switch method produces code that is about
# 13% slower than the table method.
#
# Additionally, the solaris linking seems to get confused and end up calling functions in modules
# for which it has not initialised the static data (LD_BIND_NOW does not resolve it).
#
# For now, lets use the switch method until we get a solaris gcc that's better.


def _main(srcroot, ostream):

    attributeNames = set()
    for p in GetProductList():
        for a in GetProductAttributes(p):
            attributeNames.add(a['name'])

    for extra in extra_attrs:
        attributeNames.add(extra)

    ostream.write("""
%%language=C++
%%struct-type
%%define lookup-function-name getattribute
%%readonly-tables
%%omit-struct-type
%%compare-strncmp
%%enum
%%define class-name SwapsWire::PDF::AttributeHash
%%switch=1
%%{
namespace {
    const size_t TOTAL_COMPILED_IN_ATTRIBUTE_IDS = %d;
    size_t gNextId = %d;
}

namespace SwapsWire {
    namespace PDF {
        // Compiler barfs if name is std::string, but want to be able to
        // return std::string by const ref, so name2...
        struct AttrIdImpl { const char *name; size_t id; char laterality; const std::string *name2; };
        class AttributeHash;
""" % (len(attributeNames), len(attributeNames)))

    # Work around compiler errors - compilers can't cope with a large complex initialiser
    # so break it up into lots of smaller ones and one simpler big one
    counts = {}
    lastAttr = None
    for attrName in sorted(attributeNames):
        strName = MakePDFIdentifier(attrName, ns='', uc=False)
        strName += str(counts[strName]) if strName in counts else ''
        ostream.write('static const std::string s_%s("%s");\n' % (strName, attrName))
        if lastAttr is None:
            ostream.write('static const int i_%s = 0;\n' % strName)
        else:
            ostream.write('static const int i_%s = i_%s + 1;\n' % (strName, lastAttr))
        lastAttr = strName
        counts[strName] = counts[strName] + 1 if strName in counts else 1

    ostream.write("""
    }
}
%}
struct SwapsWire::PDF::AttrIdImpl { const char *name; size_t id; char laterality; const std::string *name2; }
%%
""")

    counts = {}
    for attrName in sorted(attributeNames):
        strName = MakePDFIdentifier(attrName, ns='', uc=False)
        strName += str(counts[strName]) if strName in counts else ''
        ostream.write("%s, i_%s, 'X', &s_%s\n" % (attrName, strName, strName))
        counts[strName] = counts[strName] + 1 if strName in counts else 1

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Generate PDF attribute keywords file.')
    parser.add_argument('--keywords', type=argparse.FileType('w'), help = 'Output keywords file')
    args = parser.parse_args()

    ostream = StringIO()
    srcroot = os.getenv('SW_UNIT_TEST_SRCROOT')
    _main(srcroot, ostream)

    if not args.keywords:
        args.keywords = open(os.path.join(srcroot, 'pdf_lib', 'pdf_attributes.keywords'), 'w')

    args.keywords.write(ostream.getvalue())
    args.keywords.close()
