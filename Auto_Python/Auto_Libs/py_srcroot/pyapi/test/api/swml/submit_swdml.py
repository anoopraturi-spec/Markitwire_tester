"""Submit SWDML trades(s) via the API using pyapi.
"""

import sys

from pyapi.test.api.swml.sampler import RunType
from pyapi.test.api.swml.allcase import TestSWMLAllCase
from pyapi.util import GetSession, CleanSessions

if __name__ == "__main__":

    # Parse command line
    from optparse import OptionParser

    parser = OptionParser(usage='%prog [options] swdml_files...', description=__doc__)
    parser.add_option('--sender', dest='sender')
    parser.add_option('--receiver', dest='receiver')
    parser.add_option('--incoming', dest='incoming')
    parser.add_option('--intermediary', dest='intermediary')
    parser.add_option('--no-readdress', action='store_true', dest='no_readdress')
    parser.add_option('--novate', action='store_true', dest='novate')
    parser.add_option('--backloadnovate', action='store_true')
    parser.add_option('--newremainingLE', dest='newremainingLE')
    parser.add_option('--primebroker', action='store_true', dest='primebroker')
    parser.add_option('--otcsummary', action='store_true', dest='otcsummary')
    parser.add_option('--hostname', dest='hostname')
    parser.add_option('--remaining-novate', action='store_true', dest='remaining_novate')
    parser.add_option('--partial', action='store_true', dest='partial')
    (options, args) = parser.parse_args()

    if options.sender is None:
        options.sender = 'onb_swdml_send_1'
    if options.receiver is None:
        options.receiver = 'onb_swdml_rcv_1'
    if options.no_readdress is None:
        options.no_readdress = False
    if not options.newremainingLE:
        options.newremainingLE=None
    if options.hostname is not None:
        from os import setenv
        setenv('SW_UNIT_TEST_HOST', options.hostname)
    runType = RunType.RT_NORMAL
    if options.novate is None:
        options.novate = False

    for (option, required_user, run_type) in (\
              ('novate', 'incoming', RunType.RT_NOVATE),
              ('remaining_novate', 'incoming', RunType.RT_REMAININGNOVATE),
              ('backloadnovate', 'incoming', RunType.RT_BACKLOADNOVATE),
              ('primebroker', 'intermediary', RunType.RT_PRIMEBROKER),
              ('otcsummary', 'incoming', RunType.RT_OTCSUMMARY)):
        if getattr(options, option) and not getattr(options, required_user):
            for k, v in TestSWMLAllCase.swdml_users(RUNTYPE=run_type).iteritems():
                if v:
                    setattr(options, k, v)

    for attr in ('sender', 'receiver', 'incoming', 'intermediary'):
        if getattr(options, attr):
            setattr(options, attr, GetSession(getattr(options, attr)))


    # Importing sampler is expensive (it loads the API) so defer until
    # now so that errors in command line options and requests for --help
    # are free
    import sampler

    processor = sampler.SampleProcessor(args)

    try:
        if options.backloadnovate:
            processor.ProcessBackloadAndNovateSamples(options.sender, options.receiver, options.incoming,
                                                      options.newremainingLE, options.no_readdress)
        elif options.otcsummary:
            processor.ProcessOTCSummarySamples(options.sender, options.receiver, options.incoming,
                                               options.no_readdress)
        else:
            processor.ProcessSWDMLSamplesSubmitOnly(options.sender, options.receiver, options.no_readdress, options.incoming,
                                                    options.intermediary, options.newremainingLE, options.partial)
    finally:
        CleanSessions()

