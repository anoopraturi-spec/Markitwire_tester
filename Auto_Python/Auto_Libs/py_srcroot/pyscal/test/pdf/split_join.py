#! /usr/bin/env python

"""Test for Split and Join
"""

import _pyscal
import pyscal
import pyscal.factoryplus
from pyscal.test import PyscalTestProgram, PyscalTestCase

fw = pyscal.factoryplus.FactoriesWrapper()

import os
import sys

class MyTestClass(PyscalTestCase):

    def testSomething(self):

        fw.factories.typeFactory.CreateEntityTypeFromString("""\
name: TestEntity;1
type: Product Type

string: Dummy
{
}

! Array value
string: Default Fixed Rates
{
    maximum cardinality: 999
    sorted: false
}

function: ToArray(string delimiter): string[]
{
    {Default Fixed Rates} := Split({Dummy}, delimiter);
    {Default Fixed Rates}
}

function: ToString(string delimiter): string
{
    {Dummy} := Join({Default Fixed Rates}, delimiter);
    {Dummy}
}
""", True)

        entity = pyscal.Entity('TestEntity;1', fw.factories)

        entity['Dummy'] = 'foo,bar,baz'
        self.assertEqual(entity.ToArray(','), ['foo', 'bar', 'baz'])
        self.assertEqual(entity['Default Fixed Rates'], ['foo', 'bar', 'baz'])

        self.assertEqual(entity.ToArray(''), ['foo,bar,baz',])
        self.assertEqual(entity['Default Fixed Rates'], ['foo,bar,baz',])

        self.assertEqual(entity.ToArray('ba'), ['foo,', 'r,', 'z'])
        self.assertEqual(entity['Default Fixed Rates'], ['foo,', 'r,', 'z'])

        entity['Dummy'] = ''
        self.assertEqual(entity.ToArray(','), [])
        self.assertEqual(entity['Default Fixed Rates'], [])

        # Multi-char seperators are supported
        entity['Dummy'] = 'Mark Pascal is a really great programming language! We all love it'
        # This only kind of works, if you accept the fact that pooscal strips the string
        # array elements
        #self.assertEqual(entity.ToArray('al'), ['Mark Pasc', ' is a re', 'ly great programming language! We ', 'l love it'])
        self.assertEqual(entity.ToArray('al'), ['Mark Pasc', 'is a re', 'ly great programming language! We', 'l love it'])
        self.assertEqual(entity['Default Fixed Rates'], ['Mark Pasc', 'is a re', 'ly great programming language! We', 'l love it'])

        entity['Default Fixed Rates'] = 'foo;bar;baz'
        self.assertEqual(entity.ToString('|'), 'foo|bar|baz')
        self.assertEqual(entity['Dummy'], 'foo|bar|baz')

        # PDF has difficulty telling empty strings from null
        entity['Default Fixed Rates'] = ''
        self.assertEqual(entity.ToString(','), None)
        self.assertEqual(entity['Dummy'], None)

        entity['Default Fixed Rates'] = 'foo'
        self.assertEqual(entity.ToString('|'), 'foo')
        self.assertEqual(entity['Dummy'], 'foo')

        # Multi-char Join
        entity['Default Fixed Rates'] = 'foo;bar;baz'
        self.assertEqual(entity.ToString('xyz'), 'fooxyzbarxyzbaz')
        self.assertEqual(entity['Dummy'], 'fooxyzbarxyzbaz')


if __name__ == "__main__":
    PyscalTestProgram()

