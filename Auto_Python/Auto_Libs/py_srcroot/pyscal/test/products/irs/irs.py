import pyscal
import pyscal.factoryplus
import csv
from pyscal.test import PyscalTestProgram, PyscalTestCase

fw = pyscal.factoryplus.FactoriesWrapper()


class TestIRS(PyscalTestCase):

    def testFixedTermConvention(self):
        #MWDEV-28445
        irs = pyscal.Entity('Single Currency Interest Rate Swap;1', fw.factories)

        irs['Currency'] =  'GBP'
        irs['Tenor'] = '1y'

        irs.nextButton()

        irs['Adjust Fixed Final Roll End'] = True
        irs['Adjust Final Roll End'] = True
        irs['Adjust Roll End'] = True
        irs['Adjust Float Roll End'] = True

        irs['Fixed Convention'] = 'MODF'
        irs['Fixed Term Convention'] = 'MODF'

        irs['Adjust Fixed Final Roll End'] = False
        irs['Adjust Final Roll End'] = False
        irs['Adjust Roll End'] = False
        irs['Adjust Float Roll End'] = False

        self.assertEqual(irs['Fixed Term Convention'], 'NONE')
        self.assertEqual(irs['Float Term Convention'], 'NONE')



if __name__ == "__main__":
    PyscalTestProgram()
