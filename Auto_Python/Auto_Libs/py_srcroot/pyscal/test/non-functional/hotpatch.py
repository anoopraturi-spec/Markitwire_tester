import _pyscal
import pyscal
import pyscal.factoryplus
from pyscal.test import PyscalTestProgram, PyscalTestCase

fw = pyscal.factoryplus.FactoriesWrapper()
id = 1

class TestHotPatching(PyscalTestCase):

    def _createTypes(self, str1, str2):
        etf = fw.factories.typeFactory
        global id
        original = etf.CreateEntityTypeFromString(str1 % id, True)
        id = id + 1
        new = etf.CreateEntityTypeFromString(str2 % id, True)
        id = id + 1
        whyNot = _pyscal.std_vector_string()
        diff = original.IsPatchableWithType(new, whyNot)
        return original, new, diff, whyNot

    def _convertToDiff(self, str):
        base = str.split('\n', 1)[0][len('name: '):]
        str = str.replace('name: ', 'entity type difference: Diff ', 1)
        str = str.replace('\n', '\nbase: %s\n' % base, 1)
        return str.replace('final: true', 'applies if: true\nsequence: 100')

    def _createDiffs(self, diff1, diff2):
        etf = fw.factories.typeFactory
        diff1, diff2 = etf.CreateEntityTypeDiffFromString(diff1, True), etf.CreateEntityTypeDiffFromString(diff2, True)
        whyNot = _pyscal.std_vector_string()
        ret = diff1.IsPatchableWith(diff2, whyNot)
        return diff1, diff2, ret[0], ret[1], whyNot

    def testPatchableProperties(self):
        """ Test patchable EntityType properties """
        entityTypeStr = """name: My Entity Type %%s;1
type: Product Type
%s: %s
final: true

string: Base
{
    values: A;B
}
"""
        def makeEntityTypes(propertyName, value1, value2):
            return self._createTypes(entityTypeStr % (propertyName, value1),
                                     entityTypeStr % (propertyName, value2))

        def makeEntityDiffs(propertyName, value1, value2):
            diff1 = self._convertToDiff(entityTypeStr % (propertyName, value1)) % (id - 2, id -2)
            diff2 = self._convertToDiff(entityTypeStr % (propertyName, value2)) % (id - 1, id -1)
            return self._createDiffs(diff1, diff2)

        cases = (('description', 'foo', 'bar', True),
                 ('classification', 'TRNS', 'PRO', False),
                 ('product name', 'foo', 'bar', False),
                 ('sample parameters', 'Base:A', 'Base:B', True),
                 ('selection parameters', '"Base:" + {A}', '"Base:" + {B}', True),
                 ('selection description', '"foo"', '"bar"', True),
                 ('compatible with', '"foo"', '"bar"', True),
                 ('exercise type', '"foo"', '"bar"', True),
                 ('exercise description', 'foo', 'bar', True),
                 ('novation type', '"foo"', '"bar"', True),
                 ('novation error', '"foo"', '"bar"', True))
        for propertyName, value1, value2, patchable in cases:
            original, new, diff, whyNot = makeEntityTypes(propertyName, value1, value2)
            self.assertEqual(diff is not None, patchable)

            diff1, diff2, ret, changed, whyNot = makeEntityDiffs(propertyName, value1, value2)
            if propertyName == 'classification':
                # For some reason diffs dont contain a classification member, although
                # They do parse the keyword successfully. (of course it makes no sense
                # to override the classification, still it seems odd it can be given).
                continue
            self.assertEqual(ret, patchable)
            if patchable:
                self.assertEqual(changed, True)

    def testPatchableFunctions(self):
        """ Test EntityTypeFunction patchable changes (only the body can be changed/new functions added) """
        def makeEntityTypes(function1, function2):
            entityTypeStr = """name: My Entity Type %%s;1
type: Product Type
final: true
string: Base
{
    values: A;B
}
function: %s
"""
            return self._createTypes(entityTypeStr % function1, entityTypeStr % function2)

        origArgs = 'string arg1; string arg2'
        origRet = 'string'
        origBody = 'arg1 + arg2'

        def makeFunction(name='Foo', args=origArgs, ret=origRet, body=origBody):
            return '%s(%s): %s\n{\n%s\n}\n' % (name, args, ret, body)

        origFn = makeFunction()
        # Functions that change args or return type cannot be patched
        cases = (# Different arg names
                 (origFn, makeFunction(args='string arg1; boolean arg2')),
                 # Different arg count
                 (origFn, makeFunction(args='string arg1')),
                 # Different return type
                 (origFn, makeFunction(ret='boolean')),
                 # Empty body
                 (origFn, makeFunction(body='')))

        for function1, function2 in cases:
            original, new, diff, whyNot = makeEntityTypes(function1, function2)
            self.assertIsNone(diff)

        # Functions that only change the function body can be patched
        original, new, diff, whyNot = makeEntityTypes(origFn, makeFunction(body='arg1'))
        self.assertIsNotNone(diff)

        # Test the function results on the original and new entity, then
        # patch the original entity and verify that the function result changes.
        originalEntity = pyscal.Entity(original.GetNameString(), fw.factories)
        self.assertEqual(originalEntity.evaluate('Foo("a","b")'), 'ab')
        patchedEntity = pyscal.Entity(new.GetNameString(), fw.factories)
        self.assertEqual(patchedEntity.evaluate('Foo("a","b")'), 'a')
        original.PatchWith(new, diff, fw.factories.typeFactory.GetTimeStamp())
        self.assertEqual(originalEntity.evaluate('Foo("a","b")'), 'a')

        # Test adding a new function to the entity type
        original, new, diff, whyNot = makeEntityTypes(origFn, makeFunction(name='Bar'))
        originalEntity = pyscal.Entity(original.GetNameString(), fw.factories)
        original.PatchWith(new, diff, fw.factories.typeFactory.GetTimeStamp())
        self.assertEqual(originalEntity.evaluate('Bar("a","b")'), 'ab')

    def testPatchableLists(self):
        """ Test list patchable changes """
        def makeEntityTypes(list1, list2):
            entityTypeStr = """name: My Entity Type %%s;1
type: Product Type
final: true
string: Base
{
    values: A;B
}
list: %s
"""
            return self._createTypes(entityTypeStr % list1, entityTypeStr % list2)

        def makeList(name, values):
            return name + '\n{\n' + '\n'.join(['value: %s\n{}' % str(v) for v in values]) + '\n}\n'

        # With hotpatching, both static and dynamic lists can now be updated. The only
        # way to test dynamic lists is to either mock the DB or use a DB server factory
        # and poke values into the DB - just test the static list updates for now.
        list1 = makeList('Foo', [1,2,3])
        list2 = makeList('Foo', [1,2,4])
        original, new, diff, whyNot = makeEntityTypes(list1, list2)
        originalEntity = pyscal.Entity(original.GetNameString(), fw.factories)
        self.assertEqual(originalEntity.evaluate('ListContains("{Foo}", 3)'), True)
        self.assertEqual(originalEntity.evaluate('ListContains("{Foo}", 4)'), False)
        original.PatchWith(new, diff, fw.factories.typeFactory.GetTimeStamp())
        self.assertEqual(originalEntity.evaluate('ListContains("{Foo}", 3)'), False)
        self.assertEqual(originalEntity.evaluate('ListContains("{Foo}", 4)'), True)

    def testPatchableRules(self):
        """ Test rule patchable changes """
        def makeEntityTypes(rule1, rule2, name1='Foo', name2='Foo'):
            entityTypeStr = """name: My Entity Type %%s;1
type: Product Type
final: true
string: Base
{
    default: x
    rules: Foo
}
rule: %s
{
    expression: %s
}
"""
            str2 = entityTypeStr % (name2, rule2)
            if name1 != name2:
                str2 = str2 + '\nrule: Foo\n{\nexpression: true\n}\n'
            return self._createTypes(entityTypeStr % (name1, rule1), str2)

        # Test that after patching the rule, the patched entity is no longer valid.
        original, new, diff, whyNot = makeEntityTypes('{Base} == "x"', '{Base} != "x"')
        originalEntity = pyscal.Entity(original.GetNameString(), fw.factories)
        self.assertEqual(_pyscal.ES_NoError, originalEntity.validate()[0])
        original.PatchWith(new, diff, fw.factories.typeFactory.GetTimeStamp())
        self.assertEqual(_pyscal.ES_Error, originalEntity.validate()[0])

        # Add a new rule (albeit unused)
        original, new, diff, whyNot = makeEntityTypes('{Base} == "x"', '{Base} != "x"', name2='Bar')
        originalEntity = pyscal.Entity(original.GetNameString(), fw.factories)
        self.assertEqual(_pyscal.ES_NoError, originalEntity.validate()[0])
        original.PatchWith(new, diff, fw.factories.typeFactory.GetTimeStamp())
        self.assertEqual(_pyscal.ES_NoError, originalEntity.validate()[0])

    def testPatchableAttributes(self):
        """ Test attribute patchable changes """
        entityTypeStr = """name: My Entity Type %%%%s;1
type: Product Type
final: true
function: DummyFunc1(): string
{
    ""
}
function: DummyFunc2(): string
{
    ""
}
string: Dummy
{
    prompt: Dummy
}
string: Dummy Multiplier
{
    prompt: Dummy
}
%s: Base
{
    %%s: %%s
}
"""

        def makeEntityTypes(typ, propertyName, value1, value2):
            typeStr = entityTypeStr % typ
            type1 = typeStr % (propertyName, value1)
            if value1 == '':
                # Use the default if blank, i.e. don't set the property
                type1 = type1.split('\n')
                type1[-3] = 'prompt: base'
                type1 = '\n'.join(type1)

            return self._createTypes(type1, typeStr % (propertyName, value2))

        def makeEntityDiffs(typ, propertyName, value1, value2):
            typeStr = entityTypeStr % typ
            diff1 = self._convertToDiff(typeStr % (propertyName, value1)) % (id - 2, id -2)
            diff2 = self._convertToDiff(typeStr % (propertyName, value2)) % (id - 1, id -1)
            return self._createDiffs(diff1, diff2)

        cases = (('datetime', 'adjustment', 'FOLL', 'NONE', False),
                 ('datetime', 'adjustment', 'NONE', 'FOLL', True),
                 ('datetime', 'format', '%%d %%b %%Y', '%%d %%b %%Y %%H:%%M:%%S', True),
                 ('datetime', 'holiday centre', 'GBLO', 'USNY', True),
                 ('datetime', 'holiday currency', 'USD', 'GBP', True),
                 ('datetime', 'holiday index', 'Dummy', 'Dummy Multiplier', True),
                 ('duration', 'max precision expression', '"d"', '"m"', True),
                 ('duration', 'maximum precision', 'd', 'm', True),
                 ('duration', 'minimum precision', 'd', 'm', True),
                 ('duration', 'minimum precision', 'm', 'd', False),
                 ('duration', 'default', '', '2y', True),
                 ('duration', 'default', '1y', '2y', True),
                 ('duration', 'default', '1y', '', False),
                 ('duration', 'minimum', '1y', '2y', True),
                 ('duration', 'minimum', '', '2y', True),
                 ('duration', 'minimum', '1y', '', False),
                 ('duration', 'maximum', '', '2y', True),
                 ('duration', 'maximum', '1y', '2y', True),
                 ('duration', 'maximum', '1y', '', False),
                 ('boolean',  'default', '', 'true', True),
                 ('boolean',  'default', 'false', 'true', True),
                 ('boolean',  'default', 'false', '', False),
                 ('link',     'back link', 'Dummy', 'Dummy Multiplier', True),
                 ('link',     'side field', 'Dummy', 'Dummy Multiplier', True),
                 ('link',     'type', 'Foo', 'Bar', True),
                 ('link',     'visible to sides', 'Base', 'Dummy', True),
                 ('money',    'currency', 'GBP', 'USD', True),
                 ('money',    'decimal places', '4', '3', True),
                 ('money',    'minimum places', '', '2', True),
                 ('money',    'default', '', '2000', True),
                 ('money',    'default', '1000', '2000', True),
                 ('money',    'default', '1000', '', False),
                 ('money',    'minimum', '1000', '2000', True),
                 ('money',    'minimum', '', '2000', True),
                 ('money',    'minimum', '1000', '', False),
                 ('money',    'maximum', '', '2000', True),
                 ('money',    'maximum', '1000', '2000', True),
                 ('money',    'maximum', '1000', '', False),
                 ('money',    'increment', '', '2000', True),
                 ('money',    'increment', '1000', '2000', True),
                 ('money',    'increment', '1000', '', False),
                 ('money',    'multiple', '', '2000', True),
                 ('money',    'multiple', '1000', '2000', True),
                 ('money',    'multiple', '1000', '', False),
                 ('numeric',  'maximum bound', 'Dummy', 'Dummy Multiplier', True),
                 ('numeric',  'minimum bound', 'Dummy', 'Dummy Multiplier', True),
                 ('numeric',  'minimum places', '', '2', True),
                 ('numeric',  'default', '', '2', True),
                 ('numeric',  'default', '1', '2', True),
                 ('numeric',  'default', '1', '', False),
                 ('numeric',  'minimum', '1', '2', True),
                 ('numeric',  'minimum', '', '2', True),
                 ('numeric',  'minimum', '1', '', False),
                 ('numeric',  'maximum', '', '2', True),
                 ('numeric',  'maximum', '1', '2', True),
                 ('numeric',  'maximum', '1', '', False),
                 ('numeric',  'increment', '1', '2', True),
                 ('numeric',  'increment', '', '2', True),
                 ('numeric',  'increment', '1', '', False),
                 ('numeric',  'multiple', '1', '2', True),
                 ('numeric',  'multiple', '', '2', True),
                 ('numeric',  'multiple', '1', '', False),
                 ('rate',     'decimal places', '4', '3', True),
                 ('rate',     'format', 'decimal', 'fraction', True),
                 ('rate',     'format', 'fraction', 'decimal', False),
                 ('rate',     'default', '0.00001', '999.99999', True),
                 ('rate',     'default', '', '999.99999', True),
                 ('rate',     'default', '0.00001', '', False),
                 ('rate',     'minimum', '0.00001', '999.99999', True),
                 ('rate',     'minimum', '', '999.99999', True),
                 ('rate',     'minimum', '0.00001', '', False),
                 ('rate',     'maximum', '0.00001', '999.99999', True),
                 ('rate',     'maximum', '', '999.99999', True),
                 ('rate',     'maximum', '0.00001', '', False),
                 ('string',   'applicable both', 'false', 'true', True),
                 ('string',   'applicable both', 'true', 'false', False),
                 ('string',   'applicable for side', 'Dummy Multiplier', 'Dummy', True),
                 ('string',   'broker initial is default', 'false', 'true', True),
                 ('string',   'broker initial is default', 'true', 'false', False),
                 ('string',   'broker supplied', 'false', 'true', True),
                 ('string',   'broker supplied', 'true', 'false', False),
                 ('string',   'bumps private version', 'false', 'true', True),
                 ('string',   'bumps private version', 'true', 'false', False),
                 ('string',   'calculation function', 'DummyFunc1()', 'DummyFunc2()', True),
                 ('string',   'case handling', 'Upper', 'Title', True),
                 ('string',   'case sensitive', 'false', 'true', False),
                 ('string',   'case sensitive', 'true', 'false', True),
                 ('string',   'class', 'foo', 'bar', True),
                 ('string',   'csv', 'true', 'false', True),
                 ('string',   'data column', 'foo', 'bar', True),
                 ('string',   'default field', 'Dummy Multiplier', 'Dummy', True),
                 ('string',   'default in overlay', 'false', 'true', True),
                 ('string',   'default in overlay', 'true', 'false', False),
                 ('string',   'default', 'foo', 'bar', True),
                 ('string',   'denormalised column', 'FOO', 'BAR', True),
                 ('string',   'denormalised value', '"foo"', '"bar"', True),
                 ('string',   'elements mandatory', 'false', 'true', True),
                 ('string',   'elements mandatory', 'true', 'false', False),
                 ('string',   'enabled for cancellation', 'false', 'true', True),
                 ('string',   'enabled for cancellation', 'true', 'false', False),
                 ('string',   'enabled for end user', 'false', 'true', True),
                 ('string',   'enabled for end user', 'true', 'false', False),
                 ('string',   'enabled if', 'true', 'false', True),
                 ('string',   'enabler sense', 'true', 'false', True),
                 ('string',   'format', 'foo', 'bar', True),
                 ('string',   'highlight', 'false', 'true', False),
                 ('string',   'highlight', 'true', 'false', True),
                 ('string',   'initial calculated', 'false', 'true', True),
                 ('string',   'initial calculated', 'true', 'false', False),
                 ('string',   'initial is default', 'false', 'true', True),
                 ('string',   'initial is default', 'true', 'false', False),
                 ('string',   'invisible to sides', 'string[] sides; sides', 'string[] foo; foo', True),
                 ('string',   'mandatory if', 'true', 'false', True),
                 ('string',   'mandatory', 'None', 'Ref', True),
                 ('string',   'match score expression', '1', '0', True),
                 ('string',   'match score', '', '2', True),
                 ('string',   'maximum cardinality', '99', '999', True),
                 ('string',   'minimum cardinality', '0', '1', True),
                 ('string',   'maximum length', '', '10', True),
                 ('string',   'minimum length', '', '10', True),
                 ('string',   'on change', 'DummyFunc1()', 'DummyFunc2()', True),
                 ('string',   'on element change', 'DummyFunc1()', 'DummyFunc2()', True),
                 ('string',   'other side prompt', 'foo', 'bar', True),
                 ('string',   'other side short prompt', 'foo', 'bar', True),
                 ('string',   'other side', 'Dummy Multiplier', 'Dummy', True),
                 ('string',   'prompt', 'foo', 'bar', True),
                 ('string',   'recalculate if', 'true', 'false', True),
                 ('string',   'relevant if', 'true', 'false', True),
                 ('string',   'relevant', 'false', 'true', False),
                 ('string',   'relevant', 'true', 'false', True),
                 ('string',   'reset in clone', 'false', 'true', True),
                 ('string',   'reset in clone', 'true', 'false', False),
                 ('string',   'settable by sides', 'string[] sides; sides', 'string[] foo; foo', True),
                 ('string',   'short prompt', 'foo', 'bar', True),
                 ('string',   'show mandatory if', 'true', 'false', True),
                 ('string',   'side field', 'Dummy', 'Dummy Multiplier', True),
                 ('string',   'sorted', 'false', 'true', False),
                 ('string',   'sorted', 'true', 'false', True),
                 ('string',   'system', 'false', 'true', True),
                 ('string',   'system', 'true', 'false', False),
                 ('string',   'user dependent', 'false', 'true', True),
                 ('string',   'user dependent', 'false', 'true', True),
                 ('string',   'user dependent', 'true', 'false', False),
                 ('string',   'user dependent', 'true', 'false', False),
                 ('string',   'values expression', '"A;B"', '"B;C"', True),
                 ('string',   'values', 'A;B', 'B;C', True),
                 ('string',   'volatile', 'true', 'false', False),
                 ('string',   'volatile', 'true', 'very', True),
                 ('string',   'white space', 'Collapse', 'Trim', True))

        for typ, prop, value1, value2, inOutput in cases:
            original, new, diff, whyNot = makeEntityTypes(typ, prop, value1, value2)
            self.assertIsNotNone(diff)

            if value1 != '':
                diff1, diff2, ret, changed, whyNot = makeEntityDiffs(typ, prop, value1, value2)
                # FIXME: Volatility should be changable
                if prop != 'volatile':
                    self.assertTrue(ret)
                    self.assertEqual(changed, True)

            if prop in ['values', 'values expression', 'enabled if', 'enabler sense',
                        'minimum cardinality', 'class', 'match score', 'maximum length',
                        'relevant', 'default']:
                # Check the changes apply correctly (once for each property type/sentinel proprty)
                originalEntity = pyscal.Entity(original.GetNameString(), fw.factories)
                dt = originalEntity.getAttributeDataType('Base')
                if prop == 'values':
                    for v, ret in [('A', _pyscal.ES_NoError), ('C', _pyscal.ES_Error)]:
                        originalEntity['Base'] = v
                        self.assertEqual(ret, originalEntity.validate()[0])
                elif prop == 'values expression':
                    # Validation for dynamic allowable values isn't done
                    # (the c++ states that its too expensive, which probably isn't
                    # true any more).
                    env = _pyscal.ExpressionEnvironment(originalEntity.entity, originalEntity.sideId)
                    self.assertEqual(dt.GetValidValuesStrings(env), ['A','B'])
                elif prop == 'relevant':
                    self.assertEqual(originalEntity.isRelevant('Base'), value1 == 'true')
                elif prop in ['enabled if', 'enabler sense']:
                    self.assertEqual(originalEntity.isEnabled('Base'), True)
                elif prop == 'minimum cardinality':
                    self.assertEqual(dt.GetMinimumCardinality(), 0)
                elif prop == 'class':
                    self.assertEqual(dt.GetClass(), 'foo')
                elif prop == 'match score':
                    self.assertEqual(dt.GetRawMatchScore(), -2)
                elif prop == 'maximum length':
                    self.assertEqual(dt.GetMaximumLength(), 2000)
                elif prop == 'default':
                    def conv(val):
                        if val == '':
                            return None
                        t = {'string': str, 'numeric': float, 'money': float,
                             'duration': str, 'rate': float,
                             'boolean': lambda v: v == 'true'}[typ]
                        return t(val)
                    self.assertEqual(originalEntity['Base'], conv(value1))
                    self.assertEqual(pyscal.Entity(new.GetNameString(), fw.factories)['Base'], conv(value2))

            original.PatchWith(new, diff, fw.factories.typeFactory.GetTimeStamp())

            # Properties are only output when they are not the default
            if prop != 'format':
                found = str(original).find('%s: %s' % (prop, value2)) != -1
                if inOutput:
                    self.assertEqual(found, True)
                else:
                    self.assertEqual(found, False)

            if prop == 'values':
                for v, ret in [('A', _pyscal.ES_Error), ('C', _pyscal.ES_NoError)]:
                    originalEntity['Base'] = v
                    self.assertEqual(ret, originalEntity.validate()[0])
            elif prop == 'values expression':
                env = _pyscal.ExpressionEnvironment(originalEntity.entity, originalEntity.sideId)
                self.assertEqual(dt.GetValidValuesStrings(env), ['B','C'])
            elif prop == 'relevant':
                self.assertEqual(originalEntity.isRelevant('Base'), value2 == 'true')
            elif prop in ['enabled if', 'enabler sense']:
                self.assertEqual(originalEntity.isEnabled('Base'), False)
            elif prop == 'minimum cardinality':
                self.assertEqual(dt.GetMinimumCardinality(), 1)
            elif prop == 'class':
                self.assertEqual(dt.GetClass(), 'bar')
            elif prop == 'match score':
                self.assertEqual(dt.GetRawMatchScore(), 2)
            elif prop == 'maximum length':
                self.assertEqual(dt.GetMaximumLength(), 10)

        # Properties/property values that cannot be hot-patched
        cases = (('string', 'unilateral', 'true', 'false'),      # Unilateral to bilatera
                 ('string', 'unilateral', 'false', 'true'),      # Bilateral to unilateral
                 ('string', 'volatile', 'true', 'total'),        # To volatile: total
                 ('string', 'volatile', 'total', 'true'),        # From volatile: total
                 ('string', 'maximum cardinality', '1', '999'),  # Non array to array
                 ('string', 'maximum cardinality', '999', '1'))  # Arrary to non-array

        for typ, prop, value1, value2 in cases:
            original, new, diff, whyNot = makeEntityTypes(typ, prop, value1, value2)
            self.assertIsNone(diff)
            diff1, diff2, ret, changed, whyNot = makeEntityDiffs(typ, prop, value1, value2)
            self.assertFalse(ret)

    def testChangeAttributeType(self):
        """ Test changing the types of attributes/adding attributes in a hot-patch """
        entityTypeStr = """name: My Entity Type %s;1
type: Product Type
final: true
%s: Base
{
    prompt: %s
}
"""
        def getTypeString(typ, prompt):
            return entityTypeStr % ('%s', typ, prompt)

        def makeEntityTypes(typ, newType, firstExtra='', secondExtra=''):
            type1 = getTypeString(typ, 'foo') + firstExtra
            type2 = getTypeString(newType, 'bar') + secondExtra
            return self._createTypes(type1, type2)

        def makeEntityDiffs(typ, newType, secondExtra=''):
            diff1 = self._convertToDiff(getTypeString(typ, 'foo')) % (id - 2, id -2)
            diff2 = self._convertToDiff(getTypeString(newType, 'bar') + secondExtra) % (id - 1, id -1)
            return self._createDiffs(diff1, diff2)

        for typ in ('string', 'boolean', 'link', 'datetime', 'money', 'numeric', 'duration', 'rate'):
            # Change the type in the product
            newType = 'boolean' if typ == 'string' else 'string'
            original, new, diff, whyNot = makeEntityTypes(typ, newType)
            self.assertIsNone(diff)
            self.assertIn('cannot change the type of', ''.join(whyNot))

            # Change the type in a diff
            diff1, diff2, ret, changed, whyNot = makeEntityDiffs(typ, newType)
            self.assertFalse(ret)
            self.assertIn('cannot change the type of', ''.join(whyNot))

            # Adding an attribute to a base product is not allowed
            newAttrStr = '\n%s: Dummy\n{\n    %s\n}\n'
            newAttr = newAttrStr % (typ, 'prompt: foo')
            original, new, diff, whyNot = makeEntityTypes(typ, typ, secondExtra=newAttr)
            self.assertIsNone(diff)

            # Adding an attribute to a diff is only allowed if the base has it already
            original, new, diff, whyNot = makeEntityTypes(typ, typ, firstExtra=newAttr, secondExtra=newAttr)
            self.assertIsNotNone(diff)
            diff1, diff2, ret, changed, whyNot = makeEntityDiffs(typ, typ, secondExtra=newAttr)
            self.assertTrue(ret)
            # But all the normal patchability checks still apply to the new attribute:
            # 1) You can't change its type
            original, new, diff, whyNot = makeEntityTypes(typ, typ, firstExtra=newAttr, secondExtra=newAttr)
            self.assertIsNotNone(diff)
            newAttr = newAttrStr % (newType, 'prompt: foo')
            diff1, diff2, ret, changed, whyNot = makeEntityDiffs(typ, typ, secondExtra=newAttr)
            self.assertFalse(ret)
            self.assertIn('cannot change the type of', ''.join(whyNot))

            # 2) You can't change array-ness/volatility
            for change in ('maximum cardinality: 999', 'volatile: total', 'volatile: calculated'):
                newAttr = newAttrStr % (typ, 'prompt: foo')
                original, new, diff, whyNot = makeEntityTypes(typ, typ, firstExtra=newAttr, secondExtra=newAttr)
                self.assertIsNotNone(diff)
                newAttr = newAttrStr % (typ, change)
                diff1, diff2, ret, changed, whyNot = makeEntityDiffs(typ, typ, secondExtra=newAttr)
                self.assertFalse(ret)

    def assertPrompt(self, entity, name, value):
        dt = entity.getAttributeDataType(name)
        env = _pyscal.ExpressionEnvironment(entity.entity, entity.sideId)
        self.assertEqual(dt.GetPrompt(), value)

    def testCompoundType(self):
        """ Test that comound entity types properties are update correctly by hot-patching """
        etf = fw.factories.typeFactory
        global id
        def mkStr(name, prop):
            return '\nstring: %s\n{\n    %s\n}\n' % (name, prop)

        # Start with an entity type with 2 attributes
        entityTypeStr = """name: Foo;1
type: Product Type
final: true
%s%s
""" % (mkStr('Base', 'prompt: Base'), mkStr('Dummy', 'prompt: Dummy'))
        original = etf.CreateEntityTypeFromString(entityTypeStr, True)

        # Our diff overrides the 'Base' attribute and so its properties are COW'd
        # when the compound entity type is created. Since we don't override anything
        # for the attribute 'Dummy', its properties remain pointing to the copy in
        # the original entity type.
        diffStr = """entity type difference: Diff Foo;1
type: Product Type
base: Foo;1
applies if: true
sequence: 100
%s
""" % mkStr('Base', 'prompt: New Base Prompt')
        originalDiff = etf.CreateEntityTypeDiffFromString(diffStr, True)

        # Verify that the base entity has the un-overridden prompts
        originalEntity = pyscal.Entity(original.GetNameString(), fw.factories)
        self.assertPrompt(originalEntity, 'Base', 'Base')
        self.assertPrompt(originalEntity, 'Dummy', 'Dummy')

        # Create the compound type and verify that only the prompt for Base is changed
        compoundName = original.GetNameString() + '+' + originalDiff.GetNameString()
        compoundEntity = pyscal.Entity(compoundName, fw.factories)
        self.assertPrompt(compoundEntity, 'Base', 'New Base Prompt')
        self.assertPrompt(compoundEntity, 'Dummy', 'Dummy')

        # Create a new, un-cached diff which overrides the prompt for 'Dummy'
        diffStr = """entity type difference: Diff Foo;1
type: Product Type
base: Foo;1
applies if: true
sequence: 100
%s%s
""" % (mkStr('Base', 'prompt: New Base Prompt'), mkStr('Dummy', 'prompt: New Dummy Prompt'))
        insertInCache = False
        newDiff = etf.CreateEntityTypeDiffFromString(diffStr, insertInCache)

        # Hot-patch the compound entity type. This is a hacked up call, we pass
        # the original base entity type since we don't have a properly constructed
        # new copy (and the code to properly hot patch CETs isn't written yet and
        # involves lots of faffing with the entity type cache). The timestamp is
        # similarly bogus.
        timestamp = _pyscal._sw_comn_DateTime(_pyscal._sw_comn_Date(1, 1, 2013),
                                              _pyscal._sw_comn_Time(7, 7, 7))
        compoundEntity.entityType.PatchWith(original, newDiff, timestamp)

        # Now the compound entity type should have the dummy prompt overwritten
        # by being atomically copied-on-write...
        self.assertPrompt(compoundEntity, 'Base', 'New Base Prompt')
        self.assertPrompt(compoundEntity, 'Dummy', 'New Dummy Prompt')

        # ... While the base entity still has the un-overridden prompts, showing
        # that we haven't just overwritten its properties in error.
        self.assertPrompt(originalEntity, 'Base', 'Base')
        self.assertPrompt(originalEntity, 'Dummy', 'Dummy')

if __name__ == "__main__":
    PyscalTestProgram()
