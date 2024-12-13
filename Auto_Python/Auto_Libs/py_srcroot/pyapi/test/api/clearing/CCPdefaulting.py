#! /usr/bin/env python

"""API tests for CCP defaulting"""

from pyapi.util import PyAPITestCase
from pyapi.deal import CompleteDirectDeal
from pyapi.mwxml.mwSinkQuery import *
from util import *

class TestCCPdefaulting(PyAPITestCase):
    """Test CCP defaulting"""

    users = {'sender':   'ONBbankAdapi16',
             'receiver': 'ONBbankBdapi14',
            }

    samples = (
        '{{sample_trades/valid/swdml/4.2/SingleCurrencyInterestRateSwap/o_USD_CLIENTCLEAR.xml.swdml.xml}}',
        '{{sample_trades/valid/swdml/4.9/CDS_Index/SWDML_4_9_CDSIndex_Clearing_CDX_NA_IG_12_10Y_STS.xml.swdml.xml}}',
        '{{sample_trades/valid/swdml/4.9/CDS_Index/CDSIndex_iTraxxEuropeAutosSeries1Version1.xml.swdml.xml}}',
        '{{sample_trades/valid/swdml/4.9/CDS_Index/CDSIndex_iTraxxEuropeConsumerSeries1.xml.swdml.xml}}',
        )

    expectedCHLEs = (
        'ONBchlegalentityA1',
        'ONBchlegalentityC1',
        'ONBchlegalentityA1',
        'ONBchlegalentityB1',
        )

    def assertIdandLE(self, who, dealId, expectedLE):
        # Query with extended info to get the swTemplatedField output
        qXml = SinkQuery(sqPrivateData(swPrivateDealSinkConfirmation=0), ExtendedInfo=1, tradeId=dealId)
        xml = Parse(who.QueryDeals(qXml))
        self.assertEqual(int(GetValue(xml, '/SinkQueryRes/QueryRow/tradeId')), dealId)
        self.assertEqual(GetValue(xml, '/SinkQueryRes/QueryRow/swTemplatedField[@id="Clearing House"]'), expectedLE)

    def testMWDEV29293(self):
        """ ./tools/dbop insert_default_ccp -d snd03msv ONBBKLEA1 ONBBKLEB1 ONBCHLEA1 "iTraxx Europe Autos" """
        """ ./tools/dbop insert_default_ccp -d snd03msv ONBBKLEA1 ONBBKLEB1 ONBCHLEB1 "iTraxx Europe Consumers" """

        for sample, expectedLE in zip(self.samples, self.expectedCHLEs):
            deal = CompleteDirectDeal(self.sender, self.receiver, sample, submitOnly=True)

            self.assertIdandLE(self.sender, deal['dealId'], expectedLE)

            # Receiver picks up with default clearing house
            deal['receiver'] = self.receiver.DealPickup(deal['receiver'], PrivateData())
            # Check what receiver sees
            self.assertIdandLE(self.receiver, deal['dealId'], expectedLE)
            # Cleanup
            self.receiver.DealWithdraw(deal['receiver'])

if __name__ == '__main__':
    PyAPITestProgram()
