import unittest
import os
import re
from core.utils import AutoAssertionError
from markitwire.mw_compare_reports import MWCompareReports, CompareReportsException


class TestMWCompareReports(unittest.TestCase):
    def setUp(self):
        self.base_path = r'N:\perforce\testing\MarkitWire_QTP\SupportApps\pyCompare\test_files\reports'

    def test_report_matches(self):
        csv1 = os.path.join(self.base_path, 'Test1_Baseline.csv')
        csv2 = os.path.join(self.base_path, 'Test1_Actual.csv')
        MWCompareReports(csv1, csv2)

    def test_report_match_different_order(self):
        csv1 = os.path.join(self.base_path, 'Test2_Baseline.csv')
        csv2 = os.path.join(self.base_path, 'Test2_Actual.csv')
        MWCompareReports(csv1, csv2)

    def test_report_different(self):
        csv1 = os.path.join(self.base_path, 'Test3_Baseline.csv')
        csv2 = os.path.join(self.base_path, 'Test3_Actual.csv')
        text = re.escape("""Missing from Actual Result: {'TransactionMode': 'New', 'Type': 'RT', 'Status': 'Requested', 'AssetClass': 'InterestRate', 'Venue': 'DTCC SDR', 'Facet': '', 'MsgType': '', 'Verification': '', 'Error': '', 'Regulator': 'CFTC', 'TransactionType': 'Trade', 'EventID': '', 'MajorVersion': '1', 'Regime': 'DF'}
New in Actual Result: {'TransactionMode': 'New', 'Type': 'PET', 'Status': 'Requested', 'AssetClass': 'InterestRate', 'Venue': 'DTCC SDR', 'Facet': '', 'MsgType': '', 'Verification': '', 'Error': '', 'Regulator': 'CFTC', 'TransactionType': 'Trade', 'EventID': '', 'MajorVersion': '1', 'Regime': 'DF'}""")
        with self.assertRaisesRegexp(CompareReportsException, text):
            MWCompareReports(csv1, csv2)

    def test_report_has_missing_rows(self):
        csv1 = os.path.join(self.base_path, 'Test4_Baseline.csv')
        csv2 = os.path.join(self.base_path, 'Test4_Actual.csv')
        text = re.escape("""Missing from Actual Result: {'TransactionMode': 'New', 'Type': 'RT', 'Status': 'Sent', 'AssetClass': 'InterestRate', 'Venue': 'DTCC SDR', 'Facet': '', 'MsgType': '', 'Verification': '', 'Error': '', 'Regulator': 'CFTC', 'TransactionType': 'Trade', 'EventID': '', 'MajorVersion': '1', 'Regime': 'DF'}""")
        with self.assertRaisesRegexp(CompareReportsException, text):
            MWCompareReports(csv1, csv2)

    def test_report_has_new_rows(self):
        csv1 = os.path.join(self.base_path, 'Test5_Baseline.csv')
        csv2 = os.path.join(self.base_path, 'Test5_Actual.csv')
        text = re.escape("""New in Actual Result: {'TransactionMode': 'New', 'Type': 'RT', 'Status': 'Sent', 'AssetClass': 'InterestRate', 'Venue': 'DTCC SDR', 'Facet': '', 'MsgType': '', 'Verification': '', 'Error': '', 'Regulator': 'CFTC', 'TransactionType': 'Trade', 'EventID': '', 'MajorVersion': '1', 'Regime': 'DF'}""")
        with self.assertRaisesRegexp(CompareReportsException, text):
            MWCompareReports(csv1, csv2)

    def test_fail_file_does_not_exist(self):
        csv1 = os.path.join(self.base_path, 'Test6_Baseline.csv')
        csv2 = os.path.join(self.base_path, 'Test6_Actual.csv')
        with self.assertRaisesRegexp(IOError, '^\[Errno 2\] No such file or directory:'):
            MWCompareReports(csv1, csv2)

    def test_actual_has_eu_style_headers(self):
        csv1 = os.path.join(self.base_path, 'Test7_Baseline.csv')
        csv2 = os.path.join(self.base_path, 'Test7_Actual.csv')
        MWCompareReports(csv1, csv2)

    def test_baseline_has_eu_style_headers(self):
        csv1 = os.path.join(self.base_path, 'Test8_Baseline.csv')
        csv2 = os.path.join(self.base_path, 'Test8_Actual.csv')
        MWCompareReports(csv1, csv2)

    def test_invalid_column_in_actual(self):
        csv1 = os.path.join(self.base_path, 'Test9_Baseline.csv')
        csv2 = os.path.join(self.base_path, 'Test9_Actual.csv')
        text = re.escape("Assertion failed: ['Report ID Context', 'DVH', 'ReporterLE', 'MW Version', "
                         "'Verification Type', 'ResponseReceivedAt', 'Transaction Mode', 'Status', 'AssetClass', "
                         "'Asset Class', 'MinorVersion', 'Transaction Type', 'MW Minor', 'Report Message Type', "
                         "'Counterparty ID', 'Report Initiator ID', 'Venue', 'Regulator', 'MsgType', 'Error', "
                         "'Response Received Timestamp', 'InitiatedAt', 'TransactionType', 'OurLEID', 'IDContext', "
                         "'MW Trade ID', 'CptyLEID', 'Report Facet', 'Report Type', 'TransactionMode', 'Report ID', "
                         "'Type', 'Error Reason', 'Reporter ID', 'Report Initiated Timestamp', 'Report Status', "
                         "'InitiatorLE', 'Facet', 'Verification', 'ID', 'EventID', 'MajorVersion', 'Our ID', "
                         "'TradeID', 'Reporting Venue', 'Report Event ID', 'Regime'] and Version - The column name "
                         "in the CSV file was not recognised: Version")
        with self.assertRaisesRegexp(AutoAssertionError, text):
            MWCompareReports(csv1, csv2)

    def test_invalid_column_in_baseline(self):
        csv1 = os.path.join(self.base_path, 'Test10_Baseline.csv')
        csv2 = os.path.join(self.base_path, 'Test10_Actual.csv')
        text = re.escape("Assertion failed: ['Report ID Context', 'DVH', 'ReporterLE', 'MW Version', "
                         "'Verification Type', 'ResponseReceivedAt', 'Transaction Mode', 'Status', 'AssetClass', "
                         "'Asset Class', 'MinorVersion', 'Transaction Type', 'MW Minor', 'Report Message Type', "
                         "'Counterparty ID', 'Report Initiator ID', 'Venue', 'Regulator', 'MsgType', 'Error', "
                         "'Response Received Timestamp', 'InitiatedAt', 'TransactionType', 'OurLEID', 'IDContext', "
                         "'MW Trade ID', 'CptyLEID', 'Report Facet', 'Report Type', 'TransactionMode', 'Report ID', "
                         "'Type', 'Error Reason', 'Reporter ID', 'Report Initiated Timestamp', 'Report Status', "
                         "'InitiatorLE', 'Facet', 'Verification', 'ID', 'EventID', 'MajorVersion', 'Our ID', 'TradeID', "
                         "'Reporting Venue', 'Report Event ID', 'Regime'] and Version - The column name in the "
                         "CSV file was not recognised: Version")
        with self.assertRaisesRegexp(AutoAssertionError, text):
            MWCompareReports(csv1, csv2)

    def test_all_gateways_off(self):
        csv1 = os.path.join(self.base_path, 'Test11_Baseline.csv')
        csv2 = os.path.join(self.base_path, 'Test11_Actual.csv')
        MWCompareReports(csv1, csv2, False, False, False, False, False, False)

    def test_rates_gateways_off(self):
        csv1 = os.path.join(self.base_path, 'Test12_Baseline.csv')
        csv2 = os.path.join(self.base_path, 'Test12_Actual.csv')
        MWCompareReports(csv1, csv2, False, True, True, False, True, True, False)

    def test_credits_gateways_off_skip_filter(self):
        csv1 = os.path.join(self.base_path, 'Test13_Baseline.csv')
        csv2 = os.path.join(self.base_path, 'Test13_Actual.csv')
        MWCompareReports(csv1, csv2, odrf_credit=False, df_credit=False, skip_filter=True)

    def test_missing_repository_received_completed(self):
        csv1 = os.path.join(self.base_path, 'Test14_Baseline.csv')
        csv2 = os.path.join(self.base_path, 'Test14_Actual.csv')
        text = re.escape("""Missing from Actual Result: {'TransactionMode': 'New', 'Type': 'RT', 'Status': 'Completed', 'AssetClass': 'InterestRate', 'Venue': 'DTCC SDR', 'Facet': '', 'MsgType': '', 'Verification': '', 'Error': '', 'Regulator': 'CFTC', 'TransactionType': 'Trade', 'EventID': '', 'MajorVersion': '1', 'Regime': 'DF'}
Missing from Actual Result: {'TransactionMode': 'New', 'Type': 'RT', 'Status': 'Repository Received', 'AssetClass': 'InterestRate', 'Venue': 'DTCC SDR', 'Facet': '', 'MsgType': '', 'Verification': '', 'Error': '', 'Regulator': 'CFTC', 'TransactionType': 'Trade', 'EventID': '', 'MajorVersion': '1', 'Regime': 'DF'}""")
        with self.assertRaisesRegexp(CompareReportsException, text):
            MWCompareReports(csv1, csv2)

    def test_multiple_missing_repository_received_completed(self):
        csv1 = os.path.join(self.base_path, 'Test15_Baseline.csv')
        csv2 = os.path.join(self.base_path, 'Test15_Actual.csv')

        text = re.escape("""Missing from Actual Result: {'TransactionMode': 'New', 'Type': 'STATE:PTC', 'Status': 'Completed', 'AssetClass': 'InterestRate', 'Venue': 'JTR', 'Facet': '', 'MsgType': '', 'Verification': 'Electronic', 'Error': '', 'Regulator': 'JFSA', 'TransactionType': 'Trade', 'EventID': '', 'MajorVersion': '1', 'Regime': 'JFSA'}
Missing from Actual Result: {'TransactionMode': 'New', 'Type': 'STATE:PTC', 'Status': 'Repository Received', 'AssetClass': 'InterestRate', 'Venue': 'JTR', 'Facet': '', 'MsgType': '', 'Verification': 'Electronic', 'Error': '', 'Regulator': 'JFSA', 'TransactionType': 'Trade', 'EventID': '', 'MajorVersion': '1', 'Regime': 'JFSA'}
Missing from Actual Result: {'TransactionMode': 'New', 'Type': 'RT', 'Status': 'Repository Received', 'AssetClass': 'Equity', 'Venue': 'DTCC SDR', 'Facet': '', 'MsgType': '', 'Verification': '', 'Error': '', 'Regulator': 'CFTC', 'TransactionType': 'Trade', 'EventID': '', 'MajorVersion': '1', 'Regime': 'DF'}
Missing from Actual Result: {'TransactionMode': 'New', 'Type': 'RT', 'Status': 'Completed', 'AssetClass': 'Equity', 'Venue': 'DTCC SDR', 'Facet': '', 'MsgType': '', 'Verification': '', 'Error': '', 'Regulator': 'CFTC', 'TransactionType': 'Trade', 'EventID': '', 'MajorVersion': '1', 'Regime': 'DF'}
Missing from Actual Result: {'TransactionMode': 'New', 'Type': 'RT', 'Status': 'Completed', 'AssetClass': 'Credit', 'Venue': 'DTCC SDR', 'Facet': '', 'MsgType': '', 'Verification': '', 'Error': '', 'Regulator': 'CFTC', 'TransactionType': 'Trade', 'EventID': '', 'MajorVersion': '1', 'Regime': 'DF'}
Missing from Actual Result: {'TransactionMode': 'New', 'Type': 'RT', 'Status': 'Repository Received', 'AssetClass': 'Credit', 'Venue': 'DTCC SDR', 'Facet': '', 'MsgType': '', 'Verification': '', 'Error': '', 'Regulator': 'CFTC', 'TransactionType': 'Trade', 'EventID': '', 'MajorVersion': '1', 'Regime': 'DF'}
Missing from Actual Result: {'TransactionMode': 'New', 'Type': 'RT', 'Status': 'Completed', 'AssetClass': 'InterestRate', 'Venue': 'DTCC SDR', 'Facet': '', 'MsgType': '', 'Verification': '', 'Error': '', 'Regulator': 'CFTC', 'TransactionType': 'Trade', 'EventID': '', 'MajorVersion': '1', 'Regime': 'DF'}
Missing from Actual Result: {'TransactionMode': 'New', 'Type': 'RT', 'Status': 'Repository Received', 'AssetClass': 'InterestRate', 'Venue': 'DTCC SDR', 'Facet': '', 'MsgType': '', 'Verification': '', 'Error': '', 'Regulator': 'CFTC', 'TransactionType': 'Trade', 'EventID': '', 'MajorVersion': '1', 'Regime': 'DF'}
Missing from Actual Result: {'TransactionMode': '', 'Type': 'CONF', 'Status': 'Repository Received', 'AssetClass': 'InterestRate', 'Venue': 'DTCC GTR', 'Facet': '', 'MsgType': 'Snapshot', 'Verification': '', 'Error': '', 'Regulator': 'Rates', 'TransactionType': '', 'EventID': '', 'MajorVersion': '1', 'Regime': 'ODRF'}
Missing from Actual Result: {'TransactionMode': '', 'Type': 'CONF', 'Status': 'Completed', 'AssetClass': 'InterestRate', 'Venue': 'DTCC GTR', 'Facet': '', 'MsgType': 'Snapshot', 'Verification': '', 'Error': '', 'Regulator': 'Rates', 'TransactionType': '', 'EventID': '', 'MajorVersion': '1', 'Regime': 'ODRF'}""")
        with self.assertRaisesRegexp(CompareReportsException, text):
            MWCompareReports(csv1, csv2)

    def test_various_missing_plus_missing_repository_received_completed(self):
        csv1 = os.path.join(self.base_path, 'Test16_Baseline.csv')
        csv2 = os.path.join(self.base_path, 'Test16_Actual.csv')
        text = re.escape("""Missing from Actual Result: {'TransactionMode': 'New', 'Type': 'STATE:PTC', 'Status': 'Completed', 'AssetClass': 'InterestRate', 'Venue': 'JTR', 'Facet': '', 'MsgType': '', 'Verification': 'Electronic', 'Error': '', 'Regulator': 'JFSA', 'TransactionType': 'Trade', 'EventID': '', 'MajorVersion': '1', 'Regime': 'JFSA'}
Missing from Actual Result: {'TransactionMode': 'New', 'Type': 'STATE:PTC', 'Status': 'Repository Received', 'AssetClass': 'InterestRate', 'Venue': 'JTR', 'Facet': '', 'MsgType': '', 'Verification': 'Electronic', 'Error': '', 'Regulator': 'JFSA', 'TransactionType': 'Trade', 'EventID': '', 'MajorVersion': '1', 'Regime': 'JFSA'}
Missing from Actual Result: {'TransactionMode': 'New', 'Type': 'RT', 'Status': 'Repository Received', 'AssetClass': 'Equity', 'Venue': 'DTCC SDR', 'Facet': '', 'MsgType': '', 'Verification': '', 'Error': '', 'Regulator': 'CFTC', 'TransactionType': 'Trade', 'EventID': '', 'MajorVersion': '1', 'Regime': 'DF'}
Missing from Actual Result: {'TransactionMode': 'New', 'Type': 'RT', 'Status': 'Requested', 'AssetClass': 'Credit', 'Venue': 'DTCC SDR', 'Facet': '', 'MsgType': '', 'Verification': '', 'Error': '', 'Regulator': 'CFTC', 'TransactionType': 'Trade', 'EventID': '', 'MajorVersion': '1', 'Regime': 'DF'}
Missing from Actual Result: {'TransactionMode': 'New', 'Type': 'RT', 'Status': 'Completed', 'AssetClass': 'Equity', 'Venue': 'DTCC SDR', 'Facet': '', 'MsgType': '', 'Verification': '', 'Error': '', 'Regulator': 'CFTC', 'TransactionType': 'Trade', 'EventID': '', 'MajorVersion': '1', 'Regime': 'DF'}
Missing from Actual Result: {'TransactionMode': 'New', 'Type': 'RT', 'Status': 'Completed', 'AssetClass': 'Credit', 'Venue': 'DTCC SDR', 'Facet': '', 'MsgType': '', 'Verification': '', 'Error': '', 'Regulator': 'CFTC', 'TransactionType': 'Trade', 'EventID': '', 'MajorVersion': '1', 'Regime': 'DF'}
Missing from Actual Result: {'TransactionMode': 'New', 'Type': 'RT', 'Status': 'Repository Received', 'AssetClass': 'Credit', 'Venue': 'DTCC SDR', 'Facet': '', 'MsgType': '', 'Verification': '', 'Error': '', 'Regulator': 'CFTC', 'TransactionType': 'Trade', 'EventID': '', 'MajorVersion': '1', 'Regime': 'DF'}
Missing from Actual Result: {'TransactionMode': 'New', 'Type': 'RT', 'Status': 'Completed', 'AssetClass': 'InterestRate', 'Venue': 'DTCC SDR', 'Facet': '', 'MsgType': '', 'Verification': '', 'Error': '', 'Regulator': 'CFTC', 'TransactionType': 'Trade', 'EventID': '', 'MajorVersion': '1', 'Regime': 'DF'}
Missing from Actual Result: {'TransactionMode': 'New', 'Type': 'RT', 'Status': 'Repository Received', 'AssetClass': 'InterestRate', 'Venue': 'DTCC SDR', 'Facet': '', 'MsgType': '', 'Verification': '', 'Error': '', 'Regulator': 'CFTC', 'TransactionType': 'Trade', 'EventID': '', 'MajorVersion': '1', 'Regime': 'DF'}
Missing from Actual Result: {'TransactionMode': '', 'Type': 'CONF', 'Status': 'Repository Received', 'AssetClass': 'InterestRate', 'Venue': 'DTCC GTR', 'Facet': '', 'MsgType': 'Snapshot', 'Verification': '', 'Error': '', 'Regulator': 'Rates', 'TransactionType': '', 'EventID': '', 'MajorVersion': '1', 'Regime': 'ODRF'}
Missing from Actual Result: {'TransactionMode': '', 'Type': 'CONF', 'Status': 'Completed', 'AssetClass': 'InterestRate', 'Venue': 'DTCC GTR', 'Facet': '', 'MsgType': 'Snapshot', 'Verification': '', 'Error': '', 'Regulator': 'Rates', 'TransactionType': '', 'EventID': '', 'MajorVersion': '1', 'Regime': 'ODRF'}""")
        with self.assertRaisesRegexp(CompareReportsException, text):
            MWCompareReports(csv1, csv2)

    def test_requested_generated_sent_on_version_one_and_requested_on_version_two(self):
        csv1 = os.path.join(self.base_path, 'Test17_Baseline.csv')
        csv2 = os.path.join(self.base_path, 'Test17_Actual.csv')
        MWCompareReports(csv1, csv2, False, False, False, False, False, False)

    def test_do_not_check_usi_namespace(self):
        csv1 = os.path.join(self.base_path, 'Test18_Baseline.csv')
        csv2 = os.path.join(self.base_path, 'Test18_Actual.csv')
        MWCompareReports(csv1, csv2)

if __name__ == "__main__":
    unittest.main()