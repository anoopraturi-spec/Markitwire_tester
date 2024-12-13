"""Submit SWBML trades(s) via the API using pyapi.
"""

import sys

from pyapi.util import GetSession, CleanSessions

if __name__ == "__main__":

    # Parse command line
    from optparse import OptionParser

    parser = OptionParser(usage='%prog [options] swbml_files...', description=__doc__)
    parser.add_option('--sender', dest='sender', default='swbml_test', help='(default %default)')
    parser.add_option('--receiverA', dest='receiverA', default='swbml_recv_1A', help='(default %default)')
    parser.add_option('--receiverB', dest='receiverB', default='swbml_recv_1B', help='(default %default)')
    parser.add_option('--no-readdress', action='store_true', default=False, dest='no_readdress')
    parser.add_option('--hostname', dest='hostname')
    parser.add_option('--strategy', action='store_true', dest='strategy')
    (options, args) = parser.parse_args()

    if options.hostname is not None:
        from os import setenv
        setenv('SW_UNIT_TEST_HOST', options.hostname)

    # Importing sampler is expensive (it loads the API) so defer until
    # now so that errors in command line options and requests for --help
    # are free
    import sampler

    sender = GetSession(options.sender)
    receiverA = GetSession(options.receiverA)
    receiverB = GetSession(options.receiverB)
    processor = sampler.SampleProcessor(args)

    try:
        if options.strategy:
            processor.ProcessBrokeredStrategies(sender, receiverA, receiverB)
        else:
            processor.ProcessSWBMLSamplesSubmitOnly(sender, receiverA, receiverB, options.no_readdress)
    finally:
        CleanSessions()
