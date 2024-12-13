"""Unit test for bug 36613"""

from pyapi.util import *
from pyapi.deal import CompleteDirectDeal, CompleteSwaptionCashExercise

class TestBug36613(PyAPITestCase):

    community_id = 69
    users = {'sender': 'bankAdapi1',
             'receiver': 'bankBdapi1'}

    def testBug36613(self):
        # Run a swaption to completion
        dvhs = CompleteDirectDeal(self.sender, self.receiver, '{{sample_trades/valid/swdml/3.0/Swaption/SWAPTION_USD_BUY_PAYERS.xml.swdml.xml}}')
        dvhs = CompleteSwaptionCashExercise(self.sender, self.receiver, dvhs['sender'])
        swml = self.sender.DealGetSWML(swig_pyapi.SWML_4_2, dvhs['sender'])
        # SWML should not contain comments
        self.assertEqual(swml.find("<!-- From than:tags -->"), -1)

if __name__ == "__main__":
    PyAPITestProgram()

