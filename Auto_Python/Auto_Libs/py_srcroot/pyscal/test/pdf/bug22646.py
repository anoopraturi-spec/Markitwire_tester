#! /usr/bin/env python

"""Testing integer arithmetic for reasonably big integers (>= 2^31)"""

import _pyscal
import pyscal
import pyscal.factoryplus
from pyscal.test import PyscalTestProgram, PyscalTestCase

fw = pyscal.factoryplus.FactoriesWrapper()

fw.factories.typeFactory.CreateEntityTypeFromString("""\
name: TestEntity;1
type: Product Type

function: Sum(numeric(0) v1; numeric(0) v2) : numeric(0)
{
    v1 + v2
}

function: Mult(numeric(0) v1; numeric(0) v2) : numeric(0)
{
    v1 * v2
}

function: Diff(numeric(0) v1; numeric(0) v2) : numeric(0)
{
    v1 - v2
}

function: Floor(numeric(-1) v) : numeric(0)
{
    numeric(0) q := v;
    q

}

function: LessThan(numeric(0) v1; numeric(-1) v2) : boolean
{
    v1 < v2
}

function: GreaterThan(numeric(0) v1; numeric(-1) v2) : boolean
{
    v1 > v2
}

numeric: Dummy
{
    decimal places: 0
}

""", True)

entity = pyscal.Entity('TestEntity;1', fw.factories)

# 2^31
v = 2147483648

class Bug22646(PyscalTestCase):

    def testAdd(self):
        self.assertEqual(entity.Sum(v, v), v+v)

    def testMult(self):
        self.assertEqual(entity.Mult(v, v), v*v)

    def testDiff(self):
        self.assertEqual(entity.Diff(v, v-1), 1)

    def testAttribute(self):
        entity['Dummy'] = v*2
        self.assertEqual(entity['Dummy'], v*2)

    def testFloor(self):
        # floor function return value is not used
        # which is why the use of a new variable in the body of the function
        # cannot put the comment there because string entity type does not
        # understand comments
        vAndABit = v + .1
        self.assertEqual(entity.Floor(vAndABit), v)

    def testLessThan(self):
        self.assert_(not entity.LessThan(v, .01))

    def testGreaterThan(self):
        self.assert_(entity.GreaterThan(v, .01))

if __name__ == "__main__":
    PyscalTestProgram()

