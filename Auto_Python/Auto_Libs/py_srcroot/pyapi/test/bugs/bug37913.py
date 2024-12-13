"""API test script for Bug 37913"""

from swig_pyapi import *
from pyapi.util import *
from pyapi.deal import CompleteBrokeredDeal
from pyapi.mwxml.mwTransferRecipient import *
from pyapi.swxml import PrivateData

class TestBug37824(PyAPITestCase):
    """Server should error when trying to STU-transfer a brokered deal which has been rejected by your side"""

    community_id = 73
    users_config = {
        'users_permissions': {'stuA': ['Transfer.SuperUser', 'ViewNonPickedUpTrades']}
    }
    users = {'broker': 'brokerAbr1',
             'stuA': 'bankAdapi1',
             'receiverA': 'bankAdapi2',
             'receiverB': 'bankBdapi1'}

    def runTest(self, pickup):
        """Broker enters deal which is rejected - ensure that STU cannot transfer that deal while rejected."""

        # Load deal, address it and submit it
        path = '{{sample_trades/valid/swbml/4.2/SingleCurrencyInterestRateSwap/o_IRS_USD_VANILLA_PAY_ZERO_BROKERAGE_SWBML_42.xml.swbml.xml}}'
        deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, path, submitOnly=True)

        # A rejects deal when it arrives, maybe after pickup
        if pickup:
            deal['receiverA'] = self.receiverA.DealPickup(deal['receiverA'], '<PrivateData/>')
            deal['receiverA'] = self.receiverA.DealRejectDK(deal['receiverA'], '')
            self.stuA.waitFor({'dealId':deal['dealId'], 'contractState':'New',
                               'newStateStr':'Rejected', 'newState':SWDS_DealUpdated})['dvh']
        else:
            deal['receiverA'] = self.receiverA.DealRejectDK(deal['receiverA'], '')
            self.stuA.Poll(1000,1000)

        # STU tries to transfer the rejected deal - should get error
        dvh = self.stuA.DealGetVersionHandle(deal['dealId'], SWS_LATESTVERSION, SWS_LATESTVERSION, SWS_MYSIDE)
        # Should raise when STU transferred rejected deal
        # Note: transfer recipient must be real user but doesn't need to be logged-in
        self.assertAPIError(self.stuA.DealTransfer, (dvh, PrivateData(self.stuA), self.receiverA, ''),
                            SWERR_ActionUnavailable)

    def testCannotSTUTransferRejectedBrokeredDeal_PrePickup(self):
        """Should not be able to transfer that deal while rejected pre-pickup."""
        self.runTest(False)

    def testCannotSTUTransferRejectedBrokeredDeal_PostPickup(self):
        """Should not be able to transfer that deal while rejected post-pickup."""
        self.runTest(True)


if __name__ == "__main__":
    PyAPITestProgram()
