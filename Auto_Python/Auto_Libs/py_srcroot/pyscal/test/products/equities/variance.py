#! /usr/bin/env python

"""Tests for equity variance swaps"""

from strategytestbase import EntityFactory

import datetime
import os
import sys

import pyscal
import _pyscal
from pyscal.test import PyscalTestProgram, PyscalTestCase

g_entityFactory = EntityFactory()

yesterday = datetime.date.today() - datetime.timedelta(1)
last_month = datetime.date.today() - datetime.timedelta(40)

holidays_warning = u'Holiday data is not available for the entire period. This could result in an incorrect Expected N.'

class TestBackwardStarting(PyscalTestCase):

    def testBackwardStarting(self):

        for region in 'americas', 'europe', 'aej', 'japan':

            entity = g_entityFactory.createVarianceSwap(region, 'share')

            entity['Book ID'] = 'BOOK1'
            entity['Docs Sub Type'] = '2007 ISDA'
            entity['Start Date'] = last_month

            result, errors = entity.validateAttribute('Start Date')
            if result != _pyscal.ES_NoError or len(errors) > 0:
                err = 'Errors validating {Start Date} for %s: %s' % (entity.compoundTypeName, errors)
                self.assert_(False, err)

class TestHolidayCalendarRangeWarning(PyscalTestCase):
    # The variance swaps implement a warning mechanism for date ranges that
    # are outside the known valid range of holiday calendars - which could
    # result in incorrect N values thus screwing up the variance calculation

    def validateAttribute(self, entity, attribute, result, messages, state):

        actual_result, actual_messages = entity.validateAttribute(attribute)
        if actual_result != result or actual_messages != messages:
            msg = 'discrepancies validating attribute "%s". entity type = "%s". Expected %s, found %s. %s' % (
                attribute, entity.compoundTypeName,
                str((result, messages)), str((actual_result, actual_messages)),
                state)
            self.assert_(False, msg)

    def testInRange(self):

        f = EntityFactory()

        # We'll run from January 31st 2000 to June 1st 2001
        # and decalare a holiday either side of that
        holidayCentre = 'MyHolidayCentre'
        # Serialised dates here are 30/1/2000 and 2/6/2001
        f.factories.typeFactory.SetSerialisedEntries(holidayCentre, '2451574;0;489')


        for region in 'americas', 'europe', 'aej', 'japan':
            for type in 'index', 'share':

                # Create entity
                entity = f.createVarianceSwap(region, type)

                # This is a bit of a kludge i suppose
                entity['Equity Holiday Centre'] = holidayCentre

                allDocsSubTypesList = entity.entityType.FindList('All Docs Sub Types', True)
                for listValue in allDocsSubTypesList.Values:
                    entity['Docs Sub Type'] = listValue.GetName()
                    def getState():
                        str = 'Entity type = "%s". ' % entity.compoundTypeName
                        for attr in 'Docs Sub Type', 'Trade Date', 'Start Date', 'End Date', 'Final Year', 'Have Final Year Holidays', 'Effective Holiday Centre':
                            str += '{%s} = %s. ' % (attr, entity[attr])
                        return str

                    holidays = entity.Eqy_HolidayDates(holidayCentre, datetime.date(2000, 1, 1), datetime.date(2001, 12, 30))
                    self.assertEqual(len(holidays), 2)
                    self.assertEqual([datetime.date(2000, 1, 30), datetime.date(2001, 6, 2)], holidays)

                    # Set the start and end dates to be inside the holidays range
                    entity['Start Date'] = datetime.date(2000, 1, 31)
                    entity['End Date'] = datetime.date(2001, 6, 1)
                    self.validateAttribute(entity, 'Start Date', _pyscal.ES_NoError, [], getState())
                    self.validateAttribute(entity, 'Expected N', _pyscal.ES_NoError, [], getState())

                    # Set the end date past the end
                    entity['End Date'] = datetime.date(2002, 6, 1)
                    self.validateAttribute(entity, 'Expected N', _pyscal.ES_Warning, [holidays_warning], getState())

                    # Set the start date before the beginning
                    entity['Start Date'] = datetime.date(1999, 12, 31)
                    self.validateAttribute(entity, 'Expected N', _pyscal.ES_Warning, [holidays_warning], getState())

                    # Set the end date back in range so that only the start date is out of range
                    entity['End Date'] = datetime.date(2001, 6, 1)
                    self.validateAttribute(entity, 'Expected N', _pyscal.ES_Warning, [holidays_warning], getState())

                    # Finally put both back in range
                    entity['Start Date'] = datetime.date(2000, 1, 31)
                    self.validateAttribute(entity, 'Expected N', _pyscal.ES_NoError, [], getState())

if __name__ == "__main__":
    PyscalTestProgram()
