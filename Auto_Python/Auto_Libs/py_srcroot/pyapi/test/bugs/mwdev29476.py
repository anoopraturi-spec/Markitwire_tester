from pyapi.util import *
from pyapi.deal import CompleteDirectDeal, CompleteNovationDeal
from pyapi.mwxml.mwSinkUpdate import *
from pyapi.swxml import *

class TestMWDEV29476(PyAPITestCase):

    community_id = 108
    users = {'outgoing': 'bankAdapi1',
             'remaining': 'bankBdapi1',
             'incoming': 'bankCdapi1'}

    def testMWDEV29476(self):
        """ Test that null private data updates do not create new deal versions """
        path = '{{sample_trades/valid/swdml/3.0/Swaption/SWAPTION_USD_BUY_PAYERS.xml.swdml.xml}}'
        emptyUpdate = SinkUpdate(swPrivateData())

        deal = CompleteDirectDeal(self.outgoing, self.remaining, path)
        deal['sender'] = self.outgoing.DealUpdate(deal['sender'], emptyUpdate)
        self.assertEqual(self.outgoing.DealUpdate(deal['sender'], emptyUpdate), deal['sender'])

        newDeal = CompleteNovationDeal(self.outgoing, self.incoming, self.remaining, (deal['sender'], ''))['newdeal']
        newDeal['incoming'] = self.incoming.DealUpdate(newDeal['incoming'], emptyUpdate)
        self.assertEqual(self.incoming.DealUpdate(newDeal['incoming'], emptyUpdate), newDeal['incoming'])

if __name__ == "__main__":
    PyAPITestProgram()

