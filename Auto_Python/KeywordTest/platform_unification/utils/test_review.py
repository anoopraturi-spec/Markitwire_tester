import os
import sys
import pickle
from drivers.nose_driver_script import NoseTestSet
from platform_unification.common.env_config import env_config
from platform_unification.reports.reports_generation import ReportGeneration


pickle_file = 'all_tests.pickle'
xunit_file = 'all_tests.xml'
csv_file = 'all_tests.csv'


base_dir = env_config.pu_base_path
filename = os.path.join(base_dir, 'utils', pickle_file)


def collect_all_tests():
    sys.argv.append('--collect-only')
    sys.argv.append('--with-xunit')
    sys.argv.append('--xunit-file={}'.format(xunit_file))
    sys.argv.append('--report-type=TestCoverage')
    sys.argv.append('--report-file={}'.format(pickle_file))
    sys.argv.append("--filter-tests")
    sys.argv.append("__test__=True")
    NoseTestSet(src_file=base_dir, args=sys.argv)


def read_pickle_file(filename):
    data = pickle.load(open(filename, 'rb'))
    for test_, attribs_ in data.iteritems():
        reason = '[{0}]'.format(attribs_['reason']) if 'reason' in attribs_ else ''
        print '{0} = {1} {2}'.format(test_, attribs_['result'], reason)
    pass


def output_attribdict_as_csv(filename):
    files = list()
    files.append(filename)
    rg = ReportGeneration()
    rg.generate_report(report_type='TestCoverage',
                       report_file=csv_file,
                       src_list=files)


if __name__ == '__main__':
    #collect_all_tests()
    #read_pickle_file(filename)
    output_attribdict_as_csv(pickle_file)



