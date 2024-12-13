"""API test script for Bug 32209"""

from pyapi.util import *
from pyapi.deal import CompleteDirectDeal, CompletePostTradeEvent
from pyapi.swxml import PrivateData
from pyapi.mwxml.mwExercise import *
from pyapi.mwxml.mwExit import *

class TestBug32209(PyAPITestCase):
    """"Extended SubmitPostTradeEvent test"""

    community_id = 56
    users_config = {'permissions': ['Trade.Exercise']}
    users = {'sender': 'bankAdapi1',
             'receiver': 'bankBdapi1'}

    def testSubmitPostTradeEvent(self):
        """Test amendment, exercise and exit using SW_SubmitPostTradeEvent"""

        # Load deal, address it and submit it
        path = "{{sample_trades/valid/swdml/3.0/Swaption/bug32209.xml.swdml.xml}}"
        deal = CompleteDirectDeal(self.sender, self.receiver, path)

        # perform an amendment and withdraw
        amended_deal = CompletePostTradeEvent(self.sender, self.receiver, deal['sender'], path, submitOnly=True)
        self.sender.DealWithdraw(amended_deal['sender'])

        # Perform an exercise using pre-withdraw dvh
        exerciseXml = Exercise(Swaption(swaptionExerciseType(physicalExercise(False, 'B1'))),
                               exerciseDate='2010-01-26')
        deal = CompletePostTradeEvent(self.sender, self.receiver, deal['sender'], exerciseXml, submitOnly=True)

        # Perform an exit, first with invalid dates (bug 36066), then good ones.
        # (Exit is not available for the deal, but it shows the date passes).
        for exitXml, error in { Exit('12009-02-18', '2009-02-18',  'foo'):  swig_pyapi.SWERR_InvalidXML,
                                Exit('2009-02-18',  '12009-02-18', 'foo'): swig_pyapi.SWERR_InvalidXML,
                                Exit('2009-02-18',  '2009-02-18',  'foo'):  swig_pyapi.SWERR_ActionUnavailable}.items():
            with AssertAPIError(error):
                CompletePostTradeEvent(self.sender, self.receiver, deal['sender'], exitXml)

if __name__ == "__main__":
    PyAPITestProgram()
