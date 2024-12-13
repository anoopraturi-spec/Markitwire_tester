""" Tests for amending to PB from a direct and brokered deal, with and without withdrawing the amendment """
from pyapi.util import *
from pyapi.deal import CompleteDirectDeal, CompleteBrokeredDeal, CompleteAmendToPrimeBrokered, CompletePrimeBrokeredDeal

class TestPB4Way(PyAPITestCase):

    community_id = 114
    users_config = {
        'num_banks_le': 2,
        'revoke_les': [('receiver', 'bklegalentityA2')]
    }
    users = { 'sender'    : 'bankAdapi1',
              'receiver'  : 'bankAdapi2',
              'incoming'  : 'enduserAeut1' }

    def testPB4Way(self):
        # Complete a deal to amend into a PB deal
        eb, pb, eu = self.sender, self.receiver, self.incoming
        path = '{{sample_trades/valid/swdml/4.2/SingleCurrencyInterestRateSwap/o_JPY_STUB_ELS.xml.swdml.xml}}'
        with AssertAPIError(swig_pyapi.SWERR_NoTradeEntityPerm):
            pb2eule = pb.legalEntities[1].bic
            CompletePrimeBrokeredDeal(eb, eu, pb, path, pb2eule=pb2eule, acceptAffirm=True)

if __name__ == "__main__":
    PyAPITestProgram()

