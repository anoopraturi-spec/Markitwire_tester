"""API test script for notifications"""

from notifications import *
from pyapi.util import PyAPITestProgram
import pmactions

class TestMatchingNotifications(TestNotifications):
    # Users 1 & 2 are AI, users 3 & 4 are PI
    def getUserPrefix(self):
        return 'ONNBI'

    def runPermutation(self, actionSequence):
        logger.info("Permutation: " + str(actionSequence))
        userPrefix = self.getUserPrefix()
        users = { "A1" : GetSession(userPrefix + PARTYA_USER_SUFFIX),
                  "B1" : GetSession(userPrefix + PARTYB_USER_SUFFIX),}
        if "AT" in actionSequence or any(a.startswith("A3") for a in actionSequence) or any(a.find("T(A3") >= 0 for a in actionSequence):
            users["A3"] = GetSession(userPrefix + PARTYA_USER3_SUFFIX)
        if "BT" in actionSequence or any(a.startswith("B2") for a in actionSequence) or any(a.find("T(B2") >= 0 for a in actionSequence):
            users["B2"] = GetSession(userPrefix + PARTYB_USER2_SUFFIX)
        if any(a.startswith("B3") for a in actionSequence) or any(a.endswith("+B3)") for a in actionSequence):
            users["B3"] = GetSession(userPrefix + PARTYB_USER3_SUFFIX)
        if any(a.startswith("B5") for a in actionSequence):
            users["B5"] = GetSession(userPrefix + PARTYB_SUPERUSER_SUFFIX)
        self.completeDirectDeal(users, actionSequence = actionSequence)

def defineTests():
    DefineTests(pmactions.tests, TestMatchingNotifications, 1, 1)

if __name__ == "__main__":
    defineTests()
    PyAPITestProgram()

