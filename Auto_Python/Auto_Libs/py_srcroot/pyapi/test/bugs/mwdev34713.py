"""API test script for MWDEV-34713, STU transfer of PrimeBrokeredTrades to IG containing the non-trading, non-transfer-receiving STU user"""

from swig_pyapi import *
from pyapi.util import *
from pyapi.swxml import PrivateData, Parse, GetValue, GetAttribute, EvalXPath
from pyapi.deal import CompletePrimeBrokeredDeal
from pyapi.mwxml.mwTransferRecipient import *

class TestMWDEV34713(PyAPITestCase):

    users_config = {
        'users_permissions': {'stu': ['Transfer.SuperUser', 'ViewNonPickedUpTrades']}
    }
    users = {'execBroker': 'MWDEV34713_EB',
             'endUser': 'MWDEV34713_EU',
             'primeBroker': 'MWDEV34713_PB',
             'stu': 'MWDEV34713_STU'}

    def isValidSuperUserTransfer(self, message):
        type = GetValue(message, "swMessageStatus")
        if type != "Transfer":
            return False
        text = GetValue(message, "swMessageText")
        if not text.startswith('Transferred by STU'):
            return False
        href = GetAttribute(message, "swSenderReference", "href")
        if href.startswith('#trader'):
            return True
        self.fail("Super Transfer failed swml validation - STU href != '#traderX'")



    def testSTUTransferOfPrimeBrokered(self):
        """Tests a prime brokered deal being transferred to the STU (via an IG) without relevant permissions"""

        # Load deal, address it and submit it
        path = '{{sample_trades/valid/swdml/4.2/SingleCurrencyInterestRateSwap/o_CAD_VANILLA_PAY.xml.swdml.xml}}'
        deal = CompletePrimeBrokeredDeal(self.execBroker, self.endUser, self.primeBroker, path, submitOnly=True)

        # Transfer to IG containing originating user, this STU and another dummy user
        trans_dvh = self.stu.DealTransfer(deal['parent']['execBroker'], PrivateData(), TransferRecipient(GroupId='MWDEV-34713 Interest Group'), "")
        # get the swml - the href for the STU user must be checked for correctness
        swml = self.stu.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, trans_dvh)
        messages = EvalXPath(swml, "//swml:swTraderMessage")
        for message in messages:
            if self.isValidSuperUserTransfer(message):
                return


if __name__ == "__main__":
    PyAPITestProgram()

