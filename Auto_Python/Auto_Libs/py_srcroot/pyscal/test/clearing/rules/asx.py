
from pyscal.test.clearing.product import *
from pyscal.test.clearing.check import *
import copy

## NOTE: AddBusinessDays is appears to be broken
## adding 5d to 2013-07-01 should be 203-07-08, but equals 203-07-09
fixDate = 0

## class to evaluate arbitrary mark pascal code
class CheckRules(SetAndCheckEntity):

    rulebase = 'Clearing House ASX'
    chbic = 'ASX'
    clearingHouseData.update({
        'Intended Clearing House': chbic,
        'Client Clearing Deal': True,
        'Auto Send For Clearing': True
    })
    ## change the default for basis swaps
    defaults.update({
        OIS: {'Tenor': '9m'},
    })

    def testValidProduct(self):
        """Perform the actions to test the specific product"""
        valid = {
            IRS: [("AUD",)],
            BasisSwap: [("AUD",)],
            OIS: [("AUD",)],
        }
        for product in valid:
            self.checkProduct(product, valid[product], self.assertTrue)

    def testInvalidProduct(self):
        """Try to submit an invalid product or template"""
        invalid = {
            IRS: [('AUD', '1y', False, True)],
            FRA: [("AUD",)],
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
            IRS: [("CAD",), ("CHF",), ("CZK",), ("DKK",),
                  ("EUR",), ("GBP",), ("HKD",), ("HUF",),
                  ("JPY",), ("NOK",), ("NZD",), ("SEK",),
                  ("SGD",), ("USD",), ("PLN",), ("ZAR",)],
            OIS: [("CAD",), ("CHF",), ("EUR",), ("GBP",), ("USD",)],
            BasisSwap: [("CAD",), ("CHF",), ("CZK",), ("DKK",),
                        ("EUR",), ("GBP",), ("HKD",), ("HUF",),
                        ("JPY",), ("NOK",), ("NZD",), ("SEK",),
                        ("SGD",), ("USD",), ("PLN",), ("ZAR",)],
        }
        for product in invalid:
            self.checkProduct(product, invalid[product], self.assertFalse)

    def testTermDates(self):
        """Test term date rules.
        Rules tested:
            rule: Minimum Term
            rule: Minimum Residual Term
            rule: Maximum Residual Term
            rule: Adjusted Fixed End Termination Date
            rule: Adjusted Float End Termination Date
            rule: Modification Effective Date
        """
        ## terms
        shortMinTerms = {
            IRS: {89: ['AUD']},
            BasisSwap: {89: ['AUD']},
            OIS: {3: ['AUD']}
        }
        shortMinResidTerms = {
            IRS: {3: ['AUD']},
            BasisSwap: {3: ['AUD']},
            OIS: {3: ['AUD']}
        }
        shortMaxResidTerms1m3m = {
            IRS: {1122: ['AUD']},
            BasisSwap: {1122: ['AUD']},
        }
        shortMaxResidTerms6m = {
            IRS: {11342: ['AUD']},
            BasisSwap: {11342: ['AUD']},
        }
        shortMaxResidTermsOIS = {
            OIS: {366: ['AUD']}
        }
        shortPaymentLags = {
            IRS: {2: ['AUD']}
        }

        ## invert inner map so currency is key with current key as its value
        minTerms = invertMapList(shortMinTerms)
        minResidTerms = invertMapList(shortMinResidTerms)
        maxResidTerms1m3m = invertMapList(shortMaxResidTerms1m3m)
        maxResidTerms6m = invertMapList(shortMaxResidTerms6m)
        maxResidTermsOIS = invertMapList(shortMaxResidTermsOIS)
        paymentLags = invertMapList(shortPaymentLags)

        holidayCalendar = g_factories.typeFactory.GetCalendarForCurrency('AUD;USD;GBP')

        ## test min, max, residual term dates
        for termList,setStartDate in [(minTerms,0),
                                      (minResidTerms,90)]:
            tradeDate = pyscal.util.AddBusinessDays(holidayCalendar,
                                                    today(),
                                                    -setStartDate)
            self.setAndTestTerms(termList, -1,
                                 setStartDate=setStartDate,
                                 extraParams={'Trade Date': tradeDate,
                                              'Initial Interpolation Index': 'AUD-BBR-BBSW'},
                                 reverse=True,
                                 businessDays=True)

        print 'FIXME test max reside term for 1m, 3m and 6m tenor = test broken'
        ## test max reside term for 1m, 3m and 6m tenor
#        for termList,freq in [(maxResidTerms1m3m,'3m'),
#                              (maxResidTerms6m,'6m'),
#                              (maxResidTermsOIS, '1y')]:
#            self.setAndTestTerms(termList, 1,
#                                 extraParams={'Float Payment Freq': freq,
#                                              'Initial Interpolation Index': 'AUD-BBR-BBSW'},
#                                 reverse=True)

        ## test payment lag, fixing days offset
        attrName = 'Payment Lag'
        for productType in paymentLags:
            product = productType()
            for currency,value in paymentLags[productType].iteritems():
                ## reset the entity
                product.setTemplateSelection((currency,))
                ## test leg 2 for basis swap
                if product.productType == BasisSwap and [-1] != '2':
                    attrName += " 2"
                elif attrName[-1] == '2':
                    attrName = attrName[:-2]
                self.attrTest(product, attrName, value, self.assertTrue)
                if product.productType != IRS:
                    self.attrTest(product, attrName, value+1, self.assertFalse)

        ## test roll end
        for product in [IRS(('AUD',)), BasisSwap(('AUD',)),
                        OIS(('AUD',)), IRS(('AUD','1y',True))]:
            ## reset values and test both legs which differ for basis swap
            if product.productType != BasisSwap:
                fixedFinal = 'Adjust Fixed Final Roll End'
                finalRoll = 'Adjust Roll End'
                fixedStart = 'Adjust Fixed Start Date'
            else:
                fixedFinal = 'Adjust Float Roll End 2'
                finalRoll = 'Adjust Final Roll End 2'
                fixedStart = 'Adjust Float Start Date 2'

            extraAdj = {'Adjust Float Roll End': True,
                        'Adjust Final Roll End': True,
                        fixedFinal: True,
                        finalRoll: True,
                        'Adjust Float Start Date': True,
                        fixedStart: True}

            ## test zero coupon adjusted dates
            try:
                if product['Zero Coupon Fixed'] == True:
                    extra['Adjust Roll End'] = False
                    extra['Adjust Fixed Final Roll End'] = True
            except KeyError:
                pass
            ## take a fresh copy to test adjusted start dates
            extra = extraAdj.copy()

            for attr,value,assertType in [('Adjust Final Roll End',True,self.assertTrue),
                                          ('Adjust Final Roll End',False,self.assertFalse),
                                         ]:
                self.attrTest(product, attr, value,
                              assertType,
                              extraParams=extra,
                              reverse=True)

            for leg1,leg2,assertType in [(True, True, self.assertTrue),
                                         (False, False, self.assertTrue),
                                         (True, False, self.assertFalse),
                                         (False, True, self.assertFalse)]:
                extraAdj[fixedStart] = leg1
                extraAdj['Adjust Float Start Date'] = leg2
                self.attrTest(product, fixedStart, leg1,
                              assertType,
                              extraParams=extraAdj)

    def testFloatingRateIndex(self):
        """Check valid indices"""

        ## TODO: fix test so that commented indices can be used
        validIndices = {
            IRS: {
                "AUD": ["AUD-BBR-BBSW"],
            },
            OIS: {
                "AUD": ["AUD-AONIA-OIS-COMPOUND"],
            },
            BasisSwap: {
                "AUD": ["AUD-BBR-BBSW"],
            },
        }
        invalidIndices = {
            IRS: {
                'AUD': ['AUD-LIBOR-BBA'],
            },
            BasisSwap: {
                'AUD': ['AUD-LIBOR-BBA','AUD-RBA Cash Rate'],
            },
        }
        invalidInterpIndices = {
            IRS: {
                'AUD': ['AUD-RBA Cash Rate'],
            },
            BasisSwap: {
                'AUD': ['AUD-RBA Cash Rate'],
            }
        }

        for listType,assertType in [(validIndices, self.assertTrue),
                                    (invalidIndices, self.assertFalse)]:
            for product in listType:
                offset = 0 if product == OIS else -2
                product = product()
                self.setAndTestEntity(product, 'Floating Rate Index',
                                      listType[product.productType],
                                      assertType)

        ## set enddate to make 'Has Any Stub' = True
        holidayCalendar = g_factories.typeFactory.GetCalendarForCurrency('AUD;USD;GBP')
        endDate = pyscal.util.AddBusinessDays(holidayCalendar, today(), 90)

        for listType,assertType in [(validIndices, self.assertTrue),
                                    (invalidInterpIndices, self.assertFalse)]:
            for product in listType:
                product = product()
                self.setAndTestEntity(product, 'Initial Interpolation Index',
                                      listType[product.productType],
                                      assertType,
                                      extraParams={'End Date': endDate})

    def testPaymentFreq(self):
        """Test payment frequencies"""

        fixedPaymentFreq = {
            IRS: {
                'AUD': ['3m','6m', '1y'],
            },
            OIS: {
                'AUD': ['1t','1y'],
            },
        }
        floatPaymentFreq = {
            IRS: {
                'AUD': ['3m','6m'],
            },
            OIS: {
                'AUD': ['1t','1y'],
            },
            BasisSwap: {
                'AUD': ['3m','6m'],
            },
        }
        floatRollFreq = {
            IRS: {
                'AUD': ['3m','6m'],
            },
            #BasisSwap: {
            #    'AUD': ['3m','6m'],
            #},
        }
        resetFreq = {
            BasisSwap: {
                'AUD': ['3m','3m']
            }
        }

        for listType,attr in [(fixedPaymentFreq, 'Fixed Payment Freq'),
                              (floatPaymentFreq, 'Float Payment Freq'),
                              (floatRollFreq, 'Float Roll Freq'),
                              (resetFreq, 'Float Reset Freq')]:
            for product in listType:
                paymentFreq = {}
                assertType = self.assertTrue
                if product == BasisSwap:
                    ## designated maturity needs to be set the same as
                    ## the payment freq to pass to BS combinations
                    paymentFreq = {'Designated Maturity': '3m',
                                   'Designated Maturity 2': '3m'}
                    if attr == 'Fixed Payment Freq':
                        attr = 'Float Payment Freq 2'

                p = product()
                self.setAndTestEntity(p, attr, listType[product],
                                      assertType,
                                      extraParams=paymentFreq)

    def testDayCountFraction(self):
        """Check rules for standard and IMM rolls fixed/float day basis"""

        ## all fixed day count fractions are valid
        dcfs = {
            'AUD': ['ACT/ACT.ISDA','ACT/ACT.ICMA','ACT/365.FIXED'],
        }

        irs,ois = IRS(('AUD',)),OIS(('AUD',))
        for product in [irs, ois]:
            for leg in ['Fixed', 'Float']:
                self.setAndTestEntity(product, '%s Day Basis' % leg, dcfs,
                                      self.assertTrue,
                                      extraParams={'Rolls Type':'Standard'})
                if product == IRS:
                    self.setAndTestEntity(product, 'IMM %s Day Basis' % leg, Dcfs,
                                          self.assertTrue,
                                          extraParams={'Rolls Type':'IMM',
                                                       'Derived Start Date': today()})

    def testConvention(self):
        valid = ['MODF','FOLL','PREC']
        conventions = ['Fixed Convention',
                       'Float Convention',
                       'Fixed Term Convention',
                       'Float Term Convention']
        oisConventions = ['Fixed Convention',
                          'Float Convention',
                          'Fixed Term Convention',
                          'Float Term Convention',
                          'Fixed Calc Period Convention',
                          'Float Calc Period Convention']

        irs,ois,bs = IRS(('AUD',)), OIS(('AUD',)), BasisSwap(('AUD',))
        products = [
            (irs, valid, self.assertTrue),
            (ois, valid, self.assertTrue),
            (bs, valid, self.assertTrue),
        ]
        for product,listType,assertType in products:
            conv = oisConventions if product == OIS else conventions
            for val in listType:
                ## reset all conventions to default and test each
                for conv in conventions:
                    ## hack to test basis swap leg 2
                    if 'Fixed' in conv and \
                       product == bs:
                            conv = 'Float Convention 2'
                    product[conv] = val
                self.attrTest(product, conv, val, assertType)

    def testNotional(self):
        irs,ois,bs = IRS(('AUD',)),OIS(('AUD',)),BasisSwap(('AUD',))

        ## make large number a string so not converted to sci notation
        valid = [1,4000000000000] # 4E12
        invalid = [0]

        for product in [irs, ois, bs]:
            for val in valid:
                self.attrTest(product, 'Notional', val, self.assertTrue)
            for val in invalid:
                self.attrTest(product, 'Notional', val, self.assertFalse)

    def testFixedRateDp(self):
        irs,ois = IRS(('AUD',)),OIS(('AUD',))

        for product in [irs, ois]:
            for rate,assertType in [(1.123456,self.assertTrue),
                                    ## can't test this, the system rounds it
                                    #(1.1234567,self.assertFalse),
                                    (-1.0,self.assertFalse)]:
                self.attrTest(product, 'Fixed Rate', rate, assertType)

    def testAdditionalPayments(self):
        """Test additional payment rules
            Additional Payments
                rates 2 additional payments
        """

        ## reset the addl payments so that they don't interfer with other tests
        def resetPayments(product):
            for i in range(6):
                product['Additional Payment %s' % str(i+1)] = False

        irs,ois,bs = IRS(('AUD',)),OIS(('AUD',)),BasisSwap(('AUD',))
        ## test we can only have 2 addl payments for rates and credit
        ## test old trades
        holidayCalendar = g_factories.typeFactory.GetCalendarForCurrency('AUD;USD;GBP')

        tradeDate = pyscal.util.AddBusinessDays(holidayCalendar, today(), 0)
        date0 = pyscal.util.AddBusinessDays(holidayCalendar, tradeDate, 0) ## good date
        date1 = pyscal.util.AddBusinessDays(holidayCalendar, tradeDate, 1) ## bad date
        date2 = pyscal.util.AddBusinessDays(holidayCalendar, tradeDate, 5) ## good date
        date3 = pyscal.util.AddBusinessDays(holidayCalendar, tradeDate, 10) ## good date
        date4 = pyscal.util.AddBusinessDays(holidayCalendar, tradeDate, 5000) ## bad date
        endDate = pyscal.util.AddBusinessDays(holidayCalendar, tradeDate, 50)
        dates = [
            ## 1 add'l payment
            ([1], [date0], self.assertTrue),
            ([3], [date3], self.assertTrue),
            ([4], [date2], self.assertTrue),
            ([6], [date4], self.assertFalse),
            ## 2 add'l payments
            ([4,5], [date1,date3], self.assertTrue),
            ([1,2], [date3,date1], self.assertTrue),
            ([3,5], [date1,date4], self.assertFalse),
            ([3,5], [date3,date4], self.assertFalse),
            ([2,4], [date2,date4], self.assertFalse),
            ## 3 add'l payments
            ([1,4,5], [date1,date3,date3], self.assertFalse),
        ]
        ## payment currency must match trade currency
        paymentCurrency = ['CAD','CHF','EUR','GBP','JPY','USD']
        currencies = [
            (['AUD'], self.assertTrue),
            (paymentCurrency, self.assertFalse),
        ]
        conventions = [
            (['MODF'] , self.assertTrue),
            (['FOLL','PREC'], self.assertFalse),
        ]
        holidays = [
            (['AUSY'], self.assertTrue),
            (['AUSY;GBLO'], self.assertFalse),
            (['AUSY;SGSI'], self.assertFalse),
        ]

        for product in [irs, ois, bs]:
            ## check all additionl payment dates
            for nums, datesList, assertType in dates:
                resetPayments(product)
                extraParams = []
                for payment,date in zip(nums,datesList):
                    extraParams.append(('Additional Payment %d'%payment, True))
                    extraParams.append(("Add'l Payment %d Date"%payment, date))
                self.attrTest(product, 'Start Date', tradeDate,
                              assertType,
                              extraParams=extraParams)

            ## check all additional payment currency match trade currency and type
            for attr,listType in [('Currency',currencies),
                                  ('Convention',conventions),
                                  ('Holidays',holidays)]:
                for i in range(5):
                    resetPayments(product)
                    addlAttr = "Add'l Payment %s %s" % (str(i+1),attr)
                    addlPay = [('Additional Payment %s' % str(i+1), True),
                               ("Add'l Payment %s Date" % str(i+1), date3)]
                    for attrList,assertType in listType:
                        self.setAndTestEntity(product, addlAttr, {'AUD':attrList},
                                              assertType,
                                              extraParams=addlPay)

    def testHolidayCentres(self):
        """Test Index, Payment and Fixing Holiday Centres"""

        holidayCentres = {
            'AUD': [
                {'Fixing Holiday Centres': 'AUSY', 'Payment Holiday Centres': 'AUSY', 'Roll Holiday Centres': 'AUSY'},
                {'Fixing Holiday Centres': 'AUSY', 'Payment Holiday Centres': 'AUSY;GBLO', 'Roll Holiday Centres': 'AUSY;GBLO'},
                {'Fixing Holiday Centres': 'AUSY', 'Payment Holiday Centres': 'AUSY;USNY', 'Roll Holiday Centres': 'AUSY;USNY'},
                {'Fixing Holiday Centres': 'AUSY', 'Payment Holiday Centres': 'AUSY;GBLO', 'Roll Holiday Centres': 'AUSY;GBLO'},
                {'Fixing Holiday Centres': 'AUSY', 'Payment Holiday Centres': 'AUSY', 'Roll Holiday Centres': 'AUSY'},
            ],
        }
        invalidHolidayCentres = {
            'AUD': [
                {'Fixing Holiday Centres': 'AUSY', 'Payment Holiday Centres': 'USNY', 'Roll Holiday Centres': 'AUSY;USNY'},
                {'Fixing Holiday Centres': 'NLAM', 'Payment Holiday Centres': 'AUSY', 'Roll Holiday Centres': 'AUSY'},
                {'Fixing Holiday Centres': 'GBLO', 'Payment Holiday Centres': 'AUSY;GBLO', 'Roll Holiday Centres': 'NLAM'},
                {'Fixing Holiday Centres': 'AUSY;GBLO', 'Payment Holiday Centres': 'AUSY', 'Roll Holiday Centres': 'AUSY'},
            ],
        }

        irs,ois,bs = IRS(('AUD',)),OIS(('AUD',)),BasisSwap(('AUD',))
        for product, centres, assertType in [
            ## check valid and invalid holiday centres
             (irs, holidayCentres, self.assertTrue),
            (irs, invalidHolidayCentres, self.assertFalse),
            (ois, holidayCentres, self.assertTrue),
            (ois, invalidHolidayCentres, self.assertFalse),
            (bs, holidayCentres, self.assertTrue),
            (bs, invalidHolidayCentres, self.assertFalse)]:
            self.setAndTestEntity(product, '', centres, assertType)

        ## test split holiday centres
        self.attrTest(irs, 'Split Holiday Centres', True, self.assertFalse)

    def testFixingDaysOffset(self):
        """Test first fixing different"""
        irs,bs = IRS(('AUD',)),BasisSwap(('AUD',))

        for val,assertType in [(0,self.assertTrue),
                               (1,self.assertFalse),
                               (-1,self.assertFalse)]:
            self.attrTest(irs, 'Fixing Days Offset', val, assertType)
            self.attrTest(bs, 'Fixing Days Offset 2', val, assertType,
                          extraParams={'Fixing Days Offset': 0})

        for val,assertType in [(-11,self.assertFalse),
                               (-10,self.assertTrue),
                               (0,self.assertTrue),
                               (1,self.assertFalse)]:
            self.attrTest(irs, 'First Fixing Days Offset', val, assertType,
                          extraParams=[('First Fixing Different', True),
                                       ('Fixing Days Offset', 0)])
            self.attrTest(bs, 'First Fixing Days Offset 2', val, assertType,
                          extraParams=[('First Fixing Different', True),
                                       ('Fixing Days Offset', 0),
                                       ('Fixing Days Offset 2', 0),
                                       ('First Fixing Days Offset', 0)])

    def testFlags(self):
        """This test tests any boolean flags"""

        irs,bs = IRS(('AUD',)),BasisSwap(('AUD',))
        flags = {'Reset In Arrears': False}
        bsFlags = {'Reset In Arrears 2': False}

        for product,attrList in [(irs, flags),
                                 (bs, bsFlags)]:
            for attr,flag in attrList.iteritems():
                self.attrTest(product, attr, flag, self.assertTrue)
                self.attrTest(product, attr, not flag, self.assertFalse)

    def testFirstFixing(self):
        irs,bs = IRS(('AUD',)),BasisSwap(('AUD',))
        for product in [irs, bs]:
            for rate,assertType in [(0,self.assertFalse),
                                    (1,self.assertTrue),
                                    (-1.0,self.assertFalse)]:
                self.attrTest(product, 'Init 1st Fixing Rate', rate, assertType)

    def testBreakClause(self):
        """Test the break clause"""
        irs = IRS(('AUD',))
        bs = BasisSwap(('AUD',))
        ois = OIS(('AUD',))

        validBreak = 'OM'
        invalidBreaks = ['OUM', 'OUO', 'M']

        ## doesn't apply for rates :|
        haveBreak = {'Have Break': True}
        for product in [bs, irs, ois]:
            self.attrTest(product, 'Break Option A', validBreak, self.assertTrue,
                          extraParams=haveBreak)
            for invalidBreak in invalidBreaks:
                self.attrTest(product, 'Break Option A', invalidBreak, self.assertFalse,
                              extraParams=haveBreak)

    def testCompoundingMethod(self):
        """Test Compounding Method"""

        irs,ois,bs = IRS(('AUD',)), OIS(('AUD',)), BasisSwap(('AUD',))

        validCMs = ['N','F','S']
        invalidCM = 'E'

        ## doesn't apply for rates :|
        for product in [irs, bs]:
            attr = 'Compounding Method' + (' 2' if product == bs else '')
            for validCM in validCMs:
                self.attrTest(product, attr, validCM, self.assertTrue)
            self.attrTest(product, attr, invalidCM, self.assertFalse)

    def testStartDate(self):
        """Test valid start dates"""

        shortStartDate = {
            IRS: {5: ['AUD']},
            BasisSwap: {5: ['AUD']},
            OIS: {5: ['AUD']}
        }
        startDateTerm = invertMapList(shortStartDate)
        holidayCalendar = g_factories.typeFactory.GetCalendarForCurrency('AUD;USD;GBP')
        tradeDate = pyscal.util.AddBusinessDays(holidayCalendar,
                                                today(), -89)
        self.setAndTestTerms(startDateTerm, 1,
                             setStartDate=89,
                             startAttrName='Trade Date',
                             endAttrName='Start Date',
                             reverse=True,
                             businessDays=True)

    def testStubs(self):
        """Test stubs"""

        irs,bs,ois = IRS(('AUD',)), BasisSwap(('AUD',)), OIS(('AUD',))
        self.attrTest(irs, 'Front Back Stub', True, self.assertFalse)

        holidayCalendar = g_factories.typeFactory.GetCalendarForCurrency('AUD;USD;GBP')
        tradeDate = pyscal.util.AddBusinessDays(holidayCalendar, today(), 0)
        endDate = pyscal.util.AddBusinessDays(holidayCalendar, tradeDate, 91)

        cases = [
            # product    leg 1      leg 2       stub at     assert
            (irs,        'Long',    'Long',     'Start',    self.assertTrue),
            (irs,        'Long',    'Long',     'End',      self.assertFalse),
            (irs,        'Short',   'Short',    'Start',    self.assertTrue),
            (irs,        'Short',   'Short',    'End',      self.assertTrue),
            (irs,        'Long',    'Short',    'Start',    self.assertTrue),
            (irs,        'Long',    'Short',    'End',      self.assertFalse),
            (irs,        'Short',   'Long',     'Start',    self.assertTrue),
            (irs,        'Short',   'Long',     'End',      self.assertFalse),
            (bs,         'Long',    'Long',     'Start',    self.assertTrue),
            (bs,         'Long',    'Long',     'End',      self.assertFalse),
            (bs,         'Short',   'Short',    'Start',    self.assertTrue),
            (bs,         'Short',   'Short',    'End',      self.assertTrue),
            (bs,         'Long',    'Short',    'Start',    self.assertTrue),
            (bs,         'Long',    'Short',    'End',      self.assertFalse),
            (bs,         'Short',   'Long',     'Start',    self.assertTrue),
            (bs,         'Short',   'Long',     'End',      self.assertFalse),
        ]

        for product,leg1,leg2,position,assertType in cases:
            ## substitute leg 2 for basis swap
            stubLeg = 'Float Stub 2' \
                    if product.productType == BasisSwap \
                    else 'Fixed Stub'

            extra = {'End Date': endDate,
                     stubLeg: leg1,
                     'Float Stub': leg2}

            if product.productType == IRS:
                extra.update({'Front Back Stub': False})

            self.attrTest(product, 'Stub At', position,
                          assertType,
                          reverse=True,
                          extraParams=extra)

    def testOISStubsAndLength(self):
        """Test OIS stubs"""
        ois = OIS(('AUD',))

        cases = [
            #fixed      float       stub at     start date       end date          assert
            ('Long',    'Long',     'Start',    '04 Sep 2013',   '15 Sep 2015',    self.assertFalse),
            ('Long',    'Short',    'Start',    '04 Sep 2013',   '15 Sep 2015',    self.assertFalse),
            ('Short',   'Long',     'Start',    '04 Sep 2013',   '15 Sep 2015',    self.assertFalse),
# FIXME: Broken
#            ('Short',   'Short',    'Start',    '04 Sep 2013',   '15 Sep 2015',    self.assertTrue),
#            ('Short',   'Short',    'Start',    '04 Sep 2013',   '04 Sep 2015',    self.assertTrue),
            ('Long',    'Short',    'End',      '04 Sep 2013',   '04 Sep 2015',    self.assertFalse),
            ('Short',   'Long',     'End',      '04 Sep 2013',   '04 Sep 2015',    self.assertFalse),
            ('Short',   'Short',    'End',      '04 Sep 2013',   '04 Sep 2015',    self.assertFalse),
            ('Long',    'Long',     'End',      '04 Sep 2013',   '04 Sep 2015',    self.assertFalse),
        ]

        for fixedStub, floatStub, stubAt, startDate, endDate, assertType in cases:

            attrs = {'Fixed Stub': fixedStub,
                     'Float Stub': floatStub,
                     'Start Date': startDate,
                     'End Date': endDate}

            ois.setAttributes(attrs)
            self.attrTest(ois, 'Stub At', stubAt, assertType)

if __name__ == "__main__":
    PyscalTestProgram()


