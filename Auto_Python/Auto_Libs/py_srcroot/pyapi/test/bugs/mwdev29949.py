""" unit test for MWDEV-29949 """
from pyapi.util import *
from pyapi.mwxml.mwsharedxml import paymentAmount
from pyapi.deal import CompleteDirectDeal, CompleteNovationDeal

class swNovatedFV(paymentAmount):
    root = 'swNovatedFV'

class TestBrazilianIRS(PyAPITestCase):

    community_id = 109
    users_config = {'permissions': ['NonDeliverable', 'Trade.ZeroCouponIRS']}
    users = { 'outgoing':  'bankAdapi1',
              'remaining': 'bankBdapi1',
              'incoming':  'bankCdapi1' }

    def calc_future_value(self, notional, days, rate):
        days_per_year = 252
        year_factor = (days * 1.0) / days_per_year
        FutureValueFactor = (1.0 + (rate / 100.0)) ** year_factor
        return round(notional*FutureValueFactor, 2)

    def testMWDEV29949(self):
        # Complete a novation with a future value
        path = "{{sample_trades/valid/swdml/3.0/SingleCurrencyInterestRateSwap/mwdev29949_brazilian_irs.xml.swdml.xml}}"
        deal = CompleteDirectDeal(self.outgoing, self.remaining, path)
        fvXml = swNovatedFV(currency='BRL', amount='10000000.00').toxml()
        addFV = lambda swdml: swxml.ImportFragmentBefore(swdml, "fullFirstCalculationPeriod", fvXml, namespace='fpml')
        novData = CompleteNovationDeal(self.outgoing, self.incoming, self.remaining, (deal['sender'], ''), override=addFV)

        # Validate that the future value is set corectly on the new deal
        swdml = self.incoming.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, novData['newdeal']['incoming'])
        expected_fv = self.calc_future_value(8721697.60, 724, 4.875678)
        self.assertAlmostEqual(expected_fv, float(swxml.GetValue(swdml, "//swNotionalFutureValue/amount")))

if __name__ == "__main__":
    PyAPITestProgram()
