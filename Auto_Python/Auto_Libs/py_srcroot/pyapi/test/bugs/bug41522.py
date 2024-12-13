from pyapi.util import PyAPITestCase, PyAPITestProgram
from pyapi.swxml import PrivateData, ImportFragmentBefore, ImportFragmentUnder, GetPaymentXml
from pyapi.deal import CompleteDirectDeal, CompleteNovationDeal
from pyapi.mwxml.mwsharedxml import paymentAmount

class swNovatedFV(paymentAmount):
    root = 'swNovatedFV'

path = '{{sample_trades/valid/swdml/4.2/SingleCurrencyInterestRateSwap/BRL_42.xml.swdml.xml}}'

# MWDEV-17459 - Allow swModificationEffectiveDate equal to current date or current date + 1 day for dealer api submission
class TestBug41522(PyAPITestCase):

    community_id = 86
    users_config = {'permissions': ['NonDeliverable', 'Trade.ZeroCouponIRS']}
    users = {'sender'  : 'bankAdapi1',
             'receiver': 'bankBdapi1',
             'incoming': 'bankCdapi1'}

    # Submit and novate a Brazilian IRS
    def testPartialNovateBRLIRS(self):
        deal = CompleteDirectDeal(self.sender, self.receiver, path)
        def override(swdml):
            fvXml = swNovatedFV(currency='BRL', amount='5000000').toxml()
            swdml = ImportFragmentBefore(swdml, "fullFirstCalculationPeriod", fvXml, None)
            swdml = ImportFragmentUnder(swdml, "novation",
                    GetPaymentXml('Novation', 'partyA', 'partyB', 'USD', 10000, useHash=False), "swml")
            return swdml
        CompleteNovationDeal(self.sender, self.incoming, self.receiver, (deal['sender'], path),
                override=override, partial=True, submitOnly=True)

if __name__ == "__main__":
    PyAPITestProgram()
