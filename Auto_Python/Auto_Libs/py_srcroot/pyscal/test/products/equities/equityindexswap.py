#!/usr/bin/env python

"""Test script for the Equity Index Swaps template.
"""

import _pyscal
import pyscal
import equityswap

import datetime
from pyscal import util
import pyscal.factoryplus
from pyscal.test import PyscalTestProgram, PyscalTestCase

# Create a single entity type factory for all our entities
fw = pyscal.factoryplus.FactoriesWrapper()

# The search function must be disabled as we can't connect to the database and will fail in the "OnNewVersion" method when it hits
# the pooscal search method.
def NullSearch(userId, userName, entityType, searchProcedure, p1, p2, maxRows, result):
    pass

fw.factories.entityFactory.ExecuteSearch = NullSearch


class EquityIndexSwaps(equityswap.EquitySwaps):

    def __init__(self, secondParam):
        equityswap.EquitySwaps.__init__(self, secondParam, 'Equity Index Swap')

    def createEntity(self, equityName = 'FTSE 100', equityRIC = '.FTSE', tenor = '1y', bulletEquity = False, docsType = 'European'):

        entity = pyscal.Entity('Equity Index Swap;1', fw.factories, userName = _pyscal.UserName('<system>'))

        entity['Equity Name'] = equityName
        entity['Equity RIC'] = equityRIC
        entity['Tenor'] = tenor
        entity['Bullet Equity'] = bulletEquity
        entity['Docs Type'] = docsType +' Master'
        entity.nextButton()

        self.entity = entity

        return self.entity

class TestDividendPercentageAttributes(PyscalTestCase):

    def testDividendPercentageAttributeMutualExclusion(self):
        """For any trade type either the 'Declared Cash Equivalent Dividend
        Percentage' and 'Declared Cash Dividend Percentage' attributes should be
        relevant, or the 'Dividend Percentage', but never both
        """
        failures = []
        for entity in pyscal.util.generateEntities(fw, 'Equity Index Swap',
                ('Docs Type', '*'),
                ('Tenor', ['1m']),
                ('Currency', ['USD',]),
                ('*Docs Sub Type', '*'),
                ('Valuation Frequency', ['1m']),
                ('Start Date', [datetime.date(2009,8,4),]),
                ('Return Type', '*')):

            if entity['Docs Type'] == 'Global Master':
                continue

            if entity['Docs Type'] == 'PanAsia Master':
                continue

            if entity['Return Type'] == 'Price':
                # If return type is price none of the attributes are relevant
                self.assert_(not entity.isRelevant('Dividend Percentage'))
                self.assert_(not entity.isRelevant('Declared Cash %'))
                self.assert_(not entity.isRelevant('Declared Cash Equiv %'))
            else:
                # Otherwise one or the other, but not both
                dividendPercentageRelevant = entity.isRelevant('Dividend Percentage')
                if dividendPercentageRelevant:
                    for attr in 'Declared Cash Equiv %', 'Declared Cash %':
                        if entity.isRelevant(attr):
                            failures.append(entity.compoundTypeName + entity['Docs Type'] + entity['Docs Sub Type'] + ' {Dividend Percentage} relevant, and so is {%s}' % attr)
                else:
                    for attr in 'Declared Cash Equiv %', 'Declared Cash %':
                        if not entity.isRelevant(attr):
                            failures.append(entity.compoundTypeName + entity['Docs Type'] + entity['Docs Sub Type'] + ' {Dividend Percentage} not relevant, and neither is {%s}' % attr)

        if failures != []:
            for f in failures:
                print f
            self.fail(failures)

class TestForwardStartingSwaps(PyscalTestCase):

    def createEntity(self):

        # Create the entity
        fw.factories.typeFactory.SetToday(2013, 2, 14)
        entity = pyscal.Entity('Equity Index Swap', fw.factories)
        entity['Docs Type'] = 'European Master'
        entity['Tenor'] = '1y'
        entity.nextButton()
        entity['Trade Date'] = entity.evaluate('Today()')
        self.assertEqual(entity['Trade Date'], datetime.date(2013, 2, 14))
        entity['Docs Sub Type'] = '2009 ISDA'

        return entity

    def amend(self,entity,amendmentType = 'Amendment'):

        entity = entity.createNewMajorVersion()
        entity['Contract State'] = 'Amended'
        entity['Amendment Reason'] = amendmentType
        entity.AmendmentOkButtonLogic()

        return entity

    def testForwardStartingSwapsImpl(self):
        """Test Forward Starting Swap Implementation conditions.
        """
        entity = self.createEntity()

        self.assertEqual(entity['Strike Date'],None)
        self.assertEqual(entity.isRelevant('Initial Price Election'), False)

        entity['Strike Date'] = entity['Trade Date']
        self.assertEqual(entity.isRelevant('Initial Price Election'), True)
        self.assertEqual(entity['Initial Price Election'], 'Close')
        self.assertEqual(entity.isEnabled('Initial Price'), False)
        self.assertEqual(entity.isEnabled('Number Of Shares'), True)
        self.assertEqual(entity.isEnabled('Equity Notional'), True)

        entity['Number Of Shares'] = 300
        self.assertEqual(entity.isEnabled('Equity Notional'), False)

        entity['Number Of Shares'] = ''
        entity['Equity Notional'] = 5000
        self.assertEqual(entity.isEnabled('Number Of Shares'), False)

        entity['Strike Date'] = entity['Trade Date'] + datetime.timedelta(2)
        self.assertEqual(entity.isEnabled('Initial Price'), False)

        self.assertEqual(entity.isRelevant('Reference Initial Price'), False)
        entity['Notional Currency'] = 'EUR'
        self.assertEqual(entity.isRelevant('Reference Initial Price'), True)
        self.assertEqual(entity.isEnabled('Reference Initial Price'), False)

        entity['Trade Date'] = entity['Trade Date'] - datetime.timedelta(3)
        entity['Strike Date'] = entity['Trade Date'] + datetime.timedelta(2)
        self.assertEqual(entity.isEnabled('Initial Price'), True)
        entity['Strike Date'] = entity.evaluate('Today()') + datetime.timedelta(2)
        self.assertEqual(entity.isEnabled('Initial Price'), False)

        entity = self.amend(entity)

        entity['Strike Date'] = entity.evaluate('Today()') + datetime.timedelta(2)
        self.assertEqual(entity.isEnabled('Initial Price'), False)

        entity['Strike Date'] = entity.evaluate('Today()')
        self.assertEqual(entity.isEnabled('Initial Price'), True)
        self.assertEqual(entity.isEnabled('Number Of Shares'), True)
        self.assertEqual(entity.isEnabled('Equity Notional'), True)

        entity['Number Of Shares'] = ''
        entity['Initial Price'] = ''
        entity['Equity Notional'] = ''
        # Either Notional or Shares needs to be entered
        self.assertFalse(entity.isMandatory('Initial Price'))
        self.assertTrue(entity.isMandatory('Equity Notional'))
        self.assertTrue(entity.isMandatory('Number Of Shares'))

        entity['Equity Notional'] = 5000
        # Mutually exclusive if Price not known
        self.assertFalse(entity.isMandatory('Initial Price'))
        self.assertTrue(entity.isMandatory('Equity Notional'))
        self.assertFalse(entity.isMandatory('Number Of Shares'))

        entity['Number Of Shares'] = 100
        # If 2 out of 3 are populated all fields are mandatory
        self.assertTrue(entity.isMandatory('Initial Price'))
        self.assertTrue(entity.isMandatory('Equity Notional'))
        self.assertTrue(entity.isMandatory('Number Of Shares'))

class FxRate( EquityIndexSwaps, equityswap.FxRateMixin):

    """Tests for the FX Rate Functionality of Equity Index Swaps.  This work relates to bug 29775"""

class PositionChangeRevisionMixin( EquityIndexSwaps, equityswap.PositionChangeRevisionMixin):
    pass

class TestCompoundingFrequency(PyscalTestCase):

    def testCompoundingFrequency(self):

        #This tests MWDEV-33278: Equity Compounding Frequency should normally follow
        #Payment Frequency, except when PF is 1t, then we want to set ECF to blank.

        #Create the entity

        for docType in 'Global Master', 'European Master':
            fw.factories.typeFactory.SetToday(2013, 4, 19)
            entity = pyscal.Entity('Equity Index Swap', fw.factories)
            entity['Docs Type'] = docType
            entity['Tenor'] = '1y'
            entity['Equity Name'] = 'BSE SENSEX IDX'
            entity['Equity RIC'] = '.BSESN'
            entity.nextButton()

            entity['Trade Date'] = entity.evaluate('Today()')
            entity['Docs Sub Type'] = 'Private'
            entity['Equity Compounding Method'] = 'Flat'
            entity['Payment Frequency'] = '1m'
            self.assertEqual(entity['Equity Compounding Frequency'], '1m')
            entity['Payment Frequency'] = '1t'
            #Equity Compounding Frequency should be set to ''. In MP, when a string
            #is set to empty, it's set to "null" (pdf_value.cpp:460 - Value ctor with string)
            #This is then converted in toPython() in wrappers.py (line 583) to None
            self.assertEqual(entity['Equity Compounding Frequency'], None)

# Start up of pyscal test for EIS Emerging Master.
class TestEISEmergingMaster(PyscalTestCase):

    #Create the entity
    def createEntity(self):

        entity = pyscal.Entity('Equity Index Swap', fw.factories)
        entity['Equity Name'] = 'BUDAPEST SE INDEX'
        entity['Equity RIC'] = '.BUX'
        entity['Equity Exchange'] = 'BUD'
        entity['Docs Type'] = 'Emerging Master'
        entity['Tenor'] = '1m'
        entity['Bullet Equity'] = False
        entity.nextButton()
        entity['Docs Sub Type'] = 'Industry'

        return entity

    # According to MWDEV 34111, four scenarios are tested
    # case 1, when 'Futures Price Valuation' as False,
    # case 1a, 'EUX' is not valid for 'Related Exchange'
    # case 1b, 'Not Applicable' is valid for 'Related Exchange'
    # case 2, when 'Futures Price Valuation' as True,
    # case 2a, 'EUX' is not valid for 'Related Exchange'
    # case 2b, 'Not Applicable' is not valid for 'Related Exchange'
    def testRelatedExchange(self):

        entity = self.createEntity()

        for case in (False, 'Not Applicable', _pyscal.ErrorSeverity.ES_NoError), (False, 'EUX', _pyscal.ErrorSeverity.ES_Error), (True, 'Not Applicable', _pyscal.ErrorSeverity.ES_Error), (True, 'EUX', _pyscal.ErrorSeverity.ES_Error):
            FPV, valueRE, value = case
            entity['Futures Price Valuation'] = FPV
            entity['Related Exchange'] = valueRE
            error, dummy = entity.validateAttribute('Related Exchange')
            self.assertEqual(error, value)


if __name__ == '__main__':
    PyscalTestProgram()
