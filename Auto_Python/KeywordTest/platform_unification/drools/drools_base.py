__author__ = 'joshua.john'

from core.logs import Logger
from read_rules_from_excel import RulesSheet
from kie_server import DroolsEngine
from core import utils
from core import msxml

class Drools_Base(object):
    def __init__(self, host):
        self.logger = Logger()
        self.log = self.logger.get_logger()
        self.drools = DroolsEngine(host)

    def read_rules_data(self, rules_sheet, row_index=None):
        """Read all rules from the given spread sheet and return as list of class ,
        where each item in a list is a a row.

        You can also return only the specific row by providing the value in row_index
        """

        rules = RulesSheet(rules_sheet)

        rules_data = rules.rules_data

        assert row_index != 0, "Please provide valid Row index i.e >0"

        if row_index:
            test_name = "test_{i}".format(i=row_index)
            result = [r for r in rules_data if r.__name__ == test_name][0]
            assert result is not None, "Given test name{t} is not found".format(t=test_name)
            return result
        return rules_data

    def execute_rule_in_rule_engine(self, rule, url):
        """ Execute rule in drools engine using REST API and verify the response "Conditions" """

        self.log.info('Processing Rule ---{l}'.format(l=str(rule.excel_row)))

        input_xml = self.build_input_xml(rule.tags, rule.conditions)

        response = self.drools.fire_rule(data=input_xml, url=url)

        actual_output_xml = response.text

        actual_output_xml = self.drools.format_response_text(actual_output_xml)

        self.verify_output_xml(actual_output_xml, rule.tags, rule.actions)


    def build_input_xml(self, tags, conditions):
        """ Build input xml i.e request payload for each conditions """

        xml_elements = ["<{element}>{element_value}</{element}>".
                        format(element=tags[x], element_value=conditions[x]) for x in conditions]

        insert_tag = "\n".join(xml_elements)

        input_xml = """
        <batch-execution>
            <insert out-identifier="myWorkflow" return-object="true" entry-point="DEFAULT">
                <com.markit.processing.mcp.commonutils.kie.model.Workflow>
                    <workflowID>0</workflowID>
                    <createtiontime>1453997529192</createtiontime>
                    {insert_tag}
                    <workflowTradeVersion>0</workflowTradeVersion>
                    <additionalProperties/>
                </com.markit.processing.mcp.commonutils.kie.model.Workflow>
            </insert>
            <fire-all-rules/>
        </batch-execution>""".format(insert_tag=insert_tag)

        return input_xml

    def verify_output_xml(self, output_xml, tags, actions):
        """ Check each action elements and it's values in response XML """

        assert "CDATA" in output_xml, "XML doesn't contains CDATA,Please check KIE server response"

        response_xml = utils.get_field_using_re(output_xml, "CDATA\[([^]]+)\]")

        xml = msxml.XML(response_xml)

        for x in actions:

            expected = actions[x]
            xml_tag = tags[x]
            if expected != '':
                xpath = "//{element}".format(element=xml_tag)
                xml.get_node(xpath)
                actual = xml.get_value(xpath)
                self.log.info("Field - {a}".format(a=x))

                assert expected == actual,  u"{e} != {a}  '\u2716' - Comparison fails".format(e=expected, a=actual)

                self.log.info(u"{e}={a}  '\u2713' - Comparison Pass".format(e=expected, a=actual))


