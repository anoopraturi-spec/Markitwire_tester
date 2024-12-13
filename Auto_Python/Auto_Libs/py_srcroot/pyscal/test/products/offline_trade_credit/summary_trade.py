import datetime

import pyscal
import _pyscal
import pyscal.factoryplus

from pyapi.swxml import Parse, EvalXPath
import itertools
from pyscal.test import PyscalTestProgram, PyscalTestCase

fw = pyscal.factoryplus.FactoriesWrapper()
offlineProductTypes = []

class MakeWritable(object):
    """ Hacky class to make an entity writable after its been saved """
    def __init__(self, entity):
        self.entity, self.state = entity, entity.entity.GetState()
    def __enter__(self):
        self.entity.entity.SetStateForMigration(_pyscal.ES_Transient)
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.entity.entity.SetStateForMigration(self.state.GetValue())

class TestMatching(PyscalTestCase):

    def GetOfflineProductTypes(self):
        global offlineProductTypes
        if len(offlineProductTypes) == 0:
            entity = pyscal.Entity('Offline Trade Credit Summary', fw.factories)
            offlineProductTypes = entity.getValidValuesForAttribute('Offline Product Type')
        return offlineProductTypes

    def checkForMasterAgreement(self, entity, expected):
        self.assertEqual(entity.isRelevant('Master Agreement'), expected)
        self.assertEqual(entity.isRelevant('Master Agreement Date'), expected)

        swml = entity.generateSWML()
        xml = Parse(entity.generateSWML())
        expectedLength = 1 if expected else 0
        self.assertEqual(len(EvalXPath(xml, '//fpml:masterAgreement')), expectedLength)
        self.assertEqual(len(EvalXPath(xml, '//fpml:masterAgreementDate')), expectedLength)
        self.assertEqual(len(EvalXPath(xml, '//fpml:masterAgreementType')), expectedLength)

    def createEntity(self, productType):
        """Return a valid entity of the given offline product type"""
        entity = pyscal.Entity('Offline Trade Credit Summary', fw.factories)
        entity['Offline Product Type'] = productType
        entity.nextButton()

        if productType == 'CDS Index':
            entity['Index Std ID'] = '2I65BYCJ2'
        if productType in ['CDS Index Swaption', 'CDS Single Name Swaption']:
            entity['Option Expiration Date'] = datetime.date.today() + datetime.timedelta(10)
            entity['Option Direction A'] = 'Buy'
            entity['Strike'] = 10.1
        if productType == 'CDS Index Swaption':
            entity['Index Std ID'] = '2I666WAC7'
        if productType == 'CDS Single Name Recovery Lock':
            entity['Recovery Price'] = 100

        if productType in ['CDS Single Name', 'CDS Single Name Swaption', 'CDS Single Name Recovery Lock']:
            entity['Master Agreement Date'] = '2000-01-01'

            # Make sure that {Docs Type} is not mandatory
            code, msgs = entity.validateAttribute('Docs Type')
            self.assertEqual(code, _pyscal.ErrorSeverity.ES_NoError)
            self.assertEqual(len(msgs), 0)

            # For CDS Single Name trades {Docs Type Used} is set
            # indirectly by setting {Docs Type} to a value from the
            # {Transaction Types} list which has the value of {Docs Type Used}
            # as the first element of the string array of its data (obviously)
            entity['Docs Type'] = 'ISDA2003CreditSingapore'

            self.assertEqual(entity['Docs Type Used'], 'MCA')
            self.checkForMasterAgreement(entity, False)

            with MakeWritable(entity):
                # doesn't have "type" of MCA (has "Matrix")
                entity['Docs Type'] = 'EmergingEuropeanCorporateLPN'
                self.assertEqual(entity['Docs Type Used'], 'Matrix')
                self.checkForMasterAgreement(entity, True)

        if productType in ['CDS Index', 'CDS Index Swaption']:
            entity['Master Agreement Date'] = '2000-01-01'
            self.checkForMasterAgreement(entity, True)

            with MakeWritable(entity):
                entity['Docs Type Used'] = 'MCA'
                self.checkForMasterAgreement(entity, False)

            with MakeWritable(entity):
                entity['Docs Type Used'] = 'STS'
                self.checkForMasterAgreement(entity, True)

        entity.entity.SetStateForMigration(_pyscal.ES_Transient)
        entity['Direction A'] = 'Buy'
        entity['Ref Ent Name'] = 'foo'
        entity['Fixed Payment Freq'] = '2m'
        entity['Currency'] = 'USD'
        entity['Notional'] = '5000000'
        entity['End Date'] = datetime.date.today() + datetime.timedelta(5)
        entity['Party A'] = pyscal.static_data.traderA.defaultLE.bic
        entity['Party B'] = pyscal.static_data.traderB.defaultLE.bic
        entity['Party C'] = pyscal.static_data.traderC.defaultLE.bic
        entity['Book ID'] = 'Book1'

        # Should now have a valid entity
        self.maxDiff = None
        self.assertEqual(entity.validate(), (_pyscal.ErrorSeverity.ES_NoError, []))

        return entity

    def checkEntitiesMatch(self, entity1, entity2, shouldMatch):
        # Need to create a new pdf matcher every time
        matcher = _pyscal.Matcher(entity1.entity, entity1.sideId, entity2.entity, entity2.sideId)
        if shouldMatch:
            if matcher.GetTotalScore() != 0:
                for mismatch in matcher.Mismatches:
                    print 'mismatch: %s' % mismatch.GetPrompt()
                self.assertEqual(0, matcher.GetTotalScore())
        else:
            self.assert_(matcher.GetTotalScore() > 0)

    def nonMatchingTradeDate(self, entity1, entity2):
        self.checkEntitiesMatch(entity1, entity2, True)

        # See bug 39449 - {Trade Date} should not be considered by PDF when matching
        entity1['Trade Date'] = datetime.date(2000, 1, 1)
        entity2['Trade Date'] = datetime.date(2000, 1, 2)

        # {Backload Novation Start Date} and {Backload Trade Date} are both calculated from {Trade Date} so
        # they need to be reset because they do count for matching
        entity1['Backload Trade Date'] = datetime.date(2001, 1, 1)
        entity2['Backload Trade Date'] = datetime.date(2001, 1, 1)
        entity1['Backload Novation Start Date'] = datetime.date(2002, 1, 1)
        entity2['Backload Novation Start Date'] = datetime.date(2002, 1, 1)

        # Check that no dependencies have overwritten things
        self.assertEqual(entity1['Trade Date'], datetime.date(2000, 1, 1))
        self.assertEqual(entity2['Trade Date'], datetime.date(2000, 1, 2))
        self.assertEqual(entity1['Backload Trade Date'], datetime.date(2001, 1, 1))
        self.assertEqual(entity2['Backload Trade Date'], datetime.date(2001, 1, 1))
        self.assertEqual(entity1['Backload Novation Start Date'], datetime.date(2002, 1, 1))
        self.assertEqual(entity2['Backload Novation Start Date'], datetime.date(2002, 1, 1))

        self.checkEntitiesMatch(entity1, entity2, True)

    def matchingRedId(self, entity1, entity2):
        # Entities are identical, so they should match
        self.checkEntitiesMatch(entity1, entity2, True)

        def checkMatches(val1, val2, shouldMatch):
            entity1['Ref Ent Std ID'] = val1
            self.assertEqual(entity1.validateAttribute('Ref Ent Std ID'), (_pyscal.ErrorSeverity.ES_NoError, []))
            entity2['Ref Ent Std ID'] = val2
            self.assertEqual(entity2.validateAttribute('Ref Ent Std ID'), (_pyscal.ErrorSeverity.ES_NoError, []))
            self.checkEntitiesMatch(entity1, entity2, shouldMatch)

        test_vector = (

            # (blank, blank) matches
            ('', '', True),

            # (RED6, RED6) must match
            ('123456', '123456', True),
            ('123457', '123456', False),

            # (RED9, RED9) must match
            ('123456789', '123456789', True),
            ('123456780', '123456789', False),

            # (blank, RED6|RED9) always matches
            ('', '123456', True),
            ('', '123456789', True),

            # (RED6, RED9) only matches if the RED6 matches the first 6
            # characters of the RED9
            ('123457', '123456789', False),
            ('123456', '123456789', True),
            )

        for val1, val2, shouldMatch in test_vector:
            checkMatches(val1, val2, shouldMatch)
            if val1 != val2:
                checkMatches(val2, val1, shouldMatch)

    def matchingEntityNameISIN(self, entity1, entity2):
        # If either trade has a 6 digit RED ID then 'Entity Name' and 'ISIN' must match
        def checkRequiresMatch(red1, red2, shouldRequireMatch):
            entity1['Ref Ent Std ID'] = red1
            entity2['Ref Ent Std ID'] = red2

            # Everything the same, should match
            entity1['Ref Ent Name'] = 'foo'
            entity2['Ref Ent Name'] = 'foo'
            entity1['Ref Obl Security ID'] = 'bar'
            entity2['Ref Obl Security ID'] = 'bar'
            self.checkEntitiesMatch(entity1, entity2, True)

            # 'Entity Name' differs, shouldn't match if shouldRequireMatch
            entity2['Ref Ent Name'] = 'bar'
            self.checkEntitiesMatch(entity1, entity2, not shouldRequireMatch)

            # same
            entity2['Ref Ent Name'] = entity1['Ref Ent Name']
            self.checkEntitiesMatch(entity1, entity2, True)

            # 'ISIN' differs, shouldn't match if shouldRequireMatch
            entity2['Ref Obl Security ID'] = 'foo'
            self.checkEntitiesMatch(entity1, entity2, not shouldRequireMatch)

            # same
            entity2['Ref Obl Security ID'] = entity1['Ref Obl Security ID']
            self.checkEntitiesMatch(entity1, entity2, True)

        test_vector = (

            ('', '', True),
            ('123456', '123456', True),
            ('123456', '', True),
            ('123456789', '', True),
            ('123456789', '123456', True),
            ('123456789', '123456789', False),
            )

        for red1, red2, shouldRequireMatch in test_vector:
            checkRequiresMatch(red1, red2, shouldRequireMatch)
            if red1 != red2:
                checkRequiresMatch(red2, red1, shouldRequireMatch)

    def checkMatchingAttributeWithTolerance(self, entity1, entity2, field):
        matching_pairs = (
            (1.0, 0.0),
            (100, 101),
            (99, 100),
            (100.99, 101.99),
            )
        non_matching_pairs = (
            (1.0, 5.0),
            (1.0, 2.1),
            (100, 98.99),
            (100.30, 101.31),
            )

        for pair in non_matching_pairs:
            for value1, value2 in itertools.permutations(pair, 2):
                #print 'checking %f and %f don\'t match' % (value1, value2)
                entity1[field] = value1
                entity2[field] = value2
                self.checkEntitiesMatch(entity1, entity2, False)

        for pair in matching_pairs:
            for value1, value2 in itertools.permutations(pair, 2):
                #print 'checking %f and %f match' % (value1, value2)
                entity1[field] = value1
                entity2[field] = value2
                self.checkEntitiesMatch(entity1, entity2, True)

    def checkMatchingAttribute(self, entity1, entity2, field, value1, value2, nonMatch=False):
        """Check that for a given attribute setting it to the same
        value in an entity pair results in a matching pair and
        setting it to different values results in a non-matching
        pair
        """
        assert value1 != value2
        entity1[field] = value1
        entity2[field] = value1
        self.checkEntitiesMatch(entity1, entity2, True)
        entity2[field] = value2
        self.checkEntitiesMatch(entity1, entity2, nonMatch)
        entity2[field] = value1
        self.checkEntitiesMatch(entity1, entity2, True)

    def checkNonMatchingAttribute(self, entity1, entity2, field, value1, value2):
        self.checkMatchingAttribute(entity1, entity2, field, value1, value2, True)

    # ======= Tests related to fields for particular
    # (but not all) product types =======

    def testMatchingProductType(self):
        entity1 = self.createEntity('CDS Single Name')
        entity2 = self.createEntity('CDS Single Name')
        entity3 = self.createEntity('CDS Index')
        self.checkEntitiesMatch(entity1, entity2, True)
        self.checkEntitiesMatch(entity1, entity3, False)

    def testMatchingInstrumentID(self):
        test_product_types = ( 'ABS', 'LCDS' )
        for product_type in test_product_types:
            entity1 = self.createEntity(product_type)
            entity2 = self.createEntity(product_type)
            self.checkMatchingAttribute(entity1, entity2, 'Instrument ID', '1', '2')

    def testMatchingMainCommon(self):
        for product_type in self.GetOfflineProductTypes():
            entity1 = self.createEntity(product_type)
            entity2 = self.createEntity(product_type)
            if product_type not in ['CDS Index', 'CDS Index Swaption']:
                self.matchingRedId(entity1, entity2)
                self.matchingEntityNameISIN(entity1, entity2)
                self.checkMatchingAttribute(entity1, entity2, 'Restructuring', 'Y', 'N')
            if product_type in ['CDS Single Name', 'CDS Single Name Swaption', 'LCDS', 'ABS']:
                self.checkMatchingAttribute(entity1, entity2, 'Fixed Payment Freq', '1m', '2m')
                self.checkMatchingAttribute(entity1, entity2, 'Fixed Rate', '100', '101')

    # ======= Main Tab  =======

    def testMatchingMainTab(self):
        for product_type in self.GetOfflineProductTypes():
            entity1 = self.createEntity(product_type)
            entity2 = self.createEntity(product_type)
            self.nonMatchingTradeDate(entity1, entity2)
            self.checkMatchingAttribute(entity1, entity2, 'End Date', datetime.date(2001, 1, 1), datetime.date(2001, 1, 2))
            self.checkMatchingAttribute(entity1, entity2, 'Direction A', 'Sell', 'Buy')
            self.checkMatchingAttribute(entity1, entity2, 'Notional', '5000000', '5000001')
            self.checkMatchingAttribute(entity1, entity2, 'Currency', 'CZK', 'GBP')

    # ======= Novation Tab  =======

    def testMatchingNovationConsentTab(self):
        for product_type in self.GetOfflineProductTypes():
            entity1 = self.createEntity(product_type)
            entity2 = self.createEntity(product_type)

            # Test 'OR', 'EE' and 'RP' fields
            test_vector = (
                           ('Party A', 'SwapsWire Ltd (LE)', 'Swapswire Block LE'),
                           ('Party B', 'Test Bank Ltd.', 'Test CB - CME'),
                           ('Party C', 'AAA Bank', 'AAA London'),
                          )

            for party_name, val1, val2 in test_vector:
                self.checkMatchingAttribute(entity1, entity2, party_name, val1, val2)

            # Test 'Novation Trade Date' and 'Novation Date' fields
            # 'Backload Novation Start Date' must be before 'End Date'
            entity1['End Date'] = datetime.date(2001, 1, 3)
            entity2['End Date'] = datetime.date(2001, 1, 3)
            field_names = ('Backload Novation Start Date', 'Backload Trade Date')
            for field_name in field_names:
                self.checkMatchingAttribute(entity1, entity2, field_name, datetime.date(2001, 1, 1), datetime.date(2001, 1, 2))

    def testMatchingNovationFeeTab(self):
        for product_type in self.GetOfflineProductTypes():
            entity1 = self.createEntity(product_type)
            entity2 = self.createEntity(product_type)

            # We have to enable this flag in order to test the
            # following fields
            entity1['Is Fee Required'] = 'Y'
            entity2['Is Fee Required'] = 'Y'

            self.checkMatchingAttribute(entity1, entity2, 'Fee Direction A', 'Pay', 'Rec')
            self.checkMatchingAttribute(entity1, entity2, 'Fee Currency', 'CZK', 'GBP')
            self.checkMatchingAttributeWithTolerance(entity1, entity2, 'Fee Amount')
            self.checkMatchingAttribute(entity1, entity2, 'Fee Date', datetime.date(2000, 1, 1), datetime.date(2000, 1, 2))

    # ======= CDS Index/CDS Index Swaption Product Type specific  =======

    def testMatchingCDSIndexProductType(self):
        for productType in ['CDS Index', 'CDS Index Swaption']:

            entity1 = self.createEntity(productType)
            entity2 = self.createEntity(productType)

            # RED ID, Index Name
            # 'CDS Index'/'CDS Index Swaption' product types support only 9 character RED ID

            # For Offline Trade Credit Summary trades when 'Index Std ID' changes then 'Index Term' is recalculated
            # and Index Name is autopopulated from RED feed. If we didn't change Index Term and Index Name to appropriate
            # values before we change Index Std ID, then no record would be found in RED search.
            def checkRequiresMatch(red1, indexName1, term1, red2, indexName2, term2, shouldRequireMatch):
                entity1['Index Term'] = term1
                entity1['Index Name'] = indexName1
                entity1['Index Std ID'] = red1
                self.assertEqual(entity1.validateAttribute('Index Std ID'), (_pyscal.ErrorSeverity.ES_NoError, []))
                entity2['Index Term'] = term2
                entity2['Index Name'] = indexName2
                entity2['Index Std ID'] = red2
                self.assertEqual(entity2.validateAttribute('Index Std ID'), (_pyscal.ErrorSeverity.ES_NoError, []))
                self.checkEntitiesMatch(entity1, entity2, shouldRequireMatch)

                # Everything the same, should match
                entity1['Index Name'] = 'foo'
                entity2['Index Name'] = 'foo'
                self.checkEntitiesMatch(entity1, entity2, shouldRequireMatch)

                # Check that we are NOT matching on 'Index Name' field
                entity2['Index Name'] = 'bar'
                self.checkEntitiesMatch(entity1, entity2, shouldRequireMatch)

            test_vector = (

                # (RED9, RED9) must match
                ('2I65BYBN4', 'CDX.NA.IG.12', '5Y', '2I65BYCJ2', 'CDX.NA.IG.12', '5Y', False),
                ('2I65BYBN4', 'CDX.NA.IG.12', '5Y', '2I65BYBN4', 'CDX.NA.IG.12', '5Y', True),

                )

            for val11, val12, val13, val21, val22, val23, shouldMatch in test_vector:
                checkRequiresMatch(val11, val12, val13, val21, val22, val23, shouldMatch)
                if val11 != val21 or val12 != val22 or val13 != val23:
                    checkRequiresMatch(val21, val22, val23, val11, val12, val13, shouldMatch)

            if productType == 'CDS Index':
                self.checkMatchingAttribute(entity1, entity2, 'Tranche', 'Y', 'N')
                self.checkMatchingAttribute(entity1, entity2, 'Tranche Attachment Point', '5', '4')
                self.checkMatchingAttribute(entity1, entity2, 'Tranche Exhaustion Point', '5', '4')

    # ======= LCDS Product Type specific  =======

    def testMatchingLCDSProductType(self):
        entity1 = self.createEntity('LCDS')
        entity2 = self.createEntity('LCDS')

        self.checkMatchingAttribute(entity1, entity2, 'Is Secured List', 'Y', 'N')
        self.checkMatchingAttribute(entity1, entity2, 'Designated Priority', 'First', 'Third')
        self.checkMatchingAttribute(entity1, entity2, 'Facility Type', 'Term', 'Revolving')
        self.checkMatchingAttribute(entity1, entity2, 'Credit Agreement Date', datetime.date(2000, 1, 1), datetime.date(2000, 1, 2))
        self.checkMatchingAttribute(entity1, entity2, 'Borrower Names', 'foo', 'bar')

    # ======= ABS Product Type specific =======

    def testMatchingABSProductType(self):
        entity1 = self.createEntity('ABS')
        entity2 = self.createEntity('ABS')

        # Test all checkboxes on ABS tab
        checkboxIndicators = ('Optional Early Termination',
                              'Reference Policy',
                              'Payment Delay',
                              'Step Up Provision',
                              'WAC Cap Interest Provision',
                              'Interest Shortfall Cap Ind',
                              'Interest Shortfall Compounding')

        for indicator_name in checkboxIndicators:
            self.checkMatchingAttribute(entity1, entity2, indicator_name, 'Y', 'N')

        self.checkMatchingAttribute(entity1, entity2, 'Credit Date Adjustments', 'SKBR; CZPR', 'CZPR')
        self.checkMatchingAttribute(entity1, entity2, 'Reference Price', '1000', '1001')
        self.checkMatchingAttribute(entity1, entity2, 'Interest Shortfall Cap Basis', 'Fixed', 'Variable')
        self.checkMatchingAttribute(entity1, entity2, 'Interest Shortfall Rate Source', '1w', '2w')
        self.checkMatchingAttribute(entity1, entity2, 'Mortgage Payment Frequency', '1m', '2m')
        self.checkMatchingAttribute(entity1, entity2, 'Mortgage Final Maturity', datetime.date(2006, 1, 1), datetime.date(2006, 1, 2))
        self.checkMatchingAttribute(entity1, entity2, 'Mortgage Original Amount', '1', '2')
        self.checkMatchingAttribute(entity1, entity2, 'Mortgage Initial Factor', '123', '321')
        self.checkMatchingAttribute(entity1, entity2, 'Mortgage Sector', 'foo', 'bar')
        self.checkMatchingAttribute(entity1, entity2, 'Insurer', 'Applicable', 'Not Applicable')

    def testNonMatchingCDSAttributes(self):
        for productType in ['CDS Single Name Swaption', 'CDS Index Swaption']:
            entity1 = self.createEntity(productType)
            entity2 = self.createEntity(productType)
            self.checkNonMatchingAttribute(entity1, entity2, 'Follow Up Confirmation', 'True', 'False')
            self.checkNonMatchingAttribute(entity1, entity2, 'Option Expiration Convention', 'FOLL', 'PREC')
            self.checkNonMatchingAttribute(entity1, entity2, 'Option Earliest Time', '00:00:00', '10:00:00')
            self.checkNonMatchingAttribute(entity1, entity2, 'Option Earliest Time Centre', 'LON', 'NONE')
            self.checkNonMatchingAttribute(entity1, entity2, 'Option Expiry Time', '00:00:00', '10:00:00')
            self.checkNonMatchingAttribute(entity1, entity2, 'Option Expiry Time Centre', 'LON', 'NONE')

    def testBug37616(self):
        entity = self.createEntity('CDS Single Name')
        entity.nextButton()
        self.assertEqual(entity['Notional'], None)

    def testUpperCasing(self):
        for productType, attributeValues in (
            ('CDS Index', (
                ('Ref Ent Std ID', 'fooBar'),
                ('Ref Ent Name', 'BarFoo'),
                ('Index Name', 'CDX.NA.IG.12'),
                ('Index Std ID', '2I65BYBN4'),
                )),
            ('LCDS', (
                ('Instrument ID', 'instrument id'),
                ('Designated Priority', 'desig prio'),
                ('Borrower Names', 'names 1234'),
                )),
            ('ABS', (
                ('Instrument ID', 'instrument id'),
                ('Mortgage Sector', 'sector 4a'),
                ('Interest Shortfall Rate Source', 'source @ 1/2/3'),
                ))
            ):

            entity = self.createEntity(productType)
            entity.nextButton()

            for attributeName, value in attributeValues:
                entity[attributeName] = value
                self.assertEqual(entity[attributeName], value.upper())

    def testCDSIndex(self):
        entity = self.createEntity('CDS Index')
        entity.nextButton()

        env = _pyscal.ExpressionEnvironment(entity.entity, entity.sideId)

        attributes = []
        def addAttribute(name, prompt, default=None, mandatory=False, readonly=False):
            attributes.append((name, prompt, default, mandatory, readonly))

        today = datetime.date.today()
        today = datetime.date(today.year, today.month, today.day)
        addAttribute('Trade Date', prompt='Trade Date', default=today, mandatory=True)
        addAttribute('Index Std ID', prompt='RED ID', default=None, mandatory=True)
        addAttribute('Direction A', prompt='Direction A', default=None, mandatory=True)
        addAttribute('Notional', prompt='Notional', default=None, mandatory=True)
        addAttribute('Currency', prompt='Currency', default=None, mandatory=True)
        addAttribute('Block ID', prompt='MarkitSERV Block ID', default=None, mandatory=False)
        addAttribute('End Date', prompt='Sched. Termination Date', default=None, mandatory=True)
        addAttribute('Tranche', prompt='CDS Index Tranche', default=False, mandatory=False)
        addAttribute('Tranche Attachment Point', prompt='Attachment Point', default=None, mandatory=False)
        addAttribute('Tranche Exhaustion Point', prompt='Exhaustion Point', default=None, mandatory=False)

        for name, prompt, default, mandatory, readonly in attributes:
            self.assertEqual(entity[name], default)
            attr = entity.entityType.FindAttribute(name)
            self.assertEqual(attr.GetPrompt(), prompt)
            self.assertEqual(attr.IsMandatoryIn(env, _pyscal.ML_SendReference), mandatory)

        # Red ID
        entity['Index Std ID'] = '2I65BYBN4'
        self.assertEqual(entity.validateAttribute('Index Std ID'), (_pyscal.ErrorSeverity.ES_NoError, []))

        entity['Tranche'] = True
        for attr in ['Tranche Attachment Point', 'Tranche Exhaustion Point']:
            attr = entity.entityType.FindAttribute(name)
            self.assertEqual(attr.IsMandatoryIn(env, _pyscal.ML_SendReference), True)

if __name__ == "__main__":
    PyscalTestProgram()
