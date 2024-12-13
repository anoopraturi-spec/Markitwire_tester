from pyscal.test.reporting import *
from pyscal.test.reporting.rates import *

import _pyscal
import pyscal
import pyscal.factoryplus
from reporting import gtr
from pyscal.test import PyscalTestProgram, PyscalTestCase
from test_common import gen_curried_tests

from lxml import objectify, etree

cache = fw.serverFunctionCache

def GetBestIssuerLEI(user, parms):
    if parms[1] == 'ONBBKLEA1':
        return 'ESMA;DUMMYBANK114'
    else:
        return 'GLOBAL LEI;ESMAHKTR001T'

cache[('GetBestIssuerLEI', '*', '*', '*')] = GetBestIssuerLEI
cache[('GetPreviousReportInfo', '*', '*', '*', '*', '*', '*', '*')] = GetPreviousReportInfo

def GetRegimePreferencesForLE(user,fn_and_args):
    name, BIC, regime = fn_and_args
    #if regime == 'HKMA' and BIC == 'ONBBKLEA1':
    if regime == 'HKMA':
        r='Corporate;;;;;;;;'
    elif regime == 'HKMA':
        r='Individual;;;;;;;;'
    elif regime == 'EMIR':
        r='I;Yes;address1;address2;addressCity;addressState;addressPost;PAK;'
    else:
        r=';;;;;;;;'
    return r

cache[('GetRegimePreferencesForLE', '*', '*')] = GetRegimePreferencesForLE
cache[('GetDFErrorCorrectionInfo', '*')] = '1;2;3;4;5;6;7;8;9;0'

def GetReportingPreferenceForLE(x, y):
    regime = y[3]
    isSingleSided = y[4]
    if regime == 'EMIR':
        return "CONF;Yes if ESMA;DTCC ETR via DTCC GTR;false;false;false;true;true;false;false;false;{}"
    return ""

cache[('GetReportingPreferenceForLE', '*', '*', '*', '*', '*')] = GetReportingPreferenceForLE

fpml_ns = {'fpml': 'http://www.fpml.org/FpML-5/recordkeeping'}

def get_guid():
    guid = _pyscal._sw_comn_Guid("A"*32)
    guid.generate()
    return str(guid)

def createTrade(productType):

    entity = pyscal.Entity(productType, fw.factories)
    entity['Currency'] = 'USD'
    entity['Tenor'] = '1y'
    entity.nextButton()
    entity.applicationId = int(str(hash(get_guid()))[-6:])
    entity['Direction A'] = 'Pay'
    entity['Participant A'] = pyscal.static_data.bka.id
    entity['Participant B'] = pyscal.static_data.bkb.id
    entity['Party A'] = pyscal.static_data.traderA.defaultLE.bic
    entity['Party B'] = pyscal.static_data.traderB.defaultLE.bic
    entity['Book ID'] = 'Book 1'
    if productType != 'Single Currency Basis Swap':
        entity['Fixed Rate'] = 5.0
    else:
        entity['Designated Maturity'] = '1m'
        entity['Designated Maturity 2'] = '1m'
    entity['Notional'] = 1000000
    entity['USI'] = get_guid()
    entity['USI Namespace'] = '101MARKSRV'
    entity['DF Reporting Side'] = entity['Originator']
    entity['Price Forming Event'] = True
    entity['Master Agreement'] = 'ISDA'
    entity['Master Agreement Ver'] = 'ISDA 1992'
    entity['Master Agreement Report Date'] = datetime.date(2014,1,8)


    if not entity.isValid():
        print entity.errors()
    assert entity.isValid()
    return entity

allProducts = (
    "Single Currency Basis Swap",
    "OIS",
    "Single Currency Interest Rate Swap",
    )

class TestUtiUsiConsistencyChecks(PyscalTestCase):

    def doSetup(self, usi, usins, uti, utins, overrides={}):
        entity = createTrade("Single Currency Interest Rate Swap")
        prefixes = entity.evaluate('GetListAsString("Reporting Prefixes")').split(';')

        entity['USI'] = usi
        entity['USI Namespace'] = usins
        entity['{} UTI'.format(prefixes[0])] = uti
        entity['{} UTI Namespace'.format(prefixes[0])] = utins
        for prefix in prefixes:
            self.assertEqual(entity['{} UTI'.format(prefix)], uti)
            self.assertEqual(entity['{} UTI Namespace'.format(prefix)], utins)
        for attr, value in overrides.iteritems():
            entity.entity.SetAttributeNoNotify(attr, value, -1)

        return entity, prefixes

    def testUsiUtiConsistent(self):
        entity, prefixes = self.doSetup('FOOBAR', '1234567890', 'FOOBAR', '1234567890')
        self.assertEqual(entity.AreUxIConsistent(False, False, -1), True)
        self.assertEqual(entity.AreUxIConsistent(True, False, -1), True)
        for prefix in prefixes:
            self.assertEqual(entity.validateAttribute("{} UTI Namespace".format(prefix)), (_pyscal.ErrorSeverity.ES_NoError, []))

        # New major with inconsistent values, previous version consistent: entity invalid
        entity = entity.createNewMajorVersion()
        entity.minorVersion = 1
        entity.entity.SetAttributeNoNotify('JF UTI', 'JF_UTI', -1)
        self.assertEqual(entity.AreUxIConsistent(False, False, -1), False)
        self.assertEqual(entity.AreUxIConsistent(True, False, -1), False)
        for prefix in prefixes:
            self.assertEqual(entity.validateAttribute("{} UTI Namespace".format(prefix)), (_pyscal.ErrorSeverity.ES_Error, [u'UTI values must match.']))

        # New minor based on previous version with inconsistent value: entity valid
        entity = entity.createNewMinorVersion(pyscal.static_data.traderB.userName, 'Recipient')
        entity.minorVersion = 2
        self.assertEqual(entity.AreUxIConsistent(False, False, -1), False)
        self.assertEqual(entity.AreUxIConsistent(True, False, -1), False)
        for prefix in prefixes:
            self.assertEqual(entity.validateAttribute("{} UTI Namespace".format(prefix)), (_pyscal.ErrorSeverity.ES_NoError, []))

    def testUsiNullButWillBeGenerated(self):
        entity, prefixes = self.doSetup(None, '1234567890', 'FOOBAR', '1234567890')
        self.assertEqual(entity.AreUxIConsistent(False, False, -1), True)
        self.assertEqual(entity.AreUxIConsistent(True, False, -1), True)
        for prefix in prefixes:
            self.assertEqual(entity.validateAttribute("{} UTI Namespace".format(prefix)), (_pyscal.ErrorSeverity.ES_NoError, []))

    def testUsiAndUtisDifferent(self):
        entity, prefixes = self.doSetup('FOOBAR', '1234567890', 'FOOBAR_UTI', '1234567890_UTI', {'JF UTI': 'JF_UTI'})
        self.assertEqual(entity.AreUxIConsistent(False, False, -1), False)
        self.assertEqual(entity.AreUxIConsistent(True, False, -1), False)
        for prefix in prefixes:
            self.assertEqual(entity.validateAttribute("{} UTI Namespace".format(prefix)), (_pyscal.ErrorSeverity.ES_Error, [u'UTI values must match.']))

        # New major based on legacy trade with inconsistent values : entity valid
        entity = entity.createNewMajorVersion()
        self.assertEqual(entity.AreUxIConsistent(False, False, -1), False)
        self.assertEqual(entity.AreUxIConsistent(True, False, -1), False)
        for prefix in prefixes:
            self.assertEqual(entity.validateAttribute("{} UTI Namespace".format(prefix)), (_pyscal.ErrorSeverity.ES_NoError, []))

    def testUsiDifferentToUtis(self):
        entity, prefixes = self.doSetup('FOOBAR', '1234567890', 'FOOBAR_UTI', '1234567890')
        self.assertEqual(entity.AreUxIConsistent(False, False, -1), True)
        self.assertEqual(entity.AreUxIConsistent(True, False, -1), False)
        for prefix in prefixes:
            self.assertEqual(entity.validateAttribute("{} UTI Namespace".format(prefix)), (_pyscal.ErrorSeverity.ES_NoError, []))

        # New major based on legacy trade with inconsistent values : entity valid
        entity = entity.createNewMajorVersion()
        self.assertEqual(entity.AreUxIConsistent(False, False, -1), True)
        self.assertEqual(entity.AreUxIConsistent(True, False, -1), False)
        for prefix in prefixes:
            self.assertEqual(entity.validateAttribute("{} UTI Namespace".format(prefix)), (_pyscal.ErrorSeverity.ES_NoError, []))

    def testUtisDifferentButAllowed(self):
        # with SetUserPermission("ReportAll.AllowDifferentUTI"):
        pass

    def testUsiDifferentToUtisButAllowed(self):
        # with SetUserPermission("ReportAll.AllowDifferentUTI"):
        pass

class TestCase(PyscalTestCase):

    def getDirectTrade(self, productType, set_piti=False, backload=False, side='Originator', singleSided = False):
        entity = createTrade(productType)
        if set_piti:
            entity['Private Internal Trade ID'] = get_guid()
        if backload:
            entity['Backload Indicator'] = True
        if singleSided:
            entity['Single Sided'] = True
            entity['Manual Confirm'] = True
            entity['CB Non Member Deal'] = True
            entity['CB Clearing Timestamp'] = "26 Jan 2014 12:21:38"
            entity['Off Platform Confirmed'] = 'Electronic'
        entity['Have Break'] = True
        entity['USI'] = get_guid()
        entity['ES Within Jurisdiction'] = True
        entity['ES Report CONF'] = 'Yes if ESMA'
        entity['ES Report PTC'] = 'Yes if ESMA'
        #entity['ES Intermediary Via'] = 'DTCCGTR'
        entity['ES UTI Namespace'] = '0000452A'

        entity['Branch Location'] = 'BFA'
        #entity['Beneficiary ID Prefix'] = 'AVOX'
        #entity['Beneficiary ID Value'] = '66655aaa'
        entity['Commercial Activity'] = True
        entity['Collateral Portfolio Code'] = '7454567'
        entity['Compression'] = True

        entity.save()
        other_entity = entity.createNewMinorVersion(pyscal.static_data.traderB.userName, 'Recipient')
        if set_piti:
            other_entity['Private Internal Trade ID'] = get_guid()
        other_entity['Process State'] = 'Done'
        other_entity['Private Booking State'] = 'Released'
        other_entity['ES Within Jurisdiction'] = True
        other_entity['ES Report CONF'] = 'Yes if ESMA'
        other_entity['ES Report PTC'] = 'Yes if ESMA'
        other_entity['ES UTI Namespace'] = '0000452A'
        entity = other_entity.createNewMinorVersion(pyscal.static_data.traderA.userName, 'Originator')
        entity['Process State'] = 'Done'
        entity['Private Booking State'] = 'Released'
        if not entity.isValid():
            print entity.validate()
        assert entity.isValid()
        return entity if side == 'Originator' else other_entity

    def getAmendedTrade(self, productType, setUsi):
        entity = self.getDirectTrade(productType)
        if not setUsi:
            entity['USI'] = ''
        genDirectReport = True
        if genDirectReport:
            requests = GetReportRequests(entity, 'Originator', action='Feed')
            reports = [GenerateReport(request, entity) for request in requests]
            self.assertEqual(len(reports), 1)
            requests2 = GetReportRequests(entity, 'Recipient', action='Feed')
            reports2 = [GenerateReport(request, entity) for request in requests2]
            doc = objectify.fromstring(reports[0])
        entity = amend(entity)
        entity['ES Report PTC'] = 'Yes if ESMA'
        return entity

    @gen_curried_tests(
                       setUsi = [False, True],
                       productType = allProducts,
                       side = ['Originator', 'Recipient']
                       )
    def testAmend(self, setUsi, productType, side):
        amended = self.getAmendedTrade(productType, setUsi)
        requests = GetReportRequests(amended, side, action='Feed')
        reports = [GenerateReport(request, amended) for request in requests]
        self.assertEqual(len(reports), 1)
        doc = objectify.fromstring(reports[0])
        #partyTradeIdentifier = doc['{http://www.fpml.org/FpML-5/recordkeeping}amendment'].trade.tradeHeader.partyTradeIdentifier

    @gen_curried_tests(
                       set_piti = [False],
                       backload = [False],
                       productType = ["Single Currency Interest Rate Swap"],
                       side = ['Originator']
                       )
    def testDirectSingleSided(self, set_piti, backload, productType, side):
        """ Test mainly for CB Principal reporting, CB-Client case """
        entity = self.getDirectTrade(productType, set_piti, backload, side, True)
        requests = GetReportRequests(entity, side, action='Feed')
        #print(requests)
        reports = [GenerateReport(request, entity) for request in requests]
        #print(reports[0])
        self.assertEqual(len(reports), 1)

        doc = objectify.fromstring(reports[0])
        partyTradeInformation = doc.trade.tradeHeader.partyTradeInformation

        self.assertEqual(str(partyTradeInformation[0].clearingStatus.text), 'true')
        #print(etree.tostring(partyTradeInformation.timestamps.cleared,pretty_print=True))
        self.assertEqual(str(partyTradeInformation[0].timestamps.cleared.text), '2014-01-26T12:21:38Z')

    @gen_curried_tests(
                       set_piti = [True, False],
                       backload = [True, False],
                       productType = allProducts,
                       side = ['Originator', 'Recipient']
                       )
    def testDirect(self, set_piti, backload, productType, side):
        productSubTypeMap = {
            "Single Currency Basis Swap": "BasisSwap",
            "OIS": "OvernightIndexSwap",
            "Single Currency Interest Rate Swap": "IrsFloatingVsFixed",
            }

        entity = self.getDirectTrade(productType, set_piti, backload, side)

        requests = GetReportRequests(entity, side, action='Feed')
        #print(requests)
        reports = [GenerateReport(request, entity) for request in requests]

        self.assertEqual(len(reports), 1)

        doc = objectify.fromstring(reports[0])
        # eventId and correlationId have to match otherwise the hktr rejects it
        sideLetter = 'A' if side == 'Originator' else 'B'
        betaGammaIndicator = ''
        if requests[0]['tradeFacet'] == 'Beta':
            betaGammaIndicator = '1'
        elif requests[0]['tradeFacet'] == 'Gamma':
            betaGammaIndicator = '2'
        minorVersion = '' if entity.entity.GetMinorVersionNo().IsNull() else entity.entity.GetMinorVersionNo().GetValue()
        eventCorrelationId = "{}x{}x{}{}{}".format(entity.applicationId, entity.entity.GetMajorVersionNo(), minorVersion, sideLetter, betaGammaIndicator)
        #self.assertEqual(doc['{http://www.fpml.org/FpML-5/recordkeeping}correlationId'], eventCorrelationId)

        party = doc['{http://www.fpml.org/FpML-5/recordkeeping}party']
        expectedParties = [
            ['MarkitSERV', 'http://www.dtcc.com/coding-scheme/party-id', '0000452A'],
            ['partyA', "http://www.markitwire.com/spec/2012/coding-scheme/legal-entity-name", "DUMMYBANK114"],
            ['partyB', "http://www.fpml.org/coding-scheme/external/iso17442", "ESMAHKTR001T"],
            ['ConfirmationPlatform', 'http://www.dtcc.com/free-format-text', 'MarkitSERV'],
            ]

        beneficiary = ['beneficiary', 'http://www.markitwire.com/spec/2012/coding-scheme/legal-entity-name', 'DUMMYBANK114'] if side == 'Originator' else ['beneficiary', "http://www.fpml.org/coding-scheme/external/iso17442", "ESMAHKTR001T"]
        expectedParties.append(beneficiary)

        self.assertEqual([[party.get('id'), party.partyId.get('partyIdScheme'), party.partyId] for party in party], expectedParties)

        partyTradeIdentifier = doc.xpath("fpml:trade/fpml:tradeHeader/fpml:partyTradeIdentifier", namespaces={"fpml": "http://www.fpml.org/FpML-5/recordkeeping"})
        self.assertEqual(partyTradeIdentifier[0].xpath("fpml:tradeId[@tradeIdScheme = 'http://www.fpml.org/coding-scheme/external/unique-transaction-identifier']/text()", namespaces = fpml_ns), ["{}{}".format('MARKITWIRE',str(entity.applicationId)),])
        self.assertEqual(partyTradeIdentifier[1].xpath("fpml:tradeId[@tradeIdScheme = 'http://www.dtcc.com/internal_Referenceid']/text()", namespaces = fpml_ns), [str(entity.applicationId),])

        partyTradeInformation = doc.trade.tradeHeader.partyTradeInformation
        parties = ['partyA', 'partyB']
        if side == 'Recipient':
            parties.reverse()
        parties.insert(0,'MarkitSERV')

        self.assertEqual([pti.partyReference.get('href') for pti in partyTradeInformation], parties)
        self.assertEqual(str(pti[0]['{http://www.fpml.org/FpML-5/recordkeeping}category']), 'False')
        if side == 'Originator':
            #doc = objectify.fromstring(reports[0])
            #print(etree.tostring(doc, pretty_print=True))
            if not set_piti:
                self.assertEqual(partyTradeIdentifier[2].xpath("fpml:tradeId[@tradeIdScheme = 'http://www.dtcc.com/internal_Referenceid']/text()", namespaces = fpml_ns), [str(entity.applicationId),])
            #print(reports)
            self.assertEqual(str(pti[0]['{http://www.fpml.org/FpML-5/recordkeeping}collateralPortfolio']), '7454567')
            self.assertEqual(str(pti[1]['{http://www.fpml.org/FpML-5/recordkeeping}isAccountingHedge']), 'True')
            self.assertEqual(str(pti[1]['{http://www.fpml.org/FpML-5/recordkeeping}category'][0]), 'True')
            self.assertEqual(pti[1]['{http://www.fpml.org/FpML-5/recordkeeping}category'][0].get('categoryScheme'), 'http://www.dtcc.com/compressed_trade')
            self.assertEqual(pti[1]['{http://www.fpml.org/FpML-5/recordkeeping}category'][1], 'Principal')
            self.assertEqual(pti[1]['{http://www.fpml.org/FpML-5/recordkeeping}category'][1].get('categoryScheme'), 'http://www.dtcc.com/trading_capacity')
            # Add the following tests once trade-by-trade updating has been implemented.
            #print(etree.tostring(doc,pretty_print=True))
            #self.assertEqual(doc['{http://www.fpml.org/FpML-5/recordkeeping}trade'].documentation.masterAgreement.masterAgreementType, 'ISDA')

            #self.assertEqual(doc['{http://www.fpml.org/FpML-5/recordkeeping}trade'].documentation.masterAgreement.masterAgreementVersion, 'ISDA 1992')
            #self.assertEqual(doc['{http://www.fpml.org/FpML-5/recordkeeping}trade'].documentation.masterAgreement.masterAgreementReportDate, '2014-01-08')
        else:
            self.assertEqual(str(pti[1]['{http://www.fpml.org/FpML-5/recordkeeping}isAccountingHedge']), 'False')
            self.assertEqual(pti[1]['{http://www.fpml.org/FpML-5/recordkeeping}category'], 'Principal')
            self.assertEqual(pti[1]['{http://www.fpml.org/FpML-5/recordkeeping}category'].get('categoryScheme'), 'http://www.dtcc.com/trading_capacity')

        self.assertEqual(doc['{http://www.fpml.org/FpML-5/recordkeeping}trade'].swap.primaryAssetClass, "InterestRate")

        #self.assert_(reports[0].find('earlyTerminationProvision') == -1)

        #self.assertEqual(doc.newTrade['{http://www.fpml.org/FpML-5/recordkeeping}trade'].swap.xpath("fpml:productType[@productTypeScheme = 'http://www.hkicl.com.hk/scheme/hktr/product-sub-type']", namespaces = fpml_ns), [productSubTypeMap[productType],])

if __name__ == "__main__":
    PyscalTestProgram()
