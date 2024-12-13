'''Bug 43605 - Add tests around GSAM allocations workflow, interop, and interop allocations
Interop: MW forwards a trade on to DSMatch. A trade is marked as interoperable if it meets the criteria

This bug covers tests for bug 37738, bug 43570
'''

from pyapi.util import PyAPITestCase, PyAPITestProgram
from pyapi.swxml import SetValue, PrivateData
import swig_pyapi


class TestBug43605(PyAPITestCase):

    users = {'dealer': 'bug43605_dealer',
             'eu': 'bug43605_interop_eu',
             'gsam_eu': 'bug43605_gsam_eu',
            }

    deal_path = ('sample_trades/valid/swdml/3.0/SingleCurrencyInterestRateSwap/bug43605_gsam.xml.swdml.xml',
                 'sample_trades/valid/swdml/3.0/SingleCurrencyInterestRateSwap/bug43605_interop_alloc_ssp.xml.swdml.xml',
                 'sample_trades/valid/swdml/3.0/SingleCurrencyInterestRateSwap/bug43605_interop_alloc.xml.swdml.xml',
                )

    def parseWithMCR(self, path):
        """Parse sample trade, adding manualConfirmationRequired=true"""
        return SetValue(self.parseSrcFile(path), 'swManualConfirmationRequired', 'true')

    def affirmSplit(self, dealId, eu, dealerNtfs):

        # Dealer sees the split as Pending
        splitId = self.dealer.waitFor({'swAllocatedParentTradeId': dealId,
                                       'productType': 'IRS',
                                       'contractState': 'New-Allocation',
                                       'newState': swig_pyapi.SWDS_PendingDirectDealWithMe,
                                       'newStateStr': 'Pending'})['dealId']
        self.assertEquals('Pending',
                          self.dealer.DealGetPrivateBookingState(splitId,
                                                                 swig_pyapi.SWS_LATESTVERSION,
                                                                 swig_pyapi.SWS_MYSIDE))

        # EU wait for split
        dvh = eu.waitFor({'dealId': splitId,
                          'contractState': 'New-Allocation',
                          'newStateStr': 'Pending'})['dvh']

        # EU pickup and affirm split trade
        dvh = eu.DealPickup(dvh, PrivateData())
        dvh = eu.DealAffirm(dvh, '', PrivateData(), '')
        dvh = eu.waitFor({'dealId': splitId,
                          'contractState': 'New-Allocation',
                          'newStateStr': 'Released'})['dvh']

        # Wait for any expected dealer-side notifications
        for state, stateStr in dealerNtfs:
            dvh = self.dealer.waitFor({'dealId': splitId,
                                       'contractState': 'New-Allocation',
                                       'newState': state,
                                       'newStateStr': stateStr})['dvh']

        # Should end up released
        self.assertEquals('Released',
                          self.dealer.DealGetPrivateBookingState(splitId,
                                                                 swig_pyapi.SWS_LATESTVERSION,
                                                                 swig_pyapi.SWS_MYSIDE))

        return splitId

    def testBug43605_GSAM_alloc(self):

        # Dealer submits a trade to GSAM's single sided LE
        dvh = self.dealer.SubmitNewDirectDeal(self.parseWithMCR(self.deal_path[0]),
                                              PrivateData(), self.gsam_eu, '')
        dealId = self.dealer.DealGetIDVersionsAndSide(dvh)[0]

        # The trade is automatically affirmed and released by server on behalf of GSAM

        # Dealer gets a notification and releases
        dvh = self.dealer.waitFor({'dealId': dealId,
                                   'contractState': 'New',
                                   'newStateStr': 'Done'})['dvh']
        self.dealer.DealRelease(dvh, PrivateData())

        # Allocated trades are generated and sent to end users

        # End users get notifications for allocated trades, pickup and affirm them manually
        # NOTE: For whatever reason, in teh GSAM flow the 'Done' comes through on the dealsink
        #       ONLY (SWDS_DealUpdated) and the first 'Released' notification is of the state
        #       SWDS_Terminated rather than SWDS_Released.  Who knows ... ?
        dealerNtfs = ( (swig_pyapi.SWDS_DealUpdated, 'Done'),
                       (swig_pyapi.SWDS_Terminated, 'Released'),
                       (swig_pyapi.SWDS_DealUpdated, 'Released') )

        for i in range(4):
            splitId = self.affirmSplit(dealId, self.gsam_eu, dealerNtfs)


    def testBug43605_interop_alloc_ssp(self):
        '''This test covers bug 37738 -
        Releasing 2-step allocations causes client crash on the dealer side'''

        # Dealer submits a deal to EU's single sided LE
        dvh = self.dealer.SubmitNewDirectDeal(self.parseWithMCR(self.deal_path[1]),
                                              PrivateData(), self.eu, '')
        dealId = self.dealer.DealGetIDVersionsAndSide(dvh)[0]

        # End user auto-affirms and auto-releases

        # Dealer gets a notification and releases
        dvh = self.dealer.waitFor({'dealId': dealId,
                                   'contractState': 'New',
                                   'newStateStr': 'Done'})['dvh']
        self.dealer.DealRelease(dvh, PrivateData())

        # The allocated trades are auto-generated and appear in EU's allocation folder
        # (as if they're forwarded to DSMatch)

        # End user picks up and affirms each allocated trade
        dealerNtfs = ( (swig_pyapi.SWDS_AffirmedDeal, 'Done'),
                       (swig_pyapi.SWDS_Released, 'Released'),
                       (swig_pyapi.SWDS_DealUpdated, 'Released') )

        for i in range(2):
            self.affirmSplit(dealId, self.eu, dealerNtfs)

        # No crashing should happen here


    def testBug43605_interop_alloc(self):
        '''This test covers bug 43570 - Interop TC client crash on the dealer side'''

        # Dealer submits a deal to EU
        dvh = self.dealer.SubmitNewDirectDeal(self.parseSrcFile(self.deal_path[2]),
                                              PrivateData(), self.eu, '')
        dealId = self.dealer.DealGetIDVersionsAndSide(dvh)[0]

        # End user picks up and affirms
        dvh_eu = self.eu.waitFor({'dealId': dealId,
                                  'contractState': 'New',
                                  'newStateStr': 'Pending'})['dvh']

        dvh_eu = self.eu.DealPickup(dvh_eu, PrivateData())
        self.eu.DealAffirm(dvh_eu, '', PrivateData(), '')

        # Dealer releases
        dvh = self.dealer.waitFor({'dealId': dealId,
                                   'contractState': 'New',
                                   'newStateStr': 'Done'})['dvh']
        self.dealer.DealRelease(dvh, PrivateData())

        # End user auto-releases
        # The allocated trades are auto-generated
        # End user sees allocated trades in its allocation folder (as if they're forwarded to DSMatch)
        # End users affirms splits (ie. on DSMatch)
        dealerNtfs = ( (swig_pyapi.SWDS_AffirmedDeal, 'Done'),
                       (swig_pyapi.SWDS_Released, 'Released'),
                       (swig_pyapi.SWDS_DealUpdated, 'Released') )

        for i in range(2):
            self.affirmSplit(dealId, self.eu, dealerNtfs)

        # No crashing should happen here



if __name__ == '__main__':
    PyAPITestProgram()

