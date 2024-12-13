"""API test script for notifications"""

from notifications import *
from pyapi.util import PyAPITestProgram

# The users to use
PARTYA_USER = 'ONNCSbankAdapi1'
PARTYA_USER2 = 'ONNCSbankAdapi2'
PARTYB_USER = 'ONNCSbankBdapi1'
PARTYC_USER = 'ONNCSbankCdapi1'
PARTYD_USER = 'ONNCSbankDdapi1'

class TestNovationNotifications(TestNotifications):
    def testPartialNovationHappyPath(self):
        logger.info(sys._getframe().f_code.co_name)
        sender = GetSession(PARTYA_USER)
        receiver = GetSession(PARTYB_USER)
        incoming = GetSession(PARTYC_USER)

        self.backloadAndNovateDeal({ "O1" : sender, "R1" : receiver, "I1" : incoming }, pct = 50)

    def testPartialNovationHappyPathReAffirm(self):
        logger.info(sys._getframe().f_code.co_name)
        sender = GetSession(PARTYA_USER)
        receiver = GetSession(PARTYB_USER)
        incoming = GetSession(PARTYC_USER)

        self.backloadAndNovateDeal({ "O1" : sender, "R1" : receiver, "I1" : incoming }, pct = 50,
                                      actionSequence = [ "OS", "IP", "IA", "RP", "RA", "OA", "RR", "IR", "OR" ], requiresReaffirm = True)

    def testPartialNovationHappyPathReAffirmWithNewNovatedAmount(self):
        logger.info(sys._getframe().f_code.co_name)
        sender = GetSession(PARTYA_USER)
        receiver = GetSession(PARTYB_USER)
        incoming = GetSession(PARTYC_USER)

        self.backloadAndNovateDeal({ "O1" : sender, "R1" : receiver, "I1" : incoming }, pct = 50,
                                      actionSequence = [ "OS", "IP", "IA", "RP", "RA", "OAC(NA)", "IA", "RA", "OA", "RR", "IR", "OR" ], requiresReaffirm = True, isRP = True)

if __name__ == "__main__":
    PyAPITestProgram()
