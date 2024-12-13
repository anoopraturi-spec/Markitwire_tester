from pyapi.util import APITestSession
import sys
from lxml import etree

"""Produce deal list xml with the latest DVHs for a list of trade ids
"""

if __name__ == "__main__":

    # Process command line
    from optparse import OptionParser

    parser = OptionParser(usage='Usage:\n\t %prog username [options] filenames', description=__doc__)
    parser.add_option('-d', '--delimiter', action='store', dest='separator', default='\n', help='Trade id delimiter (default newline)')
    parser.add_option('-o', '--output_suffix', action='store', dest='output_suffix', default='.deal.xml', help='Specify output filename suffix (defaults to .deal.xml)')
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
    if options.verbose:
        print 'Logging in'
    session = APITestSession(host=options.server)
    session.Login(username, options.password)
    if options.verbose:
        print 'Logged in'

    for filename in filenames:
        if options.verbose:
            print 'Processing %s' % filename
        xmldoc = etree.Element('deals')
        for tradeid in open(filename).read().split(options.separator):
            tradeid = tradeid.strip()
            if len(tradeid) == 0:
                continue
            if options.verbose:
                print 'Processing trade id ' + tradeid
            try:
                dvh = session.DealGetVersionHandle(int(tradeid), -1, -1, -1)
                if options.verbose:
                    print 'dvh is ' + str(dvh)
                elem = etree.Element('dvh')
                elem.text = dvh
                xmldoc.append(elem)
            except Exception, e:
                sys.stderr.write('Error processing trade id ' + str(tradeid))
                sys.stderr.write(str(e))

        output_filename = filename + options.output_suffix
        output = open(output_filename, 'w')
        output.write(etree.tostring(xmldoc))

        del xmldoc
