import _pyscal
import pyscal
import pyscal.factoryplus
from pyscal.test import PyscalTestProgram, PyscalTestCase

fw = pyscal.factoryplus.FactoriesWrapper()

class TestMWDEV_25940(PyscalTestCase):

    def testMWDEV_25940(self):
        """ Test that we throw instead of crashing when referencing valid
            but out of scope pooscal identifiers """

        fw.factories.typeFactory.CreateEntityTypeFromString("""\
name: TestEntity;1
type: Product Type

numeric: Base
{
    decimal places: 0
}

numeric: Base 2
{
    decimal places: 0
    on change: if {Base 2} == 1 then numeric(0) i := 3; {Base} := i
}
""", True)

        self.entity = pyscal.Entity('TestEntity;1', fw.factories)

        # Runs through this code path set 'i'
        self.assertEqual(self.entity.evaluate('{Base 2} := 1; {Base}'), 3)
        # Runs through this one don't (and used to crash)
        self.assertRaises(RuntimeError, lambda: self.entity.evaluate('{Bar} := 2; {Foo}'))

if __name__ == "__main__":
    PyscalTestProgram()

