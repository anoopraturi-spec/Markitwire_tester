"""A minimal API example - logs a user in and out"""

# Bring in the api wrappers and pyapi.*
from pyapi.util import *

# A test class is one that derives from PyAPITestCase
class MyTestClass(PyAPITestCase):


    # Change this to the user to login.
    # When writing a real unit test, you must create users for the tests.
    users = {'sender': 'Foobar A',
             'receiver': 'Foobar B'}

    # Any method whose name starts with "test" is run by the unit test
    # framework. You can split your tests up as you see fit.
    def testSomething(self):
        # we can access sessions as attributes of self e.g.:
        #     self.sender.participantId -> Participant id
        #     self.receiver.userId        -> User id
        #     self.receiver.userName      -> User long name
        #     self.sender.books         -> Permissioned books
        #     self.sender.legalEntities -> LE's

        # read sample trade xml
        xml = self.readSrcFile('/sample_trades/valid/swdml/3.0/Swaption/SWAPTION_USD_BUY_PAYERS.xml.swdml.xml')
        # TODO: Add your own tests here

        # We can wait for specific notification. Note you have to pass an id/dvh to wait like this.
        # n = self.sender.waitFor({'dealId':12345, 'newStateStr': 'Released'})

        # or we can pop notifications one by one
        for n in self.sender.popNotifications(1000, 100):
            # deal with notifications
            #     dealId = n['dealId']
            pass


# If we are being run as a stand alone script, run the unit tests.
if __name__ == "__main__":
    PyAPITestProgram()

