from pyapi.util import *
from pyapi.deal import CompleteDirectDeal, CompleteSubmittedDeal
from pyapi.swxml import PrivateData


# MWDEV-23623 - [pyapi] Assert when counterparty pulls/affirms deal
class TestBug40727(PyAPITestCase):

    community_id = 82
    users = { 'sender':   'bankAdapi1',
              'receiver': 'bankBdapi1' }

    def testBug40727(self):
        # Submit a new deal
        deal = CompleteDirectDeal(self.sender, self.receiver, '{{sample_trades/valid/swdml/3.0/SingleCurrencyInterestRateSwap/Notifications_IRS_3_0.xml.swdml.xml}}', submitOnly=True)

        # Receiver logs out and back in, sender pulls and re-affirms
        username = self.receiver.userId
        self.receiver.Logout()
        self.receiver.Login(username, username)

        # Sender pulls and re-affirms
        dvh = self.sender.DealPull(deal['sender'])
        deal['receiver'] = self.receiver.waitFor({'dealId': deal['dealId'], 'newState': swig_pyapi.SWDS_PendingDirectDealWithMe})
        deal['sender'] = self.sender.DealAffirm(dvh, '', PrivateData(), "")

        # Deal can then be completed
        CompleteSubmittedDeal(self.sender, self.receiver, deal['sender'])

if __name__ == "__main__":
    PyAPITestProgram()

