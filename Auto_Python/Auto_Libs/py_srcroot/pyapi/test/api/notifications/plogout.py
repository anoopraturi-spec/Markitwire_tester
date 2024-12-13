"""API test script for notifications"""

import unittest
from notifications import *
from pyapi.util import PyAPITestProgram
import pyapi.test.api.nonfunctional.util as nf_util

import pactions
import primebroker_generated

tests = []
tests.extend(pactions.tests)
tests.extend(primebroker_generated.tests)

actionsToRemove = set(["*LO", "*LI", "ALO", "BLO", "ALI", "BLI"])
tests = [actionSequence for actionSequence in tests if not len(set(actionSequence).intersection(actionsToRemove))]

num_calling_modules = 1
calling_module_number = 1
user_prefix = "ONNFA"
trace_stream = None

@unittest.skipIf(session_backend != 'swig', 'nonfunctional part working only with SWIG api')
class TestPrimeBrokerNotifications(TestNotifications):
    def runPermutation(self, actionSequence):
        suffix = "_logout" + str(str(actionSequence).__hash__())
        self.setupIniFile(suffix, client={'LogonRate': '0', 'CacheDataAcrossLogins': 'y'})

        logger.info("Permutation: " + str(actionSequence))
        users = {
            "A1" : GetSession(user_prefix + PARTYA_USER_SUFFIX),
            "B1" : GetSession(user_prefix + PARTYB_USER_SUFFIX),
            "P1" : GetSession(user_prefix + PARTYC_USER_SUFFIX),
            "D1" : GetSession(user_prefix + PARTYD_USER_SUFFIX),
            "E1" : GetSession(user_prefix + PARTYE_USER_SUFFIX)
            }
        if "AT" in actionSequence or any(a.startswith("A2") for a in actionSequence) or any(a.endswith("T(A2)") for a in actionSequence):
            users["A2"] = GetSession(user_prefix + PARTYA_USER2_SUFFIX)
        if any(a.startswith("A3") for a in actionSequence) or any(a.endswith("+A3)") for a in actionSequence):
            users["A3"] = GetSession(user_prefix + PARTYA_USER3_SUFFIX)
        if "BT" in actionSequence or any(a.startswith("B2") for a in actionSequence) or any(a.endswith("T(B2)") for a in actionSequence):
            users["B2"] = GetSession(user_prefix + PARTYB_USER2_SUFFIX)
        self.completePrimeBrokerDeal(users, actionSequence = actionSequence, isLogoutLogin = True)

        if trace_stream:
            self.test_trace.dump(trace_stream)

def defineTests():
    DefineTests(
            tests,
            TestPrimeBrokerNotifications,
            num_calling_modules,
            calling_module_number,
            True)

if __name__ == "__main__":
    defineTests()
    PyAPITestProgram()

