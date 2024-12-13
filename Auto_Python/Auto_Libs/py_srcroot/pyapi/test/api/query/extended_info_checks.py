""" Test for SW_QueryDeals() Extended Info"""

from pyapi.util import PyAPITestCase, PyAPITestProgram
from pyapi.swxml import MockSession, ReaddressDirectDeal, EvalXPath, GetValue, Parse, PrivateData
from pyapi.deal import CompleteDirectDeal

from pyapi.mwxml.mwSinkQuery import *

path = 'sample_trades/valid/swdml/4.2/Cross_Currency_IRS/XCCY_IRS_EUR_VS_USD_VANILLA.xml.swdml.xml'

class QueryExtendedInfoTest(PyAPITestCase):
    users = {'sender': 'ONBQDbankAdapi2'}

    def testQueryCrossCurrencyIRSFloatLegFields(self):
        """ Test booking a cross currency trade and check the float leg values """
        receiver = MockSession('ONBBKA',
                               'ONBBKLEA1',
                               'onb_query_querydeals_receiver1')

        sample = self.readSrcFile(path)
        xml = Parse(ReaddressDirectDeal(sample, self.sender, receiver))

        dvh = self.sender.SubmitNewDirectDeal(xml, PrivateData(self.sender), receiver, '')
        tradeId, _, _, _ = self.sender.DealGetIDVersionsAndSide(dvh)
        res = Parse(self.sender.QueryDeals(SinkQuery(tradeId=tradeId, ExtendedInfo=1)))

        expectedFloatRateIdx = GetValue(xml, '//fpml:swapStream[@id="floatingLeg"]/fpml:calculationPeriodAmount/fpml:calculation/fpml:floatingRateCalculation/fpml:floatingRateIndex')
        expectedFloatPaymentFrequency = GetValue(xml, '//fpml:swapStream[@id="floatingLeg"]/fpml:calculationPeriodDates/fpml:calculationPeriodFrequency/fpml:periodMultiplier') +  GetValue(xml, '//fpml:swapStream[@id="floatingLeg"]/fpml:calculationPeriodDates/fpml:calculationPeriodFrequency/fpml:period').lower()
        expectedFloatConvention = GetValue(xml, '//fpml:swapStream[@id="floatingLeg"]/fpml:calculationPeriodDates/fpml:calculationPeriodDatesAdjustments/fpml:businessDayConvention')[0:4]
        expectedFloatDayBasis = GetValue(xml, '//fpml:swapStream[@id="floatingLeg"]/fpml:calculationPeriodAmount/fpml:calculation/fpml:dayCountFraction')
        expectedSpreadOverFloat = '0'
        expectedCompoundingMethod = 'N'

        actualFloatRateIdx = GetValue(res, '//swTemplatedField[@id="F/Rate Index 2"]')
        actualPaymentFrequency = GetValue(res, '//swTemplatedField[@id="Float Payment Freq 2"]')
        actualFloatConvention = GetValue(res, '//swTemplatedField[@id="Float Convention 2"]')
        actualFloatDayBasis = GetValue(res, '//swTemplatedField[@id="Float Day Basis 2"]')
        actualSpreadOverFloat = GetValue(res, '//swTemplatedField[@id="Spread Over Floating 2"]')
        actualCompoundingMethod = GetValue(res, '//swTemplatedField[@id="Compounding Method 2"]')

        self.assertEqual(actualFloatRateIdx, expectedFloatRateIdx)
        self.assertEqual(actualPaymentFrequency, expectedFloatPaymentFrequency)
        self.assertEqual(actualFloatConvention, expectedFloatConvention)
        self.assertEqual(actualFloatDayBasis, expectedFloatDayBasis)
        self.assertEqual(actualSpreadOverFloat, expectedSpreadOverFloat)
        self.assertEqual(actualCompoundingMethod, expectedCompoundingMethod)

        self.sender.DealWithdraw(dvh)

if __name__ == "__main__":
    PyAPITestProgram()

