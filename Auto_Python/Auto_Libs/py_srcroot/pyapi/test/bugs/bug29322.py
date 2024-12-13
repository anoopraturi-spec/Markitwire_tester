""" API test script for Bug 29322 """

from pyapi.util import *
from pyapi.deal import CompleteDirectDeal
from pyapi.swxml import ReaddressDirectDeal, PrivateData

# InteroperabilitySuperUser is permissioned to work on behalf of user 'bug29322' and 'bug29322_2'

class TestBug29322(PyAPITestCase):

    def setUp(self):
        self.su = APITestSession()
        self.sender = APITestSession()
        self.receiver = APITestSession()

    def tearDown(self):
        self.su.Disconnect()
        self.sender.Disconnect()
        self.receiver.Disconnect()

    def GetDealXml(self, sender, receiver):
        # Load deal and readdress it.
        xml = self.readSrcFile(
                       "sample_trades/valid/swdml/4.2/SingleCurrencyInterestRateSwap/o_IRS_EUR_2000_ISDA.xml.swdml.xml")
        xml = ReaddressDirectDeal(xml, sender, receiver)
        return xml

    def testLoginLogout(self):
        """ check login and logout of the superuser """

        self.su.LoginOnBehalf('InteroperabilitySuperUser', 'InteroperabilitySuperUser', 'bug29322')
        self.su.Logout()
        self.su.LoginOnBehalf('InteroperabilitySuperUser', 'InteroperabilitySuperUser', 'bug29322')
        self.su.Logout()

    def testWorkOnBehalf(self):
        """ superuser affirms and release an ongoing trade between 2 parties """

        self.sender.Login('bug29322', 'bug29322')
        receiverId = 'bug29322_2'
        self.receiver.Login(receiverId, receiverId)

        # sender submits new deal and gets the deal id
        deal = self.GetDealXml(self.sender, self.receiver)
        pd = PrivateData(self.sender)
        dvh = self.sender.SubmitNewDirectDeal(deal, pd, self.receiver, "")

        dealId = self.sender.waitFor({'dvh': dvh})['dealId']

        # make sure the receiver has received the deal
        dvh = self.receiver.waitFor({'contractState': 'New', 'newStateStr': 'Pending', 'dealId': dealId})['dvh']

        # receiver logs out, then InteroperabilitySuperUser picks up, affirms and releases on behalf of the receiver
        self.receiver.Logout()
        self.su.LoginOnBehalf('InteroperabilitySuperUser', 'InteroperabilitySuperUser', receiverId)
        rcvPd = PrivateData(self.su)
        dvh = self.su.DealPickup(dvh, rcvPd)
        dvh = self.su.DealAffirm(dvh, "", rcvPd, "affirmed by superuser")
        dvh = self.su.DealRelease(dvh, rcvPd)

        # check that sender receives the Done notification
        dvh = self.sender.waitFor({'newStateStr': 'Done', 'newState': swig_pyapi.SWDS_AffirmedDeal, 'dealId': dealId})['dvh']
        self.sender.DealRelease(dvh, pd)

        # check that InteroperabilitySuperUser receives the Released notification
        self.su.waitFor({'newStateStr': 'Released', 'dealId': dealId})

        self.su.Logout()
        self.sender.Logout()

    def testWorkOnBehalfOfLocked(self):
        """ superuser receives a trade while working on behalf of a locked account, and takes it all the way to release """

        # check bug29322_locked is really locked
        self.assertAPIError(self.su.Login, ('bug29322_locked', 'bug29322_locked'), swig_pyapi.SWERR_AccountLocked)

        # Create and take the deal to Released
        self.sender.Login('bug29322', 'bug29322')
        self.su.LoginOnBehalf('InteroperabilitySuperUser', 'InteroperabilitySuperUser', 'bug29322_locked')
        deal = self.GetDealXml(self.sender, self.su)
        CompleteDirectDeal(self.sender, self.su, deal)
        self.su.Logout()
        self.sender.Logout()

    def testLoginOnBehalfErrors(self):
        # Wrong (but well-formed) user id. Note that tests against
        # malformed parameters are already done in param_check.py
        self.assertAPIError(self.su.LoginOnBehalf, ('unknown user id', 'password', 'bug29322'), swig_pyapi.SWERR_WrongUsernameOrPassword)

        # Work on behalf of an inactive user
        self.assertAPIError(self.su.LoginOnBehalf, ('InteroperabilitySuperUser', 'InteroperabilitySuperUser', 'bug29322_inactive'), swig_pyapi.SWERR_OnBehalfAccountInactive)

        # bug29322 is not permissioned to work on behalf of InteroperabilitySuperUser
        self.assertAPIError(self.su.LoginOnBehalf, ('bug29322', 'bug29322', 'InteroperabilitySuperUser'), swig_pyapi.SWERR_WrongUsernameOrNotPermissioned)

        # UnknownUsername does not correspond to an existing account
        self.assertAPIError(self.su.LoginOnBehalf, ('InteroperabilitySuperUser', 'InteroperabilitySuperUser', 'UnknownUsername'), swig_pyapi.SWERR_WrongUsernameOrNotPermissioned)

        ### Wrong password
        self.assertAPIError(self.su.LoginOnBehalf, ('InteroperabilitySuperUser', 'invalid password', 'bug29322'), swig_pyapi.SWERR_WrongUsernameOrPassword)
        # One regular login to reset number of wrong login attempts
        try:
            self.su.LoginOnBehalf('InteroperabilitySuperUser', 'InteroperabilitySuperUser', 'bug29322')
            self.su.Logout()
        except APIError, ex:
            pass

        # check we get 'Already logged in' if we try to log on again
        self.su.LoginOnBehalf('InteroperabilitySuperUser', 'InteroperabilitySuperUser', 'bug29322')
        self.assertAPIError(self.su.LoginOnBehalf, ('InteroperabilitySuperUser', 'InteroperabilitySuperUser', 'bug29322'), swig_pyapi.SWERR_AlreadyLoggedIn)
        self.su.Logout()


if __name__ == "__main__":
    PyAPITestProgram()

