import _pyscal
import pyscal
from lxml import objectify
import pyscal.factoryplus
from pyscal.test import PyscalTestProgram, PyscalTestCase

fw = pyscal.factoryplus.FactoriesWrapper()

class MWDEV34212(PyscalTestCase):
    def testScope(self):
        entity = pyscal.Entity("FRA", fw.factories)
        entity['Currency'] = 'USD'
        entity['Start Date Tenor'] = '1m'
        entity['End Date Tenor'] = '1y'
        entity.nextButton()
        entity.applicationId = 30000
        entity['Direction A'] = 'Buy'
        entity['Party A'] = pyscal.static_data.traderA.defaultLE.bic
        entity['Party B'] = pyscal.static_data.traderB.defaultLE.bic
        entity['Book ID'] = 'Book1'
        entity['Fixed Rate'] = 5.0
        entity['Notional'] = 1000000
        entity.validate()
        #
        # Force SWML generation to read the top level
        # swml.template.xml file from the current directory.
        #
        pyscal.setCfg('SWML/repository=py_srcroot/pyscal/test/bugs')
        #
        # Generate and parse.
        #
        xml = objectify.fromstring(entity.generateSWML())
        #
        # See swml.template.xml to see why these asserts make sense.
        #
        self.assertListEqual(list(xml.scope.v), ['outer', 'outer', 'inner', 'inner', 'outer'])
        #
        # Check for valid results where types of decls differ.
        #
        self.assertListEqual(list(xml.num2Str.v), [1, 2, 11, 'one', 'one1', 'one1', 2, 11])
        self.assertListEqual(list(xml.str2Num.v), ['one', 'one1', 'one1', 1, 2, 11, 'one1', 'one1'])


if __name__ == "__main__":
    PyscalTestProgram()
