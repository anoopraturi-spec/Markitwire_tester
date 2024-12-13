import swig_pyapi
from pyapi.util import *
from pyapi.swxml import GetValue
from pyapi.deal import CompleteOTCSDeal, CompleteBackloadAndNovateDeal
from test_common import *

SCENARIOS = (("bug_mwdev26352_1.xml.swdml.xml","Receiver"),
             ("bug_mwdev26352_2.xml.swdml.xml","Receiver"),
             ("bug_mwdev26352_3.xml.swdml.xml","Payer"),
             ("bug_mwdev26352_4.xml.swdml.xml","Payer"))

SCENARIOS_SUMMARY = (("bug_mwdev26352_Summary_1.xml.swdml.xml","Payer"),
                     ("bug_mwdev26352_Summary_2.xml.swdml.xml","Receiver"),
                     ("bug_mwdev26352_Summary_3.xml.swdml.xml","Receiver"),
                     ("bug_mwdev26352_Summary_4.xml.swdml.xml","Payer"))

xpath_optionType = '//fpml:creditDefaultSwapOption/fpml:optionType'

# MWDEV-26352 - C=C: Incorrect value is getting displayed in Option Type for CDS Index Swaption Summary and Detail trade
class TestCase(PyAPITestCase):

    community_id = 104
    users_config = {'num_banks_le': 2}
    users = {'outgoing': 'bankAdapi1',
             'incoming': 'bankBdapi1',
             'remaining': 'bankCdapi1'}

    @gen_curried_tests(case=SCENARIOS_SUMMARY)
    def testSummaryTrades(self, case):
        fname, pay_or_receive = case
        path = '{{sample_trades/valid/swdml/4.9/Offline_Trade_Credit_Summary/%s}}' % fname
        deal = CompleteOTCSDeal(self.outgoing, self.incoming, self.remaining, path, submitOnly=True)
        for who, role in [(self.outgoing, 'sender'), (self.incoming, 'receiver')]:
            swml = who.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal[role])
            self.assertEqual(GetValue(swml, xpath_optionType), pay_or_receive)


    @gen_curried_tests(case=SCENARIOS)
    def testDetailTrades(self, case):
        fname, pay_or_receive = case
        path = '{{sample_trades/valid/swdml/4.9/Offline_Trade_Credit/%s}}' % fname

        newRemLE = self.remaining.legalEntities[1].bic
        deal = CompleteBackloadAndNovateDeal(self.outgoing, self.incoming, self.remaining, path,
                                             self.remaining, newRemLE, submitOnly=True)['confirmation']

        for who, role in [(self.outgoing, 'outgoing'),
                          (self.incoming, 'incoming'),
                          (self.remaining, 'remaining'),]:
            swml = who.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal[role])
            self.assertEqual(GetValue(swml, xpath_optionType), pay_or_receive)

if __name__ == "__main__":
    PyAPITestProgram()
