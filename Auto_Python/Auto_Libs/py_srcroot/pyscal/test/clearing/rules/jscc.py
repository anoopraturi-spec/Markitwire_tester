
from pyscal.test.clearing.product import *
from pyscal.test.clearing.check import *

## class to evaluate arbitrary mark pascal code
class CheckRules(SetAndCheckEntity):

    rulebase = 'Clearing House JSCC'
    chbic = 'JSCCCHLE'
    clearingHouseData.update({
        'Intended Clearing House': chbic,
        'Client Clearing Deal': True,
        'Auto Send For Clearing': True
    })

    def testValidProduct(self):
        """Perform the actions to test the specific product"""
        valid = {
            IRS: [('JPY', '1y'), ("JPY",'1y',False,True)],
            BasisSwap: [('JPY', '1y')],
        }
        for key in valid:
            self.checkProduct(key, valid[key], self.assertTrue)

    def testInvalidProduct(self):
        """Try to submit an invalid product or template"""
        invalid = {
            CCBS: [('EUR', 'USD', '1y'), ('GBP','CAD','1y')],
            FRA: [('EUR', '1y', '2y', 'spot')],
            OIS: [('CHF', '1y'), ('EUR', '1y'), ('GBP', '1y'), ('USD', '1y')],
            CDSIndex: [('CDX.NA.IG.13','13','1','21 Sep 2009','1','20 Dec 2019','USD','CDX'),
                       ('iTraxx Europe Crossover Series 10 Version 1','10','1','12 Aug 2009','5.40','20 Dec 2018','EUR','ITRAXX-European')],
            CDSMatrix: [('VODAFONE GROUP PUBLIC LIMITED COMPANY','England and Wales','Europe','EUR','Standard European Corporate','5y','ISIN','XS0169888558'),
                        ('IBM CAPITAL INC.','Delaware (US)','North America','USD','Standard North American Corporate','5y','ISIN','XS0169888558')],
            EIO: [('S&P500INDEX','.SPX','WCB','AmericasMaster','European'),
                  ('FTSE 100 IDX','.FTSE','LSE','European Master','European')],
            ESO: [('IBM ORD', 'IBM.DE','GER','US4592001014','European Master','American')]
        }
        for key in invalid:
            self.checkProduct(key, invalid[key], self.assertFalse)

    def testInvalidTemplateSelection(self):
        invalid = {
            IRS: [('AUD', '1y'), ('CAD', '1y'), ('USD', '1y')],
            BasisSwap: [('AUD', '1y'), ('CAD', '1y'), ('USD', '1y')]
        }
        for key in invalid:
            self.checkProduct(key, invalid[key], self.assertFalse)

    def testZCStubTenor(self):
        invalid = ['1w','2w','3w']
        valid = ['1m','2m','6m','1y','10y']

        irs = IRS(('JPY', '1y', False, True))
        for val in valid:
            self.attrTest(irs, 'Interp Index Tenor 1', val, self.assertTrue,
                          extraParams={'Interp Index Tenor 2': val})
        for val in invalid:
            self.attrTest(irs, 'Interp Index Tenor 1', val, self.assertFalse,
                          extraParams={'Interp Index Tenor 2': val})

    def testZCFixedAmount(self):
        irs = IRS(('JPY', '1y', True))
        self.attrTest(irs, 'ZC Select Fixed Amount', True, self.assertTrue,
                      extraParams={'ZC Fixed Amount': '3333333'})

    def testFloatingRateIndex(self):
        """Check valid indices"""

        validIndices = {
            'JPY': ['JPY-LIBOR-BBA', 'JPY-TIBOR-ZTIBOR']
        }
        invalidIndices = {
            'JPY': ['JPY-TIBOR-TIBM (5 Banks)', 'JPY-TIBOR-TIBM (10 Banks)']
        }
        irs,bs = IRS(),BasisSwap()
        products = [
            (irs, 'Floating Rate Index', validIndices, self.assertTrue, {}),
            (irs, 'Floating Rate Index', invalidIndices, self.assertFalse, {}),
            (bs, 'Floating Rate Index 2', validIndices, self.assertTrue,
             {'Floating Rate Index': validIndices['JPY'][0],
              'Fixing Holiday Centres': 'GBLO',
              'Fixing Holiday Centres 2': 'GBLO'}),
            (bs, 'Floating Rate Index 2', invalidIndices, self.assertFalse,
             {'Floating Rate Index': validIndices['JPY'][0],
              'Fixing Holiday Centres': 'GBLO',
              'Fixing Holiday Centres 2': 'GBLO'})
        ]
        for product,attrName,listType,assertType,extra in products:
            self.setAndTestEntity(product, attrName, listType, assertType,
                                  extraParams=extra)

    def testHolidayCentres(self):
        """Test Index, Payment and Fixing Holiday Centres"""

        paymentDate = addBusinessDays(today(), 5)
        holidayCentres = {
            'JPY': [
                {'Fixing Holiday Centres': 'JPTO;GBLO', 'Payment Holiday Centres': 'JPTO', 'Roll Holiday Centres': 'JPTO'},
                {'Fixing Holiday Centres': 'JPTO;GBLO', 'Payment Holiday Centres': 'JPTO;GBLO', 'Roll Holiday Centres': 'JPTO;GBLO'},
                {'Fixing Holiday Centres': 'GBLO', 'Payment Holiday Centres': 'EUTA;JPTO', 'Roll Holiday Centres': 'EUTA;JPTO'},
                {'Floating Rate Index': 'JPY-TIBOR-ZTIBOR', 'Fixing Holiday Centres': 'JPTO', 'Payment Holiday Centres': 'EUTA;JPTO', 'Roll Holiday Centres': 'EUTA;JPTO'},
                #{'Fixing Holiday Centres': 'GBLO', 'Payment Holiday Centres': 'JPTO', 'Roll Holiday Centres': 'JPTO'},
                #[('Fixing Holiday Centres', 'JPTO;GBLO'), ('Payment Holiday Centres', 'JPTO;EUTA'), ('Roll Holiday Centres', 'JPTO;EUTA'),
                #('Additional Payment 1', True), ("Add'l Payment 1 Date", paymentDate), ("Add'l Payment 1 Holidays", 'JPTO')],
                #[('Fixing Holiday Centres', 'JPTO;GBLO'), ('Payment Holiday Centres', 'JPTO;EUTA'), ('Roll Holiday Centres', 'JPTO;EUTA'),
                #('Additional Payment 5', True), ("Add'l Payment 5 Date", paymentDate), ("Add'l Payment 5 Holidays", 'JPTO')],
            ],
        }
        invalidHolidayCentres = {
            'JPY': [
                {'Fixing Holiday Centres': 'GBLO', 'Payment Holiday Centres': 'EUTA', 'Roll Holiday Centres': 'EUTA'},
                {'Fixing Holiday Centres': 'AUSY', 'Payment Holiday Centres': 'EUTA', 'Roll Holiday Centres': 'EUTA'},
                {'Fixing Holiday Centres': 'EUTA', 'Payment Holiday Centres': 'USNY', 'Roll Holiday Centres': 'GBLO'},
                {'Fixing Holiday Centres': 'EUTA', 'Payment Holiday Centres': 'USNY', 'Roll Holiday Centres': 'EUTA'},
                [('Floating Rate Index', 'JPY-TIBOR-ZTIBOR'),
                 ('Fixing Holiday Centres', 'GBLO'), ('Payment Holiday Centres', 'EUTA;JPTO'), ('Roll Holiday Centres', 'EUTA;JPTO')],
                ## need to define order for Addl Payment Holidays when creating the entity or it sets the default
                [('Fixing Holiday Centres', 'JPTO;GBLO'), ('Payment Holiday Centres', 'JPTO;USNY'), ('Roll Holiday Centres', 'JPTO;USNY'),
                 ('Additional Payment 1', True), ("Add'l Payment 1 Date", paymentDate), ("Add'l Payment 1 Holidays", 'GBLO')],
                [('Fixing Holiday Centres', 'JPTO;GBLO'), ('Payment Holiday Centres', 'JPTO;USNY'), ('Roll Holiday Centres', 'JPTO;USNY'),
                 ('Additional Payment 3', True), ("Add'l Payment 3 Date", paymentDate), ("Add'l Payment 3 Holidays", 'GBLO')],
            ],
        }
        invalidFixedHolidayCentres = {
            'JPY': [
                {'Fixing Holiday Centres': 'JPTO;GBLO', 'Fixed Payment Holiday Centres': 'GBLO', 'Fixed Roll Holiday Centres': 'JPTO'},
                {'Fixing Holiday Centres': 'JPTO;GBLO', 'Fixed Payment Holiday Centres': 'JPTO;TRAN', 'Fixed Roll Holiday Centres': 'JPTO;TRAN'},
            ],
        }
        diffRollPaymentCentres = {
            'JPY': [
                {'Fixing Holiday Centres': 'EUTA', 'Payment Holiday Centres': 'EUTA', 'Roll Holiday Centres': 'GBLO'},
                {'Fixing Holiday Centres': 'EUTA', 'Payment Holiday Centres': 'EUTA;GBLO', 'Roll Holiday Centres': 'EUTA'},
                {'Fixing Holiday Centres': 'EUTA', 'Payment Holiday Centres': 'EUTA', 'Roll Holiday Centres': 'USNY'},
            ]
        }

        irs = IRS()
        basisSwap = BasisSwap()
        products = [
            ## check valid and invalid holiday centres
            (irs, holidayCentres, self.assertTrue),
            (irs, invalidHolidayCentres, self.assertFalse),
            (basisSwap, holidayCentres, self.assertTrue),
            (basisSwap, invalidHolidayCentres, self.assertFalse),
            ## test different roll and payment holiday centres
            (irs, diffRollPaymentCentres, self.assertFalse),
            (basisSwap, diffRollPaymentCentres, self.assertFalse),
        ]
        for product, centres, assertType in products:
            self.setAndTestEntity(product, '', centres, assertType)

        ## reset irs and test split holiday centres
        irs.setTemplateSelection(('JPY',))
        self.attrTest(irs, 'Split Holiday Centres', True, self.assertTrue)

        ## munge the holiday centres data for the fixed leg
        for currency in holidayCentres:
            for item in holidayCentres[currency]:
                for centre in item.keys():
                    ## fixing centres aren't split
                    if 'Payment' in centre or 'Roll' in centre:
                        item['Fixed '+centre] = item.pop(centre)

        ## run same tests again
        self.setAndTestEntity(irs, '', holidayCentres,
                              self.assertTrue,
                              extraParams={'Split Holiday Centres':True})
        ## all centres are valid, so can't test this unless that changes
        self.setAndTestEntity(irs, '', invalidFixedHolidayCentres,
                              self.assertFalse,
                              extraParams={'Split Holiday Centres':True})

    def testNotional(self):
        bs = BasisSwap(('JPY', '1y'))
        irs = IRS(('JPY', '1y'))

        ## make large number a string so not converted to sci notation
        valid = [1,'3999999999999.99']
        invalid = [0,4000000000000]

        for product in [irs, bs]:
            for val in valid:
                self.attrTest(product, 'Notional', val, self.assertTrue)
            for val in invalid:
                self.attrTest(product, 'Notional', val, self.assertFalse)

    def testDayCountFraction(self):
        """Check rules for standard and IMM rolls fixed/float day basis"""

        fixedDcfs = {
            'JPY': ['30/360','30E/360','30E/360.ISDA','ACT/360','ACT/365.FIXED','ACT/ACT.ISDA']
        }
        floatDcfs = {
            'JPY': ['ACT/360'],
        }
        invalidDcfs = {
            'JPY': ['ACT/365.ISDA','ACT/ACT.ISMA','ACT/ACT.ICMA','ACT/ACT.AFB']
        }

        irs = IRS()
        rolls = {'Rolls Type': 'Standard'}
        self.setAndTestEntity(irs, 'Fixed Day Basis', fixedDcfs, self.assertTrue,
                              extraParams=rolls)
        self.setAndTestEntity(irs, 'Fixed Day Basis', invalidDcfs, self.assertFalse,
                              extraParams=rolls)
        self.setAndTestEntity(irs, 'Float Day Basis', floatDcfs, self.assertTrue,
                              extraParams=rolls)
        self.setAndTestEntity(irs, 'Float Day Basis', invalidDcfs, self.assertFalse,
                              extraParams=rolls)
        rolls = {'Rolls Type': 'IMM'}
        self.setAndTestEntity(irs, 'IMM Fixed Day Basis', fixedDcfs, self.assertTrue,
                              extraParams=rolls)
        self.setAndTestEntity(irs, 'IMM Fixed Day Basis', invalidDcfs, self.assertFalse,
                              extraParams=rolls)
        self.setAndTestEntity(irs, 'IMM Float Day Basis', floatDcfs, self.assertTrue,
                              extraParams=rolls)
        self.setAndTestEntity(irs, 'IMM Float Day Basis', invalidDcfs, self.assertFalse,
                              extraParams=rolls)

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
        spotDays = 2
        ## lags
        currencySettlementLag = {
            'JPY': 3
        }
        shortPaymentLags = {
            IRS: {0: ['JPY']},
            BasisSwap: {0: ['JPY']}
        }
        ## terms
        shortMinTerms = {
            IRS: {28: ['JPY']},
            BasisSwap: {28: ['JPY']}
        }
        shortMinResidTerms = {
            IRS: {3: ['JPY']},
            BasisSwap: {3: ['JPY']},
        }
        shortMaxResidTerms = {
            IRS: {14623: ['JPY']},
            BasisSwap: {14623: ['JPY']},
        }
        shortMaxResidTerms3mTibor = {
            IRS: {1839: ['JPY']},
        }
        shortMaxResidTerms6mTibor = {
            IRS: {3666: ['JPY']},
        }

        ## invert inner map so currency is key with current key as its value
        minTerms = invertMapList(shortMinTerms)
        minResidTerms = invertMapList(shortMinResidTerms)
        maxResidTerms = invertMapList(shortMaxResidTerms)
        maxResidTerms3mTibor = invertMapList(shortMaxResidTerms3mTibor)
        maxResidTerms6mTibor = invertMapList(shortMaxResidTerms6mTibor)
        paymentLags = invertMapList(shortPaymentLags)

        ## test min, max, residual term dates for LIBOR
        for termList,delta,setStartDate in [(minTerms,-1,0),
                                            (maxResidTerms,1,0),
                                            (minResidTerms,-1,28)]:
            self.setAndTestTerms(termList, delta, setStartDate=setStartDate)

        ## test max reside term for TIBOR
        for termList,freq in [(maxResidTerms3mTibor,'3m'),
                              (maxResidTerms6mTibor,'6m')]:
            self.setAndTestTerms(termList, 1,
                                 extraParams={'Floating Rate Index': 'JPY-TIBOR-ZTIBOR',
                                              'Float Roll Freq': freq})

        ## test ZC roll end
        products = [IRS(('JPY','1y',True)), IRS(('JPY','1y',False, True))]
        for product in products:
            self.attrTest(product, 'Adjust Final Roll End', True, self.assertTrue,
                          extraParams={'Adjust Float Roll End': True,
                                       'Adjust Fixed Final Roll End': True,
                                       'Adjust Roll End': True})

        ## test Modification Effective Date
        p = IRS()
        holidayCalendar = g_factories.typeFactory.GetCalendarForCurrency('JPY;GBP')
        validValues = { 'JPY': [{'Effective From': pyscal.util.AddBusinessDays(holidayCalendar,today(), spotDays)}] }
        invalidValues = { 'JPY': [{'Effective From': pyscal.util.AddBusinessDays(holidayCalendar,today(), spotDays+1)}] }
        self.setAndTestEntity(p, '', validValues, self.assertTrue)
        self.setAndTestEntity(p, '', invalidValues, self.assertFalse)

    def testPaymentFreq(self):
        """Test payment frequencies"""
        validFreq = {
            'JPY': [
                {'Float Roll Freq': '3m'},
                {'Float Roll Freq': '6m'},
            ],
        }
        invalidFreq = {
            'JPY': [
                {'Float Roll Freq': ' 1t'},
                {'Float Roll Freq': ' 1m'},
                {'Float Roll Freq': ' 2m'},
                {'Float Roll Freq': ' 3m'},
                {'Float Roll Freq': ' 4m'},
            ],
        }
        ## test Designated Maturity
        validMaturity = {
            BasisSwap: {
                'JPY': [
                    {'Designated Maturity': '3m'},
                    {'Designated Maturity': '6m'},
                    {'Designated Maturity 2': '3m'},
                    {'Designated Maturity 2': '6m'},
                ]
            }
        }
        invalidMaturity = {
            BasisSwap: {
                'JPY': [
                    {'Designated Maturity': '1m'},
                    {'Designated Maturity 2': '1m'},
                    {'Designated Maturity 2': '2m'},
                    {'Designated Maturity 2': '5m'},
                    {'Designated Maturity 2': '5m'},
                    {'Designated Maturity 2': '7m'},
                    {'Designated Maturity 2': '8m'},
                    {'Designated Maturity 2': '9m'},
                    {'Designated Maturity 2': '10m'},
                    {'Designated Maturity 2': '11m'},
                    {'Designated Maturity 2': '12m'},
                ]
            }
        }

        bs = BasisSwap()
        irs = IRS()
        product = [
            (bs, validMaturity, self.assertTrue),
            (irs, validFreq, self.assertTrue),
            (bs, invalidMaturity, self.assertFalse),
            (irs, invalidFreq, self.assertFalse),
        ]
        ## Designated Maturity Date
        for listType,assertType in [(validMaturity, self.assertTrue),
                                    (invalidMaturity, self.assertFalse)]:
            for product in listType:
                self.setAndTestEntity(product(), '', listType[product], assertType)

    def testAdditionalPayments(self):
        """Test additional payment related rules"""
        ## payment dates
        ## start date < payment date < end date
        startDate = addBusinessDays(today(), 0)
        paymentDate = addBusinessDays(today(), 5)
        ## 40 is arbitrary date is future > min term
        endDate = addBusinessDays(today(), 35, businessDays=False)
        shortMinTerms = {
            IRS: {0: ['JPY']},
            BasisSwap: {0: ['JPY']},
        }
        ## 7 accounts for weekends in the last 30d
        shortMaxTerms = {
            IRS: {31: ['JPY']},
            BasisSwap: {31: ['JPY']},
        }
        minTerms = invertMapList(shortMinTerms)
        maxTerms = invertMapList(shortMaxTerms)

        ### TODO: end date is calculated using business days but the
        ### test uses calendar days so this fails during the week
        #for i in range(5):
        #    for termList,delta in [#(minTerms,-1),
        #                           (maxTerms, 1)]:
        #        self.setAndTestTerms(termList, delta,
        #                             endAttrName="Add'l Payment %s Date" % (str(i+1)),
        #                             extraParams={'End Date': endDate,
        #                                          'Additional Payment %s' % (str(i+1)): True})

        ## payment type = UpfrontFee
        ## payment currency = currency
        validCurrency = ['JPY']
        invalidCurrency = ['AUD','CAD','CHF','EUR','GBP','USD']

        irs = IRS()
        bs = BasisSwap()
        products = [
            (irs, "Add'l Payment %s Currency", validCurrency, self.assertTrue),
            (irs, "Add'l Payment %s Currency", invalidCurrency, self.assertFalse),
            (bs, "Add'l Payment %s Currency", validCurrency, self.assertTrue),
            (bs, "Add'l Payment %s Currency", invalidCurrency, self.assertFalse),
        ]
        ## check all additional payment currency and type
        for i in range(5):
            holidays = {'Additional Payment ' + str(i+1): True,
                        "Add'l Payment "+str(i+1)+' Date': paymentDate,
                        'Payment Holiday Centres': 'JPTO',
                        'Roll Holiday Centres': 'JPTO',
                        'Fixing Holiday Centres': 'GBLO;JPTO'}
            for product,attr,listType,assertType in products:
                attr = attr % str(i+1)
                self.setAndTestEntity(product, attr, {'JPY':listType}, assertType,
                                      extraParams=holidays)

    def testPeriodEndDateAndAdjustments(self):
        """Test roll end adjustments"""
        validRollEnd = {
            IRS: {
                'JPY': [{'Adjust Fixed Final Roll End': True,
                         'Adjust Roll End': True},
                        {'Adjust Final Roll End': True,
                         'Adjust Float Roll End': True}]
            },
            BasisSwap: {
                'JPY': [{'Adjust Final Roll End': True,
                         'Adjust Float Roll End': True},
                        {'Adjust Final Roll End 2': True,
                         'Adjust Float Roll End 2': True}]
            }
        }
        invalidRollEnd  = {
            IRS: {
                'JPY': [{'Adjust Fixed Final Roll End': True,
                         'Adjust Roll End': False},
                        {'Adjust Final Roll End': False,
                         'Adjust Float Roll End': True}]
            },
            BasisSwap: {
                'JPY': [{'Adjust Final Roll End': False,
                         'Adjust Float Roll End': True},
                        {'Adjust Final Roll End 2': False,
                         'Adjust Float Roll End 2': True}]
            }
        }

        ## roll end
        for listType,assertType in [(validRollEnd, self.assertTrue), (invalidRollEnd, self.assertFalse)]:
            for product in listType:
                self.setAndTestEntity(product(), '', listType[product], assertType)

    def testFixingDaysOffset(self):
        validFixingDaysOffset = {
            'JPY': [-2],
        }
        invalidFixingDaysOffset = {
            'JPY': [-1, -3],
        }
        irs = IRS()
        self.setAndTestEntity(irs, 'Fixing Days Offset', validFixingDaysOffset, self.assertTrue)
        self.setAndTestEntity(irs, 'Fixing Days Offset', invalidFixingDaysOffset, self.assertFalse)

    def testResetInArrears(self):

        invalidRIA = {'JPY': [True]}

        self.setAndTestEntity(IRS(), 'Reset In Arrears', invalidRIA, self.assertFalse)
        self.setAndTestEntity(BasisSwap(), 'Reset In Arrears', invalidRIA, self.assertFalse)
        self.setAndTestEntity(BasisSwap(), 'Reset In Arrears 2', invalidRIA, self.assertFalse)

    def testFlags(self):
        """This test tests any boolean flags"""

        irs,bs = IRS(('JPY',)),BasisSwap(('JPY',))
        attrs = {
            irs: [('Adjust Fixed Start Date', True),
                  ('Adjust Float Start Date', True),
                  ('First Fixing Different', False)],
            bs: [('Adjust Float Start Date', True),
                 ('Adjust Float Start Date 2', True),
                 ('First Fixing Different', False),
                 ('First Fixing Different 2', False)],
        }

        for product,attrList in attrs.iteritems():
            for attr,flag in attrList:
                self.attrTest(product, attr, flag, self.assertTrue)
                #self.attrTest(product, attr, not flag, self.assertFalse)

    def testStubs(self):
        """Test stubs"""

        irs = IRS()
        self.attrTest(irs, 'Front Back Stub', True, self.assertFalse)

    def testAmortising(self):
        """Test the amortising logic"""
        print 'FIXME: testAmortising - cases broken'
        irs = IRS(('JPY','2y'))
        bs = BasisSwap(('JPY','2y'))

        irsExtraParams = {'Amortising': True,
                          'Fixed Payment Freq': '6m',
                          'Float Payment Freq':'6m',
                          'Float Roll Freq':'6m'}

        bsExtraParams = {'Amortising': True,
                         'Float Payment Freq': '6m',
                         'Float Payment Freq 2':'6m',
                         'Float Roll Freq':'6m',
                         'Float Roll Freq 2':'3m'}

        cases = [
            ##(assertType, [Fixed Notionals], [Float Notionals])
            ## Amortising
            (self.assertTrue, ['100m','90m','80m','70m'],['900m','700m','500m','150m']),
            (self.assertTrue, ['7000000.36','5500000.00','2000000.67','1000000.01'],['10000000.89','9000000.45','8000000.31','7000000.74']),
            (self.assertFalse, ['100m','90m','80m','70m'],['100m','60m','30m','30m']),
            (self.assertFalse, ['100m','150m','80m','70m'], ['100m','90m','80m','70m']),
            (self.assertFalse, ['100m','85m','100m','100m'],['100m','100m','100m','100m']),
            ## Accreting
            (self.assertTrue, ['70m','80m','90m','100m'], ['150m','500m','700m','900m']),
            (self.assertFalse, ['70m', '80m', '90m', '100m'], ['30m', '30m', '60m', '100m']),
            (self.assertFalse, ['900m', '80m', '150m', '100m'], ['70m', '80m', '90m', '100m']),
            (self.assertFalse, ['100m','115m','120m','90m'],['100m','100m','120m','130m']),
        ]

        for product, extra, legs, case in [(irs, irsExtraParams,('Fixed Notionals','Float Notionals'),cases),
                                             (bs, bsExtraParams,('Float Notionals 2','Float Notionals'),cases)]:
            product.setAttributes(extra)
            for assertType, leg1Notionals, leg2Notionals in case:
                for attr, notionals in [(legs[0], leg1Notionals),(legs[1], leg2Notionals)]:
                    product[attr] = ';'.join([str(n) for n in notionals])
                #self.attrTest(product, 'Amortising', True, assertType)

if __name__ == "__main__":
    PyscalTestProgram()

