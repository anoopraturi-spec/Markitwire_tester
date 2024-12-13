"""API tests for iced2d Clearing House Functional Spec"""

from pyapi.util import *
from pyapi.swxml import PrivateData, Parse, GetValue
from pyapi.deal import CompleteMatchDeal
from swig_pyapi import *
from test_common import *
import time

class TestICED2D(PyAPITestCase):
    """Test ICED2D Clearing House Functional Spec"""

    users = {'sender':   'onbh_ice_ai',
             'receiver': 'onbi_ice_ai', }

    samples = ['{{sample_trades/valid/swdml/4.9/CDS_Index/SWDML_4_9_CDSIndex_Clearing_CDX_NA_HY_12_5Y_STS.xml.swdml.xml}}',
               '{{sample_trades/valid/swdml/4.9/CDS_Index/SWDML_4_9_CDSIndex_Clearing_CDX_NA_IG_12_10Y_STS.xml.swdml.xml}}',]

    def doTestMatchingClearing(self, path, start_ch, end_ch):
        """ send matching deals for the ICED2D clearing house """
        # set up the clearing house data
        pd = PrivateData(swClearingHouseId=start_ch, swClearIfEligible=True)
        self.sender.pd = self.receiver.pd = pd

        override = {
            '//swml:swTradeHeader/swml:swAutoSendForClearing': 'false',
            '//swml:tradeHeader/swml:tradeDate': time.strftime("%Y-%m-%d"),
            '//swml:swTradeHeader/swml:swClientClearing': 'false',
            }
        deal = CompleteMatchDeal(self.sender, self.receiver, path, override=override)

        swml = Parse(self.sender.DealGetSWML(SWML_RECOMMENDED, deal['sender']))
        self.assertEqual(GetValue(swml, 'swml:swPrivateData/swml:swClearing/swml:swSendForClearing'), 'true')
        self.assertEqual(GetValue(swml, 'swml:swPrivateData/swml:swClearingHouse/swml:partyId'), end_ch)

    def testMatchingICED2DGeneric(self):
        """ match an ICED2D clearing trade with the generic clearing house """
        self.doTestMatchingClearing(self.samples[0], 'ONBCHLEICEG', 'ONBCHLEICEST')

    def testMatchingICED2DIceTrust(self):
        """ match an ICED2D clearing trade with the icetrust clearing house """
        self.doTestMatchingClearing(self.samples[0], 'ONBCHLEICEST', 'ONBCHLEICEST')

    def testMatchingICED2DIceClear(self):
        """ match an ICED2D clearing trade with the iceclear clearing house (which should fail clearing) """
        with AssertAPIError(SWERR_NotEligibleForClearing):
            self.doTestMatchingClearing(self.samples[0], 'ONBCHLEICESC', 'ONBCHLEICESC')

    @disabled('Disabled until fixed by MWDEV-34732')
    def testMatchingICED2DDualListing(self):
        """ match an ICED2D clearing trade with the icetrust or iceclear clearing house """
        self.doTestMatchingClearing(self.samples[1], 'ONBCHLEICESC', 'ONBCHLEICESC')
        self.doTestMatchingClearing(self.samples[1], 'ONBCHLEICEST', 'ONBCHLEICEST')

if __name__ == '__main__':
    PyAPITestProgram()
