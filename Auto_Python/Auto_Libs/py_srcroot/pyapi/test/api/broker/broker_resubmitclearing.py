import copy
from swig_pyapi import *
from pyapi.util import *
from pyapi.deal import *
from pyapi.swxml import *
from pyapi.mwxml.mwswbTradeHeader import *
from pyapi.mwxml.mwSCML import *
from pyapi.mwxml.mwBrokerUpdate import *
from pyapi.deal import CompleteBilateralClearingDeal
from pyapi.mwxml.mwSinkUpdate import *
from pyapi.mwxml.mwSCML import *
from test_common import *

sample_path = "{{sample_trades/valid/swbml/4.2/SingleCurrencyInterestRateSwap/o_IRS_USD_EOM_SWBML_42.xml.swbml.xml}}"

class TestBrokerResubmitToClearing(PyAPITestCase):

    users = { 'broker' : 'brokerresubmit1',
                   'broker2': 'brokerresubmit2',
                   'receiverA' : 'MWDEV38008A',
                   'receiverB' : 'MWDEV38008B',
                   'clearer' : 'ONBCHMWDEV38008'
            }

    def override(self, swbml):
        #adding the CH and set AutoSendForClearing to true.
        details = swbTradeHeader(
            swbClearingHouse(partyId='ONBCHLEC1', partyName='Chicago Mercantile Exchange'),
            swbAutoSendForClearing='true', swbClientClearing='false')
        beforeNode = '//swml:swbProductTerm' if HasNode(swbml, 'swbProductTerm') else '//swml:swbMessageText'
        swbml = ImportFragmentBefore(swbml, beforeNode, details, namespace='swml')
        return swbml

    def waitForChild(self, deal):
        return self.receiverA.waitFor({'productType':'IRS', 'contractState': 'New-Allocation',
                                    'newStateStr': 'Released', 'swAllocatedParentTradeId': deal['dealId']})

    def getBrokerResubmitXML(self, brokerid, child_id):
        rxml = BrokerUpdate(Action = "ResubmitToClearing" )
        if child_id > 0:
            rxml.Allocation = Allocation(TradeId=child_id)
        return rxml

    def brokersWaitForClearingStatusNotification(self, deal_id, newStateStr):
        self.broker.waitFor({'dealId': deal_id, 'newStateStr': newStateStr})
        self.broker2.waitFor({'dealId': deal_id, 'newStateStr': newStateStr})

    @gen_curried_tests(allocs = [[], [{}, {}, {}]])
    def testBrokerResubmission(self, allocs):
        deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, sample_path, override=self.override, allocations=allocs)
        deal_id = deal['dealId']
        brokerid = deal['brokerId']
        child_id = 0

        if allocs:
            child_id = self.waitForChild(deal)['dealId']

        dvh_ch = self.clearer.waitFor({'dealId': child_id if child_id > 0 else deal_id, 'newStateStr': 'SentForClearing'})['dvh']
        #remember brokers always receive notifications for the block trade
        self.brokersWaitForClearingStatusNotification(deal_id, 'SentForClearing')

        resubmitXML = self.getBrokerResubmitXML(brokerid, child_id)
        #when brokers try to resubmit, it fails cos the trade is in clearing house.
        with AssertAPIError(swig_pyapi.SWERR_ActionUnavailable, specifics='can only be resubmitted to clearing if it is in clearing withdrawn state'):
            self.broker.DealUpdate(brokerid, resubmitXML)
            self.broker2.DealUpdate(brokerid, resubmitXML)

        #CH rejects the trade
        clearing_xml = SCML(Reject(), MatchingServiceTradeReference=child_id if child_id > 0 else deal_id)
        self.clearer.DealUpdateClearingEx(dvh_ch, clearing_xml)
        self.brokersWaitForClearingStatusNotification(deal_id, 'RejectedForClearing')
        #after receiving clearing status notification, brokers will be able resubmit as the trade is in clearing withdrawn state.

        #when broker2 resubmits, it fails as he is not the initiator of the trade.
        with AssertAPIError(swig_pyapi.SWERR_PermissionError, specifics='Broker must be the initiator of the trade to resubmit to clearing'):
            self.broker2.DealUpdate(brokerid, resubmitXML)

        #broker resubmits, it succeeds
        self.broker.DealUpdate(brokerid, resubmitXML)

        #CH should now receive the trade again.
        dvh_ch = self.clearer.waitFor({'dealId': child_id if child_id > 0 else deal_id, 'newStateStr': 'SentForClearing', 'majorVer': 3})['dvh']
        self.brokersWaitForClearingStatusNotification(deal_id, 'SentForClearing')

        #CH rejects one more time.
        self.clearer.DealUpdateClearingEx(dvh_ch, clearing_xml)
        self.brokersWaitForClearingStatusNotification(deal_id, 'RejectedForClearing')

        #bi-amend trade
        dvh_recA = self.receiverA.waitFor({'dealId': child_id, 'majorVer': 3, 'newStateStr': 'RejectedForClearing'})['dvh'] if allocs else deal['receiverA']
        swdml = self.receiverA.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, dvh_recA)
        swdml = SetValues(swdml, '//fpml:fixedRateSchedule//fpml:initialValue', "0.04")
        CompleteAmendment(self.receiverA, self.receiverB, dvh_recA, swdml)

        #CH rejects one more time
        dvh_ch = self.clearer.waitFor({'dealId': child_id if child_id > 0 else deal_id, 'newStateStr': 'SentForClearing', 'majorVer': 5})['dvh']
        self.brokersWaitForClearingStatusNotification(deal_id, 'SentForClearing')
        self.clearer.DealUpdateClearingEx(dvh_ch, clearing_xml)
        self.brokersWaitForClearingStatusNotification(deal_id, 'RejectedForClearing')

        #broker tries to resubmit and get error "Only trade in major version 1 can be resubmitted to clearing by broker."
        resubmitXML = self.getBrokerResubmitXML(brokerid, child_id)
        #when brokers try to resubmit, it fails cos the trade is in clearing house.
        with AssertAPIError(swig_pyapi.SWERR_ActionUnavailable, specifics='Only trades in major version 1 can be resubmitted to clearing by broker'):
            self.broker.DealUpdate(brokerid, resubmitXML)

if __name__ == "__main__":
    PyAPITestProgram()
