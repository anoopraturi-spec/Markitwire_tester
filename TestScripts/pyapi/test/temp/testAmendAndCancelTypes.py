#An initial placeholder for post trade actions: Amendment and Cancellation

from pyapi.util import *
from datetime import date, timedelta
import calendar

from pyapi.swxml import ReaddressDirectDeal, GetValue, Print
from pyapi.deal import CompleteDirectDeal, CompleteAmendment, CompleteCancellation, CompletePostTradeEvent

deal = 'sample_trades/valid/swdml/4.2/SingleCurrencyInterestRateSwap/o_USD_VANILLA_REC.xml.swdml.xml'
extendedDetails = '//fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/'

class TestAmendAndCancelTypes(PyAPITestCase):

    users = {'sender':   'SWDWS042bankAdapi1',
             'receiver': 'SWDWS042bankBdapi1'}
    
    def _getCancellationXmlNoFee(self):
        return """<cancellation xmlns="http://www.fpml.org/2005/FpML-4-2" xmlns:dsig="http://www.w3.org/2000/09/xmldsig#" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:schemaLocation=" http://www.fpml.org/2005/FpML-4-2 Cancellation.xsd">
                      <swCancellationType>BookedInError</swCancellationType>
                      <swModificationTradeDate>2012-01-24</swModificationTradeDate>
                      <swModificationEffectiveDate>2012-01-24</swModificationEffectiveDate>
                  </cancellation>"""
    
    def _completeDirectDeal(self):
        """ Run a direct deal to completion """
        swdml = ReaddressDirectDeal(self.readSrcFile(deal), self.sender, self.receiver)
        return swdml, CompleteDirectDeal(self.sender, self.receiver, swdml)[0]['sender']

    def _assertCancellationReasonFinal(self, swml, swdml, dvh):
        # Once cancelled as "BookedInError", the cancellation type cannot be overridden
        self.assertEqual(GetValue(swml, extendedDetails + 'fpml:swCancellationType'), "BookedInError")
        with AssertAPIError(swig_pyapi.SWERR_InvalidDeal):
            values = { extendedDetails + 'fpml:swCancellationType': 'Cancellation' }
            CompletePostTradeEvent(self.sender, self.receiver, dvh, swdml, override=values)

    def testAmendment(self):
        """ Submit an ErrorCorrection bilateral amendment to receiver and modify notional """
        values = { '//fpml:swapStream[1]//fpml:notionalStepSchedule/fpml:initialValue': 13000001,
                   '//fpml:swapStream[2]//fpml:notionalStepSchedule/fpml:initialValue': 13000001,
                   extendedDetails + 'fpml:swAmendmentType': 'ErrorCorrection' }

        swdml, dvh = self._completeDirectDeal()
        dvh = CompleteAmendment(self.sender, self.receiver, dvh, swdml, override=values)[0]['sender']
        swml = self.sender.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, dvh)
        self.assertEqual(GetValue(swml, extendedDetails + 'fpml:swAmendmentType'), "ErrorCorrection")

    def testCancel(self):
        """ Submit a simple Cancellation """
        swdml, dvh = self._completeDirectDeal()
        dvh = CompleteCancellation(self.sender, self.receiver, dvh, '')[0]['sender']
        swml = self.sender.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, dvh)
        self.assertEqual(swml.find("swCancellationType"), -1)

        # Use cancellationXml for Cancellation (no fee in this case, although it should work the same way with one or two fees)
        # Note: MEDMTD dates are mandatory, but for this case they should really be optional, as they are system
        # calculated and in most cases not overridable. To work around this, we just ignore what the user passes...
        cancellationXml = self._getCancellationXmlNoFee()
        swdml, dvh = self._completeDirectDeal()
        dvh = CompleteCancellation(self.sender, self.receiver, dvh, cancellationXml)[0]['sender']
        swml = self.sender.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, dvh)
        self._assertCancellationReasonFinal(swml, swdml, dvh)

    def testCancelViaPostTradeEvent(self):
        """ Submit cancellation via SubmitPostTradeEvent() """
        # Submit Cancellation Xml via PostTradeEvent
        cancellationXml = self._getCancellationXmlNoFee()
        swdml, dvh = self._completeDirectDeal()
        dvh = CompletePostTradeEvent(self.sender, self.receiver, dvh, cancellationXml)[0]['sender']
        swml = self.sender.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, dvh)
        self._assertCancellationReasonFinal(swml, swdml, dvh)

        # Can't submit a PostTradeEvent with CancellationType = 'Cancellation'
        swdml, dvh = self._completeDirectDeal()
        with AssertAPIError(swig_pyapi.SWERR_InvalidDeal):
            values = { extendedDetails + 'fpml:swCancellationType': 'Cancellation' }
            CompletePostTradeEvent(self.sender, self.receiver, dvh, swdml, override=values)
  
        # Submit now "BookedInError" cancellation swdml
        # Since the cancellation xml schema and spec were not available, only way was to
        dvh = CompleteCancellation(self.sender, self.receiver, dvh, '')[0]['sender']
        # Then override the type
        values = { extendedDetails + 'fpml:swCancellationType': 'BookedInError' }
        dvh = CompletePostTradeEvent(self.sender, self.receiver, dvh, swdml, override=values)[0]['sender']
        swml = self.sender.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, dvh)
        self._assertCancellationReasonFinal(swml, swdml, dvh)

if __name__ == "__main__":
    main_test()
