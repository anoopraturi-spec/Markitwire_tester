import swig_pyapi

from pyapi.util import *
from pyapi.deal import CompleteDirectDeal
from pyapi.swxml import PrivateData

class TestMWDEV28841(PyAPITestCase):

    community_id = 107
    users = {'sender'  : 'bankAdapi1',
             'receiver': 'bankBdapi1'}

    def affirmAsFloor(self, who, dvh):
        swdml = who.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, dvh)
        swdml = swdml.replace('capRateSchedule', 'floorRateSchedule') # Convert to Floor
        self.assertAPIError(who.DealAffirm, (dvh, swdml, PrivateData(), ''), swig_pyapi.SWERR_InvalidDeal)

    def testMWDEV_28841(self):
        """ Test that the option type of a cap/floor cannot be changed during affirmation """
        path = '{{sample_trades/valid/swdml/4.2/CapFloor/o_CAP_GBP_BUY.xml.swdml.xml}}'

        # Sender submits Cap
        deal = CompleteDirectDeal(self.sender, self.receiver, path, submitOnly=True)

        # Sender pulls and resubmits as Floor - fails
        deal['sender'] = self.sender.DealPull(deal['sender'])
        self.affirmAsFloor(self.sender, deal['sender'])
        # Sender then affirms as Cap again
        deal['sender'] = self.sender.DealAffirm(deal['sender'], '', PrivateData(), '')

        # Receiver picks up and affirms as Floor - fails
        for i in xrange(2):
            deal['receiver'] = self.receiver.waitFor({'dealId':deal['dealId'], 'newStateStr':'Pending'})['dvh']
        deal['receiver'] = self.receiver.DealPickup(deal['receiver'], PrivateData())
        self.affirmAsFloor(self.receiver, deal['receiver'])

if __name__ == "__main__":
    PyAPITestProgram()
