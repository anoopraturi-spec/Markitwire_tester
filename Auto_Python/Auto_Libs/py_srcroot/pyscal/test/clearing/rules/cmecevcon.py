
from pyscal.test.clearing.product import *
from pyscal.test.clearing.check import *

## class to evaluate arbitrary mark pascal code
class CheckRules(SetAndCheckEntity):

    rulebase = 'Clearing House CMECEVCON'
    chbic = 'CMECEVCN'
    clearingHouseData.update({
        'Intended Clearing House': chbic,
        'Client Clearing Deal': True,
        'Auto Send For Clearing': True
    })

    def testValidProduct(self):
        """Perform the actions to test the specific product"""
        valid = {
            IRS: [('AUD',), ('CAD',), ('CHF',), ('CZK',), ('DKK',),
                  ('EUR',), ('GBP',), ('HUF',), ('JPY',), ('NOK',),
                  ('PLN',), ('SEK',), ('USD',), ('ZAR',)],
            OIS: [('EUR', '1y'), ('GBP', '1y'), ('JPY', '1y'), ('USD', '1y')],
            BasisSwap: [("GBP",'1y'), ("JPY",'1y'), ("USD",'1y')],
            FRA: [("EUR",'1y','2y','spot'), ("JPY",'1y','2y','spot'), ("USD",'1y','2y','spot')],
        }
        bsExtra = {
            'Designated Maturity': '3m',
            'Designated Maturity 2': '6m'
        }
        for product in valid:
            extra = bsExtra if product == BasisSwap else {}
            self.checkProduct(product, valid[product],
                              self.assertTrue,
                              extraParams=extra)

    def testInvalidProduct(self):
        """Try to submit an invalid product or template"""
        invalid = {
            CCBS: [('EUR', 'USD', '1y'), ('GBP','CAD','1y')],
            CDSIndex: [('CDX.NA.IG.13','13','1','21 Sep 2009','1','20 Dec 2019','USD','CDX')],
            CDSMatrix: [('VODAFONE GROUP PUBLIC LIMITED COMPANY','England and Wales','Europe','EUR','Standard European Corporate','5y','ISIN','XS0169888558'),
                        ('IBM CAPITAL INC.','Delaware (US)','North America','USD','Standard North American Corporate','5y','ISIN','XS0169888558')],
            EIO: [('S&P500INDEX','.SPX','WCB','AmericasMaster','European'),
                  ('FTSE 100 IDX','.FTSE','LSE','European Master','European')],
            ESO: [('IBM ORD', 'IBM.DE','GER','US4592001014','European Master','American')]
        }
        for key in invalid:
            self.checkProduct(key, invalid[key], self.assertFalse)
        ## IMM CAD
        irs = IRS(('CAD',), extraParams={'Rolls Type': 'IMM'})
        self.checkProduct(key, invalid[key], self.assertFalse)

    def testInvalidTemplateSelection(self):
        invalid = {
            IRS: [('KRW',), ('THB',), ('THD',)],
            OIS: [('KRW',), ('THB',), ('THD',)],
            BasisSwap: [('KRW',), ('THB',), ('THD',)],
            FRA: [('KRW',), ('THB',), ('THD',)],
        }
        for key in invalid:
            self.checkProduct(key, invalid[key], self.assertFalse)

    def testFixedRate5dp(self):
        """VCON only allows 5dp for Fixed Rate"""

        irs = IRS()
        for rate,assertType in [(1.12345,self.assertTrue),
                               (1.123456,self.assertFalse)]:
            self.attrTest(irs, 'Fixed Rate', rate, assertType)

    def testTermDates(self):
        """Test term date rules.
        Rules tested:
            rule: Maximum Residual Term
        """

        ## terms
        shortMaxResidTerms = {
            IRS: {18638: [ 'EUR', 'GBP', 'USD'],
                  11333: ['AUD', 'CAD', 'CHF', 'JPY']},
        }
        shortMaxResidTermsZC = {
            IRS: {18275: [ 'EUR', 'GBP', 'USD']}
        }

        ## invert inner map so currency is key with current key as its value
        maxResidTerms = invertMapList(shortMaxResidTerms)
        maxResidTermsZC = invertMapList(shortMaxResidTermsZC)

        ## test max residual term dates
        self.setAndTestTerms(maxResidTerms, 1)
        self.setAndTestTerms(maxResidTermsZC, 1,
                             extraParams={'Zero Coupon Float': True})

    def testHolidayCentres(self):
        """Test Index, Payment and Fixing Holiday Centres"""

        #AUSY;CATO;CHZU;DKCO;EUTA;GBLO;JPTO;NOOS;SEST;USNY
        holidayCentres = {
            'AUD': [
                {'Fixing Holiday Centres': 'AUSY', 'Payment Holiday Centres': 'AUSY', 'Roll Holiday Centres': 'AUSY'},
                {'Fixing Holiday Centres': 'AUSY', 'Payment Holiday Centres': 'AUSY;GBLO', 'Roll Holiday Centres': 'AUSY;GBLO'},
                {'Fixing Holiday Centres': 'AUSY;GBLO', 'Payment Holiday Centres': 'AUSY;USNY', 'Roll Holiday Centres': 'AUSY;USNY'},
                {'Fixing Holiday Centres': 'AUSY;GBLO', 'Payment Holiday Centres': 'AUSY;GBLO', 'Roll Holiday Centres': 'AUSY;GBLO'},
                {'Fixing Holiday Centres': 'AUSY;GBLO', 'Payment Holiday Centres': 'AUSY', 'Roll Holiday Centres': 'AUSY'},
            ],
            'CAD': [
                {'Fixing Holiday Centres': 'CATO', 'Payment Holiday Centres': 'CATO', 'Roll Holiday Centres': 'CATO'},
                {'Fixing Holiday Centres': 'CATO', 'Payment Holiday Centres': 'CATO;GBLO', 'Roll Holiday Centres': 'CATO;GBLO'},
                {'Fixing Holiday Centres': 'CATO;GBLO', 'Payment Holiday Centres': 'CATO;USNY', 'Roll Holiday Centres': 'CATO;USNY'},
                {'Fixing Holiday Centres': 'CATO;GBLO', 'Payment Holiday Centres': 'CATO;GBLO', 'Roll Holiday Centres': 'CATO;GBLO'},
                {'Fixing Holiday Centres': 'CATO;GBLO', 'Payment Holiday Centres': 'CATO', 'Roll Holiday Centres': 'CATO'},
            ],
            'CHF': [
                {'Fixing Holiday Centres': 'GBLO', 'Payment Holiday Centres': 'CHZU', 'Roll Holiday Centres': 'CHZU'},
                {'Fixing Holiday Centres': 'CHZU;GBLO', 'Payment Holiday Centres': 'CHZU;GBLO', 'Roll Holiday Centres': 'CHZU;GBLO'},
                {'Fixing Holiday Centres': 'CHZU;GBLO', 'Payment Holiday Centres': 'CHZU;JPTO', 'Roll Holiday Centres': 'CHZU;JPTO'},
            ],
            'EUR': [
                {'Fixing Holiday Centres': 'EUTA', 'Payment Holiday Centres': 'EUTA', 'Roll Holiday Centres': 'EUTA'},
                # these fails but pass for CME, see comment in VCON rulefile for why
                #{'Fixing Holiday Centres': 'EUTA', 'Payment Holiday Centres': 'EUTA;GBLO', 'Roll Holiday Centres': 'EUTA;GBLO'},
                #{'Fixing Holiday Centres': 'EUTA;GBLO', 'Payment Holiday Centres': 'EUTA;AUSY', 'Roll Holiday Centres': 'EUTA;AUSY'},
            ],
            'GBP': [
                {'Fixing Holiday Centres': 'GBLO', 'Payment Holiday Centres': 'GBLO', 'Roll Holiday Centres': 'GBLO'},
                {'Fixing Holiday Centres': 'GBLO', 'Payment Holiday Centres': 'GBLO;USNY', 'Roll Holiday Centres': 'GBLO;USNY'},
                {'Fixing Holiday Centres': 'GBLO;EUTA', 'Payment Holiday Centres': 'GBLO;EUTA', 'Roll Holiday Centres': 'GBLO;EUTA'},
            ],
            'JPY': [
                {'Fixing Holiday Centres': 'JPTO;GBLO', 'Payment Holiday Centres': 'JPTO', 'Roll Holiday Centres': 'JPTO'},
                {'Fixing Holiday Centres': 'JPTO;GBLO', 'Payment Holiday Centres': 'JPTO;GBLO', 'Roll Holiday Centres': 'JPTO;GBLO'},
                {'Fixing Holiday Centres': 'GBLO', 'Payment Holiday Centres': 'JPTO;EUTA', 'Roll Holiday Centres': 'JPTO;EUTA'},
            ],
            'USD': [
                {'Fixing Holiday Centres': 'GBLO', 'Payment Holiday Centres': 'USNY', 'Roll Holiday Centres': 'USNY'},
                {'Fixing Holiday Centres': 'GBLO', 'Payment Holiday Centres': 'USNY;GBLO', 'Roll Holiday Centres': 'USNY;GBLO'},
                # this fails but passes for CME, see comment in VCON rulefile for why
                #{'Fixing Holiday Centres': 'USNY;GBLO', 'Payment Holiday Centres': 'USNY;AUSY', 'Roll Holiday Centres': 'USNY;AUSY'},
                #{'Fixing Holiday Centres': 'GBLO', 'Payment Holiday Centres': 'AUSY;USNY;GBLO', 'Roll Holiday Centres': 'AUSY;USNY;GBLO'},
            ],
        }
        invalidHolidayCentres = {
            'CAD': [
                {'Fixing Holiday Centres': 'UNSY', 'Payment Holiday Centres': 'AUSY;GBLO', 'Roll Holiday Centres': 'AUSY;GBLO'},
                {'Fixing Holiday Centres': 'GBLO', 'Payment Holiday Centres': 'AUSY;GBLO', 'Roll Holiday Centres': 'AUSY;GBLO'},
            ],
            'CHF': [
                {'Fixing Holiday Centres': 'UNSY', 'Payment Holiday Centres': 'AUSY;GBLO', 'Roll Holiday Centres': 'AUSY;GBLO'},
                {'Fixing Holiday Centres': 'GBLO', 'Payment Holiday Centres': 'AUSY;GBLO', 'Roll Holiday Centres': 'AUSY;GBLO'},
            ],
            'EUR': [
                {'Fixing Holiday Centres': 'AUSY', 'Payment Holiday Centres': 'EUTA', 'Roll Holiday Centres': 'EUTA'},
                {'Fixing Holiday Centres': 'EUTA', 'Payment Holiday Centres': 'USNY', 'Roll Holiday Centres': 'GBLO'},
                {'Fixing Holiday Centres': 'EUTA', 'Payment Holiday Centres': 'USNY', 'Roll Holiday Centres': 'EUTA'},
                #{'Fixing Holiday Centres': 'EUTA;GBLO', 'Payment Holiday Centres': 'EUTA;AUSY', 'Roll Holiday Centres': 'EUTA;AUSY'},
                #{'Fixing Holiday Centres': 'EUTA', 'Payment Holiday Centres': 'EUTA;GBLO', 'Roll Holiday Centres': 'EUTA;GBLO'},
                #{'Fixing Holiday Centres': 'EUTA;GBLO', 'Payment Holiday Centres': 'EUTA;USNY', 'Roll Holiday Centres': 'EUTA;USNY'},
            ],
            'GBP': [
            ],
            'JPY': [
                {'Fixing Holiday Centres': 'UNSY', 'Payment Holiday Centres': 'AUSY;GBLO', 'Roll Holiday Centres': 'AUSY;GBLO'},
                {'Fixing Holiday Centres': 'GBLO', 'Payment Holiday Centres': 'AUSY;GBLO', 'Roll Holiday Centres': 'AUSY;GBLO'},
            ],
            'USD': [
                {'Fixing Holiday Centres': 'UNSY', 'Payment Holiday Centres': 'AUSY;GBLO', 'Roll Holiday Centres': 'AUSY;GBLO'},
                {'Fixing Holiday Centres': 'GBLO', 'Payment Holiday Centres': 'AUSY;GBLO', 'Roll Holiday Centres': 'AUSY;GBLO'},
                {'Fixing Holiday Centres': 'USNY;GBLO', 'Payment Holiday Centres': 'GBLO', 'Roll Holiday Centres': 'GBLO'},
            ],
        }
        diffRollPaymentCentres = {
            'EUR': [
                {'Fixing Holiday Centres': 'EUTA', 'Payment Holiday Centres': 'EUTA', 'Roll Holiday Centres': 'GBLO'},
                {'Fixing Holiday Centres': 'EUTA', 'Payment Holiday Centres': 'EUTA;GBLO', 'Roll Holiday Centres': 'EUTA'},
                {'Fixing Holiday Centres': 'EUTA', 'Payment Holiday Centres': 'EUTA', 'Roll Holiday Centres': 'USNY'},
            ]
        }

        irs = IRS()
        products = [
            ## check valid and invalid holiday centres
            (irs, holidayCentres, self.assertTrue),
            (irs, invalidHolidayCentres, self.assertFalse),
            ## test different roll and payment holiday centres
            (irs, diffRollPaymentCentres, self.assertFalse),
        ]
        for product, centres, assertType in products:
            self.setAndTestEntity(product, '', centres, assertType)

    def testAdditionalPayments(self):
        """Test additional payment rules
            Additional Payments
                CME rates 2 additional payments
                CME credit 1 additional payment
                CME VCON 1 additional payment
            Payment Dates
                index = T->T+1
                rates = T-> T+ 1(CAD,EUR,GBP,SD)/2(AUD,CHF,JPY)
        """

        ## reset the addl payments so that they don't interfer with other tests
        def resetPayments(product):
            for i in range(6):
                product['Additional Payment %s' % str(i+1)] = False

        irs = IRS()
        #bs = BasisSwap()
        #ois = OIS()
        #fra = FRA()
        ## test we can only have 2 addl payments for rates and credit
        ## test old trades
        holidayCalendar = g_factories.typeFactory.GetCalendarForCurrency('USD;GBP')

        tradeDate = pyscal.util.AddBusinessDays(holidayCalendar,today(), -5)
        date1 = pyscal.util.AddBusinessDays(holidayCalendar, tradeDate, 1) ## next business day = 1 for USD
        date2 = pyscal.util.AddBusinessDays(holidayCalendar, tradeDate, 5) ## bad date
        date3 = pyscal.util.AddBusinessDays(holidayCalendar, tradeDate, 10) ## good date
        date4 = pyscal.util.AddBusinessDays(holidayCalendar, tradeDate, 5000) ## bad date
        endDate = pyscal.util.AddBusinessDays(holidayCalendar, tradeDate, 50)
        cases = [
            ## 1 add'l payment
            ([1], [date3], self.assertTrue),
            ([2], [date3], self.assertFalse),
            ([3], [date3], self.assertFalse),
            ([4], [date3], self.assertFalse),
            ([5], [date3], self.assertFalse),
            ([6], [date3], self.assertFalse),
            ## 2 add'l payments
            ([4,5], [date3, date1], self.assertFalse),
            ([1,2], [date1, date2], self.assertFalse),
            ## disabled - not possible to update static data :(
            #([1,2,3], [date1, date2, date3], self.assertTrue),
        ]        ## 1 add'l payment
        ## test combinations of additional payments
        for product in [irs]: #, bs, fra]:
            for nums, dates, assertType in cases:
                resetPayments(product)
                extraParams = []
                for payment,date in zip(nums,dates):
                    extraParams.append(('Additional Payment %d'%payment, True))
                    extraParams.append(("Add'l Payment %d Date"%payment, date))
                self.attrTest(product, 'Trade Date', tradeDate,
                              assertType,
                              extraParams=extraParams)

    def testSpreadOverIndex(self):
        irs = IRS()
        for rate,assertType in [(1.12345,self.assertTrue),
                               (1.123456,self.assertFalse)]:
            self.attrTest(irs, 'Fixed Rate', rate, assertType)

    def testBools(self):
        """Simple flag tester"""

        flags = {
            IRS: [('Init 1st Fixing Rate',1)]
        }

        for productType in flags:
            product = productType()
            for attr,value in flags[productType]:
                self.attrTest(product, attr, '', self.assertTrue)
                self.attrTest(product, attr, value, self.assertFalse)

if __name__ == "__main__":
    PyscalTestProgram()

