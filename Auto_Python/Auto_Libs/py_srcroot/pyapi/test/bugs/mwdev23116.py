from pyapi.util import *
from pyapi.swxml import PrivateData
from pyapi.deal import CompleteDirectDeal, CompleteNovationDeal

# MWDEV-23116 - Internal Server Errors - T&H3: unable to find base entity
class TestMWDEV23116(PyAPITestCase):

    community_id = 102
    users_config = {
        'users_permissions': {
            'outgoing': ['Trade.Novate'],
            'remaining': ['Trade.AffirmNovations'],
            'incoming': ['Trade.Novate'],
        },
        'permissions_roles': []  # don't add default roles
    }
    users = {'outgoing': 'bankAdapi1',
             'remaining': 'bankBdapi1',
             'remaining_noperm': 'bankBdapi2',
             'incoming': 'bankCdapi1'}

    def testMWDEV23116(self):
        """ Pickup and transfer from a remaining user without Trade.AffirmNovations should succeed """
        path = '{{sample_trades/valid/swdml/4.2/SingleCurrencyInterestRateSwap/o_IRS_EUR_2000_ISDA.xml.swdml.xml}}'
        deal = CompleteDirectDeal(self.outgoing, self.remaining_noperm, path)
        # Ougoing submits novation to incoming & remaining_noperm, who is missing Trade.AffirmNovations
        deal = CompleteNovationDeal(self.outgoing, self.incoming, self.remaining_noperm, (deal['sender'], path), submitOnly=True)['confirmation']
        # Incoming picks up and affirms
        deal['incoming'] = self.incoming.DealPickup(deal['incoming'], PrivateData())
        deal['incoming'] = self.incoming.DealAffirm(deal['incoming'], '', PrivateData(), '')
        # Remaining is notified, picks up and affirms. Affirmation fails due to missing permission
        for i in xrange(2):
            deal['remaining'] = self.remaining_noperm.waitFor({'dealId': deal['dealId'], 'newStateStr':'Pending'})['dvh']

        # Remaining picks up and affirms. Affirmation fails due to missing permission
        deal['remaining'] = self.remaining_noperm.DealPickup(deal['remaining'], PrivateData())
        self.assertAPIError(self.remaining_noperm.DealAffirm, (deal['remaining'], '', PrivateData(), ''),
                            swig_pyapi.SWERR_PermissionError)
        # Remaining transfers to a user who can affirm
        deal['remaining'] = self.remaining_noperm.DealTransfer(deal['remaining'], PrivateData(), self.remaining, '')

if __name__ == "__main__":
    PyAPITestProgram()
