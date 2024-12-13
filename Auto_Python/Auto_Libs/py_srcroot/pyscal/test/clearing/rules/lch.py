
from pyscal.test.clearing.product import *
from pyscal.test.clearing.check import *
import copy

## class to evaluate arbitrary mark pascal code
class CheckRules(SetAndCheckEntity):

    rulebase = 'Clearing House LCH'
    chbic = 'LCH'
    clearingHouseData.update({
        'Intended Clearing House': chbic,
        'Client Clearing Deal': True,
        'Auto Send For Clearing': True
    })

    def testValidProduct(self):
        """Perform the actions to test the specific product"""
        print 'FIXME: IRS/Basis SGD/USD cases broken'
        valid = {
            IRS: [("AUD",), ("CAD",), ("CHF",), ("CZK",),
                  ("DKK",), ("EUR",), ("GBP",), ("HKD",),
                  ("HUF",), ("JPY",), ("NOK",), ("NZD",),
                  ("SEK",), ("PLN",), ("ZAR",)], # ("SGD",) ("USD",)
            BasisSwap: [("AUD",), ("CAD",), ("CHF",), ("CZK",),
                        ("DKK",), ("EUR",), ("GBP",), ("HKD",),
                        ("HUF",), ("JPY",), ("NOK",), ("NZD",),
                        ("SEK",), ("USD",), ("PLN",), ("ZAR",)], # ("SGD",)
            OIS: [("CAD",), ("CHF",), ("EUR",), ("GBP",), ("USD",)],
            FRA: [("CHF",), ("CZK",), ("DKK",), ("EUR",),
                  ("GBP",), ("HUF",), ("JPY",), ("NOK",),
                  ("PLN",), ("SEK",), ("USD",)],
            ZCIS: [('GBP',),('EUR',), ("USD",)],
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
            FRA: [("AUD",), ("KRW",), ("TWD",)],
            BasisSwap: [("KRW",), ("TWD",)],
            ZCIS: [("KRW",), ("TWD",)],
        }
        for product in invalid:
            self.checkProduct(product, invalid[product], self.assertFalse)

    def testDayCountFraction(self):
        """Check rules for standard and IMM rolls fixed/float day basis"""

        ## all fixed day count fractions are valid
        fixedDcfs = {
            'CAD': ['30/360','ACT/360','ACT/365.FIXED','ACT/ACT.ISDA','30E/360','30E/360.ISDA',
                    'ACT/365.ISDA','ACT/ACT.ISMA','ACT/ACT.ICMA','ACT/ACT.AFB'],
            'USD': ['30/360','ACT/360','ACT/365.FIXED','ACT/ACT.ISDA','30E/360','30E/360.ISDA',
                    'ACT/365.ISDA','ACT/ACT.ISMA','ACT/ACT.ICMA','ACT/ACT.AFB']
        }

        irs = IRS()
        self.setAndTestEntity(irs, 'Fixed Day Basis', fixedDcfs,
                              self.assertTrue,
                              extraParams={'Rolls Type':'Standard'})
        self.setAndTestEntity(irs, 'IMM Fixed Day Basis', fixedDcfs,
                              self.assertTrue,
                              extraParams={'Rolls Type':'IMM'})

        ## float day count fractions
        floatDcfs = {
            'GBP': ['ACT/365.FIXED'],
            'HUF': ['ACT/360'],
            'USD': ['ACT/360'],
        }
        invalidFloatDcfs = {
            'AUD': ['ACT/360'], 'CAD': ['ACT/360'],
            'GBP': ['ACT/360'],
        }

        irs,bs = IRS(),BasisSwap()
        products = [
            ## check valid and invalid holiday centres
            (irs, floatDcfs, self.assertTrue),
            (bs, floatDcfs, self.assertTrue),
            (bs, invalidFloatDcfs, self.assertFalse),
        ]
        for product, dcfs, assertType in products:
            self.setAndTestEntity(product, 'Float Day Basis', dcfs, assertType)

    def testHolidayCentres(self):
        """Test Index, Payment and Fixing Holiday Centres"""

        ## fixing days offset needs to be set for each floating rate index
        fri = {
            'AUD-BBR-BBSW': '0',
            'CAD-BA-CDOR': '-2',
            'CAD-CORRA-OIS-COMPOUND': 0,
            'CHF-LIBOR-BBA': '-2',
            'CHF-TOIS-OIS-COMPOUND': '-1',
            'CZK-PRIBOR-PRBO': '-2',
            'DKK-CIBOR-DKNA13': '0',
            'DKK-CIBOR2-DKNA13': '-2',
            'EUR-EONIA-OIS-COMPOUND': '0',
            'EUR-LIBOR-BBA': '-2',
            'EUR-EURIBOR-Reuters': '-2',
            'EUR-EURIBOR-Telerate': '-2',
            'GBP-LIBOR-BBA': '0',
            'GBP-WMBA-SONIA-COMPOUND': '0',
            'HKD-HIBOR-HIBOR=': '0',
            'HKD-HIBOR-HKAB': '0',
            'HKD-HIBOR-ISDC': '0',
            'HUF-BUBOR-Reuters': '-2',
            'JPY-LIBOR-BBA': '-2',
            'NOK-NIBOR-NIBR': '-2',
            'NZD-BBR-FRA': '0',
            'NZD-BBR-Telerate': '0',
            'SEK-STIBOR-SIDE': '-2',
            #FIXME 'SGD-SOR-Reuters': '-2',
            'USD-Federal Funds-H.15-OIS-COMPOUND': '0',
            'USD-LIBOR-BBA': '-2',
            'PLN-WIBOR-WIBO': '-2',
            'PLZ-WIBOR-WIBO': '-2',
            'ZAR-JIBAR-SAFEX': '0'
        }
        holidayCentres = {
            'AUD': [
                {'Floating Rate Index': 'AUD-BBR-BBSW', 'Fixing Holiday Centres': 'AUSY', 'Payment Holiday Centres': 'AUSY', 'Roll Holiday Centres': 'AUSY'},
                {'Floating Rate Index': 'AUD-BBR-BBSW', 'Fixing Holiday Centres': 'AUSY', 'Payment Holiday Centres': 'AUSY;GBLO', 'Roll Holiday Centres': 'AUSY;GBLO'},
                {'Floating Rate Index': 'AUD-BBR-BBSW', 'Fixing Holiday Centres': 'AUSY;GBLO', 'Payment Holiday Centres': 'AUSY;USNY', 'Roll Holiday Centres': 'AUSY;USNY'},
            ],
            'CAD': [
                {'Floating Rate Index': 'CAD-BA-CDOR', 'Fixing Holiday Centres': 'CATO', 'Payment Holiday Centres': 'CATO', 'Roll Holiday Centres': 'CATO'},
                {'Floating Rate Index': 'CAD-BA-CDOR', 'Fixing Holiday Centres': 'CATO', 'Payment Holiday Centres': 'CATO;GBLO', 'Roll Holiday Centres': 'CATO;GBLO'},
                {'Floating Rate Index': 'CAD-BA-CDOR', 'Fixing Holiday Centres': 'CATO;GBLO', 'Payment Holiday Centres': 'CATO;USNY', 'Roll Holiday Centres': 'CATO;USNY'},
            ],
            'CHF': [
                {'Floating Rate Index': 'CHF-LIBOR-BBA', 'Fixing Holiday Centres': 'GBLO', 'Payment Holiday Centres': 'CHZU', 'Roll Holiday Centres': 'CHZU'},
                {'Floating Rate Index': 'CHF-LIBOR-BBA', 'Fixing Holiday Centres': 'CHZU;GBLO', 'Payment Holiday Centres': 'CHZU;GBLO', 'Roll Holiday Centres': 'CHZU;GBLO'},
                {'Floating Rate Index': 'CHF-LIBOR-BBA', 'Fixing Holiday Centres': 'CHZU;GBLO', 'Payment Holiday Centres': 'CHZU;USNY', 'Roll Holiday Centres': 'CHZU;USNY'},
            ],
            'CZK': [
                {'Fixing Holiday Centres': 'CZPR', 'Payment Holiday Centres': 'CZPR', 'Roll Holiday Centres': 'CZPR'},
                {'Fixing Holiday Centres': 'CZPR', 'Payment Holiday Centres': 'CZPR;GBLO', 'Roll Holiday Centres': 'CZPR;GBLO'},
                {'Fixing Holiday Centres': 'CZPR;GBLO', 'Payment Holiday Centres': 'CZPR', 'Roll Holiday Centres': 'CZPR'},
            ],
            'DKK': [
                {'Floating Rate Index': 'DKK-CIBOR2-DKNA13', 'Fixing Holiday Centres': 'DKCO', 'Payment Holiday Centres': 'DKCO', 'Roll Holiday Centres': 'DKCO'},
                {'Floating Rate Index': 'DKK-CIBOR2-DKNA13', 'Fixing Holiday Centres': 'DKCO', 'Payment Holiday Centres': 'DKCO;GBLO', 'Roll Holiday Centres': 'DKCO;GBLO'},
                {'Floating Rate Index': 'DKK-CIBOR2-DKNA13', 'Fixing Holiday Centres': 'DKCO;GBLO', 'Payment Holiday Centres': 'DKCO;CZPR', 'Roll Holiday Centres': 'DKCO;CZPR'},
            ],
            'EUR': [
                {'Fixing Holiday Centres': 'EUTA', 'Payment Holiday Centres': 'EUTA', 'Roll Holiday Centres': 'EUTA'},
                {'Fixing Holiday Centres': 'EUTA', 'Payment Holiday Centres': 'EUTA;GBLO', 'Roll Holiday Centres': 'EUTA;GBLO'},
                {'Fixing Holiday Centres': 'EUTA;GBLO', 'Payment Holiday Centres': 'EUTA;DKCO', 'Roll Holiday Centres': 'EUTA;DKCO'},
            ],
            'GBP': [
                {'Fixing Holiday Centres': 'GBLO', 'Payment Holiday Centres': 'GBLO', 'Roll Holiday Centres': 'GBLO'},
                {'Fixing Holiday Centres': 'GBLO', 'Payment Holiday Centres': 'GBLO;USNY', 'Roll Holiday Centres': 'GBLO;USNY'},
                {'Fixing Holiday Centres': 'GBLO;EUTA', 'Payment Holiday Centres': 'GBLO;EUTA', 'Roll Holiday Centres': 'GBLO;EUTA'},
            ],
            'HKD': [
                {'Fixing Holiday Centres': 'HKHK', 'Payment Holiday Centres': 'HKHK', 'Roll Holiday Centres': 'HKHK'},
                {'Fixing Holiday Centres': 'HKHK', 'Payment Holiday Centres': 'HKHK;GBLO', 'Roll Holiday Centres': 'HKHK;GBLO'},
                {'Fixing Holiday Centres': 'HKHK;GBLO', 'Payment Holiday Centres': 'HKHK;EUTA', 'Roll Holiday Centres': 'HKHK;EUTA'},
            ],
            'HUF': [
                {'Fixing Holiday Centres': 'HUBU', 'Payment Holiday Centres': 'HUBU', 'Roll Holiday Centres': 'HUBU'},
                {'Fixing Holiday Centres': 'HUBU', 'Payment Holiday Centres': 'HUBU;GBLO', 'Roll Holiday Centres': 'HUBU;GBLO'},
                {'Fixing Holiday Centres': 'HUBU;GBLO', 'Payment Holiday Centres': 'HUBU;HKHK', 'Roll Holiday Centres': 'HUBU;HKHK'},
            ],
            'JPY': [
                {'Fixing Holiday Centres': 'JPTO;GBLO', 'Payment Holiday Centres': 'JPTO', 'Roll Holiday Centres': 'JPTO'},
                {'Fixing Holiday Centres': 'JPTO;GBLO', 'Payment Holiday Centres': 'JPTO;GBLO', 'Roll Holiday Centres': 'JPTO;GBLO'},
                {'Fixing Holiday Centres': 'GBLO', 'Payment Holiday Centres': 'JPTO;HUBU', 'Roll Holiday Centres': 'JPTO;HUBU'},
            ],
            'NOK': [
                {'Fixing Holiday Centres': 'NOOS', 'Payment Holiday Centres': 'NOOS', 'Roll Holiday Centres': 'NOOS'},
                {'Fixing Holiday Centres': 'NOOS', 'Payment Holiday Centres': 'NOOS;GBLO', 'Roll Holiday Centres': 'NOOS;GBLO'},
                {'Fixing Holiday Centres': 'NOOS;GBLO', 'Payment Holiday Centres': 'NOOS;JPTO', 'Roll Holiday Centres': 'NOOS;JPTO'}
            ],
            'NZD': [
                {'Fixing Holiday Centres': 'NZWE', 'Payment Holiday Centres': 'NZAU', 'Roll Holiday Centres': 'NZAU'},
                {'Fixing Holiday Centres': 'NZWE', 'Payment Holiday Centres': 'NZAU;GBLO', 'Roll Holiday Centres': 'NZAU;GBLO'},
                {'Fixing Holiday Centres': 'NZWE;GBLO', 'Payment Holiday Centres': 'NZAU;NOOS', 'Roll Holiday Centres': 'NZAU;NOOS'},
            ],
            'SEK': [
                {'Fixing Holiday Centres': 'SEST', 'Payment Holiday Centres': 'SEST', 'Roll Holiday Centres': 'SEST'},
                {'Fixing Holiday Centres': 'SEST', 'Payment Holiday Centres': 'SEST;GBLO', 'Roll Holiday Centres': 'SEST;GBLO'},
                {'Fixing Holiday Centres': 'SEST;GBLO', 'Payment Holiday Centres': 'SEST;NZAU', 'Roll Holiday Centres': 'SEST;NZAU'},
            ],
#FIXME
#            'SGD': [
#                {'Fixing Holiday Centres': 'SGSI', 'Payment Holiday Centres': 'SGSI', 'Roll Holiday Centres': 'SGSI'},
#                {'Fixing Holiday Centres': 'SGSI', 'Payment Holiday Centres': 'SGSI;GBLO', 'Roll Holiday Centres': 'SGSI;GBLO'},
#                {'Fixing Holiday Centres': 'SGSI;GBLO', 'Payment Holiday Centres': 'SGSI;SEST', 'Roll Holiday Centres': 'SGSI;SEST'},
#            ],
            'USD': [
                {'Floating Rate Index': 'USD-LIBOR-BBA', 'Fixing Holiday Centres': 'GBLO', 'Payment Holiday Centres': 'USNY;NZAU;GBLO', 'Roll Holiday Centres': 'USNY;NZAU;GBLO'},
                {'Floating Rate Index': 'USD-LIBOR-BBA', 'Fixing Holiday Centres': 'GBLO', 'Payment Holiday Centres': 'USNY;GBLO', 'Roll Holiday Centres': 'USNY;GBLO'},
                {'Floating Rate Index': 'USD-LIBOR-BBA', 'Fixing Holiday Centres': 'USNY;GBLO', 'Payment Holiday Centres': 'USNY;SGSI', 'Roll Holiday Centres': 'USNY;SGSI'},
            ],
            'PLN': [
                {'Fixing Holiday Centres': 'PLWA', 'Payment Holiday Centres': 'PLWA', 'Roll Holiday Centres': 'PLWA'},
                {'Fixing Holiday Centres': 'PLWA', 'Payment Holiday Centres': 'PLWA;GBLO', 'Roll Holiday Centres': 'PLWA;GBLO'},
                {'Fixing Holiday Centres': 'PLWA;GBLO', 'Payment Holiday Centres': 'PLWA;USNY', 'Roll Holiday Centres': 'PLWA;USNY'},
            ],
            'ZAR': [
                {'Fixing Holiday Centres': 'ZAJO', 'Payment Holiday Centres': 'ZAJO', 'Roll Holiday Centres': 'ZAJO'},
                {'Fixing Holiday Centres': 'ZAJO', 'Payment Holiday Centres': 'ZAJO;GBLO', 'Roll Holiday Centres': 'ZAJO;GBLO'},
                {'Fixing Holiday Centres': 'ZAJO;GBLO', 'Payment Holiday Centres': 'ZAJO;PLWA', 'Roll Holiday Centres': 'ZAJO;PLWA'},
            ],
        }
        invalidFixedHolidayCentres = {
            'AUD': [
                {'Fixing Holiday Centres': 'AUSY', 'Fixed Payment Holiday Centres': 'GBLO', 'Fixed Roll Holiday Centres': 'AUSY'},
                {'Fixing Holiday Centres': 'AUSY', 'Fixed Payment Holiday Centres': 'AUSY;TRAN', 'Fixed Roll Holiday Centres': 'AUSY;TRAN'},
            ],
            'CAD': [
                {'Fixing Holiday Centres': 'CATO', 'Fixed Payment Holiday Centres': 'GBLO', 'Fixed Roll Holiday Centres': 'CATO'},
                {'Fixing Holiday Centres': 'CATO', 'Fixed Payment Holiday Centres': 'CATO;TRAN', 'Fixed Roll Holiday Centres': 'CATO;TRAN'},
            ],
            'CHF': [
                {'Fixing Holiday Centres': 'GBLO', 'Fixed Payment Holiday Centres': 'GBLO', 'Fixed Roll Holiday Centres': 'CHZU'},
                {'Fixing Holiday Centres': 'CHZU;GBLO', 'Fixed Payment Holiday Centres': 'CHZU;TRAN', 'Fixed Roll Holiday Centres': 'CHZU;TRAN'},
            ],
            'DKK': [
                {'Fixing Holiday Centres': 'DKCO', 'Fixed Payment Holiday Centres': 'GBLO', 'Fixed Roll Holiday Centres': 'DKCO'},
                {'Fixing Holiday Centres': 'DKCO;GBLO', 'Fixed Payment Holiday Centres': 'DKCO;TRAN', 'Fixed Roll Holiday Centres': 'DKCO;TRAN'},
            ],
            'EUR': [
                {'Fixing Holiday Centres': 'EUTA', 'Fixed Payment Holiday Centres': 'GBLO', 'Fixed Roll Holiday Centres': 'EUTA'},
                {'Fixing Holiday Centres': 'EUTA', 'Fixed Payment Holiday Centres': 'EUTA;TRAN', 'Fixed Roll Holiday Centres': 'EUTA;TRAN'},
            ],
            'GBP': [
                {'Fixing Holiday Centres': 'GBLO', 'Fixed Payment Holiday Centres': 'USNY', 'Fixed Roll Holiday Centres': 'GBLO'},
                {'Fixing Holiday Centres': 'GBLO', 'Fixed Payment Holiday Centres': 'GBLO;TRAN', 'Fixed Roll Holiday Centres': 'GBLO;TRAN'},
            ],
            'JPY': [
                {'Fixing Holiday Centres': 'JPTO;GBLO', 'Fixed Payment Holiday Centres': 'GBLO', 'Fixed Roll Holiday Centres': 'JPTO'},
                {'Fixing Holiday Centres': 'JPTO;GBLO', 'Fixed Payment Holiday Centres': 'JPTO;TRAN', 'Fixed Roll Holiday Centres': 'JPTO;TRAN'},
            ],
            'NOK': [
                {'Fixing Holiday Centres': 'NOOS', 'Fixed Payment Holiday Centres': 'GBLO', 'Fixed Roll Holiday Centres': 'NOOS'},
                {'Fixing Holiday Centres': 'NOOS;GBLO', 'Fixed Payment Holiday Centres': 'NOOS;TRAN', 'Fixed Roll Holiday Centres': 'NOOS;TRAN'},
            ],
            'SEK': [
                {'Fixing Holiday Centres': 'SEST', 'Fixed Payment Holiday Centres': 'GBLO', 'Fixed Roll Holiday Centres': 'SEST'},
                {'Fixing Holiday Centres': 'SEST;GBLO', 'Fixed Payment Holiday Centres': 'SEST;TRAN', 'Fixed Roll Holiday Centres': 'SEST;TRAN'},
            ],
            'USD': [
                {'Fixing Holiday Centres': 'GBLO', 'Fixed Payment Holiday Centres': 'GBLO', 'Fixed Roll Holiday Centres': 'USNY'},
                {'Fixing Holiday Centres': 'GBLO', 'Fixed Payment Holiday Centres': 'USNY;TRAN', 'Fixed Roll Holiday Centres': 'USNY;TRAN'},
            ],
        }
        oisHolidayCentres = {
            'CAD': [
                {'Floating Rate Index': 'CAD-CORRA-OIS-COMPOUND', 'Fixing Holiday Centres': 'CATO', 'Payment Holiday Centres': 'CATO', 'Roll Holiday Centres': 'CATO'},
                {'Floating Rate Index': 'CAD-CORRA-OIS-COMPOUND', 'Fixing Holiday Centres': 'CATO;GBLO', 'Payment Holiday Centres': 'CATO;GBLO', 'Roll Holiday Centres': 'CATO;GBLO'},
                {'Floating Rate Index': 'CAD-CORRA-OIS-COMPOUND', 'Fixing Holiday Centres': 'CATO;GBLO', 'Payment Holiday Centres': 'CATO', 'Roll Holiday Centres': 'CATO'},
            ],
            'CHF': [
                {'Floating Rate Index': 'CHF-TOIS-OIS-COMPOUND', 'Fixing Holiday Centres': 'CHZU', 'Payment Holiday Centres': 'CHZU;USNY', 'Roll Holiday Centres': 'CHZU;USNY'},
                {'Floating Rate Index': 'CHF-TOIS-OIS-COMPOUND', 'Fixing Holiday Centres': 'CHZU', 'Payment Holiday Centres': 'CHZU;CATO', 'Roll Holiday Centres': 'CHZU;CATO'},
                {'Floating Rate Index': 'CHF-TOIS-OIS-COMPOUND', 'Fixing Holiday Centres': 'CHZU;GBLO', 'Payment Holiday Centres': 'CHZU', 'Roll Holiday Centres': 'CHZU'},
            ],
            'USD': [
                {'Floating Rate Index': 'USD-Federal Funds-H.15-OIS-COMPOUND', 'Fixing Holiday Centres': 'USNY', 'Payment Holiday Centres': 'USNY;NZAU;GBLO', 'Roll Holiday Centres': 'USNY;NZAU;GBLO'},
                {'Floating Rate Index': 'USD-Federal Funds-H.15-OIS-COMPOUND', 'Fixing Holiday Centres': 'USNY', 'Payment Holiday Centres': 'USNY;GBLO', 'Roll Holiday Centres': 'USNY;GBLO'},
                {'Floating Rate Index': 'USD-Federal Funds-H.15-OIS-COMPOUND', 'Fixing Holiday Centres': 'USNY;GBLO', 'Payment Holiday Centres': 'USNY;SEST', 'Roll Holiday Centres': 'USNY;SEST'},
            ]
        }
        invalidHolidayCentres = {
            'AUD': [
            ],
                        'CAD': [
                        ],
                        'CHF': [
                        ],
                        'CZK': [
                        ],
                        'DKK': [
                        ],
            'EUR': [
                {'Fixing Holiday Centres': 'AUSY', 'Payment Holiday Centres': 'EUTA', 'Roll Holiday Centres': 'EUTA'},
                {'Fixing Holiday Centres': 'EUTA', 'Payment Holiday Centres': 'USNY', 'Roll Holiday Centres': 'GBLO'},
                {'Fixing Holiday Centres': 'EUTA', 'Payment Holiday Centres': 'USNY', 'Roll Holiday Centres': 'EUTA'},
            ],
                        'GBP': [
                        ],
                        'HKD': [
                        ],
                        'HUF': [
                        ],
                        'JPY': [
                        ],
                        'NOK': [
                        ],
                        'NZD': [
                        ],
                        'SEK': [
                        ],
                        'SGD': [
                        ],
                        'USD': [
                        ],
                        'PLN': [
                        ],
                        'ZAR': [
                        ],
        }
        diffRollPaymentCentres = {
            'EUR': [
                {'Fixing Holiday Centres': 'EUTA', 'Payment Holiday Centres': 'EUTA', 'Roll Holiday Centres': 'GBLO'},
                {'Fixing Holiday Centres': 'EUTA', 'Payment Holiday Centres': 'EUTA;GBLO', 'Roll Holiday Centres': 'EUTA'},
                {'Fixing Holiday Centres': 'EUTA', 'Payment Holiday Centres': 'EUTA', 'Roll Holiday Centres': 'USNY'},
            ]
        }

        ## The following creates holiday centre dicts specific to OIS and FRA
        ## OIS
        oisCurrencies = ['EUR', 'GBP', 'USD']
        ## add 'oisCurrencies' to centres to test
        oisHolidayCentres.update(
            copy.deepcopy(
                slicedict(holidayCentres, oisCurrencies)
            )
        )
        oisInvalidHolidayCentres = slicedict(invalidHolidayCentres, oisCurrencies)
        oisDiffRollPaymentCentres = slicedict(diffRollPaymentCentres, oisCurrencies)
        oisInvalidHolidayCentres = copy.deepcopy(oisInvalidHolidayCentres)
        ## set Fixing days offset for OIS indices
        for holidayCentresList in [oisHolidayCentres,
                                   oisInvalidHolidayCentres,
                                   oisDiffRollPaymentCentres]:
            for k in holidayCentresList:
                for d in holidayCentresList[k]:
                    try:
                        d['Fixing Days Offset'] = fri[d['Floating Rate Index']]
                    except KeyError:
                        pass

        ## FRA
        fraCurrencies = ['CHF', 'CZK', 'DKK', 'EUR', 'GBP', 'HUF',
                         'JPY', 'NOK', 'PLN', 'SEK', 'USD']
        fraHolidayCentres = slicedict(holidayCentres, fraCurrencies)
        fraInvalidHolidayCentres = slicedict(invalidHolidayCentres, fraCurrencies)
        ## delete 'Roll Holiday Centres'
        fraHolidayCentres = copy.deepcopy(fraHolidayCentres)
        fraInvalidHolidayCentres = copy.deepcopy(fraInvalidHolidayCentres)
        for holidayCentresList in [fraHolidayCentres,
                                   fraInvalidHolidayCentres]:
            for k in holidayCentresList:
                for d in holidayCentresList[k]:
                    del d['Roll Holiday Centres']

        irs,bs,ois,fra = IRS(),BasisSwap(),OIS(),FRA()
        products = [
            ## check valid and invalid holiday centres
            (irs, holidayCentres, self.assertTrue),
            (irs, invalidHolidayCentres, self.assertFalse),
            (bs, holidayCentres, self.assertTrue),
            (bs, invalidHolidayCentres, self.assertFalse),
            (ois, oisHolidayCentres, self.assertTrue),
            (ois, oisInvalidHolidayCentres, self.assertFalse),
            (fra, fraHolidayCentres, self.assertTrue),
            (fra, fraInvalidHolidayCentres, self.assertFalse),
            ## test different roll and payment holiday centres
            (irs, diffRollPaymentCentres, self.assertFalse),
            (ois, oisDiffRollPaymentCentres, self.assertFalse),
        ]
        for product, centres, assertType in products:
            self.setAndTestEntity(product, '', centres, assertType)

        ### reset irs and test split holiday centres
        #irs.setTemplateSelection(('USD',))
        #self.attrTest(irs, 'Split Holiday Centres', True, self.assertTrue)

        ### munge the holiday centres data for the fixed leg
        #for currency in holidayCentres:
        #    for item in holidayCentres[currency]:
        #        ## use split centre
        #        for centre in item.keys():
        #            ## fixing centres aren't split
        #            if 'Payment' in centre or 'Roll' in centre:
        #                item['Fixed '+centre] = item.pop(centre)

        ### run same tests again
        #self.setAndTestEntity(irs, '', holidayCentres,
        #                      self.assertTrue,
        #                      extraParams={'Split Holiday Centres':True})
        ### all centres are valid, so can't test this unless that changes
        #self.setAndTestEntity(irs, '', invalidFixedHolidayCentres,
        #                      self.assertFalse,
        #                      extraParams={'Split Holiday Centres':True})

    def testTermDates(self):
        """Test term date rules.
        Rules tested:
            rule: Minimum Term
            rule: Maximum Term
            rule: Minimum Residual Term
            rule: Maximum Residual Term
            rule: FRA Maximum Term

            rule: No Future Adjust Fixed Start
        """
        print 'Test testTermDates broken'
        ## lags
        currencySettlementLag = {
            'EUR': 1,'GBP': 1,'USD': 1,
            'CHF': 2,'CZK': 2,'DKK': 2,
            'JPY': 2,'HUF': 2,'NOK': 2,
            'PLN': 2,'SEK': 2
        }
        shortFixingDays = {
            FRA: {0: ['GBP-LIBOR-BBA'],
                  -2: ['CHF-LIBOR-BBA','CZK-PRIBOR-PRBO','DKK-CIBOR2-DKNA13',
                       'EUR-LIBOR-BBA','EUR-EURIBOR-Reuters','HUF-BUBOR-Reuters','JPY-LIBOR-BBA',
                       'NOK-NIBOR-NIBR','PLN-WIBOR-WIBO','SEK-STIBOR-SIDE','USD-LIBOR-BBA']},
            OIS: {0: ['CAD-BA-CDOR','CAD-CORRA-OIS-COMPOUND','EUR-EONIA-OIS-COMPOUND',
                      'GBP-LIBOR-BBA','GBP-WMBA-SONIA-COMPOUND',#'JPY-TONA-OIS-COMPOUND',
                      'USD-Federal Funds-H.15-OIS-COMPOUND'],
                  -1: ['CHF-TOIS-OIS-COMPOUND']}
        }
        ## terms
        shortMinTerms = {
            IRS: {28: ['AUD','CAD','CHF','CZK','DKK','EUR','GBP','HKD','HUF',
                       'JPY','NOK','NZD','SEK','USD','PLN', 'ZAR']}, # FIXME: SGD
            BasisSwap: {28: ['AUD','CAD','CHF','CZK','DKK','EUR','GBP','HKD','HUF',
                             'JPY','NOK','NZD','SEK','USD','PLN', 'ZAR']}, # FIXME: SGD
            OIS: {7: ['CAD', 'CHF', 'EUR', 'GBP', 'USD']},
            FRA: {3: ['CHF','CZK','DKK','EUR','GBP','HUF','JPY','NOK','PLN','SEK','USD']}
        }
        shortMaxTerms = {
            FRA: {375: ['CHF','CZK','DKK','EUR','GBP','HUF','JPY','NOK','PLN','SEK','USD']}
        }
        ## min resid term overlaps with min term, so dont these here
        shortMinResidTerms = {
            IRS: {2: ['CAD', 'EUR', 'GBP', 'USD'],
                  3: ['AUD', 'CHF', 'CZK', 'DKK', 'HKD',
                      'HUF', 'JPY', 'NOK', 'NZD', 'PLN',
                      'SEK', 'ZAR']}, # FIXME: SGD
            BasisSwap: {2: ['CAD', 'EUR', 'GBP', 'USD'],
                        3: ['AUD', 'CHF', 'CZK', 'DKK', 'HKD',
                            'HUF', 'JPY', 'NOK', 'NZD', 'PLN',
                             'SEK', 'ZAR']}, # FIXME: SGD
            OIS: {3: ['CAD']}#,'JPY']},
            ### FRA min resid term overlaps with min term, so dont test these here
            #FRA: {2: ['EUR', 'GBP', 'USD'],
            #      3: ['CHF', 'CZK', 'DKK', 'JPY',
            #          'HUF', 'NOK', 'PLN', 'SEK']}
        }
        shortMaxResidTerms = {
            IRS: {18275: [ 'EUR', 'GBP', 'USD'],
                  14620: ['JPY'],
                  10970: ['AUD', 'CAD', 'CHF', 'SEK'],
                  5495: ['NZD'],
                  3670: ['CZK', 'DKK', 'HKD', 'HUF', 'NOK', 'PLN', 'ZAR']}, # FIXME SGD
            OIS: {10970: ['GBP', 'EUR', 'USD'],
                  #3670: ['JPY'],
                  750: ['CAD', 'CHF']},
            ZCIS: {10965: ['EUR', 'USD'],
                   18275: ['GBP']}
            ### FRA max resid term overlaps with max term, so these are ignored :/
            #FRA: {1105: ['EUR', 'GBP', 'JPY', 'USD'],
            #      740: ['CHF', 'CZK', 'DKK', 'HUF', 'NOK', 'PLN', 'SEK']},
        }

        ## invert inner map so currency is key with current key as its value
        minTerms = invertMapList(shortMinTerms)
        maxTerms = invertMapList(shortMaxTerms)
        minResidTerms = invertMapList(shortMinResidTerms)
        maxResidTerms = invertMapList(shortMaxResidTerms)
        fixingDays = invertMapList(shortFixingDays)

        ## test min, max, residual term dates
        #for termList,delta,fixingLag,setStartDate in [(minTerms,-1,currencySettlementLag,0),
        #                                              (maxTerms, 1,currencySettlementLag,0),
        #                                              (minResidTerms, -1, None, 28),
        #                                              (maxResidTerms, 1, None,0)]:
            #self.setAndTestTerms(termList, delta,
            #                     fixingLag=currencySettlementLag,
            #                     setStartDate=setStartDate)

    def testDateLags(self):
        """Test FRA term date lag rules.
        Rules tested:
            rule: FRA Fixing Date
            rule: FRA Value Date

            rule: FRA Value Date - Today greater than or equal to Minimum Time to Settlement
            """
        fraSettlementLags = {
            'GBP': 0,
            'EUR': 1,'USD': 1,
            'CHF': 2,'CZK': 2,'DKK': 2,'HUF': 2,
            'NOK': 2,'PLN': 2,'SEK': 2,
            'JPY': 2
        }
        shortPaymentLags = {
            OIS: {0: ['GBP'],
                  1: ['CAD', 'EUR'],
                  2: ['USD', 'CHF']},
            IRS: {0: ['AUD','CAD','CHF','CZK','DKK','EUR','GBP','HKD','HUF',
                       'JPY','NOK','NZD','SEK','USD','PLN', 'ZAR']}, # FIXME: SGD
            BasisSwap: {0: ['AUD','CAD','CHF','CZK','DKK','EUR','GBP','HKD','HUF',
                       'JPY','NOK','NZD','SEK','USD','PLN', 'ZAR']}, # FIXME: SGD
        }
        fraSettlementLag = {
            'EUR': 2,'GBP': 2,'USD': 2,
            'CHF': 3,'CZK': 3,'DKK': 3,
            'JPY': 3,'HUF': 3,'NOK': 3,
            'PLN': 3,'SEK': 3
        }
        shortFixingDays = {
            FRA: {0: ['GBP-LIBOR-BBA'],
                  -2: ['CHF-LIBOR-BBA','CZK-PRIBOR-PRBO','DKK-CIBOR2-DKNA13',
                       'EUR-LIBOR-BBA','EUR-EURIBOR-Reuters','HUF-BUBOR-Reuters','JPY-LIBOR-BBA',
                       'NOK-NIBOR-NIBR','PLN-WIBOR-WIBO','SEK-STIBOR-SIDE','USD-LIBOR-BBA']},
            OIS: {0: ['CAD-CORRA-OIS-COMPOUND','EUR-EONIA-OIS-COMPOUND','GBP-LIBOR-BBA',
                      'GBP-WMBA-SONIA-COMPOUND',#'JPY-TONA-OIS-COMPOUND',
                      'USD-Federal Funds-H.15-OIS-COMPOUND'],
                  -1: ['CHF-TOIS-OIS-COMPOUND']}
        }
        irsShortFixingDays = {
            ## IRS -10 > offset > 0
            IRS: {-10: ['AUD-BBR-BBSW','CAD-BA-CDOR','CHF-LIBOR-BBA',
                        'CZK-PRIBOR-PRBO','DKK-CIBOR-DKNA13','DKK-CIBOR2-DKNA13','EUR-LIBOR-BBA',
                        'EUR-EURIBOR-Reuters','EUR-EURIBOR-Telerate','GBP-LIBOR-BBA','HKD-HIBOR-HIBOR=',
                        'HKD-HIBOR-HKAB','HKD-HIBOR-ISDC','HUF-BUBOR-Reuters','JPY-LIBOR-BBA',
                        'NOK-NIBOR-NIBR','NZD-BBR-FRA','NZD-BBR-Telerate','PLN-WIBOR-WIBO',
                        #'PLZ-WIBOR-WIBO',
                        'SEK-STIBOR-SIDE','SGD-SOR-Reuters','USD-LIBOR-BBA',
                        'ZAR-JIBAR-SAFEX']},
        }
        paymentLags = invertMapList(shortPaymentLags)
        fixingDays = invertMapList(shortFixingDays)
        irsFixingDays = invertMapList(irsShortFixingDays)

        tradeDate = addBusinessDays(today(), 0, pretty=False)

        ## test value date
        product = FRA()
        for currency in fraSettlementLags:
            ## reset the entity
            product.setTemplateSelection((currency,))
            ## fixing date
            goodFixingDate = addBusinessDays(tradeDate, fraSettlementLags[currency])
            self.attrTest(product, 'Fixing Date', goodFixingDate, self.assertTrue)
            startLag = fraSettlementLags[currency] + fraSettlementLag[currency]
            self.attrTest(product, 'Start Date', addBusinessDays(tradeDate, startLag),
                          self.assertTrue, extraParams={'Fixing Date':goodFixingDate})
            ## negative tests
            badFixingDate = addBusinessDays(tradeDate, fraSettlementLags[currency]-1,
                                            businessDays=False)
            self.attrTest(product, 'Fixing Date', badFixingDate, self.assertFalse)
            self.attrTest(product, 'Start Date', addBusinessDays(tradeDate, startLag),
                          self.assertFalse, extraParams={'Fixing Date':badFixingDate})

        ## test payment lag, fixing days offset
        for productType in paymentLags:
            product = productType()
            ## make the list suitable for setAndTestEntity, ie {currency: [val]}
            l = dict([(k,[v]) for k,v in paymentLags[productType].iteritems()])
            self.setAndTestEntity(product, 'Payment Lag', l, self.assertTrue)
            l = dict([(k,[v+1]) for k,v in paymentLags[productType].iteritems()])
            self.setAndTestEntity(product, 'Payment Lag', l,  self.assertFalse)

        ## TODO: the index needs to be passed so this needs to be done like this, fix it
        for listType, attrName in [(fixingDays,'Fixing Days Offset')]:
            for productType in listType:
                product = productType()
                for index,value in listType[productType].iteritems():
                    ## get index from index
                    self.setAndTestEntity(product, attrName, {index[:3]: [value]},
                                          self.assertTrue,
                                          extraParams={'Floating Rate Index':index})
                    self.setAndTestEntity(product, attrName, {index[:3]: [value+1]},
                                          self.assertFalse,
                                          extraParams={'Floating Rate Index':index})

        ## TODO: the index needs to be passed so this needs to be done like this, fix it
        for listType, attrName in [(irsFixingDays,'Fixing Days Offset')]:
            for productType in listType:
                product = productType()
                for currency,value in listType[productType].iteritems():
                    if 'SGD' in currency:
                        continue # FIXME
                    ## get currency from index
                    ## test -10 - 0 is valid
                    ## TODO: this should probably use attrTest
                    self.setAndTestEntity(product, attrName, {currency[:3]: [0]},
                                          self.assertTrue,
                                          extraParams={'Floating Rate Index':currency})
                    self.setAndTestEntity(product, attrName, {currency[:3]: [value]},
                                          self.assertTrue,
                                          extraParams={'Floating Rate Index':currency})
                    self.setAndTestEntity(product, attrName, {currency[:3]: [1]},
                                          self.assertFalse,
                                          extraParams={'Floating Rate Index':currency})
                    self.setAndTestEntity(product, attrName, {currency[:3]: [value-1]},
                                          self.assertFalse,
                                          extraParams={'Floating Rate Index':currency})

    def testAdditionalPayments(self):
        """Test additional payment rules
            Additional Payments
                LCH rates 2 additional payments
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
        ois = OIS()
        fra = FRA()
        ## test old trades
        holidayCalendar = g_factories.typeFactory.GetCalendarForCurrency('USD;GBP')

        ## test we can only have 2 addl payments for rates and credit
        ## test old trades
        tradeDate = pyscal.util.AddBusinessDays(holidayCalendar, today(), -7)
        date0 = pyscal.util.AddBusinessDays(holidayCalendar, tradeDate, 0) ## good date
        date1 = pyscal.util.AddBusinessDays(holidayCalendar, tradeDate, 1) ## next business day = 1 for USD
        date2 = pyscal.util.AddBusinessDays(holidayCalendar,tradeDate, 5) ## good date
        date3 = pyscal.util.AddBusinessDays(holidayCalendar,tradeDate, 10) ## good date
        date4 = pyscal.util.AddBusinessDays(holidayCalendar,tradeDate, 5000) ## bad date
        endDate = pyscal.util.AddBusinessDays(holidayCalendar,tradeDate, 50)
        cases = [
            ## 1 add'l payment
            ([1], [date3], self.assertTrue),
            ([4], [date2], self.assertTrue),
            ([1], [date0], self.assertTrue),
            ([6], [date4], self.assertFalse),
            ## 2 add'l payments
            ([4, 5], [date1, date3], self.assertTrue),
            ([1, 2], [date3, date1], self.assertTrue),
            ([1, 4], [date1, date2], self.assertTrue),
            ([3, 5], [date1, date4], self.assertFalse),
            ([3, 5], [date3, date4], self.assertFalse),
            ([2, 4], [date2, date4], self.assertFalse),
            ## 3 add'l payments
            ([1, 4, 5], [date1, date2, date3], self.assertTrue),
            ## 6 add'l payments
            ([1,2,3,4,5,6], [date1, date1, date1, date2, date2, date2], self.assertTrue),
        ]
        ## test combinations of additional payments
        for product in [irs, bs, fra]:
            for nums, dates, assertType in cases:
                resetPayments(product)
                extraParams = []
                for payment,date in zip(nums,dates):
                    extraParams.append(('Additional Payment %d'%payment, True))
                    extraParams.append(("Add'l Payment %d Date"%payment, date))
                self.attrTest(product, 'Trade Date', tradeDate,
                              assertType,
                              extraParams=extraParams)

            ## test additional payment holiday centres
            centres = 'USNY'
            invalidCentres = 'USNY;SGSI'
            resetPayments(product)
            self.attrTest(product, 'Trade Date', tradeDate, self.assertTrue,
                          extraParams=[('Additional Payment 5', True),
                                       ("Add'l Payment 5 Date", date1),
                                       ("Add'l Payment 5 Holidays", centres)])
            resetPayments(product)
            self.attrTest(product, 'Trade Date', tradeDate, self.assertFalse,
                          extraParams=[('Additional Payment 1', True),
                                       ('Additional Payment 2', True),
                                       ("Add'l Payment 1 Date", date3),
                                       ("Add'l Payment 2 Date", date1),
                                       ("Add'l Payment 1 Holidays", centres),
                                       ("Add'l Payment 2 Holidays", invalidCentres)])

        ## payment currency must match trade currency
        tradeCurrency = ['USD']
        paymentCurrency = ['AUD','CAD','CHF','EUR','GBP','JPY']

        products = [
            (ois, tradeCurrency, self.assertTrue),
            (ois, paymentCurrency, self.assertFalse),
        ]
        ## check all additional payment currency match trade currency and type
        for i in range(5):
            addlCur = "Add'l Payment %s Currency" % str(i+1)
            addlPay = [('Trade Date', tradeDate),
                       ('Additional Payment %s' % str(i+1), True),
                       ("Add'l Payment %s Date" % str(i+1), date3)]
            for product,currencies,assertType in products:
                self.setAndTestEntity(product, addlCur, {'USD':currencies}, assertType,
                                     extraParams=addlPay)

        ## check additional holiday centres
        for centre,assertType in [('USNY', self.assertTrue),
                                  ('TRAN', self.assertFalse)]:
            self.attrTest(IRS(), 'Trade Date', tradeDate, assertType,
                          extraParams=[('Additional Payment 1', True),
                                       ("Add'l Payment 1 Holidays", centre)])

    def testNotional(self):
        irs,ois,fra = IRS(),OIS(),FRA()
        bs = BasisSwap()
        zcis = ZCIS()

        ## make large number a string so not converted to sci notation
        valid = [1,4000000000000] # 4E12
        zcisvalid = [90,000000000]
        invalid = [0]

        for product in [irs, ois, fra, bs]:
            for val in valid:
                self.attrTest(product, 'Notional', val, self.assertTrue)
            for val in invalid:
                self.attrTest(product, 'Notional', val, self.assertFalse)

        ## FOR ZCISWAP
        self.attrTest(zcis, 'Notional', '90,000000000', self.assertTrue)
        self.attrTest(ZCIS(), 'Notional', 0, self.assertFalse)

    def testFloatingRateIndex(self):
        """Check valid indices"""

        ## TODO: fix test so that commented indices can be used
        validIndices = {
            FRA: {
                'CHF': ['CHF-LIBOR-BBA'],
                'CZK': ['CZK-PRIBOR-PRBO'],
                #'DKK': ['DKK-CIBOR2-DKNA13'],
                'EUR': ['EUR-LIBOR-BBA', 'EUR-EURIBOR-Reuters'],
                #'GBP': ['GBP-LIBOR-BBA'],
                'HUF': ['HUF-BUBOR-Reuters'],
                'JPY': ['JPY-LIBOR-BBA'],
                'NOK': ['NOK-NIBOR-NIBR'],
                'SEK': ['SEK-STIBOR-SIDE'],
                'PLN': ['PLN-WIBOR-WIBO'],
                'USD': ['USD-LIBOR-BBA'],
            },
            OIS: {
                'CAD': ['CAD-CORRA-OIS-COMPOUND'],
                #'CHF': ['CHF-TOIS-OIS-COMPOUND'],
                'EUR': ['EUR-EONIA-OIS-COMPOUND'],
                'GBP': ['GBP-WMBA-SONIA-COMPOUND'],
                #'JPY': ['JPY-TONA-OIS-COMPOUND'],
                'USD': ['USD-Federal Funds-H.15-OIS-COMPOUND'],
            },
            IRS: {
                'AUD': ['AUD-BBR-BBSW'],
                'CAD': ['CAD-BA-CDOR'],
                'CHF': ['CHF-LIBOR-BBA'],
                'CZK': ['CZK-PRIBOR-PRBO'],
                'DKK': ['DKK-CIBOR2-DKNA13'],
                'EUR': ['EUR-LIBOR-BBA'],
                'EUR': ['EUR-EURIBOR-Reuters'],
                'GBP': ['GBP-LIBOR-BBA'],
                'HUF': ['HUF-BUBOR-Reuters'],
                'JPY': ['JPY-LIBOR-BBA'],
                'NOK': ['NOK-NIBOR-NIBR'],
                'NZD': ['NZD-BBR-FRA'],
                'SEK': ['SEK-STIBOR-SIDE'],
                'USD': ['USD-LIBOR-BBA'],
                'PLN': ['PLN-WIBOR-WIBO'],
                'ZAR': ['ZAR-JIBAR-SAFEX'],
                'USD': ['USD-LIBOR-BBA']
            },
            BasisSwap: {
                'AUD': ['AUD-BBR-BBSW'],
                'CAD': ['CAD-BA-CDOR'],
                'CHF': ['CHF-LIBOR-BBA'],
                'CZK': ['CZK-PRIBOR-PRBO'],
                'DKK': ['DKK-CIBOR2-DKNA13'],
                'EUR': ['EUR-LIBOR-BBA'],
                'EUR': ['EUR-EURIBOR-Reuters'],
                'GBP': ['GBP-LIBOR-BBA'],
                'HUF': ['HUF-BUBOR-Reuters'],
                'JPY': ['JPY-LIBOR-BBA'],
                'NOK': ['NOK-NIBOR-NIBR'],
                'NZD': ['NZD-BBR-FRA'],
                'SEK': ['SEK-STIBOR-SIDE'],
                'USD': ['USD-LIBOR-BBA'],
                'PLN': ['PLN-WIBOR-WIBO'],
                'ZAR': ['ZAR-JIBAR-SAFEX'],
            }
        }
        invalidIndices = {
            FRA: {
                'CAD': ['CAD-CORRA-OIS-COMPOUND'],
                'CHF': ['CHF-TOIS-OIS-COMPOUND'],
                'EUR': ['EUR-EONIA-OIS-COMPOUND'],
                'GBP': ['GBP-WMBA-SONIA-COMPOUND'],
                'JPY': ['JPY-TONA-OIS-COMPOUND'],
                'USD': ['USD-Federal Funds-H.15-OIS-COMPOUND'],
            },
            IRS: {
                'CAD': ['CAD-CORRA-OIS-COMPOUND'],
                'CHF': ['CHF-TOIS-OIS-COMPOUND'],
                'EUR': ['EUR-EONIA-OIS-COMPOUND'],
                'GBP': ['GBP-WMBA-SONIA-COMPOUND'],
                'JPY': ['JPY-TONA-OIS-COMPOUND'],
                'USD': ['USD-Federal Funds-H.15-OIS-COMPOUND'],
            },
            BasisSwap: {
                'CAD': ['CAD-CORRA-OIS-COMPOUND'],
                'CHF': ['CHF-TOIS-OIS-COMPOUND'],
                'EUR': ['EUR-EONIA-OIS-COMPOUND'],
                'GBP': ['GBP-WMBA-SONIA-COMPOUND'],
                'JPY': ['JPY-TONA-OIS-COMPOUND'],
                'USD': ['USD-Federal Funds-H.15-OIS-COMPOUND'],
            },
            OIS: {
                'GBP': ['GBP-WMBA-RONIA-COMPOUND'],
                #'JPY': ['JPY-TIBOR-TIBM (5 Banks)', 'JPY-TIBOR-TIBM (10 Banks)', 'JPY-TIBOR-ZTIBOR'],
                'USD': ['USD-SIFMA Municipal Swap Index', 'USD-TBILL-H.15', 'USD-CP-H.15', 'USD-Federal Funds-H.15', 'USD-Prime-H.15'],
                # FIXME 'SGD': ['SGD-SIBOR-Reuters', 'SGD-SOR-Telerate'],
            },
        }

        for listType,assertType in [(validIndices, self.assertTrue),
                                    (invalidIndices, self.assertFalse)]:
            for product in listType:
                offset = 0 if product == OIS else -2
                product = product()
                self.setAndTestEntity(product, 'Floating Rate Index',
                                      listType[product.productType],
                                      assertType,
                                      extraParams={'Fixing Days Offset':offset})

    def testConvention(self):
        valid = ['MODF','FOLL','PREC']
        conventions = ['Fixed Convention',
                       'Float Convention',
                       'Fixed Term Convention',
                       'Float Term Convention']

        irs,ois = IRS(), OIS()
        products = [
            (irs, valid, self.assertTrue),
            (ois, valid, self.assertTrue),
        ]
        for product,listType,assertType in products:
            for val in listType:
                ## set all conventions to default and test each
                for convention in conventions:
                    product[convention] = val
                self.attrTest(product, convention, val, assertType)

        bs = BasisSwap()
        self.attrTest(bs, 'Float Convention', 'MODF', self.assertTrue,
                          extraParams={'Float Convention 2': 'MODF'})
        #self.attrTest(bs, 'Float Convention', 'MODF', self.assertFalse,
        #                  extraParams={'Float Convention 2': 'FOLL'})
        zcis = ZCIS()
        self.attrTest(zcis, 'Float Convention', 'MODF', self.assertTrue,
                          extraParams={'Fixed Convention': 'MODF'})
        self.attrTest(zcis, 'Float Convention', 'MODF', self.assertFalse,
                          extraParams={'Fixed Convention': 'FOLL'})

    def testPeriodEndDateAdjustments(self):
        ## roll ends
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
        for listType,assertType in [(validRollEnd, self.assertTrue),
                                    (invalidRollEnd, self.assertFalse)]:
            for product in listType:
                self.setAndTestEntity(product(), '', listType[product], assertType)

    def testAmortising(self):
        """Test the amortising logic"""

        ## set the periods to calculate the notionals
        extraParams = [('Float Payment Freq', '6m'),
                       ('Float Roll Freq',    '3m'),
                       ('Amortising',         True)]

        extraParamsBS = [('Float Payment Freq',    '6m'),
                         ('Float Roll Freq',       '3m'),
                         ('Float Payment Freq 2',  '6m'),
                         ('Float Roll Freq 2',     '3m'),
                         ('Amortising',            True)]

        for productType ,templateSelectionParams, attr, extra in [( IRS,       ('USD', '3y'), 'Float Notionals',   extraParams),
                                                              ( BasisSwap, ('USD', '3y'), 'Float Notionals',   extraParams),
                                                              ( BasisSwap, ('USD', '3y'), 'Float Notionals 2', extraParamsBS) ]:

            for start in xrange(11):
                product = productType(factories=None)
                product.setTemplateSelection(templateSelectionParams)
                for K,V in extra:
                    product[K] = V
                #go on and change the notional for two consecutive periods
                product[attr][start]      =  2000000
                product[attr][start + 1]  =  2000000

                # for basis swaps the first period gets auto-synchronized for the two legs
                # so when we test leg2 we have to test leg1 as well.
                if attr == 'Float Notionals 2' and start == 0:
                    product["Float Notionals"][0]      =  2000000
                    product["Float Notionals"][1]      =  2000000

                # check the LCH rulebase
                result, message = product.checkClearingRules(self.rulebase)

                # this should pass for periods 1,2 or 3,4 or 5,6 etc but fail
                # for periods like 2,3 or 4,5 etc
                # The idea is that payment periods are 6monts and roll periods are 3months
                # Notionals inside the same payment period must be the same.
                # Each payment periods is two roll periods.

                expected =  self.assertFalse if (start % 2) else  self.assertTrue

                self.doAssert(product, result, message, expected)


    def testPaymentFreq(self):
        """Test payment frequencies
         rule: Fixed Payment Frequency
         etc
        """
        valid = {
            OIS : [ {'Currency' : 'CAD', 'Tenor' : '1y' },
                    {'Currency' : 'CAD', 'Tenor' : '1t' },
                    {'Currency' : 'CAD', 'Tenor' : '6m' },
                    {'Currency' : 'EUR', 'Tenor' : '1y' },
                    {'Currency' : 'EUR', 'Tenor' : '1t' },
                  ],
        }
        invalid = {
            OIS: [  {'Currency' : 'CAD', 'Tenor' : '3m'},
                    {'Currency' : 'EUR', 'Tenor' : '6m'},
                 ]
        }
        for product in valid:
            for test in valid[product]:
                self.checkProduct(product, '', test, self.assertTrue)
        for product in invalid:
            for test in invalid[product]:
                self.checkProduct(product, '', test, self.assertTrue)

    def testFirstFixingDifferent(self):
        """Test first fixing different"""
        bs = BasisSwap()
        self.attrTest(bs, 'First Fixing Different', False, self.assertTrue)
        self.attrTest(bs, 'First Fixing Different 2', False, self.assertTrue)

        ## TODO: tidy this up and add test cases for other products
        for val,assertType in [(-11,self.assertFalse),
                               (-10,self.assertTrue),
                               (0,self.assertTrue),
                               (1,self.assertFalse)]:
            self.attrTest(bs, 'First Fixing Different', True, assertType,
                          extraParams={'First Fixing Different 2': False,
                                       'First Fixing Days Offset': val})
            self.attrTest(bs, 'First Fixing Different 2', True, assertType,
                          extraParams={'First Fixing Different': False,
                                       'First Fixing Days Offset 2': val})

    def testZeroCoupon(self):
        """Test ZC rules:
            rule: ZC Float No Old Trades
            rule: ZC Float No Interp Tenors In Weeks
            """

        valid = {
            IRS: [('AUD','1y',True),
                  ('GBP','1y',True),
                  ('USD','1y',True)],
        }
        for product in valid:
            self.checkProduct(product, valid[product], self.assertTrue)

        irs = IRS(('USD','1y',False,True))

        ## test old trades
        holidayCalendar = g_factories.typeFactory.GetCalendarForCurrency('USD;GBP')

        self.attrTest(irs, 'Start Date', '24 Sep 1999', self.assertTrue,
                      extraParams={'Private Booking State':"Done",
                                   'End Date': pyscal.util.AddBusinessDays(holidayCalendar,today(), 5),
                                   'Interp Index Tenor 1': '1m'})
        self.attrTest(irs, 'Start Date', '23 Sep 1999', self.assertFalse,
                      extraParams={'Private Booking State':"Done",
                                   'End Date': pyscal.util.AddBusinessDays(holidayCalendar,today(), 5),
                                   'Interp Index Tenor 1': '1m'})

        ## test interp tenors
        attrs = {'Interp Index Tenor 1': '3m',
                 'Interp Index Tenor 2': '3m'}
        for attr,value in attrs.iteritems():
            self.attrTest(irs, attr, value, self.assertTrue,
                          extraParams={'Start Date': '24 Sep 1999'})

        attrs = {'Interp Index Tenor': ('1w','3m'),
                 'Interp Index Tenor': ('3m','1w')}
        for attr,value in attrs.iteritems():
            self.attrTest(irs, attr+' 1', value[0], self.assertFalse,
                          extraParams={'Start Date': '24 Sep 1999',
                                       attr+' 2': value[1]})

    def testStubs(self):
        """Test stubs"""

        irs = IRS()
        self.attrTest(irs, 'Front Back Stub', False, self.assertTrue)
        self.attrTest(irs, 'Front Back Stub', True, self.assertFalse,
                          extraParams={'Fixed Stub': 'Long',
                                       'Float Stub': 'Short',
                                       'Fixed Stub End': 'Long',
                                       'Float Stub End': 'Long'})
        self.attrTest(irs, 'Front Back Stub', True, self.assertTrue,
                          extraParams={'Fixed Stub': 'Long',
                                       'Float Stub': 'Short',
                                       'Fixed Stub End': 'Short',
                                       'Float Stub End': 'Short'})

    def testInflationLag(self):
        zcisValid = {
            'EUR': ['None','1m','2m','3m','4m','5m','6m','7m','8m','9m','10m','11m','12m'],
            'GBP': ['None','1m','2m','3m','4m','5m','6m','7m','8m','9m','10m','11m','12m'],
            'USD': ['None','1m','2m','3m','4m','5m','6m','7m','8m','9m','10m','11m','12m'],
        }

        zcisInvalid = {
            'EUR': ['13m','17m'],
            'GBP': ['13m','14m'],
            'USD': ['15m','16m'],
        }

        zcis = ZCIS()
        products = [
            (zcis,zcisValid,self.assertTrue),
            (zcis,zcisInvalid,self.assertFalse),
            ]

        for product, lags, assertType in products:
            self.setAndTestEntity(product,'Inflation Lag',lags,assertType)

    def testFloatingRateIndex(self):
        validZCISIndices = {
            'GBP': ['UK-RPI'],
            'EUR': ['EUR-EXT-CPI','FRC-EXT-CPI'],
            'USD': ['USA-CPI-U']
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

    def testRollDatesConvention(self):
        """Test RollDatesConvention"""

        zcis = ZCIS()

        self.attrTest(zcis, 'Adjust Roll End', True, self.assertFalse,
                          extraParams={'Adjust Fixed Final Roll End': True,
                                       'Adjust Float Roll End': True,
                                       'Adjust Final Roll End': True,
                                       'Adjust Fixed Start Date': False,
                                       'Adjust Float Start Date': False})
        self.attrTest(zcis, 'Adjust Roll End', False, self.assertTrue,
                          extraParams={'Adjust Fixed Final Roll End': False,
                                       'Adjust Float Roll End': False,
                                       'Adjust Final Roll End': False,
                                       'Adjust Fixed Start Date': False,
                                       'Adjust Float Start Date': False})

if __name__ == "__main__":
    PyscalTestProgram()

