import swig_pyapi
from pyapi.util import PyAPITestCase, PyAPITestProgram, APIError
from pyapi.swxml import Parse, GetValue, SetValue, PrivateData, SaveXml
from pyapi.deal import CompleteBackloadAndNovateDeal
from test_common import gen_curried_tests

xpath_novated_amount = '//fpml:novation/fpml:novatedAmount/fpml:amount'
xpath_notional = '//fpml:creditDefaultSwap/fpml:protectionTerms/fpml:calculationAmount/fpml:amount'


swdml_filenames = {
    'FullToPartial': '{{sample_trades/valid/swdml/4.9/Offline_Trade_Credit/NC_MW_019A_Detail_OR_CDS-Single-Name_SNAC.xml.swdml.xml}}',
    'PartialToFull': '{{sample_trades/valid/swdml/4.9/Offline_Trade_Credit/NC_MW_020A_Detail_OR_LCDS_NA.xml.swdml.xml}}',
    }

# MWDEV-24817 - C=C: RP:Not able to modify from Full to Partial Novations & Partial --> Full Novations,the Indicator is displayed as Full
class TestBug43673(PyAPITestCase):

    community_id = 95
    users = { 'outgoing' : 'bankAdapi1',
              'incoming' : 'bankBdapi1',
              'remaining': 'bankCdapi1'}

    @gen_curried_tests(direction=['PartialToFull', 'FullToPartial'])
    def testNovationPullAffirm(self, direction):
        path = swdml_filenames[direction]

        notional = int(GetValue(self.parseSampleTrade(path), xpath_notional))
        if direction == 'PartialToFull':
            novated_amount_1 = str(int(notional * 0.8))
            novated_amount_2 = str(notional)
        else:
            novated_amount_1 = str(notional)
            novated_amount_2 = str(int(notional * 0.8))

        def afterSubmit(who, dvh, swdml, **kwargs):
            if who == self.outgoing:
                swdml = SetValue(swdml, xpath_novated_amount, novated_amount_2)
                dvh = self.outgoing.DealPull(dvh)
                dvh = self.outgoing.DealAffirm(dvh, swdml, PrivateData(), 'no message')
            return dvh

        def afterPickup(who, dvh, **kwargs):
            if who == self.incoming:
                dealId, major, private, side = who.DealGetIDVersionsAndSide(dvh)
                minor1 = who.DealGetAllVersionHandles(dealId, major, side)[-1]
                for dvh_, amount in [(minor1, novated_amount_1), (dvh, novated_amount_2)]:
                    swml = Parse(who.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, dvh_))
                    self.assertEqual(GetValue(swml, xpath_novated_amount), amount)
                    self.assertEqual(GetValue(swml, xpath_notional), amount)
            return dvh

        def afterRelease(who, dvh, **kwargs):
            if who == self.incoming:
                swml = Parse(who.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, dvh))
                self.assertEqual(GetValue(swml, xpath_novated_amount), novated_amount_2)
                self.assertEqual(GetValue(swml, xpath_notional), novated_amount_2)
            return dvh

        CompleteBackloadAndNovateDeal(self.outgoing, self.incoming, self.remaining, path,
                afterSubmit=afterSubmit, afterPickup=afterPickup, afterRelease=afterRelease)


if __name__ == "__main__":
    PyAPITestProgram()
