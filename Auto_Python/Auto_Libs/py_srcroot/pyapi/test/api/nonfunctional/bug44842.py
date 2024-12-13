from pyapi.util import PyAPITestCase, PyAPITestProgram, session_backend
from pyapi.deal import CompleteDirectDeal
import os, time, threading, signal, unittest

@unittest.skipIf(session_backend != 'swig', 'deadlock in C library, tested only for SWIG api')
class TestBug44842(PyAPITestCase):
    '''Test for deadlock when api call acquiring lock was called in callback'''

    users = {'sender': 'bug44842_sub',
             'receiver': 'bug44842_rec',
             'lis': 'bug44842_listen'}

    carry_on = True

    def listener_subthread(self):
        self.lis.Logout()

    def listener_callback(self, n):
        if not self.carry_on:
            return

        t = threading.Thread(target=self.listener_subthread)
        t.start()

        time.sleep(2)
        self.lis.DealGetSWDML('9999.0', n['dvh'])

        self.carry_on = False

    def testXX(self):
        signal.alarm(120) # allow some time to complete a deal
        self.lis.RegisterDealNotifyExCallback(self.listener_callback)

        CompleteDirectDeal(self.sender, self.receiver, '{{sample_trades/valid/swdml/4.2/SingleCurrencyInterestRateSwap/o_IRS_EUR_2000_ISDA.xml.swdml.xml}}')

        while self.carry_on:
            time.sleep(.5)

        signal.alarm(0)

if __name__ == '__main__':
    PyAPITestProgram()
