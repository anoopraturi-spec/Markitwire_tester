"""Api crashes when second outgoing picks up after transfer."""

from swig_pyapi import *

from pyapi.util import *
from pyapi.deal import CompleteDirectDeal, CompleteNovationDeal
from pyapi.swxml import PrivateData

# MWDEV-18691 - novation: API crash when outgoing tranferee picksup prior to remaining pickup.
class TestBug30272(PyAPITestCase):
    """Api crashes when second outgoing picks up after transfer."""

    community_id = 42
    users = {'outgoing1': 'bankAdapi1',
             'outgoing2': 'bankAdapi2',
             'remaining': 'bankBdapi1',
             'incoming': 'bankCdapi1'}

    def testSecondOutgoingCanPickup(self):
        """Make sure that a second outgoing can pickup a trade after a transfer."""
        # Run initial trade to completion
        path = "{{sample_trades/valid/swdml/4.2/SingleCurrencyInterestRateSwap/o_IRS_JPY_VANILLA_PAY_WITH_BREAK_2000_ISDA.xml.swdml.xml}}"
        deal = CompleteDirectDeal(self.outgoing1, self.remaining, path)
        deal = CompleteNovationDeal(self.outgoing1, self.incoming, self.remaining, (deal['sender'], path), submitOnly=True)
        conf = deal['confirmation']

        # Transfer
        self.outgoing1.DealTransfer(conf['outgoing'], PrivateData(self.outgoing1), self.outgoing2, '')

        # Now second outgoing picks up
        dvh = self.outgoing2.waitFor({'dealId': conf['dealId'], 'newState': SWDS_IncomingTransfer})['dvh']
        self.outgoing2.DealPickup(dvh, PrivateData(self.outgoing2))

if __name__ == "__main__":
    PyAPITestProgram()
