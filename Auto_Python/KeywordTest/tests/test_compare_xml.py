from core.compare_xml import CompareXML
import unittest
import os
import re
import core.utils


class MSXMLTest(unittest.TestCase):
    def setUp(self):
        self.base_path = os.path.join('N:\\Perforce', 'testing', 'MarkitWire_QTP', 'Auto_Python', 'KeywordTest',
                                      'tests', 'Files', 'test_compare_xml')

    def test_match(self):
        CompareXML(os.path.join(self.base_path, 'test_compare_xml.xml'),
                   os.path.join(self.base_path, 'test_compare_xml_match.xml'))

    def test_text_match(self):
        xml = """<node>
                   <node1 id="attribute 1">value1</node1>
                   <node2 id="attribute 2">value2</node2>
                   <node3 id="attribute 3">*</node3>
                   <node4 id="attribute 4">aaa</node4>
                   <node5 id="attribute 5">*</node5>
                   <node6 id="attribute 6"></node6>
                 </node>"""

        CompareXML(os.path.join(self.base_path, 'test_compare_xml.xml'), xml)

    def test_mismatch_attribute_value(self):
        text = re.escape("Assertion failed: attribute 1 and attribute 2 - "
                         "In xml_one the attribute //node/node1/@id has the value 'attribute 1' "
                         "but in xml_two it has the value 'attribute 2'")

        with self.assertRaisesRegexp(core.utils.AutoAssertionError, text):
            CompareXML(os.path.join(self.base_path, 'test_compare_xml.xml'),
                       os.path.join(self.base_path, 'test_compare_xml_mismatch_attribute_value.xml'))

    def test_mismatch_child_missing(self):
        text = ("Assertion failed: ['node1', 'node2', 'node3', 'node4', 'node5', 'node6'] and "
                "['node1', 'node2', 'node3', 'node4', 'node5'] - "
                "The children at //node in xml_one are not the same as those as //node in xml_two")

        text = re.escape(text)

        with self.assertRaisesRegexp(core.utils.AutoAssertionError, text):
            CompareXML(os.path.join(self.base_path, 'test_compare_xml.xml'),
                   os.path.join(self.base_path, 'test_compare_xml_mismatch_child_missing.xml'))

    def test_mismatch_child_new(self):
        text = ("Assertion failed: ['node1', 'node2', 'node3', 'node4', 'node5', 'node6'] and "
                "['node1', 'node2', 'node3', 'node4', 'node5', 'node6', 'node7'] - "
                "The children at //node in xml_one are not the same as those as //node in xml_two")
        text = re.escape(text)

        with self.assertRaisesRegexp(core.utils.AutoAssertionError, text):
            CompareXML(os.path.join(self.base_path, 'test_compare_xml.xml'),
                                    os.path.join(self.base_path, 'test_compare_xml_mismatch_child_new.xml'))

    def test_mismatch_new_attribute(self):
        text = re.escape("Assertion failed: ['id'] and ['id', 'id2'] - The attributes at //node/node1 in xml_two "
                         "was not the same as those at //node/node1 in xml_one.. ['id2']")

        with self.assertRaisesRegexp(core.utils.AutoAssertionError, text):
            CompareXML(os.path.join(self.base_path, 'test_compare_xml.xml'),
                       os.path.join(self.base_path, 'test_compare_xml_mismatch_new_attribute.xml'))

    def test_mismatch_node_value(self):
        text = re.escape("Assertion failed: value2 and value3 - "
                         "The value at //node/node2 in xml_one is not the same as at //node/node2 in xml_two.")

        with self.assertRaisesRegexp(core.utils.AutoAssertionError, text):
            CompareXML(os.path.join(self.base_path, 'test_compare_xml.xml'),
                       os.path.join(self.base_path, 'test_compare_xml_mismatch_node_value.xml'))

    def test_mismatch_element_tag(self):
        text = ("Assertion failed: ['node1', 'node2', 'node3', 'node4', 'node5', 'node6'] and "
                "['node1', 'node2', 'node3', 'node5', 'node5', 'node6'] - "
                "The children at //node in xml_one are not the same as those as //node in xml_two")

        text = re.escape(text)

        with self.assertRaisesRegexp(core.utils.AutoAssertionError, text):
            CompareXML(os.path.join(self.base_path, 'test_compare_xml.xml'),
                       os.path.join(self.base_path, 'test_compare_xml_mismatch_element_tag.xml'))

    def test_mismatch_missing_attribute(self):
        text = ("Assertion failed: attribute 5 - The attribute //node/node5/@id with the value 'attribute 5' "
                "was found in xml_one but not found in xml_two.")
        text = re.escape(text)

        with self.assertRaisesRegexp(core.utils.AutoAssertionError, text):
            CompareXML(os.path.join(self.base_path, 'test_compare_xml.xml'),
                       os.path.join(self.base_path, 'test_compare_xml_mismatch_missing_attribute.xml'))

    def test_mismatch_node_value_exception(self):
        CompareXML(os.path.join(self.base_path, 'test_compare_xml.xml'),
                   os.path.join(self.base_path, 'test_compare_xml_mismatch_node_value.xml'),
                   os.path.join(self.base_path, 'test_compare_xml_exception_node_value.txt'))

    def test_mismatch_attribute_value_exception(self):
        CompareXML(os.path.join(self.base_path, 'test_compare_xml.xml'),
                   os.path.join(self.base_path, 'test_compare_xml_mismatch_attribute_value.xml'),
                   os.path.join(self.base_path, 'test_compare_xml_exception_attribute_value.txt'))

    def test_mismatch_reporting_xml(self):
        text = ("Assertion failed: ['header', 'isCorrection', 'onBehalfOf', 'asOfDate', 'asOfTime', "
                "'originatingEvent', 'trade', 'tradingEvent', 'party', 'party', 'party', "
                "'party', 'party'] and ['header', 'isCorrection', 'onBehalfOf', 'asOfDate', "
                "'asOfTime', 'originatingEvent', 'trade', 'tradingEvent', 'party', 'party', "
                "'party', 'party', 'party', 'party'] - The children at //nonpublicExecutionReport in "
                "xml_one are not the same as those as //nonpublicExecutionReport in xml_two")

        text = re.escape(text)

        with self.assertRaisesRegexp(core.utils.AutoAssertionError, text):
            CompareXML(os.path.join(self.base_path, 'test_compare_reporting_xml_1.xml'),
                       os.path.join(self.base_path, 'test_compare_reporting_xml_2.xml'))

if __name__ == '__main__':
    unittest.main()