"""API test script for Bug 35942"""

from pyapi.util import *
from swig_pyapi import *
from pyapi.swxml import ReaddressDirectDeal, MakeAllocationTradeXml, GetValue, SetValue
from pyapi.deal import CompleteDirectDeal, CompleteSubmittedDeal, CompleteAmendment

path = '{{sample_trades/valid/swdml/4.2/SingleCurrencyInterestRateSwap/o_IRS_EUR_2000_ISDA.xml.swdml.xml}}'

# MWDEV-21532 - Wrong error if deal pulled, LE changed to single sided and affirmed
class TestBug35942(PyAPITestCase):

    users = {'sender': 'bug35942 A',
             'receiver': 'bug35942 B'}

    def testBug35942SingleSidedAffirm(self):
        deal = CompleteDirectDeal(self.sender, self.receiver, path, submitOnly=True)
        deal['sender'] = self.sender.DealPull(deal['sender'])

        # Change LE after submission and it should fail at affirm.
        def affirmWithSwdml(who, dvh, swdml):
            self.receiver._bic = self.community_prefix + 'BKLEB1_SSP'
            return ReaddressDirectDeal(swdml, self.sender, self.receiver)

        # The system (currently) doesn't support direct trades to a single sided LE
        # within a double sided participant.
        with AssertAPIError(swig_pyapi.SWERR_InvalidLegalEntity,
                            specifics="Attempt to affirm this trade to a single-sided LE"):
            CompleteSubmittedDeal(self.sender, self.receiver, deal['sender'], affirmWithSwdml=affirmWithSwdml)


    def testBug35942SingleSidedSubmission(self):
        # With this flag it should fail at submission.
        override = {'swManualConfirmationRequired': 'true'}
        self.receiver._bic = self.community_prefix + 'BKLEB1_SSP'
        with AssertAPIError(swig_pyapi.SWERR_InvalidLegalEntity,
                            specifics="Attempt to affirm this trade to a single-sided LE"):
            CompleteDirectDeal(self.sender, self.receiver, path, override=override, submitOnly=True)


    def testBug35942Allocations(self):
        # You can allocate to a mixture of single and double sided LEs,
        # This means the above restriction makes no logical sense, because, to work around it, you can simply
        # allocate a trade 1 way... ho hum.
        allocations = [{}, {'receiverLE' : self.community_prefix + 'BKLEB1_SSP'}]
        override = lambda swdml: MakeAllocationTradeXml(swdml, allocations)
        deal = CompleteDirectDeal(self.sender, self.receiver, path, override=override)

        criteria = {'productType': 'IRS', 'contractState': 'New-Allocation', 'newStateStr': 'Released', 'swAllocatedParentTradeId': deal['dealId']}
        senderSubtrades = [self.sender.waitFor(criteria)['dvh'] for i in allocations]
        receiverSubtrades = [self.receiver.waitFor(criteria)['dvh'] for i in allocations]

        # But you can't now amend the SS LE sub-trade trades
        for dvh in senderSubtrades:
            swdml = self.sender.DealGetSWDML(SWML_RECOMMENDED, dvh)
            bic = GetValue(swdml, "//fpml:trade/fpml:party[@id='partyA']/partyId")
            with AssertAPIErrorIf(bic == "ONBBKLEB1_SSP", SWERR_InvalidLegalEntity,
                                  specifics="Attempt to affirm this trade to a single-sided LE"):
                deal = CompleteAmendment(self.sender, self.receiver, dvh, swdml, submitOnly=True)
                self.assertTrue(bic.endswith('B1'))
                # Widthraw it so its not in the way of the next loop
                self.sender.DealWithdraw(deal['sender'])

        # Unless you are the owner of the single sided LE
        for dvh in receiverSubtrades:
            swdml = self.receiver.DealGetSWDML(SWML_RECOMMENDED, dvh)
            CompleteAmendment(self.receiver, self.sender, dvh, swdml)

if __name__ == "__main__":
    PyAPITestProgram()
