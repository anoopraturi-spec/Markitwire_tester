from core.logs import Logger, logged
import core.utils


class TCTradeData(object):
    """ A class to represent all of the lines of trade data within the trade data file provided.
    
        Each item of trade data is an instance of TCTradeDataRow.  Only lines of trade data which
        start with the "Data" keyword are included.
    """
    @logged()
    def __init__(self, filename):
        self.log = Logger.get_logger()

        lines = core.utils.read_file_into_list(filename)

        tab_names = lines[0].split("\t")
        field_names = lines[1].split("\t")
        type_names = lines[2].split("\t")

        self.trade_data = []
        for line_index in range(3, len(lines)):
            line = lines[line_index]

            values = line.split("\t")

            if values[0] == 'Data':
                self.trade_data.append(TCTradeDataRow(line_index + 1, values, tab_names, field_names, type_names))

    @logged()
    def get_all_trade_data(self):
        """ Return a list of all of the trade data items for this trade data file. """
        return self.trade_data


class TCTradeDataRow(object):
    """ One row of trade data for Trader Client tests.
    
        The trade data is represented as a list of dictionaries.  Where each item
        of trade data is represented by Tab name, Field name, Type and Value.
    """
    @logged()
    def __init__(self, row_index, values, tab_names, field_names, type_names):
        self.row_index = row_index

        self.items = []
        for column_index in range(1, len(values)):
            tab = tab_names[column_index]

            if tab != '' and values[column_index] != '':
                self.items.append({'Tab': tab,
                                   'Field': field_names[column_index],
                                   'Type': type_names[column_index],
                                   'Value': values[column_index]})
    @logged()
    def product(self):
        """ Return the product for the trade row.
        
            This is identified by the Create Tab name and the Product field name .
        """
        for item in self.items:
            if item['Tab'] == 'Create' and item['Field'] == 'Product':
                return item['Value']

    @logged()
    def create_data(self):
        """ Return the data for the Create page in the compose window.
        
            This is used to select the product configuration before you click 'Next'.
        """
        return [x for x in self.items if x['Tab'] in ('Create', 'SubWin') and x['Field'] != 'Product']

    @logged()
    def main_data(self):
        """ Return the data for the main page in the compose window.
        
            This is used to select the product values after you click 'Next'.
        """
        return [x for x in self.items if x['Tab'] not in ['Overlay', 'Create', 'SubWin']]