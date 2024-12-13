__author__ = 'joshua.john'

from core import utils
from collections import OrderedDict
import xlrd

class RulesSheet():
    def __init__(self, file, sheet='Sheet1'):

        self.file = file
        self.book = xlrd.open_workbook(file)
        self.sheet = self.book.sheet_by_name(sheet)

        self.rule_set_row, self.rule_set_col = self.get_row_col_for_the_text('RuleSet')
        # All below constant values are calculated by the starting row of "RuleSet"
        self.condition_row = self.rule_set_row + 5
        self.header_row = self.rule_set_row + 8
        self.rule_row = self.rule_set_row + 9
        self.xml_tag_row = self.rule_set_row + 7
        self.no_of_cols = self.get_number_of_columns(self.header_row, self.rule_set_col)
        self.no_of_rows = self.get_number_of_rows(self.header_row, self.rule_set_row)

        self.rules_data = self.read_rules_spreadsheet()

    def read_rules_spreadsheet(self):
        """ Read all rules in spreadsheet data as Conditions, Actions & Tags.
        Return each row as a class"""

        rules = []

        for current_row_in_excel, current_row in enumerate(range(self.rule_row, self.no_of_rows), self.rule_row+1):

            description_name = self.get_description_name(current_row)

            conditions, actions, tags = self.read_current_row_as_conditions_actions_tags(current_row)

            rules.append(
                Rule(conditions, actions,  tags, description_name, current_row_in_excel))

        return rules

    def read_current_row_as_conditions_actions_tags(self, current_row):
        """Read current row as Conditions, Tags, actions and store it's values in appropiate dictionary"""
        conditions, actions, tags = OrderedDict(), OrderedDict(), OrderedDict()

        for col in xrange(self.rule_set_col, self.no_of_cols):

            header_name = str(self.sheet.cell(self.header_row, col).value)

            tags[header_name] = self.get_xml_tag_name(col)

            if self.is_rule_type_is_condition(col):
                conditions[header_name] = str(self.sheet.cell(current_row, col).value)
            elif self.is_rule_type_is_action(col):
                actions[header_name] = str(self.sheet.cell(current_row, col).value)
            else:
                raise Exception("Invalid Condition/Action")

        return conditions, actions, tags

    def get_xml_tag_name(self, col):
        """ get the xml tag name by removing the 'set' text and change the first character as lower case
        example :  myWorkflow.setTargetTransactionEvent("$param") will be returned as targetTransactionEvent

        Note- Java rule engine generate the output in this format"""

        value = str(self.sheet.cell(self.xml_tag_row, col).value)

        element = utils.get_field_using_re(value, "^\w*.set(\w*)\(")

        result = "{firstchar}{text}".format(firstchar=element[0].lower(), text=element[1:])

        return result

    def is_rule_type_is_condition(self, col):
        """Check the rule category is condition or action"""
        value = str(self.sheet.cell(self.condition_row, col).value)
        return value == 'CONDITION'

    def is_rule_type_is_action(self, col):
        """Check the rule category is condition or action"""
        value = str(self.sheet.cell(self.condition_row, col).value)
        return value == 'ACTION'

    def get_description_name(self, current_row):
        """get description column value"""
        return str(self.sheet.cell(current_row, self.rule_set_col-1).value)

    def get_row_col_for_the_text(self, text):
        """search for the given text in Excel"""

        for row in xrange(1, self.sheet.nrows):
            for col in xrange(self.sheet.ncols):
                if self.sheet.cell(row, col).value == text:
                    return row, col

        raise Exception("couldn't find text-{text} in {excel}".format(text=text, excel=self.file))

    def get_number_of_rows(self, row, col):
        """ Return number of rows in excel

        Note: Don't use the default nrows as this will include the rows
        which you have cleared in excel instead of delete.
        """
        try:
            while self.sheet.cell(row, col).value != '':
                row += 1
        except IndexError:
                return row
        return row

    def get_number_of_columns(self, row, col):
        """ Return number of columns"""

        try:
            while str(self.sheet.cell(row, col).value) != '':
                col += 1
        except IndexError:
            return col

        return col

class Rule():

    def __init__(self, conditions, actions, tags, description_name, current_row_in_excel):
        self.conditions = conditions
        self.actions = actions
        self.description_name = description_name
        self.excel_row = current_row_in_excel
        self.__name__ = "test_" + str(current_row_in_excel)
        self.tags = tags



