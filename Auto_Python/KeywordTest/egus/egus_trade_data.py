from core.logs import Logger, logged
import core.utils


class EGUSTradeData(object):
    """
    A class to represent all of the lines of trade data within the trade data file provided.
    """
    @logged()
    def __init__(self, filename):
        self.log = Logger.get_logger()

        lines = core.utils.read_file_into_list(filename)

        pages = lines[0].split("\t")
        controls = lines[1].split("\t")
        
        self.trade_data = []
        for line_index in range(2, len(lines)):
            line = lines[line_index]

            values = line.split("\t")

            if values[0] == 'Data':
                self.trade_data.append(EGUSTradeDataRow(line_index + 1, pages, values, controls))

    @logged()
    def get_all_trade_data(self):
        """ Return a list of all of the trade data items for this trade data file. """
        return self.trade_data


class EGUSTradeDataRow(object):
    """
    One row of trade data for Trader Client tests.
    """
    @logged()
    def __init__(self, row_index, pages, values, controls):
        self.row_index = row_index

        self.items = []
        for column_index in range(1, len(values)):
            _page = pages[column_index]
            _control = controls[column_index]
            _value = values[column_index]

            if _page != '' and _control != '' and _value != '':
                self.items.append({'Page': _page,
                                   'Control': _control,
                                   'Value': _value
                                   })
            for item in self.items:
                print "{key} & {value}".format(key=item['Page'], value=item['Control'])

    @logged()
    def agreement_page1_data(self):
        """
         Return the data
        """
        return [x for x in self.items if x['Page'] in ['Agreement1']]

    @logged()
    def agreement_page2_data(self):
        """
         Return the data
        """
        return [x for x in self.items if x['Page'] in ['Agreement2']]

    @logged()
    def rs_voldisc_data(self):
        """
         Return the data
        """
        return [x for x in self.items if x['Page'] in ['VolDisc']]

    @logged()
    def rs_banding_data(self):
        """
         Return the data
        """
        return [x for x in self.items if x['Page'] in ['Banding']]

    @logged()
    def rs_normal_data(self):
        """
         Return the data
        """
        return [x for x in self.items if x['Page'] in ['Normal']]

