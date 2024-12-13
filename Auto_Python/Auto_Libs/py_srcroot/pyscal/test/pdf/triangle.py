#! /usr/bin/env python

"""Example of three-way switch or latch as required by bug29775

The problem is to have three interdependent attributes such that you can enter values into
any two of them and have the third calculated. To make this work without spurious rounding
behaviour in pooscal you need to make one of the attributes read-only once the other two have
been set. This effectively sets an entry mode, which can then be cleared by blanking out
the value from either of the editable attributes. Implementing it is a little bit fiddly.

Another potential pitfall is that pooscal is potentially sensitive to the order of the attributes
in the template definition, just to add to the fun.
"""

import _pyscal
import pyscal
import pyscal.factoryplus
from pyscal.test import PyscalTestProgram, PyscalTestCase

fw = pyscal.factoryplus.FactoriesWrapper()

# Allow creation of overflow attributes, since our example contains names not used elsewhere
pyscal.setCfg('PDF/AllowOverflowAttributes=y')

# http://snippets.dzone.com/posts/show/753
def all_perms(str):
    if len(str) <=1:
        yield str
    else:
        for perm in all_perms(str[1:]):
            for i in range(len(perm)+1):
                yield perm[:i] + str[0:1] + perm[i:]

attrMap = {
'Calculated': r"""
string: Calculated
{
    dependent on: Foo; Bar; Baz
    calculation function: \\

        ! Blank or -anything means unlocked
        if {Calculated} <> "" and Ascii({Calculated}) <> 45 then
        begin
            if {Foo} <> null and {Bar} <> null and {Baz} <> null then
            begin
                ! All three attributes are set, so the locked attributes doesn't change
                ! however the attributes only depend on {Calculated} so to propagate
                ! changes the value toggles from XYZ to *XYZ and back again.
                if {Calculated} == "Foo" then
                    "*Foo"
                else if {Calculated} == "*Foo" then
                    "Foo"
                else if {Calculated} == "Bar" then
                    "*Bar"
                else if {Calculated} == "*Bar" then
                    "Bar"
                else if {Calculated} == "Baz" then
                    "*Baz"
                else if {Calculated} == "*Baz" then
                    "Baz"
                else
                    {Calculated}
            end
            else
            begin
                ! An attribute has been cleared, unlock the attributes
                !
                ! Due to another workaround there may or may not be a leading
                ! asterix, which we want to remove
                if Ascii({Calculated}) == 42 then
                    '-' + SubString({Calculated}, 1)
                else
                    "-" + {Calculated}
            end
        end
        else if {Foo} <> null and {Bar} <> null then
            "Baz"
        else if {Bar} <> null and {Baz} <> null then
            "Foo"
        else if {Foo} <> null and {Baz} <> null then
            "Bar"
        else
            ""
    //
}
""",

'Foo': r"""
numeric: Foo
{
    dependent on: Calculated
    calculation function: \\
        if {Calculated} == "-Foo" then
            null
        else if {Calculated} <> 'Foo' then
            {Foo}
        else
            if {Bar} and {Baz} then {Bar} * {Baz} else {Foo}
    //
    enabled if: {Calculated} <> "Foo" and {Calculated} <> "*Foo"
}
""",
'Bar': r"""
numeric: Bar
{
    dependent on: Calculated
    calculation function: \\
        if {Calculated} == "-Bar" then
            null
        else if {Calculated} <> 'Bar' then
            {Bar}
        else
            if {Foo} and {Baz} then {Foo} / {Baz} else {Bar}
    //
    enabled if: {Calculated} <> "Bar" and {Calculated} <> "*Bar"
}
""",
'Baz': r"""
numeric: Baz
{
    dependent on: Calculated
    calculation function: \\
        if {Calculated} == "-Baz" then
            null
        else if {Calculated} <> 'Baz' then
            {Baz}
        else
            if {Foo} and {Bar} then {Foo} / {Bar} else {Baz}
        //
    enabled if: {Calculated} <> "Baz" and {Calculated} <> "*Baz"
}
"""
}

class MyTestClass(PyscalTestCase):

    def testSomething(self):

        # Generate all possible permutations of attribute definition order, this
        # can affect things believe it or not
        i = 0
        for perm in all_perms(['Calculated', 'Foo', 'Bar', 'Baz']):
            i  = i + 1
            typeName = 'TestEntity%i;1' % i
            typeString = 'name: %s\ntype: Product Type\n' % typeName

            for attr in perm:
                typeString += attrMap[attr]

            fw.factories.typeFactory.CreateEntityTypeFromString(typeString, True)
            entity = pyscal.Entity(typeName, fw.factories)

            def checkEnabledness(locked=None):
                for attr in 'Foo', 'Bar', 'Baz':
                    if locked == attr:
                        self.assert_(not entity.isEnabled(attr))
                    else:
                        self.assert_(entity.isEnabled(attr), attr + ' not enabled')

            # Set Bar and Baz, lock down Foo
            checkEnabledness(None)
            entity['Bar'] = 3.0
            checkEnabledness(None)
            entity['Baz'] = 7.0
            self.assertEqual(entity['Calculated'], '*Foo')
            checkEnabledness('Foo')
            self.assertEqual(entity['Foo'], 21.0)
            self.assertEqual(entity['Bar'], 3.0)
            self.assertEqual(entity['Baz'], 7.0)
            self.assertEqual(entity['Calculated'], '*Foo')

            # Change the editable {Bar}. Only {Foo} should recalculate
            entity['Bar'] = 3.5
            self.assertEqual(entity['Bar'], 3.5)
            self.assertEqual(entity['Baz'], 7.0)
            self.assertAlmostEqual(entity['Foo'], entity['Bar'] * entity['Baz'], 1)
            checkEnabledness('Foo')

            # Change the editable {Baz}. Only {Foo} should recalculate
            entity['Baz'] = 5.6
            self.assertEqual(entity['Bar'], 3.5)
            self.assertEqual(entity['Baz'], 5.6)
            self.assertAlmostEqual(entity['Foo'], entity['Bar'] * entity['Baz'], 1)
            checkEnabledness('Foo')

            # Clear Bar, unlocks Foo
            entity['Bar'] = None
            self.assertEqual(entity['Calculated'], None)
            checkEnabledness(None)

            # Set Foo, lock down Bar
            entity['Foo'] = 10.0
            self.assertAlmostEqual(entity['Bar'], entity['Foo']/entity['Baz'], 1)
            checkEnabledness('Bar')

            # Change the editable {Baz}. Only {Bar} should recalculate
            entity['Baz'] = 7.0
            self.assertEqual(entity['Baz'], 7.0)
            self.assertEqual(entity['Foo'], 10.0)
            self.assertAlmostEqual(entity['Bar'], entity['Foo'] / entity['Baz'], 1)
            checkEnabledness('Bar')

            # Unlock
            entity['Foo'] = None
            checkEnabledness(None)
            self.assertEqual(entity['Bar'], None)

if __name__ == "__main__":
    PyscalTestProgram()

