from pyapi.util import PyAPITestCase, PyAPITestProgram
from pyapi.swxml import GetValue, PrivateData, GetPaymentXml, SetNovationFee, SaveXml
from pyapi.deal import CompleteBackloadAndNovateDeal
import swig_pyapi

# MWDEV-22714 - C=C:The Detail trade could not be Affirmed by the Transferor after the use of Deal Pull function.
class TestNovationFeeAffirmWithChangesAfterPull(PyAPITestCase):
    community_id = 77
    users = {'outgoing': 'bankAdapi1',
             'remaining': 'bankBdapi1',
             'incoming': 'bankCdapi1'}

    def testBug38602(self):
        path = '{{sample_trades/valid/swdml/4.9/Offline_Trade_Credit/NC_MW_019A_Detail_OR_CDS-Single-Name_SNAC.xml.swdml.xml}}'

        def afterSubmit(who, dvh, swdml, **kwargs):
            if who == self.outgoing:
                paymentXML = GetPaymentXml('Novation', receiver='partyB', amount=24000, useHash=False)
                swdml = SetNovationFee(swdml, paymentXML)
                dvh = who.DealPull(dvh)
                dvh = who.DealAffirm(dvh, swdml, PrivateData(), '')
            return dvh

        def afterRelease(who, dvh, **kwargs):
            if who == self.outgoing:
                swdml = who.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, dvh)
                self.assertEqual(24000, int(GetValue(swdml, '//fpml:novation//fpml:paymentAmount/fpml:amount')))
            return dvh

        CompleteBackloadAndNovateDeal(self.outgoing, self.incoming, self.remaining, path,
                afterSubmit=afterSubmit, afterRelease=afterRelease)

if __name__ == "__main__":
    PyAPITestProgram()
