"""API test script for MWDEV-28073 - test the behaviour of IRS's Zero Coupon floating notional during a novation and a bi-amendment"""

from pyapi.util import *
from pyapi.deal import CompleteDirectDeal, CompleteNovationDeal, CompleteAmendment
from pyapi.swxml import Parse, GetValue
from test_common import *

path = '{{sample_trades/valid/swdml/4.2/SingleCurrencyInterestRateSwap/o_IRS_USD_ZC_FIXED.xml.swdml.xml}}'

floatNotionalPath = "//fpml:trade/fpml:swap/fpml:swapStream[@id='floatingLeg']/fpml:calculationPeriodAmount/fpml:calculation/fpml:notionalSchedule/fpml:notionalStepSchedule/fpml:initialValue"
fixedNotionalPath = "//fpml:trade/fpml:swap/fpml:swapStream[@id='fixedLeg']/fpml:calculationPeriodAmount/fpml:knownAmountSchedule/fpml:initialValue"
extendedDetailsPath = "//swml:swStructuredTradeDetails/swml:swExtendedTradeDetails/swml:swAmendmentType"

class TestMWDEV28073(PyAPITestCase):
    community_id = 105
    users_config = {'permissions': ['Trade.ZeroCouponIRS']}
    users = { 'outgoing': 'bankAdapi1',
              'remaining': 'bankBdapi1',
              'incoming' : 'bankCdapi1' }

    def _getNotionals(self, deal, key='remaining'):
        swdml = Parse(self.remaining.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal[key]))
        return float(GetValue(swdml, floatNotionalPath)), float(GetValue(swdml, fixedNotionalPath))

    @gen_curried_tests(novateFixedAmount=[False, True])
    def testMWDEV28073_novation(self, novateFixedAmount):
        # Complete direct deal and get the fixed/float amounts to novate
        deal = CompleteDirectDeal(self.outgoing, self.remaining, path)
        originalFloat, originalFixed = self._getNotionals(deal, 'receiver')
        novatedFloat, novatedFixed = originalFloat * 0.75, originalFixed * 0.85
        # Novate the deal
        kwargs = { 'partial': True, 'novated_amount': novatedFloat}
        if novateFixedAmount:
            kwargs.update({'sw_novated_amount': novatedFixed})
        novInfo = CompleteNovationDeal(self.outgoing, self.incoming, self.remaining, (deal['sender'], ''), **kwargs)
        # The actual test - there are two scenarios we have to deal with:
        # 1. If <swNovatedAmount> tag was specified during the novation, the {Pro-Rata Fixed Amount} in
        #   the templates is effectively false and thus allows us to manually set both the fixed/float
        #   legs of the IRS ZC swap for the new/old trades. We are therefore testing the following:
        #     - Old Trade's Fixed Amount = Original Trade's Fixed - Novated Fixed Amount
        #     - New Trade's Fixed Amount = Novated Fixed Amount
        # 2. If <swNovatedAmount> tag was NOT specified during the novation, the {Pro-Rata Fixed Amount} in
        #   the templates is now true. This means the fixed legs of the new/old trades are effectively
        #   calculated by the system during a novation. We should therefore test the following:
        #     - New Trade's Fixed Amount = Novated Float Amount * (Original Trade's Fixed/Original Trade's Float)
        #     - Old Trade's Fixed Amount = Original Trade's Fixed - New Trade's Fixed Amount
        oldFloat, oldFixed = self._getNotionals(novInfo['olddeal'])
        newFloat, newFixed = self._getNotionals(novInfo['newdeal'])
        if novateFixedAmount:
            self.assertAlmostEqual(oldFixed, originalFixed - novatedFixed)
            self.assertAlmostEqual(newFixed, novatedFixed)
        else:
            calculatedFixed = novatedFloat * originalFixed / originalFloat
            self.assertAlmostEqual(oldFixed, originalFixed - calculatedFixed)
            self.assertAlmostEqual(newFixed, calculatedFixed)

    def testMWDEV28073_partialTermination(self):
        # Complete direct deal and get the fixed/float amounts to novate
        deal = CompleteDirectDeal(self.outgoing, self.remaining, path)
        originalFloat, originalFixed = self._getNotionals(deal, 'receiver')
        amendedFloat, amendedFixed = originalFloat * 0.75, originalFixed * 0.85
        # Partial-terminate the deal
        values = { floatNotionalPath: amendedFloat,
                fixedNotionalPath: amendedFixed,
                extendedDetailsPath : 'PartialTermination' }
        deal = CompleteAmendment(self.outgoing, self.remaining, deal['sender'], path, override=values)
        newFloat, newFixed = self._getNotionals(deal, 'receiver')
        # The actual test - In the GUI, {Pro-rata Fixed Amount} is True during a Partial
        # Termination. We wouldn't normally be able to change the Fixed Notional without
        # first setting {Pro-rata} to False. The API however, shouldn't have this behaviour
        # and should be able to set both Fixed and Float Notionals - this simple test
        # ensures that.
        self.assertAlmostEqual(newFloat, amendedFloat)
        self.assertAlmostEqual(newFixed, amendedFixed)

if __name__ == "__main__":
    PyAPITestProgram()
