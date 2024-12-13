"""API test script for LEI value in clearing XML"""

import copy
from swig_pyapi import *
from pyapi.util import *
from pyapi.deal import CompleteBrokeredDeal
from pyapi.swxml import *
from pyapi.mwxml.mwswbTradeHeader import *
from pyapi.mwxml.mwSCML import *
from pyapi.mwxml.mwBrokerUpdate import *
from pyapi.deal import CompleteBilateralClearingDeal
from pyapi.mwxml.mwSinkUpdate import *
from pyapi.mwxml.mwSCML import *
from test_common import *
from lxml import objectify


sample_path = "{{sample_trades/valid/swbml/4.2/SingleCurrencyInterestRateSwap/o_IRS_USD_EOM_SWBML_42.xml.swbml.xml}}"

def cb():
            swbCB = swbClearingBroker('ONBBKLEC1', 'ONBbklegalentityC1')
            return swbPartyClearingBroker(swbCB, partyReference={'href': 'partyA'})

class TestCXML_LEI(PyAPITestCase):

    users = { 'broker' : 'BrokerMWDEV40103',
                   'receiverA' : 'MWDEV40103_A',
                   'receiverB' : 'MWDEV40103_B',
                   'clearer' : 'ONBCHMWDEV40103'
            }

    def override(self, swbml):
        #adding the CH and set AutoSendForClearing to true.
        details = swbTradeHeader(
            swbClearingHouse(partyId='ONBCHLEC1', partyName='Chicago Mercantile Exchange'),
            swbAutoSendForClearing='true', swbClientClearing='false', swbPartyClearingBroker=cb())

        beforeNode = '//swml:swbProductTerm' if HasNode(swbml, 'swbProductTerm') else '//swml:swbMessageText'
        swbml = ImportFragmentBefore(swbml, beforeNode, details, namespace='swml')
        return swbml

    def checkClearingXML(self, clearingXML):
        xml = objectify.fromstring(clearingXML)
        TradePartyDetails1 = xml.swTradeEventReportingDetails.swTradePartyDetails[0]#party A
        TradePartyDetails2 = xml.swTradeEventReportingDetails.swTradePartyDetails[1]#CB
        TradePartyDetails3 = xml.swTradeEventReportingDetails.swTradePartyDetails[2]#party B
        self.assertEqual(TradePartyDetails1.swPartyLegalIdentifier, "ONBbkA1_PRELEI_LEI_ID")
        self.assertEqual(TradePartyDetails2.swPartyLegalIdentifier, "ONBbklegalentityC1")
        self.assertEqual(TradePartyDetails3.swPartyLegalIdentifier, "ONBbkB1_CFTC_LEI_ID")
        self.assertEqual(TradePartyDetails1.swPartyLegalIdentifier.get("partyIdScheme"), "http://www.fpml.org/coding-scheme/external/iso17442")
        self.assertEqual(TradePartyDetails2.swPartyLegalIdentifier.get("partyIdScheme"), "http://www.markitwire.com/spec/2012/coding-scheme/legal-entity-name")
        self.assertEqual(TradePartyDetails3.swPartyLegalIdentifier.get("partyIdScheme"), "http://www.fpml.org/coding-scheme/external/iso17442")

    def testLEI_IN_CXML(self):
        #party A: ONBbklegalentityA1, CB: ONBbklegalentityB1
        #party B: ONBbklegalentityB1
        #in order to make this test to pass, you need the following setup:
        #first of all the generateclearingregulatoryreporting participant for ONBclearinghouseC must be set to T.
        #then setup the LE Identifiers in SW_Admin:
        #for ONBbklegalentityA1, Pre-LEI is needed with value of ONBbkA1_PRELEI_LEI_ID
        #for ONBbklegalentityA1, add some other random LEIs. the Pre-LEI will be the one appear in the clearing xml.
        #for ONBbklegalentityB1, CFTC is needed with  value ONBbkB1_CFTC_LEI_ID.
        #for ONBbklegalentityB1, add some other random LEIs (not Pre-LEI ones). the CFTC will be the one appear in the clearing xml. See MWDEV40103
        #for ONBbklegalentityC1, add some other random LEIs (not Pre-LEI or CFTC ones). the LE name will be the one appear in the clearing xml. See MWDEV40103
        #both CFTC and Pre-LEI issuers use the same Id Scheme -- http://www.fpml.org/coding-scheme/external/iso17442
        deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, sample_path, override=self.override)
        deal_id = deal['dealId']

        dvh_ch = self.clearer.waitFor({'dealId': deal_id, 'newStateStr': 'SentForClearing'})['dvh']
        clearingXML = self.clearer.DealGetClearingXML(dvh_ch, swig_pyapi.FpML_4_2)
        self.checkClearingXML(clearingXML)

if __name__ == "__main__":
    main_test()

