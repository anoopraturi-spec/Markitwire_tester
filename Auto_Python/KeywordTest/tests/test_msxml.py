import unittest
import core.msxml
from markitwire import mw_xml
from core import utils

class MSXMLTest(unittest.TestCase):
    def setUp(self):
        self.base_path = r'N:\Perforce\testing\MarkitWire_QTP'
        self.test_files = utils.path_join(self.base_path, 'Auto_Python', 'KeywordTest', 'tests', 'Files',
                                    'test_swxml')
        self.p4_xsd_files_path = r'X:\perforce\dev122patch\api\files'


    def test_parse(self):
        xml = """<node>
                   <node1>hello</node1>
                 </node>"""

        xml = core.msxml.XML(xml)

        self.assertEqual(xml.get_value('//node1'), 'hello')

        xml2 = core.msxml.XML(xml.xml)

        self.assertEqual(xml2.get_value('//node1'), 'hello')

    def test_get_value(self):
        xml = """<node>
                   <node1>hello</node1>
                 </node>"""

        xml = core.msxml.XML(xml)

        self.assertEqual(xml.get_value('//node1'), 'hello')

    def test_get_value_default(self):
        xml = """<node>
                   <node1>hello</node1>
                 </node>"""

        xml = core.msxml.XML(xml)

        self.assertEqual(xml.get_value('//node99', 'ZZZ'), 'ZZZ')

    def test_get_value_from_file(self):
        xml = core.msxml.XML('test_xml.xml')

        self.assertEqual(xml.get_value('//node1'), 'hello_from_a_file')

    def test_set_value(self):
        xml = """<node>
                   <node1>hello</node1>
                 </node>"""

        xml = core.msxml.XML(xml)

        self.assertEqual(xml.get_value('//node1'), 'hello')

        xml.set_value('//node1', 'hello2')

        self.assertEqual(xml.get_value('//node1'), 'hello2')

    def test_get_values(self):
        xml = """<node>
                   <node1>value1</node1>
                   <node1>value2</node1>
                 </node>"""

        xml = core.msxml.XML(xml)

        self.assertEqual(xml.get_values('//node1'), ['value1', 'value2'])

    def test_set_values(self):
        xml = """<node>
                   <node1>value1</node1>
                   <node1>value2</node1>
                 </node>"""

        xml = core.msxml.XML(xml)

        self.assertEqual(xml.get_values('//node1'), ['value1', 'value2'])

        xml.set_values('//node1', 'value3')

        self.assertEqual(xml.get_values('//node1'), ['value3', 'value3'])

    def test_get_attribute(self):
        xml = """<node>
                   <node1 id='my attribute'>hello</node1>
                 </node>"""

        xml = core.msxml.XML(xml)

        self.assertEqual(xml.get_attribute('//node1', 'id'), 'my attribute')
        self.assertEqual(xml.get_value('//node1/@id'), 'my attribute')

    def test_set_new_attribute(self):
        xml = """<node>
                   <node1>hello</node1>
                 </node>"""

        xml = core.msxml.XML(xml)

        xml.set_attribute('//node1', 'id', 'my attribute')

        self.assertEqual(xml.get_attribute('//node1', 'id'), 'my attribute')

    def test_set_existing_attribute(self):
        xml = """<node>
                   <node1 id='my attribute'>hello</node1>
                 </node>"""

        xml = core.msxml.XML(xml)

        self.assertEqual(xml.get_attribute('//node1', 'id'), 'my attribute')

        xml.set_attribute('//node1', 'id', 'my attribute2')

        self.assertEqual(xml.get_attribute('//node1', 'id'), 'my attribute2')

    def test_get_node(self):
        xml = """<node>
                   <node1>hello</node1>
                 </node>"""

        xml = core.msxml.XML(xml)

        text = xml.get_node('//node1').text

        self.assertEqual(text, 'hello')

    def test_get_node_not_exists(self):
        xml = """<node>
                   <node1>hello</node1>
                 </node>"""

        xml = core.msxml.XML(xml)

        with self.assertRaisesRegexp(core.msxml.NodeDoesNotExist, 'xpath //node2 returned no node'):
            xml.get_node('//node2')

    def test_multiple_nodes_returned(self):
        xml = """<node>
                   <node1>hello</node1>
                   <node1>hello</node1>
                 </node>"""

        xml = core.msxml.XML(xml)

        with self.assertRaisesRegexp(core.msxml.MultipleNodesReturned, 'xpath //node1 returned 2 nodes'):
            xml.get_node('//node1')

    def test_xpath_eval_error(self):
        xml = """<node>
                   <node1>hello</node1>
                 </node>"""

        xml = core.msxml.XML(xml)

        with self.assertRaisesRegexp(core.msxml.XPathEvalError, 'Invalid expression, xpath: //node\['):
            xml.get_node('//node[')

        with self.assertRaisesRegexp(core.msxml.XPathEvalError, 'Invalid expression, xpath: //node\['):
            xml.get_nodes('//node[')

    def test_get_nodes(self):
        xml = """<node>
                   <node1>hello</node1>
                   <node1>world</node1>
                 </node>"""

        xml = core.msxml.XML(xml)

        nodes = xml.get_nodes('//node1')

        self.assertEqual(nodes[0].text, 'hello')
        self.assertEqual(nodes[1].text, 'world')

    def test_has_nodes(self):
        xml = """<node>
                   <node1>hello</node1>
                 </node>"""

        xml = core.msxml.XML(xml)

        self.assertTrue(xml.has_node('//node1'))
        self.assertFalse(xml.has_node('//node2'))

    def test_check_xml(self):
        xml = """<node>
                   <node1>value1</node1>
                   <node2>value2</node2>
                 </node>"""

        xml = core.msxml.XML(xml)

        xml.check_xml('//node1==value1;//node2==value2;//node3==<<XPATH_NOT_FOUND>>')

    def test_check_incorrect_xml(self):
        xml = """<node>
                   <node1>value1</node1>
                 </node>"""

        xml = core.msxml.XML(xml)

        with self.assertRaisesRegexp(Exception, 'Check //node1 Expected: value2 Actual: value1'):
            xml.check_xml('//node1==value2')

    def test_remove_node(self):
        xml = """<node>
                   <node1>value1</node1>
                   <node2>value1</node2>
                 </node>"""

        xml = core.msxml.XML(xml)

        self.assertTrue(xml.has_node('//node1'))
        self.assertTrue(xml.has_node('//node2'))

        xml.remove_node('//node2')

        self.assertTrue(xml.has_node('//node1'))
        self.assertFalse(xml.has_node('//node2'))

    def test_remove_several_nodes(self):
        xml = """<node>
                   <node1>value1</node1>
                   <node2>value1</node2>
                   <node2>value1</node2>
                   <node2>value1</node2>
                 </node>"""

        xml = core.msxml.XML(xml)

        self.assertTrue(xml.has_node('//node1'))
        self.assertTrue(xml.has_node('//node2'))

        xml.remove_node('//node2')

        self.assertTrue(xml.has_node('//node1'))
        self.assertFalse(xml.has_node('//node2'))

    def test_import_fragment_under(self):
        xml = """<node>
                 </node>"""

        xml = core.msxml.XML(xml)

        xml.import_fragment_under('//node', '<node1>value1</node1>')

        self.assertEqual(xml.get_value('//node/node1'), 'value1')

    def test_import_fragment_before(self):
        xml = """<node>
                 <node1>value2</node1>
                 </node>"""

        xml = core.msxml.XML(xml)

        xml.import_fragment_before('//node/node1', '<node1>value1</node1>')

        self.assertEqual(xml.get_values('//node/node1'), ['value1', 'value2'])

    def test_import_fragment_after(self):
        xml = """<node>
                 <node1>value1</node1>
                 </node>"""

        xml = core.msxml.XML(xml)

        xml.import_fragment_after('//node/node1', '<node1>value2</node1>')

        self.assertEqual(xml.get_values('//node/node1'), ['value1', 'value2'])

    def test_xml_replace(self):
        xml = """<node>
                 <node1>value1</node1>
                 </node>"""

        xml = core.msxml.XML(xml)

        xml.xml_replace('<node1>value1</node1>', '<node2>value2</node2>')

        self.assertEqual(xml.get_value('//node/node2'), 'value2')

    def test_add_node(self):
        xml = core.msxml.XML("<node></node>")

        self.assertFalse(xml.has_node('//node1'))
        self.assertFalse(xml.has_node('//node1'))

        xml.add_node('//node', 'node1')

        self.assertTrue(xml.has_node('//node1'))
        self.assertFalse(xml.has_node('//node2'))

        xml.add_node('//node', 'node2')

        self.assertTrue(xml.has_node('//node1'))
        self.assertTrue(xml.has_node('//node2'))

    def test_add_parent_node_and_value(self):
        xml = core.msxml.XML("<node></node>")

        xml.add_parent_node_and_value('//node', 'node1', 'node2', 'value1')

        self.assertEqual(xml.get_value('//node/node1/node2'), 'value1')

    def test_modify_create_node(self):
        xml = core.msxml.XML("<node></node>")

        xml.modify('CreateNode,//node,node1,value1')

        self.assertEqual(xml.get_value('//node/node1'), 'value1')

    def test_modify_create_node_namespace(self):
        xml = core.msxml.XML('<node xmlns="http://testuri.com"></node>', {'ns1': 'http://testuri.com'})

        xml.modify('CreateNode,//node,node1,value1', 'ns1')

        self.assertEqual(xml.get_value('//ns1:node/ns1:node1'), 'value1')

    def test_modify_set_node(self):
        xml = core.msxml.XML("<node><node1>value1</node1></node>")

        xml.modify('SetNode,//node/node1,value2')

        self.assertEqual(xml.get_value('//node/node1'), 'value2')

    def test_modify_set_node_without_action(self):
        xml = core.msxml.XML("<node><node1>value1</node1></node>")

        exception_text = 'modification did not specify an action: //node/node1,value2'

        with self.assertRaisesRegexp(Exception, exception_text):
            xml.modify('//node/node1,value2')

    def test_modify_remove_node(self):
        xml = """<node>
                   <node1>value1</node1>
                   <node2>value1</node2>
                 </node>"""

        xml = core.msxml.XML(xml)

        self.assertTrue(xml.has_node('//node1'))
        self.assertTrue(xml.has_node('//node2'))

        xml.modify('RemoveNode,//node2')

        self.assertTrue(xml.has_node('//node1'))
        self.assertFalse(xml.has_node('//node2'))

    def test_modify_set_attribute(self):
        xml = """<node>
                   <node1>value1</node1>
                 </node>"""

        xml = core.msxml.XML(xml)

        xml.modify('SetAttribute,//node1,id,my attribute')

        self.assertEqual(xml.get_attribute('//node1', 'id'), 'my attribute')

    def test_modify_import_fragment_under(self):
        xml = core.msxml.XML('<node></node>')

        xml.modify('InsertFragmentUnder,//node,<node1>value1</node1>')

        self.assertEqual(xml.get_value('//node/node1'), 'value1')

    def test_get_value_namespace(self):
        xml = """<node xmlns="http://myuri.com">
                   <node1>hello</node1>
                 </node>"""

        xml = core.msxml.XML(xml, {'ns1': 'http://myuri.com'})

        with self.assertRaisesRegexp(core.msxml.NodeDoesNotExist, 'xpath //node1 returned no node'):
            xml.get_node('//node1')

        self.assertEqual(xml.get_value('//ns1:node1'), 'hello')

    def test_get_values_namespace(self):
        xml = """<node xmlns="http://myuri.com">
                   <node1>hello1</node1>
                   <node1>hello2</node1>
                   <node1>hello3</node1>
                 </node>"""

        xml = core.msxml.XML(xml, {'ns1': 'http://myuri.com'})

        self.assertEqual(xml.get_values('//ns1:node1'), ['hello1', 'hello2', 'hello3'])

    def test_get_value_namespace_prefix(self):
        xml = """<node xmlns:ns1="http://myuri.com">
                   <ns1:node1>hello</ns1:node1>
                 </node>"""

        xml = core.msxml.XML(xml, {'ns1': 'http://myuri.com'})

        with self.assertRaisesRegexp(core.msxml.NodeDoesNotExist, 'xpath //node1 returned no node'):
            xml.get_node('//node1')

        self.assertEqual(xml.get_value('//ns1:node1'), 'hello')

    def test_get_value_add_namespace_to_xpath(self):
        xml = """<node xmlns="http://myuri.com">
                   <node1>hello</node1>
                 </node>"""

        xml = core.msxml.XML(xml, {'ns1': 'http://myuri.com'})

        xpath = xml.add_namespace_to_xpath('node1', 'ns1')

        self.assertEqual(xml.get_value(xpath), 'hello')

    def test_get_value_two_namespaces(self):
        xml = """<node xmlns="http://myuri1.com">
                   <node1>hello</node1>
                   <node2 xmlns="http://myuri2.com">
                     <node3>hello2</node3>
                   </node2>
                 </node>"""

        xml = core.msxml.XML(xml, {'ns1': 'http://myuri1.com',
                                   'ns2': 'http://myuri2.com'})

        with self.assertRaisesRegexp(core.msxml.NodeDoesNotExist, 'xpath //ns1:node3 returned no node'):
            xml.get_node('//ns1:node3')

        self.assertEqual(xml.get_value('//ns1:node/ns2:node2/ns2:node3'), 'hello2')
        self.assertEqual(xml.get_value('//ns2:node3'), 'hello2')

    def test_add_node_with_namespace(self):
        xml = """<node xmlns="http://myuri.com">
                   <node1>hello</node1>
                 </node>"""

        xml = core.msxml.XML(xml, {'ns1': 'http://myuri.com'})

        xml.add_node('//ns1:node', 'ns1:node2')

        xml.set_value('//ns1:node/ns1:node2', 'hello2')

        self.assertEqual(xml.get_value('//ns1:node/ns1:node2'), 'hello2')

    def test_add_parent_node_and_value_with_namespace(self):
        xml = """<node xmlns="http://myuri.com">
                   <node1>hello</node1>
                 </node>"""

        xml = core.msxml.XML(xml, {'ns1': 'http://myuri.com'})

        xml.add_parent_node_and_value('//ns1:node', 'ns1:node2', 'ns1:node3', 'hello2')

        self.assertEqual(xml.get_value('//ns1:node/ns1:node2/ns1:node3'), 'hello2')

    def test_rename_node(self):
        xml = """<node xmlns="http://myuri.com">
                   <node1>hello</node1>
                 </node>"""

        xml = core.msxml.XML(xml, {'ns1': 'http://myuri.com'})
        xml.rename_node('//ns1:node1', 'node2')
        self.assertEqual(xml.get_value('//ns1:node/ns1:node2'), 'hello')

    def test_check_xml_values_all_matches(self):
        xml = """<Books>
                   <bookname>Book1</bookname>
                   <bookname>Book2</bookname>
                   <bookname>Book3</bookname>
                 </Books>"""

        xml = core.msxml.XML(xml)

        xml.check_xml_values('//bookname', 'Book1;Book2;Book3')

    def test_check_xml_values_mismatch(self):
        xml = """<Books>
                   <bookname>Book1</bookname>
                   <bookname>Book2</bookname>
                   <bookname>Book3</bookname>
                 </Books>"""

        xml = core.msxml.XML(xml)

        error_msg = "These items were missing from the first list. \['Book4'\]"

        with self.assertRaisesRegexp(Exception, error_msg):
            xml.check_xml_values('//bookname', 'Book1;Book2;Book4')

    def test_check_xml_values_skip_extra_values(self):
        xml = """<Books>
                   <bookname>Book1</bookname>
                   <bookname>Book2</bookname>
                   <bookname>Book3</bookname>
                   <bookname>Book4</bookname>
                 </Books>"""

        xml = core.msxml.XML(xml)

        xml.check_xml_values('//bookname', 'Book1;Book2;Book3')

    def test_check_xml_values_extra_values(self):
        xml = """<Books>
                   <bookname>Book1</bookname>
                   <bookname>Book2</bookname>
                   <bookname>Book3</bookname>
                   <bookname>Book4</bookname>
                 </Books>"""

        xml = core.msxml.XML(xml)

        error_msg = "Expected Values not equal to Actual Values"

        with self.assertRaisesRegexp(Exception, error_msg):
            xml.check_xml_values('//bookname', 'Book1;Book2;Book3', 'True')

    def test_check_xml_values_duplicate_extra_values(self):
        xml = """<Books>
                   <bookname>Book1</bookname>
                   <bookname>Book2</bookname>
                   <bookname>Book2</bookname>
                   <bookname>Book2</bookname>
                   <bookname>Book3</bookname>
                   <bookname>Book4</bookname>
                 </Books>"""

        xml = core.msxml.XML(xml)

        error_msg = "Expected Values not equal to Actual Values"

        with self.assertRaisesRegexp(Exception, error_msg):
            xml.check_xml_values('//bookname', 'Book1;Book2;Book3;Book4', 'True')

    def test_validate_swml_pos(self):


        swxml = utils.path_join(self.test_files, 'test_swml.xml')
        sw_xml = mw_xml.SWXML(swxml)
        xsd = sw_xml.get_xsd_file()

        xsd_file = utils.path_join(self.p4_xsd_files_path, xsd)
        sw_xml.validate_against_schema(xsd_file)

    def test_validate_swml_neg(self):

        swxml = utils.path_join(self.test_files, 'test_swml_neg.xml')
        sw_xml = mw_xml.SWXML(swxml)
        xsd = sw_xml.get_xsd_file()

        xsd_file = utils.path_join(self.p4_xsd_files_path, xsd)

        with self.assertRaisesRegexp(Exception, 'This element is not expected'):
            sw_xml.validate_against_schema(xsd_file)


if __name__ == '__main__':
    unittest.main()