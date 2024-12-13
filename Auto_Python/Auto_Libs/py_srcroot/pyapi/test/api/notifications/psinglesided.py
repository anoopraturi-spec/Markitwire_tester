"""API test script for notifications"""

from notifications import *
from pyapi.util import PyAPITestProgram

import pactions
import primebroker_generated

tests = []
tests.extend(pactions.tests)
tests.extend(primebroker_generated.tests)

num_calling_modules = 1
calling_module_number = 1
user_prefix = "ONNIU"
trace_stream = None

def rejigActions(tests):
    t = []
    for actionSequence in tests:
        if "PRR" in actionSequence and actionSequence[2:4] == ["PRR", "PRR"]:
            seq = actionSequence[:2] + actionSequence[4:]
            t.append(seq)
        elif "PRR" in actionSequence and actionSequence[2:4] == ["PRR", "PCA"]:
            seq = actionSequence[:2] + actionSequence[3:]
            t.append(seq)
        elif actionSequence[0] == "ASD" and actionSequence[-1] != "ADD":
            index = 1 if actionSequence[1] != "ADU" else 2
            seq = (["ASD", "AA"] if index == 1 else ["ASD", "ADU", "AA"]) + actionSequence[index:]
            t.append(seq)
        else:
            t.append(actionSequence)
    return t

tests2 = [[action for action in actionSequence if action not in ["AL", "AA", "BP", "BA", "BRN", "BK", "BW", "BAC", "BPN", "BAN", "BL", "BT"]] for actionSequence in tests]
tests2 = rejigActions(tests2)
# Remove dups
tests = []
[tests.append(i) for i in tests2 if i not in tests and i not in [['AS', 'AK'], ['AS', 'PP', 'AK', 'PK'], ['AS', 'PP', 'PK', 'AK']] ]

class TestPrimeBrokerNotifications(TestNotifications):
    def runPermutation(self, actionSequence):
        logger.info("Permutation: " + str(actionSequence))
        users = {
            "A1" : GetSession(user_prefix + PARTYA_USER_SUFFIX),
            "B1" : GetSession(user_prefix + PARTYB_USER_SS_SUFFIX),
            "P1" : GetSession(user_prefix + PARTYC_USER_SUFFIX),
            "D1" : GetSession(user_prefix + PARTYD_USER_SS_SUFFIX),
            "E1" : GetSession(user_prefix + PARTYE_USER_SUFFIX)
            }
        if "AT" in actionSequence or any(a.startswith("A2") for a in actionSequence) or any(a.endswith("T(A2)") for a in actionSequence):
            users["A2"] = GetSession(user_prefix + PARTYA_USER2_SUFFIX)
        if any(a.startswith("A3") for a in actionSequence) or any(a.endswith("+A3)") for a in actionSequence):
            users["A3"] = GetSession(user_prefix + PARTYA_USER3_SUFFIX)
        if "BT" in actionSequence or any(a.startswith("B2") for a in actionSequence) or any(a.endswith("T(B2)") for a in actionSequence):
            users["B2"] = GetSession(user_prefix + PARTYB_USER2_SUFFIX)
        self.completePrimeBrokerDeal(users, actionSequence = actionSequence)

        if trace_stream:
            self.test_trace.dump(trace_stream)

def defineTests():
    DefineTests(
            tests,
            TestPrimeBrokerNotifications,
            num_calling_modules,
            calling_module_number)

if __name__ == "__main__":
    defineTests()
    PyAPITestProgram()

