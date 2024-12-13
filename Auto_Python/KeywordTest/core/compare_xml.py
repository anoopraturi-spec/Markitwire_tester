from lxml import etree
import os
import utils
from core.logs import Logger, logged


class CompareXML(object):
    """ A class for comparing two xml documents. """

    @logged()
    def __init__(self, xml_one, xml_two, xpath_exceptions=None):
        self.log = Logger.get_logger()
        self.log.info('xml_one: {s}'.format(s=xml_one))
        self.log.info('xml_two: {s}'.format(s=xml_two))

        if xpath_exceptions:
            self.xpath_exceptions = utils.read_file_into_list(xpath_exceptions)
        else:
            self.xpath_exceptions = []

        self.xpath1 = '/'
        self.xpath2 = '/'

        xml_one_root = self._get_xml_root(xml_one)
        xml_two_root = self._get_xml_root(xml_two)

        self.compare(xml_one_root, xml_two_root)

    @staticmethod
    def _get_xml_root(xml):
        """ Load xml from file or string called xml. """

        if os.path.isfile(xml):
            tree = etree.parse(xml)
            return tree.getroot()
        else:
            return etree.fromstring(xml)

    @staticmethod
    def _add_node_to_xpath(xpath, element):
        return '{x}/{e}'.format(x=xpath, e=element.xpath('local-name()'))

    @staticmethod
    def _delete_node_from_xpath(xpath):
        return '/'.join(xpath.split('/')[:-1])

    def compare(self, root_one, root_two):
        """ Compare the two xml element trees. """

        self.traverse_elements(root_one, root_two)

    @staticmethod
    def compare_text(text_one, text_two):
        """ Compare the text values. """

        if not text_one and not text_two:
            return True
        if text_one == '*' or text_two == '*':
            return True
        return (text_one or '').strip() == (text_two or '').strip()

    def traverse_elements(self, element_one, element_two):
        """ Traverse the elements. """

        self.xpath1 = self._add_node_to_xpath(self.xpath1, element_one)
        self.xpath2 = self._add_node_to_xpath(self.xpath2, element_two)

        if self.xpath1 in self.xpath_exceptions or self.xpath2 in self.xpath_exceptions:
            compare = False
        else:
            compare = True

        children_one = element_one.getchildren()
        children_two = element_two.getchildren()

        if compare:
            self._compare_elements(element_one, element_two, children_one, children_two)

        for child_one, child_two in zip(children_one, children_two):
            self.traverse_elements(child_one, child_two)

        self.xpath1 = self._delete_node_from_xpath(self.xpath1)
        self.xpath2 = self._delete_node_from_xpath(self.xpath2)

    def _compare_elements(self, element_one, element_two, children_one, children_two):
        """ Compare the elements and their children. """

        self._compare_tag_names(element_one, element_two)
        self._compare_element_text(element_one, element_two)
        self._compare_attributes(element_one, element_two)
        self._compare_attributes_exist(element_one, element_two, 'xml_one', 'xml_two')
        self._compare_attributes_exist(element_two, element_one, 'xml_two', 'xml_one')
        self._compare_children(children_one, children_two)

    def _compare_tag_names(self, element_one, element_two):
        """ Check both elements have the same tag name. """

        text = 'The node at {x1} in xml_one has a different name at the same location in xml_two'.format(x1=self.xpath1,
                                                                                                         x2=self.xpath2)
        utils.assertEqual(element_one.tag, element_two.tag, text)

    def _compare_element_text(self, element_one, element_two):
        """ Check both elements have the same text. """

        e1 = element_one.text
        e2 = element_two.text
        if not self.compare_text(e1, e2):
            utils.assertEqual(self.xpath1, self.xpath2, 'Xpaths are not the same and cannot be compared')

            text = "The value at {x} in xml_one is not the same as at {x} in xml_two.".format(x=self.xpath1)

            raise utils.AutoAssertionError(e1, e2, text)

    def _compare_attributes(self, element_one, element_two):
        """ Check all attributes in element one match the attributes in element two. """

        for name, value in element_one.attrib.items():
            value2 = element_two.attrib.get(name)

            if value2:
                text = ("In xml_one the attribute {x1}/@{n} has the value '{v1}' "
                        "but in xml_two it has the value '{v2}'").format(x1=self.xpath1,
                                                                         n=name,
                                                                         v1=value,
                                                                         x2=self.xpath2,
                                                                         v2=value2)
            else:
                text = ("The attribute {x}/@{n} with the value '{v}' "
                        "was found in xml_one but not found in xml_two.".format(x=self.xpath2,
                                                                                v=value,
                                                                                n=name))

            utils.assertEqual(value, value2, text)

    def _compare_attributes_exist(self, element_a, element_b, a, b):
        """ Check element b contains all the attributes in element_a. """

        text = 'The attributes at {x} in {a} was not the same as those at {x} in {b}.'.format(x=self.xpath1,
                                                                                              a=a,
                                                                                              b=b)
        utils.assertAllInList(element_a.attrib.keys(), element_b.attrib.keys(), text)

    def _compare_children(self, children_one, children_two):
        """ Check the length of children_one is the same as the length of children_two. """

        children_one_names = [x.xpath('local-name()') for x in children_one]

        children_two_names = [x.xpath('local-name()') for x in children_two]

        text = 'The children at {x1} in xml_one are not the same as those as {x2} in xml_two'.format(x1=self.xpath1,
                                                                                                     x2=self.xpath2)

        utils.assertEqual(children_one_names, children_two_names, text)
