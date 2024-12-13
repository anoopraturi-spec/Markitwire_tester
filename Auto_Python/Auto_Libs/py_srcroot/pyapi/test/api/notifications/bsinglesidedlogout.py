""" API test script for notifications """

import unittest
from notifications import *
from pyapi.util import PyAPITestProgram
import bactions

num_calling_modules = 1
calling_module_number = 1
user_prefix = 'ONNIH'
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
                calling_module_number,
                True)

def rejigActions(tests):
    t = []
    for actionSequence in tests:
        if "ACA" in actionSequence and actionSequence[-3:] == ["KW", "KT", "AK"]:
            seq = actionSequence[:-3] + ["AR"]
            t.append(seq)
        elif "AC" in actionSequence and actionSequence[-3:] == ["KW", "KT", "AK"]:
            seq = actionSequence[:-3] + ["AA", "AR"]
            t.append(seq)
        else:
            t.append(actionSequence)
    return t

actionsToRemove = set(["BRR", "BJD", "BA", "BC", "BJD", "BRR", "BT"])
tests = [actionSequence for actionSequence in tests if not len(set(actionSequence).intersection(actionsToRemove))]
tests2 = [[action for action in actionSequence if action not in ["BP", "BCA", "BR", "BK", "ALO", "ALI"]] for actionSequence in tests]
tests2 = rejigActions(tests2)
# Remove dups
tests = []
[tests.append(i) for i in tests2 if i not in tests]

@unittest.skipIf(session_backend != 'swig', 'nonfunctional part working only with SWIG api')
class TestBrokeredNotifications(TestNotifications):
    def runPermutation(self, actionSequence):
        import pyapi.test.api.nonfunctional.util as nf_util
        suffix = "_logout" + str(str(actionSequence).__hash__())
        self.setupIniFile(suffix, client={'LogonRate': '0', 'CacheDataAcrossLogins': 'y'})

        logger.info("Permutation: " + str(actionSequence))

        users = { "K1" : GetSession(user_prefix + BROKER_USER_SUFFIX), \
            "A1" : GetSession(user_prefix + PARTYA_USER_SUFFIX), \
            "B1" : GetSession(user_prefix + PARTYB_USER_SS_SUFFIX)}
        if "AT" in actionSequence or "KS(A1+A2)" in actionSequence or any(a.startswith("A2") for a in actionSequence):
            users["A2"] = GetSession(user_prefix + PARTYA_USER2_SUFFIX)
        self.completeBrokerDeal(users, actionSequence = actionSequence, isLogoutLogin = True)

        if trace_stream:
                self.test_trace.dump(trace_stream)

    def getSession(self, user):
            return GetSession(user)

if __name__ == "__main__":

    from run import run
    run()
    PyAPITestProgram()


