""" Merges multiple test results into a single XML file """
import os
import sys
from lxml import etree

def __isResultsFile(file):
    return file.endswith(".results.xml")

def main():
    pySrcRoot = None
    if len(sys.argv) > 1:
        pySrcRoot = sys.argv[1]
    if not pySrcRoot:
        pySrcRoot = os.getenv("SW_UNIT_TEST_BLDROOT")
    if not pySrcRoot:
        sys.stderr.write("Either ensure environment variable SW_UNIT_TEST_BLDROOT is set or supply it on the command line")
        sys.exit(1)

    pySrcRoot = os.path.join(pySrcRoot, "py_srcroot")
    parser = etree.XMLParser()
    rootXML = etree.Element('scripts')
    for root, dirs, files in os.walk(pySrcRoot):
        for file in filter(__isResultsFile, files):
            path = os.path.join(root, file)
            scriptXML = etree.SubElement(rootXML, 'script')
            scriptXML.set('path', path)
            scriptXML.extend(etree.parse(path, parser).xpath("/tests/test"))
    print etree.tostring(rootXML, pretty_print=True, xml_declaration=True, encoding="utf-8")

if __name__ == "__main__":
    main()
