"""API tests for SCML permissions"""

from pyapi.util import *
from pyapi.deal import CompleteDirectDeal
from pyapi.mwxml.mwSCML import *
from pyapi.swxml import GetValue

class TestSCMLpermissions(PyAPITestCase):
    """Test CCP defaulting"""

    users = {'good_sender':   'mwdev36387_good_sender',
             'bad_sender': 'mwdev36387_bad_sender',
             'receiver': 'mwdev36387_receiver',
             }

    def updateClearing(self, who, dvh, **kwargs):
        if who.userName in ['mwdev36387_good_sender', 'mwdev36387_bad_sender']:
            dealId = who.DealGetIDVersionsAndSide(dvh)[0]
            cxml = SCML(StatusUpdate(ClearingServiceTradeReference=888, ClearingServiceStatusUpdate='eurex novation'),
                        MatchingService='SWIRE', MatchingServiceTradeReference=dealId)
            shouldFail = who.userName == 'mwdev36387_bad_sender'
            with AssertAPIErrorIf(shouldFail, swig_pyapi.SWERR_InvalidPermissions):
                dvh = who.DealUpdate(dvh, cxml)
        return dvh

    def testEurexPostTakeUp(self):
        path = '{{sample_trades/valid/swdml/4.2/SingleCurrencyInterestRateSwap/MWDEV_27977_ClearingTakeupPost.xml.swdml.xml}}'
        CompleteDirectDeal(self.bad_sender, self.receiver, path, beforeAccept=self.updateClearing)
        deal = CompleteDirectDeal(self.good_sender, self.receiver, path, beforeAccept=self.updateClearing)
        swml = self.receiver.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['receiver'])
        ccpid = GetValue(swml,  '//swml:swClearedClearingHouseTradeId')
        self.assertEqual(ccpid, "888")


if __name__ == '__main__':
    PyAPITestProgram()
