"""Test PB must have 'NonDeliverable' permission to accept non-deliverable trades."""

from pyapi.util import *
from pyapi.deal import CompletePrimeBrokeredDeal
from pyapi.swxml import PrivateData, CreateTradeXml, Parse, GetValue, ReverseDeal

class TestMWDEV33994(PyAPITestCase):

    users = {'eb': 'MWDEV-33994_EB',
             'eu': 'MWDEV-33994_EU',
             'pb': 'MWDEV-33994_PB'}

    def testPBAcceptWithoutRelevantPermissionToAffirm(self):

        # set the PCH of PB and EB sides on the parent trade as ONBCHLEB1
        # the PCH of the EU leg should default to ONBCHLEA1
        self.eb.pd = PrivateData(swClearingHouseId = "ONBCHLEB1")
        self.pb.pd = PrivateData(swClearingHouseId = "ONBCHLEB1")

        dvhs = CompletePrimeBrokeredDeal(self.eb, self.eu, self.pb, '{{sample_trades/valid/swdml/3.0/SingleCurrencyInterestRateSwap/bug38552.xml.swdml.xml}}')

        #check PB EU leg has ONBCHLEA1 as PCH.
        euswml_onPBEULeg = Parse(self.eu.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, dvhs['euchild']['endUser']))
        euPCH = GetValue(euswml_onPBEULeg, '//swml:swPrivateData/swml:swClearingHouse/fpml:partyId')
        self.assertEqual(euPCH, "ONBCHLEA1")

if __name__ == "__main__":
    PyAPITestProgram()
