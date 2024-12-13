from uuid import uuid4
from pyapi.util import PyAPITestProgram, PyAPITestCase, AssertAPIErrorIf, swig_pyapi
from pyapi.deal import CompleteBrokeredDeal
from test_common import make_test_cases, gen_curried_tests

class TestMWDEV40045(PyAPITestCase):

    """API test script for MWDEV-40045, validation stylesheet rejection of UTI namespace.

    Test this by passing in an example trade that has a UTI namespace.
    """

    community_id = 146

    path = '{{sample_trades/valid/swbml/4.2/SingleCurrencyInterestRateSwap/mwdev40045_IRS_JPY_PAY_SWBML_42.xml.swbml.xml}}'

    users = {'broker': 'brokerAbr1',
             'sender': 'bankAdapi1',
             'receiver': 'bankBdapi1'}

    @gen_curried_tests(validUTI=(True, False))
    def testMWDEV40045(self, validUTI):

        # generate new UTI
        if validUTI == True :
            newUTI = self.generateValidUTI()
        else:
            newUTI = self.generateValidUTI() + 'X' * 40 # this will result in a UTI of length > 40 chars, ie an *invalid* UTI

        xpath = '//swml:swbTradeEventReportingDetails/swml:swbReportingRegimeInformation[swml:swbJurisdiction="ESMA"]/descendant::swml:swbTradeId'
        override = {xpath: newUTI}
        with AssertAPIErrorIf(not validUTI, swig_pyapi.SWERR_InvalidDeal, specifics='UTI must not be longer than 40 characters'):
            CompleteBrokeredDeal(self.broker, self.sender, self.receiver, self.path, override=override);

    def generateValidUTI(self):
        return uuid4().hex.upper()

if __name__ == "__main__":
    PyAPITestProgram()
