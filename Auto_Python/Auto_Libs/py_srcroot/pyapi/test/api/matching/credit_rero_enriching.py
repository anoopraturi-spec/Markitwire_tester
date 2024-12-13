import itertools

from swig_pyapi import *
from pyapi.util import PyAPITestProgram, AssertAPIError
from pyapi.deal import CompleteSubmittedMatchDeal, CompleteMatchDeal
from credit_matching_base import CreditMatchingTestBase, DealData
from test_common import gen_curried_tests


class RERODealData(DealData):

    ref_entity_name = {
        None: None,
        "valid": "Zurich Insurance Company Ltd",
        "mismatched": "York International Corporation",
        }
    ref_entity_red6 = {
        None: None,
        "valid": "HQHEFU",
        "mismatched": "DD06CL", # adidas AG
        }
    ref_obligation_red9 = {
        None: None,
        "valid": "HQHEFUAB0",
        "mismatched": "NWHB95AA0", # Ziggo Bond Company B.V.
        }
    ref_obligation_isin = {
        None: None,
        "valid": "XS0177601811",
        "mismatched": "XS0194735204", # eAccess Ltd.
        }


    def __init__(self, fields, error_code=None, specifics=None):
        self._xml_override = fields
        self.error_code = error_code
        self.specifics = specifics
        expected = {}
        if not self.error_code:
            expected["re_name"] = self.ref_entity_name["valid"]
            expected["red6"] = self.ref_entity_red6["valid"]
            if fields["red9"] or fields["isin"]:
                expected["red9"] = self.ref_obligation_red9["valid"]
                expected["isin"] = self.ref_obligation_isin["valid"]

        super(RERODealData, self).__init__(fields, expected, None)


    def __str__(self):
        return '_'.join([str(self._xml_override[field])
                         for field in ['re_name', 'red6', 'red9', 'isin']])


    def __repr__(self):
        return str(self)


    def get_fields(self):
        fields = {
            're_name': self.ref_entity_name,
            'red6': self.ref_entity_red6,
            'red9': self.ref_obligation_red9,
            'isin': self.ref_obligation_isin,
            }
        fields = {
            self.field_xpaths[field_name]: lookup[self._xml_override[field_name]]
            for field_name, lookup in fields.items()
            }

        if self._xml_override['red9'] is None and self._xml_override['isin'] is None:
            fields[self.field_xpaths['no_ro']] = ''
            fields[self.field_xpaths['ro']] = None
        else:
            fields[self.field_xpaths['no_ro']] = None
        return fields


class TestREROEnriching(CreditMatchingTestBase):

    community_id = 124
    users_config = {
        'ai_users': ['trader_a', 'trader_b'],
        'mcas': ['CDS Matrix', 'CDS Master']
    }
    users = {'trader_a': 'bankAdapi1',
             'trader_b': 'bankBdapi1',
             }

    paths = ["{{sample_trades/valid/swdml/4.6/CDS_Matrix/CDSMatrix_EC_5Y_500bps.xml.swdml.xml}}",
              "{{sample_trades/valid/swdml/4.9/CDS_Matrix/SWDML_4_9_CDSMatrix_SNAC_1M_100bps.xml.swdml.xml}}",
              "{{sample_trades/valid/swdml/4.6/CDS_Master/CDSMaster_SNAC_5Y_500bps_UpFront.xml.swdml.xml}}",
              "{{sample_trades/valid/swdml/4.9/CDS_Master/SWDML_4_9_CDSMaster_STEC_5Y_100bps_Restructuring.xml.swdml.xml}}",]

    def setUpComplete(self):
        for who in [self.trader_a, self.trader_b]:
            who.SetCapability(SW_CAP_MATCHINFO_NOTIFICATIONS, 1)

    def _populateDealData(valid_deals_with_obligation, valid_deals_no_obligation, invalid_deals):
        cases = [None, "valid", "mismatched"]

        for red6, name, red9, isin in itertools.product(
                cases, cases, cases, cases
                ):

            data = {"re_name": name,
                    "red6": red6,
                    "red9": red9,
                    "isin": isin,}
            values = data.values()

            if name != None and isin == red9 == red6 == None:
                # Do not check name - allow through.
                continue

            elif name != None and isin != None and red9 == red6 == None:
                # Cannot validate - must take user's word.
                continue

            elif name == red6 == None:
                # Should be a schema validation error.
                data = RERODealData(data, SWERR_InvalidXML, 'empty content is not valid for content model')
                invalid_deals.append(data)

            elif "valid" in values and "mismatched" in values:
                data = RERODealData(data, SWERR_InvalidDeal, 'Could not find reference information matching:')
                invalid_deals.append(data)

            elif "valid" in values and "mismatched" not in values:
                if red9 == isin == None:
                    data = RERODealData(data)
                    valid_deals_no_obligation.append(data)
                else:
                    data = RERODealData(data)
                    valid_deals_with_obligation.append(data)
            else:
                continue

    valid_deals_with_obligation = []
    valid_deals_no_obligation = []
    invalid_deals = []
    _populateDealData(valid_deals_with_obligation, valid_deals_no_obligation, invalid_deals)

    @gen_curried_tests(path=paths, data=valid_deals_with_obligation + valid_deals_no_obligation)
    def testEnrichingMatched(self, path, data):
        deal = CompleteMatchDeal(self.trader_a, self.trader_b, path,
                                 override=data.get_fields(), submitOneSideOnly=True)
        self._verify_values(self.trader_a, data, deal['sender'])
        self.trader_a.MatchDelete(deal['sender'])


    @gen_curried_tests(path=paths, data=invalid_deals)
    def testEnrichingUnmatched(self, path, data):
        with AssertAPIError(data.error_code, specifics=data.specifics):
            CompleteMatchDeal(self.trader_a, self.trader_b, path,
                              override=data.get_fields(), submitOneSideOnly=True)


    matched_deals = list(itertools.combinations(valid_deals_with_obligation, 2))
    matched_deals += list(itertools.combinations(valid_deals_no_obligation, 2))

    @gen_curried_tests(path=paths, data=matched_deals)
    def testEnrichedValueMatching(self, path, data):
        data_a, data_b = data

        deal = CompleteMatchDeal(self.trader_a, self.trader_b, path,
                overrideA=data_a.get_fields(), overrideB=data_b.get_fields())

        for role, trader in {'sender': self.trader_a,
                             'receiver': self.trader_b}.items():
            for data in [data_a, data_b]:
                self._verify_values(trader, data, deal[role])


if __name__ == "__main__":
    PyAPITestProgram()
