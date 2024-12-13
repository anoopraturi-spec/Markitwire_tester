"""
auto_xml.py
"""

import lxml.etree as ET
import os
import shutil
from auto_logger import AutoLogger, fnInfo
from pyapi.swxml import GetAttribute, Parse, HasNode

class compareXMLError(Exception):
    def __init__(self, a=None, b=None, msg=None):
        bInfo = ' and {0}'.format(b) if (b is not None) else ''
        super(compareXMLError, self).__init__("Assertion failed: {0}{1} - {2}".format(a, bInfo, msg))


def assertIsNotNone(a, msg='Is None'):
    if a is None:
        raise compareXMLError(a=a, b=None, msg=msg)
    return True


class compareXML(object):
    """
    Automatically compare 2 XML files. Keep track of diffs and raise Exception at end if diffs exist.
    """
    @fnInfo()
    def __init__(self, xml1, xml2, xpathExceptions=None):
        self.log = AutoLogger().getAutoLogger()
        self.enableCompareElementName = True
        self.enableCompareElementText = True
        self.enableCompareElementAttributes = True
        self.enableCompareElementLengths = True
        self.elementTracker = 0
        self.failCount = 0
        self.xpathSeparator = '/'
        self.xml1CurrentXpath = self.xpathSeparator
        self.xml2CurrentXpath = self.xpathSeparator
        self.xml1 = xml1
        self.xml2 = xml2
        self.xpathExceptions = xpathExceptions
        self.xml1Root = self.loadXML(self.xml1)
        self.xml2Root = self.loadXML(self.xml2)
        self.xpathExceptionDetails = {}
        self.buildXPathDict()
        self.xmlDiffs = []
        self.traverseElements(self.xml1Root, self.xml2Root)
        if self.xmlDiffs:
            self.log.error(self.xmlDiffs)
            raise compareXMLError(self.xmlDiffs, msg='Differences detected in XML Comparison')

    @fnInfo()
    def loadXML(self, xmlInput=None):
        """
        Verifies xmlInput and creates an XMLObject from it
        @param xmlInput:
        @return:
        """
        try:
            assertIsNotNone(xmlInput)
            if os.path.isfile(xmlInput):
                xml1Tree = ET.parse(xmlInput)
                return xml1Tree.getroot()
            else:
                return ET.fromstring(xmlInput)
        except ET.XMLSyntaxError as e:
            self.log.error(e)
            raise compareXMLError(e)
        except ET.DocumentInvalid as e:
            self.log.error(e)
            raise compareXMLError(e)
        except compareXMLError as e:
            self.log.error(e)
            raise
        except Exception as e:
            self.log.error(e)
            raise compareXMLError(e)

    @fnInfo()
    def buildXPathDict(self):
        """
        Verifies self.xpathExceptions then populates self.xpathExceptionDetails from file contents
        @param xpathExceptions:
        @return:
        """
        try:
            assertIsNotNone(self.xpathExceptions, msg='XPath Exception file is None')

            if os.path.isfile(self.xpathExceptions):
                with open(self.xpathExceptions) as f:
                    lines = f.readlines()
                    for line in lines:
                        for word in line.split():
                            self.xpathExceptionDetails.setdefault(word, list()).append(line)
            else:
                raise compareXMLError(self.xpathExceptions, msg='xpathExceptions is not a file')
        except compareXMLError as e:
            self.log.error(e)
            raise

    def addTagToXPath(self, xpath, elem):
        return xpath + self.xpathSeparator + elem.xpath('local-name()')

    def delTagFromXPath(self, xpath):
        tags = xpath.split(self.xpathSeparator)
        del tags[-1]
        return self.xpathSeparator.join(tags)

    def traverseElements(self, elem1, elem2):
        """
        Recursive function to walk through XML comparing each element as it goes
        """
        self.elementTracker += 1
        self.xml1CurrentXpath = self.addTagToXPath(self.xml1CurrentXpath, elem1)
        self.xml2CurrentXpath = self.addTagToXPath(self.xml2CurrentXpath, elem2)
        doCompare = True
        if self.xml1CurrentXpath in self.xpathExceptionDetails:
            doCompare = False
        if self.xml2CurrentXpath in self.xpathExceptionDetails:
            doCompare = False
        children1 = elem1.getchildren()
        children2 = elem2.getchildren()
        if doCompare:
            self.compareElemInfo(elem1, elem2, children1, children2)
        for child1, child2 in zip(children1, children2):
            self.traverseElements(child1, child2)
        self.xml1CurrentXpath = self.delTagFromXPath(self.xml1CurrentXpath)
        self.xml2CurrentXpath = self.delTagFromXPath(self.xml2CurrentXpath)

    def compareElemInfo(self, elem1, elem2, children1, children2):
        self.compareElementName(elem1, elem2)
        self.compareElementText(elem1, elem2)
        self.compareElementAttributes(elem1, elem2)
        self.compareElementLengths(children1, children2)

    def compareText(self, t1, t2):
        if not t1 and not t2:
            return True
        if t1 == '*' or t2 == '*':
            return True
        return (t1 or '').strip() == (t2 or '').strip()

    def compareElementName(self, elem1, elem2):
        if self.enableCompareElementName:
            if elem1.tag != elem2.tag:
                self.failCount += 1
                self.xmlDiffs.append('Line[{0}]: Element Tags differs: 1[{1}] != 2[{2}]'.format(
                    self.elementTracker,
                    self.xml1CurrentXpath,
                    self.xml2CurrentXpath))

    def compareElementText(self, elem1, elem2):
        if self.enableCompareElementText:
            if not self.compareText(elem1.text, elem2.text):
                self.failCount += 1
                self.xmlDiffs.append('Line[{0}]: Element Text differs: 1[{1}{{2}}] != 2[{3}{{4}}]'.format(
                    self.elementTracker,
                    self.xml1CurrentXpath,
                    elem1.text,
                    self.xml2CurrentXpath,
                    elem2.text))

    def compareElementAttributes(self, elem1, elem2):
        if self.enableCompareElementAttributes:
            for name, value in elem1.attrib.items():
                if elem2.attrib.get(name) != value:
                    self.failCount += 1
                    self.xmlDiffs.append('Line[{0}]: Attributes differ: 1[{1}[@{2}={3}]] != 2[{4}[@{5}={6}]]'.format(
                        self.elementTracker,
                        self.xml1CurrentXpath,
                        name,
                        value,
                        self.xml2CurrentXpath,
                        name,
                        elem2.attrib.get(name)))
            for name in elem2.attrib.keys():
                if name not in elem1.attrib:
                    self.failCount += 1
                    self.xmlDiffs.append('Line[{0}]: Attributes differ: 2[{1}[@{2}]] not found in 1'.format(
                        self.elementTracker,
                        self.xml2CurrentXpath,
                        name))
            for name in elem1.attrib.keys():
                if name not in elem2.attrib:
                    self.failCount += 1
                    self.xmlDiffs.append('Line[{0}]: Attributes differ: 1[{1}[@{2}]] not found in 2'.format(
                        self.elementTracker,
                        self.xml1CurrentXpath,
                        name))

    def compareElementLengths(self, children1, children2):
        if self.enableCompareElementLengths:
            if len(children1) != len(children2):
                self.failCount += 1
                self.xmlDiffs.append('Line[{0}]: Children length differs: 1[{1}<#{2}>] != 2[{3}<#{4}>]'.format(
                    self.elementTracker,
                    self.xml1CurrentXpath,
                    len(children1),
                    self.xml2CurrentXpath,
                    len(children2)))


@fnInfo()
def performXMLComparison(xml1, xml2, xpathExceptions=None):
    try:
        compareXML(xml1, xml2, xpathExceptions)
    except compareXMLError as e:
        raise e


class XMLError(Exception):
    """Represents an error code being returned from getting XML"""
    def __init__(self, criteria, result):
        self.criteria = criteria
        self.result = result


def GetXML(criteria):
    try:
        return eval(str(criteria)).toxml()
    except Exception as e:
        raise XMLError(str(criteria), str(e))


def indent_inplace(elem, level=0, whitespacestrip=True):
    """ Alters the text nodes so that the tostring()ed version will look nicely indented.
        whitespacestrip can make contents that contain a lot of newlines look cleaner,
        but changes the stored data even more.
    """
    i = "\n" + level * "  "

    if whitespacestrip:
        if elem.text:
            elem.text = elem.text.strip()
        if elem.tail:
            elem.tail = elem.tail.strip()

    if len(elem):
        if not elem.text or not elem.text.strip():
            elem.text = i + "  "
        if not elem.tail or not elem.tail.strip():
            elem.tail = i
        for elem in elem:
            indent_inplace(elem, level + 1)
        if not elem.tail or not elem.tail.strip():
            elem.tail = i
    else:
        if level and (not elem.tail or not elem.tail.strip()):
            elem.tail = i


def prettyprint(xml, whitespacestrip=True):
    """ Convenience wrapper around indent_inplace():
        - Takes a string (parses it) or a ET structure (in which case it changes it),
        - Reindents,
        - Returns the result as a string.

        whitespacestrip: see note in indent_inplace()

        Not horribly efficient, and alters the structure you gave it,
        but you are only using this for debug, right?
    """
    if type(xml) is str:
        xml = ET.fromstring(xml)
    indent_inplace(xml, whitespacestrip)
    return ET.tostring(xml).rstrip('\n')


def testXMLComparisons():
    xmlBasePath = os.path.join('C:\\', 'Perforce', 'testing', 'MarkitWire_QTP', 'SupportFiles', 'XMLCompare',
                               'Test_Files')
    xmlXPathExceptions = os.path.join('C:\\', 'Perforce', 'testing', 'MarkitWire_QTP', 'SupportFiles', 'XMLCompare',
                                      'SWMLCompare_XPathExceptions.txt')
    xmlXPathExceptions_Bad = os.path.join(xmlBasePath, 'SWMLCompare_XPathExceptions_Bad.txt')

    """ Negative (Error Handling) tests """

    # Test -1: XML1 does not exist
    xml1 = os.path.join(xmlBasePath, 'Test-1_Expected.xml')
    xml2 = os.path.join(xmlBasePath, 'Test-1_Actual.xml')
    # result = performXMLComparison(xml1, xml2, xpathExceptions=xmlXPathExceptions)
    # print 'Test -1 completed with code: {}'.format(result)

    # Test -2: XML2 does not exist
    xml1 = os.path.join(xmlBasePath, 'Test-2_Expected.xml')
    xml2 = os.path.join(xmlBasePath, 'Test-2_Actual.xml')
    # result = performXMLComparison(xml1, xml2, xpathExceptions=xmlXPathExceptions)
    # print 'Test -2 completed with code: {}'.format(result)

    # Test -3: XML1 is not a valid XML file
    xml1 = os.path.join(xmlBasePath, 'Test-3_Expected.xml')
    xml2 = os.path.join(xmlBasePath, 'Test-3_Actual.xml')
    # result = performXMLComparison(xml1, xml2, xpathExceptions=xmlXPathExceptions)
    # print 'Test -3 completed with code: {}'.format(result)

    # Test -4: XML2 is not a valid XML file
    xml1 = os.path.join(xmlBasePath, 'Test-4_Expected.xml')
    xml2 = os.path.join(xmlBasePath, 'Test-4_Actual.xml')
    # result = performXMLComparison(xml1, xml2, xpathExceptions=xmlXPathExceptions)
    # print 'Test -4 completed with code: {}'.format(result)

    # Test -5: XPath Exceptions file is None
    xml1 = os.path.join(xmlBasePath, 'Test-5_Expected.xml')
    xml2 = os.path.join(xmlBasePath, 'Test-5_Actual.xml')
    # result = performXMLComparison(xml1, xml2, xpathExceptions=None)
    # print 'Test -5 completed with code: {}'.format(result)

    # Test -6: XPath Exceptions file is not a file
    xml1 = os.path.join(xmlBasePath, 'Test-6_Expected.xml')
    xml2 = os.path.join(xmlBasePath, 'Test-6_Actual.xml')
    # result = performXMLComparison(xml1, xml2, xpathExceptions='')
    # print 'Test -6 completed with code: {}'.format(result)

    """ Positive Comparison tests """

    # Test 1: MSO XML - Pass
    xml1 = os.path.join(xmlBasePath, 'Test1_Expected.xml')
    xml2 = os.path.join(xmlBasePath, 'Test1_Actual.xml')
    result = performXMLComparison(xml1, xml2, xpathExceptions=xmlXPathExceptions)
    print 'Test 1 completed with code: {}'.format(result)

    # Test 2: MSO XML - Fail - Element Values differ
    try:
        xml1 = os.path.join(xmlBasePath, 'Test2_Expected.xml')
        xml2 = os.path.join(xmlBasePath, 'Test2_Actual.xml')
        result = performXMLComparison(xml1, xml2, xpathExceptions=xmlXPathExceptions)
        print 'Test 2 completed with code: {}'.format(result)
    except compareXMLError as e:
        raise e

    # Test 3: MSO XML - Fail - Attribute Names differ
    xml1 = os.path.join(xmlBasePath, 'Test3_Expected.xml')
    xml2 = os.path.join(xmlBasePath, 'Test3_Actual.xml')
    result = performXMLComparison(xml1, xml2, xpathExceptions=xmlXPathExceptions)
    print 'Test 3 completed with code: {}'.format(result)

    # Test 4: MSO XML - Fail - Attribute Values differ
    xml1 = os.path.join(xmlBasePath, 'Test4_Expected.xml')
    xml2 = os.path.join(xmlBasePath, 'Test4_Actual.xml')
    result = performXMLComparison(xml1, xml2, xpathExceptions=xmlXPathExceptions)
    print 'Test 4 completed with code: {}'.format(result)

    # Test 5: MSO XML - Fail - Missing Elements
    xml1 = os.path.join(xmlBasePath, 'Test5_Expected.xml')
    xml2 = os.path.join(xmlBasePath, 'Test5_Actual.xml')
    result = performXMLComparison(xml1, xml2, xpathExceptions=xmlXPathExceptions)
    print 'Test 5 completed with code: {}'.format(result)


def validateDTD(filenameDTD, filenameXML):
    dtd = ET.DTD(filenameDTD)
    root = ET.XML(filenameXML)
    if dtd.validate(root):
        # Validation passed
        return True
    else:
        raise XMLError(filenameXML, dtd.error_log.filter_from_errors()[0])


class XMLInfo(object):
    """
    Class to populate certain key details when loading xml
    """
    def __init__(self, xml):
        self.log = AutoLogger().getAutoLogger()
        if os.path.isfile(xml):
            self.xmlFile = xml
            self.raw_xml = open(xml).read()
        else:
            self.xmlFile = None
            self.raw_xml = xml
        self.xml = Parse(self.raw_xml)
        self.isSWDML = HasNode(self.xml, 'SWDML')
        if self.isSWDML:
            self.xmlType = 'SWDML'
        self.isSWBML = HasNode(self.xml, 'SWBML')
        if self.isSWBML:
            self.xmlType = 'SWBML'
        self.isSWML = HasNode(self.xml, 'SWML')
        if self.isSWML:
            self.xmlType = 'SWML'

        self.version = GetAttribute(self.xml, self.xmlType, 'version').split('-')[0]

    @fnInfo()
    def _getValidationInfo(self):
        print self.version
        if int(self.version) > 3:
            self.validationMethod = 'XSD'
            tempXml = self.raw_xml.replace('xsi:schemaLocation', 'schemaLocation')
            self.xsdOnly = GetAttribute(tempXml, self.xmlType, "schemaLocation").split(' ')[1]
        else:
            self.validationMethod = 'DTD'

    @fnInfo()
    def _validateUsingXSD(self):
        xmlschema_doc = ET.parse(os.path.join(self.validationTempDir, self.xsdOnly))
        xmlschema = ET.XMLSchema(xmlschema_doc)
        xmlFilepath = os.path.join(self.validationTempDir, os.path.basename(self.xmlFile))
        doc = ET.parse(xmlFilepath)
        if xmlschema.validate(doc):
            # Validation passed
            return True
        else:
            self.log.error('file [{0}] failed validation: {1}'.format(xmlFilepath, xmlschema.error_log.filter_from_errors()))
            return False

    @fnInfo()
    def validateXML(self, validationDir):
        self.validationTempDir = validationDir
        shutil.copy2(self.xmlFile, self.validationTempDir)
        self._getValidationInfo()
        if self.validationMethod == 'XSD':
            self._validateUsingXSD()


if __name__ == '__main__':
    testXMLComparisons()
