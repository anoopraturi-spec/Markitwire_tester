"""STU can transfer incoming pre-pickup"""

from pyapi.util import *
from pyapi.swxml import PrivateData
from pyapi.deal import CompleteDirectDeal, CompleteNovationDeal, DealProcess

class TestBug33256(PyAPITestCase):

    community_id = 59
    users_config = {
        'users_permissions': {'incoming_stu': ['Transfer.SuperUser', 'ViewNonPickedUpTrades']}
    }
    users = {'outgoing':     'bankAdapi1',
             'remaining':    'bankBdapi1',
             'incoming':     'bankCdapi1',
             'incoming_2':   'bankCdapi2',
             'incoming_stu': 'bankCdapi3'}

    def testStuCanTransferIncomingPrePickup(self):

        # Create a released trade between outgoing and remaining
        path = '{{sample_trades/valid/swdml/4.2/SingleCurrencyInterestRateSwap/o_IRS_JPY_VANILLA_PAY_WITH_BREAK_2000_ISDA.xml.swdml.xml}}'
        deal = CompleteDirectDeal(self.outgoing, self.remaining, path)

        # Submit Novation
        conf = CompleteNovationDeal(self.outgoing, self.incoming, self.remaining, (deal['sender'], path), submitOnly=True)['confirmation']

        # STU transfers to new incoming
        self.incoming_stu.DealTransfer(conf['incoming'], PrivateData(), self.incoming_2, "")

        # Complete the novation
        DealProcess((self.outgoing, self.remaining, self.incoming_2), [(conf['dealId'], 1)], isNovation=True)

if __name__ == "__main__":
    PyAPITestProgram()
