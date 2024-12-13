"""API test script for notifications"""

from notifications import *
from pyapi.util import PyAPITestProgram
from direct import GetDirectUsers
import mactions

class TestBackloadNotifications(TestNotifications):
    # Users 1 & 2 are AI, users 3 & 4 are PI
    def getUserPrefix(self):
        return 'ONNIM'

    def runPermutation(self, actionSequence):
        logger.info("Permutation: " + str(actionSequence))
        userPrefix = self.getUserPrefix()
        self.completeDirectDeal(GetDirectUsers(userPrefix, actionSequence), actionSequence = actionSequence, backload = True)

def defineTests():
    DefineTests(mactions.tests, TestBackloadNotifications, 1, 1)

if __name__ == "__main__":
    defineTests()
    PyAPITestProgram()

