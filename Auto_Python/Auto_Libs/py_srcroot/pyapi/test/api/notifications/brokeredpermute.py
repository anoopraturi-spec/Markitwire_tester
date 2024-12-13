"""API test script for notifications"""

from notifications import *
from pyapi.util import PyAPITestProgram
import bactions

num_calling_modules = 1
calling_module_number = 1
user_prefix = 'ONNAE'
trace_stream = None

tests = []
tests.extend(bactions.tests)

from brokeredpermute_generated import tests as tests_generated
tests.extend(tests_generated)

def defineTests():

        DefineTests(
                tests,
                TestBrokeredNotifications,
                num_calling_modules,
                calling_module_number)


class TestBrokeredNotifications(TestNotifications):
    def runPermutation(self, actionSequence):
        logger.info("Permutation: " + str(actionSequence))

        users = { "K1" : GetSession(user_prefix + BROKER_USER_SUFFIX), \
            "A1" : GetSession(user_prefix + PARTYA_USER_SUFFIX), \
            "B1" : GetSession(user_prefix + PARTYB_USER_SUFFIX)}
        if "AT" in actionSequence or "KS(A1+A2)" in actionSequence or any(a.startswith("A2") for a in actionSequence):
            users["A2"] = GetSession(user_prefix + PARTYA_USER2_SUFFIX)
        self.completeBrokerDeal(users, actionSequence = actionSequence)

        if trace_stream:
                self.test_trace.dump(trace_stream)

    def getSession(self, user):
            return GetSession(user)

if __name__ == "__main__":

    from run import run
    run()
    PyAPITestProgram()

