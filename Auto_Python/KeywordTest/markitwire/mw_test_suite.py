import os
import core.test_suite
import tc_trade_data
import core.utils
from core.logs import logged


class MWTestSuites(core.test_suite.TestSuites):
    def __init__(self, config=None):

        if not config:
            config = r'C:\MSTestConfig\MWQTPConf.ini'

        super(MWTestSuites, self).__init__(config)

        self.suites = self.build_text_data_test_suites()

    @logged()
    def build_text_data_test_suites(self):
        """ Build test suite item for each row of trade data in text trade data files.

            For GUI trade data stored in a text file, this will generate one test suite item per row of
            trade data in the text file.  Each test suite item is uniquely identified by the row
            they appear in the text file.
        """
        new_suite = []
        for suite in self.suites:
            if suite.data[-4:] == '.txt':
                filename = os.path.join(self.base_path, 'TradeData', suite.data)

                trade_data = tc_trade_data.TCTradeData(filename)

                trade_data_rows = trade_data.get_all_trade_data()

                for trade_data_row in trade_data_rows:
                    new_suite.append(MWTestSuiteForTextData(suite.process,
                                                            suite.data,
                                                            trade_data_row,
                                                            suite.user_mapping,
                                                            suite.test_id,
                                                            suite.product,
                                                            suite.reporting,
                                                            suite.internal_comment,
                                                            suite.clearinghouse))
            else:
                new_suite.append(suite)

        return new_suite

    @logged()
    def create_qc_test_suite(self):
        """ Create a test suite based on a QCPROCESSPREFIX base test suite.

            Expand filenames in the test suite to include the base path.
        """
        test_suite = self.test_suite.replace(self.QCPROCESSPREFIX, '').split('#')

        test_id, process, product, data, user_mapping, reporting, internal_comment, clearinghouse = test_suite

        if reporting == 'True':
            user_mapping = os.path.join(self.base_path, 'TestUserMappings', 'Reporting', user_mapping)
        else:
            user_mapping = os.path.join(self.base_path, 'TestUserMappings', user_mapping)

        process = core.utils.path_join(self.base_path, 'TestProcesses', process)

        data = os.path.join(self.base_path, 'TradeData', data)

        return [MWTestSuite(process, data, user_mapping, test_id, product, reporting, internal_comment, clearinghouse)]

    @logged()
    def build_excel_test_suite_list(self, rows):
        """ Build an Excel test suite for MarkitWire.

            Expand filenames in the test suite to include the base path.
        """
        suites = []
        for row in rows:
            if 'Reporting' not in row:
                row['Reporting'] = 'False'

            if row['Reporting'] == 'True':
                row['UserMapping'] = os.path.join(self.base_path, 'TestUserMappings', 'Reporting', row['UserMapping'])
            else:
                row['Reporting'] = 'False'
                row['UserMapping'] = os.path.join(self.base_path, 'TestUserMappings', row['UserMapping'])

            row['Process'] = core.utils.path_join(self.base_path, 'TestProcesses', row['Process'])

            row['Data'] = os.path.join(self.base_path, 'TradeData', row['Data'])

            suites.append(MWTestSuite(row['Process'],
                                      row['Data'],
                                      row['UserMapping'],
                                      row['TestId'],
                                      row['Product'],
                                      row['Reporting'],
                                      row['InternalComment'],
                                      row['ClearingHouse']))
        return suites


class MWTestSuite(core.test_suite.TestSuite):
    """ A MarkitWire test suite.
        
        In addition to the base test suite, it also includes values for:
        test_id: A free text field to describe the test
        product: The MarkitWire product the test is for.
        reporting: True or False to indicate if the test is a reporting test.
    """
    def __init__(self, process, data, user_mapping, test_id, product, reporting, internal_comment, clearinghouse):
        super(MWTestSuite, self).__init__(process, data, user_mapping)

        self.test_id = test_id
        self.product = product
        self.reporting = reporting
        self.internal_comment = internal_comment
        self.clearinghouse = clearinghouse


class MWTestSuiteForTextData(MWTestSuite):
    """ A MarkitWire test suite for a test based on text trade data.
        
        In addition to the MWTestSuite test suite, it also includes values for:
        trade_data: An instance of TCTradeData created from data.
    """
    def __init__(self, process, data, trade_data, user_mapping, test_id, product, reporting, internal_comment, clearinghouse):
        super(MWTestSuiteForTextData, self).__init__(process, data, user_mapping, test_id, product, reporting, internal_comment, clearinghouse)
        
        self.trade_data = trade_data

        self.test_suite_name = self.get_suite_test_name_for_row()

    @logged()
    def get_suite_test_name_for_row(self):
        """ Calculate the test suite name using the row number to uniquely identify the trade data. """
        return 'test_{process}_{data}_Row_{row}_{users}'.format(process=self.format_filename(self.process),
                                                                data=self.format_filename(self.data),
                                                                row=self.trade_data.row_index,
                                                                users=self.format_filename(self.user_mapping))