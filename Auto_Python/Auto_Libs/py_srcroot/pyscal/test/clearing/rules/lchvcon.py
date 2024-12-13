
##
## Please only put rules in here that reflect the differences between LCH and LCH VCON
## if rules are shared there isn't much point in testing multiple time!
##

from pyscal.test.clearing.product import *
from pyscal.test.clearing.check import *

## class to evaluate arbitrary mark pascal code
class CheckRules(SetAndCheckEntity):

    rulebase = 'Clearing House LCHVCON'
    chbic = 'LCHXVCONX'
    clearingHouseData.update({
        'Intended Clearing House': chbic,
        'Client Clearing Deal': True,
        'Auto Send For Clearing': True
    })

    def testValidProduct(self):
        """Perform the actions to test the specific product"""
        print 'FIXME: IRS SGD case broken'
        valid = {
            IRS: [("AUD",), ("CAD",), ("CHF",), ("CZK",),
                  ("EUR",), ("GBP",), ("JPY",), ("NZD",),
                  ("PLN",), ("SEK",), ("USD",), ("ZAR",)], # ("SGD",)
            BasisSwap: [("CAD",), ("CHF",), ("EUR",), ("GBP",),
                        ("JPY",), ("USD",)],
            OIS: [("CAD",), ("CHF",), ("EUR",), ("GBP",), ("USD",)],
            FRA: [("CHF",), ("CZK",), ("EUR",), ("HUF",),
                  ("JPY",), ("PLN",), ("SEK",), ("USD",)],
        }
        for product in valid:
            self.checkProduct(product, valid[product], self.assertTrue)

    def testInvalidProduct(self):
        """Try to submit an invalid product or template"""
        invalid = {
            CCBS: [('EUR', 'USD', '1y')],
            CDSIndex: [('CDX.NA.IG.13','13','1','21 Sep 2009','1','20 Dec 2019','USD','CDX'),
                       ('iTraxx Europe Crossover Series 10 Version 1','10','1','12 Aug 2009','5.40','20 Dec 2018','EUR','ITRAXX-European')],
            CDSMatrix: [('VODAFONE GROUP PUBLIC LIMITED COMPANY','England and Wales','Europe','EUR','Standard European Corporate','5y','ISIN','XS0169888558'),
                        ('VODAFONE GROUP PUBLIC LIMITED COMPANY','England and Wales','Europe','EUR','Standard European Corporate','5y','ISIN','XS0169888558')],
            EIO: [('S&P500INDEX','.SPX','WCB','AmericasMaster','European'),
                  ('FTSE 100 IDX','.FTSE','LSE','European Master','European')],
            ESO: [('IBM ORD', 'IBM.DE','GER','US4592001014','European Master','American')]
        }
        for product in invalid:
            self.checkProduct(product, invalid[product], self.assertFalse)

    def testInvalidTemplateSelection(self):
        invalid = {
            IRS: [('TWD',), ('KRW',)],
            OIS: [("AUD",), ("DKK",), ("JPY",), ("HKD",)],
            FRA: [("DKK",), ("GBP",), ("KRW",), ("NOK",), ("TWD",)],
            BasisSwap: [("AUD",), ("CZK",), ("DKK",), ("HUF",),
                        ("NZD",), ("SEK",), ("SGD",), ("PLN",),
                        ("ZAR",)],
        }
        for product in invalid:
            self.checkProduct(product, invalid[product], self.assertFalse)

    def testDayCountFraction(self):
        """Check rules for fixed/float day basis"""

        fixedDcfs = {
            'CAD': ['30/360','ACT/360','ACT/365.FIXED','ACT/ACT.ISDA','30E/360','30E/360.ISDA',
                    'ACT/365.ISDA','ACT/ACT.ISMA','ACT/ACT.ICMA','ACT/ACT.AFB'],
            'USD': ['30/360','ACT/360','ACT/365.FIXED','ACT/ACT.ISDA','30E/360','30E/360.ISDA',
                    'ACT/365.ISDA','ACT/ACT.ISMA','ACT/ACT.ICMA','ACT/ACT.AFB']
        }
        ## TODO: filter separately for ois currencies
        floatDcfs = {
            #'AUD': ['ACT/365.FIXED'],
            'CAD': ['ACT/365.FIXED'],
            'CHF': ['ACT/360'],
            #'CZK': ['ACT/360'],
            'EUR': ['ACT/360'],
            'GBP': ['ACT/365.FIXED'],
            #'HUF': ['ACT/360'],
            #'JPY': ['ACT/360'],
            #'NZD': ['ACT/365.FIXED'],
            #'PLN': ['ACT/365.FIXED'],
            #'SEK': ['ACT/360'],
            #'SGD': ['ACT/365.FIXED'],
            'USD': ['ACT/360'],
            #'ZAR': ['ACT/365.FIXED'],
        }
        invalidFloatDcfs = {
            'AUD': ['30/360','ACT/360','ACT/ACT.ISDA','30E/360','30E/360.ISDA',
                    'ACT/365.ISDA','ACT/ACT.ISMA','ACT/ACT.ICMA','ACT/ACT.AFB'],
            'CAD': ['30/360','ACT/360','ACT/ACT.ISDA','30E/360','30E/360.ISDA',
                    'ACT/365.ISDA','ACT/ACT.ISMA','ACT/ACT.ICMA','ACT/ACT.AFB'],
            'CHF': ['30/360','ACT/365.FIXED','ACT/ACT.ISDA','30E/360','30E/360.ISDA',
                    'ACT/365.ISDA','ACT/ACT.ISMA','ACT/ACT.ICMA','ACT/ACT.AFB'],
            'CZK': ['30/360','ACT/365.FIXED','ACT/ACT.ISDA','30E/360','30E/360.ISDA',
                    'ACT/365.ISDA','ACT/ACT.ISMA','ACT/ACT.ICMA','ACT/ACT.AFB'],
            'EUR': ['30/360','ACT/365.FIXED','ACT/ACT.ISDA','30E/360','30E/360.ISDA',
                    'ACT/365.ISDA','ACT/ACT.ISMA','ACT/ACT.ICMA','ACT/ACT.AFB'],
            'GBP': ['30/360','ACT/360','ACT/ACT.ISDA','30E/360','30E/360.ISDA',
                    'ACT/365.ISDA','ACT/ACT.ISMA','ACT/ACT.ICMA','ACT/ACT.AFB'],
            'HUF': ['30/360','ACT/365.FIXED','ACT/ACT.ISDA','30E/360','30E/360.ISDA',
                    'ACT/365.ISDA','ACT/ACT.ISMA','ACT/ACT.ICMA','ACT/ACT.AFB'],
            'JPY': ['30/360','ACT/365.FIXED','ACT/ACT.ISDA','30E/360','30E/360.ISDA',
                    'ACT/365.ISDA','ACT/ACT.ISMA','ACT/ACT.ICMA','ACT/ACT.AFB'],
            'NZD': ['30/360','ACT/360','ACT/ACT.ISDA','30E/360','30E/360.ISDA',
                    'ACT/365.ISDA','ACT/ACT.ISMA','ACT/ACT.ICMA','ACT/ACT.AFB'],
            'PLN': ['30/360','ACT/360','ACT/ACT.ISDA','30E/360','30E/360.ISDA',
                    'ACT/365.ISDA','ACT/ACT.ISMA','ACT/ACT.ICMA','ACT/ACT.AFB'],
            'SEK': ['30/360','ACT/365.FIXED','ACT/ACT.ISDA','30E/360','30E/360.ISDA',
                    'ACT/365.ISDA','ACT/ACT.ISMA','ACT/ACT.ICMA','ACT/ACT.AFB'],
            'SGD': ['30/360','ACT/360','ACT/ACT.ISDA','30E/360','30E/360.ISDA',
                    'ACT/365.ISDA','ACT/ACT.ISMA','ACT/ACT.ICMA','ACT/ACT.AFB'],
            'USD': ['30/360','ACT/365.FIXED','ACT/ACT.ISDA','30E/360','30E/360.ISDA',
                    'ACT/365.ISDA','ACT/ACT.ISMA','ACT/ACT.ICMA','ACT/ACT.AFB'],
            'ZAR': ['30/360','ACT/360','ACT/ACT.ISDA','30E/360','30E/360.ISDA',
                    'ACT/365.ISDA','ACT/ACT.ISMA','ACT/ACT.ICMA','ACT/ACT.AFB'],
        }

        irs,ois = IRS(), OIS()
        bs = BasisSwap()
        self.setAndTestEntity(irs, 'Fixed Day Basis', fixedDcfs, self.assertTrue)
        self.setAndTestEntity(bs, 'Float Day Basis', floatDcfs, self.assertTrue)
        self.setAndTestEntity(irs, 'Fixed Day Basis', fixedDcfs, self.assertTrue)
        self.setAndTestEntity(bs, 'Float Day Basis', floatDcfs, self.assertTrue)
        self.setAndTestEntity(ois, 'Float Day Basis', floatDcfs, self.assertTrue)
        self.setAndTestEntity(irs, 'Float Day Basis', invalidFloatDcfs, self.assertFalse)
        self.setAndTestEntity(bs, 'Float Day Basis', invalidFloatDcfs, self.assertFalse)

    def testFixedRate5dp(self):
        """VCON only allows 5dp for Fixed Rate"""

        rule = 'Maximum Fixed Rate'
        irs = IRS()
        for rate,assertType in [(1.12345,self.assertTrue),
                               (1.123456,self.assertFalse)]:
            self.attrTest(irs, 'Fixed Rate', rate, assertType)

    def testNotional(self):
        product = IRS()

        ## make large number a string so not converted to sci notation
        valid = [1,4000000000000]
        invalid = [0,'399999.99']

        for val in valid:
            self.attrTest(product, 'Notional', val, self.assertTrue)
        for val in invalid:
            self.attrTest(product, 'Notional', val, self.assertFalse)

    def testZeroCoupon(self):
        """Test ZC rules:
            rule: Zero Coupon Stub Tenor
            """
        irs = IRS(('USD','1y',False,True))

        ##        freq,stub,interp,assertType
        cases = [('1m','true','true', self.assertTrue),
                 ('1w','false','true', self.assertTrue),
                 ('1w','true','false', self.assertTrue),
                 ('1w','false','false', self.assertTrue),
                 ('2m','true','true', self.assertTrue),
                 ('1w','true','true', self.assertFalse),
                ]
        for freq,stub,interp,assertType in cases:
            self.attrTest(irs, "Float Payment Freq", freq, assertType,
                          extraParams={'Has Stub': stub,
                                       'Has Float Stub': stub,
                                       'Linear Interpolation': interp})

    def testAdditionalPayments(self):
        """Test additional payment rules
            Additional Payments
                LCH VCON 1 additional payment
        """

        ## reset the addl payments so that they don't interfer with other tests
        def resetPayments(product):
            for i in range(6):
                product['Additional Payment %s' % str(i+1)] = False

        irs = IRS()
        bs = BasisSwap()
        ois = OIS()
        fra = FRA()
        ## test we can only have 2 addl payments for rates and credit
        ## test old trades
        holidayCalendar = g_factories.typeFactory.GetCalendarForCurrency('USD;GBP')

        tradeDate = pyscal.util.AddBusinessDays(holidayCalendar, today(), -7)
        date0 = pyscal.util.AddBusinessDays(holidayCalendar, tradeDate, 0) ## bad date
        date1 = pyscal.util.AddBusinessDays(holidayCalendar, tradeDate, 1) ## next business day = 1 for USD
        date2 = pyscal.util.AddBusinessDays(holidayCalendar,tradeDate, 5) ## good date
        date3 = pyscal.util.AddBusinessDays(holidayCalendar,tradeDate, 10) ## good date
        date4 = pyscal.util.AddBusinessDays(holidayCalendar,tradeDate, 5000) ## bad date
        endDate = pyscal.util.AddBusinessDays(holidayCalendar,tradeDate, 50)
        cases = [
            ## 1 add'l payment
            ([1], [date1], self.assertTrue),
            ([1], [date3], self.assertTrue),
            ([1], [date0], self.assertTrue),
            ([2], [date3], self.assertFalse),
            ([3], [date3], self.assertFalse),
            ([4], [date3], self.assertFalse),
            ([5], [date3], self.assertFalse),
            ([6], [date3], self.assertFalse),
            ## 2 add'l payments
            ([4,5], [date3, date1], self.assertFalse),
            ([1,2], [date1, date2], self.assertFalse),
            ## 6 add'l payments
            ([1,2,3,4,5,6], [date1, date1, date1, date2, date2, date2], self.assertFalse),
        ]
        ## test combinations of additional payments
        for product in [irs, bs, fra]:
            for nums, dates, assertType in cases:
                resetPayments(irs)
                extraParams = []
                for payment,date in zip(nums,dates):
                    extraParams.append(('Additional Payment %d'%payment, True))
                    extraParams.append(("Add'l Payment %d Date"%payment, date))
                self.attrTest(irs, 'Trade Date', tradeDate,
                              assertType,
                              extraParams=extraParams)


if __name__ == "__main__":
    PyscalTestProgram()

