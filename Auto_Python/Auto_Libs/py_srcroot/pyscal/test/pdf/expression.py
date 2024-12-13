import _pyscal
import pyscal
import pyscal.factoryplus
from pyscal.test import PyscalTestProgram, PyscalTestCase

fw = pyscal.factoryplus.FactoriesWrapper()

mockEntityTypeStr = """
name: MockEntity;1
type: Product Type

boolean: Dummy
{
    default: false
}

function: func1(numeric(2) x; numeric(2) y) : numeric
{
    x / y
}
function: func2(numeric(0) x; numeric(0) y) : numeric
{
    x / y
}
#define:@AMacroFunction()={Dummy} == false
function: callAMacroFunction(): boolean
{
    @AMacroFunction()
}

! Null booleans
boolean: Additional Field 51
{
    maximum cardinality: 1
}

boolean: Additional Field 52
{
    maximum cardinality: 1
}

boolean: Additional Field 53
{
    volatile: total
    calculation function: {Additional Field 51} or {Additional Field 52}
}

boolean: Additional Field 54
{
    maximum cardinality: 10
}

! MWDEV-20129
money: Notional
{
    default: 12000000
}
money: Premium Payment Amount
{
    default: 12M
}
money: Additional Payment 2
{
       default: 0
}
money: Additional Payment 3
{
       default: 0
}
money: Additional Payment 4
{
       default: 0
}
string: Additional Field 1
{
       default: 12000000
}
string: Additional Field 2
{
       default: 12M
}

! Functions for testing null arrays/array parameters
function: TestParam(datetime param[]) : boolean
{
    param[1]
}

function: TestNestedParam(datetime param[]) : boolean
{
    numeric(-1) days := DayDiff(\"10 Jan 2000\", param[1])
}

function: TestNestedParamVarIndent(datetime param[]) : boolean
{
    numeric(0) i := 3;
    numeric(-1) days := DayDiff(\"10 Jan 2000\", param[i])
}
"""

class TestExpressions(PyscalTestCase):
    """ Contains test cases for mark pascal expressions.  """

    mockEntityType = fw.factories.typeFactory.CreateEntityTypeFromString(mockEntityTypeStr, True)
    entity = pyscal.Entity('MockEntity;1', fw.factories)

    def testLogicalOps(self):
        """ Test for the pooscal optimisation of logical operations """
        tobool = lambda x: str(x).lower()
        # Constant propagation
        for a, b in ((True, True), (True, False), (False, True), (False, False)):
            self.assertEqual(self.entity.evaluate('%s and %s' % (tobool(a), tobool(b))), a and b)
            self.assertEqual(self.entity.evaluate('%s or %s' % (tobool(a), tobool(b))), a or b)
            self.assertEqual(self.entity.evaluate('not %s' % (tobool(a))), not a)
            self.assertEqual(self.entity.evaluate('not not %s' % (tobool(a))), not not a)

        # Dead code elimination
        self.assertEqual(self.entity.evaluate('{Dummy} := true; {Dummy} and true'), True)
        self.assertEqual(self.entity.evaluate('{Dummy} := true; {Dummy} and false'), False)
        self.assertEqual(self.entity.evaluate('{Dummy} := true; true and {Dummy}'), True)
        self.assertEqual(self.entity.evaluate('{Dummy} := true; false and {Dummy}'), False)

        self.assertEqual(self.entity.evaluate('{Dummy} := false; {Dummy} and true'), False)
        self.assertEqual(self.entity.evaluate('{Dummy} := false; {Dummy} and false'), False)
        self.assertEqual(self.entity.evaluate('{Dummy} := false; true and {Dummy}'), False)
        self.assertEqual(self.entity.evaluate('{Dummy} := false; false and {Dummy}'), False)

        self.assertEqual(self.entity.evaluate('{Dummy} := true; {Dummy} or true'), True)
        self.assertEqual(self.entity.evaluate('{Dummy} := true; {Dummy} or false'), True)
        self.assertEqual(self.entity.evaluate('{Dummy} := true; true or {Dummy}'), True)
        self.assertEqual(self.entity.evaluate('{Dummy} := true; false or {Dummy}'), True)

        self.assertEqual(self.entity.evaluate('{Dummy} := false; {Dummy} or true'), True)
        self.assertEqual(self.entity.evaluate('{Dummy} := false; {Dummy} or false'), False)
        self.assertEqual(self.entity.evaluate('{Dummy} := false; true or {Dummy}'), True)
        self.assertEqual(self.entity.evaluate('{Dummy} := false; false or {Dummy}'), False)

    def testEqualExpressions(self):
        # A rare case that only affects cached expressions: if the text
        # of an expression is identical, but the types that are declared
        # before it is called are not, then they cannot share the same
        # cached representation, since the one that was compiled first
        # would determine the types of declaration nodes held in the tree.
        self.assertEqual(self.entity.evaluate('func1(11, 5)'), 2.2)
        self.assertEqual(self.entity.evaluate('func2(11, 5)'), 2)

    def testAMacroFunction(self):
        # Verify that macros can include braces and thus can be used to
        # replace no-arg functions by effectively 'inlining' them
        self.assertNotEqual(str(self.entity.entityType).find('{Dummy} == false'), -1)
        self.assertEqual(self.entity.evaluate('callAMacroFunction()'), True)

    def testMoney(self):
        # This test was originally intended for MWDEV-20129, but actually the change in that particular bug
        # does not fix the situation here. We can sometimes use 12M to represent 12 million in money but
        # not everywhere. A new enhancement will be introduced to either fix this or completely remove Money
        # In the meantime, this does check that what we do support in Money works as it intends, and any
        # future attempt to fix the problem will already have some tests in place to ensure we don't break
        # things that work at the same time.
        notional = self.entity.evaluate('{Notional}')
        self.assertEqual(self.entity.evaluate('money(2) foo := {Premium Payment Amount}'), notional)
        self.assertEqual(self.entity.evaluate('{Additional Payment 2} := 12000000'), notional)
        self.assertEqual(self.entity.evaluate('{Additional Payment 3} := {Additional Field 1}'), notional)
        self.assertEqual(self.entity.evaluate('{Additional Payment 4} := {Additional Field 2}'), notional)

    def testQuoting(self):
        """ Test that quotes withing expressions work as expected """
        self.assertEqual(self.entity.evaluate("\"foo\""), "foo")
        self.assertEqual(self.entity.evaluate("'foo'"), "foo")
        self.assertEqual(self.entity.evaluate("\"'foo'\""), "'foo'")
        self.assertEqual(self.entity.evaluate("'\"foo\"'"), "\"foo\"")
        self.assertEqual(self.entity.evaluate("'\"\"foo'"), "\"\"foo")
        self.assertEqual(self.entity.evaluate("'\"''foo\"'"), "\"'foo\"")
        self.assertEqual(self.entity.evaluate("\"''foo\""), "''foo")
        self.assertEqual(self.entity.evaluate("\"\"\"foo\""), "\"foo")

    def testNullComparisons(self):
        """ MWDEV-17293 - Check that null comparisons work as expected """
        self.assertEqual(self.entity.evaluate('null == null'), True)
        self.assertEqual(self.entity.evaluate('null != null'), False)
        # Comparing boolean attrs to null is caught at compile time
        self.assertRaises(RuntimeError, lambda: self.entity.evaluate('{Additional Field 53} == null'))
        self.assertRaises(RuntimeError, lambda: self.entity.evaluate('{Additional Field 53} != null'))
        # Verify that logical expressions with null boolean attrs return true or false
        self.assertEqual(self.entity.evaluate('not {Additional Field 53}'), True)

    def testNullOps(self):
        """ Check various operations on nulls """
        self.assertEqual(self.entity.evaluate('numeric(2) c := 100 / null'), None)  # x / null == null
        self.assertEqual(self.entity.evaluate('numeric(2) c := null / 100'), None)  # null / x == null
        self.assertEqual(self.entity.evaluate('numeric(2) c := null / null'), None) # null / null == null
        self.assertEqual(self.entity.evaluate('numeric(2) c := 100 * null'), None)  # x * null == null
        self.assertEqual(self.entity.evaluate('numeric(2) c := null * 100'), None)  # null * x == null
        self.assertEqual(self.entity.evaluate('numeric(2) c := null * null'), None) # null * null == null
        self.assertEqual(self.entity.evaluate('numeric(2) c := null + null'), None) # null + null == null
        self.assertEqual(self.entity.evaluate('numeric(2) c := null + 100'), '100') # null + x == x - WTF?
        self.assertEqual(self.entity.evaluate('numeric(2) c := 100 + null'), '100') # x + null == x - WTF?
        self.assertEqual(self.entity.evaluate('numeric(2) c := null - null'), None) # null - null == null
        self.assertEqual(self.entity.evaluate('numeric(2) c := null - 100'), None)  # null - x == null
        self.assertEqual(self.entity.evaluate('numeric(2) c := 100 - null'), '100') # x - null == x : Not symmetric w/null -x
        self.assertEqual(self.entity.evaluate('numeric(2) c := - null'), None)      # - null == null
        self.assertEqual(self.entity.evaluate('numeric(2) c := Max(100, -100, null)'), None) # max() -> null
        self.assertEqual(self.entity.evaluate('numeric(2) c := Min(100, -100, null)'), None) # min() -> null

    def testBoolArrayNull(self):
        """ MWDEV-20599 - Incorrect handling of boolean defaulting """
        self.assertEqual(self.entity.evaluate('boolean n[]; n', convert=False).IsNull(), True)
        self.assertEqual(self.entity.evaluate('boolean n[]; n := false; n'), [False])
        self.assertEqual(self.entity.evaluate('boolean n[]; n := false; n', convert=False).AsBool(), False)

    def testNullArrays(self):
        """ Test that all kinds of arrays are initially null in local variables """
        types = ['money(2)', 'numeric(2)', 'datetime', 'duration', 'string', 'rate(2)', 'boolean', 'link(MockEntity)']
        for t in types:
            self.assertEqual(self.entity.evaluate(t + ' n[]; n == null'), True)
            self.assertEqual(self.entity.evaluate(t + ' n[]; n != null'), False)
            self.assertEqual(self.entity.evaluate(t + ' n[]; n.size'), 0)
            # Check resizing works correctly
            self.assertEqual(self.entity.evaluate(t + ' n[]; n.resize 2; n.size == 2'), True)
            # Assigning null to a non-empty array resets it back to zero size
            self.assertEqual(self.entity.evaluate(t + ' n[]; n := null ; n.size'), 0)
            # Check that array types throw when an invalid index is dereferenced.
            for bad_deref in ['string x := n[1]', 'string x; x == n[1]', 'string x; DayDiff(x, n[1])',
                              'TestParam(n)', 'TestNestedParam(n)', 'TestNestedParamVarIndent(n)']:
                self.assertRaises(RuntimeError, lambda: self.entity.evaluate(t + ' n[]; ' + bad_deref))

    def testAndOrBroken(self):
        """Confirm that mark pascal does not conform to the ordinary precedence rule of 'and' binding more tightly than 'or'.
        The rules you expect are:
        true or true and false
        = true or (true and false)
        = true or false
        = true
        but in mark pascal 'or' and 'and' have the same precedence and are left associative so:
        true or true and false
        = (true or true) and false
        = true and false
        = false

        That's nice.
        """
        self.assertEqual(self.entity.evaluate('true or true and false'), False)

    def testNotPrecedence(self):
        """ Check that the precedence of 'not' in pooscal follows every other programming language """
        self.assertEqual(self.entity.evaluate('not false and true'), True)
        self.assertEqual(self.entity.evaluate('not true or true'), True)

if __name__ == "__main__":
    PyscalTestProgram()
