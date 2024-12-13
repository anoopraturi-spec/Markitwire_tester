import swig_pyapi

from pyapi.util import *
from pyapi.deal import CompleteDirectDeal, CompletePositionChange
from pyapi.swxml import GeneratePositionChangeXML
from pyapi.swxml import PrivateData

class TestMWDEV34221(PyAPITestCase):

# mwdev34221_send cloned from mwdev28841_send
# mwdev34221_recv cloned from mwdev28841_recv

    users = {'sender'  : 'mwdev34221_send', # ONBbankA
             'receiver': 'mwdev34221_recv'} # ONBbankB

    def testMWDEV_34221(self):
        """ Test that the affirm back of an increase succeeeds for a Japanese Option """
        path = '{{sample_trades/valid/swdml/4.9/Equity_Index_Option/EqInOptionJPY_modfpostponement.xml.swdml.xml}}'

        # Direct deal and increase should both succeed
        deal = CompleteDirectDeal(self.sender, self.receiver, path)
        swdml = self.sender.DealGetSWDML('4.9', deal['sender'])
        posChange = GeneratePositionChangeXML(swdml, amendmentType='Increase', numberOfUnits='100', newNumberOfUnits='5425')
        deal = CompletePositionChange(self.sender, self.receiver, deal['sender'], posChange,  affirmWithSwdml=True)

if __name__ == "__main__":
    PyAPITestProgram()
