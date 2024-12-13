from pyapi.util import *
from pyapi.swxml import *
from pyapi.deal import CompleteMatchDeal

import time

path = '{{sample_trades/valid/swdml/4.2/SingleCurrencyInterestRateSwap/o_IRS_NORMALISED_TRUE.xml.swdml.xml}}'
#path = '{{sample_trades/valid/swdml/4.2/Single_Currency_Basis_Swap/o_BASIS_GBP_NORMALISED.xml.swdml.xml}}'

# MWDEV-28565 - Normalisation date not appearing in SWML
class TestMWDEV28565(PyAPITestCase):

    users = {'sender': 'mwdev28565send_ai',
             'receiver': 'mwdev28565recv_ai'}

    def __MakeNormalisation(self, a, b, c, d):
        return swNormalisation(swNormalisationDate=a, swOriginalTradeDate=b, swOriginalEffectiveDate=c, swOriginalTerminationDate=d)

    def __HasNormalisationNode(self, user, dvh):
        return HasNode(user.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, dvh), "swNormalisation")

    def testNormalisationPDFromA(self):
        """ Backload both normalised, PD from A only """
        normalisationPD = self.__MakeNormalisation('2010-01-01','2010-01-02','2010-01-03','2010-01-04')

        self.sender.pd = PrivateData(self.sender, swPrivateTradeId=GenerateNewBrokeredDealId(), swNormalisation=normalisationPD)
        self.receiver.pd = PrivateData(self.receiver, swPrivateTradeId=GenerateNewBrokeredDealId())
        deal = CompleteMatchDeal(self.sender, self.receiver, path, isBackloaded=True)

        self.assertTrue(self.__HasNormalisationNode(self.sender, deal['sender']))
        self.assertFalse(self.__HasNormalisationNode(self.receiver, deal['receiver']))

    def testNormalisationPDFromAB(self):
        """ Backload both normalised, PD from AB """
        normalisationPD = self.__MakeNormalisation('2010-01-01','2010-01-02','2010-01-03','2010-01-04')

        self.sender.pd = PrivateData(self.sender, swPrivateTradeId=GenerateNewBrokeredDealId(), swNormalisation=normalisationPD)
        self.receiver.pd = PrivateData(self.receiver, swPrivateTradeId=GenerateNewBrokeredDealId(), swNormalisation=normalisationPD)
        deal = CompleteMatchDeal(self.sender, self.receiver, path, isBackloaded=True)

        self.assertTrue(self.__HasNormalisationNode(self.sender, deal['sender']))
        self.assertTrue(self.__HasNormalisationNode(self.receiver, deal['receiver']))

if __name__ == "__main__":
    PyAPITestProgram()

