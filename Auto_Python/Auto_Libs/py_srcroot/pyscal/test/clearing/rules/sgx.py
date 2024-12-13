
from pyscal.test.clearing.product import *
from pyscal.test.clearing.check import *

## class to evaluate arbitrary mark pascal code
class CheckRules(SetAndCheckEntity):

    rulebase = 'Clearing House SGX'
    chbic = 'XSGXUS4FXXX'
    clearingHouseData.update({
        'Intended Clearing House': chbic,
        'Client Clearing Deal': True,
        'Auto Send For Clearing': True
    })
    ## change the default for fras
    defaults.update({
        IRS: {
            'Valuation Date Holiday Centres': 'USNY',
            'Fixed Day Basis': 'ACT/365.FIXED',
            'Float Day Basis': 'ACT/365.FIXED',
            'IMM Fixed Day Basis': 'ACT/365.FIXED',
            'IMM Float Day Basis': 'ACT/365.FIXED'
        },
    })

    def testValidProduct(self):
        """Perform the actions to test the specific product"""
        valid = {
            IRS: [('MYR',), ('THB',), ('SGD',), ('USD',)]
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
            IRS: [('AUD',), ('CAD',), ('EUR',), ('GBP',)],
        }
        for key in invalid:
            self.checkProduct(key, invalid[key], self.assertFalse)

    def testHolidayCentres(self):
        """Test Index, Payment and Fixing Holiday Centres"""

        holidayCentres = {
            'MYR': [
                {'Fixing Holiday Centres': 'MYKL', 'Payment Holiday Centres': 'MYKL', 'Roll Holiday Centres': 'MYKL'},
                {'Fixing Holiday Centres': 'MYKL', 'Payment Holiday Centres': 'MYKL;GBLO', 'Roll Holiday Centres': 'MYKL;GBLO'},
                {'Fixing Holiday Centres': 'MYKL', 'Payment Holiday Centres': 'SGSI;MYKL', 'Roll Holiday Centres': 'SGSI;MYKL'},
                {'Fixing Holiday Centres': 'MYKL', 'Payment Holiday Centres': 'MYKL', 'Roll Holiday Centres': 'MYKL', 'Valuation Date Holiday Centres':'MYKL;USNY'},
             ],
            'SGD': [
                {'Fixing Holiday Centres': 'SGSI', 'Payment Holiday Centres': 'SGSI', 'Roll Holiday Centres': 'SGSI'},
                {'Fixing Holiday Centres': 'SGSI', 'Payment Holiday Centres': 'SGSI;GBLO', 'Roll Holiday Centres': 'SGSI;GBLO'},
                {'Fixing Holiday Centres': 'SGSI', 'Payment Holiday Centres': 'USNY;SGSI', 'Roll Holiday Centres': 'USNY;SGSI'},
                {'Fixing Holiday Centres': 'SGSI;GBLO', 'Payment Holiday Centres': 'SGSI', 'Roll Holiday Centres': 'SGSI'},
                {'Fixing Holiday Centres': 'SGSI;GBLO', 'Payment Holiday Centres': 'SGSI;GBLO', 'Roll Holiday Centres': 'SGSI;GBLO'},
            ],
            'THB': [
                {'Fixing Holiday Centres': 'THBA', 'Payment Holiday Centres': 'THBA', 'Roll Holiday Centres': 'THBA'},
                {'Fixing Holiday Centres': 'THBA', 'Payment Holiday Centres': 'THBA;GBLO', 'Roll Holiday Centres': 'THBA;GBLO'},
                {'Fixing Holiday Centres': 'THBA', 'Payment Holiday Centres': 'SGSI;THBA', 'Roll Holiday Centres': 'SGSI;THBA'},
             ],
            'USD': [
                {'Fixing Holiday Centres': 'GBLO', 'Payment Holiday Centres': 'USNY', 'Roll Holiday Centres': 'USNY'},
                {'Fixing Holiday Centres': 'GBLO', 'Payment Holiday Centres': 'USNY;GBLO', 'Roll Holiday Centres': 'USNY;GBLO'},
                {'Fixing Holiday Centres': 'GBLO', 'Payment Holiday Centres': 'SGSI;USNY', 'Roll Holiday Centres': 'SGSI;USNY'},
            ],
        }
        invalidHolidayCentres = {
            'MYR': [
                {'Fixing Holiday Centres': 'GBLO', 'Payment Holiday Centres': 'MYKL', 'Roll Holiday Centres': 'MYKL'},
                {'Fixing Holiday Centres': 'GBLO', 'Payment Holiday Centres': 'MYKL;GBLO', 'Roll Holiday Centres': 'MYKL;GBLO'},
                {'Fixing Holiday Centres': 'MYKL', 'Payment Holiday Centres': 'MYKL', 'Roll Holiday Centres': 'MYKL', 'Valuation Date Holiday Centres':'MYKL;GBLO'},
            ],
            'SGD': [
                {'Fixing Holiday Centres': 'GBLO', 'Payment Holiday Centres': 'SGSI', 'Roll Holiday Centres': 'SGSI'},
                {'Fixing Holiday Centres': 'GBLO', 'Payment Holiday Centres': 'SGSI;GBLO', 'Roll Holiday Centres': 'SGSI;GBLO'},
            ],
            'THB': [
                {'Fixing Holiday Centres': 'GBLO', 'Payment Holiday Centres': 'THBA', 'Roll Holiday Centres': 'THBA'},
                {'Fixing Holiday Centres': 'GBLO', 'Payment Holiday Centres': 'THBA;GBLO', 'Roll Holiday Centres': 'THBA;GBLO'},
            ],
            'USD': [
                {'Fixing Holiday Centres': 'GBLO', 'Payment Holiday Centres': 'EUTA', 'Roll Holiday Centres': 'EUTA'},
                {'Fixing Holiday Centres': 'GBLO;USNY', 'Payment Holiday Centres': 'EUTA', 'Roll Holiday Centres': 'EUTA'},
                {'Fixing Holiday Centres': 'AUSY', 'Payment Holiday Centres': 'EUTA', 'Roll Holiday Centres': 'EUTA'},
                {'Fixing Holiday Centres': 'EUTA', 'Payment Holiday Centres': 'USNY', 'Roll Holiday Centres': 'GBLO'},
                {'Fixing Holiday Centres': 'EUTA', 'Payment Holiday Centres': 'USNY', 'Roll Holiday Centres': 'EUTA'},
                {'Fixing Holiday Centres': 'GBLO', 'Payment Holiday Centres': 'EUTA;USNY', 'Roll Holiday Centres': 'EUTA;USNY'},
            ],
        }
        diffRollPaymentCentres = {
            'SGD': [
                {'Fixing Holiday Centres': 'EUTA', 'Payment Holiday Centres': 'EUTA', 'Roll Holiday Centres': 'GBLO'},
                {'Fixing Holiday Centres': 'EUTA', 'Payment Holiday Centres': 'EUTA;GBLO', 'Roll Holiday Centres': 'EUTA'},
                {'Fixing Holiday Centres': 'EUTA', 'Payment Holiday Centres': 'EUTA', 'Roll Holiday Centres': 'USNY'},
            ]
        }

        irs = IRS(('SGD',))
        products = [
            ## check valid and invalid holiday centres
            (irs, holidayCentres, self.assertTrue),
            (irs, invalidHolidayCentres, self.assertFalse),
            ## test different roll and payment holiday centres
            (irs, diffRollPaymentCentres, self.assertFalse),
        ]
        for product, centres, assertType in products:
            self.setAndTestEntity(product, '', centres, assertType)

        irs = IRS(('SGD',))
        ## test split holiday centres
        self.attrTest(irs, 'Split Holiday Centres', True, self.assertFalse)

    def testNotional(self):
        irs = IRS()

        ## make large number a string so not converted to sci notation
        valid = [1,4000000000000]
        invalid = [0]

        for val in valid:
            self.attrTest(irs, 'Notional', val, self.assertTrue)
        for val in invalid:
            self.attrTest(irs, 'Notional', val, self.assertFalse)

    def testDayCountFraction(self):
        """Check rules for standard and IMM rolls fixed/float day basis"""

        dcfs = {
            'USD': ['30/360','ACT/360','ACT/365.FIXED','ACT/ACT.ISDA','30E/360',
                    '30E/360.ISDA','ACT/365.ISDA','ACT/ACT.AFB']
        }
        invalidFixedDcfs = {
            'USD': ['ACT/ACT.ISMA', 'ACT/ACT.ICMA', 'ACT/365L']
        }
        invalidFloatDcfs = {
            'USD': ['ACT/365L']
        }

        irs = IRS()
        rolls = {'Rolls Type': 'Standard'}
        self.setAndTestEntity(irs, 'Fixed Day Basis', dcfs, self.assertTrue,
                             extraParams=rolls)
        self.setAndTestEntity(irs, 'Fixed Day Basis', invalidFixedDcfs, self.assertFalse,
                             extraParams=rolls)
        self.setAndTestEntity(irs, 'Float Day Basis', dcfs, self.assertTrue,
                             extraParams=rolls)
        self.setAndTestEntity(irs, 'Float Day Basis', invalidFloatDcfs, self.assertFalse,
                             extraParams=rolls)

    def testTermDates(self):
        """Test term date rules.
        Rules tested:
            rule: Minimum Term
            rule: Minimum Residual Term
            rule: Maximum Residual Term
            rule: Payment Lag

            Not tested:
            rule: Not Less Than Min Float Stub
            rule: No Future Adjust Fixed Start
        """
        ## NOTE: the minimum residual terms and minimum terms overlap.
        ## Since minimum residual term is more lenient test that.
        ## big sigh!

        ## lags
        shortFixingDays = {
            IRS: {
                -2: ['SGD','THB','USD'],
                0: ['MYR']
            }
        }
        shortPaymentLags = {
            IRS: {0: ['MYR','SGD','THB','USD']}
        }
        shortSettlementLags = {
            IRS: {1: ['MYR','THB','USD'],
                  2: ['SGD']}
        }
        ## terms
        shortMinTerms = {
            IRS: {28: ['MYR','SGD','THB','USD']},
        }
        shortMinResidTerms = {
            IRS: {1: ['MYR','THB','USD'],
                  2: ['SGD']}
        }
        shortMaxResidTerms = {
            IRS: {3670: ['MYR','SGD','THB','USD']}
        }

        ## invert inner map so currency is key with current key as its value
        minTerms = invertMapList(shortMinTerms)
        minResidTerms = invertMapList(shortMinResidTerms)
        maxResidTerms = invertMapList(shortMaxResidTerms)
        paymentLags = invertMapList(shortPaymentLags)
        settlementLags = invertMapList(shortSettlementLags)
        fixingDays = invertMapList(shortFixingDays)

        interpAttrs = {
            'Interp Index Tenor 1': '1m',
            'Interp Index Tenor 2': '1m'
        }

        ## test min, max, residual term dates
        for termList,delta in [(minTerms,-1),
                               (maxResidTerms,1)]:
            self.setAndTestTerms(termList, delta,
                                 extraParams=interpAttrs,
                                 reverse=True)

        ## test payment lag, fixing days offset
        for listType, attrName in [(paymentLags,'Payment Lag'),
                                   (fixingDays,'Fixing Days Offset')]:
            for productType in listType:
                product = productType()
                for currency,value in listType[productType].iteritems():
                    ## reset the entity
                    product.setTemplateSelection((currency,))
                    self.attrTest(product, attrName, value, self.assertTrue)
                    self.attrTest(product, attrName, value+1, self.assertFalse)

        ###
        ### disable this test, I don't know how to set First/Last Reg Float Roll Start/End
        ### to enable: fix and remove 'if False:'
        ###
        ### copy and increment settlement lags - the rules use '>' not '>='
        #sLags = copy.deepcopy(settlementLags)
        #for p in sLags:
        #    for c in sLags[p]:
        #        sLags[p][c] = 1 + sLags[p][c]

        ### test rule: Not Less Than Min Float Stub
        #interpAttrs.update({'Has Float Roll Stub': True})
        #for productType in sLags:
        #    product = productType()
        #    for currency,value in sLags[productType].iteritems():
        #        interpAttrs.update({'Stub At': 'Start'})
        #        self.setAndTestTerms(sLags, 1, endAttrName='First Reg Float Roll Start',
        #                             extraParams=interpAttrs)
        #        interpAttrs.update({'Stub At': 'End'})
        #        self.setAndTestTerms(sLags, 1, startAttrName='Last Reg Float Roll End',
        #                             extraParams=interpAttrs)

    def testFloatingRateIndex(self):
        """Check valid indices"""

        ## TODO: fix test so that commented indices can be used
        validIndices = {
            IRS: {
                'MYR': ['MYR-KLIBOR-BNM'],
                'THB': ['THB-THBFIX-Reuters'],
                'SGD': ['SGD-SOR-Reuters'],
                'USD': ['USD-LIBOR-BBA'],
            },
        }
        invalidIndices = {
            IRS: {
                'SGD': ['SGD-SIBOR-Reuters'],
            },
        }

        for listType,assertType in [(validIndices, self.assertTrue),
                                    (invalidIndices, self.assertFalse)]:
            for product in listType:
                offset = 0 if product == OIS else -2
                product = product()
                self.setAndTestEntity(product, 'Floating Rate Index',
                                  listType[product.productType],
                                  assertType)

    def testPaymentFreq(self):
        """Test payment frequencies"""

        fixedPaymentFreq = {
            IRS: {
                'SGD': ['1m','3m','6m','1y'],
                'USD': ['1m','3m','6m','1y'],
            },
        }
        floatPaymentFreq = {
            IRS: {
                'SGD': ['3m'],
                'USD': ['3m'],
            },
        }
        floatRollFreq = {
            IRS: {
                'SGD': ['3m'],
                'USD': ['3m'],
            },
        }

        for listType,attr in [(fixedPaymentFreq, 'Fixed Payment Freq'),
                              (floatPaymentFreq, 'Float Payment Freq'),
                              (floatRollFreq, 'Float Roll Freq')]:
            for product in listType:
                p = product()
                self.setAndTestEntity(p, attr, listType[product],
                                      self.assertTrue)

    def testDayCountFraction(self):
        """Check rules for standard and IMM rolls fixed/float day basis"""

        validDcfs = {
            'MYR': ['ACT/365.FIXED'],
            'SGD': ['ACT/365.FIXED'],
            'THB': ['ACT/365.FIXED'],
            'USD': ['ACT/365.FIXED'],
        }
        invalidDcfs = {
            'MYR': ['30/360','ACT/360','ACT/ACT.ISDA','30E/360','30E/360.ISDA',
                    'ACT/365.ISDA','ACT/ACT.ISMA','ACT/ACT.ICMA','ACT/ACT.AFB'],
            'SGD': ['30/360','ACT/360','ACT/ACT.ISDA','30E/360','30E/360.ISDA',
                    'ACT/365.ISDA','ACT/ACT.ISMA','ACT/ACT.ICMA','ACT/ACT.AFB'],
            'THB': ['30/360','ACT/360','ACT/ACT.ISDA','30E/360','30E/360.ISDA',
                    'ACT/365.ISDA','ACT/ACT.ISMA','ACT/ACT.ICMA','ACT/ACT.AFB'],
            'USD': ['30/360','ACT/360','ACT/ACT.ISDA','30E/360','30E/360.ISDA',
                    'ACT/365.ISDA','ACT/ACT.ISMA','ACT/ACT.ICMA','ACT/ACT.AFB'],
        }

        irs = IRS()
        dcfs = [
            (irs, validDcfs, self.assertTrue),
            (irs, invalidDcfs, self.assertFalse),
        ]
        for product,dcfList,assertType in dcfs:
            for rollsType in ['Standard', 'IMM']:
                for attr in ['Fixed','Float']:
                    attr = attr +' Day Basis'
                    if rollsType == 'IMM': attr = 'IMM '+attr
                    self.setAndTestEntity(irs, attr, dcfList,
                                          assertType,
                                          extraParams={'Rolls Type':rollsType})

if __name__ == "__main__":
    PyscalTestProgram()

