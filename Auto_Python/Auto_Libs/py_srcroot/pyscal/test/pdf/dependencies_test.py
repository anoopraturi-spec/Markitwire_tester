#! /usr/bin/env python

"""Test script for entity dependencies, i.e. 'dependent on', 'calculation functions' and friends"""

import _pyscal
from pyscal.util import *
import pyscal.factoryplus
from pyscal.test import PyscalTestProgram, PyscalTestCase

fw = pyscal.factoryplus.FactoriesWrapper()

# Allow creation of overflow attributes, since our example contains names not used elsewhere
pyscal.setCfg('PDF/AllowOverflowAttributes=y')

class DependencyTesterBase(PyscalTestCase):

    def createEntity(self, name, entity_string):
        """Create self.entity"""
        fw.factories.typeFactory.CreateEntityTypeFromString(entity_string, True)
        self.entity = pyscal.Entity(name, fw.factories)

    def checkAttrib(self, attrib, value):
        self.assertEqual(self.entity[attrib], value)

class Test_SimpleDependencies(DependencyTesterBase):

    def setUp(self):

        self.createEntity('DependentEntity;1', r"""\
name: DependentEntity;1
type: Product Type

string: A
{
}

string: B
{
    dependent on: A
    calculation function: \\
        if {A} == null then "zero"
        else if {A} == 'one' then 'two'
        else if {A} == 'two' then 'three'
        else 'unknown'
    //
}
""")

    def test_1(self):

        self.checkAttrib('A', None)
        self.checkAttrib('B', None)

        self.entity['A'] = 'foo'
        self.checkAttrib('A', 'foo')
        self.checkAttrib('B', 'unknown')

        self.entity['A'] = 'one'
        self.checkAttrib('A', 'one')
        self.checkAttrib('B', 'two')

class Test_CircularDependencyTest(DependencyTesterBase):

    def setUp(self):

        self.createEntity('DependentEntity;2', r"""\
name: DependentEntity;2
type: Product Type

string: A
{
    dependent on: C
    calculation function: {C} + 'x'
}

string: B
{
    dependent on: A
    calculation function: {A} + 'x'
}

string: C
{
    ! The asterisk in front of B means stop propagating changes
    dependent on: *B
    calculation function: {B} + 'x'
}
""")

    def test_1(self):

        self.checkAttrib('A', None)
        self.checkAttrib('B', None)
        self.checkAttrib('C', None)

        # Setting A now would cause an infinite circular update
        # except for the 'stopper' asterisk in C's 'dependent on'
        # property. A, B and C will get updated once but A's
        # dependency on C will not cause an update.
        self.entity['A'] = 'x'
        self.checkAttrib('A', 'x')
        self.checkAttrib('B', 'xx')
        self.checkAttrib('C', 'xxx')

    def test_update_B(self):

        # Update B
        # A won't get an update as C has a stopper
        self.entity['B'] = 'x'
        self.checkAttrib('B', 'x')
        self.checkAttrib('C', 'xx')
        self.checkAttrib('A', None)

    def test_update_C(self):

        # Updating C iteslf will cause A, B and C to get updated
        self.entity['C'] = 'x'
        self.checkAttrib('A', 'xx')
        self.checkAttrib('B', 'xxx')
        self.checkAttrib('C', 'xxxx')

class Test_TriggerTest(DependencyTesterBase):

    def setUp(self):

        self.createEntity('DependentEntity;3', r"""\
name: DependentEntity;3
type: Product Type

string: A
{
    dependent on: B
    calculation function: $TRIGGER
}

string: B
{
    dependent on: C
    calculation function: $TRIGGER
}

string: C
{
    dependent on: C
    calculation function: $TRIGGER
}

""")

    def test_change_B(self):

        # If B changes, A sees B as the trigger
        self.entity['B'] = 'foo'
        self.checkAttrib('A', 'B')

    def test_change_C(self):

        # If C changes, B sees $TRIGGER=C but A sees $TRIGGER=B
        self.entity['C'] = 'foo'
        self.checkAttrib('B', 'C')
        self.checkAttrib('A', 'B')

        # C sees itself as its own trigger
        #
        self.checkAttrib('C', 'C')

if __name__ == "__main__":
    PyscalTestProgram()

