"""API test script for notifications"""

from notifications import *
from pyapi.util import PyAPITestProgram
import pyapi.test.api.nonfunctional.util as nf_util
import run, dactions, unittest
from direct import GetDirectUsers

actionSequencesToRemove = [
    # Bug????? - draft dvhs behave differently
    [ "ASD", "ADU(C1)", "ADD" ],
    [ "ASD", "AA", "BP", "BA", "AR", "BR" ],
#    [ "ASD", "AT", "AP", "AA", "BP", "BA", "AR", "BR" ],
]
actionsToRemove = set(["ALO", "BLO", "ALI", "BLI", "A1LO", "A1LI"])
tests = [actionSequence for actionSequence in dactions.tests if not len(set(actionSequence).intersection(actionsToRemove))]

num_calling_modules = 1
calling_module_number = 1
user_prefix = "ONNEA"
trace_stream = None

@unittest.skipIf(session_backend != 'swig', 'nonfunctional part working only with SWIG api')
class TestDirectNotifications(TestNotifications):

    def runPermutation(self, actionSequence):
        suffix = "_logout" + str(str(actionSequence).__hash__())
        self.setupIniFile(suffix, client={'LogonRate': '0', 'CacheDataAcrossLogins': 'y'})

        logger.info("Permutation: " + str(actionSequence))
        self.completeDirectDeal(GetDirectUsers(user_prefix, actionSequence), actionSequence = actionSequence, isLogoutLogin = True)

        if trace_stream:
            self.test_trace.dump(trace_stream)

    def getSession(self, user):
        return GetSession(user)

def defineTests():

    for i in actionSequencesToRemove:
        tests.remove(i)

    DefineTests(
        tests,
        TestDirectNotifications,
        num_calling_modules,
        calling_module_number,
        True)

if __name__ == "__main__":

    run.run()

    PyAPITestProgram()

