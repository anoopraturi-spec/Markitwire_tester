

"""API test script for batch declearing"""

from pyapi.util import *
from util import *

import os
from pyapi.swxml import *
from pyapi.mwxml.mwSCML import *
from pyapi.mwxml.mwSinkUpdate import *
from test_common import *

class TestBatchClearing(PyAPITestCase):

    users = { 'sender':   'ONBbankAdapi11',
              'receiver': 'ONBbankBdapi11',
              'clearer':  'ONBclearinghouseAch4' }

    def __init__(self, *args, **kwargs):
        super(PyAPITestCase, self).__init__(*args, **kwargs)
        self.notifications = []

    def __VerifyClearingXML(self, clearingXML, dealId):
        self.assertEqual(str(dealId), GetValue(clearingXML, 'swTradeId'))
        self.assertEqual('Clearing', GetValue(clearingXML, 'swContractState'))
        self.assertEqual('Clear', GetValue(clearingXML, 'swClearingAction'))

    def __BatchNotificationMessageCB(self, notification):
        self.notifications.append(notification)

    def __WaitForBatchNotification(self, criteria):
        """Wait for the notification described, and get the result XML"""
        # NOTE: this simple version searches for a matching notification, and when
        # it finds one it removes it from the session list and returns the dvh.
        # After a Poll() it starts from the head of the list again ...
        while True:
            for i, ntf in enumerate(self.notifications):
                mismatches = [ key for key, value in criteria.iteritems() if ntf[key] != value ]
                if not mismatches:
                    self.notifications.pop(i)
                    return ntf['resXML']

        # Poll when queue empty
        session.Poll(100, 100)

    def __SendForClearingAndUpdateBatch(self, sender, receiver, clearer, clearingBatchId, updateAction):
        # Load and submit trade
        path = '{{sample_trades/valid/swdml/3.0/SingleCurrencyInterestRateSwap/Notifications_IRS_3_0.xml.swdml.xml}}'
        receiver.pd = PrivateData(swClearingBatchId=clearingBatchId, swMarginRunPreference='EOD')
        deal = CompleteDirectDeal(sender, receiver, path)
        sinkXml = SinkUpdate(swPrivateData(swSendForClearing=True))
        deal = CompleteBilateralClearingDeal(self.sender, self.receiver, self.clearer, deal, [sinkXml, sinkXml], '', isAutoClear=True)

        # Fetch the clearing xml and verify a few things
        clearingXML = Parse(clearer.DealGetXML(deal['clearer'], swig_pyapi.FpML_4_2, swig_pyapi.SWX_Clearing))
        self.__VerifyClearingXML(clearingXML, dealId)

        sender.BatchUpdate(updateAction)
        receiver.BatchUpdate(updateAction)
        return deal

    @disabled('Disabled until LCH decides on batch functionality')
    def testBatchComplete(self):
        clearer.RegisterBatchCallback(self.__BatchNotificationMessageCB)
        deal = self.__SendForClearingAndUpdateBatch(sender, receiver, clearer, "Py_Clearing", "<CompleteBatch/>")

        # See that the clearer gets a complete batch notification
        # dvh = WaitForBatchNotification({'resXML':'<CompleteBatch/>'})

        clearer.DealUpdate(deal['clearer'], SCML(Accept(LchMatchedTradeReference=deal['dealId']),
                                                 MatchingServiceTradeReference=deal['dealId']))

        # The clearer acknowledges the batch
        #clearer.BatchAck(batchId)

if __name__ == "__main__":
    PyAPITestProgram()

