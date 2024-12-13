from pyapi.util import *
from pyapi.swxml import *
from pyapi.deal import *
from EqSwapMatchingBase import TestEqSwapMatchingBase
from test_common import *

class DealTerminated(Exception):
    pass

pteMatchingEnabled = True

pteCases = [False]

class TestEqSwapMatching(TestEqSwapMatchingBase):

    if pteMatchingEnabled:
        pteCases.append(True)

    # Set True when it is known that this is the only test running
    standAloneMode = False

    community_id = 118
    users_config = {
        'ai_users': ['matcher'],
        'mcas': ['Equity Index Swap'],
    }
    users = {'matcher' : 'bankAdapi1',
             'affirmer': 'bankBdapi1'}

    def setUp(self):
        PyAPITestCase.setUp(self)
        self.matcher.SetCapability(swig_pyapi.SW_CAP_MATCHINFO_NOTIFICATIONS, 1)

    def tearDown(self):
        PyAPITestCase.tearDown(self)
        self.matcher.SetCapability(swig_pyapi.SW_CAP_MATCHINFO_NOTIFICATIONS, 0)

    party_a_payer_path = '{{sample_trades/valid/swdml/4.9/Equity_Index_Swap/EqSwapMatch_Party_A_Payer.xml.swdml.xml}}'
    party_a_receiver_path = '{{sample_trades/valid/swdml/4.9/Equity_Index_Swap/EqSwapMatch_Party_A_Receiver.xml.swdml.xml}}'
    xpath_initial = '//fpml:spreadSchedule/fpml:initialValue'
    change_initial = {xpath_initial: '0.001'}
    change_initial_2 = {xpath_initial: '0.002'}


    def _checkDealsMatched(self, affirm, match, surviving):
        self.assertEqual(surviving['sentBy'], self.affirmer)
        survivingSwml = Parse(self.affirmer.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, surviving['sender']))
        self.assertEqual(int(GetValue(survivingSwml, 'swReplacedTradeId')), match['dealId'])
        self.assertEqual(int(GetValue(survivingSwml, '//swml:swHeader/swml:tradeId')), affirm['dealId'])

    def _waitForMatchInfo(self, deal, expectedUpdates, pte=False, match=False):
        cs = 'Amended' if pte else 'New'
        if match:
            cs += '-Match'
        ntf = self.matcher.waitFor({'newState': SWDS_MatchInfo, 'contractState': cs,
                'dealId': deal['dealId'], 'matchUpdates': expectedUpdates})
        role = 'sender' if deal['sentBy'] == self.matcher else 'receiver'
        deal[role] = ntf['dvh']
        return ntf

    def _assertHibernated(self, dvh):
        swml = Parse(self.matcher.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, dvh))
        self.assertEqual(GetValue(swml, 'swHibernated'), 'true')

    def _matchUpdate(self, proxy, match, changes):
        def matchUpdate(who, dvh, **kwargs):
            swdml = self.matcher.DealGetSWDML(SWML_RECOMMENDED, match['sender'])
            swdml = CreateTradeXml(swdml, changes)
            match['sender'] = self.matcher.MatchUpdate(match['sender'], swdml, PrivateData(), '')
            self._matchUpdated = True
            return None
        return matchUpdate

    def _submitMatchProxy(self, pte=False, **kwargs):
        if pte:
            original = CompleteMatchProxyDeal(self.affirmer, self.matcher, self.party_a_receiver_path)
            return CompleteMatchProxyPostTradeEvent(self.affirmer, self.matcher,
                    original, self.party_a_receiver_path, submitOnly=True, **kwargs)
        else:
            return CompleteMatchProxyDeal(self.affirmer, self.matcher,
                    self.party_a_receiver_path, submitOnly=True, **kwargs)

    def testPrivateFail(self):
        affirm, match = CompleteMatchDeal(self.affirmer, self.matcher,
                self.party_a_receiver_path, overrideB=self.change_initial, submitOnly=True)
        with self.assertRaises(DealsNotMatched):
            CompleteSubmittedMatchDeal(self.affirmer, self.matcher, affirm, match)

    @gen_curried_tests(first_sender=['matcher', 'affirmer'])
    def testPrivateSuccess(self, first_sender):
        '''Matcher submits a deal that does not generate a proxy (matcher is the receiver);
        Affirmer submits reversed deal;
        Affirmer's deal goes to Done through private matching.
        Matcher's deal gets withdrawn.'''
        if first_sender == 'matcher':
            match, affirm = CompleteMatchDeal(self.matcher, self.affirmer, self.party_a_receiver_path, submitOnly=True)
        else:
            affirm, match = CompleteMatchDeal(self.affirmer, self.matcher, self.party_a_payer_path, submitOnly=True)
        surviving = CompleteSubmittedMatchDeal(self.affirmer, self.matcher, affirm, match)
        self._checkDealsMatched(affirm, match, surviving)

    def testBadProtocol(self):
        ''' Test that a matcher's deal that would normally generate a proxy trade will
        match against an existing affirmer's deal that has been submitted against protocol. '''
        # Affirmer submits a 'receive' swap - naughty. Then matcher submits a match.
        affirm, match = CompleteMatchDeal(self.affirmer, self.matcher, self.party_a_receiver_path, submitOnly=True)
        surviving = CompleteSubmittedMatchDeal(self.affirmer, self.matcher, affirm, match)
        # Check that the matched deal is the affirmer's.
        self._checkDealsMatched(affirm, match, surviving)

    @gen_curried_tests(pte=pteCases)
    def testProxySuccess(self, pte):
        ''' Matcher submits a deal that generates a proxy (matcher is the payer);
        Affirmer affirms the proxy deal;
        Proxy deal matches against the original match deal and goes to Done.
        Matcher's deal gets withdrawn.'''
        proxy, match = self._submitMatchProxy(pte)
        surviving = CompleteSubmittedMatchProxyDeal(self.affirmer, self.matcher, proxy, match)
        self._checkDealsMatched(proxy, match, surviving)

    @gen_curried_tests(pte=pteCases)
    def testProxyMatchAlloc(self, pte):
        ''' Test the 'happy path' with a deal containing allocations. Ensure that the
        allocation splits are created after the proxy and the original deal match
        and are released. '''
        proxy, match = self._submitMatchProxy(pte, allocations=[{}, {}])
        proxy = CompleteSubmittedMatchProxyDeal(self.affirmer, self.matcher, proxy, match)
        if pte:
            swml = self.affirmer.DealGetSWML(SWML_RECOMMENDED, proxy['sender'])
            dealId = int(GetValue(swml, 'swBaseTradeId'))
        else:
            dealId = proxy['dealId']

        senderStates = ['Sent', 'Done', 'Released']
        receiverStates = ['PickedUp', 'Done', 'Released']

        # The proxy deal is progressed to Allocated. For the original
        # deal, the affirmer released last, so the affirmer will send
        # the deal, and the matcher receive. For PTE, matcher will send.

        for who, newStateStrs in [(self.affirmer, receiverStates if pte else senderStates),
                                  (self.matcher, senderStates if pte else receiverStates),]:
            for newStateStr in newStateStrs:
                who.waitFor({'dealId': dealId, 'contractState': 'Allocated',
                             'newState': swig_pyapi.SWDS_DealUpdated, 'newStateStr': newStateStr})

        # Collect notifications from the two splits. Sender/receiver are reversed.
        for who, newStateStrs in [(self.affirmer, senderStates if pte else receiverStates),
                                  (self.matcher, receiverStates if pte else senderStates),]:
            for newStateStr in newStateStrs:
                who.waitFor({'swAllocatedParentTradeId': dealId, 'contractState': 'New-Allocation',
                             'newState': swig_pyapi.SWDS_DealUpdated, 'newStateStr': newStateStr})
                who.waitFor({'swAllocatedParentTradeId': dealId, 'contractState': 'New-Allocation',
                             'newState': swig_pyapi.SWDS_DealUpdated, 'newStateStr': newStateStr})

    def testProxyAfterUpdate(self):
        '''Matcher submits a deal that doesn't generate a proxy, then updates it to
        one that does.'''

        match = CompleteMatchDeal(self.matcher, self.affirmer, self.party_a_receiver_path, submitOneSideOnly=True)
        self._waitForMatchInfo(match, 'Alleged', match=True)

        # Matcher updates the deal
        # The deal is reversed so that it becomes a 'matcher pays' deal.
        swdml = self.matcher.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, match['sender'])
        swdml = ReverseDealReceiverPayer(swdml)
        # We also update the trade. We want to make sure we get a
        # proxy from the update, not the initial submission.
        swdml = CreateTradeXml(swdml, self.change_initial)
        match['sender'] = self.matcher.MatchUpdate(match['sender'], swdml, PrivateData(), '')
        self._waitForMatchInfo(match, 'AllegeUpdated', match=True)

        swml = self.matcher.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, match['sender'])
        proxyId = int(swxml.GetValue(swml, 'swLinkedId'))
        proxy = {'dealId': proxyId, 'majorVer': 1, 'sender': None, 'receiver': None, 'sentBy': self.affirmer}

        self._waitForMatchInfo(proxy, {'CptyAlleged', 'CptyAllegePulled'})
        surviving = CompleteSubmittedMatchProxyDeal(self.affirmer, self.matcher, proxy, match)
        # Check that the matched deal is the affirmer's.
        self._checkDealsMatched(proxy, match, surviving)

        swdml = Parse(self.affirmer.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, surviving['sender']))
        for key, value in self.change_initial.items():
            self.assertAlmostEqual(float(GetValue(swdml, key)), float(value))

    @gen_curried_tests(pte=pteCases)
    def testProxyPull(self, pte):
        '''Matcher submits a deal that generates a proxy, affirmer picks up, affirms
        with changes, pulls, affirms again with original data, match.'''

        old = {self.xpath_initial: '0.000'}

        self._hasPulled = False

        def affirmWithSwdml(who, dvh, swdml):
            return CreateTradeXml(swdml, self.change_initial)

        def afterAffirm(who, dvh, swdml, **kwargs):
            self._waitForMatchInfo(proxy, 'CptyAllegeUpdated', pte)
            if not self._hasPulled:
                dvh = who.DealPull(dvh)
                self._hasPulled = True
                self._waitForMatchInfo(proxy, 'CptyAllegePulled', pte)
                self._assertHibernated(proxy['receiver'])
                swdml = CreateTradeXml(swdml, old)
                dvh = who.DealAffirm(dvh, swdml, PrivateData(), '')
            return dvh

        proxy, match = self._submitMatchProxy(pte)
        surviving = CompleteSubmittedMatchProxyDeal(self.affirmer, self.matcher, proxy, match,
                affirmWithSwdml=affirmWithSwdml, afterAffirm=afterAffirm)

        swdml = Parse(self.affirmer.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, surviving['sender']))
        for key, value in old.items():
            self.assertAlmostEqual(float(GetValue(swdml, key)), float(value))

    @gen_curried_tests(pte=pteCases)
    def testProxyReject(self, pte):
        '''Matcher submits a deal that generates a proxy, affirmer rejects it.'''

        proxy, match = self._submitMatchProxy(pte)
        # The affirmer rejects the proxy, which causes the original match trade to be
        # pushed into hibernation. The affirmer has no further interest in the rejected
        # trade.
        proxy['sender'] = self.affirmer.waitFor({'dealId': proxy['dealId'],
                'newState': swig_pyapi.SWDS_PendingDirectDealWithMe})['dvh']
        proxy['sender'] = self.affirmer.DealReject(proxy['sender'], '')
        self._waitForMatchInfo(proxy, 'CptyAllegeWithdrawn', pte)
        self._waitForMatchInfo(match, 'AllegePushed', pte, match=True)

        self._assertHibernated(match['sender'])
        if not pte:
            self.matcher.MatchDelete(match['sender'])

    @gen_curried_tests(what=['proxyWithdraw', 'matchPull'],
                       where=['beforePickup', 'afterPickup', 'afterAffirm'])
    def testHibernation(self, what, where):
        '''Matcher submits a deal that generates a proxy, affirmer withdraws
        the proxy or matcher pulls the match deal.'''

        def affirmWithSwdml(who, dvh, swdml):
            return CreateTradeXml(swdml, self.change_initial)

        def proxyWithdraw(who, dvh, **kwargs):
            with AssertAPIErrorIf(where == 'beforePickup', swig_pyapi.SWERR_ActionUnavailable):
                dvh = who.DealWithdraw(dvh)
                self._waitForMatchInfo(proxy, 'CptyAllegeWithdrawn')
                self._waitForMatchInfo(match, 'AllegePushed', match=True)
                self._assertHibernated(match['sender'])
            raise DealTerminated()

        def matchPull(who, dvh, **kwargs):
            match['sender'] = self.matcher.MatchPull(match['sender'])
            self._waitForMatchInfo(proxy, 'CptyAllegeWithdrawn')
            self._waitForMatchInfo(match, 'AllegePulled', match=True)
            self._assertHibernated(match['sender'])
            newState = swig_pyapi.SWDS_Terminated if where == 'beforePickup' else SWDS_AwaitingAcknowledgement
            self.affirmer.waitFor({'dealId': proxy['dealId'], 'contractState': 'New',
                    'newState': newState, 'newStateStr': 'Withdrawn'})
            raise DealTerminated()

        kwargs = {where: proxyWithdraw if what == 'proxyWithdraw' else matchPull}

        proxy, match = self._submitMatchProxy()
        with self.assertRaises(DealTerminated):
            CompleteSubmittedMatchProxyDeal(self.affirmer, self.matcher, proxy, match,
                    affirmWithSwdml=affirmWithSwdml, **kwargs)
        # MWDEV-38347 Testing that we can de-hibernate a deal with an empty swdml
        if what == 'matchPull' and where == 'beforePickup':
            match['sender'] = self.matcher.MatchUpdate(match['sender'], '', PrivateData(), '')
            swml = Parse(self.matcher.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, match['sender']))
            self.assertEqual(HasNode(swml, 'swHibernated'), False)

    @gen_curried_tests(where=['beforePickup', 'afterPickup', 'afterAffirm'],
                       pte=pteCases)
    def testProxyMatchPush(self, where, pte):
        '''Matcher submits a deal that generates a proxy, matcher attempts
        to MatchPush the proxy, which will fail.'''

        def matcherPushProxy(who, dvh, **kwargs):
            with AssertAPIError(swig_pyapi.SWERR_ActionUnavailable):
                self.matcher.MatchPush(proxy['receiver'])
            return dvh
        kwargs = {where: matcherPushProxy}
        proxy, match = self._submitMatchProxy(pte)
        CompleteSubmittedMatchProxyDeal(self.affirmer, self.matcher, proxy, match, **kwargs)

    def testPrivateMatchPush(self):
        '''Affirmer submits a deal to the matcher. Matcher MatchPushes the deal;
        the deal is rejected.'''

        affirm = CompleteMatchDeal(self.affirmer, self.matcher, self.party_a_receiver_path, submitOneSideOnly=True)

        # Matcher will be notified
        self._waitForMatchInfo(affirm, 'CptyAlleged')
        affirm['receiver'] = self.matcher.MatchPush(affirm['receiver'])

        # Affirmer is notified of the reject and acknowledges
        affirm['sender'] = self.affirmer.waitFor({'dealId': affirm['dealId'], 'contractState': 'New',
                'newState': swig_pyapi.SWDS_AwaitingAcknowledgement, 'newStateStr': 'Withdrawn'})['dvh']
        affirm['sender'] = self.affirmer.waitFor({'dealId': affirm['dealId'], 'contractState': 'New',
                'newState': swig_pyapi.SWDS_DealUpdated, 'newStateStr': 'Cancelled'})['dvh']

        affirm['sender'] = self.affirmer.DealAcknowledge(affirm['sender'])
        affirm['sender'] = self.affirmer.waitFor({'dealId': affirm['dealId'], 'contractState': 'New',
                'newState': swig_pyapi.SWDS_DealUpdated, 'newStateStr': 'CancelAcknowledged'})['dvh']

        # Matcher is notified
        self._waitForMatchInfo(affirm, 'CptyAllegePushed')
        self._waitForMatchInfo(affirm, 'CptyAllegeWithdrawn')

    def testMatchDeleteBeforePickup(self):
        '''Matcher submits a deal that generates a proxy, and then MatchDeletes
        the match deal.'''

        proxy, match = self._submitMatchProxy()
        # Matcher deletes. The linked proxy will be withdrawn.
        self.matcher.MatchDelete(match['sender'])
        self._waitForMatchInfo(match, 'AllegeWithdrawn', match=True)
        self._waitForMatchInfo(proxy, 'CptyAllegeWithdrawn')
        # Get the affirmer's notification. The affirmer hasn't picked the deal up
        # so there's nothing more to be done.
        self.affirmer.waitFor({'dealId': proxy['dealId'],
                'newState': swig_pyapi.SWDS_Terminated, 'newStateStr': 'Withdrawn'})

    def testMatchDeleteAfterAffirm(self):
        '''Matcher submits a deal that generates a proxy, affirmer affirms the
        proxy with changes, matcher MatchDeletes the match deal.'''

        def affirmWithSwdml(who, dvh, swdml):
            return CreateTradeXml(swdml, self.change_initial)

        def afterAffirm(who, dvh, swdml, **kwargs):
            self._waitForMatchInfo(proxy, 'CptyAllegeUpdated')
            self.matcher.MatchDelete(match['sender'])
            self._waitForMatchInfo(match, 'AllegeWithdrawn', match=True)
            self._waitForMatchInfo(proxy, 'CptyAllegeWithdrawn')
            dvh = who.waitFor({'dealId': proxy['dealId'],
                               'newState': swig_pyapi.SWDS_AwaitingAcknowledgement})['dvh']
            dvh = who.waitFor({'dealId': proxy['dealId'],
                               'newState': swig_pyapi.SWDS_DealUpdated,
                               'newStateStr': 'Cancelled'})['dvh']
            dvh = who.DealAcknowledge(dvh)
            dvh = who.waitFor({'dealId': proxy['dealId'],
                               'newState':swig_pyapi.SWDS_DealUpdated,
                               'newStateStr': 'CancelAcknowledged'})['dvh']
            raise DealTerminated()

        proxy, match = self._submitMatchProxy()
        with self.assertRaises(DealTerminated):
            CompleteSubmittedMatchProxyDeal(self.affirmer, self.matcher, proxy, match,
                    affirmWithSwdml=affirmWithSwdml, afterAffirm=afterAffirm)

    @gen_curried_tests(where=['beforePickup', 'beforeAffirm'],
                       pte=pteCases)
    def testMatchUpdate(self, where, pte):
        '''Matcher submits a deal that generates a proxy, and then
        submits an update before the affirmer picks the proxy up, or
        before the affirmer affirms. Affirmer then affirms the updated
        deal.'''

        def updateMatch(who, dvh, **kwargs):
            self._matchUpdate(proxy, match, self.change_initial)(who, dvh, **kwargs)
            if where == 'beforePickup':
                newState, numNtfs = SWDS_PendingDirectDealWithMe, 2
            elif where == 'beforeAffirm':
                newState, numNtfs = SWDS_AwaitingMyAction, 1
            self._waitForMatchInfo(match, 'AllegeUpdated', pte, match=True)
            self._waitForMatchInfo(proxy, {'CptyAllegeUpdated', 'CptyAllegePulled'}, pte)
            for n in range(0, numNtfs):
                dvh = self.affirmer.waitFor({'newState': newState,
                                             'dealId': proxy['dealId']})['dvh']
            return dvh

        kwargs = {where: updateMatch}

        proxy, match = self._submitMatchProxy(pte)
        CompleteSubmittedMatchProxyDeal(self.affirmer, self.matcher, proxy, match, **kwargs)

    @gen_curried_tests(pte=pteCases)
    def testAffirmWithChangesMatcherUpdate(self, pte):
        '''Matcher submits a deal that generates a proxy, affirmer picks up the
        proxy, and affirms with changes. Matcher updates the match deal to be
        the same, match.'''

        self._matchUpdated = False

        def affirmWithSwdml(who, dvh, swdml):
            if self._matchUpdated:
                raise Exception("Shouldn't affirm twice")
            return CreateTradeXml(swdml, self.change_initial)

        def afterAffirm(who, dvh, swdml, **kwargs):
            if self._matchUpdated:
                return dvh
            self._matchUpdate(proxy, match, self.change_initial)(who, dvh, **kwargs)
            self._waitForMatchInfo(proxy, 'CptyAllegeUpdated', pte)
            return None # Skip to next turn for a new dvh

        proxy, match = self._submitMatchProxy(pte)
        CompleteSubmittedMatchProxyDeal(self.affirmer, self.matcher, proxy, match,
                affirmWithSwdml=affirmWithSwdml, afterAffirm=afterAffirm)

    @gen_curried_tests(pte=pteCases)
    def testAffirmWithChangesMatcherRevert(self, pte):
        '''Matcher submits a deal that generates a proxy, affirmer picks up the
        proxy, and affirms with changes. Matcher updates the match deal with
        no changes. This generates an affirm with changes for the affirmer.
        Affirmer affirms with no changes, match.'''

        self._matchUpdated = False

        def affirmWithSwdml(who, dvh, swdml):
            if not self._matchUpdated:
                return CreateTradeXml(swdml, self.change_initial)
            else:
                return '' # Second affirm with no changes

        def afterAffirm(who, dvh, swdml, **kwargs):
            if self._matchUpdated:
                return dvh
            self._matchUpdate(proxy, match, {})(who, dvh, **kwargs)
            self._waitForMatchInfo(proxy, 'CptyAllegeUpdated', pte)
            self._waitForMatchInfo(proxy, {'CptyAllegeUpdated', 'CptyAllegePulled'}, pte)
            self._waitForMatchInfo(match, 'AllegeUpdated', pte, match=True)
            return None # Skip to next turn for a new dvh

        proxy, match = self._submitMatchProxy(pte)
        CompleteSubmittedMatchProxyDeal(self.affirmer, self.matcher, proxy, match,
                affirmWithSwdml=affirmWithSwdml, afterAffirm=afterAffirm)

    @gen_curried_tests(pte=pteCases)
    def testAffirmWithChangesThenPull(self, pte):
        '''Matcher submits a deal that generates a proxy, affirmer picks up the
        proxy, affirms with changes, and pulls the deal back. Matcher updates
        with the same changes, no match (counterparty has control of the deal).
        Affirmer affirms with no changes, match.'''

        self._matchUpdated = False

        def affirmWithSwdml(who, dvh, swdml):
            if not self._matchUpdated:
                return CreateTradeXml(swdml, self.change_initial)
            else:
                return '' # Second affirm with no changes

        def afterAffirm(who, dvh, swdml, **kwargs):
            if self._matchUpdated:
                return dvh
            dvh = self.affirmer.DealPull(dvh)
            self._matchUpdate(proxy, match, self.change_initial)(who, dvh, **kwargs)
            self._waitForMatchInfo(proxy, 'CptyAllegeUpdated', pte)
            self._waitForMatchInfo(proxy, 'CptyAllegePulled', pte)
            self._waitForMatchInfo(match, 'AllegeUpdated', pte, match=True)
            self._assertHibernated(proxy['receiver'])
            self._matchUpdated = True
            return dvh # Stay at affirmer side - will affirm again with new dvh

        proxy, match = self._submitMatchProxy(pte)
        CompleteSubmittedMatchProxyDeal(self.affirmer, self.matcher, proxy, match,
                affirmWithSwdml=affirmWithSwdml, afterAffirm=afterAffirm)

    def testPrivateAffirmerPullAffirmWithChanges(self):
        '''Affirmer submits a deal to the matcher. Affirmer pulls and affirms again.'''

        affirm = CompleteMatchDeal(self.affirmer, self.matcher, self.party_a_payer_path, submitOneSideOnly=True)
        self.matcher.waitFor({'newState': SWDS_MatchInfo,
                'dealId': affirm['dealId'], 'matchUpdates': 'CptyAlleged'})

        affirm['sender'] = self.affirmer.DealPull(affirm['sender'])
        self._waitForMatchInfo(affirm, 'CptyAllegePulled')
        self._assertHibernated(affirm['receiver'])
        swdml = self.affirmer.DealGetSWDML(SWML_RECOMMENDED, affirm['sender'])
        swdml = CreateTradeXml(swdml, self.change_initial)
        affirm['sender'] = self.affirmer.DealAffirm(affirm['sender'], swdml, PrivateData(), '')
        self._waitForMatchInfo(affirm, 'CptyAllegeUpdated')

        affirm['sender'] = self.affirmer.DealWithdraw(affirm['sender'])
        self._waitForMatchInfo(affirm, 'CptyAllegeWithdrawn')

    def testSuggestMatch(self):
        # Matcher submits a deal that doesn't generate a proxy; affirmer submits
        # a deal that doesn't match. Matcher suggests affirmer's deal is updated.
        import os
        tradeRec = self.GetTrade(os.path.join('Equity_Index_Swap', 'EqSwapMatch_Party_A_Receiver.xml.swdml.xml'))
        tradePay = self.GetTrade(os.path.join('Equity_Index_Swap', 'EqSwapMatch_Party_A_Payer.xml.swdml.xml'))
        self.SuggestMatch(self.matcher, self.affirmer, tradePay, tradeRec)

    @disabled('Work in progress')
    def testProxyPostTradeEventNonQueueing(self):
        base = CompleteMatchProxyDeal(self.affirmer, self.matcher, self.party_a_receiver_path)

        pte_1_proxy, pte_1_match = CompleteMatchProxyPostTradeEvent(self.affirmer, self.matcher, base,
                self.party_a_receiver_path, override=self.change_initial, submitOnly=True)

        # Queueing not allowed for non-positional amendments.
        with AssertAPIError(swig_pyapi.SWERR_ActionUnavailable,
                specifics='Unable to amend. An amendment for the deal is already in progress.'):
            CompleteMatchProxyPostTradeEvent(self.affirmer, self.matcher, base,
                    self.party_a_receiver_path, override=self.change_initial_2)

        pte_1_proxy, base = CompleteSubmittedMatchProxyPostTradeEvent(self.affirmer, self.matcher,
                pte_1_proxy, pte_1_match, base)

        # Check base trade is amended.
        swdml = self.affirmer.DealGetSWDML(SWML_RECOMMENDED, base['sender'])
        self.assertEqual(GetValue(swdml, self.xpath_initial), self.change_initial[self.xpath_initial])

        # PTE 1 is Done, now we can send another PTE.
        pte_2, base = CompleteMatchProxyPostTradeEvent(self.affirmer, self.matcher, base,
                self.party_a_receiver_path, override=self.change_initial_2)

        # Check base trade is amended.
        swdml = self.affirmer.DealGetSWDML(SWML_RECOMMENDED, base['sender'])
        self.assertEqual(GetValue(swdml, self.xpath_initial), self.change_initial_2[self.xpath_initial])

    @disabled('Work in progress')
    def testProxyPostTradeEventQueueing(self):
        base = CompleteMatchProxyDeal(self.affirmer, self.matcher, self.party_a_receiver_path)
        swdml = self.affirmer.DealGetSWDML(SWML_RECOMMENDED, base['sender'])

        posChange1 = GeneratePositionChangeXML(swdml, amendmentType='Termination',
                 terminationType='Partial', numberOfUnits='10')
        posChange2 = GeneratePositionChangeXML(swdml, amendmentType='Termination',
                 terminationType='Partial', numberOfUnits='10',
                 newNumberOfUnits=int(GetValue(posChange1, 'newNumberOfUnits')) - 10)

        pte_1_proxy, pte_1_match = CompleteMatchProxyPostTradeEvent(self.affirmer, self.matcher, base,
                posChange1, completeFn=CompletePositionChange, submitOnly=True)

        # Both PTEs are non-full-termination position changes, so can be queued.
        pte_2_proxy, pte_2_match = CompleteMatchProxyPostTradeEvent(self.affirmer, self.matcher, base,
                posChange2, completeFn=CompletePositionChange, submitOnly=True)

        # But PTE 2 can't be processed before PTE 1 is Done.
        with AssertAPIError(swig_pyapi.SWERR_ActionUnavailable,
                specifics='Unable to amend. An amendment for the deal is already in progress.'):
            CompleteSubmittedMatchProxyPostTradeEvent(self.affirmer, self.matcher,
                    pte_2_proxy, pte_2_match, base)

        pte_1_proxy, base = CompleteSubmittedMatchProxyPostTradeEvent(
                self.affirmer, self.matcher, pte_1_proxy, pte_1_match, base)

        pte_2_proxy, base = CompleteSubmittedMatchProxyPostTradeEvent(
                self.affirmer, self.matcher, pte_2_proxy, pte_2_match, base)

        # Check base trade is amended.
        swdml = self.affirmer.DealGetSWDML(SWML_RECOMMENDED, base['sender'])
        self.assertEqual(GetValue(swdml, 'openUnits'), GetValue(posChange2, 'newNumberOfUnits'))

if __name__ == '__main__':
    PyAPITestProgram()
