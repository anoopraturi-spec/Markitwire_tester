"""API test script for MWDEV-36058, Originating Event for credit products"""

from swig_pyapi import *
from pyapi.swxml import GetValue, SetValue, HasNode
from pyapi.deal import *
from test_common import *

class TestOriginatingEvent(PyAPITestCase):
    """"Originating Event for credit products"""

    users = {'sender': 'ONBbankAt28',
             'receiver': 'ONBbankBt28',
             'clearer': 'ONBclearinghouseCch4'}

    cases = make_test_cases(
        fields=["sample_trade", "expOrigEvent", "expOrigTradeId"],
        cases=[
               ('{{sample_trades/valid/swdml/4.9/CDS_Matrix/SWDML_4_9_CDS_Matrix_Clearing_SNAC_5Y_100bps_Spread.xml.swdml.xml}}',
                'Backload',
                '20130613.0123456789',
               ),
               ('{{sample_trades/valid/swdml/4.9/CDS_Index/SWDML_4_9_CDSIndex_Clearing_CDX_NA_HY_12_5Y_STS.xml.swdml.xml}}',
                'Trade',
                '',
               )
              ])
    @gen_curried_tests(case=cases)
    def testVerifyXML(self, case):
        """ Check presence of swOriginatingEvent and swOriginatingTradeId in SWDML and ClearingXML """
        sample_trade, expOrigEvent, expOrigTradeId = case
        deal = CompleteDirectDeal(self.sender, self.receiver, sample_trade)
        dealId = deal['dealId']
        # Wait until the clearer gets a notification about this trade
        dvh_clearer = self.clearer.waitFor({'dealId': dealId, 'contractState':'Clearing', 'newStateStr':'SentForClearing'})['dvh']

        clearingXML = self.clearer.DealGetXML(dvh_clearer, swig_pyapi.FpML_4_9, swig_pyapi.SWX_Clearing)
        swdml = self.sender.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])

        self.assertTrue(HasNode(clearingXML, 'swOriginatingEventDetails'))

        # check that both elements are present in ClearingXML as well as SWDML
        for xml in [swdml, clearingXML]:
            self.assertEqual(expOrigEvent, GetValue(xml, 'swOriginatingEvent'))
            self.assertEqual(expOrigTradeId, GetValue(xml, 'swOriginatingTradeId'))

if __name__ == "__main__":
    PyAPITestProgram()
