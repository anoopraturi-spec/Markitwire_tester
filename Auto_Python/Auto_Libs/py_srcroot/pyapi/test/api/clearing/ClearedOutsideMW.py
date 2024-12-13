from swig_pyapi import *
from pyapi.util import *
from pyapi.swxml import *
from util import AddClearingInfo
from pyapi.deal import CompleteBrokeredDeal, CompleteDirectDeal
from pyapi.mwxml.mwswbTradeEventReportingDetails import *
from pyapi.mwxml.mwSinkQuery import *
from pyapi.mwxml.mwswbAllocations import *
from pyapi.mwxml.mwXMLObject import XMLObject
from uuid import uuid4
import random


def genUSI():
    my_list = random.sample(range(9), 7)
    prefix = "101"
    my_list = [str(w) for w in my_list]
    usi = prefix + "".join(my_list)
    return usi

class ClearingDetails(XMLObject):
    root = 'swClearingDetails'

    elements = ['swClearingStatus',
                'swClearingHouseTradeID',
                'swClearingHouseUpfrontFeeSettlementDate',
                'swClearingHousePreferredISIN',
                'swClearedTimestamp',
                'swClearedUSI',
                'swClearedUTI']


class TestBug37149(PyAPITestCase):

    users = {'broker'   : 'bug37149_broker',
             'receiverA': 'bug37149A',
             'receiverB': 'bug37149B'}

    clearingStates = ('SentForClearing', 'RegisteredForClearing')
    swbmlPath = '{{sample_trades/valid/swbml/4.2/SingleCurrencyInterestRateSwap/IRS_EUR_CoMW_SWBML_42.xml.swbml.xml}}'
    swdmlPath = '{{sample_trades/valid/swdml/4.2/SingleCurrencyInterestRateSwap/42fixednotional.xml.swdml.xml}}'

    def _makeClearedSWBML(self, swbml):
        swbml = SetValue(swbml, '//swml:swbTradeHeader/swml:swbClearingHouse/swml:partyId', 'ONBCHLEC1')
        #Comment out the reporting bits since we do not have the cleared reporting tags ready yet.
        #if HasNode(swbml, 'swbTradeEventReportingDetails'):
            #swbml = RemoveNode(swbml, 'swbTradeEventReportingDetails')

        #dfUSI = swbTradeEventReportingDetails(swbReportingRegimeInformation(swbUniqueTransactionId(swbIssuer=genUSI(),
                                              #swbTradeId=uuid.uuid4().hex.upper()),
                                              #swbJurisdiction='DoddFrank', swbObligatoryReporting='true'))

        #return ImportFragmentAfter(swbml, '//swml:swbStructuredTradeDetails', dfUSI, namespace='swml')
        return swbml

    def _makeClearedSWBMLAllocated(self, swbml):
        swbml = SetValue(swbml, '//swml:swbTradeHeader/swml:swbClearingHouse/swml:partyId', 'ONBCHLEC1')
        XMLInfo = SampleTradeInfo(swbml).populate()

        def _makeAllocation(amount):
            partyHRef = lambda party: {'href': XMLInfo.getPartyRef(party)}
            notional = allocatedNotional(XMLInfo.currency, amount)
            alloc = swbAllocation(notional, swbBrokerTradeId=GenerateNewBrokeredDealId())

            if XMLInfo.allocationsRequireStreamRefs:
                alloc.payerPartyReference, alloc.receiverPartyReference = partyHRef('A'), partyHRef('B')
                alloc.swbStreamReference = {'href': XMLInfo.hash + XMLInfo.streams[0]}
            else:
                alloc.buyerPartyReference, alloc.sellerPartyReference = partyHRef('A'), partyHRef('B')

            return alloc

        amount = int(XMLInfo.amount)
        allocs = swbAllocations(swbAllocation=[_makeAllocation(amount / 2), _makeAllocation(amount / 2)])
        return ImportFragmentAfter(swbml, '//swml:swbHeader', allocs, namespace='swml')

    def _makeClearedSWDML(self, swdml):
        swdml = AddClearingInfo(swdml, True, True, 'ONBCHLEC1')
        clearedOutside = '<swClearingOutsideMW>true</swClearingOutsideMW>'
        swdml = ImportFragmentAfter(swdml, 'swClearingHouse', clearedOutside, 'swml')
        clearedStatus = '<swClearingOutsideMWStatus>Cleared</swClearingOutsideMWStatus>'
        swdml = ImportFragmentAfter(swdml, 'swClearingOutsideMW', clearedStatus, 'swml')
        clearingDetails = ClearingDetails(swClearingStatus='Cleared',
                                          swClearingHouseTradeID='489078',
                                          swClearingHouseUpfrontFeeSettlementDate='2013-06-12',
                                          swClearingHousePreferredISIN='12345',
                                          swClearedTimestamp='2013-05-21T08:41:48Z')
                                          #swClearedUSI='1017777',
                                          #swClearedUTI='1013333')
        return ImportFragmentAfter(swdml, 'swClearingOutsideMWStatus', clearingDetails, 'swml')

    def _mungeFn(self, who, dvh, swdml):
        """ Change the ecomonics on affirm by changing the settlement date offset """

        swdml = SetValue(swdml, '//swml:swTradeHeader/swml:swContractualDefinitions', 'ISDA2000')
        return swdml

    def _CheckClearingNotifications(self, dealId, brokered_dealId=None, btId=None, isBrokered=False):
        '''Check broker clearing status notifications. Need to check CH gets no notifications'''

        if isBrokered and btId and brokered_dealId:
            for state in self.clearingStates:
                self.broker.waitFor({'dealId': brokered_dealId, 'brokerId': btId, 'newStateStr': state})

        for who in (self.receiverA, self.receiverB):
            for state in self.clearingStates:
                who.waitFor({'dealId': dealId, 'newStateStr': state})

    def _CheckClearingStatus(self, dealId, expectedContractState, expectedBookingState):
        '''Check query deal xml contains the Booking and Contract States we expect'''

        for who in (self.receiverA, self.receiverB):
            xml = Parse(who.QueryDeals(SinkQuery(tradeId=dealId)))
            for node, expectedState in (('swPrivateBookingState', expectedBookingState),
                                        ('swTradeStatus', expectedContractState)):
                self.assertEqual(GetValue(xml, '//SinkQueryRes/QueryRow/'  + node), expectedState)


    def testCoMWClearedSWBML(self):
        '''Check Brokered deals which are Cleared Outside MW are progressed to Released Clearing'''

        dvhs = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, self.swbmlPath, override=self._makeClearedSWBML)
        self._CheckClearingNotifications(dvhs['dealId'], brokered_dealId=dvhs['dealId'], btId=dvhs['brokerId'], isBrokered=True)
        self._CheckClearingStatus(dvhs['dealId'], 'Clearing', 'Released')

    def testCoMWClearedAllocatedSWBML(self):
        '''Check Brokered Allocated child deals which are Cleared Outside MW are progressed to Released Clearing'''

        dvhs = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, self.swbmlPath, override=self._makeClearedSWBMLAllocated)

        #Fetch the deal id of one of the allocated trades so we assert that it is in Released Cleared for Sides A and B
        allocationChildID = self.receiverA.waitFor({'productType':'IRS', 'contractState':'New-Allocation',
                                                    'newStateStr':'Released', 'swAllocatedParentTradeId': dvhs['dealId']})['dealId']
        self._CheckClearingNotifications(allocationChildID, brokered_dealId=dvhs['dealId'], btId=dvhs['brokerId'], isBrokered=True)
        self._CheckClearingStatus(allocationChildID, 'Clearing', 'Released')

    def testCoMWClearedSWDML(self):
        '''Check D2D deals which are Cleared Outside MW are progressed to Released Clearing'''

        dvhs = CompleteDirectDeal(self.receiverA, self.receiverB, self.swdmlPath, override=self._makeClearedSWDML)
        self._CheckClearingNotifications(dvhs['dealId'])
        self._CheckClearingStatus(dvhs['dealId'], 'Clearing', 'Released')

    def testNoBilateralChangesAllowedForCOMW(self):
        pass


if __name__ == "__main__":
    PyAPITestProgram()
