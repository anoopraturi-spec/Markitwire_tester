""" Non-functional tests for tc_lib races with cpty updates causing asserts (MWDEV-34089) """
from pyapi.util import PyAPITestCase, PyAPITestProgram
from pyapi.swxml import PrivateData, Parse, EvalXPath
from pyapi.deal import CompleteDirectDeal, CompleteBrokeredDeal
import swig_pyapi
from util import Cork

class TestTCLibAsserts(PyAPITestCase):

    users = { 'broker'    : 'tc_assert_broker',
              'receiverA' : 'tc_assert_dealerA',
              'receiverA2': 'tc_assert_dealerA2',
              'receiverB' : 'tc_assert_dealerB' }

    def MWDEV_34090(self, fnA):
        """ MWDEV-34090: tc_lib can assert if A rejects/requests revision and B requests revision on a brokered deal """
        # Broker submits, A and B PickUp and receive their notifications
        path = '{{sample_trades/valid/swbml/4.2/SingleCurrencyInterestRateSwap/o_IRS_USD_VANILLA_PAY_ZERO_BROKERAGE_SWBML_42.xml.swbml.xml}}'
        deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, path, submitOnly=True)
        for role in ('receiverA', 'receiverB'):
            deal[role] = self.users[role].DealPickup(deal[role], PrivateData())
        for role in ('receiverA', 'receiverB'):
            deal[role] = self.users[role].waitFor({'dealId':deal['dealId'], 'newStateStr':'PickedUp'})['dvh']

        with Cork(self.receiverB):
            # A RejectDK's/Requests Revision, B Requests Revision before tc_lib sees the notification of A's action
            deal['receiverA'] = fnA(deal['receiverA'], 'comment')
            deal['receiverB'] = self.receiverB.DealRequestRevision(deal['receiverB'], 'Revise please')

    def testMWDEV_34090_RejectDK(self):
        self.MWDEV_34090(self.receiverA.DealRejectDK)

    def testMWDEV_34090_DealRequestRevision(self):
        self.MWDEV_34090(self.receiverA.DealRequestRevision)

    def testMWDEV_34091_Withdraw(self):
        """ MWDEV-34091: tc_lib can assert when withdrawing """
        path = '{{sample_trades/valid/swdml/4.2/SingleCurrencyInterestRateSwap/o_STUB_FLOAT_ONLY.xml.swdml.xml}}'
        # A submits to B
        deal = CompleteDirectDeal(self.receiverA, self.receiverB, path, submitOnly=True)
        with Cork(self.receiverA):
            # B Chats & Picks Up, A withdraws before tc_lib sees the notification of B's actions
            # Note that you can create an abitrary number of diffs by Chatting repeatedly
            deal['receiver'] = self.receiverB.DealSendChatMessage(deal['receiver'], 'msg ' + deal['receiver'])
            deal['receiver'] = self.receiverB.DealPickup(deal['receiver'], PrivateData())
            deal['sender'] = self.receiverA.DealWithdraw(deal['sender'])

    def MWDEV_34091_Reject(self, withChanges):
        """ MWDEV-34091: tc_lib can assert when rejecting """
        path = '{{sample_trades/valid/swdml/4.2/SingleCurrencyInterestRateSwap/o_STUB_FLOAT_ONLY.xml.swdml.xml}}'
        # A submits to B
        deal = CompleteDirectDeal(self.receiverA, self.receiverB, path, submitOnly=True)
        with Cork(self.receiverB):
            # A Pulls and Resubmits, B withdraws before tc_lib sees the notification of A's actions
            deal['sender'] = self.receiverA.DealPull(deal['sender'])
            swdml = Parse(self.receiverA.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['sender']))
            if withChanges:
                for node in EvalXPath(swdml, '//fpml:notionalStepSchedule/fpml:initialValue'):
                    node.text = unicode('2222222')
            deal['sender'] = self.receiverA.DealAffirm(deal['sender'], swdml, PrivateData(), '')
            if withChanges:
                # If the economics have changed, the server correctly disallows the reject
                self.assertAPIError(self.receiverB.DealReject, (deal['receiver'], 'nope'), swig_pyapi.SWERR_HandleNotLatest)
            else:
                # otherwise the client can reject without asserting
                deal['receiver'] = self.receiverB.DealReject(deal['receiver'], 'nope')

    def testMWDEV_34091_RejectWithoutChanges(self):
        self.MWDEV_34091_Reject(False)

    def testMWDEV_34091_RejectWithChanges(self):
        self.MWDEV_34091_Reject(True)

if __name__ == "__main__":
    PyAPITestProgram()
