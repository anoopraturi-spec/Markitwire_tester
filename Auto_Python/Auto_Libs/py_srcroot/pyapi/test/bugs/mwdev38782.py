from pyapi.util import PyAPITestCase, PyAPITestProgram
from pyapi.deal import CompleteDirectDeal, CompleteAmendment
from pyapi.swxml import SetValue, RemoveNode, Print, ImportFragmentBefore

class TestMWDEV38782(PyAPITestCase):

    users = {'sender'  : 'mwdev38782_send',
             'receiver': 'mwdev38782_recv'}

    def testMWDEV_38782(self):
        """ Test that the affirm of a price amendment succeeeds for an Equity Index Swap"""
        path_wm = '{{sample_trades/valid/swdml/4.9/Equity_Index_Swap/mwdev38782_mult.xml.swdml.xml}}'
        path_nm = '{{sample_trades/valid/swdml/4.9/Equity_Index_Swap/mwdev38782_nomult.xml.swdml.xml}}'

        # Direct deal and price amendment should both succeed
        deal_wm_1 = CompleteDirectDeal(self.sender, self.receiver, path_wm)
        deal_wm_2 = CompleteDirectDeal(self.sender, self.receiver, path_wm)
        deal_nm = CompleteDirectDeal(self.sender, self.receiver, path_nm)

        # Test alteration of swMultiplier in deal submitted with multiplier
        values = {'//fpml:notional/fpml:notionalAmount/fpml:amount': '5400000',
                  '//fpml:swEquitySwapDetails/fpml:swMultiplier':'3'}
        CompleteAmendment(self.sender, self.receiver, deal_wm_1['sender'], '', override=values)

        # Test removal of swMulitplier from deal submitted with multiplier
        values = {'//fpml:notional/fpml:notionalAmount/fpml:amount': '1800000'}
        swdml = self.sender.DealGetSWDML('4.9', deal_wm_2['sender'])
        swdml = RemoveNode(swdml, "//fpml:swEquitySwapDetails/fpml:swMultiplier")
        CompleteAmendment(self.sender, self.receiver, deal_wm_2['sender'], swdml, override=values)

        # Test addition of swMultiplier to deal submitted without multiplier
        swdml = self.sender.DealGetSWDML('4.9', deal_nm['sender'])
        swdml = ImportFragmentBefore(swdml, '//fpml:swEquitySwapDetails/fpml:swBulletIndicator', '<swMultiplier>3</swMultiplier>', 'http://www.fpml.org/2010/FpML-4-9')
        values = {'//fpml:notional/fpml:notionalAmount/fpml:amount': '5400000'}
        CompleteAmendment(self.sender, self.receiver, deal_nm['sender'], swdml, override=values)


if __name__ == "__main__":
    PyAPITestProgram()
