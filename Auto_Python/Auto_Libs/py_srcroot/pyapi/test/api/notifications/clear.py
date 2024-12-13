"""API test script for notifications"""

from pyapi.util import *
from notifications import *
import cactions

class TestClearingNotifications(TestNotifications):
    def getUserPrefix(self):
        return 'ONNAI'

    def runPermutation(self, actionSequence):
        logger.info("Permutation: " + str(actionSequence))
        userPrefix = self.getUserPrefix()
        users = { "A1" : GetSession(userPrefix + PARTYA_USER_SUFFIX),
            "B1" : GetSession(userPrefix + PARTYB_USER_SUFFIX),
            "C1" : GetSession(userPrefix + CLEARINGHOUSE_USER_SUFFIX),
            "D1" : GetSession(userPrefix + PARTYC_USER_SUFFIX)
            }
        if "AT" in actionSequence or any(a.startswith("A2") for a in actionSequence) or any(a.endswith("T(A2)") for a in actionSequence):
            users["A2"] = GetSession(userPrefix + PARTYA_USER2_SUFFIX)
        if "BT" in actionSequence or any(a.startswith("B2") for a in actionSequence) or any(a.endswith("T(B2)") for a in actionSequence):
            users["B2"] = GetSession(userPrefix + PARTYB_USER2_SUFFIX)
        self.completeDirectDeal(users, clearing = True, actionSequence = actionSequence, checkDUNotAllowed = False)

def defineTests():
    DefineTests(cactions.tests, TestClearingNotifications, 1, 1)

if __name__ == "__main__":
    defineTests()
    PyAPITestProgram()

