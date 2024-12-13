from pyapi.util import *
from pyapi.swxml import EvalXPath
from pyapi.deal import CompleteDirectDeal, CompleteNovationDeal

# MWDEV-23722 - Forward dated premiums on Swaption novations - 00681317
class TestBug40996(PyAPITestCase):

    community_id = 84
    users = {'sender': 'bankAdapi1',
             'receiver': 'bankBdapi1',
             'incoming': 'bankCdapi1'}

    # Complete novation with various premium copy options, return
    # length of premium in new novated trade.
    def _getNovPremiumLen(self, value):
        path = '{{sample_trades/valid/swdml/3.0/Swaption/bug40996_original.xml.swdml.xml}}'
        deal = CompleteDirectDeal(self.sender, self.receiver, path)
        novData = CompleteNovationDeal(self.sender, self.incoming, self.receiver, (deal['sender'], ''), copy_premium_to_new_trade=value)
        swml = self.incoming.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, novData['newdeal']['incoming'])
        return len(EvalXPath(swml, '//premium'))

    def testNovationPremiumCopy(self):
        self.assertEqual(self._getNovPremiumLen(None), 1)    # Missing copy premium element => premium present
        self.assertEqual(self._getNovPremiumLen('true'), 1)  # True copy premium element => premium present
        self.assertEqual(self._getNovPremiumLen('false'), 0) # False copy premium element => no premium present

if __name__ == "__main__":
    PyAPITestProgram()
