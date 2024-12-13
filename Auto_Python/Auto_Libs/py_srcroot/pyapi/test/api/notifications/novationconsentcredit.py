"""API test script for notifications"""

from notifications import *
from pyapi.util import PyAPITestProgram
import run, novation_actions, itertools

disputeTests = [
[ "OS", "IP", "ID", "IA", "RP", "RA", "IR", "OR", "RR" ],
[ "OS", "IP", "IA", "ID", "RP", "RA", "IR", "OR", "RR" ],
[ "OS", "IP", "IA", "ILO", "ILI", "ID", "RP", "RA", "IR", "OR", "RR" ],
[ "OS", "IP", "IA", "RP", "RD", "RA", "IR", "OR", "RR" ],
[ "OS", "IP", "RP", "RA", "ID", "IA", "IR", "OR", "RR" ],
[ "OS", "IP", "RP", "RA", "ID", "ID", "ID", "IA", "IR", "OR", "RR" ],
[ "OS", "IP", "ID", "ID", "RP", "RA", "IA", "IR", "OR", "RR" ],
[ "OS", "IP", "ID", "ID", "IM", "ID", "RP", "RA", "IA", "IR", "OR", "RR" ],
[ "OS", "IP", "IF", "OF", "ID", "RP", "RA", "IA", "IR", "OR", "RR" ],
[ "OS", "IP", "ID", "RP", "ID", "IA", "RA", "IR", "OR", "RR" ],
[ "OS", "IP", "IA", "RP", "RD", "RD", "RA", "IR", "OR", "RR" ],
[ "OS", "IP", "IF", "OA", "ID", "RP", "RA", "IR", "OR", "RR" ],
[ "OS", "IP", "IF", "ID", "OA", "RP", "RA", "IR", "OR", "RR" ],
[ "OS", "IP", "ID", "ILO", "ILI", "IF", "OA", "RP", "RA", "IR", "OR", "RR" ],
[ "OS", "IP", "ID", "ILO", "ILI", "OL", "OA", "IF", "OA", "RP", "RA", "IR", "OR", "RR" ],
]

# Remove any outgoing actions and anything else that fails...
# Incoming pulls, and both incoming and remaining withdraw and rejects are not available
actionsToRemove = set(["IJ", "IL", "RJ", "IW", "IAC(NT)", "IAC(NFT)", "RW", "RUO", "OUO", "R2UO", "R1T(R3)"])
actionTests = (actionSequence for actionSequence in novation_actions.tests if not len(set(actionSequence).intersection(actionsToRemove)))
tests = itertools.chain(disputeTests, actionTests)

num_calling_modules = 1
calling_module_number = 1
user_prefix = 'ONNBR' # default user prefix
trace_stream = None

class TestNovationNotifications(TestNotifications):
    def runPermutation(self, actionSequence):
        logger.info("Permutation: " + str(actionSequence))
        sender = GetSession(user_prefix + PARTYA_USER_SUFFIX)
        receiver = GetSession(user_prefix + PARTYC_USER_SUFFIX)
        incoming = GetSession(user_prefix + PARTYB_USER_SUFFIX)
        users = { "O1" : sender, "R1" : receiver, "I1" : incoming }
        if "OA4" in actionSequence:
            actionSequence[actionSequence.index("OA4")] = "OAC(NR)"
        if "OT" in actionSequence or "O2UO" in actionSequence:
            users["O2"] = GetSession(user_prefix + PARTYA_USER2_SUFFIX)
        if "RT" in actionSequence or any(a.find("R2") for a in actionSequence):
            users["R2"] = GetSession(user_prefix + PARTYC_USER2_SUFFIX)
        if any(a.find("R3") for a in actionSequence):
            users["R3"] = GetSession(user_prefix + PARTYC_USER3_SUFFIX)
        if "IT" in actionSequence or any(a.find("I2") for a in actionSequence):
            users["I2"] = GetSession(user_prefix + PARTYB_USER2_SUFFIX)
        if any(a.find("I3") for a in actionSequence):
            users["I3"] = GetSession(user_prefix + PARTYB_USER3_SUFFIX)
        self.backloadAndNovateDeal(users, actionSequence = actionSequence)

        if trace_stream:
            self.test_trace.dump(trace_stream)

def defineTests():

    DefineTests(tests, TestNovationNotifications, num_calling_modules, calling_module_number)

if __name__ == "__main__":

    run.run()
    PyAPITestProgram()

