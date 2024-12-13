"""Tests checking DealAffirm's error code on affirming post trade event before trade ends"""
from pyapi.util import PyAPITestCase, PyAPITestProgram
from pyapi.deal import CompleteDirectDeal
from pyapi.swxml import PrivateData
from pyapi.mwxml.mwExercise import GetCashExerciseXml
import swig_pyapi

class TestBug40524(PyAPITestCase):

    community_id = 81
    users_config = {'mcas': ['Equity Share Swap']}
    users = {'sender': 'bankAdapi1',
             'receiver': 'bankBdapi1'}

    def testBug40524(self):
        for path in ('{{sample_trades/valid/swdml/4.2/Swaption/o_SWAPTION_EUR_MANUAL_EXERCISE.xml.swdml.xml}}',
                     '{{sample_trades/valid/swdml/4.9/Equity_Share_Swap/ESWLF_bmwDefault_FX.xml.swdml.xml}}'):

            deal = CompleteDirectDeal(self.sender, self.receiver, path, submitOnly=True)
            deal['receiver'] = self.receiver.DealPickup(deal['receiver'], PrivateData())

            # try to affirm with cash exercise - this is new deal without exercise, so should fail with ActionUnavailable
            self.assertAPIError(self.receiver.DealAffirm, (deal['receiver'], GetCashExerciseXml(), PrivateData(), ''),
                                swig_pyapi.SWERR_ActionUnavailable)

if __name__ == '__main__':
    PyAPITestProgram()
