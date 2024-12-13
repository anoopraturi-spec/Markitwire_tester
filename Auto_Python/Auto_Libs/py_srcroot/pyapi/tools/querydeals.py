from pyapi.util import *
from pyapi.swxml import EvalXPath, Parse

import os
import sys
import string
import csv
import random

class ResultsCollector(object):
    def __init__(self):
        self.done = False
        self.results = []
        self.dvhs = []

    def _callback(self, arg):
        if int(arg['error']) != 0:
            print 'error occurred: %s' % (arg['error'])
            raise Exception()
        print '.',
        sys.stdout.flush()
        xml = Parse(arg['result'])
        print
        self.results.extend([(int(EvalXPath(d, 'fpml:tradeId')[0].text),
                              int(EvalXPath(d, 'swml:swTradeVersionId')[0].text),
                              int(EvalXPath(d, 'fpml:side')[0].text))
                                    for d in EvalXPath(d, '//fpml:QueryRow')])
        values = lambda name: (el for el in EvalXPath(xml, "//swml:swTemplatedField[@id='%s']/text()" % name))
        self.dvhs.extend(zip(values('DVH'), values('Product')))

        self.done = arg['result'].find('<ResultBatch>Complete</ResultBatch>') != -1

    def callback(self, arg):
        try:
            self._callback(arg)
        except:
            from traceback import print_exc
            print_exc()

def main(argv):
    Sessions = []
    try:
        if len(argv) < 5:
            sys.exit("querydeals.py <host> <user> <password> <filename> <split> [<startDate YYYYMMDDhhmmss>]")
        session = APITestSession(argv[0])
        print 'Using API version %s' % session.GetLibraryVersionEx()
        print 'Logging in user %s' % argv[1] + ' password ' + argv[2]
        session.Login(argv[1],  argv[2])
        print 'Logged in'
        Sessions.append(session)
        startDate = '20010101000001'
        if len(argv) == 6:
            startDate=argv[5]
        query = '<SinkQuery><ActivityStartDate>%s</ActivityStartDate><ExtendedInfo>1</ExtendedInfo><activityType>All</activityType><ResultBatchSize>500</ResultBatchSize></SinkQuery>' % startDate
        rc = ResultsCollector()
        print 'Query started'
        session.QueryDeals(query, rc.callback)
        while not rc.done:
            session.Poll(200, 200)

        print '\nQuery completed, found %s deals' % len(rc.results)

        if len(rc.results) > 0:
            # shuffle to make sure all workers get equal chance of new deals in a refresh query
            random.shuffle(rc.results)
            split = int(argv[4]) if len(argv) == 5 else 1

            if split != 1:
                print 'Splitting output to %i files' % split

            k = (len(rc.results) - 1) / split + 1
            d = (len(rc.dvhs) - 1) / split + 1
            for n in range(1, split + 1):
                csvWriter = csv.writer(open('%s%i.csv'%(argv[3], n), 'w'))
                csvWriter.writerows(row for row in rc.results[:k])
                rc.results = rc.results[k:]

                csvWriter = csv.writer(open('%s_new%i.csv'%(argv[3], n), 'w'))
                csvWriter.writerows(row for row in rc.dvhs[:k])
                rc.dvhs = rc.dvhs[k:]
    finally:
        for session in Sessions:
            session.Logout()
            session.Disconnect()

if __name__ == "__main__":
    main(sys.argv[1:])
