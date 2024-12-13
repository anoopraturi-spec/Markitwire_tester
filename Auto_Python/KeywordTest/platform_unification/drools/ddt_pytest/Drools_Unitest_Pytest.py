__author__ = 'joshua.john'

from read_check_rules import RulesSheet
from KIE_server import DroolsEngine
import pytest


class TestRules(object):

    rules = RulesSheet('C:\\temp\\otc_pb_workflow.xls')

    @pytest.mark.parametrize("rule", rules.rules_data, ids=lambda rule: rule.__name__)
    def test_process_each_rule(self, rule):
        """ ddt is achieved by parametrize decorator
        rule        -item which is parametrized. i.e a class object of Rulesxml
        rules_data  -List of Rulesxml class objects.
        ids         -extract the test name associated with each object and name it as the current test name"""

        drools = DroolsEngine()

        print "processing -------------------" + rule.__name__

        input_xml = rule.build_input_xml()

        #TODO - construct the url dynamically by getting the container name so that the code would work for any rulessheet
        #TODO - Where to get the continater name ? - One solution would be to get from the spread sheet, spoke to Alex ,
        #TODO  -.. Ruleset column will be changed to container name

        response = drools.fire_rule(data=input_xml, url='/otcpbflow')

        actual_output_xml = response.text

        actual_output_xml = drools.format_response_text(actual_output_xml)

        rule.verify_output_xml(actual_output_xml)
