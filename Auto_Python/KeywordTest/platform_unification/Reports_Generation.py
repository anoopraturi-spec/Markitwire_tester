__author__ = 'vaibhav.sagar'

#Example usage form cmd line :
#C:\>Python C:\Perforce\testing\MarkitWire_QTP\Auto_Python\KeywordTest\nose_extra\nose_testrunner.py
# C:\Perforce\testing\MarkitWire_QTP\Auto_Python\KeywordTest\tests\test_examples.py
# -a component=Verification -collect-only --with-attribute-coverage-report
# --report-type=TraceabilityMatrix --report-html=C:\Temp\TraceabilityMatrix.html


import json
import csv

from collections import defaultdict

Tree = lambda:defaultdict(Tree)

class reports():
    """
    """
    def ReportTypeAndAttributes(self, report_name):
        """
        Dictionary of ReportTypes and their respective attributes
        """
        #ReportName:[Attributes]
        report_details = {
                        'TraceabilityMatrix':['story'],
                        'FunctionalComponentCoverage': ['level','component', 'component_function']
                        }

        return report_name, report_details[report_name]


    def filter_dictionary_attributes_for_traceability(self, src_dict, report_html):
        """
        Constructs a dictionary of all those keys that are necessary to generate a particular report type
        """
        print "Filtering out the source attributes to serve as input for TraceabilityMatrix"

        #src_dict = self.AttributeCoveragePlugin()

        test_dict = Tree()
        report_name, attributes = self.ReportTypeAndAttributes('TraceabilityMatrix')

        # Loop through tests
        # Loop through required attributes
        # If a required attribute exists in Test attributes
        # Keep track of it

        for test_name, test_attrs in src_dict.iteritems():
             for reqd_attrs in attributes:
                 if reqd_attrs in test_attrs:
                     test_dict[test_name][reqd_attrs] = test_attrs[reqd_attrs]

        print test_dict

        if '.html' in report_html:
            response = self._pretty_print_html(report_type=report_name, parameters=test_dict, report_html=report_html)
        elif '.csv' in report_html:
            response = self._pretty_print_csv(report_type=report_name, parameters=test_dict, report_csv=report_html)

        print 'The Traceability Matrix Report is {}'.format(response)


    def filter_dictionary_attributes_for_func_comp_cover(self, src_dict, report_html):
        """
        Constructs a dictionary of all those keys that are necessary to generate a particular report type
        """
        print "Filtering out the source attributes to serve as input for FunctionalComponentCoverage"

        test_dict = Tree()
        report_name, attributes = self.ReportTypeAndAttributes('FunctionalComponentCoverage')

        for test_name, test_attrs in src_dict.iteritems():
            for reqd_attrs in attributes:
                if reqd_attrs in test_attrs:
                    test_dict[test_name][reqd_attrs] = test_attrs[reqd_attrs]

        response = self._pretty_print_html(report_type=report_name, parameters=test_dict, report_html=report_html)

        print 'The Functional Component Coverage Report is {}'.format(response)


    def _pretty_print_html(self, report_type, parameters, report_html):
        """
        Create an html_file whose contents are the parameters passed to this method
        """
        print 'Generating an HTMl report for {g} with the following parameters = {p}'.format(g=report_type,
                                                                                             p=parameters)
        #print report_html

        html_obj = open(report_html, 'wb')

        out_html = "<html> <head> <style>table, th, td {border: 1px solid black;border-collapse: collapse}" \
               "th, td {padding: 5px;text-align: left; background-color: #f1f1c1;} " \
               "</style> </head> <body> <table style='width:100%';>"
        out_html += "<caption><h2>{}</h2></caption>".format(report_type)
        out_html += "<tr><th>TestName</th><th>Attributes</th></tr>"

        for key, value in parameters.iteritems():
            key = json.dumps(key).translate(None, '[]{}:;"')
            value = json.dumps(value).translate(None, '[]{};"')
            out_html += "<tr><td>%s</td><td>%s</td></tr>"%(key, value)
        out_html += "</table></body></html>"
        html_obj.write(out_html)
        html_obj.close()

        print out_html

        return report_html

    def _pretty_print_csv(self, report_type, parameters, report_csv):
        """
        Creates a CSV file for the Traceability Matrix Report
        TO-BE DONE - test if possible to have table headings like  |Testname:   |  MCPD-44   |  MCPD-43   |
                    then put an X or something in the cell if the relevant MCPD is set for that test
        """
        print 'Generating a CSV report for {g} with the following parameters = {p}'.format(g=report_type,
                                                                                           p=parameters)

        #csv_obj = open(report_csv, 'wb')
        write_obj = csv.writer(report_csv, delimiter=' ', quotechar='|')

        for key, value in parameters.iteritems():
            key = json.dumps(key).translate(None, '[]{}:;"')
            value = json.dumps(value).translate(None, '[]{}:;"')
            #write_obj = csv.writer(report_csv, delimiter=' ', quotechar='|')

        return report_csv

    if __name__ == '__main__':
        filter_dictionary_attributes_for_traceability()
        filter_dictionary_attributes_for_func_comp_cover()