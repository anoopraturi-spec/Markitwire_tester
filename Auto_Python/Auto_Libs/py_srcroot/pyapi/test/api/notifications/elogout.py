"""API test script for notifications"""

import unittest
from notifications import *
from pyapi.util import PyAPITestProgram
import pyapi.test.api.nonfunctional.util as nf_util
from direct import GetDirectUsers
import eactions

@unittest.skipIf(session_backend != 'swig', 'nonfunctional part working only with SWIG api')
class TestExerciseNotificationsLogout(TestNotifications):
    def getUserPrefix(self):
        return 'ONNHT'

    def runPermutation(self, actionSequence):
        suffix = "_logout" + str(str(actionSequence).__hash__())
        self.setupIniFile(suffix, client={'LogonRate': '0', 'CacheDataAcrossLogins': 'y'})
        logger.info("Permutation: " + str(actionSequence))
        userPrefix = self.getUserPrefix()
        self.completeDirectDeal(GetDirectUsers(userPrefix, actionSequence), actionSequence = actionSequence, isLogoutLogin = True)

def defineTests():
    DefineTests(eactions.tests, TestExerciseNotificationsLogout, 1, 1, True)

if __name__ == "__main__":
    defineTests()
    PyAPITestProgram()

