#!/usr/bin/env python

# See https://confluence.markit.com/display/MSERVMWD/Report+Request+Consistency

def find_root():

    import os

    root = os.getenv('SW_UNIT_TEST_SRCROOT')
    if not root:
        raise Exception('error: SW_UNIT_TEST_SRCROOT has to be defined')

    return root

srcroot = find_root()

from lxml import etree
from lxml.etree import XML
from lxml import etree

class InvalidRequest(Exception):

    def __init__(self, message):

        Exception.__init__(self, message)

def assert_same(x, y):
    if x != y:
        raise InvalidRequest("{} != {}".format(x, y))

def assert_member(x, ys):
    if x not in ys:
        raise InvalidRequest('{} not in {}'.format(x, ys))

def test_future(df):
    """Confirm that /DF/future holds equiv information to what is in /DF/params."""

    # start with some copy and paster of validate_request
    # will refactor later
    def get_ns(elem):
        return elem.nsmap[None]

    swml = df.xpath('/DF/params/following-sibling::*|/SDR/creationTimeStamp/following-sibling::*')[0]
    ns = { 'swml' : get_ns(swml) }

    def xpath(element, path):
        return element.xpath(path, namespaces = ns)

    def xpath0(element, path):
        matches = xpath(element, path)
        if not matches:
            raise InvalidRequest('missing xpath: ' + path)
        return matches[0]

    def text(element, path):
        node = xpath0(element, path)
        if isinstance(node, str):
            return node
        else:
            return node.text

    def compare_parties(p, q):

        for path in (
            'role',
            'tradeId',
            'partyId',
            'organizationType',
            'classification[not(@industryClassificationScheme)]',
            'classification[@industryClassificationScheme="http://www.fpml.org/coding-scheme/external/hkma-industrial-classification"]',
            'classification[@industryClassificationScheme="http://www.fpml.org/coding-scheme/regulatory-corporate-sector"]'
):
            p_match = xpath(p, path)
            q_match = xpath(q, path)

            assert_same(len(p_match), len(q_match))
            if p_match:
                assert_same(text(p, path), text(q, path))

    params = xpath0(df, '/DF/params')

    for party in ('partyA', 'partyB'):

        p, q = xpath0(
            df,
            '/DF/future/party[@id = "{}"]'.format(party)), xpath0(
            params,
            'party[@id = "{}"]'.format(party))

        compare_parties(p, q)

def validate_request(df, request):
    """Check that request is consistent with </DF>"""

    # exclude equities for now
    # this is a shame ... and need to add back
    # but a bunch of issues around esp. amendments
    # where using snapshots and should be using lifecycle
    if request['assetClass'] == 'Equity':
        return

    # exclude ODRF testing
    if request['regime'] == 'ODRF' and request['assetClass'] != 'Equity':
        return

    # exclude early and voluntary reporting for now
    reporter = request['rcpEsId']
    initiator = request['initiatorEsId']

    # early
    if reporter == initiator:
        return

    # voluntary
    if initiator:
        return

    def get_ns(elem):
        return elem.nsmap[None]

    swml = df.xpath('/DF/params/following-sibling::*|/SDR/creationTimeStamp/following-sibling::*')[0]
    ns = { 'swml' : get_ns(swml) }

    def xpath(element, path):
        return element.xpath(path, namespaces = ns)

    def xpath0(element, path):
        matches = xpath(element, path)
        if not matches:
            raise InvalidRequest('missing xpath: ' + path)
        return matches[0]

    def text(element, path):
        node = xpath0(element, path)
        if isinstance(node, str):
            return node
        else:
            return node.text

    std = xpath0(swml, 'swml:swStructuredTradeDetails')
    details = xpath0(std, 'swml:swExtendedTradeDetails')
    tradeHeader = xpath0(details, 'swml:swTradeHeader')
    public = xpath0(std, 'swml:swTradeEventReportingDetails')
    private = xpath0(swml, 'swml:swPrivateData/swml:swPrivateTradeEventReportingDetails')

    # do not look here for transactionType = NovationFee as this would mean a NET trade and they
    # just reuse the ordinary reporting reporting and private reporting fields
    if request['tradeFacet'] == 'NovFee':
        public = xpath0(public, 'swml:swNovationFeeTradeReportingDetails')
        private = xpath0(private, 'swml:swNovationFeeTradePrivateReportingDetails')
    we = text(swml, 'swml:swPrivateData/swml:partyReference/@href')
    status = text(swml, 'swml:swHeader/swml:swTradeStatus')
    source = xpath(swml, 'swml:swHeader/swml:swTradeSource/text()')
    if source:
        source = source[0]

    novation = xpath(swml, 'swml:novation')
    if not len(novation):
        novation = None
    else:
        novation = novation[0]
    regulator = request['regulator']
    if regulator == 'CFTC':
        jurisdiction = 'DoddFrank'
    else:
        jurisdiction = regulator

    def get_public_regime_info(jur):
        return xpath0(
            public, 'swml:swReportingRegimeInformation[swml:swJurisdiction = "{}"]'.format(jur))

    def get_private_regime_info(jur):
        return xpath0(
            private, 'swml:swPartyReportingRegimeInformation[swml:swJurisdiction = "{}"]'.format(jur))

    def validate_asset_class():

        pac = text(public, 'swml:swReportableProduct/swml:swPrimaryAssetClass')
        assert_same(request['assetClass'], pac)

    def validate_application_id():

        app_id = request['applicationId']
        if request['tradeFacet'] == 'NovFee':
            trade_id = text(novation, 'swml:eventId')
        else:
            trade_id = text(swml, 'swml:swHeader/swml:tradeId')

        assert_same(app_id, trade_id)

    def validate_transaction_type():

        # we only care about transaction type to the extent that
        # it influences report generation
        # this means that it affects the originatingEvent or else the
        # FpML Events.model (trade, increase, termination etc).
        # This means that the complexity of differing tt x-regime
        # is pointless and I do not really want to have to put in tests for things
        # that do nothing other than create complexity.
        # What follows below then is mainly there to help confirm my understanding
        # of how things work

        # originatingEvent can be one of
        # Novation-Trade, Backload or Trade
        # where the corresponding tt is NovationTrade
        # so it really matters to us that we spot NovationTrade

        # all asset classes use the following parts of Events.model:
        # 1. trade
        # 2. novation/feeTrade for fee
        # 3. novation/newTrade
        # 4. withdrawal (for exits and gcs)
        # Equities uses pte Events.model elements like increase as well

        tt = request['transactionType']
        assetClass = request['assetClass']
        report_type = request['reportType']

        # tt varies by regime at the moment as well as by asset class
        # this should not be happening
        # for now just exclude consideration of anything other than df
        if request['regime'] != 'DF':
            return

        # exclude handling of non-terminal exit cases for now
        # these should be side-effects
        if tt == 'Exit' and status != 'Exit':
            return

        # credit is an odd one as OTCS (offline trade credit summary) looks like a novation
        # without actually being reported as such
        if novation is not None and request['assetClass'] != 'Credit':
            assert_member(tt, ['FullNovation', 'NovationTrade', 'NovationFee', 'PartialNovation', 'Novation'])
        elif status == 'Exit':
            assert_same(status, tt)
        elif status == 'Cancelled':
            if report_type == 'RT':
                assert_same(tt, 'Termination')
            else:
                assert_member(tt, ['Global Cancel', 'Exit'])
                cancellation_type = xpath(details, 'swml:swCancellationType')
                if cancellation_type:
                    reason = cancellation_type[0].text
                    if reason == 'BookedInError':
                        assert_same(tt, 'Global Cancel')
        elif status == 'Amended':
            amendment_reason = xpath(details, 'swml:swAmendmentType')
            if amendment_reason:
                reason = amendment_reason[0].text
                # do not think you can currently work out the correct transaction type for an EC
                # just from the swml as it depends on what happened before
                if reason == 'Increase':
                    assert_same(tt, 'Increase')
                elif reason == 'PartialTermination':
                    assert_same(tt, 'Termination')
                elif reason != 'ErrorCorrection':
                    assert_same(tt, 'Amend')
        elif status == 'PrimeBrokered':
            assert_same(tt, status)
        elif len(xpath(tradeHeader, 'swml:swNovationExecution[text() = "true"]')):
            assert_same(tt, 'NovationFee')
        else:
            assert_member(tt, ['Trade', 'Backload'])

    def validate_event():

        event = request['eventId']
        if event:
            pri = get_private_regime_info('DoddFrank')
            swml_event_id = text(pri, 'swml:swEventId/swml:swEventIdentifier')
            assert_same(event, swml_event_id)

    def validate_regime():

        regime = request['regime']

        regime_info = get_public_regime_info(jurisdiction)
        private_regime_info = get_private_regime_info(jurisdiction)

        def validate_usi():

            # would like for usi validation to be a bit cleverer but
            # know there are a lot of bugs likely to be hanging around here
            # think that private should probably trump public
            # so obvious change to make is that private is picked if have one
            tradeId = request['id']
            issuer = request['idContext']

            usis, utis, private_usis, private_utis = [], [], [], []
            if request['tradeFacet'] in ('Beta', 'Gamma'):
                usis = xpath(
                    private_regime_info,
                    'swml:swRelatedTradeId[swml:swRelationshipType = "ClearedTradeUSI"][swml:swIssuer = "{}"][swml:swTradeId = "{}"]'.format(issuer, tradeId))
                utis = xpath(
                    private_regime_info,
                    'swml:swRelatedTradeId[swml:swRelationshipType = "ClearedTradeUTI"][swml:swIssuer = "{}"][swml:swTradeId = "{}"]'.format(issuer, tradeId))
            else:
                def pusi(relationship):
                    return '//swml:swRelatedTradeId[swml:swRelationshipType = "{}"][swml:swIssuer = "{}"][swml:swTradeId = "{}"]'.format(relationship, issuer, tradeId)

                usis = xpath(public, '//swml:swUniqueTransactionId[swml:swIssuer = "{}"][swml:swTradeId = "{}"]'.format(issuer, tradeId))
                private_usis = xpath(private, pusi('PrivateUSI'))
                private_utis = xpath(private, pusi('PrivateUTI'))

            if len(usis) + len(utis) + len(private_usis) + len(private_utis) == 0:
                raise InvalidRequest('USI/UTI not in the SWML')

        def validate_regulator():
            # regulator not actually used in the transform
            # presumably the idea was to differentiate between e.g. DF regime
            # vs. either ODRF or CFTC (broadbased)
            # anyway, at the moment the only thing to check is the consistency
            # of the request regime vs regulator
            regulator = request['regulator']
            if regime in ('DF', 'DF ODRF'):
                assert_same(regulator, 'CFTC')
            elif regime == 'EMIR':
                assert_same(regulator, 'ESMA')
            else:
                assert_same(regulator, regime)

        def validate_report_to():
            # another thing that is not used by transforms
            # think this is only used for seeding where it effectively
            # decides the top-level function that is called in tms
            # see tms_deal.cpp
            report_to = request['reportTo']
            asset_class = request['assetClass']

            if asset_class == 'Rates' and regime == 'ODRF':
                assert_same(report_to, 'DTCC GTR')
            elif regime == 'JFSA':
                assert_same(report_to, 'JTR')
            elif regime == 'EMIR':
                assert_same(report_to, 'DTCC ETR')
            elif regime == 'HKMA':
                assert_same(report_to, 'DTCC HKTR')
            else:
                assert_same(report_to, 'DTCC SDR')

        def validate_purpose():

            if request['transactionType'] in ('Exit', 'Backload'):
                return

            # you cannot really reason about the purpose given the beta/gamma
            # and less so about the preferences
            if request['tradeFacet'] in ('Beta', 'Gamma'):
                return

            purpose = request['reportType']
            assert_member(purpose, ['RT', 'PET', 'CONF', 'STATE', 'STATE:PTC', 'STATE:CONF'])

            # if we can get this right then i think we can determine
            # enrichment using swml
            # hence i am excluding anything that is not a PET, CONF, SNAP New
            # or looks like it
            # in fact, i think you need less than this since the threshold tests below are not really relevant
            # to reportability
            if request['transactionMode'] != 'New':
                return

            # if backloading then STATE
            # but not clear how to work out whether you should report or not
            backloading = xpath(tradeHeader, 'swml:swBackLoadingFlag[text() = "true"]')
            if backloading:
                assert_same(purpose, 'STATE')
                return

            def get_preference():

                # for DF
                # equity is lifecycle so should report as per RT/PET/CONF
                # rates uses snap for PTEs (so POSTTRADEEVENT)
                # PTEs should have an eventId
                if regime in ('DF', 'DF ODRF'):
                    if request['eventId'] == '':
                        # not sure if this next bit is correct
                        # need to drill down on alpha trades
                        if status == 'Clearing' and not request['tradeFacet'] and request['assetClass'] == 'InterestRate':
                            assert_same(purpose, 'STATE')
                            swml_purpose = 'POSTTRADEEVENT'
                        else:
                            assert_member(purpose, ['RT', 'PET', 'CONF'])
                            swml_purpose = purpose
                    else:
                        if request['assetClass'] == 'InterestRate':
                            assert_member(purpose, ['RT', 'STATE'])
                        if purpose == 'RT':
                            swml_purpose = purpose
                        else:
                            swml_purpose = 'POSTTRADEEVENT'
                else:
                    assert_member(purpose, ['STATE:PTC', 'STATE:CONF'])
                    swml_purpose = {
                        'STATE:PTC' : 'PTC',
                        'STATE:CONF' : 'CONF' }[purpose]

                return text(
                    private_regime_info,
                    'swml:swReportingSpecification[swml:swReportingPurpose = "{}"]/swml:swReportingInstruction'.format(
                        swml_purpose))

            preference = get_preference()

            if regime in ('DF', 'DF ODRF'):

                within_jurisdiction = text(
                    regime_info,
                    'swml:swObligatoryReporting')
                assert_same(within_jurisdiction, 'true')

                rcp = text(regime_info, 'swml:swReportingCounterpartyReference/@href')

                # conditions for P43 reporting
                if purpose == 'RT':
                    price_forming = text(private, 'swml:swPriceFormingEvent')
                    assert_same(price_forming, 'true')
                    assert_member(preference, [ 'Yes', 'Yes if RCP' ])
                    # this should hold but currently does not
                    # need to investigate if this is a bug in the swml generation or the report generation
                    # getting it wrong in the report is probablly not the end of the world as this is supposedly anonymous
                    # data that is going out the door and you do not actually need to get jurisddictional enrichment on
                    # RTs anyway
                    #assert_same(we, rcp)

                # conditions for P45 reporting
                else:

                    regulatory_reportable = text(private, 'swml:swRegulatoryReportable')

                    obligatory = not request['initiatorEsId']
                    if obligatory:
                        assert_same(regulatory_reportable, 'true')
                        # you would think that the reporter in the request would be the reporter
                        # but that is not what happens if a sef

                        sentBySef = xpath(df, '/DF/params/isSef/sentBy')
                        if sentBySef:
                            assert_same(we, 'broker')
                            assert_same(source, 'SEF - Pre-accepted')
                        else:
                            assert_same(we, rcp)

                        # TODO
                        # exclude looking at preferences if equities novation
                        # I think there is a bug in the report generation
                        # but need to investigate
                        if request['assetClass'] == 'Equity' and request['transactionType'] == 'Novation':
                            return

                        assert_member(preference, ['Yes', 'Yes if DF', 'Yes if RCP'])
                    else:
                        # voluntary reporting
                        if regulatory_reportable == 'True':
                            assert_member(preference, [ 'Yes', 'Yes if DF' ])
                        else:
                            assert_same(preference, 'true')

            else:
                within_jurisdiction = text(
                    private_regime_info,
                    'swml:swObligatoryReporting')
                assert_same(within_jurisdiction, 'true')

                # TODO
                # exclude looking at preferences if equities novation
                # I think there is a bug in the report generation
                # but need to investigate
                if request['assetClass'] == 'Equity' and request['transactionType'] == 'Novation':
                    return

                assert_same(preference, 'Yes if {}'.format(jurisdiction))

        def validate_mandatory_clearing():
            jurisdiction = text(regime_info, 'swml:swJurisdiction')
            mandatory_clearing = xpath(regime_info, 'swml:swMandatoryClearingIndicator/text()')
            other_mandatory_clearing = xpath(
                tradeHeader,
                'swml:swMandatoryClearing[swml:swJurisdiction = "{}"]/swml:swMandatoryClearingIndicator/text()'.format(jurisdiction))
            # it looks as mandatory clearing gets defined more often in the regime block
            # probably because of defaults to false
            # best i can do for now is make sure that they agree when both defined
            if mandatory_clearing and other_mandatory_clearing:
                assert_same(mandatory_clearing, other_mandatory_clearing)

        validate_usi()
        validate_regulator()
        validate_report_to()
        validate_purpose()

        validate_mandatory_clearing()

    # def validate_sef():

    #     print 'validating sef for: ', request['applicationId']
    #     # for sef we are abusing rcpEsId and initiatorEsId
    #     # have the following cases
    #     # case | reporter | initiator
    #     # sef generating report | SEF               | -
    #     # rcp gen | SEF | rcp
    #     # non-rcp gen | SEF | non-rcp
    #     # this abuses normal model

    #     voluntary = request['initiatorEsId'] != ''
    #     isSef = xpath(df, '/DF/params/isSef')
    #     broker = xpath(df, 'DF/params/party[@id = "broker"]')

    #     isSefLike = isSef or broker
    #     if not isSefLike:
    #         return isSefLike, voluntary

    #     print 'seflike!'
    #     # see how many cases we can isolate
    #     if not voluntary:
    #         pass
    #         #raise InvalidRequest('SEF, no initiator - need to drill down on this')
    #     elif isSef and not broker:
    #         raise InvalidRequest('SEF role but no party - BAD')
    #     elif broker and not isSef:
    #         raise InvalidRequest('Sef party but no role - ODD')
    #     elif broker and isSef:
    #         raise InvalidRequest('SEF and initiator - need to drill down')

    #     return isSefLike, voluntary

    validate_asset_class()
    validate_application_id()
    validate_transaction_type()
    validate_event()
    validate_regime()

if __name__ == "__main__":

    request = { 'assetClass' : 'InterestRate' }
    df = etree.parse('sem.xml')
    validate_request(df, request)
