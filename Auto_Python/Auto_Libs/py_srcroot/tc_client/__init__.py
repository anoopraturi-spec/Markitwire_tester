#
# tc_client module
#

import sys, _tc_client

class TCCStream(object):
    """ simple stream class to redirect python's output """
    def close(self):
        return None

    def isatty(self):
        return False

    def write(self, s):
        _tc_client.std_cout(s)

    def writelines(self, lines):
        for i in lines:
            self.write(i)

    def flush(self):
        pass

sys.stdout = TCCStream()
sys.stderr = TCCStream()

