"""API test script for notifications"""

from notifications import *
from pyapi.util import PyAPITestProgram
import run, itertools, copy, novation_actions

actionsToRemove = [
    # Bug44030
    [ "OS", "OT", "OP", "RP", "RT", "RP", "IP", "IT", "IP", "IW", "OK", "RK" ],
    [ "OS", "RP", "IP", "RUN", "IA", "RA", "RR", "IR", "OR" ],
    # Bug31720a
    [ "OS", "OLO", "OLI", "OT", "IJ"],
    # Bug31720b
    [ "OS", "OT", "O2LO", "O2LI", "OP", "IJ", "OK"],
    [ "OS", "IP", "IF", "OUO", "OLO", "OLI", "OA", "RP", "RA", "RR", "IR", "OR" ],
    [ "OS", "IP", "IF", "O2UO", "OLO", "OLI", "OA", "RP", "RA", "RR", "IR", "OR" ],
    # Bug42129
    [ "OS", "OL", "RP", "RA", "OF", "IP", "IF", "OF", "OL", "OA", "IF", "IL", "IA", "OA", "RR", "IR", "OR" ],
]
happyPathTests = copy.deepcopy(novation_actions.tests)
happyPathTests = (actionSequence for actionSequence in happyPathTests if actionSequence not in actionsToRemove and not "OT" in actionSequence)
happyPathTests = (actionSequence for actionSequence in happyPathTests if not actionSequence.insert(1, "OAD"))
happyPathDeleteAndSubmitTests = copy.deepcopy(novation_actions.tests)
happyPathDeleteAndSubmitTests = [actionSequence for actionSequence in happyPathDeleteAndSubmitTests
                                       if actionSequence not in actionsToRemove and not "OT" in actionSequence]
happyPathDeleteAndSubmitTests = [actionSequence for actionSequence in happyPathDeleteAndSubmitTests[:len(novation_actions.tests) / 8]
                        if not actionSequence.insert(1, "OAD") and
                           not actionSequence.insert(1, "OS") and
                           not actionSequence.insert(1, "ODD")]

tests = itertools.chain(happyPathTests, happyPathDeleteAndSubmitTests)

num_calling_modules = 1
calling_module_number = 1
user_prefix = 'ONNDA' # default user prefix
trace_stream = None

class TestNovationNotifications(TestNotifications):
    def runPermutation(self, actionSequence):
        logger.info("Permutation: " + str(actionSequence))
        sender = GetSession(user_prefix + PARTYA_USER_SUFFIX)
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
        dealId = self.completeDirectDeal({ "A1" : sender, "B1" : receiver}, actionSequence = [ "*<", "AS", "BP", "BA", "AR", "BR", "*>" ])
        self.novateDeal(dealId, users, actionSequence = actionSequence, draftNovate = True)

        if trace_stream:
            self.test_trace.dump(trace_stream)

def defineTests():

    DefineTests(tests, TestNovationNotifications, num_calling_modules, calling_module_number)

if __name__ == "__main__":

    run.run()
    PyAPITestProgram()

