
from pyscal.test.clearing.product import *
from pyscal.test.clearing.check import *
import copy

## class to evaluate arbitrary mark pascal code
class CheckRules(SetAndCheckEntity):

    rulebase = 'Clearing House EUREX'
    chbic = 'EUXCDEFFXXX'
    clearingHouseData.update({
        'Intended Clearing House': chbic,
        'Client Clearing Deal': True,
        'Auto Send For Clearing': True
    })

    def testValidProduct(self):
        """Perform the actions to test the specific product"""
        valid = {
            IRS: [('CHF',), ('EUR',), ('GBP',), ('USD',), ('JPY',)],
            ZCIS: [('GBP',),('EUR',),('GBP','1y'),('GBP','50y'),('EUR','1y'),('EUR','30y')],
            BasisSwap: [('CHF',), ('EUR',), ('GBP',), ('USD',), ('JPY',)],
            FRA: [('CHF', '12m', '18m', 'spot'),
                  ('EUR', '12m', '18m', 'spot'),
                  ('GBP', '12m', '18m', 'spot'),
                  ('USD', '12m', '18m', 'spot'),
                  ('JPY', '12m', '18m', 'spot')],
            OIS: [('CHF', '1y'), ('EUR', '1y'), ('GBP', '1y'), ('USD', '1y')],
            CDSIndex: [('iTraxx Europe Crossover Series 10 Version 1','10','1','12 Aug 2009','5.40','20 Dec 2018','EUR','ITRAXX-European')],
            CDSMatrix: [('VODAFONE GROUP PUBLIC LIMITED COMPANY','England and Wales','Europe','EUR','Standard European Corporate','5y','ISIN','XS0169888558')],
            EIO: [('S&P500INDEX','.SPX','WCB','AmericasMaster','European'),
                  ('FTSE 100 IDX','.FTSE','LSE','European Master','European')],
            ESO: [('IBM ORD', 'IBM.DE','GER','US4592001014','European Master','American')]
        }
        for product in valid:
            self.checkProduct(product, valid[product], self.assertTrue)

    def testInvalidProduct(self):
        """Try to submit an invalid product or template"""
        invalid = {
            CCBS: [('EUR', 'USD', '1y'), ('GBP','CAD','1y')],
            ZCIS: [ ('EUR','35y'),('GBP','55y'),('CAD','1y')],
        }
        for key in invalid:
            self.checkProduct(key, invalid[key], self.assertFalse)

    def testInvalidTemplateSelection(self):
        invalid = {
            IRS: [('AUD', '1y'), ('CAD', '1y')],
            ZCIS: [('AUD',),('AUD','1y'),('CAD','1'),('GBP','55y'),('EUR','35y')],
            FRA: [('AUD', '1y', '2y', 'spot'),
                  ('CAD', '1y', '2y', 'spot')],
            OIS: [('AUD', '1y'), ('CAD', '1y'), ('JPY', '1y')],
            CDSIndex: [('CDX.NA.IG.13','13','1','21 Sep 2009','1','20 Dec 2019','USD','CDX'),
                       ('iTraxx Europe Crossover Series 2 Version 1','2','1','17 Sep 2004','2.95','20 Mar 2015','EUR','iTraxx-European')],
            CDSMatrix: [('IBM CAPITAL INC.','Delaware (US)','North America','USD','Standard North American Corporate','5y','ISIN','XS0169888558')],
        }
        for key in invalid:
            self.checkProduct(key, invalid[key], self.assertFalse)

    def testHolidayCentres(self):
        """Test Index, Payment and Fixing Holiday Centres"""

        ## valid/invalid holiday centres
        holidayCentres = {
            'CHF': [
                {'Roll Holiday Centres': 'CHZU', 'Payment Holiday Centres': 'CHZU', 'Fixing Holiday Centres': 'CHZU;GBLO'},
                {'Roll Holiday Centres': 'CHZU;GBLO', 'Payment Holiday Centres': 'CHZU;GBLO', 'Fixing Holiday Centres': 'CHZU;GBLO'},
                {'Roll Holiday Centres': 'USNY;CHZU', 'Payment Holiday Centres': 'USNY;CHZU', 'Fixing Holiday Centres': 'CHZU;GBLO'},
            ],
            'EUR': [
                {'Roll Holiday Centres': 'EUTA', 'Payment Holiday Centres': 'EUTA', 'Fixing Holiday Centres': 'EUTA;GBLO'},
                {'Roll Holiday Centres': 'EUTA;GBLO', 'Payment Holiday Centres': 'EUTA;GBLO', 'Fixing Holiday Centres': 'EUTA;GBLO'},
                {'Roll Holiday Centres': 'EUTA;CHZU', 'Payment Holiday Centres': 'EUTA;CHZU', 'Fixing Holiday Centres': 'EUTA;GBLO'},
            ],
            'GBP': [
                {'Roll Holiday Centres': 'GBLO', 'Payment Holiday Centres': 'GBLO', 'Fixing Holiday Centres': 'GBLO'},
                {'Roll Holiday Centres': 'GBLO;USNY', 'Payment Holiday Centres': 'GBLO;USNY', 'Fixing Holiday Centres': 'GBLO;USNY'},
                {'Roll Holiday Centres': 'GBLO;EUTA', 'Payment Holiday Centres': 'GBLO;EUTA', 'Fixing Holiday Centres': 'GBLO;EUTA'},
            ],
            'JPY': [
                {'Roll Holiday Centres': 'JPTO', 'Payment Holiday Centres': 'JPTO', 'Fixing Holiday Centres': 'GBLO'},
                {'Roll Holiday Centres': 'GBLO;JPTO', 'Payment Holiday Centres': 'GBLO;JPTO', 'Fixing Holiday Centres': 'GBLO;USNY'},
                {'Roll Holiday Centres': 'JPTO;EUTA', 'Payment Holiday Centres': 'JPTO;EUTA', 'Fixing Holiday Centres': 'GBLO;EUTA'},
            ],
            'USD': [
                {'Roll Holiday Centres': 'USNY', 'Payment Holiday Centres': 'USNY', 'Fixing Holiday Centres': 'GBLO;USNY'},
                {'Roll Holiday Centres': 'USNY;GBLO', 'Payment Holiday Centres': 'USNY;GBLO', 'Fixing Holiday Centres': 'USNY;GBLO'},
                {'Roll Holiday Centres': 'CHZU;USNY', 'Payment Holiday Centres': 'CHZU;USNY', 'Fixing Holiday Centres': 'USNY;GBLO'},
                {'Roll Holiday Centres': 'USNY;GBLO', 'Payment Holiday Centres': 'USNY;GBLO', 'Fixing Holiday Centres': 'USNY;GBLO'},
                ## test new valid centres
                {'Roll Holiday Centres': 'USNY;GBLO;DEFR', 'Payment Holiday Centres': 'USNY;GBLO;DEFR', 'Fixing Holiday Centres': 'USNY;GBLO'},
                {'Roll Holiday Centres': 'USNY;GBLO;ITMI', 'Payment Holiday Centres': 'USNY;GBLO;ITMI', 'Fixing Holiday Centres': 'USNY;GBLO'},
                {'Roll Holiday Centres': 'USNY;GBLO;ESMA', 'Payment Holiday Centres': 'USNY;GBLO;ESMA', 'Fixing Holiday Centres': 'USNY;GBLO'},
                {'Roll Holiday Centres': 'USNY;GBLO;BEBR', 'Payment Holiday Centres': 'USNY;GBLO;BEBR', 'Fixing Holiday Centres': 'USNY;GBLO'},
                {'Roll Holiday Centres': 'USNY;GBLO;FRPA', 'Payment Holiday Centres': 'USNY;GBLO;FRPA', 'Fixing Holiday Centres': 'USNY;GBLO'},
                {'Roll Holiday Centres': 'USNY;GBLO;JPTO', 'Payment Holiday Centres': 'USNY;GBLO;JPTO', 'Fixing Holiday Centres': 'USNY;GBLO'},
            ]
        }
        invalidHolidayCentres = {
            'CHF': [
                {'Roll Holiday Centres': 'CHZU', 'Payment Holiday Centres': 'GBLO', 'Fixing Holiday Centres': 'CHZU'},
                {'Roll Holiday Centres': 'CHZU;GBLO', 'Payment Holiday Centres': 'USNY;GBLO', 'Fixing Holiday Centres': 'CHZU;GBLO'},
                {'Roll Holiday Centres': 'CHZU;GBLO', 'Payment Holiday Centres': 'DKCO', 'Fixing Holiday Centres': 'DKCO'},
            ],
            'EUR': [
                {'Roll Holiday Centres': 'EUTA', 'Payment Holiday Centres': 'EUTA', 'Fixing Holiday Centres': 'AUSY'},
                {'Roll Holiday Centres': 'EUTA', 'Payment Holiday Centres': 'USNY', 'Fixing Holiday Centres': 'GBLO'},
                {'Roll Holiday Centres': 'EUTA', 'Payment Holiday Centres': 'USNY', 'Fixing Holiday Centres': 'EUTA'},
            ],
            'GBP': [
                {'Roll Holiday Centres': 'GBLO', 'Payment Holiday Centres': 'CHZU', 'Fixing Holiday Centres': 'USNY'},
                {'Roll Holiday Centres': 'GBLO', 'Payment Holiday Centres': 'GBLO;AUSY', 'Fixing Holiday Centres': 'GBLO;CHZU'},
                {'Roll Holiday Centres': 'GBLO;EUTA', 'Payment Holiday Centres': 'GBLO;EUTA', 'Fixing Holiday Centres': 'NZAU'},
                {'Roll Holiday Centres': 'GBLO', 'Payment Holiday Centres': 'USNY', 'Fixing Holiday Centres': 'GBLO'},
                {'Roll Holiday Centres': 'GBLO', 'Payment Holiday Centres': 'USNY', 'Fixing Holiday Centres': 'TRIS'},
            ],
            'JPY': [
                {'Roll Holiday Centres': 'JPTO', 'Payment Holiday Centres': 'CHZU', 'Fixing Holiday Centres': 'GBLO'},
                {'Roll Holiday Centres': 'GBLO', 'Payment Holiday Centres': 'AUSY;JPTO', 'Fixing Holiday Centres': 'GBLO;USNY'},
                {'Roll Holiday Centres': 'JPTO;EUTA', 'Payment Holiday Centres': 'JPTO;NLAM', 'Fixing Holiday Centres': 'USNY;NLAM'},
            ],
            'USD': [
                {'Roll Holiday Centres': 'GBLO', 'Payment Holiday Centres': 'USNY;AUSY', 'Fixing Holiday Centres': 'USNY;AUSY'},
                {'Roll Holiday Centres': 'GBLO', 'Payment Holiday Centres': 'DKCO', 'Fixing Holiday Centres': 'DKCO'},
                {'Roll Holiday Centres': 'NZAU', 'Payment Holiday Centres': 'USNY', 'Fixing Holiday Centres': 'USNY;NZAU'},
            ],
        }

        ## delete 'Roll Holiday Centres' for FRAs
        def rmRollCentres(l, c, k):
            del l['Roll Holiday Centres']
        fraHolidayCentres = copy.deepcopy(holidayCentres)
        fraInvalidHolidayCentres = copy.deepcopy(invalidHolidayCentres)
        ll = [fraHolidayCentres, fraInvalidHolidayCentres]
        insert(ll, rmRollCentres)

        ## delete 'JPY' for OIS
        oisHolidayCentres = copy.deepcopy(holidayCentres)
        oisInvalidHolidayCentres = copy.deepcopy(invalidHolidayCentres)
        del oisHolidayCentres['JPY']
        del oisInvalidHolidayCentres['JPY']

        irs,bs,ois,fra = IRS(), BasisSwap(), OIS(), FRA()
        products = [
            ## check valid and invalid holiday centres
            (irs, holidayCentres, self.assertTrue),
            (irs, invalidHolidayCentres, self.assertFalse),
            (bs, holidayCentres, self.assertTrue),
            (bs, invalidHolidayCentres, self.assertFalse),
            (fra, fraHolidayCentres, self.assertTrue),
            (fra, fraInvalidHolidayCentres, self.assertFalse),
            (ois, oisHolidayCentres, self.assertTrue),
            (ois, oisInvalidHolidayCentres, self.assertFalse),
        ]
        for product, centres, assertType in products:
            self.setAndTestEntity(product, '', centres, assertType)

        ## test split holiday centres
        self.attrTest(irs, 'Split Holiday Centres', True, self.assertFalse)

    def testISDAdefs(self):
        """Test the ISDA definition based on the Floating Rate Index"""

        validIsdas = {
            'CHF': [
                {'Floating Rate Index': 'CHF-LIBOR-BBA', 'Contractual Definitions': 'ISDA2000'},
                {'Floating Rate Index': 'CHF-LIBOR-BBA', 'Contractual Definitions': 'ISDA2006'},
            ],
            'EUR': [
                {'Floating Rate Index': 'EUR-EURIBOR-Reuters', 'Contractual Definitions': 'ISDA2006'},
            ],
            'GBP': [
                [('Floating Rate Index', 'GBP-LIBOR-BBA'),
                 ('Contractual Definitions', 'ISDA2000'),
                 ('Float Day Basis', 'ACT/365.FIXED')],
                [('Floating Rate Index', 'GBP-LIBOR-BBA'),
                 ('Contractual Definitions', 'ISDA2006'),
                 ('Float Day Basis', 'ACT/365.FIXED')],
            ],
            'USD': [
                {'Floating Rate Index': 'USD-LIBOR-BBA', 'Contractual Definitions': 'ISDA2000'},
                {'Floating Rate Index': 'USD-LIBOR-BBA', 'Contractual Definitions': 'ISDA2006'},
            ],
        }
        invalidIsdas = {
            'EUR': [
                {'Floating Rate Index': 'EUR-EURIBOR-Reuters', 'Contractual Definitions': 'ISDA2000'},
            ],
        }
        ## OIS is only valid for ISDA2006
        oisValidIsdas = {
            'CHF': [
                {'Floating Rate Index': 'CHF-TOIS-OIS-COMPOUND', 'Contractual Definitions': 'ISDA2006'},
            ],
            'EUR': [
                {'Floating Rate Index': 'EUR-EONIA-OIS-COMPOUND', 'Contractual Definitions': 'ISDA2006'},
            ],
            'GBP': [
                [('Floating Rate Index', 'GBP-WMBA-SONIA-COMPOUND'),
                 ('Contractual Definitions', 'ISDA2006'),
                 ('Float Day Basis', 'ACT/365.FIXED')],
            ],
            'USD': [
                {'Floating Rate Index': 'USD-Federal Funds-H.15-OIS-COMPOUND', 'Contractual Definitions': 'ISDA2006'},
            ],
        }
        oisInvalidIsdas = {
            'CHF': [
                {'Floating Rate Index': 'CHF-TOIS-OIS-COMPOUND', 'Contractual Definitions': 'ISDA2000'},
            ],
            'EUR': [
                {'Floating Rate Index': 'EUR-EONIA-OIS-COMPOUND', 'Contractual Definitions': 'ISDA2000'},
            ],
            'GBP': [
                [('Floating Rate Index', 'GBP-WMBA-SONIA-COMPOUND'),
                 ('Contractual Definitions', 'ISDA2000'),
                 ('Float Day Basis', 'ACT/365.FIXED')],
            ],
            'USD': [
                {'Floating Rate Index': 'USD-Federal Funds-H.15-OIS-COMPOUND', 'Contractual Definitions': 'ISDA2000'},
            ],
        }

        ## must add correct holiday centres
        centre = { 'CHF':'CHZU', 'EUR':'EUTA', 'GBP':'GBLO', 'USD':'GBLO;USNY' }
        fcentre = { 'CHF':'GBLO', 'EUR':'EUTA', 'GBP':'GBLO', 'USD':'GBLO;USNY' }
        pcentre = centre
        fracentre = { 'CHF':'GBLO', 'EUR':'EUTA', 'GBP':'GBLO', 'USD':'GBLO;USNY' }
        frapcentre = { 'CHF':'CHZU', 'EUR':'EUTA', 'GBP':'GBLO', 'USD':'GBLO;USNY' }
        ll = [validIsdas, invalidIsdas]
        def addHolCentres(l,c,k2):
            try:
                l.update({'Payment Holiday Centres': pcentre[c],
                          'Fixing Holiday Centres': fcentre[c]})
            except AttributeError:
                l+([('Payment Holiday Centres', pcentre[c]),
                     ('Fixing Holiday Centres', centre[c])])

        irs = IRS()
        ois = OIS()
        fra = FRA()
        bs = BasisSwap()
        products = [
            (irs, validIsdas, self.assertTrue, pcentre, centre),
            (ois, oisValidIsdas, self.assertTrue, pcentre, centre),
            (bs, validIsdas, self.assertTrue, pcentre, centre),
            (irs, invalidIsdas, self.assertFalse, pcentre, centre),
            (ois, oisInvalidIsdas, self.assertFalse, pcentre, centre),
            (bs, invalidIsdas, self.assertFalse, pcentre, centre),
            (fra, invalidIsdas, self.assertFalse, frapcentre, fracentre),
            (fra, validIsdas, self.assertTrue, frapcentre, fracentre),
        ]
        for product,isdas,assertType, pc, c in products:
            centre = c
            pcentre = pc
            insert(ll, addHolCentres)
            self.setAndTestEntity(product, '', isdas, assertType)

    def testTermDates(self):
        """Test term date rules.
        Rules tested:
            rule: Payment Lag [2]
            rule: Fixing Days Offset
            rule: First Fixing Days Offset
            rule: Maximum Term
            rule: Minimum Residual Term
            rule: IRS Maximum Residual Term
            rule: OIS Maximum Residual Term

            FRA maximum maturity (24m)/maximum underlying tenor (12m) is not
            tested, it requires testing months not days, but a longer term is
            prevented anyway.
        """

        ## lags
        currencySettlementLag = {
            'EUR': 2,'GBP': 2,'USD': 2,
            'CHF': 3,'CZK': 3,'DKK': 3,
            'JPY': 3,'HUF': 3,'NOK': 3,
            'PLN': 3,'SEK': 3
        }
        settlementLags = {
            'GBP': 0,
            'EUR': 1,'USD': 1,
            'CHF': 2,'CZK': 2,'DKK': 2,'HUF': 2,
            'JPY': 2,'NOK': 2,'PLN': 2,'SEK': 2
        }
        paymentLags = {
            OIS: {
                'CHF': [{'Payment Lag':2, 'Floating Rate Index':'CHF-TOIS-OIS-COMPOUND'}],
                'EUR': [{'Payment Lag':1, 'Floating Rate Index':'EUR-EONIA-OIS-COMPOUND'}],
                'GBP': [{'Payment Lag':0, 'Floating Rate Index':'GBP-WMBA-SONIA-COMPOUND'}],
                'USD': [{'Payment Lag':2, 'Floating Rate Index':'USD-Federal Funds-H.15-OIS-COMPOUND'}],
            },
            IRS: {
                'CHF': [{'Payment Lag':0, 'Floating Rate Index':'CHF-LIBOR-BBA'}],
                'EUR': [{'Payment Lag':0, 'Floating Rate Index':'EUR-EURIBOR-Reuters'}],
                'GBP': [{'Payment Lag':0, 'Floating Rate Index':'GBP-LIBOR-BBA'}],
                'USD': [{'Payment Lag':0, 'Floating Rate Index':'USD-LIBOR-BBA'}],
                'JPY': [{'Payment Lag':0, 'Floating Rate Index':'JPY-LIBOR-BBA'}],
            },
            BasisSwap: {
                'CHF': [{'Payment Lag':0, 'Payment Lag 2': 0, 'Floating Rate Index':'CHF-LIBOR-BBA'}],
                'EUR': [{'Payment Lag':0, 'Payment Lag 2': 0, 'Floating Rate Index':'EUR-EURIBOR-Reuters'}],
                'GBP': [{'Payment Lag':0, 'Payment Lag 2': 0, 'Floating Rate Index':'GBP-LIBOR-BBA'}],
                'USD': [{'Payment Lag':0, 'Payment Lag 2': 0, 'Floating Rate Index':'USD-LIBOR-BBA'}],
                'JPY': [{'Payment Lag':0, 'Payment Lag 2': 0, 'Floating Rate Index':'JPY-LIBOR-BBA'}],
            }
        }
        fixingDays = {
            OIS:{
                'CHF': [{'Fixing Days Offset':-1, 'Floating Rate Index':'CHF-TOIS-OIS-COMPOUND'}],
                'EUR': [{'Fixing Days Offset': 0, 'Floating Rate Index':'EUR-EONIA-OIS-COMPOUND'}],
                'GBP': [{'Fixing Days Offset': 0, 'Floating Rate Index': 'GBP-WMBA-SONIA-COMPOUND'}],
                'USD': [{'Fixing Days Offset': 0, 'Floating Rate Index':'USD-Federal Funds-H.15-OIS-COMPOUND'}],
            },
            IRS:{
                'CHF': [{'Fixing Days Offset':-2, 'Floating Rate Index':'CHF-LIBOR-BBA'}],
                'EUR': [{'Fixing Days Offset':-2, 'Floating Rate Index':'EUR-EURIBOR-Reuters'}],
                'GBP': [{'Fixing Days Offset': 0, 'Floating Rate Index':'GBP-LIBOR-BBA'}],
                'USD': [{'Fixing Days Offset':-2, 'Floating Rate Index':'USD-LIBOR-BBA'}],
                'JPY': [{'Fixing Days Offset':-2, 'Floating Rate Index':'JPY-LIBOR-BBA'}],
            },
            FRA:{
                'CHF': [{'Fixing Days Offset':-2, 'Floating Rate Index':0, 'Floating Rate Index':'CHF-LIBOR-BBA'}],
                'EUR': [{'Fixing Days Offset':-2, 'Floating Rate Index':0, 'Floating Rate Index':'EUR-EURIBOR-Reuters'}],
                'GBP': [{'Fixing Days Offset': 0, 'Floating Rate Index':0, 'Floating Rate Index':'GBP-LIBOR-BBA'}],
                'USD': [{'Fixing Days Offset':-2, 'Floating Rate Index':0, 'Floating Rate Index':'USD-LIBOR-BBA'}],
                'JPY': [{'Fixing Days Offset':-2, 'Floating Rate Index':0, 'Floating Rate Index':'JPY-LIBOR-BBA'}],
            },
            BasisSwap:{
                'CHF': [{'Fixing Days Offset':-2, 'Floating Rate Index':0, 'Floating Rate Index':'CHF-LIBOR-BBA'}],
                'EUR': [{'Fixing Days Offset':-2, 'Floating Rate Index':0, 'Floating Rate Index':'EUR-EURIBOR-Reuters'}],
                'GBP': [{'Fixing Days Offset': 0, 'Floating Rate Index':0, 'Floating Rate Index':'GBP-LIBOR-BBA'}],
                'USD': [{'Fixing Days Offset':-2, 'Floating Rate Index':0, 'Floating Rate Index':'USD-LIBOR-BBA'}],
                'JPY': [{'Fixing Days Offset':-2, 'Floating Rate Index':0, 'Floating Rate Index':'JPY-LIBOR-BBA'}],
            }
        }
        firstFixingDays = {
            OIS:{
                'CHF': [{'First Fixing Days Offset':-2, 'Floating Rate Index':'CHF-TOIS-OIS-COMPOUND'}],
                'EUR': [{'First Fixing Days Offset':-2, 'Floating Rate Index':'EUR-EONIA-OIS-COMPOUND'}],
                'GBP': [{'First Fixing Days Offset': 0, 'Floating Rate Index':'GBP-WMBA-SONIA-COMPOUND'}],
                'USD': [{'First Fixing Days Offset':-2, 'Floating Rate Index':'USD-Federal Funds-H.15-OIS-COMPOUND'}],
            },
            IRS:{
                'CHF': [{'First Fixing Days Offset':-2, 'Floating Rate Index':'CHF-LIBOR-BBA'}],
                'EUR': [{'First Fixing Days Offset':-2, 'Floating Rate Index':'EUR-EURIBOR-Reuters'}],
                'GBP': [{'First Fixing Days Offset':0, 'Floating Rate Index':'GBP-LIBOR-BBA'}],
                'USD': [{'First Fixing Days Offset':-2, 'Floating Rate Index':'USD-LIBOR-BBA'}],
            },
            FRA:{
                'CHF': [{'First Fixing Days Offset':-2, 'Floating Rate Index': 0, 'Floating Rate Index':'CHF-LIBOR-BBA'}],
                'EUR': [{'First Fixing Days Offset':-2, 'Floating Rate Index': 0, 'Floating Rate Index':'EUR-EURIBOR-Reuters'}],
                'GBP': [{'First Fixing Days Offset':0, 'Floating Rate Index': 0, 'Floating Rate Index':'GBP-LIBOR-BBA'}],
                'USD': [{'First Fixing Days Offset':-2, 'Floating Rate Index': 0, 'Floating Rate Index':'USD-LIBOR-BBA'}],
            },
            BasisSwap:{
                'CHF': [{'First Fixing Days Offset':-2, 'Floating Rate Index': 0, 'Floating Rate Index':'CHF-LIBOR-BBA'}],
                'EUR': [{'First Fixing Days Offset':-2, 'Floating Rate Index': 0, 'Floating Rate Index':'EUR-EURIBOR-Reuters'}],
                'GBP': [{'First Fixing Days Offset':0, 'Floating Rate Index': 0, 'Floating Rate Index':'GBP-LIBOR-BBA'}],
                'USD': [{'First Fixing Days Offset':-2, 'Floating Rate Index': 0, 'Floating Rate Index':'USD-LIBOR-BBA'}],
            }
        }
        ## terms
        shortIRSMinResidTerms = {
            IRS: {1: ['EUR','GBP','USD'],
                  2: ['CHF','JPY']},
            BasisSwap: {1: ['EUR','GBP','USD'],
                        2: ['CHF','JPY']},
            ZCIS: {0: ['GBP'],
                   1: ['EUR']},
        }
        shortMinResidTerms = {
            OIS: {1: ['EUR','GBP','USD'],
                  2: ['CHF']},
            #FRA: {28: ['CHF','EUR','GBP','USD']}
        }
        shortIRSMaxResidTerms = {
            IRS: {10970: ['CHF','JPY'],
                  18275: ['EUR','GBP','USD']},
            BasisSwap: {10970: ['CHF','JPY'],
                        18275: ['EUR','GBP','USD']},
            ZCIS: {18275: ['GBP'],
                   10965: ['EUR']},
        }
        shortMaxResidTerms = {
            OIS: {1096: ['GBP'],
                  1103: ['CHF','EUR','USD']},
        }

        ## invert inner map so currency is key with current key as its value
        irsMinResidTerms = invertMapList(shortIRSMinResidTerms)
        irsMaxResidTerms = invertMapList(shortIRSMaxResidTerms)
        minResidTerms = invertMapList(shortMinResidTerms)
        maxResidTerms = invertMapList(shortMaxResidTerms)

        tradeDate = addBusinessDays(today(), 0, pretty=False)

        ## test min, max, residual term dates

        print "test min, max, residual term dates is disabled, needs to be fixed!!"
        #for termList,delta,start,extra in [(irsMinResidTerms,-1,0,{}),
        #                                    {'Linear Interpolation': False}),
        #                                   (irsMaxResidTerms,1,0,{}),
        #                                    {'Linear Interpolation': False}),
        #                                  (minResidTerms,-1,14,{}),
        #                                   (maxResidTerms,1,0,{})
        #                                   ]:
        #    self.setAndTestTerms(termList, delta, reverse=True,
        #                         setStartDate=start,
        #                         extraParams=extra)

        ## set up invalid payment lags
        invalidPaymentLags = copy.deepcopy(paymentLags)
        invalidFixingDays = copy.deepcopy(fixingDays)
        invalidfirstFixingDays = copy.deepcopy(firstFixingDays)
        for l in [invalidPaymentLags, invalidFixingDays]:
            for p in l:
                for c in l[p]:
                    for d in l[p][c]:
                        try:
                            d['Payment Lag'] = d['Payment Lag'] + 1
                            d['Payment Lag 2'] = d['Payment Lag 2'] + 1
                        except KeyError:
                            pass

        ## test payment lags and fixing days
        for listType,assertType in [(paymentLags, self.assertTrue),
                                    (invalidPaymentLags, self.assertFalse),
                                    (fixingDays, self.assertTrue),
                                    (invalidFixingDays, self.assertTrue)]:
            for productType,values in listType.items():
                product = productType()
                centres = {}
                if product.name == 'FRA':
                    centres = {'Payment Holiday Centres': 'CHZU;EUTA;GBLO;USNY;JPTO',
                               'Fixing Holiday Centres': 'EUTA;GBLO'}
                self.setAndTestEntity(product, '', values, assertType,
                                     extraParams=centres)

    def testAdditionalPayments(self):
        """Test additional payment rules
            Additional Payments
            Payment Dates
        """

        ## reset the addl payments so that they don't interfer with other tests
        def resetPayments(product):
            for i in range(6):
                product['Additional Payment %s' % str(i+1)] = False

        irs,bs,ois,fra = IRS(), BasisSwap(), OIS(), FRA()
        ## test old trades
        holidayCalendar = g_factories.typeFactory.GetCalendarForCurrency('USD;GBP;JPY')

        ## test we can only have 2 addl payments for rates and credit
        ## test old trades
        tradeDate = pyscal.util.AddBusinessDays(holidayCalendar, today(), -28)
        endDate = pyscal.util.AddBusinessDays(holidayCalendar,tradeDate, 50)
        date0 = pyscal.util.AddBusinessDays(holidayCalendar, tradeDate, 0) ## good date
        date1 = pyscal.util.AddBusinessDays(holidayCalendar, tradeDate, 1) ## next business day = 1 for USD
        date2 = pyscal.util.AddBusinessDays(holidayCalendar,endDate, 0) ## good date
        date3 = pyscal.util.AddBusinessDays(holidayCalendar,endDate, 1) ## bad date
        cases = [
            ## 1 add'l payment
            ([1], [date0], self.assertTrue),
            ([4], [date2], self.assertTrue),
            ([6], [date3], self.assertFalse),
            ## 2 add'l payments
            ([4, 5], [date1, date2], self.assertTrue),
            ([3, 5], [date1, date3], self.assertFalse),
            ## 3 add'l payments
            ([1, 4, 5], [date0, date1, date2], self.assertTrue),
            ## 6 add'l payments
            ([1,2,3,4,5,6], [date1, date1, date1, date2, date2, date2], self.assertTrue),
        ]
        ## test combinations of additional payments
        for product in [irs, bs, fra]:
            ## test additional payment date
            for nums, dates, assertType in cases:
                resetPayments(product)
                extraParams = [('End Date', endDate)]
                if product == irs or product == bs:
                    extraParams.append(('Linear Interpolation', False))
                for payment,date in zip(nums,dates):
                    extraParams.append(('Additional Payment %d'%payment, True))
                    extraParams.append(("Add'l Payment %d Date"%payment, date))
                    extraParams.append(("Add'l Payment %d Holidays"%payment, 'USNY'))
                self.attrTest(product, 'Trade Date', tradeDate,
                              assertType,
                              extraParams=extraParams)

            ## test additional payment holiday centres
            centres = 'USNY;GBLO;JPTO'
            invalidCentres = 'SGSI'
            resetPayments(product)
            self.attrTest(product, 'Trade Date', tradeDate, self.assertTrue,
                          extraParams=[('Additional Payment 5', True),
                                       ("Add'l Payment 5 Holidays", centres)])
            resetPayments(product)
            self.attrTest(product, 'Trade Date', tradeDate, self.assertFalse,
                          extraParams=[('Additional Payment 1', True),
                                       ('Additional Payment 2', True),
                                       ("Add'l Payment 1 Holidays", centres),
                                       ("Add'l Payment 2 Holidays", invalidCentres)])

            ## test additional payment holiday type
            validType = ['UpfrontFee',
                         'UnclassifiedFee']
            invalidType = ['AmendmentFee',
                           'PartialTermination']
            resetPayments(product)
            for reasonList,assertType in [(validType, self.assertTrue),
                                          (invalidType, self.assertFalse)]:
                for reason in reasonList:
                    self.attrTest(product, 'Trade Date', tradeDate, assertType,
                                  extraParams=[('Additional Payment 5', True),
                                               ("Add'l Payment 5 Reason", reason)])

        ## payment currency must match trade currency
        paymentCurrency = ['AUD','CAD','CHF','EUR','GBP']

        products = [
            (ois, ['USD'], self.assertTrue),
            (ois, paymentCurrency, self.assertFalse),
            (fra, ['JPY'], self.assertTrue),
            (fra, paymentCurrency, self.assertFalse),
            (irs, paymentCurrency, self.assertFalse),
        ]

        ## check all additional payment currency match trade currency and type
        for i in range(5):
            addlCur = "Add'l Payment %s Currency" % str(i+1)
            addlPay = [('Trade Date', tradeDate),
                       ('Additional Payment %s' % str(i+1), True),
                       ("Add'l Payment %s Date" % str(i+1), date3)]
            for product,currencies,assertType in products:
                resetPayments(product)
                if product == ois:
                    self.setAndTestEntity(product, addlCur, {'USD':currencies}, assertType,
                                     extraParams=addlPay)
                elif product == fra or product ==irs:
                    self.setAndTestEntity(product, addlCur, {'JPY':currencies}, assertType,
                                     extraParams=addlPay)

    def testNotional(self):
        bs = BasisSwap()
        irs = IRS()
        ois = OIS()
        fra = FRA()
        cdi = CDSIndex(('iTraxx Europe Crossover Series 10 Version 1','10','1','12 Aug 2009','5.40','20 Dec 2018','EUR','ITRAXX-European'))
        cdm = CDSMatrix()
        eio = EIO()

        ## make large number a string so not converted to sci notation
        valid = [1,10,'399999.99']
        invalid = [0]

        for product in [bs, irs, ois, fra, cdi, cdm, eio]:
            for val in valid:
                self.attrTest(product, 'Notional', val, self.assertTrue)
            for val in invalid:
                self.attrTest(product, 'Notional', val, self.assertFalse)

    def testDayCountFraction(self):
        """Check rules for standard and IMM rolls fixed/float day basis"""

        validDcfs = {
            'CHF': ['ACT/360'],
            #'EUR': ['ACT/360'],
            'USD': ['ACT/360'],
            'JPY': ['ACT/360'],
            ## FIXME: select dcf based on isda
            'GBP': ['ACT/365.FIXED'], # ISDA2006
            #        'ACT/365.ISDA'], # ISDA2000
        }
        invalidDcfs = {
            'CHF': ['ACT/365.FIXED','ACT/ACT.ISDA','30E/360','30E/360.ISDA'],
            'EUR': ['ACT/365.FIXED','ACT/ACT.ISDA','30E/360','30E/360.ISDA'],
            'USD': ['ACT/365.FIXED','ACT/ACT.ISDA','30E/360','30E/360.ISDA'],
            'GBP': ['ACT/360','ACT/ACT.ISDA','30E/360','30E/360.ISDA'],
            'JPY': ['ACT/365.FIXED','ACT/ACT.ISDA','30E/360','30E/360.ISDA'],
        }

        irs = IRS()
        bs = BasisSwap()
        ois = OIS()
        fra = FRA()
        dcfs = [
            (irs, validDcfs, self.assertTrue),
            (irs, invalidDcfs, self.assertFalse),
            (bs, validDcfs, self.assertTrue),
            (bs, invalidDcfs, self.assertFalse),
            (ois, validDcfs, self.assertTrue),
            (ois, invalidDcfs, self.assertFalse),
            (fra, validDcfs, self.assertTrue),
            (fra, invalidDcfs, self.assertFalse),
        ]
        for product,dcfList,assertType in dcfs:
            for rollsType in ['Standard', 'IMM']:
                attr = 'Float Day Basis'
                if rollsType == 'IMM': attr = 'IMM '+attr
                for isda in ['ISDA2000', 'ISDA2006']:
                    ## OIS is only valid for ISDA2006
                    if product.name == 'OIS' and isda == 'ISDA2000':
                        continue
                    self.setAndTestEntity(irs, attr, dcfList,
                                          assertType,
                                          extraParams={
                                              'Rolls Type':rollsType,
                                              'Contractual Definitions': isda})

    def testNettingString(self):
        """Test the netting string  doesn't have any "s in it """
        bs = BasisSwap()
        irs = IRS()
        ois = OIS()
        fra = FRA()
        cdi = CDSIndex(('iTraxx Europe Crossover Series 10 Version 1','10','1','12 Aug 2009','5.40','20 Dec 2018','EUR','ITRAXX-European'))
        cdm = CDSMatrix()
        eio = EIO()

        validNetStr = 'asdfaoeu'
        invalidNetStr = '"'

        ## doesn't apply for rates :|
        for product in [bs, irs, ois, fra, cdi, cdm, eio]:
            self.attrTest(product, 'Netting String', validNetStr, self.assertTrue)
            self.attrTest(product, 'Private Internal Trade ID', validNetStr, self.assertTrue)
            ## cannot insert " into an entity so cannot negative test Netting String :(
            #self.attrTest(product, 'Netting String', invalidNetStr, self.assertFalse)
            #self.attrTest(product, 'Private Internal Trade ID', invalidNetStr, self.assertFalse)

    def testBreakClause(self):
        """Test the break clause"""
        bs = BasisSwap()
        irs = IRS()
        ois = OIS()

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

    def testPaymentFreq(self):
        """Test payment frequencies"""
        ## Float roll frequency and payment frequency doesn't exist for FRA products.
        validFreq = {
            'CHF': [
                {'Float Payment Freq': '1m', 'Float Roll Freq': '1m', 'Designated Maturity': '1m'},
                {'Float Payment Freq': '3m', 'Float Roll Freq': '3m', 'Designated Maturity': '3m'},
                {'Float Payment Freq': '6m', 'Float Roll Freq': '6m', 'Designated Maturity': '6m'},
            ],
            'EUR': [
                {'Float Payment Freq': '1m', 'Float Roll Freq': '1m', 'Designated Maturity': '1m'},
                {'Float Payment Freq': '3m', 'Float Roll Freq': '3m', 'Designated Maturity': '3m'},
                {'Float Payment Freq': '6m', 'Float Roll Freq': '6m', 'Designated Maturity': '6m'},
                {'Float Payment Freq':'12m','Float Roll Freq': '12m', 'Designated Maturity': '12m'},
                {'Float Payment Freq':'1y','Float Roll Freq': '1y', 'Designated Maturity': '12m'},
            ],
            'GBP': [
                {'Float Payment Freq': '1m', 'Float Roll Freq': '1m', 'Designated Maturity': '1m'},
                {'Float Payment Freq': '3m', 'Float Roll Freq': '3m', 'Designated Maturity': '3m'},
                {'Float Payment Freq': '6m', 'Float Roll Freq': '6m', 'Designated Maturity': '6m'},
                {'Float Payment Freq':'12m','Float Roll Freq': '12m', 'Designated Maturity': '12m'},
                {'Float Payment Freq':'1y','Float Roll Freq': '1y', 'Designated Maturity': '12m'},
            ],
            'USD': [
                {'Float Payment Freq': '1m', 'Float Roll Freq': '1m', 'Designated Maturity': '1m'},
                {'Float Payment Freq': '3m', 'Float Roll Freq': '3m', 'Designated Maturity': '3m'},
                {'Float Payment Freq': '6m', 'Float Roll Freq': '6m', 'Designated Maturity': '6m'},
            ],
            'JPY': [
                {'Float Payment Freq': '1m', 'Float Roll Freq': '1m', 'Designated Maturity': '1m'},
                {'Float Payment Freq': '3m', 'Float Roll Freq': '3m', 'Designated Maturity': '3m'},
                {'Float Payment Freq': '6m', 'Float Roll Freq': '6m', 'Designated Maturity': '6m'},
            ]
        }
        invalidFreq = {
            'CHF': [
                {'Float Payment Freq':'5m','Float Roll Freq': '5m'},
                {'Float Payment Freq':'12m','Float Roll Freq': '12m'},
                {'Float Payment Freq':'1y','Float Roll Freq': '1y'},
            ],
            'EUR': [
                {'Float Payment Freq':'9m','Float Roll Freq': '9m'},
            ],
            'GBP': [
                {'Float Payment Freq':'5m','Float Roll Freq': '5m'},
            ],
            'USD': [
                {'Float Payment Freq':'5m','Float Roll Freq': '5m'},
                {'Float Payment Freq':'12m','Float Roll Freq': '12m'},
                {'Float Payment Freq':'1y','Float Roll Freq': '1y'},
            ],
            'JPY': [
                {'Float Payment Freq':'5m','Float Roll Freq': '5m'},
                {'Float Payment Freq':'12m','Float Roll Freq': '12m'},
                {'Float Payment Freq':'1y','Float Roll Freq': '1y'},
            ],
        }

        ## must add correct holiday centres
        centre = { 'CHF':'CHZU', 'EUR':'EUTA', 'GBP':'GBLO', 'USD':'GBLO;USNY', 'JPY':'GBLO;JPTO' }
        pcentre = centre
        fracentre = { 'CHF':'GBLO', 'EUR':'EUTA', 'GBP':'GBLO', 'USD':'GBLO;USNY', 'JPY':'GBLO;JPTO' }
        frapcentre = { 'CHF':'CHZU', 'EUR':'EUTA', 'GBP':'GBLO', 'USD':'GBLO;USNY', 'JPY':'GBLO;JPTO' }

        def addHolCentres(l,c,k2):
            l.update({'Payment Holiday Centres': pcentre[c],
                      'Fixing Holiday Centres': centre[c]})

        ## must add compounding method
        def addCompounding(l,c,k2):
            l.update({'Compounding Method': 'N'})

        bs = BasisSwap()
        irs = IRS()
        #fra = FRA()
        product = [
            (bs, validFreq, self.assertTrue, pcentre, centre),
            (irs, validFreq, self.assertTrue, pcentre, centre),
            (bs, invalidFreq, self.assertFalse, pcentre, centre),
            (irs, invalidFreq, self.assertFalse, pcentre, centre),
        ]
        for leg in ['Float']:
            for p,freqList,assertType, pc, c in product:
                centre = c
                pcentre = pc
                #ll = [fraValidFreq, fraInvalidFreq]
                #insert(ll, addHolCentres)
                ll = [validFreq, invalidFreq]
                insert(ll, addCompounding)
                self.setAndTestEntity(p, '', freqList, assertType)

    def testDesignatedMaturity(self):
        """Test DesignatedMaturity"""
        validMaturity = {
            'JPY': [
                {'Float Payment Freq': '1m', 'Float Roll Freq': '1m', 'Designated Maturity': '1m'},
                {'Float Payment Freq': '3m', 'Float Roll Freq': '3m', 'Designated Maturity': '3m'},
                {'Float Payment Freq': '6m', 'Float Roll Freq': '6m', 'Designated Maturity': '6m'},
            ]
        }
        invalidMaturity = {
            'JPY': [
                {'Float Payment Freq': '2m', 'Float Roll Freq': '2m', 'Designated Maturity': '2m'},
                {'Float Payment Freq': '2m', 'Float Roll Freq': '4m', 'Designated Maturity': '4m'},
                {'Float Payment Freq': '2m', 'Float Roll Freq': '12m', 'Designated Maturity': '12m'},
            ],
        }
        fraValidMaturity = {
            'JPY': [
                {'Index Tenor 1': '1m'},
                {'Index Tenor 1': '3m'},
                {'Index Tenor 1': '6m'},
            ],
        }
        fraInvalidMaturity = {
            'JPY': [
                {'Index Tenor 1': '5m'},
                {'Index Tenor 1': '12m'},
            ],
        }
        ## must add correct holiday centres
        centre = { 'JPY':'GBLO;JPTO' }
        pcentre = centre
        fracentre = { 'JPY':'GBLO;JPTO' }
        frapcentre = { 'JPY':'GBLO;JPTO' }

        def addHolCentres(l,c,k2):
            l.update({'Payment Holiday Centres': pcentre[c],
                      'Fixing Holiday Centres': centre[c]})

        ## must add compounding method
        #def addCompounding(l,c,k2):
        #    l.update({'Compounding Method': 'N'})

        bs = BasisSwap()
        irs = IRS(('JPY','6m',True))
        fra = FRA()
        product = [
            (bs, validMaturity, self.assertTrue, pcentre, centre),
            (irs, validMaturity, self.assertTrue, pcentre, centre),
            (fra, fraValidMaturity, self.assertTrue, frapcentre, fracentre),
            (bs, invalidMaturity, self.assertFalse, pcentre, centre),
            (irs, invalidMaturity, self.assertFalse, pcentre, centre),
            (fra, fraInvalidMaturity, self.assertFalse, frapcentre, fracentre)
        ]
        for leg in ['Float']:
            for p,maturityList,assertType, pc, c in product:
                centre = c
                pcentre = pc
                ll = [fraValidMaturity, fraInvalidMaturity]
                insert(ll, addHolCentres)
                ll = [validMaturity, invalidMaturity]
                #insert(ll, addCompounding)
                self.setAndTestEntity(p, '', maturityList, assertType, reverse=True)

    def testCompoundingMethod(self):
        """Test Compounding Method"""

        bs = BasisSwap()
        irs = IRS()

        validCMs = ['N','F','S']
        invalidCM = 'E'

        ## doesn't apply for rates :|
        for product in [bs, irs]:
            attr = 'Compounding Method' + (' 2' if product == bs else '')
            for validCM in validCMs:
                self.attrTest(product, attr, validCM, self.assertTrue)
            self.attrTest(product, attr, invalidCM, self.assertFalse)

    def testZeroCoupon(self):
        """Test Zero Coupon rules"""
        ## TODO: add variable notional support

        irs = IRS(('USD','1y',False))
        zc = IRS(('USD','1y',True))
        resetAttrs = [('Spread Over Index',0.0),
                      ('Has Float Stub', False)]

        cases = [(irs,'Spread Over Index',0.0,self.assertTrue),
                 (irs,'Spread Over Index',1.0,self.assertTrue),
                 (zc,'Spread Over Index',0.0,self.assertTrue),
                 (zc,'Spread Over Index',1.0,self.assertFalse),
                 (zc,'Has Float Stub',False,self.assertTrue),
                 (zc,'Has Float Stub',True,self.assertFalse)]

        for product,attr,value,assertType in cases:
            product.setAttributes(resetAttrs)
            self.attrTest(product, attr, value, assertType)

    def testStubs(self):
        """Test Stub rules"""

        irs = IRS(('JPY','2y'))
        ois = OIS()
        bs = BasisSwap()
        resetAttrs = [('Interp Index Tenor 1', '1m'),
                      ('Interp Index Tenor 2', '1m')]
        bsResetAttrs = [('Interp Index Tenor 1 2', '1m'),
                      ('Interp Index Tenor 2 2', '1m')]

        cases = [(irs,'Interp Index Tenor 1', '1m', self.assertTrue),
                 (irs,'Interp Index Tenor 2', '12m', self.assertFalse),
                 (bs,'Interp Index Tenor 1 2', '12m', self.assertFalse),
                 (bs,'Interp Index Tenor 2 2', '12m', self.assertFalse)]
        #for product in [irs,bs]:
        for product,attr,value,assertType in cases:
            product.setAttributes(resetAttrs)
            if product == bs.productType:
                product.setAttributes(bsResetAttrs)
            self.attrTest(product, attr, value, assertType,
                          extraParams={'Has Any Stub': True})

        ## test long stubs
        bs.setTemplateSelection(('EUR','2y'))
        freqs = {
            'Tenor': '2y1m',
            'Float Payment Freq': '1y',
            'Float Payment Freq 2': '1y',
            'Float Roll Freq': '1y',
            'Float Roll Freq 2': '1y',
            'Designated Maturity': '12m',
            'Designated Maturity 2': '12m',
            'Float Stub': 'Long',
            'Float Stub 2': 'Long',
        }
        self.attrTest(bs, 'Amortising', True,
                      self.assertTrue,
                      extraParams=freqs)

        ## test 1d stub
        ois.setTemplateSelection(('EUR','1y'))
        tradeDate = addBusinessDays(today(), 0, pretty=False)
        endDate = addBusinessDays(today(), 366, pretty=False)
        freqs = {
            'Fixed Payment Freq': '1y',
            'Start Date': tradeDate,
        }
        self.attrTest(ois, 'End Date', endDate,
                      self.assertTrue,
                      extraParams=freqs)

        ## reset irs and test split holiday centres
        irs.setTemplateSelection(('USD',))
        self.attrTest(irs, 'Front Back Stub', True, self.assertFalse)

    def testStartDateLimitationZC(self):
        """Test Start Date Limitation for Zero Coupon rules"""

        zc = IRS(('JPY','9y',True))

        datecases = [(datetime.datetime.strptime('30/12/2004', '%d/%m/%Y')),
                     (addBusinessDays(today(), 0, pretty=False))]
        for createDate in datecases:
            #endDate = addBusinessDays(createDate, 160, pretty=False)

            resetAttrs = [('Start Date', createDate),
                          ('Trade Date', createDate)]
            if createDate < datetime.datetime.strptime('01/01/2005', '%d/%m/%Y'):
                cases = [(zc,'Currency','JPY',self.assertFalse)]
            elif createDate >= datetime.datetime.strptime('01/01/2005', '%d/%m/%Y'):
                cases = [(zc,'Currency','JPY',self.assertTrue)]

            for product,attr,value,assertType in cases:
                product.setAttributes(resetAttrs)
                self.attrTest(product, attr, value, assertType)

    def _testCredit(self):
        """Test additionaly CDS Index/Matrix trade properties, this is
        an extention of the product test
        valid index/matrix source
        valid family index
        valid index
        valid reference entity
        traded rate mandatory
        """

    def testTenorDeprecations(self):
        """Test Deprications of Tenors for EURIBOR after 1st November"""

        irs = IRS(('EUR','1y'))
        bs = BasisSwap(('EUR','1y'))
        fra = FRA(('EUR','1y'))

        datecases = [(datetime.datetime.strptime('12/08/2013', '%d/%m/%Y')),
                     (addBusinessDays(today(), 30, pretty=False))]
        ent = pyscal.Entity('FRA', fw.factories)
        irsResetAttrs = [('Has Any Stub', True),
                      ('Interp Index Tenor 1 2', '1m'),
                      ('Interp Index Tenor 2 2', '1m'),
                      ('Floating Rate Index', 'EUR-EURIBOR-Reuters')]
        bsResetAttrs = [('Interp Index Tenor 1 2', '1m'),
                      ('Interp Index Tenor 2 2', '1m'),
                      ('Floating Rate Index', 'EUR-EURIBOR-Reuters'),
                      ('Floating Rate Index 2', 'EUR-EURIBOR-Reuters')]
        fraResetAttrs = [('Index Tenor 1', '1m'),
                      ('Index Tenor 2', '2m'),
                      ('Floating Rate Index', 'EUR-EURIBOR-Reuters')]
        globalCutoff = ent.evaluate('ServerFunction("GetGlobalAttribute", true, "EURIBORReutersDeprecationDate")')

        for createDate in datecases:
            endDate = addBusinessDays(createDate, 160, pretty=False)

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
                     (bs,'Interp Index Tenor 1 2', '3w', self.assertTrue),
                     (bs,'Interp Index Tenor 2 2', '5m', self.assertTrue),
                     (fra,'Index Tenor 1', '3w', self.assertTrue),
                     (fra,'Index Tenor 2', '7m', self.assertTrue)
                     ]
            elif createDate >= datetime.datetime.strptime(globalCutoff, '%d/%m/%Y'):
                cases = [(irs,'Interp Index Tenor 1', '3w', self.assertFalse),
                     (irs,'Interp Index Tenor 2', '7m', self.assertFalse),
                     (bs,'Interp Index Tenor 1 2', '4m', self.assertFalse),
                     (bs,'Interp Index Tenor 2 2', '7m', self.assertFalse),
                     (fra,'Index Tenor 1', '3w', self.assertFalse),
                     (fra,'Index Tenor 1', '5m', self.assertFalse)
                     ]


            #for product in [irs,bs]:
            for product,attr,value,assertType in cases:
                #product.setAttributes(setAttrs)
                if product == irs.productType:
                    product.setAttributes(irsResetAttrs)
                if product == bs.productType:
                    product.setAttributes(bsResetAttrs)
                if product == fra.productType:
                    product.setAttributes(fraResetAttrs)
                self.attrTest(product, attr, value, assertType,
                              extraParams=extraAttrs,
                              reverse=True)

    def testInflationLag(self):
        zcisValid = {
            'EUR': ['2m','3m','4m','5m','6m','7m','8m','9m','10m','11m','12m'],
            'GBP': ['2m','3m','4m','5m','6m','7m','8m','9m','10m','11m','12m'],
        }

        zcisInvalid = {
            'EUR': ['None','1m','13m'],
            'GBP': ['None','1m','13m'],
        }

        zcis = ZCIS()
        products = [
            (zcis,zcisValid,self.assertTrue),
            (zcis,zcisInvalid,self.assertFalse),
            ]

        for product, lags, assertType in products:
            self.setAndTestEntity(product,'Inflation Lag',lags,assertType)

    def testStartDate(self):
        validDate = datetime.date(2005,1,4)
        invalidDate = datetime.date(2004,12,31)
        zcisValid = { 'GBP': [{'Tenor': '50y','Start Date': validDate}]}
        zcisInvalid = {'GBP': [{'Tenor': '50y','Start Date': invalidDate}]}

        zcis = ZCIS()
        products = [
            (zcis,zcisValid,self.assertTrue),
            (zcis,zcisInvalid,self.assertFalse)
            ]

        for product,startDate,assertType in products:
            self.setAndTestEntity(product,'',startDate,assertType)

    def testFloatingRateIndex(self):
        validZCISIndices = {
            'GBP': ['UK-RPI'],
            'EUR': ['EUR-EXT-CPI','FRC-EXT-CPI']
        }

        invalidZCISIndices = {
            'EUR': ['EUR-AI-CPI','EUR-AI-R-CPI','BLG-HICP','DEM-CPI','ITL-BC-EXT-CPI','ITL-BC-INT-CPI','ITL-WC-INT-CPI','ITL-WC-EXT-CPI',
                    'ESP-CPI','ESP-HCPI','IRL-CPI']
        }

        zcis = ZCIS()
        products = [
            (zcis,validZCISIndices,self.assertTrue),
            (zcis,invalidZCISIndices,self.assertFalse)
        ]

        for product, index, assertType in products:
            self.setAndTestEntity(product,'Floating Rate Index',index,assertType)

if __name__ == "__main__":
    PyscalTestProgram()

