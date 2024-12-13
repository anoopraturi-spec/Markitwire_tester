import swig_pyapi

from pyapi.util import *
from pyapi.deal import CompleteDirectDeal, CompleteBrokeredDeal
from pyapi.swxml import GetValue, SetValue, PrivateData
from pyapi.mwxml.mwSinkUpdate import *
from threading import Thread
from time import sleep

class Actor(Thread):
    def __init__(self, fn, wait=None):
        super(Actor, self).__init__()
        self.fn = fn
        self.wait = wait

    def run(self):
        if self.wait is not None:
            sleep(self.wait)
        self.fn()

class TestMWDEV_33072(PyAPITestCase):

    users = {'broker'  : 'mwdev33072_broker',
             'sender'  : 'mwdev33072_send',
             'sender2' : 'mwdev33072_send2',
             'receiver': 'mwdev33072_recv'}

    # Note the deal we use isn't important, the bug happens on any deal type
    path = '{{sample_trades/valid/swdml/4.2/CapFloor/o_CAP_GBP_BUY.xml.swdml.xml}}'
    broker_path = '{{sample_trades/valid/swbml/4.2/SingleCurrencyInterestRateSwap/o_IRS_DKK_VANILLA_PAY_SWBML_42.xml.swbml.xml}}'

    def race(self, fn1, fn2, wait=None):
        """ Perform 2 actions for users at the same time using threads """
        threadA = Actor(fn1, wait)
        threadB = Actor(fn2)
        threadA.start()
        threadB.start()
        threadA.join()
        threadB.join()

    def _testRaceAtAffirm(self, upd):
        # Sender submits and pulls
        deal = CompleteDirectDeal(self.sender, self.receiver, self.path, submitOnly=True)
        deal['sender'] = self.sender.DealPull(deal['sender'])
        swdml = self.sender.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])

        # Sender affirms  while Sender-Dealsink uni-updates at the same time
        swdml = SetValue(swdml, '//fpml:calculationPeriodAmount/fpml:calculation/fpml:notionalSchedule/fpml:notionalStepSchedule/fpml:initialValue', '100000001')
        self.race(lambda: self.sender.DealAffirm(deal['sender'], swdml, PrivateData(), '', retryWithLatest=True),
                  lambda: self.sender2.DealUpdate(deal['sender'], upd, retryWithLatest=True))
        # If we hit the race, The uni-update will wipe out the affirm with changes
        deal['sender'] = self.sender.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
        swml = self.sender.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
        self.assertEqual(GetValue(swml, '//fpml:calculationPeriodAmount/fpml:calculation/fpml:notionalSchedule/fpml:notionalStepSchedule/fpml:initialValue'), '100000001')

    def _testRaceAtRelease(self, upd):
        # Sender submits, receiver affirms back, deal goes to done.
        deal = CompleteDirectDeal(self.sender, self.receiver, self.path, submitOnly=True)
        deal['receiver'] = self.receiver.DealPickup(deal['receiver'], PrivateData())
        deal['receiver'] = self.receiver.DealAffirm(deal['receiver'], '', PrivateData(), '')
        done_dvh = self.sender2.waitFor({'dealId':deal['dealId'], 'newStateStr':'Done'})['dvh']
        deal['sender'] = self.sender.waitFor({'dealId':deal['dealId'], 'newStateStr':'Done'})['dvh']
        # Sender releases while Sender-Dealsink uni-updates at the same time
        self.race(lambda: self.sender.DealRelease(deal['sender'], PrivateData(), retryWithLatest=True),
                  lambda: self.sender2.DealUpdate(done_dvh, upd, retryWithLatest=True))
        # If we hit the race, The booking state will be 'Done' for the latest version of the deal
        deal['sender'] = self.sender.waitFor({'dealId':deal['dealId'], 'newStateStr':'Released'})['dvh']
        deal['sender'] = self.sender.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
        swml = self.sender.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
        self.assertEqual(GetValue(swml, 'swPrivateBookingState'), 'Released')

    def testSystemVsUni(self):
        """ A system change (DS Conf) is rolled past a unilateral other change (Release->Private Booking State)"""
        self._testRaceAtRelease(SinkUpdate(swPrivateData(swPrivateDealSinkConfirmation='Processed')))

    def testUniVsUni(self):
        """ A unilateral other change (Internal Trade Id) is rolled past a unilateral other change (Release->Private Booking State)"""
        self._testRaceAtRelease(SinkUpdate(swPrivateData(swPrivateTradeId='foo')))

    def testSystemVsBilateral(self):
        """ A system change (DS Conf) is rolled past a bilateral change (affirm with changes) """
        self._testRaceAtAffirm(SinkUpdate(swPrivateData(swPrivateDealSinkConfirmation='Processed')))

    def testUniVsBilateral(self):
        """ A unilateral other change (Internal Trade Id) is rolled past a bilateral change (affirm with changes) """
        self._testRaceAtAffirm(SinkUpdate(swPrivateData(swPrivateTradeId='foo')))

    def _testRaceAgainstAutoAction(self, upd):
        # Broker submits a pre-accepted deal
        args = {'override': lambda swbml: SetValue(swbml, 'swbTradeSource', 'SwitchFix'), 'submitOnly': True}
        deal = CompleteBrokeredDeal(self.broker, self.sender, self.receiver, self.broker_path, **args)
        # B picks up/affirms, A picks up
        deal['receiverB'] = self.receiver.DealPickup(deal['receiverB'], PrivateData())
        deal['receiverB'] = self.receiver.DealAffirm(deal['receiverB'], '', PrivateData(), '')
        deal['receiverA'] = self.sender.DealPickup(deal['receiverA'], PrivateData())
        # A and A2 race to uni-update/affirm
        deal['receiverA'] = self.sender.waitFor({'dealId':deal['dealId'], 'newStateStr':'PickedUp'})['dvh']
        self.sender2.waitFor({'dealId':deal['dealId'], 'newStateStr':'PickedUp'})
        if upd is not None:
            action = lambda: self.sender2.DealUpdate(deal['receiverA'], upd, retryWithLatest=True)
        else:
            action = lambda: self.sender2.DealCheckEligibility(deal['receiverA'], swig_pyapi.SWE_Clearing, retryWithLatest=True)
        self.race(action, lambda: self.sender.DealAffirm(deal['receiverA'], '', PrivateData(), '', retryWithLatest=True))

    def testUniVsAuto(self):
        """ A unilateral other change (Internal Trade Id) is rolled past an auto action (AutoAffirm) """
        self._testRaceAgainstAutoAction(SinkUpdate(swPrivateData(swPrivateTradeId='foo')))

    def testClearingVsAuto(self):
        """ A unilateral other change (Internal Trade Id) is rolled past an auto action (AutoAffirm) """
        self._testRaceAgainstAutoAction(None)

if __name__ == "__main__":
    PyAPITestProgram()
