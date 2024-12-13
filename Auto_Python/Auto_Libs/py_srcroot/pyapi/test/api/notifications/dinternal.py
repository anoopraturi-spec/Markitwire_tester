"""API test script for notifications"""

from notifications import *
import dactions
from pyapi.util import PyAPITestProgram
import run

# Todo FIX internal Supertransfers
actionsToRemove = set(["ALO", "BLO", "ALI", "BLI", "A1LO", "A1LI", "A5T(A2)", "AT(A2+A3)", "BT(B2+B3)"])
tests = [actionSequence for actionSequence in dactions.tests if not len(set(actionSequence).intersection(actionsToRemove))]

num_calling_modules = 1
calling_module_number = 1
user_prefix = "ONNIN"
trace_stream = None

class TestDirectNotifications(TestNotifications):

    def runPermutation(self, actionSequence):
        logger.info("Permutation: " + str(actionSequence))
        users = { "A1" : self.getSession(user_prefix + PARTYA_USER_SUFFIX),
                  "B1" : self.getSession(user_prefix + PARTYA_USER3_SUFFIX),
                  "C1" : self.getSession(user_prefix + PARTYC_USER_SUFFIX) }
        if "AT" in actionSequence or any(a.startswith("A2") for a in actionSequence) or any(a.endswith("T(A2)") for a in actionSequence):
            users["A2"] = self.getSession(user_prefix + PARTYA_USER2_SUFFIX)
        if any(a.startswith("A3") for a in actionSequence) or any(a.endswith("+A3)") for a in actionSequence):
            users["A3"] = GetSession(user_prefix + PARTYA_USER6_SUFFIX)
        if any(a.startswith("A5") for a in actionSequence):
            users["A5"] = GetSession(user_prefix + PARTYA_SUPERUSER_SUFFIX)
        if "BT" in actionSequence or any(a.startswith("B2") for a in actionSequence) or any(a.endswith("T(B2)") for a in actionSequence):
            users["B2"] = self.getSession(user_prefix + PARTYA_USER4_SUFFIX)
        self.completeDirectDeal(users, actionSequence = actionSequence)

        if trace_stream:
            self.test_trace.dump(trace_stream)

    def getSession(self, user):
        return GetSession(user)

def defineTests():

    DefineTests(
        tests,
        TestDirectNotifications,
        num_calling_modules,
        calling_module_number)

if __name__ == "__main__":

    run.run()

    PyAPITestProgram()

