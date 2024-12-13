""" API test script for Bug 30644 """

from pyapi.util import *
from pyapi.swxml import MakeAllocationTradeXml
from pyapi.deal import CompleteDirectDeal, CompleteNovationDeal

class TestBug30644(PyAPITestCase):

    community_id = 45
    users_config = {
        'interop_perms': [('EUA', 'BKA'), ('EUA', 'BKB')],
        'interop_users': ['IEU_allocOnly', 'IEU_novOnly', 'IEU_novAndAlloc'],
        'permissions': ['AddressBook.ExternallyVisible'],
        'users_permissions': {'sender': ['ReceiveAllocation', 'Trade.Allocate', 'Trade.Novate'],
                              'incoming': ['Trade.Novate']},
        'users_permissions_roles': {
            'IEU_allocOnly': ['InteropAllocationsSysRole'],
            'IEU_novOnly': ['InteropNovationsSysRole'],
            'IEU_novAndAlloc': ['InteropNovationsSysRole', 'InteropAllocationsSysRole'],
        },
        'revoke_users_roles': {
            'IEU_allocOnly': ['ROBOTEUTraderBaseSysRole'],
            'IEU_novOnly': ['ROBOTEUTraderBaseSysRole'],
            'IEU_novAndAlloc': ['ROBOTEUTraderBaseSysRole'],
        },
        'eu_block': True
    }
    users = {'sender': 'bankAdapi1', # ONBBankA
             'incoming': 'bankBdapi1', # ONBBankB
             'IEU_allocOnly': 'enduserAeut1', # ONBInteropEndUser
             'IEU_novOnly': 'enduserAeut2', # ONBInteropEndUser
             'IEU_novAndAlloc': 'enduserAeut3'} # ONBInteropEndUser

    path = '{{sample_trades/valid/swdml/3.0/SingleCurrencyInterestRateSwap/bug30644.xml.swdml.xml}}'

    def testBug30644_AffirmAllocPerm(self):
        # receiver does not have the InteropAllocationsSysRole (ie no Trade.AffirmAllocations permission)
        with AssertAPIError(swig_pyapi.SWERR_PermissionError, specifics='not permitted to affirm this trade in MarkitWire'):
            CompleteDirectDeal(self.sender, self.IEU_novOnly, self.path)

    def testBug36021(self):
        with AssertAPIError(swig_pyapi.SWERR_PermissionError, specifics='None of the addressed users have permission'):
            CompleteDirectDeal(self.sender, self.IEU_novOnly, self.path, allocations=[{},{}])

    def testBug30644_BLOCK(self):
        # Toggle swInteroperable as the Interopable calculation resolves to True when submitting to this LE
        self.IEU_allocOnly.bic = 'A1'
        values = {'swInteroperable': 'true'}
        with AssertAPIError(swig_pyapi.SWERR_PermissionError,
                            specifics='not permitted to affirm trades not booked against a BLOCK fund in MarkitWire'):
            CompleteDirectDeal(self.sender, self.IEU_allocOnly, self.path, override=values)
        del self.IEU_allocOnly.bic

    def testBug30644_HappyAlloc(self):
        CompleteDirectDeal(self.sender, self.IEU_allocOnly, self.path, allocations=[{},{}])

    def testBug30644_AffirmWithSplits(self):
        affirmFunc = lambda who, dvh, swdml: MakeAllocationTradeXml(swdml, [{}, {}])
        CompleteDirectDeal(self.sender, self.IEU_allocOnly, self.path, affirmWithSwdml=affirmFunc)

    def completeNovation(self, remainingParty):
        # take a deal to release - this also tests affirm of a trade with no splits...
        deal = CompleteDirectDeal(self.sender, remainingParty, self.path)
        CompleteNovationDeal(self.sender, self.incoming, remainingParty, (deal['sender'], ''))

    def testBug30644_AffirmNovationsPerm(self):
        # incoming does not have the InteropNovationsSysRole (ie no Trade.AffirmNovations permission)
        # check that receiver is not permitted to affirm the novation
        with AssertAPIError(swig_pyapi.SWERR_PermissionError, specifics='You do not have permission to novate trades'):
            self.completeNovation(self.IEU_allocOnly)

    def testBug30644_HappyAffirmNovation(self):
        self.completeNovation(self.IEU_novAndAlloc)

if __name__ == "__main__":
    PyAPITestProgram()

