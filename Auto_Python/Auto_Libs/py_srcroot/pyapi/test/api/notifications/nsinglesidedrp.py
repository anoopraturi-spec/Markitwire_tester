"""API test script for notifications"""

from notifications import *
from novation_actions import *
from pyapi.util import PyAPITestProgram
from nbase import logger
import run

num_calling_modules = 1
calling_module_number = 1
user_prefix = 'ONNII' # default user prefix
trace_stream = None

def rejigActions(tests):
    t = []
    for actionSequence in tests:
        if actionSequence.count("IA") > 1:
            actionSequence.remove("IA")
        if ("OW" in actionSequence or "IW" in actionSequence) and actionSequence[:4] == ["OS", "IP", "IF", "OA"]:
            seq = actionSequence[:4] + ["IR", "OR"]
            t.append(seq)
        elif "OW" in actionSequence and actionSequence[:3] == ["OS", "IP", "IA"]:
            seq = actionSequence[:3] + ["IR", "OR"]
            t.append(seq)
        elif actionSequence[-4:] == ["IL", "IA", "IR", "OR"]:
            seq = actionSequence[:-2] + ["OA", "IR", "OR"]
            t.append(seq)
        elif actionSequence[:4] == ["OS", "IP", "IA", "IA4"]:
            pass
        else:
            t.append(actionSequence)
    return t

actionsToRemove = set(["RW", "RJ", "IAC(NT)", "IAC(NFT)", "R1T(R3)"])
tests = [actionSequence for actionSequence in tests if not len(set(actionSequence).intersection(actionsToRemove))]
tests2 = [[action for action in actionSequence if action not in \
    ["RP", "RA", "RAC(NR)", "RA4", "RL", "RK", "RUO", "RUN", "RR", "RT", "RM", "R2UO", "R2UN", "IAC(NR)"]] for actionSequence in tests]
tests2 = rejigActions(tests2)
# Remove dups
tests = []
[tests.append(i) for i in tests2 if i not in tests]

class TestNovationNotifications(TestNotifications):
    def runPermutation(self, actionSequence):
        logger.info("Permutation: " + str(actionSequence))
        sender = GetSession(user_prefix + PARTYA_USER_SUFFIX)
        receiver = GetSession(user_prefix + PARTYB_USER_SS_SUFFIX)
        incoming = GetSession(user_prefix + PARTYC_USER_SUFFIX)
        users = { "O1" : sender, "R1" : receiver, "I1" : incoming }
        if "OT" in actionSequence or "O2UO" in actionSequence:
            users["O2"] = GetSession(user_prefix + PARTYA_USER2_SUFFIX)
        if "RT" in actionSequence or any(a.find("R2") for a in actionSequence):
            users["R2"] = GetSession(user_prefix + PARTYB_USER2_SS_SUFFIX)
        if any(a.find("R3") for a in actionSequence):
            users["R3"] = GetSession(user_prefix + PARTYB_USER3_SS_SUFFIX)
        if "IT" in actionSequence or any(a.find("I2") for a in actionSequence):
            users["I2"] = GetSession(user_prefix + PARTYC_USER2_SUFFIX)
        if any(a.find("I3") for a in actionSequence):
            users["I3"] = GetSession(user_prefix + PARTYC_USER3_SUFFIX)
        dealId = self.completeDirectDeal({ "A1" : sender, "B1" : receiver}, actionSequence = [ "*<", "AS", "AR", "*>" ])
        self.novateDeal(dealId, users, actionSequence = actionSequence)

        if trace_stream:
            self.test_trace.dump(trace_stream)

def defineTests():

    DefineTests(tests, TestNovationNotifications, num_calling_modules, calling_module_number)

if __name__ == "__main__":

    run.run()
    PyAPITestProgram()


