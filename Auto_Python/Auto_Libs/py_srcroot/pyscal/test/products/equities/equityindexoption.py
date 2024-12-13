#!/usr/bin/env python

"""Test script for the Equity Index Options template.
"""

import _pyscal
import pyscal
import pyscal.factoryplus
import datetime
from pyscal import util
from pyscal.test import Checker
import equityoption
from pyscal.test import PyscalTestProgram, PyscalTestCase

fw = pyscal.factoryplus.FactoriesWrapper()

def all_permutations( collection ):

    """Helper function which uses a generator function to recursively create all the possible permutations of a collection """
    if len(collection) <= 1:
        yield collection
    else:
        for perm in all_permutations(collection[1:]):
            for i in range(len(perm) + 1):
                yield perm[:i] + collection[0:1] + perm[i:]

# The search function must be disabled as we can't connect to the database and will fail in the "OnNewVersion" method when it hits
# the pooscal search method.
def NullSearch(userId, userName, entityType, searchProcedure, p1, p2, maxRows, result):
    pass

fw.factories.entityFactory.ExecuteSearch = NullSearch


class EquityIndexOption(PyscalTestCase, Checker):

    def createEntity(self, equityName = 'FTSE 100 INDEX', equityRIC = '.FTSE', optionStyle = 'American', docsType = 'AEJ'):

        entity = pyscal.Entity('Equity Index Option;1', fw.factories)

        entity['Equity Name'] = equityName
        entity['Equity RIC'] = equityRIC
        entity['Option Style'] = optionStyle
        entity['Docs Type'] = docsType +' Master'

        entity.nextButton()

        self.entity = entity

        return self.entity

    def amend(self, amendmentType = 'Decrease', decreaseType = 'Partial'):

        self.entity = self.entity.createNewMajorVersion()
        self.entity['Contract State'] = 'Amended'
        self.entity['Amendment Reason'] = amendmentType
        self.entity['Decrease Type']  = decreaseType
        self.entity.AmendmentOkButtonLogic()
        return self.entity

    def exercise(self, exerciseType = 'Partial'):

        self.entity = self.entity.createNewMajorVersion()
        self.entity['Contract State'] = 'Exercised'
        self.entity['Exercise Type'] = exerciseType
        self.entity.ExerciseOkButtonLogic()
        return self.entity


class Main(EquityIndexOption):

    """ Test for the main tab of Equity Index Options
    """

    # Test for bug 30448
    def testPremiumStrikePercentDependenciesWithImpliedLevel(self):

        """Check that for a Japanese Docs Type that Stike % and Premium % are calculated for all possible input orders of attributes.
        """

        inputValues = {'Option Quantity': 1000, 'Basis': 50.0, 'Implied Level':65.0, 'Strike':50.0, 'Premium':50.0 }
        outputValues = {'Hedge Level':15.0, 'Strike %':76.92308, 'Premium %':76.92308}

        self.doTestAttributePermuatations(inputValues, outputValues )

    # Test for bug 30448
    def testPremiumStrikePercentDependenciesWithoutImpliedLevel(self):

        """Check that for a Japanese Docs Type that Stike % and Premium % are calculated for all possible input orders of attributes
           but without 'Implied Level' being set. """

        inputValues = {'Option Quantity': 1000, 'Hedge Level':15.0, 'Basis': 50.0, 'Strike':50.0, 'Premium':50.0 }
        outputValues = {'Strike %':333.33333, 'Premium %':333.33333}

        self.doTestAttributePermuatations(inputValues, outputValues, ['Implied Level'] )

    # Test for bug 30448
    def testPremiumStrikeDependenciesWithImpliedLevel(self):

        """Check that for a Japanese Docs Type that Stike and Premium are calculated for all possible input orders of attributes.
        """

        inputValues = {'Option Quantity': 1000, 'Basis': 50.0, 'Implied Level':65.0, 'Strike %':300, 'Premium %':300 }
        outputValues = {'Hedge Level':15.0, 'Strike':195.00, 'Premium':195}

        self.doTestAttributePermuatations(inputValues, outputValues )

    # Test for bug 30448
    def testPremiumStrikeDependenciesWithoutImpliedLevel(self):

        """Check that for a Japanese Docs Type that Stike and Premium are calculated for all possible input orders of attributes
           but without 'Implied Level' being set. """

        inputValues = {'Option Quantity': 1000, 'Hedge Level':15.0, 'Basis': 50.0, 'Strike %':300, 'Premium %':300 }
        outputValues = {'Strike':45.00, 'Premium':45}

        self.doTestAttributePermuatations(inputValues, outputValues, ['Implied Level'] )

    def doTestAttributePermuatations(self, inputValues, outputValues, attributesToNull = []):

        """Helper function which can be used to test all of the possible permutations or a set of input when there is concerns over the
           order dependence of a set of mark pascal variable. Beware that becasue it test all possible combinations that use of this function
           can be very slow, in particular because it must create a new entity every test a new permutation."""

        attributes = []
        for attribute, value in inputValues.iteritems():
            attributes.append(attribute)

        # For every possible permuations of inputs test thast we get the expected values
        for permutation in all_permutations(attributes):

            # Even though its expensive we have to create a clean entity for each run through the test to ensure we have a clean slate.
            entity = self.createEntity(equityName = 'NIKKEI 300 INDEX', equityRIC = '.N300', optionStyle = 'European', docsType = 'Japanese')

            # Set all of the attributes for this permutation of values
            for attribute in permutation:
                entity[attribute] = inputValues[attribute]

            for nullAttribute in attributesToNull:
                entity[nullAttribute] = None

            try:
                for resAttribute, resValue in outputValues.iteritems():
                    self.check(resAttribute, resValue)
            except:
                print 'Test failed for input order of: ', permutation
                raise

    # Test for bug 31856
    def testAmericanOptionsIncludePremiumMultiplier(self):

        """Check that for an American Docs Type that Premium Multiplier is included in the calculations for Inc/Dec Premium Amount.
        """

        entity = self.createEntity(docsType = 'Americas')
        entity['Option Type'] = 'Call'
        entity['Option Quantity'] = 500
        entity['Premium'] = 50
        entity['Premium Multiplier'] = 10
        self.check('Premium Payment Amount', 250000)

        self.amend(amendmentType='Increase')
        self.entity['Inc/Dec Quantity'] = 100
        self.entity['Inc/Dec Premium'] = 50
        self.check('Inc/Dec Premium Amount', 50000)

    # Test for MWDEV-33804
    def testOptionsUpdateEventIdOnExerciseAfterAmend(self):

        """Partial Exercise followed by an Amend should update the Event ID properly.
        """

        entity = self.createEntity(docsType = 'Americas')
        entity['Option Type'] = 'Call'
        entity['Option Quantity'] = 500
        entity['Premium'] = 50

        self.amend(amendmentType='Increase')

        self.exercise()
        self.check('Event ID', 'MWMV3')

    # Tests for bug 37310
    def testAmericanStyleOptionsEnableExercise(self):
        """Check that for an American style option, exercise minimum/maximum is enabled"""

        entity = self.createEntity(docsType = 'Americas')
        entity['Option Style'] = 'American'
        entity['Docs Sub Type'] = '2008 ISDA'
        self.checkEnabled('Exercise Minimum')
        self.checkNotEnabled('Exercise Maximum')

        entity['Docs Sub Type'] = '2009 ISDA'
        entity['Exercise Multiple Indicator'] = 'true'
        self.checkEnabled('Exercise Maximum')
        self.checkEnabled('Exercise Minimum')

    def testEuropeanStyleOptionsDisableExercise(self):

        entity = self.createEntity(docsType = 'Americas')
        entity['Option Style'] = 'European'
        entity['Docs Sub Type'] = '2008 ISDA'
        self.checkNotEnabled('Exercise Minimum')
        self.checkNotEnabled('Exercise Maximum')

    def createEntityType(self, docsType, docsSubtype):
        self.entity = EquityIndexOption.createEntity(self, docsType = docsType)
        self.entity['Docs Sub Type'] = docsSubtype

    def checkExpirationDateEditable(self, docsType, docsSubtype, expDate):
        self.createEntityType(docsType, docsSubtype)

        self.checkRelevant('Option Expiration Date')
        self.checkEnabled('Option Expiration Date')
        self.checkMandatory('Option Expiration Date')
        self.entity['Option Expiration Date'] = expDate
        self.check('Option Expiration Date', expDate)

    def testExpirationDate2008AmericasAndJapan(self):
        fw.factories.typeFactory.SetToday(2013, 6, 26)
        expDate = datetime.date(2013, 7, 3)
        self.checkExpirationDateEditable("Americas", "2008 ISDA", expDate)
        self.checkExpirationDateEditable("Japanese", "2008 ISDA", expDate)

class EqInOpAmerican2009ISDA(EquityIndexOption, equityoption.AmericasOptions2009ISDAMixin):

    """ This class is responsible for testing the conditions layer out in the specs of bug 29597 for the implementation of
        the American 2009 ISDA Masters Confirmation Agreement for Equity Share Swaps. """

    def createEntity(self):
        self.entity = EquityIndexOption.createEntity(self, equityName = 'S&P 500 INDEX', equityRIC = '.SPX', docsType = 'Americas')
        self.entity['Docs Sub Type'] = "2009 ISDA"
        return self.entity

    def createFullEntity(self):
        fw.factories.typeFactory.SetToday(2010, 2, 10)
        self.createEntity()
        self.check('Trade Date', datetime.date(2010, 2, 10))
        self.entity['Direction A'] = 'Buy'
        self.entity['Option Quantity'] = 1000
        self.entity['Option Type'] = 'Call'
        self.entity['Strike'] = 50
        self.entity['Premium'] = 50
        self.entity['Option Expiration Date'] = datetime.date(2010, 2, 26)
        self.entity['Option Expiry Time'] = 'Specific Time'
        self.entity['Option Expiry Hour'] = '14'
        self.entity['Option Expiry Minute'] = '30'
        self.entity['Option Style'] = 'American'
        self.entity['Exercise Multiple Indicator'] = True
        self.entity['Latest Exercise Time Method'] = 'Specified Time'
        self.entity['Latest Exercise Hour'] = "15"
        self.entity['Latest Exercise Minute'] = "30"
        return self.entity

    def testMainTabs(self):

        self.createEntity()
        view = self.entity.entityType.FindViewDef("LFDT")
        env =  _pyscal.ExpressionEnvironment(self.entity.entity, self.entity.sideId)
        mainPage = view.FindPage("Main")

        self.createEntity()
        self.checkRelevant('Option Expiration Date')
        self.checkEnabled('Option Expiration Date')
        self.checkMandatory('Option Expiration Date')
        self.assertEqual( mainPage.FindControl("Option Expiration Month").GetPrompt(env), "Expiry")
        self.assertEqual( mainPage.FindControl("Date Label").GetPrompt(env), "Expiry Date")

        self.checkRelevant('Futures Price Valuation')
        self.checkEnabled('Futures Price Valuation')

        self.checkRelevant('Related Exchange')
        self.checkEnabled('Related Exchange')
        self.checkMandatory('Related Exchange')

        self.checkRelevant('Option Settlement')
        self.checkNotEnabled('Option Settlement')
        self.checkMandatory('Option Settlement')
        self.check('Option Settlement', 'Cash')


if __name__ == '__main__':
    PyscalTestProgram()
