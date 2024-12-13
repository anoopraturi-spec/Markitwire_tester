#! /usr/bin/env python

"""Validate an xml document against a schema using xml_lib
"""

import _pyscal

from pyapi.swxml import Parse
import sys

def insertDoctype(dtd, xml_string):
    """Insert a DOCTYPE into the xml pointing at the dtd"""
    doc = Parse(xml_string)
    root_node_search_string = '<' + str(doc.tag)
    pos = xml_string.find(root_node_search_string)
    if pos < 0:
        raise Exception('Error searching for root node "%s" in "%s"' % (root_node_search_string, xml_string))

    doctype_string = '<!DOCTYPE %s SYSTEM "%s">' % (str(doc.tag), dtd)
    return xml_string[:pos] + doctype_string + xml_string[pos:]

def main(dtd, xml):

    # The way to validate an XML document against a DTD using
    # the XercesParser in xml_lib is to insert a DOCTYPE directive
    # into the xml specifying the dtd
    xml_string = insertDoctype(dtd, open(xml).read())

    # Create a XercesParser to do the validation.
    # Success is indicated by returning an empty string.
    parser = _pyscal._sw_xml_XercesParser()
    result = parser.Validate(xml_string, "", "")
    if len(result) > 0:
        sys.exit(result)

def usage():
    return "Usage:\n\t%s dtd file" % sys.argv[0]

if __name__ == "__main__":
    if len(sys.argv) < 3 or len(sys.argv) > 4:
        sys.exit(usage())
    main(*(sys.argv[1:]))
