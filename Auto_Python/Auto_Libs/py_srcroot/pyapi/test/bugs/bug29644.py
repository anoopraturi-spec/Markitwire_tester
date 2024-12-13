"""API test script for Bug 29644"""

from pyapi.util import *
from pyapi.swxml import Parse, GetValue, PrivateData
from pyapi.deal import CompleteDirectDeal


class TestBug29644(PyAPITestCase):
    community_id = 39
    users = {'sender': 'bankAdapi1',
             'receiver': 'bankBdapi1'}

    def assertStates(self, session, dvh, bookingState, processState):
        swml = Parse(session.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, dvh))
        self.assertEqual(GetValue(swml, 'swPrivateBookingState'), bookingState)
        self.assertEqual(GetValue(swml, 'swPrivateProcessState'), processState)

    def DoWorkflow(self, pickUpBeforeWithdraw):
        # sender submits. receiver's booking/process states are Pending
        path = '{{sample_trades/valid/swdml/4.2/SingleCurrencyInterestRateSwap/o_IRS_EUR_2000_ISDA.xml.swdml.xml}}'
        deal = CompleteDirectDeal(self.sender, self.receiver, path, submitOnly=True)

        self.assertStates(self.receiver, deal['receiver'], 'Pending', 'Pending')

        if pickUpBeforeWithdraw:
            # receiver picks up and sender is notified
            deal['receiver'] = self.receiver.DealPickup(deal['receiver'], PrivateData(self.receiver))
            deal['sender'] = self.sender.waitFor({'newStateStr':'Pending', 'dealId':deal['dealId']})['dvh']

        # Sender withdraws, receiver gets notified
        deal['sender'] = self.sender.DealWithdraw(deal['sender'])
        withdraw_dvh = self.receiver.waitFor({'newStateStr':'Withdrawn', 'dealId':deal['dealId']})['dvh']

        # Receiver's booking state and process state are Withdrawn
        self.assertStates(self.receiver, withdraw_dvh, 'Withdrawn', 'Withdrawn')

        # Receiver's booking state and process state are Pending for the dvh got before withdraw
        self.assertStates(self.receiver, deal['receiver'], 'Pending', 'Pending')

    def testBug29644Pickup(self):
        self.DoWorkflow(True)

    def testBug29644NoPickup(self):
        self.DoWorkflow(False)

if __name__ == "__main__":
    PyAPITestProgram()
