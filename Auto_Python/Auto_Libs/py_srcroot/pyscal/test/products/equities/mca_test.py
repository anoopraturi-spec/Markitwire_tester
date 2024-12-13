import pyscal
import pyscal.util
import pyscal.factoryplus
import _pyscal
import sys
import os
import traceback
from lxml import etree
import difflib
import datetime
import re

fw = pyscal.factoryplus.FactoriesWrapper()

staticDate = datetime.date(2010, 1, 21)
deferredPagesElements = {}

class DiffException(Exception):
    pass

class EntityDetails(object):
    def __init__(self, entity):
        self.entity = entity
        self.view = entity.entityType.FindViewDef('LFDT')
        self.env = _pyscal.ExpressionEnvironment(entity.entity, entity.sideId)
        # Ensure these fields do not changes depending upon the date the test is run
        self.entity['Start Date'] = staticDate
        self.entity['Trade Date'] = staticDate

def getControlDetails(control, ent_details):
    """ Reterieve a dictionary of the relevant elements for this control """

    details = {}
    details['prompt'] = control.GetPrompt(ent_details.env)
    details['name'] = control.GetName()
    details['type'] = str(control.GetControlType())

    # Return the dict of details attached to the control.
    return details

def getAttributesDetails(control, ent_details):
    """ Reterieve a dictionary of the relevant elements for this attribute """

    details = {}
    details['name'] = control.GetAttributeName()

    attribute = ent_details.entity.entityType.FindAttribute(control.GetAttributeName())

    details['prompt'] = control.GetPrompt(ent_details.env)
    details['relevant'] = str(ent_details.entity.isRelevant(control.GetAttributeName()))
    details['enabled'] = str(ent_details.entity.isEnabled(control.GetAttributeName()))
    details['mandatory'] = str(ent_details.entity.isEnabled(control.GetAttributeName()))

    boundControl = _pyscal.ControlDefToBoundControlDef(control)

    # If the attribute is bound then output the attribute info
    if boundControl is not None:
        dataType = boundControl.FindDataType()

        # If the underlying attribute is a numeric type then output the number of decimal places
        if dataType.GetTypeTag() == _pyscal.TT_Numeric:
            details['decimal_places'] = str(ent_details.entity.entityType.FindAttribute(control.GetAttributeName()).GetDecimalPlaces())

    return details

def getElementDetails(control, entity):

    details = {}
    details['control'] = getControlDetails(control, entity)
    details['value']   = entity.entity[control.GetAttributeName()]

    if control.GetControlType() in [_pyscal.CT_ComboBox, _pyscal.CT_MultiCombo]:
        details['valid_values'] = entity.entity.getValidValuesForAttribute(control.GetAttributeName())

    details['attribute'] = getAttributesDetails(control, entity)

    return details

def onlyDifferenceIsValidValues(result_details, reference_details, region_ref_details):

    """ Determins if the only difference between an entity is the list of valid value, but that this difference is down the the region
        specific overlay and not the MCAs specific Docs Sub Type assigned to that entity. """
    if result_details['control'] == reference_details['control'] and result_details['control'] == region_ref_details['control']:
        if result_details['attribute'] == reference_details['attribute'] and result_details['attribute'] == region_ref_details['attribute']:
            if result_details['value'] == reference_details['value'] and result_details['value'] == region_ref_details['value']:
                # Once we have ruled out all other difference then we check the valid value differs from the vanilla but not from the region specifc entity
                if result_details['valid_values'] != reference_details['valid_values'] and reference_details['value'] == region_ref_details['value']:
                    return True

    return False

def printElement(control, result_details, reference_details, region_ref_details):

    control_elem = etree.Element('control')
    for attribute, value in result_details['control'].iteritems():
        control_elem.set(attribute, value)

    def appendChildElem(tag, value):
        elem = etree.Element(tag)
        elem.text = value
        control_elem.append(elem)

    if result_details['value'] != reference_details['value']:
        appendChildElem('value', str(result_details['value']))

    if 'valid_values' in result_details and \
       result_details['valid_values'] != reference_details['valid_values'] and result_details['valid_values'] != region_ref_details['valid_values']:
        appendChildElem('valid_values', str(result_details['valid_values']))

    # If the attribute details differ then print the differences
    if result_details['attribute'] != reference_details['attribute'] and result_details['attribute'] != region_ref_details['attribute']:
        attr_elem = etree.Element('attribute')
        attr_elem.set('name', str(result_details['attribute']['name']))
        control_elem.append(attr_elem)
        del result_details['attribute']['name']

        for attribute, value in result_details['attribute'].iteritems():
            if value != reference_details['attribute'][attribute]:
                attr_elem.set(attribute, value)

    return control_elem

def printPage(page, result_ent, reference_ent, region_ref_ent, elem):
    """   This method prints the details of a tab (page) in the clients to an xml format describing the relevant differences
        between the MCA and a generic implementation of a product (vanilla product).  Unfortunately this is not as simple as
        it should be because when an region overlay is applied to a vanilla product all sorts of details are pickup as
        differnces which do not actually dictate a difference as a result of the MCA.  For instance the application of
        a region overlay causes all instance of the availilbe MCA types to display a difference in the list of availible currencies.
        While we do want to take note of and display these difference we only want to do so once we have decide there is a genuine difference
        between this MCA implementaion and the regions overlay, otherwise the effect is that one region overlay will cause all possible MCA
        combination to be created as diffs (i.e. 2004 Interdealer, 2005 ISDA, 2008 ISDA, 2009 ISDA, Private when in fact the only
        MCA implemented in a region overlay was the 2009 ISDA).
          To work around this issue we defer the addition of any generic region attibutes until such a time as we are sure that there are also
        genuine differences for the given MCA. """
    global deferredPagesElements

    # Find the matching page in the reference entity
    reference_page = reference_ent.view.FindPage( page.GetName() )
    assert reference_page is not None

    shown_controls = [ctrl for ctrl in page.Controls if ctrl.IsShownFor(result_ent.env)]
    shown_bound_controls = [_pyscal.ControlDefToBoundControlDef(ctrl) for ctrl in shown_controls]
    shown_bound_controls = [ctrl for ctrl in shown_bound_controls if ctrl]
    shown_bound_controls.sort( cmp=lambda lhs, rhs: cmp(lhs.GetName(),rhs.GetName()) )

    pageHasDiffs = False

    for control in shown_bound_controls:
        if control.GetAttributeName() in ['Party A', 'Party B']:
            continue

        result_details = getElementDetails(control, result_ent)
        reference_details = getElementDetails(control, reference_ent)
        region_ref_details = getElementDetails(control, region_ref_ent)

        # Skip writing out this element if there is no difference between this and the vanilla product or region
        if (result_details == reference_details):
            continue

        if control.GetAttributeName() == "Docs Sub Type" or onlyDifferenceIsValidValues(result_details, reference_details, region_ref_details):
            if page.GetName() not in deferredPagesElements:
                deferredPagesElements[page.GetName()] = []

            #  Add to the list of deferred elements for this page.
            deferredPagesElements[page.GetName()].append( printElement(control, result_details, reference_details, region_ref_details) )
            continue
        # If there have been no diffs till now then we need to add the page tags.
        if not pageHasDiffs:
            pageElem = etree.Element('page')
            pageElem.set('name', page.GetName())
            pageElem.set('label', page.GetLabel())
            elem.append(pageElem)

            # We have found at least on diff on this page from the vanilla version of the product.
            pageHasDiffs = True

        # Output the elements.
        pageElem.append(printElement(control, result_details, reference_details, region_ref_details))

    return pageHasDiffs

def printDeferredPage(dom, doc, page, elements, result_ent):
    """ Print the page of elements including the deferred elements.  """
    # Find the page that we want to add the deferred elements to
    pageElem = None
    nodeList = EvalXPath(doc, '//page')
    for node in nodeList:
        if node.get('name') == page:
            pageElem = node
            break

    # If we have not foudn it its because there was only deferred elments on that page.  However as other pages have
    # non deffered elements we need to creat the page the deferred elements were moved from and add them back
    if pageElem is None:
        pdfPage = result_ent.view.FindPage( page )
        pageElem = etree.Element('page')
        pageElem.set('name', pdfPage.GetName())
        pageElem.set('label', pdfPage.GetLabel())
        doc.append(pageElem)

    # Next we want to ensure the list is sorted by control name else somebody changing the positiontion of elements in
    # the page definition within a template will cause what looks like a diff in the file when in fact this is not
    # necessarily the case
    sortedList = sortControlElementsByName(groupControlElementsInList(pageElem, elements))

    for element in sortedList:
        pageElem.append(element)

def groupControlElementsInList(pageElem, elements):
    """ groups a list of node elements from a page element and mixes it with a list of deferred elements. """
    masterList = []

    # Add any elements to the master list.
    for child in pageElem.getchildren():
        masterList.append(child)

    # And Removed the same elements from the page elements ( these willl be readded later).
    for child in masterList:
        pageElem.remove(child)

    for element in elements:
        masterList.append(element)

    return masterList

def sortControlElementsByName(elements):
    """ Sorts a list of controls elements by there name attribute. """
    elements.sort( cmp=lambda lhs, rhs: cmp(lhs.get('name'), rhs.get('name')) )
    return elements

def printEntity(result_ent, reference_ent, region_ref_ent):
    """ Print the diffs between an MCA specific entity and its base and region specific versions to XML. """

    xml = etree.Element("entity_type")
    xml.set("compound_name", result_ent.entity.compoundTypeName)

    # Start with a clear list of deferred elements
    global deferredPagesElements
    deferredPagesElements = {}

    mcaHasNoGenuineDiffs = True
    # For every tab of the entity print the gui details.
    for page in result_ent.view.Pages:
        currentPageHasNoDiffs = not printPage(page, result_ent, reference_ent, region_ref_ent, xml)
        mcaHasNoGenuineDiffs = (mcaHasNoGenuineDiffs and currentPageHasNoDiffs)

    #  If the MCA does indeed have genuine diffs then add back deferred items
    if not mcaHasNoGenuineDiffs:
        for page, elements in deferredPagesElements.iteritems():
            printDeferredPage(xml, doc, page, elements, result_ent)

    return xml

def writeEntityDiffsToString(product, docsType, docsSubType):

    reference_ent = EntityDetails(pyscal.Entity(product, fw.factories))
    reference_ent.entity.nextButton()

    region_ref_ent = EntityDetails(pyscal.Entity(product, fw.factories))
    region_ref_ent.entity['Docs Type'] = docsType
    region_ref_ent.entity.nextButton()

    result_ent  = EntityDetails(pyscal.Entity(product, fw.factories))
    result_ent.entity['Docs Type'] = docsType
    result_ent.entity.nextButton()
    result_ent.entity['Docs Sub Type'] = docsSubType

    xml = printEntity(result_ent, reference_ent, region_ref_ent)

    # return the output
    return etree.tostring(xml, pretty_print=True)

def process_file(options, filename):

    """ Perfrom the actual processing specific MCA. """
    if options.verbose:
        print 'Processing file "%s"' % filename

    if options.check and not os.path.exists(filename):
        raise Exception, 'source file "%s" does not exist' % filename

    (product, docsType, docsSubType) = os.path.basename(filename).split('-')
    docsSubType =  docsSubType.rstrip('.xml')

    types = fw.getProductTypes(_pyscal.TC_AllTypeClassifications)
    if product not in types:
        raise Exception, 'Product type "%s" does not exist' % product

    if docsType.find('Master') == -1:
        raise Exception, 'Docs Type "%s" is not a valid value, the expected format is "<Region Name > Master"' % docsType

    # Print the output
    result_xml = writeEntityDiffsToString(product, docsType, docsSubType)

    if options.check:
        reference_xml = open(filename)
        reference_lines, result_lines = [xml.splitlines() for xml in reference_xml, result_xml]

        # Perform diff
        diff_lines = [l for l in difflib.unified_diff(reference_lines, result_lines, fromfile=filename, tofile='<generated>')]
        if len(diff_lines) > 0:
            print 'error: diffs encountered processing "%s"' % filename
            print '\n'.join(diff_lines)
            raise DiffException()
        else:
            if options.verbose:
                print 'No diffs'

    if options.update_xml:
       # Update if file doesn't exist or is different to expected
        if not os.path.isfile(filename) or result_xml != open(filename, 'r').read():
            open(filename, 'w').write(result_xml)

    return result_xml

def generateAllMCAFiles(options):

    mcaCombinations = []

    for product in ['Equity Share Swap']:
        entity = pyscal.Entity(product, fw.factories)
        docsTypes = entity.entityType.FindList('Docs Types', True)
        docsSubTypes = entity.entityType.FindList('All Docs Sub Types', True)

        # Create a vanilla product xml output to diff against
        reference_xml = writeEntityDiffsToString(product, '', '')

        for docsType in docsTypes.Values:
            for docsSubType in docsSubTypes.Values:
                result_xml = writeEntityDiffsToString(product, docsType.GetName(), docsSubType.GetName())
                reference_lines, result_lines = [xml.splitlines() for xml in reference_xml, result_xml]

                diff_lines = [l for l in difflib.unified_diff(reference_lines, result_lines)]

                print "Diffing mca: " +  product + '-' + docsType.GetName() + '-' + docsSubType.GetName()

                if len(diff_lines) > 0:
                    mcaCombinations.append( product + '-' + docsType.GetName() + '-' + docsSubType.GetName() + '.xml' )

    options.update_xml = True

    for mca in mcaCombinations:
        print "Writing out file " + (os.getenv('SW_UNIT_TEST_SRCROOT') + 'py_srcroot/pyscal/test/products/equities/mcas/' + mca)
        process_file(options, os.getenv('SW_UNIT_TEST_SRCROOT') + 'py_srcroot/pyscal/test/products/equities/mcas/' + mca)


if __name__ == "__main__":

   # Parse command line
    from optparse import OptionParser

    parser = OptionParser(description=__doc__)
    parser.add_option('-c', '--check', action='store_true', default=False, dest='check', help='Check the output of a previous invocation of %s' % sys.argv[0])
    parser.add_option('-u', '--update-xml', action='store_true', default=False, dest='update_xml', help='Update/generate an xml (dump) file')
    parser.add_option('-a', '--update-all-xml', action='store_true', default=False, dest='update_all_xml', help='Update/generate all equities xml (dump) files')
    parser.add_option('-v', '--verbose', action='store_true', dest='verbose', default=False, help='Verbose mode')
    parser.add_option('-o', '--output', action='store_true', dest='output', default=False, help='Output mode')
    (options, args) = parser.parse_args()

    if options.check and options.update_xml:
        parser.error('Conflicting options: check and update_swml')

    if options.verbose and options.output:
        parser.error('Conflicting options: verbose and output')

    tests = 0
    passed = 0
    for file in args:
        tests = tests + 1
        try:
            results = process_file(options, file)
            passed = passed + 1
            if options.output:
                print results

        except KeyboardInterrupt:
            # Specifically allow ctrl-c
            raise
        except DiffException, e:
            print 'error: diffs processing file %s' % file
        except Exception, e:
            print 'Error processing %s (%s)' % (file, str(e))
            traceback.print_exc()

    if options.verbose:
        print 'Ran %i tests, %i passed' % (tests, passed)

    if options.update_all_xml:
        generateAllMCAFiles(options)

    if tests == (passed):
        sys.exit(0)
    else:
        sys.exit(1)
