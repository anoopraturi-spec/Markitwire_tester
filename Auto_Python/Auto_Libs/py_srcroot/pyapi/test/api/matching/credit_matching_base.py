from pyapi.util import PyAPITestCase
from pyapi.swxml import GetValue, Parse

from swig_pyapi import *

class DealData(object):

    field_xpaths = {
            "floatingRateAmount": "//fpml:creditDefaultSwap/fpml:protectionTerms/fpml:calculationAmount/fpml:amount",
            "initialPayment": "//fpml:initialPayment/fpml:paymentAmount/fpml:amount",
            "fixedRate": "//fpml:periodicPayment/fpml:fixedAmountCalculation/fpml:fixedRate",
            "cds_index_red9": "//fpml:creditDefaultSwap/fpml:generalTerms/fpml:indexReferenceInformation/fpml:indexId",

            "re_name": "//fpml:referenceEntity/fpml:entityName",
            "red6": "//fpml:referenceEntity/fpml:entityId",
            "red9": "//fpml:referenceObligation/fpml:bond/fpml:instrumentId[contains(@instrumentIdScheme, 'RED')]",
            "isin": "//fpml:referenceObligation/fpml:bond/fpml:instrumentId[contains(@instrumentIdScheme, 'ISIN')]",
            "ro": "//fpml:referenceObligation",
            "no_ro": "//fpml:referenceInformation/fpml:noReferenceObligation",
            "tradeDate": "//fpml:tradeHeader/fpml:tradeDate",

            "replacedTradeId": "//fpml:swHeader/fpml:swReplacedTradeId",
            "replacedByTradeId": "//fpml:swHeader/fpml:swReplacedByTradeId",

            "intendedClearingHouse": "//fpml:swExtendedTradeDetails/fpml:swTradeHeader/fpml:swClearingHouse/fpml:partyId",
            "clearingNotRequired": "//fpml:swExtendedTradeDetails/fpml:swTradeHeader/fpml:swClearingNotRequired",

            "master_agreement_type": "//fpml:trade/fpml:documentation/fpml:masterAgreement/fpml:masterAgreementType",
            "master_agreement_date": "//fpml:trade/fpml:documentation/fpml:masterAgreement/fpml:masterAgreementDate",
            }

    private_data_xpaths = {
            "swBrokerTradeId": None,
            "swBrokerPartyId": None,
            "swClearingHouseId": "//fpml:swPrivateData/fpml:swClearingHouse/fpml:partyId",
            "swClearIfEligible": "//fpml:swPrivateData/fpml:swClearIfEligible",
            }

    direction_fields = {
            "direction_generalTerms": ["buyer", "seller"],
            "direction_initialPayment": ["payer", "receiver"],
            "direction_calculationAgent": ["calculationAgent"],
            }

    # Declare XPath expressions for each payer,receiver-like pair of tags
    # - generalTerms_buyer, generalTerms_seller, initialPayment_payer, ...
    # - use <party><partyId> value for @href given in %sPartyReference
    direction_xpaths = {}
    for field, tags in direction_fields.iteritems():
        for tag in tags:
            xml_field = field.replace("direction_", "")
            # Get partyId for each side in each "direction" field
            direction_xpaths[xml_field+'_'+tag] = (
                "//fpml:party[@id=//fpml:%s/fpml:%sPartyReference/@href]"
                "/fpml:partyId") % (xml_field, tag)


    def __init__(self, fields, expected, template):
        self._fields = fields
        self._template_file = template
        self.expected_values = expected


    def __repr__(self):
        return "%s - %s" % (self._template_file, self._fields)


    def get_all_xpaths(self):
        xpaths = self.field_xpaths.copy()
        xpaths.update(self.private_data_xpaths)
        xpaths.update(self.direction_xpaths)
        return xpaths


    def get_expected_values(self, session):
        for k, v in self.expected_values.items():
            try:
                yield k, v[session]
            except TypeError, KeyError:
                yield k, v


class CreditMatchingTestBase(PyAPITestCase):

    def _verify_values(self, session, deal_data, dvh):
        xml = Parse(session.DealGetSWML(SWML_RECOMMENDED, dvh))

        xpaths = deal_data.get_all_xpaths()

        for field, expected in deal_data.get_expected_values(session):

            value_in_xml = GetValue(xml, xpaths[field], default=None)
            msg = "Value in xml does not match expected for field '%s':" \
                  " '%s', '%s'\ndeal: %s, xpath: %s" \
                  % (field, value_in_xml, expected, deal_data, xpaths[field])
            if isinstance(expected, set):
                self.assertIn(value_in_xml, expected, msg=msg)
            else:
                self.assertEqual(value_in_xml, expected, msg=msg)
