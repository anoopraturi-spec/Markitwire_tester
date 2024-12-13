from pyapi.util import APITestSession

"""Loop forcing SyncRefreshes against a tms_server
"""

def SendTelemetryCommand(command, loop=True):

    # Process command line
    from optparse import OptionParser

    parser = OptionParser(usage='Usage:\n\t %prog username [options]', description=__doc__)
    parser.add_option('-p', '--password', action='store', dest='password', help='Password for API login (defaults to username)')
    parser.add_option('-s', '--server', action='store', dest='server', default=None, help='TMS server hostname:port (by default attempts to connect to your local dev server)')
    parser.add_option('-v', '--verbose', action='store_true', dest='verbose', help='Verbose output')

    (options, args) = parser.parse_args()
    if len(args) < 1:
        parser.error("No user name given")
    username = args[0]

    if options.password is None:
        options.password = username

    # Login
    session = APITestSession(host=options.server)
    session.Login(username, options.password)

    telemXml = '<TelemetryCommand><Command>%s</Command><Data/></TelemetryCommand>' % command
    cont = True
    while cont:
        if options.verbose:
            print 'sending...'
        resultXml = session.SendTelemetry(telemXml)
        if options.verbose:
            print resultXml
        cont = loop

if __name__ == "__main__":
    SendTelemetryCommand('SynchronousRefresh')

