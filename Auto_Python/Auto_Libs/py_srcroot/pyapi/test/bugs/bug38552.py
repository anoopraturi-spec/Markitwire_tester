"""Test PB must have 'NonDeliverable' permission to accept non-deliverable trades."""

from pyapi.util import *
from pyapi.deal import CompletePrimeBrokeredDeal


class TestBug38552(PyAPITestCase):
    """Test PB must have 'NonDeliverable' permission to accept non-deliverable trades."""

    community_id = 76
    users_config = {
        'users_permissions': {'eb': ['NonDeliverable'],
                              'eu': ['NonDeliverable']},
    }

    users = {'eb': 'bankAdapi1',
             'eu': 'enduserAeut1',
             'pb': 'bankBdapi1'}

    def testPBAcceptWithoutRelevantPermissionToAffirm(self):

        # Should raise when PB accepts deal he does not have permissions to affirm.
        with AssertAPIError(swig_pyapi.SWERR_PermissionError) as cm:
            path = '{{sample_trades/valid/swdml/3.0/SingleCurrencyInterestRateSwap/bug38552.xml.swdml.xml}}'
            CompletePrimeBrokeredDeal(self.eb, self.eu, self.pb, path)
        self.assertTrue('DealAccept' in cm.exception.fn_name)


if __name__ == "__main__":
    PyAPITestProgram()
