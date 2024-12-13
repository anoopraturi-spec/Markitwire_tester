__author__ = 'Stephen.Swannell'

import re
import lxml
import xlrd
import os

from core.utils import (path_join, assertFileExists, AutoAssertionError, Logger, logged, convert_str_to_bool,
                        assertEqual, assertInList, assertIsNotNone, read_file_contents)
from fx_xml_message import FXXMLMessage, FXJSONMessage
from fx_party import update_check_with_party_data


class MessageChecking(object):
    """
    Processes the checks within the check file
    """
    def __init__(self, parameters, community, check_file, message, response_type=None, check_sheet_names=None):
        """
        """
        self.log = Logger().get_logger()
        self.failures = []
        self.parameters = parameters
        self.community = community
        self.response_type = response_type
        self.action = response_type
        self.base_path = self.parameters.get_parameter('BasePath')
        self.message_checks = self._get_message_checks_from_file(check_file, message, check_sheet_names)
        self._process_all_message_checks()

    def _get_message_checks_from_file(self, checks_file='Determine', message=None, sheet_names=None):
        """
        Returns the contents of the specified file in set format
        Also loads all necessary messages based on parameter name
        """
        if checks_file is None:
            return {}
        if checks_file is 'Determine':
            checks_file = self._determine_checks_file(message)

        checks_file = path_join(self.base_path, 'SupportFiles', 'FX', 'MessageChecks', checks_file)
        assertFileExists(checks_file)

        self.log.info('Reading Message Checks from {}'.format(checks_file))

        assertIsNotNone(sheet_names, msg='Check Sheet Name must be specified')
        if not isinstance(sheet_names, list):
            sheet_names = sheet_names.split('&')
        return self.load_checks_file(checks_file, sheet_names=sheet_names)

    @logged()
    def load_checks_file(self, filename, sheet_names):
        checks = {}
        with xlrd.open_workbook(filename) as workbook:
            existing_sheets = [sheet.name for sheet in workbook.sheets()]
            for sheet_name in sheet_names:
                assertInList(sheet_name, existing_sheets)
                checks.update(self.load_checks_from_sheet(workbook.sheet_by_name(sheet_name)))
        return checks

    def load_checks_from_sheet(self, sheet):
        """ Load checks from the specified sheet(s). """
        check_rows = {}

        column_names = [sheet.cell(0, col_index).value for col_index in xrange(sheet.ncols)]

        self._load_check_objects(column_names)

        remove_trailing_zero_pattern = re.compile('\.0$')

        for row_index in xrange(1, sheet.nrows):
            row = {}
            for col_index in xrange(sheet.ncols):
                column_name = column_names[col_index]

                if column_name in row:
                    raise AutoAssertionError('Duplicate column name in checks: {}'.format(column_name))

                value = str(sheet.cell(row_index, col_index).value)

                row[column_name.lower()] = remove_trailing_zero_pattern.sub('', value)

            check_rows['{}_Check{}'.format(sheet.name, row['key'])] = row

        return check_rows

    @logged()
    def _determine_checks_file(self, message):
        """
        Loads the supplied message in order to determine the necessary checks file to load
        """
        loaded_message = self._load_message(message=message)

        if isinstance(loaded_message, FXJSONMessage):
            filename = '{a}_comparisons.xlsx'.format(a=self.response_type)
        elif isinstance(loaded_message, FXXMLMessage):
            filename = '{t}_{c}_comparisonXpaths.xlsx'.format(t=loaded_message.get_message_type(),
                                                             c=loaded_message.get_status_code())
        else:
            raise AutoAssertionError(loaded_message, None, msg='Loaded message format not supported')

        product_type = loaded_message.get_product_type()
        if product_type == '<<FIELD_VALUE_BLANK>>':
            product_type = ''

        checks_file = path_join(loaded_message.get_product_name(),
                                product_type,
                                filename)
        return checks_file

    def _load_message(self, message):
        """
        Loads the supplied message into either a FXXMLMessage object or a FXJSONMessage object.
        """
        if message[:1] == '<':
            loaded_message = FXXMLMessage(message)
        else:
            loaded_message = FXJSONMessage(message, action='TradeDetailsResponse')

        return loaded_message

    def _load_check_objects(self, keys_):
        """
        Uses the column names to load all objects ready for comparison
        """
        for key_ in keys_:
            message = self._is_key_in_parameter_format(key_.lower())
            if message:
                message = self.parameters.get_parameter(message)
                if os.path.isfile(message):
                    message = read_file_contents(message)
                setattr(self, '{}_Message'.format(key_.lower()), self._load_message(message))

    def _is_key_in_parameter_format(self, key_):
        """
        Uses the column names to load all objects ready for comparison
        """
        pattern = re.compile('^%(.*?)%$', re.IGNORECASE)
        if pattern.search(key_):
            return pattern.search(key_).group(1)
        return False

    def _process_all_message_checks(self):
        """
        """
        for key_, check in self.message_checks.iteritems():
            self.log.info('Processing Check[{k}] - {c}'.format(k=key_, c=check))
            self._process_check_data(key_, check)
        if self.failures:
            raise Failure(msg='Message Checks Failed: {}'.format(self.failures))

    def _process_check_data(self, unique_key, check_):
        """
        Iterate through each field within the check performing the checks and keeping track of results.
        """
        lookup_values = []
        for key_, value_ in check_.iteritems():
            try:
                # Iterate through all the columns of data
                parameter_column = self._is_key_in_parameter_format(key_)
                if parameter_column:
                    # Parameter column was found
                    criteria_column = self._criteria_column_exist(check_, key_)
                    if criteria_column:
                        # Criteria column corresponding to Parameter column was found
                        criteria, expected = self.split_message_check(check_['{}criteria'.format(key_)])
                        message = getattr(self, '{}_Message'.format(key_))
                        actual = self.lookup_value(message, criteria)
                        try:
                            expected, actual = self.compare_values(expected, actual)
                            self.log.info('Criteria Met: Check[{k}]{c} - Actual[{a}] = Expected[{e}]'.format(
                                k=unique_key, a=actual, c=criteria, e=expected))
                        except Failure as f:
                            # skip due to criteria not matching
                            raise Skipped('Skipped: Check[{k}]{c} - {m}'.format(k=unique_key, m=f.message,
                                                                                c=criteria))

                    lookup, absolute = self.split_message_check(value_)
                    # Get message object
                    if lookup and lookup != 'CANNOT_CHECK':
                        message = getattr(self, '{}_Message'.format(key_))
                        actual = self.lookup_value(message, lookup)

                        lookup_values.append([check_['key'], lookup, actual])
                        if absolute:
                            absolute, actual = self.compare_values(absolute, actual)
                            self.log.info('Pass: Check[{k}]{l} - Actual[{a}] = Expected[{e}]'.format(k=unique_key,
                                                                                                     l=lookup,
                                                                                                     a=actual,
                                                                                                     e=absolute))

            except Skipped as s:
                self.log.info(s.message)
            except Failure as f:
                msg = 'Fail: Check[{k}]{l} - {m}'.format(k=unique_key, l=lookup, m=f.message)
                self.failures.append(msg)
                self.log.info(msg)

        self._process_lookup_values(lookup_values)

    @logged()
    def lookup_value(self, message, lookup):
        """
        """
        if '++' not in lookup:
            return message.get_value_for_leg(lookup, leg='1', default='<<node_not_found>>')

        updated = []
        fields = lookup.split('++')
        for field in fields:
            if field.startswith("(") and field.endswith(")"):
                updated.append(str(field[1:-1]))
            else:
                updated.append(str(message.get_value_for_leg(field, leg='1', default='<<node_not_found>>')))
        return ''.join(updated)

    @logged()
    def _criteria_column_exist(self, checks, column_name):
        """
        Returns the value of corresponding Criteria column for supplied column_name if present in checks
        """
        criteria_column = '{}criteria'.format(column_name)
        if criteria_column in checks:
            return checks[criteria_column]
        return False

    @logged()
    def split_message_check(self, message_check, separator='=='):
        """
        Splits the message check string into path and expected by separator character
        """
        if separator in message_check:
            message_check = message_check.split(separator)
            return message_check[0], message_check[1]
        return message_check, ''

    @logged()
    def reformat_value(self, value):
        """
        Reformat value ready for comparison
        """
        if isinstance(value, float):
            # if value is of type float then standardise format
            return '{0:.6f}'.format(float(value))
        value = str(value).lower()

        if value in ['true', 'false']:
            # if value is boolean in text then convert to true boolean
            return convert_str_to_bool(value)

        try:
            # if value can be interpreted as a float then convert to float
            return '{0:.6f}'.format(float(value))
        except ValueError:
            return value

    def _process_lookup_values(self, values):
        """
        Compares the looked up values that have been added to the list
        """
        if values:
            for result_key, result_lookup, result_value in values:
                expected = self.reformat_value(values[0][2])
                actual = self.reformat_value(result_value)
                try:
                    assertEqual(expected, actual)
                    self.log.info('Pass: Check[{k}]{l} - Actual[{a}] = Expected[{e}]'.format(k=result_key,
                                                                                             l=result_lookup,
                                                                                             a=actual,
                                                                                             e=expected))
                except AssertionError:
                    self.failures.append('Fail: Check[{k}]{l} - Actual[{a}] != Expected[{e}]'.format(k=result_key,
                                                                                                     l=result_lookup,
                                                                                                     a=actual,
                                                                                                     e=expected))

    def compare_values(self, expected, actual):
        """
        Returns the result of a comparison between expected and actual
        """
        def update_value(value):
            value = update_check_with_party_data(str(value), self.parameters)
            value = self.parameters.replace_parameter(str(value))
            #value = self.community.replace_community_parameter(value)
            value = self.reformat_value(value)
            return value

        expected = update_value(expected)
        actual = update_value(actual)
        try:
            if expected == '<<node_exists>>' and actual != '<<node_not_found>>':
                return expected, actual
            assertEqual(actual, expected)
        except AssertionError:
            raise Failure('Actual [{a}] != Expected [{e}]'.format(a=actual, e=expected))
        return expected, actual


class Failure(AssertionError):
    """ User defined assertion exception. """

    def __init__(self, msg):
        self.message = msg
        super(Failure, self).__init__('{}'.format(msg))


class Skipped(AssertionError):
    """ User defined assertion exception. """

    def __init__(self, msg):
        self.message = msg
        super(Skipped, self).__init__('{}'.format(msg))



