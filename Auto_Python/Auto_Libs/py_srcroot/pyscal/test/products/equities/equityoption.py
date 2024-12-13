#!/usr/bin/env python
import datetime
import _pyscal


""" Test script for functionality common across the Equity Option products. """

class AmericasOptions2009ISDAMixin(object):

    """Shared test functionality which is common across Index and Share Options.  This work relates to bug 29597. """

    def createEntity(self, *args):

        if len(args) == 1:
            params = args[0]
        else:
            params = {}
        entity = self.createEntity(**params)

    def testAdditionalDetailsTabs(self):

        self.createEntity()
        view = self.entity.entityType.FindViewDef("LFDT")
        env =  _pyscal.ExpressionEnvironment(self.entity.entity, self.entity.sideId)
        addDetailsPage = view.FindPage("Add'l Details")

        self.createEntity()
        self.checkRelevant('Option Expiry Hour'); self.checkRelevant('Option Expiry Minute')
        self.entity['Option Expiry Time'] = "Per Master Confirm"
        self.checkNotEnabled('Option Expiry Hour'); self.checkNotEnabled('Option Expiry Minute')
        self.entity['Option Expiry Time'] = "Specific Time"
        self.checkEnabled('Option Expiry Hour'); self.checkEnabled('Option Expiry Minute')
        self.checkMandatory('Option Expiry Hour'); self.checkMandatory('Option Expiry Minute')
        self.assertEqual( addDetailsPage.FindControl("Option Expiry Hour").GetPrompt(env), "Time")

        self.checkEnabled('Option Expiry Time')
        self.checkRelevant('Option Expiry Time')
        self.checkMandatory('Option Expiry Time')
        self.assertEqual( addDetailsPage.FindControl("Option Expiry Time").GetPrompt(env), "Time Method")

    def testExerciseTab(self):
        """ Test that the fields on the exercise tabe have the correct defaults and settings. """
        self.createEntity()
        self.checkNotRelevant('Exercise Minimum'); self.checkNotRelevant('Exercise Maximum'); self.checkNotRelevant('Exercise Multiple')

        self.entity['Option Style'] = 'American'
        self.check('Exercise Multiple Indicator', False)
        self.checkNotEnabled('Exercise Minimum'); self.checkNotEnabled('Exercise Maximum'); self.checkNotEnabled('Exercise Multiple')
#        self.checkNotMandatory('Exercise Minimum'); self.checkNotMandatory('Exercise Maximum'); self.checkNotMandatory('Exercise Multiple')
        self.checkRelevant('Exercise Minimum'); self.checkRelevant('Exercise Maximum'); self.checkRelevant('Exercise Multiple')

        self.entity['Exercise Multiple Indicator'] = True
        self.checkEnabled('Exercise Minimum'); self.checkEnabled('Exercise Maximum'); self.checkEnabled('Exercise Multiple')
        self.checkMandatory('Exercise Minimum'); self.checkMandatory('Exercise Maximum'); self.checkMandatory('Exercise Multiple')


    def testOptionTimeLogic(self):
        """ Test the logic for calculating the Option Time. """

        self.createEntity()
        self.entity['Option Expiry Hour'] = "14"
        self.entity['Option Expiry Minute'] = "30"
        self.check('Option Time', "14:30")


    def testLastExerciseTimeLogic(self):
        """ Test the logic for calculating the Option Time. """

        self.createEntity()
        self.entity['Latest Exercise Hour'] = "15"
        self.entity['Latest Exercise Minute'] = "30"
        self.check('Latest Exercise Time', "15:30")


    def testExercise(self):
        self.createFullEntity()
        self.exercise()

        self.entity['Exercise Quantity'] = 500
        self.check('Exercise Previous', 1000)
        self.check('Exercise Remaining Contracts', 500)

        self.exercise(exerciseType='Full')


    def testExerciseDate(self):
        """ Test that all of the appropriate rules for exercised date are being enforced. """
        self.createFullEntity()
        self.exercise()

        # Check the default date has no warnign firing on it.
        self.checkClean('Exercise Date')

        # Check the upper bound check is working.
        self.entity['Exercise Date'] = self.entity['Option Expiration Date'] + datetime.timedelta(days=1)
        self.checkUpperLimitError('Exercise Date')

        # Check the Exercise Date Not Future rule is applying.
        self.entity['Exercise Date'] = self.entity['Exercise Originator\'s Date'] + datetime.timedelta(days=2)
        self.checkError('Exercise Date', 'Exercise Date must not be greater than Today plus 1 day (in originator\'s time zone)')

        # Check the Exercise Date Minimum rule is applying.
        self.entity['Exercise Date'] = self.entity['Exercise Commencement Date'] + datetime.timedelta(days=-1)
        self.checkError('Exercise Date', 'Exercise Date (09 Feb 2010) must not be less than Exercise Commencement Date (10 Feb 2010)')


    def testExerciseMaximumLogic(self):
        """ Test the calcualtion function logic of Exercise Maximum. """
        self.createFullEntity()
        self.checkRelevant('Exercise Maximum')
        self.checkEnabled('Exercise Maximum')
        self.entity["Exercise Maximum"] = "650"

        # Set the maximum exercise to a vaule other than its default.
        self.exercise()
        self.entity['Exercise Quantity'] = 250

        self.exercise()
        self.entity['Exercise Quantity'] = 450

        self.exercise()

    def testExerciseMaximumLogicOnDecrease(self):
        """ Test the calcualtion function logic of Exercise Maximum. """
        self.createFullEntity()
        self.checkRelevant('Exercise Maximum')
        self.checkEnabled('Exercise Maximum')
        self.entity["Exercise Maximum"] = "1000"

        # Now perform a decrease to check that that the exercise maximum is adjusted so that its not greater than the Options Quantity.
        self.amend()
        self.entity['Inc/Dec Quantity'] = 500
        self.entity['Inc/Dec Premium'] = 50
        self.check('Exercise Maximum', 500)

        self.exercise()
        self.check('Exercise Maximum', 500)
        self.entity['Exercise Quantity'] = 250

        self.exercise()
        self.check('Exercise Maximum', 250)

    def testExerciseQuantityBounds(self):
        """ For this MCA the exercise quantity must be less than the exercise maximum.  Here wr are testing this rule applies for this MCA only. """
        self.createFullEntity()
        self.entity['Exercise Maximum'] = 500
        self.exercise()

        self.entity['Exercise Quantity'] = 750
        self.checkError('Exercise Quantity', 'Exercise options must not be more than the maximum exercise.')


    def testExerciseQuantitysRulesHandleNullAttribute(self):
        """ Initially the Exercise Multiple rule was failing for this MCA as the Exercise Multiple Indiator was false and hance the Exercise Multiple
            attribute was empty.  This test should verify this situation is not correctly handled by the rule. """
        self.createFullEntity()
        self.entity['Exercise Multiple Indicator'] = False
        self.exercise()

        self.entity['Exercise Quantity'] = 500
        self.checkNotError('Exercise Quantity', 'The Exercise Quantity must be a multiple of the Integral Multiple.')
        self.checkNotError('Exercise Quantity', 'Exercise options must not be less than the minimum exercise.')
        self.checkClean('Exercise Quantity')
