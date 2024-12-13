"""Flush deals from the server cache.
"""

if __name__ == "__main__":

    # Parse command line
    from optparse import OptionParser

    parser = OptionParser(usage='%prog [options] pretty_ids...', description=__doc__)
    parser.add_option('--user', dest='user')
    parser.add_option('--password', dest='password')
    parser.add_option('--hostname', dest='hostname')
    (options, args) = parser.parse_args()

    if options.user is None:
        options.user = 'onb_swdml_send_1'
        options.password = 'onb_swdml_send_1'
    if options.hostname is not None:
        from os import setenv
        setenv('SW_UNIT_TEST_HOST', options.hostname)

    import swig_pyapi
    from pyapi.util import *
    from pyapi.test.api.nonfunctional.util import PurgeDealFromCaches

    if len(args) == 0:
        print 'Use --help for usage instructions'
    else:
        session = APITestSession()
        session.Login(options.user, options.password)
        for id in args:
            print 'Purging deal id %s....' % id
            dvh = session.DealGetVersionHandle(int(id), swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
            PurgeDealFromCaches(session, dvh)

