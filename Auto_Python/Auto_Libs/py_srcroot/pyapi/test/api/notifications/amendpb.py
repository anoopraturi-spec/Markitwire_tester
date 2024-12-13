"""API test script for notifications"""

from notifications import *
from pyapi.util import PyAPITestProgram

import pactions
import primebroker_generated

num_calling_modules = 1
calling_module_number = 1
user_prefix = "ONNLI"
trace_stream = None

tests = []
tests.extend(pactions.tests)
tests.extend(primebroker_generated.tests)

actionsToRemove = set(["ACNPB", "BCNPB"])
tests = [actionSequence for actionSequence in tests if not len(set(actionSequence).intersection(actionsToRemove))]

def euActions(tests):
    tests2 = []
    for test in tests[:]:
        if test[0] == 'AS' and 'PCA' not in test:
            seq = test[:]
            for i, action in enumerate(test[:]):
                if action[0] == 'A': seq[i] = 'B'+action[1:]
                if action[0] == 'B': seq[i] = 'A'+action[1:]
                if action == "PAA": seq[i] = "PAB"
                if action == "PAB": seq[i] = "PAA"
                if action == "PRA": seq[i] = "PRB"
                if action == "PRB": seq[i] = "PRA"

            if seq not in tests:
                tests2.append(seq)
    return tests2

tests2 = euActions(tests)
tests.extend(tests2)

class TestPrimeBrokerNotifications(TestNotifications):
    def runPermutation(self, actionSequence):
        logger.info("Permutation: " + str(actionSequence))
        eb = GetSession(user_prefix + PARTYA_USER_SUFFIX)
        eu = GetSession(user_prefix + PARTYB_USER_SUFFIX)
        users = {
            "A1" : eb,
            "B1" : eu,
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
        dealId = self.completeDirectDeal({ "A1" : eb, "B1" : eu}, actionSequence = [ "*<", "AS", "BP", "BA", "AR", "BR", "*>" ])
        self.completePrimeBrokerDeal(users, actionSequence = actionSequence, dealId=dealId)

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

