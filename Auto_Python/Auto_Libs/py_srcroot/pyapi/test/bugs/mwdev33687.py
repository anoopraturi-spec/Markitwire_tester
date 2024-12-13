from pyapi.util import PyAPITestCase, PyAPITestProgram
from pyapi.deal import CompleteDirectDeal, CompleteSwaptionExercise
from pyapi.swxml import SetValue, Print, GetValue, GetNodes
from pyapi.mwxml.mwExercise import GetPhysicalExerciseXml

class TestMWDEV33687(PyAPITestCase):

    #mwdev33687_send cloned from mwdev37989_send + perms:OneStepPhysicalExcercise,Trade,Trade.Exercise
    #mwdev33687_recv cloned from mwdev33687_recv + same as aboev
    users = {'sender'  : 'mwdev33687_send',
             'receiver': 'mwdev33687_recv'}

    def do(self, path, firstFixingRate=None):
        # do the initial swaption
        deal = CompleteDirectDeal(self.sender, self.receiver, path)
        deal = CompleteSwaptionExercise(self.sender, self.receiver, deal['sender'], GetPhysicalExerciseXml(self.sender, firstFixingRate=firstFixingRate))
        # Wait for the SCIRS child trade...
        irsdvh = self.sender.waitFor({'productType': 'IRS', 'majorVer': 1,
                                   'contractState': 'New', 'newStateStr': 'Released',
                                   'linkId': deal['dealId']})['dvh']
        return self.sender.DealGetSWDML("4.2", irsdvh)

    def asserts(self, swdml, stubAt, fixedLeg, floatingLeg):
        self.assertEqual(stubAt, GetValue(swdml, '//fpml:swStubPosition'))
        self.assertEqual(fixedLeg, GetValue(swdml, '//fpml:swStubLength[@href="fixedLeg"]'))
        self.assertEqual(floatingLeg, GetValue(swdml, '//fpml:swStubLength[@href="floatingLeg"]'))

    def testMWDEV_33687(self):
        """ Test that the roll date stub info is copied to the IRS on physical exercise """
        swdml_ELL1 = self.do('{{sample_trades/valid/swdml/4.2/Swaption/mwdev33687_ELL.xml.swdml.xml}}')
        swdml_ELL2 = self.do('{{sample_trades/valid/swdml/4.2/Swaption/mwdev33687_ELL.xml.swdml.xml}}', 99)
        swdml_SLL1 = self.do('{{sample_trades/valid/swdml/4.2/Swaption/mwdev33687_SLL.xml.swdml.xml}}')
        swdml_SLL2 = self.do('{{sample_trades/valid/swdml/4.2/Swaption/mwdev33687_SLL.xml.swdml.xml}}', 99)

        # physical exercise's where a FirstFixingRate is not specified or where the 'Stub At'==End on exercise should preserve the stub fields
        # use the Stub Length fields as a proxy for all stub fields (they will default to Start if not copied)
        self.asserts(swdml_ELL1, 'End', 'Long', 'Long')
        self.asserts(swdml_ELL2, 'End', 'Long', 'Long')
        self.asserts(swdml_SLL1, 'Start', 'Long', 'Long')
        # physical exercise's with 'Stub At'==Start where a FirstFixingRate is specified on exercise should reset the stub fields
        self.asserts(swdml_SLL2, 'Start', 'Short', 'Short')

if __name__ == "__main__":
    PyAPITestProgram()
