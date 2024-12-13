"""Demonstrate the behaviour of PDF when evaluating non-existent attributes """

import _pyscal
import pyscal
import pyscal.factoryplus
from pyscal.test import PyscalTestProgram, PyscalTestCase

fw = pyscal.factoryplus.FactoriesWrapper()

class MyTestClass(PyscalTestCase):

    def testSomething(self):

        fw.factories.typeFactory.CreateEntityTypeFromString(r"""\
name: TestEntity;1
type: Product Type

string: Dummy
{
    initial calculated: true
    calculation function: if {1st Fixed Period Start Date}==null then "doesn't exist" else "exists"
}

""", True)

        entity = pyscal.Entity('TestEntity;1', fw.factories)
        self.assertEqual("doesn't exist", entity['Dummy'])

if __name__ == "__main__":
    PyscalTestProgram()

