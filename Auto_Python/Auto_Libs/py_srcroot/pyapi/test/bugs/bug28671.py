"""API test script for Bug 28671"""

from pyapi.util import *
from pyapi.swxml import ReaddressDirectDeal, SetValues, PrivateData
from pyapi.deal import CompleteDirectDeal, CompleteNovationDeal, CompleteAmendment, CompleteCancellation
from pyapi.mwxml.mwcancellationFee import MakeCancellationFee
import swig_pyapi

# MWDEV-17816 - Write pyapi tests for bug 27108 =>
# MWDEV-17214 - Unable to Submit Deals to GSAM_BLOCK LE from Dealer API
class TestBug28671(PyAPITestCase):
    users = {'sender': 'bug28671 A',
             'receiver': 'bug28671 B',
             'receiverSS': 'bug28671 B SS',
             'receiverSSBlock': 'bug28671 B SS Block' }

    path = '{{sample_trades/valid/swdml/4.2/SingleCurrencyInterestRateSwap/o_IRS_EUR_2000_ISDA.xml.swdml.xml}}'

    def setUpComplete(self):
        # These users are SS in a double sided participant, and thus not detected by pyapi as SS
        self.receiverSS.singleSided = self.receiverSSBlock.singleSided = True
        self.receiverSSBlock._bic = 'ONBLEB1_BLOCK_SSP'

    def _completeDealToSingleSidedUser(self):
        """ Utility function to take a deal through to completion with a single sided user. """
        values = { '//swml:swManualConfirmationRequired': 'true' }
        return CompleteDirectDeal(self.sender, self.receiverSSBlock, self.path, override=values)

    def testSumbissionToSingleSidedBLOCKUserInADoubleSidedParticipant(self):
        """ Test that we can submit the short form trade which originally highlighted this issue in bug 26997,
            sending from a double sided participant to a singles sided user at a double sided participant. """
        sf = self.readSrcFile('sample_trades/valid/sf_swdml/4.2/Irs/sfBug26997.xml.swdml.xml')
        swdml = self.sender.GetLongFromShortSWDMLEx(sf, self.receiverSSBlock, swig_pyapi.SWML_RECOMMENDED)
        CompleteDirectDeal(self.sender, self.receiverSSBlock, swdml)

    def testSumbissionToSingleSidedUserInADoubleSidedParticipant(self):
        """ Test submitting a deal to a single sided user in a double sided participant. """
        CompleteDirectDeal(self.sender, self.receiverSS, self.path, submitOnly=True)

    def testDraftingToSingleSidedUserThenSendingToDoubleSidedUser(self):
        """ Test creating a draft to a single sided user then amending the trade to send it to a double sided user and submitting."""
        deal = CompleteDirectDeal(self.sender, self.receiverSS, self.path, isDraft = True)
        swdml = self.sender.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
        swdml = ReaddressDirectDeal(swdml, self.sender, self.receiver)
        dvh = self.sender.DealAmendDraft(deal['sender'], swdml, PrivateData(), self.receiver, '')
        self.sender.DealAffirm(dvh, swdml, PrivateData(), '')

    def testCompleteDealToSingleSidedUserThenBiAmendDealDetails(self):
        """ Complete a direct deal to a single sided user then bi-amend the deal details. """
        deal = self._completeDealToSingleSidedUser()
        swdml = self.sender.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
        swdml = SetValues(swdml, '//fpml:notionalSchedule//fpml:initialValue', "200000000.0")
        CompleteAmendment(self.sender, self.receiverSSBlock, deal['sender'], swdml)

    def testCompleteDealToSingleSidedUserThenCancel(self):
        """ Completes a direct deal between a double sided user and a single sided user, then the double sided user
            cancels the deal and and releases the deal once the single sided user automatically acknowledges the cancel. """
        deal = self._completeDealToSingleSidedUser()
        cancellationXml = MakeCancellationFee('10000', 'EUR', '2009-06-09', 'EUTA')
        CompleteCancellation(self.sender, self.receiverSSBlock, deal['sender'], cancellationXml)

    def testCompleteDealToSingleSidedUserThenNovateDoubleSidedUser(self):
        """ Complete a direct deal to a single sided user then have the double sided user step out as the outgoing user.  A new double sided
            user steps into the deal as the incoming and the single sided user is the remaining party throughout the deal. """
        deal = self._completeDealToSingleSidedUser()
        CompleteNovationDeal(self.sender, self.receiver, self.receiverSSBlock, (deal['sender'], ''))

    def testCompleteDealToDoubleSidedUserThenNovateToSingleSidedUser(self):
        """ Complete a direct deal between two double sided users then novated to bring in a single sided user as the
            incoming user to the deal. """
        deal = CompleteDirectDeal(self.sender, self.receiver, self.path)
        CompleteNovationDeal(self.receiver, self.receiverSSBlock, self.sender, (deal['receiver'], ''))

if __name__ == "__main__":
    PyAPITestProgram()
