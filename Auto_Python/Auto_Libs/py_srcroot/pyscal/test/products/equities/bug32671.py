import _pyscal
import pyscal
import pyscal.util
import pyscal.factoryplus

import datetime
from pyscal.test import PyscalTestProgram, PyscalTestCase

fw = pyscal.factoryplus.FactoriesWrapper()

class TestBug32671(PyscalTestCase):

    def testBug32671(self):

        # This is a really horrible ad-hoc test which creates an entity
        # from scratch and then generates SWML for it to search for the
        # tags that we're interested in. It's horrible because obviously
        # this is exactly what xml schemas are for, so the SWML schemas
        # should do this work during API teesting,, however said schemas
        # are useless because they avoid these kinds of tricky issues
        # altogether by making such elements optional. In effect the
        # schema just says "I don't know" so this test is needed to i
        # do its job for it.
        # Note this test restricted to '2004 Interdealer', see TestBug46753 for 'Private'

        entity = pyscal.Entity('Equity Index Swap', fw.factories)
        entity['Currency'] = 'USD'
        entity['Docs Type'] = 'Americas Master'
        entity['Tenor'] = '1y'
        entity['Equity Name'] = 'My Bug Co.'
        entity.nextButton()

        entity['Party A'] = pyscal.static_data.traderA.defaultLE.bic
        entity['Party B'] = pyscal.static_data.traderB.defaultLE.bic
        entity['Docs Sub Type'] = '2004 Interdealer'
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

        entity['Opt Early Term Applicability'] = 'true'
        entity['Opt Early Term Date'] = 'NotSpecified'

        self.assertEqual((_pyscal.ErrorSeverity.ES_NoError, []), entity.validate())

        swml = entity.generateSWML(entity.sideId, "4.9")

        self.assert_(swml.find('optionalEarlyTermination') > 0)
        self.assert_(swml.find('swEarlyFinalValuationDateElection') > 0)

if __name__ == "__main__":
    PyscalTestProgram()
