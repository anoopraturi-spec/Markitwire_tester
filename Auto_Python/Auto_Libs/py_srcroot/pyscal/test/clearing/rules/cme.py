
from pyscal.test.clearing.product import *
from pyscal.test.clearing.check import *
import copy
from collections import namedtuple

## class to evaluate arbitrary mark pascal code
class CheckRules(SetAndCheckEntity):

    rulebase = 'Clearing House CME'
    chbic = 'XCMEUS4FXXX'
    clearingHouseData.update({
        'Intended Clearing House': chbic,
        'Client Clearing Deal': True,
        'Auto Send For Clearing': True,
    })
    ## change the default for basis swaps
    defaults.update({
        FRA: {'FRA Discounting': False},
        'AUD': {'Designated Maturity 2': '6m'},
        'EUR': {'Designated Maturity 2': '6m'},
        'GBP': {'Designated Maturity 2': '6m'},
        'JPY': {'Designated Maturity 2': '6m'},
        'USD': {'Designated Maturity 2': '6m'}
    })

    def testValidProduct(self):
        """Perform the actions to test the specific product"""
        valid = {
            IRS: [('AUD',), ('CAD',), ('CHF',), ('CZK',), ('DKK',),
                  ('EUR',), ('HKD',), ('HUF',), ('GBP',), ('JPY',),
                  ('NZD',), ('PLN',), ('SEK',), ('SGD',), ('USD',),
                  ('ZAR',)],
            OIS: [('EUR',), ('GBP',), ('JPY',), ('USD',)],
            BasisSwap: [('AUD',), ('EUR',), ('GBP',), ('JPY',), ('USD',)],
            FRA: [('EUR',), ('GBP',), ('JPY',), ('USD',)],
            CDSIndex: [('CDX.NA.IG.13','13','1','21 Sep 2009','1','20 Dec 2019','USD','CDX')],
            CDSMatrix: [('VODAFONE GROUP PUBLIC LIMITED COMPANY',
                         'England and Wales',
                         'Europe','EUR',
                         'Standard European Corporate',
                         '5y','ISIN','XS0169888558'),
                        ('IBM CAPITAL INC.',
                         'Delaware (US)',
                         'North America','USD',
                         'Standard North American Corporate',
                         '5y','ISIN','XS0169888558')],
        }
        for key in valid:
            self.checkProduct(key, valid[key], self.assertTrue)

    def testInvalidProduct(self):
        """Try to submit an invalid product or template"""
        invalid = {
            CCBS: [('EUR', 'USD', '1y'), ('GBP','CAD','1y')],
            EIO: [('S&P500INDEX','.SPX','WCB','AmericasMaster','European'),
                  ('FTSE 100 IDX','.FTSE','LSE','European Master','European')],
            ESO: [('IBM ORD', 'IBM.DE','GER','US4592001014','European Master','American')]
        }
        for key in invalid:
            self.checkProduct(key, invalid[key], self.assertFalse)

    def testInvalidTemplateSelection(self):
        invalid = {
            IRS: [('KRW',), ('THB',), ('THD',)],
            OIS: [('AUD',), ('CHF',), ('DKK',)],
            BasisSwap: [('CAD',), ('CHF',), ('HKD',), ('ZAR',)],
            FRA: [('DKK',), ('HUF',)],
            CDSIndex: [('iTraxx Europe Crossover Series 2 Version 1','2','1','17 Sep 2004','2.95','20 Mar 2015','EUR','iTraxx-European')]
        }
        for key in invalid:
            self.checkProduct(key, invalid[key], self.assertFalse)

    def testDayCountFraction(self):
        """Check rules for standard and IMM rolls fixed/float day basis"""

        SUCCESS = self.assertTrue
        FAIL = self.assertFalse

        ## In order to allow extraParams to be omitted in the tabular stuff
        ## below we need to have the function which
        ## creates the namedtuple, unfortunately.
        single_testcase = namedtuple('single_testcase',
                                     ['product', 'currency',
                                      'attr', 'values',
                                      'expectation'])
        def create_test(params):
            return single_testcase(params[0], params[1], params[2], params[3],
                                   None if len(params) == 4 else params[4])

        validDcfs = ['30/360','ACT/360','ACT/365.FIXED','ACT/ACT.ISDA','30E/360','30E/360.ISDA']
        invalidDcfs = ['ACT/365.ISDA','ACT/ACT.ISMA','ACT/ACT.AFB']

        ## create the product once to save startup time
        irs,ois,fra,bs = IRS(),OIS(),FRA(),BasisSwap()
        extras = {'Contractual Definitions': 'ISDA2006',
                  'Rolls Type': None}
        ## IRS/Basis Swap
        cases1 = [create_test(t) for t in [
           #(product,   currency,   attr,   value,  result, extra)
            (irs, 'USD', 'Fixed Day Basis', validDcfs, SUCCESS),
            (irs, 'USD', 'Fixed Day Basis', invalidDcfs, FAIL),
            (irs, 'USD', 'Float Day Basis', validDcfs, SUCCESS),
            (irs, 'USD', 'Float Day Basis', invalidDcfs, FAIL),

            (bs, 'USD', 'Float Day Basis', validDcfs, SUCCESS),
            (bs, 'USD', 'Float Day Basis', invalidDcfs, FAIL),
            (bs, 'USD', 'Float Day Basis 2', validDcfs, SUCCESS),
            (bs, 'USD', 'Float Day Basis 2', invalidDcfs, FAIL),
        ]]

        ## OIS/FRA
        cases2 = [create_test(t) for t in [
            (ois, 'USD', 'Fixed Day Basis', validDcfs, SUCCESS),
            (ois, 'USD', 'Fixed Day Basis', invalidDcfs, FAIL),
            (ois, 'USD', 'Float Day Basis', validDcfs, SUCCESS),
            (ois, 'USD', 'Float Day Basis', invalidDcfs, FAIL),

            (fra, 'USD', 'Float Day Basis', validDcfs, SUCCESS),
            (fra, 'USD', 'Float Day Basis', invalidDcfs, FAIL),
        ]]

        ## IRS/Basis Swap
        for c in cases1:
            ## test IMM rolls type
            for rollsType in ['Standard', 'IMM']:
                extras['Rolls Type'] = rollsType
                attr = 'IMM '+c.attr if rollsType == 'IMM' else c.attr
                self.setAndTestEntity(c.product, attr,
                                      {c.currency:c.values}, c.expectation,
                                      extraParams=extras)
        ## OIS/FRA
        for c in cases2:
            ## only test IMM for IRS, Basis Swap
            self.setAndTestEntity(c.product, c.attr,
                                  {c.currency:c.values}, c.expectation)

        ## additional case for ZC and Fixed Amount=True
        zc = IRS(('USD', '1y',True))
        self.attrTest(zc, 'ZC Select Fixed Amount', True, self.assertTrue,
                      extraParams={'ZC Fixed Amount': 1,
                                   'Fixed Day Basis': ''})

    def testHolidayCentres(self):
        """Test Index, Payment and Fixing Holiday Centres"""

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
            'CZK': [
                {'Fixing Holiday Centres': 'CZPR', 'Payment Holiday Centres': 'CZPR', 'Roll Holiday Centres': 'CZPR'},
                {'Fixing Holiday Centres': 'CZPR;GBLO', 'Payment Holiday Centres': 'CZPR;GBLO', 'Roll Holiday Centres': 'CZPR;GBLO'},
                {'Fixing Holiday Centres': 'CZPR;GBLO', 'Payment Holiday Centres': 'CZPR;JPTO', 'Roll Holiday Centres': 'CZPR;JPTO'},
            ],
            'DKK': [
                {'Fixing Holiday Centres': 'DKCO', 'Payment Holiday Centres': 'DKCO', 'Roll Holiday Centres': 'DKCO'},
                {'Fixing Holiday Centres': 'DKCO;GBLO', 'Payment Holiday Centres': 'DKCO;GBLO', 'Roll Holiday Centres': 'DKCO;GBLO'},
                {'Fixing Holiday Centres': 'DKCO;GBLO', 'Payment Holiday Centres': 'DKCO;JPTO', 'Roll Holiday Centres': 'DKCO;JPTO'},
            ],
            'EUR': [
                {'Fixing Holiday Centres': 'EUTA', 'Payment Holiday Centres': 'EUTA', 'Roll Holiday Centres': 'EUTA'},
                {'Fixing Holiday Centres': 'EUTA', 'Payment Holiday Centres': 'EUTA;GBLO', 'Roll Holiday Centres': 'EUTA;GBLO'},
                {'Fixing Holiday Centres': 'EUTA;GBLO', 'Payment Holiday Centres': 'EUTA;AUSY', 'Roll Holiday Centres': 'EUTA;AUSY'},
            ],
            'GBP': [
                {'Fixing Holiday Centres': 'GBLO', 'Payment Holiday Centres': 'GBLO', 'Roll Holiday Centres': 'GBLO'},
                {'Fixing Holiday Centres': 'GBLO', 'Payment Holiday Centres': 'GBLO;USNY', 'Roll Holiday Centres': 'GBLO;USNY'},
                {'Fixing Holiday Centres': 'GBLO;EUTA', 'Payment Holiday Centres': 'GBLO;EUTA', 'Roll Holiday Centres': 'GBLO;EUTA'},
            ],
            'HUF': [
                {'Fixing Holiday Centres': 'HUBU', 'Payment Holiday Centres': 'HUBU', 'Roll Holiday Centres': 'HUBU'},
                {'Fixing Holiday Centres': 'HUBU;GBLO', 'Payment Holiday Centres': 'HUBU;GBLO', 'Roll Holiday Centres': 'HUBU;GBLO'},
                {'Fixing Holiday Centres': 'HUBU;GBLO', 'Payment Holiday Centres': 'HUBU;JPTO', 'Roll Holiday Centres': 'HUBU;JPTO'},
            ],
            'JPY': [
                {'Fixing Holiday Centres': 'JPTO;GBLO', 'Payment Holiday Centres': 'JPTO', 'Roll Holiday Centres': 'JPTO'},
                {'Fixing Holiday Centres': 'JPTO;GBLO', 'Payment Holiday Centres': 'JPTO;GBLO', 'Roll Holiday Centres': 'JPTO;GBLO'},
                {'Fixing Holiday Centres': 'GBLO', 'Payment Holiday Centres': 'JPTO;EUTA', 'Roll Holiday Centres': 'JPTO;EUTA'},
            ],
            'NOK': [
                {'Fixing Holiday Centres': 'NOOS', 'Payment Holiday Centres': 'NOOS', 'Roll Holiday Centres': 'NOOS'},
                {'Fixing Holiday Centres': 'NOOS;GBLO', 'Payment Holiday Centres': 'NOOS;GBLO', 'Roll Holiday Centres': 'NOOS;GBLO'},
                {'Fixing Holiday Centres': 'NOOS;GBLO', 'Payment Holiday Centres': 'NOOS;JPTO', 'Roll Holiday Centres': 'NOOS;JPTO'},
            ],
            'PLN': [
                {'Fixing Holiday Centres': 'PLWA', 'Payment Holiday Centres': 'PLWA', 'Roll Holiday Centres': 'PLWA'},
                {'Fixing Holiday Centres': 'PLWA;GBLO', 'Payment Holiday Centres': 'PLWA;GBLO', 'Roll Holiday Centres': 'PLWA;GBLO'},
                {'Fixing Holiday Centres': 'PLWA;GBLO', 'Payment Holiday Centres': 'PLWA;JPTO', 'Roll Holiday Centres': 'PLWA;JPTO'},
            ],
            'SEK': [
                {'Fixing Holiday Centres': 'SEST', 'Payment Holiday Centres': 'SEST', 'Roll Holiday Centres': 'SEST'},
                {'Fixing Holiday Centres': 'SEST;GBLO', 'Payment Holiday Centres': 'SEST;GBLO', 'Roll Holiday Centres': 'SEST;GBLO'},
                {'Fixing Holiday Centres': 'SEST;GBLO', 'Payment Holiday Centres': 'SEST;JPTO', 'Roll Holiday Centres': 'SEST;JPTO'},
            ],
            'USD': [
                {'Fixing Holiday Centres': 'GBLO', 'Payment Holiday Centres': 'USNY', 'Roll Holiday Centres': 'USNY'},
                {'Fixing Holiday Centres': 'GBLO', 'Payment Holiday Centres': 'USNY;GBLO', 'Roll Holiday Centres': 'USNY;GBLO'},
                {'Fixing Holiday Centres': 'USNY;GBLO', 'Payment Holiday Centres': 'USNY;AUSY', 'Roll Holiday Centres': 'USNY;AUSY'},
                {'Fixing Holiday Centres': 'GBLO', 'Payment Holiday Centres': 'AUSY;USNY;GBLO', 'Roll Holiday Centres': 'AUSY;USNY;GBLO'},
                {'Fixing Holiday Centres': 'GBLO', 'Payment Holiday Centres': 'NZAU;USNY', 'Roll Holiday Centres': 'NZAU;USNY'},
            ],
            'ZAR': [
                {'Fixing Holiday Centres': 'ZAJO', 'Payment Holiday Centres': 'ZAJO', 'Roll Holiday Centres': 'ZAJO'},
                {'Fixing Holiday Centres': 'ZAJO;GBLO', 'Payment Holiday Centres': 'ZAJO;GBLO', 'Roll Holiday Centres': 'ZAJO;GBLO'},
                {'Fixing Holiday Centres': 'ZAJO;GBLO', 'Payment Holiday Centres': 'ZAJO;JPTO', 'Roll Holiday Centres': 'ZAJO;JPTO'},
            ],
        }
        invalidHolidayCentres = {
            'CAD': [
                {'Fixing Holiday Centres': 'USNY', 'Payment Holiday Centres': 'AUSY;GBLO', 'Roll Holiday Centres': 'AUSY;GBLO'},
                {'Fixing Holiday Centres': 'GBLO', 'Payment Holiday Centres': 'AUSY;GBLO', 'Roll Holiday Centres': 'AUSY;GBLO'},
            ],
            'CHF': [
                {'Fixing Holiday Centres': 'USNY', 'Payment Holiday Centres': 'AUSY;GBLO', 'Roll Holiday Centres': 'AUSY;GBLO'},
                {'Fixing Holiday Centres': 'GBLO', 'Payment Holiday Centres': 'AUSY;GBLO', 'Roll Holiday Centres': 'AUSY;GBLO'},
            ],
            'CZK': [
                {'Fixing Holiday Centres': 'USNY', 'Payment Holiday Centres': 'AUSY;GBLO', 'Roll Holiday Centres': 'AUSY;GBLO'},
                {'Fixing Holiday Centres': 'GBLO', 'Payment Holiday Centres': 'AUSY;GBLO', 'Roll Holiday Centres': 'AUSY;GBLO'},
            ],
            'EUR': [
                {'Fixing Holiday Centres': 'AUSY', 'Payment Holiday Centres': 'AUSY', 'Roll Holiday Centres': 'EUTA'},
                {'Fixing Holiday Centres': 'EUTA', 'Payment Holiday Centres': 'USNY', 'Roll Holiday Centres': 'GBLO'},
                {'Fixing Holiday Centres': 'EUTA', 'Payment Holiday Centres': 'USNY', 'Roll Holiday Centres': 'EUTA'},
            ],
            'GBP': [
                {'Fixing Holiday Centres': 'GBLO', 'Payment Holiday Centres': 'USNY', 'Roll Holiday Centres': 'USNY'},
                {'Fixing Holiday Centres': 'USNY', 'Payment Holiday Centres': 'USNY', 'Roll Holiday Centres': 'GBLO;USNY'},
                {'Fixing Holiday Centres': 'GBLO;EUTA', 'Payment Holiday Centres': 'EUTA;USNY', 'Roll Holiday Centres': 'EUTA;USNY'},
            ],
            'HUF': [
                {'Fixing Holiday Centres': 'GBLO', 'Payment Holiday Centres': 'USNY', 'Roll Holiday Centres': 'USNY'},
                {'Fixing Holiday Centres': 'USNY', 'Payment Holiday Centres': 'USNY', 'Roll Holiday Centres': 'GBLO;USNY'},
                {'Fixing Holiday Centres': 'GBLO;EUTA', 'Payment Holiday Centres': 'EUTA;USNY', 'Roll Holiday Centres': 'EUTA;USNY'},
            ],
            'JPY': [
                {'Fixing Holiday Centres': 'USNY', 'Payment Holiday Centres': 'AUSY;GBLO', 'Roll Holiday Centres': 'AUSY;GBLO'},
                {'Fixing Holiday Centres': 'GBLO', 'Payment Holiday Centres': 'AUSY;GBLO', 'Roll Holiday Centres': 'AUSY;GBLO'},
            ],
            'PLN': [
                {'Fixing Holiday Centres': 'USNY', 'Payment Holiday Centres': 'AUSY;GBLO', 'Roll Holiday Centres': 'AUSY;GBLO'},
                {'Fixing Holiday Centres': 'GBLO', 'Payment Holiday Centres': 'AUSY;GBLO', 'Roll Holiday Centres': 'AUSY;GBLO'},
            ],
            'USD': [
                {'Fixing Holiday Centres': 'USNY', 'Payment Holiday Centres': 'AUSY;GBLO', 'Roll Holiday Centres': 'AUSY;GBLO'},
                {'Fixing Holiday Centres': 'GBLO', 'Payment Holiday Centres': 'GBLO', 'Roll Holiday Centres': 'GBLO'},
                {'Fixing Holiday Centres': 'GBLO', 'Payment Holiday Centres': 'GBLO', 'Roll Holiday Centres': 'USNY'},
            ],
            'ZAR': [
                {'Fixing Holiday Centres': 'USNY', 'Payment Holiday Centres': 'AUSY;GBLO', 'Roll Holiday Centres': 'AUSY;GBLO'},
                {'Fixing Holiday Centres': 'GBLO', 'Payment Holiday Centres': 'GBLO', 'Roll Holiday Centres': 'GBLO'},
                {'Fixing Holiday Centres': 'GBLO', 'Payment Holiday Centres': 'GBLO', 'Roll Holiday Centres': 'USNY'},
            ],
        }
        invalidFixedHolidayCentres = {
            'AUD': [
                {'Fixing Holiday Centres': 'AUSY', 'Fixed Payment Holiday Centres': 'GBLO', 'Fixed Roll Holiday Centres': 'AUSY'},
                {'Fixing Holiday Centres': 'AUSY', 'Fixed Payment Holiday Centres': 'AUSY;NLAM', 'Fixed Roll Holiday Centres': 'AUSY;NLAM'},
            ],
            'CAD': [
                {'Fixing Holiday Centres': 'CATO', 'Fixed Payment Holiday Centres': 'GBLO', 'Fixed Roll Holiday Centres': 'CATO'},
                {'Fixing Holiday Centres': 'CATO', 'Fixed Payment Holiday Centres': 'CATO;NLAM', 'Fixed Roll Holiday Centres': 'CATO;NLAM'},
            ],
            'CHF': [
                {'Fixing Holiday Centres': 'GBLO', 'Fixed Payment Holiday Centres': 'GBLO', 'Fixed Roll Holiday Centres': 'CHZU'},
                {'Fixing Holiday Centres': 'CHZU;GBLO', 'Fixed Payment Holiday Centres': 'CHZU;NLAM', 'Fixed Roll Holiday Centres': 'CHZU;NLAM'},
            ],
            'DKK': [
                {'Fixing Holiday Centres': 'DKCO', 'Fixed Payment Holiday Centres': 'GBLO', 'Fixed Roll Holiday Centres': 'DKCO'},
                {'Fixing Holiday Centres': 'DKCO;GBLO', 'Fixed Payment Holiday Centres': 'DKCO;NLAM', 'Fixed Roll Holiday Centres': 'DKCO;NLAM'},
            ],
            'EUR': [
                {'Fixing Holiday Centres': 'EUTA', 'Fixed Payment Holiday Centres': 'GBLO', 'Fixed Roll Holiday Centres': 'EUTA'},
                {'Fixing Holiday Centres': 'EUTA', 'Fixed Payment Holiday Centres': 'EUTA;NLAM', 'Fixed Roll Holiday Centres': 'EUTA;NLAM'},
            ],
            'GBP': [
                {'Fixing Holiday Centres': 'GBLO', 'Fixed Payment Holiday Centres': 'USNY', 'Fixed Roll Holiday Centres': 'GBLO'},
                {'Fixing Holiday Centres': 'GBLO', 'Fixed Payment Holiday Centres': 'GBLO;NLAM', 'Fixed Roll Holiday Centres': 'GBLO;NLAM'},
            ],
            'JPY': [
                {'Fixing Holiday Centres': 'JPTO;GBLO', 'Fixed Payment Holiday Centres': 'GBLO', 'Fixed Roll Holiday Centres': 'JPTO'},
                {'Fixing Holiday Centres': 'JPTO;GBLO', 'Fixed Payment Holiday Centres': 'JPTO;NLAM', 'Fixed Roll Holiday Centres': 'JPTO;NLAM'},
            ],
            'NOK': [
                {'Fixing Holiday Centres': 'NOOS', 'Fixed Payment Holiday Centres': 'GBLO', 'Fixed Roll Holiday Centres': 'NOOS'},
                {'Fixing Holiday Centres': 'NOOS;GBLO', 'Fixed Payment Holiday Centres': 'NOOS;NLAM', 'Fixed Roll Holiday Centres': 'NOOS;NLAM'},
            ],
            'SEK': [
                {'Fixing Holiday Centres': 'SEST', 'Fixed Payment Holiday Centres': 'GBLO', 'Fixed Roll Holiday Centres': 'SEST'},
                {'Fixing Holiday Centres': 'SEST;GBLO', 'Fixed Payment Holiday Centres': 'SEST;NLAM', 'Fixed Roll Holiday Centres': 'SEST;NLAM'},
            ],
            'USD': [
                {'Fixing Holiday Centres': 'GBLO', 'Fixed Payment Holiday Centres': 'GBLO', 'Fixed Roll Holiday Centres': 'USNY'},
                {'Fixing Holiday Centres': 'GBLO', 'Fixed Payment Holiday Centres': 'USNY;NLAM', 'Fixed Roll Holiday Centres': 'USNY;NLAM'},
            ],
        }
        diffRollPaymentCentres = {
            'EUR': [
                {'Fixing Holiday Centres': 'EUTA', 'Payment Holiday Centres': 'EUTA', 'Roll Holiday Centres': 'GBLO'},
                {'Fixing Holiday Centres': 'EUTA', 'Payment Holiday Centres': 'EUTA;GBLO', 'Roll Holiday Centres': 'EUTA'},
                {'Fixing Holiday Centres': 'EUTA', 'Payment Holiday Centres': 'EUTA', 'Roll Holiday Centres': 'USNY'},
            ]
        }
        bsCurrencies = ['AUD', 'EUR', 'GBP', 'JPY', 'USD']
        ## add 'oisCurrencies' to centres to test
        bsHolidayCentres = copy.deepcopy(
                slicedict(holidayCentres, bsCurrencies)
        )
        bsInvalidHolidayCentres = copy.deepcopy(
                slicedict(invalidHolidayCentres, bsCurrencies)
        )
        fraCurrencies = ['EUR', 'GBP', 'JPY', 'USD']
        ## add 'oisCurrencies' to centres to test
        ## delete 'Roll Holiday Centres' for FRAs
        def rmRollCentres(l, c, k):
            del l['Roll Holiday Centres']
        fraHolidayCentres = copy.deepcopy(
                slicedict(holidayCentres, fraCurrencies)
        )
        fraInvalidHolidayCentres = copy.deepcopy(
                slicedict(invalidHolidayCentres, fraCurrencies)
        )
        ll = [fraHolidayCentres, fraInvalidHolidayCentres]
        insert(ll, rmRollCentres)

        ## add some specific cases
        bsHolidayCentres['EUR'] = bsHolidayCentres['EUR'] + [
            {'Fixing Holiday Centres': 'EUTA', 'Payment Holiday Centres': 'EUTA', 'Roll Holiday Centres': 'EUTA',
            'Fixing Holiday Centres 2': 'EUTA', 'Payment Holiday Centres 2': 'EUTA', 'Roll Holiday Centres 2': 'EUTA'},
        ]
        bsInvalidHolidayCentres['EUR'] = bsInvalidHolidayCentres['EUR'] + [
            {'Fixing Holiday Centres': 'DKCO', 'Payment Holiday Centres': 'EUTA', 'Roll Holiday Centres': 'EUTA'},
            {'Fixing Holiday Centres': 'EUTA', 'Payment Holiday Centres': 'EUTA', 'Roll Holiday Centres': 'EUTA',
            'Fixing Holiday Centres 2': 'DKCO', 'Payment Holiday Centres 2': 'EUTA', 'Roll Holiday Centres 2': 'EUTA'},
            {'Fixing Holiday Centres': 'EUTA', 'Payment Holiday Centres': 'EUTA', 'Roll Holiday Centres': 'EUTA',
            'Fixing Holiday Centres 2': 'EUTA', 'Payment Holiday Centres 2': 'DKCO', 'Roll Holiday Centres 2': 'EUTA'},
            {'Fixing Holiday Centres': 'EUTA', 'Payment Holiday Centres': 'EUTA', 'Roll Holiday Centres': 'EUTA',
            'Fixing Holiday Centres 2': 'EUTA', 'Payment Holiday Centres 2': 'EUTA', 'Roll Holiday Centres 2': 'DKCO'},
            {'Fixing Holiday Centres': 'EUTA', 'Payment Holiday Centres': 'EUTA', 'Roll Holiday Centres': 'EUTA',
            'Fixing Holiday Centres 2': 'EUTA;BRSP', 'Payment Holiday Centres 2': 'EUTA', 'Roll Holiday Centres 2': 'EUTA'},
            {'Fixing Holiday Centres': 'EUTA', 'Payment Holiday Centres': 'EUTA', 'Roll Holiday Centres': 'EUTA',
            'Fixing Holiday Centres 2': 'EUTA', 'Payment Holiday Centres 2': 'BRSP', 'Roll Holiday Centres 2': 'EUTA'},
            {'Fixing Holiday Centres': 'EUTA', 'Payment Holiday Centres': 'EUTA', 'Roll Holiday Centres': 'EUTA',
            'Fixing Holiday Centres 2': 'EUTA', 'Payment Holiday Centres 2': 'EUTA', 'Roll Holiday Centres 2': 'BRSP'},
        ]
        fraInvalidHolidayCentres['EUR'] = fraInvalidHolidayCentres['EUR'] + [
            {'Fixing Holiday Centres': 'DKCO', 'Payment Holiday Centres': 'EUTA'},
        ]

        irs = IRS()
        bs = BasisSwap()
        fra = FRA()
        for product, centres, assertType in [
            ## check valid and invalid holiday centres
            (irs, holidayCentres, self.assertTrue),
            (irs, invalidHolidayCentres, self.assertFalse),
            (bs, bsHolidayCentres, self.assertTrue),
            (bs, bsInvalidHolidayCentres, self.assertFalse),
            (fra, fraHolidayCentres, self.assertTrue),
            (fra, fraInvalidHolidayCentres, self.assertFalse),
            ## test different roll and payment holiday centres
            (irs, diffRollPaymentCentres, self.assertFalse)]:
            self.setAndTestEntity(product, '', centres, assertType)

        ### reset irs and test split holiday centres
        #irs.setTemplateSelection(('USD',))
        #self.attrTest(irs, 'Split Holiday Centres', True, self.assertTrue)

        ### munge the holiday centres data for the fixed leg
        #for currency in holidayCentres:
        #    for item in holidayCentres[currency]:
        #        for centre in item:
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

    def testZeroCoupon(self):
        valid = {
            IRS: [('EUR','1y',True),
                  ('GBP','1y',True),
                  ('USD','1y',True)],
        }
        invalid = {
            IRS: [('AUD','1y',True),
                  ('CHF','1y',True),
                  ('CAD','1y',True),
                  ('JPY','1y',True)],
        }
        for key in valid:
            self.checkProduct(key, valid[key], self.assertTrue)
        for key in invalid:
            self.checkProduct(key, invalid[key], self.assertFalse)

        ## check ZC trades can have an empty day count fraction
        self.checkProduct(key, invalid[key], self.assertFalse)

    def testTermDates(self):
        """Test term date rules.
        Rules tested:
            rule: Maximum Residual Term
            rule: Adjusted Fixed End Termination Date
            rule: Adjusted Float End Termination Date
        """

        #settlementLags = {
        shortFixingDays = {
            IRS: {0: ['AUD','CAD','GBP','HKD','NZD','ZAR'],
                  -2: ['CHF','CZK','DKK','EUR','JPY','HUF',
                       'NOK','PLN','SEK','SGD','USD']},
            BasisSwap: {0: ['AUD','GBP'],
                        -2: ['EUR','JPY','USD']},
            FRA: {0: ['GBP'],
                  -2: ['EUR','JPY','USD']}
        }
        shortPaymentLags = {
            IRS: {0: ['AUD','CHF','CAD','EUR','GBP','JPY','USD']},
        }
        ## terms
        shortMinResidTerms = {
            FRA: {3: ['EUR', 'GBP', 'JPY', 'USD']}
        }
        shortMaxResidTerms = {
            IRS: {18638: [ 'EUR', 'GBP', 'USD'],
                  11333: ['AUD', 'CAD', 'CHF', 'DKK', 'JPY', 'NOK', 'SEK'],
                  5489: ['HKD','NZD','SGD'],
                  4028: ['CZK','HUF','PLN','ZAR'],
                 },

            OIS: {10968: ['GBP', 'EUR', 'JPY', 'USD']},
            BasisSwap: {18638: [ 'EUR', 'GBP', 'USD'],
                        11333: ['AUD', 'JPY']},
            FRA: {1106: ['EUR', 'GBP', 'JPY', 'USD']}
        }
        shortMaxResidTermsUSDFed = {
            BasisSwap: {10968: ['USD']}
        }
        shortMaxResidTermsZC = {
            IRS: {18275: [ 'EUR', 'GBP', 'USD']}
        }
        ## roll ends
        validRollEnd = {
            IRS: {
                'USD': [
                    ## fixed
                    {'Adjust Fixed Final Roll End': True,
                     'Adjust Roll End': True},
                    {'Adjust Fixed Final Roll End': True,
                     'Adjust Roll End': False},
                    {'Adjust Fixed Final Roll End': False,
                     'Adjust Roll End': False},
                    ## float
                    {'Adjust Final Roll End': True,
                     'Adjust Float Roll End': True},
                    {'Adjust Final Roll End': False,
                     'Adjust Float Roll End': False},
                    {'Adjust Final Roll End': False,
                     'Adjust Float Roll End': True},
                ]
            },
        }
        invalidRollEnd  = {
            IRS: {
                'USD': [
                    ##fixed
                    {'Adjust Fixed Final Roll End': False,
                     'Adjust Roll End': True},
                    {'Adjust Final Roll End': False,
                     'Adjust Float Roll End': True},
                    ## float
                    {'Adjust Final Roll End': True,
                     'Adjust Float Roll End': False},
                ]
            },
        }

        ## invert inner map so currency is key with current key as its value
        minResidTerms = invertMapList(shortMinResidTerms)
        maxResidTerms = invertMapList(shortMaxResidTerms)
        maxResidTermsUSDFed = invertMapList(shortMaxResidTermsUSDFed)
        maxResidTermsZC = invertMapList(shortMaxResidTermsZC)
        paymentLags = invertMapList(shortPaymentLags)
        fixingDays = invertMapList(shortFixingDays)

        ## test max residual term dates
        self.setAndTestTerms(minResidTerms, -1)
        print "FIXME: please fix test for maximum residual term dates"
        ##self.setAndTestTerms(maxResidTerms, 1)
        self.setAndTestTerms(maxResidTermsUSDFed, 1,
                             extraParams={'Floating Rate Index': 'USD-Federal Funds-H.15'})
        ## test max residual term dates for ZC trades
        self.setAndTestTerms(maxResidTermsZC, 1, extraParams={'Zero Coupon Fixed': True})
        self.setAndTestTerms(maxResidTermsZC, 1, extraParams={'Zero Coupon Float': True})
        self.setAndTestTerms(maxResidTermsZC, 1, extraParams={'Zero Coupon Float': True})

        ## test payment lag, fixing days offset
        for listType,attrName in [(paymentLags,'Payment Lag'),
                                  (fixingDays,'Fixing Days Offset')]:
            for productType in listType:
                product = productType()
                for currency,value in listType[productType].iteritems():
                    ## reset the entity
                    product.setTemplateSelection((currency,))
                    ## test leg 2 for basis swap
                    if product.productType == BasisSwap and attrName[-1] != '2':
                        attrName += " 2"
                    elif attrName[-1] == '2':
                        attrName = attrName[:-2]
                    self.attrTest(product, attrName, value, self.assertTrue)
                    if product.productType != IRS:
                        self.attrTest(product, attrName, value+1, self.assertFalse)

        ## TODO: switch this on when rules fixed!!!
        print "FIXME: switch roll tests on when rules fixed"
        ### roll end
        #for listType,assertType in [(validRollEnd, self.assertTrue),
        #                            (invalidRollEnd, self.assertFalse)]:
        #    for product in listType:
        #        self.setAndTestEntity(product(), '', listType[product], assertType)

    def testNotional(self):
        irs = IRS()
        irsjpy = IRS(('JPY',))
        bs = BasisSwap()
        cdi = CDSIndex()
        cdm = CDSMatrix()

        ## make large number a string so not converted to sci notation
        valid = [1,4000000000000]
        invalid = 0 #'1.123' can't negative test - system rounds
        fractions = ['123456.78', 1.123]

        for product in [irs, irsjpy, bs, cdi, cdm]:
            for val in valid:
                self.attrTest(product, 'Notional', val, self.assertTrue)
            self.attrTest(product, 'Notional', invalid, self.assertFalse)

            ## fractional notional
            for fraction in fractions:

                ## calculate assert type
                ## IRS/BS = 2dp, JPY = 0dp, Credit = 0dp
                assertType = self.assertFalse
                if (product == irs or product == bs) \
                   and len(str(fraction).split('.')) <= 2 \
                   and product['Currency'] != 'JPY':
                    assertType = self.assertTrue

            self.attrTest(product, 'Notional', fraction, assertType)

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
        ois = OIS()
        fra = FRA()
        cds = CDSIndex()
        ## test we can only have 2 addl payments for rates and credit
        ## test old trades
        holidayCalendar = g_factories.typeFactory.GetCalendarForCurrency('USD;GBP')

        tradeDate = pyscal.util.AddBusinessDays(holidayCalendar, today(), -5)
        date1 = pyscal.util.AddBusinessDays(holidayCalendar, tradeDate, 1) ## next business day = 1 for USD
        date2 = pyscal.util.AddBusinessDays(holidayCalendar, tradeDate, 5) ## bad date (today)
        date3 = pyscal.util.AddBusinessDays(holidayCalendar, tradeDate, 10) ## good date
        date4 = pyscal.util.AddBusinessDays(holidayCalendar, tradeDate, 5000) ## bad date
        endDate = pyscal.util.AddBusinessDays(holidayCalendar, tradeDate, 50)
        cases = [
            ## 1 add'l payment
            ([1], [date3], self.assertTrue),
            ([4], [date2], self.assertFalse),
            ([6], [date4], self.assertFalse),
            ## 2 add'l payments
            ([4,5], [date1,date3], self.assertTrue),
            ([1,2], [date3,date1], self.assertTrue),
            ([1,4], [date1,date1], self.assertFalse),
            ([3,5], [date1,date4], self.assertFalse),
            ([3,5], [date3,date4], self.assertFalse),
            ([2,4], [date2,date4], self.assertFalse),
            ## 3 add'l payments
            ([1,4,5], [date1,date3,date3], self.assertFalse),
        ]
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
            invalidCentres = 'USNY;QADO'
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

        ## 1 valid add'l payment
        self.attrTest(cds, 'Trade Date', tradeDate, self.assertTrue,
                      extraParams=[('Additional Payment 2', True),
                                   ("Add'l Payment 2 Date", date1)])
        resetPayments(cds)
        ## 2 add'l payments
        self.attrTest(cds, 'Trade Date', tradeDate, self.assertFalse,
                      extraParams=[('Additional Payment 1', True),
                                   ('Additional Payment 5', True),
                                   ("Add'l Payment 5 Date", date1),
                                   ("Add'l Payment 1 Date", date1)])
        resetPayments(cds)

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
                                  ('SKBR', self.assertFalse)]:
            self.attrTest(IRS(), 'Trade Date', tradeDate, assertType,
                          extraParams=[('Additional Payment 1', True),
                                       ("Add'l Payment 1 Date", date3),
                                       ("Add'l Payment 1 Holidays", centre)])

    def testTradeRate(self):
        """Check that a traded rate or its alternatives are supplied"""

        index = CDSIndex()
        matrix = CDSMatrix()
        itraded = {'Upfront Fee Amount': '', 'Traded Rate': ''}
        mtraded = {'Upfront Fee Amount': '', 'Traded Rate': '', 'Fixed Quotation Style': ''}
        vals = {'Upfront Fee Amount': 1, 'Traded Rate': 1, 'Fixed Quotation Style': 'PointsUpFront'}

        ## check an empty value for all attributes fails
        self.attrTest(index, 'Traded Rate', '', self.assertFalse,
                      extraParams=itraded)
        self.attrTest(matrix, 'Traded Rate', '', self.assertFalse,
                      extraParams=mtraded)

        ## check the rule passes with only one set
        for attr in itraded:
            ## unset all values
            for a in itraded:
                itraded[a] = ''
            index.setTemplateSelection(('CDX.NA.IG.13',))
            self.attrTest(index, attr, vals[attr], self.assertTrue, reverse=True,
                          extraParams=itraded)

        ## check the rule passes with only one set
        for attr in mtraded:
            ## unset all values
            for a in mtraded:
                mtraded[a] = ''
                matrix.setTemplateSelection(('VODAFONE GROUP PUBLIC LIMITED COMPANY',))
                self.attrTest(matrix, attr, vals[attr], self.assertTrue, reverse=True,
                              extraParams=mtraded)

    def testConvention(self):
        ois = OIS()
        irs = IRS()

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
            (irs, invalid, self.assertTrue),
            (ois, valid, self.assertTrue),
            (ois, invalid, self.assertFalse),
        ]
        for product,listType,assertType in products:
            for val in listType:
                ## reset all conventions and test each
                for convention in conventions:
                    product[convention] = 'MODF'

                for convention in conventions:
                    self.attrTest(product, convention, val, assertType)

    def testPaymentFreq(self):
        """Test payment frequencies"""

        fixedPaymentFreq = {
            IRS: {
                'CAD': ['1m','3m','6m'],
                'CHF': ['6m','1y'],
                'CZK': ['1m','3m','6m','1y'],
                'DKK': ['1m','3m','6m','1y'],
                'EUR': ['1m','3m','6m','1y'],
                'GBP': ['1m','3m','6m','1y'],
                'HKD': ['1m','3m','6m','1y'],
                'HUF': ['1m','3m','6m','1y'],
                'JPY': ['3m','6m','1y'],
                'NOK': ['1m','3m','6m','1y'],
                'NZD': ['1m','3m','6m','1y'],
                'PLN': ['1m','3m','6m','1y'],
                'SEK': ['1m','3m','6m','1y'],
                'SGD': ['1m','3m','6m','1y'],
                'USD': ['1m','3m','6m','1y'],
                'ZAR': ['1m','3m','6m','1y'],
            },
        }
        floatPaymentFreq = {
            IRS: {
                'AUD': ['3m','6m','1y'],
                'CAD': ['3m','6m','1y'],
                'CHF': ['6m','1y'],
                'CZK': ['6m','1y'],
                'DKK': ['6m','1y'],
                'EUR': ['1m','3m','6m'],
                'GBP': ['1m','3m','6m'],
                'HKD': ['3m','6m','1y'],
                'HUF': ['6m','1y'],
                'JPY': ['1m','3m','6m','1y'],
                'NOK': ['6m','1y'],
                'NZD': ['3m','6m','1y'],
                'PLN': ['6m','1y'],
                'SEK': ['3m','6m','1y'],
                'SGD': ['6m','1y'],
                'USD': ['1m','3m','6m'],
                'ZAR': ['3m','6m','1y'],
            },
            BasisSwap: {
                'AUD': ['3m','6m','1y'],
                'EUR': ['1m','3m','6m','1y'],
                'GBP': ['1m','3m','6m','1y'],
                'JPY': ['1m','3m','6m','1y'],
                'USD': ['1m','3m','6m','1y'],
            }
        }
        floatRollFreq = {
            IRS: {
                'CAD': ['3m'],
                'CHF': ['6m'],
                'CZK': ['6m'],
                'DKK': ['6m'],
                'EUR': ['1m','3m','6m'],
                'GBP': ['1m','3m','6m'],
                'HKD': ['3m'],
                'HUF': ['6m'],
                'JPY': ['1m','3m','6m'],
                'NOK': ['6m'],
                'NZD': ['3m'],
                'PLN': ['6m'],
                'SEK': ['3m'],
                'SGD': ['6m'],
                'USD': ['1m','3m','6m'],
                'ZAR': ['3m'],
            },
            BasisSwap: {
                'AUD': ['1m','3m','6m'],
                'EUR': ['1m','3m','6m'],
                'GBP': ['1m','3m','6m'],
                'JPY': ['1m','3m','6m'],
                'USD': ['1m','3m','6m'],
            }
        }

        for listType,attr in [(fixedPaymentFreq, 'Fixed Payment Freq'),
                              (floatPaymentFreq, 'Float Payment Freq'),
                              (floatRollFreq, 'Float Roll Freq')]:
            for product in listType:
                paymentFreq = {}
                if product == BasisSwap:
                    ## designated maturity needs to be set the same as
                    ## the payment freq to pass to BS combinations
                    ## TODO: continue until setting desig mat is set correctly
                    continue
                    #paymentFreq = {'Designated Maturity': '1m',
                    #               'Designated Maturity 2': '3m'}
                    #if attr == 'Fixed Payment Freq':
                    #    attr = 'Float Payment Freq 2'
                p = product()
                extraParams = {'Fixed Day Basis': 'ACT/360'}
                extraParams.update(paymentFreq)
                self.setAndTestEntity(p, attr, listType[product],
                                      self.assertTrue,
                                      extraParams=extraParams)

    def testBasisSwapCombinations(self):
        """Test the Floating Rate Index combinations for Basis Swaps"""
        validCombinations = {
            'AUD': [
                {'Floating Rate Index': 'AUD-BBR-BBSW', 'Designated Maturity': '3m', 'Floating Rate Index 2': 'AUD-BBR-BBSW', 'Designated Maturity 2': '6m'}
            ],
            'EUR': [
                ## check combinations leg1 vs leg2 as well as the reverse
                {'Floating Rate Index': 'EUR-EURIBOR-Reuters', 'Designated Maturity': '1m', 'Floating Rate Index 2': 'EUR-EURIBOR-Reuters', 'Designated Maturity 2': '3m',
                 'Float Payment Freq 2': '6m'},
                {'Floating Rate Index': 'EUR-EURIBOR-Reuters', 'Designated Maturity': '1m', 'Floating Rate Index 2': 'EUR-EURIBOR-Reuters', 'Designated Maturity 2': '6m'},
                {'Floating Rate Index': 'EUR-EURIBOR-Reuters', 'Designated Maturity': '3m', 'Floating Rate Index 2': 'EUR-EURIBOR-Reuters', 'Designated Maturity 2': '1m'},
                {'Floating Rate Index': 'EUR-EURIBOR-Reuters', 'Designated Maturity': '6m',
                                                                'Float Payment Freq': '6m', 'Floating Rate Index 2': 'EUR-EURIBOR-Reuters', 'Designated Maturity 2': '1m'},
                {'Floating Rate Index': 'EUR-EURIBOR-Reuters', 'Designated Maturity': '3m', 'Floating Rate Index 2': 'EUR-EURIBOR-Reuters', 'Designated Maturity 2': '6m'},
                {'Floating Rate Index': 'EUR-EURIBOR-Reuters', 'Designated Maturity': '6m', 'Floating Rate Index 2': 'EUR-EURIBOR-Reuters', 'Designated Maturity 2': '3m'},
            ],
            'GBP': [
                {'Floating Rate Index': 'GBP-LIBOR-BBA', 'Designated Maturity': '1m', 'Floating Rate Index 2': 'GBP-LIBOR-BBA', 'Designated Maturity 2': '3m'},
                {'Floating Rate Index': 'GBP-LIBOR-BBA', 'Designated Maturity': '1m', 'Floating Rate Index 2': 'GBP-LIBOR-BBA', 'Designated Maturity 2': '6m'},
                {'Floating Rate Index': 'GBP-LIBOR-BBA', 'Designated Maturity': '3m', 'Floating Rate Index 2': 'GBP-LIBOR-BBA', 'Designated Maturity 2': '6m'},
            ],
            'JPY': [
                {'Floating Rate Index': 'JPY-LIBOR-BBA', 'Designated Maturity': '1m', 'Floating Rate Index 2': 'JPY-LIBOR-BBA', 'Designated Maturity 2': '3m'},
                {'Floating Rate Index': 'JPY-LIBOR-BBA', 'Designated Maturity': '1m', 'Floating Rate Index 2': 'JPY-LIBOR-BBA', 'Designated Maturity 2': '6m'},
                {'Floating Rate Index': 'JPY-LIBOR-BBA', 'Designated Maturity': '3m', 'Floating Rate Index 2': 'JPY-LIBOR-BBA', 'Designated Maturity 2': '6m'},
            ],
            'USD': [
                {'Floating Rate Index': 'USD-LIBOR-BBA', 'Designated Maturity': '1m', 'Floating Rate Index 2': 'USD-LIBOR-BBA', 'Designated Maturity 2': '3m'},
                {'Floating Rate Index': 'USD-LIBOR-BBA', 'Designated Maturity': '1m', 'Floating Rate Index 2': 'USD-LIBOR-BBA', 'Designated Maturity 2': '6m'},
                {'Floating Rate Index': 'USD-LIBOR-BBA', 'Designated Maturity': '3m', 'Floating Rate Index 2': 'USD-LIBOR-BBA', 'Designated Maturity 2': '6m'},
                [('Floating Rate Index', 'USD-LIBOR-BBA'), ('Designated Maturity', '1m'), ('Floating Rate Index 2', 'USD-Federal Funds-H.15'), ('First Fixing Different 2', False)],
                [('Floating Rate Index', 'USD-LIBOR-BBA'), ('Designated Maturity', '3m'), ('Floating Rate Index 2', 'USD-Federal Funds-H.15'), ('First Fixing Different 2', False)],
                [('Floating Rate Index', 'USD-LIBOR-BBA'), ('Designated Maturity', '6m'), ('Floating Rate Index 2', 'USD-Federal Funds-H.15'), ('First Fixing Different 2', False)],
                [('Floating Rate Index', 'USD-Federal Funds-H.15'), ('Floating Rate Index 2', 'USD-LIBOR-BBA'), ('Designated Maturity 2', '3m'), ('First Fixing Different 2', False)],
            ],
        }
        invalidCombinations = {
            'AUD': [
                {'Floating Rate Index': 'AUD-BBR-BBSW', 'Designated Maturity': '6m', 'Floating Rate Index 2': 'AUD-BBR-BBSW', 'Designated Maturity 2': '6m'},
                {'Floating Rate Index': 'AUD-BBR-BBSW', 'Designated Maturity': '3m', 'Floating Rate Index 2': 'AUD-BBR-BBSW', 'Designated Maturity 2': '3m'},
                {'Floating Rate Index': 'AUD-LIBOR-BBA', 'Designated Maturity': '3m', 'Floating Rate Index 2': 'AUD-BBR-BBSW', 'Designated Maturity 2': '6m'}
            ],
            'EUR': [
                {'Floating Rate Index': 'EUR-EURIBOR-Reuters', 'Designated Maturity': '6m', 'Floating Rate Index 2': 'EUR-EURIBOR-Reuters', 'Designated Maturity 2': '6m'},
                {'Floating Rate Index': 'EUR-EURIBOR-Reuters', 'Designated Maturity': '3m', 'Floating Rate Index 2': 'EUR-EURIBOR-Reuters', 'Designated Maturity 2': '3m'},
                {'Floating Rate Index': 'EUR-LIBOR-BBA', 'Designated Maturity': '3m', 'Floating Rate Index 2': 'EUR-EURIBOR-Reuters', 'Designated Maturity 2': '5m'}
            ],
            'GBP': [
                {'Floating Rate Index': 'GBP-LIBOR-BBA', 'Designated Maturity': '6m', 'Floating Rate Index 2': 'GBP-LIBOR-BBA', 'Designated Maturity 2': '6m'},
                {'Floating Rate Index': 'GBP-LIBOR-BBA', 'Designated Maturity': '3m', 'Floating Rate Index 2': 'GBP-LIBOR-BBA', 'Designated Maturity 2': '3m'},
                {'Floating Rate Index': 'GBP-WMBA-SONIA-COMPOUND', 'Designated Maturity': '3m', 'Floating Rate Index 2': 'GBP-LIBOR-BBA', 'Designated Maturity 2': '6m'}
            ],
            'JPY': [
                {'Floating Rate Index': 'JPY-LIBOR-BBA', 'Designated Maturity': '6m', 'Floating Rate Index 2': 'JPY-LIBOR-BBA', 'Designated Maturity 2': '6m'},
                {'Floating Rate Index': 'JPY-LIBOR-BBA', 'Designated Maturity': '3m', 'Floating Rate Index 2': 'JPY-LIBOR-BBA', 'Designated Maturity 2': '3m'},
                {'Floating Rate Index': 'JPY-TIBOR-ZTIBOR', 'Designated Maturity': '3m', 'Floating Rate Index 2': 'JPY-LIBOR-BBA', 'Designated Maturity 2': '6m'}
            ],
            'USD': [
                {'Floating Rate Index': 'USD-LIBOR-BBA', 'Designated Maturity': '3m', 'Floating Rate Index 2': 'USD-LIBOR-BBA', 'Designated Maturity 2': '3m'},
                {'Floating Rate Index': 'USD-LIBOR-BBA', 'Designated Maturity': '6m', 'Floating Rate Index 2': 'USD-LIBOR-BBA', 'Designated Maturity 2': '6m'},
                [('Floating Rate Index', 'USD-LIBOR-BBA'), ('Designated Maturity', '2m'), ('Floating Rate Index 2', 'USD-Federal Funds-H.15')],
                [('Floating Rate Index', 'USD-LIBOR-BBA'), ('Designated Maturity', '12m'), ('Floating Rate Index 2', 'USD-Federal Funds-H.15')],
            ],
        }

        bs = BasisSwap()
        products = [
            ## check valid and invalid index combinations
            (bs, validCombinations, self.assertTrue),
            (bs, invalidCombinations, self.assertFalse),
        ]
        for product, combinations, assertType in products:
            self.setAndTestEntity(product, '', combinations, assertType)

    def testFloatingRateIndex(self):
        """Check valid indices"""

        SUCCESS = self.assertTrue
        FAIL = self.assertFalse

        ## In order to allow extraParams to be omitted in the tabular stuff
        ## below we need to have the function which
        ## creates the namedtuple, unfortunately.
        single_testcase = namedtuple('single_testcase',
                                     ['product', 'currency',
                                      'index', 'expectation',
                                      'extras'])
        def create_test(params):
            return single_testcase(params[0], params[1], params[2], params[3],
                                   None if len(params) == 4 else params[4])

        ## create the product once to save startup time
        irs,ois,fra,bs = IRS(),OIS(),FRA(),BasisSwap()
        cases = [create_test(t) for t in [
            (irs,       "AUD", "AUD-BBR-BBSW",                          SUCCESS),
            (irs,       "CAD", "CAD-BA-CDOR",                           SUCCESS),
            (irs,       "CHF", "CHF-LIBOR-BBA",                         SUCCESS),
            ## add tests
            (irs,       "DKK", "DKK-CIBOR-DKNA13",                      SUCCESS),
            (irs,       "DKK", "DKK-CIBOR2-DKNA13",                     SUCCESS),
            (irs,       "EUR", "EUR-EURIBOR-Reuters",                   SUCCESS),
            (irs,       "EUR", "EUR-EURIBOR-Telerate",                  SUCCESS),
            (irs,       "GBP", "GBP-LIBOR-BBA",                         SUCCESS),
            (irs,       "HKD", "HKD-HIBOR-HKAB",                        SUCCESS),
            (irs,       "JPY", "JPY-LIBOR-BBA",                         SUCCESS),
            (irs,       "NOK", "NOK-NIBOR-NIBR",                        SUCCESS),
            (irs,       "NZD", "NZD-BBR-FRA",                           SUCCESS),
            (irs,       "SEK", "SEK-STIBOR-SIDE",                       SUCCESS),
            (irs,       "SGD", "SGD-SOR-VWAP",                          SUCCESS),
            (irs,       "USD", "USD-LIBOR-BBA",                         SUCCESS),
            (irs,       "CAD", "CAD-LIBOR-BBA",                         FAIL),
            (irs,       "EUR", "EUR-LIBOR-BBA",                         FAIL),
            (irs,       "JPY", "JPY-TIBOR-TIBM (5 Banks)",              FAIL),
            (irs,       "JPY", "JPY-TIMOR-TIBM (10 Banks)",             FAIL),
            (irs,       "JPY", "JPY-TIBOR-ZTIBOR",                      FAIL),
            (ois,       "EUR", "EUR-EONIA-OIS-COMPOUND",                SUCCESS),
            (ois,       "GBP", "GBP-WMBA-SONIA-COMPOUND",               SUCCESS),
            (ois,       "JPY", "JPY-TONA-OIS-COMPOUND",                 SUCCESS),
            (ois,       "USD", "USD-Federal Funds-H.15-OIS-COMPOUND",   SUCCESS),
            (ois,       "USD", "USB-Federal Funds-H.15-OIS-COMPOUND",   FAIL),
            (bs,        "AUD", "AUD-BBR-BBSW",                          SUCCESS),
            (bs,        "EUR", "EUR-EURIBOR-Reuters",                   SUCCESS),
            (bs,        "EUR", "EUR-EURIBOR-Telerate",                  FAIL),
            (bs,        "GBP", "GBP-LIBOR-BBA",                         SUCCESS),
            (bs,        "JPY", "JPY-LIBOR-BBA",                         SUCCESS),
            (bs,        "USD", "USD-Federal Funds-H.15",                SUCCESS, {'First Fixing Different 2': False}),
            (fra,       "EUR", "EUR-EURIBOR-Reuters",                   SUCCESS),
            (fra,       "GBP", "GBP-LIBOR-BBA",                         SUCCESS),
            (fra,       "JPY", "JPY-LIBOR-BBA",                         SUCCESS),
            (fra,       "USD", "USD-LIBOR-BBA",                         SUCCESS),
            (fra,       "USD", "USB-LIBOR-BBA",                         FAIL),
            ]]

        for c in cases:
            self.setAndTestEntity(c.product, "Floating Rate Index",
                                  {c.currency:[c.index]}, c.expectation,
                                  c.extras, reverse=True)

    def testCompoundingMethod(self):
        """Test Compounding Method"""

        bs = BasisSwap()
        irs = IRS()

        validCMs = ['E','N','F','S']

        ## doesn't apply for rates :|
        for product in [bs, irs]:
            attr = 'Compounding Method' + (' 2' if product == bs else '')
            for validCM in validCMs:
                self.attrTest(product, attr, validCM, self.assertTrue)

    def testAmortising(self):
        """Test the amortising logic"""

        ## must have a tenor > 1y to test the contents of the
        ## amortising calculation loop
        ## also set the periods to calculate the notionals
        irs = IRS(('USD','2y'))
        irs4 = IRS(('USD','2y',True,False), extraParams={'Amortising': True})
        bs = BasisSwap(('USD','2y'))

        ## different roll payment cases 1-3 matching cases 1-3 below
        irsExtraParams1 = {'Amortising': True,
                           'Fixed Payment Freq': '6m',
                           'Float Payment Freq':'6m',
                           'Float Roll Freq':'3m',
                           'Stub At': 'Start'}
        irsExtraParams2 = {'Amortising': True,
                           'Fixed Payment Freq': '6m',
                           'Float Payment Freq': '1y',
                           'Float Roll Freq': '6m',
                           'Stub At': 'Start'}
        irsExtraParams3 = {'Amortising': True,
                           'Fixed Payment Freq': '3m',
                           'Float Payment Freq': '3m',
                           'Float Roll Freq': '3m',
                           'Stub At': 'Start'}
        bsExtraParams1a = {'Amortising': True,
                           'Float Payment Freq': '6m',
                           'Float Payment Freq 2':'6m',
                           'Float Roll Freq':'6m',
                           'Float Roll Freq 2':'3m',
                           'Stub At': 'Start',
                           'Float Reset Freq': '6m',
                           'Float Reset Freq 2': '6m'}
        bsExtraParams1b = {'Amortising': True,
                           'Float Payment Freq': '6m',
                           'Float Payment Freq 2':'6m',
                           'Float Roll Freq':'3m',
                           'Float Roll Freq 2':'6m',
                           'Stub At': 'Start',
                           'Float Reset Freq': '6m',
                           'Float Reset Freq 2': '6m'}
        bsExtraParams2 = {'Amortising': True,
                          'Float Payment Freq': '6m',
                          'Float Payment Freq 2':'6m',
                          'Float Roll Freq':'6m',
                          'Float Roll Freq 2':'6m',
                          'Stub At': 'Start',
                          'Float Reset Freq': '6m',
                          'Float Reset Freq 2': '6m'}
        bsExtraParams3 = {'Amortising': True,
                          'Float Payment Freq': '3m',
                          'Float Payment Freq 2':'3m',
                          'Float Roll Freq':'3m',
                          'Float Roll Freq 2':'3m',
                          'Stub At': 'Start',
                          'Float Reset Freq': '6m',
                          'Float Reset Freq 2': '6m'}

        ## lazily calculate the assert type based on product
        def lazyCalcAssert(result, msg=''):
            assertType = {
                IRS: self.assertTrue,
                BasisSwap: self.assertTrue
            }
            assertType[product.productType](result,msg=msg)

        ## cases 1-3 match products 1-3 for combinations of payment/roll freqs
        cases1 = [
            ##(test num, assertType, [Fixed Notionals], [Float Notionals])
            ## amortising
            (1, self.assertTrue,
             ['100m','90m','80m','70m'],
             ['100m','100m','90m','90m','80m','80m','70m','70m']),
            (2, self.assertFalse,
             ['100m','85m','70m','55m'],
             ['100m','90m','80m','70m','60m','50m','40m','30m']),
            (3, self.assertFalse,
             ['100m','90m','80m','70m'],
             ['100m','100m','100m','100m','100m','100m','100m','100m']),
            (4, self.assertFalse,
             ['100m','85m','65m','40m'],
             ['100m','100m','100m','100m','100m','100m','100m','100m']),
            (5, self.assertFalse,
             ['100m','85m','100m','100m'],
             ['100m','100m','100m','100m','100m','100m','100m','100m']),
            ## accreting
            (6, self.assertTrue,
             ['100m','110m','120m','130m'],
             ['100m','100m','110m','110m','120m','120m','130m','130m']),
            (7, self.assertFalse,
             ['100m','115m','130m','145m'],
             ['100m','110m','120m','130m','140m','150m','160m','170m']),
            (8, self.assertFalse,
             ['100m','115m','130m','145m'],
             ['100m','90m','80m','70m','60m','50m','40m','30m']),
            (9, self.assertFalse,
             ['100m','115m','120m','1300m'],
             ['100m','110m','120m','130m','140m','150m','160m','170m']),
            ## rollercoaster
            (10, self.assertTrue,
             ['100m','85m','100m','100m'],
             ['100m','100m','85m','85m','100m','100m','100m','100m']),
            (11, self.assertTrue,
             ['100m','120m','100m','100m'],
             ['100m','100m','120m','120m','100m','100m','100m','100m']),
        ]
        ## additional cases for a different (6m/1y/6m freqs
        cases2 = [
            ##(test num, assertType, [Fixed Notionals], [Float Notionals])
            ## rollercoaster
            (12,self.assertTrue,
             ['12m','10m','10m','12m'],
             ['12m','10m','10m','12m']),
            ## TODO: fails for basis swap but works for irs ???
            (13,self.assertFalse,
             ['12m','10m','10m','12m'],
             ['12m','10m','12m','12m']),
            ## fractional notionals - allowed for irs not for bs
            (14,lazyCalcAssert,
             ['12m','10000.1','10000.1','12m'],
             ['12m','10000.1','10000.1','12m']),
        ]
        cases3 = [
            ##(test num, assertType, [Fixed Notionals], [Float Notionals])
            (15,self.assertFalse,
             ['100m','90m','80m','70m','60m','50m','40m','30m'],
             ['100m','90m','50m','70m','60m','50m','20m','30m']),
            ## amortising
            ## fails for basis swap because steps are same on both legs
            (16,self.assertTrue,
             ['100m','90m','50m','70m','60m','50m','20m','30m'],
             ['100m','90m','50m','70m','60m','50m','20m','30m']),
            (17,self.assertTrue,
             ['100m','90m','85m','70m','60m','50m','35m','30m'],
             ['100m','90m','85m','70m','60m','50m','35m','30m']),
        ]

        ## product to test, the notional legs it has, and cases (relating to
        ## payment and roll frequency)
        for product,extra,legs,casel in [(irs,irsExtraParams1,
                                          ('Fixed Notionals','Float Notionals'),cases1),
                                         (irs,irsExtraParams2,
                                          ('Fixed Notionals','Float Notionals'),cases2),
                                         (irs,irsExtraParams3,
                                          ('Fixed Notionals','Float Notionals'),cases3),
                                         (bs,bsExtraParams1a,
                                          ('Float Notionals','Float Notionals 2'),cases1),
                                         (bs,bsExtraParams1b,
                                          ('Float Notionals 2','Float Notionals'),cases1),
                                         (bs,bsExtraParams2,
                                          ('Float Notionals','Float Notionals 2'),cases2),
                                         (bs,bsExtraParams3,
                                          ('Float Notionals','Float Notionals 2'),cases3)]:
            product.setAttributes(extra)
            for num,assertType,leg1Notionals,leg2Notionals in casel:
                if num == 13:
                    print "FIXME: %s: please fix test case 13" % product.productType
                    continue
                ## set notionals to test
                for attr,notionals in [(legs[0],leg1Notionals),
                                       (legs[1],leg2Notionals)]:
                    product[attr] = ';'.join([str(n) for n in notionals])

                self.attrTest(product, 'Amortising', True, assertType)

        ## check zero coupon is not valid
        self.attrTest(irs4, 'Amortising', True, self.assertFalse)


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


if __name__ == "__main__":
    PyscalTestProgram()

