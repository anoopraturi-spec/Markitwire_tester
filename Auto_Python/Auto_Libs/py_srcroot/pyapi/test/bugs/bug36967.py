""" API test script for Bug 30644 """

from pyapi.util import *
from pyapi.deal import CompleteDirectDeal

class TestBug36967(PyAPITestCase):

    community_id = 70
    users_config = {
        'interop_perms': [('EUA', 'BKA')],
        'interop_users': ['receiver'],
        'permissions': ['AddressBook.ExternallyVisible'],
        'revoke_users_roles': {'receiver': ['ROBOTEUTraderBaseSysRole']}
    }
    users = { 'sender':   'bankAdapi1',      # ONBBankA
              'receiver': 'enduserAeut1' }   # ONBInteropEndUser

    def testBug36967_TradeRejected(self):
        # Receiver does not have the InteropAllocationsSysRole (ie no Trade.AffirmAllocations permission)
        self.assertAPIError(CompleteDirectDeal, (self.sender, self.receiver, '{{sample_trades/valid/swdml/4.2/ZC_Inflation_Swap/bug36967.xml.swdml.xml}}'),
                            swig_pyapi.SWERR_InvalidDeal, ex_check=lambda ex: 'Manual Confirm: false does not match' in ex.specifics)

if __name__ == "__main__":
    PyAPITestProgram()
