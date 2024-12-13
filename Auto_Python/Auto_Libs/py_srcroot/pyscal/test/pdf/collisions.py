import _pyscal
import pyscal
import pyscal.factoryplus
from pyscal.test import PyscalTestProgram, PyscalTestCase

fw = pyscal.factoryplus.FactoriesWrapper()

class TestShowIf(PyscalTestCase):

    def testShowIf(self):

        testProductStr = """
name: Test Product;1
type: Product Type

string: Base
{
}

view: LFDT
{
    page: Main
    {
        edit: Base
        {
            x: 1
            y: 2
        }

        edit: Base 2
        {
            attribute: Base
            x: 1
            y: 2
            show if: false
        }
    }
}
"""
        fw.factories.typeFactory.CreateEntityTypeFromString(testProductStr, True)

        entity = pyscal.Entity('Test Product;1', fw.factories)
        collisions = pyscal.util.validateViews(entity, entity.sideId)
        for collision in collisions:
            print collision.description()
        self.assertEqual(len(collisions), 0)

if __name__ == "__main__":
    PyscalTestProgram()
