from pyapi.util import *
from pyapi.swxml import PrivateData, HasNode, GetValue, ImportFragmentBefore
from pyapi.deal import CompleteDirectDeal, CompleteBrokeredDeal
from pyapi.mwxml.mwswbTradeHeader import *
from pyapi.swxml import *
from uuid import uuid4
from pyapi.mwxml.mwswbTradeEventReportingDetails import *

ccpBic = 'ONBCHLEC1'

def cb(href, le):
            swbCB = swbClearingBroker('ONBBKLE'+le, 'ONBbklegalentity'+le)
            return swbPartyClearingBroker(swbCB, partyReference={'href': 'party'+href})

def _addDFUSI(swbml):
    usi = uuid4().hex.upper()
    dfUSI = swbTradeEventReportingDetails(swbReportingRegimeInformation(swbUniqueTransactionId('101ABCDEFG', usi),
                                          swbJurisdiction='DoddFrank', swbObligatoryReporting=False))
    return ImportFragmentAfter(swbml, '//swml:swbStructuredTradeDetails', dfUSI, namespace='swml')

def _makeSEFTradeEV(swbml):
    swbml = SetValue(swbml, 'swbTradeSource', 'SEF - Pre-accepted')
    sef = swbPrivatePartyTradeEventReportingDetails(swbPartyTradeInformation(swbExecutionVenueType='SEF'))
    swbml = ImportFragmentAfter(swbml, '//swml:swbStructuredTradeDetails', sef, namespace='swml')
    swbml = _addDFUSI(swbml)
    return swbml

def overrideSWBML(cbA='C1', cbB='C2', isSef=False):

    brokerBase =        {   'swbExecutingBroker' : {'href':'partyA'},
                            'swbClearingClient'  : {'href':'partyB'}
                        }
    clearing =          {   'swbAutoSendForClearing' : True,
                            'swbClientClearing'      : True,
                            'swbClientFund'          : swbClientFund('ONBEULEA1', 'ONBeulegalentityA1'),
                            'swbPartyClearingBroker' : [cb('A', cbA), cb('B', cbB)]
                        }
    auto =              {   'swbAutoProcessing' : True,
                            'swbClientClearing' : True,
                            'swbAnonymousTrade' : True
                        }
    params = dict(brokerBase, **clearing)

    def overrideSWBML_(swbml):
        if isSef:
            params.update(auto)
            swbml = _makeSEFTradeEV(swbml)
        details = swbTradeHeader( swbClearingHouse('ONBCHLEC1', 'ONBclearinghouseC'), **params )
        node = '//swml:swbProductTerm' if HasNode(swbml, 'swbProductTerm') else '//swml:swbMessageText'
        swbml = ImportFragmentBefore(swbml, node, details, namespace='swml')
        return swbml

    return overrideSWBML_

class TestCB(PyAPITestCase):

    users = {'broker'  : 'MWDEV36412_Broker',
             'sender'  : 'MWDEV36412_EB',
             'receiver': 'MWDEV36412_Client',
            }

    swdml = '{{sample_trades/valid/swdml/4.6/CDS_Index/CDSIndex_Clearing_CDX_NA_IG_HVOL_12_7Y_STS.xml.swdml.xml}}'
    swbml = '{{sample_trades/valid/swbml/4.6/CDS_Index/cb_for_eb_brokered.xml.swbml.xml}}'
    swbml_sef = '{{sample_trades/valid/swbml/4.2/SingleCurrencyInterestRateSwap/o_IRS_GBP_VANILLA_PAY_SWBML_42.xml.swbml.xml}}'

    def assertClearingBroker(self, deal, isBrokered, brokerA, brokerB):
        keys = ('receiverA', 'receiverB') if isBrokered else ('sender', 'receiver')
        for who, role, expectedCB in [(self.sender,   keys[0], brokerA),
                                      (self.receiver, keys[1], brokerB)]:
            swdml = who.DealGetXML(deal[role], swig_pyapi.SWML_RECOMMENDED, swig_pyapi.SWX_SWDML)
            cb = GetValue(swdml, '//swml:swExtendedTradeDetails/swml:swTradeHeader/swml:swClearingBroker/swml:partyId')
            self.assertEqual(cb, expectedCB)

    def testDirectDealDefaulting(self):
        self.receiver.pd = PrivateData(swPrivateFundId='ONBEULEA1')
        deal = CompleteDirectDeal(self.sender, self.receiver, self.swdml, affirmWithSwdml=True)
        self.assertClearingBroker(deal, False, 'ONBBKLEB1',  'ONBBKLEB1')

    def testDirectDealSetManually(self):
        self.sender.pd = PrivateData(swClearingBrokerId='ONBBKLEC1')
        self.receiver.pd = PrivateData(swPrivateFundId='ONBEULEA1', swClearingBrokerId='ONBBKLEC2')
        deal = CompleteDirectDeal(self.sender, self.receiver, self.swdml, affirmWithSwdml=True)
        self.assertClearingBroker(deal, False, 'ONBBKLEC1',  'ONBBKLEC2')

    def testBrokeredDealDefaulting(self):
        deal = CompleteBrokeredDeal(self.broker, self.sender, self.receiver, self.swbml)
        self.assertClearingBroker(deal, True, 'ONBBKLEB1',  'ONBBKLEB1')

    def testBrokeredDealSetManually(self):
        deal = CompleteBrokeredDeal(self.broker, self.sender, self.receiver, self.swbml, override=overrideSWBML())
        self.assertClearingBroker(deal, True, 'ONBBKLEC1',  'ONBBKLEC2')

    def testBrokeredBadCB_A(self):
        with AssertAPIError(swig_pyapi.SWERR_InvalidDeal, specifics="Clearing Broker"):
            deal = CompleteBrokeredDeal(self.broker, self.sender, self.receiver,
                                    self.swbml, override=overrideSWBML(cbA='B2'), submitOnly=True)
    def testBrokeredBadCB_B(self):
        with AssertAPIError(swig_pyapi.SWERR_InvalidDeal, specifics="Clearing Broker"):
            deal = CompleteBrokeredDeal(self.broker, self.sender, self.receiver,
                                    self.swbml, override=overrideSWBML(cbB='B2'), submitOnly=True)
    # SEF can use an invalid CB because he is SEF ;-)
    def testBrokeredBadCB_A_SEF(self):
        deal = CompleteBrokeredDeal(self.broker, self.sender, self.receiver,
                                    self.swbml_sef, override=overrideSWBML(cbA='B2', isSef = True), submitOnly=True)
    def testBrokeredBadCB_B_SEF(self):
        deal = CompleteBrokeredDeal(self.broker, self.sender, self.receiver,
                                    self.swbml_sef, override=overrideSWBML(cbB='B2', isSef = True), submitOnly=True)



if __name__ == '__main__':
    PyAPITestProgram()
