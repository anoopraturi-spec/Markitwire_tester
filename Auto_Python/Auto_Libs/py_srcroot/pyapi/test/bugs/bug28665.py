"""API test script for Bug 28665"""

from pyapi.util import *
from pyapi.deal import CompleteDirectDeal, CompleteNovationDeal
from pyapi.swxml import HasNode, GetValue
from pyapi.mwxml.mwSinkUpdate import *

class TestBug28665(PyAPITestCase):
    """"Ensure check-for-clearing operates on the correct deal"""

    community_id = 36
    users_config = {
        'permissions': ['Clear'],
        'additional_users': ['clearinghouseAch1']
    }
    users = {'outgoing': 'bankAdapi1',
             'remaining': 'bankBdapi1',
             'incoming': 'bankCds1',
             'dealsink': 'bankBds1'}


    path = '{{sample_trades/valid/swdml/4.2/SingleCurrencyInterestRateSwap/o_IRS_EUR_2000_ISDA.xml.swdml.xml}}'

    def assertSendForClearing(self, dealId, sideA, sideB, dvhA, dvhB):
        # Make sure we haven't already got 'send for clearing' set
        for session, dvh in [(sideA, dvhA), (sideB, dvhB)]:
            swml = session.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, dvh)
            self.assertFalse(HasNode(swml, 'swSendForClearing'))

        # Get the private version numbers
        pvA = sideA.DealGetIDVersionsAndSide(dvhA)[2]
        pvB = sideB.DealGetIDVersionsAndSide(dvhB)[2]

        # Send the deal for clearing, parties and dealsink get notified
        updateXml = SinkUpdate(swPrivateData(swSendForClearing=True, swAdditionalField={'sequence': 5, 'text': 'extra data'}))
        dvhA = sideA.DealUpdate(dvhA, updateXml)
        self.assertEqual(dvhA, sideA.waitFor({'dealId': dealId, 'privateVer': pvA + 1})['dvh'])
        dvhB = sideB.DealUpdate(dvhB, updateXml)
        self.assertEqual(dvhB, sideB.waitFor({'dealId': dealId, 'privateVer': pvB + 1})['dvh'])
        self.dealsink.waitFor({'dealId': dealId, 'privateVer': pvB + 1})

        # Get the deal xml and check that 'send for clearing' has been updated
        for session, dvh in [(sideA, dvhA),(sideB, dvhB)]:
            swml = session.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, dvh)
            self.assertEqual(GetValue(swml, 'swSendForClearing').lower(), 'true')


    def testBug28665Direct(self):
        """Test check-for-clearing on a direct deal"""
        deal = CompleteDirectDeal(self.outgoing, self.remaining, self.path)
        # Update the deal. This should succeed.
        self.assertSendForClearing(deal['dealId'], self.outgoing, self.remaining, deal['sender'], deal['receiver'])

    def testBug28665Novated(self):
        """Test check-for-clearing on a novated deal"""
        deal = CompleteDirectDeal(self.outgoing, self.remaining, self.path)
        novationData = CompleteNovationDeal(self.outgoing, self.incoming, self.remaining, (deal['sender'], self.path))

        # Update the old deal. This should fail - novated trades cannot be sent for clearing.
        oldDeal = novationData['olddeal']
        with AssertAPIError(swig_pyapi.SWERR_DealNotEligibleToClear):
            self.assertSendForClearing(oldDeal['dealId'], self.outgoing, self.remaining, oldDeal['outgoing'], oldDeal['remaining'])

        with AssertAPIError(swig_pyapi.SWERR_DealNotEligibleToClear):
            self.assertSendForClearing(oldDeal['dealId'], self.remaining, self.outgoing, oldDeal['remaining'], oldDeal['outgoing'])

        # Update the new deal. This should succeed.
        newDeal = novationData['newdeal']
        self.assertSendForClearing(newDeal['dealId'], self.incoming, self.remaining, newDeal['incoming'], newDeal['remaining'])

if __name__ == "__main__":
    PyAPITestProgram()
