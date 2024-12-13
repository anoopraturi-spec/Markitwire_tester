import swig_pyapi
import pyapi.swxml

from pyapi.util import PyAPITestCase, PyAPITestProgram
from pyapi.swxml import GetValue, SetValue, RemoveNode, HasNode, ImportFragmentUnder
from pyapi.deal import CompleteBackloadAndNovateDeal


# MWDEV-24182 - C=C: NP: Novation Fee Date is always set to the default value by the API regardless of the value in the SWDML
class TestBug42261(PyAPITestCase):

    community_id = 89
    users_config = {'num_banks_le': 2}
    users = {'outgoing': 'bankAdapi1',
             'incoming': 'bankBdapi1',
             'remaining': 'bankCdapi1'}

    def overridePayment(self, swdml):
        return ImportFragmentUnder(swdml, 'novation', '''
            <payment>
              <payerPartyReference href="partyA"/>
              <receiverPartyReference href="partyB"/>
              <paymentAmount>
                <currency>AUD</currency>
                <amount>600</amount>
              </paymentAmount>
              <adjustedPaymentDate>2010-06-20</adjustedPaymentDate>
              <paymentType>Novation</paymentType>
            </payment>''', namespace='fpml')

    def overrideCurrencies(self, swdml):
        swdml = self.overridePayment(swdml)
        return SetValue(swdml, '//fpml:novation//fpml:paymentAmount/fpml:currency', 'EUR')

    def overrideUnadjustedDate(self, swdml):
        swdml = self.overridePayment(swdml)
        swdml = RemoveNode(swdml, '//fpml:novation//fpml:adjustedPaymentDate')
        return SetValue(swdml, '//fpml:novation/fpml:payment/fpml:unadjustedPaymentDate', '2010-06-20')

    def testBug42261(self):
        path = '{{sample_trades/valid/swdml/4.9/Offline_Trade_Credit/bug42261_original.xml.swdml.xml}}'
        xpath_to_payment_date = '//fpml:SWML/fpml:novation/fpml:payment/fpml:paymentDate/fpml:unadjustedDate'

        # For the purposes of this bug the novation fee payment
        # date is the thing that we're interested in
        def checkPaymentDate(who, dvh, **kwargs):
            swml = who.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, dvh)
            if HasNode(swml, xpath_to_payment_date):
                self.assertEqual(GetValue(swml, xpath_to_payment_date), date)
            return dvh
        kwargs = {hook: checkPaymentDate for hook in [
                'afterSubmit', 'afterPickup', 'afterAffirm', 'afterRelease',]}

        for override, date in {
                self.overridePayment: '2010-06-21',
                self.overrideCurrencies: '2010-06-21',
                self.overrideUnadjustedDate: '2010-05-12',
                }.items():
            CompleteBackloadAndNovateDeal(self.outgoing, self.incoming,
                    self.remaining, path, self.remaining, self.remaining.legalEntities[1].bic,
                    override=override, **kwargs)


if __name__ == "__main__":
    PyAPITestProgram()

