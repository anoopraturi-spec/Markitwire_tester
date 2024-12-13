"""API test script for Bug 31302"""

from pyapi.util import *
from pyapi.deal import CompleteDirectDeal
from pyapi.mwxml.mwSinkUpdate import *

class TestBug31302(PyAPITestCase):
    """"Ensure that the servers maximum minor version check is enforced"""

    community_id = 50
    users = {'sender': 'bankAdapi1',
             'receiver': 'bankBdapi1'}

    def testBug31302(self):
        # Run a deal in to work on
        path = '{{sample_trades/valid/swdml/4.2/SingleCurrencyInterestRateSwap/o_IRS_EUR_2000_ISDA.xml.swdml.xml}}'
        deal = CompleteDirectDeal(self.sender, self.receiver, path)

        # Read the minor version limit from the server config file
        maxMinor = 200
        try:
            maxMinor = int(LoadConfigFile("tms_server.ini")['/pdp/serverentityfactory/basemaxminorversion'])
        except KeyError:
            pass

        maxMinor -= 6 # Account for existing minors in the direct deal

        # Create minors all the way up to the limit
        for i in range(maxMinor - 1):
            updXml = SinkUpdate(swPrivateData(swAdditionalField={'sequence':5, 'text':i}))
            deal['sender'] = self.sender.DealUpdate(deal['sender'], updXml)

        # Going over the limit results in SWERR_InternalError
        updateXml = SinkUpdate(swPrivateData(swAdditionalField={'sequence':5, 'text':0}))
        with AssertAPIError(swig_pyapi.SWERR_InternalError):
            self.sender.DealUpdate(deal['sender'], updateXml)

if __name__ == "__main__":
    PyAPITestProgram()
