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
partyACreditToken = {'issuer':'CI_NAME_01', 'token':'t111111111', 'external_id':'EXT_ID_01'}
partyBCreditToken = {'issuer':'CI_NAME_02', 'token':'t222222222', 'external_id':'EXT_ID_02'}

class TestBrokerCreditToken(PyAPITestCase):

    users = { 'broker' : 'brokercredittoken',
                   'receiverA' : 'MWDEV39149A',
                   'receiverB' : 'MWDEV39149B',
                   'clearer' : 'ONBCHMWDEV39149'
            }

    def override(self, swbml):
        #adding the CH and set AutoSendForClearing to true.
        details = swbTradeHeader(
            swbPartyCreditAcceptanceToken(partyReference={'href':'partyA'}, swbCreditIssuer=partyACreditToken['issuer'], swbToken= partyACreditToken['token']),
            swbPartyCreditAcceptanceToken(partyReference={'href':'partyB'}, swbCreditIssuer=partyBCreditToken['issuer'], swbToken= partyBCreditToken['token']),
            swbClearingHouse(partyId='ONBCHLEC1', partyName='Chicago Mercantile Exchange'),
            swbAutoSendForClearing='true', swbClientClearing='false')

        beforeNode = '//swml:swbProductTerm' if HasNode(swbml, 'swbProductTerm') else '//swml:swbMessageText'
        swbml = ImportFragmentBefore(swbml, beforeNode, details, namespace='swml')
        return swbml

    def checkBrokerSWML(self, brokerSWML, allocs):
        self.assertEqual(GetValue(brokerSWML, '//swml:swTradeHeader/swml:swPartyCreditAcceptanceToken[1]/swCreditIssuer'), partyACreditToken['issuer'])
        self.assertEqual(GetValue(brokerSWML, '//swml:swTradeHeader/swml:swPartyCreditAcceptanceToken[1]/swToken'), partyACreditToken['token'])
        self.assertEqual(GetValue(brokerSWML, '//swml:swTradeHeader/swml:swPartyCreditAcceptanceToken[2]/swCreditIssuer'), partyBCreditToken['issuer'])
        self.assertEqual(GetValue(brokerSWML, '//swml:swTradeHeader/swml:swPartyCreditAcceptanceToken[2]/swToken'), partyBCreditToken['token'])

    def checkDealerASWML(self, brokerSWML, allocs):
        self.checkDealeNonAllocSWML(brokerSWML, partyACreditToken)

    def checkDealerBSWML(self, brokerSWML, allocs):
        self.checkDealeNonAllocSWML(brokerSWML, partyBCreditToken)

    def checkDealeNonAllocSWML(self, brokerSWML, expectedCreditToken):
        self.assertEqual(GetValue(brokerSWML, '//swml:swTradeHeader/swml:swCreditAcceptanceToken/swCreditIssuer'), expectedCreditToken['issuer'])
        self.assertEqual(GetValue(brokerSWML, '//swml:swTradeHeader/swml:swCreditAcceptanceToken/swToken'), expectedCreditToken['token'])

    def checkClearingXML(self, clearingXML, allocs):
        xml = objectify.fromstring(clearingXML)
        PartyCreditAcceptanceToken1 = xml.swPartyCreditAcceptanceToken[0]
        PartyCreditAcceptanceToken2 = xml.swPartyCreditAcceptanceToken[1]
        self.assertEqual(PartyCreditAcceptanceToken1.swCreditIssuer, partyACreditToken['issuer'])
        self.assertEqual(PartyCreditAcceptanceToken1.swToken, partyACreditToken['token'])
        self.assertEqual(PartyCreditAcceptanceToken1.swIssuerExternalId, partyACreditToken['external_id'])
        self.assertEqual(PartyCreditAcceptanceToken2.swCreditIssuer, partyBCreditToken['issuer'])
        self.assertEqual(PartyCreditAcceptanceToken2.swToken, partyBCreditToken['token'])
        self.assertEqual(PartyCreditAcceptanceToken2.swIssuerExternalId, partyBCreditToken['external_id'])

    @gen_curried_tests(allocs = [[]])
    def testBrokerCreditToken(self, allocs):
        deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, sample_path, override=self.override, allocations=allocs)
        deal_id = deal['dealId']

        #broker checks the swml
        brokerSWML = self.broker.DealSinkGetSWML(swig_pyapi.SWML_RECOMMENDED, deal_id, 1, -1)
        self.checkBrokerSWML(brokerSWML, allocs)

        #dealers check the swml for the block trade
        dealerASWML = self.receiverA.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['receiverA'])
        self.checkDealerASWML(dealerASWML, allocs)
        dealerBSWML = self.receiverB.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['receiverB'])
        self.checkDealerBSWML(dealerBSWML, allocs)

        dvh_ch = self.clearer.waitFor({'dealId': deal_id, 'newStateStr': 'SentForClearing'})['dvh']
        clearingXML = self.clearer.DealGetClearingXML(dvh_ch, swig_pyapi.FpML_4_2)
        self.checkClearingXML(clearingXML, allocs)

if __name__ == "__main__":
    PyAPITestProgram()
