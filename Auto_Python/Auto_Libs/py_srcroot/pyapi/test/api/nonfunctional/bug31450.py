"""Test the SigHUP functionality when the config file is updated"""
from pyapi.util import PyAPITestCase, PyAPITestProgram
from pyapi.swxml import GetValue
from pyapi.mwxml.mwTelemetryCommand import TelemetryCommand

import re
import os
import time

NUM_TESTS = 50 # Number of HUP's to try
NUM_TRYS = 10  # Try up to 10 times

class SighupTest(PyAPITestCase):

    users = {'user': 'SIGHUP_USER'}

    def testHup(self):

        # Get the tms process id(s) from the sessions host
        port = self.user.host.split(':')[1]
        pid = os.popen('pgrep -f "tms_server -I %s"' % port).read().strip()
        if not pid or pid == '':
            print 'Skipping HUP test - no tms server found on port %s' % port
            return

        self.user.Poll(100, 10)

        # Query tms for its ini file path
        resultXML = self.user.SendTelemetry(TelemetryCommand('ReadConfigValue', '/Env/IniPathname'))
        ini_path = GetValue(resultXML, 'TelemetryResults')

        with open(ini_path, "r") as fh:
            ini_text = re.sub('SigHUPTestValue=(.*)', 'SigHUPTestValue=%d', fh.read())

            # Loop round, update the config file before sending a telem message to the server
            for i in range(NUM_TESTS):
                with open(ini_path,'w') as fh:
                    fh.write(ini_text % i)

                os.kill(int(pid), 1) # Send the hup signal
                # Send the telem message and check the value
                expected = '<TelemetryResults>%d</TelemetryResults>' % i
                for n in range(NUM_TRYS):
                    time.sleep(10)
                    result = self.user.SendTelemetry(TelemetryCommand('ReadConfigValue', '/Test/SigHUPTestValue'))
                    if result == expected:
                        break
                self.assertEqual(result, expected)

if __name__ == "__main__":
    PyAPITestProgram()
