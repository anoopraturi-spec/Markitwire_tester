import swig_pyapi

from pyapi.util import *
from pyapi.deal import CompleteDirectDeal
from pyapi.swxml import *

class TestMWDEV32016(PyAPITestCase):

    users = {'sender'  : 'mwdev32016_send',
             'receiver': 'mwdev32016_recv'}

    def testMWDEV32016(self):
        """Submitting Basis Swap with 1w reset frequency"""
        path = '{{sample_trades/valid/swdml/4.2/Single_Currency_Basis_Swap/o_BASIS_USD_LIBOR_CP.xml.swdml.xml}}'
        def override(swdml):
            swdml = SetValue(swdml, '//fpml:swapStream[2]//fpml:resetDates//fpml:resetFrequency/fpml:period', 'W')
            swdml = SetValue(swdml, '//fpml:swapStream[2]//fpml:resetDates//fpml:resetFrequency/fpml:weeklyRollConvention', 'WED')
            swdml = SetValue(swdml, '//fpml:swapStream[2]//fpml:calculationPeriodAmount//fpml:calculation//fpml:floatingRateCalculation/fpml:averagingMethod', 'Weighted')
            ImportFragmentAfter(swdml, '//fpml:swapStream[2]//fpml:resetDates/fpml:calculationPeriodDatesReference', '<resetRelativeTo>CalculationPeriodStartDate</resetRelativeTo>', 'fpml')
            return RemoveNode(swdml, '//fpml:swapStream[2]//fpml:resetDates/fpml:rateCutOffDaysOffset')
        deal = CompleteDirectDeal(self.sender, self.receiver, path, override=override)

if __name__ == "__main__":
    PyAPITestProgram()
