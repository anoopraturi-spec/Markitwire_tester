"""API test script for MWDEV-28596 - Identify backloaded trades for all Rates Products"""

from pyapi.util import *
from pyapi.deal import *
from pyapi.swxml import *
from test_common import *

import os, time

paths =['{{sample_trades/valid/swdml/4.2/SingleCurrencyInterestRateSwap/USD_VANILLA_BACKLOAD.xml.swdml.xml}}', # swBackLoadingFlag is present
        '{{sample_trades/valid/swdml/4.2/SingleCurrencyInterestRateSwap/o_USD_VANILLA_PAY.xml.swdml.xml}}'] # swBackLoadingFlag is not present

class TestMWDEV28596(PyAPITestCase):
    community_id = 106
    users_config = {
        'ai_users': ['sideA', 'sideB']
    }
    users = {'outgoing': 'bankAdapi1',
              'remaining': 'bankBdapi1',
              'incoming' : 'bankCdapi1',
              'sideA': 'bankAdapi2',
              'sideB': 'bankBdapi2',
             }

    @gen_curried_tests(path=paths)
    def testMWDEV28596(self, path):
        """ kick off the tests """
        self.original_swdml = self.parseSampleTrade(path)
        deal = CompleteDirectDeal(self.outgoing, self.remaining, path)
        self._testBackLoadingFlag(deal['sender'], self.outgoing)

        if HasNode(self.original_swdml, "swBackLoadingFlag"):
            novData = CompleteNovationDeal(self.outgoing, self.incoming, self.remaining, (deal['sender'], path))
            self._testBackLoadingFlag(novData['newdeal']['incoming'], self.incoming, novated=True)
        else:
            for user in [self.sideA, self.sideB]:
                user.pd = PrivateData(user, swPrivateTradeId=GenerateNewBrokeredDealId())
            deal = CompleteMatchDeal(self.sideA, self.sideB, path, isBackloaded=True)
            self._testBackLoadingFlag(deal['sender'], self.sideA, isBackloaded=True)

    def _testBackLoadingFlag(self, dvh, user, isBackloaded=False, novated=False):
        """ Extract the swdml from the user and assert the presence of the backloading flag under given conditions"""
        if isBackloaded:
            # If trade was submited via SW_SubmitBackloadDeal
            # function, the backload flag must be set.
            expected = True
        elif novated:
            # For novation, the new trade shouldn't have the flag even
            # if it's set in the original deal.
            expected = False
        else:
            # In all other cases, the output needs to match the original.
            expected = HasNode(self.original_swdml, "swBackLoadingFlag")

        swdml = user.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, dvh)
        self.assertEqual(expected, HasNode(swdml, "swBackLoadingFlag"))

if __name__ == "__main__":
    PyAPITestProgram()
