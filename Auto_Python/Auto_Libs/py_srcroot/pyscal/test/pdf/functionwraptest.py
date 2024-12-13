"""Test script for Function Wrapper """

import pyscal
import pyscal.factoryplus
from pyscal.test import PyscalTestProgram, PyscalTestCase

fw = pyscal.factoryplus.FactoriesWrapper()

class FunctionWrapperTest(PyscalTestCase):

    def setUp(self):

        # Add a mock entity type to the type factory
        entity_type_name = 'MockEntity;1'
        fw.factories.typeFactory.CreateEntityTypeFromString("""\
            name: MockEntity;1
            type: Product Type

            function: NullaryStringFn(): string
            {
                "NullaryStringFn"
            }

            function: UnaryStringFn(string return_me): string
            {
                return_me
            }

            function: BinaryStringFn(numeric(0) number; string astring): string
            {
                astring + number
            }
            """, True)

        self.entity = pyscal.Entity(entity_type_name, fw.factories)

    def testNullaryStringFn(self):

        self.assertEqual(self.entity.NullaryStringFn(), "NullaryStringFn")

    def testUnaryStringFn(self):

        self.assertEqual(self.entity.UnaryStringFn("foo!"), "foo!")

    def testBinaryStringFn(self):

        self.assertEqual(self.entity.BinaryStringFn(15, 'bar'), 'bar15')

if __name__ == "__main__":
    PyscalTestProgram()

