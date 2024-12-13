#! /usr/bin/env python

"""Skeleton of test for some piece of PDF/pooscal functionality """

import _pyscal
import pyscal
import pyscal.factoryplus
from pyscal.test import PyscalTestProgram, PyscalTestCase

fw = pyscal.factoryplus.FactoriesWrapper()

# Allow creation of overflow attributes, since our example contains names not used elsewhere
pyscal.setCfg('/PDF/AllowOverflowAttributes=y')

class MyTestClass(PyscalTestCase):

    def testSomething(self):

        fw.factories.typeFactory.CreateEntityTypeFromString("""
name: TestEntity;1
type: Product Type

string: Example Attribute
{
    default: foo
    on change: \\\\
        {Other Thing} := {Example Attribute};
        {Previous} := GetEnv("__PREVIOUS_VALUE");
        {Index} := GetEnv("__INDEX")
    //
}

string: Other Thing
{
    default: bar
}

string: Previous
{
    default: prev
}

boolean: Test Array
{
    maximum cardinality: 4
    on change: \\\\
        {Previous Array} := GetEnv("__PREVIOUS_VALUE");
        {Index} := GetEnv("__INDEX")
    //
}

boolean: Previous Array
{
    maximum cardinality: 4
}

numeric: Index
{
    default: 0
}
""", True)

        entity = pyscal.Entity('TestEntity;1', fw.factories)
        self.assertEqual(entity['Example Attribute'], 'foo')
        self.assertEqual(entity['Other Thing'], 'bar')
        self.assertEqual(entity['Previous'], 'prev')
        self.assertEqual(entity['Index'], 0)

        entity['Example Attribute'] = 'Barry Sheen was the best'
        self.assertEqual(entity['Example Attribute'], 'Barry Sheen was the best')
        self.assertEqual(entity['Other Thing'], 'Barry Sheen was the best')
        self.assertEqual(entity['Previous'], 'foo')
        self.assertEqual(entity['Index'], -1)

        entity['Example Attribute'] = 'hohoho'
        self.assertEqual(entity['Example Attribute'], 'hohoho')
        self.assertEqual(entity['Other Thing'], 'hohoho')
        self.assertEqual(entity['Previous'], 'Barry Sheen was the best')
        self.assertEqual(entity['Index'], -1)

        entity['Example Attribute'] = 'nutsack'
        self.assertEqual(entity['Example Attribute'], 'nutsack')
        self.assertEqual(entity['Other Thing'], 'nutsack')
        self.assertEqual(entity['Previous'], 'hohoho')
        self.assertEqual(entity['Index'], -1)


        entity['Test Array'] = 'false; false; true'
        self.assertEqual(entity['Test Array'], [False, False, True])
        self.assertEqual(entity['Previous Array'], [])
        self.assertEqual(entity['Index'], -1)

        entity['Test Array'][1] = True
        self.assertEqual(entity['Test Array'].toList(), [False, True, True])
        self.assertEqual(entity['Previous Array'].toList(), [False, False, True])
        self.assertEqual(entity['Index'], 1)

        entity['Test Array'][0] = True
        self.assertEqual(entity['Test Array'].toList(), [True, True, True])
        self.assertEqual(entity['Previous Array'].toList(), [False, True, True])
        self.assertEqual(entity['Index'], 0)

        entity['Test Array'] = 'false; false; false'
        self.assertEqual(entity['Test Array'].toList(), [False, False, False])
        self.assertEqual(entity['Previous Array'].toList(), [True, True, True])
        self.assertEqual(entity['Index'], -1)


if __name__ == "__main__":
    PyscalTestProgram()

