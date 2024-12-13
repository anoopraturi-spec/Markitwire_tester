from pyapi.util import *

import unittest
import os
import sys
import string
from swig_pyapi import SWML_RECOMMENDED
from pyapi.test.api.nonfunctional.util import PurgeDealFromCaches

GlobalSessions = []

def main(user, password, dealSwml, verbose, dvh, dealId, major, version):

    assert dvh or dealId and major

    try:

        session = APITestSession()

        if verbose:
            print "Logging in user: " + user + " password " + password

        session.Login(user, password)
        GlobalSessions.append(session)

        if verbose:
            swmlType = dealSwml and 'SWDML' or 'SWML'
            if dvh:
                print "Getting %s for DVH %s" % (swmlType, dvh)
            else:
                print "Getting %s for trade %d  major version %d" % (swmlType, dealId, major)

        if not dvh:
            dvh = session.DealGetVersionHandle(dealId, major, -1, -1)

        if False:
            PurgeDealFromCaches(session, dvh)

        if verbose and dealId and major:
            print "DVH: " + dvh

        if dealSwml:
            print session.DealGetSWDML(version, dvh)
        else:
            print session.DealGetSWML(version, dvh)

    finally:
        for session in GlobalSessions:
            session.Logout()
            session.Disconnect()

if __name__ == "__main__":

    from optparse import OptionParser

    parser = OptionParser(usage = """\

%prog [options] <user> <dealId> <major version>
or
%prog [options] <user> <DVH>
""")

    parser.add_option('-d', '--dealSwml',
                      help = 'output as deal Swml',
                      action = 'store_true',
                      default = False)
    parser.add_option('-p', '--password',
                      help = 'user password (defaults to user name)')
    parser.add_option('-v', '--verbose', action='store_true',
                      help = 'display logging and dvh information',
                      default = False)
    parser.add_option('-V', '--version', help = 'request a specific swml version', default = SWML_RECOMMENDED)

    options, args = parser.parse_args()

    nargs = len(args)

    if nargs < 2:
        parser.error('Too few args')

    user = args[0]
    password = options.password or user
    dvh, dealId, major = None, None, None
    if nargs == 2:
        if len(args[1]) == 64:
            dvh = args[1]
        else:
            try:
                dealId = int(args[1])
                major = 1
            except:
                parser.error('only a dvh or integer dealId must be given')

    elif nargs == 3:
        try:
            dealId = int(args[1])
            major = int(args[2])
        except:
            parser.error('dealId and major are integers')

    else:
        parser.error('Too many args')

    main(user, password, dealSwml = options.dealSwml, verbose = options.verbose, dvh = dvh, dealId = dealId, major = major, version = options.version)


