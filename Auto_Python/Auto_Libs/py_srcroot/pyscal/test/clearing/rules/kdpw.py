
from pyscal.test.clearing.product import *
from pyscal.test.clearing.check import *

## class to evaluate arbitrary mark pascal code
class CheckRules(SetAndCheckEntity):

    rulebase = 'Clearing House KDPW'
    chbic = 'KDPW'
    clearingHouseData.update({
        'Intended Clearing House': chbic,
        'Client Clearing Deal': True,
        'Auto Send For Clearing': True
    })

    def testValidProduct(self):
        """Perform the actions to test the specific product"""
        valid = {
            IRS: [('PLN',)],
            FRA: [('PLN', '12m', '18m', 'spot')],
            OIS: [('PLN',)],
            BasisSwap: [('PLN',)]
        }
        for product in valid:
            self.checkProduct(product, valid[product], self.assertTrue)

    def testInvalidProduct(self):
        """Try to submit an invalid product or template"""
        invalid = {
            CCBS: [('EUR', 'USD', '1y'), ('GBP','CAD','1y')],
            CDSIndex: [('iTraxx Europe Crossover Series 10 Version 1','10','1','12 Aug 2009','5.40','20 Dec 2018','EUR','ITRAXX-European')],
            CDSMatrix: [('VODAFONE GROUP PUBLIC LIMITED COMPANY','England and Wales','Europe','EUR','Standard European Corporate','5y','ISIN','XS0169888558')],
            EIO: [('S&P500INDEX','.SPX','WCB','AmericasMaster','European'),
                  ('FTSE 100 IDX','.FTSE','LSE','European Master','European')],
            ESO: [('IBM ORD', 'IBM.DE','GER','US4592001014','European Master','American')]
        }
        for key in invalid:
            self.checkProduct(key, invalid[key], self.assertFalse)

    def testInvalidTemplateSelection(self):
        invalid = {
            IRS: [('CHF',), ('EUR',), ('GBP',), ('USD',)],
            FRA: [('EUR', '12m', '18m', 'spot'),
                  ('GBP', '12m', '18m', 'spot'),
                  ('USD', '12m', '18m', 'spot')],
            OIS: [('EUR', '1y'), ('GBP', '1y'), ('USD', '1y'), ('JPY', '1y')],
            BasisSwap: [('EUR', '1y'), ('GBP', '1y'), ('USD', '1y'), ('JPY', '1y')]

        }
        for key in invalid:
            self.checkProduct(key, invalid[key], self.assertFalse)

    def testConvention(self):
        irs = IRS(('PLN',))
        fra = FRA(('PLN',))
        ois = OIS(('PLN',))
        basisswap = BasisSwap(('PLN',))
        ## make large number a string so not converted to sci notation
        valid = ['MODF']
        invalid = ['FOLL','PREC']
        conventions = ['Fixed Convention',
                       'Float Convention',
                       'Fixed Term Convention',
                       'Float Term Convention']

        ## test fra convention
        products = [
            (irs, valid, self.assertTrue),
            (irs, invalid, self.assertFalse),
            (fra, valid, self.assertTrue),
            (fra, invalid, self.assertFalse),
            (ois, valid, self.assertTrue),
            (ois, invalid, self.assertFalse),
            (basisswap, valid, self.assertTrue),
            (basisswap, invalid, self.assertFalse),
        ]
        for product,listType,assertType in products:
            for val in listType:
                if product == IRS:
                    ## reset all conventions and test each
                    for convention in conventions:
                        product[convention] = 'MODF'
                    conventionsL = conventions
                else:
                    conventionsL = ['Float Convention']

                for convention in conventionsL:
                    self.attrTest(product, convention, val, assertType)

    def testFloatingRateIndex(self):
        validIndex = {
            IRS: {
                'PLN': ['PLN-WIBOR-WIBO']
            },
            FRA: {
                'PLN': ['PLN-WIBOR-WIBO']
            },
            OIS: {
                'PLN': ['PLN-POLONIA-OIS-COMPOUND ']
            },
            BasisSwap: {
                'PLN': ['PLN-WIBOR-WIBO']
            },
        }
        invalidIndex = {
            IRS: {
                'PLN': ['USD-SIFMA Municipal Swap']
            },
            OIS: {
                'PLN': ['PLN-WIBOR-WIBO']
            },
            BasisSwap: {
                'PLN': ['PLN-POLONIA-OIS-COMPOUND ']
            },
        }

        ## test payment lag
        for listType,assertType in [(validIndex, self.assertTrue),
                                    (invalidIndex, self.assertFalse)]:
            for product in listType:
                self.setAndTestEntity(product(),
                                      'Floating Rate Index',
                                      listType[product],
                                      assertType)

    def testPaymentFreq(self):
        """Test Designated Maturity"""
        validIRSMaturity = {
            IRS: {
                'PLN': ['1m','3m','6m']
            },
        }
        validBasisSwapMaturity = {
            BasisSwap: {
                'PLN': ['1m','3m','6m']
            },
        }
        invalidIRSMaturity = {
            IRS: {
                'PLN': ['2m','4m','5m','7m','8m','9m','10m','11m','12m']
            },
        }
        invalidBasisSwapMaturity = {
            BasisSwap: {
                'PLN': ['2m','4m','5m','7m','8m','9m','10m','11m','12m']
            },
        }
        for listType,assertType, attr in [(validIRSMaturity, self.assertTrue, 'Float Payment Freq'),
                                    (invalidIRSMaturity, self.assertFalse, 'Float Payment Freq'),
                                    (validBasisSwapMaturity, self.assertTrue, 'Designated Maturity'),
                                    (invalidBasisSwapMaturity, self.assertFalse, 'Designated Maturity'),
                                    (validBasisSwapMaturity, self.assertTrue, 'Designated Maturity 2'),
                                    (invalidBasisSwapMaturity, self.assertFalse, 'Designated Maturity 2'), ]:
            for product in listType:
                self.setAndTestEntity(product(), attr, listType[product], assertType)

    def testDayCountFraction(self):
        """Check rules for standard and IMM rolls fixed/float day basis"""
        irs = IRS(('PLN',))
        fra = FRA(('PLN',))
        ois = OIS(('PLN',))
        bs = BasisSwap(('PLN',))
        validDcfs = {
            'Float Day Basis': {
                'ISDA2000': {
                    'FRACTION': {'PLN': ['ACT/365.FIXED']},
                    'PRODUCT': [irs, fra, ois]
                },
                'ISDA2006': {
                    'FRACTION': {'PLN': ['ACT/365.FIXED']},
                    'PRODUCT': [irs, fra, ois]
                }
            },
            'Float Day Basis 2': {
                'ISDA2000': {
                    'FRACTION': {'PLN': ['ACT/365.FIXED']},
                    'PRODUCT': [bs]
                }
            },
            'Fixed Day Basis': {
                'ISDA2000': {
                    'FRACTION': {'PLN': ['ACT/360','30/360','30E/360','ACT/ACT.ISMA',
                            'ACT/365.FIXED','ACT/365.ISDA']},
                    'PRODUCT': [irs, fra]
                },
                'ISDA2006': {
                     'FRACTION': {'PLN': ['ACT/360','30/360','30E/360','ACT/ACT.ICMA',
                            'ACT/365.FIXED','ACT/365.ISDA']},
                     'PRODUCT': [irs, fra]
                },
                'ISDA2000OIS': {
                    'FRACTION': {'PLN': ['ACT/365.FIXED']},
                    'PRODUCT': [ois]
                },
            }
        }
        invalidDcfs = {
            'Float Day Basis': {
                'ISDA2000': {
                    'FRACTION': {'PLN': ['30/360','ACT/365.ISDA','30E/360','30E/360.ISDA',
                            'ACT/ACT.ISMA','ACT/ACT.ICMA','ACT/ACT.AFB']},
                    'PRODUCT': [irs, fra, ois, bs]
                }
            },
            'Float Day Basis 2': {
                'ISDA2000': {
                    'FRACTION': {'PLN': ['30/360','ACT/365.ISDA','30E/360','30E/360.ISDA',
                            'ACT/ACT.ISMA','ACT/ACT.ICMA','ACT/ACT.AFB']},
                    'PRODUCT': [bs]
                }
            },
            'Fixed Day Basis': {
                'ISDA2000': {
                    'FRACTION': {'PLN': ['30/360','ACT/365.ISDA','30E/360','30E/360.ISDA',
                            'ACT/ACT.ISMA','ACT/ACT.ICMA','ACT/ACT.AFB']},
                    'PRODUCT': [ois]
                }
            }
        }

        ## TODO: oh jesus christ, please fix this... there has to be a better way!!
        ## This lot of loops digs into the data structures above, takes out the
        ## lists and applies them to 'Rolls Types', 'Contractual Definitions'
        ## and 'Fixed/Float Day Basis'.... hence the number of loop :(
        for dcfList,assertType in [(validDcfs,self.assertTrue),
                                   (invalidDcfs,self.assertFalse)]:
            ## dcfLsit = fixedDcfs | floatDcfs
            for legAttr in dcfList:
                ## letAttr = Fixed/Float Day Basis
                for isda in dcfList[legAttr]:
                    ## isdas = ISDA2000 | ISDA2006
                    for p in dcfList[legAttr][isda]['PRODUCT']:
                        self.setAndTestEntity(p, legAttr,
                                              dcfList[legAttr][isda]['FRACTION'],
                                              assertType)

    def testTermDates(self):
        """Test term date rules.
        Rules tested:
            rule: Maximum Term
        """

        ## min resid term overlaps with min term, so dont these here
        maxTerms = [
            ({IRS: { 'PLN': 1107 }}, {'Float Payment Freq': '1m'}),
            ({IRS: { 'PLN': 7322 }}, {'Float Payment Freq': '3m'}),
            ({IRS: { 'PLN': 7322 }}, {'Float Payment Freq': '6m'}),

            ({BasisSwap: {'PLN': 1107}}, {'Designated Maturity': '1m', 'Designated Maturity 2': '1m'}),
            ({BasisSwap: {'PLN': 7322}}, {'Designated Maturity': '3m', 'Designated Maturity 2': '3m'}),
            ({BasisSwap: {'PLN': 7322}}, {'Designated Maturity': '6m', 'Designated Maturity 2': '6m'}),

            ({BasisSwap: {'PLN': 7322}}, {'Designated Maturity': '1m', 'Designated Maturity 2': '3m'}),
            ({BasisSwap: {'PLN': 7322}}, {'Designated Maturity': '3m', 'Designated Maturity 2': '1m'}),
            ({BasisSwap: {'PLN': 7322}}, {'Designated Maturity': '3m', 'Designated Maturity 2': '6m'}),
            ({BasisSwap: {'PLN': 7322}}, {'Designated Maturity': '6m', 'Designated Maturity 2': '3m'}),
            ({BasisSwap: {'PLN': 7322}}, {'Designated Maturity': '1m', 'Designated Maturity 2': '6m'}),
            ({BasisSwap: {'PLN': 7322}}, {'Designated Maturity': '6m', 'Designated Maturity 2': '1m'}),
        ]
        ## fra terms need to be tested differently since they use months
        ## that cannot be tested in the same way as above
        fraMaxTerms = {
            'PLN': [
                {'End Date Tenor': '23m', 'Index Tenor 1': '1m'},
                {'End Date Tenor': '21m', 'Index Tenor 1': '3m'},
                {'End Date Tenor': '18m', 'Index Tenor 1': '6m'}]
        }
        fraInvalidMaxTerms = {
            'PLN': [
                {'End Date Tenor': '24m', 'Index Tenor 1': '1m'},
                {'End Date Tenor': '22m', 'Index Tenor 1': '3m'},
                {'End Date Tenor': '19m', 'Index Tenor 1': '6m'}]
        }

        for termList,attrList in maxTerms:
            self.setAndTestTerms(termList, +1,
                                 extraParams=attrList)

        ## FRA cannot be tested in this case with setAndTestTerms :(
        fra = FRA(('PLN',))
        products = [
            ## check valid and invalid holiday centres
            (fra, fraMaxTerms, self.assertTrue),
            (fra, fraInvalidMaxTerms, self.assertFalse),
        ]
        for product, centres, assertType in products:
            self.setAndTestEntity(product, '', centres, assertType)

    def testOISDates(self):
        """Test term date rules.
        Rules tested:
            rule: OIS Start Date, OIS End Date
        """

        oisMinTerms = { OIS: { 'PLN': 1 } }
        oisMaxTerms = { OIS: { 'PLN': 371 } }
        for termList,delta in [(oisMinTerms, -1),
                               (oisMaxTerms, +1)]:
            self.setAndTestTerms(oisMaxTerms, +1)

    def testHolidayCentres(self):
        """Test Index, Payment and Fixing Holiday Centres"""

        irs = IRS(('PLN',))
        ## test split holiday centres
        self.attrTest(irs, 'Split Holiday Centres', True,
                      self.assertFalse)


if __name__ == "__main__":
    PyscalTestProgram()

