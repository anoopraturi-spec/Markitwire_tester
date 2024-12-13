#! /usr/bin/env python
import os.path
import re
import utils
from lxml import etree
from logs import Logger, logged
from core.utils import assertFileExists


class XML(object):
    """
    """
    def __init__(self, xml, namespaces=None):
        """ Initialise the XML class

            xml: the xml as a file or string used in the instance of the class

            namespaces: the namespaces used as a dictionary, e.g. {'fpml': 'http://www.fpml.org/2010/FpML-4-9'}
        """
        if namespaces is None:
            namespaces = {}

        self.xml = self.load_xml(xml)

        self.log = Logger().get_logger()

        self.namespaces = namespaces

    @logged()
    def load_xml(self, xml):
        """ Load xml from file or string called xml. """

        if etree.iselement(xml):
            return xml
        if xml[:1] == '<':
            return self.parse(xml)
        xml = utils.read_file_contents(xml)
        return self.parse(xml)

    @logged()
    def reload_xml(self):
        """
        After a fragment is imported a reload is necessary else namespaces do not work
        """
        self.xml = self.load_xml(self.print_xml())

    @logged()
    def parse(self, xml):
        """ Parse xml from a string to an etree object. """

        if etree.iselement(xml):
            return xml

        return etree.fromstring(xml)

    @logged()
    def get_node(self, xpath):
        """ Get node specified by xpath. """

        try:
            node = self.xml.xpath(xpath, namespaces=self.namespaces)
            if len(node) == 0:
                raise NodeDoesNotExist("xpath %s returned no node" % xpath)
            elif len(node) > 1:
                raise MultipleNodesReturned("xpath %s returned %s nodes" % (xpath, len(node)))
            else:
                return node[0]
        except etree.XPathEvalError as e:
            raise XPathEvalError(e, xpath)

    @logged()
    def get_nodes(self, xpath):
        """ Get nodes specified by xpath. """

        try:
            return self.xml.xpath(xpath, namespaces=self.namespaces)
        except etree.XPathEvalError as e:
            raise XPathEvalError(e, xpath)

    @logged()
    def get_value(self, xpath, default=None):
        """ Get text value at xpath.

            default is returned if it's not None and xpath is not found in the XML.
        """
        assert '<<CHECK_ATTRIBUTE>>' not in xpath, ('Use "/@" instead of "<<CHECK_ATTRIBUTE>>" '
                                                    'when checking attributes {xpath}').format(xpath=xpath)

        try:
            node = self.get_node(xpath)
        except NodeDoesNotExist:
            if default is not None:
                return default
            else:
                raise

        if isinstance(node, etree._ElementStringResult):
            return node
        else:
            return node.text

    @logged()
    def set_value(self, xpath, value):
        """ Set node specified by xpath. """

        node = self.get_node(xpath)

        node.text = unicode(value)

    @logged()
    def get_values(self, xpath):
        """ Get values specified by xpath. """

        return [node.text for node in self.get_nodes(xpath)]

    @logged()
    def set_values(self, xpath, value):
        """ Set one or more instances of the node specified by xpath to value. """

        for node in self.get_nodes(xpath):
            node.text = unicode(value)

    @logged()
    def get_attribute(self, xpath, attr):
        """ Get value of the attr attribute at the node specified by xpath. """

        node = self.get_node(xpath)

        return node.get(attr)

    @logged()
    def set_attribute(self, xpath, attr, value):
        """ Set the value of the attr attribute at the node specified by xpath to value. """

        node = self.get_node(xpath)

        node.set(attr, value)

    @logged()
    def has_node(self, xpath):
        """ Returns whether the node specified by xpath exists in the XML. """

        try:
            self.get_node(xpath)
            return True
        except MultipleNodesReturned:
            return True
        except NodeDoesNotExist:
            return False
            
    def print_xml(self):
        """ Return a pretty printed string representation of the xml. """

        return etree.tostring(self.xml, pretty_print=True)

    @logged()
    def check_xml(self, checks):
        """ Check the xml using the check string.checks should be in the format '//node1<>value1;//node2[@attribute='aaa']==value2'"""
        XPATH_NOT_FOUND = '<<XPATH_NOT_FOUND>>'

        for check in checks.split(';'):
            if '==' in check:
                xpath, expected = check.rsplit('==', 1)
                actual = self.get_value(xpath, XPATH_NOT_FOUND)
                utils.check_value('Check {xpath}'.format(xpath=xpath), expected, actual)
            elif '<>' in check:
                xpath, expected = check.rsplit('<>', 1)
                actual = self.get_value(xpath, XPATH_NOT_FOUND)
                utils.assertNotEqual(utils.convert_check_value(expected), utils.convert_check_value(actual))

    @logged()
    def check_xml_values(self, xpath, values, check_all_values='False'):
        """ Check multiple values for a given xpath.

            check_all_values= True will enable to check for all values are equal in expected and actual list

            example xpath=//books, values=book1;book2;book3
        """
        actual_values = self.get_values(xpath)

        expected_values = values.split(';')

        #check no extra elements are populated in Expected & Actual xml
        if check_all_values == 'True':
            utils.assertEqual(expected_values, actual_values, "Expected Values not equal to Actual Values")
        else:
            utils.assertAllInList(expected_values, actual_values)

    @logged()
    def remove_node(self, xpath):
        """ Remove the node specified by xpath. """

        for node in self.get_nodes(xpath):
            node.getparent().remove(node)

    @logged()
    def get_fragment(self, tag, add_tag=True):
        """
        Returns the xml fragment contained within specified tag
        """
        fragment = self.print_xml().replace('\n', '').replace('\t', '')

        try:
            fragment = re.search('<{tag}>(.+?)<\/{tag}>'.format(tag=tag), fragment).group(1)
            if add_tag:
                fragment = '<{tag}>{fragment}</{tag}>'.format(tag=tag, fragment=fragment)
        except AttributeError:
            raise utils.AutoAssertionError('{tag}'.format(tag=tag), None, 'Was not found in XML')
        return fragment

    @logged()
    def import_fragment_under(self, xpath, text):
        """ Import the text fragment to the xml and append it to the node at the xpath specified. """

        fragment = etree.XML(text)

        parent = self.get_node(xpath)

        parent.append(fragment)

        self.reload_xml()

    @logged()
    def import_fragment_before(self, xpath, text):
        """ Import the text fragment to the xml and insert it before the xpath specified. """

        if ';' in text:
            text = text[:-1]
        fragment = etree.XML(text)

        node = self.get_node(xpath)

        parent = node.getparent()

        parent.insert(parent.index(node), fragment)

        self.reload_xml()

    @logged()
    def import_fragment_after(self, xpath, text):
        """ Import the text fragment to the xml and insert it after the xpath specified. """

        fragment = etree.XML(text)

        node = self.get_nodes(xpath)[-1]

        parent = node.getparent()

        parent.insert(parent.index(node) + 1, fragment)

        self.reload_xml()

    @logged()
    def xml_replace(self, old, new):
        """ Convert the xml back to a string, then string replace of the old text with the new text.

            Finally convert it back to xml.
        """
        xml = self.print_xml()

        xml = xml.replace(old, new)

        self.xml = self.parse(xml)

    @logged()
    def modify(self, modification, add_namespace=None):
        """ Parse modifications to xml
        """
        items = modification.split(',')

        action = items[0]

        xpath = self.add_namespace_to_xpath(items[1], add_namespace)

        if action == 'CreateNode':
            if add_namespace:
                namespace = add_namespace + ':'
            else:
                namespace = ''

            new_node_name = '{namespace}{node_name}'.format(namespace=namespace, node_name=items[2])

            new_xpath = '{xpath}/{new_node_name}'.format(xpath=xpath, new_node_name=new_node_name)

            if not self.has_node(new_xpath):
                self.add_node(xpath, new_node_name)

            self.set_value(new_xpath, items[3])
        elif action == 'SetNode':
            self.set_value(xpath, items[2])
        elif action == 'RemoveNode':
            self.remove_node(xpath)
        elif action == 'InsertFragmentUnder':
            self.import_fragment_under(xpath, items[2])
        elif action == 'ImportFragmentAfter':
            self.import_fragment_after(xpath, items[2])
        elif action == 'SetAttribute':
            self.set_attribute(xpath, items[2], items[3])
        elif action == 'InsertFragmentBefore':
            self.import_fragment_before(xpath, items[2])
        else:
            raise Exception('modification did not specify an action: {mod}'.format(mod=modification))

    @logged()
    def add_namespace_to_xpath(self, xpath, namespace=None):
        if namespace is None:
            return xpath

        new_xpath = ''
        for node in xpath.split('/'):
            if node not in ['', '..'] and node[:len(namespace) + 1] != namespace + ':' and node[:1] != '@':
                node = namespace + ':' + node

            new_xpath += '/' + node

        return new_xpath[1:]

    @logged()
    def namespace_node_name(self, node_name):
        if ':' in node_name:
            ns_prefix, node_name = node_name.split(':')

            node_name = '{{{namespace_uri}}}{node_name}'.format(namespace_uri=self.namespaces[ns_prefix],
                                                                node_name=node_name)
        return node_name

    @logged()
    def add_node(self, xpath, node_name):
        child_xpath = xpath + '/' + node_name

        if not self.has_node(child_xpath):
            parent = self.get_node(xpath)
            node_name = self.namespace_node_name(node_name)
            node = parent.makeelement(node_name, nsmap=self.namespaces)
            parent.append(node)

    @logged()
    def rename_node(self, xpath, node_name):
        """
        Renames a node
        """
        node = self.get_node(xpath)
        node.tag = node_name
        self.reload_xml()

    @logged()
    def add_parent_node_and_value(self, xpath, parent, node_name, value):
        # Add the parent
        self.add_node(xpath, parent)

        # Add the node
        self.add_node(xpath + '/' + parent, node_name)

        # Set the node's value
        self.set_value(xpath + '/' + parent + '/' + node_name, value)

    @logged()
    def validate_against_schema(self, schema_file):
        """
        Performs XML validation against the specified schema file
        """
        assertFileExists(schema_file)
        xmlschema_doc = etree.parse(schema_file)
        xmlschema = etree.XMLSchema(xmlschema_doc)
        xmlschema.assertValid(self.xml)

    @logged()
    def transform_xml(self, transform_file):
        """
        Performs XSL Transformation of XML using specified transform file
        """
        xslt = self.load_xml(transform_file)
        transform = etree.XSLT(xslt)
        transformed_xml = transform(self.xml)
        return etree.tostring(transformed_xml, pretty_print=True)

    def remove_attribute(self, node,attr):
        """Removes a particular attribute fron the XML"""

        node = self.get_node(node)

        try:
           del node.attrib[attr]
        except KeyError:
           pass

class NodeDoesNotExist(ValueError):
    pass


class MultipleNodesReturned(ValueError):
    pass


class XPathEvalError(etree.XPathEvalError):
    def __init__(self, orig_exc, xpath):
        self.message = orig_exc.message
        self.xpath = xpath
    def __str__(self):
        return '%s, xpath: %s' % (self.message, self.xpath)