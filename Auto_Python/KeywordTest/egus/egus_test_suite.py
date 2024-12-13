import ConfigParser
import os
import egus_trade_data

from core.test_suite import TestSuite, TestSuites
from core.logs import Logger, logged


class EGUSTestSuites(TestSuites):
    """
    Implementation of TestSuites class specific for EGUS Tests
    """
    def __init__(self):
        """
        Initialisation method
        """
        super(EGUSTestSuites, self).__init__(r'C:\MSTestConfig\EGUSConf.ini')
        self.suites = self.build_text_data_test_suites()

    @logged()
    def build_text_data_test_suites(self):
        """
        Build test suite item for each row of trade data in text trade data files.
        """
        new_suite = []
        for suite in self.suites:
            if suite.data[-4:] == '.txt':
                filename = os.path.join(self.base_path, 'TradeData', suite.data)
                trade_data = egus_trade_data.EGUSTradeData(filename)
                trade_data_rows = trade_data.get_all_trade_data()
                for trade_data_row in trade_data_rows:
                    new_suite.append(EGUSTestSuitesForTextData(suite.process,
                                                               suite.data,
                                                               trade_data_row,
                                                               suite.user_mapping,
                                                               suite.test_id))
            else:
                new_suite.append(suite)

        return new_suite        

    @logged()
    def create_qc_test_suite(self):
        """
        Create a test suite based on a QCPROCESSPREFIX base test suite
        """

        test_id, process, data, user_mapping = self.test_suite.replace(self.QCPROCESSPREFIX, '').split('#')

        return [EGUSTestSuite(process, data, user_mapping, test_id)]

    @logged()
    def build_excel_test_suite_list(self, rows):
        suites = []
        for row in rows:
            suites.append(EGUSTestSuite(row['Process'],
                                      row['Data'],
                                      row['UserMapping'],
                                      row['TestId']))
        return suites


class EGUSTestSuite(TestSuite):
    """
    Implementation of TestSuite specific to EGUS Tests
    """
    def __init__(self, process, data, user_mapping, test_id):
        """
        Initialisation method
        """
        super(EGUSTestSuite, self).__init__(process, data, user_mapping)

        self.test_id = test_id

        self.reporting = False

class EGUSTestSuitesForTextData(EGUSTestSuite):
    def __init__(self, process, data, trade_data, user_mapping, test_id):
        super(EGUSTestSuitesForTextData, self).__init__(process, data, user_mapping, test_id)

        self.trade_data = trade_data

        self.test_suite_name = self.get_suite_test_name_for_row()

    @logged()
    def get_suite_test_name_for_row(self):
        return 'test_{process}_{data}_Row_{row}_{users}'.format(process=self.format_filename(self.process),
                                                                data=self.format_filename(self.data),
                                                                row=self.trade_data.row_index,
                                                                users=self.format_filename(self.user_mapping))