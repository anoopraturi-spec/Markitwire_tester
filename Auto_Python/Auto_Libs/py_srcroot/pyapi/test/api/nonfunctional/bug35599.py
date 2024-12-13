"""Reproduces session hijacking issue.
Based on file attached to bug written by vpatel."""

import time
from threading import Thread

import swig_pyapi

from pyapi.util import APITestSession, PyAPITestCase, PyAPITestProgram
from pyapi.session import APIError
from test_common import disabled

class CountdownPoller(Thread):
    """Polls for about 10 seconds and then clean up the session"""

    def __init__(self, user, pwd):
        super(CountdownPoller, self).__init__()
        self.user = user
        self.pwd = pwd
        self.exceptions_ignored = []
        self.success = False

    def run(self):
        try:
            session = self.DoLogin()
        except APIError, e:
            if e.return_code == swig_pyapi.SWERR_LoginLimitReached:
                # this is the code we expect
                self.exceptions_ignored.append(e)
                self.success = True
            else:
                raise
        else:
            # login successful
            for i in xrange(10):
                # wait to make sure we won't get logged out
                time.sleep(1)
                session.Poll(1,1)
            session.Logout()
            session.Disconnect()
            self.success = True

    def DoLogin(self):
        aSession =  APITestSession()
        aSession.Login(self.user, self.pwd)
        return aSession

class Bug35599Test(PyAPITestCase):
    @disabled('test/api/nonfunctional/bug35599.py disabled, pending Bug 35599 fix')
    def testBug35599(self):
        threadA = CountdownPoller('bug35599', 'bug35599')
        threadB = CountdownPoller('bug35599', 'bug35599')

        threadA.start()
        threadB.start()

        threadA.join()
        threadB.join()

        self.assertTrue(threadA.success)
        self.assertTrue(threadB.success)

        # we want just one SWERR_LoginLimitReached
        self.assertEquals(len(threadA.exceptions_ignored+threadB.exceptions_ignored), 1)

if __name__ == "__main__":
    PyAPITestProgram()
