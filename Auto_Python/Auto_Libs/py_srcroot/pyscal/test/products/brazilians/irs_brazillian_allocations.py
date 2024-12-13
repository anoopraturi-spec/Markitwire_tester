import datetime
import pyscal
import pyscal.factoryplus
from pyscal.test import PyscalTestProgram, PyscalTestCase

fw = pyscal.factoryplus.FactoriesWrapper()

params = {'rate':10.37, 'days': 1194, 'daysPerYear': 252}

class TestIrsAllocations(PyscalTestCase):

    def createEntityAndAllocate(self):
        irs = pyscal.Entity('Single Currency Interest Rate Swap', fw.factories)
        irs['Currency'] = 'BRL'
        irs['Tenor'] = '4y9m'
        irs.nextButton()
        irs['End Date'] = datetime.date(2017, 10, 31)
        irs['Notional'] = 17998016.99
        irs['Fixed Rate'] = 10.37
        irs['Calculation Period Days'] = 1194
        irs['Allocated'] = True
        [irs.Alloc_AddRow() for i in range(4)]
        return irs

    def calcFutureNotional(self, presentNotional):
        yearFactor = (params['days'] * 1.0) / params['daysPerYear']
        futureValueFactor = (1.0 + (params['rate'] / 100.0)) ** yearFactor
        return round(presentNotional*futureValueFactor, 2)

    def calcPresentNotional(self, futureNotional):
        yearFactor = (params['days'] * 1.0) / params['daysPerYear']
        futureValueFactor = (1.0 + (params['rate'] / 100.0)) ** yearFactor
        return round(futureNotional/futureValueFactor, 2)


    def testFutureNotionalComputedCorrectWithPresentNotionalInput(self):
        """ Test BRL Allocation Notional Future Values are calculated to the correct precision """
        irs = self.createEntityAndAllocate()
        irs['Alloc Notionals'][1] = 3545000.00
        irs['Alloc Notionals'][2] = 2838000.00
        irs['Alloc Notionals'][3] = 6553016.99
        irs['Alloc Notionals'][4] = 2187000.00
        for i in range(0,4):
            self.assertEqual(irs['Alloc Notional Future Value'][i],
                self.calcFutureNotional(irs['Alloc Notionals'][i]),
                "Expected value is " + str(self.calcFutureNotional(irs['Alloc Notionals'][i])))

    def testPresentNotionalComputedCorrectWithFutureNotionalInput(self):
        """ Test BRL Allocation Notional Values are calculated to the correct precision """
        irs = self.createEntityAndAllocate()
        irs['Alloc Notional Future Value'][1] = 4593095.14
        irs['Alloc Notional Future Value'][1] = 5658785.14
        irs['Alloc Notional Future Value'][2] = 4529900.59
        irs['Alloc Notional Future Value'][3] = 10458698.83
        irs['Alloc Notional Future Value'][4] = 3484317.96
        for i in range(0,4):
            self.assertEqual(irs['Alloc Notionals'][i],
                self.calcPresentNotional(irs['Alloc Notional Future Value'][i]),
                "Expected value is " + str(self.calcPresentNotional(irs['Alloc Notional Future Value'][i])))


if __name__ == "__main__":
    PyscalTestProgram()
