"""SW_ChangePassword test cases"""

import swig_pyapi
from pyapi.util import *
from test_common import *
from random import randint
from time import sleep

class TestBug41081(PyAPITestCase):
    users = {'user': 'bug41081'}

    def _revertPassword(self, currentPassword, sleep_interval=3):
        # fill password history with different passwords:
        rand = randint(1,10000000)
        def change(nextPassword):
            # NOTE: MinTimeBetweenAuthDataChange has been set to 3 by examples/db_ops.SetUserAttribute
            #       (it is 60 by default)
            sleep(sleep_interval)
            try:
                self.user.ChangePassword(self.user.userName, currentPassword,
                                         nextPassword)
            except:
                self.lastPassword = currentPassword
                raise
        for i in xrange(13):
            nextPassword = 'next_pasword_%s_%s' % (rand, i)
            change(nextPassword)
            currentPassword = nextPassword
        change(self.user.userName)

    def testBug41081(self):
        new_password = 'some_new_password_%s' % randint(1,1000)
        try:
            # Should fail with different user name
            self.assertAPIError(self.user.ChangePassword, ('bug31540send', 'bug41081', new_password),
                                swig_pyapi.SWERR_WrongUsernameOrPassword)
        except AssertionError, e:
            if getattr(e, 'no_fail'):
                # Revert password in case changing succeeded. This part can be removed after fixing Bug 41081.
                self._revertPassword(new_password)
            raise

        # make sure changing password works
        userName = self.user.userName

        self.user.ChangePassword(userName, userName, new_password)
        self.user.Logout()
        self.user.Login(userName, new_password)

        self._revertPassword(new_password)
        self.user.Logout()
        self.user.Login(userName, userName)

    # Fails on multiple server test runs
    @disabled('Fails on multiple server test runs')
    def testBug41083(self):
        self.assertAPIError(self._revertPassword, (self.user.userName, 0), swig_pyapi.SWERR_PasswordRecentlyChanged)
        self._revertPassword(self.lastPassword) # self.lastPassword is set by exception handler in _revertPassword

if __name__ == '__main__':
    PyAPITestProgram()
