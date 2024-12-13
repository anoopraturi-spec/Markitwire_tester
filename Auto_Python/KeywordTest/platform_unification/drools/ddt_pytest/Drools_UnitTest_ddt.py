__author__ = 'joshua.john'

from read_check_rules import RulesSheet
from KIE_server import DroolsEngine
from ddt import ddt, data
import unittest

#def Read_rules_data(case=None):

#    rules_data = rules.read_rules_data()

#    if case is not None:
#        for row in rules_data:
#            if row.__name__ == case:
#                return row

#    return rules_data

@ddt
class Rulestestcase(unittest.TestCase):


    rules = RulesSheet('C:\\temp\\otc_pb_workflow.xls')

    @classmethod
    def setUpClass(cls):
        cls.drools = DroolsEngine()

    @data(*rules.rules_data)
    def test_process_each_rule(self, rule):
        """DDT is achieved by the decorator data
         pass the list of objects as a argument to the data() decorator and it wil process each object"""

        #TODO - code need to be modified to check only for the specific row see below comment one.
        #@data(Read_rules_data('test_DK New Trade_row_number_27_case')) #specify the rule case name and it will read & run only those

        print "processing -------------------" + rule.__name__

        input_xml = rule.build_input_xml()

        #TODO - construct the url dynamically by getting the container name so that the code would work for any rulessheet
        #TODO - Where to get the continater name ? - One solution would be to get from the spread sheet, spoke to Alex ,
        #TODO  -.. Ruleset column will be changed to container name

        response = self.drools.fire_rule(data=input_xml, url='/otcpbflow')

        actual_output_xml = response.text

        actual_output_xml = self.drools.format_response_text(actual_output_xml)

        rule.verify_output_xml(actual_output_xml)

