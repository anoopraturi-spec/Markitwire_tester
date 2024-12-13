"""MWDEV-24135 - Assertion failed: i->m_prettyId != prettyId"""

from pyapi.util import *
from pyapi.swxml import MakeAllocationTradeXml, MockSession, PrivateData
from pyapi.deal import CompleteDirectDeal, CompleteNovationDeal
from operator import itemgetter

class TestMWDEV24135(PyAPITestCase):

    community_id = 88
    users = {'sender':   'bankAdapi1',
             'receiver': 'bankBdapi1',
             'incoming': 'bankCdapi1'}

    NUM_ALLOCATIONS = 2

    def testMWDEV_24135(self):
        """ Ensure that novated allocation children cannot be withdrawn """
        # Complete a direct deal where buyside client affirms back with 2 allocations
        path = '{{sample_trades/valid/swdml/3.0/SingleCurrencyInterestRateSwap/1_IRS001.xml.swdml.xml}}'
        addAllocs = lambda who, dvh, swdml: MakeAllocationTradeXml(swdml, [{}] * self.NUM_ALLOCATIONS)
        deal = CompleteDirectDeal(self.sender, self.receiver, path, affirmWithSwdml=addAllocs)

        # Collect the dvh & app id of the allocated children
        nfs = [self.receiver.waitFor({'contractState':'New-Allocation', 'newStateStr':'Released',
                                      'swAllocatedParentTradeId': deal['dealId']}) for i in xrange(self.NUM_ALLOCATIONS)]
        dvhs, ids = zip(*map(itemgetter('dvh', 'dealId'), nfs))

        # Reciever of the original deal submits novations of the children
        outgoing, incoming, remaining = self.receiver, self.incoming, self.sender
        novations = [CompleteNovationDeal(outgoing, incoming, remaining, (dvh, ''), submitOnly=True) for dvh in dvhs]

        # Outgoing gets the notifications of the old trades.
        for i in range(self.NUM_ALLOCATIONS):
            n = outgoing.waitFor({'contractState': 'Novated', 'newStateStr': 'Sent', 'dealId': set(ids)})
            # Withdrawing the children should give action unavailable
            self.assertAPIError(outgoing.DealWithdraw, (n['dvh'],), swig_pyapi.SWERR_ActionUnavailable)

        # The original novations can be withdrawn, however
        for novData in novations:
            outgoing.DealWithdraw(novData['confirmation']['outgoing'])

if __name__ == "__main__":
    PyAPITestProgram()
