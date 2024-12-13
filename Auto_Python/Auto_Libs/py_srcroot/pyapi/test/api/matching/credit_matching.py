import re
import uuid

from swig_pyapi import *

from pyapi.deal import CompleteMatchDeal, CompleteSubmittedMatchDeal, DealsNotMatched
from pyapi.util import PyAPITestProgram, PyAPITestCase, APISessionError
from pyapi.swxml import ReaddressDirectDeal, ReverseDeal, PrivateData, CreateTradeXml, GetValue, ImportFragmentAfter, Clone
from pyapi.mwxml.mwswTradeHeader import swClearingHouse
from test_common import make_test_cases, gen_curried_tests
from credit_matching_base import CreditMatchingTestBase, DealData
from test_common import *


class MatchingDealData(DealData):

    def __init__(self, fields, expected, unique_id, template, default_direction):

        super(MatchingDealData, self).__init__(fields, expected, template)

        self.path = template
        self.senderBIC = None
        self.receiverBIC = None

        self._direction = default_direction
        self._direction_override = {}

        self._xml_override = {}
        self._private_data = {}

        for key, value in fields.items():
            if key in self.field_xpaths:
                self._xml_override[key] = value
            elif key in self.private_data_xpaths:
                if value is not None:
                    self._private_data[key] = value
            elif key in self.direction_fields:
                assert value in ["keep", "reversed"]
                self._direction_override[key] = value
            elif key == "direction":
                assert value in ["keep", "reversed"]
                self._direction = value
            elif key == "senderBIC":
                self.senderBIC = value
            elif key == "receiverBIC":
                self.receiverBIC = value
            else:
                raise KeyError("Unknown field: %s" % key)

        self._private_data.setdefault("swBrokerTradeId", unique_id)


    def _set_direction(self, xml):
        if self._direction == "reversed":
            xml = ReverseDeal(xml)

        # If any payment field has different direction, reverse it:
        for field, direction in self._direction_override.iteritems():
            field = field.replace("direction_", "")
            if direction != self._direction:
                xml = ReverseDeal(xml, limit_to_parent=field)
        return xml

    def get_pd(self):
        return PrivateData(**self._private_data)

    def add_ich_fragment(self, xml, ich):
        # Add XML fragment of Intended/Bilateral Clearing House into SWDML
        return ImportFragmentAfter(xml, 'swStandardSettlementInstructions', swClearingHouse(ich), namespace="swml")

    def override(self, xml):
        fields = {self.field_xpaths[field]: value
                  for field, value in self._xml_override.items()}
        ich = self._xml_override.get('intendedClearingHouse', None)
        if ich:
            xml = self.add_ich_fragment(xml, ich)
        xml = CreateTradeXml(xml, fields)
        xml = self._set_direction(xml)
        return xml

    def get_direction_fields(self):
        xml = CreditMatchingTestBase.parseSampleTrade(self.path)
        xml = self.override(xml)
        expected = {}
        # For each field add its value for each tag
        for field_1, tags in self.direction_fields.iteritems():
            for tag in tags: # payer,receiver / buyer,seller / etc
                field = field_1.replace("direction_", "") + '_' + tag
                xpath = self.direction_xpaths[field]
                expected[field] = GetValue(xml, xpath)
                # No value should be empty here:
                assert expected[field]
        return expected

def _get_expected_pch(ich, pch):
    return pch or ich or 'A1' # default pch if neither ich nor pch are present

class TestMatching(CreditMatchingTestBase):

    community_id = 122
    users_config = {
        'additional_chs': 2,
        'ai_users': ['trader_a', 'trader_b'],
        'attributes': {'IndependentAmount': 'T'},
        'mcas': ['CDS Index', 'CDS Matrix'],
        'num_banks_le': 2,
    }
    users = {
        'trader_a': 'bankAdapi1',
        'trader_b': 'bankBdapi1',
        'clearer_a': 'clearinghouseAch1',
        'clearer_b': 'clearinghouseBch1',
        }

    def setUpComplete(self):
        for who in [self.trader_a, self.trader_b]:
            who.SetCapability(SW_CAP_MATCHINFO_NOTIFICATIONS, 1)

    def _is_valid_combination(clear_a, clear_b, ich_a, ich_b, pch_a, pch_b):
        # Check that if ICH and PCH are populated then they are equal
        is_valid_combination_of_ich_pch = (
                (ich_a is None or pch_a is None or ich_a == pch_a) and
                (ich_b is None or pch_b is None or ich_b == pch_b))

        # Check the following rules:
        # 1) If ICH is populated then ClearIfEligible must be true
        # 2) If ICH and PCH are blank then ClearIfEligible must be false
        is_valid_combination_of_ich_pch_clearifeligible = (
                (ich_a is None or clear_a) and
                (ich_b is None or clear_b) and
                (ich_a is not None or pch_a is not None or not clear_a) and
                (ich_b is not None or pch_b is not None or not clear_b))
        return is_valid_combination_of_ich_pch and is_valid_combination_of_ich_pch_clearifeligible


    def _is_matched(clear_a, clear_b, ich_a, ich_b, pch_a, pch_b):
        # Rule 1: If ICH is populated on both sides then match on ICH (both ICHs have to be populated)
        # We do not consider 'ClearIfEligible' flag if we are matching on ICH
        if ich_a is not None and ich_b is not None:
            return ich_a == ich_b
        # Rule 2: We are not matching on ICH and one of the 'ClearIfEligible' flags is false
        # then we are not matching neither on ICH nor PCH => ie deals with different ICH or PCH should match
        elif not clear_a or not clear_b:
            return True
        # Rule 3: We are not matching on ICH and both 'ClearIfEligible' flags are true then
        # we are matching on PCH
        else:
            pch_a = pch_a or ch_b # defaulting to ch_b
            pch_b = pch_b or ch_b
            return pch_a == pch_b

    def MakeCHDealPair(clear_a, clear_b, ich_a, ich_b, pch_a, pch_b):

        func_name = '_'.join(str(i) for i in ['clear', clear_a, clear_b, 'ich', ich_a, ich_b, 'pch', pch_a, pch_b])

        template = "{{sample_trades/valid/swdml/4.9/CDS_Matrix/SWDML_4_9_CDSMatrix_STJC_5Y_500bps.xml.swdml.xml}}"

        # Either trade can survive, so we use a set here.
        expected_ichs = {ich_a, ich_b}
        expected_pchs = {_get_expected_pch(ich_a, pch_a),
                         _get_expected_pch(ich_b, pch_b)}

        # clearIfEligible is outputted only if set to true
        expected_clear = {'trader_a': 'true' if clear_a else None,
                          'trader_b': 'true' if clear_b else None,}

        override_a = {"intendedClearingHouse": ich_a,
                      "swClearingHouseId": pch_a,
                      "swClearIfEligible": clear_a}

        override_b = {"intendedClearingHouse": ich_b,
                      "swClearingHouseId": pch_b,
                      "swClearIfEligible": clear_b}

        expected = {"intendedClearingHouse": expected_ichs,
                    "swClearingHouseId": expected_pchs,
                    "swClearIfEligible": expected_clear,}

        unique_id = uuid.uuid4()

        deal_a = MatchingDealData(override_a, expected,
                unique_id, template, default_direction="keep")

        deal_b = MatchingDealData(override_b, expected,
                unique_id, template, default_direction="reversed")

        class DealPair(tuple):
            def __str__(self):
                return func_name
        return DealPair((deal_a, deal_b))

    # ch_b is the default PCH
    ch_a, ch_b = 'B1', 'A1'

    ch_cases = [
        (None, None),
        (ch_b, None),
        (None, ch_b),
        (ch_a, ch_a),
        (ch_b, ch_b),
        (ch_a, None),
        (None, ch_a),
        (ch_a, ch_b),
        (ch_b, ch_a),
        ]

    clear_cases = [
        (True, True),
        (True, False),
        (False, True),
        (False, False),
        ]

    matched_deals = []
    unmatched_deals = []
    seen = set([])

    # All possible combinations of ICHs
    for ich_a, ich_b in ch_cases:
        # All possible combinations of PCHs
        for pch_a, pch_b in ch_cases:
            # All possible combinations of 'ClearIfEligible' flag for party A and party B
            for clear_a, clear_b in clear_cases:
                # PCH is correctly populated in cases where ICH
                pch_a = _get_expected_pch(ich_a, pch_a)
                pch_b = _get_expected_pch(ich_b, pch_b)
                case = clear_a, clear_b, ich_a, ich_b, pch_a, pch_b
                if _is_valid_combination(*case) and case not in seen:
                    seen.add(case)
                    deal_pair = MakeCHDealPair(*case)
                    matched = _is_matched(*case)
                    deals = matched_deals if matched else unmatched_deals
                    deals.append(deal_pair)

    def prefix_ch_bics(self, case):
        def add_prefix(key, value):
            if key in ['senderBIC', 'receiverBIC']:
                return value
            elif value in ['A1', 'A2']:
                who = self.clearer_a
            elif value in ['B1', 'B2']:
                who = self.clearer_b
            else:
                return value
            return who.get_bic(value)
        for data in case:
            for fields in [data._fields, data._private_data,
                           data._xml_override, data.expected_values]:
                for key, value in fields.copy().items():
                    if isinstance(value, set):
                        fields[key] = {add_prefix(key, v) for v in value}
                    else:
                        fields[key] = add_prefix(key, value)
        return case

    @gen_curried_tests(case=unmatched_deals)
    def testCHUnmatched(self, case):
        self._testMatching(case, matched=False)

    @gen_curried_tests(case=matched_deals)
    def testCHMatched(self, case):
        self._testMatching(case, matched=True)


    def MakeDealPair(field, values, expected=(None, None), template=None):
        value_a, value_b = values
        expected_a, expected_b = expected

        func_name = '%s__%s_%s' % (field, value_a, value_b)
        if template:
            func_name += '__' + re.sub(r'{{.*/([^/]+).xml.*.xml}}', r'\1', template)
        else:
            template = "{{sample_trades/valid/swdml/4.9/CDS_Matrix/SWDML_4_9_CDSMatrix_STJC_5Y_500bps.xml.swdml.xml}}"

        fields_a = {field: value_a}
        fields_b = {field: value_b}

        expected_a = {field: expected_a} if expected_a else {}
        expected_b = {field: expected_b} if expected_b else {}

        unique_id = uuid.uuid4()

        deal_a = MatchingDealData(fields_a, expected_a,
                unique_id, template, default_direction="keep")

        deal_b = MatchingDealData(fields_b, expected_b,
                unique_id, template, default_direction="reversed")

        if field.startswith("direction"):
            expected_a.update(deal_a.get_direction_fields())
            expected_b.update(deal_b.get_direction_fields())

        class DealPair(tuple):
            def __str__(self):
                return func_name
        return DealPair((deal_a, deal_b))

    matched_deals = [
        # Matching_D2D_9
        # a) Ensure Floating Rate Amount (Notional), Single Payment
        # amount and Initial Payment Amount fields allowed to be round
        # to 3 decimal Places when value entered more than 3 decimal
        # places
        MakeDealPair("initialPayment", (27.18281828, 27.18281829),
                     expected=("27.1828", "27.1828")),

        MakeDealPair("initialPayment", (27.18243, 27.18287),
                     expected=("27.1824", "27.1829")),

        # Matching_D2D_10
        # Verify Auto Match on below fields when those field values
        # are +/-1 difference with same currency unit.
        # a) Single Payment Amount
        # b) Initial Payment Amount
        MakeDealPair("initialPayment", (271828, 271829),
                     expected=("271828", "271829")),

        # Matching_D2D_9 b)
        # Ensure Fixed Rate field allowed to be round to 5 decimal
        # Places when value entered more than 5 decimal places

        # This field is not truncated but we don't care - MWDEV-26123
        MakeDealPair("fixedRate", (0.04999999,  0.04999999),
                     expected=("0.04999999", "0.04999999"),
                     template="{{sample_trades/valid/swdml/4.9/CDS_Index/SWDML_4_9_CDSIndexTranche_Alloc_JPY_iTraxx.xml.swdml.xml}}"),

        # Floating Rate Amount (Notional) can"t be tested
        #  "*** amount has too many decimal places; maxDecs=3. Value = '27.18281828'"
        # ("floatingRateAmount",
        #    (27.18281828, 27.18281829, "27.1828"))

        # Field 'Exclude from Clearing' is not matching field MWDEV-31654
        # CDS Matrix
        MakeDealPair("clearingNotRequired", ('true', 'false'),
                     expected=('true', 'false')),
        # CDS Index
        MakeDealPair("clearingNotRequired", ('true', 'false'),
                     expected=('true', 'false'),
                     template="{{sample_trades/valid/swdml/4.9/CDS_Index/SWDML_4_9_CDSIndexTranche_Alloc_JPY_iTraxx.xml.swdml.xml}}"),
    ]

    unique_id = uuid.uuid4()
    unmatched_deals = [
        MakeDealPair("initialPayment", (27.18, 29)),

        # Matching_D2D_7a - Counter Party
        # Trade A's default senderBIC is LEA1, default receiverBIC LEB1
        # Trade B has the above reversed.

        # For these fields we are actually matching one trader's
        # senderBIC against the other's receiverBIC. We test if
        # these fields are checked by changing one field for
        # either trader at a time.
        MakeDealPair("senderBIC",   ("A2", None)), # None == use default
        MakeDealPair("senderBIC",   (None, "B2")),
        MakeDealPair("receiverBIC", ("B2", None)),
        MakeDealPair("receiverBIC", (None, "A2")),

        # Matching_D2D_7 - First Pass fields
        # no further matching will be attempted until they are matched

        # If the two trades have same direction, i.e. both are
        # selling or both are buying, they shouldn't match.
        MakeDealPair("direction", ("reversed", "reversed")),
        MakeDealPair("direction", ("keep", "keep")),

        # As above, but only for single fields
        MakeDealPair("direction_generalTerms", ("reversed", "reversed")),
        MakeDealPair("direction_generalTerms", ("keep", "keep")),
        MakeDealPair("direction_initialPayment", ("reversed", "reversed")),
        MakeDealPair("direction_initialPayment", ("keep", "keep")),
        MakeDealPair("direction_calculationAgent", ("reversed", "reversed")),
        MakeDealPair("direction_calculationAgent", ("keep", "keep")),

        MakeDealPair("swBrokerTradeId", ("foo_%s" % unique_id, "bar_%s" % unique_id)),
        MakeDealPair("swBrokerPartyId", ("BrokerCode1", None)),
        MakeDealPair("swBrokerPartyId", (None, "BrokerCode1")),
        MakeDealPair("swBrokerPartyId", ("BrokerCode1", "BrokerCode2")),

        MakeDealPair("cds_index_red9", ('2I668HAY0', '2I668HAM6'),
                     expected=('2I668HAY0', '2I668HAM6'),
                     template="{{sample_trades/valid/swdml/4.9/CDS_Index/SWDML_4_9_CDSIndexTranche_Alloc_JPY_iTraxx.xml.swdml.xml}}"),
    ]

    @gen_curried_tests(case=unmatched_deals)
    def testDealUnmatched(self, case):
        self._testMatching(case, matched=False)

    @gen_curried_tests(case=matched_deals)
    def testDealMatched(self, case):
        self._testMatching(case, matched=True)

    def _testMatching(self, case, matched):
        case = self.prefix_ch_bics(case)
        data_a, data_b = case

        self.trader_a.pd = data_a.get_pd()
        self.trader_b.pd = data_b.get_pd()

        self.trader_a.bic = data_a.senderBIC
        self.trader_b.bic = data_a.receiverBIC

        deal_a = CompleteMatchDeal(self.trader_a, self.trader_b,
                data_a.path, override=data_a.override,
                munge=False, submitOneSideOnly=True)

        self.trader_b.bic = data_b.senderBIC
        self.trader_a.bic = data_b.receiverBIC
        deal_b = CompleteMatchDeal(self.trader_b, self.trader_a,
                data_b.path, override=data_b.override,
                munge=False, submitOneSideOnly=True)

        if matched:
            released = CompleteSubmittedMatchDeal(self.trader_a, self.trader_b, deal_a, deal_b)
            if deal_a['dealId'] == released['dealId']:
                released_data = data_a
            elif deal_b['dealId'] == released['dealId']:
                released_data = data_b
            if 'swClearIfEligible' in released_data.expected_values:
                expected = released_data.expected_values['swClearIfEligible']
                for who in ['trader_a', 'trader_b']:
                    session = getattr(self, who)
                    expected[getattr(self, who)] = expected[who]
                    del expected[who]

            self._verify_values(self.trader_a, released_data, released['sender'])
            self._verify_values(self.trader_b, released_data, released['receiver'])
        else:
            with self.assertRaises(DealsNotMatched):
                CompleteSubmittedMatchDeal(self.trader_a, self.trader_b, deal_a, deal_b)


if __name__ == "__main__":
    PyAPITestProgram()
