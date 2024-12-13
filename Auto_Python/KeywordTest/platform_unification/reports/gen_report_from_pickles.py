import argparse
from reports_generation import ReportGeneration
from core.logs import Logger

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--report_type', default='TestCoverage', help='type of report to be generated')
    parser.add_argument('--report_file', help='path to report output file')
    args = parser.parse_args()

    log = Logger().get_logger()
    log.debug(args.report_type)
    log.debug(args.report_file)
    log.debug('Generating Report...')
    rg = ReportGeneration()
    files = rg.get_pickle_file_urls()
    rg.generate_report(report_type=args.report_type,
                       report_file=args.report_file,
                       src_list=files)