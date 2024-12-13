import _pyscal
import pyscal
import pyscal.util
import pyscal.factoryplus

import datetime
from pyscal.test import PyscalTestProgram, PyscalTestCase

fw = pyscal.factoryplus.FactoriesWrapper()

class TestBug32671(PyscalTestCase):

    def testBug32671(self):

        docsSubType = 'Private'

        entity = pyscal.Entity('Equity Index Swap', fw.factories)
        entity['Currency'] = 'USD'
        entity['Docs Type'] = 'Americas Master'
        entity['Tenor'] = '1y'
        entity['Equity Name'] = 'My Bug Co.'
        entity.nextButton()

        entity['Party A'] = pyscal.static_data.traderA.defaultLE.bic
        entity['Party B'] = pyscal.static_data.traderB.defaultLE.bic
        entity['Docs Sub Type'] = docsSubType
        entity['Master Confirmation Date'] = datetime.date(2000, 1, 1)
        entity['Book ID'] = 'Book1'

        entity['Equity Holiday Centre'] = 'NYS'
        entity['Equity Exchange'] = 'NYS'
        entity['Docs Type'] = 'Americas Master'

        entity['Equity Notional'] = 1000.0

        entity['Direction A'] = 'Pay'
        entity['Number Of Shares'] = 100.0
        entity['Trade Date'] = datetime.date(2005, 1, 3)
        entity['Start Date'] = datetime.date(2005, 1, 3)

        # This is the actual test
        entity['Declared Cash %'] = 999.99999
        entity['Declared Cash Equiv %'] = 999.99999

        self.assertEqual((_pyscal.ErrorSeverity.ES_NoError, []), entity.validate())

if __name__ == "__main__":
    PyscalTestProgram()
