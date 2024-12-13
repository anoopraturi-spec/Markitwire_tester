from pyapi.util import *
from pyapi.deal import *
from pyapi.swxml import GetValue

# MWDEV-21544 - Non-deliverable CNY 7 Days Repo Swap
class TestBug35976(PyAPITestCase):

    community_id = 68
    users_config = {'permissions': ['NonDeliverable']}
    users = {'sender': 'bankAdapi1',
             'receiver': 'bankBdapi1',
             'incoming': 'bankCdapi1'}

    def test_NovateTradeWithNewIndex(self):
        """ Ensure direct + novation deals can be submitted with the new index, and check new index appears in novation swdml """
        path = '{{sample_trades/valid/swdml/3.0/SingleCurrencyInterestRateSwap/bug35976_SCIRS_CNY_NewIndex.xml.swdml.xml}}'

        deal = CompleteDirectDeal(self.sender, self.receiver, path)
        swdml = self.sender.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
        self.assertEqual(GetValue(swdml, 'floatingRateIndex'), "CNY-CNREPOFIX=CFXS-Reuters")

        oldDeal = CompleteNovationDeal(self.sender, self.incoming, self.receiver, (deal['sender'], ''))['olddeal']

        swdml = self.receiver.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, oldDeal['remaining'])
        self.assertEqual(GetValue(swdml, 'floatingRateIndex'), "CNY-CNREPOFIX=CFXS-Reuters")

if __name__ == '__main__':
    PyAPITestProgram()
