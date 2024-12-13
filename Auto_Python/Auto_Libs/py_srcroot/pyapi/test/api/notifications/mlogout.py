"""API test script for notifications"""

import unittest
from notifications import *
from pyapi.util import PyAPITestProgram
import pyapi.test.api.nonfunctional.util as nf_util
import mactions

@unittest.skipIf(session_backend != 'swig', 'nonfunctional part working only with SWIG api')
class TestMatchingNotificationsLogout(TestNotifications):
    # Users 1 & 2 are AI, users 3 & 4 are PI
    def getUserPrefix(self):
        return 'ONNHS'

    def runPermutation(self, actionSequence):
        suffix = "_logout" + str(str(actionSequence).__hash__())
        self.setupIniFile(suffix, client={'LogonRate': '0', 'CacheDataAcrossLogins': 'y'})
        logger.info("Permutation: " + str(actionSequence))
        userPrefix = self.getUserPrefix()

        users = { "A1" : GetSession(userPrefix + PARTYA_USER_SUFFIX),
                  "B1" : GetSession(userPrefix + PARTYB_USER_SUFFIX)}
        if "AT" in actionSequence:
            users["A2"] = GetSession(userPrefix + PARTYA_USER2_SUFFIX)
        if "BT" in actionSequence:
            users["B2"] = GetSession(userPrefix + PARTYB_USER2_SUFFIX)
        self.completeDirectDeal(users, actionSequence = actionSequence, isLogoutLogin = True)

def defineTests():
    DefineTests(mactions.tests, TestMatchingNotificationsLogout, 1, 1, True)

if __name__ == "__main__":
    defineTests()
    PyAPITestProgram()

