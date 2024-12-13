"""API test script for ClosestMatching workflow"""

from pyapi.util import *
from pyapi.swxml import *

import os, time, random, decimal

class TestClosestMatchingWorkflow(PyAPITestCase):

    community_id = 117
    users_config = {
        'additional_chs': 1,
        'ai_users': ['A', 'B', 'D', 'E'],
        'mcas': ['CDS Index'],
        'num_banks_le': 3,
    }
    users = {'A': 'bankAdapi1',
             'B': 'bankBdapi1',
             'C' : 'bankAdapi2',
             'D' : 'bankCdapi1',
             'E' : 'bankDdapi1'}

    COMPARISONROWTRADEREF = "//mi:matchInfo/comparisonRow/@tradeRef"
    SCOREROWTRADEREF = "//mi:matchInfo/comparisonRow/score/@tradeRef"
    UPDATEDTRADEREF = "//mi:matchInfo/updatedTrade/@tradeRef"

    def __LoadDeal(self, dealPath, version = '4.9'):
        dealPath = os.path.join('sample_trades/valid/swdml/%s' % version, dealPath)
        swdml = Parse(self.readSrcFile(dealPath))
        swdml = self.__SetUniqueNotionalValue(swdml)
        return swdml

    def __SetUniqueNotionalValue(self, swdml):
        # For matching, each notional needs to be unique to avoid old trades
        # matching against new tests
        notional = str(int(time.strftime('%Y%j%H%M%S')) - 2010000000000) + '.' + str(int(time.time() * 100) % 100)
        swdml = SetValues(swdml, '//fpml:notionalStepSchedule/fpml:initialValue|//fpml:protectionTerms/fpml:calculationAmount/fpml:amount', notional)
        return swdml

    def __SetAttributes(self, swdml, attrs):
        swdml = Parse(swdml)
        if 'notional' in attrs:
            swdml = self.__SetUniqueNotionalValue(swdml)
            attrs.pop('notional')
        for k, v in attrs.items():
            if k not in ["senderLE", "receiverLE"]:
                SetValue(swdml, k, v)
        return swdml

    def __ReaddressAndMungeMatchDeal(self, swdml, A, B, attrs):
        senderLE = attrs.get("senderLE", None)
        receiverLE = attrs.get("receiverLE", None)
        swdml = ReaddressDirectDeal(swdml, A, B, senderLE = senderLE, receiverLE = receiverLE)
        swdml = self.__SetAttributes(swdml, attrs)
        return swdml

    def __SubmitMatchDeal(self, whoFrom, whoTo, swdml, attrs = {}, pd = PrivateData()):
        recipXML = GetRecipientXml("partyB", whoTo.participantId, whoTo.userName)
        swdml = self.__ReaddressAndMungeMatchDeal(swdml, whoFrom, whoTo, attrs)
        if whoFrom.type == "AI":
            dvh = whoFrom.SubmitNewMatchDeal(swdml, pd, recipXML, "")
        else:
            dvh = whoFrom.SubmitNewDirectDeal(swdml, pd, recipXML, "")
        dealId, _, _, _ = whoFrom.DealGetIDVersionsAndSide(dvh)
        if whoFrom.type == "PI" or swig_pyapi.SW_CAP_MATCHINFO_NOTIFICATIONS not in whoFrom.GetCapabilities():
            whoFrom.waitFor({'dealId':dealId, 'contractState':'New%s' % ('-Match' if whoFrom.type == 'AI' else ''), 'newStateStr':'Sent'})
        return [dealId, dvh]

    def __SubmitMatchDealWaitForMatchInfo(self, whoFrom, whoTo, swdml, deals, attrs = {}, pd = PrivateData()):
        deal = self.__SubmitMatchDeal(whoFrom, whoTo, swdml, attrs, pd)
        deals.append(deal)
        matchInfoWhoFrom = ''
        if whoFrom.type != 'PI':
            matchInfoWhoFrom = self.__WaitForMatchInfoNotification(whoFrom, set([deal[0]]))
        matchInfoWhoTo = ''
        if whoTo.type != 'PI':
            matchInfoWhoTo = self.__WaitForMatchInfoNotification(whoTo, set([deal[0]]), cs = ('New-Match' if whoFrom.type == 'AI' else 'New'))
        return [matchInfoWhoFrom, matchInfoWhoTo]

    def __SubmitMatchUpdate(self, who, deals, attrs = {}, pd = PrivateData()):
        for deal in deals:
            swdml = Parse(who.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal[1]))
            swdml = self.__SetAttributes(swdml, attrs)
            dvh = who.MatchUpdate(deal[1], swdml, pd, "")
            if swig_pyapi.SW_CAP_MATCHINFO_NOTIFICATIONS not in who.GetCapabilities():
                dvh = who.waitFor({'dealId':deal[0], 'contractState':'New-Match', 'newStateStr':'Affirm', 'dvh':dvh})['dvh']
            deal[1] = dvh

    def __WithdrawDeals(self, who, deals):
        for deal in deals:
            dvh = who.MatchDelete(deal[1])
            who.waitFor({'dealId':deal[0], 'dvh':dvh, 'contractState':'New-Match', 'newStateStr':'Withdrawn'})
            deal[1] = dvh

    def __CheckNoNotifications(self, A, B):
        unexpectedExtra = ""
        for session in [A, B]:
            if session.notifications:
                unexpectedExtra = unexpectedExtra + \
                    "User %s has %d unexpected Extra Notifications: %s\n" % (session.userName, len(session.notifications), str(session.notifications))
                session.notifications.clear()
        assert not unexpectedExtra, unexpectedExtra

    def setUp(self):
        PyAPITestCase.setUp(self)
        A, B = self.A, self.B
        self.swdml, self.rSwdml, self.swdmlIRS, self.rSwdmlIRS = self.Init(A, B)
        self.dealA = []
        self.dealB = []

    def tearDown(self):
        A, B = self.A, self.B
        self.Fini(A, self.dealA, B, self.dealB)

    def Init(self, A, B):
        A.SetCapability(swig_pyapi.SW_CAP_MATCHINFO_NOTIFICATIONS, 1)
        B.SetCapability(swig_pyapi.SW_CAP_MATCHINFO_NOTIFICATIONS, 1)

        swdml = self.__LoadDeal(os.path.join('CDS_Index', 'CDSIndexTranche_iTraxx_Asia_ex-Japan_Series_Number_2_Version_1.xml.swdml.xml'))
        rSwdml = ReverseDeal(swdml)

        swdmlIRS = self.__LoadDeal(os.path.join('SingleCurrencyInterestRateSwap', 'o_USD_VANILLA_PAY.xml.swdml.xml'), version = '4.2')
        rSwdmlIRS = ReverseDeal(swdmlIRS)

        decimal.getcontext().prec = 8

        return swdml, rSwdml, swdmlIRS, rSwdmlIRS

    def Fini(self, A, dealA, B, dealB):
        # A and B withdraw
        A.SetCapability(swig_pyapi.SW_CAP_MATCHINFO_NOTIFICATIONS, 0)
        B.SetCapability(swig_pyapi.SW_CAP_MATCHINFO_NOTIFICATIONS, 0)

        self.__WithdrawDeals(A, dealA)
        self.__WithdrawDeals(B, dealB)

    def __CheckXPaths(self, deals, matchInfoXML):
        matchInfoXML = Parse(matchInfoXML)
        # Check some xpaths
        for deal in deals:
            self.assertEqual(
                    len(EvalXPath(matchInfoXML, "//mi:matchInfo/tradeIdentifier[@id='MW-%s']" % deal[0])), 1)
            self.assertEqual(
                    GetValue(matchInfoXML, "//mi:matchInfo/tradeIdentifier[@id='MW-%s']/fpml:tradeId[2]" % deal[0]), deal[1])

    def __CheckDVHs(self, session, deals, matchInfoXML):
        for deal in deals:
            session.DealGetSWML(swig_pyapi.SWML_RECOMMENDED,
                    GetValue(matchInfoXML, "//mi:matchInfo/tradeIdentifier[@id='MW-%s']/fpml:tradeId[2]" % deal[0]))

    def __CheckXML(self, session, matchInfoXML):
        tiRefs = EvalXPath(matchInfoXML, '//mi:matchInfo/tradeIdentifier/@id')
        tiRefs.sort()
        tiRefsSet = list(set(tiRefs))
        tiRefsSet.sort()
        self.assertListEqual(tiRefs, tiRefsSet)

        upRefs = set(EvalXPath(matchInfoXML, self.UPDATEDTRADEREF))
        self.assertTrue(upRefs.issubset(tiRefs))

        tiRefs = set(EvalXPath(matchInfoXML, '//mi:matchInfo/tradeIdentifier/fpml:tradeId[1]/text()'))

        self.__CheckTradeRefContains(self.UPDATEDTRADEREF, matchInfoXML, tiRefs)
        self.__CheckTradeRefContains(self.COMPARISONROWTRADEREF, matchInfoXML, tiRefs)
        self.__CheckTradeRefContains(self.SCOREROWTRADEREF, matchInfoXML, tiRefs)

        actions = EvalXPath(matchInfoXML, '//mi:matchInfo/updatedTrade/@action')
        self.assertTrue(set(actions).issubset(
            ["Alleged", "CptyAlleged", "AllegeUpdated",
             "CptyAllegeUpdated", "AllegeWithdrawn", "CptyAllegeWithdrawn", "Done", "MatchWithdrawn"]))

        DVHs = EvalXPath(matchInfoXML, '//mi:matchInfo/tradeIdentifier/fpml:tradeId[2]/text()')
        for dvh in DVHs:
            session.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, dvh)

    def __CheckTradeRefContains(self, path, xml, refs):
        values = set(x[3:] for x in EvalXPath(xml, path))
        self.assertTrue(values.issubset(refs))

    def __CheckTradeRefSubsets(self, path, xml, deals, emptyIntersection = False):
        values = set(int(x[3:]) for x in EvalXPath(xml, path))
        deals = set(deals)
        if emptyIntersection:
            self.assertTrue(not deals.intersection(values))
        else:
            self.assertTrue(deals.issubset(values))

    def __CheckDealCompareXML(self, xml, deals, attrs):
        xml = Parse(xml)
        self.assertListEqual([int(x) for x in GetValues(xml, '//Trade/tradeId')], deals)
        for (k, v) in attrs.iteritems():
            for expected, actual in zip(v, GetValues(xml, "//swTemplatedField[@id='%s']" % k)):
                self.assertEqual(expected, actual)

    def __WaitForMatchInfoNotification(self, session, dealId, cs = "New-Match"):
        matchInfoXML = Parse(
            session.waitFor(
                {'dealId':dealId, 'contractState':'%s' % cs, 'newState':swig_pyapi.SWDS_MatchInfo})['newStateStr'])
        self.__CheckXML(session, matchInfoXML)
        return matchInfoXML

    def testAS_BS(self):
        """A submits, B submits a perfect match """

        A, B = self.A, self.B

        self.__SubmitMatchDealWaitForMatchInfo(A, B, self.swdml, self.dealA)

        self.dealB.append(self.__SubmitMatchDeal(B, A, self.rSwdml))

        dealIds = set(x[0] for x in self.dealA + self.dealB)

        self.__WaitForMatchInfoNotification(A, dealIds)
        self.__WaitForMatchInfoNotification(B, dealIds)

        A.waitFor({'dealId':dealIds, 'contractState':'New-Match', 'newStateStr':'Released'})
        B.waitFor({'dealId':dealIds, 'contractState':'New-Match', 'newStateStr':'Released'})

        self.dealA.pop()
        self.dealB.pop()

    def _getUpdatedTradeId(self, xml, action):
        return int(EvalXPath(xml, "//mi:matchInfo/updatedTrade[@action='%s']/@tradeRef" % action)[0][3:])


    def testAS2_BS(self):
        """A submits two trades, B submits a perfect match against both of them"""

        A, B = self.A, self.B

        for i in xrange(0, 2):
            self.__SubmitMatchDealWaitForMatchInfo(A, B, self.swdml, self.dealA)

        self.dealB.append(self.__SubmitMatchDeal(B, A, self.rSwdml))

        dealIds = set(x[0] for x in self.dealA + self.dealB)
        matchInfoA = self.__WaitForMatchInfoNotification(A, dealIds)
        matchInfoB = self.__WaitForMatchInfoNotification(B, dealIds)

        A.waitFor({'dealId':dealIds, 'contractState':'New-Match', 'newStateStr':'Released'})
        B.waitFor({'dealId':dealIds, 'contractState':'New-Match', 'newStateStr':'Released'})

        matchWithdrawnDealId = self._getUpdatedTradeId(matchInfoA, 'MatchWithdrawn')
        doneDealId = self._getUpdatedTradeId(matchInfoA, 'Done')

        self.dealA = [i for i in self.dealA if i[0] != matchWithdrawnDealId and i[0] != doneDealId]
        self.dealB = [i for i in self.dealB if i[0] != matchWithdrawnDealId and i[0] != doneDealId]

    def testAS_BSN_BS(self):
        """A submits, B submits a close match, B submits a perfect match"""

        A, B = self.A, self.B

        self.__SubmitMatchDealWaitForMatchInfo(A, B, self.swdml, self.dealA)
        self.__SubmitMatchDealWaitForMatchInfo(B, A, self.rSwdml, self.dealB, {'fixedRate': 0.1})

        self.dealB.append(self.__SubmitMatchDeal(B, A, self.rSwdml, {'fixedRate': 0.0055} ))

        dealIds = set(x[0] for x in self.dealA + self.dealB)
        matchInfoA = self.__WaitForMatchInfoNotification(A, dealIds)
        matchInfoB = self.__WaitForMatchInfoNotification(B, dealIds)

        A.waitFor({'dealId':dealIds, 'contractState':'New-Match', 'newStateStr':'Released'})
        B.waitFor({'dealId':dealIds, 'contractState':'New-Match', 'newStateStr':'Released'})

        matchWithdrawnDealId = self._getUpdatedTradeId(matchInfoA, 'MatchWithdrawn')
        doneDealId = self._getUpdatedTradeId(matchInfoA, 'Done')

        self.dealA = [i for i in self.dealA if i[0] != matchWithdrawnDealId and i[0] != doneDealId]
        self.dealB = [i for i in self.dealB if i[0] != matchWithdrawnDealId and i[0] != doneDealId]

    def testAS2_BSN(self):
        """A submits two trades, B submits a close match"""

        A, B = self.A, self.B

        for i in xrange(0, 2):
            self.__SubmitMatchDealWaitForMatchInfo(A, B, self.swdml, self.dealA)

        matchInfoB, matchInfoA = self.__SubmitMatchDealWaitForMatchInfo(B, A, self.rSwdml, self.dealB, {'fixedRate': 0.1})

        self.__CheckTradeRefSubsets(self.COMPARISONROWTRADEREF, matchInfoA, [self.dealA[0][0], self.dealA[1][0]])
        self.__CheckTradeRefSubsets(self.SCOREROWTRADEREF, matchInfoA, [self.dealB[0][0]])

        self.__CheckTradeRefSubsets(self.COMPARISONROWTRADEREF, matchInfoB, [self.dealB[0][0]])
        self.__CheckTradeRefSubsets(self.SCOREROWTRADEREF, matchInfoB, [self.dealA[0][0], self.dealA[1][0]])

    def testAS_AMD_BS_BMD(self):
        """A submits, A withdraws, B submits, B withdraws"""

        A, B = self.A, self.B

        self.__SubmitMatchDealWaitForMatchInfo(A, B, self.swdml, self.dealA)

        A.MatchDelete(self.dealA[0][1])
        matchInfoA = self.__WaitForMatchInfoNotification(A, self.dealA[0][0])
        matchInfoB = self.__WaitForMatchInfoNotification(B, self.dealA[0][0])

        self.__CheckTradeRefSubsets(self.COMPARISONROWTRADEREF, matchInfoA, [self.dealA[0][0]], emptyIntersection = True)

        self.__SubmitMatchDealWaitForMatchInfo(B, A, self.rSwdml, self.dealB)

        B.MatchDelete(self.dealB[0][1])
        matchInfoA = self.__WaitForMatchInfoNotification(A, self.dealB[0][0])
        matchInfoB = self.__WaitForMatchInfoNotification(B, self.dealB[0][0])

        self.__CheckTradeRefSubsets(self.COMPARISONROWTRADEREF, matchInfoB, [self.dealB[0][0]], emptyIntersection = True)

        self.dealA.pop()
        self.dealB.pop()

    def testAS2_BSN_BMD(self):
        """A submits two trades, B submits a close match, B withdraws"""

        A, B = self.A, self.B

        for i in xrange(0, 2):
            self.__SubmitMatchDealWaitForMatchInfo(A, B, self.swdml, self.dealA)
        self.__SubmitMatchDealWaitForMatchInfo(B, A, self.rSwdml, self.dealB, {'fixedRate': 0.1})

        B.MatchDelete(self.dealB[0][1])
        matchInfoA = self.__WaitForMatchInfoNotification(A, self.dealB[0][0])
        matchInfoB = self.__WaitForMatchInfoNotification(B, self.dealB[0][0])

        self.__CheckTradeRefSubsets(self.COMPARISONROWTRADEREF, matchInfoA, [self.dealA[0][0], self.dealA[1][0]])
        self.__CheckTradeRefSubsets(self.SCOREROWTRADEREF, matchInfoA, [self.dealB[0][0]], emptyIntersection = True)

        self.__CheckTradeRefSubsets(self.COMPARISONROWTRADEREF, matchInfoB, [self.dealB[0][0]], emptyIntersection = True)

        self.dealB.pop()

    def testAS_BSN_AMD(self):
        """A submits, B submits a close match, A withdraws"""

        A, B = self.A, self.B

        self.__SubmitMatchDealWaitForMatchInfo(A, B, self.swdml, self.dealA)
        self.__SubmitMatchDealWaitForMatchInfo(B, A, self.rSwdml, self.dealB, {'fixedRate': 0.1})

        dvh = A.MatchDelete(self.dealA[0][1])
        matchInfoA = self.__WaitForMatchInfoNotification(A, self.dealA[0][0])
        matchInfoB = self.__WaitForMatchInfoNotification(B, self.dealA[0][0])

        self.__CheckTradeRefSubsets(self.COMPARISONROWTRADEREF, matchInfoA, [self.dealA[0][0]], emptyIntersection = True)

        self.__CheckTradeRefSubsets(self.COMPARISONROWTRADEREF, matchInfoB, [self.dealB[0][0]])
        self.__CheckTradeRefSubsets(self.SCOREROWTRADEREF, matchInfoB, [self.dealA[0][0]], emptyIntersection = True)

        self.dealA.pop()

    def testAS_BSN_AMUN1TRI(self):
        """A submits, B submits a close match, A updates tri and no close match"""

        A, B = self.A, self.B

        self.__SubmitMatchDealWaitForMatchInfo(A, B, self.swdml, self.dealA)
        self.__SubmitMatchDealWaitForMatchInfo(B, A, self.rSwdml, self.dealB, {'fixedRate': 0.1})

        self.__SubmitMatchUpdate(A, self.dealA,
                pd = "<PrivateData><swPrivateTradeId>%s</swPrivateTradeId><swBrokerTradeId>%s</swBrokerTradeId></PrivateData>" \
                    % (time.strftime('%Y%j%H%M%S'), time.strftime('%Y%j%H%M%S')))

        matchInfoA = self.__WaitForMatchInfoNotification(A, self.dealA[0][0])
        matchInfoB = self.__WaitForMatchInfoNotification(B, self.dealA[0][0])

        self.__CheckTradeRefSubsets(self.COMPARISONROWTRADEREF, matchInfoA, [self.dealA[0][0]])
        self.__CheckTradeRefSubsets(self.SCOREROWTRADEREF, matchInfoA, [self.dealB[0][0]], emptyIntersection = True)

        self.__CheckTradeRefSubsets(self.COMPARISONROWTRADEREF, matchInfoB, [self.dealA[0][0]], emptyIntersection = True)

    def testAS2_BSN_AMUN1(self):
        """A submits two trades, B submits a close match, A updates to no close match"""

        A, B = self.A, self.B

        for i in xrange(0, 2):
            self.__SubmitMatchDealWaitForMatchInfo(A, B, self.swdml, self.dealA)
        self.__SubmitMatchDealWaitForMatchInfo(B, A, self.rSwdml, self.dealB, {'fixedRate': 0.1})

        self.__SubmitMatchUpdate(A, self.dealA[:-1],
                pd = "<PrivateData><swBrokerTradeId>%s</swBrokerTradeId></PrivateData>" % time.strftime('%Y%j%H%M%S'))

        matchInfoA = self.__WaitForMatchInfoNotification(A, self.dealA[0][0])
        matchInfoB = self.__WaitForMatchInfoNotification(B, self.dealA[0][0])

        self.__CheckTradeRefSubsets(self.COMPARISONROWTRADEREF, matchInfoA, [self.dealA[0][0]])
        self.__CheckTradeRefSubsets(self.SCOREROWTRADEREF, matchInfoA, [self.dealB[0][0]], emptyIntersection = True)

        self.__CheckTradeRefSubsets(self.COMPARISONROWTRADEREF, matchInfoB, [self.dealA[0][0]], emptyIntersection = True)

    def testAS_BSN_BMU(self):
        """A submits, B submits a close match, B updates to (still) close match"""

        A, B = self.A, self.B

        self.__SubmitMatchDealWaitForMatchInfo(A, B, self.swdml, self.dealA)
        self.__SubmitMatchDealWaitForMatchInfo(B, A, self.rSwdml, self.dealB, {'fixedRate': 0.1})

        self.__SubmitMatchUpdate(B, self.dealB, {'fixedRate': 0.2})

        matchInfoA = self.__WaitForMatchInfoNotification(A, self.dealB[0][0])
        matchInfoB = self.__WaitForMatchInfoNotification(B, self.dealB[0][0])

        self.__CheckTradeRefSubsets(self.COMPARISONROWTRADEREF, matchInfoA, [self.dealA[0][0]])
        self.__CheckTradeRefSubsets(self.SCOREROWTRADEREF, matchInfoA, [self.dealB[0][0]])

        self.__CheckTradeRefSubsets(self.COMPARISONROWTRADEREF, matchInfoB, [self.dealB[0][0]])
        self.__CheckTradeRefSubsets(self.SCOREROWTRADEREF, matchInfoB, [self.dealA[0][0]])

    def testAS_BSN_ASN1_BMU(self):
        """A submits, B submits a close match, A submits (no close match), B updates to close match"""

        A, B = self.A, self.B

        self.__SubmitMatchDealWaitForMatchInfo(A, B, self.swdml, self.dealA)
        self.__SubmitMatchDealWaitForMatchInfo(B, A, self.rSwdml, self.dealB, {'fixedRate': 0.1})

        pd = "<PrivateData><swBrokerTradeId>%s</swBrokerTradeId></PrivateData>" % time.strftime('%Y%j%H%M%S')
        self.__SubmitMatchDealWaitForMatchInfo(A, B, self.swdml, self.dealA, pd = pd)

        self.__SubmitMatchUpdate(B, self.dealB, pd = pd)

        matchInfoA = self.__WaitForMatchInfoNotification(A, self.dealB[0][0])
        matchInfoB = self.__WaitForMatchInfoNotification(B, self.dealB[0][0])

        self.__CheckTradeRefSubsets(self.COMPARISONROWTRADEREF, matchInfoA, [self.dealA[0][0]])
        self.__CheckTradeRefSubsets(
                 "//mi:matchInfo/comparisonRow[@tradeRef='MW-%s']/score/@tradeRef" % self.dealA[1][0],
                 matchInfoA, [self.dealA[0][0]], emptyIntersection = True)
        self.__CheckTradeRefSubsets(self.SCOREROWTRADEREF, matchInfoA, [self.dealB[0][0]])

        self.__CheckTradeRefSubsets(self.COMPARISONROWTRADEREF, matchInfoB, [self.dealB[0][0]])
        self.__CheckTradeRefSubsets(self.SCOREROWTRADEREF, matchInfoB, [self.dealA[1][0]])

    def testAS2_BS2_AMU(self):
        """A submits two trades, B submits two close matches, A updates to perfect match"""

        A, B = self.A, self.B

        for i in xrange(0, 2):
            self.__SubmitMatchDealWaitForMatchInfo(A, B, self.swdml, self.dealA)

        for i in xrange(0, 2):
            self.__SubmitMatchDealWaitForMatchInfo(B, A, self.rSwdml, self.dealB, {'fixedRate': 0.1 + i / 10.0})

        self.__SubmitMatchUpdate(A, self.dealA[:-1], {'fixedRate': 0.1})

        dealIds = set(x[0] for x in self.dealA + self.dealB)

        matchInfoA = self.__WaitForMatchInfoNotification(A, dealIds)
        self.__WaitForMatchInfoNotification(B, dealIds)

        A.waitFor({'dealId':dealIds, 'contractState':'New-Match', 'newStateStr':'Released'})
        B.waitFor({'dealId':dealIds, 'contractState':'New-Match', 'newStateStr':'Released'})

        allegeUpdateId = self._getUpdatedTradeId(matchInfoA, 'AllegeUpdated')
        withdrawnId = self._getUpdatedTradeId(matchInfoA, 'MatchWithdrawn')
        doneId = self._getUpdatedTradeId(matchInfoA, 'Done')

        self.__CheckTradeRefSubsets(self.COMPARISONROWTRADEREF, matchInfoA,
                                [allegeUpdateId, withdrawnId, doneId], emptyIntersection = True)
        self.__CheckTradeRefSubsets(self.SCOREROWTRADEREF, matchInfoA,
                                [allegeUpdateId, withdrawnId, doneId], emptyIntersection = True)

        self.dealA = [i for i in self.dealA if i[0] != withdrawnId and i[0] != doneId]
        self.dealB = [i for i in self.dealB if i[0] != withdrawnId and i[0] != doneId]

    def testAS2DifferentLEs_BS(self):
        """A submits two trades (to two different LEs), B submits a close match"""

        A, B = self.A, self.B

        for i in xrange(0, 2):
            attrs = {'receiverLE' : B.legalEntities[i].bic}
            self.dealA.append(self.__SubmitMatchDeal(A, B, self.swdml, attrs))
            self.__WaitForMatchInfoNotification(A, self.dealA[i][0])
            self.__WaitForMatchInfoNotification(B, self.dealA[i][0])

        self.dealB.append(self.__SubmitMatchDeal(B, A, self.rSwdml, {'fixedRate': 0.1, 'senderLE' : B.legalEntities[1].bic}))

        self.__WaitForMatchInfoNotification(A, self.dealB[0][0])
        self.__WaitForMatchInfoNotification(B, self.dealB[0][0])

    def testPrivateMatchingAS_BSN(self):
        """A submits a direct deal, B submits a close match"""

        A, B, C = self.A, self.B, self.C
        userId = A.userId
        A.Logout()
        self.__SubmitMatchDealWaitForMatchInfo(C, B, self.swdmlIRS, self.dealA)
        self.__SubmitMatchDealWaitForMatchInfo(B, C, self.rSwdmlIRS, self.dealB, {'notional': ''})

        C.DealWithdraw(self.dealA[0][1])
        self.dealA.pop()

        A.Login(userId, userId)

    def testDealGetMatchInfo(self):
        A, B = self.A, self.B

        self.__SubmitMatchDealWaitForMatchInfo(A, B, self.swdml, self.dealA)
        self.__SubmitMatchDealWaitForMatchInfo(B, A, self.rSwdml, self.dealB, {'fixedRate': 0.1})
        self.__SubmitMatchDealWaitForMatchInfo(A, B, self.swdml, self.dealA)
        matchInfoB, matchInfoA = self.__SubmitMatchDealWaitForMatchInfo(B, A, self.rSwdml, self.dealB, {'fixedRate': 0.1})

        for session, xml, deals in [(A, matchInfoA, self.dealA), (B, matchInfoB, self.dealB)]:
            scoreRowRefs = EvalXPath(xml, self.SCOREROWTRADEREF)
            for ref in scoreRowRefs:
                cptyTradeDVH = GetValue(xml, "//mi:matchInfo/tradeIdentifier[@id='%s']/fpml:tradeId[2]" % ref)
                matchInfoXML = Parse(session.DealGetMatchInfo(cptyTradeDVH))
                self.__CheckTradeRefSubsets(self.COMPARISONROWTRADEREF, matchInfoXML, [x[0] for x in deals])

    def testDealComparePercentageNoCloseMatch(self):
        A, B = self.A, self.B

        pd = "<PrivateData><swBrokerTradeId>%s</swBrokerTradeId></PrivateData>" % time.strftime('%Y%j%H%M%S')
        _, matchInfoB = self.__SubmitMatchDealWaitForMatchInfo(A, B, self.swdml, self.dealA, pd = pd)
        _, matchInfoA = self.__SubmitMatchDealWaitForMatchInfo(B, A, self.rSwdml, self.dealB)

        BDVHofA = GetValue(matchInfoB, "//mi:matchInfo/tradeIdentifier[@id='MW-%s']/fpml:tradeId[2]" % self.dealA[0][0])
        compareBofA = B.DealCompare(BDVHofA, self.dealB[0][1])

        self.assertEqual(int(GetValue(compareBofA, "//ComparisonResult/ComparisonRow/PercentageMatch")), 0)

    def testDealCompareClearing(self):
        """A submits, B submits a perfect match and sends to clearing"""

        A, B = self.D, self.E

        A.SetCapability(swig_pyapi.SW_CAP_MATCHINFO_NOTIFICATIONS, 1)
        B.SetCapability(swig_pyapi.SW_CAP_MATCHINFO_NOTIFICATIONS, 1)

        pd = "<PrivateData><swClearingHouseId>%sCHLEA1</swClearingHouseId><swClearIfEligible>true</swClearIfEligible></PrivateData>" % self.community_prefix
        self.__SubmitMatchDealWaitForMatchInfo(A, B, self.swdml, self.dealA, pd = pd)

        self.dealB.append(self.__SubmitMatchDeal(B, A, self.rSwdml, pd = pd))

        dealIds = set(x[0] for x in self.dealA + self.dealB)

        self.__WaitForMatchInfoNotification(A, dealIds)
        matchInfoB = self.__WaitForMatchInfoNotification(B, dealIds)

        A.waitFor({'dealId':dealIds, 'contractState':'Clearing', 'newStateStr':'SentForClearing'})
        clearingDVH = B.waitFor({'dealId':dealIds, 'contractState':'Clearing', 'newStateStr':'SentForClearing'})['dvh']

        withdrawnId = self._getUpdatedTradeId(matchInfoB, 'MatchWithdrawn')
        withdrawnDVH = GetValue(matchInfoB, "//mi:matchInfo/tradeIdentifier[@id='MW-%s']/fpml:tradeId[2]" % withdrawnId)

        xml = Parse(B.DealCompare(clearingDVH, withdrawnDVH))
        self.assertEqual(EvalXPath(xml, "count(//swTemplatedField[@id='Clearing House'])"), 2)

        self.dealA.pop()
        self.dealB.pop()

    def testDealCompareDifferentLEs(self):
        A, B = self.A, self.B

        attrsA = {'notional': '', 'senderLE' : A.legalEntities[0].bic, 'receiverLE' : B.legalEntities[0].bic}
        _, matchInfoB = self.__SubmitMatchDealWaitForMatchInfo(A, B, self.swdml, self.dealA, attrsA)
        attrsB = {'notional': '', 'senderLE' : B.legalEntities[1].bic, 'receiverLE' : A.legalEntities[1].bic}
        _, matchInfoA = self.__SubmitMatchDealWaitForMatchInfo(B, A, self.rSwdml, self.dealB, attrsB)

        BDVHofA = GetValue(matchInfoB, "//mi:matchInfo/tradeIdentifier[@id='MW-%s']/fpml:tradeId[2]" % self.dealA[0][0])
        ADVHofB = GetValue(matchInfoA, "//mi:matchInfo/tradeIdentifier[@id='MW-%s']/fpml:tradeId[2]" % self.dealB[0][0])

        compareBofA = B.DealCompare(BDVHofA, self.dealB[0][1])
        self.__CheckDealCompareXML(compareBofA, [self.dealA[0][0], self.dealB[0][0]],
                                                {'My Entity' : [B.legalEntities[0].bic, B.legalEntities[1].bic],
                                                 'Counterparty' : [A.legalEntities[0].bic, A.legalEntities[1].bic]})

        compareBofB = B.DealCompare(self.dealB[0][1], BDVHofA)
        self.__CheckDealCompareXML(compareBofB, [self.dealB[0][0], self.dealA[0][0]],
                                                {'My Entity' : [B.legalEntities[1].bic, B.legalEntities[0].bic],
                                                 'Counterparty' : [A.legalEntities[1].bic, A.legalEntities[0].bic]})

        compareAofA = A.DealCompare(self.dealA[0][1], ADVHofB)
        self.__CheckDealCompareXML(compareAofA, [self.dealA[0][0], self.dealB[0][0]],
                                                {'My Entity' : [A.legalEntities[0].bic, A.legalEntities[1].bic],
                                                 'Counterparty' : [B.legalEntities[0].bic, B.legalEntities[1].bic]})

        compareAofB = A.DealCompare(ADVHofB, self.dealA[0][1])
        self.__CheckDealCompareXML(compareAofB, [self.dealB[0][0], self.dealA[0][0]],
                                                {'My Entity' : [A.legalEntities[1].bic, A.legalEntities[0].bic],
                                                 'Counterparty' : [B.legalEntities[1].bic, B.legalEntities[0].bic]})

    def testDealCompareNoReverse(self):
        A, B = self.A, self.B

        _, matchInfoB = self.__SubmitMatchDealWaitForMatchInfo(A, B, self.swdml, self.dealA)
        _, matchInfoA = self.__SubmitMatchDealWaitForMatchInfo(B, A, self.swdml, self.dealB)

        BDVHofA = GetValue(matchInfoB, "//mi:matchInfo/tradeIdentifier[@id='MW-%s']/fpml:tradeId[2]" % self.dealA[0][0])
        ADVHofB = GetValue(matchInfoA, "//mi:matchInfo/tradeIdentifier[@id='MW-%s']/fpml:tradeId[2]" % self.dealB[0][0])

        compareBofA = B.DealCompare(BDVHofA, self.dealB[0][1])
        self.__CheckDealCompareXML(compareBofA, [self.dealA[0][0], self.dealB[0][0]],
                                                {'Direction' : ["Buy", "Sell"],
                                                 'Initial Payment Direction' : ["Rec", "Pay"]})

        compareBofB = B.DealCompare(self.dealB[0][1], BDVHofA)
        self.__CheckDealCompareXML(compareBofB, [self.dealB[0][0], self.dealA[0][0]],
                                                {'Direction' : ["Sell", "Buy"],
                                                 'Initial Payment Direction' : ["Pay", "Rec"]})

        compareAofA = A.DealCompare(self.dealA[0][1], ADVHofB)
        self.__CheckDealCompareXML(compareAofA, [self.dealA[0][0], self.dealB[0][0]],
                                                {'Direction' : ["Sell", "Buy"],
                                                 'Initial Payment Direction' : ["Pay", "Rec"]})

        compareAofB = A.DealCompare(ADVHofB, self.dealA[0][1])
        self.__CheckDealCompareXML(compareAofB, [self.dealB[0][0], self.dealA[0][0]],
                                                {'Direction' : ["Buy", "Sell"],
                                                 'Initial Payment Direction' : ["Rec", "Pay"]})

    def testRecoveryNoCloseMatch(self):
        A, B = self.A, self.B

        for i in xrange(0, 2):
            self.__SubmitMatchDealWaitForMatchInfo(A, B, self.swdml, self.dealA)
        self.__SubmitMatchDealWaitForMatchInfo(B, A, self.rSwdml, self.dealB, {'fixedRate': 0.1})

        # Logout/Login
        userId = A.userId
        A.Logout()

        self.dealB.append(self.__SubmitMatchDeal(B, A, self.rSwdml,
                        pd = "<PrivateData><swBrokerTradeId>%s</swBrokerTradeId></PrivateData>" % time.strftime('%Y%j%H%M%S')))
        self.__WaitForMatchInfoNotification(B, self.dealB[-1][0])

        A.Login(userId, userId)
        matchInfoXML = Parse(A.GetMatchInfo())

        self.__CheckTradeRefSubsets(self.COMPARISONROWTRADEREF, matchInfoXML, [self.dealA[0][0], self.dealA[1][0]])
        self.__CheckTradeRefSubsets(self.SCOREROWTRADEREF, matchInfoXML, [self.dealB[0][0]])

        self.assertEqual(
                GetValue(matchInfoXML, "//mi:matchInfo/tradeIdentifier[@id='MW-%s']/fpml:tradeId[1]" % self.dealB[-1][0]),
                str(self.dealB[-1][0]))

    def testRecoveryToSameLEs(self):
        A, B = self.A, self.B

        A.SetCapability(swig_pyapi.SW_CAP_MATCHINFO_NOTIFICATIONS, 0)
        B.SetCapability(swig_pyapi.SW_CAP_MATCHINFO_NOTIFICATIONS, 0)

        # A submits
        for i in xrange(0, 1):
            attrs = {'fixedRate': 0.1}
            self.dealA.append(self.__SubmitMatchDeal(A, B, self.swdml, attrs))
        # B submits
        for i in xrange(0, 2):
            attrs = {'marketFixedRate':decimal.Decimal(0.2)+decimal.Decimal(random.random())}
            self.dealB.append(self.__SubmitMatchDeal(B, A, self.rSwdml, attrs))

        # Logout/Login
        CleanSessions()
        PyAPITestCase.setUp(self)
        A, B = self.A, self.B

        A.SetCapability(swig_pyapi.SW_CAP_MATCHINFO_NOTIFICATIONS, 1)
        B.SetCapability(swig_pyapi.SW_CAP_MATCHINFO_NOTIFICATIONS, 1)

        # A submits again
        self.dealA.append(self.__SubmitMatchDeal(A, B, self.swdml))

        self.__WaitForMatchInfoNotification(A, self.dealA[1][0])
        self.__WaitForMatchInfoNotification(B, self.dealA[1][0])

        closeXML_A = Parse(A.GetMatchInfo())
        closeXML_B = Parse(B.GetMatchInfo())

        for xml, deals in [(closeXML_A, self.dealA), (closeXML_B, self.dealB)]:
            self.__CheckXPaths(deals, xml)

        # CheckDVHs
        self.__CheckDVHs(A, self.dealB, closeXML_A)
        self.__CheckDVHs(B, self.dealA, closeXML_B)

    def testRecoveryToDifferentLEs(self):
        A, B = self.A, self.B

        A.SetCapability(swig_pyapi.SW_CAP_MATCHINFO_NOTIFICATIONS, 1)
        B.SetCapability(swig_pyapi.SW_CAP_MATCHINFO_NOTIFICATIONS, 1)

        # A submits
        for i in xrange(0, 1):
            attrs = {'notional': '', 'receiverLE' : B.legalEntities[i].bic}
            self.dealA.append(self.__SubmitMatchDeal(A, B, self.swdml, attrs))
        # B submits
        for i in xrange(0, 2):
            attrs = {'notional': '', 'senderLE' : B.legalEntities[i].bic}
            self.dealB.append(self.__SubmitMatchDeal(B, A, self.rSwdml, attrs))

        # Logout/Login
        CleanSessions()
        PyAPITestCase.setUp(self)
        A, B = self.A, self.B

        # A submits again
        attrs = {'notional': '', 'receiverLE' : B.legalEntities[1].bic}
        self.dealA.append(self.__SubmitMatchDeal(A, B, self.swdml, attrs))

        A.SetCapability(swig_pyapi.SW_CAP_MATCHINFO_NOTIFICATIONS, 1)
        B.SetCapability(swig_pyapi.SW_CAP_MATCHINFO_NOTIFICATIONS, 1)

        # B alleges with no first pass match
        attrs = {'notional': '', 'senderLE' : B.legalEntities[2].bic}
        self.dealB.append(self.__SubmitMatchDeal(B, A, self.rSwdml, attrs))

        self.__WaitForMatchInfoNotification(A, self.dealB[2][0])
        self.__WaitForMatchInfoNotification(B, self.dealB[2][0])

        closeXML_A = A.GetMatchInfo()
        closeXML_B = B.GetMatchInfo()

        for xml, deals in [(closeXML_A, self.dealA), (closeXML_B, self.dealB)]:
            self.__CheckXPaths(deals, xml)
            self.assertEqual(len(EvalXPath(xml, '//mi:matchInfo/party')), 4)

        # CheckDVHs
        self.__CheckDVHs(A, self.dealB, closeXML_A)
        self.__CheckDVHs(B, self.dealA, closeXML_B)

if __name__ == "__main__":
    PyAPITestProgram()

