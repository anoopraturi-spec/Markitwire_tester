#! /usr/bin/env python

"""Skeleton of test for some piece of PDF/pooscal functionality
"""

import _pyscal
import pyscal
import pyscal.factoryplus
from pyscal.test import PyscalTestProgram, PyscalTestCase

fw = pyscal.factoryplus.FactoriesWrapper()

class MyTestClass(PyscalTestCase):

    def testSomething(self):

        fw.factories.typeFactory.CreateEntityTypeFromString("""\
name: TestEntity;1
type: Product Type

string: Dummy
{
}

datetime: Additional Field 11
{
}

function: SomeFn: datetime[]
{
    datetime retval[];

    switch {Dummy}
        case 'fred':
            retval.append({Additional Field 11})
    end;

    retval
}

""", True)

        entity = pyscal.Entity('TestEntity;1', fw.factories)

        entity['Dummy'] = 'fred'

        retval = entity.SomeFn()
        self.assertEqual(len(retval), 1)

if __name__ == "__main__":
    PyscalTestProgram()

