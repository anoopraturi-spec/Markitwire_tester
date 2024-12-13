import _pyscal
import pyscal
import pyscal.factoryplus
from pyscal.test import PyscalTestProgram, PyscalTestCase

fw = pyscal.factoryplus.FactoriesWrapper()

# Allow creation of overflow attributes, since our example contains names not used elsewhere
pyscal.setCfg('PDF/AllowOverflowAttributes=y')

mockEntityTypeStr = """
name: MockEntity;1
type: Product Type

function: Upper(string s): string
{
    ! Don't actually upper case, so we can test that the native version is called instead
    s
}

function: testExecuteFunction(): string
{
    MEVID() + $MYSIDE + GetEnv('Env1')
}
function: testExecuteFunction2(string arg1; string arg2): string
{
    MEVID() + $MYSIDE + arg1 + arg2
}

datetime: Dummy
{
    volatile: calculated
    calculation function: ParseDate(\"30 Jan 2001\")
}

function: Overridden(): string
{
    'Foobar
}
function: Overridden(): string
{
    'NotFoobar'
}

numeric: 0 dp
{
    decimal places: 0
}

numeric: 1 dp
{
    decimal places: 1
}

numeric: 2 dp
{
    decimal places: 2
}

numeric: 3 dp
{
    decimal places: 3
}

numeric: 4 dp
{
    decimal places: 4
}

numeric: 5 dp
{
    decimal places: 5
}

numeric: 6 dp
{
    decimal places: 6
}

numeric: 7 dp
{
    decimal places: 7
}

numeric: 3 dp array
{
    decimal places: 3
    minimum cardinality: 1
    maximum cardinality: 10
}
"""

class TestFunctions(PyscalTestCase):
    """ Contains test cases for mark pascal functions.  """

    mockEntityType = fw.factories.typeFactory.CreateEntityTypeFromString(mockEntityTypeStr, True)
    entity = pyscal.Entity('MockEntity;1', fw.factories)

    def testOverrideNative(self):
        """ Ensure that overriding a native (C++) function calls the template version """
        # Note that this is actually the opposite behaviour to what we want. Ideally,
        # the C++ function would be preferred, which would mean we could add C++ versions
        # at will to speed up recalculations. As it stands, we have to add the C++
        # version, then wait until all clients support it before removing the template
        # version.
        self.assertEqual(self.entity.evaluate('Upper("foo")'), 'foo')

    def testOverridden(self):
        """ Ensure that a function overridden later in the same file works as expected """
        self.assertEqual(self.entity.evaluate('Overridden()'), 'NotFoobar')

    def testDuration(self):
        """ MWDEV-21732 - Test that durations are assignable to other duration units """
        for unit in ['d', 'm', 'y']:
            self.assertEqual(self.entity.evaluate('Duration("0%s") == "0d"' % unit), True)

    def testExecute(self):
        dvh = str(self.entity.versionId) + str(self.entity.sideId)
        self.assertEqual(self.entity.evaluate('Execute("testExecuteFunction", MEVID(), $MYSIDE, "")'), dvh)
        self.assertEqual(self.entity.evaluate('Execute("testExecuteFunction", MEVID(), $MYSIDE, "Env1;Value1")'), dvh + 'Value1')
        self.assertEqual(self.entity.evaluate('Execute("testExecuteFunction2", MEVID(), $MYSIDE, "", "foo", "bar")'), dvh + 'foobar')
        self.assertEqual(self.entity.evaluate('Execute("no_such_function", MEVID(), $MYSIDE, "", "foo", "bar")'), None)
        self.assertRaises(RuntimeError, lambda: self.entity.evaluate('Execute("not_enough_args", MEVID(), $MYSIDE)'))

    def testFormatBasisPoint(self):
        # The old bug
        self.assertEqual(self.entity.evaluate('{3 dp} := "3.123"; FormatNumber({3 dp} / 10000)'), '0')
        self.assertEqual(self.entity.evaluate('{3 dp} := "3.123"; FormatNumber({3 dp} / 10000.000000)'), '0.000312')
        # The old Workaround
        self.assertEqual(self.entity.evaluate('{3 dp} := "3.123"; FormatNumber({3 dp} / 10000.0000000)'), '0.0003123')

        # FormatBasisPoint uses the same logic as FormatPercentage, so these tests should be enough
        self.assertEqual(self.entity.evaluate('{3 dp} := "0.000"; FormatBasisPoint({3 dp})'), '0')
        self.assertEqual(self.entity.evaluate('{3 dp} := "1.000"; FormatBasisPoint({3 dp})'), '0.0001')
        self.assertEqual(self.entity.evaluate('{3 dp} := "3.123"; FormatBasisPoint({3 dp})'), '0.0003123')
        self.assertEqual(self.entity.evaluate('{7 dp} := "3.1234567"; FormatBasisPoint({7 dp})'), '0.00031234567')

    def testFormatNumber(self):
        for value, expected in [('0',       '0'),
                                ('1',       '1'),
                                ('2.1',     '2.1'),
                                ('1,234.1', '1234.1'),
                                ('2.0',     '2'),
                                ('3.00',    '3'),
                                ('3.01',    '3.01'),
                                ('0',       '0'),
                                ('.',       None),
                                ('.0',      None),
                                ('2M',      '2000000'),
                                ('3B',      '3000000000')]:
            self.assertEqual(self.entity.evaluate('FormatNumber("%s")' % value), expected)

        # Fractional 'M' & 'B' values are not supported
        self.assertRaises(RuntimeError, lambda: self.entity.evaluate('FormatNumber("1.2M")'))
        self.assertRaises(RuntimeError, lambda: self.entity.evaluate('FormatNumber("2.5B")'))

    def testFormatPercentage(self):
        # The old way percentages are formatted is by dividing the attribute value by 100.00...0 and calling
        # FormatNumber on the result. The requirement for the trailing zeros is due to a bug in pdf_lib around
        # decimal places and division. If not enough trailing zeros are specified, the result gets truncated.
        # this looks uncanny and can lead to trouble if the precision of an attribute is increased but the
        # change is not reflected in the call. FormatPercentage solves this.

        # The old bug
        self.assertEqual(self.entity.evaluate('{6 dp} := "3.123456"; FormatNumber({6 dp}/100)'),          '0.031235')
        self.assertEqual(self.entity.evaluate('{6 dp} := "3.123456"; FormatNumber({6 dp}/100.000)'),      '0.031235')
        self.assertEqual(self.entity.evaluate('{6 dp} := "3.123456"; FormatNumber({6 dp}/100.000000)'),   '0.031235')
        self.assertEqual(self.entity.evaluate('{6 dp} := "3.123456"; FormatNumber({6 dp}/100.0000000)'),  '0.0312346') # dp + 1 zero
        # The old workaround
        self.assertEqual(self.entity.evaluate('{6 dp} := "3.123456"; FormatNumber({6 dp}/100.00000000)'), '0.03123456') # dp + 2 zeros

        for attr, value, expected in [('0 dp', '0', '0'),
                                      ('0 dp', '1', '0.01'),
                                      ('1 dp', '2.0', '0.02'),
                                      ('1 dp', '2.1', '0.021'),
                                      ('2 dp', '2.10', '0.021'),
                                      ('2 dp', '2.12', '0.0212'),
                                      ('3 dp', '2.120', '0.0212'),
                                      ('3 dp', '2.123', '0.02123'),
                                      ('4 dp', '2.1230', '0.02123'),
                                      ('4 dp', '2.1234', '0.021234'),
                                      ('5 dp', '2.12340', '0.021234'),
                                      ('5 dp', '2.12345', '0.0212345'),
                                      ('6 dp', '2.123450', '0.0212345'),
                                      ('6 dp', '2.123456', '0.02123456'),
                                      ('0 dp', '10', '0.1'),
                                      ('0 dp', '11', '0.11'),
                                      ('1 dp', '20.0', '0.2'),
                                      ('1 dp', '20.1', '0.201'),
                                      ('2 dp', '20.10', '0.201'),
                                      ('2 dp', '20.12', '0.2012'),
                                      ('3 dp', '20.120', '0.2012'),
                                      ('3 dp', '20.123', '0.20123'),
                                      ('4 dp', '20.1230', '0.20123'),
                                      ('4 dp', '20.1234', '0.201234'),
                                      ('5 dp', '20.12340', '0.201234'),
                                      ('5 dp', '20.12345', '0.2012345'),
                                      ('6 dp', '20.123450', '0.2012345'),
                                      ('6 dp', '20.123456', '0.20123456'),
                                      ('0 dp', '100', '1'),
                                      ('0 dp', '101', '1.01'),
                                      ('1 dp', '120.0', '1.2'),
                                      ('1 dp', '120.1', '1.201'),
                                      ('2 dp', '120.10', '1.201'),
                                      ('2 dp', '120.12', '1.2012'),
                                      ('3 dp', '120.120', '1.2012'),
                                      ('3 dp', '120.123', '1.20123'),
                                      ('4 dp', '120.1230', '1.20123'),
                                      ('4 dp', '120.1234', '1.201234'),
                                      ('5 dp', '120.12340', '1.201234'),
                                      ('5 dp', '120.12345', '1.2012345'),
                                      ('6 dp', '120.123450', '1.2012345'),
                                      ('6 dp', '120.123456', '1.20123456'),
                                      ('7 dp', '0.0000000', '0'),
                                      ('7 dp', '2.0000000', '0.02'),
                                      ('7 dp', '2.1000000', '0.021'),
                                      ('7 dp', '2.1200000', '0.0212'),
                                      ('7 dp', '2.1230000', '0.02123'),
                                      ('7 dp', '2.1234000', '0.021234'),
                                      ('7 dp', '2.1234500', '0.0212345'),
                                      ('7 dp', '2.1234560', '0.02123456'),
                                      ('7 dp', '2.1234567', '0.021234567'),
                                      ('7 dp', '20.0000000', '0.2'),
                                      ('7 dp', '21.0000000', '0.21'),
                                      ('7 dp', '21.1000000', '0.211'),
                                      ('7 dp', '21.1200000', '0.2112'),
                                      ('7 dp', '21.1230000', '0.21123'),
                                      ('7 dp', '21.1234000', '0.211234'),
                                      ('7 dp', '21.1234500', '0.2112345'),
                                      ('7 dp', '21.1234560', '0.21123456'),
                                      ('7 dp', '21.1234567', '0.211234567'),
                                      ('7 dp', '120.0000000', '1.2'),
                                      ('7 dp', '121.0000000', '1.21'),
                                      ('7 dp', '121.1000000', '1.211'),
                                      ('7 dp', '121.1200000', '1.2112'),
                                      ('7 dp', '121.1230000', '1.21123'),
                                      ('7 dp', '121.1234000', '1.211234'),
                                      ('7 dp', '121.1234500', '1.2112345'),
                                      ('7 dp', '121.1234560', '1.21123456'),
                                      ('7 dp', '121.1234567', '1.211234567')]:
            # The workaround, e.g. {2 dp} := "0.12"; FormatNumber({2 dp} / 100.000000000)
            expr = '{%s} := %s; FormatNumber({%s} / 100.000000000)' % (attr, value, attr)
            self.assertEqual(self.entity.evaluate(expr), expected)
            # The new method, e.g. {2 dp} := "0.12"; FormatPercentage({2 dp})
            expr = '{%s} := %s; FormatPercentage({%s})' % (attr, value, attr)
            self.assertEqual(self.entity.evaluate(expr), expected)

        # Test the optional parameter which specifies the number of places to use.
        self.assertEqual(self.entity.evaluate('{6 dp} := "3.123456"; FormatPercentage({6 dp},"C",3)'), '0.031')
        self.assertEqual(self.entity.evaluate('{6 dp} := "3.123456"; FormatPercentage({6 dp},"C","6 dp")'), '0.03123456')

        # Check it throws if 1st parameter type is not numeric and no 3d parameter is passed.
        # FieldElement is declared as a string function which means that the number of decimal places returned is -1
        expr = '{3 dp array} := "1.123; 2.123; 3.123"; FormatPercentage(FieldElement("3 dp array", 1))'
        self.assertRaises(RuntimeError, lambda: self.entity.evaluate(expr))

        # Check it's fine when 1st parameter type is not numeric and third param is passed a valid attribute name
        expr = '{3 dp array} := "1.123; 2.123; 3.123"; FormatPercentage(FieldElement("3 dp array", 1), "C", "3 dp array")'
        self.assertEqual(self.entity.evaluate(expr), '0.02123')

        # Check it throws when 1st parameter type is not numeric and third param is passed an invalid attribute name
        expr = '{3 dp array} := "1.123; 2.123; 3.123"; FormatPercentage(FieldElement("3 dp array", 1), "C", "invalid name")'
        self.assertRaises(RuntimeError, lambda: self.entity.evaluate(expr))

        # Check that the array operator on a numeric array works fine without the need for the third parameter
        expr = '{3 dp array} := "1.123; 2.123; 3.123"; FormatPercentage({3 dp array}[1])'
        self.assertEqual(self.entity.evaluate(expr), '0.02123')

        # Test the optional 4th parameter which specifies whether to strip trailing zeroes or not (default is true)
        self.assertEqual(self.entity.evaluate('{6 dp} := "87.10"; FormatPercentage({6 dp}, "C", 6, false)'), '0.871000')

    def testFormatTime(self):
        for value, expected in [('11:12:13',   '11:12:13'),
                                ('16:17:18',   '16:17:18'),
                                ('12am',       '00:00:00'),
                                ('3am',        '03:00:00'),
                                ('12pm',       '12:00:00'),
                                ('3.10pm'    , '15:10:00'),
                                ('12.10am',    '00:10:00'),
                                ('3.10am',     '03:10:00'),
                                ('12.10pm',    '12:10:00'),
                                ('3.10pm',     '15:10:00'),
                                ('3:10pm',     '15:10:00'),
                                ('12:10am',    '00:10:00'),
                                ('3:10am',     '03:10:00'),
                                ('12:10pm',    '12:10:00'),
                                ('3:10pm',     '15:10:00'),
                                ('12noon',     '12:00:00'),
                                ('12midnight', '00:00:00')]:
            self.assertEqual(self.entity.evaluate('FormatTime("%s")' % value), expected)

    def testGetEnv(self):
        kwFuncMap = { '#': 'GetEnv', '@': 'GetEnvNum', '?': 'GetEnvBool' }
        class expectThrow(object):
            pass
        def checkKWFunc(prologue, kw, var, expected):
            # Check both the keyword and function versions of GetEnv calls
            if type(expected) not in (list, tuple):
                expected = [expected] * 3
            for i, expr in ((0, '%s%s' % (kw, var)), (1, '%s("%s")' % (kwFuncMap[kw], var))):
                if isinstance(expected[i], expectThrow):
                    self.assertRaises(RuntimeError, lambda: self.entity.evaluate(prologue + expr))
                else:
                    self.assertEqual(self.entity.evaluate(prologue + expr), expected[i])

        # GetEnv
        # With no such environment variable set, returns null
        checkKWFunc('', '#', 'i', None)
        # With env var set, returns string value
        checkKWFunc('SetEnv("i", "Foobar");', '#', 'i', 'Foobar')
        # +/1 integers
        checkKWFunc('SetEnv("i", 1);', '#', 'i', '1')
        checkKWFunc('SetEnv("i", -1);', '#', 'i', '-1')
        # +/1 doubles
        checkKWFunc('SetEnv("i", 1.23);', '#', 'i', '1.23')
        checkKWFunc('SetEnv("i", -1.23);', '#', 'i', '-1.23')
        # true/false booleans
        checkKWFunc('SetEnv("i", true);', '#', 'i', 'true')
        checkKWFunc('SetEnv("i", false);', '#', 'i', 'false')
        # Strings are not stripped of whitespace
        checkKWFunc('SetEnv("i", " ");', '#', 'i', ' ')

        # GetEnvNum
        # With no such environment variable set, Throws
        checkKWFunc('', '@', 'i', expectThrow())
        # With env var set, returns numeric value
        checkKWFunc('SetEnv("i", "1");', '@', 'i', 1)
        checkKWFunc('SetEnv("i", "-1");', '@', 'i', -1)
        # When set to a double value, keyword returns the numeric while func returns an int.
        # Conclusion: Dont use @/GetEnvNum for non-integer values
        checkKWFunc('SetEnv("i", "1.23");', '@', 'i', (1.23, 1))
        checkKWFunc('SetEnv("i", "-1.23");', '@', 'i', (-1.23, -1))
        # With env var set to non-numeric, throws
        checkKWFunc('SetEnv("i", "foobar");', '@', 'i', expectThrow())

        # GetEnvBool
        # With no such environment variable set, returns a null bool
        checkKWFunc('', '?', 'i', None)
        # With env var set, returns bool value
        checkKWFunc('SetEnv("i", "true");', '?', 'i', True)
        checkKWFunc('SetEnv("i", "false");', '?', 'i', False)
        # With env var set to non-bool value, returns a null bool
        checkKWFunc('SetEnv("i", "tuesday");', '?', 'i', None)
        checkKWFunc('SetEnv("i", "friday");', '?', 'i', None)

    def testGetConfig(self):
        self.assertEqual(self.entity.evaluate('GetConfig("PDP/ServerEntityTypeFactory/refreshInterval", "")'), '-1')
        self.assertEqual(self.entity.evaluate('GetConfig("/foo/nosuchkey", "default value")'), 'default value')

    def testHash(self):
        # Bad hash id is ignored
        self.assertEqual(self.entity.evaluate('HashSet(1, "Foo", "Bar"); HashGet(1, "Foo")'), None)
        self.assertEqual(self.entity.evaluate('HashContains(1, "Foo")'), False)
        # Get/Set
        prologue = 'numeric(0) id := HashCreate(); HashSet(id, "Foo", "Bar"); '
        self.assertEqual(self.entity.evaluate(prologue + 'HashGet(id, "Foo")'), 'Bar')
        # Contains
        self.assertEqual(self.entity.evaluate(prologue + 'HashContains(id, "Foo")'), True)
        self.assertEqual(self.entity.evaluate(prologue + 'HashContains(id, "Baz")'), False)
        # Overwriting
        self.assertEqual(self.entity.evaluate(prologue + 'HashSet(id, "Foo", "Baz"); HashGet(id, "Foo")'), 'Baz')

    def testInStr(self):
        self.assertEqual(self.entity.evaluate('InStr("Foo", "Bar")'), -1)
        self.assertEqual(self.entity.evaluate('InStr("Foo", "Foo")'), 0)
        self.assertEqual(self.entity.evaluate('InStr("FooBar", "Bar")'), 3)
        self.assertEqual(self.entity.evaluate('InStr("FooBar", "oo")'), 1)
        self.assertEqual(self.entity.evaluate('InStr("FooBar", "oo", 1)'), 1)
        self.assertEqual(self.entity.evaluate('InStr("FooBar", "oo", 2)'), -1)

    def testIsNull(self):
        self.assertEqual(self.entity.evaluate('IsNull(null, 100)'), '100')
        self.assertEqual(self.entity.evaluate('IsNull(null, null)'), None)
        self.assertEqual(self.entity.evaluate('IsNull(100, 200)'), 100.0)

    def testIsStrOnly(self):
        isAlnum = 'IsStrOnly("%s", "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ")'
        isAlpha = 'IsStrOnly("%s", "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ")'
        for str, isalnum, isalpha in (('hello', True, True),
                                      ('ABCxyz', True, True),
                                      ('ABC123xyz', True, False),
                                      ('123456', True, False),
                                      ('123,456,789', False, False),
                                      ('Foo!', False, False),
                                      ('Foo123Bar', True, False),
                                      ('123.56', False, False)):
            self.assertEqual(self.entity.evaluate(isAlnum % str), isalnum)
            self.assertEqual(self.entity.evaluate(isAlpha % str), isalpha)

    def testSubString(self):
        self.assertTrue(self.entity.evaluate('SubString("", 0) == ""'))
        self.assertTrue(self.entity.evaluate('SubString("", 1) == ""'))
        self.assertTrue(self.entity.evaluate('SubString("", 1, 2) == ""'))
        self.assertTrue(self.entity.evaluate('SubString("1", 0) == "1"'))
        self.assertTrue(self.entity.evaluate('SubString("1", 0, 2) == "1"'))

    def testTitleCase(self):
        self.assertEqual(self.entity.evaluate('TitleCase("string which needs title case")'), 'String Which Needs Title Case')

if __name__ == "__main__":
    PyscalTestProgram()
