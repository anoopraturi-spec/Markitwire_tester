"""API test script for PTE's on cleared deals"""

from pyapi.util import *
from pyapi.deal import CompleteDirectDeal, CompleteBilateralClearingDeal, CompleteAmendment
from pyapi.deal import CompleteNovationDeal, CompleteSubmittedDeal
from pyapi.mwxml.mwSCML import *
from pyapi.mwxml.mwSinkUpdate import *
from pyapi.mwxml.mwReportingStatusQuery import deals
from util import *
from test_common import *

from lxml import objectify

def GetLatestDVH(session, dealId, major=swig_pyapi.SWS_LATESTVERSION):
    return session.DealGetVersionHandle(dealId, major,
                                        swig_pyapi.SWS_LATESTVERSION,
                                        swig_pyapi.SWS_MYSIDE)

def DeclearDeal(session, dvh):
    id,major,private,side = session.DealGetIDVersionsAndSide(dvh)
    return session.DealUpdate(dvh, SCML(AcceptDeclear='', MatchingServiceTradeReference=GenMWRef(id, major)))

def DeReclearDeal(session, dvh, msg=''):
    id,major,private,side = session.DealGetIDVersionsAndSide(dvh)
    return session.DealUpdate(dvh, SCML(AcceptDereclear(LchMatchedTradeReference=GenCHRef(id, major), AcceptText=msg),
                                        MatchingServiceTradeReference=GenMWRef(id, major)))

def DenyDeclear(session, dvh):
    id,major,private,side = session.DealGetIDVersionsAndSide(dvh)
    return session.DealUpdate(dvh, SCML(RejectDeclear(), MatchingServiceTradeReference=GenMWRef(id, major)))

def DenyDeReclear(session, dvh):
    id,major,private,side = session.DealGetIDVersionsAndSide(dvh)
    return session.DealUpdate(dvh, SCML(RejectDereclear(), MatchingServiceTradeReference=GenMWRef(id, major)))

def WaitForClearingUpdate(clearer, deals):
    # Ensure that the clearer gets notified on deals
    def wait(deal):
        for i in xrange(2): # two parties
            n = clearer.waitFor({'dealId':deal['dealId'], 'newStateStr':'SentForClearingUpdate'})
        return n['dvh']
    return [wait(deal) for deal in deals]

class TestDeclearing(PyAPITestCase):

    users = { 'bankA1': 'ONBbankAdapi7',
              'bankA2': 'ONBbankAdapi8',
              'bankA3': 'ONBbankAdapi9',
              'bankB1': 'ONBbankBdapi7',
              'bankB2': 'ONBbankBdapi8',
              'bankB3': 'ONBbankBdapi9',
              'bankC1': 'ONBbankCdapi7',
              'bankC2': 'ONBbankCdapi8',
              'bankD1': 'ONBbankDdapi7',
              'clearerA': 'ONBclearinghouseAch4',
              'clearerB': 'ONBclearinghouseBch3' }

    autoClearDealPath = '{{sample_trades/valid/swdml/4.2/SingleCurrencyInterestRateSwap/o_USD_CLIENTCLEAR.xml.swdml.xml}}'
    clearDealPaths = ['{{sample_trades/valid/swdml/3.0/SingleCurrencyInterestRateSwap/Notifications_IRS_3_0.xml.swdml.xml}}',
                      # '{{sample_trades/valid/swdml/4.2/FRA/o_FRA_GBP_VANILLA_PAY.xml.swdml.xml}}'
                      ]

    verfiedClearingXml = [False, False]

    def assertClearingXml(self, who, dvh, deal, expectedCS='Clearing', expectedAction='Clear'):
        clearingXml = objectify.fromstring(who.DealGetXML(dvh, swig_pyapi.FpML_4_2, swig_pyapi.SWX_Clearing))
        self.assertEqual(deal['dealId'], clearingXml.swTradeId)
        self.assertEqual(expectedCS, clearingXml.swContractState)
        self.assertEqual(expectedAction, clearingXml.swClearingAction)
        return clearingXml

    def __DoStatusUpdate(self, dealId, cState, clearer, parties):

        msg = "Clearing status: updated."
        dvh = GetLatestDVH(clearer, dealId)
        id,major,private,side = clearer.DealGetIDVersionsAndSide(dvh)
        csXml = SCML(StatusUpdate(ClearingServiceTradeReference=GenCHRef(id, major), ClearingServiceStatusUpdate=msg),
                     MatchingServiceTradeReference=GenMWRef(id, major))
        clearer.DealUpdate(dvh, csXml)

        for who in parties:
            # parties should get update notification and can see message
            dvh = who.waitFor({'dealId':dealId, 'contractState':cState,
                               'newStateStr':'UpdatedForClearing'})['dvh']
            swml = who.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, dvh)
            self.assertEqual(msg, GetValue(swml, 'swClearingStatus'))

    def CreateClearedVersion(self, sender, receiver, clearer, deal, isAutoClear=False, clearerBic=None):
        """Dealer sides send deal for clearing, then clearing house accepts"""
        def mkUpd(ns):
            updXml = SinkUpdate(swPrivateData(swSendForClearing=True, swNettingString=ns))
            if clearerBic is not None:
                updXml.swPrivateData.swClearingHouseId = clearerBic
            return updXml
        updates = ['', ''] if isAutoClear else [mkUpd('NS_1'), mkUpd('NS_2')]
        chXml = SCML(Accept(LchMatchedTradeReference=GenCHRef(deal['dealId'], 2)),
                     MatchingServiceTradeReference=deal['dealId'])

        deal = CompleteBilateralClearingDeal(sender, receiver, clearer, deal,
                                             updates, chXml, isAutoClear=isAutoClear)

        if not self.verfiedClearingXml[isAutoClear]:
            # First time through, fetch the clearing xml and verify a few things
            self.verfiedClearingXml[isAutoClear] = True
            xml = self.assertClearingXml(clearer, deal['clearer'], deal)

            if not isAutoClear:
                traders = [ pti.trader for pti in xml['{http://www.fpml.org/2005/FpML-4-2}FpML'].trade.tradeHeader.partyTradeInformation ]
                self.assertIn(updates[0].swPrivateData.swNettingString, traders)
                self.assertIn(updates[1].swPrivateData.swNettingString, traders)

        return deal

    def CreateAutoClearedDeal(self, sender, receiver, clearer):
        deal = CompleteDirectDeal(sender, receiver, self.autoClearDealPath)
        return self.CreateClearedVersion(sender, receiver, clearer, deal, True)

    def CreateClearedDeal(self, sender, receiver, clearer, path):
        deal = CompleteDirectDeal(sender, receiver, path)
        return self.CreateClearedVersion(sender, receiver, clearer, deal)

    def Novate(self, outgoing, incoming, remaining, oldDeal, rpEarlyAffirm=False, autoClear=False, isPartial=False, withChanges=False):
        """ Novate a deal and affirm it to the point the CH must declear for it to continue """
        novData = CompleteNovationDeal(outgoing, incoming, remaining, (oldDeal['sender'], ''), submitOnly=True, partial=isPartial)
        novConf, newDeal = novData['confirmation'],  novData['newdeal']

        first, firstRole, second, secondRole, count = incoming, 'incoming', remaining, 'remaining', 2
        if (rpEarlyAffirm):
            first, firstRole, second, secondRole, count = remaining, 'remaining', incoming, 'incoming', 1

        novConf[firstRole] = first.DealPickup(novConf[firstRole], PrivateData())
        swdml = ''
        if autoClear and not rpEarlyAffirm:
            swdml = first.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, novConf[firstRole])
            swdml = ImportFragmentBefore(swdml, 'swMandatoryClearing',
                                         '<swAutoSendForClearing>true</swAutoSendForClearing>', namespace='swml')
        novConf[firstRole] = first.DealAffirm(novConf[firstRole], swdml, PrivateData(), '')
        for i in xrange(count):
            novConf[secondRole] = second.waitFor({'dealId':novConf['dealId'],
                                                  'newState':swig_pyapi.SWDS_PendingDirectDealWithMe})['dvh']
        novConf[secondRole] = second.DealPickup(novConf[secondRole], PrivateData())

        swdml = ''
        if withChanges or (autoClear and rpEarlyAffirm):
            swdml = second.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, novConf[secondRole])
            if withChanges:
                # Simple change of Non-Reliance before affirming back
                swdml = swdml.replace('<nonReliance/>', '', 1)
            else:
                # Only incoming can set auto clear in rp early scenario
                swdml = ImportFragmentBefore(swdml, 'swMandatoryClearing',
                                             '<swAutoSendForClearing>true</swAutoSendForClearing>', namespace='swml')

        novConf[secondRole] = second.DealAffirm(novConf[secondRole], swdml, PrivateData(), '')

        if withChanges or (autoClear and rpEarlyAffirm):
            novConf[firstRole] = first.waitFor({'dealId':novConf['dealId'],
                                                'newState':swig_pyapi.SWDS_AwaitingMyAction})['dvh']
            novConf[firstRole] = first.DealAffirm(novConf[firstRole], '', PrivateData(), '')

        return novConf, newDeal

    def WithdrawNovation(self, outgoing, incoming, remaining, novConf):
        """ Withdraw and acknowedge a novation """
        dvh = remaining.waitFor({'dealId':novConf['dealId'], 'contractState':'New',
                                 'newState':swig_pyapi.SWDS_AwaitingMyAction})['dvh']
        dvh = remaining.DealWithdraw(dvh)

        for who in (outgoing, incoming):
            n = who.waitFor({'dealId':novConf['dealId'], 'contractState':'New',
                             'newState':swig_pyapi.SWDS_AwaitingAcknowledgement,
                             'newStateStr':'Withdrawn'})
            who.DealAcknowledge(n['dvh'])

    def DeduceDeclearDVH(self, who, dvh, deal, expectedCS, expectedAction, clearedDealId=None):
        """Clearer gets and checks 'ClearingXML', and deduces the dvh to declear"""
        # Fetch the clearing xml and verify a few things
        clearingXml = self.assertClearingXml(who, dvh, deal, expectedCS, expectedAction)

        # Get the declear trade/version and verify it
        if clearedDealId == None:
            clearedDealId = deal['dealId']

        self.assertEqual(clearedDealId, clearingXml.swClearedTradeId)
        cMajor = int(clearingXml.swClearedContractVersion)
        for node in clearingXml.swClearingHouseTradeId:
            self.assertEqual(node, GenCHRef(clearedDealId, cMajor))

        # Return the dvh of the version to declear, according to the ClearingXML
        return GetLatestDVH(who, clearedDealId, cMajor)

    def assertDeClearingError(self, who, dvh, error):
        resXml = Parse(who.DealAllowDeClearingEx(deals(dvh=dvh)))
        for result in EvalXPath(resXml, 'result'):
            self.assertEqual(GetValue(result, 'dvh'), dvh)
            self.assertEqual(GetValue(result, 'returnText'), error)

    def _assertTrades(self, who, deals, excluded, type):
        ids = QueryDealIdsByBookingState(who, type)
        for deal in deals:
            self.assertIn(deal['dealId'], ids)
        for deal in excluded:
            self.assertNotIn(deal['dealId'], ids)

    def assertTradesPending(self, who, deals, excluded = []):
        self._assertTrades(who, deals, excluded, swig_pyapi.SWS_XMLTAG_BKSTATE_PENDING)

    def assertTradesNPU(self, who, deals, excluded = []):
        self._assertTrades(who, deals, excluded, swig_pyapi.SWS_XMLTAG_BKSTATE_NOTPICKEDUP)

    def assertTradesDone(self, who, deals, excluded = []):
        self._assertTrades(who, deals, excluded, swig_pyapi.SWS_XMLTAG_BKSTATE_DONE)

    @gen_curried_tests(path=clearDealPaths)
    def testPostEventDeclearDisabled(self, path):
        # NOTE: BankB and BankC use ClearingHouseB who does not allow auto-declear
        sender, receiver, clearer = self.bankB1, self.bankC1, self.clearerB

        # Create a released and cleared trade
        deal = self.CreateClearedDeal(sender, receiver, clearer, path)

        # Sender initiates biamend - but fails as cleared deal
        # not decleared (and auto-declear not supported by clearer).
        with AssertAPIError(swig_pyapi.SWERR_ActionUnavailable):
            CompleteAmendment(sender, receiver, deal['sender'], path)

        # Clearing House independently declears the trade, and the BiAmend will complete
        # Since the deal was decleared early, it should just go to done at this point
        # without trying to message the clearing house.
        clearer.DealAllowDeClearingEx(deals(dvh=deal['clearer']))
        CompleteAmendment(sender, receiver, deal['sender'], path)

    @gen_curried_tests(path=clearDealPaths, declear_at=['beforePickup', 'afterPickup'])
    def testEarlyBiamendDeclear(self, path, declear_at):
        # NOTE: BankA and BankB use ClearingHouseA who DOES allow auto-declear
        sender, receiver, clearer = self.bankA1, self.bankB1, self.clearerA

        # Create a released and cleared trade
        deal = self.CreateClearedDeal(sender, receiver, clearer, path)

        # Complete a BiAmend with the clearing house early declearing
        def DoDeclear(who, dvh, **kwargs):
            clearer.DealAllowDeClearingEx(deals(dvh=deal['clearer']))
            return dvh
        kwargs = {declear_at: DoDeclear}
        deal = CompleteAmendment(sender, receiver, deal['sender'], path, **kwargs)
        # Ensure the amended deal can then be cleared again
        deal = self.CreateClearedVersion(sender, receiver, clearer, deal)

    @gen_curried_tests(path=clearDealPaths, deny = [False, True], allocated = [False, True])
    def testBiamendDeclear(self, path, deny, allocated):
        # NOTE: BankA and BankB use ClearingHouseA who DOES allow auto-declear
        if allocated:
            sender, receiver, clearer = self.bankA3, self.bankB3, self.clearerA
            if deny:
                return # FIXME: This case not working due to permissions
        else:
            sender, receiver, clearer = self.bankA1, self.bankB1, self.clearerA

        # Create a released and cleared trade
        deal = self.CreateClearedDeal(sender, receiver, clearer, path)

        # Complete a BiAmend with the clearer possibly denying then accepting declearing
        def AfterAffirm(who, dvh, **kwargs):
            # Receiver has affirmed, so ...
            self.assertEqual(who, receiver)
            # The CH now gets visibility of the deal to declear it
            n = clearer.waitFor({'dealId':deal['dealId'], 'contractState':'Amended',
                                 'newStateStr':'SentForClearingUpdate'})
            # The deal should be in the clearer's NotPickedUp query
            self.assertTradesNPU(clearer, [deal])
            # Check the ClearingXML and then deduce the dvh to declear.
            # Check it's the same as the one we saved previously.
            self.assertEqual(self.DeduceDeclearDVH(clearer, n['dvh'], deal, 'Amended', 'Declear'), deal['clearer'])
            # Try to declear current version - should fail (this version is not cleared)
            self.assertDeClearingError(clearer, n['dvh'], 'SWERR_DealNotEligibleToClear')
            # (Test the alternative method using the UpdateClearing SCML)
            self.assertAPIError(DeclearDeal, (clearer, n['dvh']), swig_pyapi.SWERR_TradeIsNotCleared)
            # Try to deny the declear - again should fail (this version is not cleared)
            self.assertAPIError(DenyDeclear, (clearer, n['dvh']), swig_pyapi.SWERR_TradeIsNotCleared)
            if deny:
                # Deny the declear
                DenyDeclear(clearer, deal['clearer'])
                # Should be affirmed back to sender
                deal['sender'] = sender.waitFor({'dealId':deal['dealId'], 'contractState':'Amended',
                                                 'newState':swig_pyapi.SWDS_AwaitingMyAction})['dvh']
                # Who can then affirm back to the clearing house
                deal['sender'] = sender.DealAffirm(deal['sender'], '', PrivateData(), '')
                # See that the clearer gets a notification about this trade
                n = clearer.waitFor({'dealId':deal['dealId'], 'contractState':'Amended',
                                     'newStateStr':'SentForClearingUpdate'})['dvh']
                # The deal should have moved from clearer's 'Not Picked Up' query, to 'Pending' query
                self.assertTradesNPU(clearer, [], [deal])
                self.assertTradesPending(clearer, [deal])

            # Submit a status update common to both sides
            self.__DoStatusUpdate(deal['dealId'], 'Amended', clearer, (sender, receiver))
            # Ok, now get the clearer to declear the cleared version
            clearer.DealAllowDeClearingEx(deals(dvh=deal['clearer']))
            return dvh

        kwargs = {'afterAffirm': AfterAffirm, 'allocations':[{},{}] if allocated else []}
        deal = CompleteAmendment(sender, receiver, deal['sender'], path, **kwargs)
        if not allocated:
            # Ensure the amended deal can then be cleared again
            deal = self.CreateClearedVersion(sender, receiver, clearer, deal)

    @gen_curried_tests(path=clearDealPaths)
    def testBiAmendDenyDeclearAndWithdraw(self, path):
        # NOTE: BankA and BankB use ClearingHouseA who DOES allow auto-declear
        sender, receiver, clearer = self.bankA1, self.bankB1, self.clearerA

        # Create a released and cleared trade
        cleared_deal = self.CreateClearedDeal(sender, receiver, clearer, path)

        # Start a biamend of the cleared deal
        deal = CompleteAmendment(sender, receiver, cleared_deal['sender'], path, submitOnly=True)
        deal['receiver'] = receiver.DealPickup(deal['receiver'], PrivateData())
        deal['receiver'] = receiver.DealAffirm(deal['receiver'], '', PrivateData(), '')
        # The CH now gets visibility of the deal to declear it
        n = clearer.waitFor({'dealId':deal['dealId'], 'contractState':'Amended',
                             'newStateStr':'SentForClearingUpdate'})
        # Deny the declear
        DenyDeclear(clearer, cleared_deal['clearer'])
        # Should be affirmed back to sender, who withdraws
        sender.DealWithdraw(sender.waitFor({'dealId':deal['dealId'], 'contractState':'Amended',
                                            'newState':swig_pyapi.SWDS_AwaitingMyAction})['dvh'])
        receiver.DealAcknowledge(receiver.waitFor({'dealId':deal['dealId'], 'contractState':'Amended',
                                 'newState':swig_pyapi.SWDS_AwaitingAcknowledgement,
                                 'newStateStr':'Withdrawn'})['dvh'])

    def testBiAmendDeReclearAcceptAndStatusUpdate(self):
        # NOTE: BankA and BankB use ClearingHouseA who DOES allow auto-declear
        sender, receiver, clearer = self.bankA1, self.bankB1, self.clearerA

        # Create a released and cleared trade - remember its dvh for declearing later
        deal = CompleteDirectDeal(sender, receiver, self.autoClearDealPath)
        cleared_deal = self.CreateClearedVersion(sender, receiver, clearer, deal, True)
        # Start a biamend of the cleared deal
        deal = CompleteAmendment(sender, receiver, cleared_deal['sender'], self.autoClearDealPath, submitOnly=True)
        deal['receiver'] = receiver.DealPickup(deal['receiver'], PrivateData())
        deal['receiver'] = receiver.DealAffirm(deal['receiver'], '', PrivateData(), '')
        # The CH now gets visibility of the deal to declear it
        n = clearer.waitFor({'dealId':deal['dealId'], 'contractState':'Amended',
                             'newStateStr':'SentForClearingUpdate'})

        # Submit a status update common to both sides
        self.__DoStatusUpdate(deal['dealId'], 'Amended', clearer, (sender,receiver))

        CH_ACCEPT_DE_RECLEAR_MSG = "Clearing status: accept dereclear."
        DeReclearDeal(clearer, cleared_deal['clearer'], CH_ACCEPT_DE_RECLEAR_MSG)
        deal = CompleteSubmittedDeal(sender, receiver, deal['sender'])

        # Check that both parties get the dereclear message in the status update
        for who, role in ((sender, 'sender'), (receiver, 'receiver')):
            deal[role] = who.waitFor({'dealId':deal['dealId'], 'newStateStr':'RegisteredForClearing'})['dvh']
            swml = who.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal[role])
            self.assertEqual(CH_ACCEPT_DE_RECLEAR_MSG, GetValue(swml, 'swClearingStatus'))

    def testRejectedForDeclearThenAcceptedForDeReclear(self):

        outgoing, remaining, incoming, clearer = self.bankA1, self.bankB1, self.bankC1, self.clearerA

        # Create a released and cleared trade
        oldDeal = self.CreateAutoClearedDeal(outgoing, remaining, clearer)

        # Outgoing initiates novation and the other two parties agree
        # NOTE: at this stage we do NOT have the new parties agreeing to auto-reclear the deal.
        rpEarlyAffirm = False
        novConf, newDeal = self.Novate(outgoing, incoming, remaining, oldDeal, rpEarlyAffirm)

        # See that the clearer gets a notification about the _old trade_
        dvh = WaitForClearingUpdate(clearer, (oldDeal,))[0]

        # ONLY old-deal id should be in the clearer's NotPickedUp query
        self.assertTradesNPU(clearer, [oldDeal], [newDeal])

        # Check the ClearingXML and then deduce the dvh to declear.
        # Check it's the same as the one we saved previously.
        # NOTE: Check the action is as expected - ie. initially just DECLEAR
        self.assertEqual(self.DeduceDeclearDVH(clearer, dvh, oldDeal, 'Novated', 'Declear'), oldDeal['clearer'])

        # Deny the declear on the (correct) cleared version
        DenyDeclear(clearer, oldDeal['clearer'])

        # _Confirmation_ deal should be affirmed back to remaining ...
        dvh = remaining.waitFor({'dealId':novConf['dealId'], 'contractState':'New',
                                 'newState':swig_pyapi.SWDS_AwaitingMyAction})['dvh']

        # Remaining amends deal to auto-reclear
        swdml = remaining.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, dvh)
        swdml = AddClearingInfo(swdml, False, True)
        remaining.DealAffirm(dvh, swdml, PrivateData(), '')

        # Incoming needs to affirm the change
        dvh = incoming.waitFor({'dealId':novConf['dealId'], 'contractState':'New',
                                'newState':swig_pyapi.SWDS_AwaitingMyAction})['dvh']

        incoming.DealAffirm(dvh, '', PrivateData(), '')

        # See that the clearer gets a notification about the _old trade_ AND the _new trade__
        dvh, newdvh = WaitForClearingUpdate(clearer, (oldDeal, newDeal))

        # old-deal id should be gone from the clearer's NotPickedUp query, but new deal id should appear
        self.assertTradesNPU(clearer, [newDeal], [oldDeal])

        # ONLY old-deal id should be in the clearer's Pending query
        self.assertTradesPending(clearer, [oldDeal], [newDeal])

        # Check the ClearingXML and then deduce the dvh to declear.
        # Check it's the same as the one we saved previously.
        # NOTE: Check the action is as expected - NOW DE_RE_CLEAR
        self.assertEqual(self.DeduceDeclearDVH(clearer, dvh, oldDeal, 'Novated', 'DeReclear'), oldDeal['clearer'])
        self.assertEqual(self.DeduceDeclearDVH(clearer, newdvh, newDeal, 'New-Novated', 'DeReclear', oldDeal['dealId']), oldDeal['clearer'])

        # Ok, now get the clearer to declear the deal
        DeReclearDeal(clearer, oldDeal['clearer'])

        # Main parties should see in-flight confirmation deal go to Done & can release
        for who in (outgoing, incoming, remaining):
            WaitForDoneThenRelease(who, novConf['dealId'])

    def testRejectedForDeReclearThenAcceptedForDeclear(self):
        # Create and login our users
        outgoing, remaining, incoming, clearer = self.bankA1, self.bankB1, self.bankC1, self.clearerA

        # Create a released and cleared trade
        oldDeal = self.CreateAutoClearedDeal(outgoing, remaining, clearer)

        # Outgoing initiates novation and the other two parties agree
        # NOTE: at this stage we do NOT have the new parties agreeing to auto-reclear the deal.
        # NOTE: at this stage we have the new parties agreeing to auto-recelear the deal.
        novConf, newDeal = self.Novate(outgoing, incoming, remaining, oldDeal, autoClear=True)

        # See that the clearer gets a notification about the _old trade_ and the _new trade_
        dvh, newdvh = WaitForClearingUpdate(clearer, (oldDeal, newDeal))

        # both deal ids should be in the clearer's NotPickedUp query
        self.assertTradesNPU(clearer, [oldDeal, newDeal])

        # Check the ClearingXML and then deduce the dvh to declear.
        # Check it's the same as the one we saved previously.
        # NOTE: Check the action is as expected - ie. initially should be DERECLEAR
        self.assertEqual(self.DeduceDeclearDVH(clearer, dvh, oldDeal, 'Novated', 'DeReclear'), oldDeal['clearer'])
        self.assertEqual(self.DeduceDeclearDVH(clearer, newdvh, newDeal, 'New-Novated', 'DeReclear', oldDeal['dealId']), oldDeal['clearer'])

        # Deny the dereclear on the (correct) cleared version
        DenyDeReclear(clearer, oldDeal['clearer'])

        # _Confirmation_ deal should be affirmed back to remaining ...
        dvh = remaining.waitFor({'dealId':novConf['dealId'], 'contractState':'New',
                                 'newState':swig_pyapi.SWDS_AwaitingMyAction})['dvh']

        # Remaining amends deal so it doesn't auto-reclear
        swdml = remaining.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, dvh)
        swdml = AddClearingInfo(swdml, False, False)
        dvh = remaining.DealAffirm(dvh, swdml, PrivateData(), '')

        # Incoming needs to affirm the change
        dvh = incoming.waitFor({'dealId':novConf['dealId'], 'contractState':'New',
                                'newState':swig_pyapi.SWDS_AwaitingMyAction})['dvh']
        incoming.DealAffirm(dvh, '', PrivateData(), '')

        # See that the clearer gets a notification about the _old trade_ and the _new trade_
        dvh, newdvh = WaitForClearingUpdate(clearer, (oldDeal, newDeal))

        # deal ids should be gone from the clearer's NotPickedUp query
        self.assertTradesNPU(clearer, [], [oldDeal, newDeal])

        # deal ids should be in the clearer's Pending query
        self.assertTradesPending(clearer, [oldDeal, newDeal])

        # Check the ClearingXML and then deduce the dvh to declear.
        # Check it's the same as the one we saved previously.
        # NOTE: Check the action is as expected - NOW DE_RE_CLEAR
        self.assertEqual(self.DeduceDeclearDVH(clearer, dvh, oldDeal, 'Novated', 'Declear'), oldDeal['clearer'])
        self.assertEqual(self.DeduceDeclearDVH(clearer, newdvh, newDeal, 'New-Novated', 'Declear', oldDeal['dealId']), oldDeal['clearer'])

        # DeReclear at this point should fail, since users have decided against it
        self.assertAPIError(DeReclearDeal, (clearer, oldDeal['clearer']), swig_pyapi.SWERR_DealNotEligibleToClear)

        # Ok, now get the clearer to declear the deal
        DeclearDeal(clearer, oldDeal['clearer'])

        # Main parties should see in-flight confirmation deal go to Done & can release
        for who in (outgoing, incoming, remaining):
            WaitForDoneThenRelease(who, novConf['dealId'])

    @gen_curried_tests(rpEarlyAffirm=[False, True])
    def testFullNovateDenyDeReclearAndWithdraw(self, rpEarlyAffirm):

        # NOTE: BankA and BankB use ClearingHouseA who DOES allow auto-declear
        outgoing, remaining, incoming, clearer = self.bankA2, self.bankB2, self.bankC1, self.clearerA

        # Create a released and cleared trade
        oldDeal = self.CreateAutoClearedDeal(outgoing, remaining, clearer)

        # Outgoing initiates novation and the other two parties agree
        novConf, newDeal = self.Novate(outgoing, incoming, remaining, oldDeal, rpEarlyAffirm=True, autoClear=True)

        # See that the clearer gets a notification about the _old trade_ and _new trade_
        dvh, newdvh = WaitForClearingUpdate(clearer, (oldDeal, newDeal))

        # BOTH deal ids should be in the clearer's NotPickedUp query
        self.assertTradesNPU(clearer, [oldDeal, newDeal])

        # Check the ClearingXML and then deduce the dvh to declear.
        # Check it's the same as the one we saved previously.
        self.assertEqual(self.DeduceDeclearDVH(clearer, dvh, oldDeal, 'Novated', 'DeReclear'), oldDeal['clearer'])
        self.assertEqual(self.DeduceDeclearDVH(clearer, newdvh, newDeal, 'New-Novated', 'DeReclear', oldDeal['dealId']), oldDeal['clearer'])

        # Ok, now get the clearer to deny the dereclear the deal
        DenyDeReclear(clearer, oldDeal['clearer'])

        self.WithdrawNovation(outgoing, incoming, remaining, novConf)

    def testFullNovateDeReclearActionButDeclear(self):

        # NOTE: BankA and BankB use ClearingHouseA who DOES allow auto-declear
        outgoing, remaining, incoming, clearer = self.bankA2, self.bankB2, self.bankC1, self.clearerA

        # Create a released and cleared trade
        oldDeal = self.CreateAutoClearedDeal(outgoing, remaining, clearer)

        # Outgoing initiates novation and the other two parties agree
        novConf, newDeal = self.Novate(outgoing, incoming, remaining, oldDeal, rpEarlyAffirm=False, autoClear=True)

        # See that the clearer gets a notification about the _old trade_ and _new trade_
        dvh, newdvh = WaitForClearingUpdate(clearer, (oldDeal, newDeal))

        # BOTH deal ids should be in the clearer's NotPickedUp query
        self.assertTradesNPU(clearer, [oldDeal, newDeal])

        # Check the ClearingXML and then deduce the dvh to declear.
        # Check it's the same as the one we saved previously.
        self.assertEqual(self.DeduceDeclearDVH(clearer, dvh, oldDeal, 'Novated', 'DeReclear'), oldDeal['clearer'])
        self.assertEqual(self.DeduceDeclearDVH(clearer, newdvh, newDeal, 'New-Novated', 'DeReclear', oldDeal['dealId']), oldDeal['clearer'])

        # Ok, now get the clearer to declear the cleared version
        DeclearDeal(clearer, oldDeal['clearer'])

        # Main parties should see in-flight confirmation deal go to Done & can release
        for who in (outgoing, incoming, remaining):
            WaitForDoneThenRelease(who, novConf['dealId'])

        # New parties wait to hear new deal is released, then send it to clearing
        for who in (incoming, remaining):
            who.waitFor({'dealId':newDeal['dealId'], 'newStateStr':'Released'})

        n = clearer.waitFor({'dealId':newDeal['dealId'], 'contractState':'Clearing',
                               'newStateStr':'SentForClearing'})

        clearer.DealUpdate(n['dvh'], SCML(Accept(LchMatchedTradeReference=GenCHRef(newDeal['dealId'], n['majorVer'])),
                                          MatchingServiceTradeReference=newDeal['dealId']))

    def testPartialNovateDeReclearAndUniamend(self):

        # NOTE: BankA and BankB use ClearingHouseA who DOES allow auto-declear
        outgoing, remaining, incoming, clearer = self.bankA2, self.bankB2, self.bankC2, self.clearerA

        # Create a released and cleared trade
        oldDeal = self.CreateAutoClearedDeal(outgoing, remaining, clearer)

        # Outgoing initiates novation and the other two parties agree
        novConf, newDeal = self.Novate(outgoing, incoming, remaining, oldDeal, isPartial=True)

        # See that the clearer gets a notification about the _old trade_
        dvh = WaitForClearingUpdate(clearer, (oldDeal,))[0]

        # ONLY old-deal id should be in the clearer's NotPickedUp query
        self.assertTradesNPU(clearer, [oldDeal], [newDeal])

        # Check the ClearingXML and then deduce the dvh to declear.
        # Check it's the same as the one we saved previously.
        self.assertEqual(self.DeduceDeclearDVH(clearer, dvh, oldDeal, 'Novated-Partial', 'DeReclear'), oldDeal['clearer'])

        # Submit a status update common to both sides (on the old trade) (twice??)
        for i in range(0,2):
            self.__DoStatusUpdate(oldDeal['dealId'], 'Novated-Partial', clearer, (outgoing,remaining))

            # NOTE: remaining sill see a notification for the new trade as well
            remaining.waitFor({'dealId':newDeal['dealId'], # NOTE: NEW_TRADE deal id
                               'newStateStr':'UpdatedForClearing'})

        # Ok, now get the clearer to declear the cleared version
        DeReclearDeal(clearer, oldDeal['clearer'])

        # Main parties should see in-flight confirmation deal go to Done & can release
        WaitForDoneThenRelease(remaining, novConf['dealId'])
        # Remaining should be able to update private data before outgoing
        # releases:
        sinkupdate = SinkUpdate(swPrivateData(swPrivateTradeId='Validated'))
        # dvh should be the latest
        remaining.DealUpdate(GetLatestDVH(remaining, oldDeal['dealId']), sinkupdate)
        WaitForDoneThenRelease(outgoing, novConf['dealId'])

        # Remaining should be able to update private data before incoming
        # releases and after outgoing releases:
        # dvh should be the latest
        remaining.DealUpdate(GetLatestDVH(remaining, oldDeal['dealId']), sinkupdate)

        # Now incoming releases and old deal goes to clearing
        WaitForDoneThenRelease(incoming, novConf['dealId'])
        # Fetch the clearing xml and verify a few things
        # The deal should be in a state of Clearing-Released
        self.assertClearingXml(clearer, GetLatestDVH(clearer, oldDeal['dealId']), oldDeal)
        self.assertEqual(clearer.DealGetPrivateBookingState(oldDeal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE), "Released")

    def testFullNovateDeReclearAndUniamend(self):

        # NOTE: BankA and BankB use ClearingHouseA who DOES allow auto-declear
        outgoing, remaining, incoming, clearer = self.bankA2, self.bankB2, self.bankC1, self.clearerA

        # Create a released and cleared trade
        oldDeal = self.CreateAutoClearedDeal(outgoing, remaining, clearer)

        # Outgoing initiates novation and the other two parties agree
        novConf, newDeal = self.Novate(outgoing, incoming, remaining, oldDeal, rpEarlyAffirm=False, autoClear=True)

        # See that the clearer gets a notification about the _old trade_ and _new trade_
        dvh, newdvh = WaitForClearingUpdate(clearer, (oldDeal, newDeal))

        # BOTH deal ids should be in the clearer's NotPickedUp query
        self.assertTradesNPU(clearer, [oldDeal, newDeal])

        # Check the ClearingXML and then deduce the dvh to declear.
        # Check it's the same as the one we saved previously.
        self.assertEqual(self.DeduceDeclearDVH(clearer, dvh, oldDeal, 'Novated', 'DeReclear'), oldDeal['clearer'])
        self.assertEqual(self.DeduceDeclearDVH(clearer, newdvh, newDeal, 'New-Novated', 'DeReclear', oldDeal['dealId']), oldDeal['clearer'])

        # Submit a status update common to both sides (on the old trade) (twice??)
        for i in range(0,2):
            self.__DoStatusUpdate(oldDeal['dealId'], 'Novated', clearer, (outgoing,remaining))
            # NOTE: remaining sill see a notification for the new trade as well
            remaining.waitFor({'dealId':newDeal['dealId'], 'newStateStr':'UpdatedForClearing'})

        # Status update the new trade as well (twice??)
        for i in range(0,2):
            self.__DoStatusUpdate(newDeal['dealId'], 'New-Novated', clearer, (incoming,remaining))

            # NOTE: remaining sill see a notification for the old trade as well, but that has
            #       been and gone by the time he recieves the one on the new trade.
            #remaining.waitFor({'dealId':oldDeal['dealId'], 'newStateStr':'UpdatedForClearing'})

        # Ok, now get the clearer to declear the cleared version
        DeReclearDeal(clearer, oldDeal['clearer'])

        # Main parties should see in-flight confirmation deal go to Done & can release
        WaitForDoneThenRelease(remaining, novConf['dealId'])

        # Remaining should be able to update private data before outgoing releases
        sinkupdate = SinkUpdate(swPrivateData(swPrivateTradeId='Validated'))
        # dvh should be the latest
        remaining.DealUpdate(GetLatestDVH(remaining, oldDeal['dealId']), sinkupdate)
        WaitForDoneThenRelease(incoming, novConf['dealId'])

        # Remaining should be able to update private data before incoming
        # releases and after outgoing releases:
        # dvh should be the latest
        remaining.DealUpdate(GetLatestDVH(remaining, newDeal['dealId']), sinkupdate)

        # Now outgoing releases and old deal goes to clearing
        WaitForDoneThenRelease(outgoing, novConf['dealId'])
        # Fetch the clearing xml and verify a few things
        # The new-novated deal should be in a state of Clearing-Released
        self.assertClearingXml(clearer, GetLatestDVH(clearer, newDeal['dealId']), newDeal)
        self.assertEqual(clearer.DealGetPrivateBookingState(newDeal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE), "Released")

    @gen_curried_tests(path=clearDealPaths, rpEarlyAffirm = [False, True])
    def testNovateDeclear(self, path, rpEarlyAffirm):

        # NOTE: BankA and BankB use ClearingHouseA who DOES allow auto-declear
        # NOTE: BankB and BankC use ClearingHouseB who does not allow auto-declear
        outgoing, remaining, incoming, clearer, clearer2 = self.bankA1, self.bankB1, self.bankC1, self.clearerA, self.clearerB

        # Create a released and cleared trade
        oldDeal = self.CreateClearedDeal(outgoing, remaining, clearer, path)

        # Outgoing initiates novation and the other two parties agree
        novConf, newDeal = self.Novate(outgoing, incoming, remaining, oldDeal, rpEarlyAffirm)

        # See that the clearer gets a notification about the _old trade_
        dvh = WaitForClearingUpdate(clearer, (oldDeal,))[0]

        # ONLY old-deal id should be in the clearer's NotPickedUp query
        self.assertTradesNPU(clearer, [oldDeal], [newDeal])

        # Check the ClearingXML and then deduce the dvh to declear.
        # Check it's the same as the one we saved previously.
        self.assertEqual(self.DeduceDeclearDVH(clearer, dvh, oldDeal, 'Novated', 'Declear'), oldDeal['clearer'])

        # Try to declear current version - should fail (this version is not cleared)
        self.assertDeClearingError(clearer, dvh, 'SWERR_DealNotEligibleToClear')
        # (Test the alternative method using the UpdateClearing SCML)
        self.assertAPIError(DeclearDeal, (clearer, dvh), swig_pyapi.SWERR_TradeIsNotCleared)
        # Try to deny the declear - again should fail (this version is not cleared)
        self.assertAPIError(DenyDeclear, (clearer, dvh), swig_pyapi.SWERR_TradeIsNotCleared)

        # Ok, deny the declear on the (correct) cleared version
        DenyDeclear(clearer, oldDeal['clearer'])

        # _Confirmation_ deal should be affirmed back to remaining ...
        dvh = remaining.waitFor({'dealId':novConf['dealId'], 'contractState':'New',
                                 'newState':swig_pyapi.SWDS_AwaitingMyAction})['dvh']

        # ... who can then affirm back to the clearing house
        remaining.DealAffirm(dvh, '', PrivateData(), '')

        # See that the clearer gets a notification about the _old trade_ again
        dvh = clearer.waitFor({'dealId':oldDeal['dealId'], 'contractState':'Novated',
                               'newStateStr':'SentForClearingUpdate'})['dvh']

        # both ids should be gone from the clearer's NotPickedUp query
        self.assertTradesNPU(clearer, [], [oldDeal, newDeal])
        # ONLY old-deal id should be in the clearer's Pending query
        self.assertTradesPending(clearer, [oldDeal], [newDeal])

        # Check the ClearingXML and then deduce the dvh to declear.
        # Check it's the same as the one we saved previously.
        self.assertEqual(self.DeduceDeclearDVH(clearer, dvh, oldDeal, 'Novated', 'Declear'), oldDeal['clearer'])

        # Submit a status update common to both sides (on the old trade) (twice??)
        for i in range(0,2):
            self.__DoStatusUpdate(oldDeal['dealId'], 'Novated', clearer, (outgoing,remaining))

            # NOTE: remaining sill see a notification for the new trade as well
            dvh = remaining.waitFor({'dealId':newDeal['dealId'], # NOTE: NEW_TRADE deal id
                                     'contractState':'New-Novated',
                                     'newStateStr':'UpdatedForClearing'})['dvh']

        # Bug when parties log out and back in ...
        for who in (outgoing, remaining, incoming):
            who.Logout()

        msg = "Clearing status: updated when parties logged out."
        dvh = GetLatestDVH(clearer, oldDeal['dealId'])
        id,major,private,side = clearer.DealGetIDVersionsAndSide(dvh)
        csXml = SCML(StatusUpdate(ClearingServiceTradeReference=GenCHRef(id, major), ClearingServiceStatusUpdate=msg),
                     MatchingServiceTradeReference=GenMWRef(id, major))
        clearer.DealUpdate(dvh, csXml)

        for who in (outgoing, remaining, incoming):
            who.Login(who.userId, who.userId)

        # Incoming uniamends the new trade (MWDEV-28013)
        sinkupdate = SinkUpdate(swPrivateData(swPrivateTradeId='UniAmended'))
        incoming.DealUpdate(GetLatestDVH(incoming, newDeal['dealId']), sinkupdate)

        # Ok, now get the clearer to declear the cleared version
        clearer.DealAllowDeClearingEx(deals(dvh=oldDeal['clearer']))

        # Main parties should see in-flight confirmation deal go to Done & can release
        dvho = outgoing.waitFor({'dealId':novConf['dealId'], 'newState':swig_pyapi.SWDS_AffirmedDeal})['dvh']
        swml = outgoing.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, dvho)
        self.assertEqual(None, GetValue(swml, 'swClearingStatus', default=None))
        dvhi = incoming.waitFor({'dealId':novConf['dealId'], 'newState':swig_pyapi.SWDS_AffirmedDeal})['dvh']
        dvhr = remaining.waitFor({'dealId':novConf['dealId'], 'newState':swig_pyapi.SWDS_AffirmedDeal})['dvh']
        swml = remaining.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, dvhr)
        self.assertEqual(None, GetValue(swml, 'swClearingStatus', default=None))

        # Query deals for outgoing/incoming/remaining and check Booking State
        self.assertTradesDone(outgoing,  [oldDeal], [newDeal])
        self.assertTradesDone(incoming,  [newDeal], [oldDeal])
        self.assertTradesDone(remaining, [oldDeal, newDeal])

        # Let all parties release
        dvho = outgoing.DealRelease(dvho, PrivateData())
        dvhi = incoming.DealRelease(dvhi, PrivateData())
        dvhr = remaining.DealRelease(dvhr, PrivateData())

        # Parties wait to hear deals are released, then send new trade to clearing
        for who in (outgoing, remaining):
            who.waitFor({'dealId':oldDeal['dealId'], 'newStateStr':'Released'})

        for who in (incoming, remaining):
            who.waitFor({'dealId':newDeal['dealId'], 'newStateStr':'Released'})

        # New parties send new deal for clearing _at a different clearing house_
        self.CreateClearedVersion(remaining, incoming, clearer2, newDeal, False, 'ONBCHLEB1')

    @gen_curried_tests(path=clearDealPaths)
    def testNovateDeclearWithRpChanges(self, path):

        # NOTE: BankA and BankB use ClearingHouseA who DOES allow auto-declear
        # NOTE: BankB and BankC use ClearingHouseB who does not allow auto-declear
        outgoing, remaining, incoming, clearer, clearer2 = self.bankA1, self.bankB1, self.bankC1, self.clearerA, self.clearerB

        # Create a released and cleared trade
        oldDeal = self.CreateClearedDeal(outgoing, remaining, clearer, path)

        # Outgoing initiates novation and the other two parties agree
        novConf, newDeal = self.Novate(outgoing, incoming, remaining, oldDeal, withChanges=True)

        # See that the clearer gets a notification about the _old trade_
        dvh = WaitForClearingUpdate(clearer, (oldDeal,))[0]

        # Check the ClearingXML and then deduce the dvh to declear.
        # Check it's the same as the one we saved previously.
        self.assertEqual(self.DeduceDeclearDVH(clearer, dvh, oldDeal, 'Novated', 'Declear'), oldDeal['clearer'])

        # Try to declear current version - should fail (this version is not cleared)
        self.assertDeClearingError(clearer, dvh, 'SWERR_DealNotEligibleToClear')

        # Ok, now get the clearer to declear the cleared version
        clearer.DealAllowDeClearingEx(deals(dvh=oldDeal['clearer']))

        # Main parties should see in-flight confirmation deal go to Done & can release
        for who in (outgoing, incoming, remaining):
            WaitForDoneThenRelease(who, novConf['dealId'])

        # New parties wait to hear new deal is released, then send it to clearing
        for who in (incoming, remaining):
            who.waitFor({'dealId':newDeal['dealId'], 'newStateStr':'Released'})

        # New parties send new deal for clearing _at a different clearing house_
        self.CreateClearedVersion(remaining, incoming, clearer2, newDeal, False, 'ONBCHLEB1')

    @gen_curried_tests(path=clearDealPaths)
    def testNovateDenyDeclearAndWithdraw(self, path):

        # NOTE: BankA and BankB use ClearingHouseA who DOES allow auto-declear
        outgoing, remaining, incoming, clearer = self.bankA1, self.bankB1, self.bankC1, self.clearerA

        # Create a released and cleared trade
        oldDeal = self.CreateClearedDeal(outgoing, remaining, clearer, path)

        # Outgoing initiates novation and the other two parties agree
        novConf, newDeal = self.Novate(outgoing, incoming, remaining, oldDeal)

        # See that the clearer gets a notification about the _old trade_
        dvh = WaitForClearingUpdate(clearer, (oldDeal,))[0]

        # Check the ClearingXML and then deduce the dvh to declear.
        # Check it's the same as the one we saved previously.
        self.assertEqual(self.DeduceDeclearDVH(clearer, dvh, oldDeal, 'Novated', 'Declear'), oldDeal['clearer'])

        # Ok, deny the declear on the (correct) cleared version
        DenyDeclear(clearer, oldDeal['clearer'])

        self.WithdrawNovation(outgoing, incoming, remaining, novConf)

if __name__ == "__main__":
    PyAPITestProgram()
