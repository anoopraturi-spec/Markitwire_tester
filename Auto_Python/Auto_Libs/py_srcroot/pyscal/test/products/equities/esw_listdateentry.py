import pyscal
import pyscal.factoryplus
import _pyscal

import equityswap

import copy
import datetime
from pyscal.test import PyscalTestProgram, PyscalTestCase

import copy

fw = pyscal.factoryplus.FactoriesWrapper()

class TestCsvProcessing(PyscalTestCase):

    def testEmptyCSV(self):

        fw.factories.typeFactory.SetOpenDialogContentString("")
        entity = pyscal.Entity('Equity Index Swap', fw.factories)
        entity['List Date Entry Scheduling'] = True
        self.assertEqual(entity.DoImportScheduleFromCsv(), "Missing CSV headers")

    def testInvalidDate1(self):

        fw.factories.typeFactory.SetOpenDialogContentString("""\
valuationStart,valuationEnd,equityPaymentStart,equityPaymentEnd,interestFixing,interestPaymentStart,interestPaymentEnd
2000-XX-01,2000-02-01,2000-03-01,2000-04-01,2000-05-01,2000-06-01,2000-07-01
2000-01-02,2000-02-02,2000-03-02,2000-04-02,2000-05-02,2000-06-02,2000-07-02
""")
        entity = pyscal.Entity('Equity Index Swap', fw.factories)
        entity['List Date Entry Scheduling'] = True
        self.assertEqual(entity.DoImportScheduleFromCsv(), 'Invalid date value \'2000-XX-01\' line 1 column 1')

    def testInvalidDate2(self):

        fw.factories.typeFactory.SetOpenDialogContentString("""\
valuationStart,valuationEnd,equityPaymentStart,equityPaymentEnd,interestFixing,interestPaymentStart,interestPaymentEnd
2000-01-01,2000-02-01,2000-03-01,2000-04-01,2000-05-01,2000-06-01,2000-07-01
2000-01-02,2000-02-01,2000-03-32,2000-04-02,2000-05-02,2000-06-02,2000-07-02
""")
        entity = pyscal.Entity('Equity Index Swap', fw.factories)
        entity['List Date Entry Scheduling'] = True
        self.assertEqual(entity.DoImportScheduleFromCsv(), 'Invalid date value \'2000-03-32\' line 2 column 3')

    def testDuplicateColumn(self):

        fw.factories.typeFactory.SetOpenDialogContentString("""\
equityPaymentStart,valuationEnd,equityPaymentStart,equityPaymentEnd,interestFixing,interestPaymentStart,interestPaymentEnd
2000-01-01,2000-02-01,2000-03-01,2000-04-01,2000-05-01,2000-06-01,2000-07-01
2000-01-02,2000-02-02,2000-03-02,2000-04-02,2000-05-02,2000-06-02,2000-07-02
""")
        entity = pyscal.Entity('Equity Index Swap', fw.factories)
        entity['List Date Entry Scheduling'] = True
        self.assertEqual(entity.DoImportScheduleFromCsv(), 'Duplicate column headings: equityPaymentStart')

    def testDuplicateColumns2(self):

        fw.factories.typeFactory.SetOpenDialogContentString("""\
valuationStart,valuationEnd,valuationStart,valuationEnd,interestFixing,interestPaymentStart,interestPaymentEnd
2000-01-01,2000-02-01,2000-03-01,2000-04-01,2000-05-01,2000-06-01,2000-07-01
2000-01-02,2000-02-02,2000-03-02,2000-04-02,2000-05-02,2000-06-02,2000-07-02
""")
        entity = pyscal.Entity('Equity Index Swap', fw.factories)
        entity['List Date Entry Scheduling'] = True
        self.assertEqual(entity.DoImportScheduleFromCsv(), 'Duplicate column headings: valuationStart, valuationEnd')

    def testMisnamedColumn(self):

        fw.factories.typeFactory.SetOpenDialogContentString("""\
foo,valuationEnd,equityPaymentStart,equityPaymentEnd,interestFixing,interestPaymentStart,interestPaymentEnd
2000-01-01,2000-02-01,2000-03-01,2000-04-01,2000-05-01,2000-06-01,2000-07-01
2000-01-02,2000-02-02,2000-03-02,2000-04-02,2000-05-02,2000-06-02,2000-07-02
""")
        entity = pyscal.Entity('Equity Index Swap', fw.factories)
        entity['List Date Entry Scheduling'] = True
        self.assertEqual(entity.DoImportScheduleFromCsv(), 'Unknown column heading \'foo\'')

    def testColumnSizeMismatch(self):

        fw.factories.typeFactory.SetOpenDialogContentString("""\
valuationStart,valuationEnd,equityPaymentStart,equityPaymentEnd,interestFixing,interestPaymentStart,interestPaymentEnd
2000-01-01,2000-02-01,2000-03-01,2000-04-01,2000-05-01
2000-01-02,2000-02-02,2000-03-02,2000-04-02,2000-05-02,2000-06-02,2000-07-02
""")
        entity = pyscal.Entity('Equity Index Swap', fw.factories)
        entity['List Date Entry Scheduling'] = True
        self.assertEqual(entity.DoImportScheduleFromCsv(), 'Incorrect number of CSV columns on line 1 (5), expected 7')

    def testIncorrectNumberOfColumns(self):

        fw.factories.typeFactory.SetOpenDialogContentString("""\
valuationStart,valuationEnd,equityPaymentStart,equityPaymentEnd,interestFixing,interestPaymentStart,interestPaymentEnd,foo
2000-01-01,2000-02-01,2000-03-01,2000-04-01,2000-05-01,2000-06-01,2000-07-01
2000-01-02,2000-02-02,2000-03-02,2000-04-02,2000-05-02,2000-06-02,2000-07-02
""")
        entity = pyscal.Entity('Equity Index Swap', fw.factories)
        entity['List Date Entry Scheduling'] = True
        self.assertEqual(entity.DoImportScheduleFromCsv(), 'Incorrect number of CSV headers (8), expected 7')

    def testHappyPathBlankLines(self):

        fw.factories.typeFactory.SetOpenDialogContentString("""\
valuationStart,valuationEnd,equityPaymentStart,equityPaymentEnd,interestFixing,interestPaymentStart,interestPaymentEnd
2000-01-01,2000-02-01,2000-03-01,2000-04-01,2000-05-01,2000-06-01,2000-07-01

2000-01-02,2000-02-02,2000-03-02,2000-04-02,2000-05-02,2000-06-02,2000-07-02

""")
        entity = pyscal.Entity('Equity Index Swap', fw.factories)
        entity['List Date Entry Scheduling'] = True
        self.assertEqual(entity.DoImportScheduleFromCsv(), None)

        for month, attr in [
            [1, 'Equity Start Dates'],
            [2, 'Equity End Dates'],
            [3, 'Equity Payment Start Dates'],
            [4, 'Equity Payment End Dates'],
            [5, 'Fixing Dates'],
            [6, 'Interest Start Dates'],
            [7, 'Interest End Dates']]:

            dates = [datetime.date(2000, month, i) for i in range(1, 3)]
            self.assertEqual(entity[attr], dates)

    def testHappyPathExcelEmptyRow(self):

        fw.factories.typeFactory.SetOpenDialogContentString("""\
valuationStart,valuationEnd,equityPaymentStart,equityPaymentEnd,interestFixing,interestPaymentStart,interestPaymentEnd
2000-01-01,2000-02-01,2000-03-01,2000-04-01,2000-05-01,2000-06-01,2000-07-01
,,,,,,
2000-01-02,2000-02-02,2000-03-02,2000-04-02,2000-05-02,2000-06-02,2000-07-02
""")
        entity = pyscal.Entity('Equity Index Swap', fw.factories)
        entity['List Date Entry Scheduling'] = True
        self.assertEqual(entity.DoImportScheduleFromCsv(), None)

        for month, attr in [
            [1, 'Equity Start Dates'],
            [2, 'Equity End Dates'],
            [3, 'Equity Payment Start Dates'],
            [4, 'Equity Payment End Dates'],
            [5, 'Fixing Dates'],
            [6, 'Interest Start Dates'],
            [7, 'Interest End Dates']]:

            dates = [datetime.date(2000, month, i) for i in range(1, 3)]
            self.assertEqual(entity[attr], dates)

    def testHappyPath(self):

        fw.factories.typeFactory.SetOpenDialogContentString("""\
valuationStart,valuationEnd,equityPaymentStart,equityPaymentEnd,interestFixing,interestPaymentStart,interestPaymentEnd
2000-01-01,2000-02-01,2000-03-01,2000-04-01,2000-05-01,2000-06-01,2000-07-01
2000-01-02,2000-02-02,2000-03-02,2000-04-02,2000-05-02,2000-06-02,2000-07-02
""")
        entity = pyscal.Entity('Equity Index Swap', fw.factories)
        entity['List Date Entry Scheduling'] = True
        self.assertEqual(entity.DoImportScheduleFromCsv(), None)

        for month, attr in [
            [1, 'Equity Start Dates'],
            [2, 'Equity End Dates'],
            [3, 'Equity Payment Start Dates'],
            [4, 'Equity Payment End Dates'],
            [5, 'Fixing Dates'],
            [6, 'Interest Start Dates'],
            [7, 'Interest End Dates']]:

            dates = [datetime.date(2000, month, i) for i in range(1, 3)]
            self.assertEqual(entity[attr], dates)

    def testValuationDatesLengthMismatch(self):

        fw.factories.typeFactory.SetOpenDialogContentString("""\
valuationStart,valuationEnd,equityPaymentStart,equityPaymentEnd,interestFixing,interestPaymentStart,interestPaymentEnd
2000-01-01,2000-02-01,2000-03-01,2000-04-01,2000-05-01,2000-06-01,2000-07-01
          ,2000-02-02,2000-03-02,2000-04-02,2000-05-02,2000-06-02,2000-07-02
          ,          ,          ,          ,2000-05-03,2000-06-03,2000-07-03
          ,          ,          ,          ,2000-05-04,          ,
          ,          ,          ,          ,2000-05-05,          ,
""")
        entity = pyscal.Entity('Equity Index Swap', fw.factories)
        entity['List Date Entry Scheduling'] = True
        self.assertEqual(entity.DoImportScheduleFromCsv(), 'The following column pairs must contain the same number of elements: (valuationStart, valuationEnd)')

    def testPaymentDatesLengthMismatch(self):

        fw.factories.typeFactory.SetOpenDialogContentString("""\
valuationStart,valuationEnd,equityPaymentStart,equityPaymentEnd,interestFixing,interestPaymentStart,interestPaymentEnd
2000-01-01,2000-02-01,2000-03-01,2000-04-01,2000-05-01,2000-06-01,2000-07-01
          ,          ,2000-03-02,2000-04-02,2000-05-02,2000-06-02,2000-07-02
          ,          ,2000-03-03,          ,2000-05-03,2000-06-03,2000-07-03
          ,          ,          ,          ,2000-05-04,          ,
          ,          ,          ,          ,2000-05-05,          ,
""")
        entity = pyscal.Entity('Equity Index Swap', fw.factories)
        entity['List Date Entry Scheduling'] = True
        self.assertEqual(entity.DoImportScheduleFromCsv(), 'The following column pairs must contain the same number of elements: (equityPaymentStart, equityPaymentEnd)')

    def testInterestDatesLengthMismatch(self):

        fw.factories.typeFactory.SetOpenDialogContentString("""\
valuationStart,valuationEnd,equityPaymentStart,equityPaymentEnd,interestFixing,interestPaymentStart,interestPaymentEnd
2000-01-01,2000-02-01,2000-03-01,2000-04-01,2000-05-01,2000-06-01,2000-07-01
          ,          ,2000-03-02,2000-04-02,2000-05-02,2000-06-02,2000-07-02
          ,          ,          ,          ,2000-05-03,2000-06-03,2000-07-03
          ,          ,          ,          ,2000-05-04,          ,2000-07-04
          ,          ,          ,          ,2000-05-05,          ,2000-07-05
""")
        entity = pyscal.Entity('Equity Index Swap', fw.factories)
        entity['List Date Entry Scheduling'] = True
        self.assertEqual(entity.DoImportScheduleFromCsv(), 'The following column pairs must contain the same number of elements: (interestPaymentStart, interestPaymentEnd)')

    def testMultipleLengthMismatch(self):

        fw.factories.typeFactory.SetOpenDialogContentString("""\
valuationStart,valuationEnd,equityPaymentStart,equityPaymentEnd,interestFixing,interestPaymentStart,interestPaymentEnd
2000-01-01,2000-02-01,2000-03-01,2000-04-01,2000-05-01,2000-06-01,2000-07-01
2000-01-02,          ,2000-03-02,2000-04-02,2000-05-02,2000-06-02,2000-07-02
          ,          ,          ,2000-04-03,2000-05-03,2000-06-03,2000-07-03
          ,          ,          ,          ,2000-05-04,          ,2000-07-04
          ,          ,          ,          ,2000-05-05,          ,2000-07-05
""")
        entity = pyscal.Entity('Equity Index Swap', fw.factories)
        entity['List Date Entry Scheduling'] = True
        self.assertEqual(entity.DoImportScheduleFromCsv(), 'The following column pairs must contain the same number of elements: (valuationStart, valuationEnd), (equityPaymentStart, equityPaymentEnd), (interestPaymentStart, interestPaymentEnd)')

    def testHappyPathOddSizedRows(self):

        fw.factories.typeFactory.SetOpenDialogContentString("""\
valuationStart,valuationEnd,equityPaymentStart,equityPaymentEnd,interestFixing,interestPaymentStart,interestPaymentEnd
2000-01-01,2000-02-01,2000-03-01,2000-04-01,2000-05-01,2000-06-01,2000-07-01
          ,          ,2000-03-02,2000-04-02,2000-05-02,2000-06-02,2000-07-02
          ,          ,          ,          ,2000-05-03,2000-06-03,2000-07-03
          ,          ,          ,          ,2000-05-04,          ,
          ,          ,          ,          ,2000-05-05,          ,
""")
        entity = pyscal.Entity('Equity Index Swap', fw.factories)
        entity['List Date Entry Scheduling'] = True
        self.assertEqual(entity.DoImportScheduleFromCsv(), None)

        for month, attr, len in [
            [1, 'Equity Start Dates', 1],
            [2, 'Equity End Dates', 1],
            [3, 'Equity Payment Start Dates', 2],
            [4, 'Equity Payment End Dates', 2],
            [5, 'Fixing Dates', 5],
            [6, 'Interest Start Dates', 3],
            [7, 'Interest End Dates', 3]]:

            dates = [datetime.date(2000, month, i) for i in range(1, len + 1)]
            self.assertEqual(entity[attr], dates)

    def testFixedUnexpectedColumns(self):

        fw.factories.typeFactory.SetOpenDialogContentString("""\
valuationStart,valuationEnd,equityPaymentStart,interestFixing,interestPaymentStart,interestPaymentEnd
2000-01-01,2000-02-01,2000-03-01,2000-04-01,2000-05-01,2000-06-01
2000-01-02,2000-02-02,2000-03-02,2000-04-02,2000-05-02,2000-06-02
""")
        entity = pyscal.Entity('Equity Index Swap', fw.factories)
        entity['List Date Entry Scheduling'] = True
        entity['Fixed Rate Indicator'] = True
        self.assertEqual(entity.DoImportScheduleFromCsv(), 'Unexpected columns: interestFixing')

    def testHappyPathFixedLeg(self):

        fw.factories.typeFactory.SetOpenDialogContentString("""\
valuationStart,valuationEnd,equityPaymentStart,equityPaymentEnd,interestPaymentStart,interestPaymentEnd
2000-01-01,2000-02-01,2000-03-01,2000-04-01,2000-05-01,2000-06-01
2000-01-02,2000-02-02,2000-03-02,2000-04-02,2000-05-02,2000-06-02
""")
        entity = pyscal.Entity('Equity Index Swap', fw.factories)
        entity['List Date Entry Scheduling'] = True
        entity['Fixed Rate Indicator'] = True
        self.assertEqual(entity.DoImportScheduleFromCsv(), None)

        for month, attr in [
            [1, 'Equity Start Dates'],
            [2, 'Equity End Dates'],
            [3, 'Equity Payment Start Dates'],
            [4, 'Equity Payment End Dates'],
            [5, 'Interest Start Dates'],
            [6, 'Interest End Dates']]:

            dates = [datetime.date(2000, month, i) for i in range(1, 3)]
            self.assertEqual(entity[attr], dates)

    def testSyntheticUnexpectedColumns(self):

        fw.factories.typeFactory.SetOpenDialogContentString("""\
valuationStart,interestFixing,interestPaymentStart,interestPaymentEnd
2000-01-01,2000-02-01,2000-03-01,2000-04-01
2000-01-02,2000-02-02,2000-03-02,2000-04-02
""")
        entity = pyscal.Entity('Equity Index Swap', fw.factories)
        entity['List Date Entry Scheduling'] = True
        entity['Synthetic'] = True
        self.assertEqual(entity.DoImportScheduleFromCsv(), 'Unexpected columns: interestFixing, interestPaymentStart, interestPaymentEnd')

    def testHappyPathSynthetic(self):

        fw.factories.typeFactory.SetOpenDialogContentString("""\
valuationStart,valuationEnd,equityPaymentStart,equityPaymentEnd
2000-01-01,2000-02-01,2000-03-01,2000-04-01
2000-01-02,2000-02-02,2000-03-02,2000-04-02
""")
        entity = pyscal.Entity('Equity Index Swap', fw.factories)
        entity['List Date Entry Scheduling'] = True
        entity['Synthetic'] = True
        self.assertEqual(entity.DoImportScheduleFromCsv(), None)

        for month, attr in [
            [1, 'Equity Start Dates'],
            [2, 'Equity End Dates'],
            [3, 'Equity Payment Start Dates'],
            [4, 'Equity Payment End Dates']]:

            dates = [datetime.date(2000, month, i) for i in range(1, 3)]
            self.assertEqual(entity[attr], dates)

class TestListDateEntry(PyscalTestCase):

    # As per new functionality setting to LDE mode resets all optional attributes
    # Use this function to test old test cases by settings the attributes prior to called assert
    def setPDparams(self,entity):
        entity['Valuation Frequency'] = '2m'
        entity['Payment Frequency'] = '3m'
        entity['Payment Date Offset'] = 3
        entity['Fixing Days Offset'] = -2

    def createEntity(self):

        # Create a representative entity
        entity = pyscal.Entity('Equity Index Swap', fw.factories)
        entity['Docs Type'] = 'Americas Master'
        entity['Tenor'] = '1y'
        entity.nextButton()
        entity['Trade Date'] = datetime.date(2009,8,4) # Want an arbitrary but fixed date
        entity['Docs Sub Type'] = '2009 ISDA'
        self.setPDparams(entity)

        return entity

    def testGridValidation(self):

        entity = self.createEntity()
        entity['List Date Entry Scheduling'] = True

        for attr_templ in [
            'Equity %s Dates',
            'Equity Payment %s Dates',
            'Interest %s Dates',
            ]:

            start_attr, end_attr = attrs = [attr_templ % x for x in ('Start', 'End')]
            def checkok():
                for attr in attrs:
                    self.assertEqual(entity.validateAttribute(attr), (_pyscal.ErrorSeverity.ES_NoError, []))
            checkok()

            #Block Comment out Start date rules as no longer applicable
            '''
            # Change start dates without changing end dates
            for index in (1, len(entity[start_attr]) - 1):
                tmp = entity[start_attr][index]
                entity[start_attr][index] = tmp + datetime.timedelta(1)
                validity, errors = entity.validateAttribute(start_attr)
                self.assertEqual(validity, _pyscal.ErrorSeverity.ES_Error)
                self.assert_(errors[0].find('Element must match preceeding end date') >= 0)
                entity[start_attr][index] = tmp
                checkok()

            # Make first start date >= to second
            for delta in (0, 1):
                tmp = entity[start_attr][0]
                entity[start_attr][0] = entity[start_attr][1] + datetime.timedelta(delta)
                validity, errors = entity.validateAttribute(start_attr)
                self.assertEqual(validity, _pyscal.ErrorSeverity.ES_Error)
                self.assert_(errors[0].find('Element must be after preceeding start date') >= 0)
                entity[start_attr][0] = tmp
            '''
            # Make last end date <= to penultimate
            for delta in (0, -1):
                tmp = entity[end_attr][-1]
                entity[end_attr][-1] = entity[end_attr][-2] + datetime.timedelta(delta)
                validity, errors = entity.validateAttribute(end_attr)
                self.assertEqual(validity, _pyscal.ErrorSeverity.ES_Error)
                self.assert_(errors[0].find('Element must be after preceeding end date') >= 0)
                entity[end_attr][-1] = tmp

    def testSwitching(self):

        entity = self.createEntity()

        def triggerCalculationFunctions():
            """Do something to make sure the the relevant calculation functions fire"""
            pdo = entity['Payment Date Offset']
            entity['Payment Date Offset'] = pdo + 1
            entity['Payment Date Offset'] = pdo

        # These are my magically known dates
        expectedCalculated = {
            'Equity Start Dates': [datetime.date(2009, 8, 4), datetime.date(2009, 10, 5), datetime.date(2009, 12, 4), datetime.date(2010, 2, 4), datetime.date(2010, 4, 5), datetime.date(2010, 6, 4)],
            'Equity End Dates': [datetime.date(2009, 10, 5), datetime.date(2009, 12, 4), datetime.date(2010, 2, 4), datetime.date(2010, 4, 5), datetime.date(2010, 6, 4), datetime.date(2010, 8, 4)],
            'Equity Payment Start Dates': [datetime.date(2009, 8, 7), datetime.date(2009, 10, 8), datetime.date(2009, 12, 9), datetime.date(2010, 2, 9), datetime.date(2010, 4, 8), datetime.date(2010, 6, 9)],
            'Equity Payment End Dates': [datetime.date(2009, 10, 8), datetime.date(2009, 12, 9), datetime.date(2010, 2, 9), datetime.date(2010, 4, 8), datetime.date(2010, 6, 9), datetime.date(2010, 8, 9)],
            'Fixing Dates': [datetime.date(2009, 8, 5), datetime.date(2009, 11, 5), datetime.date(2010, 2, 5), datetime.date(2010, 5, 5)],
            'Interest Start Dates': [datetime.date(2009, 8, 7), datetime.date(2009, 11, 9), datetime.date(2010, 2, 9), datetime.date(2010, 5, 7)],
            'Interest End Dates': [datetime.date(2009, 11, 9), datetime.date(2010, 2, 9), datetime.date(2010, 5, 7), datetime.date(2010, 8, 9)],
        }
        expected = copy.deepcopy(expectedCalculated)

        def checkSchedule(expected):
            for attr, values in expected.iteritems():
                self.assertEqual([d for d in entity[attr]], expected[attr])

        # By default the entity should be in calculated scheduling mode
        self.assert_(entity['Parameter Driven Scheduling'])
        self.assert_(not entity['List Date Entry Scheduling'])
        checkSchedule(expectedCalculated)

        def checkMutableDates():

            # Save state
            startDate = entity['Start Date']
            effectiveDate = entity['Effective Date']
            terminationDate = entity['Termination Date']

            # In calculated mode it should be possible to change the start date (independent
            # of the trade date)
            entity['Start Date'] = datetime.date(2009,8,5)
            self.assertEqual(entity['Start Date'], datetime.date(2009,8,5))
            self.assertEqual(entity['Trade Date'], datetime.date(2009,8,4))

            # Effective Date as well
            effectiveDate = entity['Effective Date']
            entity['Effective Date'] = datetime.date(2009,9,11)
            self.assertEqual(entity['Effective Date'], datetime.date(2009,9,11))

            # Termination Date too
            terminationDate = entity['Termination Date']
            self.assertEqual(entity['Termination Date'], datetime.date(2010,8,10))
            entity['Termination Date'] = datetime.date(2010,9,10)
            self.assertEqual(entity['Termination Date'], datetime.date(2010,9,10))

            # Restore state
            entity['Termination Date'] = terminationDate
            entity['Effective Date'] = effectiveDate
            entity['Start Date'] = startDate

        checkMutableDates()

        # Switch to manual mode
        entity['Parameter Driven Scheduling'] = False
        self.assert_(not entity['Parameter Driven Scheduling'])
        self.assert_(entity['List Date Entry Scheduling'])
        self.setPDparams(entity)

        # The switch to manual mode itself shouldn't change any of the dates
        checkSchedule(expectedCalculated)

        # but they can be changed manually and shouldn't get recalculated
        def setNthDateElem(attr, n, value):
            entity[attr][n] = value
            expected[attr][n] = value
        setNthDateElem('Equity Start Dates', 0, datetime.date(2009, 8, 3))
        setNthDateElem('Equity End Dates', 0, datetime.date(2009, 10, 6))
        setNthDateElem('Equity Payment Start Dates', 0, datetime.date(2009, 8, 8))
        setNthDateElem('Equity Payment End Dates', 0, datetime.date(2009, 10, 10))
        setNthDateElem('Fixing Dates', 0, datetime.date(2009, 8, 6))
        setNthDateElem('Interest Start Dates', 0, datetime.date(2009, 8, 12))
        setNthDateElem('Interest End Dates', 0, datetime.date(2009, 11, 8))
        triggerCalculationFunctions()
        checkSchedule(expected)

        # As well as simple alterations like changing the first date, it should be possible
        # to completely change the dates, for example by deleting them all
        for attr in expected.keys():
            entity[attr] = ""
            expected[attr] = []
        triggerCalculationFunctions()
        checkSchedule(expected)

        # Switching to manual mode should reset all optional parameters
        entity['Parameter Driven Scheduling'] = True
        self.assert_(entity['Parameter Driven Scheduling'])
        self.assert_(not entity['List Date Entry Scheduling'])
        self.setPDparams(entity)

        entity['Parameter Driven Scheduling'] = False
        self.assert_(not entity['Parameter Driven Scheduling'])
        self.assert_(entity['List Date Entry Scheduling'])
        self.assertIsNone(entity['Valuation Frequency'])
        self.assertIsNone(entity['Payment Frequency'])
        self.assertIsNone(entity['Valuation Day'])
        self.assertIsNone(entity['Payment Date Offset'])
        self.assertIsNone(entity['Fixing Days Offset'])

        # Changing back to calculated mode should recalculate the calculations
        entity['Parameter Driven Scheduling'] = True
        self.assert_(entity['Parameter Driven Scheduling'])
        self.assert_(not entity['List Date Entry Scheduling'])
        self.setPDparams(entity)
        checkSchedule(expectedCalculated)

        checkMutableDates()

        # Mutate elements one by one
        for attr in (
                'Equity Start Dates',
                'Equity End Dates',
                'Equity Payment Start Dates',
                'Equity Payment End Dates',
                'Fixing Dates',
                'Interest Start Dates',
                'Interest End Dates',
                ):
            entity['Parameter Driven Scheduling'] = False
            entity[attr] = ""
            entity['Parameter Driven Scheduling'] = True
            self.setPDparams(entity)
            checkSchedule(expectedCalculated)

    def _testListDateEntry(self):

        counter = 0
        for entity in pyscal.util.generateEntities(fw, 'Equity (Index|Share) Swap',
                ('Docs Type', '*'),
                ('Tenor', ['1y',]),
                ('*Docs Sub Type', '*'),
                ('Valuation Frequency', ['6m',])):

            entity['Payment Frequency'] = entity['Valuation Frequency']

            # Just for development. REMOVE-ME
            if counter > 0:
                print 'Skipping the rest for now...'
                break
            print counter
            counter += 1

            entity['Start Date'] = datetime.date(2009,8,4) #Arbitrary

            # By default, the entity should be in parameter driven mode, with generated
            # schedules
            self.assert_(entity['Parameter Driven Scheduling'])
            self.assert_(not entity['List Date Entry Scheduling'])

            def checkCalculatedSchedule():
                """Check that the schedules have been calculated according to the parameters"""
                expectedSchedule = equityswap.getEntityScheduleDates(entity)

                print expectedSchedule

                for attr in 'Valuation Dates', 'Equity Start Dates', 'Equity End Dates', 'Payment Dates':
                    self.assertEqual([d for d in entity[attr]], expectedSchedule[attr])

                self.assertEqual(entity['Final Valuation Date'], expectedSchedule['Final Valuation Date'])

            checkCalculatedSchedule()

            # Move to manual mode, schedule should still be calculated
            entity['List Date Entry Scheduling'] = True
            self.assert_(entity['List Date Entry Scheduling'])
            self.assert_(not entity['Parameter Driven Scheduling'])
            checkCalculatedSchedule()

            # Modify the schedules




if __name__ == "__main__":
    PyscalTestProgram()
