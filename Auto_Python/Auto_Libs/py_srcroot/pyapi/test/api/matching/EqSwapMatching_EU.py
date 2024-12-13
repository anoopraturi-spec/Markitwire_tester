from pyapi.util import *
from pyapi.swxml import *
from pyapi.deal import *
from EqSwapMatchingBase import TestEqSwapMatchingBase

import os, time

# As EqSwapMatching.py except that the matcher's counterparty is an end user.
# Differences are:
#  - proxies are always generated for end users regardless of pay/rec
#  - end users do not submit deals
#  - end users deals are auto released

class TestEqSwapMatching(TestEqSwapMatchingBase):

    # Set True when it is known that this is the only test running
    standAloneMode = False

    community_id = 119
    users_config = {
        'ai_users': ['matcher'],
        'mcas': ['Equity Index Swap'],
    }
    users = {'matcher' : 'bankAdapi1',
             'enduser' : 'enduserAeut1'}

    # Check the matching info returned in a matchinfo notification
    # 'expected' is a list of tuples [(trade id, action), (trade id, action), ...]
    # giving the expected action for each trade id
    def CheckMatchInfo(self, session, matchInfoXML, expected):
        # 1. Check for duplicate trade ids using the MW- identifiers
        tradeIds = EvalXPath(matchInfoXML, '//mi:matchInfo/tradeIdentifier/@id')
        tradeIds.sort()
        tradeIdsSet = list(set(tradeIds))
        tradeIdsSet.sort()
        self.assertListEqual(tradeIds, tradeIdsSet)

        # 2. Check that the updated trades are a subset of all the trade ids
        updatedIds = EvalXPath(matchInfoXML, '//mi:matchInfo/updatedTrade/@tradeRef')
        updatedSet = set(updatedIds)
        self.assertTrue(updatedSet.issubset(tradeIds))

        # 3. Check that the actions are as expected
        # Unpack the expected actions into two lists for comparison with the data
        # extracted from the xml.
        expectedIds = ['MW-'+str(x[0]) for x in expected]
        expectedActions = [x[1] for x in expected]
        actions = EvalXPath(matchInfoXML, '//mi:matchInfo/updatedTrade/@action')
        self.assertListEqual(expectedIds, updatedIds)
        self.assertListEqual(expectedActions, actions)

        # 4. Check that we can access the DVHs returned to us
        # We only do this in stand alone mode because if other tests are running
        # we may be advised of potentially matching deals submitted by other tests
        # which are removed by those tests before we ask for the SWML, resulting
        # in erroneous test failures.
        if self.standAloneMode:
            DVHs = EvalXPath(matchInfoXML, '//mi:matchInfo/tradeIdentifier/fpml:tradeId[2]/text()')
            for dvh in DVHs:
                session.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, dvh)

    def GetNextNotification(self, session):
        for n in session.popNotifications(1000, 1000, justOne=True):
            return n

    def OverrideValuesOK(self, swml, overrideValues):
        for k, v in overrideValues.iteritems():
            if GetNode(swml,k).text != v:
                return False
        return True

    # When match trade submission causes the generation of a proxy trade,
    # the end user will be notified via a normal notification.
    # We can't use WaitFor() here because we don't yet know the deal id.
    # Instead, we get the next notification of the expected type, fetch
    # the swml, and check that the override values are the same as in our
    # original submitted deal. This is not absolutely certain, but should
    # be fairly safe.
    def WaitForProxyNotification(self, session, productType, overrideValues):
        while True:
            proxyNotification = self.GetNextNotification(session)
            if proxyNotification is not None and                                            \
               proxyNotification['productType'] == productType and                          \
               proxyNotification['contractState'] == 'New' and                              \
               proxyNotification['newState'] == swig_pyapi.SWDS_PendingDirectDealWithMe and \
               proxyNotification['majorVer'] == 1 and                                       \
               proxyNotification['minorVer'] == 1 :
                swml = Parse(session.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, proxyNotification['dvh']))
                if self.OverrideValuesOK(swml, overrideValues):
                    break

        # Check that the proxy trade is hibernating
        self.assertEqual(GetNode(swml, 'swHibernated').text, "true")
        return proxyNotification


    # Code common to several tests.
    # Matcher submits a deal that generates a proxy
    def GenerateProxy(self, overrideValues, allocationValues=None):
        # Get the path to the trade to submit
        trade = self.GetTrade(os.path.join('Equity_Index_Swap', 'EqSwapMatch_Party_A_Payer.xml.swdml.xml'))

        # Submit the deal - update it with the given override and allocation values
        if allocationValues != None:
            dealInfo = CompleteDirectDeal(self.matcher, self.enduser, trade, override=overrideValues, allocations=allocationValues, submitOnly=True)
        else:
            dealInfo = CompleteDirectDeal(self.matcher, self.enduser, trade, override=overrideValues, submitOnly=True)

        matchDealId = dealInfo['dealId']

        # Collect the matchinfo
        expectedActions = [(matchDealId,'Alleged')]
        matchNotification = self.WaitForMatchInfoNotification(self.matcher, matchDealId, 'New-Match', expectedActions)
        matchDVH = matchNotification['dvh']

        # Collect the end user's notification
        proxyNotification = self.WaitForProxyNotification(self.enduser, 'Equity Index Swap', overrideValues)
        proxyDealId = proxyNotification['dealId']
        proxyDVH = proxyNotification['dvh']

        # The matcher will also be notified of the proxy trade.
        expectedActions = [(proxyDealId,'CptyAlleged'),
                           (proxyDealId,'CptyAllegePulled')]
        self.WaitForMatchInfoNotification(self.matcher, proxyDealId, 'New', expectedActions)

        return matchDealId, matchDVH, proxyDealId, proxyDVH

    # Called before each test
    def setUp(self):
        PyAPITestCase.setUp(self)
        # Check that the matcher really is a matcher, and the end user is an affirmer
        self.assertEqual(self.matcher.type, "AI")
        self.assertEqual(self.enduser.type, "PI")
        self.matcher.SetCapability(swig_pyapi.SW_CAP_MATCHINFO_NOTIFICATIONS, 1)
        self.matcherDeals = []
        self.enduserDeals = []

    # Called after each test
    def tearDown(self):
        self.matcher.SetCapability(swig_pyapi.SW_CAP_MATCHINFO_NOTIFICATIONS, 0)
        # Withdraw any left behind deals
        for deal in self.matcherDeals:
            dvh = self.matcher.MatchDelete(deal[1])
            self.matcher.waitFor({'dealId':deal[0], 'dvh':dvh, 'contractState':'New-Match', 'newStateStr':'Withdrawn'})

        # Careful! (Yes, it caught me out.) Deleting the match deals will also withdraw
        # any linked proxies. If the end user's deals are proxies, then they may already
        # be withdrawn.
        for deal in self.enduserDeals:
            try:
                dvh = self.enduser.DealGetVersionHandle(deal[0], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
                dvh = self.enduser.DealWithdraw(dvh)
                self.enduser.waitFor({'dealId':deal[0], 'dvh':dvh, 'contractState':'New', 'newStateStr':'Withdrawn'})
            except APIError, ex:
                if ex.return_code != swig_pyapi.SWERR_ActionUnavailable:
                    raise ex

    def testProxyMatchSuccess1(self):
        # Test the 'happy path'. Matcher submits a deal that generates a proxy, end user
        # affirms the proxy with no changes, and it matches against the original match deal.

        overrideValues = self.GetOverrideValues()
        matchDealId, matchDVH, proxyDealId, proxyDVH = self.GenerateProxy(overrideValues)

        # The end user picks up and affirms the proxy without changes...
        proxyDVH = self.Pickup(self.enduser, proxyDealId, proxyDVH)
        proxyDVH = self.AffirmWithNoChanges(self.enduser, proxyDealId, proxyDVH)

        # ...this causes the proxy to match with the original match deal, which is withdrawm
        # Collect the notifications indicating that has happened.
        expectedActions = [(matchDealId,'AllegeUpdated'),
                           (proxyDealId,'Done'),
                           (matchDealId,'MatchWithdrawn')]
        self.WaitForMatchInfoNotification(self.matcher, proxyDealId, 'New', expectedActions)

        self.enduser.waitFor({'dealId':proxyDealId, 'contractState':'New', 'newState':swig_pyapi.SWDS_DealUpdated, 'newStateStr':'Done'})
        self.enduser.waitFor({'dealId':proxyDealId, 'contractState':'New', 'newState':swig_pyapi.SWDS_DealUpdated, 'newStateStr':'Released'})

    def testProxyMatchSuccess2(self):
        # As above, but with a 'matcher receives' deal. When the counterparty is an end
        # user this should still generate a proxy.

        overrideValues = self.GetOverrideValues()
        trade = self.GetTrade(os.path.join('Equity_Index_Swap', 'EqSwapMatch_Party_A_Receiver.xml.swdml.xml'))
        dealInfo = CompleteDirectDeal(self.matcher, self.enduser, trade, override=overrideValues, submitOnly=True)
        matchDealId = dealInfo['dealId']

        # Collect the matchinfo
        expectedActions = [(matchDealId,'Alleged')]
        matchNotification = self.WaitForMatchInfoNotification(self.matcher, matchDealId, 'New-Match', expectedActions)
        matchDVH = matchNotification['dvh']

        # Collect the end user's notification
        proxyNotification = self.WaitForProxyNotification(self.enduser, 'Equity Index Swap', overrideValues)
        proxyDealId = proxyNotification['dealId']
        proxyDVH = proxyNotification['dvh']

        # The matcher will also be notified of the proxy trade.
        expectedActions = [(proxyDealId,'CptyAlleged'),
                           (proxyDealId,'CptyAllegePulled')]
        self.WaitForMatchInfoNotification(self.matcher, proxyDealId, 'New', expectedActions)

        # The end user picks up and affirms the proxy without changes...
        proxyDVH = self.Pickup(self.enduser, proxyDealId, proxyDVH)
        proxyDVH = self.AffirmWithNoChanges(self.enduser, proxyDealId, proxyDVH)

        # ...this causes the proxy to match with the original match deal, which is withdrawm
        # Collect the notifications indicating that has happened.
        expectedActions = [(matchDealId,'AllegeUpdated'),
                           (proxyDealId,'Done'),
                           (matchDealId,'MatchWithdrawn')]
        self.WaitForMatchInfoNotification(self.matcher, proxyDealId, 'New', expectedActions)

        self.enduser.waitFor({'dealId':proxyDealId, 'contractState':'New', 'newState':swig_pyapi.SWDS_DealUpdated, 'newStateStr':'Done'})
        self.enduser.waitFor({'dealId':proxyDealId, 'contractState':'New', 'newState':swig_pyapi.SWDS_DealUpdated, 'newStateStr':'Released'})

    def testProxyMatchAlloc(self):
        # Test the 'happy path' with a deal containing allocations. Ensure that the
        # allocation splits are created after the proxy and the original deal match
        # and are released.

        overrideValues = self.GetOverrideValues()
        # Allocation splits get sensible defaults if not given
        allocationValues = [ {}, {} ]
        matchDealId, matchDVH, proxyDealId, proxyDVH = self.GenerateProxy(overrideValues, allocationValues)

        # The end user picks up and affirms the proxy without changes...
        proxyDVH = self.Pickup(self.enduser, proxyDealId, proxyDVH)
        proxyDVH = self.AffirmWithNoChanges(self.enduser, proxyDealId, proxyDVH)

        # ...this causes the proxy to match with the original match deal, which is withdrawm
        # Collect the notifications indicating that has happened.
        expectedActions = [(matchDealId,'AllegeUpdated'),
                           (proxyDealId,'Done'),
                           (matchDealId,'MatchWithdrawn')]
        self.WaitForMatchInfoNotification(self.matcher, proxyDealId, 'New', expectedActions)

        self.enduser.waitFor({'dealId':proxyDealId, 'contractState':'New', 'newState':swig_pyapi.SWDS_DealUpdated, 'newStateStr':'Done'})
        self.enduser.waitFor({'dealId':proxyDealId, 'contractState':'New', 'newState':swig_pyapi.SWDS_DealUpdated, 'newStateStr':'Released'})

        # Wait for the matcher's release notification as well
        self.matcher.waitFor({'dealId':proxyDealId, 'contractState':'New', 'newState':swig_pyapi.SWDS_DealUpdated, 'newStateStr':'Released'})

        # The proxy deal is progressed to Allocated. The matcher sends - end users don't send deals.
        self.matcher.waitFor({'dealId':proxyDealId, 'contractState':'Allocated', 'newState':swig_pyapi.SWDS_DealUpdated, 'newStateStr':'Sent'})
        self.enduser.waitFor({'dealId':proxyDealId, 'contractState':'Allocated', 'newState':swig_pyapi.SWDS_DealUpdated, 'newStateStr':'PickedUp'})
        self.matcher.waitFor({'dealId':proxyDealId, 'contractState':'Allocated', 'newState':swig_pyapi.SWDS_DealUpdated, 'newStateStr':'Done'})
        self.enduser.waitFor({'dealId':proxyDealId, 'contractState':'Allocated', 'newState':swig_pyapi.SWDS_DealUpdated, 'newStateStr':'Done'})
        self.matcher.waitFor({'dealId':proxyDealId, 'contractState':'Allocated', 'newState':swig_pyapi.SWDS_DealUpdated, 'newStateStr':'Released'})
        self.enduser.waitFor({'dealId':proxyDealId, 'contractState':'Allocated', 'newState':swig_pyapi.SWDS_DealUpdated, 'newStateStr':'Released'})

        # Collect notifications from the two splits.
        self.matcher.waitFor({'swAllocatedParentTradeId':proxyDealId, 'contractState':'New-Allocation', 'newState':swig_pyapi.SWDS_DealUpdated, 'newStateStr':'Sent'})
        self.matcher.waitFor({'swAllocatedParentTradeId':proxyDealId, 'contractState':'New-Allocation', 'newState':swig_pyapi.SWDS_DealUpdated, 'newStateStr':'Sent'})
        self.enduser.waitFor({'swAllocatedParentTradeId':proxyDealId, 'contractState':'New-Allocation', 'newState':swig_pyapi.SWDS_DealUpdated, 'newStateStr':'PickedUp'})
        self.enduser.waitFor({'swAllocatedParentTradeId':proxyDealId, 'contractState':'New-Allocation', 'newState':swig_pyapi.SWDS_DealUpdated, 'newStateStr':'PickedUp'})
        self.matcher.waitFor({'swAllocatedParentTradeId':proxyDealId, 'contractState':'New-Allocation', 'newState':swig_pyapi.SWDS_DealUpdated, 'newStateStr':'Done'})
        self.matcher.waitFor({'swAllocatedParentTradeId':proxyDealId, 'contractState':'New-Allocation', 'newState':swig_pyapi.SWDS_DealUpdated, 'newStateStr':'Done'})
        self.enduser.waitFor({'swAllocatedParentTradeId':proxyDealId, 'contractState':'New-Allocation', 'newState':swig_pyapi.SWDS_DealUpdated, 'newStateStr':'Done'})
        self.enduser.waitFor({'swAllocatedParentTradeId':proxyDealId, 'contractState':'New-Allocation', 'newState':swig_pyapi.SWDS_DealUpdated, 'newStateStr':'Done'})
        self.matcher.waitFor({'swAllocatedParentTradeId':proxyDealId, 'contractState':'New-Allocation', 'newState':swig_pyapi.SWDS_DealUpdated, 'newStateStr':'Released'})
        self.matcher.waitFor({'swAllocatedParentTradeId':proxyDealId, 'contractState':'New-Allocation', 'newState':swig_pyapi.SWDS_DealUpdated, 'newStateStr':'Released'})
        self.enduser.waitFor({'swAllocatedParentTradeId':proxyDealId, 'contractState':'New-Allocation', 'newState':swig_pyapi.SWDS_DealUpdated, 'newStateStr':'Released'})
        self.enduser.waitFor({'swAllocatedParentTradeId':proxyDealId, 'contractState':'New-Allocation', 'newState':swig_pyapi.SWDS_DealUpdated, 'newStateStr':'Released'})

    def testProxyPull(self):
        # Matcher submits a deal that generates a proxy, end user picks up, affirms
        # with changes, pulls, affirms again with original data, match.

        overrideValues1 = self.GetOverrideValues()
        matchDealId, matchDVH, proxyDealId, proxyDVH = self.GenerateProxy(overrideValues1)

        # The end user picks up, affirms with changes, and pulls the proxy
        proxyDVH = self.Pickup(self.enduser, proxyDealId, proxyDVH)

        overrideValues2 = self.GetOverrideValues()
        proxyDVH = self.AffirmWithChanges(self.enduser, proxyDealId, proxyDVH, overrideValues2)

        # Collect the matcher's notification of the affirm with changes
        expectedActions = [(proxyDealId,'CptyAllegeUpdated')]
        self.WaitForMatchInfoNotification(self.matcher, proxyDealId, 'New', expectedActions)

        # End user pulls
        proxyDVH = self.enduser.DealPull(proxyDVH)

        expectedActions = [(proxyDealId,'CptyAllegePulled')]
        matchInfoNotification = self.WaitForMatchInfoNotification(self.matcher, proxyDealId, 'New', expectedActions)
        matchersProxyDVH = matchInfoNotification['dvh']

        # Check that the proxy trade is hibernating
        swml = Parse(self.matcher.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, matchersProxyDVH))
        self.assertEqual(GetNode(swml, 'swHibernated').text, "true")

        # End user affirms again with the first set of override values
        proxyDVH = self.AffirmWithChanges(self.enduser, proxyDealId, proxyDVH, overrideValues1)

        # And we get a match
        expectedActions = [(matchDealId,'AllegeUpdated'),
                           (proxyDealId,'Done'),
                           (matchDealId,'MatchWithdrawn')]
        self.WaitForMatchInfoNotification(self.matcher, proxyDealId, 'New', expectedActions)

        self.enduser.waitFor({'dealId':proxyDealId, 'contractState':'New', 'newState':swig_pyapi.SWDS_DealUpdated, 'newStateStr':'Done'})
        self.enduser.waitFor({'dealId':proxyDealId, 'contractState':'New', 'newState':swig_pyapi.SWDS_DealUpdated, 'newStateStr':'Released'})

    def testProxyReject(self):
        # Matcher submits a deal that generates a proxy, end user rejects it.

        overrideValues = self.GetOverrideValues()
        matchDealId, matchDVH, proxyDealId, proxyDVH = self.GenerateProxy(overrideValues)

        # The end user rejects the proxy, which causes the original match trade to be
        # pushed into hibernation. The end user has no further interest in the rejected
        # trade.
        proxyDVH = self.enduser.DealReject(proxyDVH, '')

        # The matcher will be notified.
        expectedActions = [(proxyDealId,'CptyAllegeWithdrawn')]
        self.WaitForMatchInfoNotification(self.matcher, proxyDealId, 'New', expectedActions)

        expectedActions = [(matchDealId,'AllegePushed')]
        matchNotification = self.WaitForMatchInfoNotification(self.matcher, matchDealId, 'New-Match', expectedActions)
        matchDVH = matchNotification['dvh']

        # Check that the match trade is hibernating
        swml = Parse(self.matcher.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, matchDVH))
        self.assertEqual(GetNode(swml, 'swHibernated').text, "true")

        # Add the match deal to the clean-up list
        self.matcherDeals.append((matchDealId, matchDVH))

    def testProxyWithdraw1(self):
        # Matcher submits a deal that generates a proxy, end user picks up
        # and withdraws the proxy - ie end user withdraws when end user has
        # control of the proxy.

        overrideValues = self.GetOverrideValues()
        matchDealId, matchDVH, proxyDealId, proxyDVH = self.GenerateProxy(overrideValues)

        # The end user picks up and withdraws the proxy
        proxyDVH = self.Pickup(self.enduser, proxyDealId, proxyDVH)
        proxyDVH = self.Withdraw(self.enduser, proxyDealId, proxyDVH)

        # The matcher will be notified.
        expectedActions = [(proxyDealId,'CptyAllegeWithdrawn')]
        self.WaitForMatchInfoNotification(self.matcher, proxyDealId, 'New', expectedActions)

        expectedActions = [(matchDealId,'AllegePushed')]
        matchNotification = self.WaitForMatchInfoNotification(self.matcher, matchDealId, 'New-Match', expectedActions)
        matchDVH = matchNotification['dvh']

        # Check that the match trade is hibernating
        swml = Parse(self.matcher.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, matchDVH))
        self.assertEqual(GetNode(swml, 'swHibernated').text, "true")

        # Add the match deal to the clean-up list
        self.matcherDeals.append((matchDealId, matchDVH))

    def testProxyWithdraw2(self):
        # Matcher submits a deal that generates a proxy, end user picks up
        # the proxy, affirms with changes, and withdraws - ie end user withdraws
        # when matcher has control of the proxy.

        overrideValues = self.GetOverrideValues()
        matchDealId, matchDVH, proxyDealId, proxyDVH = self.GenerateProxy(overrideValues)

        # The end user picks up, affirms with changes, and withdraws the proxy
        proxyDVH = self.Pickup(self.enduser, proxyDealId, proxyDVH)

        overrideValues = self.GetOverrideValues()
        proxyDVH = self.AffirmWithChanges(self.enduser, proxyDealId, proxyDVH, overrideValues)

        # Collect the matcher's notification of the update
        expectedActions = [(proxyDealId,'CptyAllegeUpdated')]
        self.WaitForMatchInfoNotification(self.matcher, proxyDealId, 'New', expectedActions)

        # End user withdraws
        proxyDVH = self.Withdraw(self.enduser, proxyDealId, proxyDVH)

        # The matcher will be notified.
        expectedActions = [(proxyDealId,'CptyAllegeWithdrawn')]
        self.WaitForMatchInfoNotification(self.matcher, proxyDealId, 'New', expectedActions)

        expectedActions = [(matchDealId,'AllegePushed')]
        matchNotification = self.WaitForMatchInfoNotification(self.matcher, matchDealId, 'New-Match', expectedActions)
        matchDVH = matchNotification['dvh']

        # Check that the match trade is hibernating
        swml = Parse(self.matcher.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, matchDVH))
        self.assertEqual(GetNode(swml, 'swHibernated').text, "true")

        # Add the match deal to the clean-up list
        self.matcherDeals.append((matchDealId, matchDVH))

    def testMatchPull1(self):
        # Matcher submits a deal that generates a proxy, and then MatchPulls
        # the match deal.

        overrideValues = self.GetOverrideValues()
        matchDealId, matchDVH, proxyDealId, proxyDVH = self.GenerateProxy(overrideValues)

        # Matcher pulls. The linked proxy will be withdrawn.
        matchDVH = self.matcher.MatchPull(matchDVH)

        expectedActions = [(matchDealId,'AllegePulled')]
        matchNotification = self.WaitForMatchInfoNotification(self.matcher, matchDealId, 'New-Match', expectedActions)
        matchDVH = matchNotification['dvh']

        expectedActions = [(proxyDealId,'CptyAllegeWithdrawn')]
        self.WaitForMatchInfoNotification(self.matcher, proxyDealId, 'New', expectedActions)

        # Get the end user's notification. The end user hasn't picked the deal up
        # so there's nothing more to be done.
        self.enduser.waitFor({'dealId':proxyDealId, 'contractState':'New', 'newState':swig_pyapi.SWDS_Terminated, 'newStateStr':'Withdrawn'})

        # Check that the match trade is hibernating
        swml = Parse(self.matcher.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, matchDVH))
        self.assertEqual(GetNode(swml, 'swHibernated').text, "true")

        # Add the match deal to the clean-up list
        self.matcherDeals.append((matchDealId, matchDVH))

    def testMatchPull2(self):
        # Matcher submits a deal that generates a proxy, end user affirms the
        # proxy with changes, matcher MatchPulls the match deal.

        overrideValues = self.GetOverrideValues()
        matchDealId, matchDVH, proxyDealId, proxyDVH = self.GenerateProxy(overrideValues)

        # The end user picks up and affirms with changes
        proxyDVH = self.Pickup(self.enduser, proxyDealId, proxyDVH)

        overrideValues = self.GetOverrideValues()
        proxyDVH = self.AffirmWithChanges(self.enduser, proxyDealId, proxyDVH, overrideValues)

        # Collect the matcher's notification of the update
        expectedActions = [(proxyDealId,'CptyAllegeUpdated')]
        self.WaitForMatchInfoNotification(self.matcher, proxyDealId, 'New', expectedActions)

        # Matcher pulls. The linked proxy will be withdrawn.
        matchDVH = self.matcher.MatchPull(matchDVH)

        expectedActions = [(matchDealId,'AllegePulled')]
        matchNotification = self.WaitForMatchInfoNotification(self.matcher, matchDealId, 'New-Match', expectedActions)
        matchDVH = matchNotification['dvh']

        expectedActions = [(proxyDealId,'CptyAllegeWithdrawn')]
        self.WaitForMatchInfoNotification(self.matcher, proxyDealId, 'New', expectedActions)

        # Get the end user's notifications.
        proxyDVH = self.enduser.waitFor({'dealId':proxyDealId, 'contractState':'New', 'newState':swig_pyapi.SWDS_AwaitingAcknowledgement, 'newStateStr':'Withdrawn'})['dvh']
        proxyDVH = self.enduser.waitFor({'dealId':proxyDealId, 'contractState':'New', 'newState':swig_pyapi.SWDS_DealUpdated, 'newStateStr':'Cancelled'})['dvh']

        proxyDVH = self.Acknowledge(self.enduser, proxyDealId, proxyDVH)

        # Check that the match trade is hibernating
        swml = Parse(self.matcher.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, matchDVH))
        self.assertEqual(GetNode(swml, 'swHibernated').text, "true")

        # Add the match deal to the clean-up list
        self.matcherDeals.append((matchDealId, matchDVH))

    def testMatchPush1(self):
        # Matcher submits a deal that generates a proxy, matcher attempts
        # to MatchPush the proxy, which will fail.

        overrideValues = self.GetOverrideValues()
        matchDealId, matchDVH, proxyDealId, proxyDVH = self.GenerateProxy(overrideValues)

        # The matcher needs a DVH for the proxy deal
        matchersProxyDVH = self.matcher.DealGetVersionHandle(proxyDealId, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)

        # Try to push before end user pickup...
        self.assertAPIError(self.matcher.MatchPush, (matchersProxyDVH,), swig_pyapi.SWERR_ActionUnavailable)

        proxyDVH = self.Pickup(self.enduser, proxyDealId, proxyDVH)

        # ... after pickup ...
        matchersProxyDVH = self.matcher.DealGetVersionHandle(proxyDealId, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
        self.assertAPIError(self.matcher.MatchPush, (matchersProxyDVH,), swig_pyapi.SWERR_ActionUnavailable)

        overrideValues = self.GetOverrideValues()
        proxyDVH = self.AffirmWithChanges(self.enduser, proxyDealId, proxyDVH, overrideValues)

        # (Collect the matcher's notification of the update)
        expectedActions = [(proxyDealId,'CptyAllegeUpdated')]
        self.WaitForMatchInfoNotification(self.matcher, proxyDealId, 'New', expectedActions)

        # ... and after affirm.
        matchersProxyDVH = self.matcher.DealGetVersionHandle(proxyDealId, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
        self.assertAPIError(self.matcher.MatchPush, (matchersProxyDVH,), swig_pyapi.SWERR_ActionUnavailable)

        # Add the deals to the clean-up list
        self.matcherDeals.append((matchDealId, matchDVH))
        self.enduserDeals.append((proxyDealId, proxyDVH))

    def testMatchDelete1(self):
        # Matcher submits a deal that generates a proxy, and then MatchDeletes
        # the match deal.

        overrideValues = self.GetOverrideValues()
        matchDealId, matchDVH, proxyDealId, proxyDVH = self.GenerateProxy(overrideValues)

        # Matcher deletes. The linked proxy will be withdrawn.
        self.matcher.MatchDelete(matchDVH)

        expectedActions = [(matchDealId,'AllegeWithdrawn')]
        self.WaitForMatchInfoNotification(self.matcher, matchDealId, 'New-Match', expectedActions)

        expectedActions = [(proxyDealId,'CptyAllegeWithdrawn')]
        self.WaitForMatchInfoNotification(self.matcher, proxyDealId, 'New', expectedActions)

        # Get the end user's notification. The end user hasn't picked the deal up
        # so there's nothing more to be done.
        self.enduser.waitFor({'dealId':proxyDealId, 'contractState':'New', 'newState':swig_pyapi.SWDS_Terminated, 'newStateStr':'Withdrawn'})

    def testMatchDelete2(self):
        # Matcher submits a deal that generates a proxy, end user affirms the
        # proxy with changes, matcher MatchDeletes the match deal.

        overrideValues = self.GetOverrideValues()
        matchDealId, matchDVH, proxyDealId, proxyDVH = self.GenerateProxy(overrideValues)

        # The end user picks up and affirms with changes
        proxyDVH = self.Pickup(self.enduser, proxyDealId, proxyDVH)

        overrideValues = self.GetOverrideValues()
        proxyDVH = self.AffirmWithChanges(self.enduser, proxyDealId, proxyDVH, overrideValues)

        # Collect the matcher's notification of the update
        expectedActions = [(proxyDealId,'CptyAllegeUpdated')]
        self.WaitForMatchInfoNotification(self.matcher, proxyDealId, 'New', expectedActions)

        # Matcher deletes. The linked proxy will be withdrawn.
        self.matcher.MatchDelete(matchDVH)

        expectedActions = [(matchDealId,'AllegeWithdrawn')]
        self.WaitForMatchInfoNotification(self.matcher, matchDealId, 'New-Match', expectedActions)

        expectedActions = [(proxyDealId,'CptyAllegeWithdrawn')]
        self.WaitForMatchInfoNotification(self.matcher, proxyDealId, 'New', expectedActions)

        # Get the end user's notifications.
        proxyDVH = self.enduser.waitFor({'dealId':proxyDealId, 'contractState':'New', 'newState':swig_pyapi.SWDS_AwaitingAcknowledgement, 'newStateStr':'Withdrawn'})['dvh']
        proxyDVH = self.enduser.waitFor({'dealId':proxyDealId, 'contractState':'New', 'newState':swig_pyapi.SWDS_DealUpdated, 'newStateStr':'Cancelled'})['dvh']

        proxyDVH = self.Acknowledge(self.enduser, proxyDealId, proxyDVH)

    def testMatchUpdate1(self):
        # Matcher submits a deal that generates a proxy, and then submits an update
        # before the end user picks the proxy up. End user then affirms the updated
        # deal.

        overrideValues = self.GetOverrideValues()
        matchDealId, matchDVH, proxyDealId, proxyDVH = self.GenerateProxy(overrideValues)

        # Update
        updateSWDML = self.matcher.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, matchDVH)
        overrideValues = self.GetOverrideValues()
        for k, v in overrideValues.iteritems():
            updateSWDML = SetValue(updateSWDML, k, v)
        matchDVH = self.matcher.MatchUpdate(matchDVH, updateSWDML, PrivateData(), '')

        # Collect update notifications
        # We expect the end user to get two notifications. The proxy is first pulled
        # back to the matcher side, and then an affirm with changes is sent. The
        # end user is told of the new DVHs generated by these events, but because the
        # deal is not yet picked up, that's all he gets.
        expectedActions = [(matchDealId,'AllegeUpdated')]
        self.WaitForMatchInfoNotification(self.matcher, matchDealId, 'New-Match', expectedActions)

        expectedActions = [(proxyDealId,'CptyAllegeUpdated'),
                           (proxyDealId,'CptyAllegePulled')]
        self.WaitForMatchInfoNotification(self.matcher, proxyDealId, 'New', expectedActions)

        proxyDVH = self.enduser.waitFor({'dealId':proxyDealId, 'contractState':'New', 'newState':swig_pyapi.SWDS_PendingDirectDealWithMe, 'newStateStr':'Pending'})['dvh']
        proxyDVH = self.enduser.waitFor({'dealId':proxyDealId, 'contractState':'New', 'newState':swig_pyapi.SWDS_PendingDirectDealWithMe, 'newStateStr':'Pending'})['dvh']

        # The end user picks up and affirms the updated proxy without changes...
        proxyDVH = self.Pickup(self.enduser, proxyDealId, proxyDVH)
        proxyDVH = self.AffirmWithNoChanges(self.enduser, proxyDealId, proxyDVH)

        # ...this causes the proxy to match with the original match deal, which is withdrawm
        # Collect the notifications indicating that has happened.
        expectedActions = [(matchDealId,'AllegeUpdated'),
                           (proxyDealId,'Done'),
                           (matchDealId,'MatchWithdrawn')]
        self.WaitForMatchInfoNotification(self.matcher, proxyDealId, 'New', expectedActions)

        self.enduser.waitFor({'dealId':proxyDealId, 'contractState':'New', 'newState':swig_pyapi.SWDS_DealUpdated, 'newStateStr':'Done'})
        self.enduser.waitFor({'dealId':proxyDealId, 'contractState':'New', 'newState':swig_pyapi.SWDS_DealUpdated, 'newStateStr':'Released'})

    def testMatchUpdate2(self):
        # Matcher submits a deal that generates a proxy, end user picks up the
        # proxy, matcher updates the match deal.

        overrideValues = self.GetOverrideValues()
        matchDealId, matchDVH, proxyDealId, proxyDVH = self.GenerateProxy(overrideValues)

        # Pickup
        proxyDVH = self.Pickup(self.enduser, proxyDealId, proxyDVH)

        # Update
        updateSWDML = self.matcher.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, matchDVH)
        overrideValues = self.GetOverrideValues()
        for k, v in overrideValues.iteritems():
            updateSWDML = SetValue(updateSWDML, k, v)
        matchDVH = self.matcher.MatchUpdate(matchDVH, updateSWDML, PrivateData(), '')

        # Collect update notifications
        # We expect the end user to get three notifications: the pull back to the
        # matcher side; the matcher's affirm with changes; and the 'my turn to do
        # something' notification.
        expectedActions = [(matchDealId,'AllegeUpdated')]
        self.WaitForMatchInfoNotification(self.matcher, matchDealId, 'New-Match', expectedActions)

        expectedActions = [(proxyDealId,'CptyAllegeUpdated'),
                           (proxyDealId,'CptyAllegePulled')]
        self.WaitForMatchInfoNotification(self.matcher, proxyDealId, 'New', expectedActions)

        proxyDVH = self.enduser.waitFor({'dealId':proxyDealId, 'contractState':'New', 'newState':swig_pyapi.SWDS_AwaitingCptyAction, 'newStateStr':'Pending'})['dvh']
        proxyDVH = self.enduser.waitFor({'dealId':proxyDealId, 'contractState':'New', 'newState':swig_pyapi.SWDS_DealUpdated, 'newStateStr':'CptyAffirm'})['dvh']
        proxyDVH = self.enduser.waitFor({'dealId':proxyDealId, 'contractState':'New', 'newState':swig_pyapi.SWDS_AwaitingMyAction, 'newStateStr':'Pending'})['dvh']

        # The end user affirms the updated proxy without changes...
        proxyDVH = self.AffirmWithNoChanges(self.enduser, proxyDealId, proxyDVH)

        # ...this causes the proxy to match with the original match deal, which is withdrawm
        # Collect the notifications indicating that has happened.
        expectedActions = [(matchDealId,'AllegeUpdated'),
                           (proxyDealId,'Done'),
                           (matchDealId,'MatchWithdrawn')]
        self.WaitForMatchInfoNotification(self.matcher, proxyDealId, 'New', expectedActions)

        self.enduser.waitFor({'dealId':proxyDealId, 'contractState':'New', 'newState':swig_pyapi.SWDS_DealUpdated, 'newStateStr':'Done'})
        self.enduser.waitFor({'dealId':proxyDealId, 'contractState':'New', 'newState':swig_pyapi.SWDS_DealUpdated, 'newStateStr':'Released'})

    def testMatchUpdate3(self):
        # Matcher submits a deal that generates a proxy, end user picks up the
        # proxy, and affirms with changes. Matcher updates the match deal to be
        # the same, match.

        overrideValues = self.GetOverrideValues()
        matchDealId, matchDVH, proxyDealId, proxyDVH = self.GenerateProxy(overrideValues)

        # Pickup and affirm with changes
        proxyDVH = self.Pickup(self.enduser, proxyDealId, proxyDVH)

        overrideValues = self.GetOverrideValues()
        proxyDVH = self.AffirmWithChanges(self.enduser, proxyDealId, proxyDVH, overrideValues)

        # Collect the matcher's notification of the affirm with changes
        expectedActions = [(proxyDealId,'CptyAllegeUpdated')]
        self.WaitForMatchInfoNotification(self.matcher, proxyDealId, 'New', expectedActions)

        # Update match deal
        updateSWDML = self.matcher.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, matchDVH)
        for k, v in overrideValues.iteritems():
            updateSWDML = SetValue(updateSWDML, k, v)
        matchDVH = self.matcher.MatchUpdate(matchDVH, updateSWDML, PrivateData(), '')

        # ...this causes the proxy to match with the original match deal, which is withdrawm
        # Collect the notifications indicating that has happened.
        expectedActions = [(matchDealId,'AllegeUpdated'),
                           (proxyDealId,'Done'),
                           (matchDealId,'MatchWithdrawn')]
        self.WaitForMatchInfoNotification(self.matcher, proxyDealId, 'New', expectedActions)

        self.enduser.waitFor({'dealId':proxyDealId, 'contractState':'New', 'newState':swig_pyapi.SWDS_DealUpdated, 'newStateStr':'Done'})
        self.enduser.waitFor({'dealId':proxyDealId, 'contractState':'New', 'newState':swig_pyapi.SWDS_DealUpdated, 'newStateStr':'Released'})

    def testMatchUpdate4(self):
        # Matcher submits a deal that generates a proxy, end user picks up the
        # proxy, and affirms with changes. Matcher updates the match deal with
        # no changes. This generates an affirm with changes for the end user.
        # End user affirms with no changes, match.

        overrideValues = self.GetOverrideValues()
        matchDealId, matchDVH, proxyDealId, proxyDVH = self.GenerateProxy(overrideValues)

        # Pickup and affirm with changes
        proxyDVH = self.Pickup(self.enduser, proxyDealId, proxyDVH)

        overrideValues = self.GetOverrideValues()
        proxyDVH = self.AffirmWithChanges(self.enduser, proxyDealId, proxyDVH, overrideValues)

        # Collect the matcher's notification of the affirm with changes
        expectedActions = [(proxyDealId,'CptyAllegeUpdated')]
        self.WaitForMatchInfoNotification(self.matcher, proxyDealId, 'New', expectedActions)

        # Update match deal - no changes (but it will generate an affirm with changes
        # on the end user's deal).
        updateSWDML = self.matcher.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, matchDVH)
        matchDVH = self.matcher.MatchUpdate(matchDVH, updateSWDML, PrivateData(), '')

        expectedActions = [(matchDealId,'AllegeUpdated')]
        self.WaitForMatchInfoNotification(self.matcher, matchDealId, 'New-Match', expectedActions)

        expectedActions = [(proxyDealId,'CptyAllegeUpdated'),
                           (proxyDealId,'CptyAllegePulled')]
        self.WaitForMatchInfoNotification(self.matcher, proxyDealId, 'New', expectedActions)

        # Collect end user's notification of affirm with changes
        proxyDVH = self.enduser.waitFor({'dealId':proxyDealId, 'contractState':'New', 'newState':swig_pyapi.SWDS_DealUpdated, 'newStateStr':'CptyAffirm'})['dvh']
        proxyDVH = self.enduser.waitFor({'dealId':proxyDealId, 'contractState':'New', 'newState':swig_pyapi.SWDS_AwaitingMyAction, 'newStateStr':'Pending'})['dvh']

        # Affirm with no changes
        proxyDVH = self.AffirmWithNoChanges(self.enduser, proxyDealId, proxyDVH)

        # Match
        expectedActions = [(matchDealId,'AllegeUpdated'),
                           (proxyDealId,'Done'),
                           (matchDealId,'MatchWithdrawn')]
        self.WaitForMatchInfoNotification(self.matcher, proxyDealId, 'New', expectedActions)

        self.enduser.waitFor({'dealId':proxyDealId, 'contractState':'New', 'newState':swig_pyapi.SWDS_DealUpdated, 'newStateStr':'Done'})
        self.enduser.waitFor({'dealId':proxyDealId, 'contractState':'New', 'newState':swig_pyapi.SWDS_DealUpdated, 'newStateStr':'Released'})

    def testMatchUpdate5(self):
        # Matcher submits a deal that generates a proxy, end user picks up the
        # proxy, affirms with changes, and pulls the deal back. Matcher updates
        # with the same changes, no match (counterparty has control of the deal).
        # End user affirms with no changes, match.

        overrideValues = self.GetOverrideValues()
        matchDealId, matchDVH, proxyDealId, proxyDVH = self.GenerateProxy(overrideValues)

        # Pickup and affirm with changes
        proxyDVH = self.Pickup(self.enduser, proxyDealId, proxyDVH)

        overrideValues = self.GetOverrideValues()
        proxyDVH = self.AffirmWithChanges(self.enduser, proxyDealId, proxyDVH, overrideValues)

        # Collect the matcher's notification of the affirm with changes
        expectedActions = [(proxyDealId,'CptyAllegeUpdated')]
        self.WaitForMatchInfoNotification(self.matcher, proxyDealId, 'New', expectedActions)

        # Pull
        proxyDVH = self.enduser.DealPull(proxyDVH)

        expectedActions = [(proxyDealId,'CptyAllegePulled')]
        matchInfoNotification = self.WaitForMatchInfoNotification(self.matcher, proxyDealId, 'New', expectedActions)
        matchersProxyDVH = matchInfoNotification['dvh']

        # Check that the proxy trade is hibernating
        swml = Parse(self.matcher.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, matchersProxyDVH))
        self.assertEqual(GetNode(swml, 'swHibernated').text, "true")

        # Update match deal with the same changes as the end user
        updateSWDML = self.matcher.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, matchDVH)
        for k, v in overrideValues.iteritems():
            updateSWDML = SetValue(updateSWDML, k, v)
        matchDVH = self.matcher.MatchUpdate(matchDVH, updateSWDML, PrivateData(), '')

        expectedActions = [(matchDealId,'AllegeUpdated')]
        self.WaitForMatchInfoNotification(self.matcher, matchDealId, 'New-Match', expectedActions)

        # End user affirms with no changes
        proxyDVH = self.AffirmWithNoChanges(self.enduser, proxyDealId, proxyDVH)

        # Match
        expectedActions = [(matchDealId,'AllegeUpdated'),
                           (proxyDealId,'Done'),
                           (matchDealId,'MatchWithdrawn')]
        self.WaitForMatchInfoNotification(self.matcher, proxyDealId, 'New', expectedActions)

        self.enduser.waitFor({'dealId':proxyDealId, 'contractState':'New', 'newState':swig_pyapi.SWDS_DealUpdated, 'newStateStr':'Done'})
        self.enduser.waitFor({'dealId':proxyDealId, 'contractState':'New', 'newState':swig_pyapi.SWDS_DealUpdated, 'newStateStr':'Released'})


if __name__ == "__main__":
    PyAPITestProgram()
