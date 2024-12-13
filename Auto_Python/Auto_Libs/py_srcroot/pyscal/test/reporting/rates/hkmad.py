from pyscal.test.reporting import *
from pyscal.test.reporting.rates import *

import _pyscal
import pyscal
import pyscal.factoryplus
from reporting import gtr
from pyscal.test import PyscalTestProgram, PyscalTestCase

from lxml import objectify, etree

cache = fw.serverFunctionCache

def GetBestIssuerLEI(user, parms):
    if parms[1] == 'ONBBKLEA1':
        return 'HKMA;DUMMYBANK114'
    else:
        return 'GLOBAL LEI;HKMAHKTR001T'

cache[('GetBestIssuerLEI', '*', '*', '*')] = GetBestIssuerLEI
cache[('GetPreviousReportInfo', '*', '*', '*', '*', '*', '*', '*')] = GetPreviousReportInfo

def GetRegimePreferencesForLE(user,fn_and_args):
    name, BIC, regime = fn_and_args
    #if regime == 'HKMA' and BIC == 'ONBBKLEA1':
    if regime == 'HKMA':
        r='Corporate;;;;;;;;'
    elif regime == 'HKMA':
        r='Individual;;;;;;;;'
    elif regime == 'ESMA':
        r='AssuranceUndertaking;;;;;;;;'
    else:
        r=';;;;;;;;'
    return r

cache[('GetRegimePreferencesForLE', '*', '*')] = GetRegimePreferencesForLE
cache[('GetDFErrorCorrectionInfo', '*')] = '1;2;3;4;5;6;7;8;9;0'

fpml_ns = {'fpml': 'http://www.fpml.org/FpML-5/reporting'}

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

    if not entity.isValid():
        print entity.errors()
    assert entity.isValid()
    return entity

allProducts = (
    "Single Currency Basis Swap",
    "OIS",
    "Single Currency Interest Rate Swap",
    )

class TestCase(PyscalTestCase):

    def testDirect(self):
        for set_piti in [True, False]:
            for backload in [True, False]:
                productSubTypeMap = {
                    "Single Currency Basis Swap": "BasisSwap",
                    "OIS": "OvernightIndexSwap",
                    "Single Currency Interest Rate Swap": "IrsFloatingVsFixed",
                    }
                for productType in allProducts:
                    for side in ['Originator', 'Recipient']:
                        doc = self.doDirect(productType, side, set_piti, backload)
                        self.assertEqual(doc.newTrade['{http://www.fpml.org/FpML-5/reporting}trade'].swap.xpath("fpml:productType[@productTypeScheme = 'http://www.hkicl.com.hk/scheme/hktr/product-sub-type']", namespaces = fpml_ns), [productSubTypeMap[productType],])


    def testAmend(self):
        for productType in allProducts:
            for side in ['Originator', 'Recipient']:
                for setUsi in [True, False]:
                    doc = self.doAmend(productType, side, setUsi)

    def testFullTerm(self):
        for productType in allProducts:
            for side in ['Originator', 'Recipient']:
                doc = self.doFullTermination(productType, side)

    def getDirectTrade(self, productType, set_piti=False, backload=False, side='Originator'):
        entity = createTrade(productType)
        if set_piti:
            entity['Private Internal Trade ID'] = get_guid()
        if backload:
            entity['Backload Indicator'] = True
        entity['Have Break'] = True
        entity['USI'] = get_guid()
        entity['HK Within Jurisdiction'] = True
        entity['HK Report CONF'] = 'Yes if HKMA'
        entity['HK Report PTC'] = 'Yes if HKMA'
        entity['HK Intermediary Via'] = 'Direct'
        entity['HK UTI Namespace'] = '0000452A'

        entity.save()
        other_entity = entity.createNewMinorVersion(pyscal.static_data.traderB.userName, 'Recipient')
        if set_piti:
            other_entity['Private Internal Trade ID'] = get_guid()
        other_entity['Process State'] = 'Done'
        other_entity['Private Booking State'] = 'Released'
        other_entity['HK Within Jurisdiction'] = True
        other_entity['HK Report CONF'] = 'Yes if HKMA'
        other_entity['HK Report PTC'] = 'Yes if HKMA'
        other_entity['HK Intermediary Via'] = 'Direct'
        other_entity['HK UTI Namespace'] = '0000452A'
        entity = other_entity.createNewMinorVersion(pyscal.static_data.traderA.userName, 'Originator')
        entity['Process State'] = 'Done'
        entity['Private Booking State'] = 'Released'
        if not entity.isValid():
            print entity.validate()
        assert entity.isValid()
        return entity if side == 'Originator' else other_entity

    def getFullyTerminatedTrade(self, productType):
        entity = self.getDirectTrade(productType)
        genDirectReport = True
        if genDirectReport:
            requests = GetReportRequests(entity, 'Originator', action='Feed')
            reports = [GenerateReport(request, entity) for request in requests]
            self.assertEqual(len(reports), 1)
            doc = objectify.fromstring(reports[0])
        entity = amend(entity, amendment_reason='Full Termination')
        entity['HK Report PTC'] = 'Yes if HKMA'
        return entity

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
        entity['HK Report PTC'] = 'Yes if HKMA'
        return entity

    def doFullTermination(self, productType, side):
        amended = self.getFullyTerminatedTrade(productType)
        amended['USI'] = None
        amended['USI Namespace'] = None
        requests = GetReportRequests(amended, side, action='Feed')
        reports = [GenerateReport(request, amended) for request in requests]
        self.assertEqual(len(reports), 1)

        doc = objectify.fromstring(reports[0])
        return doc

    def doAmend(self, productType, side, setUsi):
        amended = self.getAmendedTrade(productType, setUsi)
        requests = GetReportRequests(amended, side, action='Feed')
        reports = [GenerateReport(request, amended) for request in requests]
        self.assertEqual(len(reports), 1)
        doc = objectify.fromstring(reports[0])
        partyTradeIdentifier = doc['{http://www.fpml.org/FpML-5/reporting}amendment'].trade.tradeHeader.partyTradeIdentifier
        formatted_uti = ["{}|{}".format(amended['USI Namespace'], amended['USI']),] if setUsi else []
        self.assertEqual(partyTradeIdentifier.xpath("fpml:tradeId[@tradeIdScheme = 'http://www.fpml.org/coding-scheme/external/unique-transaction-identifier']/text()", namespaces = fpml_ns), [])
        self.assertEqual(partyTradeIdentifier.xpath("fpml:tradeId[@tradeIdScheme = 'http://www.hkicl.com.hk/scheme/new-unique-transaction-identifier']/text()", namespaces = fpml_ns), formatted_uti)
        self.assertEqual(partyTradeIdentifier.xpath("fpml:tradeId[@tradeIdScheme = 'http://www.hkicl.com.hk/scheme/hktr/agent-trade-ref']/text()", namespaces = fpml_ns), ['{}{}'.format(amended.applicationId, 'A' if side == 'Originator' else 'B'),])
        return doc

    def doDirect(self, productType, side, set_piti, backload):
        entity = self.getDirectTrade(productType, set_piti, backload, side)
        requests = GetReportRequests(entity, side, action='Feed')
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
        self.assertEqual(doc['{http://www.fpml.org/FpML-5/reporting}correlationId'], eventCorrelationId)

        party = doc['{http://www.fpml.org/FpML-5/reporting}party']
        expectedParties = [
            ['MarkitSERV', "http://www.hkicl.com.hk/scheme/hktr/tr-entity-id", "MARKITSE162T"],
            ['CP', 'http://www.hkicl.com.hk/scheme/hktr/cp-id', 'MarkitSERV'],
            ['partyA', "http://www.hkicl.com.hk/scheme/hktr/tr-entity-id", "DUMMYBANK114"],
            ['partyB', "http://www.fpml.org/coding-scheme/external/iso17442", "HKMAHKTR001T"],
            ]
        self.assertEqual([[party.get('id'), party.partyId.get('partyIdScheme'), party.partyId] for party in party], expectedParties)

        partyTradeIdentifier = doc.newTrade['{http://www.fpml.org/FpML-5/reporting}trade'].tradeHeader.partyTradeIdentifier
        reportingPartyLetter = {'Originator': 'A', 'Recipient': 'B'}[side]
        reportingPartyRef = 'party{}'.format(reportingPartyLetter)
        self.assertEqual([elem.partyReference.get('href') for elem in partyTradeIdentifier], [reportingPartyRef,])
        formatted_uti = "{}|{}".format(entity['USI Namespace'], entity['USI'])
        self.assertEqual(partyTradeIdentifier.xpath("fpml:tradeId[@tradeIdScheme = 'http://www.fpml.org/coding-scheme/external/unique-transaction-identifier']/text()", namespaces = fpml_ns), [formatted_uti,])
        self.assertEqual(partyTradeIdentifier.xpath("fpml:tradeId[@tradeIdScheme = 'http://www.hkicl.com.hk/scheme/hktr/agent-trade-ref']/text()", namespaces = fpml_ns), [str(entity.applicationId)+reportingPartyLetter,])
        user_trade_ref = entity['Private Internal Trade ID'] or str(entity.applicationId)
        self.assertEqual(partyTradeIdentifier.xpath("fpml:tradeId[@tradeIdScheme = 'http://www.hkicl.com.hk/scheme/hktr/user-trade-ref']/text()", namespaces = fpml_ns), [user_trade_ref,])
        self.assertEqual(partyTradeIdentifier.xpath("fpml:tradeId[@tradeIdScheme = 'http://www.hkicl.com.hk/scheme/confirmation-platform/trade-ref']/text()", namespaces = fpml_ns), [str(entity.applicationId),])

        partyTradeInformation = doc.newTrade['{http://www.fpml.org/FpML-5/reporting}trade'].tradeHeader.partyTradeInformation
        parties = ['partyA', 'partyB']
        if side == 'Recipient':
            parties.reverse()
        self.assertEqual([pti.partyReference.get('href') for pti in partyTradeInformation], parties)
        self.assertEqual(pti[0]['{http://www.hkicl.com.hk/tr}industrialSector'], 'Corporate')
        self.assertEqual(pti[1]['{http://www.hkicl.com.hk/tr}industrialSector'], 'Corporate')
        self.assertEqual([pti['{http://www.hkicl.com.hk/tr}industrialSector'].get('industrialSectorScheme') for pti in partyTradeInformation], ['http://www.hkicl.com.hk/scheme/hktr/industrial-sector']*2)

        partyEventInformation = doc.newTrade.partyEventInformation
        self.assertEqual([e['{http://www.fpml.org/FpML-5/reporting}partyReference'].get('href') for e in partyEventInformation], [reportingPartyRef,])
        self.assertEqual(partyEventInformation[0].eventId, eventCorrelationId)
        self.assertEqual(partyEventInformation[0].eventId.get('eventIdScheme'), 'http://www.hkicl.com.hk/scheme/hktr/agent-event-ref')

        self.assertEqual(doc.newTrade['{http://www.fpml.org/FpML-5/reporting}trade'].swap.assetClass, "InterestRate")
        self.assertEqual(doc.newTrade['{http://www.fpml.org/FpML-5/reporting}trade'].swap.xpath("fpml:productType[@productTypeScheme = 'http://www.fpml.org/coding-scheme/product-type-simple']", namespaces = fpml_ns), ["InterestRateSwap",])

        self.assert_(reports[0].find('earlyTerminationProvision') == -1)

        return doc

if __name__ == "__main__":
    PyscalTestProgram()
