
from pyapi.util import *
from pyapi.deal import CompleteDirectDeal
from pyapi.swxml import MakeAllocationTradeXml, Parse, GetValue
from pyapi.mwxml.mwSinkUpdate import *

path = '{{sample_trades/valid/swdml/4.2/SingleCurrencyInterestRateSwap/o_USD_VANILLA_REC.xml.swdml.xml}}'

class TestBug41580(PyAPITestCase):

    community_id = 87
    users_config = {
        'interop_perms': [('EUA', 'BKA')],
        'interop_users': ['receiver', 'observer'],
        'permissions': ['UpdateInterOpId'],
        'eu_block': True
    }
    users = {'sender': 'bankAdapi1',
             'receiver': 'enduserAeut1',
             'observer': 'enduserAeut2'}

    def testInteropUniAmendNotifications(self):
        """Load a single trade, and uni-amend its interop ids and check notifications are as expected"""

        # Submit a new (unallocated) trade
        dvh = CompleteDirectDeal(self.sender, self.receiver, path)['receiver']
        self.receiverDoInteropUpdates(dvh)


    def testAllocatedInteropUniAmendNotifications(self):
        """Load and allocate a trade, and uni-amend the children's interop ids and check notifications are as expected"""
        NUM_ALLOCATIONS = 3

        # Submit a new allocated trade
        def override(swdml):
            swdml = MakeAllocationTradeXml(swdml,
                    [{'payerLE':self.community_prefix+'EUABLOCK', 'receiverLE':self.community_prefix+'BKLEA1'}
                     for i in xrange(NUM_ALLOCATIONS)])
            return swdml
        dealId = CompleteDirectDeal(self.sender, self.receiver, path, override=override)['dealId']
        # Wait for allocations and affirm them
        children = [self.receiver.waitFor({'productType': 'IRS', 'contractState': 'New-Allocation', 'newStateStr': 'Released', 'swAllocatedParentTradeId': dealId})['dvh'] for i in xrange(NUM_ALLOCATIONS)]

        for dvh in children:
            self.receiverDoInteropUpdates(dvh)


    def receiverDoInteropUpdates(self, dvh):
        """Uniamend interop ids and check notifications are as expected"""

        # Get receiver's initial private version
        id,major,private,side = self.receiver.DealGetIDVersionsAndSide(dvh)
        lastPrivateVersion = private

        # Do a few private updates
        value = 'foo' + str(int(dvh, 16) % 9999973)
        for modXML, path in ((SinkUpdate(swPrivateData(swPrivateTradeId=value)), "swPrivateTradeId"),
                             (SinkUpdate(swPrivateData(swInterOpTradeId=value)), "swInterOpTradeId"),
                             (SinkUpdate(swPrivateData(swOtherPartyInterOpTradeId=value)), "swOtherPartyInterOpTradeId")):
            dvh = self.receiver.DealUpdate(dvh, modXML)

            # Check that the private version has been updated
            id,major,private,side = self.receiver.DealGetIDVersionsAndSide(dvh)
            self.assertEqual(private, lastPrivateVersion+1)
            lastPrivateVersion = private

            # The dealsink observer on that side should see a deal-updated notification for that dvh
            self.observer.waitFor({'dvh': dvh, 'newState': swig_pyapi.SWDS_DealUpdated})

            # The observer should be able to see the updated values in the SWML
            swml = Parse(self.observer.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, dvh))
            self.assertEqual(private, int(GetValue(swml, 'swPrivateDataVersionId')))
            self.assertEqual(value, GetValue(swml, path))

if __name__ == "__main__":
    PyAPITestProgram()
