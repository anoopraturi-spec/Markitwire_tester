"""API test script for notifications"""

from notifications import *
from pyapi.util import PyAPITestProgram

# The users to use
BROKER_USER = 'ONNABbrokerAbr1'
PARTYA_USER = 'ONNABbankAdapi1'
PARTYA_USER2 = 'ONNABbankAdapi2'
PARTYB_USER = 'ONNABbankBdapi1'
PARTYC_USER = 'ONNABbankCdapi1'
PARTYD_USER = 'ONNABbankDdapi1'
EUA_USER = 'ONNABenduserAeut1'

class TestNovationSpecialNotifications(TestNotifications):
    def testPartialNovationHappyPath(self):
        logger.info(sys._getframe().f_code.co_name)
        sender = GetSession(PARTYA_USER)
        receiver = GetSession(PARTYB_USER)
        incoming = GetSession(PARTYC_USER)

        dealId = self.completeDirectDeal({ "A1" : sender, "B1" : receiver}, actionSequence = [ "*<", "AS", "BP", "BA", "AR", "BR", "*>" ])
        self.novateDeal(dealId, { "O1" : sender, "R1" : receiver, "I1" : incoming }, pct = 50)

    def testNovationEUHappyPath(self):
        logger.info(sys._getframe().f_code.co_name)
        sender = GetSession(PARTYA_USER)
        receiver = GetSession(EUA_USER)
        incoming = GetSession(PARTYC_USER)

        dealId = self.completeDirectDeal({ "A1" : sender, "B1" : receiver}, actionSequence = [ "*<", "AS", "BP", "BA", "AR", "*>" ])
        self.novateDeal(dealId, { "O1" : receiver, "R1" : sender, "I1" : incoming })

    def testPartialNovationHappyPathAmends(self):
        logger.info(sys._getframe().f_code.co_name)
        sender = GetSession(PARTYA_USER)
        receiver = GetSession(PARTYB_USER)
        incoming = GetSession(PARTYC_USER)

        dealId = self.completeDirectDeal({ "A1" : sender, "B1" : receiver}, actionSequence = [ "*<", "AS", "BP", "BA", "AR", "BR", "*>" ])
        newDealId = self.novateDeal(dealId, { "O1" : sender, "R1" : receiver, "I1" : incoming }, pct = 50)
        self.completeDirectDeal({ "A1" : sender, "B1" : receiver}, actionSequence = [ "ASA(%d)" % dealId, "BP", "BA", "AR", "BR", "*>" ])
        self.completeDirectDeal({ "A1" : incoming, "B1" : receiver}, actionSequence = [ "ASA(%d)" % newDealId, "BP", "BA", "AR", "BR", "*>" ])

    def testNovateNovation(self):
        logger.info(sys._getframe().f_code.co_name)
        sender = GetSession(PARTYA_USER)
        receiver = GetSession(PARTYB_USER)
        incoming = GetSession(PARTYC_USER)
        nextIncoming = GetSession(PARTYD_USER)

        dealId = self.completeDirectDeal({ "A1" : sender, "B1" : receiver}, actionSequence = [ "*<", "AS", "BP", "BA", "AR", "BR", "*>" ])
        # Sender becomes outgoing
        newDealId = self.novateDeal(dealId, { "O1" : sender, "R1" : receiver, "I1" : incoming })
        # Remaining in above now novates out
        self.novateDeal(newDealId, { "O1" : receiver, "R1" : incoming, "I1" : nextIncoming })

        dealId = self.completeDirectDeal({ "A1" : sender, "B1" : receiver}, actionSequence = [ "*<", "AS", "BP", "BA", "AR", "BR", "*>" ])
        # Sender becomes outgoing
        newDealId = self.novateDeal(dealId, { "O1" : sender, "R1" : receiver, "I1" : incoming })
        # Incoming above passes it on again
        self.novateDeal(newDealId, { "O1" : incoming, "R1" : receiver, "I1" : nextIncoming })

    def testNovatePartialNovation(self):
        logger.info(sys._getframe().f_code.co_name)
        sender = GetSession(PARTYA_USER)
        receiver = GetSession(PARTYB_USER)
        incoming = GetSession(PARTYC_USER)
        nextIncoming = GetSession(PARTYD_USER)

        dealId = self.completeDirectDeal({ "A1" : sender, "B1" : receiver}, actionSequence = [ "*<", "AS", "BP", "BA", "AR", "BR", "*>" ])
        # Sender becomes outgoing
        newDealId = self.novateDeal(dealId, { "O1" : sender, "R1" : receiver, "I1" : incoming }, pct = 50)
        # Remaining in above now novates out
        self.novateDeal(newDealId, { "O1" : receiver, "R1" : incoming, "I1" : nextIncoming })
        # And the old deal is also novated
        newDealId2 = self.novateDeal(dealId, { "O1" : sender, "R1" : receiver, "I1" : incoming })
        self.novateDeal(newDealId2, { "O1" : receiver, "R1" : incoming, "I1" : nextIncoming })

        dealId = self.completeDirectDeal({ "A1" : sender, "B1" : receiver}, actionSequence = [ "*<", "AS", "BP", "BA", "AR", "BR", "*>" ])
        # Sender becomes outgoing
        newDealId = self.novateDeal(dealId, { "O1" : sender, "R1" : receiver, "I1" : incoming }, pct = 50)
        # Incoming above passes it on again
        self.novateDeal(newDealId, { "O1" : incoming, "R1" : receiver, "I1" : nextIncoming })
        # And the old deal is also novated
        newDealId2 = self.novateDeal(dealId, { "O1" : sender, "R1" : receiver, "I1" : incoming })
        self.novateDeal(newDealId2, { "O1" : incoming, "R1" : receiver, "I1" : nextIncoming })


if __name__ == "__main__":
    PyAPITestProgram()
