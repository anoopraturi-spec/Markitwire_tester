"""Unit test for bug MWDEV-22821"""

from datetime import date, timedelta
from pyapi.util import PyAPITestCase, PyAPITestProgram
from pyapi.deal import CompleteDirectDeal
from pyapi.swxml import PrivateData
from pyapi.mwxml.mwExercise import GetPhysicalExerciseXml


class TestMWDEV22821(PyAPITestCase):

    community_id = 101
    users_config = {'permissions': ['Trade.Exercise', 'OneStepPhysicalExercise']}
    users = {'sender': 'bankAdapi1',
             'receiver': 'bankBdapi1'}

    def testBug30457(self):
        # Run a swaption to completion
        path = '{{sample_trades/valid/swdml/3.0/Swaption/SWAPTION_USD_BUY_PAYERS.xml.swdml.xml}}'
        deal = CompleteDirectDeal(self.sender, self.receiver, path)

        # Submit exercise
        deal['sender'] = self.sender.SubmitPostTradeEvent(deal['sender'],
            GetPhysicalExerciseXml(self.sender), PrivateData(), self.receiver, 'a message')

        # Pull then Affirm with amended exercise
        deal['sender'] = self.sender.DealPull(deal['sender'])
        xml = GetPhysicalExerciseXml(self.sender, exDate=date.today() - timedelta(days=1))
        self.sender.DealAffirm(deal['sender'], xml, PrivateData(), 'a message')

if __name__ == "__main__":
    PyAPITestProgram()
