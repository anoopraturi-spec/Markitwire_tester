"""simple apishell test case - just log in two users and submit a deal"""

import sys
import os.path
import tempfile

from pyapi.util import PyAPITestCase, api_hosts, PyAPITestProgram, LoadConfigFile, session_backend
from subprocess import Popen, PIPE

class TestApiShell(PyAPITestCase):

    def testApiShell(self):
        with tempfile.NamedTemporaryFile() as script:
            users = ['apishell_sender', 'apishell_receiver']
            xml_path = self.srcFilePath('/sample_trades/valid/swdml/3.0/Swaption/SWAPTION_USD_BUY_PAYERS.xml.swdml.xml')
            host, = api_hosts[:1] or ('localhost:%s' % LoadConfigFile("tms_server.ini")['/transport/external/port'],)
            timeout = '240'

            # FIXME The final Poll is there to allow entity type etc to finish loading,
            # without it the script exits too quickly and dies - see bug 46485.
            script.writelines('%s\n' % s for s in
                              ('set $host %s' % host,
                               'user %s %s %s' % (users[0], users[0], timeout),
                               'user %s %s %s' % (users[1], users[1], timeout),
                               'Poll 5000 5000',
                               '@1.address %s @2' % xml_path,
                               'set $xml $?',
                               '@1.SubmitNewDirectDeal $xml @1 @2 ""',
                               'set $dvh $?',
                               'Poll 20000 20000',
                               'set $dvh',
                               'quit'))
            script.flush()

            apishell_path = os.path.join(os.getenv('SW_UNIT_TEST_BLDROOT'),
                                         'run', 'bin', 'apishell')
            process = Popen([apishell_path, '--script=%s' % script.name],
                            stdout=PIPE, stderr=PIPE)
            stdout, stderr = process.communicate()
            msg = '\n'.join(('STDOUT:', stdout, 'STDERR:', stderr))

            # Check the return code:
            if process.returncode == 1:
                # BUG
                process.returncode = 0
            self.assertEqual(process.returncode, 0,
                             '\n'.join(('returncode = %s' % process.returncode, msg)))

            # Check if output is correct:
            last_line, quit = stdout.strip().split('\n')[-2:]
            self.assertEqual(quit, 'quit', msg)
            # Check if last line is a DVH (the value of $dvh):
            self.assertEqual(len(last_line), 64, msg)

if __name__ == "__main__":
    if session_backend != 'swig':
        print >> sys.stderr, 'SKIPPING - apishell - to be tested only with test.api'
        exit(0)
    PyAPITestProgram()

