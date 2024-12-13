from pyapi.util import APITestSession

"""Take a list of dvhs and declear the associated trades
"""

if __name__ == "__main__":

    # Process command line
    from optparse import OptionParser

    parser = OptionParser(usage='Usage:\n\t %prog username [options] filenames', description=__doc__)
    parser.add_option('-d', '--delimiter', action='store', dest='separator', default='\n', help='Trade id delimiter (default newline)')
    parser.add_option('-p', '--password', action='store', dest='password', help='Password for API login (defaults to username)')
    parser.add_option('-s', '--server', action='store', dest='server', default=None, help='TMS server hostname:port (by default attempts to connect to your local dev server)')
    parser.add_option('-v', '--verbose', action='store_true', dest='verbose', help='Verbose output')

    (options, args) = parser.parse_args()
    if len(args) < 1:
        parser.error("Not enough arguments given")
    username = args[0]
    filenames = args[1:]

    if options.password is None:
        options.password = username

    # Login
    session = APITestSession(host=options.server)
    session.Login(username, options.password)

    for filename in filenames:
        if options.verbose:
            print 'Processing %s...' % filename
        input = open(options.filename)
        dealListXML = input.read()
        resultXML = session.DealAllowDeClearingEx(dealListXML)
        if options.verbose:
            print resultXML
