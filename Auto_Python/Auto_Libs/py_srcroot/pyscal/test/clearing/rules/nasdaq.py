
from pyscal.test.clearing.product import *
from pyscal.test.clearing.check import *
import copy

## class to evaluate arbitrary mark pascal code
class CheckRules(SetAndCheckEntity):

    rulebase = 'Clearing House NASDAQ'
    chbic = 'NASDAQCH'
    clearingHouseData.update({
        'Intended Clearing House': chbic,
        'Client Clearing Deal': True,
        'Auto Send For Clearing': True
    })

    def testValidProduct(self):
        """Perform the actions to test the specific product"""
        valid = {
            IRS: [('DKK', '1y'), ('EUR', '1y'), ('NOK', '1y'), ('SEK', '1y')],
            OIS: [('DKK', '1y'), ('EUR', '1y'), ('SEK', '1y')],
            FRA: [('DKK', '1y', '2y','spot'), ('EUR', '1y', '2y','spot'), ('NOK', '1y', '2y','spot'), ('SEK', '1y', '2y','spot')]
        }

        extradata = {
            IRS: {},
            OIS: {"Fixing Days Offset": -1},
            FRA: {"Index Tenor 1":"3m"},
        }

        for key in valid:
            self.checkProduct(key, valid[key], self.assertTrue,
                              extraParams=extradata[key])

    def testInvalidProduct(self):
        """Try to submit an invalid product or template"""
        invalid = {
            CCBS: [('EUR', 'USD', '1y'), ('GBP','CAD','1y')],
            BasisSwap: [('USD', '1y')],
            CDSIndex: [('CDX.NA.IG.13','13','1','21 Sep 2009','1','20 Dec 2019','USD','CDX'),
                       ('iTraxx Europe Crossover Series 10 Version 1','10','1','12 Aug 2009','5.40','20 Dec 2018','EUR','ITRAXX-European')],
            CDSMatrix: [('VODAFONE GROUP PUBLIC LIMITED COMPANY','England and Wales','Europe','EUR','Standard European Corporate','5y','ISIN','XS0169888558'),
                        ('IBM CAPITAL INC.','Delaware (US)','North America','USD','Standard North American Corporate','5y','ISIN','XS0169888558')],
            EIO: [('S&P500INDEX','.SPX','WCB','AmericasMaster','European'),
                  ('FTSE 100 IDX','.FTSE','LSE','European Master','European')],
            ESO: [('IBM ORD', 'IBM.DE','GER','US4592001014','European Master','American')]
        }

        extradata = {
            IRS: {},
            OIS: {"Fixing Days Offset": -1},
            FRA:{},
            CCBS:{},
            BasisSwap:{},
            CDSIndex:{},
            CDSMatrix:{},
            EIO:{},
            ESO:{}
        }

        for key in invalid:
            self.checkProduct(key, invalid[key], self.assertFalse,
                              extraParams=extradata[key])

    def testInvalidTemplateSelection(self):
        invalid = {
            ## add all currencies here to make sure tests are
            ## updated with the clearing rules
            IRS: [('AUD', '1y'), ('CAD', '1y'), ('JPY', '1y'), ('USD', '1y')],
            OIS: [('NOK', '1y')],
            FRA: [('AUD', '1y', '2y','spot'), ('CAD', '1y', '2y','spot')]
        }
        for key in invalid:
            self.checkProduct(key, invalid[key], self.assertFalse)

    def testHolidayCentres(self):
        """Test Fixing, Roll and Payment holiday centres"""

        holidayCentres = {
            'DKK': [
                {'Fixing Holiday Centres': 'DKCO', 'Payment Holiday Centres': 'DKCO', 'Roll Holiday Centres': 'DKCO'},
                {'Fixing Holiday Centres': 'DKCO', 'Payment Holiday Centres': 'DKCO;GBLO', 'Roll Holiday Centres': 'DKCO'},
                {'Fixing Holiday Centres': 'DKCO', 'Payment Holiday Centres': 'DKCO', 'Roll Holiday Centres': 'DKCO;GBLO'},
                {'Fixing Holiday Centres': 'DKCO', 'Payment Holiday Centres': 'DKCO;USNY', 'Roll Holiday Centres': 'DKCO;GBLO'},
            ],
            'EUR': [
                {'Fixing Holiday Centres': 'EUTA', 'Payment Holiday Centres': 'EUTA', 'Roll Holiday Centres': 'EUTA'},
                {'Fixing Holiday Centres': 'EUTA', 'Payment Holiday Centres': 'EUTA;GBLO', 'Roll Holiday Centres': 'EUTA'},
                {'Fixing Holiday Centres': 'EUTA', 'Payment Holiday Centres': 'EUTA', 'Roll Holiday Centres': 'EUTA;GBLO'},
                {'Fixing Holiday Centres': 'EUTA', 'Payment Holiday Centres': 'EUTA;USNY', 'Roll Holiday Centres': 'EUTA;GBLO'},
            ],
            'NOK': [
                {'Fixing Holiday Centres': 'NOOS', 'Payment Holiday Centres': 'NOOS', 'Roll Holiday Centres': 'NOOS'},
                {'Fixing Holiday Centres': 'NOOS', 'Payment Holiday Centres': 'NOOS;GBLO', 'Roll Holiday Centres': 'NOOS'},
                {'Fixing Holiday Centres': 'NOOS', 'Payment Holiday Centres': 'NOOS', 'Roll Holiday Centres': 'NOOS;GBLO'},
                {'Fixing Holiday Centres': 'NOOS', 'Payment Holiday Centres': 'NOOS;USNY', 'Roll Holiday Centres': 'NOOS;GBLO'},
            ],
            'SEK': [
                {'Fixing Holiday Centres': 'SEST', 'Payment Holiday Centres': 'SEST', 'Roll Holiday Centres': 'SEST'},
                {'Fixing Holiday Centres': 'SEST', 'Payment Holiday Centres': 'SEST;GBLO', 'Roll Holiday Centres': 'SEST'},
                {'Fixing Holiday Centres': 'SEST', 'Payment Holiday Centres': 'SEST', 'Roll Holiday Centres': 'SEST;GBLO'},
                {'Fixing Holiday Centres': 'SEST', 'Payment Holiday Centres': 'SEST;USNY', 'Roll Holiday Centres': 'SEST;GBLO'},
            ]
        }
        invalidHolidayCentres = {
            'DKK': [
                {'Fixing Holiday Centres': 'USNY;GBLO', 'Payment Holiday Centres': 'DKCO', 'Roll Holiday Centres': 'DKCO'},
                {'Fixing Holiday Centres': 'DKCO', 'Payment Holiday Centres': 'GBLO', 'Roll Holiday Centres': 'DKCO'},
                {'Fixing Holiday Centres': 'DKCO', 'Payment Holiday Centres': 'DKCO', 'Roll Holiday Centres': 'GBLO'},
                {'Fixing Holiday Centres': 'DKCO', 'Payment Holiday Centres': 'USNY', 'Roll Holiday Centres': 'GBLO'},
            ],
            'EUR': [
                {'Fixing Holiday Centres': 'USNY;GBLO', 'Payment Holiday Centres': 'EUTA', 'Roll Holiday Centres': 'EUTA'},
                {'Fixing Holiday Centres': 'EUTA', 'Payment Holiday Centres': 'GBLO', 'Roll Holiday Centres': 'EUTA'},
                {'Fixing Holiday Centres': 'EUTA', 'Payment Holiday Centres': 'EUTA', 'Roll Holiday Centres': 'GBLO'},
                {'Fixing Holiday Centres': 'EUTA', 'Payment Holiday Centres': 'USNY', 'Roll Holiday Centres': 'GBLO'},
                {'Fixing Holiday Centres': 'EUTA', 'Payment Holiday Centres': 'GRAT', 'Roll Holiday Centres': 'GRAT'},
                {'Fixing Holiday Centres': 'GRAT', 'Payment Holiday Centres': 'EUTA', 'Roll Holiday Centres': 'EUTA'},
            ],
            'NOK': [
                {'Fixing Holiday Centres': 'NOOS;GBLO', 'Payment Holiday Centres': 'USNY', 'Roll Holiday Centres': 'NOOS'},
                {'Fixing Holiday Centres': 'NOOS', 'Payment Holiday Centres': 'GBLO', 'Roll Holiday Centres': 'NOOS'},
                {'Fixing Holiday Centres': 'NOOS', 'Payment Holiday Centres': 'NOOS', 'Roll Holiday Centres': 'GBLO'},
                {'Fixing Holiday Centres': 'NOOS', 'Payment Holiday Centres': 'USNY', 'Roll Holiday Centres': 'GBLO'},
            ],
            'SEK': [
                {'Fixing Holiday Centres': 'USNY;GBLO', 'Payment Holiday Centres': 'SEST', 'Roll Holiday Centres': 'SEST'},
                {'Fixing Holiday Centres': 'GBLO', 'Payment Holiday Centres': 'SEST;USNY', 'Roll Holiday Centres': 'SEST;GBLO'},
                {'Fixing Holiday Centres': 'SEST', 'Payment Holiday Centres': 'SEST;USNY', 'Roll Holiday Centres': 'GBLO'},
                {'Fixing Holiday Centres': 'SEST', 'Payment Holiday Centres': 'USNY', 'Roll Holiday Centres': 'SEST;GBLO'},
            ]
        }

        irs = IRS()
        ois = OIS()
        ## remove NOK from OIS tests
        oisCurrencies = ['DKK', 'EUR', 'SEK']
        ## add 'oisCurrencies' to centres to test
        oisHolidayCentres = copy.deepcopy(
                slicedict(holidayCentres, oisCurrencies)
        )
        oisInvalidHolidayCentres = copy.deepcopy(
                slicedict(invalidHolidayCentres, oisCurrencies)
        )
        self.setAndTestEntity(irs, '', holidayCentres, self.assertTrue)
        self.setAndTestEntity(irs, '', invalidHolidayCentres, self.assertFalse)
        self.setAndTestEntity(ois, '', oisHolidayCentres,
                              self.assertTrue,
                              extraParams={'Fixing Days Offset': -1})
        self.setAndTestEntity(ois, '', oisInvalidHolidayCentres,
                              self.assertFalse,
                              extraParams={'Fixing Days Offset': -1})

        ## reset irs and test split holiday centres
        irs.setTemplateSelection(('EUR',))
        self.attrTest(irs, 'Split Holiday Centres', True, self.assertTrue)

        ## munge the holiday centres data for the fixed leg
        for centreList in [holidayCentres,
                           invalidHolidayCentres]:
            for currency in centreList:
                for item in centreList[currency]:
                    for centre in item:
                        ## fixing centres aren't split
                        if 'Payment' in centre or 'Roll' in centre:
                            item['Fixed '+centre] = item.pop(centre)

        ## run same tests again
        self.setAndTestEntity(irs, '', holidayCentres, self.assertTrue)
        ## all centres are valid, so can't test this unless that changes
        #self.setAndTestEntity(irs, '', invalidHolidayCentres, self.assertFalse)

    def testFRAHolidayCentres(self):
        """Test Fixing and Payment holiday centres"""

        holidayCentres = {
            'DKK': [
                {'Fixing Holiday Centres': 'DKCO', 'Payment Holiday Centres': 'DKCO'},
                {'Fixing Holiday Centres': 'DKCO', 'Payment Holiday Centres': 'DKCO;GBLO'},
                {'Fixing Holiday Centres': 'DKCO', 'Payment Holiday Centres': 'DKCO;USNY'},
            ],
            'EUR': [
                {'Fixing Holiday Centres': 'EUTA', 'Payment Holiday Centres': 'EUTA'},
                {'Fixing Holiday Centres': 'EUTA', 'Payment Holiday Centres': 'EUTA;GBLO'},
                {'Fixing Holiday Centres': 'EUTA', 'Payment Holiday Centres': 'EUTA;USNY'},
            ],
            'NOK': [
                {'Fixing Holiday Centres': 'NOOS', 'Payment Holiday Centres': 'NOOS'},
                {'Fixing Holiday Centres': 'NOOS', 'Payment Holiday Centres': 'NOOS;GBLO'},
                {'Fixing Holiday Centres': 'NOOS', 'Payment Holiday Centres': 'NOOS;USNY'},
            ],
            'SEK': [
                {'Fixing Holiday Centres': 'SEST', 'Payment Holiday Centres': 'SEST'},
                {'Fixing Holiday Centres': 'SEST', 'Payment Holiday Centres': 'SEST;GBLO'},
                {'Fixing Holiday Centres': 'SEST', 'Payment Holiday Centres': 'SEST;USNY'},
            ]
        }
        invalidHolidayCentres = {
            'DKK': [
                {'Fixing Holiday Centres': 'DKCO', 'Payment Holiday Centres': 'GBLO'},
                {'Fixing Holiday Centres': 'DKCO', 'Payment Holiday Centres': 'USNY'},
            ],
            'EUR': [
                {'Fixing Holiday Centres': 'EUTA', 'Payment Holiday Centres': 'GBLO'},
                {'Fixing Holiday Centres': 'EUTA', 'Payment Holiday Centres': 'USNY'},
                {'Fixing Holiday Centres': 'EUTA', 'Payment Holiday Centres': 'GRAT'},
                {'Fixing Holiday Centres': 'GRAT', 'Payment Holiday Centres': 'EUTA'},
            ],
            'NOK': [
                {'Fixing Holiday Centres': 'NOOS;GBLO', 'Payment Holiday Centres': 'USNY'},
                {'Fixing Holiday Centres': 'NOOS', 'Payment Holiday Centres': 'GBLO'},
                {'Fixing Holiday Centres': 'NOOS', 'Payment Holiday Centres': 'USNY'},
            ],
             'SEK': [
                {'Fixing Holiday Centres': 'GBLO', 'Payment Holiday Centres': 'SEST;USNY'},
                {'Fixing Holiday Centres': 'SEST', 'Payment Holiday Centres': 'USNY'},
            ]
        }
        fra = FRA()
        tenor = {"Index Tenor 1":"3m"}

        self.setAndTestEntity(fra, '', holidayCentres, self.assertTrue,
                             extraParams=tenor)
        self.setAndTestEntity(fra, '', invalidHolidayCentres, self.assertFalse,
                             extraParams=tenor)

    def testFRAIndexTenor(self):
        validIndexTenor = {
            'DKK': ['3m','6m'],
            'EUR': ['3m','6m'],
            'NOK': ['3m','6m'],
            'SEK': ['1m','3m']
        }
        invalidIndexTenor = {
            'DKK': ['2m','12m'],
            'EUR': ['2m','12m'],
            'NOK': ['2m','12m'],
            'SEK': ['4m','12m']
        }
        fra = FRA()
        self.setAndTestEntity(fra, 'Index Tenor 1', validIndexTenor, self.assertTrue)
        self.setAndTestEntity(fra, 'Index Tenor 1', invalidIndexTenor, self.assertFalse)

    def testFixingDaysOffset(self):
        validFixingDaysOffset = {
            'DKK': [-1],
            'EUR': [-0],
            'NOK': [-1],
            'SEK': [-1]
        }
        invalidFixingDaysOffset = {
            'DKK': [-2, -3],
            'EUR': [-2, -3],
            'NOK': [-2, -3],
            'SEK': [-2, -3]
        }
        irs = IRS()
        ois = OIS()
        ## remove NOK from OIS tests
        oisCurrencies = ['DKK', 'EUR', 'SEK']
        ## add 'oisCurrencies' to centres to test
        oisValidFixingDaysOffset = copy.deepcopy(
                slicedict(validFixingDaysOffset, oisCurrencies)
        )
        oisInvalidFixingDaysOffset = copy.deepcopy(
                slicedict(invalidFixingDaysOffset, oisCurrencies)
        )
        #self.setAndTestEntity(irs, 'Fixing Days Offset', validFixingDaysOffset, self.assertTrue)
        #self.setAndTestEntity(irs, 'Fixing Days Offset', invalidFixingDaysOffset, self.assertFalse)
        self.setAndTestEntity(ois, 'Fixing Days Offset', oisValidFixingDaysOffset, self.assertTrue)
        self.setAndTestEntity(ois, 'Fixing Days Offset', oisInvalidFixingDaysOffset, self.assertFalse)

    def testFloatRollFreq(self):
        """Test Float Roll Frequency valid and invalid values"""

        validFreqs = {
            'DKK': ['3m','6m'],
            'EUR': ['3m','6m'],
            'NOK': ['3m','6m'],
            'SEK': ['1m','3m']
        }
        invalidFreqs = {
            'DKK': ['1m','1y'],
            'SEK': ['6m','1y']
        }
        irs = IRS()
        self.setAndTestEntity(irs, 'Float Roll Freq', validFreqs, self.assertTrue)
        self.setAndTestEntity(irs, 'Float Roll Freq', invalidFreqs, self.assertFalse)

    def testDayCountFraction(self):
        """Check rules for fixed/float day basis. Only tests Fixed Day Basis!"""

        dcfs = {
            'DKK': ['30/360', '30E/360', 'ACT/360', 'ACT/ACT.ISDA', 'ACT/ACT.ISMA', 'ACT/ACT.AFB'],
            'EUR': ['30/360', '30E/360', 'ACT/360', 'ACT/ACT.ISDA', 'ACT/ACT.ISMA', 'ACT/ACT.AFB'],
            'NOK': ['30/360', '30E/360', 'ACT/360', 'ACT/ACT.ISDA', 'ACT/ACT.ISMA', 'ACT/ACT.AFB'],
            'SEK': ['30/360', '30E/360']
        }
        invalidDcfs = {
            'DKK': ['ACT/365.FIXED', 'ACT/ACT.ICMA'],
            'EUR': ['ACT/365.FIXED', 'ACT/ACT.ICMA'],
            'NOK': ['ACT/365.FIXED', 'ACT/ACT.ICMA'],
            'SEK': ['ACT/365.FIXED', 'ACT/ACT.ICMA', 'ACT/ACT.ISDA', 'ACT/ACT.ISMA', 'ACT/ACT.AFB']
        }
        irs = IRS()
        freq = {'Float Roll Freq': '3m'}
        self.setAndTestEntity(irs, 'Fixed Day Basis', dcfs, self.assertTrue,
                             extraParams=freq)
        self.setAndTestEntity(irs, 'Fixed Day Basis', invalidDcfs, self.assertFalse,
                             extraParams=freq)

    def testFloatingRateIndex(self):
        """Check valid indices"""

        validIndexes = {
            'DKK': ['DKK-CIBOR-DKNA13','DKK-CIBOR2-DKNA13'],
            'EUR': ['EUR-EURIBOR-Reuters'],
            'NOK': ['NOK-NIBOR-NIBR'],
            'SEK': ['SEK-STIBOR-SIDE']
        }
        invalidIndexes = {
            'AUD': ['AUD-BBR-BBSW'],
            'AUD': ['AUD-LIBOR-BBA'],
            'CAD': ['CAD-BA-CDOR'],
            'CAD': ['CAD-LIBOR-BBA'],
            'CHF': ['CHF-LIBOR-BBA'],
            'CHF': ['CHF-TOIS-OIS-COMPOUND'],
            'CZK': ['CZK-PRIBOR-PRBO'],
            'EUR': ['EUR-LIBOR-BBA'],
            'GBP': ['GBP-LIBOR-BBA'],
            'GBP': ['GBP-WMBA-SONIA-COMPOUND'],
            'HKD': ['HKD-HIBOR-HIBOR='],
            'HKD': ['HKD-HIBOR-HKAB'],
            'HKD': ['HKD-HIBOR-ISDC'],
            'HUF': ['HUF-BUBOR-Reuters'],
            'JPY': ['JPY-LIBOR-BBA'],
            'NZD': ['NZD-BBR-FRA'],
            'NZD': ['NZD-BBR-Telerate'],
            'SGD': ['SGD-SOR-Reuters'],
            'USD': ['USD-Feder'],
            'USD': ['USD-LIBOR-BBA'],
            'PLN': ['PLN-WIBOR-WIBO'],
            'PLZ': ['PLZ-WIBOR-WIBO'],
            'ZAR': ['ZAR-JIBAR-SAFEX'],
        }
        irs = IRS()
        self.setAndTestEntity(irs, 'Floating Rate Index', validIndexes, self.assertTrue)
        self.setAndTestEntity(irs, 'Floating Rate Index', invalidIndexes, self.assertFalse)

    def testTermDates(self):
        """Test term date rules.
        Rules tested:
            rule: Maximum Residual Term
            rule: Minimum Term
            rule: Payment Lag
        """
        ## lags
        shortPaymentLag = {
            IRS: {0: ['SEK']}
        }
        ## terms
        shortMinTerms = {
            IRS: {365: ['SEK']},
        }
        shortMaxResidTerms = {
            IRS: {10970: ['DKK','EUR','NOK','SEK']}
        }

        ## invert inner map so currency is key with current key as its value
        minTerms = invertMapList(shortMinTerms)
        maxResidTerms = invertMapList(shortMaxResidTerms)
        paymentLag = invertMapList(shortPaymentLag)

        ## test min, max, residual term dates
        for termList,delta in [(minTerms,-1),
                               (maxResidTerms, 1)]:
            self.setAndTestTerms(termList, delta)

        ## test payment lag
        for productType in paymentLag:
            product = productType()
            for currency,value in paymentLag[productType].iteritems():
                ## reset the entity
                product.setTemplateSelection((currency,))
                self.attrTest(product, 'Payment Lag', value, self.assertTrue)
                self.attrTest(product, 'Payment Lag', value+1, self.assertFalse)

    def testTenorDeprecations(self):
        """Test Deprications of Tenors for EURIBOR after 1st November"""

        irs = IRS(('EUR','1y'))
        fra = FRA(('EUR','1y'))

        datecases = [(datetime.datetime.strptime('12/08/2013', '%d/%m/%Y')),
                     (addBusinessDays(today(), 30, pretty=False))]
        ent = pyscal.Entity('FRA', fw.factories)
        irsResetAttrs = [('Has Any Stub', True),
                      ('Interp Index Tenor 1 2', '1m'),
                      ('Interp Index Tenor 2 2', '1m'),
                      ('Floating Rate Index', 'EUR-EURIBOR-Reuters')]
        fraResetAttrs = [('Index Tenor 1', '1m'),
                      ('Index Tenor 2', '2m'),
                      ('Floating Rate Index', 'EUR-EURIBOR-Reuters')]
        globalCutoff = ent.evaluate('ServerFunction("GetGlobalAttribute", true, "EURIBORReutersDeprecationDate")')

        for createDate in datecases:
            endDate = addBusinessDays(createDate, 280, pretty=False)

            extraAttrs = [
                ('Trade Date', createDate),
                ('Start Date', createDate),
                ('End Date', endDate),
                ('Linear Interpolation', True),
            ]
            if createDate < datetime.datetime.strptime(globalCutoff, '%d/%m/%Y'):
                cases = [(irs,'Interp Index Tenor 1', '3w', self.assertTrue),
                     (irs,'Interp Index Tenor 1', '2w', self.assertTrue),
                     (irs,'Interp Index Tenor 2', '7m', self.assertTrue),
                     (fra,'Index Tenor 1', '3m', self.assertTrue),
                     (fra,'Index Tenor 2', '6m', self.assertTrue)
                     ]
            elif createDate >= datetime.datetime.strptime(globalCutoff, '%d/%m/%Y'):
                cases = [(irs,'Interp Index Tenor 1', '3w', self.assertFalse),
                     (irs,'Interp Index Tenor 2', '7m', self.assertFalse),
                     (fra,'Index Tenor 1', '3w', self.assertFalse),
                     (fra,'Index Tenor 1', '5m', self.assertFalse)
                     ]


            #for product in [irs,fra]:
            for product,attr,value,assertType in cases:
                #product.setAttributes(setAttrs)
                if product == irs.productType:
                    product.setAttributes(irsResetAttrs)
                if product == fra.productType:
                    product.setAttributes(fraResetAttrs)
                self.attrTest(product, attr, value, assertType,
                              extraParams=extraAttrs,
                              reverse=True)


    def _testPaymentFreq(self):
        """Test payment frequencies
         rule: Fixed Payment Frequency
         etc
        """

if __name__ == "__main__":
    PyscalTestProgram()

