"""API test script for notifications"""
# -*- python-indent: 4 -*-

from notifications import *
from dactions import *
from pyapi.util import PyAPITestProgram
import run

num_calling_modules = 1
calling_module_number = 1
user_prefix = "ONNAA"
trace_stream = None

def GetDirectUsers(userPrefix, actionSequence):
    users = { "A1" : GetSession(userPrefix + PARTYA_USER_SUFFIX),
                "B1" : GetSession(userPrefix + PARTYB_USER_SUFFIX),
                "C1" : GetSession(userPrefix + PARTYC_USER_SUFFIX) }
    if "AT" in actionSequence or any(a.startswith("A2") for a in actionSequence) or any(a.find("T(A2") >= 0 for a in actionSequence):
        users["A2"] = GetSession(userPrefix + PARTYA_USER2_SUFFIX)
    if any(a.startswith("A3") for a in actionSequence) or any(a.endswith("+A3)") for a in actionSequence):
        users["A3"] = GetSession(userPrefix + PARTYA_USER3_SUFFIX)
    if any(a.startswith("A5") for a in actionSequence):
        users["A5"] = GetSession(userPrefix + PARTYA_SUPERUSER_SUFFIX)
    if "BT" in actionSequence or any(a.startswith("B2") for a in actionSequence) or any(a.find("T(B2") >= 0 for a in actionSequence):
        users["B2"] = GetSession(userPrefix + PARTYB_USER2_SUFFIX)
    if any(a.startswith("B3") for a in actionSequence) or any(a.endswith("+B3)") for a in actionSequence):
        users["B3"] = GetSession(userPrefix + PARTYB_USER3_SUFFIX)
    if any(a.startswith("B5") for a in actionSequence):
        users["B5"] = GetSession(userPrefix + PARTYB_SUPERUSER_SUFFIX)
    return users

class TestDirectNotifications(TestNotifications):

    def runPermutation(self, actionSequence):
        logger.info("Permutation: " + str(actionSequence))
        self.completeDirectDeal(GetDirectUsers(user_prefix, actionSequence), actionSequence = actionSequence)

        if trace_stream:
            self.test_trace.dump(trace_stream)

class TestDirectEUNotifications(TestNotifications):

    def runPermutation(self, actionSequence):
        logger.info("Permutation: " + str(actionSequence) + " for EU")
        users = { "A1" : GetSession(user_prefix + PARTYA_USER_SUFFIX),
                  "B1" : GetSession(user_prefix + EUA_USER1_SUFFIX),
                  "C1" : GetSession(user_prefix + PARTYC_USER_SUFFIX) }
        if "AT" in actionSequence or any(a.startswith("A2") for a in actionSequence) or any(a.find("T(A2") >= 0 for a in actionSequence):
            users["A2"] = GetSession(user_prefix + PARTYA_USER2_SUFFIX)
        if any(a.startswith("A3") for a in actionSequence) or any(a.endswith("+A3)") for a in actionSequence):
            users["A3"] = GetSession(user_prefix + PARTYA_USER3_SUFFIX)
        if any(a.startswith("A5") for a in actionSequence):
            users["A5"] = GetSession(user_prefix + PARTYA_SUPERUSER_SUFFIX)
        if "BT" in actionSequence or any(a.startswith("B2") for a in actionSequence) or any(a.find("T(B2") >= 0 for a in actionSequence):
            users["B2"] = GetSession(user_prefix + EUA_USER2_SUFFIX)
        if any(a.startswith("B3") for a in actionSequence) or any(a.endswith("+B3)") for a in actionSequence):
            users["B3"] = GetSession(user_prefix + EUA_USER3_SUFFIX)
        if any(a.startswith("B5") for a in actionSequence):
            users["B5"] = GetSession(user_prefix + EUA_SUPERUSER_SUFFIX)
        self.completeDirectDeal(users, actionSequence = actionSequence)

        if trace_stream:
            self.test_trace.dump(trace_stream)

def defineTests():

    DefineTests(
        tests,
        TestDirectNotifications,
        num_calling_modules,
        calling_module_number)

    DefineTests(
        eu_tests,
        TestDirectEUNotifications,
        num_calling_modules,
        calling_module_number)

if __name__ == "__main__":

    run.run()

    PyAPITestProgram()

