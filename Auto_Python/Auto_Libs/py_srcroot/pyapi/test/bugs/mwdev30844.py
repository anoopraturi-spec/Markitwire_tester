"""Unit test for bug MWDEV-30844"""

import swig_pyapi

from pyapi.util import *
from pyapi.swxml import Parse, GetValue
from pyapi.deal import CompleteOTCSDeal

class Test_OTCS_SWMLFixedRatePopulation(PyAPITestCase):
    community_id = 110
    users = { 'outgoing': 'bankAdapi1',
              'remaining': 'bankBdapi1',
              'incoming': 'bankAdapi2'}

    path = '{{sample_trades/valid/swdml/4.9/Offline_Trade_Credit_Summary/%s}}'
    OTCS_CDS_INDEX = path % 'NC_MW_003_Summary_OR_CDS-Index.xml.swdml.xml'
    OTCS_CDS_INDEX_SWAPTION = path % 'NC_MW_008_Summary_OR_CDS-Index_Swaption_iTraxxEU_STS.xml.swdml.xml'

    def testSWMLEnrichment(self):
        """ MWDEV-30844 - check that SWML of submitted Offline Trade Credit Summary CDS Index/Swaption trade contains 'fixedRate' and 'effectiveDate' elements"""

        # Check that SWML of submitted trade contains fixedRate and effectiveDate elements

        # Offline Trade Credit Summary CDS Index
        deal = CompleteOTCSDeal(self.outgoing, self.incoming, self.remaining, self.OTCS_CDS_INDEX)
        swml = Parse(self.outgoing.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['sender']))
        self.assertEqual('0.01', GetValue(swml, "//swml:feeLeg/swml:periodicPayment/swml:fixedAmountCalculation/swml:fixedRate"))
        self.assertEqual('2010-04-02', GetValue(swml, "//swml:generalTerms/swml:effectiveDate/swml:unadjustedDate"))

        # Offline Trade Credit Summary CDS Index Swaption
        deal = CompleteOTCSDeal(self.outgoing, self.incoming, self.remaining, self.OTCS_CDS_INDEX_SWAPTION)
        swml = Parse(self.outgoing.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['sender']))
        self.assertEqual('0.0055', GetValue(swml, "//swml:feeLeg/swml:periodicPayment/swml:fixedAmountCalculation/swml:fixedRate"))
        self.assertEqual('2010-05-11', GetValue(swml, "//swml:generalTerms/swml:effectiveDate/swml:unadjustedDate"))

if __name__ == "__main__":
    PyAPITestProgram()
