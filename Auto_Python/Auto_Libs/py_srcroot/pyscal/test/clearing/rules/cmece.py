
from pyscal.test.clearing.product import *
from pyscal.test.clearing.check import *

## class to evaluate arbitrary mark pascal code
class CheckRules(SetAndCheckEntity):

    rulebase = 'Clearing House CMECE'
    chbic = 'XCMEUS4FXCE'
    clearingHouseData.update({
        'Intended Clearing House': chbic,
        'Client Clearing Deal': True,
        'Auto Send For Clearing': True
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
                  ('EUR',), ('GBP',), ('HUF',), ('JPY',), ('NOK',),
                  ('PLN',), ('SEK',), ('USD',), ('ZAR',)],
            OIS: [('EUR',), ('GBP',), ('JPY',), ('USD',)],
            BasisSwap: [('EUR',), ('GBP',), ('JPY',), ('USD',)],
            FRA: [('EUR',), ('JPY',), ('USD',)],
        }
        for key in valid:
            self.checkProduct(key, valid[key], self.assertTrue)

    def testInvalidProduct(self):
        """Try to submit an invalid product or template"""
        invalid = {
            CCBS: [('EUR', 'USD', '1y'), ('GBP','CAD','1y')],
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
            EIO: [('S&P500INDEX','.SPX','WCB','AmericasMaster','European'),
                  ('FTSE 100 IDX','.FTSE','LSE','European Master','European')],
            ESO: [('IBM ORD', 'IBM.DE','GER','US4592001014','European Master','American')]
        }
        for key in invalid:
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

    def testIndexTenors(self):
        indexTenors = {
            FRA: {
                'EUR': ['3w','3m','6m'],
                'GBP': ['3m','6m'],
                'JPY': ['3m','6m'],
                'USD': ['3m','6m'],
            }
        }

        for product in indexTenors:
            self.setAndTestEntity(product(), 'Index Tenor 1',
                                  indexTenors[product],
                                  self.assertTrue)
            self.setAndTestEntity(product(), 'Index Tenor 2',
                                  indexTenors[product],
                                  self.assertTrue,
                                  extraParams={'Index Tenor 1': '3m',
                                               'Linear Interpolation': True})

    def testBasisSwapCombinations(self):
        """Test the Floating Rate Index combinations for Basis Swaps"""
        validCombinations = {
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

if __name__ == "__main__":
    PyscalTestProgram()

