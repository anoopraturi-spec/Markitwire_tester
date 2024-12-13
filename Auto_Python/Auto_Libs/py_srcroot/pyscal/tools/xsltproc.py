#! /usr/bin/env python

"""Demonstrates using bindings to xml_lib to transform
an XML document with a stylesheet
"""

import os
import sys

def main(stylesheet_filename, xml_input_filename, stylesheet_name):

    # Expensive import
    import _pyscal

    transformer = _pyscal._sw_xml_XalanXFR()
    transformer.RegisterXsl(stylesheet_name, stylesheet_filename)

    parsed_source = _pyscal._sw_xml_ParsedSource(open(xml_input_filename, 'r').read())
#   xml_doc = _pyscal._sw_xml_Document(parsed_source, _pyscal._sw_xml_InlineXML)
    result = transformer.Transform(parsed_source, stylesheet_name, False)

    return result

def usage():
    return 'Usage:\n\t%s stylesheet file' % sys.argv[0]

if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(usage())

    print main(sys.argv[1], sys.argv[2], 'StyleSheet1')
