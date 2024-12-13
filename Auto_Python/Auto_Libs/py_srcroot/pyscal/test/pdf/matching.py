#! /usr/bin/env python

"""Skeleton of test for some piece of PDF/pooscal functionality
"""

import pyscal
import _pyscal
import pyscal.factoryplus
from pyscal.test import PyscalTestProgram, PyscalTestCase

fw = pyscal.factoryplus.FactoriesWrapper()

# Allow creation of overflow attributes, since our example contains names not used elsewhere
pyscal.setCfg('PDF/AllowOverflowAttributes=y')

class MyTestClass(PyscalTestCase):

    def testSomething(self):

        fw.factories.typeFactory.CreateEntityTypeFromString(r"""\
name: TestEntity;1
type: Product Type

string: Originator
{
    reset in clone: true
    relevant: false
    system: true
}

string: Recipient
{
    calculation function: AllocateGuid()
    initial calculated: true
    reset in clone: true
    relevant: false
    system: true
}

string: No Match Properties
{
    default: foo
}

string: Only Match Score No Expression
{
    default: foo
    match score: 5
}

string: Match Score And Expression
{
    default: foo
    match score: 2
    match score expression: 3
}

string: Simple Expression Only
{
    default: foo
    match score expression: 69
}

numeric: Complicated Expression
{
    match score expression: \\
        link(TestEntity) other := GetEnv("__OTHER_ENTITY");
        other.{Complicated Expression} + {Complicated Expression}
    //
}

""", True)

        entity1 = pyscal.Entity('TestEntity;1', fw.factories)
        entity2 = pyscal.Entity('TestEntity;1', fw.factories)
        entity1['Originator'] = str(entity1.sideId)
        entity2['Originator'] = str(entity2.sideId)

        # 1 is the default
        attr = entity1.entityType.FindAttribute('No Match Properties')
        self.assertEqual(attr.GetMatchScore(entity1.entity, entity1.sideId, entity2.entity, entity2.sideId), 1)

        # match score expression is optional
        attr = entity1.entityType.FindAttribute('Only Match Score No Expression')
        self.assertEqual(attr.GetMatchScore(entity1.entity, entity1.sideId, entity2.entity, entity2.sideId), 5)

        # match score expression trumps match score
        attr = entity1.entityType.FindAttribute('Match Score And Expression')
        self.assertEqual(attr.GetMatchScore(entity1.entity, entity1.sideId, entity2.entity, entity2.sideId), 3)

        attr = entity1.entityType.FindAttribute('Simple Expression Only')
        self.assertEqual(attr.GetMatchScore(entity1.entity, entity1.sideId, entity2.entity, entity2.sideId), 69)

        entity1['Complicated Expression'] = 1
        entity2['Complicated Expression'] = 2
        attr = entity1.entityType.FindAttribute('Complicated Expression')
        self.assertEqual(attr.GetMatchScore(entity1.entity, entity1.sideId, entity2.entity, entity2.sideId), 1 + 2)

        entity1['Complicated Expression'] = 11
        self.assertEqual(attr.GetMatchScore(entity1.entity, entity1.sideId, entity2.entity, entity2.sideId), 11 + 2)

        # PDF Matcher
        matcher = _pyscal.Matcher(entity1.entity, entity1.sideId, entity2.entity, entity2.sideId)
        self.assertEqual(matcher.GetTotalScore(), 13)
        self.assertEqual(matcher.GetPossibleScore(), 91)
        self.assertAlmostEqual((91-13)/91.0, matcher.GetMatchPercentage()/100.0, 1)
        mismatches = [mismatch for mismatch in matcher.Mismatches]
        self.assertEqual(len(mismatches), 1)
        self.assertEqual(mismatches[0].GetPrompt(), 'Complicated Expression')

if __name__ == "__main__":
    PyscalTestProgram()

