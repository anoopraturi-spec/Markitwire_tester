import csv
import jinja2
import json
import os
import pickle
import requests
import urllib2
from bs4 import BeautifulSoup
from collections import defaultdict
from nose.util import tolist
from core.logs import Logger, logged
from core.utils import assertIsNotNone


Tree = lambda:defaultdict(Tree)


class ReportGeneration():
    """
    """
    def __init__(self):
        self.log = Logger().get_logger()

    @logged()
    def get_json_file_urls(self):
        """
        returns list of files with a json extension from the bamboo build artifact url for the supplied build number
        """
        bamboo_url = os.getenv('BAMBOO_SERVER_URL', 'http://10.75.208.30:8085') #ms00989.mserv.local
        build_number = os.getenv('bamboo_buildNumber', None)
        build_plan = os.getenv('bamboo_planKey', None)
        ext = 'json'
        files = []

        assertIsNotNone(build_number, msg='Build Number cannot be None. Failed to get env var bamboo_buildNumber')
        assertIsNotNone(build_plan, msg='Build Plan cannot be None. Failed to get env var bamboo_planKey')

        def get_job_keys():
            job_keys = []
            job_keys_url = bamboo_url + '/artifact/{build_plan}/'.format(build_plan=build_plan)
            self.log.info('Parsing Job Key URL: {}'.format(job_keys_url))
            page = requests.get(job_keys_url).text
            soup = BeautifulSoup(page, 'html.parser')
            for node in soup.find_all('a'):
                if 'Parent Directory' not in node.text:
                    job_keys.append(node.text)
            return job_keys

        for job_key in get_job_keys():
            build_artifacts_url = bamboo_url + \
                              '/artifact/{build_plan}/{job_key}/build-{build_num}/Test-Reports/{build_num}/reports'.format(
                                      build_plan=build_plan,
                                      job_key=job_key,
                                      build_num=build_number)
            self.log.info('Parsing Artifact URL: {}'.format(build_artifacts_url))
            page = requests.get(build_artifacts_url).text
            soup = BeautifulSoup(page, 'html.parser')
            for node in soup.find_all('a'):
                if node.get('href').endswith(ext):
                    files.append(bamboo_url + node.get('href'))
        return files

    @logged()
    def get_attrib_spec_for_report_type(self, report_name):
        """
        Dictionary of ReportTypes and their respective attributes
        """
        #{ReportName:[Attributes]}
        report_details = {
            'TraceabilityMatrix':          ['story'],
            'ComponentCoverage':           ['service_name'],
            'ComponentFunctionCoverage':   ['test_level', 'service_name', 'service_function'],
            'TestCoverage':                ['*'],
            'FunctionalityMatrix':         ['functionality', 'submission', 'transaction_lifecycle', 'validation',
                                            'workflow', 'reports', 'responses', 'downstream_delivery', 'product'],
        }
        return report_name, report_details[report_name]

    @logged()
    def filter_dictionary_attributes_for_report_type(self, src_dict, report_file, report_type):
        """
        Constructs a dictionary of all those keys that are necessary to generate a particular report type
        """
        self.src_dict = src_dict
        self.report_file = report_file
        self.report_type = report_type

        self.parsed_test_attribs = Tree()
        self.report_name, self.attributes = self.get_attrib_spec_for_report_type(report_type)

        for test_name, test_attrs in src_dict.iteritems():
            # if test attrib is in keep list then record it in test_dict
            for reqd_attrs in self.attributes:
                if reqd_attrs in test_attrs:
                    self.parsed_test_attribs[test_name][reqd_attrs] = test_attrs[reqd_attrs]
            if self.attributes == ['*']:
                for attr_ in test_attrs.iteritems():
                    self.parsed_test_attribs[test_name][attr_[0]] = attr_[1]

        if report_type == 'TestCoverage':
            self.parsed_test_attribs = self.extra_conversion(self.parsed_test_attribs)

        self.determine_report_output_type()

    @logged()
    def determine_report_output_type(self):
        if '.json' in self.report_file:
            self._write_json_test_attribs()
        elif '.csv' in self.report_file:
            self.write_to_csv_file(data_dict=self.convert_data(data_dict=self.parsed_test_attribs, labels=self.attributes),
                                   report_csv=self.report_file)
        else:
            print 'Invalid file type. Please try again'

        print '{} Report: {}'.format(self.report_type, self.report_file)

    @logged()
    def _write_json_test_attribs(self):
        json_content = json.dumps(self.src_dict)
        with open(self.report_file, 'wb') as output_file:
            json.dump(json_content, output_file)

    @logged()
    def get_labels(self, data_dict, label):
        """
        Get all the values for a particular label from dictionary
        """
        label_values = []
        for test_ in data_dict.iteritems():
            labels = tolist(test_[1][label])
            for label_ in labels:
                label_values.append(label_)
        return label_values

    @logged()
    def convert_data(self, data_dict, labels):
        """
        """
        labels = labels if isinstance(labels, list) else [labels]
        converted = []
        for test_ in data_dict.iteritems():
            one_row = dict()
            one_row['Test Identifier'] = test_[0]
            for single_label in labels:
                for label_ in self.get_labels(data_dict, single_label):
                    one_row[label_] = ''
                    for tick_ in test_[1][single_label]:
                        if tick_ == label_:
                            one_row[label_] = 'X'
            converted.append(one_row)
        return converted

    @logged()
    def write_to_csv_file(self, data_dict, report_csv):
        """
        Writes the formatted dictionary to a csv file
        """
        keys = data_dict[0].keys()
        keys.insert(0, keys.pop(keys.index('Test Identifier'))) # Re-order keys so Test Identifier is first
        with open(report_csv, 'wb') as f:
            w = csv.DictWriter(f, keys)
            w.writeheader()
            w.writerows(data_dict)

        return report_csv

    @logged()
    def extra_conversion(self, data_dict):
        """
        Extra conversions of data are necessary for report type = Test Coverage
        """
        # We need to get list of all dictionary keys, then loop through each test. if dict key is not present then
        # add it in with a blank value

        # First pass thru: get all dictionary keys
        all_keys = []
        for test_, attribs_ in data_dict.iteritems():
            all_keys += attribs_.keys()
        unique_keys = list(set(all_keys))

        # Second pass thru: update dictionary to ensure all keys present
        converted = Tree()
        for test_, attribs_ in data_dict.iteritems():
            for key_ in unique_keys:
                converted[test_][key_] = attribs_[key_] if key_ in attribs_ else ''
        return converted
