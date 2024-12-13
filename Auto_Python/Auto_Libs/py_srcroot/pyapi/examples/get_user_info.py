#! /usr/bin/env python

import sys

from pyapi.util import APITestSession, LoadConfigFile

def usage():
    print """usage:
    %s username [password]""" % sys.argv[0]

def formatBooks(books):
    return str(books)

def formatLEs(LEs):
    retval = '\n'
    for legalEntity in LEs:
        retval += '\tLong Name = %s\n' % legalEntity.longName
        retval += '\tBIC       = %s\n' % legalEntity.bic
    return retval

def main(host, username, password):

    session = APITestSession(host, verbose=True)
    session.Login(username, password)

    print 'Logged in as "%s"' % username
    print
    print 'Participant ID = "%s"' % session.participantId
    print 'User ID = "%s"' % session.userId
    print 'Username = "%s"' % session.userName
    print 'Books = %s' % formatBooks(session.books)
    print 'Legal Entities = %s' % formatLEs(session.legalEntities)

    session.Logout()
    session.Disconnect()

if __name__ == "__main__":
    host = 'localhost:%s' % LoadConfigFile('tms_server.ini')['/transport/external/port']
    try:
        username = password = sys.argv[1]
        if len(sys.argv) > 2:
            password = sys.argv[2]
    except:
        usage()
        sys.exit(-1)
    main(host, username, password)
