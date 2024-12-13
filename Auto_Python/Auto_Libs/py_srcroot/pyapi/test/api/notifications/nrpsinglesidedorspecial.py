"""API test script for notifications"""

from notifications import *
from pyapi.util import PyAPITestProgram

user_prefix = 'ONNJA' # default user prefix

class TestNovationSpecialNotifications(TestNotifications):
    def testPartialNovationHappyPath(self):
        logger.info(sys._getframe().f_code.co_name)
        sender = GetSession(user_prefix + PARTYA_USER_SS_SUFFIX)
        receiver = GetSession(user_prefix + PARTYB_USER_SUFFIX)
        incoming = GetSession(user_prefix + PARTYC_USER_SUFFIX)

        dealId = self.completeDirectDeal({ "A1" : sender, "B1" : receiver}, actionSequence = [ "*<", "BS", "BR", "*>" ])
        self.novateDeal(dealId, { "O1" : sender, "R1" : receiver, "I1" : incoming }, pct = 50, actionSequence = [ "RS", "IP", "IA", "RR", "IR" ])

    def testNovationEUHappyPath(self):
        logger.info(sys._getframe().f_code.co_name)
        sender = GetSession(user_prefix + PARTYA_USER_SS_SUFFIX)
        receiver = GetSession(user_prefix + EUA_USER1_SUFFIX)
        incoming = GetSession(user_prefix + PARTYC_USER_SUFFIX)

        dealId = self.completeDirectDeal({ "A1" : sender, "B1" : receiver}, actionSequence = [ "*<", "BS", "*>" ])
        self.novateDeal(dealId, { "O1" : sender, "R1" : receiver, "I1" : incoming }, actionSequence = [ "RS", "IP", "IA", "IR" ])

    def testPartialNovationHappyPathAmends(self):
        logger.info(sys._getframe().f_code.co_name)
        sender = GetSession(user_prefix + PARTYA_USER_SS_SUFFIX)
        receiver = GetSession(user_prefix + PARTYB_USER_SUFFIX)
        incoming = GetSession(user_prefix + PARTYC_USER_SUFFIX)

        dealId = self.completeDirectDeal({ "A1" : sender, "B1" : receiver}, actionSequence = [ "*<", "BS", "BR", "*>" ])
        newDealId = self.novateDeal(dealId, { "O1" : sender, "R1" : receiver, "I1" : incoming }, pct = 50, actionSequence = [ "RS", "IP", "IA", "RR", "IR" ] )
        self.completeDirectDeal({ "A1" : sender, "B1" : receiver}, actionSequence = [ "BSA(%d,,,True)" % dealId, "BR", "*>" ])
        self.completeDirectDeal({ "A1" : incoming, "B1" : receiver}, actionSequence = [ "BSA(%d,,,True)" % newDealId, "AP", "AA", "AR", "BR", "*>" ])

    def testNovateNovation(self):
        logger.info(sys._getframe().f_code.co_name)
        sender = GetSession(user_prefix + PARTYA_USER_SS_SUFFIX)
        receiver = GetSession(user_prefix + PARTYB_USER_SUFFIX)
        incoming = GetSession(user_prefix + PARTYC_USER_SUFFIX)
        nextIncoming = GetSession(user_prefix + PARTYD_USER_SUFFIX)

        dealId = self.completeDirectDeal({ "A1" : sender, "B1" : receiver}, actionSequence = [ "*<", "BS", "BR", "*>" ])
        # Sender becomes outgoing
        newDealId = self.novateDeal(dealId, { "O1" : sender, "R1" : receiver, "I1" : incoming }, actionSequence = [ "RS", "IP", "IA", "IR", "RR" ])
        # Remaining in above now novates out
        self.novateDeal(newDealId, { "O1" : receiver, "R1" : incoming, "I1" : nextIncoming })

        dealId = self.completeDirectDeal({ "A1" : sender, "B1" : receiver}, actionSequence = [ "*<", "BS", "BR", "*>" ])
        # Sender becomes outgoing
        newDealId = self.novateDeal(dealId, { "O1" : sender, "R1" : receiver, "I1" : incoming }, actionSequence = [ "RS", "IP", "IA", "IR", "RR" ])
        # Incoming above passes it on again
        self.novateDeal(newDealId, { "O1" : incoming, "R1" : receiver, "I1" : nextIncoming })

    def testNovatePartialNovation(self):
        logger.info(sys._getframe().f_code.co_name)
        sender = GetSession(user_prefix + PARTYA_USER_SS_SUFFIX)
        receiver = GetSession(user_prefix + PARTYB_USER_SUFFIX)
        incoming = GetSession(user_prefix + PARTYC_USER_SUFFIX)
        nextIncoming = GetSession(user_prefix + PARTYD_USER_SUFFIX)

        dealId = self.completeDirectDeal({ "A1" : sender, "B1" : receiver}, actionSequence = [ "*<", "BS", "BR", "*>" ])
        # Sender becomes outgoing
        newDealId = self.novateDeal(dealId, { "O1" : sender, "R1" : receiver, "I1" : incoming }, pct = 50, actionSequence = [ "RS", "IP", "IA", "IR", "RR" ])
        # Remaining in above now novates out
        self.novateDeal(newDealId, { "O1" : receiver, "R1" : incoming, "I1" : nextIncoming })
        # And the old deal is also novated
        newDealId2 = self.novateDeal(dealId, { "O1" : sender, "R1" : receiver, "I1" : incoming }, actionSequence = [ "RS", "IP", "IA", "IR", "RR" ])
        self.novateDeal(newDealId2, { "O1" : receiver, "R1" : incoming, "I1" : nextIncoming })

        dealId = self.completeDirectDeal({ "A1" : sender, "B1" : receiver}, actionSequence = [ "*<", "BS", "BR", "*>" ])
        # Sender becomes outgoing
        newDealId = self.novateDeal(dealId, { "O1" : sender, "R1" : receiver, "I1" : incoming }, pct = 50, actionSequence = [ "RS", "IP", "IA", "IR", "RR" ])
        # Incoming above passes it on again
        self.novateDeal(newDealId, { "O1" : incoming, "R1" : receiver, "I1" : nextIncoming })
        # And the old deal is also novated
        newDealId2 = self.novateDeal(dealId, { "O1" : sender, "R1" : receiver, "I1" : incoming }, actionSequence = [ "RS", "IP", "IA", "IR", "RR" ])
        self.novateDeal(newDealId2, { "O1" : incoming, "R1" : receiver, "I1" : nextIncoming })

if __name__ == "__main__":
    PyAPITestProgram()
