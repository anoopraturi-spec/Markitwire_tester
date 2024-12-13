#An initial placeholder for post trade actions: Amendment and Cancellation

from pyapi.util import *

from pyapi.swxml import GetValue, HasNode
from pyapi.deal import CompleteDirectDeal, CompleteAmendment, CompleteCancellation, CompletePostTradeEvent

path = '{{sample_trades/valid/swdml/4.2/SingleCurrencyInterestRateSwap/o_USD_VANILLA_REC.xml.swdml.xml}}'
extendedDetails = '//swml:swStructuredTradeDetails/swml:swExtendedTradeDetails/'

class TestAmendAndCancelTypes(PyAPITestCase):

    users = {'sender':   'ONBBankAUser',
             'receiver': 'ONBBankBUser'}

    def _getCancellationXmlNoFee(self):
        return """<cancellation xmlns="http://www.fpml.org/2005/FpML-4-2" xmlns:dsig="http://www.w3.org/2000/09/xmldsig#" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:schemaLocation=" http://www.fpml.org/2005/FpML-4-2 Cancellation.xsd">
                      <swCancellationType>BookedInError</swCancellationType>
                      <swModificationTradeDate>2012-01-24</swModificationTradeDate>
                      <swModificationEffectiveDate>2012-01-24</swModificationEffectiveDate>
                  </cancellation>"""

    def _assertCancellationReasonFinal(self, deal):
        # Once cancelled as "BookedInError", the cancellation type cannot be overridden
        swml = self.sender.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
        self.assertEqual(GetValue(swml, extendedDetails + 'swml:swCancellationType'), "BookedInError")
        with AssertAPIError(swig_pyapi.SWERR_InvalidDeal,
                            specifics="element, if present, can only contain the value 'BookedInError'"):
            values = { extendedDetails + 'swml:swCancellationType': 'Cancellation' }
            CompletePostTradeEvent(self.sender, self.receiver, deal['sender'], path, override=values)

    def testAmendment(self):
        """ Submit an ErrorCorrection bilateral amendment to receiver and modify notional """
        values = { '//fpml:swapStream[1]//fpml:notionalStepSchedule/fpml:initialValue': 13000001,
                   '//fpml:swapStream[2]//fpml:notionalStepSchedule/fpml:initialValue': 13000001,
                   extendedDetails + 'swml:swAmendmentType': 'ErrorCorrection' }

        deal = CompleteDirectDeal(self.sender, self.receiver, path)
        deal = CompleteAmendment(self.sender, self.receiver, deal['sender'], path, override=values)
        swml = self.sender.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
        self.assertEqual(GetValue(swml, extendedDetails + 'swml:swAmendmentType'), "ErrorCorrection")

    def testCancel(self):
        """ Submit a simple Cancellation """
        deal = CompleteDirectDeal(self.sender, self.receiver, path)
        deal = CompleteCancellation(self.sender, self.receiver, deal['sender'], '')
        swml = self.sender.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
        self.assertFalse(HasNode(swml, "swCancellationType"))

        # Use cancellationXml for Cancellation (no fee in this case, although it should work the same way with one or two fees)
        # Note: MEDMTD dates are mandatory, but for this case they should really be optional, as they are system
        # calculated and in most cases not overridable. To work around this, we just ignore what the user passes...
        cancellationXml = self._getCancellationXmlNoFee()
        deal = CompleteDirectDeal(self.sender, self.receiver, path)
        deal = CompleteCancellation(self.sender, self.receiver, deal['sender'], cancellationXml)
        self._assertCancellationReasonFinal(deal)

    def testCancelViaPostTradeEvent(self):
        """ Submit cancellation via SubmitPostTradeEvent() """
        # Submit Cancellation Xml via PostTradeEvent
        cancellationXml = self._getCancellationXmlNoFee()
        deal = CompleteDirectDeal(self.sender, self.receiver, path)
        deal = CompletePostTradeEvent(self.sender, self.receiver, deal['sender'], cancellationXml)
        self._assertCancellationReasonFinal(deal)

        # Can't submit a PostTradeEvent with CancellationType = 'Cancellation'
        deal = CompleteDirectDeal(self.sender, self.receiver, path)
        with AssertAPIError(swig_pyapi.SWERR_InvalidDeal):
            values = { extendedDetails + 'swml:swCancellationType': 'Cancellation' }
            CompletePostTradeEvent(self.sender, self.receiver, deal['sender'], path, override=values)

        # Submit now "BookedInError" cancellation swdml
        # Since the cancellation xml schema and spec were not available, only way was to
        deal = CompleteCancellation(self.sender, self.receiver, deal['sender'], '')
        # Then override the type
        values = { extendedDetails + 'swml:swCancellationType': 'BookedInError' }
        deal = CompletePostTradeEvent(self.sender, self.receiver, deal['sender'], path, override=values)
        self._assertCancellationReasonFinal(deal)

if __name__ == "__main__":
    PyAPITestProgram()
