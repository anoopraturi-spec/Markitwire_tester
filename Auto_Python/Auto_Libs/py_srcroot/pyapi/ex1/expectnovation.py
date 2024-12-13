from expectation import Expectation
from notifications import Pattern


class EventIdPattern(Pattern):
    def dealCriteria(self, deal):
        return {"eventId": deal.tradeId}

CSNovatedPartial = EventIdPattern(contractState="Novated-Partial")
CSNewNovated = EventIdPattern(contractState="New-Novated")
