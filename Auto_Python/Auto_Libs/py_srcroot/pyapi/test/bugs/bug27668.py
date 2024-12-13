"""API test script for Bug 27668"""

from datetime import date, timedelta
import calendar

from pyapi.util import APIError, PyAPITestProgram, PyAPITestCase, AssertAPIError, AssertAPIErrorIf
from pyapi.deal import CompleteDirectDeal, CompleteAmendment
from swig_pyapi import *

path = '{{sample_trades/valid/swdml/3.0/SingleCurrencyInterestRateSwap/bug27668.xml.swdml.xml}}'


# MWDEV-17459 - Allow swModificationEffectiveDate equal to current date or current date + 1 day for dealer api submission
class TestBug27668(PyAPITestCase):

    community_id = 33

    users_config = {
        'interop_perms': [('EUA', 'BKA'), ('EUA', 'BKB')],
        'interop_users': ['receiverEU']
    }
    users = {'sender': 'bankAdapi1',
             'receiver': 'bankBdapi1',
             'receiverEU': 'enduserAeut1'}

    def setUp(self):
        super(TestBug27668, self).setUp()
        self.today = date.today()

        # Construct a termination date one month from now
        termDate = self.today + timedelta(calendar.monthrange(self.today.year, self.today.month)[1])

        self.terminationDate = termDate.strftime('%Y-%m-%d')
        self.rollConvention = str(termDate.day)
        # the 31st is not allowed as a rolldate by the XML stylesheet, so we have to use EOM (end of month) instead.
        if self.rollConvention == "31":
            self.rollConvention = "EOM"
        self.sw_holidays = set(self.sender.GetStaticData('CALENDAR', 'AUSY').split('\n'))

    def get_override(self, amendmentDate=None):
        today = self.today.strftime('%Y-%m-%d')
        self.terminationDate
        override = {'//fpml:tradeHeader/fpml:tradeDate': today}
        for leg in ['floatingLeg', 'fixedLeg']:
            override['//fpml:swapStream[@id="%s"]//fpml:effectiveDate/fpml:unadjustedDate' % leg] = today
            override['//fpml:swapStream[@id="%s"]//fpml:terminationDate/fpml:unadjustedDate' % leg] = self.terminationDate
            override['//fpml:swapStream[@id="%s"]//fpml:rollConvention' % leg] = self.rollConvention
        if amendmentDate:
            override['//swml:swExtendedTradeDetails/swml:swModificationEffectiveDate'] = amendmentDate.strftime('%Y-%m-%d')
        return override

    def isholiday(self, date):
        return date.weekday() in (5, 6) or date.strftime('%Y/%m/%d') in self.sw_holidays


    def testEffectiveDatesDisabled(self):
        # next buisness day + 1
        date = self.today + timedelta(2)
        # handle consecutive holidays
        while self.isholiday(date - timedelta(1)):
            date += timedelta(1)

        # ... create and send the deal, then amend it with the modified date
        deal = CompleteDirectDeal(self.sender, self.receiver, path, override=self.get_override())
        with AssertAPIError(SWERR_InvalidDeal):
            CompleteAmendment(self.sender, self.receiver, deal['sender'], path, override=self.get_override(date))

    def testEffectiveDatesInterop(self):
        # Any past date is ok - future dates are limited to spot
        testcases = {
            -7 : True,  # Last week:
            -2 : True,  # Two days ago:
            -1 : True,  # Yesterday:
            0 : True,   # Today:
            1 : True,   # Tomorrow:
            7 : False,  # Next week:
            21 : False, # Some time away:
        }

        # For each day offset...
        for delta, should_pass in testcases.iteritems():
            date = self.today + timedelta(delta)
            # ... create and send the deal, then amend it with the modified date
            deal = CompleteDirectDeal(self.sender, self.receiverEU, path, override=self.get_override())

            with AssertAPIErrorIf(not should_pass, SWERR_InvalidDeal):
                CompleteAmendment(self.sender, self.receiverEU, deal['sender'], path, override=self.get_override(date))


if __name__ == "__main__":
    PyAPITestProgram()
