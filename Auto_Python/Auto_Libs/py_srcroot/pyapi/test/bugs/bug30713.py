"""Bug30713 Broker withdrawing an index option, then resubmitting with % details removed"""

from pyapi.util import PyAPITestCase, PyAPITestProgram
from pyapi.swxml import Parse, RemoveNode
from pyapi.deal import CompleteBrokeredDeal
from swig_pyapi import SWS_LATESTVERSION

class TestBug30713(PyAPITestCase):
    """Ensure a deal with Equity Option details can be submitted, withdrawn, then resubmitted without these details"""

    community_id = 47
    users_config = {
        'mcas': 'Equity Index Option'
    }
    users = {'broker': 'brokerAbr1',
             'partyA': 'bankAdapi1',
             'partyB': 'bankBdapi1'}

    def testBug30713(self):
        # Submit
        path = '{{sample_trades/valid/swbml/4.9/Equity_Index_Option/bug30713.xml.swbml.xml}}'
        deal = CompleteBrokeredDeal(self.broker, self.partyA, self.partyB, path, submitOnly=True)
        swbml = Parse(self.broker.BrokeredDealGetXML(deal['brokerId'], SWS_LATESTVERSION, SWS_LATESTVERSION))
        swbml = RemoveNode(swbml, 'swbEquityOptionDetails')
        self.broker.DealWithdraw(deal['brokerId'])
        self.broker.ReSubmitNewBrokeredDeal(self.partyA, self.partyB, swbml)
        self.broker.DealWithdraw(deal['brokerId'])

if __name__ == "__main__":
    PyAPITestProgram()
