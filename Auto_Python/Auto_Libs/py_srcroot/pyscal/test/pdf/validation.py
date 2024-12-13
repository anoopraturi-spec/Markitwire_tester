#! /usr/bin/env python

"""Tests PDF validation """

import pyscal
import _pyscal
import pyscal.factoryplus
from pyscal.test import PyscalTestProgram, PyscalTestCase
import re

fw = pyscal.factoryplus.FactoriesWrapper()

class MyTestClass(PyscalTestCase):

    def createEntity(self, typeName, entityString):
        fw.factories.typeFactory.CreateEntityTypeFromString(entityString, True)
        return pyscal.Entity(typeName, fw.factories)

    def assertFailure(self, pattern, result):

        stat = result[0]
        messages = result[1]
        self.assertEqual(_pyscal.ES_Error, stat)
        self.assertTrue(re.search(pattern, messages[0]))


    def testBug26777(self):

        entity = self.createEntity('TestEntity;1', """\
name: TestEntity;1
type: Product Type

numeric: Bond Amount 1
{
    decimal places: 3
    minimum places: 0
    minimum: 0.000
    rules: MinimumValueRule
}

rule: MinimumValueRule
{
    expression: {Bond Amount 1} >= 0.001
    message: Bond Amount 1 must be >= 0.001
}
""")

        entity['Bond Amount 1'] = 0
        self.assertEqual((_pyscal.ES_Error, [u'Bond Amount 1 must be >= 0.001']), entity.validateAttribute('Bond Amount 1'))

        entity['Bond Amount 1'] = "0.004"
        self.assertEqual((_pyscal.ES_NoError, []), entity.validateAttribute('Bond Amount 1'))

        entity['Bond Amount 1'] = 0.002
        self.assertEqual((_pyscal.ES_NoError, []), entity.validateAttribute('Bond Amount 1'))

        # TODO: Uncomment this test - which currently fails on linux/solaris
#       entity['Bond Amount 1'] = 0.001
#       self.assertEqual((_pyscal.ES_NoError, []), entity.validateAttribute('Bond Amount 1'))

    def testMultipleOf(self):

        entity = self.createEntity('TestEntity2;1', """\
name: TestEntity2;1
type: Product Type

numeric: Bond Amount 1
{
    multiple: 2
}
""")

        for evenNumber in 0, 2, 4, 100:
            entity['Bond Amount 1'] = evenNumber
            self.assertEqual((_pyscal.ES_NoError, []), entity.validate())
            self.assertEqual((_pyscal.ES_NoError, []), entity.validateAttribute('Bond Amount 1'))

        for oddNumber in 1, 3, 9, 101:
            entity['Bond Amount 1'] = oddNumber
            self.assertEqual((_pyscal.ES_Error, [u'Bond Amount 1 must be a multiple of 2.00.']), entity.validate())
            self.assertEqual((_pyscal.ES_Error, [u'Bond Amount 1 must be a multiple of 2.00.']), entity.validateAttribute('Bond Amount 1'))

    def testMinimumBound(self):

        entity = self.createEntity('TestEntity3;1', """\
name: TestEntity3;1
type: Product Type

datetime: 1st Fixed Period Start Date
{
}

datetime: 1st Float Period Start Date
{
    minimum bound: 1st Fixed Period Start Date
}
""")

        entity['1st Fixed Period Start Date'] = '10 Jan 2000'

        for date in '11 Jan 2000', '10 Jan 2000':
            entity['1st Float Period Start Date'] = date
            self.assertEqual((_pyscal.ES_NoError, []), entity.validate())
            self.assertEqual((_pyscal.ES_NoError, []), entity.validateAttribute('1st Float Period Start Date'))

        for badDate in '9 Jan 2000', '10 Jan 1999':
            entity['1st Float Period Start Date'] = badDate
            self.assertFailure(".* must not be less than .*", entity.validate())
            self.assertFailure(".* must not be less than .*", entity.validateAttribute('1st Float Period Start Date'))

    def testRules(self):

        entity = self.createEntity('TestEntity4;1', """\
name: TestEntity4;1
type: Product Type

numeric: Bond Amount 1
{
}

numeric: Bond Amount 2
{
}

numeric: Fixed Amount
{
    rules: ImportantRule; FlexibleRule
}

rule: ImportantRule
{
    expression: {Bond Amount 1} + {Bond Amount 2} < {Fixed Amount}
    message: Fixed Amount must be greater then the sum of Bond Amount 1 and Bond Amount 2
    severity: Error
}

rule: FlexibleRule
{
    expression: {Fixed Amount} < 9
    message: Ideally, Fixed Amount would be less than 9
    severity: Warning
}
""")

        entity['Bond Amount 1'] = 10
        entity['Bond Amount 2'] = 10
        entity['Fixed Amount'] = 5

        self.assertEqual((_pyscal.ES_Error, [u'Fixed Amount must be greater then the sum of Bond Amount 1 and Bond Amount 2']), entity.validate())

        entity['Fixed Amount'] = 21

        self.assertEqual((_pyscal.ES_Warning, [u'Ideally, Fixed Amount would be less than 9']), entity.validate())

        entity['Bond Amount 1'] = 1
        entity['Bond Amount 2'] = 2
        entity['Fixed Amount'] = 5

        self.assertEqual((_pyscal.ES_NoError, []), entity.validate())

if __name__ == "__main__":
    PyscalTestProgram()

