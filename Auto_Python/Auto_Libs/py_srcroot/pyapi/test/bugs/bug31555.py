"""Submit PB trade with allocations"""

from swig_pyapi import *
from pyapi.util import *
from pyapi.swxml import *
from pyapi.deal import CompletePrimeBrokeredDeal


class TestBug31555(PyAPITestCase):

    community_id = 52
    users = {'execBroker':  'bankAdapi1',
             'endUser':     'enduserAeut1',
             'primeBroker': 'bankBdapi1'}

    def testPrimeBrokeredAllocatedDeal(self):
        """Ensure a prime-brokered deal with allocations can be completed"""
        path = '{{sample_trades/valid/swdml/3.0/SingleCurrencyInterestRateSwap/Bug31555_Allocated_For_PB.xml.swdml.xml}}'
        dvhs = CompletePrimeBrokeredDeal(self.execBroker, self.endUser, self.primeBroker, path)

        # EB-PB deal should not be allocated
        swml = Parse(self.execBroker.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, dvhs['ebchild']['execBroker']))
        self.assertFalse(swml.xpath('//swAllocations'))

        # EU-PB deal should be allocated
        swml = Parse(self.endUser.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, dvhs['euchild']['endUser']))
        self.assertTrue(swml.xpath('//swAllocations'))

        # EU_PB deal should spawn 4 allocation children
        for _ in xrange(4):
            self.endUser.waitFor({'productType': 'IRS', 'contractState':'New-Allocation', 'newStateStr':'Released',
                                  'swAllocatedParentTradeId' : dvhs['euchild']['dealId']})

if __name__ == "__main__":
    PyAPITestProgram()
