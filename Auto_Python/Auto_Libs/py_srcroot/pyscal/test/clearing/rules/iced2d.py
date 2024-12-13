## NOTE: currently (14/5/12) only D2D is clearable

from pyscal.test.clearing.product import *
from pyscal.test.clearing.check import *

## class to evaluate arbitrary mark pascal code
class CheckRules(SetAndCheckEntity):

    rulebase = 'Clearing House ICED2D'
    #chbic = 'ICED2D1234'
    chbic = 'ICETUS33'
    clearingHouseData.update({
        'Contract State': 'New-Match',
        'Private Clearing House': chbic,
        'Client Clearing Deal': False,
        'Auto Send For Clearing': False
    })

    def testValidProduct(self):
        """Perform the actions to test the specific product"""
        valid = {
            CDSIndex: [('CDX.NA.IG.13','13','1','21 Sep 2009','1','20 Dec 2019','USD','CDX'),
                       ('iTraxx Europe Crossover Series 10 Version 1','10','1','12 Aug 2009','5.40','20 Dec 2018','EUR','ITRAXX-European')],
            CDSMatrix: [('VODAFONE GROUP PUBLIC LIMITED COMPANY','England and Wales','Europe','EUR','Standard European Corporate','5y','ISIN','XS0169888558'),
                        ('IBM CAPITAL INC.','Delaware (US)','North America','USD','Standard North American Corporate','5y','ISIN','XS0169888558')],
        }

        for key in valid:
            self.checkProduct(key, valid[key], self.assertTrue)

    def testInvalidProduct(self):
        """Try to submit an invalid product or template"""
        invalid = {
            CCBS: [('EUR', 'USD', '1y'), ('GBP','CAD','1y')],
            IRS: [("AUD",'1y'), ("CAD",'1y'), ("CHF",'1y'), ("CZK",'1y'),
                  ("DKK",'1y'), ("EUR",'1y'), ("GBP",'1y'), ("HKD",'1y'),
                  ("HUF",'1y'), ("JPY",'1y'), ("NOK",'1y'), ("NZD",'1y'),
                  ("SEK",'1y'), ("SGD",'1y'), ("USD",'1y'), ("PLN",'1y'), ("ZAR",'1y')],
            BasisSwap: [("AUD",'1y'), ("CAD",'1y'), ("CHF",'1y'), ("CZK",'1y'),
                        ("DKK",'1y'), ("EUR",'1y'), ("GBP",'1y'), ("HKD",'1y'),
                        ("HUF",'1y'), ("JPY",'1y'), ("NOK",'1y'), ("NZD",'1y'),
                        ("SEK",'1y'), ("SGD",'1y'), ("USD",'1y'), ("PLN",'1y'), ("ZAR",'1y')],
            OIS: [("CHF",'1y'), ("EUR",'1y'), ("GBP",'1y'), ("USD",'1y')],
            FRA: [("CHF",'1y'), ("CZK",'1y'), ("DKK",'1y'), ("EUR",'1y'),
                  ("GBP",'1y'), ("HUF",'1y'), ("JPY",'1y'), ("NOK",'1y'),
                  ("PLN",'1y'), ("SEK",'1y'), ("USD",'1y')],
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
        p = CDSIndex(('CDX.NA.IG.13','13','1','21 Sep 2009','1','20 Dec 2019','USD','CDX'))
        t = today()
        validValues = { 'USD': [{'Trade Date': addBusinessDays(t, 0)},
                                {'Trade Date': addBusinessDays(t, 1)},
                                {'Trade Date': addBusinessDays(t, -1)}] }
        self.setAndTestEntity(p, '', validValues, self.assertTrue)
        #TODO: CHECK THESE ARE VALID, IT SEEMS WRONG BASED ON THE ERROR MESSAGE
        #invalidValues = { 'USD': [{'Trade Date': addBusinessDays(t, 3)},
        #                          {'Trade Date': addBusinessDays(t, 3)}] }
        #self.setAndTestEntity(p, '', invalidValues, self.assertFalse)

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
        ## set the clearing house hours
        cdi = CDSIndex(('CDX.NA.IG.13','13','1','21 Sep 2009','1','20 Dec 2019','USD','CDX'))

        ## make large number a string so not converted to sci notation
        valid = [1,10,'399999.99','999999999999.99']
        invalid = [0]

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

        chICEHouse = 'icetrust'
        ## override server functions
        fw = pyscal.factoryplus.FactoriesWrapper()
        c = fw.serverFunctionCache
        ## where did I get these from...
        ## pysrcroot/pyscal/static/server_functions.py
        for numArgs in [4,6,8,10,12,14]:
            c[defArgs('CheckICEEligibilityRules', numArgs)] = chICEHouse
        c[defArgs('GetICEClearingHouseString', 3)] = chICEHouse
        c[defArgs('GetAllowedClearingHouses', 3)] = self.chbic+";"
        c[defArgs('GetAllowedClearingHouses', 4)] = self.chbic+";"

        cdi = CDSIndex(factories=fw.factories)

        #import pdb ; pdb.set_trace()
        for iceDynamicString,assertType in [('ICETRUST',self.assertTrue),
                                            ('ICECLEAR',self.assertFalse)]:
            ## override server functions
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
        upfront fee
        index not tranche
        """


if __name__ == "__main__":
    PyscalTestProgram()

