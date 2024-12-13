"""API test script for notifications"""

from notifications import *
from novation_actions import *
from pyapi.util import PyAPITestProgram
from nbase import logger
import run

num_calling_modules = 1
calling_module_number = 1
user_prefix = 'ONNIT' # default user prefix
trace_stream = None

class TestInternalNovationNotificationsORRP(TestNotifications):
    def runPermutation(self, actionSequence):
        logger.info("Permutation: " + str(actionSequence))
        sender = GetSession(user_prefix + PARTYA_USER_SUFFIX)
        receiver = GetSession(user_prefix + PARTYA_USER2_SUFFIX)
        incoming = GetSession(user_prefix + PARTYC_USER_SUFFIX)
        users = { "O1" : sender, "R1" : receiver, "I1" : incoming }
        if "OT" in actionSequence or "O2UO" in actionSequence:
            users["O2"] = GetSession(user_prefix + PARTYA_USER3_SUFFIX)
        if "RT" in actionSequence or "R2UO" in actionSequence or "R2UN" in actionSequence:
            users["R2"] = GetSession(user_prefix + PARTYA_USER4_SUFFIX)
        if "IT" in actionSequence or "I2UN" in actionSequence:
            users["I2"] = GetSession(user_prefix + PARTYC_USER2_SUFFIX)
        dealId = self.completeDirectDeal({ "A1" : sender, "B1" : receiver}, actionSequence = [ "*<", "AS", "BP", "BA", "AR", "BR", "*>" ])
        self.novateDeal(dealId, users, actionSequence = actionSequence)

        if trace_stream:
            self.test_trace.dump(trace_stream)

def defineTests():

    DefineTests(tests, TestInternalNovationNotificationsORRP, num_calling_modules, calling_module_number)

if __name__ == "__main__":

    run.run()
    PyAPITestProgram()


