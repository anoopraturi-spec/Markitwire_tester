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

class EquityShareOption(PyscalTestCase, Checker):

    def createEntity(self, equityName = 'BMW ORD', equityRIC = 'BMWG.DE', optionStyle = 'American', docsType = 'European'):

        entity = pyscal.Entity('Equity Share Option;1', fw.factories)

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


class EqShSwAEJ(EquityShareOption):

    """ This class for testing functionality to common to the AEJ Docs Type for Equity Share Options. """

    def createEntity(self):
        self.entity = EquityShareOption.createEntity(self, docsType='AEJ')
        self.entity['Docs Sub Type'] = "2009 ISDA"
        return self.entity

    def testPostAmendmentWithHedgingBehaviour(self):

        entity = self.createEntity()
        entity['Option Quantity'] = 100
        entity['Strike'] = 5.0
        entity['Hedge Level'] = 5
        entity['Premium Payment Amount'] = 500
        self.check('Premium', 5)
        self.check('Premium %', 100)

        entity = self.amend()
        entity['Inc/Dec Quantity'] = 100
        entity['Inc/Dec Hedge Level'] = 5
        entity['Inc/Dec Premium Amount'] = 500
        self.check('Inc/Dec Premium', 5)
        self.check('Inc/Dec Premium %', 100)

    def testPostAmendmentWithOutHedgingBehaviour(self):

        entity = self.createEntity()
        entity['Option Quantity'] = 100
        entity['Strike'] = 5.0
        entity['Premium Payment Amount'] = 500
        self.check('Premium', 5)

        entity = self.amend()
        entity['Inc/Dec Quantity'] = 100
        entity['Inc/Dec Premium Amount'] = 500
        self.check('Inc/Dec Premium', 5)


class EqShOpAmerican2009ISDA(EquityShareOption, equityoption.AmericasOptions2009ISDAMixin):

    """ This class is responsible for testing the conditions layer out in the specs of bug 29597 for the implementation of
        the American 2009 ISDA Masters Confirmation Agreement for Equity Share Swaps. """

    def createEntity(self):
        self.entity = EquityShareOption.createEntity(self, equityName = 'COCA-COLA CO ORD', equityRIC = 'KO.N', docsType = 'Americas')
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
        self.entity['Settlement Method Election'] = True
        self.entity['Election Date - Specified Date'] = True
        self.entity['Election Date'] = datetime.date(2010, 2, 15)
        self.entity['Election Party A'] = True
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
        self.assertEqual( mainPage.FindControl("Date Label").GetPrompt(env), "Expiry Date")

        self.checkRelevant('Related Exchange')
        self.checkEnabled('Related Exchange')
        self.checkMandatory('Related Exchange')

        self.checkRelevant('Option Settlement')
        self.checkEnabled('Option Settlement')
        self.checkMandatory('Option Settlement')
        self.check('Option Settlement', 'Physical')


    def testElectionDateLogic(self):

        """ This function test the logic behind the Election Date fields added for this MCA. """
        self.createEntity()
        # Check the default behaviour when settlement method election is disabled.
        self.entity['Settlement Method Election'] = False
        self.check('Election Date - Master Confirm', False); self.check('Election Date - Specified Date', False)
        #  Test we have the right defaults when settlement method election is enabled.
        self.entity['Settlement Method Election'] = True
        self.check('Election Date - Master Confirm', True); self.check('Election Date - Specified Date', False)
        # Test we have the correct toggling behaviour for Election Date - Secified Date
        self.entity['Election Date - Specified Date'] = True
        self.check('Election Date - Master Confirm', False); self.check('Election Date - Specified Date', True)
        self.entity['Election Date - Specified Date'] = False
        self.check('Election Date - Master Confirm', True); self.check('Election Date - Specified Date', False)
        # Test we have the correct toggling behaviour for Election Date - Master Confirm
        self.entity['Election Date - Master Confirm'] = False
        self.check('Election Date - Master Confirm', False); self.check('Election Date - Specified Date', True)
        self.entity['Election Date - Master Confirm'] = True
        self.check('Election Date - Master Confirm', True); self.check('Election Date - Specified Date', False)
        # Test unselecting ED-SD blanks election date.
        self.entity['Election Date - Specified Date'] = True
        self.check('Election Date', self.entity['Start Date'])
        self.entity['Election Date - Specified Date'] = False
        self.check('Election Date', None)
        # This final check tests a dependency issue Takeo spotted where selecting ED-MC did not blank election date.
        self.entity['Election Date - Specified Date'] = True
        self.check('Election Date', self.entity['Start Date'])
        self.entity['Election Date - Master Confirm'] = True
        self.check('Election Date', None)


    def testElectionPartyLogic(self):

        """ This function test the logic behind the Election Party fields added for this MCA. """
        self.createEntity()
        # Check the default behaviour when settlement method election is disabled.
        self.entity['Settlement Method Election'] = False
        self.check('Election Party Buyer', False); self.check('Election Party A', False); self.check('Election Party B', False)

         #  Test we have the right defaults when settlement method election is enabled.
        self.entity['Settlement Method Election'] = True
        self.check('Election Party Buyer', True); self.check('Election Party A', False); self.check('Election Party B', False)

        # Test that selecting party A does select it and that other check boxes are unselected.
        self.entity['Election Party A'] = True
        self.check('Election Party Buyer', False); self.check('Election Party A', True); self.check('Election Party B', False)
        # Test that we can't unselect party A
        self.entity['Election Party A'] = False
        self.check('Election Party A', True)

        # Test that selecting party B does select it and that other check boxes are unselected.
        self.entity['Election Party B'] = True
        self.check('Election Party Buyer', False); self.check('Election Party A', False); self.check('Election Party B', True)
        # Test that we can't unselect party B
        self.entity['Election Party B'] = False
        self.check('Election Party B', True)

        # Test that selecting the Buyer does select it and that other check boxes are unselected.
        self.entity['Election Party Buyer'] = True
        self.check('Election Party Buyer', True); self.check('Election Party A', False); self.check('Election Party B', False)
        # Test that we can't unselect party B
        self.entity['Election Party Buyer'] = False
        self.check('Election Party Buyer', True)

class EqShOpOptionStyles(EquityShareOption):

    def testExerciseEnabledForAmericanStyleOptions(self):
        """This function checks that exercise min and multiple are enabled for American style options"""
        self.createEntity()
        self.entity['Docs Sub Type'] = '2007 ISDA'
        self.entity['Option Style'] = 'American'
        self.checkEnabled('Exercise Multiple')
        self.checkEnabled('Exercise Minimum')

    def testExerciseDisabledForEuropeanStyleOptions(self):
        """This function checks that exercise min and multiple are disabled for European style options"""
        self.createEntity()
        self.entity['Docs Sub Type'] = '2007 ISDA'
        self.entity['Option Style'] = 'European'
        self.checkNotEnabled('Exercise Multiple')
        self.checkNotEnabled('Exercise Minimum')

if __name__ == '__main__':
    PyscalTestProgram()
