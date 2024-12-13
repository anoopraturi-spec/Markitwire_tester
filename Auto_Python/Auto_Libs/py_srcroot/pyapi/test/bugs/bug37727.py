from pyapi.util import *
from pyapi.deal import *

class TestBug37727(PyAPITestCase):

    community_id = 72
    users_config = {
        'no_markitwire_platform': True,
        'interop_perms': [('EUA', 'BKA')],
        'interop_users': ['receiver'],
        'eu_block': True
    }
    users = {'sender':  'bankAdapi1', # ONBBankF
             'receiver': 'enduserAeut1'} # ONBInteropEnduser


    def testCantSubmitToInterop(self):
        """Bank F user, with no PrimaryPlatform set, should fail to submit a trade to an InteropEndUser user"""
        path = '{{sample_trades/valid/swdml/4.2/SingleCurrencyInterestRateSwap/o_CAD_ADDLPAY_PAY.xml.swdml.xml}}'
        with AssertAPIError(swig_pyapi.SWERR_NotEligibleForInterop):
            CompleteDirectDeal(self.sender, self.receiver, path)

if __name__ == "__main__":
    PyAPITestProgram()
