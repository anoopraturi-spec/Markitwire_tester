from pyapi.util import *
from pyapi.swxml import PrivateData, HasNode, GetValue, ImportFragmentBefore
from pyapi.deal import CompleteDirectDeal, CompleteBrokeredDeal
from pyapi.mwxml.mwswbTradeHeader import *
from pyapi.swxml import *
from test_common import *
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
    sef = swbPrivatePartyTradeEventReportingDetails(swbPartyTradeInformation(swbExecutionVenueType='SEF'))
    swbml = ImportFragmentAfter(swbml, '//swml:swbStructuredTradeDetails', sef, namespace='swml')
    swbml = _addDFUSI(swbml)
    return swbml

def overrideSWBML(cbA='C2', cbB='C1'):

    brokerBase =        {   'swbExecutingBroker' : {'href':'partyA'},
                            'swbClearingClient'  : {'href':'partyB'}
                        }
    clearing =          {   'swbAutoSendForClearing' : True,
                            'swbClientClearing'      : True,
                            'swbClientFund'          : swbClientFund('ONBEULEA1', 'ONBeulegalentityA1'),
                            'swbPartyClearingBroker' : [cb('A', cbA), cb('B', cbB)]
                        }
    params = dict(brokerBase, **clearing)

    def overrideSWBML_(swbml):
        swbml = _makeSEFTradeEV(swbml)
        details = swbTradeHeader( swbClearingHouse('ONBCHLEC1', 'ONBclearinghouseC'), **params )
        node = '//swml:swbProductTerm' if HasNode(swbml, 'swbProductTerm') else '//swml:swbMessageText'
        swbml = ImportFragmentBefore(swbml, node, details, namespace='swml')
        return swbml
    return overrideSWBML_

class TestSEFLockDown(PyAPITestCase):

    users = {'broker'  : 'MWDEV39375_Broker',
             'sender'  : 'MWDEV39375_EB',
             'receiver': 'MWDEV39375_Client',
            }

    swbml_sef = '{{sample_trades/valid/swbml/4.2/SingleCurrencyInterestRateSwap/o_IRS_GBP_VANILLA_PAY_SWBML_42.xml.swbml.xml}}'

    def assertClearingBroker(self, deal, isBrokered, brokerA, brokerB):
        keys = ('receiverA', 'receiverB') if isBrokered else ('sender', 'receiver')
        for who, role, expectedCB in [(self.sender,   keys[0], brokerA),
                                      (self.receiver, keys[1], brokerB)]:
            swdml = who.DealGetXML(deal[role], swig_pyapi.SWML_RECOMMENDED, swig_pyapi.SWX_SWDML)
            cb = GetValue(swdml, '//swml:swExtendedTradeDetails/swml:swTradeHeader/swml:swClearingBroker/swml:partyId')
            self.assertEqual(cb, expectedCB)

    cases = make_test_cases(
        fields=[  'WhoStr', 'PrivateAttr', 'Value', 'ShouldFail', 'Specifics' ],
        cases=[ ('receiver', 'swClearingBrokerId',  'ONBBKLEB1',     True,  'requires overriding Private Clearing Broker'),
                     ('receiver', 'swPrivateFundId',        'ONBEULEA2',        True, 'requires overriding Private Fund LE'),
                     ('receiver', 'swExecutionVenueType',     'OffFacility',        True, "requires overriding Execution Venue" ),
                     ('receiver', 'swClearingBrokerId',  'ONBBKLEC1',     False,  ''),
                     ('receiver', 'swPrivateFundId',        'ONBEULEA1',        False, ''),
                     ('receiver', 'swExecutionVenueType',     'SEF',        False, ''),
                     ('sender', 'swClearingBrokerId',  'ONBBKLEB1',     True,  'requires overriding Private Clearing Broker'),
                     ('sender', 'swExecutionVenueType',     'OffFacility',        True, "requires overriding Execution Venue" ),
                     ('sender', 'swClearingBrokerId',  'ONBBKLEC2',     False,  ''),
                     ('sender', 'swExecutionVenueType',     'SEF',        False, '')])
    @gen_curried_tests(case=cases)
    def testSEFLockDownPrivate(self, case):
        whostr, privateattr, value, shouldfail, specifics = case
        who = self.receiver if whostr == 'receiver' else self.sender
        who.pd = PrivateData()
        setattr(who.pd, privateattr, value)
        with AssertAPIErrorIf(shouldfail, swig_pyapi.SWERR_InvalidDeal, specifics=specifics):
            CompleteBrokeredDeal(self.broker, self.sender, self.receiver,
                                    self.swbml_sef, override=overrideSWBML())

    @gen_curried_tests(changeNotional=[True, False])
    def testSEFLockDownNotional(self, changeNotional):
        def affirmWithSwdml(who, dvh, swdml):
            if who == self.receiver and changeNotional:
                swdml = SetValues(swdml, '//swml:notionalSchedule//swml:initialValue', 20000000)
            return swdml

        with AssertAPIErrorIf(changeNotional, swig_pyapi.SWERR_InvalidDeal, specifics="requires overriding Notional"):
            CompleteBrokeredDeal(self.broker, self.sender, self.receiver,
                                    self.swbml_sef, override=overrideSWBML(), affirmWithSwdml=affirmWithSwdml)

if __name__ == '__main__':
    PyAPITestProgram()
