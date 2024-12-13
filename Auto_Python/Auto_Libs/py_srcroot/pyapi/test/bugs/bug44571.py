"""bug44571 Index Variance Swap and Basis Swap, Incorrect Validation/Error Msg on 1 side cancellation and affirm"""

from pyapi.util import *
from pyapi.deal import CompleteBrokeredDeal, CompleteCancellation

class TestBug44571(PyAPITestCase):

    community_id = 96
    users_config = {'mcas': ['Equity Index Variance Swap']}
    users = {'broker'   : 'brokerAbr1',
             'receiverA': 'bankAdapi1',
             'receiverB': 'bankBdapi1'}

    def testBug44571(self):
        for path in [ '{{sample_trades/valid/swbml/4.9/Index_Variance_Swap/bug44571_invarswap.xml.swbml.xml}}',
                      '{{sample_trades/valid/swbml/4.2/Single_Currency_Basis_Swap/bug44571_bsw.xml.swbml.xml}}' ]:

            dvhs = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, path)
            CompleteCancellation(self.receiverA, self.receiverB, dvhs['receiverA'], '')

if __name__ == "__main__":
    PyAPITestProgram()
