"""API test script for notifications"""

from notifications import *
from pyapi.util import PyAPITestProgram
from direct import GetDirectUsers
import eactions

class TestExerciseNotifications(TestNotifications):
    def getUserPrefix(self):
        return 'ONNHU'

    def runPermutation(self, actionSequence):
        logger.info("Permutation: " + str(actionSequence))
        userPrefix = self.getUserPrefix()
        self.completeDirectDeal(GetDirectUsers(userPrefix, actionSequence), actionSequence = actionSequence)

def defineTests():
    DefineTests(eactions.tests, TestExerciseNotifications, 1, 1)

if __name__ == "__main__":
    defineTests()
    PyAPITestProgram()

