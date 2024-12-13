import swig_pyapi
from pyapi.util import PyAPITestCase, PyAPITestProgram, APIError
from pyapi.swxml import Parse, GetValue, SetValue, PrivateData
from pyapi.deal import CompleteBackloadAndNovateDeal
from test_common import make_test_cases, gen_curried_tests


swdml_xpaths = {
    'swNovationBlockId': '//swml:SWDML/swml:swLongFormTrade/swml:swStructuredTradeDetails/swml:swExtendedTradeDetails/swml:swInternalTradeDetails/swml:swNovationBlockId',
    'novationDate': '//swml:SWDML/swml:swLongFormTrade/fpml:novation/fpml:novationDate',}

swml_xpaths = {
    'swNovationBlockId': '//swml:SWML/swml:swStructuredTradeDetails/swml:swExtendedTradeDetails/swml:swNovationBlockId',
    'novationDate': '//swml:SWML/fpml:novation/fpml:firstPeriodStartDate',}

cases = make_test_cases(
    fields=['node',              'value1',     'value2' ],
    cases=[# MWDEV-24252 - C=C : SWML retrieves old block id even after OR has modified to new block id
           ('swNovationBlockId', 'FOO',        'BAR',),
           # MWDEV-24413 - C=C : 1st Fixed Period Start date is not defaulting to Novation Date when changing Novation Date with Full First Calculation Period is checked
           ('novationDate',      '2011-02-18', '2011-02-19',)])

path = '{{sample_trades/valid/swdml/4.9/Offline_Trade_Credit/bug42520_1.xml.swdml.xml}}'

class TestBug42520(PyAPITestCase):

    community_id = 91
    users = { 'outgoing': 'bankAdapi1',
              'incoming': 'bankBdapi1',
              'remaining': 'bankCdapi1',}

    @gen_curried_tests(case=cases)
    def testNovationOutgoingModifyValue(self, case):
        node, value_1, value_2 = case
        swdml_xpath = swdml_xpaths[node]
        swml_xpath = swml_xpaths[node]

        pd = PrivateData()
        def override(swdml):
            return SetValue(swdml, swdml_xpath, value_1)

        def afterSubmit(who, dvh, swdml, **kwargs):
            if who == self.outgoing:
                swdml = SetValue(swdml, swdml_xpath, value_2)
                dvh = self.outgoing.DealPull(dvh)
                dvh = self.outgoing.DealAffirm(dvh, swdml, PrivateData(), 'no message')
            return dvh

        def afterPickup(who, dvh, **kwargs):
            if who == self.incoming:
                dealId, major, private, side = who.DealGetIDVersionsAndSide(dvh)
                minor1 = who.DealGetAllVersionHandles(dealId, major, side)[-1]
                for dvh_, value in [(minor1, value_1), (dvh, value_2)]:
                    swml = Parse(who.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, dvh_))
                    self.assertEqual(GetValue(swml, swml_xpath), value)
            return dvh

        def afterRelease(who, dvh, **kwargs):
            if who == self.incoming:
                swml = Parse(who.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, dvh))
                self.assertEqual(GetValue(swml, swml_xpath), value_2)
            return dvh

        CompleteBackloadAndNovateDeal(self.outgoing, self.incoming, self.remaining, path, override=override,
                afterSubmit=afterSubmit, afterPickup=afterPickup, afterRelease=afterRelease)


if __name__ == "__main__":
    PyAPITestProgram()
