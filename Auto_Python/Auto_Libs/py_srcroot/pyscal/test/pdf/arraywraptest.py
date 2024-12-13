"""Test script for Array Wrapper.  """
import pyscal
import _pyscal
from pyscal import util
import pyscal.factoryplus
from pyscal.test import PyscalTestProgram, PyscalTestCase

fw = pyscal.factoryplus.FactoriesWrapper()

bfw = [ 'barney', 'fred', 'wilma' ]

class ArrayWrapperTest(PyscalTestCase):

    def setUp(self):

        # Add a mock entity type to the type factory
        # default is in lexicographic order because that seems to be
        # the way that the underlying array gets built
        fw.factories.typeFactory.CreateEntityTypeFromString("""\
            name: MockEntity;1
            type: Product Type

            string: Dummy
            {
            maximum cardinality: 99
            default: barney; fred; wilma
            }
            """, True)

        self.entity = pyscal.Entity('MockEntity;1', fw.factories)
        self.array = self.entity['Dummy']

    def testContains(self):

        self.assert_('fred' in self.array)
        self.assert_(not 'wibble' in self.array)

    def testEq(self):
        """Test that the array compares equal to python versions.

        There is a bit of massaging here. It looks as if the arrays in the entity
        get initialized according to lexicographic order rather than their order in the
        list. So bfw in lexicographic order too.
        """

        self.assertEqual(self.array, bfw)

        self.assertEqual(bfw, self.array)

    def testGetItem(self):

        self.assertEqual(self.array[1], bfw[1])
        self.assertEqual(self.array[-1], bfw[-1])

    def testIter(self):

        i = 0
        for x in self.array:
            self.assertEqual(x, bfw[i])
            i += 1

    def testLen(self):
        self.assertEqual(len(self.array), 3)

    def testInvalidIndexAccess(self):

        def fn():
            x = self.array[len(self.array)]
        self.assertRaises(IndexError, fn)

        for invalidIndex in len(self.array), -len(self.array) - 1:
            self.assertRaises(IndexError, lambda: self.array[invalidIndex])

if __name__ == "__main__":
    PyscalTestProgram()

