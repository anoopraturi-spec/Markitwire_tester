"""API test script for notifications"""
# -*- python-indent: 4 -*-

from notifications import *
from dactions import *
from pyapi.util import PyAPITestProgram
import run
import itertools
import operator

num_calling_modules = 1
calling_module_number = 1
user_prefix = "ONNJH"
trace_stream = None

actionsToRemove = set(["BSA", "BW", "BJ", "BT", "B2P", "BA(3)", "AW", "AL"])
tests = [actionSequence for actionSequence in tests if not len(set(actionSequence).intersection(actionsToRemove))]
tests2 = [[action for action in actionSequence if action not in ["BP", "BA", "BR", "BK", "BU", "BM", "BLO", "BLI", "BGAD", "CP", "CA", "CR", "CU"]] for actionSequence in tests]
tests2 = [[i for i in itertools.imap(next, itertools.imap(operator.itemgetter(1), itertools.groupby(actionSequence, None)))] for actionSequence in tests2]
# Remove dups
tests = []
[tests.append(i) for i in tests2 if i not in tests]

class TestDirectNotifications(TestNotifications):

    def runPermutation(self, actionSequence):
        logger.info("Permutation: " + str(actionSequence))
        users = { "A1" : self.getSession(user_prefix + PARTYA_USER_SUFFIX),
                  "B1" : self.getSession(user_prefix + PARTYB_USER_SS_SUFFIX),
                  "C1" : self.getSession(user_prefix + PARTYC_USER_SS_SUFFIX)}
        if "AT" in actionSequence or any(a.startswith("A2") for a in actionSequence) or any(a.endswith("T(A2)") for a in actionSequence):
            users["A2"] = self.getSession(user_prefix + PARTYA_USER2_SUFFIX)
        if any(a.startswith("A3") for a in actionSequence) or any(a.endswith("+A3)") for a in actionSequence):
            users["A3"] = GetSession(user_prefix + PARTYA_USER3_SUFFIX)
        if any(a.startswith("A5") for a in actionSequence):
            users["A5"] = GetSession(user_prefix + PARTYA_SUPERUSER_SUFFIX)
        self.completeDirectDeal(users, actionSequence = actionSequence)

        if trace_stream:
            self.test_trace.dump(trace_stream)

    def getSession(self, user):
        return GetSession(user)

class TestDirectEUNotifications(TestNotifications):

    def runPermutation(self, actionSequence):
        logger.info("Permutation: " + str(actionSequence) + " for EU")
        users = { "A1" : self.getSession(user_prefix + PARTYA_USER_SUFFIX),
                  "B1" : self.getSession(user_prefix + EUA_USER1_SUFFIX),
                  "C1" : self.getSession(user_prefix + PARTYC_USER_SUFFIX)}
        if "AT" in actionSequence or any(a.startswith("A2") for a in actionSequence) or any(a.endswith("T(A2)") for a in actionSequence):
            users["A2"] = self.getSession(user_prefix + PARTYA_USER2_SUFFIX)
        if any(a.startswith("A5") for a in actionSequence):
            users["A5"] = GetSession(user_prefix + PARTYA_SUPERUSER_SUFFIX)
        if "BT" in actionSequence or any(a.startswith("B2") for a in actionSequence) or any(a.endswith("T(B2)") for a in actionSequence):
            users["B2"] = self.getSession(user_prefix + EUA_USER2_SUFFIX)
        self.completeDirectDeal(users, actionSequence = actionSequence)

        if trace_stream:
            self.test_trace.dump(trace_stream)

    def getSession(self, user):
        return GetSession(user)

def defineTests():

    DefineTests(
        tests,
        TestDirectNotifications,
        num_calling_modules,
        calling_module_number)

if __name__ == "__main__":

    run.run()

    PyAPITestProgram()

