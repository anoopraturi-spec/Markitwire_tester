from pyapi.util import *


class TestBug34292(PyAPITestCase):

    def setUp(self):
        self.session = APITestSession()

    def testSameName(self):
        """ short and long names are identical """

        # long name and short name are identical
        self.session.Login('bug34292_2', 'bug34292_2')
        try:
            self.session.Login('bug34292_2', 'bug34292_2')
        except APIError, ex:
            self.assertEqual(ex.return_code, swig_pyapi.SWERR_AlreadyLoggedIn)
        finally:
            self.session.Logout()

        self.session.Disconnect()

    def testDifferentName(self):
        """ short and long names are different """

        # long name 'Bug 34292'
        self.session.Login('bug34292', 'bug34292')
        try:
            self.session.Login('bug34292', 'bug34292')
        except APIError, ex:
            self.assertEqual(ex.return_code, swig_pyapi.SWERR_AlreadyLoggedIn)
        finally:
            self.session.Logout()

        self.session.Disconnect()

    def testOtherLoginErrors(self):
        """ a bit of extra testing on Login errors... """

        # Wrong (but well-formed) login.  Note that tests against
        # malformed parameters are already done in param_check.py
        self.assertAPIError(self.session.Login, ('unknown user id', 'password'), swig_pyapi.SWERR_WrongUsernameOrPassword)

        # Account locked
        self.assertAPIError(self.session.Login, ('bug34292_locked', 'bug34292_locked'), swig_pyapi.SWERR_AccountLocked)

        # Account inactive
        self.assertAPIError(self.session.Login, ('bug34292_inactive', 'bug34292_inactive'), swig_pyapi.SWERR_AccountInactive)

        ### Wrong password
        self.assertAPIError(self.session.Login, ('bug34292', 'invalid password'), swig_pyapi.SWERR_WrongUsernameOrPassword)
        # One regular login to reset number of wrong login attempts
        try:
            self.session.Login('bug34292', 'bug34292')
            self.session.Logout()
        except:
            pass


        self.session.Disconnect()


if __name__ == "__main__":
    PyAPITestProgram()

