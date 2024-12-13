import unittest
import getpass
import sys
import time
import datetime
import argparse

import hktr_client
import envelope

from lxml import objectify

class HKTRClientTestCase(unittest.TestCase):

    def __init__(self, methodName, username, password, filename=None, add_envelope=False):
        unittest.TestCase.__init__(self, methodName)
        self.username = username
        self.password = password
        self.filename = filename
        self.add_envelope = add_envelope


    def test_hktr_client(self):
        filecontents = None
        filename = self.filename
        if filename == None:
            date = datetime.datetime.today().strftime('%Y%m%d')
            uniq_id = 'PY_%s' % int(time.time() * 100000 - 138300000000000)
            filename = 'treq-MARKITSE162T-%s-%s.csv' % (date, uniq_id)
            print 'Generating %s ...' % filename
            with open('treq-MARKITSE162T.csv.template') as template, \
                 open(filename, 'w') as out:
                for line in template.readlines():
                    line = line.replace('{{internal_id}}', uniq_id)
                    out.write(line)
        elif self.add_envelope:
            reports = [objectify.parse(open(filename))]
            filename, filecontents = envelope.add_envelope(envelope.get_reporting_party(reports[0]), reports)

        client = hktr_client.HKTRClient(self.username, self.password)
        print 'Uploading {}'.format(filename)
        client.login()
        client.run_upload(filename, filecontents)

        while True:
            rows = client.run_enquiry(uniq_id)
            status = rows[uniq_id]['Processing Status']
            print 'Processing Status: %s' % status
            assert status in ['In Progress', 'Finished', 'Rejected']
            if status != 'In Progress':
                if status == 'Rejected':
                    print 'Rejected, Reason: %s' % rows[uniq_id]['Error']
                elif status == 'Finished':
                    print 'Finished: %s reports rejected'  % rows[uniq_id]['No. of Request Rejected']
                    filename = rows[uniq_id]['Response File Filename']
                    with open(filename, 'w') as out:
                        print('Writing response file to %s ...' % filename)
                        out.write(rows[uniq_id]['Response File Contents'])

                return
            print 'Sleeping for 6 seconds ...'
            time.sleep(6)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('-u', '--username', action='store', default=getpass.getuser(),
                        help='Username for HKTR web site (default: current unix username)')
    parser.add_argument('-p', '--password', action='store', default='RBDC(vtrc9',
                        help='Password for HKTR web site (default: RBDC(vtrc9)')
    parser.add_argument('-f', '--filename', action='store', default=None,
                        help='Filename of file to uploaded (default: Generate one locally')
    parser.add_argument('-e', '--envelope', action='store_const', const=True, default=False,
                        help='Add an envelope and generate a name (default: No Envelope)')
    args = parser.parse_args()

    suite = unittest.TestSuite()
    suite.addTest(HKTRClientTestCase('test_hktr_client', args.username, args.password, args.filename, args.envelope))
    unittest.TextTestRunner().run(suite)

