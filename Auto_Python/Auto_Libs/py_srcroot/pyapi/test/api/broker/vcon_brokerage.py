from swig_pyapi import *
from pyapi.util import *
from pyapi.swxml import *
from pyapi.deal import CompleteDirectDeal, CompleteBrokeredDeal
from test_common import *
from operator import attrgetter

class TestVCONBrokerage(PyAPITestCase):

    # VCON depends on participant attributes of parties and CH
    users = { 'broker' : 'bug45901broker',
              'receiverA' : 'bug45901dealer',
              'receiverB' : 'bug45901client' }

    # Cases when broker can try to resubmit
    swbml_path = '{{sample_trades/valid/swbml/4.2/SingleCurrencyInterestRateSwap/o_IRS_USD_IMPLIED_DIFF_FIRST_FIXING_SWBML_42.xml.swbml.xml}}'

    def _setVCONCH(self, xml, **kwargs):
        inf = SampleTradeInfo(xml).populate()
        simpletag = lambda name, value: '<%s>%s</%s>\n' % (name, value, name.split(' ')[0])
        tag = lambda name, value: simpletag(inf.getTagName(name), value)

        # Dealer cannot chat:
        xml = RemoveNode(xml, 'swbMessageText')

        # Set clearing data:
        ch = tag('ClearingHouse', '<partyId>ONBCHLED1</partyId><partyName>ONBchlegalentityD1</partyName>')
        if not HasNode(xml, inf.getTagName('TradeHeader')):
            xml = ImportFragmentBefore(xml, inf.getTagName('ProductTerm'),
                tag('TradeHeader', ''), namespace='swml')
        th = inf.getTagName('TradeHeader')
        data = [# tag name, value, brokered only
                ('ExternalInteropabilityId', 'uuidfrombroker123', False),
                ('InteropNettingString', 'nettingstringfrombroker123', False),
                ('AutoSendForClearing', 'true', False),
                ('ClientClearing', 'true', False),
                ch,
                ('ExecutingBroker href="partyA"', '', True),
                ('ClearingClient href="partyB"', '', True)]
        for item in data:
            if isinstance(item, tuple):
                if item[2] and inf.isSWDML:  # brokered only
                    continue
                item = tag(item[0], item[1])
            xml = ImportFragmentUnder(xml, th, item, namespace='swml')

        # Additional deal munging:
        if kwargs.get('override'):
            xml = CreateTradeXml(xml, kwargs['override'])

        return xml

    def _submitBrokeredVCON(self):
        swbml = self.readSrcFile(self.swbml_path[2:-2])
        swbml = self._setVCONCH(swbml)
        swbml = ReaddressBrokeredDeal(swbml, self.broker, self.receiverA, self.receiverB)
        swbml, broker_id = InstallNewBrokeredDealId(swbml)

        dvh = self.broker.SubmitNewBrokeredDeal(self.receiverA, self.receiverB, swbml)
        n = self.receiverA.waitFor({'brokerId': broker_id})
        return {'brokerId': broker_id, 'majorVer': 1, 'dealId': n['dealId'], 'receiverA': n['dvh'], 'swbml': swbml}

    @gen_curried_tests(actions=["EBReject", "EBAgreeClientReject"])
    def testVCONEBAndClientReject(self, actions):
        """EB and Client cannot reject in VCON flow"""
        deal = self._submitBrokeredVCON()

        if actions == "EBReject":
            self.assertAPIError(self.receiverA.DealRejectDK, (deal["receiverA"], "EB-Reject"), swig_pyapi.SWERR_ActionUnavailable)
        elif actions == "EBAgreeClientReject":
            dvh = self.receiverA.DealPickup(deal["receiverA"], PrivateData())
            dvh = self.receiverA.DealAcceptAffirm(dvh, PrivateData())
            dvh = self.receiverB.waitFor({"dealId": deal["dealId"], "newState":swig_pyapi.SWDS_PendingBrokeredDeal})["dvh"]
            self.assertAPIError(self.receiverB.DealRejectDK, (dvh, "Client-Reject"), swig_pyapi.SWERR_ActionUnavailable)

    @gen_curried_tests(actions=["BrokerWithdraw"])
    def testVCONBrokerResubmit(self, actions):
        """VCON broker withdraw and resubmit tests"""
        deal = self._submitBrokeredVCON()

        if actions == "BrokerWithdraw":
            self.broker.DealWithdraw(deal['brokerId'])

        # Broker gets notified of withdraw. They cannot resubmit, but can terminate
        self.broker.waitFor({'brokerId':deal['brokerId'], 'newState':swig_pyapi.SWDS_Withdrawn})['dvh']

        rXml = GetRecipientsXml([self.receiverA, self.receiverB])
        self.assertAPIError(self.broker.ReSubmitNewBrokeredDealEx, (rXml, deal['swbml']), swig_pyapi.SWERR_PermissionError)

        self.broker.DealTerminate(deal['brokerId'])
        self.broker.waitFor({'brokerId':deal['brokerId'], 'newState':swig_pyapi.SWDS_Terminated})

    def testVCONInvalidDeals(self):
        # Reversed receivers: "On a brokered deal Party A must be the EB, and Party B the client"
        CompleteBrokeredDeal_VCON = lambda *args, **kwargs: CompleteBrokeredDeal(*args,
            override=lambda xml: self._setVCONCH(xml, **kwargs))
        self.assertAPIError(CompleteBrokeredDeal_VCON, (self.broker, self.receiverB, self.receiverA, self.swbml_path),
                            swig_pyapi.SWERR_InvalidDeal, ex_check=lambda ex: 'Party A must be the EB' in ex.specifics)

        # Allocated/Allocations to follow: "This Client-Clearing deal should be using a VCON flow, but allocations are set."
        for toFollow in (False, True):
            def override(swbml):
                swbml = self._setVCONCH(swbml)
                if toFollow:
                    swbml = ImportFragmentBefore(swbml, 'swbStructuredTradeDetails', '<swbBlockTrade/>', namespace='swml')
                else:
                    swbml = MakeAllocationTradeXml(swbml, [{} for i in xrange(2)])
                return swbml
            with AssertAPIError(SWERR_InvalidDeal, specifics='allocations are set'):
                CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, self.swbml_path, override=override)

        # Chat message: An unexpected permission error has occurred [You cannot send a chat message to the counterparty(counterparties) at this time
        values = { 'swml:swbStructuredTradeDetails/swml:swbExtendedTradeDetails/swml:swbMessageText': 'TestChatMessage MWDEV-27040' }
        with AssertAPIError(SWERR_PermissionError):
            CompleteBrokeredDeal_VCON(self.broker, self.receiverA, self.receiverB, self.swbml_path, override=values)

    def testVCONBrokerage(self):
        """Test the VCON broker workflow"""
        deal = self._submitBrokeredVCON()

        # 2) Dealer(EB) attempts to accept: should err
        deal['receiverA'] = self.receiverA.DealPickup(deal['receiverA'], PrivateData())
        self.assertAPIError(self.receiverA.DealAccept, (deal['receiverA'], PrivateData()), swig_pyapi.SWERR_ActionUnavailable)

        # 3) Dealer(EB) accept/affirm(s) quietly: client gets the deal:
        deal['receiverA'] = self.receiverA.DealAcceptAffirm(deal['receiverA'], PrivateData())
        deal['receiverB'] = self.receiverB.waitFor({'dealId': deal['dealId'], 'newState':swig_pyapi.SWDS_PendingBrokeredDeal})['dvh']

        # Once the dealer accept/affirms, the broker cannot withdraw and VCON can't pull
        self.assertAPIError(self.broker.DealWithdraw, (deal['brokerId'], ), swig_pyapi.SWERR_PermissionError)
        self.assertAPIError(self.receiverA.DealPull, (deal['receiverA'], ), swig_pyapi.SWERR_ActionUnavailable)

        #Get the swml. Both receivers should have swExternalInteropabilityId and swInteropNettingString in swml.
        swmlA = Parse(self.receiverA.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['receiverA']))
        swmlB = Parse(self.receiverB.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['receiverB']))
        swdmlB = self.receiverB.GetSWDMLfromSWML(swmlB)
        for xpath, value in [('//swml:swExternalInteropabilityId', 'uuidfrombroker123'),
                             ('//swml:swInteropNettingString', 'nettingstringfrombroker123')]:
            self.assertEqual(GetValue(swmlA, xpath), value)
            self.assertEqual(GetValue(swmlB, xpath), value)

        # 4) Client accepts: it needs to accept before it can add allocations, but needs a CB
        deal['receiverB'] = self.receiverB.DealPickup(deal['receiverB'], PrivateData())
        pd = PrivateData(swClearingBrokerId='ONBBKLEA1', swPrivateFundId='ONBEULEF1')
        deal['receiverB'] = self.receiverB.DealAccept(deal['receiverB'], pd)

        # At this point something like CME_brokerage or CME_clearing should be run! to make sure
        # everything else works as expected. Maybe leave python team to this?
        # Adding happy path for integration purposes

        deal['receiverB'] = self.receiverB.waitFor({'dealId': deal['dealId'], 'newState': swig_pyapi.SWDS_DealUpdated,
                                        'newStateStr': 'AcceptedWithThirdParty'})['dvh']
        deal['receiverB'] = self.receiverB.waitFor({'dealId': deal['dealId'], 'newState': swig_pyapi.SWDS_AwaitingMyAction})['dvh']

        # 5) Client adds allocations and affirms with swdml
        swdml = MakeAllocationTradeXml(swdmlB, [{'cb': 'ONBBKLEA1'}]*2)
        deal['receiverB'] = self.receiverB.DealAffirm(deal['receiverB'], swdml, PrivateData(), "")

        # MWDEV-25098 EB does not need to affirm splits, so deal goes to done
        deal['receiverA'] = self.receiverA.waitFor({'dealId': deal['dealId'], 'newState':swig_pyapi.SWDS_AffirmedDeal})['dvh']
        self.receiverA.DealRelease(deal['receiverA'], PrivateData())

    def testVCONWithoutBrokerage(self):
        sender, receiver = attrgetter('receiverA', 'receiverB')(self)

        # Submit with chat: "An unexpected permission error has occurred [You cannot send a chat message to the counterparty(counterparties) at this time]
        path = 'sample_trades/valid/swdml/3.0/SingleCurrencyInterestRateSwap/USD_IMM_MAR.xml.swdml.xml'
        CompleteDirectDeal_VCON = lambda *args: CompleteDirectDeal(*args, override=self._setVCONCH)
        self.assertAPIError(CompleteDirectDeal_VCON, (sender, receiver, '{{'+path+'}}'), swig_pyapi.SWERR_PermissionError,
                            ex_check = lambda ex: "You cannot send a chat message" in ex.specifics)

        # Submit with no chat. Sender cannot pull or chat following submit
        deal = {}
        swdml = ReaddressDirectDeal(self.parseSrcFile(path), sender, receiver)
        swdml = self._setVCONCH(swdml)
        deal['sender'] = sender.SubmitNewDirectDeal(swdml, PrivateData(), receiver, "")
        deal['dealId'] = sender.DealGetIDVersionsAndSide(deal['sender'])[0]

        self.assertAPIError(sender.DealSendChatMessage, (deal['sender'], 'Cant send chat', ), swig_pyapi.SWERR_ActionUnavailable)
        self.assertAPIError(sender.DealPull, (deal['sender'], ), swig_pyapi.SWERR_ActionUnavailable)

        # Receiver picks up the deal, sender is notified
        deal['receiver'] = receiver.DealPickup(receiver.waitFor({'dealId': deal['dealId']})['dvh'], PrivateData())
        deal['sender'] = sender.waitFor({'dealId': deal['dealId'], 'newState':swig_pyapi.SWDS_AwaitingCptyAction})['dvh']

        # Client must be able to chat to VCON dealer, but dealer cannot chat back
        deal['receiver'] = receiver.DealSendChatMessage(deal['receiver'], 'Can send chat')
        deal['sender'] = sender.waitFor({'dealId': deal['dealId'], 'newState':swig_pyapi.SWDS_AwaitingCptyAction})['dvh']
        self.assertAPIError(sender.DealSendChatMessage, (deal['sender'], 'Cant send chat', ), swig_pyapi.SWERR_ActionUnavailable)

        # Receiver affirms with allocation data
        swdml = MakeAllocationTradeXml(swdml, [{'cb': 'ONBBKLEA1'}]*2)
        swdml = ReaddressDirectDeal(swdml, sender, receiver, thirdParty=receiver, thirdPartyLE='ONBEULEF1')
        deal['receiver'] = receiver.DealAffirm(deal['receiver'], swdml, PrivateData(), 'should be ok')

        # MWDEV-25098 EB does not need to affirm splits, so deal goes to done
        deal['sender'] = sender.waitFor({'dealId': deal['dealId'], 'newState':swig_pyapi.SWDS_AffirmedDeal})['dvh']

        # MWDEV-26953 Check allocations splits
        allocs = EvalXPath(sender.DealGetSWML(swig_pyapi.SWML_4_2, deal['sender']), '//swml:swAllocation')
        self.assertEqual(len(allocs), 2)
        ALLOC_SPLIT_AMOUNT = '40000000'
        for alloc in allocs:
            self.assertEqual(GetValue(alloc, 'fpml:allocatedNotional/fpml:amount'), ALLOC_SPLIT_AMOUNT)

        # VCON dealer still cannot chat
        self.assertAPIError(sender.DealSendChatMessage, (deal['sender'], 'Cant send chat', ), swig_pyapi.SWERR_ActionUnavailable)
        sender.DealRelease(deal['sender'], PrivateData())

if __name__ == "__main__":
    PyAPITestProgram()
