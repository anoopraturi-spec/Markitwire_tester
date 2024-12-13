"""API test script for Bug38375"""

from pyapi.util import *

import threading
from pyapi.deal import CompleteDirectDeal
from util import PurgeDealFromCaches

class TestBug38375_threaded(PyAPITestCase):
    """ Test to force SW_RUNTIME_ASSERT(tmp->m_prettyId != prettyId) in pdf_entityheader.cpp """

    MAX_LOADS = 12
    community_id = 98
    users = {'sender': 'bankAdapi1',
             'receiver': 'bankBdapi1'}

    def __StressTestLoadAllVersions(self, session, dvh):
        import traceback
        try:
            for i in range(TestBug38375_threaded.MAX_LOADS):
                PurgeDealFromCaches(session, dvh)
                session.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, dvh)
        except:
            traceback.print_exc()
            with self.__threadRCLock:
                self.__threadRC.append('failed')

    def testLoadAllVersions(self):
        self.__threadRC = []
        self.__threadRCLock = threading.Lock()

        deal = CompleteDirectDeal(self.sender, self.receiver, '{{sample_trades/valid/swdml/3.0/SingleCurrencyInterestRateSwap/Notifications_IRS_3_0.xml.swdml.xml}}')

        threadSender = threading.Thread(target = self.__StressTestLoadAllVersions, args = (self.sender, deal['sender']))
        threadReceiver = threading.Thread(target = self.__StressTestLoadAllVersions, args = (self.receiver, deal['receiver']))

        threadSender.start()
        threadReceiver.start()

        threadSender.join()
        threadReceiver.join()

        # in theory this shouldn't be needed but will just make it slightly slower...
        with self.__threadRCLock:
            self.assertFalse(len(self.__threadRC))

if __name__ == "__main__":
    PyAPITestProgram()

