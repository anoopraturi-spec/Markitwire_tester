"""API test script for CME clearing"""

from pyapi.util import *
from pyapi.swxml import PrivateData, GetValue, ImportFragmentAfter
from pyapi.deal import CompleteDirectDeal, CompleteBilateralClearingDeal
from util import AddClearingInfo

class TestCMEClearing(PyAPITestCase):

    users = {'sender':   'MWDEV37966_EB',
             'receiver': 'MWDEV37966_Client',
             'clearer':  'MWDEV37966_Clearer'}

    path = '{{sample_trades/valid/swdml/3.0/SingleCurrencyInterestRateSwap/Notifications_IRS_3_0.xml.swdml.xml}}'

    def _CH_override(self, swdml):
        swdml = AddClearingInfo(swdml, True, True, 'ONBCHLEC1')
        bl = "<swBackLoadingFlag>true</swBackLoadingFlag>"
        return ImportFragmentAfter(swdml, 'swClearingHouse', bl, 'swml')

    def testBackloadingFlag(self):
        """ Check that the originating event is correctly set to backloading for a backloaded CC deal """
        self.receiver.pd = PrivateData(swClearingBrokerId='ONBBKLEB1', swPrivateFundId='ONBEULEA1')
        deal = CompleteDirectDeal(self.sender, self.receiver, self.path, override=self._CH_override)
        del self.receiver.pd

        deal = CompleteBilateralClearingDeal(self.sender, self.receiver, self.clearer, deal, ['',''], '', isAutoClear=True)
        cXml = self.clearer.DealGetXML(deal['clearer'], swig_pyapi.FpML_4_2, swig_pyapi.SWX_Clearing)
        self.assertEqual(GetValue(cXml, 'swOriginatingEvent'), 'backloading')

if __name__ == "__main__":
    PyAPITestProgram()
