"""API test script 2 for batch declearing """

from pyapi.util import *
from pyapi.deal import CompleteDirectDeal
from pyapi.mwxml.mwSCML import *
from pyapi.mwxml.mwSinkUpdate import *
from util import *

from lxml import objectify

from datetime import datetime, timedelta

def GetLatestDVH(session, dealId, major=swig_pyapi.SWS_LATESTVERSION):
    return session.DealGetVersionHandle(dealId, major,
                                        swig_pyapi.SWS_LATESTVERSION,
                                        swig_pyapi.SWS_MYSIDE)

def BiAmendDeal(sender, receiver, dealId):
    """Sender initiates a biamend, function returns the sender's latest dvh"""

    # Sender starts a biamend to make the deal look like its v1
    swdml = sender.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED,
                                sender.DealGetVersionHandle(dealId,
                                                            1,
                                                            swig_pyapi.SWS_LATESTVERSION,
                                                            swig_pyapi.SWS_MYSIDE))
    dvh = sender.waitFor({'dealId': dealId, 'newStateStr': 'RegisteredForClearing'})['dvh']
    return sender.SubmitAmendment(dvh, Parse(swdml), PrivateData(), receiver, '')

def DeclearDeal(session, dvh):
    id,major,private,side = session.DealGetIDVersionsAndSide(dvh)
    return session.DealUpdate(dvh, SCML(AcceptDeclear='', MatchingServiceTradeReference=GenMWRef(id, major)))

def DeReclearDeal(session, dvh, msg=''):
    id, major, private, side = session.DealGetIDVersionsAndSide(dvh)
    return session.DealUpdate(dvh, SCML(AcceptDereclear(LchMatchedTradeReference=GenCHRef(id, major), AcceptText=msg),
                                        MatchingServiceTradeReference=GenMWRef(id, major)))


class NovationState(object):
    def __init__(self, outgoing, incoming, remaining, deal, partial=False, autoClear=False):
        # Outgoing addresses deal and submits novation to incoming and remaining
        dvh = deal['sender']
        swdml = outgoing.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, dvh)
        swdml = swxml.ReaddressNovationDeal(swdml, outgoing, incoming, remaining, partial=partial)
        recipXml = swxml.GetNovationRecipientsXml(swdml, outgoing, incoming, remaining)

        dvh = outgoing.SubmitNovation(dvh, swdml, PrivateData(), recipXml, "")
        self.confId = outgoing.DealGetIDVersionsAndSide(dvh)[0]
        self.oldDealId = deal['dealId']
        self.newDealId = None
        self.incoming = incoming
        self.outgoing = outgoing
        self.remaining = remaining
        self.partial = partial
        self.autoClear = autoClear

    def _WaitFor(self, party, state, times=1):
        for i in xrange(times):
            dvh = party.waitFor({'dealId':self.confId, 'contractState':'New', 'newState':state})['dvh']
        return dvh

    def _GetNewDealId(self, dvh):
        swml = self.remaining.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, dvh)
        return int(EvalXPath(swml, 'number(//fpml:newTransactionReference//fpml:tradeId)'))

    def NovateDeal(self):
        """Outgoing initiates a novation, incoming agrees fee, then remaining agrees"""

        # Incoming waits for notification, then picks up and affirms
        dvh = PickupAndAffirm(self.incoming, self.confId, 'New', self.autoClear)

        # Remaining waits for 2 extra notifications, then picks up and affirms
        # (ie. as well as the usual 'Deal received', there'll be  incoming pickup and incoming affirm)
        self._WaitFor(self.remaining, swig_pyapi.SWDS_PendingDirectDealWithMe, 2)
        dvh = PickupAndAffirm(self.remaining, self.confId, 'New')

        # Get the new trade id
        self.newDealId = self._GetNewDealId(dvh)

        # Return confirmation and new trade deal ids
        #print "NovateDeal() - conf, old, new == " + str(self.confId) + ", " + str(self.oldDealId) + ", " + str(self.newDealId)
        return self.confId, self.newDealId

    def NovateDealWithRpChanges(self):
        """Outgoing initiates a novation, incoming agrees fee, remaining changes something, incoming agrees"""

        # Incoming waits for notification, then picks up and affirms
        dvh = PickupAndAffirm(self.incoming, self.confId, 'New')

        # Remaining waits for 3 notifications, then picks up trade
        # (ie. as well as the usual 'Deal received', there'll be  incoming pickup and incoming affirm)
        dvh = self._WaitFor(self.remaining, swig_pyapi.SWDS_PendingDirectDealWithMe, 3)
        dvh = self.remaining.DealPickup(dvh, PrivateData())

        # Get the newDealId from the SWDML
        self.newDealId = self._GetNewDealId(dvh)

        # Simple change of Non-Reliance before affirming back
        swdml = self.remaining.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, dvh)
        swdml = swdml.replace('<nonReliance/>', '', 1)
        dvh = self.remaining.DealAffirm(dvh, swdml, PrivateData(), '')

        # Incoming waits for 'awaiting me' notification and then agrees
        dvh = self._WaitFor(self.incoming, swig_pyapi.SWDS_AwaitingMyAction)
        dvh = self.incoming.DealAffirm(dvh, '', PrivateData(), '')

        # Return confirmation and new trade deal ids
        #print "NovateDealWithRpChanges() - conf, old, new == " + str(self.confId) + ", " + str(self.oldDealId) + ", " + str(self.newDealId)
        return self.confId, self.newDealId

    def NovateDealWithRpEarlyAffirm(self):
        """Outgoing initiates a novation, remaining consents early, then incoming agrees last"""

        # Remaining waits for notification, then picks up and affirms
        dvh = PickupAndAffirm(self.remaining, self.confId, 'New')

        # Get the new trade id
        self.newDealId = self._GetNewDealId(dvh)

        # Incoming waits for 1 extra notification, then picks up and affirms
        # (ie. as well as the usual 'Deal received', there'll be  remaining pickup)
        dvh = self._WaitFor(self.incoming, swig_pyapi.SWDS_PendingDirectDealWithMe)
        dvh = PickupAndAffirm(self.incoming, self.confId, 'New', self.autoClear)

        if self.autoClear:
            dvh = self._WaitFor(self.remaining, swig_pyapi.SWDS_AwaitingMyAction)
            self.remaining.DealAffirm(dvh, '', PrivateData(), '')

        # Return confirmation and new trade deal ids
        #print "NovateDealWithRpEarlyAffirm() - conf, old, new == " + str(self.confId) + ", " + str(self.oldDealId) + ", " + str(self.newDealId)
        return self.confId, self.newDealId


def WaitForFullNovationDeReclearNotifications(clearer, oldDealId, newDealId):
    # See that the clearer gets a notification about the _old trade_ and _new trade_
    def wait(dealId, state):
        for i in xrange(2): # two parties
            dvh = clearer.waitFor({'dealId':dealId, # NOTE: NEW_TRADE deal id
                                   'contractState':state,
                                   'newStateStr':'SentForClearingUpdate'})['dvh']
        return dvh
    return wait(oldDealId, 'Novated'), wait(newDealId, 'New-Novated')


class TestDeclearing(PyAPITestCase):

    autoClearDealPath = '{{sample_trades/valid/swdml/4.2/SingleCurrencyInterestRateSwap/o_USD_CLIENTCLEAR.xml.swdml.xml}}'

    def __VerifyClearingXML(self, clearingXML, dealId):
        self.assertEqual(dealId, clearingXML.swTradeId)
        self.assertEqual('Clearing', clearingXML.swContractState)
        self.assertEqual('Clear', clearingXML.swClearingAction)

    def __DoStatusUpdate(self, dealId, cState, clearer, parties):

        msg = "Clearing status: updated."
        dvh = GetLatestDVH(clearer, dealId)
        id,major,private,side = clearer.DealGetIDVersionsAndSide(dvh)
        csXml = SCML(StatusUpdate(ClearingServiceTradeReference=GenCHRef(id, major), ClearingServiceStatusUpdate=msg),
                     MatchingServiceTradeReference=GenMWRef(id, major))
        clearer.DealUpdate(dvh, csXml)

        for session in parties:
            # parties should get update notification and can see message
            dvh = session.waitFor({'dealId':dealId, 'contractState':cState,
                                   'newStateStr':'UpdatedForClearing'})['dvh']
            swml = session.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, dvh)
            self.assertEqual(msg, GetValue(swml, 'swClearingStatus'))

    def CreateAutoClearedDeal(self, sender, receiver, clearer):
        deal = CompleteDirectDeal(sender, receiver, self.autoClearDealPath)
        dealId = deal['dealId']
        # See that the clearer gets a notification about this trade
        dvh_clearer = clearer.waitFor({'dealId': dealId, 'contractState':'Clearing',
                                       'newStateStr':'SentForClearing'})['dvh']

        # Fetch the clearing xml and verify a few things
        clearingXML = objectify.fromstring(clearer.DealGetXML(dvh_clearer, swig_pyapi.FpML_4_2, swig_pyapi.SWX_Clearing))
        self.__VerifyClearingXML(clearingXML, dealId)

        # Clear the deal
        dvh_clearer = clearer.waitFor({'dealId':dealId, 'contractState':'Clearing',
                                       'newStateStr':'SentForClearing'})['dvh']
        dvh_clearer = clearer.DealUpdate(dvh_clearer, SCML(Accept(LchMatchedTradeReference=GenCHRef(dealId, 2)),
                                                   MatchingServiceTradeReference=dealId))

        deal['clearer'] = dvh_clearer
        return deal

    def DeduceDeclearDVH(self, session, dvh, dealId, expectedCS, expectedAction, clearedDealId=None, checkCHRef=True):
        """Clearer gets and checks 'ClearingXML', and deduces the dvh to declear"""

        # Fetch the clearing xml and verify a few things
        clearingXML = objectify.fromstring(
            session.DealGetXML(dvh, swig_pyapi.FpML_4_2, swig_pyapi.SWX_Clearing))

        self.assertEqual(dealId, clearingXML.swTradeId)
        self.assertEqual(expectedCS, clearingXML.swContractState)
        self.assertEqual(expectedAction, clearingXML.swClearingAction)

        # Get the declear trade/version and verify it
        if clearedDealId == None:
            clearedDealId = dealId

        self.assertEqual(clearedDealId, clearingXML.swClearedTradeId)

        cMajor = int(clearingXML.swClearedContractVersion)

        if checkCHRef:
            for node in clearingXML.swClearingHouseTradeId:
                self.assertEqual(node, GenCHRef(clearedDealId, cMajor))

        # Return the dvh of the version to declear, according to the ClearingXML
        return session.DealGetVersionHandle(clearedDealId,cMajor,
                                            swig_pyapi.SWS_LATESTVERSION,
                                            swig_pyapi.SWS_MYSIDE)

    def __BiAmendDeReclearImpl(self, sender, receiver, clearer, dealId, dvhCleared, checkCHRef = True, inLoop = False):
        # Sender initiates biamend
        dvh = BiAmendDeal(sender, receiver, dealId)

        # Receiver then affirms with no changes
        dvh = PickupAndAffirm(receiver, dealId, 'Amended')

        # See that the clearer gets a notification about this trade
        for i in range(2):
            dvh = clearer.waitFor({'dealId':dealId, 'contractState':'Amended', 'newStateStr':'SentForClearingUpdate'})['dvh']

        # The deal should be in the clearer's NotPickedUp query
        self.assertIn(dealId, QueryDealIdsByBookingState(clearer, swig_pyapi.SWS_XMLTAG_BKSTATE_NOTPICKEDUP))

        # Check the ClearingXML and then deduce the dvh to declear.
        # Check it's the same as the one we saved previously.
        # When running in a loop our DVH will be from the last released CH side and may not match what DeduceDeclear returns
        if not inLoop:
            self.assertEqual(self.DeduceDeclearDVH(clearer, dvh, dealId, 'Amended', 'DeReclear', dealId, checkCHRef), dvhCleared)

        self.assertAPIError(DeReclearDeal, (clearer, dvh), swig_pyapi.SWERR_TradeIsNotCleared)

        dvhCleared = DeReclearDeal(clearer, dvhCleared)

        # Main parties should see in-flight deal go to Done & can release
        for session in (sender, receiver):
            WaitForDoneThenRelease(session, dealId)

        # Fetch the clearing xml and verify a few things
        # The deal should be in a state of Clearing-Released
        dvhCleared = GetLatestDVH(clearer, dealId)
        self.__VerifyClearingXML(objectify.fromstring(clearer.DealGetXML(dvhCleared, swig_pyapi.FpML_4_2, swig_pyapi.SWX_Clearing)),
                                 dealId)
        self.assertEqual(clearer.DealGetPrivateBookingState(dealId, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE), "Released")

        return dvhCleared

    def testBiAmendDeReclear(self):
        # Create and login our users
        # NOTE: BankA and BankB use ClearingHouseA who DOES allow auto-declear
        sender = GetSession('ONBbankAdapi18')
        receiver = GetSession('ONBbankBdapi15')
        clearer = GetSession('ONBclearinghouseAch7')

        # Create a released and cleared trade - remember its dvh for declearing later
        deal = self.CreateAutoClearedDeal(sender, receiver, clearer)

        self.__BiAmendDeReclearImpl(sender, receiver, clearer, deal['dealId'], deal['clearer'])

    def testBiAmendDeReclearN(self, nTimes=5):
        # Create and login our users
        # NOTE: BankA and BankB use ClearingHouseA who DOES allow auto-declear
        sender = GetSession('ONBbankAdapi18')
        receiver = GetSession('ONBbankBdapi15')
        clearer = GetSession('ONBclearinghouseAch7')

        # Create a released and cleared trade - remember its dvh for declearing later
        deal = self.CreateAutoClearedDeal(sender, receiver, clearer)

        for i in xrange(nTimes):
            dvhCleared = self.__BiAmendDeReclearImpl(sender, receiver, clearer, deal['dealId'], deal['clearer'], False, True)
            deal['clearer'] = dvhCleared

    def __FullNovateDeReclearImpl(self, outgoing, incoming, remaining, clearer, deal,
                                  extraAction=None, rpEarlyAffirm=False, checkCHRef=True, inLoop=False):

        dvhCleared = deal['clearer']
        oldDealId = deal['dealId']

        # Outgoing initiates novation and the other two parties agree
        if rpEarlyAffirm:
            confId, newDealId = NovationState(outgoing, incoming, remaining, deal, autoClear=True).NovateDealWithRpEarlyAffirm()
        else:
            confId, newDealId = NovationState(outgoing, incoming, remaining, deal, autoClear=True).NovateDeal()

        # See that the clearer gets a notification about the _old trade_ and _new trade_
        dvh, newdvh = WaitForFullNovationDeReclearNotifications(clearer, oldDealId, newDealId)

        # BOTH deal ids should be in the clearer's NotPickedUp query
        npuQueryResults = QueryDealIdsByBookingState(clearer, swig_pyapi.SWS_XMLTAG_BKSTATE_NOTPICKEDUP)
        self.assertIn(oldDealId, npuQueryResults)
        self.assertIn(newDealId, npuQueryResults)

        # Check the ClearingXML and then deduce the dvh to declear.
        # Check it's the same as the one we saved previously.
        # When running in a loop our DVH will be from the last released CH side and may not match what DeduceDeclear returns
        if not inLoop:
            self.assertEqual(self.DeduceDeclearDVH(clearer, dvh, oldDealId, 'Novated', 'DeReclear', oldDealId, checkCHRef), dvhCleared)
            self.assertEqual(self.DeduceDeclearDVH(clearer, newdvh, newDealId, 'New-Novated', 'DeReclear', oldDealId, checkCHRef), dvhCleared)

        if extraAction:
            kwds = {'clearer': clearer, 'dvhCleared': dvhCleared, 'incoming': incoming, 'confId': confId, 'oldDealId': oldDealId, 'newDealId': newDealId}
            dvh = extraAction(kwds)[0]

        # Check the ClearingXML and then deduce the dvh to declear.
        # Check it's the same as the one we saved previously.
        # When running in a loop our DVH will be from the last released CH side and may not match what DeduceDeclear returns
        if not inLoop:
            self.assertEqual(self.DeduceDeclearDVH(clearer, dvh, oldDealId, 'Novated', 'DeReclear', oldDealId, checkCHRef), dvhCleared)
            self.assertEqual(self.DeduceDeclearDVH(clearer, newdvh, newDealId, 'New-Novated', 'DeReclear', oldDealId, checkCHRef), dvhCleared)

        # Ok, now get the clearer to declear the deal
        dvhCleared = DeReclearDeal(clearer, dvhCleared)

        # Main parties should see in-flight confirmation deal go to Done & can release
        for session in (outgoing, incoming, remaining):
            WaitForDoneThenRelease(session, confId)

        # Fetch the clearing xml and verify a few things
        # The deal should be in a state of Clearing-Released
        dvhCleared = GetLatestDVH(clearer, newDealId)
        self.__VerifyClearingXML(objectify.fromstring(clearer.DealGetXML(dvhCleared, swig_pyapi.FpML_4_2, swig_pyapi.SWX_Clearing)),
                                 newDealId)

        deal['sender'] = incoming.waitFor({'dealId': newDealId,
                                           'newStateStr': 'RegisteredForClearing'})['dvh']
        deal['receiver'] = remaining.waitFor({'dealId': newDealId,
                                              'newStateStr': 'RegisteredForClearing'})['dvh']
        deal['dealId'] = newDealId
        deal['clearer'] = dvhCleared

        return deal

    def testFullNovateDeReclear(self, extraAction=None, rpEarlyAffirm=False):
        # Create and login our users
        # NOTE: BankA and BankB use ClearingHouseA who DOES allow auto-declear
        outgoing = GetSession('ONBbankAdapi19')
        remaining = GetSession('ONBbankBdapi16')
        incoming = GetSession('ONBbankDdapi8')
        clearer = GetSession('ONBclearinghouseAch7')

        # Create a released and cleared trade - remember its dvh for declearing later
        deal = self.CreateAutoClearedDeal(outgoing, remaining, clearer)

        self.__FullNovateDeReclearImpl(outgoing, incoming, remaining, clearer, deal)

    def testFullNovateDeReclearN(self, nTimes=5):
        # Create and login our users
        # NOTE: BankA and BankB use ClearingHouseA who DOES allow auto-declear
        outgoing = GetSession('ONBbankAdapi19')
        remaining = GetSession('ONBbankBdapi16')
        incoming = GetSession('ONBbankDdapi8')
        clearer = GetSession('ONBclearinghouseAch7')

        # Create a released and cleared trade - remember its dvh for declearing later
        deal = self.CreateAutoClearedDeal(outgoing, remaining, clearer)

        for i in xrange(nTimes):
            deal = self.__FullNovateDeReclearImpl(outgoing, incoming, remaining, clearer,
                                                  deal, checkCHRef=False, inLoop=True)
            outgoing, incoming = incoming, outgoing

    def __PartialNovateDeReclearImpl(self, outgoing, incoming, remaining, clearer, deal, checkCHRef=True, inLoop=False):

        dvhCleared = deal['clearer']
        oldDealId = deal['dealId']

        # Outgoing initiates novation and the other two parties agree
        confId, newDealId = NovationState(outgoing, incoming, remaining, deal, partial=True).NovateDeal()

        # See that the clearer gets a notification about the _old trade_
        for i in range(2):
            dvh = clearer.waitFor({'dealId':oldDealId, # NOTE: OLD_TRADE deal id
                                   'contractState':'Novated-Partial',
                                   'newStateStr':'SentForClearingUpdate'})['dvh']

        # ONLY old-deal id should be in the clearer's NotPickedUp query
        npuQueryResults = QueryDealIdsByBookingState(clearer, swig_pyapi.SWS_XMLTAG_BKSTATE_NOTPICKEDUP)
        self.assertIn(oldDealId, npuQueryResults)
        self.assertNotIn(newDealId, npuQueryResults)

        # Check the ClearingXML and then deduce the dvh to declear.
        # Check it's the same as the one we saved previously.
        # When running in a loop our DVH will be from the last released CH side and may not match what DeduceDeclear returns
        if not inLoop:
            self.assertEqual(self.DeduceDeclearDVH(clearer, dvh, oldDealId, 'Novated-Partial',
                                                   'DeReclear', oldDealId, checkCHRef), dvhCleared)

        # Try to declear current version - should fail (this version is not cleared)
        self.assertAPIError(DeReclearDeal, (clearer, dvh), swig_pyapi.SWERR_TradeIsNotCleared)

        # Submit a status update common to both sides (on the old trade) (twice??)
        for i in range(2):
            self.__DoStatusUpdate(oldDealId, 'Novated-Partial', clearer, (outgoing,remaining))

            # NOTE: remaining sill see a notification for the new trade as well
            dvh = remaining.waitFor({'dealId':newDealId, # NOTE: NEW_TRADE deal id
                                     'contractState':'New-Novated',
                                     'newStateStr':'UpdatedForClearing'})['dvh']

        # Ok, now get the clearer to declear the cleared version
        CH_ACCEPT_DE_RECLEAR_MSG = "Clearing status: accept dereclear."
        DeReclearDeal(clearer, dvhCleared, CH_ACCEPT_DE_RECLEAR_MSG)

        # Main parties should see in-flight confirmation deal go to Done & can release
        for session in (outgoing, incoming, remaining):
            WaitForDoneThenRelease(session, confId)

        # Check that both parties get the dereclear
        # message in the status update
        for session in (outgoing, remaining):
            dvh = session.waitFor({'dealId': oldDealId,
                                   'newStateStr': 'RegisteredForClearing'})['dvh']
            swml = session.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, dvh)
            self.assertEqual(CH_ACCEPT_DE_RECLEAR_MSG, GetValue(swml, 'swClearingStatus'))

        # Fetch the clearing xml and verify a few things
        # The deal should be in a state of Clearing-Released
        dvhCleared = GetLatestDVH(clearer, oldDealId)
        self.__VerifyClearingXML(objectify.fromstring(clearer.DealGetXML(dvhCleared, swig_pyapi.FpML_4_2, swig_pyapi.SWX_Clearing)),
                                 oldDealId)
        self.assertEqual(clearer.DealGetPrivateBookingState(oldDealId, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE), "Released")
        return dvhCleared

    def testPartialNovateDeReclear(self):
        # Create and login our users
        # NOTE: BankA and BankB use ClearingHouseA who DOES allow auto-declear
        outgoing = GetSession('ONBbankAdapi19')
        remaining = GetSession('ONBbankBdapi16')
        incoming = GetSession('ONBbankCdapi10')
        clearer = GetSession('ONBclearinghouseAch7')

        # Create a released and cleared trade - remember its dvh for declearing later
        deal = self.CreateAutoClearedDeal(outgoing, remaining, clearer)

        self.__PartialNovateDeReclearImpl(outgoing, incoming, remaining, clearer, deal)

    def testPartialNovateDeReclearN(self, nTimes = 1):
        # Create and login our users
        # NOTE: BankA and BankB use ClearingHouseA who DOES allow auto-declear
        outgoing = GetSession('ONBbankAdapi19')
        remaining = GetSession('ONBbankBdapi16')
        incoming = GetSession('ONBbankCdapi10')
        clearer = GetSession('ONBclearinghouseAch7')

        # Create a released and cleared trade - remember its dvh for declearing later
        deal = self.CreateAutoClearedDeal(outgoing, remaining, clearer)

        for i in xrange(nTimes):
            self.__PartialNovateDeReclearImpl(outgoing, incoming, remaining, clearer, deal, False, True)

    def testEarlyAffirmNovateDeReclear(self):
        self.testFullNovateDeReclear(rpEarlyAffirm = True)

    def testEarlyAffirmNovateInitiallyDenyDeReclear(self):
        self.testFullNovateInitiallyDenyDeReclear(True)

    def testFullNovateInitiallyDenyDeReclear(self, rpEarlyAffirm = False):
        def InitiallyDenyDeReclear(kwds):
            # Ok, now get the clearer to deny the dereclear the cleared version
            DenyDeReclear(kwds['clearer'], kwds['dvhCleared'])

            # _Confirmation_ deal should be affirmed back to remaining ...
            dvh = kwds['remaining'].waitFor({'dealId': kwds['confId'], 'contractState':'New',
                                             'newState':swig_pyapi.SWDS_AwaitingMyAction})['dvh']

            # ... who can then affirm back to the clearing house
            kwds['remaining'].DealAffirm(dvh, '', PrivateData(), '')

            # See that the clearer gets a notification about the _old trade_ and _new trade_
            return WaitForFullNovationDeReclearNotifications(kwds['clearer'], kwds['oldDealId'], kwds['newDealId'])

        self.testFullNovateDeReclear(InitiallyDenyDeReclear, rpEarlyAffirm = rpEarlyAffirm)


if __name__ == "__main__":
    PyAPITestProgram()

