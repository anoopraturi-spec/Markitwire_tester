#! /usr/bin/env python

"""Processes MarkitWire swdml/swbml files.

swmllint calls into the C++ code used by the API to perform
the various transforms/validations that are done on the
swbml/swdml, so can be useful to diagnose problems.
"""

import os
import sys

from pyapi.swxml import Print, Parse, EvalXPath
from lxml import etree
from pyscal.tools.dtdvalidate import insertDoctype

transformer = None
registered_xsls = set()
xercesparser = None
global_mappings = None
global_bldroot = None


class FileDetail(object):
    def __init__(self, extract, validation, dtd_schema, toSwdml):
        self.extract, self.validation, self.toSwdml = extract, validation, toSwdml
        self.dtd = self.schema = None
        if dtd_schema.endswith('.dtd'):
            self.dtd = dtd_schema
        elif dtd_schema.endswith('.xsd'):
            self.schema = dtd_schema
        elif dtd_schema == '':
            self.schema = ''
        else:
            raise Exception('error: Unknown extension on dtd/schema file "%s"' % dtd_schema)

    def __ne__(self, other):
        if other is None:
            return True

        return self.extract != other.extract or \
               self.validation != other.validation or \
               self.dtd != other.dtd or \
               self.schema != other.schema or \
               self.toSwdml != other.toSwdml

def getSingleElem(dom, elemName):
    elems = EvalXPath(dom, elemName)
    if len(elems) != 1:
        raise Exception('error: Expected single "%s" element, found %i' % (elemName, len(elems)))
    return elems[0]

def parseOldMappings(dom, XSLs):
    mappings = {}
    for type in 'Swdml', 'Swbml':
        mappings[type] = {}
        for elem in EvalXPath(getSingleElem(dom, 'Mappings'), type):
            version = elem.get('version')
            product = elem.get('product')
            extract = elem.get('extract')
            validation = elem.get('validation')
            toSwdml = elem.get('toSwdml')
            if elem.text:
                dtd_schema = elem.text
            else:
                dtd_schema = ''

            if verion not in mappings[type]:
                mappings[type][version] = {}
            if toSwdml != '':
                toSwdml = XSLs[toSwdml]
            else:
                toSwdml = None

            mappings[type][version][product] = FileDetail(XSLs[extract], XSLs[validation], dtd_schema, toSwdml)

    return mappings

def parseNewMappings(dom, XSLs):
    """Parse XML for new (6.2 +) clients"""

    # Create a dict of class: list of product names from <ProductToClass>
    classDict = {}
    for elem in EvalXPath(getSingleElem(dom, 'ProductToClass'), 'Product'):
        productName = elem.get('id')
        className = elem.text
        if className not in classDict:
            classDict[className] = []
        classDict[className].append(productName)

    # Special case, map "any" to "All" (nothing like consistency)
    classDict['any'] = ['All', ]

    # Iterate over the elements in <ClassMappings> expanding each entry
    # using the product names lists in classDict
    mappings = {}
    for type in 'Swdml', 'Swbml':
        mappings[type] = {}
        for elem in EvalXPath(getSingleElem(dom, 'ClassMappings'), type):
            className = elem.get('class')
            for product in classDict[className]:
                version = elem.get('version')
                extract = elem.get('extract')
                validation = elem.get('validation')
                toSwdml = elem.get('toSwdml')
                if elem.text:
                    dtd_schema = elem.text
                else:
                    dtd_schema = ''

                if version not in mappings[type]:
                    mappings[type][version] = {}
                if toSwdml != '':
                    toSwdml = XSLs[toSwdml]
                else:
                    toSwdml = None

                mappings[type][version][product] = FileDetail(XSLs[extract], XSLs[validation], dtd_schema, toSwdml)

    return mappings

class Control(object):
    """Borg (singleton) holding APIControl file, cached"""

    __shared_state = {}
    def __init__(self):
        self.__dict__ == self.__shared_state

        # Read APIControl.xml
        #
        srcroot = os.getenv('SW_UNIT_TEST_SRCROOT')
        if not srcroot:
            raise Exception('error: SW_UNIT_TEST_SRCROOT not set, cannot determine path for APIControl.xml')
        self.controlDom = Parse(open(os.path.join(srcroot, 'api', 'files', 'APIControl.xml')).read())

        # Lazy loading
        self.XSLs = None
        self.newMappings = None
        self.oldMappings = None

    def getXSLs(self):
        if self.XSLs is None:
            self.XSLs = {}
            file_elems = EvalXPath(self.controlDom, 'File')
            for elem in file_elems:
                name = elem.get('id')
                filename = elem.text
                self.XSLs[name] = filename
        return self.XSLs

    def getNewMappings(self):
        if self.newMappings is None:
            self.newMappings = parseNewMappings(self.controlDom, self.getXSLs())
        return self.newMappings

    def getOldMappings(self):
        if self.oldMappings is None:
            self.oldMappings = parseOldMappings(self.controlDom, self.getXSLs())
        return self.oldMappings

def getenv(name):
    retval = os.getenv(name)
    if not name:
        raise Exception('error: %s not set' % name)
    return retval

def getTradeXml(xml, mappings=None, bldroot=None, filename='input xml', options_usesourceapifiles=False, options_verbose=False, options_novalidateswxml=False, options_novalidatetradexml=False):
    """Get the trade xml for a swdml/swbml document. Return a string representation thereof.

    xml - XML representation of swdml/swbml from etree._Element
    mappings - From calling parseControl in this module with an APIControl.xml file. Defaults
               to reading the APIControl from SW_UNIT_TEST_SRCROOT.
    bldroot - Defaults to SW_UNIT_TEST_BLDROOT
    filename - Only used for printing debug messages
    options_XXX - Options
    """
    xml = Parse(xml)
    if bldroot is None:
        global global_bldroot
        if global_bldroot is None:
            if options_usesourceapifiles:
                global_bldroot = getenv('SW_UNIT_TEST_SRCROOT')
            else:
                global_bldroot = getenv('SW_UNIT_TEST_BLDROOT')
        bldroot = global_bldroot

    type = xml.tag
    # Remove xml namespace from type
    if '}' in type:
        type = type.split('}')[1]
    type = type[:1].upper() + type[1:].lower()
    if options_verbose:
        print 'type = %s' % type

    import _pyscal

    global transformer, registered_xsls, xercesparser

    if not transformer:
        if options_verbose:
            print 'Creating transformer'
        transformer = _pyscal._sw_xml_XalanXFR()

    # Need a parsed source to do transforms on
    parsed_source = _pyscal._sw_xml_ParsedSource(Print(xml))

    def registerXsl(name, filename):
        if options_verbose:
            print 'Registering xsl file "%s"' % filename
        transformer.RegisterXsl(name, filename)
        registered_xsls.add(name)

    def getXmlDetails():
        """Return (product, version) strings for doc"""

        if type == 'Swdml':
            details_xsl_filename = Control().getXSLs()['da_details']
        else:
            details_xsl_filename = Control().getXSLs()['details']

        if not details_xsl_filename in registered_xsls:
            registerXsl(details_xsl_filename, os.path.join('api', 'files', details_xsl_filename))

        # Transform the file with the "details" xsl
        # This gives a comma separated string of details - nice
        if options_verbose:
            print 'Transforming "%s" with details file "%s"' % (filename, details_xsl_filename)
        details_string = transformer.Transform(parsed_source, details_xsl_filename, False)
        if options_verbose:
            print 'Details string: %s' % details_string

        version, product, fpml = details_string.split(',')
        if len(fpml) > 0:
            fpml_namespace, swxml_schema = fpml.split(' ')
        else:
            fpml_namespace, swxml_schema = '', ''
        if options_verbose:
            print 'product = "%s"' % product
            print 'version = "%s"' % version
            print 'fpml namespace = "%s"' % fpml_namespace
            print 'schema = "%s"' % swxml_schema

        return product, version, fpml_namespace, swxml_schema

    if mappings:
        product, version, fpml_namespace, swxml_schema = getXmlDetails()

        try:
            if options_verbose:
                print 'Looking up mappings[%s][%s][%s]' % (type, version, product)
            details = mappings[type][version][product]
        except KeyError:
            try:
                details = mappings[type][version]['All']
            except KeyError:
                raise Exception(
                    'error: no mapping: product: "%s", type: "%s", version: "%s"'
                    % (product, type, version))

        if options_verbose:
            print 'extract = "%s"' % details.extract
            print 'validation = "%s"' % details.validation
            print 'toSwdml = "%s"' % details.toSwdml
            if details.dtd:
                print 'dtd file "%s"' % details.dtd
            else:
                print 'schema file "%s"' % details.schema

        validation_filename = os.path.join(bldroot, 'api', 'files', details.validation)
        if not details.validation in registered_xsls:
            registerXsl(details.validation, validation_filename)

        extract_filename = os.path.join(bldroot, 'api', 'files', details.extract)
        if not details.extract in registered_xsls:
            registerXsl(details.extract, extract_filename)

        # Validate the swdml against the dtd/schema
        if xercesparser is None:
            xercesparser = _pyscal._sw_xml_XercesParser()
        if details.dtd:
            swxml_schema_filename = (os.path.join(bldroot, 'api', 'files', details.dtd))
            if options_verbose:
                print 'Validating "%s" against DTD "%s"' % (filename, swxml_schema_filename)
            xercesparser.Parse(insertDoctype(swxml_schema_filename, Print(xml)), '', '')
        elif details.schema:
            if os.path.basename(details.schema) != swxml_schema:
                raise  Exception('error: the schema file from the da_details (%s) is different from the one from APIControl (%s)\n' % \
                        (swxml_schema, os.path.basename(details.schema)))
            swxml_schema_filename = (os.path.join(bldroot, 'api', 'files', details.schema))
            if options_verbose:
                print 'Validating "%s" against schema "%s"' % (filename, swxml_schema_filename)
            xercesparser.Parse(Print(xml), swxml_schema_filename, fpml_namespace)

        # 'Validate' by transforming with the 'validation stylesheet' and
        # searching for <error> tags.
        validationXml = None
        if not options_novalidateswxml:
            if options_verbose:
                print 'Transforming "%s" with validation stylesheet "%s"' % (filename, validation_filename)
            validationXml = transformer.Transform(parsed_source, details.validation, False)
            if validationXml.find('<error>') > -1:
                raise Exception('error: Validation error from stylesheet "%s": %s' % (validation_filename, validationXml))

        # Create the trade xml by applying the extract stylesheet
        if options_verbose:
            print 'Transforming "%s" with stylesheet "%s"' % (filename, extract_filename)
        tradeXml = transformer.Transform(parsed_source, details.extract, False)

    else:

        # No mappings means use Ab's new fangled method for getting the trade xml. This
        # means doing a "double transform"
        #
        # Because I can't persuade (and I've tried. oh how I've tried) xalan to search
        # for the specified stylesheets in the api/files directory, set the working
        # directory to api/files while performing the transform
        wd = os.getcwd()
        os.chdir(os.path.join(*filter(None,
            (os.getenv('SW_UNIT_TEST_SRCROOT'), 'api', 'files'))))
        try:
            pfv = 'prepare_for_validation.xsl'
            validation_filename = os.path.join(bldroot, 'api', 'files', pfv)
            if not pfv in registered_xsls:
                registerXsl(pfv, validation_filename)

            pfe = 'prepare_for_extract.xsl'
            extract_filename = os.path.join(bldroot, 'api', 'files', pfe)
            if not pfe in registered_xsls:
                registerXsl(pfe, extract_filename)

            validationXml = None
            if options_verbose:
                print 'Transforming "%s" with validation stylesheet "%s"' % (filename, validation_filename)
            validationXml = transformer.DblTransform(parsed_source, 'prepare_for_validation.xsl')
            if validationXml.find('<error>') > -1:
                raise Exception('error: Validation error from stylesheet "%s": %s' % (validation_filename, validationXml))

            if options_verbose:
                print 'Transforming "%s" with stylesheet "%s"' % (filename, extract_filename)
            tradeXml = transformer.DblTransform(parsed_source, 'prepare_for_extract.xsl')

        finally:
            os.chdir(wd)

    if type == 'Swdml':
        xsd_filename = os.path.join(bldroot, 'api', 'files', 'SWDMLTrade.xsd')
    else:
        xsd_filename = os.path.join(bldroot, 'api', 'files', 'Trade.xsd')

    if options_verbose:
        print 'Validating trade xml with xsd "%s"' % xsd_filename

    if not options_novalidatetradexml:
        if xercesparser is None:
            xercesparser = _pyscal._sw_xml_XercesParser()
        try:
            result = xercesparser.Validate(tradeXml, xsd_filename, "")
        except Exception, e:
            raise  Exception('error: Validation of "%s" against "%s" failed with exception: %s' % (filename, xsd_filename, e))

        if len(result) > 0:
            raise Exception('error: Validation of "%s" against "%s" failed: %s' % (filename, xsd_filename, result))

    if options_verbose:
        print 'Validation ok'

    return tradeXml, validationXml

def generateOldControl(ofile):
    doc = etree.Element('Control')
    registrationsElem = etree.Element('Registrations')

    control = Control()
    XSLs = control.getXSLs()
    for name, filename in XSLs.iteritems():
        node = etree.Element('File', id=name)
        node.text = filename
        registrationsElem.append(node)

    doc.append(registrationsElem)
    # <Mappings>
    mappingsElem = etree.Element('Mappings')

    newMappings = control.getNewMappings()
    for type, vpDict in newMappings.iteritems():
        for version, productDict in vpDict.iteritems():
            for product, newDetail in productDict.iteritems():
                node = etree.Element(type, version=version, product=product,
                                     extract=newDetail.extract, validation=newDetail.validation)
                node.text = newDetail.dtd or newDetail.schema

                mappingsElem.append(node)

    doc.append(mappingsElem)

    ofile.write(Print(doc))

def main(options, filenames):

    errors = 0

    if options.generateoldcontrol:
        generateOldControl(sys.stdout)
        return

    # Validate control
    if options.validatecontrol:
        if options.verbose:
            print 'Validating control file'
        control = Control()
        oldMappings = control.getOldMappings()
        newMappings = control.getNewMappings()

        # Diff the mappings, element by element
        diffs = False
        # First go through old looking for the same entry in new
        for type, vpDict in oldMappings.iteritems():
            for version, productDict in vpDict.iteritems():
                for product, oldDetail in productDict.iteritems():
                    try:
                        newDetail = newMappings[type][version][product]
                        if newDetail != oldDetail:
                            print 'error: Mismatch for details of [%s][%s][%s]' % (type, version, product)
                            print '\told: (extract, validation, dtd, schema, toSwdml) = (%s, %s, %s, %s, %s)' % (oldDetail.extract, oldDetail.validation, oldDetail.dtd, oldDetail.schema, oldDetail.toSwdml)
                            print '\tnew: (extract, validation, dtd, schema, toSwdml) = (%s, %s, %s, %s, %s)' % (newDetail.extract, newDetail.validation, newDetail.dtd, newDetail.schema, oldDetail.toSwdml)
                            diffs = True
                    except KeyError:
                        print 'error: New mappings missing entry for [%s][%s][%s]' % (type, version, product)
                        diffs = True

        # Now go through new looking for any entry in old (i.e. look for stuff that's
        # in new but not in old)
        for type, vpDict in newMappings.iteritems():
            for version, productDict in vpDict.iteritems():
                for product, newDetail in productDict.iteritems():
                    try:
                        oldDetail = oldMappings[type][version][product]
                        # No need to check
                    except KeyError:
                        # Check the 'All' entry, might only be a warning
                        try:
                            allEntry = oldMappings[type][version]['All']
                        except KeyError:
                            allEntry = None
                        if newDetail != allEntry:
                            print 'error: Old mappings missing entry for [%s][%s][%s] and "All" doesn\'t match' % (type, version, product)
                            diffs = True
                        else:
                            print 'warning: Old mappings missing entry for [%s][%s][%s] but matches "All"' % (type, version, product)

        if diffs:
            raise Exception('error: Old and new mappings mismatched')

    new_mappings = Control().getNewMappings()
    old_mappings = Control().getOldMappings()

    for filename in filenames:

        try:
            if options.verbose:
                print 'Parsing file "%s"' % filename
            dom = Parse(open(filename).read())

            tradeXml, validationXml = getTradeXml(dom, new_mappings, None, filename, options.usesourceapifiles, options.verbose, options.novalidateswxml, options.novalidatetradexml)
            old_tradeXml, old_validationXml = getTradeXml(dom, old_mappings, None, filename, options.usesourceapifiles, options.verbose, options.novalidateswxml, options.novalidatetradexml)

            if options.checknewmethod:
                new_tradeXml, new_validationXml = getTradeXml(dom, None, None, filename, options.usesourceapifiles, options.verbose, options.novalidateswxml, options.novalidatetradexml)
                normalTradeXml = tradeXml.replace('<?xml version="1.0" encoding="UTF-8"?>', '')
                if normalTradeXml != new_tradeXml:
                    print 'Mismatch between trade xml from old and newfangled method processing %s\nold:\n%s\nnew:\n%s\n' % (filename, normalTradeXml, new_tradeXml)
                normalvalidationXml = validationXml.replace('<?xml version="1.0" encoding="UTF-8"?>', '')
                if normalvalidationXml != new_validationXml:
                    print 'Mismatch between validation xml from old and newfangled method processing %s\nold:\n%s\nnew:\n%s\n' % (filename, normalvalidationXml, new_validationXml)

            if tradeXml != old_tradeXml:
                print 'Mismatch between trade xml from old and new mappings processing %s' % filename
                errors = errors + 1
            if validationXml != old_validationXml:
                print 'Mismatch between validation xml from old and new mappings processing %s' % filename
                errors = errors + 1

            def output(xmlstr):
                if options.format:
                    print Print(Parse(xmlstr))
                else:
                    print xmlstr

            if options.validationxmlout:
                output(validationXml)
            elif options.tradexmlout:
                output(tradeXml)

        except Exception, e:
            sys.stderr.write('%s:0: %s\n' % (filename, str(e)))
            errors = errors + 1

    return errors

if __name__ == "__main__":

    from optparse import OptionParser

    parser = OptionParser(usage='Usage:\n\t %prog [options] filenames...', description=__doc__)
    parser.add_option('--format', action='store_true', dest='format', help='Reformat and reindent the output')
    parser.add_option('--dir', dest='dir', help='Process all .xml files in <DIR>')
    parser.add_option('--checknewmethod', action='store_true', dest='checknewmethod', help='Check the new stylesheet based trasnform method produces the same result')
    parser.add_option('--generateoldcontrol', action='store_true', dest='generateoldcontrol', help='Generate the old style APIControl.api file from the new')
    parser.add_option('--novalidateswxml', action='store_true', dest='novalidateswxml', help="Don't perform validation of the swdml/swbml against the validation stylesheet")
    parser.add_option('--novalidatetradexml', action='store_true', dest='novalidatetradexml', help="Don't perform validation of the trade xml against the dtd")
    parser.add_option('--tradexmlout', action='store_true', dest='tradexmlout', help='Output trade xml')
    parser.add_option('--validationxmlout', action='store_true', dest='validationxmlout', help='Output the result of the validation stylesheet transform')
    parser.add_option('--validatecontrol', action='store_true', dest='validatecontrol', help='Validate that the old and new sections of the APIControl.xml file are consistent')
    parser.add_option('-s', '--usesourceapifiles', action='store_true', dest='usesourceapifiles', help='Use the api/files from SW_UNIT_TEST_SRCROOT rather than SW_UNIT_TEST_BLDROOT')
    parser.add_option('-v', '--verbose', action='store_true', dest='verbose', help='Verbose output')

    (options, args) = parser.parse_args()

    if options.dir is not None:
        import glob
        args.extend(glob.glob(options.dir + '/*.xml'))

    errors = main(options, args)
    if errors > 0:
        sys.exit(-1)

