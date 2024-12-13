import swig_pyapi

from pyapi.util import *
from pyapi.deal import CompleteDirectDeal, CompletePositionChange, CompletePostTradeEvent, CompleteAmendment
from pyapi.swxml import *

class TestMWDEV32041(PyAPITestCase):

    users = {'sender'  : 'mwdev32041_send',
             'receiver': 'mwdev32041_recv'}

    def testMWDEV32041(self):
        """Tests a bi-amend of a swap for notional"""
        path = '{{sample_trades/valid/swdml/4.2/SingleCurrencyInterestRateSwap/42fixedNotional_floatNotional_floatSpread.xml.swdml.xml}}'

        deal = CompleteDirectDeal(self.sender, self.receiver, path)
        swdml = self.sender.DealGetSWDML('4.2', deal['sender'])
        swdml = SetValue(swdml, '//fpml:swapStream[1]//fpml:calculationPeriodAmount//fpml:calculation//fpml:notionalSchedule//fpml:notionalStepSchedule/fpml:initialValue', '10000000')
        swdml = SetValue(swdml, '//fpml:swapStream[1]//fpml:calculationPeriodAmount//fpml:calculation//fpml:notionalSchedule//fpml:notionalStepSchedule//fpml:step[1]/fpml:stepValue', '10000000')
        swdml = SetValue(swdml, '//fpml:swapStream[2]//fpml:calculationPeriodAmount//fpml:calculation//fpml:notionalSchedule//fpml:notionalStepSchedule/fpml:initialValue', '10000000')
        swdml = SetValue(swdml, '//fpml:swapStream[2]//fpml:calculationPeriodAmount//fpml:calculation//fpml:notionalSchedule//fpml:notionalStepSchedule//fpml:step[1]/fpml:stepValue', '10000000')
        CompleteAmendment(self.sender, self.receiver, deal['sender'], swdml)

if __name__ == "__main__":
    PyAPITestProgram()
