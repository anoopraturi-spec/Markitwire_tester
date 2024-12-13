"""\
Some basic functions for formatting output."""

def pretty_print_table(table):
    """Print a table presented as a list of lists [ row1, ..., row_n ]"""

    def width(entry):
        return len(str(entry))

    def format_string(left, width, entry):

        w = str(width)
        if isinstance(entry, str):
            if left:
                s = '%-' + w + 's'
            else:
                s = '%' + w + 's'
        elif isinstance(entry, int):
            s = '%' + w + 'd'
        elif isinstance(entry, float):
            s = '%' + w + 'f'
        return s

    max_width = {}
    left = {}

    for row in table:
        for col, entry in enumerate(row):
            max_width[col] = max(width(entry), max_width.get(col, 0))
            left[col] = isinstance(entry, str)

    for row in table:
        s = ''
        for col, entry in enumerate(row):
            s += format_string(left[col], max_width[col] + 4, entry) % entry
        print s

def print_table_as_csv(table):

    for row in table:
        s = ','.join(str(col) for col in row)
        print s

def print_table(table, csv = False):

    if csv:
        print_table_as_csv(table)
    else:
        pretty_print_table(table)
