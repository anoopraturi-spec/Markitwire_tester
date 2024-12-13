##
## NOTE: please think about adding tests rather than deleting this file
## NOTE: dont add an empty test, I will find you and hurt you!
## NOTE: please add tests for rules not currently tested :)
##
## This test has 1 test per participant clearing rule
## Since This rulebase isn't run in the usual way it is not possible to simply
## run the rules to check the validity of all rules we must execute each
## individually. This mean that this test will check the rulebase file
## and verify that each rule has a corresponding test.
##
## HOWTO: add a test:
##    add a function with the same name as the rule name without spaces
##        and prepend 'test' so it runs
##    create 2 lists of good cases and bad cases
##    pass these cases to _testCases()
##
## TODO: fill in empty tests!!
##

from pyscal.test.clearing.product import *
from pyscal.test.clearing.check import *
import inspect

## class to evaluate arbitrary mark pascal code
class CheckRules(SetAndCheckEntity):

    rulebase = 'Participant Clearing'
    chbic = 'LCH'
    clearingHouseData.update({
        'Intended Clearing House': chbic,
        'Client Clearing Deal': True,
        'Auto Send For Clearing': True
    })
    testRuleMap = {}

    def _testCases(self, goodCases, badCases, product=None):
        """Evaluate the rule to test and assert the result"""

        if product == None:
            product = IRS()
        for cases,assertType in [(goodCases,self.assertTrue),
                                 (badCases,self.assertFalse)]:
            for case in cases:
                ## set attributes for test case

                try:
                    for attr,value in case.iteritems():
                        product[attr] = value
                except AttributeError:
                    for attr,value in case:
                        product[attr] = value
                ## test the rule
                testname = inspect.stack()[1][3]
                result, message = product.evaluateRule(self.rulebase,
                                                       self.testRuleMap[testname])
                if message == '':
                    msg = "Passed but should have failed: "
                    msg = '%s=%s is not valid.' % (attr, value)
                else:
                    msg = '%s=%s is not valid.' % (attr, value)
                    msg = msg + ':\n%s' % message.strip()
                assertType(result, msg=msg)

    def testPartyCurrency(self):
        pass

    def testPartyNoCompounding(self):
        pass

    def testPartyNoCompounding2(self):
        pass

    def testPartyNoExercise(self):
        pass

    def testPartyNoPrimeBrokered(self):
        pass

    def testPartyOnlyPrimeBrokered(self):
        pass

    def testPartyNoPrimeBrokeredbutClientClearing(self):
        pass

    def testPartyNoAdditionalPayments(self):
        pass

    def testPartyNoFutureAdditionalPayments(self):
        pass

    def testPartyInvalidBooks(self):
        pass

    def testPartyInvalidBooks_2(self):
        pass

    def testPartyInvalidBookPrefix(self):
        pass

    def testPartyValidBooks(self):
        pass

    def testPartyOnlyBackloaded(self):
        pass

    def testPartyCounterparties(self):
        pass

    def testPartyCurrencies(self):
        pass

    def testPartyValidCurrencies(self):
        pass

    def testPartyInvalidCurrencies(self):
        pass

    def testPartyMaximumResidualTerm(self):
        pass

    def testPartyMaximumNotional(self):
        pass

    def testPartyNoBasisSwaps(self):
        pass

    def testPartyNoOIS(self):
        pass

    def testPartyOnlyIRS(self):
        pass

    def testPartyNoCrossCurrencyBasisSwap(self):
        pass

    def testPartyRequireInternalTradeID(self):
        pass

    def testJPMCValidBookAndCurrency(self):
        pass

    def testInvalidRiskClass(self):
        pass

    def testGSValidCurrenciesandLEs(self):
        pass

    def testCurrencySpecificBooks(self):
        pass

    def testCCPSpecificBooks(self):
        pass

    def testCounterPartyCCPSpecificBooks(self):
        pass

    def testValidCurrencyForBook(self):
        pass

    def testCBPartiesSetUpForClearing(self):
        pass

    def testCBPartiesCanTradeWithClearingHouse(self):
        pass

    def testClearingBrokerProvided(self):
        pass

    def testClientClearingTradesRequireValidation(self):
        pass

    def testClientClearingTradesRequireInternalTradeID(self):
        pass

    def testClientClearingTradesWithCertainCounterpartiesOnly(self):
        pass

    def testPartyNoZCIRS(self):
        pass

    def testAutoTradesRequireValidation(self):
        pass

    def testGSValidPBLE(self):
        pass

    def testCurrencySpecificProducts(self):
        pass

    def testInvalidCurrenciesforProducts(self):
        pass

    def testBARCDNCcheck(self):
        pass

    def testBNPClearingCheck(self):
        pass

    def testNotAmortising(self):
        pass

    def testNoOISwithTenorgreaterthan2years(self):
        pass

    def testInternalTradeIDisMSERVdonotclear(self):
        pass

    def testClearJPYonlyatJSCConly(self):

        goodCases = [
            [('Currency', 'JPY'),
             ('Intended Clearing House', 'JSCC')],
            [('Currency', 'USD'),
             ('Intended Clearing House', 'LCH')]
        ]
        badCases = [
            [('Currency', 'JPY'),
             ('Intended Clearing House', 'LCH')],
            [('Currency', 'USD'),
             ('Intended Clearing House', 'JSCC')]
        ]

        chList = {'Clearing Houses': ( {}, {
            clearingHouseData['Intended Clearing House']: \
                {'clearing rules': 'LCH'} })
        }
        ## TODO: setting list values is broken in p4c181595
        ## set 'clearing rules' list property
        #gd = fw.factories.typeFactory.FindEntityType('Global Data;1')
        #setMultiListValues(fw.factories, gd, chList)
        #setMultiListValues(fw.factories, irs.entityType, chList)
        #self._testCases(goodCases,badCases)

    def testPrivateFundNotSBZAZAJJXXX(self):
        """Provide good and bad test cases for this rule"""

        goodCases = [
            [('Party A', 'SBLLGB2LXXX'),
             ('Private Fund LE', 'SBLLGB2LXXX')]
        ]
        badCases = [
            [('Party A', 'SBLLGB2LXXX'),
             ('Private Fund LE', 'SBZAZAJJXXX')]
        ]
        self._testCases(goodCases,badCases)

    def testInternalTradeID(self):
        """Test that internal trade id is provided"""

        goodCases = [
            {'Private Internal Trade ID': 'pass'}
        ]
        badCases = [
            {'Private Internal Trade ID': ''}
        ]
        ## TODO: cannot SetEnv() from pyscal, required for test
        #self._testCases(goodCases,badCases)


if __name__ == "__main__":

    ## have you been a naughty boy and not added a test? We'll find out now!
    ## Parse the Participant Clearing.rulebase file and check each rule has
    ## a corresponding test here
    parRules = 'templates/rules/Participant Clearing.rulebase'
    rulenames = []
    with open(parRules, 'r') as rules:
        for line in rules:
            if line.startswith('rule:'):
                ## remove 'rule: '
                rulename = line[6:].strip()
                rulenames.append(rulename)

    ## check each test in the rulebase file is in this test file :)
    for rulename in rulenames:
        testname = 'test'+rulename.replace(' ','')
        ## set the rule:test dict so the test knows the rule to run
        CheckRules.testRuleMap[testname] = rulename
        assert hasattr(CheckRules, testname), \
                "Please add a test to participant.py for rule: %s. " % \
                (rulename) + " See top of file for directions."

    ## we have all the tests, run them
    PyscalTestProgram()


