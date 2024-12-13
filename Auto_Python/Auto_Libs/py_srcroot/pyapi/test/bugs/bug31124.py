"""Api crashes when second outgoing picks up after transfer."""

from swig_pyapi import *
from pyapi.util import *
from pyapi.deal import CompleteDirectDeal, CompleteNovationDeal, CompleteAmendment
from pyapi.swxml import SetValue, RemoveNode

# ENG-4961 - Novation : problem amending new-novated trades via the API
class TestBug31124(PyAPITestCase):

    community_id = 49
    users = {'outgoing': 'bankAdapi1',
             'remaining': 'bankBdapi1',
             'incoming': 'bankCdapi1'}

    def testAmendNovation(self):
        # Run initial trade to completion and novate it
        path = '{{sample_trades/valid/swdml/4.2/SingleCurrencyInterestRateSwap/o_IRS_JPY_VANILLA_PAY_WITH_BREAK_2000_ISDA.xml.swdml.xml}}'
        deal = CompleteDirectDeal(self.outgoing, self.remaining, path)
        deal = CompleteNovationDeal(self.outgoing, self.incoming, self.remaining, (deal['sender'], ''))['newdeal']

        def override(swdml):
            swdml = SetValue(swdml, 'tradeDate', '2007-05-25')
            swdml = RemoveNode(swdml, 'novation')
            return swdml
        # Submit the amendment to the remaining party. Note that if you get this wrong
        # you'll get the error from bug 31124
        CompleteAmendment(self.incoming, self.remaining, deal['incoming'], path, override=override)

if __name__ == "__main__":
    PyAPITestProgram()
