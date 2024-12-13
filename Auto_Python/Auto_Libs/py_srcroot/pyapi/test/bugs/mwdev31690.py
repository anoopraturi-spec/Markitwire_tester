from pyapi.swxml import PrivateData
from pyapi.mwxml.mwSinkUpdate import *
from pyapi.deal import CompleteDirectDeal, CompleteNovationDeal
from pyapi.util import PyAPITestCase, PyAPITestProgram, AssertAPIError
from swig_pyapi import *


class UnilateralUpdateMessage(PyAPITestCase):
    community_id = 112
    users_config = {'permissions': ['Clear']}
    users = {
        'outgoing': 'bankAdapi1',
        'remaining': 'bankBdapi1',
        'incoming': 'bankCdapi1',
        }

    def testDealCheckClearingEligibility(self):
        swdml = '{{sample_trades/valid/swdml/4.2/SingleCurrencyInterestRateSwap/o_IRS_EUR_2000_ISDA.xml.swdml.xml}}'
        deal = CompleteDirectDeal(self.outgoing, self.remaining, swdml)
        dvh = deal['sender']

        deal = CompleteNovationDeal(self.outgoing, self.incoming, self.remaining, (dvh, swdml), submitOnly=True)
        cdvh = self.incoming.DealPickup(deal['confirmation']['incoming'] , PrivateData())

        deal_id = deal['newdeal']['dealId']
        dvh = self.incoming.waitFor({'dealId': deal_id, 'newStateStr': 'PickedUp'})['dvh']

        with AssertAPIError(SWERR_DealNotEligibleToClear):
            # With broken code this causes a session state callback error:
            # "You cannot CopyEditableChangesFrom a 'CompareWithDefault' entity difference."
            # in addition to SWERR_DealNotEligibleToClear.
            self.incoming.DealCheckClearingEligibility(dvh)

        # Run some polling to make sure the sscb comes before
        # automatic logout after test returns, when such errors are
        # suppressed.
        dvh = self.incoming.waitFor({'dealId': deal_id, 'newStateStr': 'Pending'})['dvh']
        broker_id = 'mwdev31690_%s' % deal_id

        self.incoming.DealUpdate(dvh, SinkUpdate(swPrivateData(swBrokerTradeId=broker_id)))
        self.incoming.waitFor({'dealId': deal_id, 'brokerId': broker_id})


if __name__ == "__main__":
    PyAPITestProgram()
