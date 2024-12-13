"""API test script for SW_GetStaticData with category SW_SD_CATEGORY_MCA """

from pyapi.util import PyAPITestCase, PyAPITestProgram, AssertAPIError
from swig_pyapi import SW_SD_CATEGORY_MCA, SWERR_BadParameter
from pyapi.swxml import Parse, GetValue
from pyapi.mwxml.mwMCAMappings import *
from copy import deepcopy


class TestBug29147(PyAPITestCase):
    """SW_SD_CATEGORY_MCA test for GetStaticData"""

    users = {'receiverA': 'MWDEV29147A',
             'broker': 'MWDEV29147_broker'}

    validProducts = [
        'Equity Index Option',
        'Equity Share Option',
        'Equity Index Swap',
        'Equity Share Swap',
        'Universal Equity Index Option',
        'Universal Equity Share Option',
        'Equity Dispersion Variance Swap',
        'Equity Index Dividend Swap',
        'Equity Share Dividend Swap',
        'Equity Index Variance Swap',
        'Equity Share Variance Swap',
        'Equity Index Variance Option',
        'Equity Share Variance Option']

    valid_bics = ['ONBBKLEA1','ONBBKLEB1','N/A']

    def assertBadParameter(self, who, mappings):
        with AssertAPIError(SWERR_BadParameter):
            who.GetStaticData(SW_SD_CATEGORY_MCA, mappings)

    def testInvalidDataCategory(self):
        """Test that an invalid category with a valid parameter will throw an exception"""
        mappings = MCAMappings(self.valid_bics[0], self.valid_bics[1], self.valid_bics[2], 'Equity Index Option')
        for who in (self.receiverA, self.broker):
            with AssertAPIError(SWERR_BadParameter):
                who.GetStaticData('someCompletelyNonexistentCategory', mappings)

    def testInvalidBICs(self):
        """Test that invalid BIC values will throw a Bad Parameter Exception"""
        for pos in xrange(2):
            bics = deepcopy(self.valid_bics)
            for v in ('', '???'):
                bics[pos] = v
                mappings = MCAMappings(bics[0], bics[1], bics[2], 'Equity Index Option')
                self.assertBadParameter(self.receiverA, mappings)

    def testInvalidProducts(self):
        """Test that invalid Product values will throw a Bad Parameter Exception"""
        #Invalid Product specified for Dealer
        mappings = MCAMappings(self.valid_bics[0], self.valid_bics[1], self.valid_bics[2], 'Bad Product')
        self.assertBadParameter(self.receiverA, mappings)

        #Invalid Product specified for Broker
        mappings.Broker = 'ONBBRLEA1'
        self.assertBadParameter(self.broker, mappings)

    def testValidParameters(self):
        """Test that one <masterConfirmation> tag is returned. The presence of this tag proves an MCA is configured.
        I have configured only European Master 2007 ISDA on Admin for Equity Dispersion Variance Swap in Party A.
        We will verify that the returned MCA and its associated Product and Date are ISDA2007DispersionVarianceSwapEuropean,
        Equity Dispersion Variance Swap and 2007-06-05 respectively"""
        mappings = MCAMappings(self.valid_bics[0], self.valid_bics[1], self.valid_bics[2], 'Equity Dispersion Variance Swap')
        parsed = Parse(self.receiverA.GetStaticData(SW_SD_CATEGORY_MCA, mappings))
        for k, v in {'productType': 'Equity Dispersion Variance Swap',
                     'masterConfirmationType': 'ISDA2007DispersionVarianceSwapEuropean'}.items():
            path = '//masterConfirmationDetails/masterConfirmation/' + k
            self.assertEqual(GetValue(parsed, k), v)

        # Test the result is valid xml for all products
        dealer_mappings = MCAMappings(self.valid_bics[0], self.valid_bics[1], self.valid_bics[2], '')
        broker_mappings = MCAMappings(self.valid_bics[0], self.valid_bics[1], 'ONBBRLEA1', '')
        for product in self.validProducts:
            for who, mappings in ((self.receiverA, dealer_mappings), (self.broker, broker_mappings)):
                mappings.ProductType = product
                Parse(who.GetStaticData(SW_SD_CATEGORY_MCA, mappings))

    def testBrokerNoBICSpecified(self):
        """Test that a Bad Parameter exception is thrown when a Broker Invokes function without specifying a Broker BIC"""
        mappings = MCAMappings(self.valid_bics[0], self.valid_bics[1], self.valid_bics[2], 'Equity Index Option')
        self.assertBadParameter(self.broker, mappings)

    def testAtLeastOneBICIsFromCallerParticipant(self):
        """Dealers and End Users must supply at least one BIC from their own Participant. Otherwise an exception is thrown.
        ONBBKLEF1 is of participant ONBbankF while Party A is of Participant ONBbankA. Also the BIC supplied by a Broker
        must belong to the Participant of Broker"""
        mappings = MCAMappings('ONBBKLEF1', self.valid_bics[1], self.valid_bics[2], 'Equity Dispersion Variance Swap')
        self.assertBadParameter(self.receiverA, mappings)

        # The BIC supplied doesnt belong to the Broker Participant so
        # should throw an error. ONBBRLEB1 belongs to ONBbrokerB.
        mappings = MCAMappings(self.valid_bics[0], self.valid_bics[1], 'ONBBRLEB1', 'Equity Dispersion Variance Swap')
        self.assertBadParameter(self.broker, mappings)

    def testDealerWithBrokerBICSpecified(self):
        """Test that a Bad Parameter exception is thrown when a Dealer Invokes function and specifies a Broker BIC.
        Dealers are meant to specify a BIC of N/A in the <Broker> tag"""
        mappings = MCAMappings(self.valid_bics[0], self.valid_bics[1], 'ONBBRLEA1', 'Equity Index Option')
        self.assertBadParameter(self.receiverA, mappings)

if __name__ == "__main__":
    PyAPITestProgram()
