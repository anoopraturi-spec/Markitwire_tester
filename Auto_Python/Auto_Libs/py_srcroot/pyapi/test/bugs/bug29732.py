"""API test script for Bug 29732"""

from swig_pyapi import *
from pyapi.util import *
from pyapi.swxml import PrivateData, GetValue, ImportFragmentBefore, GetNodes
from pyapi.deal import CompleteDirectDeal


alloc_xml = """
  <swAllocations>
    <swAllocation>
      <swStreamReference href="#fixedLeg"/>
      <payerPartyReference href="#partyA"/>
      <receiverPartyReference href="#partyB"/>
      <allocatedNotional>
        <currency>GBP</currency>
        <amount>5000000</amount>
      </allocatedNotional>
    </swAllocation>
    <swAllocation>
      <swStreamReference href="#fixedLeg"/>
      <payerPartyReference href="#partyA"/>
      <receiverPartyReference href="#partyB"/>
      <allocatedNotional>
        <currency>GBP</currency>
        <amount>5000000</amount>
      </allocatedNotional>
    </swAllocation>
  </swAllocations>
"""

path = '{{sample_trades/valid/swdml/4.2/SingleCurrencyInterestRateSwap/o_GBP_VANILLA_PAY.xml.swdml.xml}}'

# ENRQ-1358 - Allow transfer of a deal after bilateral changes have been made
class TestBug29732(PyAPITestCase):
    """Propose Changes test"""

    community_id = 40
    users_config = {
        'users_permissions': {'eu_junior': ['Trade.ProposeOnly']}
    }
    users = {'dealer': 'bankAdapi1',
             'eu_junior': 'enduserAeut1',
             'eu_supervisor': 'enduserAeut2'}

    def testBug29732(self):
        """Test affirm-then-pull behaviour for Trade.ProposeOnly permission"""

        pd = PrivateData()
        # Dealer submits deal without allocations to eu_junior
        deal = CompleteDirectDeal(self.dealer, self.eu_junior, path, submitOnly=True)
        dealId = deal['dealId']

        # eu_junior picks-up the deal
        recdvh = self.eu_junior.DealPickup(deal['receiver'], pd)

        # eu_junior tries to affirm with no changes - should error re: no permission
        self.assertAPIError(self.eu_junior.DealAffirm, (recdvh, "", pd, ""), swig_pyapi.SWERR_PermissionError)

        # eu_junior affirms deal with added allocations
        recswml = self.eu_junior.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, recdvh)
        recswml = ImportFragmentBefore(recswml, 'swStructuredTradeDetails', alloc_xml, namespace='swml')
        recdvh = self.eu_junior.DealAffirm(recdvh, recswml, pd, "")

        # Dealer should see affirm and then pull notifications
        self.dealer.waitFor({'dealId' : dealId, 'contractState':'New', 'newStateStr':'CptyAffirm'})
        subdvh = self.dealer.waitFor({'dealId': dealId, 'newStateStr': 'Pending','newState': SWDS_AwaitingCptyAction})['dvh']

        # eu_junior tries to affirm again with no further changes - again should error
        self.assertAPIError(self.eu_junior.DealAffirm, (recdvh, "", pd, ""), swig_pyapi.SWERR_PermissionError)

        # eu_junior transfers deal to eu_supervisor
        self.eu_junior.DealTransfer(recdvh, pd, self.eu_supervisor, "")

        recdvh = self.eu_supervisor.waitFor({'dealId': dealId, 'newState': SWDS_IncomingTransfer})['dvh']

        # eu_supervisor picks-up transfer
        recdvh = self.eu_supervisor.DealPickup(recdvh, pd)

        # eu_supervisor affirms with no changes
        recdvh = self.eu_supervisor.DealAffirm(recdvh, "", pd, "")

        # dealer gets notified of changes (ie. can see two allocations)
        subdvh = self.dealer.waitFor({'dealId': dealId, 'newState': SWDS_AwaitingMyAction})['dvh']

        subswml = self.dealer.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, subdvh)
        self.assertEqual(len(GetNodes(subswml, 'swAllocation')), 2)
        self.assertEqual(GetValue(subswml, 'swPrivateBookingState'), 'Pending')

        # dealer affirms with no changes
        subdvh = self.dealer.DealAffirm(subdvh, "", pd, "")

        # eu_supervisor should now see deal as 'Released' (as EUs auto-release)
        recdvh = self.eu_supervisor.waitFor({'dealId': dealId, 'newStateStr': 'Released'})['dvh']

        recswml = self.eu_supervisor.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, recdvh)
        self.assertEqual(GetValue(recswml, 'swPrivateBookingState'), 'Released')

        # dealer releases
        subdvh = self.dealer.DealRelease(subdvh, pd)

if __name__ == "__main__":
    PyAPITestProgram()
