#! /usr/bin/env python

"""Tests for brazilians (Single Currency Interest Rate Swaps wher {Currency} = BRL)
"""

from _pyscal import *
from pyscal.util import *
from pyscal import *
import pyscal.factoryplus
from pyscal.test import PyscalTestProgram, PyscalTestCase

import datetime

fw = pyscal.factoryplus.FactoriesWrapper()

class BrazilianTestBase(object):

    def createBrazilian(self, endDate = None):
        """Set self.entity to a brazilian"""
        if endDate is None:
            endDate = datetime.date.today() + datetime.timedelta(30)

        entity = Entity('Single Currency Interest Rate Swap;1', fw.factories)
        entity['Currency'] = 'BRL'
        entity['Brazilian End Date'] = endDate.strftime("%d %b %Y")
        entity.nextButton()
        return entity

class CalculationPeriodDays(PyscalTestCase, BrazilianTestBase):

    def testCalculationPeriodDaysORed(self):
        # Tests that if there are multiple holiday centres, when calculating
        # the {Calculation Period Days} a day counts as a holiday if it is a
        # holiday in any of the calendars (as opposed to having to be a holiday
        # in all of them)
        #
        pass

class TestBug22511(PyscalTestCase):

    def testBug22511(self):

        entity = Entity('Single Currency Interest Rate Swap;1', fw.factories)

        # Select currency USD, set tenor to 1y, then select currency
        # = BRL and set an end date, thus breaking the tenor. Then
        # set currency back to USD and the tenor should be 1y again.
        #
        entity['Currency'] = 'USD'
        entity['Tenor'] = '1y'

        entity['Currency'] = 'BRL'
        entity['Brazilian End Date'] = datetime.date.today() + datetime.timedelta(6*7)

        entity['Currency'] = 'USD'
        self.assertEqual(entity['Tenor'], '1y')

class TestValuationDate(PyscalTestCase, BrazilianTestBase):

    def testValuationDateBusinessDaysConvention(self):

        entity = self.createBrazilian()
        self.assertEqual(entity['Valuation Date Convention'], 'PREC')

    def testBug27777(self):

        # Pick an end date that's in the future and not a weekend
        # 16th Jan 2020 will do
        endDate1 = datetime.date(2020, 1, 16)

        entity = self.createBrazilian(endDate1)

        # Expect the {Valuation Date} to be the 15th
        self.assertEqual(entity['Valuation Date'], endDate1 - datetime.timedelta(1))

        # Now change {End Date} to Thurs 12th Dec 2019
        endDate2 = datetime.date(2019, 12, 12)
        entity['End Date'] = endDate2

        # Valuation Date should have changed to 11th
        self.assertEqual(entity['Valuation Date'], endDate2 - datetime.timedelta(1))

        # Manually change the Valuation Date
        newValuationDate = datetime.date(2019, 12, 13)
        entity['Valuation Date'] = newValuationDate

        self.assertEqual(entity['End Date'], endDate2)
        self.assertEqual(entity['Valuation Date'], newValuationDate)

        # Change {End Date} again, should reset {Valuation Date}
        entity['End Date'] = endDate1
        self.assertEqual(entity['Valuation Date'], endDate1 - datetime.timedelta(1))

        # This is a US holiday, but we should only go back one working
        # day (MWDEV-26724)
        # If this fails when this date has passed, pick another US holiday!
        endDate3 = datetime.date(2017, 1, 2)
        entity['End Date'] = endDate3
        # It's a Monday, go back to Friday.
        self.assertEqual(entity['Valuation Date'], endDate3 - datetime.timedelta(3))

if __name__ == "__main__":
    PyscalTestProgram()
