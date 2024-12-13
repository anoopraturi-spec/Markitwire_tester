import fileinput
import pprint

class SearchParser(object):

    def __init__(self):
        self.state = 'new'
        self.params = []
        self.rows = []

    def check_new_row(self, details):
        if details == 'Search result row':
            self.rows.append({})
            self.state = 'row'
            return True
        else:
            return False

    def process_line(self, details):
        if self.state == 'new':
            self.search_procedure = details.split(': ')[1] # hopefully there's no ': ' in the name
            self.state = 'params'
        elif self.state == 'params':
            if not self.check_new_row(details):
                field, value = details.split(" = ") # fragile may fail if " = " is a value
                self.params.append((field, value))
        else:
            assert self.state == 'row'
            if not self.check_new_row(details):
                if details == 'Search end':
                    self.state = 'done'
                    self.params = tuple(self.params)
                else:
                    if details != 'Truncating results':
                        field, value = details.split(" = ") # fragile may fail if " = " is a value
                        self.rows[-1][field] = value

def parse(logfile):
    all_parsers, thread_parsers = [], {}
    for line in logfile:
        if line.startswith('TRC-PDP-SEARCH'):
            facility, threadid, time, details = line.split('|')
            details = details.strip("\n")
            location, details = details.split(' - ')
            assert facility == 'TRC-PDP-SEARCH'
            if threadid not in thread_parsers or thread_parsers[threadid].state == 'done':
                trace('Creating new thread parser for thread {}'.format(threadid))
                thread_parsers[threadid] = SearchParser()
                all_parsers.append(thread_parsers[threadid])
            thread_parsers[threadid].process_line(details)
    return all_parsers

def trace(s):
    if options.trace:
        print s

def main(logfile):
    parsers = parse(logfile)
    import pyscal.searches
    d = pyscal.searches.searches
    for parser in parsers:
        assert parser.state == 'done' # All ought to be done at the end
        trace('Adding new record for search {}'.format(parser.search_procedure))
        key = (parser.search_procedure, parser.params)
        d[key] = parser.rows
    # This is all a bit hairy as we're trying to write to a module
    # that we've imported
    del pyscal.searches.searches
    f = open(pyscal.searches.__file__, 'w')
    f.write('"""Auto-generated file')
    f.write("""\
To update this file run you need to run a tms server with the logging
facility PDP-SEARCH turned on, then do whatever in order to make the
server run the searches you're interested in. The run

$ python py_srcroot/codegen/pdp-search.py tms_logfile

where tms_logfile is the filename of a tms server log file. This will
update py_srcroot/searches.py by appending any new searches.
""")
    f.write('"""\n')
    printer = pprint.PrettyPrinter()
    f.write('searches =\\\n{}'.format(printer.pformat(d)))
    f.close()

if __name__ == "__main__":

    from optparse import OptionParser
    parser = OptionParser(description = __doc__, usage = "Usage: %prog [options]")
    parser.add_option('-v', '--trace', action='store_true', default=False, help='Verbose mode')
    (options, args) = parser.parse_args()

    main(fileinput.input(args))
