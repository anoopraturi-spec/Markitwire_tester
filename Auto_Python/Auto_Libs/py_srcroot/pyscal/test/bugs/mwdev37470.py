import pyscal
import pyscal.factoryplus
from datetime import datetime
from pyscal.test import PyscalTestProgram, PyscalTestCase
from test_common import gen_curried_tests

# the global factory used for this test
fw = pyscal.factoryplus.FactoriesWrapper()

class TestEURTenors(PyscalTestCase):

    """ Some of the tenors associated with EURIBOR will NO longer be available from  a certain date. this test is to
        check that those tenors are removed after that date """

    def validateTest(self, ent):

        """ check for preconditions for the test as a whole """
        # make sure the global value is as expected (from py_srcroot/static/global_attributes.py)
        globalCutoff = ent.evaluate('ServerFunction("GetGlobalAttribute", true, "EURIBORReutersDeprecationDate")')
        self.assertEqual(globalCutoff, '01/10/2013')

        # check that the current date (as used in the templates) is after this date
        self.assertTrue(ent.evaluate('NowGMT()') > datetime(2013,10,1))

    def checkNumErrors(self, ent, expected):
        """ check that the number of rules broken matches the expected """

        errors = ent.errors()
        # remove spurious empty string in ithe list of errors
        if len(errors)>0 and errors[0]=='':
            errors.pop(0)

        # debug builds report duplicate errors twice, opt does not
        if expected == 2:
            self.assertTrue(len(errors)==1 or len(errors)==2, errors)
        else:
            self.assertEqual(len(errors), expected, errors)

    def setValues(self, ent, values):

        """ apply a set of values to the entity """
        for attr, val in values:
            ent[attr] = val

    def validateTenors(self, ent, firstField, secondField, thirdField = None, fourthField = None):

        #numFields = 2 if thirdField is None else 4 # 2 or 4
        numFields = 2

        # assign invalid values after cut off date
        ent[firstField] = '3w'
        ent[secondField] = '10m'
        if thirdField:
            ent[thirdField] = '4w'
            ent[fourthField] = '11m'
        self.checkNumErrors(ent, numFields) # should be numFields errors

        # now swtich to a date before the cut off
        oldDate = '12 Aug 2013'
        ent['Trade Date'] = oldDate
        ent['Start Date'] = oldDate
        if ent['Product Type'] == 'Swaption':
            ent['Option Expiration Date'] = '12 Aug 2013'
        self.checkNumErrors(ent, 0) # should be no errors

    commonValues = [
        ('Party A', pyscal.static_data.traderA.defaultLE.bic),
        ('Party B', pyscal.static_data.traderB.defaultLE.bic),
        ('Book ID', 'Book1'),
        ('Notional', '7M'),
       ]

    # "1w;2w;1m;2m;3m;6m;9m;12m"
    #  "1w;2w;3w;1m;2m;3m;4m;5m;6m;7m;8m;9m;10m;11m;12m"
    # the set of test cases
    cases = {
               'SCIRS' :
                {
                    "entityTypeName" : 'Single Currency Interest Rate Swap',
                    "preNext" : [
                        ('Currency', 'EUR'),
                        ('Tenor', '1y'),
                        ('Start Date', '02/10/2013'),
                        ('End Date', '14/10/2015'),
                        ('Linear Interpolation', True),
                        ('Front Back Stub', True),
                        ('Linear Interpolation End', True),
                        ],
                    "typeSpecificValues" : [
                        ('Direction A', 'Pay'),
                        ('Fixed Rate', '5'),
                        ],
                    "checkArgs" : ('Interp Index Tenor 1', 'Interp Index Tenor 2', 'Interp Index Tenor End 1', 'Interp Index Tenor End 2')
                },
                'FRA' :
                {
                    "entityTypeName" : 'FRA',
                    "preNext" : [
                        ('Currency', 'EUR'),
                        ('Start Date Tenor', '0m'),
                        ('End Date Tenor', '1m'),
                        ('Linear Interpolation', True),
                       ],
                    "typeSpecificValues" : [
                        ('Direction A', 'Buy'),
                        ('Fixed Rate', '5'),
                        ('Notional', '7M'),
                        ],
                    "checkArgs" : ( 'Index Tenor 1', 'Index Tenor 2')
                },
                'CCIRS' :
                {
                    "entityTypeName" : 'Cross Currency IRS',
                    "preNext" : [
                        ('Currency', 'USD'),
                        ('Currency 2', 'EUR'),
                        ('Tenor', '1y'),
                        ('Start Date', '02/10/2013'),
                        ('End Date', '14/10/2015'),
                        ('Linear Interpolation 2', True),
                        ],
                    "typeSpecificValues" : [
                        ('Direction A', 'Pay'),
                        ('Fixed Rate', '5'),
                        ('Notional 2', '7M'),
                        ('Designated Maturity 2', '1w'),
                        ],
                     "checkArgs" : ( 'Interp Index Tenor 1 2', 'Interp Index Tenor 2 2')
                },
                'CCBS1' :
                {
                    "entityTypeName" : 'Cross Currency Basis Swap',
                    "preNext" : [
                        ('Currency', 'USD'),
                        ('Currency 2', 'EUR'),
                        ('Tenor', '1Y'),
                        ],
                    "typeSpecificValues" : [
                        ('Direction A', 'Pay'),
                        ('Designated Maturity', '1m'),
                        ('Designated Maturity 2', '1m'),
                        ('Notional 2', '7M'),
                        ],
                     "checkArgs" : ( 'Interp Index Tenor 1 2', 'Interp Index Tenor 2 2')
                },
                'CCBS2' :
                {
                    "entityTypeName" : 'Cross Currency Basis Swap',
                    "preNext" : [
                        ('Currency', 'EUR'),
                        ('Currency 2', 'USD'),
                        ('Tenor', '1Y'),
                        ],
                    "typeSpecificValues" : [
                        ('Direction A', 'Pay'),
                        ('Designated Maturity', '1m'),
                        ('Designated Maturity 2', '1m'),
                        ('Notional 2', '7M'),
                        ],
                     "checkArgs" : ( 'Interp Index Tenor 1', 'Interp Index Tenor 2')
                },
                'SCBS' :
                {
                    "entityTypeName" : 'Single Currency Basis Swap',
                    "preNext" : [
                        ('Currency', 'EUR'),
                        ('Tenor', '1Y'),
                        ],
                    "typeSpecificValues" : [
                        ('Direction A', 'Pay'),
                        ('Designated Maturity', '1m'),
                        ('Designated Maturity 2', '1m'),
                        ],
                     "checkArgs" : ( 'Interp Index Tenor 1 2', 'Interp Index Tenor 2 2')
                },
                'Swaption' :
                {
                    "entityTypeName" : 'Swaption',
                    "preNext" : [
                        ('Currency', 'EUR'),
                        ('Option Expiration Tenor', '1m'),
                        ('Tenor', '1y'),
                        ('Option Type', 'Receivers'),
                        ('Linear Interpolation', True),
                       ],
                    "typeSpecificValues" : [
                        ('Direction A', 'Buy'),
                        ('Fixed Rate', '5'),
                        ('Notional', '7M'),
                        ('Premium Payment Amount', '2000'),
                        ('Strike', '20'),
                        ('Premium Payment Date', '2013-10-21'),
                        ('Trade Date', '21 Oct 2013'),
                        ],
                     "checkArgs" : ('Interp Index Tenor 1', 'Interp Index Tenor 2')
                }
            }

    @gen_curried_tests(caseName=cases.keys())
    def testCase(self, caseName):

        """ check that changing the dates for the EUR deprecation raise the correct errors """
        # Gather the values from the test case
        entityTypeName = self.cases[caseName]["entityTypeName"]
        preNext = self.cases[caseName]["preNext"]
        typeSpecificValues = self.cases[caseName]["typeSpecificValues"]
        checkArgs = self.cases[caseName]["checkArgs"]

        # Create a new object of the selected type
        ent = pyscal.Entity(entityTypeName, fw.factories)

        # Make sure the global parameters are as expected
        self.validateTest(ent)

        # Set the attributes required toselect the overlay
        self.setValues(ent, preNext)

        # Push the next button
        ent.nextButton()

        # Set the attributes that are common across all types
        self.setValues(ent, self.commonValues)

        # Set the values specific to this type
        self.setValues(ent, typeSpecificValues)

        # Test the tenors before and after the cutoff
        self.validateTenors(ent, *checkArgs)


if __name__ == '__main__':
    # start using the util module to get the "-l" argument for gen_curried_tests
    PyscalTestProgram()

