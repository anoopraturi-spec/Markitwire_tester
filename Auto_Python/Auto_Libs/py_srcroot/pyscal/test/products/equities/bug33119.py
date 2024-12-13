import pyscal
import pyscal.factoryplus
from _pyscal import ErrorSeverity

import datetime
from pyscal.test import PyscalTestProgram, PyscalTestCase

fw = pyscal.factoryplus.FactoriesWrapper()

class TestBug33119(PyscalTestCase):

    def createEntity(self):

        entity = pyscal.Entity('Equity Index Option', fw.factories)
        entity['Currency'] = 'USD'
        entity['Docs Type'] = 'Americas Master'
        entity['Equity Name'] = 'My Bug Co.'
        entity.nextButton()

        entity['Party A'] = pyscal.static_data.traderA.defaultLE.bic
        entity['Party B'] = pyscal.static_data.traderB.defaultLE.bic
        entity['Docs Sub Type'] = '2008 ISDA'
        entity['Master Confirmation Date'] = datetime.date(2000, 1, 1)
        entity['Book ID'] = 'Book1'

        entity['Equity Holiday Centre'] = 'NYS'
        entity['Equity Exchange'] = 'NYS'
        entity['Docs Type'] = 'Americas Master'

        entity['Option Quantity'] = 120
        entity['Option Type'] = 'C'
        entity['Strike'] = 100.0
        entity['Premium'] = 6.0
        entity['Option Expiration Date'] = datetime.date(2020, 1, 1)

        self.assertEqual((ErrorSeverity.ES_NoError, []), entity.validate())

        return entity

    def testBug33119(self):

        entity = self.createEntity()
        entity['Allocated'] = True
        entity.Alloc_AddRow()
        entity.Alloc_AddRow()
        entity.Alloc_Split()

        for i in range(3):
            self.assertEqual(entity['Alloc Parties A'][i], pyscal.static_data.traderA.defaultLE.bic)
            self.assertEqual(entity['Alloc Parties B'][i], pyscal.static_data.traderB.defaultLE.bic)
            self.assertAlmostEqual(entity['Alloc Option Percentages'][i], 33.3, 1)
            self.assertEqual(entity['Alloc Options'][i], 40)
            self.assertEqual(entity['Alloc Premiums'][i], 6.0)
            self.assertEqual(entity['Alloc Premium Amounts'][i], 240)

        def dump():
            print entity['Alloc Parties A'], entity['Alloc Parties B'], entity['Alloc Option Percentages'], entity['Alloc Options'], entity['Alloc Sales Credit Percs'], entity['Alloc Sales Credit Amounts'], entity['Alloc Premiums'], entity['Alloc Premium Amounts']

        entity['Index Multiplier'] = 2
        for i in range(3):
            self.assertEqual(entity['Alloc Parties A'][i], pyscal.static_data.traderA.defaultLE.bic)
            self.assertEqual(entity['Alloc Parties B'][i], pyscal.static_data.traderB.defaultLE.bic)
            self.assertAlmostEqual(entity['Alloc Option Percentages'][i], 33.3, 1)
            self.assertEqual(entity['Alloc Options'][i], 40)
            self.assertEqual(entity['Alloc Premiums'][i], 6.0)
            self.assertEqual(entity['Alloc Premium Amounts'][i], 480)

if __name__ == "__main__":
    PyscalTestProgram()
