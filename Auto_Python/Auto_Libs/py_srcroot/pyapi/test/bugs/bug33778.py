"""API test script for Bug 33778"""

from pyapi.util import PyAPITestCase, PyAPITestProgram, AssertAPIErrorIf
from pyapi.swxml import MockSession
from pyapi.deal import CompleteDirectDeal
import swig_pyapi

class TestBug33778(PyAPITestCase):

    community_id = 62
    users_config = {
        'attributes': {'IndependentAmount': 'T'},
        'mcas': ['Equity Index Option']
    }
    users = {'sender': 'bankAdapi1',
             'receiver': 'bankBdapi1'}

    def testBug33778(self):
        # Create and send a deal to get the SWDML of.
        for path, shouldFail in [
            ('{{sample_trades/valid/swdml/4.9/Equity_Index_Option/4.9_EIO_INR_CashSettledCrossccy.xml.swdml.xml}}', True),
            ('{{sample_trades/valid/swdml/4.2/SingleCurrencyInterestRateSwap/o_USD_VANILLA_REC.xml.swdml.xml}}', False),
            ]:

            with AssertAPIErrorIf(shouldFail, swig_pyapi.SWERR_UnsupportedXmlVersion):
                deal = CompleteDirectDeal(self.sender, self.receiver, path, submitOnly=True)
                self.sender.DealGetSWDML('4-2', deal['sender'])

if __name__ == "__main__":
    PyAPITestProgram()
