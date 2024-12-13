from pyapi.util import PyAPITestCase, PyAPITestProgram
from pyapi.deal import CompleteDirectDeal, CompleteAmendment
from pyapi.swxml import SetValue

class TestMWDEV37989(PyAPITestCase):

    users = {'sender'  : 'mwdev37989_send',
             'receiver': 'mwdev37989_recv'}

    def testMWDEV_37989(self):
        """ Test that the affirm of a price amendment succeeeds for an Equity Index Swap"""
        path = '{{sample_trades/valid/swdml/4.9/Equity_Index_Swap/mwdev37989_1.xml.swdml.xml}}'

        # Direct deal and price amendment should both succeed
        deal = CompleteDirectDeal(self.sender, self.receiver, path)
        values = {'//fpml:rateOfReturn/fpml:initialPrice/fpml:netPrice/fpml:amount':'150',
                  '//fpml:notional/fpml:notionalAmount/fpml:amount': '1800000'}
        CompleteAmendment(self.sender, self.receiver, deal['sender'], '', override=values)

if __name__ == "__main__":
    PyAPITestProgram()
