"""API test script for notifications"""

from notifications import *
from pyapi.util import PyAPITestProgram
from nbase import logger
import run

num_calling_modules = 1
calling_module_number = 1
user_prefix = 'ONNJS' # default user prefix
trace_stream = None

tests = [
[ "OS", "OR" ],
[ "OS", "OT", "OP", "OR" ],
[ "OS", "OUO", "OR" ],
[ "OS", "OR", "OUO" ],
[ "OS", "O2UO", "OR" ],
[ "OS", "OR", "O2UO" ],
]

class TestNovationNotifications(TestNotifications):
    def runPermutation(self, actionSequence):
        logger.info("Permutation: " + str(actionSequence))
        sender = GetSession(user_prefix + PARTYA_USER_SUFFIX)
        receiver = GetSession(user_prefix + PARTYB_USER_SS_SUFFIX)
        incoming = GetSession(user_prefix + PARTYC_USER_SS_SUFFIX)
        users = { "O1" : sender, "R1" : receiver, "I1" : incoming }
        if "OT" in actionSequence or "O2UO" in actionSequence:
            users["O2"] = GetSession(user_prefix + PARTYA_USER2_SUFFIX)
        dealId = self.completeDirectDeal({ "A1" : sender, "B1" : receiver}, actionSequence = [ "*<", "AS", "AR", "*>" ])
        self.novateDeal(dealId, users, actionSequence = actionSequence)
        if trace_stream:
            self.test_trace.dump(trace_stream)

def defineTests():
    DefineTests(tests, TestNovationNotifications, num_calling_modules, calling_module_number)

if __name__ == "__main__":
    run.run()
    PyAPITestProgram()

