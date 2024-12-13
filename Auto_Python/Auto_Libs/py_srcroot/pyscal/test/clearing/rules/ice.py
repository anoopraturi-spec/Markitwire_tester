
from pyscal.test.clearing.product import *
from pyscal.test.clearing.check import *

## class to evaluate arbitrary mark pascal code
class CheckRules(SetAndCheckEntity):

    rulebase = 'Clearing House ICE'
    chbic = 'ICECLCR123'
    clearingHouseData.update({
        'Intended Clearing House': chbic,
        'Client Clearing Deal': True,
        'Auto Send For Clearing': True
    })
    defaults.update({
        'iTraxx Europe Crossover Series 2 Version 1': {'Netting String': 'Not Empty'},
        'CDX.NA.IG.13': {'Netting String': 'Not Empty'},
        'USD': {'Netting String': 'Not Empty'},
        'VODAFONE GROUP PUBLIC LIMITED COMPANY': {'Netting String': 'Not Empty'},
        'IBM CAPITAL INC.': {'Netting String': 'Not Empty'}
    })

    def testValidProduct(self):
        """Perform the actions to test the specific product"""
        valid = {
            CDSIndex: [('CDX.NA.IG.13','13','1','21 Sep 2009','1','20 Dec 2019','USD','CDX'),
                       ('iTraxx Europe Crossover Series 2 Version 1','2','1','17 Sep 2004','2.95','20 Mar 2015','EUR','iTraxx-European')],
            CDSMatrix: [('VODAFONE GROUP PUBLIC LIMITED COMPANY','England and Wales','Europe','EUR','Standard European Corporate','5y','ISIN','XS0169888558'),
                        ('IBM CAPITAL INC.','Delaware (US)','North America','USD','Standard North American Corporate','5y','ISIN','XS0169888558')],
        }
        for key in valid:
            self.checkProduct(key, valid[key], self.assertTrue)

    def testInvalidProduct(self):
        """Try to submit an invalid product or template"""
        invalid = {
            IRS: [("AUD",'1y'), ("CAD",'1y'), ("CHF",'1y'), ("CZK",'1y'),
                  ("DKK",'1y'), ("EUR",'1y'), ("GBP",'1y'), ("HKD",'1y'),
                  ("HUF",'1y'), ("JPY",'1y'), ("NOK",'1y'), ("NZD",'1y'),
                  ("SEK",'1y'), ("SGD",'1y'), ("USD",'1y'), ("PLN",'1y'), ("ZAR",'1y')],
            BasisSwap: [("AUD",'1y'), ("CAD",'1y'), ("CHF",'1y'), ("CZK",'1y'),
                        ("DKK",'1y'), ("EUR",'1y'), ("GBP",'1y'), ("HKD",'1y'),
                        ("HUF",'1y'), ("JPY",'1y'), ("NOK",'1y'), ("NZD",'1y'),
                        ("SEK",'1y'), ("SGD",'1y'), ("USD",'1y'), ("PLN",'1y'), ("ZAR",'1y')],
            OIS: [("CHF",'1y'), ("EUR",'1y'), ("GBP",'1y'), ("USD",'1y')],
            FRA: [("CHF",'1y','2y','spot'), ("CZK",'1y','2y','spot'),
                  ("DKK",'1y','2y','spot'), ("EUR",'1y','2y','spot'),
                  ("GBP",'1y','2y','spot'), ("HUF",'1y','2y','spot'),
                  ("JPY",'1y','2y','spot'), ("NOK",'1y','2y','spot'),
                  ("PLN",'1y','2y','spot'), ("SEK",'1y','2y','spot'),
                  ("USD",'1y','2y','spot')],
            CCBS: [('EUR', 'USD', '1y'), ('GBP','CAD','1y')],
            EIO: [('S&P500INDEX','.SPX','WCB','AmericasMaster','European'),
                  ('FTSE 100 IDX','.FTSE','LSE','European Master','European')],
            ESO: [('IBM ORD', 'IBM.DE','GER','US4592001014','European Master','American')]
        }
        for key in invalid:
            self.checkProduct(key, invalid[key], self.assertFalse)

    ## inactive - index trades use dynamic eligibility rules stored in the db
    #@disabled("CDS Index trades use dynamic eligibility rules stored in the db")
    def _testInvalidTemplateSelection(self):
        invalid = {
            #CDSIndex: [('iTraxx Europe Crossover Series 2 Version 1','2','1','17 Sep 2004','2.95','20 Mar 2015','EUR','iTraxx-European')]
        }
        for key in invalid:
            self.checkProduct(key, invalid[key], self.assertFalse)

    def testTermDates(self):
        """Test term date rules.
        Rules tested:
            rule: Trade At T Plus One
            rule: Fee Payment At T Plus Three
        """

        ## test Modification Effective Date
        t = today()
        p = CDSIndex(('CDX.NA.IG.13','13','1','21 Sep 2009','1','20 Dec 2019','USD','CDX'))
        validValues = { 'USD': [{'Trade Date': addBusinessDays(t, 0)},
                                {'Trade Date': addBusinessDays(t, 1)},
                                {'Trade Date': addBusinessDays(t, -1)}] }
        invalidValues = { 'USD': [{'Trade Date': addBusinessDays(t, -7)},
                                  {'Trade Date': addBusinessDays(t, -7)}] }
        self.setAndTestEntity(p, '', validValues, self.assertTrue)
        self.setAndTestEntity(p, '', invalidValues, self.assertFalse)

        ## test upfront fee payment
        p = CDSIndex(('CDX.NA.IG.13','13','1','21 Sep 2009','1','20 Dec 2019','USD','CDX'))

        holidayCalendar = g_factories.typeFactory.GetCalendarForCurrency('USD;GBP')
        tradeDate = pyscal.util.AddBusinessDays(holidayCalendar, today(), 0)

        validValues = { 'USD': [{'Trade Date': prettyDate(tradeDate),
                                 'Upfront Fee Date': pyscal.util.AddBusinessDays(holidayCalendar,tradeDate, 3)}] }
        invalidValues = { 'USD': [{'Trade Date': prettyDate(tradeDate),
                                   'Upfront Fee Date': pyscal.util.AddBusinessDays(holidayCalendar,tradeDate, 0),
                                   'Trade Date': prettyDate(tradeDate),
                                   'Upfront Fee Date': pyscal.util.AddBusinessDays(holidayCalendar,tradeDate, 1),
                                   'Trade Date': prettyDate(tradeDate),
                                   'Upfront Fee Date': pyscal.util.AddBusinessDays(holidayCalendar,tradeDate, 2)}] }
        self.setAndTestEntity(p, '', validValues, self.assertTrue)
        self.setAndTestEntity(p, '', invalidValues, self.assertFalse)

    def testNotional(self):
        cdi = CDSIndex()

        ## make large number a string so not converted to sci notation
        valid = [1,10,'399999.99','999999999999.99']
        invalid = [0,'1000000000000']

        ## doesn't apply for rates :|
        #for product in [bs, irs, cdi, cdm]:
        for product in [cdi]:
            for val in valid:
                self.attrTest(product, 'Notional', val, self.assertTrue)
            for val in invalid:
                self.attrTest(product, 'Notional', val, self.assertFalse)

    def testClearingHouse(self):
        """This test mocks the server functions CheckICEEligibilityRules and
        CheckICEEligibilityRules, this tests that if the server mapping and the
        dynamic rules return the same name string the clearing rule passes.
        Note: this test doesn't test that the dynamic rules do the correct
        thing or that the account mapping is correct"""

        fw = pyscal.factoryplus.FactoriesWrapper()
        c = fw.serverFunctionCache
        cdi = CDSIndex(factories=fw.factories)

        for iceDynamicString,assertType in [('ICETRUST',self.assertTrue),
                                            ('ICECLEAR',self.assertFalse)]:
            ## override server functions
            ## where did I get these from...
            ## pysrcroot/pyscal/static/server_functions.py
            for numArgs in [4,6,8,10,12,14]:
                c[defArgs('CheckICEEligibilityRules', numArgs)] = iceDynamicString

            result, message = cdi.checkClearingRules(self.rulebase)
            self.doAssert(cdi, result, message, assertType)

    def DISABLE_testNonEmptyStrings(self):
        """Test the netting string  doesn't have any "s in it """

        validStr = 'asdfaoeu'
        invalidStr = ''

        cdi = CDSIndex()
        cdm = CDSMatrix()
        for product in [cdi, cdm]:
            self.attrTest(product, 'Private Internal Trade ID', validStr, self.assertTrue)
            self.attrTest(product, 'Private Internal Trade ID', invalidStr, self.assertFalse)

    def _testCredit(self):
        """Test additionaly CDS Index/Matrix trade properties, this is
        an extention of the product test
        valid index/matrix source
        valid family index
        valid index
        valid reference entity
        traded rate mandatory
        index not tranche
        """
        pass


if __name__ == "__main__":
    PyscalTestProgram()

