"""API test script for Bug 30185"""

from pyapi.util import PyAPITestCase, PyAPITestProgram
from pyapi.swxml import GeneratePositionChangeXML
from pyapi.deal import CompleteDirectDeal, CompletePositionChange
from test_common import disabled
import swig_pyapi

class TestBug30185(PyAPITestCase):

    community_id = 41
    users_config = {
        'mcas': ['Equity Share Swap']
    }
    users = {'sender'  : 'bankAdapi1',
             'receiver': 'bankBdapi1'}

    def _doPositionChange(self, deal, ccy = None):
        swdml = self.sender.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
        posXml = GeneratePositionChangeXML(swdml, terminationType='Partial', priceCurrency=ccy)
        CompletePositionChange(self.sender, self.receiver, deal['sender'], posXml)

    def testLongFormTrade(self):

        path = '{{sample_trades/valid/swdml/4.9/Equity_Share_Swap/ESWLF_bmwDefault_FX.xml.swdml.xml}}'
        deal = CompleteDirectDeal(self.sender, self.receiver, path, affirmWithSwdml=True)
        self._doPositionChange(deal, 'GBP')

    def testShortFromTrade(self):

        path = '{{sample_trades/valid/sf_swdml/4.9/EquitySwap/EuropeParameterDrivenPaymentDrivenDeltaCrossSF.xml.swdml.xml}}'
        deal = CompleteDirectDeal(self.sender, self.receiver, path, affirmWithSwdml=True, shortForm=True)
        self._doPositionChange(deal, 'EUR')

if __name__ == "__main__":
    PyAPITestProgram()
