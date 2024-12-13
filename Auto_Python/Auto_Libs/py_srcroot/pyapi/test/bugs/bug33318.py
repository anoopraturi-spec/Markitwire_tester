"""Super transfer users should not be able to transfer New-Match trades."""

from swig_pyapi import *

from pyapi.util import *
from pyapi.swxml import PrivateData
from pyapi.deal import CompleteDirectDeal

class TestBug33318(PyAPITestCase):

    community_id = 60
    users_config = {
        'users_permissions': {'stu': ['Transfer.SuperUser']},
        'ai_users': ['sender', 'transferee', 'receiver']
    }
    users = {'sender':     'bankAdapi1',
             'stu':        'bankAdapi2',
             'transferee': 'bankAdapi3',
             'receiver':   'bankBdapi1'}

    def testTransferFromAI(self):
        # Load deal, address it and submit it
        path = '{{sample_trades/valid/swdml/4.2/SingleCurrencyInterestRateSwap/o_IRS_JPY_VANILLA_PAY_WITH_BREAK_2000_ISDA.xml.swdml.xml}}'
        # Submit only because sender is AI
        deal = CompleteDirectDeal(self.sender, self.receiver, path)
        # Transfer should fail
        with AssertAPIError(swig_pyapi.SWERR_ActionUnavailable):
            self.stu.DealTransfer(deal['sender'], PrivateData(), self.transferee, "")
        self.sender.MatchDelete(deal['sender'])

if __name__ == "__main__":
    PyAPITestProgram()
