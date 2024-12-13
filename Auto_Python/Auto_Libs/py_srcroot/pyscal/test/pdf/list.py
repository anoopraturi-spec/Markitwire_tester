import _pyscal
import pyscal
import pyscal.factoryplus
from pyscal.test import PyscalTestProgram, PyscalTestCase

fw = pyscal.factoryplus.FactoriesWrapper()

# Allow creation of overflow attributes, since our example contains names not used elsewhere
pyscal.setCfg('PDF/AllowOverflowAttributes=y')

entityTypeStr = """\
name: My Entity Type;1
type: Product Type
final: true
overlay: Odd Numbers 1
overlays complete: true

string: Overlay
{
}

list: Numbers
{
    extended properties: ordinal; ten more
    value: One
    {
        description: 1
        data: numero uno; number one; the man
        ordinal: first
        ten more: 11
    }

    value: Two
    {
        description: 2
        data: sometimes means poo
        ordinal: second
        ten more: 12
    }

    value: Three
    {
        description: 3
        ordinal: third
        ten more: 13
    }

    value: Four
    {
        description: 4
        ordinal: fourth
        ten more: 14
    }

    value: Five
    {
        description: 5
        ordinal: fifth
        ten more: 15
    }

    value: Six
    {
        description: 6
        data: I am not a number, I am a free man!
        ordinal: sixth
        ten more: 16
    }
}

numeric: List Size
{
    volatile: total
    calculation function: ListSize("{Numbers}")
}

string: Data 2
{
    volatile: total
    initial calculated: true
    calculation function: ListData("{Numbers}", "Two")
}

string: Ordinal 3
{
    volatile: total
    initial calculated: true
    calculation function: ListProperty("{Numbers}", "Three", "ordinal")
}

boolean: List Contains 4
{
    volatile: total
    initial calculated: true
    calculation function: ListContains("{Numbers}", "Four")
}

numeric: Ten More Than 5
{
    volatile: total
    initial calculated: true
    calculation function: ListProperty("{Numbers}", "Five", "ten more")
}

string: Data 6
{
    volatile: total
    calculation function: ListData("{Numbers}", "Six")
}
"""

entityTypeDiff_Odd = """\
entity type difference: Odd Numbers 1;1
type: SwapsWire Template
base: My Entity Type
description: Diff1
applies if: {Overlay} = "Odd"

list: Numbers
{
    extended properties: cardinal; ordinal; favourite number
    value: One
    {
        cardinal: ONE
        ordinal: FIRST
    }

    value: Two
    {
        deleted: true
    }

    value: Three
    {
        cardinal: THREE
        ordinal: THIRD
    }

    value: Four
    {
        deleted: true
    }

    value: Five
    {
        cardinal: FIVE
        ordinal: FIFTH
    }

    value: Six
    {
        deleted: true
        data: has been brainwashed
    }

    value: Seven
    {
        description: 7
        data: SEVEN
        cardinal: SEVEN
        ordinal: SEVENTH
        ten more: 17
        favourite number: true
    }
}

string: Cardinal 3
{
    volatile: total
    initial calculated: true
    calculation function: ListProperty("{Numbers}", "Three", "cardinal")
}

boolean: Fav 3
{
    volatile: total
    initial calculated: true
    calculation function: not not ListProperty("{Numbers}", "Three", "favourite number")
}

string: Cardinal 7
{
    volatile: total
    initial calculated: true
    calculation function: ListProperty("{Numbers}", "Seven", "cardinal")
}

boolean: Fav 7
{
    volatile: total
    initial calculated: true
    calculation function: not not ListProperty("{Numbers}", "Seven", "favourite number")
}

string: Ordinal 7
{
    volatile: total
    initial calculated: true
    calculation function: ListProperty("{Numbers}", "Seven", "ordinal")
}

numeric: Ten More Than 7
{
    volatile: total
    initial calculated: true
    calculation function: ListProperty("{Numbers}", "Seven", "ten more")
}
"""

entityType2Str = """\
name: My Entity Type 2;1
type: Product Type
final: true

list: Some Values
{
    value: AAAAA
    {
        description: AAAAA Desc
        participant: 000000000000000000000000000AAAAA
        data: AAAAA Data
    }
    value: BBBBB
    {
        description: BBBBB Desc
        participant: 000000000000000000000000000BBBBB
        data: BBBBB Data
    }
    value: DELETED
    {
        description: DELETED Desc
        participant: 00000000000000000000000000000001
        data: DELETED Data
        deleted: true
    }
    value: CCCCC
    {
        description: CCCCC Desc
        participant: 000000000000000000000000000CCCCC
        data: CCCCC Data
    }
    value: DDDDD
    {
        description: DDDDD Desc
        participant: 000000000000000000000000000DDDDD
        data: DDDDD Data
    }
    value: No Data
    {
        description: No Data Desc
    }
    value: No Description
    {
        data: No Description Data
    }
}
list: One Item
{
    value: AAAAA
    {
        description: AAAAA Desc
    }
}
list: One Deleted Item
{
    value: AAAAA
    {
        description: AAAAA Desc
        deleted: true
    }
}
function: ListToStringToString(string s): string
{
    s
}
function: ListToArrayToString(string l[]): string
{
    l
}
string: A String
{
    default: ""
}
"""

numbers = {
    1: ('One', '1'),
    2: ('Two', '2'),
    3: ('Three', '3'),
    4: ('Four', '4'),
    5: ('Five', '5'),
    6: ('Six', '6'),
    7: ('Seven', '7'),
    }

class TestList(PyscalTestCase):

    def checkList(self, expected, list):
        expected = [numbers[elem] for elem in expected]
        list = filter(lambda elem: not elem.IsDeleted(), list)
        self.assertEqual(expected, [(elem.GetName(), elem.GetDescription()) for elem in list])

    def testList(self):

        fw.factories.typeFactory.CreateEntityTypeFromString(entityTypeStr, True)
        fw.factories.typeFactory.CreateEntityTypeDiffFromString(entityTypeDiff_Odd, True)

        entity = pyscal.Entity('My Entity Type;1', fw.factories)

        # No overlays
        self.checkList([1, 2, 3, 4, 5, 6], entity.entityType.FindList('Numbers', True).Values)

        # Test 'ListProperty()' function
        self.assertEqual(entity['Ordinal 3'], 'third')
        self.assertEqual(entity['Ten More Than 5'], 15)
        self.assertEqual(entity['List Size'], 6)
        self.assertEqual(entity['List Contains 4'], True)
        self.assertEqual(entity['Data 2'], 'sometimes means poo')
        self.assertEqual(entity['Data 6'], 'I am not a number, I am a free man!')

        ## Apply 'Odd' overlay
        entity['Overlay'] = 'Odd'
        entity.nextButton()
        self.checkList([1, 3, 5, 7], entity.entityType.FindList('Numbers', True).Values)
        self.assertEqual(entity['List Size'], 4)

        # Now it gets silly - how can this be consistent with the 'ListSize' ?
        self.assertEqual(entity['List Contains 4'], True)           # this is insane, 4 should have been deleted
        self.assertEqual(entity['Data 2'], 'sometimes means poo')   # this is insane, it should have been deleted along with its data
        self.assertEqual(entity['Data 6'], 'has been brainwashed')  # this is even more insane, the deleted item has been changed!

        # Test 'ListProperty()' function with overlays
        self.assertEqual(entity['Ordinal 3'], 'THIRD')
        self.assertEqual(entity['Cardinal 3'], 'THREE')
        self.assertEqual(entity['Fav 3'], False)
        self.assertEqual(entity['Ten More Than 5'], 15)
        self.assertEqual(entity['Ordinal 7'], 'SEVENTH')
        self.assertEqual(entity['Cardinal 7'], 'SEVEN')
        self.assertEqual(entity['Ten More Than 7'], 17)
        self.assertEqual(entity['Fav 7'], True)

    def testListFunctions(self):

        fw.factories.typeFactory.CreateEntityTypeFromString(entityType2Str, True)
        entity = pyscal.Entity('My Entity Type 2;1', fw.factories)

        # ListSize() does not count deleted items
        self.assertEqual(entity.evaluate('ListSize("{Some Values}")'), 6)
        #  ListSize() of an empty string is 1. WTF
        self.assertEqual(entity.evaluate('ListSize("")'), 1)
        # ListSize(foo) > 0 is optimised to not ListEmpty(foo)
        self.assertEqual(entity.evaluate('ListSize("{Some Values}") > 0'), True)

        # ListEmpty does count deleted items
        self.assertEqual(entity.evaluate('ListEmpty("{One Item}")'), False)
        self.assertEqual(entity.evaluate('ListEmpty("{One Deleted Item}")'), True)
        # ListEmpty works on string lists too
        self.assertEqual(entity.evaluate('ListEmpty("")'), True)
        self.assertEqual(entity.evaluate('ListEmpty("foo")'), False)

        # Converting a list to a string variable gives a blank string, no error,
        self.assertEqual(entity.evaluate('string s := {Some Values}; s'), None)
        self.assertEqual(entity.evaluate('string s := {Some Values}; ListToStringToString(s)'), None)
        self.assertEqual(entity.evaluate('string s := {Some Values}; ListToArrayToString(s)'), [])

        def checkCases(func, param, results):
            # Test 3 cases of list functions: 1) Named list 2) Explicit list values
            # 3) A combination - as each of these cases has a different implementation
            if type(results) not in (list, tuple):
                results = [results] * 3
            for i, case in ((0, '{Some Values}'),
                            (1, 'AAAAA::AAAAA Desc;BBBBB::BBBBB Desc;CCCCC::CCCCC Desc;DDDDD::DDDDD Desc'),
                            (2, '{Some Values};ZZZZZ')):
                self.assertEqual(entity.evaluate('%s("%s", "%s")' % (func, case, param)), results[i])

        # Existing values should be found.
        searchValues = ('AAAAA', 'BBBBB', 'CCCCC', 'DDDDD')
        b0rkedValues = ('AAAAA', 'BBBBB', 'DELETED', 'CCCCC')

        for i in xrange(len(searchValues)):
            p = searchValues[i]
            checkCases('ListContains', p, (True, False, True))
            checkCases('ListDescription', p, p + ' Desc')
            checkCases('ListData', p, (p + ' Data', None, p + ' Data'))
            checkCases('ListIndex', p, i)
            checkCases('ListElement', str(i), (b0rkedValues[i], p, p)) # FIXME: Broken
            checkCases('ListItemAt', str(i), p)
            prefix = '000000000000000000000000000'
            checkCases('ListParticipant', p, (prefix + p, None, prefix + p))

        # Get data with no data
        checkCases('ListData', 'No data', (None, None, None))
        # Get description with no description
        checkCases('ListDescription', 'No Description', ('No Description', None, 'No Description'))

        # Negative tests
        checkCases('ListContains', 'NOT_THERE', False)
        checkCases('ListDescription', 'NOT_THERE', None)
        checkCases('ListData', 'NOT_THERE', None)
        checkCases('ListIndex', 'NOT_THERE', -1)
        checkCases('ListElement', '-1', None)
        checkCases('ListElement', '7', None)
        checkCases('ListParticipant', 'NOT_THERE', None)

        # Deleted items
        checkCases('ListContains', 'DELETED', (True, False, False)) # FIXME: Broken
        checkCases('ListDescription', 'DELETED', ('DELETED Desc', None, None)) # FIXME: Broken
        checkCases('ListData', 'DELETED', ('DELETED Data', None, None)) # FIXME: Broken
        checkCases('ListIndex', 'DELETED', -1)
        checkCases('ListElement', 2, ('DELETED', 'CCCCC', 'CCCCC')) # Broken: Use ListItemAt instead
        checkCases('ListParticipant', 'DELETED', ('00000000000000000000000000000001', None , None)) # FIXME: Broken

        # Test the 'fast switch' idiom of using inlined lists,
        # these are optimised to const switches by the pooscal compiler.
        prologue = 'string lookup := "1::one;2::two;3::three"; '
        for k, v in {'1':'one', '2':'two', '3':'three'}.iteritems():
            self.assertEqual(entity.evaluate(prologue + 'ListDescription(lookup, "%s")' % k), v)

        # If the looked up item is not there, null is returned
        self.assertEqual(entity.evaluate(prologue + 'ListDescription(lookup, "4")'), None)
        # So IsNull() provides a defaulting mechanism for the switch
        self.assertEqual(entity.evaluate(prologue + 'IsNull(ListDescription(lookup, "4"), "default")'), 'default')

if __name__ == "__main__":
    PyscalTestProgram()
