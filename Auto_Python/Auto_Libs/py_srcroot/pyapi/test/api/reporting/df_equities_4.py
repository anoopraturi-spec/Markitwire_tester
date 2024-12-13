"""API test script for matching reporting workflows """

from reporting_base import *
from equities_base import *
from df_equities_1 import cases
from pyapi.test.api.matching.EqSwapMatchingBase import TestEqSwapMatchingBase
from pyapi.deal import CompleteMatchDeal, CompleteSubmittedMatchDeal, CompleteMatchAmendmentDeal
from pyapi.swxml import Parse, SetValue, RemoveNode, CreateTradeXml
from rates_gtr_10 import doTestESMAFields

def GetLatestDVH(session, dealId, major=swig_pyapi.SWS_LATESTVERSION):
    return session.DealGetVersionHandle(dealId, major,
                                        swig_pyapi.SWS_LATESTVERSION,
                                        swig_pyapi.SWS_MYSIDE)

class TestEquitiesDF_4(EquitiesReportingBase, TestEqSwapMatchingBase):

    community_id = 10
    users_config = {
        'ai_users': ['sender_ai', 'receiver_ai'],
        'mcas': ['Equity Index Swap'],
        'equities_reporting_les': True,
    }

    users = { 'sender':      'bankAdapi1',
              'receiver':    'bankBdapi1',
              'sender_ai':   'bankAdapi2',
              'receiver_ai': 'bankBdapi2' }

    pathRec = '{{sample_trades/valid/swdml/4.9/Equity_Index_Swap/EIS_2004_SnP500_USDSett.xml.swdml.xml}}'
    pathPay = '{{sample_trades/valid/swdml/4.9/Equity_Index_Swap/EIS_2004_SnP500_USDSett_Pay.xml.swdml.xml}}'

    # Set True when it is known that this is the only test running
    standAloneMode = False

    @gen_curried_tests(case=cases)
    def testPrivateMatching(self, case):
        """ Test that a private matching deals produce the expected reports for all LE combinations"""

        self.sender.bic, self.receiver_ai.bic, isReported = case
        self.setRCP(self.sender, self.receiver_ai)

        with SetDFData(self, rt='Yes if RCP', pet='Yes if RCP', conf='Yes if RCP', voluntary=True, pfe=True, everyESMA='Yes if ESMA'):
            deal, ai_deal = CompleteMatchDeal(self.sender, self.receiver_ai, self.pathRec, **self.extArgs({'submitOnly': True}))
            deal = CompleteSubmittedMatchDeal(self.sender, self.receiver_ai, deal, ai_deal)

            # For DF, we expect RT|PET|CONF NEW TRADE for the surviving PI trade. If B is
            # a voluntary reporter, there will be no initial RT but they will PET|CONF
            # report the deal. If A is the reporting party, they will RT on submit as well
            # as done, so we expect 2 RT's in that case.
            for who in (self.sender, self.receiver_ai):
                expected = ['NTR','NTR'] if who.reporting and who == self.sender else ['NTR'] if who.reporting else []
                self.assertDFReportingState(who, deal['dealId'], expected, 'RT')
                expected = ['NTR'] if who.reporting or who.voluntary else []
                for rt in ('PET', 'CONF'):
                    self.assertDFReportingState(who, deal['dealId'], expected, rt)
                self.assertDFReportingState(who, deal['dealId'], [], 'STATE')
                self.assertESMAReportingState(who, deal['dealId'], ['NTR'] if who.isVisible() and who == self.sender else [], 'STATE:PTC')
                self.assertESMAReportingState(who, deal['dealId'], ['NTR'] if who.isVisible() else [], 'STATE:CONF')

            # We expect RT NEW TRADE for the match trade if the AI is RCP. According to the spec
            # the RT for this deal is never cancelled. Note that RT is not voluntarily reported.
            expected = ['NTR'] if self.receiver_ai.reporting else []
            self.assertDFReportingState(self.receiver_ai, ai_deal['dealId'], expected, 'RT')
            for rt in ('PET', 'CONF'):
                self.assertDFReportingState(self.receiver_ai, ai_deal['dealId'], [], rt)
            self.assertESMAReportingState(self.receiver_ai, ai_deal['dealId'], ['NTR'] if self.receiver_ai.isVisible() else [], 'STATE:PTC')

    def _matchUpdateWithdrawImpl(self, fn, expected, swdmlFn=None):
        """ Test that withdrawing/updating a private matching deal results in the expected reports """

        self.sender.bic, self.receiver_ai.bic = 'A1', 'B_EQRP'
        self.setRCP(self.receiver_ai, self.sender)

        with SetDFData(self, rt='Yes if RCP', pet='Yes if RCP', conf='Yes if RCP', voluntary=True):
            # AI submits a matching deal as RCP
            kwargs = self.extArgs({'submitOnly': True})
            kwargs['submitOneSideOnly'] = True
            deal = CompleteMatchDeal(self.receiver_ai, self.sender, self.pathRec, **kwargs)
            if fn == self.receiver_ai.MatchDelete:
                # Then withdraws it
                fn(deal['sender'])
            else:
                # Or amends it
                swdml = Parse(self.receiver_ai.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['sender']))
                if swdmlFn is not None:
                    swdml = swdmlFn(swdml)
                fn(deal['sender'], swdml, self.receiver_ai.pd, '')

            for rt in ('RT', 'PET', 'CONF'):
                self.assertDFReportingState(self.receiver_ai, deal['dealId'], expected if rt == 'RT' else [], rt)

    def testPrivateMatchingWithdraw(self):
        """ Test that withdrawing a private matching deal cancels its RT report """
        # For DF, we expect RT NEW TRADE|RT CANCEL TRADE from the submit and withdraw respectively.
        self._matchUpdateWithdrawImpl(self.receiver_ai.MatchDelete, ['NTR', 'CTR'])

    def testPrivateMatchingUpdateNoop(self):
        """ Test that updating a private matching deals notional updates but does not cancel its RT report """
        # For DF, we expect RT NEW TRADE|RT NEW TRADE - no cancel as the USI/event id hasn't changed.
        self._matchUpdateWithdrawImpl(self.receiver_ai.MatchUpdate, ['NTR', 'NTR'])

    def testPrivateMatchingUpdateUSI(self):
        """ Test that updating a private matching deal cancels its RT report """
        # For DF, we expect RT NEW TRADE|CANCEL TRADE|NEW TRADE as the USI has changed.
        def updateUSI(swdml):
            return SetValues(swdml, '//swml:swUniqueTransactionId/swml:swTradeId', self._generateUSI())
        self._matchUpdateWithdrawImpl(self.receiver_ai.MatchUpdate, ['NTR', 'CTR', 'NTR'], updateUSI)

    @gen_curried_tests(case=cases, exit=[False, True])
    def testMatching(self, case, exit):
        """ Test match/match equities cases"""

        self.sender_ai.bic, self.receiver_ai.bic, _ = case
        self.setRCP(self.sender_ai, self.receiver_ai)

        with SetDFData(self, rt='Yes if RCP', pet='Yes if RCP', conf='Yes if RCP', pfe=True):
            # The surviving deal is reported as for the PI trade in private matching
            deal = CompleteMatchDeal(self.sender_ai, self.receiver_ai, self.pathRec, **self.extArgs({}))

            if exit:
                dvh = self.sender_ai.SubmitExit(deal['sender'], 'noreason', PrivateData(swDFReporting(swReportLIFECYCLE='Yes if RCP')), self.receiver_ai, "")
                swml = self.sender_ai.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, dvh)
                exitDealId = int(swxml.GetValue(swml, '//swml:swHeader//swml:tradeId'))
                # https://msjira.markitserv.com/browse/MWDEV-37784
                # No STATE when contract state is Exit-Match
                self.assertDFReportingState(self.sender_ai, exitDealId, [], 'STATE')

            for who in (self.sender_ai, self.receiver_ai):
                survivors_deal = deal['sentBy'] == who
                expected = ['NTR','NTR'] if who.reporting and survivors_deal else ['NTR'] if who.reporting else []
                self.assertDFReportingState(who, deal['dealId'], expected, 'RT')
                for rt in ('PET', 'CONF'):
                    self.assertDFReportingState(who, deal['dealId'], ['NTR'] if who.reporting else [], rt)

    casesH = make_test_cases(
        fields=[  'Sender',  'Receiver',  'isReported' ],
        cases=[ ( 'A_EQRP',  'B_EQRP',     True  )])

    # 0010bankAdapi2
    @gen_curried_tests(case=cases)
    def testECMatching(self, case):
        """ Test match/match error correction equities cases"""

        self.sender_ai.bic, self.receiver_ai.bic, _ = case
        self.setRCP(self.sender_ai, self.receiver_ai)

        with SetDFData(self, rt='Yes if RCP', pet='Yes if RCP', conf='Yes if RCP', pfe=True):
            # The surviving deal is reported as for the PI trade in private matching
            deal = CompleteMatchDeal(self.sender_ai, self.receiver_ai, self.pathRec, **self.extArgs({}, venues=(DF,ESMA)))
        swdmlRec = self.sender_ai.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])

        withinJ =  GetValue(swdmlRec, '//swml:SWDML/swml:swTradeEventReportingDetails/swml:swReportingRegimeInformation[swml:swJurisdiction="DoddFrank"]/swml:swObligatoryReporting') == 'true'
        if withinJ:
            # the amendment has no change to economics, but a changed USI, so is an error correction
            with SetDFData(self, rt='Yes if RCP', pet='Do Not Report', conf='Do Not Report', lifecycle='Yes if RCP', voluntary=True):
                pteDeal = CompleteMatchAmendmentDeal(self.sender_ai, self.receiver_ai, deal['sender'], deal['receiver'], swdmlRec, munge=False, **self.extArgs({}, venues=(DF,ESMA)))

                self.sender_ai.waitFor({'dealId':deal['dealId'], 'contractState':'Amended-Match', 'newStateStr':'Released'})['dvh']

                if self.sender_ai.reporting:
                    # We expect RT/PET/CONF NEW TRADE on the submit
                    # We expect RT/PET/CONF NEW Cancel on the Error Correction
                    # We expect RT/PET/CONF NEW TRADE on the Error Correction (with new USI)
                    self.assertDFReportingState(self.sender_ai, deal['dealId'], ['NTR','NTR','CTR','NTR','NTR'], 'RT', skipNotifications=True)
                    self.assertDFReportingState(self.sender_ai, deal['dealId'], ['NTR','CTR','NTR'], 'PET', skipNotifications=True)
                    self.assertDFReportingState(self.sender_ai, deal['dealId'], ['NTR','CTR','NTR'], 'CONF', skipNotifications=True)

    def UpdateMatchNotify(self, matcher, affirmer, matchDealId, matchDVH, proxyDealId, contractState='New'):
        matchDVH = self.UpdateMatch(matcher, matchDVH, self.GetOverrideValues())

        # Collect update notifications
        # We expect the affirmer to get two notifications. The proxy is first pulled
        # back to the matcher side, and then an affirm with changes is sent. The
        # affirmer is told of the new DVHs generated by these events, but because the
        # deal is not yet picked up, that's all he gets.
        expectedActions = [(matchDealId,'AllegeUpdated')]
        self.WaitForMatchInfoNotification(matcher, matchDealId, contractState+'-Match', expectedActions)

        expectedActions = [(proxyDealId,'CptyAllegeUpdated'),
                            (proxyDealId,'CptyAllegePulled')]
        self.WaitForMatchInfoNotification(matcher, proxyDealId, contractState, expectedActions)

        proxyDVH = affirmer.waitFor({'dealId':proxyDealId, 'contractState':contractState, 'newState':swig_pyapi.SWDS_PendingDirectDealWithMe, 'newStateStr':'Pending'})['dvh']
        proxyDVH = affirmer.waitFor({'dealId':proxyDealId, 'contractState':contractState, 'newState':swig_pyapi.SWDS_PendingDirectDealWithMe, 'newStateStr':'Pending'})['dvh']

        return matchDVH, proxyDVH

    @gen_curried_tests(case=cases, matchUpdate=[False, True], uniAmend=[False, True])
    def testProxyMatching(self, case, matchUpdate, uniAmend):
        """ Test that proxy matching deals produce the expected reports for all LE combinations"""

        with SetCapability(self.sender_ai, swig_pyapi.SW_CAP_MATCHINFO_NOTIFICATIONS):

            self.sender_ai.bic, self.receiver.bic, isReported = case
            self.setRCP(self.sender_ai, self.receiver)

            with SetDFData(self, rt='Yes if RCP', pet='Yes if RCP', conf='Yes if RCP', voluntary=True):

                # generate proxy deal
                matchDealId, matchDVH, proxyDealId, proxyDVH = self.GenerateProxy(self.sender_ai, self.receiver, self.GetOverrideValues(), trade=self.pathPay, **self.extArgs({}))

                # update the Match Deal?
                if matchUpdate:
                    matchDVH, proxyDVH = self.UpdateMatchNotify(self.sender_ai, self.receiver, matchDealId, matchDVH, proxyDealId)

                # uni-amend the Match Deal?
                if uniAmend:
                    updXml = SinkUpdate(swPrivateData(swDFReporting(swReportRT='Do Not Report', swReportPET='Do Not Report', swReportCONF='Do Not Report')))
                    # this should provoke an RT Cancel
                    matchDVH = self.sender_ai.DealUpdate(matchDVH, updXml)

                # take proxy to released (wich also withdraws matching trade)
                self.CompleteProxyDeal(self.sender_ai, self.receiver, matchDealId, matchDVH, proxyDealId, proxyDVH)

                # turn off capability
                self.sender_ai.SetCapability(swig_pyapi.SW_CAP_MATCHINFO_NOTIFICATIONS, 0)

                # For DF, we expect RT|PET|CONF NEW TRADE for the surviving PI (proxy) trade.
                for who in (self.sender_ai, self.receiver):
                    expected = ['NTR'] if who.reporting and who == self.sender_ai and uniAmend == False else []
                    for rt in ('RT', 'PET', 'CONF'):
                        self.assertDFReportingState(who, proxyDealId, expected, rt)
                    self.assertDFReportingState(who, proxyDealId, [], 'STATE')

                # We expect RT NEW TRADE for the match trade if the AI is RCP. According to the spec
                # the RT for this deal is never cancelled.
                expected = ['NTR', 'NTR'] if matchUpdate else ['NTR']
                if uniAmend:
                    expected.extend(['CTR'])
                expected = expected if self.sender_ai.reporting else []
                self.assertDFReportingState(self.sender_ai, matchDealId, expected, 'RT')
                for rt in ('PET', 'CONF', 'STATE'):
                    self.assertDFReportingState(self.sender_ai, matchDealId, [], rt)

    # Matcher amends a deal that generates a proxy
    def GeneratePTEProxy(self, matcher, affirmer, dvh, trade, overrideValues, override=None, **kwargs):

        # cope with both matching and reporting overrides
        def overrideBoth(swdml):
            if override:
                swdml = override(swdml)
            swdml = CreateTradeXml(swdml, overrideValues)
            return swdml

        # Submit the amendment
        dealInfo = CompleteAmendment(matcher, affirmer, dvh, trade, override=overrideBoth, submitOnly=True, **kwargs)

        matchDealId = dealInfo['dealId']

        # Collect the matchinfo
        expectedActions = [(matchDealId,'Alleged')]
        matchNotification = self.WaitForMatchInfoNotification(matcher, matchDealId, 'Amended-Match', expectedActions)
        matchDVH = matchNotification['dvh']

        # Collect the affirmer's notification
        proxyNotification = self.WaitForProxyNotification(affirmer, 'Equity Index Swap', overrideValues, contractState='Amended')
        proxyDealId = proxyNotification['dealId']
        proxyDVH = proxyNotification['dvh']

        # The matcher will also be notified of the proxy trade.
        expectedActions = [(proxyDealId,'CptyAlleged'),
                           (proxyDealId,'CptyAllegePulled')]
        self.WaitForMatchInfoNotification(matcher, proxyDealId, 'Amended', expectedActions)

        return matchDealId, matchDVH, proxyDealId, proxyDVH

    @gen_curried_tests(case=cases, matchUpdate=[False, True])
    def testProxyPTEMatching(self, case, matchUpdate):
        """ Test that proxy PTE matching deals produce the expected reports for all LE combinations"""

        with SetCapability(self.sender_ai, swig_pyapi.SW_CAP_MATCHINFO_NOTIFICATIONS):

            self.sender_ai.bic, self.receiver.bic, isReported = case
            self.setRCP(self.sender_ai, self.receiver)

            overrideValues = self.GetOverrideValues()
            with SetDFData(self, rt='Yes if RCP', pet='Yes if RCP', conf='Yes if RCP', voluntary=True):

                # generate proxy deal
                matchDealId, matchDVH, proxyDealId, proxyDVH = self.GenerateProxy(self.sender_ai, self.receiver, overrideValues, trade=self.pathPay, **self.extArgs({}))
                usi = self.usi

                # take proxy to released (wich also withdraws matching trade)
                self.CompleteProxyDeal(self.sender_ai, self.receiver, matchDealId, matchDVH, proxyDealId, proxyDVH)

            # now raise PTE on the surviving trade
            matcherProxyDVH = GetLatestDVH(self.sender_ai, proxyDealId)
            with SetDFData(self, rt='Yes if RCP', pet='Do Not Report', conf='Do Not Report', lifecycle='Yes if RCP', voluntary=True):

                # generate proxy deal for this PTE
                matchPTEDealId, matchPTEDVH, proxyPTEDealId, proxyPTEDVH = self.GeneratePTEProxy(self.sender_ai, self.receiver, matcherProxyDVH, self.pathPay, overrideValues)

                # update the Match Deal?
                if matchUpdate:
                    # fixme / parameterize: I think we are submitting an update match with no reporting data in the swdml
                    # and no private data, so update match is not reporting ... this means second RT on withdrawn match trade
                    # is a cancel, and we get no RT|PET|CONF NEW Amend on the updated PTE parent
                    # This beaviour is correct, but would like to be able to tell the match update to report
                    matchPTEDVH, proxyPTEDVH = self.UpdateMatchNotify(self.sender_ai, self.receiver, matchPTEDealId, matchPTEDVH, proxyPTEDealId, contractState='Amended')

                # take proxy to released (wich also withdraws matching trade)
                self.CompleteProxyDeal(self.sender_ai, self.receiver, matchPTEDealId, matchPTEDVH, proxyPTEDealId, proxyPTEDVH, contractState='Amended')

                # Wait for the PTE to be applied to the base trade
                self.sender_ai.waitFor({'dealId':proxyDealId, 'contractState':'Amended', 'newStateStr':'Released'})

                # withdrawn matchDealId should have RT New
                # orginal proxyDealId should be RT/PET/CONF major 1 New trade, Major 2, Amend (not if match update)
                # withdrawn matchPTEDealId should have RT Amend (and RT Cancel if match update)
                # cancelled proxyPTEDealId should have nothing
                # all deals should have the *same* USI

                for who in (self.sender_ai, self.receiver):
                    expected = ['NTR'] if matchUpdate else ['NTR', 'NAM']
                    expected = expected if who.reporting and who == self.sender_ai else []
                    for rt in ('RT', 'PET', 'CONF'):
                        self.assertDFReportingState(who, proxyDealId, expected, rt, skipNotifications=True)
                    self.assertDFReportingState(who, proxyDealId, [], 'STATE')

                # We expect RT NEW TRADE for the original match trade if the AI is RCP. According to the spec
                # the RT for this deal is never cancelled.
                expected = ['NTR'] if self.sender_ai.reporting else []
                self.assertDFReportingState(self.sender_ai, matchDealId, expected, 'RT')
                for rt in ('PET', 'CONF', 'STATE'):
                    self.assertDFReportingState(self.sender_ai, matchDealId, [], rt)

                # We expect RT NEW AMEND for the match PTE trade if the AI is RCP.
                # Additional RT NEW Cancel if an update match has occurred (it took trade out, see Fixme above)
                expected = ['NAM', 'CAM'] if matchUpdate else ['NAM']
                expected = expected if self.sender_ai.reporting else []
                self.assertDFReportingState(self.sender_ai, matchPTEDealId, expected, 'RT')
                for rt in ('PET', 'CONF', 'STATE'):
                    self.assertDFReportingState(self.sender_ai, matchPTEDealId, [], rt)

                # We expect nothing on the cancelled PTE child.
                for rt in ('RT', 'PET', 'CONF', 'STATE'):
                    self.assertDFReportingState(self.sender_ai, proxyPTEDealId, [], rt)

                # check USIs
                for appId in (matchDealId, proxyDealId, matchPTEDealId, proxyPTEDealId):
                    dvh = GetLatestDVH(self.sender_ai, appId)
                    swdml = self.sender_ai.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, dvh)
                    self.assertEqual(GetValue(swdml, '//swml:SWDML/swml:swTradeEventReportingDetails/swml:swReportingRegimeInformation[swml:swJurisdiction="DoddFrank"]/swml:swUniqueTransactionId/swml:swTradeId'), usi)

                # check event ID is present on both sides of the base trade
                for who in (self.sender_ai, self.receiver):
                    dvh = GetLatestDVH(who, proxyDealId)
                    swml = who.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, dvh)
                    self.assertEqual(GetValue(swml, '//swml:swEventId[@id="DoddFrank_EventID"]/swml:swEventIdentifier'), 'MWMV2')

    # 0010bankAdapi2
    @gen_curried_tests(case=cases)
    def testProxyECMatching(self, case):
        """ Test that proxy PTE error correction matching deals produce the expected reports for all LE combinations"""

        with SetCapability(self.sender_ai, swig_pyapi.SW_CAP_MATCHINFO_NOTIFICATIONS):

            self.sender_ai.bic, self.receiver.bic, isReported = case
            self.setRCP(self.sender_ai, self.receiver)

            overrideValues = self.GetOverrideValues()
            with SetDFData(self, rt='Yes if RCP', pet='Yes if RCP', conf='Yes if RCP', voluntary=True):

                # generate proxy deal
                matchDealId, matchDVH, proxyDealId, proxyDVH = self.GenerateProxy(self.sender_ai, self.receiver, overrideValues, trade=self.pathPay, **self.extArgs({}, venues=(DF,ESMA,JFSA)))

                # take proxy to released (wich also withdraws matching trade)
                self.CompleteProxyDeal(self.sender_ai, self.receiver, matchDealId, matchDVH, proxyDealId, proxyDVH)

            def changeUSI(swdml):
                newUsi = self._generateUSI()
                swdml = self.changeUSIFn(None, None, swdml, usi=newUsi, uti=newUsi, venues=(DF,ESMA,JFSA))
                self.newUsi = GetValue(swdml, '//swml:SWDML/swml:swTradeEventReportingDetails/swml:swReportingRegimeInformation[swml:swJurisdiction="DoddFrank"]/swml:swUniqueTransactionId/swml:swTradeId')
                return swdml

            # now raise error correction on the surviving trade
            matcherProxyDVH = GetLatestDVH(self.sender_ai, proxyDealId)
            swdml = self.sender_ai.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, matcherProxyDVH)
            withinJ =  GetValue(swdml, '//swml:SWDML/swml:swTradeEventReportingDetails/swml:swReportingRegimeInformation[swml:swJurisdiction="DoddFrank"]/swml:swObligatoryReporting') == 'true'
            if withinJ:
                with SetDFData(self, rt='Yes if RCP', pet='Do Not Report', conf='Do Not Report', lifecycle='Yes if RCP', voluntary=True):

                    # generate proxy deal for this PTE
                    matchPTEDealId, matchPTEDVH, proxyPTEDealId, proxyPTEDVH = self.GeneratePTEProxy(self.sender_ai, self.receiver, matcherProxyDVH, self.pathPay, overrideValues, override=changeUSI)

                    # take proxy to released (wich also withdraws matching trade)
                    self.CompleteProxyDeal(self.sender_ai, self.receiver, matchPTEDealId, matchPTEDVH, proxyPTEDealId, proxyPTEDVH, contractState='Amended')

                    # Wait for the PTE to be applied to the base trade
                    self.sender_ai.waitFor({'dealId':proxyDealId, 'contractState':'Amended', 'newStateStr':'Released'})

                    if self.sender_ai.reporting:
                        # We expect RT/PET/CONF NEW TRADE on the submit
                        # We expect RT/PET/CONF NEW Cancel on the Error Correction
                        # We expect RT/PET/CONF NEW TRADE on the Error Correction (with new USI)
                        self.assertDFReportingState(self.sender_ai, proxyDealId, ['NTR','CTR','NTR'], 'RT', skipNotifications=True)
                        self.assertDFReportingState(self.sender_ai, proxyDealId, ['NTR','CTR','NTR'], 'PET', skipNotifications=True)
                        self.assertDFReportingState(self.sender_ai, proxyDealId, ['NTR','CTR','NTR'], 'CONF', skipNotifications=True)

                    # check USIs
                    # original withdrawn deal will have old USI, others new
                    dvh = GetLatestDVH(self.sender_ai, matchDealId)
                    swdml = self.sender_ai.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, dvh)
                    self.assertEqual(GetValue(swdml, '//swml:SWDML/swml:swTradeEventReportingDetails/swml:swReportingRegimeInformation[swml:swJurisdiction="DoddFrank"]/swml:swUniqueTransactionId/swml:swTradeId'), self.usi)

                    for appId in (proxyDealId, matchPTEDealId):
# FIXME: proxyPTEDealId has no expected reports but gets the old USI on the Cancelled version (previous version Amended_match gets the new usi as expected).
# Needs to check if this is valid in the context of the new USI/UTI implementation as RCP=Cpty.
                        dvh = GetLatestDVH(self.sender_ai, appId)
                        swdml = self.sender_ai.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, dvh)
                        self.assertEqual(GetValue(swdml, '//swml:SWDML/swml:swTradeEventReportingDetails/swml:swReportingRegimeInformation[swml:swJurisdiction="DoddFrank"]/swml:swUniqueTransactionId/swml:swTradeId'), self.newUsi)

    @gen_curried_tests(case=cases, matchUpdate=[False, True])
    def testProxyMatchDelete(self, case, matchUpdate):
        """ Test that proxy matching deals produce the expected reports for all LE combinations"""

        with SetCapability(self.sender_ai, swig_pyapi.SW_CAP_MATCHINFO_NOTIFICATIONS):

            self.sender_ai.bic, self.receiver.bic, isReported = case
            self.setRCP(self.sender_ai, self.receiver)

            with SetDFData(self, rt='Yes if RCP', pet='Yes if RCP', conf='Yes if RCP', voluntary=True):

                # generate proxy deal
                matchDealId, matchDVH, proxyDealId, proxyDVH = self.GenerateProxy(self.sender_ai, self.receiver, self.GetOverrideValues(), trade=self.pathPay, **self.extArgs({}))

                # update the Match Deal?
                if matchUpdate:
                    matchDVH, proxyDVH = self.UpdateMatchNotify(self.sender_ai, self.receiver, matchDealId, matchDVH, proxyDealId)

                # withdraw the matching trade
                self.sender_ai.MatchDelete(matchDVH)

                # No reports on proxy as matching trade was withdrawn
                for who in (self.sender_ai, self.receiver):
                    for rt in ('RT', 'PET', 'CONF', 'STATE'):
                        self.assertDFReportingState(who, proxyDealId, [], rt)

                # We expect RT NEW TRADE for the match trade if the AI is RCP.
                # This is then cancelled as we have performed a MatchDelete
                expected = ['NTR', 'NTR', 'CTR'] if matchUpdate else ['NTR', 'CTR']
                expected = expected if self.sender_ai.reporting else []
                self.assertDFReportingState(self.sender_ai, matchDealId, expected, 'RT')
                for rt in ('PET', 'CONF', 'STATE'):
                    self.assertDFReportingState(self.sender_ai, matchDealId, [], rt)

    @gen_curried_tests(case=cases)
    def testSuggestMatch(self, case):
        """ Test that suggest match produce the expected reports for all LE combinations"""

        with SetCapability(self.sender_ai, swig_pyapi.SW_CAP_MATCHINFO_NOTIFICATIONS):

            self.sender_ai.bic, self.receiver.bic, isReported = case
            self.setRCP(self.sender_ai, self.receiver)

            with SetDFData(self, rt='Yes if RCP', pet='Yes if RCP', conf='Yes if RCP', voluntary=True):

                matchDealId, affirmDealId = self.SuggestMatch(self.sender_ai, self.receiver, self.pathPay, self.pathRec, reverseTags=[('swReportingCounterpartyReference', None),], **self.extArgs({}))

                # For DF, we expect RT|PET|CONF NEW TRADE for the surviving PI (affirmers) trade.
                for who in (self.sender_ai, self.receiver):
                    expectedRT = [] if not who.reporting else ['NTR'] if who == self.sender_ai else ['NTR','NTR']
                    expected = [] if not who.reporting else ['NTR']
                    self.assertDFReportingState(who, affirmDealId, expectedRT, 'RT')
                    for rt in ('PET', 'CONF'):
                        self.assertDFReportingState(who, affirmDealId, expected, rt)
                    self.assertDFReportingState(who, affirmDealId, [], 'STATE')

                # We expect RT NEW TRADE for the match trade if the AI is RCP.
                # The SuggestMatch produces a second RT
                expected = ['NTR', 'NTR'] if self.sender_ai.reporting else []
                self.assertDFReportingState(self.sender_ai, matchDealId, expected, 'RT')
                for rt in ('PET', 'CONF', 'STATE'):
                    self.assertDFReportingState(self.sender_ai, matchDealId, [], rt)


    def testESMAFields(self):
        """ check submission of the new cross-juridistion fields introduced as part of ESMA support """
        doTestESMAFields(self, self.pathRec)

    # 0010bankAdapi1 - sender
    # 0010bankBdapi1 - receiver
    def testAmendChangingRCPAA(self):
        """Test amendment to change the RCP generated correct RT when direct deal created by affirmer"""

        # Submit base deal
        self.sender.bic, self.receiver.bic = 'A_EQRP', 'B1'
        self.setRCP(self.sender, self.receiver)
        with SetDFData(self, rt='Yes if RCP'):
            deal = CompleteDirectDeal(self.sender, self.receiver, self.pathPay, **self.fnArgs())

        # Bi-amend to change the RCP
        self.sender.bic, self.receiver.bic = 'A1', 'B_EQRP'
        self.setRCP(self.sender, self.receiver)
        with SetDFData(self, rt='Yes if RCP', lifecycle='Yes if RCP'):
            pteDeal = CompleteAmendment(self.sender, self.receiver, deal['sender'], self.pathPay, **self.fnArgs(makeId=False))

        # wait for the base deal to have been amended
        self.sender.waitFor({'dealId':deal['dealId'], 'contractState':'Amended', 'newStateStr':'Released'})['dvh']

        # check we get an RT New for the sender, and an RT Amend for the recipient
        self.assertDFReportingState(self.sender, deal['dealId'], ['NTR'], 'RT', leFilter=('0010BKA_EQRP',))
        self.assertDFReportingState(self.sender, deal['dealId'], ['NAM'], 'RT', leFilter=('0010BKB_EQRP',), skipNotifications=True)
        self.assertDFReportingState(self.sender, deal['dealId'], ['NTR'], 'PET', leFilter=('0010BKB_EQRP',), skipNotifications=True)
        self.assertDFReportingState(self.sender, deal['dealId'], ['NTR'], 'CONF', leFilter=('0010BKB_EQRP',), skipNotifications=True)

    # 0010bankAdapi2 - sender_ai
    # 0010bankBdapi2 - receiver_ai
    def testAmendChangingRCPMM(self):
        """Test amendment to change the RCP generated correct RT when both users matchers"""

        # Submit base deal
        self.sender_ai.bic, self.receiver_ai.bic = 'A_EQRP', 'B1'
        self.setRCP(self.sender_ai, self.receiver_ai)
        with SetDFData(self, rt='Yes if RCP'):
            deal = CompleteMatchDeal(self.sender_ai, self.receiver_ai, self.pathRec, **self.extArgs({}))
            swdmlRec = self.sender_ai.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])

        # Bi-amend to change the RCP
        self.sender_ai.bic, self.receiver_ai.bic = 'A1', 'B_EQRP'
        self.setRCP(self.sender_ai, self.receiver_ai)
        with SetDFData(self, rt='Yes if RCP', lifecycle='Yes if RCP'):
            pteDeal = CompleteMatchAmendmentDeal(self.sender_ai, self.receiver_ai, deal['sender'], deal['receiver'], swdmlRec, munge=False, **self.fnArgs(makeId=False))

        # wait for the base deal to have been amended
        self.sender_ai.waitFor({'dealId':deal['dealId'], 'contractState':'Amended-Match', 'newStateStr':'Released'})['dvh']

        # check we get an RT New for the sender, and an RT Amend for the recipient
        self.assertDFReportingState(self.sender_ai, deal['dealId'], ['NTR','NTR'], 'RT', leFilter=('0010BKA_EQRP',))
        self.assertDFReportingState(self.sender_ai, deal['dealId'], ['NAM'], 'RT', leFilter=('0010BKB1',), skipNotifications=True)
        self.assertDFReportingState(self.sender_ai, deal['dealId'], ['NTR'], 'PET', leFilter=('0010BKB1',), skipNotifications=True)
        self.assertDFReportingState(self.sender_ai, deal['dealId'], ['NTR'], 'CONF', leFilter=('0010BKB1',), skipNotifications=True)

    # 0010bankAdapi2 - sender_ai
    # 0010bankBdapi1 - receiver
    def testAmendChangingRCPProxy(self):
        """Test amendment to change the RCP generated correct RT when proxy deal created by matcher"""

        with SetCapability(self.sender_ai, swig_pyapi.SW_CAP_MATCHINFO_NOTIFICATIONS):

            # Submit base deal
            overrideValues = self.GetOverrideValues()
            self.sender_ai.bic, self.receiver.bic = 'A_EQRP', 'B1'
            self.setRCP(self.sender_ai, self.receiver)
            with SetDFData(self, rt='Yes if RCP'):

                # generate proxy deal
                matchDealId, matchDVH, proxyDealId, proxyDVH = self.GenerateProxy(self.sender_ai, self.receiver, overrideValues, trade=self.pathPay, **self.extArgs({}))

                # take proxy to released (wich also withdraws matching trade)
                self.CompleteProxyDeal(self.sender_ai, self.receiver, matchDealId, matchDVH, proxyDealId, proxyDVH)

            # now raise PTE on the surviving trade
            matcherProxyDVH = GetLatestDVH(self.sender_ai, proxyDealId)
            self.sender_ai.bic, self.receiver.bic = 'A1', 'B_EQRP'
            self.setRCP(self.sender_ai, self.receiver)
            with SetDFData(self, rt='Yes if RCP', lifecycle='Yes if RCP'):

                # generate proxy deal for this PTE
                matchPTEDealId, matchPTEDVH, proxyPTEDealId, proxyPTEDVH = self.GeneratePTEProxy(self.sender_ai, self.receiver, matcherProxyDVH, self.pathPay, overrideValues)

                # take proxy to released (wich also withdraws matching trade)
                self.CompleteProxyDeal(self.sender_ai, self.receiver, matchPTEDealId, matchPTEDVH, proxyPTEDealId, proxyPTEDVH, contractState='Amended', pd={'pickup':PrivateData(swDFReporting(swReportRT='Yes if RCP'))})

                # wait for the base deal to have been amended
                self.sender_ai.waitFor({'dealId':proxyDealId, 'contractState':'Amended', 'newStateStr':'Released'})['dvh']

                # check we get an RT New for the sender, and an RT Amend for the recipient
                self.assertDFReportingState(self.sender_ai, proxyDealId, ['NTR'], 'RT', leFilter=('0010BKA_EQRP',))
                self.assertDFReportingState(self.sender_ai, proxyDealId, ['NAM'], 'RT', leFilter=('0010BKB_EQRP',), skipNotifications=True)

if __name__ == "__main__":
    RunTestsIfEnabled()
