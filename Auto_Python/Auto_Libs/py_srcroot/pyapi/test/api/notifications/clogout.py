"""API test script for notifications"""

import unittest
from notifications import *
import pyapi.test.api.nonfunctional.util as nf_util
import cactions

num_calling_modules = 1
calling_module_number = 1
user_prefix = "ONNBH"

actionsToRemove = set(["ALO", "A1LO", "BLO", "ALI", "A1LI", "BLI", "CLO", "CLI", "DLO", "DLI"])
tests = [actionSequence for actionSequence in cactions.tests if not len(set(actionSequence).intersection(actionsToRemove))]

@unittest.skipIf(session_backend != 'swig', 'nonfunctional part working only with SWIG api')
class TestClearingNotifications(TestNotifications):
    def runPermutation(self, actionSequence):
        suffix = "_logout" + str(str(actionSequence).__hash__())
        self.setupIniFile(suffix, client={'LogonRate': '0', 'CacheDataAcrossLogins': 'y'})
        logger.info("Permutation: " + str(actionSequence))
        users = { "A1" : GetSession(user_prefix + PARTYA_USER_SUFFIX),
            "B1" : GetSession(user_prefix + PARTYB_USER_SUFFIX),
            "C1" : GetSession(user_prefix + CLEARINGHOUSE_USER_SUFFIX),
            "D1" : GetSession(user_prefix + PARTYC_USER_SUFFIX)
            }
        if "AT" in actionSequence or any(a.startswith("A2") for a in actionSequence) or any(a.endswith("T(A2)") for a in actionSequence):
            users["A2"] = GetSession(user_prefix + PARTYA_USER2_SUFFIX)
        if "BT" in actionSequence or any(a.startswith("B2") for a in actionSequence) or any(a.endswith("T(B2)") for a in actionSequence):
            users["B2"] = GetSession(user_prefix + PARTYB_USER2_SUFFIX)
        self.completeDirectDeal(users, clearing = True, actionSequence = actionSequence, isLogoutLogin = True, checkDUNotAllowed = False)

def defineTests():
    DefineTests(tests, TestClearingNotifications, num_calling_modules, calling_module_number, True)

if __name__ == "__main__":
    defineTests()
    PyAPITestProgram()

