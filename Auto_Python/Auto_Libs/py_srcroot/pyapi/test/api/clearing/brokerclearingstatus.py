"""Tests broker receives correct clearing status notifications"""

from pyapi.util import PyAPITestCase, PyAPITestProgram
from swig_pyapi import FpML_4_2, SWX_Clearing, SWERR_InvalidXML
from pyapi.deal import CompleteBrokeredDeal, CompleteTrilateralBrokeredDeal
from pyapi.swxml import EvalXPath, Parse, GetValue, RemoveNode, ImportFragmentBefore, MakeAllocationTradeXml
from pyapi.mwxml.mwSCML import *
from pyapi.mwxml.mwSinkUpdate import *
from pyapi.mwxml.mwBrokerClearingStatusQuery import *
from pyapi.mwxml.mwswbTradeHeader import *

class TestBrokerClearingStatusUpdates(PyAPITestCase):

    users = { 'broker':    'bug44320_broker',
              'receiverA': 'bug44320A',
              'receiverB': 'bug44320B',
              'endUser':   'bug44320C',
              'clearer':   'bug44320ch' }

    path = '{{sample_trades/valid/swbml/4.2/SingleCurrencyInterestRateSwap/o_IRS_GBP_2M_START_DATE_MONTH_END_SWBML_42.xml.swbml.xml}}'

    def _CheckClearingStatusXML(self, dealId, brokered_dealId, btId, expectedState):
        """Check broker clearing status xml contains some values we expect"""
        # Broker gets Clearing Status XML
        bcsXML = self.broker.GetBrokerClearingStatus(BrokerClearingStatusQuery(tradeId=brokered_dealId))

        # Ensure we only get the deal we asked for
        nodes = EvalXPath(bcsXML, "//BrokerClearingStatusXML/Deal")

        self.assertEqual(len(nodes), 1)
        self.assertEqual(GetValue(nodes[0], "./MarkitWireTradeId"), str(brokered_dealId))
        self.assertEqual(GetValue(nodes[0],"./BrokerTradeId"), btId)

        # Move to the deal in question
        nodes = EvalXPath(nodes[0], "//*[MarkitWireTradeId='%s']" % dealId)
        self.assertEqual(len(nodes), 1)

        # Check each path passed is as exepcted
        self.assertEqual(GetValue(nodes[0], 'Clearing/ClearingState'), expectedState)
        self.assertEqual(GetValue(nodes[0], 'Clearing/ClearingHouseId'), 'ONBCHLEA1')

    def _CheckClearingNotifications(self, partyA, dvhA, partyB, dealId, brokered_dealId, btId):
        """Check broker clearing status notifications"""

        # 'SentForClearing' should be sent to dealers, clearer(twice), AND the originating broker (on the brokered trade)
        self.broker.waitFor({'dealId': brokered_dealId, 'brokerId': btId, 'newStateStr': 'SentForClearing'})
        for who in (partyA, partyB, self.clearer, self.clearer):
            dvh = who.waitFor({'dealId': dealId, 'newStateStr': 'SentForClearing'})['dvh']

        # Check the bcs xml
        self._CheckClearingStatusXML(dealId, brokered_dealId, btId, 'Pending')

        # Check broker field present and correct in ClearingXML
        clearingXML = Parse(self.clearer.DealGetXML(dvh, FpML_4_2, SWX_Clearing))
        self.assertEqual(GetValue(clearingXML, 'swExecutionSource'), self.broker.participantId)

        # Update the deal status - 'UpdatedForClearing' should be sent to dealers AND the originating broker (on the brokered trade)
        dvh = self.clearer.DealUpdate(dvh, SCML(StatusUpdate(ClearingServiceTradeReference="updated_ref",
                                                             ClearingServiceStatusUpdate="this is a status update"),
                                                MatchingServiceTradeReference=dealId))

        self.broker.waitFor({'dealId': brokered_dealId, 'brokerId': btId, 'newStateStr': 'UpdatedForClearing'})
        partyA.waitFor({'dealId': dealId, 'newStateStr': 'UpdatedForClearing'})
        partyB.waitFor({'dealId': dealId, 'newStateStr': 'UpdatedForClearing'})

        # Reject the deal from clearing - 'RejectedForClearing' should be sent to dealers AND the originating broker (on the brokered trade)
        self.clearer.DealUpdate(dvh, SCML(Reject(), MatchingServiceTradeReference=dealId))

        self.broker.waitFor({'dealId': brokered_dealId, 'brokerId': btId, 'newStateStr': 'RejectedForClearing'})
        partyA.waitFor({'dealId': dealId, 'newStateStr': 'RejectedForClearing'})
        partyB.waitFor({'dealId': dealId, 'newStateStr': 'RejectedForClearing'})

        # Check the bcs xml
        self._CheckClearingStatusXML(dealId, brokered_dealId, btId, 'Withdrawn')

        # Have one of the parties uniamend the deal to send it to clearing again
        # partyA updates the latest version of major 1
        partyA.DealUpdate(dvhA, SinkUpdate(swPrivateData(swPrivateTradeId='retry')))

        # 'SentForClearing' should be sent to dealers, clearer, AND the originating broker
        self.broker.waitFor({'dealId': brokered_dealId, 'brokerId': btId, 'newStateStr': 'SentForClearing'})
        partyA.waitFor({'dealId': dealId, 'newStateStr': 'SentForClearing'})
        partyB.waitFor({'dealId': dealId, 'newStateStr': 'SentForClearing'})
        dvh = self.clearer.waitFor({'dealId': dealId, 'newStateStr': 'SentForClearing'})['dvh']

        # Check the bcs xml
        self._CheckClearingStatusXML(dealId, brokered_dealId, btId, 'Pending')

        # Check broker field present and correct in ClearingXML
        clearingXML = Parse(self.clearer.DealGetXML(dvh, FpML_4_2, SWX_Clearing))
        self.assertEqual(GetValue(clearingXML, 'swExecutionSource'), self.broker.participantId)


        # Update the deal status - 'UpdatedForClearing' should be sent to dealers AND the originating broker (on the brokered trade)
        dvh = self.clearer.DealUpdate(dvh, SCML(StatusUpdate(ClearingServiceTradeReference="updated_ref_2",
                                                             ClearingServiceStatusUpdate="this is a another status update"),
                                                MatchingServiceTradeReference=dealId))

        self.broker.waitFor({'dealId': brokered_dealId, 'brokerId': btId, 'newStateStr': 'UpdatedForClearing'})
        partyA.waitFor({'dealId': dealId, 'newStateStr': 'UpdatedForClearing'})
        partyB.waitFor({'dealId': dealId, 'newStateStr': 'UpdatedForClearing'})

        # Accept-Clear the deal - 'RegisteredForClearing' should be sent to dealers AND the originating broker (on the brokered trade)

        self.clearer.DealUpdate(dvh, SCML(Accept(LchMatchedTradeReference=dealId), MatchingServiceTradeReference=dealId))

        self.broker.waitFor({'dealId': brokered_dealId, 'brokerId': btId, 'newStateStr': 'RegisteredForClearing'})
        partyA.waitFor({'dealId': dealId, 'newStateStr': 'RegisteredForClearing'})
        partyB.waitFor({'dealId': dealId, 'newStateStr': 'RegisteredForClearing'})

        # Check the bcs xml
        self._CheckClearingStatusXML(dealId, brokered_dealId, btId, 'Released')

    def SetAutoClearing(self, swbml, autoClear=True):
        hdr = swbTradeHeader(swbClearingHouse('ONBCHLEA1'),swbAutoSendForClearing=autoClear,
                             swbExecutingBroker={'href':'partyA'}, swbClearingClient={'href':'partyB'})
        return ImportFragmentBefore(RemoveNode(swbml, 'swbTradeHeader'), '//swml:swbProductTerm' , hdr, namespace='swml')

    # THE TESTS
    def testBrokerD2DNotifications(self):
        """Brokered D2D trade goes through clearing actions, broker is notified"""
        deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, self.path, override=self.SetAutoClearing)
        # Deal is swAutoSendForClearing=True so clears automatically
        self._CheckClearingNotifications(self.receiverA, deal['receiverA'], self.receiverB, deal['dealId'], deal['dealId'], deal['brokerId'])

    def testBrokerAllocNotifications(self):
        """Brokered D2D Allocated child trades go through clearing actions, broker gets notified"""
        override = lambda swbml: MakeAllocationTradeXml(self.SetAutoClearing(swbml), [{},{}])
        deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, self.path, override=override)
        # Wait for allocations to be released
        child = self.receiverB.waitFor({'productType':'IRS', 'contractState':'New-Allocation',
                                        'newStateStr':'Released', 'swAllocatedParentTradeId': deal['dealId']})
        dvhA = self.receiverA.waitFor({'dealId':child['dealId'], 'newStateStr': 'Released'})['dvh']
        # Deal is swAutoSendForClearing=True so clears automatically
        self._CheckClearingNotifications(self.receiverA, dvhA, self.receiverB, child['dealId'], deal['dealId'], deal['brokerId'])

    def testBrokerPBNotifications(self):
        """Brokered PB child trades go through clearing actions"""
        execBroker, endUser, primeBroker = (self.receiverA, self.endUser, self.receiverB)
        override = lambda swbml: self.SetAutoClearing(swbml, False)
        deals = CompleteTrilateralBrokeredDeal(self.broker, execBroker, endUser, primeBroker, self.path, override=override)
        pbDeal, ebDeal, euDeal = deals['parent'], deals['ebchild'], deals['euchild']
        # Broker gets clearing notifications on original trade as children are cleared
        for who, party, deal in [(execBroker, 'execBroker', ebDeal), (endUser, 'endUser', euDeal)]:
            updateXml = SinkUpdate(swPrivateData(swSendForClearing=True))
            if party == 'endUser':
                updateXml.swPrivateData.swClearingHouseId='ONBCHLEA1'
            primeBroker.DealUpdate(deal['primeBroker'], updateXml, retryWithLatest=True)
            dvh = who.DealUpdate(deal[party], updateXml, retryWithLatest=True)
            self._CheckClearingNotifications(who, dvh, primeBroker, deal['dealId'], pbDeal['dealId'], pbDeal['brokerId'])

    def testWellFormedQuery(self):
        # SW_GetBrokerClearingStatus
        # Invalid XML which should have brokeredId in it as tradeId
        self.assertAPIError(self.broker.GetBrokerClearingStatus,
                            ("<BrokerClearingStatusQuery><tradeId></tradeId></BrokerClearingStatusQuery>",),
                            SWERR_InvalidXML)

    def testNoResults(self):
        #
        # A query returning no results should not produce an error.
        #
        self.broker.GetBrokerClearingStatus(
            "<BrokerClearingStatusQuery><tradeId>00000000</tradeId></BrokerClearingStatusQuery>")

    def testXMLDecl(self):
        #
        # A query returning no results should not produce an error.
        #
        self.broker.GetBrokerClearingStatus(
            "<?xml version='1.0'?><BrokerClearingStatusQuery><tradeId>00000000</tradeId></BrokerClearingStatusQuery>")

    def testXMLWithDTD(self):
        #
        # A query returning no results should not produce an error.
        #
        self.broker.GetBrokerClearingStatus(
            """<?xml version='1.0'?>
<!DOCTYPE BrokerClearingStatusQuery SYSTEM "BrokerClearingStatusQuery.dtd">
<BrokerClearingStatusQuery><tradeId>00000000</tradeId></BrokerClearingStatusQuery>""")


    def testBrokerPBAllocNotifications(self):
        """Brokered PB-Allocated child trades go through clearing actions"""
        execBroker, endUser, primeBroker = (self.receiverA, self.endUser, self.receiverB)
        allocs = [{'payerLE':'ONBBKLEC1', 'receiverLE':'ONBBKLEB1'}] * 2
        override = lambda swbml: MakeAllocationTradeXml(self.SetAutoClearing(swbml, False), allocs)
        deals = CompleteTrilateralBrokeredDeal(self.broker, execBroker, endUser, primeBroker, self.path, override=override)
        pbDeal, ebDeal, euDeal = deals['parent'], deals['ebchild'], deals['euchild']

        # Broker gets clearing notifications on original trade as EB-PB deal is cleared
        updateXml = SinkUpdate(swPrivateData(swSendForClearing=True))
        primeBroker.DealUpdate(ebDeal['primeBroker'], updateXml, retryWithLatest=True)
        dvh = execBroker.DealUpdate(ebDeal['execBroker'], updateXml, retryWithLatest=True)
        self._CheckClearingNotifications(execBroker, dvh, primeBroker,  ebDeal['dealId'], pbDeal['dealId'], pbDeal['brokerId'])

        # EU and PB wait for the allocation children be be released.
        child = endUser.waitFor({'productType':'IRS', 'contractState':'New-Allocation',
                                 'newStateStr':'Released', 'swAllocatedParentTradeId': euDeal['dealId']})
        dvhA = child['dvh']
        child = primeBroker.waitFor({'dealId':child['dealId'], 'contractState':'New-Allocation', 'newStateStr':'Released'})

        # Broker gets clearing notifications on original trade as EU-PB allocation child is cleared
        updateXml = SinkUpdate(swPrivateData(swSendForClearing=True, swClearingHouseId='ONBCHLEA1'))
        primeBroker.DealUpdate(child['dvh'], updateXml, retryWithLatest=True)
        dvhA = endUser.DealUpdate(dvhA, updateXml, retryWithLatest=True)
        self._CheckClearingNotifications(endUser, dvhA, primeBroker, child['dealId'], pbDeal['dealId'], pbDeal['brokerId'])

if __name__ == '__main__':
    PyAPITestProgram()
