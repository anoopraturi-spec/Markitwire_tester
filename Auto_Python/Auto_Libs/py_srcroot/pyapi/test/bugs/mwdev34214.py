"""API test script for MWDEV-34214 - modified from test script for Bug 28400"""

from swig_pyapi import *
from pyapi.mwxml.mwSinkUpdate import *
from pyapi.util import *
from pyapi.swxml import PrivateData, Parse, GetValue, EvalXPath
from pyapi.deal import CompleteDirectDeal

class TestBug28400(PyAPITestCase):
    """"Pre-pick up transfer test with originator unilateral update of Private Deal Sink Confirmation immediately following submission"""

    community_id = 115
    users = {'sender': 'bankAdapi1',
             'receiver': 'bankBdapi1',
             'dealsink': 'bankAds1',
             'transferee': 'bankBdapi2'}

    def testPrepickupTransfer(self):
        """Tests a deal being transferred before having being picked up with a prior dealsink update by the originating participant"""
        # Submit deal
        path = "{{sample_trades/valid/swdml/4.2/SingleCurrencyInterestRateSwap/o_IRS_JPY_VANILLA_PAY_WITH_BREAK_2000_ISDA.xml.swdml.xml}}"
        deal = CompleteDirectDeal(self.sender, self.receiver, path, submitOnly=True)

        """do the unilateral update to Private Deal Sink Confirmation"""
        self.dealsink.DealUpdate(deal['sender'], SinkUpdate(swPrivateData(swPrivateDealSinkConfirmation=1)))


        # Transfer to transferee, note that receiver user doesn't have a default book
        trans_dvh = self.receiver.DealTransfer(deal['receiver'], PrivateData(), self.transferee, "")
        trans_dvh = self.transferee.waitFor({'dealId': deal['dealId'], 'newState': SWDS_PendingDirectDealWithMe})['dvh']

        # Verify the book and private version
        swml = Parse(self.transferee.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, trans_dvh))
        self.assertEqual(len(EvalXPath(swml, 'swTradingBookId')), 0)
        self.assertEqual(GetValue(swml, 'swPrivateDataVersionId'), '0') # Not picked up - PV 0

        # Transferee picks up the deal and then "normal" transfer to the original receiver
        trans_dvh = self.transferee.DealPickup(trans_dvh, PrivateData())
        self.transferee.DealTransfer(trans_dvh, PrivateData(), self.receiver, "")
        self.transferee.waitFor({"newState": SWDS_DealUpdated, "newStateStr": "Transferred", 'dealId': deal['dealId']})


if __name__ == "__main__":
    PyAPITestProgram()
