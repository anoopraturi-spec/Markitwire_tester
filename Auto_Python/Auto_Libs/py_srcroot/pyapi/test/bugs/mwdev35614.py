"""API test script for Bug 35614, PrePickupTransfer of Brokered Trades"""

from swig_pyapi import *
from pyapi.util import *
from pyapi.swxml import PrivateData, Parse, GetValue, EvalXPath
from pyapi.deal import CompleteBrokeredDeal

class TestBug35614(PyAPITestCase):
    """"Pre-pick up transfer of brokered trade tests"""

    community_id = 116
    users = {'broker': 'brokerAbr1',
             'receiverA': 'bankAdapi1',
             'receiverB': 'bankBdapi1',
             'transfereeB': 'bankBdapi2'}

    def testPrepickupTransferOfBrokered(self):
        """Tests a brokered deal being transferred before having being picked up"""

        # Load deal, address it and submit it
        path = '{{sample_trades/valid/swbml/4.2/SingleCurrencyInterestRateSwap/o_IRS_USD_VANILLA_PAY_ZERO_BROKERAGE_SWBML_42.xml.swbml.xml}}'
        deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, path, submitOnly=True)

        # Transfer to transferee, note that receiver user doesn't have a default book
        trans_dvh = self.receiverB.DealTransfer(deal['receiverB'], PrivateData(), self.transfereeB, "")
        trans_dvh = self.transfereeB.waitFor({'dealId': deal['dealId'], 'newState': SWDS_PendingBrokeredDeal})['dvh']

        # Verify the book and private version
        swml = Parse(self.transfereeB.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, trans_dvh))
        self.assertEqual(len(EvalXPath(swml, 'swTradingBookId')), 0)
        self.assertEqual(GetValue(swml, 'swPrivateDataVersionId'), '0') # Not picked up - PV 0

        # Transferee picks up the deal and then "normal" transfer to the original receiver
        trans_dvh = self.transfereeB.DealPickup(trans_dvh, PrivateData())
        self.transfereeB.DealTransfer(trans_dvh, PrivateData(), self.receiverB, "")
        self.transfereeB.waitFor({"newState": SWDS_DealUpdated, "newStateStr": "Transferred", 'dealId': deal['dealId']})


    def testPrepickupTransferAfterRejectResubmit(self):
        """Tests a brokered deal being transferred after being rejected and resubmitted"""

        # Load deal, address it and submit it
        path = '{{sample_trades/valid/swbml/4.2/SingleCurrencyInterestRateSwap/o_IRS_USD_VANILLA_PAY_ZERO_BROKERAGE_SWBML_42.xml.swbml.xml}}'
        deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, path, submitOnly=True)

        # Reject deal
        dvh = self.receiverB.DealRejectDK(deal['receiverB'], '')

        # Broker Resubmit
        self.broker.Poll(1000,1000)
        swbml = Parse(self.broker.BrokeredDealGetXML(deal['brokerId'], SWS_LATESTVERSION, SWS_LATESTVERSION))
        self.broker.ReSubmitNewBrokeredDeal(self.receiverA, self.receiverB, swbml)
        dvh = self.receiverB.waitFor({'dealId': deal['dealId'], 'newState': SWDS_PendingBrokeredDeal})['dvh']

        # Transfer to transferee, note that receiver user doesn't have a default book
        trans_dvh = self.receiverB.DealTransfer(dvh, PrivateData(), self.transfereeB, "")
        trans_dvh = self.transfereeB.waitFor({'dealId': deal['dealId'], 'newState': SWDS_PendingBrokeredDeal})['dvh']

        # Verify the book and private version
        swml = Parse(self.transfereeB.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, trans_dvh))
        self.assertEqual(len(EvalXPath(swml, 'swTradingBookId')), 0)
        self.assertEqual(GetValue(swml, 'swPrivateDataVersionId'), '0')

        # Transferee picks up the deal and then "normal" transfer to the original receiver
        trans_dvh = self.transfereeB.DealPickup(trans_dvh, PrivateData())
        self.transfereeB.DealTransfer(trans_dvh, PrivateData(), self.receiverB, "")
        self.transfereeB.waitFor({"newState": SWDS_DealUpdated, "newStateStr": "Transferred", 'dealId': deal['dealId']})


if __name__ == "__main__":
    PyAPITestProgram()
