import _pyscal
import pyscal
import unittest
from lxml import objectify
import pyscal.factoryplus

from pyscal.test import PyscalTestProgram, PyscalTestCase

fw = pyscal.factoryplus.FactoriesWrapper()

typeName = 'ThanScope;1'
typeDef = """
name: ThanScope;1
type: Product Type

string: Originator
{
    default: 0123456789ABCDEF0123456789ABCDEF
}

string: Recipient
{
    default: 0123456789ABCDEF0123456789ABCDEF
}

string: Contract State
{
    default: New
}

function: dupParams(string dup; string dup; string overwritten): string
{
    string overwriter := 'Oops';

    overwritten;
}

function: eval(): string
{
    string dup := '';
    string dup := '';

    string overwritten := 'original';

    Evaluate("string overwriter := 'changed'; overwritten")
}
"""


def dbg(x):
    print x
    return x


def setSWMLDir(d):
    """We're going to be generating SWML using different starting
    files. The only way to do this is to use different subdirectories
    as the SWML/repository."""


class ThanScope(PyscalTestCase):
    """MWDEV-39442 - than:scope local variables overwrite each other
    (breaks HKMA). See the bug for full gory details."""

    @classmethod
    def setUpClass(cls):
        pyscal.setCfg("SWML/repository=py_srcroot/pyscal/test/bugs/thanScope")

        fw.factories.typeFactory.CreateEntityTypeFromString(typeDef, True)
        cls.entity = pyscal.Entity(typeName, fw.factories)
        #
        # Generate a blob of XML for the tests to look at.
        #
        cls.xml = objectify.fromstring(cls.entity.generateSWML())

    def testFunParams(self):
        """Test that duplicate parameters in function decls don't
        cause the same problem."""
        self.assertEqual(
            self.entity.evaluate("dupParams('', '', 'original')"),
            "original")

    def testDuplicates(self):
        #
        # Duplicate variable declarations should be initialised from
        # the later declaration.
        #
        self.assertEqual(self.xml.dups.duplicate, "2nd")
        #
        # See swml.template.xml to see why these asserts make sense.
        #
        self.assertEqual(self.xml.dups.right, self.xml.dups.wrong)

    def testIfs(self):
        #
        # See swml.template.xml to see why these asserts make sense.
        #
        self.assertEqual(self.xml.dups.right, self.xml.dups.wrong)

    def testXXGenerateFromCache(self):
        ThanScope.xml = objectify.fromstring(self.entity.generateSWML())

        self.testDuplicates()
        self.testIfs()


if __name__ == "__main__":
    PyscalTestProgram()
