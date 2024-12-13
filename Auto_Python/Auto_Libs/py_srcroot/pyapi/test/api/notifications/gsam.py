"""API test script for notifications"""

from notifications import *
from pyapi.util import PyAPITestProgram
import run

num_calling_modules = 1
calling_module_number = 1
user_prefix = "ONNLH"
trace_stream = None

tests = []
tests.append([ "AS(3)", "AR", "AAP(0)", "AAP(1)", "AAP(2)", "BAP(0)", "BAP(1)", "BAP(2)", "AAA(0)", "AAA(1)", "AAA(2)", "BAA(0)", "BAA(1)", "BAA(2)" ])
tests.append([ "AS(1)", "AR", "AAP(0)", "BAP(0)", "AAA(0)", "BAA(0)" ])
tests.append([ "AS(1)", "AR", "AAP(0)", "BLO", "BLI", "BAP(0)", "AAA(0)", "BAA(0)" ])
tests.append([ "AS(1)", "AR", "AAP(0)", "BAP(0)", "ALO", "ALI", "AAA(0)", "BAA(0)" ])
tests.append([ "AS(1)", "AR", "AAJ(0)" ])
tests.append([ "AS(1)", "AR", "BAP(0)", "AAJ(0)", "BAK(0)" ])
tests.append([ "AS(1)", "AR", "BAP(0)", "BAW(0)" ])

class TestGSAMNotifications(TestNotifications):

    def runPermutation(self, actionSequence):
        logger.info("Permutation: " + str(actionSequence) + " for GSAM EU")
        users = { "A1" : GetSession(user_prefix + PARTYA_USER_SUFFIX),
                  "B1" : GetSession(user_prefix + EUA_USER1_SUFFIX) }
        self.completeDirectDeal(users, actionSequence = actionSequence)

        if trace_stream:
            self.test_trace.dump(trace_stream)

def defineTests():

    DefineTests(
        tests,
        TestGSAMNotifications,
        num_calling_modules,
        calling_module_number)

if __name__ == "__main__":
    run.run()
    PyAPITestProgram()

