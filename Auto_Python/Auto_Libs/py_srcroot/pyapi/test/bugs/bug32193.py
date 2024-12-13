from pyapi.util import PyAPITestCase, PyAPITestProgram
from pyapi.deal import CompleteDirectDeal


# MWDEV-19597 - SWML valiadation on the server fails generating version 3.0 SWML
class TestBug32193(PyAPITestCase):

    community_id = 55
    users = {'sender': 'bankAdapi1',
             'receiver': 'bankBdapi1'}

    def testBug32193(self):
        # Pick a random vanilla IRS
        path = '{{sample_trades/valid/swdml/3.0/SingleCurrencyInterestRateSwap/USD_IMM_MAR.xml.swdml.xml}}'
        deal = CompleteDirectDeal(self.sender, self.receiver, path, submitOnly=True)
        self.sender.DealGetSWML("3.0", deal['sender'])

if __name__ == "__main__":
    PyAPITestProgram()
