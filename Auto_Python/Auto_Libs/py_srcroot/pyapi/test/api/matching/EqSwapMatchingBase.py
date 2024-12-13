from pyapi.util import *
from pyapi.swxml import *
from pyapi.deal import *

import os, time

class TestEqSwapMatchingBase(PyAPITestCase):

    # Return the path to the trade to use in the form '{{path/to/trade}}'
    # This is what the CompleteDirectDeal function expects.
    def GetTrade(self, dealPath, version = '4.9'):
        dealPath = os.path.join('sample_trades/valid/swdml/%s' % version, dealPath)
        return '{{%s}}' % dealPath

    # Get values to override in the trade. We change the values in an attempt to avoid accidental
    # matching.
    # The combination of elements will be unique provided there is at least 1 second between calls.
    # We ensure this by sleeping for a second.
    def GetOverrideValues(self):
        time.sleep(1)
        # 2 digit year, 3 digit day of year, 2 digit hour.
        # numberofUnits must be 8 digits or fewer
        numberOfUnits = int(time.strftime('%g%j%H'))
        # unitPrice must not be zero
        unitPrice = int(time.strftime('%M%S')) + 1
        notional = numberOfUnits * unitPrice

        values = { '//fpml:underlyer/fpml:singleUnderlyer/fpml:openUnits':            str(numberOfUnits),
                   '//fpml:rateOfReturn/fpml:initialPrice/fpml:netPrice/fpml:amount': str(unitPrice),
                   '//fpml:returnLeg/fpml:notional/fpml:notionalAmount/fpml:amount':  str(notional) }
        return values

    def WaitForMatchInfoNotification(self, session, dealId, cs, expected):
        matchInfoNotification = session.waitFor({'dealId':dealId, 'contractState':'%s' % cs, 'newState':swig_pyapi.SWDS_MatchInfo})
        matchInfoXML = Parse(matchInfoNotification['newStateStr'])
        try:
            self.CheckMatchInfo(session, matchInfoXML, expected)
        except:
            print Print(matchInfoNotification['newStateStr'])
            raise
        return matchInfoNotification

    # Check the matching info returned in a matchinfo notification
    # 'expected' is a list of tuples [(trade id, action), (trade id, action), ...]
    # giving the expected action for each trade id
    def CheckMatchInfo(self, session, matchInfoXML, expected):
        # 1. Check for duplicate trade ids using the MW- identifiers
        tradeIds = EvalXPath(matchInfoXML, '//mi:matchInfo/tradeIdentifier/@id')
        self.assertItemsEqual(tradeIds, set(tradeIds))

        # 2. Check that the updated trades are a subset of all the trade ids
        updatedIds = EvalXPath(matchInfoXML, '//mi:matchInfo/updatedTrade/@tradeRef')
        self.assertTrue(set(updatedIds).issubset(tradeIds))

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
            for dvh in GetValues(matchInfoXML, '//mi:matchInfo/tradeIdentifier/fpml:tradeId[2]'):
                session.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, dvh)

    # When match trade submission causes the generation of a proxy trade,
    # the affirmer will be notified via a normal notification.
    # We can't use WaitFor() here because we don't yet know the deal id.
    # Instead, we get the next notification of the expected type, fetch
    # the swml, and check that the override values are the same as in our
    # original submitted deal. This is not absolutely certain, but should
    # be fairly safe.
    def WaitForProxyNotification(self, session, productType, overrideValues, contractState='New'):
        while True:
            for n in session.popNotifications(1000, 1000, justOne=True):
                if (n['productType'] == productType
                    and n['contractState'] == contractState
                    and n['newState'] == swig_pyapi.SWDS_PendingDirectDealWithMe
                    and n['majorVer'] == 1 and n['minorVer'] == 1):
                    swml = Parse(session.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, n['dvh']))
                    if all(GetValue(swml, k) == v for k, v in overrideValues.items()):
                        # Check that the proxy trade is hibernating
                        self.assertEqual(GetValue(swml, 'swHibernated'), "true")
                        return n


    # Code common to several tests.
    # Matcher submits a deal that generates a proxy
    def GenerateProxy(self, matcher, affirmer, overrideValues, allocationValues=None, trade=None, override=None, **kwargs):
        if trade is None:
            # Get the path to the trade to submit
            trade = self.GetTrade(os.path.join('Equity_Index_Swap', 'EqSwapMatch_Party_A_Payer.xml.swdml.xml'))

        # cope with both matching and reporting overrides
        def overrideBoth(swdml):
            if override:
                swdml = override(swdml)
            swdml = CreateTradeXml(swdml, overrideValues)
            return swdml

        # Submit the deal - update it with the given override and allocation values
        if allocationValues != None:
            dealInfo = CompleteDirectDeal(matcher, affirmer, trade, override=overrideBoth, allocations=allocationValues, submitOnly=True, **kwargs)
        else:
            dealInfo = CompleteDirectDeal(matcher, affirmer, trade, override=overrideBoth, submitOnly=True, **kwargs)

        matchDealId = dealInfo['dealId']

        # Collect the matchinfo
        expectedActions = [(matchDealId,'Alleged')]
        matchNotification = self.WaitForMatchInfoNotification(matcher, matchDealId, 'New-Match', expectedActions)
        matchDVH = matchNotification['dvh']

        # Collect the affirmer's notification
        proxyNotification = self.WaitForProxyNotification(affirmer, 'Equity Index Swap', overrideValues)
        proxyDealId = proxyNotification['dealId']
        proxyDVH = proxyNotification['dvh']

        # The matcher will also be notified of the proxy trade.
        expectedActions = [(proxyDealId,'CptyAlleged'),
                           (proxyDealId,'CptyAllegePulled')]
        self.WaitForMatchInfoNotification(matcher, proxyDealId, 'New', expectedActions)

        return matchDealId, matchDVH, proxyDealId, proxyDVH


    # take proxy (allege) deal to released (which also withdraws matching deal)
    def CompleteProxyDeal(self, matcher, affirmer, matchDealId, matchDVH, proxyDealId, proxyDVH, contractState='New', pd={}):

        # get state so we can see whether we need the affirmer to pick up
        dealState = affirmer.DealGetDealState(proxyDVH)

        # The affirmer picks up (if necessary) and affirms the proxy without changes...
        if dealState == swig_pyapi.SWDS_PendingDirectDealWithMe:
            proxyDVH = self.Pickup(affirmer, proxyDealId, proxyDVH, contractState=contractState, privateData=pd['pickup'] if 'pickup' in pd else PrivateData())

        dealState = affirmer.DealGetDealState(proxyDVH)
        if dealState == swig_pyapi.SWDS_AwaitingMyAction:
            proxyDVH = self.AffirmWithNoChanges(affirmer, proxyDealId, proxyDVH, privateData=pd['affirm'] if 'affirm' in pd else PrivateData())

        # ...this causes the proxy to match with the original match deal, which is withdrawn
        # Collect the notifications indicating that has happened.
        expectedActions = [(matchDealId,'AllegeUpdated'),
                            (proxyDealId,'Done'),
                            (matchDealId,'MatchWithdrawn')]
        self.WaitForMatchInfoNotification(matcher, proxyDealId, contractState, expectedActions)

        proxyDVH = affirmer.waitFor({'dealId':proxyDealId, 'contractState':contractState, 'newState':swig_pyapi.SWDS_DealUpdated, 'newStateStr':'Done'})['dvh']

        # The affirmer releases, and we're done
        proxyDVH = self.Release(affirmer, proxyDealId, proxyDVH, contractState=contractState, privateData=pd['release'] if 'release' in pd else PrivateData())

    # SuggestMatch here as shared by matching and reporting tests
    def SuggestMatch(self, matcher, affirmer, tradePay, tradeRec, override=None, reverseTags=None, **kwargs):
        # Matcher submits a deal that doesn't generate a proxy; affirmer submits
        # a deal that doesn't match. Matcher suggests affirmer's deal is updated.

        # cope with both matching and reporting overrides
        def overrideBoth(swdml):
            if override:
                swdml = override(swdml)
            swdml = CreateTradeXml(swdml, self.GetOverrideValues())
            return swdml

        def overrideReverse(swdml):
            if override:
                swdml = override(swdml)
                if reverseTags != None:
                    swdml = ReverseDeal(swdml, tags=reverseTags)
            swdml = CreateTradeXml(swdml, self.GetOverrideValues())
            return swdml

        # Matcher submits
        dealInfo = CompleteDirectDeal(matcher, affirmer, tradeRec, override=overrideBoth, submitOnly=True, **kwargs)
        matchDealId = dealInfo['dealId']

        # Collect the matchinfo
        expectedActions = [(matchDealId,'Alleged')]
        matchNotification = self.WaitForMatchInfoNotification(matcher, matchDealId, 'New-Match', expectedActions)
        matchDVH = matchNotification['dvh']

        # Affirmer submits
        dealInfo = CompleteDirectDeal(affirmer, matcher, tradePay, override=overrideReverse, submitOnly=True, **kwargs)
        affirmDealId = dealInfo['dealId']

        # Matcher will be notified
        expectedActions = [(affirmDealId,'CptyAlleged')]
        matchNotification = self.WaitForMatchInfoNotification(matcher, affirmDealId, 'New', expectedActions)
        matchersAffirmDVH = matchNotification['dvh']

        # Matcher suggests
        matchDVH = matcher.DealSuggestMatch(matchDVH, matchersAffirmDVH)

        # Collect the notifications
        # The matcher will see upates to the affirmer's deal, which has been
        # linked to the match deal and hibernated, and to the match deal
        # which has been linked to the affirmer's deal.
        # The affirmer will see the affirm deal picked up and updated.
        expectedActions = [(affirmDealId,'CptyAllegeUpdated'),
                            (affirmDealId,'CptyAllegePulled')]
        self.WaitForMatchInfoNotification(matcher, affirmDealId, 'New', expectedActions)

        expectedActions = [(matchDealId,'AllegeUpdated')]
        self.WaitForMatchInfoNotification(matcher, matchDealId, 'New-Match', expectedActions)

        affirmDVH = affirmer.waitFor({'dealId':affirmDealId, 'contractState':'New', 'newState':swig_pyapi.SWDS_AwaitingCptyAction, 'newStateStr':'Pending'})['dvh']
        affirmDVH = affirmer.waitFor({'dealId':affirmDealId, 'contractState':'New', 'newState':swig_pyapi.SWDS_DealUpdated, 'newStateStr':'CptyAffirm'})['dvh']
        affirmDVH = affirmer.waitFor({'dealId':affirmDealId, 'contractState':'New', 'newState':swig_pyapi.SWDS_AwaitingMyAction, 'newStateStr':'Pending'})['dvh']

        # Affirmer affirms with no changes, match
        affirmDVH = self.AffirmWithNoChanges(affirmer, affirmDealId, affirmDVH)

        expectedActions = [(matchDealId,'AllegeUpdated'),
                            (affirmDealId,'Done'),
                            (matchDealId,'MatchWithdrawn')]
        self.WaitForMatchInfoNotification(matcher, affirmDealId, 'New', expectedActions)

        affirmDVH = affirmer.waitFor({'dealId':affirmDealId, 'contractState':'New', 'newState':swig_pyapi.SWDS_DealUpdated, 'newStateStr':'Done'})['dvh']

        affirmDVH = self.Release(affirmer, affirmDealId, affirmDVH)

        return matchDealId, affirmDealId

    # User Actions
    def Pickup(self, user, dealId, DVH, contractState='New', privateData=PrivateData()):
        DVH1 = user.DealPickup(DVH, privateData)
        DVH2 = user.waitFor({'dealId':dealId, 'contractState':contractState, 'newState':swig_pyapi.SWDS_DealUpdated, 'newStateStr':'PickedUp'})['dvh']
        self.assertEqual(DVH1, DVH2)
        return DVH1

    def AffirmWithChanges(self, user, dealId, DVH, overrideValues, contractState='New'):
        affirmSWDML = user.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, DVH)

        for k, v in overrideValues.iteritems():
            affirmSWDML = SetValue(affirmSWDML, k, v)

        DVH1 = user.DealAffirm(DVH, affirmSWDML, PrivateData(), '')
        DVH2 = user.waitFor({'dealId':dealId, 'contractState':contractState, 'newState':swig_pyapi.SWDS_DealUpdated, 'newStateStr':'Affirm'})['dvh']

        self.assertEqual(DVH1, DVH2)
        return DVH1

    def UpdateMatch(self, user, DVH, overrideValues = None):
        swdml = user.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, DVH)
        if overrideValues != None:
            for k, v in overrideValues.iteritems():
                swdml = SetValue(swdml, k, v)
        DVH1 = user.MatchUpdate(DVH, swdml, PrivateData(), '')
        return DVH1

    def AffirmWithNoChanges(self, user, dealId, DVH, privateData=PrivateData()):
        DVH1 = user.DealAffirm(DVH, '', privateData, '')
        return DVH1

    def Withdraw(self, user, dealId, DVH, contractState='New'):
        DVH1 = user.DealWithdraw(DVH)
        DVH2 = user.waitFor({'dealId':dealId, 'contractState':contractState, 'newState':swig_pyapi.SWDS_DealUpdated, 'newStateStr':'Withdrawn'})['dvh']
        self.assertEqual(DVH1, DVH2)
        return DVH1

    def Release(self, user, dealId, DVH, contractState='New', privateData=PrivateData()):
        DVH1 = user.DealRelease(DVH, privateData)
        DVH2 = user.waitFor({'dealId':dealId, 'contractState':contractState, 'newState':swig_pyapi.SWDS_DealUpdated, 'newStateStr':'Released'})['dvh']
        self.assertEqual(DVH1, DVH2)
        return DVH1

    def Acknowledge(self, user, dealId, DVH, contractState='New'):
        DVH1 = user.DealAcknowledge(DVH)
        DVH2 = user.waitFor({'dealId':dealId, 'contractState':contractState, 'newState':swig_pyapi.SWDS_DealUpdated, 'newStateStr':'CancelAcknowledged'})['dvh']
        self.assertEqual(DVH1, DVH2)
        return DVH1
