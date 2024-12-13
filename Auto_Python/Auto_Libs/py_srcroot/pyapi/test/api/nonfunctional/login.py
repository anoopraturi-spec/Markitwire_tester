"""Non functional tests for SW_Login"""

from time import time, sleep

from pyapi.util import PyAPITestCase, GetConfigFilePath, sessions, AssertAPIError
import util
import swig_pyapi
from pyapi.test.api.nonfunctional.util import run_test_processes
dir_suffix = '_login'

class TestLogin(PyAPITestCase):

    __users = {'user': 'nonfunctional_login'}

    def testRateLimit(self):
        print "starting testRateLimit"
        LogonRate = int(filter(lambda line: 'LogonRate' in line,
                           open(GetConfigFilePath('pyapi.ini')))[0].\
                             split('=')[1].strip())

        # First login
        t1 = time()
        t_start = t1
        users = {}
        self.loginUsers(self.__users)
        user = self.user

        # Each of next 10 logins should be delayed
        for _ in xrange(10):
            user.Logout()
            # Login itself takes some time that might use up
            # the rate interval, so check time between before
            # previous Login and after current Login
            t0, t1 = t1, time()
            user.Login(*2*[self.__users['user']])
            # Time is rounded down to seconds
            self.assertGreater(time()-t0, (LogonRate-1))

        # Verify the rate
        self.assertGreater(time()-t_start, 10*(LogonRate-1))
        print "end testRateLimit"

    def testMaxConnections(self):
        print "starting testMaxConnections"
        self.setupIniFile(dir_suffix, client={'MaxConnections': '1'})

        # Login first user
        self.loginUsers(self.__users)

        # Second attempt to connect should fail
        with AssertAPIError(swig_pyapi.SWERR_LoginLimitReached):
            sessions.session_cls()
        print "end testMaxConnections"

    def testClientVersion(self):
        print "starting testClientVersion"
        self.setupIniFile(dir_suffix, sections={'[/Debug]': {'Version': 'WRONG_VERSION'}})
        v = swig_pyapi.SW_GetLibraryVersionEx()[1]
        if v != 'WRONG_VERSION':
            print ("warning - skipping TestLogin.testClientVersion gracefully "
                   "because /Debug/Version overriding doesn't work"
                   "(swig_pyapi.SW_GetLibraryVersionEx() returned '%s'" % v)
            return
        with AssertAPIError(swig_pyapi.SWERR_SoftwareMismatch):
            self.loginUsers(self.__users)
        sleep(601)
        # Check it again after host ban timeout
        with AssertAPIError(swig_pyapi.SWERR_SoftwareMismatch):
            self.loginUsers(self.__users)
        print "end testClientVersion"

if __name__ == "__main__":
    run_test_processes(TestLogin)
