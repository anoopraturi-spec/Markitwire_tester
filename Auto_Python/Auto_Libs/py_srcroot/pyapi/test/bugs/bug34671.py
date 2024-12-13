from pyapi.util import *
from pyapi.swxml import Parse, PrivateData, GetValues
from pyapi.deal import CompleteDirectDeal, CompleteNovationDeal
from pyapi.mwxml.mwSinkQuery import *

# MWDEV-22670 - [pyapi] Extend API to allow submission of draft novations
class TestMWDEV22670(PyAPITestCase):

    community_id = 65
    users_config = {'permissions': ['PreSendTransfer.Novate', 'ViewNonPickedUpTrades']}
    users = {'outgoing': 'bankAdapi1',
             'remaining': 'bankBdapi1',
             'incoming': 'bankCdapi1'}

    def assertDealNotInQuery(self, session, dealId):
        qXml = SinkQuery(sqPrivateData(swPrivateBookingState='Not Picked Up'), ContractState='Novated',
                         tradeId=dealId, EndTradeId=dealId + 1)
        dealIds = GetValues(session.QueryDeals(qXml), 'tradeId')
        self.assertFalse(dealId in dealIds)

    def testSubmitDraftNovationAndAffirm(self):
        # Submit a draft novation
        path = '{{sample_trades/valid/swdml/3.0/SingleCurrencyInterestRateSwap/Notifications_IRS_3_0.xml.swdml.xml}}'
        deal = CompleteDirectDeal(self.outgoing, self.remaining, path)
        novData = CompleteNovationDeal(self.outgoing, self.incoming, self.remaining, (deal['sender'], ''), isDraft=True)

        # The original trade deal id should not appear in cpty searches.
        self.assertDealNotInQuery(self.remaining, deal['dealId'])
        self.assertDealNotInQuery(self.incoming, deal['dealId'])

        # After affirming the draft, the deal should then go to released
        dvh = self.outgoing.DealAffirm(novData['confirmation']['outgoing'], '', PrivateData(), '')
        # isNovationConsentDeal=True indicates the novation is already submitted.
        CompleteNovationDeal(self.outgoing, self.incoming, self.remaining, dvh, isNovationConsentDeal=True)

if __name__ == "__main__":
    PyAPITestProgram()
