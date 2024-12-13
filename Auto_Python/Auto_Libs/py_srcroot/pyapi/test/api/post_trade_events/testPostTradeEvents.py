"""API test script for Bug 32028"""

from pyapi.util import PyAPITestCase, PyAPITestProgram
import swig_pyapi
from pyapi.util import APIError, AssertAPIError
from pyapi.swxml import Parse, PrivateData, GetValue, Print
from pyapi.deal import CompleteDirectDeal, CompletePostTradeEvent

from pyapi.mwxml.mwExit import Exit
from pyapi.mwxml.mwcancellation import cancellation
from pyapi.mwxml.mwcancellationFee import MakeCancellationFee

from datetime import date, timedelta
import time

path = '{{sample_trades/valid/swdml/4.2/SingleCurrencyInterestRateSwap/o_IRS_EUR_2000_ISDA.xml.swdml.xml}}'

today = date.today()
tomorrow = today + timedelta(days=1)
dayAfterTomorrow = today + timedelta(days=2)

# ENRQ-1506 - Add function SW_SubmitPostTradeEvent
class TestPostTradeEvents(PyAPITestCase):

    users = {'sender': 'bug32028 A',    # ONBbankA
             'receiver': 'bug32028 EU'} # ONBInteropEndUser

    def setUpComplete(self):
        self.sender.bic = 'ONBBKLEA1'
        self.receiver.bic = 'ONBIEULE1'

    def _getExitXml(self, transactionDate, effectiveDate, exitReason):
        return Exit(swModificationTradeDate=transactionDate.isoformat() if transactionDate else '',
                    swModificationEffectiveDate=effectiveDate.isoformat(),
                    swExitReason=exitReason)

    def _getCancellationXml(self, transactionDate, effectiveDate):
        return cancellation(MakeCancellationFee(10000000, 'GBP', '2009-10-16', 'GBLO', conv='FOLLOWING'),
                            swModificationTradeDate=transactionDate.isoformat(),
                            swModificationEffectiveDate=effectiveDate.isoformat())

    def _getCancellationNoFeeXml(self, transactionDate, effectiveDate):
        return cancellation(swModificationTradeDate=transactionDate.isoformat(),
                            swModificationEffectiveDate=effectiveDate.isoformat())

    def _verifySWML(self, dvh, effectiveDate, exitReason):
        swml = Parse(self.sender.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, dvh))
        self.assertEqual(GetValue(swml, 'swTradeStatus'), 'Exit')
        self.assertEqual(GetValue(swml, 'swExitReason'), exitReason)
        self.assertEqual(GetValue(swml, 'swModificationEffectiveDate'), effectiveDate.isoformat())

    def _verifySWMLCancellation(self, dvh, transactionDate, effectiveDate):
        swml = Parse(self.sender.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, dvh))
        self.assertEqual(GetValue(swml, 'swTradeStatus'), 'Cancelled')
        self.assertEqual(GetValue(swml, 'swModificationEffectiveDate'), effectiveDate.isoformat())
        self.assertEqual(GetValue(swml, 'swModificationTradeDate'), transactionDate.isoformat())

    def testHappyPath(self):
        """ Exit the deal with the newly added SW_SubmitPostTradeEvent function. """
        deal = CompleteDirectDeal(self.sender, self.receiver, path)
        transactionDate = today
        effectiveDate = transactionDate # exits can only be on today
        exitReason = "Happy Path"
        exitXml = self._getExitXml(transactionDate, effectiveDate, exitReason)
        deal = CompletePostTradeEvent(self.sender, self.receiver, deal['sender'], exitXml, submitOnly=True)
        self._verifySWML(deal['sender'], effectiveDate, exitReason)

    def testBadXmlContent(self):
        """ Exit the deal with the newly added SW_SubmitPostTradeEvent function.
            The 6.4 implementation only allows today date. The Transaction Date attribute will be added on 7.0. """
        deal = CompleteDirectDeal(self.sender, self.receiver, path)
        transactionDate = "" # date left empty
        effectiveDate = today
        exitReason = "Invalid Date Format"
        exitXml = self._getExitXml(transactionDate, effectiveDate, exitReason)
        with AssertAPIError(swig_pyapi.SWERR_InvalidXML):
            CompletePostTradeEvent(self.sender, self.receiver, deal['sender'], exitXml, submitOnly=True)

    def testSubmitExitEx(self):
        """ Exit the deal with SW_SubmitExitEx. This function has been superseded by SW_SubmitPostTradeEvent
            Some clients use it so we can't delete this function.
            It's also the first unit test ever done on Exit Deal... """
        deal = CompleteDirectDeal(self.sender, self.receiver, path)
        exitReason = "deprecated SubmitEx"
        timestamp = int(time.time())
        effectiveDate = date.fromtimestamp(timestamp)
        dvh = self.sender.SubmitExitEx(deal['sender'], exitReason, PrivateData(), self.receiver, "", timestamp)
        self._verifySWML(dvh, effectiveDate, exitReason)

    def testSubmitExit(self):
        """ Exit the deal with SW_SubmitExit. This function was superseded by SW_SubmitSubmitEx.
            No date supplied. Some clients use it so we can't delete this function. """
        deal = CompleteDirectDeal(self.sender, self.receiver, path)
        exitReason = "deprecated SubmitExit"
        dvh = self.sender.SubmitExit(deal['sender'], exitReason, PrivateData(), self.receiver, "")
        self._verifySWML(dvh, today, exitReason) # effective date always defaults to today

    def testValidateXml(self):
        """ Check that we can validate an Exit XML with SW_ValidateXML """
        exitReason = "Test Exit"
        exitXml = self._getExitXml(today, tomorrow, exitReason)
        self.sender.ValidateXML(exitXml)

    def testHappyPathCancellation(self):
        """ Cancel the deal with the newly added SW_SubmitPostTradeEvent function. """
        deal = CompleteDirectDeal(self.sender, self.receiver, path)
        transactionDate = tomorrow
        effectiveDate = dayAfterTomorrow
        cancellationXml = self._getCancellationXml(transactionDate, effectiveDate)
        deal = CompletePostTradeEvent(self.sender, self.receiver, deal['sender'], cancellationXml)
        self._verifySWMLCancellation(deal['sender'], transactionDate, effectiveDate)

    def testHappyPathCancellationNoFee(self):
        """ Cancel the deal with the newly added SW_SubmitPostTradeEvent function. """
        deal = CompleteDirectDeal(self.sender, self.receiver, path)
        transactionDate = tomorrow
        effectiveDate = dayAfterTomorrow
        cancellationNoFeeXml = self._getCancellationNoFeeXml(transactionDate, effectiveDate)
        deal = CompletePostTradeEvent(self.sender, self.receiver, deal['sender'], cancellationNoFeeXml, submitOnly=True)
        self._verifySWMLCancellation(deal['sender'], transactionDate, effectiveDate)

    def testValidateCancellationXml(self):
        """ Check that we can validate a Cancellation XML with SW_ValidateXML """
        cancellationXml = self._getCancellationXml(today, tomorrow)
        self.sender.ValidateXML(cancellationXml)

    def testValidateCancellationNoFeeXml(self):
        """ Check that we can validate a Cancellation XML with no fee component with SW_ValidateXML """
        cancellationNoFeeXml = self._getCancellationNoFeeXml(today, tomorrow)
        self.sender.ValidateXML(cancellationNoFeeXml)

if __name__ == "__main__":
    PyAPITestProgram()
