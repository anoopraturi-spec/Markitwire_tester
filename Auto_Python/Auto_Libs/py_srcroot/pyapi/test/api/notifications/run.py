import sys
import os.path
import glob
import string
from pyapi.util import PyAPITestProgram
from optparse import OptionParser

def run():

    def get_module(name):
        return __import__(name, globals(), locals(), ['x'], -1)

    def name_number(name):

        n = "".join(c for c in name if c not in string.digits)
        d = int("0" + "".join(c for c in name if c in string.digits))
        return n, d

    def how_many(directory, name):
        wild = os.path.join(directory, name) + '*.py'
        test_module_names = glob.glob(wild)
        return len(test_module_names) - 1

    directory, calling_file = os.path.split(sys.argv[0])

    calling_module_name = calling_file[:-3]
    calling_module = get_module(calling_module_name)

    test_module_name, calling_module_number = name_number(calling_module_name)
    test_module = get_module(test_module_name)

    if calling_module_number:
        test_module.num_calling_modules = how_many(directory, test_module_name)
        test_module.calling_module_number = calling_module_number
        test_module.user_prefix = calling_module.user_prefix

    usage = "%prog [options] <normal unit test args>"
    parser = OptionParser(usage = usage)
    parser.add_option('-q', '--quiet', default = False, action = 'store_true',
                      help = 'Minimal output - passed to unittest runner')
    parser.add_option('--clean-active', default = False, action = 'store_true',
                      help = 'Remove all active trades belonging to test users - passed to pyapi.util')
    parser.add_option('-t', '--trace', default = False, action = 'store_true',
                      help = 'collate test data and dump in a python-readable format for further analysis')
    parser.add_option('-v', '--verbose', default = False, action = 'store_true',
                      help = 'Verbose output - passed to unittest runner')
    parser.add_option('-f', '--failfast', default = False, action = 'store_true',
                      help = 'Stop on first failure')
    parser.add_option('-o', '--output', dest="outputFile",
                  help = 'Output file - passed to unittest runner')
    (options, args) = parser.parse_args()

    if options.trace:
        trace_filename = calling_module_name + '_trace.log'
        test_module.trace_stream = open(trace_filename, 'w')

        import tracer
        tracer.dump_notification_names(test_module.trace_stream)

    test_module.trace = options.trace

    new_args = sys.argv[0:1]
    if options.quiet:
        new_args.append('--quiet')
    if options.verbose:
        new_args.append('--verbose')
    if options.failfast:
        new_args.append('--failfast')
    if options.clean_active:
        new_args.append('--clean-active')
    if options.outputFile:
        new_args.append('-o')
        new_args.append(options.outputFile)
    new_args += args

    test_module.defineTests()

    PyAPITestProgram(test_module, argv = new_args)
