from pyscal.test.reporting.rates import *
from hkmad import createTrade
from reporting import gtr
import _pyscal
from test_common import disabled
from pyscal.test import PyscalTestProgram, PyscalTestCase

from lxml import objectify, etree
import datetime

magic_seeding_usi_namespace = "1010000236"
magic_seeding_date = datetime.date(2012, 10, 11)

fpml_ns = {'fpml': 'http://www.fpml.org/FpML-5/reporting', 'tr': "http://www.hkicl.com.hk/tr"}

def GetBestIssuerLEI(user, parms):
    if parms[1] == 'ONBBKLEA1':
        return 'HKMA;DUMMYBANK114'
    elif parms[1] == 'LCH':
        return 'HKMA;LCHLGB22FCM'
    else:
        return 'GLOBAL LEI;RLEI377'

fw.serverFunctionCache[('GetBestIssuerLEI', '*', '*', '*')] = GetBestIssuerLEI
fw.serverFunctionCache[('GetReportingLevelForLE','*','*','*')] = 'DCO;false;;;'
fw.serverFunctionCache[('GetPreviousReportInfo', '*', '*', '*', '*', '*', '*', '*')] = GetPreviousReportInfo
fw.serverFunctionCache[('GetDFErrorCorrectionInfo', '*')] = '1;2;3;4;5;6;7;8;9;0'
fw.serverFunctionCache[('GetIntentToClear', '*', '*', '*', '*')] = 'true'

# Non-seeded beta/gamma trades are reported on behalf of the clearing house. The
# code will call GetReportingPreferenceForLE to get the prefs for the clearing house.
# This hack ensures that that call returns values that will cause reports to be
# generated
betaGammaHack_k = ('GetReportingPreferenceForLE', '*', '*', '*', '*', '*')
betaGammaHack_v = "CONF;Yes if DF;DTCC SDR via DTCC GTR;false;false;false;false;false;false;false;false;{}"
def GetReportingPreferenceForLE(x, y):
    regime = y[3]
    if regime == 'DF':
        return "CONF;Yes if DF;DTCC SDR via DTCC GTR;false;false;false;false;false;false;false;false;{}"
    else:
        return "CCP Leg;Yes if HKMA;DTCC SDR via DTCC GTR;false;false;false;false;false;false;false;false;{}"
betaGammaHack = lambda: OverrideCache(fw.serverFunctionCache, {betaGammaHack_k: GetReportingPreferenceForLE})

def get_guid():
    guid = _pyscal._sw_comn_Guid("A"*32)
    guid.generate()
    return str(guid)

SetLEI = lambda val: OverrideCache(fw.serverFunctionCache, {('GetLEI', '*', '*'): val})

MOCK_USI_CLEARED_A = get_guid()
MOCK_USI_CLEARED_B = get_guid()
MOCK_UTI_CLEARED_A = get_guid()
MOCK_UTI_CLEARED_B = get_guid()
def ClearDirectDeal(entity, hkma=False,private_booking_state='Released'):
    global MOCK_USI_CLEARED_A, MOCK_USI_CLEARED_B, MOCK_UTI_CLEARED_A, MOCK_UTI_CLEARED_B
    MOCK_USI_CLEARED_A = get_guid()
    MOCK_USI_CLEARED_B = get_guid()
    MOCK_UTI_CLEARED_A = get_guid()
    MOCK_UTI_CLEARED_B = get_guid()
    entity['Cleared Trade USI'] = MOCK_USI_CLEARED_A
    entity['Cleared Trade USI Namespace'] = magic_seeding_usi_namespace
    entity['Cleared Trade UTI'] = MOCK_UTI_CLEARED_A
    entity['Cleared Trade UTI Namespace'] = 'CLEARED_UTI_NS'
    entity = entity.createNewMajorVersion()
    entity['Contract State'] = 'Clearing'
    entity['Clearing Side A'] = '3'*32
    entity['Clearing Side B'] = '4'*32
    entity['Party C'] = pyscal.static_data.lch_le1.bic
    entity['Cleared Trade USI'] = MOCK_USI_CLEARED_A
    entity['Cleared Trade USI Namespace'] = magic_seeding_usi_namespace
    entity['DF Within Jurisdiction'] = True
    entity['Price Forming Event'] = True
    entity['Contract State'] = 'Clearing'

    if hkma:
        entity['HK Within Jurisdiction'] = True
        entity['HK Report CONF'] = 'Yes if HKMA'
        entity['HK Report PTC'] = 'Yes if HKMA'
        entity['HK Intermediary Via'] = 'Direct'
        entity['HK UTI Namespace'] = '0000452A'
        entity['Cleared Trade UTI'] = MOCK_UTI_CLEARED_A
        entity['Cleared Trade UTI Namespace'] = 'CLEARED_UTI_NS'
    entity['Contract State'] = 'Clearing'

    entity = entity.createNewMinorVersion(pyscal.static_data.traderB.userName, 'Recipient')
    entity['Cleared Trade USI'] = MOCK_USI_CLEARED_B
    entity['Cleared Trade USI Namespace'] = magic_seeding_usi_namespace
    entity['Cleared Trade UTI'] = MOCK_UTI_CLEARED_B
    entity['Cleared Trade UTI Namespace'] = 'CLEARED_UTI_NS'
    entity['Private Booking State'] = 'Released'

    entity = entity.createNewMinorVersion(pyscal.static_data.traderA.userName, 'Originator')
    entity['Private Booking State'] = 'Released'

    # Clearing apparently creates a whole bunch of minor versions. I don't care about
    # the details, only that
    #   entity->FindPreviousVersionForSameSide(PDF::Entity::FPV_InSameMajorOnly)
    # returns true
    entity = entity.createNewMinorVersion(pyscal.static_data.traderB.userName, 'Recipient')
    entity['Private Booking State'] = private_booking_state
    entity = entity.createNewMinorVersion(pyscal.static_data.traderA.userName, 'Originator')
    entity['Private Booking State'] = private_booking_state
    assert entity.isValid()
    return entity

def DeclearDeal(entity):
    # Declearing the deal is in fact a no-op as far as the entity is concerned. The
    # only thing that changes is some flag in the database so that when you call the
    # the server function 'IsDecleared' it returns true. See isDecleared below
    assert entity.isValid()
    return entity

# The only thing that changes when a deal is decleared is that calling the server
# function 'IsDecleared' returns true
isDecleared = lambda: OverrideCache(fw.serverFunctionCache, {('IsDecleared', '*', '*'): 'T'})

def CancelTrade(entity, reason):
    entity = entity.createNewMajorVersion()
    entity['Contract State'] = 'Cancelled'
    entity['Cancellation Reason'] = reason
    entity['Price Forming Event'] = True
    entity = entity.createNewMinorVersion(pyscal.static_data.traderB.userName, 'Recipient')
    entity['Private Booking State'] = 'Released'
    entity['Process State'] = 'Done'
    entity = entity.createNewMinorVersion(pyscal.static_data.traderA.userName, 'Originator')
    entity['Private Booking State'] = 'Released'
    entity['Process State'] = 'Done'
    assert entity.isValid()
    return entity

report_counter = 0

class TestPrincipalModel(PyscalTestCase):

    def getEntity(self):
        entity = createIRS()
        entity['Client Clearing Deal'] = True
        entity['Clearing House'] = '0138CHLEA1' # PrincipalModel CH
        self.assertEqual(entity['We-CB UTI Namespace'], None)
        self.assertEqual(entity['We-CB UTI'], None)
        return entity

    def test_Set_UTIs_Generated_NoDDRL(self):

        entity = self.getEntity()
        entity.setXMLExpressionEnvironment("<SCML/>")
        with SetLEI(";"):
            entity.OnAcceptClear()
        self.assertEqual(entity['We-CB UTI Namespace'], '0000452A')
        self.assertEqual(entity['We-CB UTI'], 'MARKITWIRE123450000000A')
        self.assertEqual(entity['Cleared Trade UTI Namespace'], '0000452A')
        self.assertEqual(entity['Cleared Trade UTI'], 'MARKITWIRE123450000000C')
        self.assertEqual(entity['We-CB UTI Input By'], 'MarkitWire')
        self.assertEqual(entity['Cleared Trade UTI Input By'], 'MarkitWire')

        entity['We-CB UTI'] = 'UserProvidedWeCBUTI'
        self.assertEqual(entity['We-CB UTI'], 'UserProvidedWeCBUTI')
        self.assertEqual(entity['We-CB UTI Input By'], 'User')
        entity['Cleared Trade UTI'] = 'UserProvidedClearedTradeUTI'
        self.assertEqual(entity['Cleared Trade UTI'], 'UserProvidedClearedTradeUTI')
        self.assertEqual(entity['Cleared Trade UTI Input By'], 'User')

        entity = entity.createNewMinorVersion(pyscal.static_data.traderB.userName, 'Recipient')
        entity.setXMLExpressionEnvironment("<SCML/>")
        with SetLEI(";"):
            entity.OnAcceptClear()
        self.assertEqual(entity['We-CB UTI Namespace'], '0000452A')
        self.assertEqual(entity['We-CB UTI'], 'MARKITWIRE123450000000B')
        self.assertEqual(entity['Cleared Trade UTI Namespace'], '0000452A')
        self.assertEqual(entity['Cleared Trade UTI'], 'MARKITWIRE123450000000D')
        self.assertEqual(entity['We-CB UTI Input By'], 'MarkitWire')
        self.assertEqual(entity['Cleared Trade UTI Input By'], 'MarkitWire')

    def test_Set_UTIs_Generated_WithDDRL(self):

        entity = self.getEntity()
        entity.setXMLExpressionEnvironment("<SCML/>")
        with SetLEI("DDRL;_DDRL_VALUE"):
            entity.OnAcceptClear()
        self.assertEqual(entity['We-CB UTI Namespace'], '0000452A')
        self.assertEqual(entity['We-CB UTI'], 'MARKITWIRE12345_DDRL_VALUE')
        self.assertEqual(entity['Cleared Trade UTI Namespace'], '0000452A')
        self.assertEqual(entity['Cleared Trade UTI'], 'MARKITWIRE12345_DDRL_VALUE')
        self.assertEqual(entity['We-CB UTI Input By'], 'MarkitWire')
        self.assertEqual(entity['Cleared Trade UTI Input By'], 'MarkitWire')

        entity = entity.createNewMinorVersion(pyscal.static_data.traderB.userName, 'Recipient')
        entity.setXMLExpressionEnvironment("<SCML/>")
        with SetLEI("DDRL;_DDRL_VALUE_2"):
            entity.OnAcceptClear()
        self.assertEqual(entity['We-CB UTI Namespace'], '0000452A')
        self.assertEqual(entity['We-CB UTI'], 'MARKITWIRE12345_DDRL_VALUE_2')
        self.assertEqual(entity['Cleared Trade UTI Namespace'], '0000452A')
        self.assertEqual(entity['Cleared Trade UTI'], 'MARKITWIRE12345_DDRL_VALUE_2')
        self.assertEqual(entity['We-CB UTI Input By'], 'MarkitWire')
        self.assertEqual(entity['Cleared Trade UTI Input By'], 'MarkitWire')

    def test_Set_UTIs_FromSCML(self):

        entity = self.getEntity()
        scml = """\
<SCML>
    <Accept>
        <RegulatoryReportingUpdate>
            <ClearingServicePartyUpdate>
                <LegalEntityID>OTHER_LE</LegalEntityID>
                <ClearedTradeID>
                    <Issuer issuerIdScheme="http://www.fpml.org/coding-scheme/external/cftc/issuer-identifier">00000345</Issuer>
                    <TradeID tradeIdScheme="http://www.fpml.org/coding-scheme/external/unique-transaction-identifier">NOT_THIS_ONE_EITHER</TradeID>
                    <IDType>CBClientUTI</IDType>
                </ClearedTradeID>
            </ClearingServicePartyUpdate>
            <ClearingServicePartyUpdate>
                <LegalEntityID>ONBBKLEA1</LegalEntityID>
                <ClearedTradeUTI>
                    <Issuer issuerIdScheme="http://www.fpml.org/coding-scheme/external/cftc/issuer-identifier">ClearedTradeUTI_A_Namespace</Issuer>
                    <TradeID tradeIdScheme="http://www.fpml.org/coding-scheme/external/unique-transaction-identifier">ClearedTradeUTI_A</TradeID>
                </ClearedTradeUTI>
                <ClearedTradeID>
                    <Issuer issuerIdScheme="http://www.fpml.org/coding-scheme/external/cftc/issuer-identifier">WeCBUTI_A_Namespace</Issuer>
                    <TradeID tradeIdScheme="http://www.fpml.org/coding-scheme/external/unique-transaction-identifier">WeCBUTI_A</TradeID>
                    <IDType>CBClientUTI</IDType>
                </ClearedTradeID>
            </ClearingServicePartyUpdate>
            <ClearingServicePartyUpdate>
                <LegalEntityID>ONBBKLEB1</LegalEntityID>
                <ClearedTradeUTI>
                    <Issuer issuerIdScheme="http://www.fpml.org/coding-scheme/external/cftc/issuer-identifier">ClearedTradeUTI_B_Namespace</Issuer>
                    <TradeID tradeIdScheme="http://www.fpml.org/coding-scheme/external/unique-transaction-identifier">ClearedTradeUTI_B</TradeID>
                </ClearedTradeUTI>
                <ClearedTradeID>
                    <Issuer issuerIdScheme="http://www.fpml.org/coding-scheme/external/cftc/issuer-identifier">WeCBUTI_B_Namespace</Issuer>
                    <TradeID tradeIdScheme="http://www.fpml.org/coding-scheme/external/unique-transaction-identifier">WeCBUTI_B</TradeID>
                    <IDType>CBClientUTI</IDType>
                </ClearedTradeID>
            </ClearingServicePartyUpdate>
        </RegulatoryReportingUpdate>
    </Accept>
</SCML>
                """

        entity.setXMLExpressionEnvironment(scml)
        with SetLEI("DDRL;_DDRL_VALUE"):
            entity.OnAcceptClear()
        self.assertEqual(entity['We-CB UTI Namespace'], 'WeCBUTI_A_Namespace')
        self.assertEqual(entity['We-CB UTI'], 'WeCBUTI_A')
        self.assertEqual(entity['Cleared Trade UTI Namespace'], 'ClearedTradeUTI_A_Namespace')
        self.assertEqual(entity['Cleared Trade UTI'], 'ClearedTradeUTI_A')
        self.assertEqual(entity['We-CB UTI Input By'], 'CCP')
        self.assertEqual(entity['Cleared Trade UTI Input By'], 'CCP')

        entity = entity.createNewMinorVersion(pyscal.static_data.traderB.userName, 'Recipient')
        entity.setXMLExpressionEnvironment(scml)
        with SetLEI("DDRL;_DDRL_VALUE_2"):
            entity.OnAcceptClear()
        self.assertEqual(entity['We-CB UTI Namespace'], 'WeCBUTI_B_Namespace')
        self.assertEqual(entity['We-CB UTI'], 'WeCBUTI_B')
        self.assertEqual(entity['Cleared Trade UTI Namespace'], 'ClearedTradeUTI_B_Namespace')
        self.assertEqual(entity['Cleared Trade UTI'], 'ClearedTradeUTI_B')
        self.assertEqual(entity['We-CB UTI Input By'], 'CCP')
        self.assertEqual(entity['Cleared Trade UTI Input By'], 'CCP')

    def test_Set_UTIs_FromSCML_UTI_Only(self):

        entity = self.getEntity()
        scml = """\
<SCML>
    <Accept>
        <RegulatoryReportingUpdate>
            <ClearingServicePartyUpdate>
                <LegalEntityID>ONBBKLEA1</LegalEntityID>
                <ClearedTradeUTI>
                    <Issuer issuerIdScheme="http://www.fpml.org/coding-scheme/external/cftc/issuer-identifier">ClearedTradeUTI_A_Namespace</Issuer>
                    <TradeID tradeIdScheme="http://www.fpml.org/coding-scheme/external/unique-transaction-identifier">ClearedTradeUTI_A</TradeID>
                </ClearedTradeUTI>
            </ClearingServicePartyUpdate>
        </RegulatoryReportingUpdate>
    </Accept>
</SCML>
                """

        entity.setXMLExpressionEnvironment(scml)
        with SetLEI(""):
            entity.OnAcceptClear()
        self.assertEqual(entity['We-CB UTI Namespace'], '0000452A')
        self.assertEqual(entity['We-CB UTI'], 'MARKITWIRE123450000000A')
        self.assertEqual(entity['Cleared Trade UTI Namespace'], 'ClearedTradeUTI_A_Namespace')
        self.assertEqual(entity['Cleared Trade UTI'], 'ClearedTradeUTI_A')
        self.assertEqual(entity['We-CB UTI Input By'], 'MarkitWire')
        self.assertEqual(entity['Cleared Trade UTI Input By'], 'CCP')

    def test_Set_UTIs_FromSCML_WebCBUTI_Only(self):

        entity = self.getEntity()
        scml = """\
<SCML>
    <Accept>
        <RegulatoryReportingUpdate>
            <ClearingServicePartyUpdate>
                <LegalEntityID>ONBBKLEA1</LegalEntityID>
                <ClearedTradeID>
                    <Issuer issuerIdScheme="http://www.fpml.org/coding-scheme/external/cftc/issuer-identifier">WeCBUTI_A_Namespace</Issuer>
                    <TradeID tradeIdScheme="http://www.fpml.org/coding-scheme/external/unique-transaction-identifier">WeCBUTI_A</TradeID>
                    <IDType>CBClientUTI</IDType>
                </ClearedTradeID>
            </ClearingServicePartyUpdate>
        </RegulatoryReportingUpdate>
    </Accept>
</SCML>
                """

        entity.setXMLExpressionEnvironment(scml)
        with SetLEI(""):
            entity.OnAcceptClear()
        self.assertEqual(entity['We-CB UTI Namespace'], 'WeCBUTI_A_Namespace')
        self.assertEqual(entity['We-CB UTI'], 'WeCBUTI_A')
        self.assertEqual(entity['Cleared Trade UTI Namespace'], '0000452A')
        self.assertEqual(entity['Cleared Trade UTI'], 'MARKITWIRE123450000000C')
        self.assertEqual(entity['We-CB UTI Input By'], 'CCP')
        self.assertEqual(entity['Cleared Trade UTI Input By'], 'MarkitWire')

class TestClearing(PyscalTestCase):

    def setUp(self):
        self.gtr = gtr.GTR()
        previous_reports = []
        global report_counter
        report_counter = 0

    def testHkmaDirectClearing_seed(self):
        self.do_hkma('Initial Seed')

    def testHkmaDirectClearing_feed(self):
        self.do_hkma('Feed')

    def testHkmaDirectClearing_feed_no_beta_gamma(self):
        self.do_hkma('Feed', 'no')

    def do_hkma(self, action_, generate_beta_gamma_='true'):

        tradeIdSchemes = (
            'http://www.hkicl.com.hk/scheme/hktr/user-trade-ref',
            'http://www.fpml.org/coding-scheme/external/unique-transaction-identifier',
            'http://www.hkicl.com.hk/scheme/hktr/agent-trade-ref',
            'http://www.hkicl.com.hk/scheme/confirmation-platform/trade-ref',
            )

        def write_report(report):
            global report_counter
            report_counter = report_counter + 1
            #open("{}-report.xml".format(report_counter), "w").write(report)

        def summariseReports(requests):
            """Generate the reports, then return a list of interesting fields for the tests"""
            reports = []
            reports_summary = []
            for request in requests:
                report = GenerateReport(request, entity)
                write_report(report)
                report = objectify.fromstring(report)
                reports.append(report)
                events = report.xpath("fpml:termination | fpml:trade | fpml:amendment | tr:newTrade | tr:backloading", namespaces = fpml_ns)
                def terse_event(event):
                    event = event.tag
                    for key, tag in (
                        ('{http://www.hkicl.com.hk/tr}', 'tr:'),
                        ('{http://www.fpml.org/FpML-5/reporting}', 'fpml:'),
                        ):
                        event = event.replace(key, tag)
                    return event
                obos = report.xpath("fpml:onBehalfOf/fpml:partyReference/@href", namespaces = fpml_ns)
                def getTradeIdentifier(tradeIdScheme):
                    return report.xpath("//fpml:partyTradeIdentifier/fpml:tradeId[@tradeIdScheme='{}']".format(tradeIdScheme), namespaces = fpml_ns)
                tradeIdentifiers = [getTradeIdentifier(tradeIdScheme) for tradeIdScheme in tradeIdSchemes]
                clearing = report.xpath("//tr:clearing", namespaces = fpml_ns)
                cleared = report.xpath("//tr:cleared", namespaces = fpml_ns)
                self.assertEqual(request['regime'], 'HKMA')
                reports_summary.append((
                    request['reportType'],
                    request['transactionMode'],
                    request['transactionType'],
                    request['tradeFacet'],
                    [obo for obo in obos],
                    [clearing.text for clearing in clearing],
                    [cleared.text for cleared in cleared],
                    [terse_event(event) for event in events],
                    [getTradeIdentifier(tradeIdScheme) for tradeIdScheme in tradeIdSchemes],
                    ))
            return reports, reports_summary

        entity = createIRS()
        if action_ == 'Initial Seed':
            entity['Trade Date'] = '2013-12-05'
        entity.applicationId = int(str(hash(get_guid()))[-6:])
        entity['DF Report CONF'] = 'Yes if RCP'
        entity['DF Report LIFECYCLE'] = 'Yes if RCP'
        entity['DF Reporting Side'] = entity['Originator']
        entity['DF Within Jurisdiction'] = True
        entity['DF Regulatory Reportable'] = True

        entity['HK Within Jurisdiction'] = True
        entity['HK Report CONF'] = 'Yes if HKMA'
        entity['HK Report PTC'] = 'Yes if HKMA'
        entity['HK Intermediary Via'] = 'Direct'
        entity['HK UTI Namespace'] = '0000452A'
        entity['USI'] = get_guid()

        entity = CompleteDirectDeal(entity)
        requests = GetHKReportRequests(entity, 'Originator', caller='ChatAffirm', action=action_)
        reports, reports_summary = summariseReports(requests)
        expected_usi = '{}|{}'.format(entity['USI Namespace'], entity['USI'])
        aid = entity.applicationId
        if action_ == 'Feed':
            self.assertEqual(reports_summary, [
                ('STATE:CONF', 'New', 'Trade', '', ['partyA'], ['true'], ['false'], ['tr:newTrade'], [[aid], [expected_usi], [str(aid)+'A'], [aid]]),
                ('STATE:CONF', 'New', 'Trade', '', ['partyB'], ['true'], ['false'], ['tr:newTrade'], [[aid], [expected_usi], [str(aid)+'B'], [aid]]),
                ])
        else:
            self.assertEqual(reports_summary, [
                ('STATE:CONF', 'New', 'Backload', '', ['partyA'], ['true'], ['false'], ['tr:backloading'], [[aid], [expected_usi], [str(aid)+'A'], [aid]]),
            ])

        entity['Private Booking State'] = 'Released'
        if generate_beta_gamma_ == 'true':
            # gamma will be generated for side B iff the 'HK Report CCP' attribute for its side is set to 'Yes if HKMA'
            entity = entity.createNewMinorVersion(pyscal.static_data.traderB.userName, 'Recipient')
            entity['HK Report CCP'] = 'Yes if HKMA'
            # beta will be generated for side A iff the 'HK Report CCP' attribute for its side is set to 'Yes if HKMA'
            entity = entity.createNewMinorVersion(pyscal.static_data.traderA.userName, 'Originator')
            entity['HK Report CCP'] = 'Yes if HKMA'
        entity = ClearDirectDeal(entity, hkma=True)
        with betaGammaHack():
            entity['Process State'] = 'Done'
            entity['Private Booking State'] = 'Done'
            entity['Cleared Trade USI Namespace'] = magic_seeding_usi_namespace
            side = 'Originator' if action_ == 'Initial Seed' else 'Clearing Side A'
            requests = GetHKReportRequests(entity, side, caller='ClearingAccept', action=action_)
            reports, reports_summary = summariseReports(requests)
            usi_a = '1010000236|{}'.format(MOCK_USI_CLEARED_A)
            usi_b = '1010000236|{}'.format(MOCK_USI_CLEARED_B)
            if action_ == 'Feed':
                if generate_beta_gamma_ == 'true':
                    self.assertEqual(reports_summary, [
                    ('STATE:CONF', 'New', 'Exit', '', ['partyA'], [], [], ['fpml:termination'], [[], [], [], []]),
                    ('STATE:CONF', 'New', 'Exit', '', ['partyB'], [], [], ['fpml:termination'], [[], [], [], []]),
                    ('STATE:CONF', 'New', 'Trade', 'Beta', ['partyA'], ['true'], ['true'], ['tr:newTrade'], [[aid], [usi_a], [str(aid)+'A'], [aid]]),
                    ('STATE:CONF', 'New', 'Trade', 'Gamma', ['partyB'], ['true'], ['true'], ['tr:newTrade'], [[aid], [usi_b], [str(aid)+'B'], [aid]]),
                    ])
                else:
                    self.assertEqual(reports_summary, [
                    ('STATE:CONF', 'New', 'Exit', '', ['partyA'], [], [], ['fpml:termination'], [[], [], [], []]),
                    ('STATE:CONF', 'New', 'Exit', '', ['partyB'], [], [], ['fpml:termination'], [[], [], [], []]),
                    ])
            else:
                # We suppress the alpha altogether (currently)
                # Not sure where the gamma is...
                self.assertEqual(reports_summary, [
                ('STATE:CONF', 'New', 'Backload', 'Beta', ['partyA'], ['true'], ['true'], ['tr:backloading'], [[aid], [usi_a], [str(aid)+'A'], [aid]]),
                ])

        entity['Process State'] = 'Done'
        entity['Private Booking State'] = 'Released'

        # Declear
        if action_ == 'Feed':
            entity = DeclearDeal(entity)
            with isDecleared():
                with betaGammaHack():
                    requests = GetHKReportRequests(entity, 'Clearing Side A', caller='ClearingAccept', action=action_)
                    reports, reports_summary = summariseReports(requests)
                    if action_ == 'Feed':
                        expected_usi = '{}|{}'.format(entity['USI Namespace'], entity['USI'])
                        if generate_beta_gamma_ == 'true':
                            self.assertEqual(reports_summary, [
                                ('STATE:CONF', 'New', 'Exit', 'Beta', ['partyA'], [], [], ['fpml:termination'], [[], [], [], []]),
                                ('STATE:CONF', 'New', 'Exit', 'Gamma', ['partyB'], [], [], ['fpml:termination'], [[], [], [], []]),
                                ('STATE:CONF', 'New', 'Trade', '', ['partyA'], ['true'], ['false'], ['tr:newTrade'], [[aid], [expected_usi], [str(aid)+'A'], [aid]]),
                                ('STATE:CONF', 'New', 'Trade', '', ['partyB'], ['true'], ['false'], ['tr:newTrade'], [[aid], [expected_usi], [str(aid)+'B'], [aid]]),
                            ])
                        else:
                            self.assertEqual(reports_summary, [
                                ('STATE:CONF', 'New', 'Trade', '', ['partyA'], ['true'], ['false'], ['tr:newTrade'], [[aid], [expected_usi], [str(aid)+'A'], [aid]]),
                                ('STATE:CONF', 'New', 'Trade', '', ['partyB'], ['true'], ['false'], ['tr:newTrade'], [[aid], [expected_usi], [str(aid)+'B'], [aid]]),
                            ])

    def testClearDeclearCancel(self):
        entity = createIRS()
        entity['DF Report CONF'] = 'Yes if RCP'
        entity['DF Report LIFECYCLE'] = 'Yes if RCP'
        entity['DF Reporting Side'] = entity['Originator']
        entity['DF Within Jurisdiction'] = True
        entity['DF Regulatory Reportable'] = True

        # Start with normal direct deal
        #
        entity = CompleteDirectDeal(entity)
        requests = GetDFReportRequests(entity, 'Originator', action='Feed')
        [self.gtr.submit(GenerateReport(request, entity)) for request in requests]
        self.assertEqual([position_summary(position) for position in self.gtr.position()], [

            # Open position reported to CFTC
            ('DUMMYBANK114', 'MOCK_USI_VALUE', 'CFTC'),
        ])

        # Clear the deal
        #
        entity = ClearDirectDeal(entity)
        with betaGammaHack():
            requests = GetDFReportRequests(entity, 'Originator', caller='ClearingAccept', action='Feed')
        [self.gtr.submit(GenerateReport(request, entity)) for request in requests]
        self.assertEqual({position_summary(position) for position in self.gtr.position()},

            # Open positions are now Beta/Gama
            {('LCHLGB22FCM', MOCK_USI_CLEARED_A, 'CFTC'),
             ('LCHLGB22FCM', MOCK_USI_CLEARED_B, 'CFTC'),
        })

        # Declear
        #
        entity = DeclearDeal(entity)
        with isDecleared():
            with betaGammaHack():
                requests = GetDFReportRequests(entity, 'Originator', caller='Declear', action='Feed')
        [self.gtr.submit(GenerateReport(request, entity)) for request in requests]
        self.assertEqual([position_summary(position) for position in self.gtr.position()], [

            # Back to original position - beta/gamma exited
            ('DUMMYBANK114', 'MOCK_USI_VALUE', 'CFTC'),
        ])

        # And finally cancel the trade, after which there are no open positions
        #
        entity = CancelTrade(entity, 'Cancellation')
        entity['DF Report LIFECYCLE'] = 'Yes'
        requests = GetDFReportRequests(entity, 'Originator', caller='AutoAffirm', action='Feed')
        [self.gtr.submit(GenerateReport(request, entity)) for request in requests]
        self.assertEqual([position_summary(position) for position in self.gtr.position()], [

            # No open positions
        ])

    def testClearSeedDeclearCancel(self):
        entity = createIRS()
        entity['Is Historical Rates Trade'] = True # seeded
        entity['Trade Date'] = magic_seeding_date
        entity = CompleteDirectDeal(entity)
        entity = ClearDirectDeal(entity)

        # Now have cleared historic trade, do seeding
        requests = GetDFReportRequests(entity, 'Originator', action='Initial Seed')
        self.assertEqual([summary(request) for request in requests], [
            ['DF', 'STATE', 'New', 'Backload', ''],
            ['DF', 'STATE', 'New', 'Exit', ''],
            ['DF', 'STATE', 'New', 'Backload', 'Beta'],
            ['DF', 'STATE', 'New', 'Backload', 'Gamma'],
        ])
        reports = [GenerateReport(request, entity) for request in requests]

        # Declear
        entity = DeclearDeal(entity)
        entity['DF Within Jurisdiction'] = True
        entity['DF Regulatory Reportable'] = True
        # I am assured that the seeding enrichment process should now set the reporting pref
        entity['DF Report LIFECYCLE'] = 'Yes if RCP'

        with isDecleared():
            requests = GetDFReportRequests(entity, 'Originator', caller='Declear', action='Feed')
            self.assertEqual([summary(request) for request in requests], [
                ['DF', 'STATE', 'New', 'Backload', ''],
                ['DF', 'STATE', 'New', 'Exit', 'Beta'],
                ['DF', 'STATE', 'New', 'Exit', 'Gamma'],
            ])
            reports = [GenerateReport(request, entity) for request in requests]

        # TODO: test reclear, which should generate non-historical CONF reports
        # for beta/gamma

        # And finally cancel the trade
        entity = CancelTrade(entity, 'Cancellation')
        entity['DF Report LIFECYCLE'] = 'Yes'
        entity['Private Booking State'] = 'Done'
        requests = GetDFReportRequests(entity, 'Originator', caller='AutoAffirm', action='Feed')
        self.assertEqual([summary(request) for request in requests], [
            ['DF', 'STATE', 'New', 'Exit', ''],
        ])
        reports = [GenerateReport(request, entity) for request in requests]

class TestBetaGammaExits(PyscalTestCase):

    def getClearedTrade(self, historic=False):
        entity = createIRS()
        entity['Contract State'] = 'Clearing'
        entity['Clearing Side A'] = '3'*32
        entity['Clearing Side B'] = '4'*32
        entity['Party C'] = 'LCH'
        entity['Cleared Trade USI'] = 'mock_cleared_usi'
        entity['Cleared Trade USI Namespace'] = magic_seeding_usi_namespace
        if historic:
            entity['Is Historical Rates Trade'] = True
            entity['Trade Date'] = magic_seeding_date
        entity['DF Within Jurisdiction'] = True
        if not entity.isValid():
            assert False, entity.validate()
        return entity

    def testExitSeededBetaGamma(self):
        entity = self.getClearedTrade(historic=True)

        makeReportableForSide(entity, 'Originator')
        requests = GetDFReportRequests(entity, 'Originator', caller='ClearingAccept', action='Initial Seed')
        self.assertEqual([summary(request) for request in requests], [
            ['DF', 'STATE', 'New', 'Backload', ''],
            ['DF', 'STATE', 'New', 'Exit', ''],
            ['DF', 'STATE', 'New', 'Backload', 'Beta'],
        ])

        entity = createNewEntitySide(entity, str(pyscal.static_data.traderB.userName), 'Recipient')
        entity['Cleared Trade USI'] = 'mock_cleared_usi'
        entity['Cleared Trade USI Namespace'] = magic_seeding_usi_namespace
        entity['Is Historical Rates Trade'] = True
        makeReportableForSide(entity, 'Recipient')
        requests = GetDFReportRequests(entity, 'Recipient', caller='ClearingAccept', action='Initial Seed')
        self.assertEqual([summary(request) for request in requests], [
            ['DF', 'STATE', 'New', 'Backload', ''],
            ['DF', 'STATE', 'New', 'Exit', ''],
            ['DF', 'STATE', 'New', 'Backload', 'Beta'],
            ['DF', 'STATE', 'New', 'Backload', 'Gamma'],
        ])

        self.checkExitReports(requests, entity, isSeeded=True)

    def testExitFeededBetaGamma(self):
        entity = self.getClearedTrade(historic=False)

        makeReportableForSide(entity, 'Originator')
        requests = GetDFReportRequests(entity, 'Originator', caller='ClearingAccept', action='Feed')
        self.assertEqual([summary(request) for request in requests], [
            ['DF', 'PET', 'New', 'Exit', ''],
            ['DF', 'CONF', 'New', 'Exit', ''],
        ])

        entity = createNewEntitySide(entity, str(pyscal.static_data.traderB.userName), 'Recipient')
        entity['Cleared Trade USI'] = 'mock_cleared_usi'
        entity['Cleared Trade USI Namespace'] = magic_seeding_usi_namespace
        entity['Is Historical Rates Trade'] = False
        makeReportableForSide(entity, 'Recipient')

        with betaGammaHack():
            requests = GetDFReportRequests(entity, 'Recipient', caller='ClearingAccept', action='Feed')

        self.assertEqual([summary(request) for request in requests], [
            ['DF', 'PET', 'New', 'Exit', ''],
            ['DF', 'CONF', 'New', 'Exit', ''],
            ['DF', 'CONF', 'New', 'Trade', 'Beta'],
            ['DF', 'CONF', 'New', 'Trade', 'Gamma'],
        ])

        self.checkExitReports(requests, entity, isSeeded=False)

    def checkExitReports(self, requests, entity, isSeeded):

        beta_report, gamma_report = [objectify.fromstring(GenerateReport(request, entity)) for request in requests[2:]]

        # onBehalfOf is the DCO for feeded trades, but the RCP for seeded trades
        if isSeeded:
            beta_obo, gamma_obo = 'partyA', 'partyB'
        else:
            beta_obo, gamma_obo = 'partyB', 'partyA'

        self.assertEqual(beta_report.onBehalfOf.partyReference.get('href'), beta_obo)
        self.assertEqual(gamma_report.onBehalfOf.partyReference.get('href'), gamma_obo)

        # Fabricate an exit request - this is done via some tool/MSO rather than
        # by manipulating the trade in the system. It's just a copy of the original
        # backload request with transaction type set to 'Exit'.
        # There was a bug whereby the onBehalfOf values would get switched here, so
        # we're testing that they don't
        beta_exit_request = requests[2]
        beta_exit_request['transactionType'] = 'Exit'
        beta_exit_report = objectify.fromstring(GenerateReport(beta_exit_request, entity))
        self.assertEqual(beta_exit_report.onBehalfOf.partyReference.get('href'), beta_obo)

        gamma_exit_request = requests[3]
        gamma_exit_request['transactionType'] = 'Exit'
        gamma_exit_report = objectify.fromstring(GenerateReport(gamma_exit_request, entity))
        self.assertEqual(gamma_exit_report.onBehalfOf.partyReference.get('href'), gamma_obo)

if __name__ == "__main__":
    PyscalTestProgram()
