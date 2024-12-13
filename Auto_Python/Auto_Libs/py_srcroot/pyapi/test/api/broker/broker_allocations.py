"""Broker API allocations"""

from pyapi.util import *
from test_common import *
from pyapi.deal import CompleteBrokeredDeal
from pyapi.swxml import EvalXPath, GetValue, Parse, SampleTradeInfo, GenerateNewBrokeredDealId
from pyapi.mwxml.mwswbAllocations import *
from trilateralbrokered import DEALS

class TestBug39165(PyAPITestCase):
    """Broker API allocations"""

    # bug38929.py is now replaced with this test, hence the user names
    users = {'broker':    'bug38929 broker',
             'receiverA': 'bug38929 A',
             'receiverB': 'bug38929 B'}

    @gen_curried_tests(path = DEALS)
    def testAllocationSubmission(self, path):
        """Tests broker submission of bilateral allocated deals"""
        inf = SampleTradeInfo(None, path=path).populate()

        def MakeAllocation(amount):
            # Create a product specific allocation of the given amount including IA
            # (because we include IA, we have to manually create the allocations here)
            partyHRef = lambda party: {'href': inf.getPartyRef(party)}
            notional = allocatedNotional(inf.currency, amount)
            ia = independentAmount(paymentDetail(paymentAmount('USD', '100000')),
                                   payerPartyReference=partyHRef('A'),
                                   receiverPartyReference=partyHRef('B'))
            alloc = swbAllocation(notional, ia, swbBrokerTradeId=GenerateNewBrokeredDealId())
            if inf.allocationsRequireStreamRefs:
                alloc.payerPartyReference, alloc.receiverPartyReference = partyHRef('A'), partyHRef('B')
                alloc.swbStreamReference = {'href': inf.hash + inf.streams[0]}
            else:
                alloc.buyerPartyReference, alloc.sellerPartyReference = partyHRef('A'), partyHRef('B')
            return alloc

        inf.amount = int(float(inf.amount))
        amt1 = inf.amount / 2
        amt2 = inf.amount - amt1
        allocs = swbAllocations(swbAllocation=[MakeAllocation(amt1), MakeAllocation(amt2)])

        # Complete the allocated deal and verify its swml
        deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, path,
                                    allocations=allocs, affirmWithSwdml=True)

        for who, role  in ((self.receiverA, 'receiverA'), (self.receiverB, 'receiverB')):
            swml = Parse(who.DealGetSWML(inf.version.replace('-', '.'), deal[role]))
            # Notionals
            self.assertEqual(GetValue(swml, '//swml:swAllocation[1]/fpml:allocatedNotional/fpml:amount'), str(amt1))
            self.assertEqual(GetValue(swml, '//swml:swAllocation[2]/fpml:allocatedNotional/fpml:amount'), str(amt2))
            # Independent amounts
            swAllocations = EvalXPath(swml, '//swml:swAllocations')[0]
            self.assertEqual(GetValue(swAllocations, './/swml:swAllocation[1]/fpml:independentAmount//fpml:amount'), '100000')
            self.assertEqual(GetValue(swAllocations, './/swml:swAllocation[2]/fpml:independentAmount//fpml:amount'), '100000')

            if inf.version in ('3-0', '3-1'):
                payment = EvalXPath(swml, '//fpml:additionalPayment')[0]
                self.assertEqual(GetValue(payment, 'paymentType'), 'Independent Amount')
            else:
                payment = EvalXPath(swml, '//fpml:collateral//fpml:independentAmount')[0]

            self.assertEqual(GetValue(payment, 'amount'), '200000')

if __name__ == "__main__":
    PyAPITestProgram()
