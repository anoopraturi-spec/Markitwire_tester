"""API test script for notifications"""

from notifications import *
from pyapi.util import PyAPITestProgram
from novation_actions_ss_rp_or import tests
from nbase import logger
import run

num_calling_modules = 1
calling_module_number = 1
user_prefix = 'ONNJI' # default user prefix
trace_stream = None

tests = (actionSequence for actionSequence in tests if not actionSequence.insert(1, "RAD") and not "RUO" in actionSequence)

class TestNovationNotifications(TestNotifications):
    def runPermutation(self, actionSequence):
        logger.info("Permutation: " + str(actionSequence))
        sender = GetSession(user_prefix + PARTYA_USER_SS_SUFFIX)
        receiver = GetSession(user_prefix + PARTYB_USER_SUFFIX)
        incoming = GetSession(user_prefix + PARTYC_USER_SUFFIX)
        users = { "O1" : sender, "R1" : receiver, "I1" : incoming }
        if "OT" in actionSequence or "O2UO" in actionSequence:
            users["O2"] = GetSession(user_prefix + PARTYA_USER2_SUFFIX)
        if "RT" in actionSequence or any(a.find("R2") for a in actionSequence):
            users["R2"] = GetSession(user_prefix + PARTYB_USER2_SUFFIX)
        if any(a.find("R3") for a in actionSequence):
            users["R3"] = GetSession(user_prefix + PARTYB_USER3_SUFFIX)
        if "IT" in actionSequence or any(a.find("I2") for a in actionSequence):
            users["I2"] = GetSession(user_prefix + PARTYC_USER2_SUFFIX)
        if any(a.find("I3") for a in actionSequence):
            users["I3"] = GetSession(user_prefix + PARTYC_USER3_SUFFIX)
        dealId = self.completeDirectDeal({ "A1" : sender, "B1" : receiver}, actionSequence = [ "*<", "BS", "BR", "*>" ])
        self.novateDeal(dealId, users, actionSequence = actionSequence, draftNovate = True)

        if trace_stream:
            self.test_trace.dump(trace_stream)

def defineTests():

    DefineTests(tests, TestNovationNotifications, num_calling_modules, calling_module_number)

if __name__ == "__main__":

    run.run()
    PyAPITestProgram()

