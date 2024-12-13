"""DealGetPrivateBookingState called directly after submitting deal causes
"Internal Server Error.  Please contact your local support desk and quote
MarkitWire incident ID C98B2CC0. (pdf_lib/pdf_entityheader.cpp:265:
    exception: Assertion failed: prettyId > 0)"
with 102004 server+API - this TestCase reproduces it"""

import swig_pyapi
from pyapi.util import PyAPITestCase, PyAPITestProgram
from pyapi.swxml import MockSession
from pyapi.deal import CompleteDirectDeal

class TestBug36969(PyAPITestCase):
    community_id = 71
    users_config = {
        'permissions': ['Clear'],
        'additional_users': ['clearinghouseAch1']
    }
    users = {'sender': 'bankAdapi1',
             'receiver': 'bankBdapi1'}

    def testBug36969(self):
        path = '{{sample_trades/valid/swdml/4.2/SingleCurrencyInterestRateSwap/o_USD_CLIENTCLEAR.xml.swdml.xml}}'
        deal = CompleteDirectDeal(self.sender, self.receiver, path, submitOnly=True)
        myPBS = self.sender.DealGetPrivateBookingState(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, 1)
        myDefaultPBS = self.sender.DealGetPrivateBookingState(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
        self.assertEqual(myPBS, myDefaultPBS)

if __name__ == '__main__':
    PyAPITestProgram()
