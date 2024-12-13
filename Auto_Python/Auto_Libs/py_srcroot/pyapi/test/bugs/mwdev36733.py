import swig_pyapi

from pyapi.util import *
from pyapi.deal import CompleteDirectDeal, CompleteSubmittedDeal
from pyapi.swxml import PrivateData, ReaddressDirectDeal, Parse, GetValue, Print

class TestMWDEV36733(PyAPITestCase):

    users = {'sender'  : 'mwdev36733_send', # ONBbankA
             'receiver': 'mwdev36733_recv'} # ONBbankB

    def testMWDEV_36733(self):
        """ Check we can submit strategy and then revert to non-strategy via a Pull """
        strategyPath = 'sample_trades/valid/swdml/4.9/Equity_Index_Option_Strategy/4.9_EIO_GBP_OSP_Strategy_Strangle.xml.swdml.xml'
        nonStrategyPath = 'sample_trades/valid/swdml/4.9/Equity_Index_Option/4.9_EIO_GBP_OSP.xml.swdml.xml'

        # Submit base strategy deal
        swdml = ReaddressDirectDeal(self.readSrcFile(strategyPath), self.sender, self.receiver)
        dvh = self.sender.SubmitNewDirectDeal(swdml, PrivateData(), self.receiver, "")
        dvh = self.sender.DealPull(dvh)

        # Affirm back as a non-strategy
        swdml = ReaddressDirectDeal(self.readSrcFile(nonStrategyPath), self.sender, self.receiver)
        dvh = self.sender.DealAffirm(dvh, swdml, PrivateData(), "")
        dvh = CompleteSubmittedDeal(self.sender, self.receiver, dvh)['sender']

        # verify the deal is now a non-strategy
        # prior to this fix, the affirm of the non-strategy did not cause the trade to be modified
        # to a non-strategy, thus the product type would have remained 'Equity Index Option Strategy'
        swml = Parse(self.sender.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, dvh))
        self.assertEqual(GetValue(swml,  '//swml:swProductType'), 'Equity Index Option')

if __name__ == "__main__":
    PyAPITestProgram()
