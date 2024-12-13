"""API test script for CME clearing"""

from pyapi.util import *
from pyapi.swxml import PrivateData, GetValue, ImportFragmentAfter, Print
from pyapi.deal import CompleteDirectDeal, CompleteBilateralClearingDeal
from util import AddClearingInfo

class TestCMEClearing(PyAPITestCase):

    users = {'sender':   'MWDEV34058_EB',
             'receiver': 'MWDEV34058_Client',
             'clearer':  'MWDEV34058_Clearer'}

    path = '{{sample_trades/valid/swdml/3.0/SingleCurrencyInterestRateSwap/Notifications_IRS_3_0.xml.swdml.xml}}'

    def _CH_override(self, swdml):
        return AddClearingInfo(swdml, True, True, 'ONBCHLEC1')

    def testBackloadingFlag(self):
        """ Check that the originating event is correctly set to backloading for a backloaded CC deal """
        self.receiver.pd = PrivateData(swClearingBrokerId='ONBBKLEB1', swPrivateFundId='ONBEULEA1')
        deal = CompleteDirectDeal(self.sender, self.receiver, self.path, override=self._CH_override)
        del self.receiver.pd

        deal = CompleteBilateralClearingDeal(self.sender, self.receiver, self.clearer, deal, ['',''], '', isAutoClear=True)
        swml = self.receiver.DealGetXML(deal['receiver'], swig_pyapi.SWML_RECOMMENDED, swig_pyapi.SWX_SWML)
        cpty = GetValue(swml, "//fpml:party[@id='partyA']/fpml:partyId")
        partyA_is_member = GetValue(swml, "swml:swHeader/swml:swClearingParties/swml:swClearingParty[partyReference/@href='#partyA']/swml:swClearingMember")
        self.assertEqual(cpty, "ONBBKLEB1")
        self.assertEqual(partyA_is_member, "true")

if __name__ == "__main__":
    PyAPITestProgram()
