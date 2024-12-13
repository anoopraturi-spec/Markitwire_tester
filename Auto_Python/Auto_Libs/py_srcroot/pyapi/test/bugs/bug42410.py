"""Submit PB trade"""

from swig_pyapi import *
from pyapi.util import *
from pyapi.swxml import *
from pyapi.deal import CompletePrimeBrokeredDeal


class TestBug42410(PyAPITestCase):
    """Ensure we can submit Netting String in allocations and it is correctly set in the deal xml"""

    community_id = 90
    users_config = {
        'permissions': ['Clear'],
        'additional_users': ['clearinghouseAch1']
    }
    users = {'execBroker':  'bankAdapi1',
             'endUser':     'enduserAeut1',
             'primeBroker': 'bankBdapi1'}

    def testBug42410(self):

        self.execBroker.pd = PrivateData(self.execBroker, swNettingString="Block Netting String")

        dvhs = CompletePrimeBrokeredDeal(self.execBroker, self.endUser, self.primeBroker, '{{sample_trades/valid/swdml/4.2/OIS/bug42410.xml.swdml.xml}}')
        swml = self.execBroker.DealGetSWML('4.2', dvhs['parent']['execBroker'])
        privdata = EvalXPath(swml, '//swml:swPrivateData')[0]
        self.assertEqual(GetValue(privdata, 'swNettingString'), "Block Netting String")

        allocs = EvalXPath(swml, '//swml:swAllocation')
        self.assertEqual(len(allocs), 4)
        for alloc in allocs:
            self.assertEqual(GetValue(alloc, 'swNettingString'), "Alloc Netting")

if __name__ == "__main__":
    PyAPITestProgram()
