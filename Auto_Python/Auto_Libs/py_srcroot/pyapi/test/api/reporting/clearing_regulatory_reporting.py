"""API test script for DF fields in Clearing XML ."""

from rates_gtr import *
from pyapi.swxml import Parse, GetValues

class TestClearing(RatesReportingBase):

    community_id = 1
    users_config = {
        'participant_attributes': {'GTRReportable': 'T', 'GenerateClearingRegulatoryReporting': 'T'},
        'permissions': ['Clear'],
        'reporting_les': True,
    }

    users = { 'sender'      : 'bankAdapi1',
              'receiver'    : 'bankBdapi1',
              'clearer'     : 'clearinghouseAch1' }

    def testBulkEventID(self):
        """Test that a clearing xml has Bulk Event ID """
        senderId, receiverId = 'SenderBEID20121107', 'RcvBEID20121107'
        self.sender.bic, self.receiver.bic, self.clearer.bic = 'A_REP', 'B1', 'A_REP'
        self.setRCP(self.sender, self.receiver)

        with SetDFData(self, every='Yes if RCP'):
            deal = CompleteDirectDeal(self.sender, self.receiver, rates_deals[0], **self.fnArgs())
            self.sender.DealUpdate(deal['sender'], SinkUpdate(swPrivateData(swDFReporting(swGTRBulkEventProcessingID=senderId))))
            self.receiver.DealUpdate(deal['receiver'], SinkUpdate(swPrivateData(swDFReporting(swGTRBulkEventProcessingID=receiverId))))
            sinkXml = SinkUpdate(swPrivateData(swSendForClearing=True, swClearingHouseId=self.clearer.bic, swPriceFormingEvent=True))
            deal = CompleteBilateralClearingDeal(self.sender, self.receiver, self.clearer, deal, sinkXml, '')

        fpml = Parse(self.clearer.DealGetXML(deal['clearer'], swig_pyapi.FpML_4_2, swig_pyapi.SWX_Clearing))
        self.assertEqual(GetValues(fpml, 'swBulkProcessingEventId'), [senderId, receiverId])

if __name__ == "__main__":
    RunTestsIfEnabled()

