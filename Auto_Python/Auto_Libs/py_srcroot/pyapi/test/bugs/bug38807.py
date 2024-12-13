"""API test script for Bug 38602"""

from pyapi.util import PyAPITestCase, PyAPITestProgram
from pyapi.swxml import SetNovationFee, GetValue, GetPaymentXml, Print, PrivateData
from pyapi.deal import CompleteOTCSDeal
import swig_pyapi

class TestNovationFeeAffirmOnSummaryAfterPull(PyAPITestCase):
    community_id = 78
    users = {'outgoing': 'bankAdapi1',
             'remaining': 'bankBdapi1',
             'incoming': 'bankCdapi1'}

    def testBug38807(self):
        path = '{{sample_trades/valid/swdml/4.9/Offline_Trade_Credit_Summary/NC_MW_004_Summary_OR_CDS-Single-Name.xml.swdml.xml}}'

        def afterSubmit(who, dvh, swdml, **kwargs):
            # Pull and request the swdml
            dvh = self.outgoing.DealPull(dvh)
            oldAmount = int(float(GetValue(swdml, '//fpml:novation//fpml:paymentAmount/fpml:amount')))
            self.newAmount = oldAmount + 1000
            # modify the amount on the fee
            paymentXML = Print(GetPaymentXml('Novation', amount=self.newAmount)).replace('#','')
            dvh = self.outgoing.DealAffirm(dvh, SetNovationFee(swdml, paymentXML),
                                           PrivateData(), 'pyapi affirming novation fee on summary with changes after pull action')
            return dvh
        deal = CompleteOTCSDeal(self.outgoing, self.incoming, self.remaining, path, afterSubmit=afterSubmit)

        # Request the swdml and check it was changed
        swdml = self.outgoing.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
        self.assertEqual(self.newAmount, int(GetValue(swdml, '//fpml:novation//fpml:paymentAmount/fpml:amount')))

if __name__ == "__main__":
    PyAPITestProgram()
