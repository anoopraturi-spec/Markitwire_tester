"""Unit test for bug 33709"""

from pyapi.util import *
from pyapi.deal import CompleteDirectDeal
from pyapi.swxml import GetValues
from swig_pyapi import *
from pyapi.mwxml.mwSinkQuery import *
from pyapi.mwxml.mwSinkUpdate import *
from datetime import datetime, timedelta

class TestBug33709(PyAPITestCase):

    community_id = 61
    users = {'sender':   'bankAdapi1',
             'receiver': 'bankBdapi1'}

    def _getUpdateXml(self, bookingState, privId):
        return SinkUpdate(swPrivateData(swPrivateBookingState=bookingState, swPrivateTradeId=privId))

    def _queryDeals(self, who, qXML):
        return [int(value) for value in GetValues(who.QueryDeals(qXML), 'tradeId')]

    def testBug33709(self):

        # Run an IRS to completion
        path = '{{sample_trades/valid/swdml/4.2/SingleCurrencyInterestRateSwap/o_USD_VANILLA_PAY.xml.swdml.xml}}'
        deal = CompleteDirectDeal(self.sender, self.receiver, path)

        # Non matching private data is not returned
        startTime = datetime.strptime(self.sender.GetStaticData('SERVERTIME', ' '), '%Y%m%d%H%M%S')
        startTime -= timedelta(hours=1)
        testingToday = SinkQuery(sqPrivateData(swPrivateBookingState='Testing'),
                                 ActivityStartDate=startTime)
        privIdToday = SinkQuery(sqPrivateData(swPrivateTradeId=deal['dealId']),
                                ActivityStartDate=startTime)

        self.assertNotIn(deal['dealId'], self._queryDeals(self.sender, testingToday))

        # Once updated to match, the deal is returned.
        deal['sender'] = self.sender.DealUpdate(deal['sender'], self._getUpdateXml('Testing', deal['dealId']))
        self.assertIn(deal['dealId'], self._queryDeals(self.sender, testingToday))
        self.assertIn(deal['dealId'], self._queryDeals(self.sender, privIdToday))

        # Once updated to not match again, the deal is again not returned.
        self.sender.DealUpdate(deal['sender'], self._getUpdateXml('NotTesting', ''))
        self.assertNotIn(deal['dealId'], self._queryDeals(self.sender, testingToday))

if __name__ == "__main__":
    PyAPITestProgram()
