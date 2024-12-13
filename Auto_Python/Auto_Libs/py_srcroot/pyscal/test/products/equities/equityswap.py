#!/usr/bin/env python

"""Test script for functionality common across the Equity Swaps products.
"""

import _pyscal
import pyscal
import pyscal.factoryplus

import calendar
import datetime
from pyscal import util
from pyscal.test import Checker
from pyscal.test import PyscalTestProgram, PyscalTestCase

fw = pyscal.factoryplus.FactoriesWrapper()

# Functions for generating date schedules as used by the equity swap products
def modifyDate(date, modifier):
    """Modify date by string modifier.

    String modifiers are things like '1y', '2d', '3m', '-2y'
    """
    unit = modifier[-1]
    multiplier = int(modifier[:-1])
    if unit == 'y':
        newYear = date.year + multiplier
        if date.day > calendar.monthrange(newYear, date.month)[1]:
            date = date.replace(day = calendar.monthrange(newYear, date.month)[1])
        date = date.replace(year = newYear)
    elif unit == 'm':
        newYear = date.year + ((date.month-1) + multiplier)/12
        newMonth =  ((date.month - 1 + multiplier) % 12) + 1
        if date.day > calendar.monthrange(newYear, newMonth)[1]:
            date = date.replace(day = calendar.monthrange(newYear, newMonth)[1])
        date = date.replace(year = newYear)
        date = date.replace(month = newMonth)
    else:
        # Only supporting months and years
        raise Exception('Unsupported unit "%s" in date modifier string "%s"' % (unit, modifier))
    return date

class ModifyDateTester(PyscalTestCase):

    def test29Feb2010(self):
        self.assertEqual(modifyDate(datetime.date(2010, 1, 29), "1m"), datetime.date(2010, 2, 28))

    def testOneYear(self):
        self.assertEqual(modifyDate(datetime.date(2010, 1, 1), "1y"), datetime.date(2011, 1, 1))

    def testMarchToFeb(self):
        self.assertEqual(modifyDate(datetime.date(2010, 3, 31), "11m"), datetime.date(2011, 2, 28))
        self.assertEqual(modifyDate(datetime.date(2015, 3, 31), "11m"), datetime.date(2016, 2, 29))


def isNotWorkingDay(date, holidays):
    return (date.weekday() in [calendar.SATURDAY, calendar.SUNDAY]) or (date in holidays)

def adjustDate(date, holidays, convention, delta=datetime.timedelta(1)):
    """Adjust dates according to holiday calendars by covention

    conventions:
    FOLL - Increment date until it's ok
    PREC - Decrement date until it's ok
    MODF - Like FOLL but never roll to the next month, start decrementing instead
    """
    if isNotWorkingDay(date, holidays):
        if convention == 'FOLL':
            while isNotWorkingDay(date, holidays):
                date += delta
        elif convention == 'PREC':
            while isNotWorkingDay(date, holidays):
                date -= delta
        elif convention == 'MODF':
            original_month = date.month
            original_date = date
            while isNotWorkingDay(date, holidays):
                if direction == 'forward':
                    date += delta
                else:
                    date -= delta
                if date.month != original_month:
                    direction = 'backwards'
                    date = original_date
    assert(not isNotWorkingDay(date, holidays))
    return date

def addBusinessDays(date, days, holidays, short=False):
    if short:
        while isNotWorkingDay(date, holidays):
            date += datetime.timedelta(1)
    for i in range(int(days)):
        date += datetime.timedelta(1)
        while isNotWorkingDay(date, holidays):
            date += datetime.timedelta(1)
    return date

def rollDayForMonth(year, month, rollDay):
    if rollDay == 'EOM':
        rollDay = 31
    else:
        rollDay = int(rollDay)
    firstDay, daysInMonth = calendar.monthrange(year, month)
    if rollDay > daysInMonth:
        rollDay = daysInMonth
    return rollDay

def generateSchedule(start, end, frequency, rollDay, frontStub, endStub):
    """Generate a schedule of dates from start to end
    """
    # Build schedule, a list of dates formed by stepping from
    # start to end by frequency and taking the roll day of whichever
    # month we land on
    schedule = []
    date = start
    while date < end:
        if date.day > rollDayForMonth(date.year, date.month, rollDay):
            date = date + datetime.timedelta(28)
        date = datetime.date(date.year, date.month, rollDayForMonth(date.year, date.month, rollDay))
        schedule.append(date)
        date = modifyDate(date, frequency)
    # Add start and end dates if they are not on roll days
    if schedule[0] != start:
        schedule.insert(0, start)
    if schedule[-1] != end:
        schedule.append(end)

    # Stubs
    # The algorithm above implements 'short' stubs by default. To get
    # long stubs an entry needs to be removed
    if frontStub == 'long' and start.day != rollDayForMonth(date.year, start.month, rollDay):
        del schedule[1]
    if endStub == 'long' and end.day != rollDayForMonth(date.year, end.month, rollDay):
        del schedule[-2]

    return schedule

def getEntityScheduleDates(entity):
    """Given an entity, return expected scheduling information as a dict of attribute names to values"""
    schedules = {}
    if not entity['Interest Leg Driving']:
        schedules['Raw Valuation Dates'] = generateSchedule(entity['Start Date'], modifyDate(entity['Start Date'], entity['Tenor']), entity['Valuation Frequency'], entity['Valuation Day'], entity['Equity Front Stub'], entity['Equity End Stub'])
        schedules['Valuation Dates'] = [adjustDate(date, [], 'FOLL') for date in schedules['Raw Valuation Dates']]
        schedules['Equity Start Dates'] = schedules['Valuation Dates'][:-1]
        schedules['Equity End Dates'] = schedules['Valuation Dates'][1:]
        schedules['Final Valuation Date'] = schedules['Valuation Dates'][-1]

        # My understanding of the way that this is supposed to work: because it's being driven from
        # the valuation dates you first calculate the schedule from (Start Date, Final Valuation Date, Payment Frequency)
        # and then just change the first and last dates to match Effective Date
        schedules['Raw Payment Dates'] = generateSchedule(entity['Start Date'], modifyDate(entity['Start Date'], entity['Tenor']), entity['Payment Frequency'], entity['Valuation Day'], entity['Equity Front Stub'], entity['Equity End Stub'])
        schedules['Payment Dates'] = [adjustDate(addBusinessDays(date, entity['Payment Date Offset'], [], True), [], entity['Float Convention']) for date in schedules['Raw Payment Dates']]
        schedules['Payment Dates'][0] = entity['Effective Date']
        schedules['Payment Dates'][-1] = entity['Termination Date']
    else:
        raise NotImplementedError('Haven\'t implemented Interest Leg Driven scheduling yet')
    return schedules

class TestScheduleCalculation(PyscalTestCase):
    """Tests the schedule generation for equity swaps.

    See the Schedule tab in the tc client for the relevant controls.

    Schedule calculation comes in two modes which are set in the client
    on the Roll Dates tab by selecting between Schedule generated from
    Valuation Dates or Payment Dates.
    """

    def DisabletestGenerateFromValuationDates(self):

        # TODO: Set up some interesting holiday calendars
        for entity in pyscal.util.generateEntities(fw, 'Equity (Index|Share) Swap',
                ('Docs Type', ['Americas Master', 'AEJ Master']),
                #('Tenor', ['1m','1y','2y','3y','10y','15y']),
                ('Tenor', ['1m','1y','3y']),
                ('Currency', ['USD',]),
                ('*Docs Sub Type', '*'),
                #('Valuation Frequency', ['1m','2m','3m','5m','6m','1y']),
                ('Valuation Frequency', ['1m','3m']),
                ('Trade Date', [datetime.date(2009,8,4),])):

            # Default mode is !{Interest Leg Driving}, i.e. generate from
            # valuation dates
            self.assertEqual(entity['Interest Leg Driving'], False)

            # We seem to be intermittently generating entities with
            # null {Payment Date Offset}'s, not sure why
            if entity['Payment Date Offset'] is None:
                print 'error: Generated entity with null {Payment Date Offset}'
                print 'entity type: ' + entity.compoundTypeName
                print 'entity dump:'
                entity.dump()

            expectedSchedule = getEntityScheduleDates(entity)

            for attr in 'Valuation Dates', 'Equity Start Dates', 'Equity End Dates', 'Payment Dates':
                self.assertEqual([d for d in entity[attr]], expectedSchedule[attr])

            self.assertEqual(entity['Final Valuation Date'], expectedSchedule['Final Valuation Date'])

class EquitySwaps(PyscalTestCase, Checker):

    def __init__(self, secondParam, product):
        PyscalTestCase.__init__(self, secondParam)

        et = fw.factories.typeFactory.FindEntityType(product)
        docs = et.FindList('All Docs Sub Types', True)
        self.availalbleMCAList = [i.GetName() for i in docs.Values]
        self.validMCAs = []

        # Calculate a list of the MCA that FX Rate is valid for. If new MCA are added to the template this list
        # Will need updating but this will be caught by testThatCorrectMCAsAreBeingChecked()
        for mcaRegion in ['American', 'AEJ', 'European', 'Japan']:
            for docsSubType in self.availalbleMCAList:
                self.validMCAs.append( (mcaRegion, docsSubType) )

    #def createEntity(self, equityName = 'BMW ORD', equityRIC = 'BMWG.DE', tenor = '1y', bulletEquity = False, docsType = 'European'):
    #    pass # Requires implementing by the subclass

    def createEntity(self, *args):

        if len(args) == 1:
            params = args[0]
        else:
            params = {}
        entity = self.createEntity(**params)

    def amend(self, amendmentType = 'Termination', termType = 'Partial'):

        self.entity = self.entity.createNewMajorVersion()
        self.entity['Contract State'] = 'Amended'
        self.entity['Amendment Reason'] = amendmentType
        self.entity['Termination Type']  = termType

        self.entity.AmendmentOkButtonLogic()


class PositionChangeRevisionMixin(object):

    def testPositionChangeRevision(self):
        """ This bug tests functionality relating to Bug 29342. """
        entity = EquitySwaps.createEntity(self)

        self.entity['Initial Price'] = 10.0
        self.entity['Reference Initial Price'] = 10000.0
        self.check('FX Rate', 1000)
        self.entity['Number Of Shares'] = 100000
        self.check('Equity Notional', 1000000)

        self.amend()
        self.entity['IncTerm Number Of Shares'] = 10000
        self.check('IncTerm Remaining Shares', 90000)
        self.entity['IncTerm Initial Price'] = 12
        self.entity['IncTerm FX Rate'] = 1000
        self.check('IncTerm Reference Share Price', 12000)

        # Updating "IncTerm Initial Price" should no longer cause Initial Price to be updated.
        self.check('Initial Price', 10)
        self.check('Equity Notional', 900000)
        self.check('IncTerm Equity Notional', 900000)

class OptionalEarlyTermination(PyscalTestCase):

    """ Test Optional Early Termination default values for Equity Index/Share Swap products """

    def testDefaults(self):
        # Test default values of Optional Early Termination field for Equity Index/Share Swaps
        # Add'l Details page

        # There are 3 different sets of default values for Optional Early Termination fields - Applicability, Date
        # and Electing Party. Each MCA uses a different default values set and there is no logic why particular MCA
        # uses a particular default value set.
        def checkOptionalEarlyTerminationDefaults(entity, option):

            if (option == 'defaults1'):
                self.assertEqual(entity['Opt Early Term Applicability'], 'true')
                self.assertEqual(entity['Opt Early Term Date'], 'NotSpecified')
                self.assertEqual(entity['Opt Early Term Electing Pty A'], 'Both')
            else:
                self.assertEqual(entity['Opt Early Term Applicability'], 'AsSpecifiedInMasterConfirmation')
                self.assertEqual(entity['Opt Early Term Date'], None)
                self.assertEqual(entity['Opt Early Term Electing Pty A'], None)

        for entity in pyscal.util.generateEntities(fw, "Equity (Index|Share) Swap", ('*Docs Type', '*'), ('Docs Sub Type', '*')):
            self.assert_(entity['Docs Sub Type'])

            if entity['Docs Type'] == 'Americas Master':

                if entity['Docs Sub Type'] == '2004 Interdealer':
                    checkOptionalEarlyTerminationDefaults(entity, 'defaults1')

                elif entity['Docs Sub Type'] == 'Private' or entity['Docs Sub Type'] == '2009 ISDA':
                    checkOptionalEarlyTerminationDefaults(entity, 'defaults2')
                    if entity['Docs Sub Type'] == '2009 ISDA':
                        self.assertEqual(entity['Break Funding Recovery'], False)

            elif entity['Docs Type'] == 'European Master':

                if entity['Docs Sub Type'] == '2009 ISDA':
                    checkOptionalEarlyTerminationDefaults(entity, 'defaults1')
                elif entity['Docs Sub Type'] == '2007 ISDA' or entity['Docs Sub Type'] == 'Private':
                    checkOptionalEarlyTerminationDefaults(entity, 'defaults2')

            elif entity['Docs Type'] == 'AEJ Master':

                if entity['Docs Sub Type'] == '2005 ISDA':
                    checkOptionalEarlyTerminationDefaults(entity, 'defaults1')
                elif entity['Docs Sub Type'] == '2008 ISDA' or entity['Docs Sub Type'] == 'Private':
                    checkOptionalEarlyTerminationDefaults(entity, 'defaults2')

            elif entity['Docs Type'] == 'PanAsia Master':

                if entity['Docs Sub Type'] == '2009 ISDA':
                    checkOptionalEarlyTerminationDefaults(entity, 'defaults1')
                elif entity['Docs Sub Type'] == 'Private':
                    checkOptionalEarlyTerminationDefaults(entity, 'defaults2')

            elif entity['Docs Type'] == 'Global Master':
                # only Private
                if entity['Docs Sub Type'] == 'Private':
                    checkOptionalEarlyTerminationDefaults(entity, 'defaults2')

            # functionality not available for 10.2.1, and only available in EIS
            elif entity['Docs Type'] == 'Emerging Master' and entity['Product Type'] == 'Equity Index Swap':
                # only Industry
                if entity['Docs Sub Type'] == 'Industry':
                    checkOptionalEarlyTerminationDefaults(entity, 'defaults1')

    def testOETFieldDependencies(self):

        # MCAs in 'specil_MCAs' are different compare to others in that sense
        # that OET Applicability cannot contain blank value (None)
        # On the top of that if OET Applicability = 'true' then
        # default values for OET Date and OET Electing Pty A
        # are not blank as opposed to all other MCAs
        special_MCAs = [ ('Americas Master', '2004 Interdealer'),
                         ('AEJ Master', '2005 ISDA'),
                         ('PanAsia Master', '2009 ISDA'),
                         ('European Master', '2009 ISDA'),
                         # not implemented for 10.2.1
                         ('Emerging Master', 'Industry')
                       ]
        other_MCAs = [ ('AEJ Master', '2008 ISDA'),
                       ('Americas Master', '2009 ISDA'),
                       ('European Master', '2007 ISDA'),
                       ('AEJ Master', 'Private'),
                       ('Americas Master', 'Private'),
                       ('European Master', 'Private'),
                       ('Global Master', 'Private')
                     ]

        # Check properties of a given attribute in terms of
        # its mandatory, enable, and default value
        def checkAttributeProperty(self, entity, attributes):
            for attribute in attributes:
                attr, isMandatory, isEnabled, value = attribute
                self.assertEqual(entity.isMandatory(attr), isMandatory)
                self.assertEqual(entity.isEnabled(attr), isEnabled)
                self.assertEqual(entity[attr], value)

        # Special OET depenedencies check when MCA is Emerging Master,
        # Docs sub type is 'Industry' and 'OET applicability' is 'true'.
        # There are 5 scenarioes to test, the details can be referred to
        # MWDEV-34111
        def checkOETEISEmergingIndustry(self, entity):
            # case 1: by default, 'OET Electing Pty A' is 'Both'
            cases = [ ('Notice Period Pty A', True, True, 1),
                      ('Notice Period Pty B', True, True, 1)
                    ]
            checkAttributeProperty(self, entity, cases)

            # case 2: 'OET Electing Pty A' as 'AsSpecifiedInMasterConfirmation'
            entity['Opt Early Term Electing Pty A'] = 'AsSpecifiedInMasterConfirmation'
            cases = [ ('Notice Period Pty A', True, True, 1),
                      ('Notice Period Pty B', True, True, 1)
                    ]
            checkAttributeProperty(self, entity, cases)

            # case 3: 'OET Electing Pty A' as 'We'
            entity['Opt Early Term Electing Pty A'] = 'We'
            cases = [ ('Notice Period Pty A', True, True, 1),
                      ('Notice Period Pty B', False, False, None)
                    ]
            checkAttributeProperty(self, entity, cases)

            # case 4: 'OET Electing Pty A' as 'Counterparty'
            entity['Opt Early Term Electing Pty A'] = 'Counterparty'
            cases = [ ('Notice Period Pty A', False, False, None),
                      ('Notice Period Pty B', True, True, 1)
                    ]
            checkAttributeProperty(self, entity, cases)

            # case 5: 'OET Electing Pty A' as None
            entity['Opt Early Term Electing Pty A'] = None
            error, dummy = entity.validateAttribute('Opt Early Term Electing Pty A')
            self.assertEqual(error, _pyscal.ErrorSeverity.ES_Error)

        for entity in pyscal.util.generateEntities(fw, "Equity (Index|Share) Swap", ('*Docs Type', '*'), ('Docs Sub Type', '*')):
            self.assert_(entity['Docs Sub Type'])

            MCA = (entity['Docs Type'], entity['Docs Sub Type'])
            if (MCA in [('Emerging Master', 'Industry')] and entity['Product Type'] == "Equity Share Swap"):
                continue

            if MCA in special_MCAs or MCA in other_MCAs:
                applicability_values = [ 'true', 'false', 'AsSpecifiedInMasterConfirmation']
                for applicability in applicability_values:
                    entity['Opt Early Term Applicability'] = applicability

                    if entity['Opt Early Term Applicability'] == 'true' and MCA in special_MCAs:
                        self.assertEqual(entity['Opt Early Term Date'], 'NotSpecified')
                        self.assertEqual(entity['Opt Early Term Electing Pty A'], 'Both')

                        if MCA in [('Emerging Master', 'Industry')] and entity['Product Type'] == "Equity Index Swap":
                            checkOETEISEmergingIndustry(self, entity)
                    else:
                        self.assertEqual(entity['Opt Early Term Date'], None)
                        self.assertEqual(entity['Opt Early Term Electing Pty A'], None)

                    if MCA in [('Americas Master', '2009 ISDA')]:
                        if entity['Opt Early Term Applicability'] == 'true':
                            self.assertEqual(entity['Break Funding Recovery'], True)
                        else:
                            self.assertEqual(entity['Break Funding Recovery'], False)

class FxRateMixin(object):

    """Tests for the FX Rate Functionality of Equity Share Swaps.  This work relates to bug 29775"""

    def createEntity(self, *args):

        if len(args) == 1:
            params = args[0]
        else:
            params = {}
        entity = self.createEntity(**params)

        # To test FX Rate currency and notional currency must be different
        entity['Currency'] = 'GBP'
        entity['Notional Currency'] = 'USD'
        return entity

    def performTestForAllMCAs(self, test):
        """Perform a given test for all the MCAs to which FX Rate is availible"""
        # Create an entity so that FX Rate is relevant.
        for MCA in self.validMCAs:
            entity = FxRateMixin.createEntity(self, {'docsType': MCA[0]})
            entity['Docs Sub Type'] = MCA[1]
            test(self)

    # Disabled for now as it looks like FX Rate will no longer apply to only specific MCAs
    def testThatCorrectMCAsAreBeingChecked(self):
        """Test that this test class is checking the test for the correct MCAs.  This should catch any
           changes to the MCAs to which FX Rate applies to."""

        availibleDocsTypes=['American', 'AEJ', 'European', 'Japan']
        # Detect the MCAs that FX Rate is valid for in the templates.
        autodetectedValidMCAs=[]
        for docsType in availibleDocsTypes:
            for MCA in self.availalbleMCAList:
                entity = FxRateMixin.createEntity(self, {'docsType':docsType} )
                entity['Docs Sub Type'] = MCA
                if entity.callFunction("FxRateIsRequired"):
                    autodetectedValidMCAs.append((docsType, MCA))

        self.assertEqual(len(self.validMCAs), len(autodetectedValidMCAs), "Not all of the MCAs that FX Rate is valid for are being covered.")
        # Check that every auto dected valid MCA it being
        for autoMCA in autodetectedValidMCAs:
            try:
                index = self.validMCAs.index( autoMCA )
            except ValueError, ex:
                raise AssertionError( "MCA that FX Rate is valid for is not being covered by these test" )

    def testFXRateMandatoryForAllMCAs(self):
        def doTestFXRateMandatory(self):
            """Test that the FX Rate field is mandatory at appropriate times"""
            self.entity['Reference Initial Price'] = None
            self.checkNotRequired('FX Rate')
            self.entity['Reference Initial Price'] = 1.0
            self.checkRequired('FX Rate')

        """Test that the FX Rate field is mandatory at appropriate times for all MCAs"""
        self.performTestForAllMCAs(doTestFXRateMandatory)

    def testFXRateFieldsRelevancyForAllMCAs(self):
        def doTestFXRateFieldsRelevant(self):
            """Test that the FX Rate field is relevant at appropriate times"""
            self.checkRelevant('FX Rate')
            self.checkRelevant('Reference Initial Price')

            # Check relevancy for amendment types (position change in equity terms)
            self.amend()
            self.checkRelevant('IncTerm FX Rate')
            self.checkRelevant('IncTerm Reference Share Price')

        """Test that the FX Rate field is relevant at appropriate times for all MCAs"""
        self.performTestForAllMCAs(doTestFXRateFieldsRelevant)

    def testFXRateCalculationFunction(self):
        """Test that FX Rate's calcualation function computes the correct value."""
        entity = FxRateMixin.createEntity(self)
        entity['Initial Price'] = 500.0
        entity['Reference Initial Price'] = 2000.0
        self.check('FX Rate', 4)

    def testFXRateDependencyTriangle(self):
        """Test that the FX Rate, Initial Price, and Reference Initial Price calcualation functions handle
           the dependences involved these cross dependent calculation functions."""

        entity = FxRateMixin.createEntity(self)
        entity['Initial Price'] = 500.0
        entity['Reference Initial Price'] = 2000.0
        self.check('FX Rate', 4)

        entity = FxRateMixin.createEntity(self)
        entity['Initial Price'] = 500.0
        entity['FX Rate'] = 4
        self.check('Reference Initial Price', 2000.0)

        entity = FxRateMixin.createEntity(self)
        entity['Reference Initial Price'] = 2000.0
        entity['FX Rate'] = 4
        self.check('Initial Price', 500.0)

    def testPostAmenmentFXRateTrade(self):
        """Test that the post amendment FX Rate's calcualation function computes the correct value."""

        FxRateMixin.createEntity(self)
        self.entity['Initial Price'] = 100.0
        self.entity['FX Rate'] = 0.5
        self.entity['Number Of Shares'] = 500
        self.entity['Valuation Frequency'] = '1m'

       # Now amend the trade with an increase.
        self.amend(amendmentType='Increase')
        self.entity['IncTerm Initial Price'] = 50.0
        self.entity['IncTerm FX Rate'] = 2
        self.entity['IncTerm Number Of Shares'] = 100

        self.check('IncTerm Reference Share Price', 100)
        self.check('Initial Price', 100)
        self.check('Reference Initial Price', 50)

    def testRoundingErrorsAreNotIntroduced(self):
        FxRateMixin.createEntity(self)
        self.entity['Reference Initial Price'] = 10.0
        self.entity['Initial Price'] = 10.0
        self.entity['Initial Price'] = 7.0
        # Previously this was being recalculated as 9.9999997
        self.check('Reference Initial Price', 10)

if __name__ == "__main__":
    PyscalTestProgram()
