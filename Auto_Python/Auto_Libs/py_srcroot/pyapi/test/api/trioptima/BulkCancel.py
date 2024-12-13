"""API test script for batch cancellation"""

import unittest
from pyapi.util import *
from pyapi.swxml import EvalXPath, HasNode
from pyapi.deal import CompleteDirectDeal

@unittest.skipIf(session_backend != 'swig', 'bulkCancelSCV (sw_api/api_private.h) works only with swig pyapi')
class TestBulkCancel(PyAPITestCase):

    users = {
            'sender': 'trioptsend',
            'noperm': 'trioptsend_noperm',
            'receiver': 'trioptrecv',
        }


    def __BatchNotificationMessageCB(self, notification):
        #print notification
        pass

    def testBulkCancel(self):
        # Create 3 released trades to cancel
        path = '{{sample_trades/valid/swdml/3.0/SingleCurrencyInterestRateSwap/Notifications_IRS_3_0.xml.swdml.xml}}'

        dvhs = [CompleteDirectDeal(self.sender, self.receiver, path)
                for i in range(3)]
        ids = [d['dealId'] for d in dvhs]

        # Cancel 'em
        # TRIMATCH_ID,PARTY1,PARTY2,PARTY1_SW_ID,PARTY2_SW_ID,FULL_PARTIAL,ORIGINAL_NOTIONAL,NEW_NOTIONAL
        cancel_csv = """2,ONBBKA,ONBBKB,%d,%d,F,1000000,0
3,ONBBKA,ONBBKB,%d,%d,F,1000000,0
4,ONBBKA,ONBBKB,%d,%d,F,1000000,0
""" % (ids[0],ids[0],ids[1],ids[1],ids[2],ids[2])

        #  First, try user without permission
        self.assertAPIError(self.noperm.BulkCancelCSV, ('my batch', cancel_csv), swig_pyapi.SWERR_PermissionError)

        self.sender.RegisterBatchCallback(self.__BatchNotificationMessageCB)

        # Now, with permission
        good_rows, good_csv, bad_rows, bad_csv = self.sender.BulkCancelCSV('my batch', cancel_csv)
        #print 'GOOD %d\n%s' % (good_rows, good_csv)
        #print 'BAD %d\n%s' % (bad_rows, bad_csv)

        self.assertEqual(good_rows, 3)
        self.assertEqual(bad_rows, 0)

        xml = self.sender.BatchGetOutstanding('my batch')
        batches = EvalXPath(xml, '/BulkActions/Batch/@id')
        for i in batches:
            self.sender.BatchAck(int(i))

        xml = self.sender.BatchGetOutstanding('my batch')
        self.assertFalse(HasNode(xml, '/BulkActions/Batch'))


if __name__ == "__main__":
    PyAPITestProgram()
