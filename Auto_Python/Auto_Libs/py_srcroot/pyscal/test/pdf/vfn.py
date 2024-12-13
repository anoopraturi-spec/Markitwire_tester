#! /usr/bin/env python

"""Demonstrates that a horrible bug in pooscal with functions in derived entity types
has been fixed
"""

import _pyscal
import pyscal
import pyscal.factoryplus
from pyscal.test import PyscalTestProgram, PyscalTestCase

fw = pyscal.factoryplus.FactoriesWrapper()

class MyTestClass(PyscalTestCase):

    def setUp(self):

        fw.factories.typeFactory.CreateEntityTypeFromString("""\
name: TestBase;1
type: Product Type

function: VirtualFn: string
{
    'Base'
}

boolean: USI Trigger
{
    default: true
}

string: USI
{
    dependent on: USI Trigger
    calculation function: VirtualFn()
}

""", True)
        fw.factories.typeFactory.CreateEntityTypeFromString("""\
name: DerivedA;1
type: Product Type
derived from: TestBase;1

function: VirtualFn: string
{
    'Derived A'
}
""", True)
        fw.factories.typeFactory.CreateEntityTypeFromString("""\
name: DerivedB;1
type: Product Type
derived from: TestBase;1

function: VirtualFn: string
{
    'Derived B'
}
""", True)

    def testVirtualness(self):

        for x in 'A', 'B':
            typeName = 'Derived' + x
            expected = 'Derived ' + x
            entity = pyscal.Entity(typeName, fw.factories)
            self.assertEqual(entity.VirtualFn(), expected)

    def testWillRobinson(self):

        a = pyscal.Entity('DerivedA', fw.factories)
        b = pyscal.Entity('DerivedB', fw.factories)
        b['USI Trigger'] = False
        self.assertEqual(b['USI'], 'Derived B')
        a['USI Trigger'] = False
        self.assertEqual(a['USI'], 'Derived A')

if __name__ == "__main__":
    PyscalTestProgram()

