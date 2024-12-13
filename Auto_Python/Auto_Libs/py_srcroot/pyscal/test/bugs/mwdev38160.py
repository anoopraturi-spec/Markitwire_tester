import pyscal
import pyscal.factoryplus
from pyscal.test import PyscalTestProgram, PyscalTestCase
from test_common import gen_curried_tests
from datetime import datetime

# the global factory used for this test
fw = pyscal.factoryplus.FactoriesWrapper()

class TestSGDIndices(PyscalTestCase):
    """ the SGD is switching from one index to another on a certain date. this test is to
        check that the rules work """

    def validateTest(self, ent):
        """ check for preconditions for the test as a whole """
        # make sure the global value is as expected (from py_srcroot/static/global_attributes.py)
        globalCutoff = ent.evaluate('ServerFunction("GetGlobalAttribute", true, "SGDDeprecationDate")')
        self.assertEqual(globalCutoff, '01/09/2013')
        # check that the current date (as used in the templates) is after this date
        self.assertTrue(ent.evaluate('NowGMT()') > datetime(2013,9,1))

    def setValues(self, ent, values):
        """ apply a set of values to the entity """
        for attr, val in values:
            ent[attr] = val

    def checkNumErrors(self, ent, expected):
        """ check that the number of rules broken matches the expected """
        # for some reason sometimes it adds "" at the start of the list...
        errors = ent.errors()
        if len(errors)>0 and errors[0]=='':
            errors.pop(0)
        # debug builds report duplicate errors twice, opt does not
        if expected == 2:
            self.assertTrue(len(errors)==1 or len(errors)==2, errors)
        else:
            self.assertEqual(len(errors), expected, errors)

    # if both legs are floating, you need to set secondField as the name of the second field (e.g. Floating Rate Index 2)
    def validateIndices(self, ent, oldIndex, newIndex, firstField, secondField=None):
        """ the the four combinations for old/new dates with old/new indices for the selected legs """
        oldDate = '12 Aug 2013'
        numFields = 1 if secondField is None else 2
        # check the new index is used and valid
        self.assertEqual(ent[firstField], newIndex)
        if secondField is not None:
            self.assertEqual(ent[secondField], newIndex)
        self.checkNumErrors(ent, 0) # should be no errors
        # set the old index and check it's invalid
        ent[firstField] = oldIndex
        if secondField is not None:
            ent[secondField] = oldIndex
        self.checkNumErrors(ent, numFields) # should be errors with old index is invalid
        # set the start date  and check it's now valid
        ent['Trade Date'] = oldDate
        ent['Start Date'] = oldDate
        self.assertEqual(ent[firstField], oldIndex)
        if secondField is not None:
            self.assertEqual(ent[secondField], oldIndex)
        self.checkNumErrors(ent, 0) # should be no errors
        # switch to the new index (and reset date again(!)) and check it now fails
        ent[firstField] = newIndex
        if secondField is not None:
            ent[secondField] = newIndex
        ent['Trade Date'] = oldDate
        ent['Start Date'] = oldDate
        self.checkNumErrors(ent, numFields) # should be 2 errors with new index is invalid

    commonValues = [
        ('Party A', pyscal.static_data.traderA.defaultLE.bic),
        ('Party B', pyscal.static_data.traderB.defaultLE.bic),
        ('Book ID', 'Book1'),
        ('Notional', '7M'),
        ]

    # the set of test cases
    cases = {
                'OIS' :
                {
                    "entityTypeName" : 'OIS',
                    "preNext" : [
                            ('Currency', 'SGD'),
                            ('Tenor', '1Y'),
                        ],
                    "typeSpecificValues" : [
                            ('Direction A', 'Pay'),
                            ('Fixed Rate', '5'),
                            ('Notional', '7M'),
                        ],
                    "checkArgs" : ('SGD-SONAR-OIS-COMPOUND', 'SGD-SONAR-OIS-VWAP-COMPOUND', 'Floating Rate Index', None)
                },
                'FRA' :
                {
                    "entityTypeName" : 'FRA',
                    "preNext" : [
                        ('Currency', 'SGD'),
                        ('Start Date Tenor', '0m'),
                        ('End Date Tenor', '1m'),
                        ],
                    "typeSpecificValues" : [
                        ('Direction A', 'Buy'),
                        ('Fixed Rate', '5'),
                        ('Notional', '7M'),
                        ],
                    "checkArgs" : ( 'SGD-SOR-Reuters', 'SGD-SOR-VWAP', 'Floating Rate Index')
                },
                'CCIRS' :
                {
                    "entityTypeName" : 'Cross Currency IRS',
                    "preNext" : [
                        ('Currency', 'USD'),
                        ('Currency 2', 'SGD'),
                        ('Tenor', '1Y'),
                        ],
                    "typeSpecificValues" : [
                        ('Direction A', 'Pay'),
                        ('Fixed Rate', '5'),
                        ('Notional 2', '7M'),
                        ],
                    "checkArgs" : ( 'SGD-SOR-Reuters', 'SGD-SOR-VWAP', 'Floating Rate Index 2')
                },
                'CCBS1' :
                {
                    "entityTypeName" : 'Cross Currency Basis Swap',
                    "preNext" : [
                        ('Currency', 'USD'),
                        ('Currency 2', 'SGD'),
                        ('Tenor', '1Y'),
                        ],
                    "typeSpecificValues" : [
                        ('Direction A', 'Pay'),
                        ('Designated Maturity', '1m'),
                        ('Designated Maturity 2', '1m'),
                        ('Notional 2', '7M'),
                        ],
                    "checkArgs" : ( 'SGD-SOR-Reuters', 'SGD-SOR-VWAP', 'Floating Rate Index 2')
                },
                'CCBS2' :
                {
                    "entityTypeName" : 'Cross Currency Basis Swap',
                    "preNext" : [
                        ('Currency', 'SGD'),
                        ('Currency 2', 'USD'),
                        ('Tenor', '1Y'),
                        ],
                    "typeSpecificValues" : [
                        ('Direction A', 'Pay'),
                        ('Designated Maturity', '1m'),
                        ('Designated Maturity 2', '1m'),
                        ('Notional 2', '7M'),
                        ],
                    "checkArgs" : ( 'SGD-SOR-Reuters', 'SGD-SOR-VWAP', 'Floating Rate Index')
                },
                'SCBS' :
                {
                    "entityTypeName" : 'Single Currency Basis Swap',
                    "preNext" : [
                        ('Currency', 'SGD'),
                        ('Tenor', '1Y'),
                        ],
                    "typeSpecificValues" : [
                        ('Direction A', 'Pay'),
                        ('Designated Maturity', '1m'),
                        ('Designated Maturity 2', '1m'),
                        ],
                    "checkArgs" : ( 'SGD-SOR-Reuters', 'SGD-SOR-VWAP', 'Floating Rate Index', 'Floating Rate Index 2')
                },
                'SCIRS' :
                {
                    "entityTypeName" : 'Single Currency Interest Rate Swap',
                    "preNext" : [
                        ('Currency', 'SGD'),
                        ('Tenor', '1Y'),
                        ],
                    "typeSpecificValues" : [
                        ('Direction A', 'Pay'),
                        ('Fixed Rate', '5'),
                        ],
                    "checkArgs" : ( 'SGD-SOR-Reuters', 'SGD-SOR-VWAP', 'Floating Rate Index')
                }
            }

    @gen_curried_tests(caseName=cases.keys())
    def testCase(self, caseName):
        """ check that changing the dates and indexes for the SGD deprecation raise the correct errors """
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
        # Test the old and new indexes before and after the cutoff
        self.validateIndices(ent, *checkArgs)

if __name__ == '__main__':
    # start using the util module to get the "-l" argument for gen_curried_tests
    PyscalTestProgram()
