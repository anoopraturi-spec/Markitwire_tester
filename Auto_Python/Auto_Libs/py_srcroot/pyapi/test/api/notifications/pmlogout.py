"""API test script for notifications"""

import unittest
from notifications import *
from pyapi.util import PyAPITestProgram
import pyapi.test.api.nonfunctional.util as nf_util
import pmactions

@unittest.skipIf(session_backend != 'swig', 'nonfunctional part working only with SWIG api')
class TestMatchingNotifications(TestNotifications):
    def getUserPrefix(self):
        # Users 1 & 2 are AI, users 3 & 4 are PI
        return 'ONNHV'

    def runPermutation(self, actionSequence):
        suffix = "_logout" + str(str(actionSequence).__hash__())
        self.setupIniFile(suffix, client={'LogonRate': '0', 'CacheDataAcrossLogins': 'y'})
        logger.info("Permutation: " + str(actionSequence))
        userPrefix = self.getUserPrefix()

        users = { "A1" : GetSession(userPrefix + PARTYA_USER_SUFFIX),
                  "B1" : GetSession(userPrefix + PARTYB_USER_SUFFIX) }
        if "AT" in actionSequence or any(a.startswith("A3") for a in actionSequence) or any(a.find("T(A3") >= 0 for a in actionSequence):
            users["A3"] = GetSession(userPrefix + PARTYA_USER3_SUFFIX)
        if "BT" in actionSequence or any(a.startswith("B2") for a in actionSequence) or any(a.find("T(B2") >= 0 for a in actionSequence):
            users["B2"] = GetSession(userPrefix + PARTYB_USER2_SUFFIX)
        if any(a.startswith("B3") for a in actionSequence) or any(a.endswith("+B3)") for a in actionSequence):
            users["B3"] = GetSession(userPrefix + PARTYB_USER3_SUFFIX)
        if any(a.startswith("B5") for a in actionSequence):
            users["B5"] = GetSession(userPrefix + PARTYB_SUPERUSER_SUFFIX)
        self.completeDirectDeal(users, actionSequence = actionSequence, isLogoutLogin = True)

def defineTests():
    DefineTests(pmactions.tests, TestMatchingNotifications, 1, 1, True)

if __name__ == "__main__":
    defineTests()
    PyAPITestProgram()

