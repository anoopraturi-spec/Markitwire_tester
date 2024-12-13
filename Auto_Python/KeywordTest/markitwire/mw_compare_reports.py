import csv
from core.logs import Logger, logged
from core import utils


class CompareReportsException(Exception):
    pass


class MWCompareReports(object):
    """ A class which compares reports on regulatory reporting.

        The status of each gateway is pass in so the results can be filtered depending on the gateway status.
    """
    @logged()
    def __init__(self,
                 baseline,
                 actual_result,
                 odrf_rates=True,
                 odrf_equity=True,
                 odrf_credit=True,
                 df_rates=True,
                 df_equity=True,
                 df_credit=True,
                 skip_filter=False):
        self.logger = Logger()
        self.log = self.logger.get_logger()
        self.skip_filter = skip_filter

        self.report_filters = self._build_report_filters(odrf_rates, odrf_equity, odrf_credit, df_rates, df_equity,
                                                         df_credit)

        self.log.info('Baseline: {s}'.format(s=baseline))
        baseline_data = self._load_report_data(baseline)

        self.log.info('Actual Result: {s}'.format(s=actual_result))
        actual_result_data = self._load_report_data(actual_result)

        self._remove_matching_reports(baseline_data, actual_result_data)

        results = []

        # Missing reports are those which only exist in the baseline data after matching reports are filtered out
        for line in baseline_data.keys():
            results.append('Missing from Actual Result: {s}'.format(s=baseline_data[line]))

        # New reports are those which only exist in the actual result data after matching reports are filtered out
        for line in actual_result_data.keys():
            results.append('New in Actual Result: {s}'.format(s=actual_result_data[line]))

        if results:
            raise CompareReportsException('\n' + '\n'.join(results))

    def _remove_matching_reports(self, baseline_data, actual_result_data):
        """ This removes reports which match in the baseline data and the actual result data.

            So that they are left with only the report rows which do not match.
        """
        for line1 in baseline_data.keys():
            report1 = baseline_data[line1]
            for line2 in actual_result_data.keys():
                report2 = actual_result_data[line2]
                self._remove_ignored_columns(report1)
                self._remove_ignored_columns(report2)
                if report1 == report2:
                    del baseline_data[line1]
                    del actual_result_data[line2]
                    break

    def _build_report_filters(self, odrf_rates, odrf_equity, odrf_credit, df_rates, df_equity, df_credit):
        """ Build filters for a report lines which are used if the gateway is off. """

        return [
            (odrf_rates, self._build_report_filter('ODRF', 'Rates', 'DTCC GTR', 'InterestRate')),
            (odrf_equity, self._build_report_filter('ODRF', 'Equity', 'DTCC GTR', 'Equity')),
            (odrf_credit, self._build_report_filter('ODRF', 'Credit', 'DTCC GTR', 'Credit')),
            (df_rates, self._build_report_filter('DF', 'CFTC', 'DTCC SDR', 'InterestRate')),
            (df_equity, self._build_report_filter('DF', 'CFTC', 'DTCC SDR', 'Equity')),
            (df_equity, self._build_report_filter('DF ODRF', 'CFTC', 'DTCC SDR', 'Equity')),
            (df_credit, self._build_report_filter('DF', 'CFTC', 'DTCC SDR', 'Credit')),
            (df_rates, self._build_report_filter('JFSA', 'JFSA', 'JTR', 'InterestRate')),
            (df_rates, self._build_report_filter('EMIR', 'ESMA', 'DTCC ETR', 'InterestRate'))
        ]

    @staticmethod
    def _build_report_filter(regime, regulator, venue, asset_class):
        """ Build a filter for a report line which is used if the gateway is off. """

        return {'Regime': regime, 'Regulator': regulator, 'Venue': venue, 'AssetClass': asset_class}

    @staticmethod
    def _rename_eu_column_name(row):
        """ Renames column names from EU to those in the API report CSV. """

        column_names = {'Asset Class': 'AssetClass',
                        'AssetClass': 'AssetClass',
                        'Counterparty ID': 'CptyLEID',
                        'CptyLEID': 'CptyLEID',
                        'DVH': 'DVH',
                        'Error Reason': 'Error',
                        'Error': 'Error',
                        'EventID': 'EventID',
                        'Facet': 'Facet',
                        'ID': 'ID',
                        'IDContext': 'IDContext',
                        'InitiatedAt': 'InitiatedAt',
                        'InitiatorLE': 'InitiatorLE',
                        'MajorVersion': 'MajorVersion',
                        'MinorVersion': 'MinorVersion',
                        'MsgType': 'MsgType',
                        'MW Minor': 'MinorVersion',
                        'MW Trade ID': 'TradeID',
                        'MW Version': 'MajorVersion',
                        'Our ID': 'OurLEID',
                        'OurLEID': 'OurLEID',
                        'Regime': 'Regime',
                        'Regulator': 'Regulator',
                        'Report Event ID': 'EventID',
                        'Report Facet': 'Facet',
                        'Report ID Context': 'IDContext',
                        'Report ID': 'ID',
                        'Report Initiated Timestamp': 'InitiatedAt',
                        'Report Initiator ID': 'InitiatorLE',
                        'Report Message Type': 'MsgType',
                        'Report Status': 'Status',
                        'Report Type': 'Type',
                        'Reporter ID': 'ReporterLE',
                        'ReporterLE': 'ReporterLE',
                        'Reporting Venue': 'Venue',
                        'Response Received Timestamp': 'ResponseReceivedAt',
                        'ResponseReceivedAt': 'ResponseReceivedAt',
                        'Status': 'Status',
                        'TradeID': 'TradeID',
                        'Transaction Mode': 'TransactionMode',
                        'Transaction Type': 'TransactionType',
                        'TransactionMode': 'TransactionMode',
                        'TransactionType': 'TransactionType',
                        'Type': 'Type',
                        'Venue': 'Venue',
                        'Verification Type': 'Verification',
                        'Verification': 'Verification'}
        for key in row:
            text = 'The column name in the CSV file was not recognised: {key}'.format(key=key)
            utils.assertKeyExists(column_names, key, text)
            utils.rename_dictionary_key(row, key, column_names[key])

    @staticmethod
    def _remove_ignored_columns(row):
        """ Remove ignored columns from the row. """

        ignored_columns = ('CptyLEID',
                           'DVH',
                           'ID',
                           'IDContext',
                           'InitiatedAt',
                           'InitiatorLE',
                           'MinorVersion',
                           'OurLEID',
                           'ReporterLE',
                           'ResponseReceivedAt',
                           'TradeID')
        for column in ignored_columns:
            if column in row:
                del row[column]

    def _load_report_data(self, filename):
        """ Load the report from the CSV file.

            Filter out report lines we want to ignore.
            Print out which lines were filtered.
            Rows are stored in dictionaries rather than lists to make it easier to compare later on.
        """
        filtered = []
        results = {}
        i = 0
        with open(filename) as f:
            for line in csv.DictReader(f, delimiter=','):
                self.log.info(line)
                self._rename_eu_column_name(line)
                i += 1
                if self._report_line_filtered(line):
                    filtered.append(line)
                else:
                    key = '{i}'.format(i=i)
                    results[key] = line
            if filtered:
                self.log.info('The following reports are not expected to be generated and will be ignored:')
                for item in filtered:
                    self.log.info(item)
        return results

    def _report_line_filtered(self, row):
        """ Work out whether to filter a row for the reporting CSV data.

            If the gateway is switched off
            And the row in the report matches the regime filter criteria
            And the Major Version is 1 and the Status is not Requested, Generated or Sent
            Or the Major Version is not 1 and the Status is not Requested
            Then the row in the report will be ignored and not tested.
        """

        if not self.skip_filter:
            for gateway, checks in self.report_filters:
                if not gateway and utils.all_items_in_dictionary(row, **checks):
                    if row['MajorVersion'] == '1' and row['Status'] not in ['Requested', 'Generated', 'Sent']:
                        return True
                    elif row['MajorVersion'] != '1' and row['Status'] != 'Requested':
                        return True
                    else:
                        return False
        return False