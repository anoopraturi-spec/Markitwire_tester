import datetime
import itertools
from collections import namedtuple, OrderedDict

import pyscal
import _pyscal
import pyscal.factoryplus
from pyscal.test.clearing.product import *
from pyscal.test.clearing.check import *
from pyscal.test import PyscalTestProgram, PyscalTestCase

isClearingMandatoryPerProduct = 'CFTC_IsClearingMandatoryPerProduct()'
LELE_Exempted = 'MC_CheckRules({Party A}, {Party B}, "DF", "CFTC", "Mandatory Clearing Exempt")'
Extraterritorial = 'MC_IsExtraterritorial({Party A}, {Party B}, "DF")'
DateExempted = 'CFTC_DateExempted({Party A}, {Party B})'
BlockLEPartyA = 'IsAgentLE({Party A})'
BlockLEPartyB = 'IsAgentLE({Party B})'
isClearingMandatory = 'CFTC_IsClearingMandatory({Party A}, {Party B})'

traderA = pyscal.static_data.traderA
traderB = pyscal.static_data.traderB


def _getUserFromBIC(func):
    def inner(user, key):
        user = traderA if key[1] == traderA.defaultLE.bic else traderB
        return func(user, key)
    return inner

@_getUserFromBIC
def GetReportingLevelForLE(user, key):
    return '%s;false;%s;;' % (user.category, user.category)

@_getUserFromBIC
def GetLELEReportingRules(user, key):
    return user.GetLELEReportingRules

@_getUserFromBIC
def CheckMandatoryClearing(user, key):
    return user.CheckMandatoryClearing

def GetAllowedClearingHouses(user, key):
    return ';LCH;CME;HKX'

fw = pyscal.factoryplus.FactoriesWrapper()
sysAttrs = fw.globalAttributeCache
cache = fw.serverFunctionCache
cache[('GetReportingLevelForLE', '*', '*', '*')] = GetReportingLevelForLE
cache[('GetLELEReportingRules', '*', '*')] = GetLELEReportingRules
cache[('CheckMandatoryClearing', '*', '*', '*', '*')] = CheckMandatoryClearing
cache[('GetAllowedClearingHouses', '*', '*', '*')] = GetAllowedClearingHouses



class TestMandatoryClearing(PyscalTestCase):

    def _createRatesEntity(self, product, currency, index, tradeDate, partyABIC, partyBBIC):
        entity = pyscal.Entity(product, fw.factories)
        entity['Currency'] = currency
        if product == 'FRA':
            entity['Start Date Tenor'] = '1m'
            entity['End Date Tenor'] = '7m'
        entity.nextButton()
        if product == 'Single Currency Interest Rate Swap':
            entity['Float Roll Freq'] = '1y'
        entity['Floating Rate Index'] = index

        if product == 'Single Currency Basis Swap':
            entity['Floating Rate Index 2'] = index
            entity['Designated Maturity'] = '1y'
            entity['Designated Maturity 2'] = '1y'

        entity['Party A'] = partyABIC
        entity['Party B'] = partyBBIC
        entity['Trade Date'] = tradeDate
        entity['End Date'] = entity['Trade Date'] + datetime.timedelta(days=365)

        return entity


    def _createCreditEntity(self, product, indexFamily, indexName, indexTerm, indexSeries, indexVersion, isTranche, tradeDate, partyABIC, partyBBIC):
        entity = pyscal.Entity(product, fw.factories)
        entity['Index Family'] = indexFamily
        entity['Index Name'] = indexName.format(indexSeries, indexVersion)
        entity['Index Term'] = indexTerm
        entity['Index Series'] = indexSeries
        entity['Index Version'] = indexVersion
        entity.nextButton()
        entity['Tranche'] = isTranche
        entity['Party A'] = partyABIC
        entity['Party B'] = partyBBIC
        entity['Trade Date'] = tradeDate
        return entity


    def _getTradeDate(self, product, indexFamily, case):
        if isinstance(case.tradeDate, datetime.date):
            return case.tradeDate
        category = case.categoryExpected
        if product == 'CDS Index' and indexFamily == 'ITRAXX-European':
            compDateType = 'MandatoryClearCompDatesiTraxx'
        else:
            compDateType = 'MandatoryClearCompDates'
        compDate = sysAttrs[compDateType].split(';')[category-1]
        tradeDate = datetime.datetime.strptime(compDate, '%d/%m/%Y')
        if case.tradeDate == 'oneDayBefore':
            tradeDate -= datetime.timedelta(days=1)
        return tradeDate


    def _createEntity(self, entityArgs, case):
        traderA.category = case.categoryA
        traderB.category = case.categoryB
        for field in ['GetLELEReportingRules', 'CheckMandatoryClearing']:
            for trader in [traderA, traderB]:
                setattr(trader, field, getattr(case, field))
        product, indexFamily = entityArgs[:2]
        entityArgs += (self._getTradeDate(product, indexFamily, case),
                       case.partyABIC, case.partyBBIC)
        if entityArgs[0] == 'CDS Index':
            return self._createCreditEntity(*entityArgs)
        else:
            return self._createRatesEntity(*entityArgs)


    def testMandatoryClearing(self):
        MCEntities = [
            ('Single Currency Interest Rate Swap', 'USD', 'USD-LIBOR-BBA'),
            ('Single Currency Interest Rate Swap', 'EUR', 'EUR-EURIBOR-Reuters'),
            ('Single Currency Interest Rate Swap', 'GBP', 'GBP-LIBOR-BBA'),
            ('Single Currency Interest Rate Swap', 'JPY', 'JPY-LIBOR-BBA'),
            ('Single Currency Basis Swap', 'USD', 'USD-LIBOR-BBA'),
            ('Single Currency Basis Swap', 'EUR', 'EUR-EURIBOR-Reuters'),
            ('Single Currency Basis Swap', 'GBP', 'GBP-LIBOR-BBA'),
            ('Single Currency Basis Swap', 'JPY', 'JPY-LIBOR-BBA'),
            ('FRA', 'USD', 'USD-LIBOR-BBA'),
            ('FRA', 'EUR', 'EUR-EURIBOR-Reuters'),
            ('FRA', 'GBP', 'GBP-LIBOR-BBA'),
            ('FRA', 'JPY', 'JPY-LIBOR-BBA'),
            ('OIS', 'USD', 'USD-Federal Funds-H.15-OIS-COMPOUND'),
            ('OIS', 'EUR', 'EUR-EONIA-OIS-COMPOUND'),
            ('OIS', 'GBP', 'GBP-WMBA-SONIA-COMPOUND'),
            ('CDS Index', 'CDX', 'CDX.NA.IG.{}(-V{})', '3Y', 15, 1, False),
            ('CDS Index', 'CDX', 'CDX.NA.IG.{}(-V{})', '5Y', 11, 1, False),
            ('CDS Index', 'CDX', 'CDX.NA.IG.{}(-V{})', '7Y', 8, 1, False),
            ('CDS Index', 'CDX', 'CDX.NA.IG.{}(-V{})', '10Y', 8, 1, False),
            ('CDS Index', 'CDX', 'CDX.NA.HY.{}(-V{})', '5Y', 11, 1, False),
            ('CDS Index', 'ITRAXX-European', 'iTraxx Europe Series {} Version {}', '5Y', 10, 1, False),
            ('CDS Index', 'ITRAXX-European', 'iTraxx Europe Series {} Version {}', '10Y', 7, 1, False),
            ('CDS Index', 'ITRAXX-European', 'iTraxx Europe Crossover Series {} Version {}', '5Y', 10, 1, False),
            ('CDS Index', 'ITRAXX-European', 'iTraxx Europe HiVol Series {} Version {}', '5Y', 10, 1, False)
            ]

        nonMCEntities = [
            ('Single Currency Interest Rate Swap', 'AUD', 'AUD-LIBOR-BBA'),
            ('Single Currency Basis Swap', 'AUD', 'AUD-LIBOR-BBA'),
            ('FRA', 'AUD', 'AUD-LIBOR-BBA'),
            ('OIS', 'AUD', 'AUD-AONIA-OIS-COMPOUND'),
            ('OIS', 'JPY', 'JPY-TONA-OIS-COMPOUND'),
            ('CDS Index', 'CDX', 'CDX.NA.HY.{}(-V{})', '3Y', 15, 1, False),
            ('CDS Index', 'CDX', 'CDX.NA.HY.{}(-V{})', '7Y', 8, 1, False),
            ('CDS Index', 'CDX', 'CDX.NA.HY.{}(-V{})', '10Y', 8, 1, False),
            ('CDS Index', 'ITRAXX-European', 'iTraxx Europe Series {} Version {}', '3Y', 15, 1, False),
            ('CDS Index', 'ITRAXX-European', 'iTraxx Europe Crossover Series {} Version {}', '10Y', 7, 1, False),
            ('CDS Index', 'ITRAXX-European', 'iTraxx Europe HiVol Series {} Version {}', '10Y', 7, 1, False),
            ('CDS Index', 'CDX', 'CDX.NA.IG.{}(-V{})', '10Y', 8, 1, True),
            ('CDS Index', 'CDX', 'CDX.NA.HY.{}(-V{})', '5Y', 11, 1, True),
            ('CDS Index', 'ITRAXX-European', 'iTraxx Europe Series {} Version {}', '5Y', 10, 1, True),
            ]

        TestCase = namedtuple('TestCase', ['categoryA', 'categoryB', 'categoryExpected', 'tradeDate',
                                           'partyABIC', 'partyBBIC', 'GetLELEReportingRules', 'CheckMandatoryClearing', 'exempt'])
        # Default values should not fail any step, ie trade is mandatory clearable.
        def case(categoryA, categoryB, categoryExpected,
                 tradeDate=None,
                 partyABIC=traderA.defaultLE.bic,
                 partyBBIC=traderB.defaultLE.bic,
                 GetLELEReportingRules='', CheckMandatoryClearing='true',
                 exempt=None):
            return TestCase(categoryA, categoryB, categoryExpected, tradeDate,
                            partyABIC, partyBBIC, GetLELEReportingRules, CheckMandatoryClearing, exempt)

        MCCases = [
            case( 1,  1,  1),
            case(-1, -1,  3),
            case(-1,  1,  3),
            case( 2, -1,  3),
            case( 1,  3,  3),
            case( 2,  1,  2),
            case( 1,  1,  1, GetLELEReportingRules='DF;CFTC;Mandatory Clearing Exempt;false'),
            case( 1,  1,  1, GetLELEReportingRules='DF;CFTC;Mandatory Clearing Exempt;false;foo;bar;baz;true'),
            case( 1,  1,  1, GetLELEReportingRules='foo;bar;baz;true'),
            ]
        nonMCCases = [
            case(-1, -1,  3, tradeDate='oneDayBefore', exempt=DateExempted),
            case(-1,  1,  1, tradeDate='oneDayBefore', exempt=DateExempted),
            case( 2, -1,  2, tradeDate='oneDayBefore', exempt=DateExempted),
            case( 1,  1,  1, tradeDate='oneDayBefore', exempt=DateExempted),
            case( 1,  3,  3, tradeDate='oneDayBefore', exempt=DateExempted),
            case( 2,  1,  2, tradeDate='oneDayBefore', exempt=DateExempted),
            case( 1,  1,  1, tradeDate=datetime.date(2012, 12, 31), exempt=DateExempted),
            case( 1,  1,  1, GetLELEReportingRules='DF;CFTC;Mandatory Clearing Exempt;true', exempt=LELE_Exempted),
            case( 1,  1,  1, GetLELEReportingRules='DF;CFTC;Mandatory Clearing Exempt;true;foo;bar;baz;false', exempt=LELE_Exempted),
            # FIXME: the check in the templates is:
            # ServerFunction("CheckMandatoryClearing", "false", PartyA, PartyB, productGroup, "DF") == false
            # which means that if the server function returns blank because it hasn't been implemented
            # or there is no data then its assumed true, which is probably not correct.
            # case( 1,  1,  1, CheckMandatoryClearing='', exempt=Extraterritorial),
            case( 1,  1,  1, CheckMandatoryClearing='false', exempt=Extraterritorial),
            # case( 1,  1,  1, partyABIC='BLOCKLEA', exempt=BlockLEPartyA),
            # case( 1,  1,  1, partyBBIC='BLOCKLEB', exempt=BlockLEPartyB),
            ]

        # MC paths
        cases = [(entity, case) for entity, case in itertools.product(MCEntities, MCCases)]

        # Non-MC paths - exempt at isClearingMandatoryPerProduct
        cases += [(entity, MCCases[0]._replace(exempt=isClearingMandatoryPerProduct)) for entity in nonMCEntities]

        # Non-MC paths - exempt at case.exempt
        cases += [(MCEntities[0], case) for case in nonMCCases]

        for entityArgs, case in cases:
            entity = self._createEntity(entityArgs, case)
            self._assertMCState(entity, case.exempt)
            entity.purge()


    def _assertMCState(self, entity, exempt):
        steps = OrderedDict([
                (isClearingMandatoryPerProduct, True),
                (LELE_Exempted, False),
                (Extraterritorial, False),
                (DateExempted, False),
                (BlockLEPartyA, False),
                (BlockLEPartyB, False),
                (isClearingMandatory, True),
                ])
        for step, expected in steps.items():
            actual = entity.evaluate(step)
            if step == exempt:
                self.assertEqual(not expected, actual)
                break
            else:
                self.assertEqual(expected, actual)
        expected = ['CFTC'] if exempt is None else []
        actual = list(entity['Mandatory Clearing'])
        self.assertEqual(expected, actual)


    def testObligationToClear(self):
        """Check that Obligation To Clear attribute defaults to the correct value -
        """
        for ich, mc, expected in [
                # Obligation To Clear must be intialises to False if Bilateral
                # Clearing House and Mandatory Clearing has not been set.
                ('', '', False),
                # Obligation To Clear must be True if Bilateral Clearing House has been set.
                ('LCH', '', True),
                # Obligation To Clear must be True if Bilateral Clearing
                # House, regardless if Mandatory Clearing has been set.
                ('LCH', 'CFTC;JFSA', True)]:
            irs = IRS()
            irs['Intended Clearing House'] = ich
            irs['Mandatory Clearing'] = mc
            self.assertEqual(irs['Obligation To Clear'], expected)
            irs.purge()

        testCases = list(itertools.product(
                ['', 'CFTC', 'JFSA', 'CFTC;JFSA'],
                ['', 'CFTC'],
                ['', 'CFTC']))
        testCases += list(itertools.product(
                ['CFTC;JFSA'],
                ['CFTC', 'CFTC;JFSA'],
                ['CFTC', 'CFTC;JFSA']))

        # If Mandatory Clearing has been set with a list of
        # jurisdictions, then if any jurisdiction is not exempt for
        # both party, set Obligation To Clear to True
        for mc, partyAExempt, partyBExempt in testCases:
            jurisdictions = mc.split(';')
            expected = any(juris not in partyAExempt and juris not in partyBExempt for juris in jurisdictions)
            irs = IRS()
            irs['Mandatory Clearing'] = mc
            irs['Clearing Exemption A'] = partyAExempt
            irs['Clearing Exemption B'] = partyBExempt
            self.assertEqual(irs['Obligation To Clear'], expected)
            irs.purge()

    def testClearingExemptionJurisdiction(self):
        irs = IRS()
        irs['Intended Clearing House'] = 'LCH'
        irs['Mandatory Clearing'] = ''
        irs['Clearing Exemption A'] = 'JFSA'
        irs['Clearing Exemption B'] = 'JFSA'

        result, messages = irs.validate()
        self.assertEqual(_pyscal.ES_Error, result)

        self.assertEqual( u'This jurisdiction does not allow exemptions - JFSA' in messages, True)

        jfsaExemption = irs.evaluate('AllowsExemption("JFSA")')
        self.assertEqual(False, jfsaExemption)

        cftcExemption = irs.evaluate('AllowsExemption("CFTC")')
        self.assertEqual(True, cftcExemption)

    def testIntendedClearingHouse(self):
        for attr, value in {'category': 1,
                            'GetLELEReportingRules': 'DF;CFTC;Mandatory Clearing Exempt;false',
                            'CheckMandatoryClearing': 'true'}.items():
            for trader in [traderA, traderB]:
                setattr(trader, attr, value)

        entity = pyscal.Entity('Single Currency Interest Rate Swap', fw.factories)
        entity['Currency'] = 'USD'
        entity.nextButton()
        entity['Float Roll Freq'] = '1y'
        entity['Floating Rate Index'] = 'USD-LIBOR-BBA'

        entity['Party A'] = traderA.defaultLE.bic
        entity['Party B'] = traderB.defaultLE.bic
        entity['Trade Date'] = datetime.date.today()
        entity['End Date'] = entity['Trade Date'] + datetime.timedelta(days=365)


        entity['Client Clearing Deal'] = True
        entity['Auto Send For Clearing'] = True
        self.assertEqual(entity['Intended Clearing House'], None)

        #For MWDEV-35545, before the bug was fixed, the first time you set ICH attribute to something,
        #the value sticks.  However, the second time you do it, it's set to empty.  Therefore,
        #until the fix was implemented, the second assertEqual below would fail.  After the fix, it
        #will pass. This bug happens when GetAllowedClearingHouses return empty for its first
        #(which is taken as default) value.
        entity['Intended Clearing House'] = 'LCH'
        self.assertEqual(entity['Intended Clearing House'], 'LCH')
        entity['Intended Clearing House'] = 'CME'
        self.assertEqual(entity['Intended Clearing House'], 'CME')

if __name__ == "__main__":
    PyscalTestProgram()
