"""Bug 41413 test case - tests getting notifications after logging out and logging in as different participant"""

from pyapi.util import *
from pyapi.swxml import ReaddressDirectDeal
from test_common import *

# MWDEV-23878 - Messages for one user may be processed by another user
class TestBug41413(PyAPITestCase):

    users = {'userA': 'bug41413A',
             'userB': 'bug41413B',
             'userC': 'bug41413C'}

    @disabled('Bug 41413 test case disabled, pending fix')
    def testBug41413(self, ALogout=False):
        self.userC.Logout() # we log in it later into userB session

        xml = self.readSrcFile('/sample_trades/valid/swdml/3.0/Swaption/SWAPTION_USD_BUY_PAYERS.xml.swdml.xml')
        xml = ReaddressDirectDeal(xml, self.userA, self.userB)

        self.userA.SubmitNewDirectDeal(xml, '<PrivateData/>', self.userB, '')
        if ALogout:
            self.userA.Logout()
        self.userB.Logout()

        # log in third participant in receiver's session
        self.userB.Login(self.users['userC'].userId, self.users['userC'].userId)

        # we shouldn't have any notifications here
        self.assertEqual([], list(self.userB.popNotifications(1000, 1000)))

    @disabled('Bug 41413 test case disabled, pending fix')
    def testBug41413_ALogout(self):
        self._testBug41413(ALogout=True)


if __name__ == "__main__":
    PyAPITestProgram()

