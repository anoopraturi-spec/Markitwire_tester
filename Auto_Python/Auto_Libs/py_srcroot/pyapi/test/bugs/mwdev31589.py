"""Unit test for bug MWDEV-31589"""

import swig_pyapi

from pyapi.util import *
from pyapi.swxml import Parse, GetValue, RemoveNode, GetNodes
from pyapi.deal import CompleteDirectDeal

class TestMDTT(PyAPITestCase):

    community_id = 111
    users_config = {'mcas': 'CDS Matrix', 'additional_chs': 1}
    users = { 'sender':   'bankAdapi1',
              'receiver': 'bankBdapi1'}

    def testDefaultingMechanism(self):
        """ Test both phases of defaulting mechanism for Transaction Types"""
        samples = { # Use the first tier of defaulting mechanism
                    'CDSMatrix_StandardUSMunicipalFullFaithandCredit': 'StandardUSMunicipalFullFaithAndCredit',
                    # Use the second tier of defaulting mechanism
                    'SWDML_4_9_CDS_Matrix_Clearing_STEC_10Y': 'StandardEuropeanCorporate' }

        for name, expTransType in samples.items():
            file = '{{sample_trades/valid/swdml/4.9/CDS_Matrix/%s.xml.swdml.xml}}' % name
            deal = CompleteDirectDeal(self.sender, self.receiver, file,
                                      override=lambda swdml: RemoveNode(swdml, 'contractualMatrix'))
            swml = Parse(self.sender.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['sender']))
            self.assertEqual(GetValue(swml, "//swml:contractualMatrix/swml:matrixTerm"), expTransType)

    def testStdUSMuniTransTypeDefaultValues(self):
        """ Test default values for Standard US Municipal transaction types """
        samples = ('CDSMatrix_StandardUSMunicipalFullFaithandCredit', 'CDSMatrix_StandardUSMunicipalRevenue')

        # default values for Standard US Municipal transaction types
        fields = { "trade/tradeHeader/tradeDate": "2012-11-22",
                   "generalTerms/effectiveDate/unadjustedDate": "2012-11-23",
                   "generalTerms/scheduledTerminationDate/adjustableDate/unadjustedDate": "2017-12-20",
                   "feeLeg/periodicPayment/firstPeriodStartDate": "2012-09-20",
                   "feeLeg/periodicPayment/firstPaymentDate": "2012-12-20",
                   "trade/calculationAgentBusinessCenter": "USNY",
                   "feeLeg/periodicPayment/paymentFrequency/periodMultiplier": "3",
                   "feeLeg/periodicPayment/paymentFrequency/period": "M",
                   "documentation/contractualDefinitions": "ISDA2003Credit",
                   "documentation/contractualSupplement[1]": "ISDA2003CreditMay2003",
                   "documentation/contractualSupplement[2]": "ISDA2003Credit2005MatrixSupplement" }

        def override(swdml):
            for field in ('firstPeriodStartDate', 'firstPaymentDate', 'contractualDefinitions',
                          'paymentFrequency', 'calculationAgentBusinessCenter'):
                swdml = RemoveNode(swdml, field)
            for node in GetNodes(swdml, 'contractualSupplement'):
                node.getparent().remove(node)
            return swdml

        for name in samples:
            file = '{{sample_trades/valid/swdml/4.9/CDS_Matrix/%s.xml.swdml.xml}}' % name
            deal = CompleteDirectDeal(self.sender, self.receiver, file, override=override)
            swml = Parse(self.sender.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['sender']))

            for field, expected in fields.items():
                path = '//swml:' + field.replace('/', '/swml:')
                self.assertEqual(GetValue(swml, path), expected)

if __name__ == "__main__":
    PyAPITestProgram()
