"""API test script for Bug 31760"""

from pyapi.util import *
from pyapi.swxml import PrivateData, HasNode
from pyapi.mwxml.mwSinkUpdate import *
from pyapi.deal import CompleteDirectDeal

def NearlyCompleteDirectDeal(sender, receiver, path):
    """ Take a direct deal to 'Done' (Not 'Released' as per deal.py)"""
    deal = CompleteDirectDeal(sender, receiver, path, submitOnly=True)
    # Receiver picks up/affirms the deal(s), storing the final DVH
    pd = PrivateData(receiver)
    deal['receiver'] = receiver.DealAffirm(receiver.DealPickup(deal['receiver'], pd), '', pd, "By pyapi")
    # Sender waits for the Done notification to get the final dvh
    deal['sender'] = sender.waitFor({'newStateStr': 'Done', 'dealId': deal['dealId']})['dvh']
    return deal


# MWDEV-19382 - Client clearing - Add 'auto send for clearing' flag.
class TestBug31760(PyAPITestCase):
    """"Ensure 'send for clearing' cannot be changed to No on an auto send for clearing deal"""

    community_id = 54
    users_config = {
        'permissions': ['Clear'],
        'additional_users': ['clearinghouseAch1']
    }
    users = {'sender': 'bankAdapi1',
             'receiver': 'bankBdapi1'}

    def _updateSendForClearing(self, dealId, sideA, sideB, dvhA, dvhB):
        # 'Send for clearing' should already be set on an auto clear deal
        for side, dvh in {sideA : dvhA, sideB : dvhB}.iteritems():
            swml = side.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, dvh)
            self.assertTrue(HasNode(swml, 'swSendForClearing'))

        # Attempt to update each side of the deal to 'send for clearing' = no
        # - the operations should fail
        for side, dvh in {sideA : dvhA, sideB : dvhB}.iteritems():
            self.assertAPIError(side.DealUpdate, (dvh, SinkUpdate(swPrivateData(swSendForClearing='false'))), swig_pyapi.SWERR_ActionUnavailable)

        updateXml = SinkUpdate(swPrivateData(swSendForClearing=True))
        # Attempt to update each side of the deal to 'send for clearing' = yes
        # - the operations should succeed, but not make any difference to the
        # deals because 'send for clearing' is already = yes.
        dvhA = sideA.DealUpdate(dvhA, updateXml)
        dvhB = sideB.DealUpdate(dvhB, updateXml)

        # Wait for the new DVH notifications
        sideA.waitFor({'dealId' : dealId, 'dvh' : dvhA})
        sideB.waitFor({'dealId' : dealId, 'dvh' : dvhB})

        # We don't expect anything else

    def testBug31760(self):

        path = '{{sample_trades/valid/swdml/4.2/SingleCurrencyInterestRateSwap/o_USD_CLIENTCLEAR.xml.swdml.xml}}'

        # Take an 'auto send for clearing' deal to Done.
        deal = NearlyCompleteDirectDeal(self.sender, self.receiver, path)

        # Attempt to update the deal.
        self._updateSendForClearing(deal['dealId'], self.sender, self.receiver, deal['sender'], deal['receiver'])

if __name__ == "__main__":
    PyAPITestProgram()
