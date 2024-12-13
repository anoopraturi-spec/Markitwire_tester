
## This test file includes a number of holiday centre hacks because
## for some reason the correct holiday centres are not automatically
## selected :/

from pyscal.test.clearing.product import *
from pyscal.test.clearing.check import *
import copy
from collections import namedtuple

# This is an ongoing experiment on a different testing interface.
# In progress...
class HKExSetAndCheckEntity(SetAndCheckEntity):
    def addHKExDefaultArgs(self, args=None, product=None, currency=None, toList=True):
        extras = args or []

        default_args = []
        f = '1w' if currency == 'XXX' else '3m'
        default_args += [('Float Payment Freq', f),
                         ('Float Roll Freq', f),
                         ('Month End Rolls', True)
                        ]
        if product == BasisSwap:
            default_args  += [('Float Payment Freq 2', f),
                              ('Float Roll Freq 2', f),
                              ('Float Reset Freq', f),
                              ('Float Reset Freq 2', f)]

        if toList:
            try:
                args = zip(args, args.values())
            except AttributeError as e:
                pass

            return args +  default_args

        else:
            try:
                for k,v in default_args:
                    extras[k] = v
            except TypeError:
                extras = default_args + extras

        return extras

    #-------------------------------------------------------------------------------------
    # HKEx will definately support IRS and Basis swaps for the bellow currencies.
    #
    def ValidProductCombi(self, NonDeliverable):
        if NonDeliverable:
            return [(IRS, [("CNY",)])  ]
        else:
            return [
                (IRS, [("EUR",), ("HKD",), ("USD",), ("CNY",)]),
                (BasisSwap, [("EUR",), ("USD",)]),
            ]

    def hkexCheckProduct(self, product, assertType, attributes):
        product.setAttributes(attributes)
        product.setAttributes([('Month End Rolls', True) ])
        result, message = product.checkClearingRules(self.rulebase)
        self.doAssert(product, result, message, assertType)

    #-------------------------------------------------------------------------------------
    def getTests(self):
        products = {}

        def getProduct(productType, templateSelectionParams):
            key = str(productType) + str(templateSelectionParams)
            if key not in products:
                product = productType()
                product.setTemplateSelection(templateSelectionParams)
                products[key] = product
            return products[key]

        def _testGood(attributes, product_restriction = None, currency_restriction = None, NonDeliverable=False):
            for productType, templateSelectionParams in self.ValidProductCombi(NonDeliverable):
                if currency_restriction:
                    templateSelectionParams = filter(lambda x: currency_restriction in x, templateSelectionParams)
                if not product_restriction or productType == product_restriction:
                    for templateSelection in templateSelectionParams:
                        self.hkexCheckProduct(getProduct(productType, templateSelection), self.assertTrue, attributes)

        def _testBad(attributes, product_restriction = None, currency_restriction = None, NonDeliverable=False):
            for productType, templateSelectionParams in self.ValidProductCombi(NonDeliverable):
                if currency_restriction:
                    templateSelectionParams = filter(lambda x: currency_restriction in x, templateSelectionParams)
                if not product_restriction or productType == product_restriction:
                    for templateSelection in templateSelectionParams:
                        self.hkexCheckProduct(getProduct(productType, templateSelection), self.assertFalse, attributes)

        return  _testGood, _testBad


## class to evaluate arbitrary mark pascal code
class CheckRules(HKExSetAndCheckEntity):

    rulebase = 'Clearing House HKEX'
    chbic = 'HKEX'
    clearingHouseData.update({
        'Intended Clearing House': chbic,
        'Client Clearing Deal': True,
        'Auto Send For Clearing': True
    })
    defaults.update({
        'CNY':{'Payment Holiday Centres':'CNBE; USNY', 'Roll Holiday Centres':'CNBE; USNY', 'Fixing Holiday Centres':'CNBE',
               'Payment Holiday Centres 2':'CNBE; USNY', 'Roll Holiday Centres 2':'CNBE; USNY', 'Fixing Holiday Centres 2':'CNBE',
               'Compounding Method 2': 'N', 'Non Deliverable': True},
        'EUR':{'Payment Holiday Centres':'EUTA', 'Roll Holiday Centres':'EUTA', 'Fixing Holiday Centres':'EUTA',
               'Payment Holiday Centres 2':'EUTA', 'Roll Holiday Centres 2':'EUTA', 'Fixing Holiday Centres 2':'EUTA',
               'Compounding Method 2': 'N'},
        'HKD':{'Payment Holiday Centres':'HFalsiKHK', 'Roll Holiday Centres':'HKHK', 'Fixing Holiday Centres':'HKHK',
               'Payment Holiday Centres 2':'HKHK', 'Roll Holiday Centres 2':'HKHK', 'Fixing Holiday Centres 2':'HKHK',
               'Compounding Method 2': 'N'},
        'USD':{'Payment Holiday Centres':'USNY', 'Roll Holiday Centres':'USNY', 'Fixing Holiday Centres':'GBLO',
               'Payment Holiday Centres 2':'USNY', 'Roll Holiday Centres 2':'USNY', 'Fixing Holiday Centres 2':'GBLO',
               'Compounding Method 2': 'N'},
    })

    def testValidProduct(self):
        """Perform the actions to test the specific product"""
        valid = {
            IRS        :  ["EUR", "HKD", "USD"],
            BasisSwap  :  ["EUR", "USD"]
        }
        _testGood,_testBad = self.getTests()
        for currency in valid[IRS]:
            defaults = self.addHKExDefaultArgs(product=IRS, toList=False)
            _testGood(defaults, product_restriction = IRS, currency_restriction=currency)
        for currency in valid[BasisSwap]:
            defaults = self.addHKExDefaultArgs(product=BasisSwap, toList=False)
            _testGood(defaults, product_restriction = BasisSwap, currency_restriction= currency)

    def testInvalidProduct(self):
        """Try to submit an invalid product or template"""
        invalid = {
            CCBS: [('EUR', 'USD', '1y')],
            FRA: [("CHF",), ("CZK",), ("DKK",), ("EUR",)],
            CDSIndex: [('CDX.NA.IG.13','13','1','21 Sep 2009','1','20 Dec 2019','USD','CDX'),
                       ('iTraxx Europe Crossover Series 10 Version 1','10','1','12 Aug 2009','5.40','20 Dec 2018','EUR','ITRAXX-European')],
            CDSMatrix: [('VODAFONE GROUP PUBLIC LIMITED COMPANY','England and Wales','Europe','EUR','Standard European Corporate','5y','ISIN','XS0169888558'),
                        ('VODAFONE GROUP PUBLIC LIMITED COMPANY','England and Wales','Europe','EUR','Standard European Corporate','5y','ISIN','XS0169888558')],
            EIO: [('S&P500INDEX','.SPX','WCB','AmericasMaster','European'),
                  ('FTSE 100 IDX','.FTSE','LSE','European Master','European')],
            ESO: [('IBM ORD', 'IBM.DE','GER','US4592001014','European Master','American')]
        }
        for key in invalid:
            self.checkProduct(key, invalid[key], self.assertFalse)

    def testInvalidTemplateSelection(self):
        invalid = {
            IRS: [('TWD',), ('KRW',)],
            BasisSwap: [("HKD",), ("TWD",), ("KRW",)],
        }
        for key in invalid:
            self.checkProduct(key, invalid[key], self.assertFalse)

    def testTermDates(self):
        """Test term date rules.
        Rules tested:
            rule: Minimum Residual Term
            rule: Maximum Residual Term
            rule: No Payment Lag
        """

        ## min resid term overlaps with min term, so dont these here
        shortMinResidTerms = {
            IRS: {4: ['EUR', 'HKD', 'USD']},
            BasisSwap: {4: ['EUR', 'USD']}
        }
        shortMaxResidTerms = {
            IRS: {3670: [ 'EUR', 'HKD', 'USD']},
            BasisSwap: {1830: ['EUR', 'USD']},
        }
        shortPaymentLags = {
            IRS: {0: ['EUR','HKD','USD']},
            BasisSwap: {0: ['EUR','USD']}
        }

        ## invert inner map so currency is key with current key as its value
        paymentLags = invertMapList(shortPaymentLags)

        holidayCalendar = g_factories.typeFactory.GetCalendarForCurrency('USD;GBP')
        tradeDate = pyscal.util.AddBusinessDays(holidayCalendar, today(), 0)

        ## test payment lag
        for listType, attrName in [(paymentLags,'Payment Lag')]:
            for productType in listType:
                product = productType()
                for currency,value in listType[productType].iteritems():
                    ## reset the entity
                    product.setTemplateSelection((currency,))
                    product['Month End Rolls'] =  True
                    self.attrTest(product, attrName, value, self.assertTrue)
                    self.attrTest(product, attrName, value+1, self.assertFalse)

    def testHolidayCentres(self):
        """Test Index, Payment and Fixing Holiday Centres"""

        holidayCentres = {
            'CNY': [
                {'Fixing Holiday Centres': 'CNBE', 'Payment Holiday Centres': 'CNBE;USNY', 'Roll Holiday Centres': 'CNBE;USNY'},
            ],
            'EUR': [
                {'Fixing Holiday Centres': 'EUTA', 'Payment Holiday Centres': 'EUTA', 'Roll Holiday Centres': 'EUTA'},
                [('Floating Rate Index', 'EUR-LIBOR-BBA'), ('Fixing Holiday Centres', 'EUTA;GBLO'), ('Payment Holiday Centres', 'EUTA;GBLO'), ('Roll Holiday Centres', 'EUTA;GBLO')],
            ],
            'HKD': [
                {'Fixing Holiday Centres': 'HKHK', 'Payment Holiday Centres': 'HKHK', 'Roll Holiday Centres': 'HKHK'},
            ],
            'USD': [
                {'Fixing Holiday Centres': 'GBLO', 'Payment Holiday Centres': 'USNY', 'Roll Holiday Centres': 'USNY'},
                {'Fixing Holiday Centres': 'GBLO', 'Payment Holiday Centres': 'USNY;EGCA', 'Roll Holiday Centres': 'USNY;EGCA'},
                {'Fixing Holiday Centres': 'GBLO', 'Payment Holiday Centres': 'USNY;AEDU', 'Roll Holiday Centres': 'USNY;AEDU'},
                {'Fixing Holiday Centres': 'GBLO', 'Payment Holiday Centres': 'USNY;IEDU', 'Roll Holiday Centres': 'USNY;IEDU'},
                {'Fixing Holiday Centres': 'GBLO', 'Payment Holiday Centres': 'USNY;VNHA', 'Roll Holiday Centres': 'USNY;VNHA'},
                {'Fixing Holiday Centres': 'GBLO', 'Payment Holiday Centres': 'USNY;PTLI', 'Roll Holiday Centres': 'USNY;PTLI'},
                {'Fixing Holiday Centres': 'GBLO', 'Payment Holiday Centres': 'USNY;INMU', 'Roll Holiday Centres': 'USNY;INMU'},
                {'Fixing Holiday Centres': 'GBLO', 'Payment Holiday Centres': 'USNY;ISRE', 'Roll Holiday Centres': 'USNY;ISRE'},
            ],
        }
        invalidHolidayCentres = {
            'CNY': [
                {'Fixing Holiday Centres': 'CNBE', 'Payment Holiday Centres': 'CNBE', 'Roll Holiday Centres': 'CNBE'},
                {'Fixing Holiday Centres': 'CNBE;USNY', 'Payment Holiday Centres': 'CNBE;USNY', 'Roll Holiday Centres': 'EUTA'},
                {'Fixing Holiday Centres': 'CNBE;USNY', 'Payment Holiday Centres': 'HKHK;GBLO', 'Roll Holiday Centres': 'CNBE;USNY;GBLO'},
                {'Fixing Holiday Centres': 'EUTA', 'Payment Holiday Centres': 'CNBE;USNY;USNY', 'Roll Holiday Centres': 'CNBE;USNY;USNY'},
                {'Fixing Holiday Centres': 'CNBE;USNY', 'Payment Holiday Centres': 'CNBE;USNY', 'Roll Holiday Centres': 'CNBE;USNY'},
                {'Fixing Holiday Centres': 'CNBE;USNY', 'Payment Holiday Centres': 'CNBE;USNY;GBLO', 'Roll Holiday Centres': 'CNBE;USNY;GBLO'},
                {'Fixing Holiday Centres': 'CNBE;USNY;GBLO', 'Payment Holiday Centres': 'CNBE;USNY;USNY', 'Roll Holiday Centres': 'CNBE;USNY;USNY'},
            ],
            'EUR': [
                {'Floating Rate Index': 'EUR-LIBOR-BBA', 'Fixing Holiday Centres': 'EUTA', 'Payment Holiday Centres': 'EUTA', 'Roll Holiday Centres': 'EUTA'},
                {'Fixing Holiday Centres': 'AUSY', 'Payment Holiday Centres': 'EUTA', 'Roll Holiday Centres': 'EUTA'},
                {'Fixing Holiday Centres': 'EUTA', 'Payment Holiday Centres': 'EUTA', 'Roll Holiday Centres': 'GBLO'},
                {'Fixing Holiday Centres': 'EUTA', 'Payment Holiday Centres': 'USNY', 'Roll Holiday Centres': 'EUTA'},
                {'Fixing Holiday Centres': 'EUTA', 'Payment Holiday Centres': 'GBLO', 'Roll Holiday Centres': 'EUTA;GBLO'},
                {'Fixing Holiday Centres': 'GBLO', 'Payment Holiday Centres': 'EUTA;DKCO', 'Roll Holiday Centres': 'EUTA;DKCO'},
            ],
            'HKD': [
                {'Fixing Holiday Centres': 'GBLO', 'Payment Holiday Centres': 'HKHK', 'Roll Holiday Centres': 'HKHK'},
                {'Fixing Holiday Centres': 'HKHK', 'Payment Holiday Centres': 'GBLO', 'Roll Holiday Centres': 'HKHK;GBLO'},
                {'Fixing Holiday Centres': 'GBLO', 'Payment Holiday Centres': 'HKHK;EUTA', 'Roll Holiday Centres': 'EUTA'},
                {'Fixing Holiday Centres': 'HKHK', 'Payment Holiday Centres': 'GBLO', 'Roll Holiday Centres': 'HKHK;GBLO'},
                {'Fixing Holiday Centres': 'HKHK;GBLO', 'Payment Holiday Centres': 'HKHK;EUTA', 'Roll Holiday Centres': 'EUTA'},
            ],
            'USD': [
                {'Fixing Holiday Centres': 'USNY', 'Payment Holiday Centres': 'USNY;NZAU;EUTA', 'Roll Holiday Centres': 'USNY;NZAU;GBLO'},
                {'Fixing Holiday Centres': 'GBLO;EUTA', 'Payment Holiday Centres': 'GBLO', 'Roll Holiday Centres': 'USNY;GBLO'},
                {'Fixing Holiday Centres': 'EUTA;USNY', 'Payment Holiday Centres': 'EUTA', 'Roll Holiday Centres': 'USNY'},
                {'Fixing Holiday Centres': 'USNY;GBLO', 'Payment Holiday Centres': 'EUTA', 'Roll Holiday Centres': 'USNY'},
                {'Fixing Holiday Centres': 'USNY;GBLO', 'Payment Holiday Centres': 'USNY;SGSI', 'Roll Holiday Centres': 'SGSI'},
            ],
        }
        invalidFixedHolidayCentres = {
            'CNY': [
                {'Fixing Holiday Centres': 'CNBE', 'Fixed Payment Holiday Centres': 'GBLO', 'Fixed Roll Holiday Centres': 'CNBE;USNY'},
                {'Fixing Holiday Centres': 'CNBE', 'Fixed Payment Holiday Centres': 'CNBE;BRBR', 'Fixed Roll Holiday Centres': 'CNBE;BRBR'},
            ],
            'EUR': [
                {'Fixing Holiday Centres': 'EUTA', 'Fixed Payment Holiday Centres': 'GBLO', 'Fixed Roll Holiday Centres': 'EUTA'},
                {'Fixing Holiday Centres': 'EUTA', 'Fixed Payment Holiday Centres': 'EUTA;BRBR', 'Fixed Roll Holiday Centres': 'EUTA;BRBR'},
            ],
            'HKD': [
                {'Fixing Holiday Centres': 'HKHK', 'Fixed Payment Holiday Centres': 'GBLO', 'Fixed Roll Holiday Centres': 'HKHK'},
                {'Fixing Holiday Centres': 'HKHK', 'Fixed Payment Holiday Centres': 'HKHK;BRBR', 'Fixed Roll Holiday Centres': 'HKHK;BRBR'},
            ],
            'USD': [
                {'Fixing Holiday Centres': 'GBLO', 'Fixed Payment Holiday Centres': 'GBLO', 'Fixed Roll Holiday Centres': 'USNY'},
                {'Fixing Holiday Centres': 'GBLO', 'Fixed Payment Holiday Centres': 'USNY;BRBR', 'Fixed Roll Holiday Centres': 'USNY;BRBR'},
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
        bs = BasisSwap()
        ## delete CNY and HKD
        bsHolidayCentres = copy.deepcopy(holidayCentres)
        bsInvalidHolidayCentres = copy.deepcopy(invalidHolidayCentres)
        for currency in ['CNY','HKD']:
            del bsHolidayCentres[currency], bsInvalidHolidayCentres[currency]

        products = [
            ## check valid and invalid holiday centres
            (irs, holidayCentres, self.assertTrue),
            (irs, invalidHolidayCentres, self.assertFalse),
            (bs, bsHolidayCentres, self.assertTrue),
            (bs, bsInvalidHolidayCentres, self.assertFalse),
            (irs, diffRollPaymentCentres, self.assertFalse)
        ]
        for product, centres, assertType in products:
            defaults = self.addHKExDefaultArgs(product=product, toList=False)
            self.setAndTestEntity(product, '', centres, assertType,
                                  extraParams=defaults)

        ## reset irs and test split holiday centres
        irs.setTemplateSelection(('USD',))
        self.attrTest(irs, 'Split Holiday Centres', True, self.assertTrue)

        ## munge the holiday centres data for the fixed leg
        for currency in holidayCentres:
            for item in holidayCentres[currency]:
                try:
                    for centre in item.keys():
                        ## fixing centres aren't split
                        if 'Payment' in centre or 'Roll' in centre:
                            item['Fixed '+centre] = item.pop(centre)
                except AttributeError:
                    ## TODO: deal with not using a dict
                    pass

        ## run same tests again
        self.setAndTestEntity(irs, '', holidayCentres,
                              self.assertTrue,
                              extraParams={'Split Holiday Centres':True})
        ## all centres are valid, so can't test this unless that changes
        self.setAndTestEntity(irs, '', invalidFixedHolidayCentres,
                              self.assertFalse,
                              extraParams={'Split Holiday Centres':True})

    def testDayCountFraction(self):
        """Check rules for standard and IMM rolls fixed/float day basis"""

        validDcfs = {
            'Fixed Day Basis': {
                'CNY': ['ACT/ACT.ISDA','ACT/365.FIXED','ACT/360','30/360','30E/360','30E/360.ISDA'],
                'EUR': ['ACT/ACT.ISDA','ACT/365.FIXED','ACT/360','30/360','30E/360','30E/360.ISDA'],
                'HKD': ['ACT/ACT.ISDA','ACT/365.FIXED','ACT/360','30/360','30E/360','30E/360.ISDA'],
                'USD': ['ACT/ACT.ISDA','ACT/365.FIXED','ACT/360','30/360','30E/360','30E/360.ISDA'],
            },
            'Float Day Basis': {
                'CNY': ['ACT/365.FIXED'],
                'HKD': ['ACT/365.FIXED'],
                'EUR': ['ACT/360'],
                'USD': ['ACT/360']
            }
        }
        invalidDcfs = {
            'Fixed Day Basis': {
                #'CNY': ['ACT/365.ISDA','ACT/ACT.ISMA','ACT/ACT.ICMA','ACT/ACT.AFB'],
                'EUR': ['ACT/365.ISDA','ACT/ACT.ISMA','ACT/ACT.ICMA','ACT/ACT.AFB'],
                'HKD': ['ACT/365.ISDA','ACT/ACT.ISMA','ACT/ACT.ICMA','ACT/ACT.AFB'],
                'USD': ['ACT/365.ISDA','ACT/ACT.ISMA','ACT/ACT.ICMA','ACT/ACT.AFB'],
            },
            'Float Day Basis': {
                #'CNY': ['ACT/ACT.ISDA','ACT/360','30/360','30E/360','30E/360.ISDA',
                #        'ACT/365.ISDA','ACT/ACT.ISMA','ACT/ACT.ICMA','ACT/ACT.AFB'],
                'HKD': ['ACT/ACT.ISDA','ACT/360','30/360','30E/360','30E/360.ISDA',
                        'ACT/365.ISDA','ACT/ACT.ISMA','ACT/ACT.ICMA','ACT/ACT.AFB'],
                'EUR': ['ACT/ACT.ISDA','ACT/365.FIXED','30/360','30E/360','30E/360.ISDA',
                        'ACT/365.ISDA','ACT/ACT.ISMA','ACT/ACT.ICMA','ACT/ACT.AFB'],
                'USD': ['ACT/ACT.ISDA','ACT/365.FIXED','30/360','30E/360','30E/360.ISDA',
                        'ACT/365.ISDA','ACT/ACT.ISMA','ACT/ACT.ICMA','ACT/ACT.AFB'],
            }
        }
        ## delete CNY and HKD
        def rmCurrencies(l, c, k):
            if l == 'CNY' or l == 'HKD':
                pass
        bsValidDcfs = copy.deepcopy(validDcfs)
        bsInvalidDcfs = copy.deepcopy(invalidDcfs)
        ll = [bsValidDcfs, bsInvalidDcfs]
        insert(ll, rmCurrencies)

        irs = IRS
        bs = BasisSwap
        ## TODO: oh jesus christ, please fix this... there has to be a better way!!
        ## This lot of loops digs into the data structures above, takes out the
        ## lists and applies them to 'Rolls Types', 'Contractual Definitions'
        ## and 'Fixed/Float Day Basis'.... hence the number of loop :(
        ## TODO: remove CNY, HKD and enable bs test
        #for p in [irs, bs]:
        for p in [irs]:
            defaults = self.addHKExDefaultArgs(product=p, toList=False)
            ## keep the type and instantiate the product
            pt,p = p, p()
            for dcfList,assertType in [(validDcfs,self.assertTrue),
                                       (invalidDcfs,self.assertFalse)]:
                ## dcfLsit = fixedDcfs | floatDcfs
                for legAttr in dcfList:
                    ## letAttr = Fixed/Float Day Basis
                    values = dcfList[legAttr]
                    self.setAndTestEntity(p, legAttr, values, assertType,
                                          extraParams=defaults)

    def testFloatingRateIndex(self):
        """Check valid indices"""

        SUCCESS = self.assertTrue
        FAIL = self.assertFalse

        ## In order to allow extraParams to be omitted in the tabular stuff
        ## below we need to have the function which
        ## creates the namedtuple, unfortunately.
        single_testcase = namedtuple('single_testcase',
                                     ['product', 'currency',
                                      'instrument', 'expectation',
                                      'extras'])
        def create_test(params):
            return single_testcase(params[0], params[1], params[2], params[3],
                                   None if len(params) == 4 else params[4])

        ## create the product once to save startup time
        irs,bs = IRS(),BasisSwap()
        cases = [create_test(t) for t in [
            (irs,   'CNY', 'CNY-CNREPOFIX=CFXS-Reuters',    SUCCESS),
            (irs,   'CNY', "CNY-SHIBOR-Reuters",            SUCCESS, {'Non Deliverable': False,
                                                                      'Payment Holiday Centres': 'CNBE;USNY',
                                                                      'Roll Holiday Centres': 'CNBE;USNY'}),
            (irs,   'EUR', 'EUR-LIBOR-BBA',                 SUCCESS, {'Fixing Holiday Centres': 'EUTA;GBLO',
                                                                      'Payment Holiday Centres': 'EUTA;GBLO',
                                                                      'Roll Holiday Centres': 'EUTA;GBLO'}),
            (irs,   'EUR', 'EUR-EURIBOR-Reuters',           SUCCESS),
            (irs,   'HKD', 'HKD-HIBOR-HIBOR=',              SUCCESS),
            (irs,   'HKD', 'HKD-HIBOR-HKAB',                SUCCESS),
            (irs,   'USD', 'USD-LIBOR-BBA',                 SUCCESS),
            (bs,    'EUR', 'EUR-LIBOR-BBA',                 SUCCESS, {'Fixing Holiday Centres': 'EUTA;GBLO',
                                                                      'Payment Holiday Centres': 'EUTA;GBLO',
                                                                      'Roll Holiday Centres': 'EUTA;GBLO',
                                                                      'Fixing Holiday Centres 2': 'EUTA;GBLO',
                                                                      'Payment Holiday Centres 2': 'EUTA;GBLO',
                                                                      'Roll Holiday Centres 2': 'EUTA;GBLO'}),
            (bs,    'EUR', 'EUR-EURIBOR-Reuters',           SUCCESS),
            (bs,    'USD', 'USD-LIBOR-BBA',                 SUCCESS),
            (irs,   'USD', 'USD-SIFMA Municipal Swap',      FAIL),
            (irs,   'USD', 'USD-TBILL-H.15',                FAIL),
            (irs,   'USD', 'USD-CP-H.15',                   FAIL),
            (irs,   'USD', 'USD-Federal Funds-H.15',        FAIL),
            (irs,   'USD', 'USD-Prime-H.15',                FAIL),
            (bs,    'USD', 'USD-SIFMA Municipal Swap',      FAIL),
            (bs,    'USD', 'USD-TBILL-H.15',                FAIL),
            (bs,    'USD', 'USD-CP-H.15',                   FAIL),
            (bs,    'USD', 'USD-Federal Funds-H.15',        FAIL),
            (bs,    'USD', 'USD-Prime-H.15',                FAIL),
            ]]

        for c in cases:
            leg = ' 2' if c.product.productType == BasisSwap else ''
            self.setAndTestEntity(c.product, "Floating Rate Index"+leg,
                                  {c.currency:[c.instrument]}, c.expectation,
                                  c.extras, reverse=True)

    def testCompounding(self):
        """Test the Compounding Method"""

        ## deliverable and non deliverabl currencies differ
        validCompound = {'USD':'N', 'CNY':'S'}
        invalidCompound = {'USD':['S','F','E'], 'CNY':['N','F','E']}

        ## test [non-]deliverable compounding method
        for currency in ['USD','CNY']:
            irs = IRS((currency,))
            bs = BasisSwap((currency,))
            for product in [irs, bs]:
                defaults = self.addHKExDefaultArgs(product=product,
                                                   toList=False)
                ## basis swap does not support CNY
                if product.productType != BasisSwap and currency != 'CNY':
                    ## test compounding method 2 for basis swap leg 1 is same for irs
                    attr = 'Compounding Method'
                    if product.productType == BasisSwap:
                        attr = 'Compounding Method 2'
                    self.attrTest(product, attr, validCompound[currency], self.assertTrue,
                                  extraParams=defaults)
                    for value in invalidCompound[currency]:
                        self.attrTest(product, attr, value, self.assertFalse,
                                      extraParams=defaults)

    def testMultiplier(self):
        """Run a few additional basis swap tests
            - Floating Rate Multiplier
            - weekly reset convention
            - rate cut-off days
        """

        ## Floating Rate Multiplier
        bs = BasisSwap()
        self.attrTest(bs, 'Floating Rate Multiplier', '', self.assertTrue,
                      extraParams={'Floating Rate Multiplier 2':''})
        self.attrTest(bs, 'Floating Rate Multiplier', 1, self.assertFalse,
                      extraParams={'Floating Rate Multiplier 2':1})
        ## weekly reset convention
        bs = BasisSwap()
        self.attrTest(bs, 'Float Weekly Roll Convention', '', self.assertTrue,
                      extraParams={'Float Weekly Roll Convention 2':''})
        #self.attrTest(bs, 'Float Weekly Roll Convention', 'MON', self.assertFalse,
        #              extraParams={'Float Weekly Roll Convention 2':'MON'})
        ## rate cut-off days
        bs = BasisSwap()
        self.attrTest(bs, 'Rate Cut-Off Days', 0, self.assertTrue,
                      extraParams={'Rate Cut-Off Days 2':0})
        self.attrTest(bs, 'Rate Cut-Off Days', 1, self.assertFalse,
                      extraParams={'Rate Cut-Off Days 2':1})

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
        bs = BasisSwap()
        ## test we can only have 2 addl payments for rates and credit
        ## test old trades
        holidayCalendar = g_factories.typeFactory.GetCalendarForCurrency('USD;GBP')

        startDate = pyscal.util.AddBusinessDays(holidayCalendar, today(), -5)
        date1 = pyscal.util.AddBusinessDays(holidayCalendar, startDate, 1) ## next business day = 1 for USD
        date2 = pyscal.util.AddBusinessDays(holidayCalendar, startDate, 5) ## good date (today)
        date3 = pyscal.util.AddBusinessDays(holidayCalendar, startDate, 10) ## good date
        date4 = pyscal.util.AddBusinessDays(holidayCalendar, startDate, 5000) ## bad date
        endDate = pyscal.util.AddBusinessDays(holidayCalendar, startDate, 50)
        cases = [
            ## 1 add'l payment
            ([3], [date1], self.assertTrue),
            ([1], [date3], self.assertTrue),
            ([4], [date2], self.assertTrue),
            ([6], [date4], self.assertFalse),
            ## 2 add'l payments
            ([4,5], [date1,date3], self.assertTrue),
            ([1,2], [date3,date1], self.assertTrue),
            ([1,4], [date1,date1], self.assertTrue),
            ([3,5], [date1,date4], self.assertFalse),
            ([3,5], [date3,date4], self.assertFalse),
            ([2,4], [date2,date4], self.assertFalse),
            ## 3 add'l payments
            ([1,4,5], [date1,date3,date3], self.assertTrue),
        ]
        for product in [irs, bs]:
            for nums, dates, assertType in cases:
                resetPayments(product)
                extraParams = []
                for payment,date in zip(nums,dates):
                    extraParams.append(('Additional Payment %d'%payment, True))
                    extraParams.append(("Add'l Payment %d Date"%payment, date))
                    extraParams.append(("Add'l Payment %d Convention"%payment, 'FOLL'))
                self.attrTest(product, 'Start Date', startDate,
                              assertType,
                              extraParams=extraParams)

            ## test additional payment holiday centres
            centres = 'USNY'
            invalidCentres = 'USNY;QADO'
            resetPayments(product)
            self.attrTest(product, 'Start Date', startDate, self.assertTrue,
                          extraParams=[('Additional Payment 5', True),
                                       ("Add'l Payment 5 Date", date1),
                                       ("Add'l Payment 5 Convention", 'FOLL'),
                                       ("Add'l Payment 5 Holidays", centres)])
            resetPayments(product)
            self.attrTest(product, 'Start Date', startDate, self.assertFalse,
                          extraParams=[('Additional Payment 1', True),
                                       ('Additional Payment 2', True),
                                       ("Add'l Payment 1 Date", date3),
                                       ("Add'l Payment 2 Date", date1),
                                       ("Add'l Payment 1 Convention", 'FOLL'),
                                       ("Add'l Payment 2 Convention", 'FOLL'),
                                       ("Add'l Payment 1 Holidays", centres),
                                       ("Add'l Payment 2 Holidays", invalidCentres)])

        ## payment currency must match trade currency
        tradeCurrency = ['USD']
        paymentCurrency = ['AUD','CAD','CHF','EUR','GBP','JPY']

        products = [
            (irs, tradeCurrency, self.assertTrue),
            (irs, paymentCurrency, self.assertFalse),
        ]
        ## check all additional payment currency match trade currency and type
        for i in range(5):
            addlCur = "Add'l Payment %s Currency" % str(i+1)
            addlPay = [('Start Date', startDate),
                       ('Additional Payment %s' % str(i+1), True),
                       ("Add'l Payment %s Convention" % str(i+1), 'FOLL'),
                       ("Add'l Payment %s Date" % str(i+1), date3)]
            for product,currencies,assertType in products:
                self.setAndTestEntity(product, addlCur, {'USD':currencies}, assertType,
                                     extraParams=addlPay)

    def testNotional(self):
        irs,bs = IRS(),BasisSwap()

        ## make large number a string so not converted to sci notation
        valid = [1,4000000000000,3.123456]
        invalid = [0, 3.1234567]

        for product in [irs, bs]:
            for val in valid:
                self.attrTest(irs, 'Notional', val, self.assertTrue)
            for val in invalid:
                self.attrTest(irs, 'Notional', 0, self.assertFalse)

    def testStubIndexTenor(self):
        irs = IRS()

        self.attrTest(irs, 'Interp Index Tenor 1', '3m', self.assertTrue,
                      extraParams={'Linear Interpolation': True,
                         'Interp Index Tenor 2': '6m',
                         'Designated Maturity': '3m'})
        self.attrTest(irs, 'Interp Index Tenor 1', '6m', self.assertFalse,
                      extraParams={'Linear Interpolation': True,
                         'Interp Index Tenor 2': '3m',
                         'Designated Maturity': '6m'})

    def testStubs(self):
        """Test stubs"""

        irs = IRS()
        self.attrTest(irs, 'Front Back Stub', True, self.assertFalse)

    #----------------------------------------------------------------------------------------------------
    # Amortisation is not supported
    def testAmortising(self):
        _testGood,_testBad = self.getTests()
        attrs = {   'Amortising'                            :           'True'}
        attrs = self.addHKExDefaultArgs(args=attrs)
        _testBad(attrs, product_restriction = BasisSwap)
        _testBad(attrs, product_restriction = IRS)
        attrs = {   'Amortising'                            :           'False'}
        attrs = self.addHKExDefaultArgs(args=attrs)
        _testGood(attrs, product_restriction = BasisSwap)
        _testGood(attrs, product_restriction = IRS)

    #----------------------------------------------------------------------------------------------------
    # Test that frequecies can take only the allowed values
    def testFreq(self):
        """Test Float Payment Freq"""
        _testGood,_testBad = self.getTests()
        ## TODO: fix - IRS doesn't have designated maturity, has payment freq
        #good = [ '1m', '3m', '6m', '12m']
        good = [ '1m', '3m', '6m']
        bad  = [ '2m', '4m', '5m', '7m', '8m', '9m', '10m', '11m']

        def setAndTest(freq, test):

            attrs = [  ('Float Payment Freq'                ,           freq),
                       ('Float Roll Freq'                   ,           freq)]
            bsAttrs = [  ('Float Payment Freq'              ,           freq),
                       ('Float Roll Freq'                   ,           freq),
                       ('Designated Maturity'               ,           freq),
                       ('Designated Maturity 2'             ,           freq)]
            cnyAttrs = [ ('Non Deliverable'                 ,           False),
                         ("Payment Holiday Centres"         ,           'CNBE;USNY'),
                         ("Roll Holiday Centres"            ,           'CNBE;USNY')] + \
                    attrs

            test(attrs, product_restriction = IRS, currency_restriction='EUR')
            test(attrs, product_restriction = IRS, currency_restriction='USD')
            test(bsAttrs, product_restriction = BasisSwap, currency_restriction='USD')
            test(attrs, product_restriction = IRS, currency_restriction='HKD')
            test(cnyAttrs, product_restriction = IRS, currency_restriction="CNY")


            attrs = [   ('Compounding Method'                ,           'N'),
                        ('Float Payment Freq'                ,           freq),
                        ('Float Roll Freq'                   ,           freq),
                        ('Designated Maturity'               ,           freq),
                        ('Float Reset Freq'                  ,           freq) ]
            test(attrs, product_restriction = BasisSwap)

        for freq in good:
            setAndTest(freq, _testGood)

        for freq in bad:
            setAndTest(freq, _testBad)

    #----------------------------------------------------------------------------------------------------
    # CLR-408 Section

    # 1. Remove Validations - If Linear Interpolation is selected Floating Rate Index must equal Floating Leg Stub Tenor.
    # 2. Remove validations for maximum residual term

    #----------------------------------------------------------------------------------------------------
    # 3. Only 3m freqs for IMM Dates
    def testImmFreqs(self):
        _testGood,_testBad = self.getTests()
        attrs = {   'Rolls Type'                            :           'IMM',
                    'IMM Float Payment Freq'                :           '6m',
                    'IMM Fixed Payment Freq'                :           '6m',
                    'IMM Float Roll Freq'                   :           '6m' }
        _testBad(attrs, product_restriction = IRS)

        attrs = {   'Rolls Type'                            :           'IMM',
                    'IMM Float Payment Freq'                :           '6m',
                    'IMM Float Roll Freq'                   :           '6m',
                    'Designated Maturity'                   :           '6m',
                    'IMM Float Reset Freq'                  :           '6m' }
        _testBad(attrs, product_restriction = BasisSwap)

        attrs = {   'Rolls Type'                            :           'IMM',
                    'IMM Float Payment Freq'                :           '3m',
                    'IMM Fixed Payment Freq'                :           '3m',
                    'IMM Float Roll Freq'                   :           '3m' }
        _testGood(attrs, product_restriction = IRS)

        attrs = {   'Rolls Type'                            :           'IMM',
                    'IMM Float Payment Freq'                :           '3m',
                    'IMM Float Roll Freq'                   :           '3m',
                    'Designated Maturity'                   :           '3m',
                    'IMM Float Reset Freq'                  :           '3m' }
        _testGood(attrs, product_restriction = BasisSwap)


    # 4.Remove validations for Spread over Floating
    # 5.Remove validations for minimum residual term
    # 6.Remove validation for Additional payments less than 4 days
    # 7.Please remove maximum notional

    #----------------------------------------------------------------------------------------------------
    #8. Ensure validation for Roll and Payment holiday centres (section 2.1.5,3.1.5,4.1.7)
    def testRollandPaymentHolidayCenters(self):
        """       currency                                              fixing              payment             roll                  Deliverable"""
        good_irs = [
                 ('CNY'                                     ,           'CNBE',             'CNBE;USNY',        'CNBE;USNY',                True),
                 ('CNY'                                     ,           'CNBE',             'CNBE;USNY',        'CNBE;USNY',                False),
                 ('HKD'                                     ,           'HKHK',             'HKHK',             'HKHK',                     True)]

        good = [
                 ('EUR'                                     ,           'EUTA',             'EUTA',             'EUTA',                     True),
                 ('EUR'                                     ,           'EUTA;USNY',        'EUTA',             'EUTA',                     True),
                 ('USD'                                     ,           'GBLO',             'USNY',             'USNY',                     True),
                 ('USD'                                     ,           'GBLO;EUTA',        'USNY',             'USNY',                     True)]

        bad_irs = [
                 ('CNY'                                     ,           'CNBE',             'CNBE',             'CNBE',                     True),
                 ('CNY'                                     ,           'CNBE;USNY',        'CNBE;USNY',        'EUTA',                     True),
                 ('CNY'                                     ,           'CNBE;USNY',        'HKHK;GBLO',        'CNBE;USNY;GBLO',           True),
                 ('CNY'                                     ,           'EUTA',             'CNBE;USNY;USNY',   'CNBE;USNY;USNY',           True),
                 ('CNY'                                     ,           'USNY',             'CNBE;USNY;GBLO',   'CNBE;USNY;GBLO',           True),
                 ('CNY'                                     ,           'CNBE;USNY;GBLO',   'USNY;USNY',        'USNY;USNY',                True),
                 ('CNY'                                     ,           'CNBE',             'CNBE',             'CNBE',                     False),
                 ('CNY'                                     ,           'CNBE;USNY',        'CNBE;USNY',        'EUTA',                     False),
                 ('CNY'                                     ,           'CNBE;USNY',        'HKHK;GBLO',        'CNBE;USNY;GBLO',           False),
                 ('CNY'                                     ,           'EUTA',             'CNBE;USNY;USNY',   'CNBE;USNY;USNY',           False),
                 ('CNY'                                     ,           'CNBE;USNY',        'CNBE;USNY',        'CNBE;USNY',                False),
                 ('CNY'                                     ,           'CNBE;USNY',        'CNBE;USNY;GBLO',   'CNBE;USNY;GBLO',           False),
                 ('CNY'                                     ,           'CNBE;USNY;GBLO',   'CNBE;USNY;USNY',   'CNBE;USNY;USNY',           False),
                 ('HKD'                                     ,           'GBLO',             'HKHK',             'HKHK',                     True),
                 ('HKD'                                     ,           'HKHK',             'GBLO',             'HKHK;GBLO',                True),
                 ('HKD'                                     ,           'GBLO',             'HKHK;EUTA',        'EUTA',                     True),
                 ('HKD'                                     ,           'HKHK',             'GBLO',             'HKHK;GBLO',                True),
                 ('HKD'                                     ,           'HKHK;GBLO',        'HKHK;EUTA',        'EUTA',                     True),
                 ('HKD'                                     ,           'USNY',             'USNY;NZAU;EUTA',   'USNY;NZAU;GBLO',           True),
                 ('HKD'                                     ,           'GBLO;EUTA',        'GBLO',             'USNY;GBLO',                True),
                 ('HKD'                                     ,           'EUTA;USNY',        'EUTA',             'USNY',                     True),
                 ('HKD'                                     ,           'USNY;GBLO',        'EUTA',             'USNY',                     True),
                 ('HKD'                                     ,           'USNY;GBLO',        'USNY;SGSI',        'SGSI',                     True)]

        bad     =[
                 ('EUR'                                     ,           'AUSY',             'EUTA',             'EUTA',                     True),
                 ('EUR'                                     ,           'EUTA',             'EUTA',             'GBLO',                     True),
                 ('EUR'                                     ,           'EUTA',             'USNY',             'EUTA',                     True),
                 ('EUR'                                     ,           'EUTA',             'GBLO',             'EUTA;GBLO',                True),
                 ('EUR'                                     ,           'GBLO',             'EUTA;DKCO',        'EUTA;DKCO',                True),
                 ('USD'                                     ,           'USNY',             'USNY;NZAU;EUTA',   'USNY;NZAU;GBLO',           True),
                 ('USD'                                     ,           'GBLO;EUTA',        'GBLO',             'USNY;GBLO',                True),
                 ('USD'                                     ,           'EUTA;USNY',        'EUTA',             'USNY',                     True),
                 ('USD'                                     ,           'USNY;GBLO',        'EUTA',             'USNY',                     True),
                 ('USD'                                     ,           'USNY;GBLO',        'USNY;SGSI',        'SGSI',                     True),
        ]


        def setAndTest(product, leg, currency, fixing, payment, roll, deliverable, test):
            attrs = {   'Fixing Holiday Centres'+leg        :           fixing,
                        'Payment Holiday Centres'+leg       :           payment,
                        'Roll Holiday Centres'+leg          :           roll }
            if deliverable != None:
                attrs['Non Deliverable'] = not deliverable
            attrs = self.addHKExDefaultArgs(args=attrs, currency=currency)
            test(attrs, currency_restriction = currency, product_restriction = product)

        _testGood,_testBad = self.getTests()
        for currency, fixing, payment, roll, deliverable in good:
            setAndTest( None, '', currency, fixing, payment, roll, None, _testGood)
            setAndTest( BasisSwap, ' 2', currency, fixing, payment, roll, None, _testGood)
        for currency, fixing, payment, roll, deliverable in good_irs:
            setAndTest( IRS, '', currency, fixing, payment, roll, deliverable, _testGood)
        for currency, fixing, payment, roll, deliverable in bad:
            setAndTest( None, '', currency, fixing, payment, roll, None, _testBad)
            setAndTest( BasisSwap, ' 2', currency, fixing, payment, roll, None, _testBad)
        for currency, fixing, payment, roll, deliverable in bad_irs:
            setAndTest( IRS,  '', currency, fixing, payment, roll, deliverable, _testBad)

    #----------------------------------------------------------------------------------------------------
    # 10 Test that frequecies must be equal
    def testEqualFreq(self):
        _testGood,_testBad = self.getTests()
        attrs = {   'Float Payment Freq'                    :           '6m',
                    'Float Roll Freq'                       :           '3m' }
        _testBad(attrs, product_restriction = IRS, currency_restriction = 'USD')

        attrs = {   'Float Payment Freq'                    :           '6m',
                    'Float Roll Freq'                       :           '6m',
                    'Designated Maturity'                   :           '3m',
                    'Float Reset Freq'                      :           '6m' }
        _testBad(attrs, product_restriction = BasisSwap)

        attrs = {   'Float Payment Freq'                    :           '6m',
                    'Float Reset Freq'                      :           '6m',
                    'Designated Maturity'                   :           '6m',
                    'Float Roll Freq'                       :           '3m' }
        _testBad(attrs, product_restriction = BasisSwap)

        attrs = {   'Float Payment Freq 2'                  :           '6m',
                    'Float Roll Freq 2'                     :           '6m',
                    'Designated Maturity 2'                 :           '3m',
                    'Float Reset Freq 2'                    :           '6m' }
        _testBad(attrs, product_restriction = BasisSwap)

        attrs = {   'Float Payment Freq 2'                  :           '6m',
                    'Float Reset Freq 2'                    :           '6m',
                    'Designated Maturity 2'                 :           '6m',
                    'Float Roll Freq 2'                     :           '3m' }
        _testBad(attrs, product_restriction = BasisSwap)

    #----------------------------------------------------------------------------------------------------
    # 11 Remove rule requiring zero spread over index and add test to restric decimal places
    def testSpreadOverIndex(self):
        _testGood, _testBad = self.getTests()
        attrs = {   'Spread Over Index'                     :           '1.548'}
        attrs = self.addHKExDefaultArgs(args=attrs)
        _testGood(attrs, product_restriction = BasisSwap)
        attrs = {   'Spread Over Index'                     :           '1.4747'}
        attrs = self.addHKExDefaultArgs(args=attrs)
        _testBad(attrs, product_restriction = BasisSwap)
        """!!!!!!!!!!! WE CANNOT TEST IRS BECAUSE DEFINES THE ATTRIBUTE WITH MAX PRECISION ALREADY SET TO 3 DECIMAL DIGITS"""

    #----------------------------------------------------------------------------------------------------
    # 12.Validation for Fixed rate. We should also validate precision restriction but we have no such means
    def testFixedRate(self):
        _testGood, _testBad = self.getTests()
        attrs = {   'Fixed Rate'                            :           '0.1'}
        attrs = self.addHKExDefaultArgs(args=attrs)
        _testGood(attrs, product_restriction = IRS)
        attrs = {   'Fixed Rate'                            :           '0'}
        attrs = self.addHKExDefaultArgs(args=attrs)
        _testGood(attrs, product_restriction = IRS)
        attrs = {   'Fixed Rate'                            :           '1.12345'}
        attrs = self.addHKExDefaultArgs(args=attrs)
        _testGood(attrs, product_restriction = IRS)

        attrs = {   'Fixed Rate'                            :           '-0.1'}
        attrs = self.addHKExDefaultArgs(args=attrs)
        _testBad(attrs, product_restriction = IRS)
        attrs = {   'Fixed Rate'                            :           '1.123456'}
        attrs = self.addHKExDefaultArgs(args=attrs)
        _testBad(attrs, product_restriction = IRS)

    #----------------------------------------------------------------------------------------------------
    # 13 Validations for Valuation days offset and holiday centre
    def testValuationsDaysOffset(self):
        _testGood, _testBad = self.getTests()
        attrs = {   'Valuation Days Offset'                 :           '-2',
                    'Non Deliverable'                       :           'true'}
        attrs = self.addHKExDefaultArgs(args=attrs)
        _testGood(attrs, product_restriction = IRS, NonDeliverable = True)
        attrs = {   'Valuation Days Offset'                 :           '0',
                     'Non Deliverable'                      :           'true'}
        attrs = self.addHKExDefaultArgs(args=attrs)
        _testBad(attrs, product_restriction = IRS, NonDeliverable = True)
        attrs = {   'Valuation Days Offset'                 :           '-2',
                    'Non Deliverable'                       :           'true',
                    'Valuation Date Holiday Centres'        :           'CNBE;USNY'}
        _testBad(attrs, product_restriction = IRS, NonDeliverable = True)

    #----------------------------------------------------------------------------------------------------
    #14,15 validation for termination date
    def testTerminationDate(self):
        _testGood, _testBad = self.getTests()
        attrs = {   'Trade Date'                            :           today(),
                    'End Date'                              :           today()}
        attrs = self.addHKExDefaultArgs(args=attrs)
        _testBad(attrs)
        attrs = {   'Trade Date'                            :           addBusinessDays(today(), -10),
                    'End Date'                              :           addBusinessDays(today(), -11)}
        attrs = self.addHKExDefaultArgs(args=attrs)
        _testBad(attrs)

    #----------------------------------------------------------------------------------------------------
    #16. validation for Eligible Holiday Centres
    def testEligibleHolidayCentres(self):
        _testGood, _testBad = self.getTests()
        attrs = {   'Roll Holiday Centres'                  :           "USCH"}
        attrs = self.addHKExDefaultArgs(args=attrs)
        _testBad(attrs)

    def testAllocation(self):
        _testGood, _testBad = self.getTests()
        attrs = {   'Allocated' : 'true'}
        attrs = self.addHKExDefaultArgs(args=attrs)
        _testBad(attrs, product_restriction = IRS, NonDeliverable = True)

    # 17 Validation for Fixing Holiday centres (covered in 8)

    #----------------------------------------------------------------------------------------------------
    #18.Stub period should not be less than 7 calendar days

    #19. Validation for Month end ROlls(EOM)

    #20.Ouside Novation should not be allowed
    def testOutsideNov(self):
        pass
        """
        _testGood, _testBad = self.getTests()
        attrs = [   ('Outside Novation'                  ,           True)]
        attrs = self.addHKExDefaultArgs(args=attrs)
        _testGood(attrs, product_restriction = IRS)
        attrs = {   'Outside Novation'                  :           False}
        attrs = self.addHKExDefaultArgs(args=attrs)
        _testGood(attrs, product_restriction = IRS)
        """

    #21 Additional payment Centres for CNY (Deliverable)
if __name__ == "__main__":
    PyscalTestProgram()

