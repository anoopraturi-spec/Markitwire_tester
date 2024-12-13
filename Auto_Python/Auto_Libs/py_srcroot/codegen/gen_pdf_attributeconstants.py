"""Generate constants for pdf_lib/pdf_attributeconstants.{cpp,h}"""

import os.path, argparse, glob
from sys import exit
from itertools import chain
from parse_templates import (GetProductList, GetProductAttributes, ReadPDFLists, ConnectDatabase,
    AbstractPDFParser)
from pdf_extra_attributes import extra_attrs

from gen_storm_binding import MakePDFIdentifier, GetMetaData

# Two parsers are used in this script, so cache code lines with replaced variables to avoid doing
# replacements twice (reduces running time by roughly 1/2):
AbstractPDFParser.use_cache = True

def _main():
    def AllListValues(listName):
        assert listName in requiredLists, listName
        return [i.name for i in allLists[listName].values()]

    def MakeIdent(name):
        ident = MakePDFIdentifier(name).split('::')[-1]
        if ident in ident2name and ident2name[ident] != name:
            print 'failed: duplicate ident %s for different names (for "%s" and "%s")' % (ident, ident2name[ident], name)
            exit(1)
        ident2name[ident] = name
        return ident

    def makeLine(isHeader, vType, vName, vValue):
        p = ''
        if isHeader:
            p = p + 'extern SW_PDF_API '
        p = p + 'const %s %s' % (vType, vName)
        if not isHeader:
            p = p + '("%s")' % vValue;
        p = p + ';'
        return p

    def outputLine(isHeader, line, indent):
        if isHeader:
            args.header.write((' ' * indent) + line + '\n')
        else:
            args.cpp.write((' ' * indent) + line + '\n')

    def outputNamespacedValues(isHeader, namespace, lvs, vType = 'std::string'):
        outputLine(isHeader, 'namespace %s' % namespace, 8)
        outputLine(isHeader, '{', 8)

        for lv in sorted(lvs):
            outputLine(isHeader, makeLine(isHeader, vType, lv.upper().replace('-', '_').replace(' ', '_'), lv), 12)

        outputLine(isHeader, '}', 8)

    parser = argparse.ArgumentParser(description='Generate PDF Attribute Constants cpp/h files.')
    parser.add_argument('--header', type=argparse.FileType('w'), help = 'Output header file')
    parser.add_argument('--cpp', type=argparse.FileType('w'), help = 'Output cpp file')
    parser.add_argument('--storm-map-dir', help = 'Storm mappings dir for attrs not in templates')
    parser.add_argument('--dbname', help='Name of database to fetch list values from')
    args = parser.parse_args()
    ConnectDatabase(args.dbname)

    srcroot = os.getenv('SW_UNIT_TEST_SRCROOT')
    if not args.header:
        args.header = open(os.path.join(srcroot, 'pdf_lib', 'pdf_attributeconstants.h'), 'w')
    if not args.cpp:
        args.cpp = open(os.path.join(srcroot, 'pdf_lib', 'pdf_attributeconstants.cpp'), 'w')

    stormAttrs = set()
    if args.storm_map_dir != None:
        for metaDataFile in glob.glob(args.storm_map_dir + "/*.xml"):
            metadata = GetMetaData(metaDataFile)
            stormAttrs = set([ a.sdt_name for a in metadata.attributes ])

    products = GetProductList() - set(('Tracker Query','Broker Query'))
    requiredLists = ["Contract States", "Cancellation Reasons", "Amendment Reasons",
                     "Not Determined Bool", "Docs Types"]
    allLists = {}
    for p in products:
        ReadPDFLists(p, allLists, filterLists=requiredLists)

    queries = [ 'Tracker Query', 'Broker Query' ]
    queryAttributes = chain(*(GetProductAttributes(e) for e in queries))
    queryAttributesNames = set([ a['name'] for a in queryAttributes ] )

    allContractStates = AllListValues("Contract States")
    allCancellationReasons = AllListValues("Cancellation Reasons")

    # Doesn't appear to be any way to derive this mechanically
    allBookingStates = set(["Active", "Cleared", "Clearing Eligible", "Clearing Pending",
            "Clearing Rejected", "Done", "Error", "Expired", "Not Picked Up", "Novated",
            "Pending", "Published", "Received", "Released", "Validated", "Withdrawn"])

    allAmendmentReasons = AllListValues("Amendment Reasons")
    allWillClears = AllListValues("Not Determined Bool")
    allDocsTypes = AllListValues("Docs Types")

    attributes = chain(*(GetProductAttributes(p) for p in products))
    ident2name = {}

    attributeNames = set((a['name'], MakeIdent(a['name'])) for a in attributes) | \
                     set((a, MakeIdent(a)) for a in chain(stormAttrs, extra_attrs))


    outputLine(True, \
"""// AUTOMATICALLY GENERATED FILE - DO NOT EDIT MANUALLY
// Use gen_pdf_attributeconstants.py to update
//---------------------------------------------------------------------
// Names of all attributes attributes + commonly used values.
// Original Author: Mark Rodgers
//---------------------------------------------------------------------
// Copyright MarkitSERV 2002-2011. All rights reserved.
//---------------------------------------------------------------------
#ifndef SW_PDF_ATTRIBUTECONSTANTS_H
#define SW_PDF_ATTRIBUTECONSTANTS_H
#if defined (_MSC_VER) && _MSC_VER > 1000
#pragma once
#endif
#ifndef SW_COMN_PLATFORM_H
#error comn_platform.h must be included first by the CPP file
#endif

#include <string>
#include "pdf_api.h"
#include "pdf_attributeid.h"
// windows.h has been known to stomp
// on this symbol
#ifdef ERROR
#undef ERROR
#endif

// Apache has been known to stomp
// on this symbol
#ifdef DONE
#undef DONE
#endif
""", 0)

    outputLine(False, \
"""// AUTOMATICALLY GENERATED FILE - DO NOT EDIT MANUALLY
// Use gen_pdf_attributeconstants.py to update
//---------------------------------------------------------------------
// Names of all attributes attributes + commonly used values.
// Original Author: Mark Rodgers
//---------------------------------------------------------------------
// Copyright MarkitSERV 2002-2011. All rights reserved.
//---------------------------------------------------------------------
#include <comn_lib/comn_platform.h>
#include <string>
#include "pdf_attributeconstants.h"
""", 0)

    for isHeader in [True, False]:
        outputLine(isHeader, 'namespace SwapsWire', 0)
        outputLine(isHeader, '{', 0)
        outputLine(isHeader, 'namespace PDF', 4)
        outputLine(isHeader, '{', 4)
        outputNamespacedValues(isHeader, 'ContractState', allContractStates)

        outputLine(isHeader, '// Private Booking State', 8)
        outputNamespacedValues(isHeader, 'BookingState', allBookingStates);

        outputNamespacedValues(isHeader, 'AmendmentReason', allAmendmentReasons);
        outputNamespacedValues(isHeader, 'CancellationReason', allCancellationReasons);

        for attrName, ident in sorted(attributeNames):
            outputLine(isHeader, makeLine(isHeader, 'PDF::AttributeId', ident, attrName), 8)

        outputLine(isHeader, '// Client search template specific attributes', 8)
        outputNamespacedValues(isHeader, 'SearchAttr', queryAttributesNames, 'PDF::AttributeId');

        outputLine(isHeader, '// Will Clear States', 8)
        outputNamespacedValues(isHeader, 'WillClear', allWillClears);

        outputNamespacedValues(isHeader, 'DocsType', allDocsTypes);

        outputLine(isHeader, '}', 4)
        outputLine(isHeader, '}', 0)

    outputLine(True, '#endif // SW_PDF_ATTRIBUTECONSTANTS_H', 0)

if __name__ == '__main__':
    _main()
