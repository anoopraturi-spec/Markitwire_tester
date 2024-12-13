""" Test the ability to set up 2 cancellation fees through SubmitPostTradeEvent for Cross Currency Basis Swaps. """

from pyapi.util import *
from pyapi.swxml import PrivateData
from pyapi.mwxml.mwcancellation import *
from pyapi.deal import CompleteDirectDeal

def GetOneFeeCancellationXml():
    return cancellation(MakeCancellationFee(10000000, 'USD', '2012-10-16', ['USNY'], 'FOLLOWING', 'Pay'))

def GetTwoFeeCancellationXml():
    xml = GetOneFeeCancellationXml()
    xml.cancellationFee2 = MakeCancellationFee(10000000, 'EUR', '2012-10-16', ['EUTA'], 'FOLLOWING', 'Pay')
    return xml

class TestBug31423(PyAPITestCase):

    community_id = 51
    users = {'sender': 'bankAdapi1', # ONBbankA
             'receiver': 'bankBdapi1'} # ONBbankB

    deals = {'{{sample_trades/valid/swdml/4.2/Cross_Currency_Basis_Swap/bug31423_deal.xml.swdml.xml}}',
             '{{sample_trades/valid/swdml/4.2/Cross_Currency_IRS/XCCY_IRS_EUR_VS_USD_VANILLA.xml.swdml.xml}}' }

    def _completeAndCancel(self, path, xml):
        deal = CompleteDirectDeal(self.sender, self.receiver, path)
        self.sender.SubmitPostTradeEvent(deal['sender'], xml, PrivateData(), self.receiver, "")

    def testCancellationFees(self):
        # Submit a cancellation to receiver with no cancellation fees
        for xml in (cancellation(), GetOneFeeCancellationXml(), GetTwoFeeCancellationXml()):
            for deal in self.deals:
                self._completeAndCancel(deal, xml)

    def testBareFeeAndEmptyCancellation(self):
        for fee in (GetOneFeeCancellationXml().cancellationFee, ''):
            for deal in self.deals:
                deal = CompleteDirectDeal(self.sender, self.receiver, deal)
                self.sender.SubmitCancellation(deal['sender'], fee, PrivateData(), self.receiver, "")

    def testOnly2ndFeeInCancellation(self):
        # Failure case added for bug 42886
        xml = GetTwoFeeCancellationXml()
        del xml.cancellationFee
        for deal in self.deals:
            self.assertAPIError(self._completeAndCancel, (deal, xml), swig_pyapi.SWERR_InvalidDeal)

if __name__ == "__main__":
    PyAPITestProgram()
