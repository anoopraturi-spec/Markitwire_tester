"""Unit test for bug 30457"""

from pyapi.util import *
from pyapi.deal import CompleteDirectDeal, CompleteSwaptionExercise, CompleteSwaptionPhysicalExercise
from pyapi.swxml import PrivateData
from pyapi.mwxml.mwSinkUpdate import *
from pyapi.mwxml.mwExercise import GetPhysicalExerciseXml


# MWDEV-18763 - Permissions required for booking state update on physical exercised swaptions
class TestBug30457(PyAPITestCase):

    community_id = 44
    users_config = {
        'users_permissions': {'sender': ['ViewNonPickedUpTrades'],
                              'exerciser': ['ViewNonPickedUpTrades', 'OneStepPhysicalExercise'],
                              'receiver2': ['ViewNonPickedUpTrades', 'OneStepPhysicalExercise']},
        'permissions': ['Trade.Exercise']
    }
    users = {'sender': 'bankAdapi1',
             'exerciser': 'bankAdapi2',
             'receiver': 'bankBdapi1',
             'receiver2': 'bankBdapi2'}

    def _get_uniamend_func(self, uniUpdater, value):
        def uniamend(who, dvh, **kwargs):
            if who is self.receiver2: # make sure dvh is from the right side
                xml = SinkUpdate(swPrivateData(swAdditionalField={'sequence': 5, 'text': str(value)}))
                dvh = uniUpdater.DealUpdate(dvh, xml)
            return dvh
        return uniamend

    def _get_uniamend_kwargs(self, uniUpdater):
        return  {hook: self._get_uniamend_func(uniUpdater, value)
                 for value, hook in enumerate(['afterPickup', 'afterAffirm', 'afterRelease'])}

    def testBug30457(self):
        # sender does not have the OneStepPhysicalExercise permission.
        # But exerciser does. Note also that both have ViewNonPickedUpTrades too.
        # receiver does not have the permission.
        # But receiver2 does.

        # Run a swaption to completion
        path = '{{sample_trades/valid/swdml/3.0/Swaption/SWAPTION_USD_BUY_PAYERS.xml.swdml.xml}}'
        deal = CompleteDirectDeal(self.sender, self.receiver, path)

        # sender cannot perform a one step exercise
        with AssertAPIError(swig_pyapi.SWERR_NoOneStepPermission):
            CompleteSwaptionPhysicalExercise(self.sender, self.receiver, deal['sender'])

        # Exerciser has permission, but this fails when receiver affirms back
        # (The errorcode differs, which suggests that we should get rid of SWERR_NoOneStepPermission)
        with AssertAPIError(swig_pyapi.SWERR_InvalidDeal):
            CompleteSwaptionPhysicalExercise(self.exerciser, self.receiver, deal['sender'])

        # Succeeds with receiver2 who is permissioned.
        deal = CompleteDirectDeal(self.sender, self.receiver2, path)
        CompleteSwaptionPhysicalExercise(self.exerciser, self.receiver2,
            deal['sender'], **self._get_uniamend_kwargs(self.receiver2))

        # Also succeeds when receiver2 does the deal actions and
        # receiver updates private data
        deal = CompleteDirectDeal(self.sender, self.receiver2, path)
        deal = CompleteSwaptionPhysicalExercise(self.exerciser, self.receiver2,
            deal['sender'], **self._get_uniamend_kwargs(self.receiver))

        # Following the exercise, sender can perform a unilateral update,
        # despite not having the OneStepPhysicalExercise permission.
        updXml = SinkUpdate(swPrivateData(swPrivateBookingState='Validated'))
        self.sender.DealUpdate(deal['sender'], updXml)

if __name__ == "__main__":
    PyAPITestProgram()
