"""API test script for Bug 29732"""

from swig_pyapi import *
from pyapi.util import *
from pyapi.swxml import *
from pyapi.mwxml.mwSinkUpdate import *
from pyapi.deal import CompleteDirectDeal, CompleteNovationDeal

# MWDEV-19851 - Change API call 'SW_DealCheckClearingEligibililty' to calculate and save all calculated eligibility flags/reasons (as a uni-amend)
class TestBug32606(PyAPITestCase):
    """Test SW_DealCheckClearingEligibililty() saves new versions appropriately"""

    community_id = 58
    users_config = {'permissions': ['Clear']}
    users = {'sender':   'bankAdapi1',
             'receiver': 'bankBdapi1'}

    def assertNoPDChange(self, dealId, dvh, dvh_post, pv, state, value):
        self.receiver.DealUpdate(dvh, SinkUpdate(swPrivateData(swAdditionalField={'sequence': 5, 'text': value})))
        dvh_post = self.receiver.waitFor({'dealId': dealId,
                                          'contractState': 'New',
                                          'newState': swig_pyapi.SWDS_DealUpdated,
                                          'newStateStr': state})['dvh']
        self.assertNotEqual(dvh, dvh_post)
        pv_post = self.receiver.DealGetIDVersionsAndSide(dvh_post)[2]
        self.assertEqual(pv_post, pv + 1)
        return dvh_post, pv_post


    def afterPickup(self, who, dvh, **kwargs):
        self.assertEqual(who, self.receiver)
        # Get the private version number
        dealId, _, pv, _ = who.DealGetIDVersionsAndSide(dvh)

        # Update the clearing flags and see that the deal version updates
        clearingResult = Parse(who.DealCheckEligibility(dvh, swig_pyapi.SWE_Clearing))
        dvh_post = who.waitFor({'dealId': dealId, 'contractState': 'New',
                                'newState': swig_pyapi.SWDS_DealUpdated,
                                'newStateStr': 'Pending'})['dvh']
        self.assertTrue(HasNode(clearingResult, "//ClearingResult/Result[@dvh='%s']" % dvh_post))
        self.assertNotEqual(dvh, dvh_post)

        pv_post = who.DealGetIDVersionsAndSide(dvh_post)[2]
        self.assertNotEqual(pv, pv_post)
        dvh = dvh_post
        pv = pv_post

        # Doing it again should have no effect and not create a new version.
        # Verify this by doing another private data update and ensuring there is
        # no intervening private version created.
        dvh, self.pre_affirm_pv = self.assertNoPDChange(dealId, dvh, dvh_post, pv, 'Pending', '1')
        return dvh

    def afterAffirm(self, who, dvh, swdml, **kwargs):
        self.assertEqual(who, self.receiver)
        # Get the private version number
        dealId, _, pv, _ = who.DealGetIDVersionsAndSide(dvh)
        self.assertEqual(pv, self.pre_affirm_pv + 1)

        dvh_post = who.waitFor({'dealId': dealId, 'contractState': 'New',
                                'newState': swig_pyapi.SWDS_DealUpdated,
                                'newStateStr': 'Done'})['dvh']
        self.assertEqual(dvh, dvh_post)
        pv_post = who.DealGetIDVersionsAndSide(dvh_post)[2]
        self.assertEqual(pv, pv_post)

        # Check again and hopefully no new version created (as flags should be correct at 'Done')
        dvh, pv = self.assertNoPDChange(dealId, dvh, dvh_post, pv, 'Done', '2')
        return dvh

    def testBug32606SavingVersions(self):
        """Test SW_DealCheckClearingEligibililty() saves new versions appropriately"""

        path = '{{sample_trades/valid/swdml/4.2/SingleCurrencyInterestRateSwap/o_GBP_VANILLA_PAY.xml.swdml.xml}}'
        CompleteDirectDeal(self.sender, self.receiver, path, afterPickup=self.afterPickup, afterAffirm=self.afterAffirm)

if __name__ == "__main__":
    PyAPITestProgram()
