"""Bug 43017 test case - InternalError in SW_DealSinkGetSWML with partially novated deal novated again"""

from pyapi.util import *
from pyapi.deal import CompleteDirectDeal, CompleteNovationDeal

class TestBug43017(PyAPITestCase):

    community_id = 93
    users = {'outgoing': 'bankAdapi1',
             'remaining': 'bankBdapi1',
             'incoming': 'bankCdapi1'}

    def Bug43017Impl(self, novate):
        # 1) Book an New trade or New-Allocation (ID = ABCD):
        path = '{{sample_trades/valid/swdml/3.0/Swaption/SWAPTION_USD_BUY_PAYERS.xml.swdml.xml}}'
        deal = CompleteDirectDeal(self.outgoing, self.remaining, path)

        if novate:
            # 2) Outgoing party Partially Novates ABCD. Take deal to released:
            oldDeal = CompleteNovationDeal(self.outgoing, self.incoming, self.remaining, (deal['sender'], ''), partial=True)['olddeal']
            dvh = oldDeal['outgoing']
        else:
            dvh = deal['sender']

        # Check that it works before second novation:
        self.remaining.DealSinkGetSWML('4.2', deal['dealId'], -1, -1)

        # 3) Outgoing party initiates complete (or partial) novation of remaining notional on ABCD. Leave this at Pending.
        CompleteNovationDeal(self.outgoing, self.incoming, self.remaining, (dvh, ''), submitOnly=True)

        for maj in [-1, 1, 2, 3] if novate else [-1, 1, 2]:
            self.remaining.DealSinkGetSWML('4.2', deal['dealId'], maj, -1)

    def testBug43017_1(self):
        """Test without a prior novation"""
        self.Bug43017Impl(False)

    def testBug43017_2(self):
        """Test with a prior novation"""
        self.Bug43017Impl(True)

if __name__ == "__main__":
    PyAPITestProgram()
