"""API test script for notifications"""

from pyapi.swxml import *
from pyapi.mwxml.mwExercise import GetPhysicalExerciseXml
from pyapi.mwxml.mwTelemetryCommand import TelemetryCommand
from pyapi.mwxml.mwswTradeEventReportingDetails import *
from pyapi.util import session_backend, PyAPITestCase, api_hosts
from tracer import *
from nbase import *

import datetime
import itertools
import copy
from time import strftime
from random import randint

# The users to use
BROKER_USER_SUFFIX = 'brokerAbr1'
PARTYA_USER_SUFFIX = 'bankAdapi1'
PARTYA_USER_SS_SUFFIX = 'singlesidedAssu1'
PARTYA_USER2_SUFFIX = 'bankAdapi2'
PARTYA_USER3_SUFFIX = 'bankAdapi3'
PARTYA_USER4_SUFFIX = 'bankAdapi4'
PARTYA_USER6_SUFFIX = 'bankAdapi6'
PARTYA_SUPERUSER_SUFFIX = 'bankAdapi5'
PARTYB_USER_SUFFIX = 'bankBdapi1'
PARTYB_USER_SS_SUFFIX = 'singlesidedBssu1'
PARTYB_USER2_SUFFIX = 'bankBdapi2'
PARTYB_USER2_SS_SUFFIX = 'singlesidedBssu2'
PARTYB_USER3_SUFFIX = 'bankBdapi3'
PARTYB_USER3_SS_SUFFIX = 'singlesidedBssu3'
PARTYB_SUPERUSER_SUFFIX = 'bankBdapi5'
PARTYC_USER_SUFFIX = 'bankCdapi1'
PARTYC_USER_SS_SUFFIX = 'singlesidedCssu1'
PARTYC_USER2_SUFFIX = 'bankCdapi2'
PARTYC_USER2_SS_SUFFIX = 'singlesidedCssu2'
PARTYC_USER3_SUFFIX = 'bankCdapi3'
PARTYC_USER3_SS_SUFFIX = 'singlesidedCssu3'
PARTYC_SUPERUSER_SUFFIX = 'bankCdapi5'
PARTYD_USER_SUFFIX = 'bankDdapi1'
PARTYD_USER_SS_SUFFIX = 'singlesidedDssu1'
PARTYE_USER_SUFFIX = 'bankEdapi1'
EUA_USER1_SUFFIX = 'enduserAeut1'
EUA_USER2_SUFFIX = 'enduserAeut2'
EUA_USER3_SUFFIX = 'enduserAeut3'
CLEARINGHOUSE_USER_SUFFIX = 'clearinghouseAch1'

cpty = { "A" : "B", "B" : "A" }
txfrrecip = { "A1" : "A2", "B1" : "B2", "O1" : "O2", "R1" : "R2", "I1" : "I2", "O2" : "O1", "R2" : "R1", "I2" : "I1", "R3" : "R1", "I3": "I1" }

class PerSide(dict):
    """A dictionary like class that holds the different sides views of data"""

    def __keycheck__(self, key):
        assert len(key) == 1, "PerSide dict keys must be a side nmenonic (%s is not)" % key
        return key

    def __init__(self, *args, **kwargs):
        self.update(*args, **kwargs)

    def __getitem__(self, key):
        return dict.__getitem__(self, self.__keycheck__(key))

    def __setitem__(self, key, value):
        return dict.__setitem__(self, self.__keycheck__(key), value)

    def __delitem__(self, key):
        return dict.__delitem__(self, self.__keycheck__(key))

    def __contains__(self, key):
        return dict.__contains__(self, self.__keycheck__(key))

class PerUser(dict):
    """A dictionary like class that holds the different users views of data"""

    def __keycheck__(self, key):
        assert len(key) == 2, "PerUser dict keys must be a user nmenonic (%s is not)" % key
        return key

    def __init__(self, *args, **kwargs):
        self.update(*args, **kwargs)

    def __getitem__(self, key):
        return dict.__getitem__(self, self.__keycheck__(key))

    def __setitem__(self, key, value):
        return dict.__setitem__(self, self.__keycheck__(key), value)

    def __delitem__(self, key):
        return dict.__delitem__(self, self.__keycheck__(key))

    def __contains__(self, key):
        return dict.__contains__(self, self.__keycheck__(key))

class DealEngine(object):

    def __keepCptys(fun):
        """Decorator that restores unmodified default cpty copy after running function"""
        def wrapper(self, *args, **kwargs):
            try:
                ret = fun(self, *args, **kwargs)
            finally:
                if hasattr(self, '_origCptys'):
                    cpty.clear()
                    cpty.update(self._origCptys)
            return ret
        return wrapper

    def setCptys(self, cptys):
        """Change cpty global variable to reflect cptys[0]<->cptys[1] relationship"""
        if not hasattr(self, '_origCptys'):
            self._origCptys = cpty.copy()
        cpty.clear()
        cpty[cptys[0]] = cptys[1]
        cpty[cptys[1]] = cptys[0]

    @__keepCptys
    def Run(self, actionSequence):

        # make sure that the session objects can keep track of waited for notifications
        for user, session in self.users.iteritems():
            TraceSession.downcast(session)

        self.actionSequence = '_'.join(actionSequence)
        test_trace = TestTrace(genTestName(actionSequence), actionSequence)

        # For matching, each notional needs to be unique to avoid old trades
        # matching against new tests
        self.notional = str(int(strftime('%Y%j%H%M%S')) - 2010000000000) + '.' + str(int(time() * 100) % 100)
        logger.info(
                "Action sequence : " + str(actionSequence) \
                + " for notional " + str(self.notional) \
                + " in: " + self.__class__.__name__)

        for action in actionSequence:
            logger.info("******************** Action: %s ********************" % action)
            if action[1:2].isdigit():
                # Special user on given side
                who = action[0:2]
                what = action[2:]
            elif action[0] == "*":
                # Everyone
                who = action[0]
                what = action[1:]
            else:
                # Default user on the given side
                assert len(self.defaultUsers[action[0]]) == 1, "Cannot assume default user with multiple users %s" % self.defaultUsers[action[0]]
                who = self.defaultUsers[action[0]][0]
                what = action[1:]
            param = []
            if what.endswith(")"):
                what, t = what.split("(", 1)
                param = t.strip("()").split(",")

            test_trace.append(ActionTrace(who, what, param))

            self._checkDeal_preAction(who, what)

            if action in self.action_codes:
                self.action_codes[action](who, param)
            elif what in self.what_codes:
                self.what_codes[what](who, param)
            else:
                assert False, 'Unknown action: %s' % (action, )

            self.lastAction = action
            self._checkDeal()
            test_trace.collect(self.tradeDVHs)

        self.dvhSets.CheckActionsComplete()

        return test_trace

    __keepCptys = staticmethod(__keepCptys)

    def _checkDeal(self):
        self.dvhSets.performEnabledChecks()

    def _checkDeal_preAction(self, who, what):
        '''Some checks require to be performed before action'''
        pass

    def DefCpty(self, who):
        assert len(self.defaultUsers[cpty[who[0]]]) == 1, "Cannot use DefCpty when there is more than one default user for the cpty side: %s" % self.defaultUsers[cpty[who[0]]]
        return self.defaultUsers[cpty[who[0]]][0]

    def DefUser(self, who):
        assert len(self.defaultUsers[who[0]]) == 1, "Cannot use DefUser when there is more than one default user for the given side: %s" % self.defaultUsers[who[0]]
        return self.defaultUsers[who[0]][0]

    def SetChecks(self, newState):
        self.dvhSets.checkConsistent = newState
        self.dvhSets.checkOldNotAllowed = newState
        self.dvhSets.checkNotAllowedFns = newState
        self.dvhSets.checkSWDML = newState

    def ChecksOff(self, who, param):
        # Turn off the extended DVH and XML checks, can only be turned on and off for everyone
        # currently, useful for speeding up tests where the early part of the test has already
        # been exercised.
        assert who == "*"
        self.SetChecks(False)

    def ChecksOn(self, who, param):
        assert who == "*"
        self.SetChecks(True)

    def FalsePerUser(self):
        return {k: False for k in self.tradeDVHs.keys()}
    def ValuePerSide(self, v = False):
        return {k: v for k in set([u[0] for u in self.tradeDVHs.keys()])}

    def StartNewMajorVersion(self, contractState="New", dealId=None, allocCount=0):
        self.pickedUp = PerSide(self.ValuePerSide())
        self.everPickedUp = PerSide(self.ValuePerSide()) # In this Major Version
        self.sentForClearing = PerSide(self.ValuePerSide())
        self.awaitingAcknowledgement = PerUser()
        self.agreed = PerSide(self.ValuePerSide())
        self.matchDeleted = PerSide(self.ValuePerSide())
        self.fixedRate = PerSide()
        self.dealDone = False
        self.Withdrawn = False # Or Rejected
        self.InControl = None # Side rather than user (e.g. "A" not "A1")
        self.lastToAffirm = None
        self.allocationCount = 0
        self.physicalExercise = False
        self.clearingHouseDeclearedAfterAmendmentSubmitted = False
        self.clearingHouseRejectedClearing = False
        self.dealId = dealId
        self.tradeDVHs.startNewMajor(contractState=contractState)
        for u in self.tradeDVHs.keys():
            if self.tradeDVHs[u].IAmOnMultipleSides:
                # You may not be on the same side in the PTE
                self.tradeDVHs[u].mySide = None
            if u[0] in cpty:
                self.awaitingAcknowledgement[u] = False

    # Something happened to take the deal to a terminal state
    def TerminalState(self, whoTerminated):
        for u in itertools.chain(*[ self.defaultUsers[s] for s in cpty.keys() ]):
            if getattr(self, 'physicalExercise', False):
                self.tradeDVHs[u].ModifyExclude(add = ['SPE'])
            if self.tradeDVHs[u].session.type != "AI":
                if not self.everPickedUp[u[0]] or self.pickedUp[u[0]]:
                    self.tradeDVHs[u].ModifyExclude(remove = ["M"])
                if self.pickedUp[u[0]]:
                    if not self.tradeDVHs.IsSingleSided(u):
                        self.tradeDVHs[u].ModifyExclude(remove = ["W"])
                    if self.InControl == u[0] and not self.agreed[u[0]] and not getattr(self, 'primeBrokerRejected', False):
                        self.tradeDVHs[u].ModifyExclude(remove = ["A"])
                # Ick - you can acknowledge without pickup (Bug?)
                if self.pickedUp[u[0]]:
                    # Whoever didn't terminate, must acknowledge if they had picked up
                    if whoTerminated != u:
                        self.tradeDVHs[u].ModifyExclude(add = ["K"])

            if self.agreed[u[0]] and self.lastToAffirm == u[0] and not self.InControl == u[0] and self.pickedUp[u[0]] and \
               not getattr(self, 'primeBrokerRejected', False) and not self.tradeDVHs.IsSingleSided(cpty[u[0]]):
                self.tradeDVHs[u].ModifyExclude(remove = ["L"])

        if not self.everPickedUp["B"]:
            # Interesting corner case - bug 11334 requires that you should be able to
            # update Widthdrawn trades, but equally you cannot update not-picked up trades
            # But withdrawn before pickup trades fail updates...
            for u in self.defaultUsers["B"]:
                self.tradeDVHs[u].ModifyExclude(remove = ["P", "J"])

    def GetActiveDeals(self, who, param):
        self.tradeDVHs[who].session.GetActiveDealInfo()

    def PurgeDVH(self, who, param):
        assert len(param) > 1
        majorDVHs = self.tradeDVHs[who].All(int(param[0]))
        self.tradeDVHs[who].session.SendTelemetry(TelemetryCommand('PurgeNoChatSync', majorDVHs[int(param[1])]))

    def LoadDVH(self, who, param):
        assert len(param) > 1
        isClearingHouse = self.tradeDVHs[who].session.groupSubType == "Clearing House"
        majorVer = int(param[0])
        dvh = self.tradeDVHs[who if self.tradeDVHs[who].HasDVH(majorVer) else self.DefCpty("A1")].All(majorVer)[int(param[1])]

        if isClearingHouse:
            self.tradeDVHs[who].session.DealGetClearingXML(dvh, swig_pyapi.FpML_4_2)
        else:
            self.tradeDVHs[who].session.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, dvh)

    def GetDealVersionHandle(self, who, param):
        if len(param) > 0:
            whoDealId = param[0]
        else:
            whoDealId = who
        forceLatest = int(param[1]) if len(param) > 1 else 0
        dvh = self.tradeDVHs[who].session.DealGetVersionHandle(self.tradeDVHs[whoDealId].DealId(), -1, -1, -1)
        if self.tradeDVHs[who].HasDVH() and not forceLatest:
            pass
            #TODO Fix Novation transfer
            #assert dvh == self.tradeDVHs[who].Latest(), "DealGetVersionHandle returned %s, expected %s" % (dvh, self.tradeDVHs[who].Latest())
        else:
            dealId, maj, prov, side = self.tradeDVHs[who].session.DealGetIDVersionsAndSide(dvh)
            self.tradeDVHs[who].Add(dvh, majorVer = maj)
            if dvh in self.tradeDVHs[who].session.participant.dvh2DealId:
                assert[self.tradeDVHs[who].session.participant.dvh2DealId[dvh] == dealId]
            else:
                self.tradeDVHs[who].session.participant.dvh2DealId[dvh] = dealId

    def Login(self, who, param):
        if who == "*":
            for u in self.users.itervalues():
                if len(param) > 0 and param[0] == "X":
                    u.Connect(u.host, u.timeout, None)
                u.Login(u.user, u.user)
        else:
            hosts = set(api_hosts)
            allowedHosts = set()
            exclude = set()
            reconnect = len(param) > 0 and param[0] == "X"
            if not len(hosts):
                logger.info("** bypassing multiple server login exclusions **")
            else:
                if len(param) > 1:
                    for u in param[1:]:
                        if u[0] != "^":
                            allowedHosts.add(self.tradeDVHs[u].session.host)
                        else:
                            exclude.add(self.tradeDVHs[u[1:]].session.host)
                if len(allowedHosts) > 0 or len(exclude) > 0:
                    if not len(allowedHosts):
                        allowedHosts = hosts
                    allowedHosts = allowedHosts.difference(exclude)
                    if not allowedHosts.isdisjoint(hosts):
                        self.tradeDVHs[who].session.host = allowedHosts.pop()
                    else:
                        logger.info("** bypassing multiple server login exclusions **")
            if reconnect:
                self.tradeDVHs[who].session.Connect(self.tradeDVHs[who].session.host, self.tradeDVHs[who].session.timeout, None)
            self.tradeDVHs[who].session.Login(self.tradeDVHs[who].session.user, self.tradeDVHs[who].session.user)

    def Logout(self, who, param):
        if who == "*":
            for u in self.users.itervalues():
                u.Logout()
                if len(param) > 0 and param[0] == "X":
                    u.Disconnect()
        else:
            self.tradeDVHs[who].session.Logout()
            if len(param) > 0 and param[0] == "X":
                self.tradeDVHs[who].session.Disconnect()

    def Pause(self, who, param):
        assert who == "*"
        Debug("Paused")

    def AllocPickup(self, who, param):
        assert len(param) == 1
        splitNum = int(param[0])
        assert not self.allocPickedUp[splitNum][who[0]], "%s is already picked up" % who
        tradeDVHs = self.dvhAllocSets[splitNum]
        dvh = tradeDVHs[who].session.dealPickup(tradeDVHs[who].Latest(), PrivateData(tradeDVHs[who].session))

        for u in self.defaultUsers[who[0]]:
            if u != who:
                if tradeDVHs[u].session.logged_in :
                        tradeDVHs.expectNotification(u, None, "Pending", newState = SWDS_Terminated, dvh=dvh)
                tradeDVHs[u].ModifyExclude(remove = ["P"])
                if not self.allocEverPickedUp[splitNum][who[0]]:
                    tradeDVHs[u].ModifyExclude(remove = ["J", "M"])

        tradeDVHs[who].Add(dvh)
        tradeDVHs[who].ModifyExclude(remove = ["P", "J"])

        expectedDealState = SWDS_PendingDirectDealWithMe if not self.allocPickedUp[splitNum][cpty[who[0]]] else SWDS_AwaitingMyAction
        tradeDVHs.expectNotification(self.DefCpty(who), "New-Allocation", "Pending", newState = expectedDealState)
        if tradeDVHs[who].session.groupSubType == "End User":
            tradeDVHs.expectNotification(who, "New-Allocation", "PickedUp")

        tradeDVHs[who].ModifyExclude(add = ["A", "W"])
        if self.allocLastToAffirm[splitNum] == who[0]:
            tradeDVHs[who].ModifyExclude(add = ["L"])

        self.allocPickedUp[splitNum][who[0]] = True
        self.allocEverPickedUp[splitNum][who[0]] = True

    def Pickup(self, who, param, onInControl=lambda: False):
        assert not self.pickedUp[who[0]], "%s is already picked up" % who
        dvh = self.tradeDVHs[who].session.dealPickup(self.tradeDVHs[who].Latest(), PrivateData(self.tradeDVHs[who].session))

        for u in self.defaultUsers[who[0]]:
            if u != who:
                if self.tradeDVHs[u].session.logged_in :
                    if self.dealDone:
                        self.tradeDVHs.expectNotification(u, None, "Done", newState = SWDS_Terminated, \
                            dealId = getattr(self, "doneDealId", self.dealId), dvh = dvh)
                    else:
                        self.tradeDVHs.expectNotification(u, None, "Pending", newState = SWDS_Terminated, \
                            dealId = self.dealId, dvh = dvh)
                self.tradeDVHs[u].ModifyExclude(remove = ["P"])
                if not self.everPickedUp[who[0]]:
                    self.tradeDVHs[u].ModifyExclude(remove = ["J", "M"])

        self.defaultUsers[who[0]] = [who]

        self.tradeDVHs[who].Add(dvh)
        self.tradeDVHs[who].ModifyExclude(remove = ["P"])
        autoReleaseOnPickup = False
        isDrafting = getattr(self, 'drafting', False)
        isUnaddressed = getattr(self, 'unaddressed', False)

        if hasattr(self, 'drafting') and self.drafting == who[0]:
            self.tradeDVHs[who].ModifyExclude(add = ["DD", "DU"])
        if self.dealDone:
            if self.tradeDVHs[who].session.groupSubType == "End User": #TODO or is single sided or has auto release
                autoReleaseOnPickup = True
            else:
                self.tradeDVHs[who].ModifyExclude(add = ["R"])
        else:
            if not self.tradeDVHs.IsSingleSided(cpty[who[0]]) and not isDrafting and not isUnaddressed:
                self.tradeDVHs[who].ModifyExclude(add = ["W"])
            if self.InControl == who[0]:
                self.tradeDVHs[who].ModifyExclude(add = ["A"])
            elif self.lastToAffirm == who[0]:
                self.tradeDVHs[who].ModifyExclude(add = ["L"])
        if self.everPickedUp[who[0]]:
            if autoReleaseOnPickup:
                self.tradeDVHs.expectNotification(who, None, "TransferPickUp")
            else:
                if not isDrafting:
                    self.tradeDVHs.expectNotification(who, None, "TransferPickUp", dvh = dvh)
            if not isDrafting and not isUnaddressed:
                self.tradeDVHs[who].ModifyExclude(add = ["M"])
        else:
            self.tradeDVHs.expectNotification(who, self.tradeDVHs.latestContractState(), "PickedUp", privateVer = 1, dvh = dvh)
            self.tradeDVHs[who].ModifyExclude(remove = ["J"])
            if self.InControl == who[0]:
                if onInControl():
                    pass
                elif self.pickedUp[cpty[who[0]]]:
                    self.tradeDVHs.expectNotification(self.DefCpty(who), None, "Pending", newState = SWDS_AwaitingCptyAction)
                elif self.everPickedUp[cpty[who[0]]]:
                    for u in self.defaultUsers[cpty[who[0]]]:
                        self.tradeDVHs.expectNotification(u, None, "Pending", newState = SWDS_IncomingTransfer)
                else:
                    self.tradeDVHs.expectNotification(self.DefCpty(who), None, "Pending", newState = SWDS_PendingDirectDealWithMe)
            else:
                self.tradeDVHs.expectNotification(self.DefCpty(who), None, "Pending", newState = SWDS_AwaitingMyAction)
        self.pickedUp[who[0]] = True
        self.everPickedUp[who[0]] = True
        if autoReleaseOnPickup:
            self.tradeDVHs.expectNotification(who, None, "Released", newState = SWDS_Released)
            self.ExpectRelease(who, autoReleased = True)

    def Pull(self, who, param):
        # Pull should not change the private version
        self.tradeDVHs[who].Add(self.tradeDVHs[who].session.dealPull(self.tradeDVHs[who].Latest()), privateVer = self.tradeDVHs[who].lastPrivateVer)
        self.tradeDVHs[who].ModifyExclude(add = ["A"], remove = ["L"])
        if self.pickedUp[cpty[who[0]]]:
            self.tradeDVHs[self.DefCpty(who)].ModifyExclude(remove = ["A"])
            self.tradeDVHs.expectNotification(self.DefCpty(who), None, "Pending", newState = SWDS_AwaitingCptyAction)
            assert self.tradeDVHs[who].session.DealGetDealState(self.tradeDVHs[who].Latest()) == SWDS_AwaitingMyAction
        else:
            ncs = None
            # This is clearly a hack. If a deal is submitted and then pulled while the cpty is not logged on then
            # highest major ver will be 0.
            if not self.tradeDVHs[self.DefCpty(who)].highestMajorVer:
                ncs = "New"
            self.tradeDVHs.expectNotification(self.DefCpty(who), ncs, "Pending", newState = SWDS_PendingDirectDealWithMe)
            assert self.tradeDVHs[who].session.DealGetDealState(self.tradeDVHs[who].Latest()) == SWDS_PendingDirectDealWithCptyPulled
        self.agreed[who[0]] = False
        self.InControl = who[0]

    def AllocWithdraw(self, who, param):
        assert len(param) == 1
        splitNum = int(param[0])
        tradeDVHs = self.dvhAllocSets[splitNum]
        tradeDVHs.expectNotification(who, None, "Withdrawn", dvh = tradeDVHs[who].session.dealWithdraw(tradeDVHs[who].Latest()))
        self.Withdrawn = True
        if any(tradeDVHs[u].session.type != "AI" for u in self.defaultUsers[cpty[who[0]]]):
            if self.allocEverPickedUp[splitNum][cpty[who[0]]]:
                newState = SWDS_Terminated if not self.allocPickedUp[splitNum][cpty[who[0]]] else SWDS_AwaitingAcknowledgement
                for u in self.defaultUsers[cpty[who[0]]]:
                    tradeDVHs.expectNotification(u, None, "Withdrawn", newState = newState)
                tradeDVHs.expectNotification(self.defaultUsers[cpty[who[0]]][0], None, "Cancelled")
                if self.allocPickedUp[cpty[who[0]]]:
                    self.allocAwaitingAcknowledgement[self.DefCpty(who)] = True
                else:
                    for u in self.defaultUsers[cpty[who[0]]]:
                        tradeDVHs[u].ModifyExclude(remove = ["P"])
            else:
                if not tradeDVHs.IsGSAM(self.DefCpty(who)) and not tradeDVHs.IsGSAM(who):
                    tradeDVHs.expectNotification(self.DefCpty(who), None, "Withdrawn", newState = SWDS_Terminated)
                else:
                    #MWDEV: NewStateStr should be Withdrawn
                    self.dvhSets.checkSWDML = False
                    tradeDVHs.expectNotification(self.DefCpty(who), None, "Pending", newState = SWDS_Terminated)

            if not self.allocPickedUp[splitNum][cpty[who[0]]]:
                tradeDVHs[self.DefCpty(who)].ModifyExclude(remove = ["P", "J", "M", "T"])
            else:
                tradeDVHs[self.DefCpty(who)].ModifyExclude(add = ["K"], remove = ["A", "M", "T", "W"])

        tradeDVHs[who].ModifyExclude(remove = ["A", "M", "T", "W"])

    def Withdraw(self, who, param):
        self.tradeDVHs.expectNotification(who, None, "Withdrawn", dvh = self.tradeDVHs[who].session.dealWithdraw(self.tradeDVHs[who].Latest()))
        self.TerminalState(who)
        self.Withdrawn = True

        if any(self.tradeDVHs[u].session.type != "AI" for u in self.defaultUsers[cpty[who[0]]]):
            if self.everPickedUp[cpty[who[0]]]:
                newState = SWDS_Terminated if not self.pickedUp[cpty[who[0]]] else SWDS_AwaitingAcknowledgement
                for u in self.defaultUsers[cpty[who[0]]]:
                    self.tradeDVHs.expectNotification(u, None, "Withdrawn", newState = newState)
                self.tradeDVHs.expectNotification(self.defaultUsers[cpty[who[0]]][0], None, "Cancelled")
                if self.pickedUp[cpty[who[0]]]:
                    self.awaitingAcknowledgement[self.DefCpty(who)] = True
                else:
                    for u in self.defaultUsers[cpty[who[0]]]:
                        self.tradeDVHs[u].ModifyExclude(remove = ["P"])
            else:
                self.tradeDVHs.expectNotification(self.DefCpty(who), None, "Withdrawn", newState = SWDS_Terminated, dealId = self.dealId, privateVer = 0)

        if hasattr(self, 'clearingHouseDVHAs'):
            # "Feature"/Bug1227, you can't uniamend trades that have a non-picked up later version
            self.clearingHouseDVHAs.ModifyExclude(add = ["SPB"])
            self.clearingHouseDVHBs.ModifyExclude(add = ["SPB"])

        self.tradeDVHs.ModifyExcludeSide(who[0], add = ["SPT"])
        self.tradeDVHs.ModifyExcludeSide(cpty[who[0]], add = ["SPT"])

    def DeleteDraft(self, who, param):
        assert self.drafting == who[0]
        self.tradeDVHs[who].Add(self.tradeDVHs[who].session.dealDeleteDraft(self.tradeDVHs[who].Latest()))
        self.tradeDVHs[who].ModifyExclude(remove = ["A", "DD", "DU"])
        self.drafting = None

class Trade(dict):
    """A dictionary like class that holds the different users views of the trade"""

    def __keycheck__(self, key):
        assert len(key) == 2, "Trade dict keys must be a user nmenonic (%s is not)" % key
        return key

    def __init__(self, *args, **kwargs):
        self.update(*args, **kwargs)
        self.released = {} # major version to PerSide
        self.contractStates = {1:'New'}

    def __getitem__(self, key):
        return dict.__getitem__(self, self.__keycheck__(key))

    def __setitem__(self, key, value):
        return dict.__setitem__(self, self.__keycheck__(key), value)

    def __delitem__(self, key):
        return dict.__delitem__(self, self.__keycheck__(key))

    def __contains__(self, key):
        return dict.__contains__(self, self.__keycheck__(key))

    def setReleased(self, side, major):
        assert major in self.released, "%s major not started, known majors: %s" % (major, self.released)
        assert side not in self.released[major]
        self.released[major][side] = True

    def isReleased(self, side, major = None):
        assert len(self.released) > 0
        if major == None:
            major = max(self.released.keys())
        return major in self.released and side in self.released[major]

    def startNewMajor(self, contractState="New"):
        if len(self.released) == 0:
            major = 1
        else:
            major = max(self.released.keys()) + 1
        self.released[major] = PerSide()
        if contractState is not None:
            self.contractStates[major] = contractState

    def resetContractState(self, contractState="New"):
        if len(self.released) == 0:
            major = 1
        else:
            major = max(self.released.keys())
        if contractState is not None:
            self.contractStates[major] = contractState

    def latestContractState(self):
        if not len(self.released.keys()):
            return ""
        return self.contractStates[max(self.released.keys())]

    def highestMajorVer(self):
        if not len(self.released.keys()):
            return 0
        return max(self.released.keys())

    def expectNotification(self, who, contractState, newStateStr, reserved = None, newState = SWDS_DealUpdated, dvh = None, dealId = None, privateVer = None, remove = True, swPrimeBrokerTradeId = None):
        if self[who].session.singleSided:
            return None
        if len(self.released) == 0:
            major = 1
        else:
            major = max(self.released.keys()) + 1
        if contractState is None and major in self.contractStates:
            contractState = self.contractStates[major]

        n = self[who].waitForNotification(contractState, newStateStr, newState = newState, dvh = dvh, dealId = dealId, privateVer = privateVer, remove = remove, swPrimeBrokerTradeId = swPrimeBrokerTradeId)
        majorVer = n["majorVer"]
        ncs = n["contractState"]
        if ncs != "":
            if ncs.endswith("-Match"):
                ncs = ncs[:-6]
            if majorVer > major or majorVer not in self.contractStates:
                assert contractState != None or \
                    (majorVer in self.contractStates and self.contractStates[majorVer] == ncs)
                self.contractStates[majorVer] = ncs
            else:
                assert self.contractStates[majorVer] == ncs, "majorVer:%d cs:%s expectedCS:%s" % (majorVer, self.contractStates[majorVer], ncs)
        lDealId = n["dealId"]
        if newState == SWDS_DealUpdated:
            multiSidedParticipants = set()
            sideActiveSessions = set()
            otherSideActiveSessions = {}
            for u in self.keys():
                if self[u].IAmOnMultipleSides:
                    multiSidedParticipants.add(self[u].session.participant)
                if u[0] == who[0]:
                    sideActiveSessions.add(self[u].session)
                    if u != who and self[u].session.logged_in:
                        n = self[u].waitForNotification(contractState, newStateStr, \
                            newState = newState, dvh = dvh, dealId = lDealId, privateVer = privateVer, remove = remove, swPrimeBrokerTradeId = swPrimeBrokerTradeId)
                else:
                    otherSideActiveSessions[self[u].session] = u
            for s in self[who].session.participant.sessions:
                if s not in sideActiveSessions:
                    notSide = None
                    IAmOnMultipleSides = False
                    if s in otherSideActiveSessions:
                        notSide = self[otherSideActiveSessions[s]].mySide
                        IAmOnMultipleSides = True
                    elif s.participant in multiSidedParticipants:
                        IAmOnMultipleSides = True
                    s.waitForNotification(contractState, newStateStr, \
                        newState = newState, dvh = dvh, dealId = lDealId, privateVer = privateVer, notSide = notSide, \
                        swPrimeBrokerTradeId = swPrimeBrokerTradeId, IAmOnMultipleSides = IAmOnMultipleSides)
        return n

    def ModifyExcludeSide(self, who, x = None, add = None, remove = None):
        assert x is None
        for u in self.keys():
            if u[0] == who[0]:
                self[u].ModifyExclude(add = add, remove = remove)

    def IsGSAM(self, who):
        if self[who].session.groupSubType == "End User" and self[who].session.legalEntities[0].isSingleSided:
            return True
        return False

    def IsSingleSided(self, who):
        if any(u[0] == who[0] and (self[u].session.singleSided or self.IsGSAM(u)) for u in self.keys()):
            assert all(u[0] != who[0] or self[u].session.singleSided or self.IsGSAM(u) for u in self.keys()), "Can't have mixed Single Sided/Double Sided users in a participant"
            return True
        return False

    def Empty(self, side):
        return all(u[0] != side or self[u].Empty() for u in self.keys())

class DirectDealEngine(DealEngine):
    def __init__(self, users, clearing=False, isLogoutLogin=False, backload = False, checkDUNotAllowed = True):
        self.ABInSameParticipant = users["A1"].participantId == users["B1"].participantId
        self.tradeDVHs = Trade({
         "A1" : DVHs(users["A1"], cpty=users["B1"], IAmOnMultipleSides = self.ABInSameParticipant),
         "B1" : DVHs(users["B1"], cpty=users["A1"], IAmOnMultipleSides = self.ABInSameParticipant)})

        self.dvhSets = DVHSets(dvhSets = [self.tradeDVHs["A1"], self.tradeDVHs["B1"]], checkDUNotAllowed = checkDUNotAllowed)
        self.defaultUsers = PerSide({ "A" : ["A1"], "B" : ["B1"], "D" : ["D1"] })

        if 'C1' in users:
            self.defaultUsers["C"] = ["C1"]
            self.tradeDVHs["C1"] = DVHs(users["C1"], IAmOnMultipleSides = True) # Doesn't matter which one - clearing sides are a mess
            self.dvhSets.Add(self.tradeDVHs["C1"])
            if clearing:
                self.clearingHouseDVHAs = self.tradeDVHs["C1"]
                self.clearingHouseDVHBs = DVHs(users["C1"], IAmOnMultipleSides = True)
                self.dvhSets.Add(self.clearingHouseDVHBs)

        for user in users:
            if user not in self.tradeDVHs:
                self.tradeDVHs[user] = DVHs(users[user], cpty=users["A1" if user[0] in ["B", "D"] else "B1"], \
                    IAmOnMultipleSides = self.ABInSameParticipant or user[0] == "C")
                self.dvhSets.Add(self.tradeDVHs[user])

        self.users = users
        self.isCleared = False
        self.lastToAffirm = None
        self.allocLastToAffirm = None
        self.isLogoutLogin = isLogoutLogin
        self.otcSummary = False
        self.cdsIndex = False
        self.isSwaption = False
        self.drafting = None
        self.backload = backload

        self.action_codes = {}

        self.what_codes = {
            "<"    : self.ChecksOff,
            ">"    : self.ChecksOn,
            "*"    : self.Pause,
            "A"    : self.Affirm,
            "AA"   : self.AllocAffirm,
            "AFC"  : self.AcceptForClearing,
            "CSU"  : self.ClearingStatusUpdate,
            "DC"   : self.Declear,
            "DD"   : self.DeleteDraft,
            "DU"   : self.DraftUpdate,
            "GDVH" : self.GetDealVersionHandle,
            "GAD"  : self.GetActiveDeals,
            "PGE"  : self.PurgeDVH,
            "LD"   : self.LoadDVH,
            "J"    : self.Reject,
            "AJ"   : self.AllocReject,
            "JD"   : self.RejectDK,
            "AK"   : self.AllocAcknowledge,
            "K"    : self.Acknowledge,
            "L"    : self.Pull,
            "LI"   : self.Login,
            "LO"   : self.Logout,
            "M"    : self.SendChatMessage,
            "MD"   : self.MatchDelete,
            "MU"   : self.MatchUpdate,
            "P"    : self.Pickup,
            "AP"   : self.AllocPickup,
            "RDC"  : self.RefuseDeclear,
            "RFC"  : self.RejectForClearing,
            "R"    : self.Release,
            "S"    : self.SubmitNewDeal,
            "SA"   : self.SubmitAmendment,
            "SD"   : self.SubmitDraftDeal,
            "SFC"  : self.SendForClearing,
            "SPE"  : self.SubmitPhysicalExercise,
            "SPT"  : self.SubmitPostTradeEvent,
            "T"    : self.Transfer,
            "U"    : self.Uniamend,
            "AW"   : self.AllocWithdraw,
            "W"    : self.Withdraw,
            "D"    : self.DealDispute,
        }

    def _checkDeal(self):
        if self.tradeDVHs['A1'].session.participantId == self.tradeDVHs['B1'].session.participantId:
            return
        self.dvhSets.performEnabledChecks(isDraft = (self.lastToAffirm == None),
                                          isClearedAndPostTradeEventInProgress = getattr(self, 'isClearedAndPostTradeEventInProgress', False),
                                          latestContractState = self.tradeDVHs.latestContractState(),
                                          highestMajorVer = self.tradeDVHs.highestMajorVer())

    def ExpectDone(self, who):
        dealId = None
        if self.tradeDVHs[who].session.type == "AI":
            defCpty = self.defaultUsers[cpty[who[0]]][0]
            whoDealId = self.tradeDVHs[who].DealId()
            whoCptyDealId = self.tradeDVHs[defCpty].DealId()
            if self.tradeDVHs[defCpty].session.type == "AI":
                dealId = {whoDealId, whoCptyDealId}

            n = self.tradeDVHs.expectNotification(who, None, "WithdrawnByMatch", dealId = dealId)

            if  self.tradeDVHs[defCpty].session.type == "AI":
                dealId = whoDealId if n['dealId'] == whoCptyDealId else whoCptyDealId

            self.doneDealId = dealId

            cs = "New-Match"
            #BUG35869
            if self.tradeDVHs[defCpty].session.type != "AI":
                cs = "New"
            #BUG35869-END

            #BUG?????
            else:
                self.tradeDVHs[who].ModifyExclude(add = ["M"])
            #BUG?????-END

            self.tradeDVHs[who] = DVHs(self.tradeDVHs[who].session, contractState = cs, excludeFns = self.tradeDVHs[who].excludeFns)
            self.dvhSets.Add(self.tradeDVHs[who])
            self.tradeDVHs.expectNotification(who, None, "PickedUp", dealId = dealId)
            if getattr(self, 'waitForAllocationAffirm', False):
                self.tradeDVHs.expectNotification(who, None, "Affirm", dealId = dealId)
            if self.tradeDVHs[defCpty].session.type != "AI":
                # Private match - the two trades are now joined
                if not self.pickedUp[defCpty[0]]:
                    for u in self.defaultUsers[cpty[who[0]]]:
                        self.tradeDVHs.expectNotification(u, None, "Pending", newState = SWDS_IncomingTransfer)
                else:
                    self.tradeDVHs.expectNotification(self.DefCpty(who), None, "Pending", newState = SWDS_AwaitingCptyAction)
                if getattr(self, 'waitForAllocationAffirm', False) and self.tradeDVHs[self.DefCpty(who)].session.type != "AI":
                    self.tradeDVHs.expectNotification(self.DefCpty(who), None, "Pending", newState = SWDS_AwaitingMyAction)
                    self.tradeDVHs.expectNotification(self.DefCpty(who), None, "CptyAffirm")
        for u in self.tradeDVHs.keys():
            if u[0] in cpty:
                self.tradeDVHs[u].ModifyExclude(add = ["SFC"]) # You don't have to be picked up to send for clearing

        for s in cpty.keys():
            if not self.tradeDVHs.IsGSAM(self.defaultUsers[s][0]):
                self.tradeDVHs.expectNotification(self.defaultUsers[s][0], None, "Done", dealId = dealId)

        for u in itertools.chain(*[ self.defaultUsers[s] for s in cpty.keys() ]):
            if u != who and self.tradeDVHs[u].session.type != "AI":
                if self.pickedUp[u[0]]:
                    self.tradeDVHs.expectNotification(u, None, "Done", newState = SWDS_AffirmedDeal)
                else:
                    self.tradeDVHs.expectNotification(u, None, "Done", newState = SWDS_IncomingTransfer)
            if self.tradeDVHs[u].session.type == "AI":
                self.tradeDVHs[u].ModifyExclude(remove = ["MD"])
            elif self.pickedUp[u[0]]:
                self.tradeDVHs[u].ModifyExclude(remove = ["W"])
            if self.lastToAffirm == u[0] and self.InControl == cpty[u[0]] and self.pickedUp[u[0]]:
                self.tradeDVHs[u].ModifyExclude(remove = ["L"])
        self.dealDone = True
        for u in itertools.chain(*[ self.defaultUsers[s] for s in cpty.keys() ]):
            if self.tradeDVHs[u].session.type == "AI":
                self.ExpectRelease(u, autoReleased = True, dealId = dealId)
            elif (self.tradeDVHs[u].session.groupSubType == "End User" and self.pickedUp[u[0]]): #TODO or is single sided or has auto release
                if not self.tradeDVHs.IsGSAM(u):
                    self.tradeDVHs.expectNotification(u, None, "Released", newState = SWDS_Released)
                    self.ExpectRelease(u, autoReleased = True)
            elif self.pickedUp[u[0]]:
                self.tradeDVHs[u].ModifyExclude(add = ["R"])

    def ExpectRelease(self, who, param = None, p = None, autoReleased = False, dvh = None, dealId = None):
        assert p is None
        if not self.tradeDVHs.IsGSAM(who):
            self.tradeDVHs.expectNotification(who, None, "Released", dvh = dvh, dealId = dealId)
        self.tradeDVHs.ModifyExcludeSide(who[0], add = ["SPB", "SPT"])
        if self.tradeDVHs[who].session.type != "AI":
            self.tradeDVHs[who].ModifyExclude(remove = ["M"])
        if not autoReleased:
            self.tradeDVHs[who].ModifyExclude(remove = ["R"])
        if self.tradeDVHs.IsSingleSided(cpty[who[0]]) or self.tradeDVHs.isReleased(cpty[who[0]]):
            if self.allocationCount > 0:
                self.tradeDVHs.startNewMajor(contractState="Allocated")
                if not self.tradeDVHs.IsGSAM(who):
                    self.tradeDVHs.expectNotification(who, "Allocated", "Sent", privateVer = 1)
                if not self.tradeDVHs.IsGSAM(self.DefCpty(who)):
                    self.tradeDVHs.expectNotification(self.DefCpty(who), "Allocated", "PickedUp", privateVer = 1)
                for u in [who, self.DefCpty(who)]:
                    if not self.tradeDVHs.IsGSAM(u):
                        self.tradeDVHs.expectNotification(u, "Allocated", "Done")
                        self.tradeDVHs.expectNotification(u, "Allocated", "Released")
                self.dvhAllocSets = {}
                for i in range(0, self.allocationCount):
                    allocDVHs = Trade({
                        who : DVHs(
                             self.tradeDVHs[who].session,
                             IAmOnMultipleSides = self.tradeDVHs[who].IAmOnMultipleSides,
                             excludeFns = set(["SPB", "SFC"])),
                        self.DefCpty(who) : DVHs(
                             self.tradeDVHs[self.DefCpty(who)].session,
                             IAmOnMultipleSides = self.tradeDVHs[self.DefCpty(who)].IAmOnMultipleSides,
                             excludeFns = set(["SPB", "SFC"]))})
                    allocDVHs.startNewMajor(contractState="New-Allocation")
                    if allocDVHs[self.DefCpty(who)].session.groupSubType == "End User":
                        aSender = who
                        aReceiver = self.DefCpty(who)
                    else:
                        aSender = self.DefCpty(who)
                        aReceiver = who
                    allocDVHs.expectNotification(aSender, "New-Allocation", "Sent", privateVer = 1)
                    if self.tradeDVHs.IsGSAM(aReceiver):
                        allocDVHs.expectNotification(aSender, "New-Allocation", "Pending", newState = SWDS_PendingDirectDealWithMe)
                    else:
                        allocDVHs.expectNotification(aSender, None, "Done")
                        allocDVHs.expectNotification(aSender, None, "Released")
                    self.dvhSets.Add(allocDVHs[aSender])

                    if self.tradeDVHs.IsGSAM(aReceiver):
                        allocDVHs.expectNotification(aReceiver, "New-Allocation", "Pending", newState = SWDS_PendingDirectDealWithMe, dealId = allocDVHs[aSender].DealId())
                    else:
                        allocDVHs.expectNotification(aReceiver, "New-Allocation", "PickedUp", privateVer = 1)
                        allocDVHs.expectNotification(aReceiver, None, "Done")
                        allocDVHs.expectNotification(aReceiver, None, "Released")
                    self.dvhSets.Add(allocDVHs[aReceiver])

                    if self.tradeDVHs.IsGSAM(aReceiver):
                        self.dvhAllocSets.update({i:allocDVHs})
                        for u in [aSender, aReceiver]:
                            allocDVHs[u].ModifyExclude(add = ["P", "J", "T", "M"])

                        self.allocPickedUp = dict(((i, PerSide(self.ValuePerSide())) for i in xrange(0, self.allocationCount)))
                        self.allocEverPickedUp = dict(((i, PerSide(self.ValuePerSide())) for i in xrange(0, self.allocationCount))) # In this Major Version
                        self.allocAwaitingAcknowledgement = dict((i, PerUser()) for i in xrange(0, self.allocationCount))
                        self.allocAgreed = dict(((i, PerSide(self.ValuePerSide())) for i in xrange(0, self.allocationCount)))
                        for u in self.tradeDVHs.keys():
                            if u[0] in cpty:
                                for i in xrange(0, self.allocationCount):
                                    self.allocAwaitingAcknowledgement[0][u] = False

                        self.AllocInControl = dict((i, who[0]) for i in xrange(0, self.allocationCount))
                        self.allocLastToAffirm = dict((i, None) for i in xrange(0, self.allocationCount))

                #BUG38618 - delete the line below when fixed
                self.dvhSets.checkOldNotAllowed = False
            if self.physicalExercise:
                peDVHs = Trade()
                for u in self.tradeDVHs.keys():
                    if u[0] in cpty:
                        peDVHs[u] = DVHs(self.tradeDVHs[u].session, excludeFns = set(["SPB", "SFC"]))
                # Why is this the opposite way round to allocations?
                peDVHs.expectNotification(who, "New", "Sent", privateVer = 1)
                peDVHs.expectNotification(who, None, "Done")
                peDVHs.expectNotification(who, None, "Released")
                self.dvhSets.Add(peDVHs[who])
                peDVHs.expectNotification(self.DefCpty(who), "New", "PickedUp", privateVer = 1)
                peDVHs.expectNotification(self.DefCpty(who), None, "Done")
                peDVHs.expectNotification(self.DefCpty(who), None, "Released")
                self.dvhSets.Add(peDVHs[self.DefCpty(who)])
            elif self.allocationCount == 0 and self.isSwaption:
                for p in (who, cpty[who[0]]):
                    self.tradeDVHs.ModifyExcludeSide(p, add=["SPE"])

        self.tradeDVHs.setReleased(who[0], self.tradeDVHs[who].highestMajorVer)

    ### ENGINE FUNCTIONS
    def AcceptForClearing(self, who, param):
        newdvh = self.tradeDVHs[who].session.acceptForClearing(self.tradeDVHs[who].Latest(), \
            self.tradeDVHs[who].DealId(), self.tradeDVHs[who].highestMajorVer)
        self.tradeDVHs[who].Add(newdvh)

        self.tradeDVHs.expectNotification(self.DefUser("A"), "Clearing", "RegisteredForClearing")
        self.tradeDVHs.expectNotification(self.DefCpty("A"), "Clearing", "RegisteredForClearing")
        self.clearingHouseDVHAs.ModifyExclude(add = ["DC"], remove = ["AFC", "RFC"])
        self.clearingHouseDVHBs.ModifyExclude(add = ["DC"], remove = ["AFC", "RFC"])
        # If it was decleared, then its already "picked up"
        if not self.clearingHouseDeclearedAfterAmendmentSubmitted:
            self.clearingHouseDVHAs.ModifyExclude(add = ["SPB"])
            self.clearingHouseDVHBs.ModifyExclude(add = ["SPB"])
        self.tradeDVHs.ModifyExcludeSide("A", remove = ["SFC"])
        self.tradeDVHs.ModifyExcludeSide(cpty["A"], remove = ["SFC"])

        self.isCleared = True

    def AllocAcknowledge(self, who, param):
        assert len(param) == 1
        splitNum = int(param[0])
        tradeDVHs = self.dvhAllocSets[splitNum]
        dvh = tradeDVHs[who].session.dealAcknowledge(tradeDVHs[who].Latest())
        self.allocAwaitingAcknowledgement[splitNum][who] = False
        tradeDVHs[who].ModifyExclude(remove = ["K"])
        if who in self.defaultUsers[who[0]]:
            tradeDVHs.expectNotification(who, None, "CancelAcknowledged", dvh = dvh)
            # Pickup prior to Ack is optional (BUG?)
            if not self.allocPickedUp[splitNum][who[0]]:
                tradeDVHs[who].ModifyExclude(remove = ["P"])

    def Acknowledge(self, who, param):
        dvh = self.tradeDVHs[who].session.dealAcknowledge(self.tradeDVHs[who].Latest())
        self.tradeDVHs[who].Add(dvh)
        self.awaitingAcknowledgement[who] = False
        self.tradeDVHs[who].ModifyExclude(remove = ["K"])
        if not getattr(self, "drafting", False) and getattr(self, "Withdrawn", False):
            for u in self.defaultUsers[who[0]]:
                self.tradeDVHs.expectNotification(u, None, "CancelAcknowledged", dvh = dvh)
            # Pickup prior to Ack is optional (BUG?)
            if not self.pickedUp[who[0]]:
                self.tradeDVHs[who].ModifyExclude(remove = ["P"])

    def AllocAffirm(self, who, param):
        assert len(param) == 1
        splitNum = int(param[0])
        tradeDVHs = self.dvhAllocSets[splitNum]
        dvh = tradeDVHs[who].session.dealAffirm(tradeDVHs[who].Latest())

        tradeDVHs[who].ModifyExclude(remove = ["A"])
        self.allocAgreed[splitNum][who[0]] = True
        tradeDVHs[who].ModifyExclude(add = ["L"])
        self.AllocInControl[splitNum] = cpty[who[0]]
        self.allocLastToAffirm[splitNum] = who[0]

        if not self.allocAgreed[splitNum][cpty[who[0]]]:
            if self.allocPickedUp[splitNum][cpty[who[0]]]:
                tradeDVHs.expectNotification(self.DefCpty(who), "New-Allocation", "Pending", newState = SWDS_AwaitingMyAction)

            tradeDVHs.expectNotification(who, "New-Allocation", "Affirm")
            if self.allocEverPickedUp[splitNum][cpty[who[0]]]:
                tradeDVHs.expectNotification(self.DefCpty(who), "New-Allocation", "CptyAffirm")
        else:
            for u in [who, self.DefCpty(who)]:
                if tradeDVHs[u].session.groupSubType != "End User":
                    tradeDVHs.expectNotification(u, "New-Allocation", "Done", newState = SWDS_AffirmedDeal)
                tradeDVHs.expectNotification(u, "New-Allocation", "Done")
                tradeDVHs.expectNotification(u, "New-Allocation", "Released", newState = SWDS_Released)
                tradeDVHs.expectNotification(u, "New-Allocation", "Released")

        if self.allocAgreed[splitNum][cpty[who[0]]]:
            tradeDVHs[self.DefCpty(who)].ModifyExclude(remove = ["L", "T", "M", "W"])
            tradeDVHs[who].ModifyExclude(remove = ["L", "T", "M", "W"])

    def Affirm(self, who, param):
        dvh, deal_xml = self.DoAffirm(who, param)
        self.ExpectAffirm(who, param, dvh, deal_xml)

    def DoAffirm(self, who, param):
        ### AFFIRM (A, N) A allocations, N notional - default leave unchanged ###
        deal_xml = None
        if len(param) > 0:
            deal_xml = self.tradeDVHs[who].session.DealGetSWDML(SWML_RECOMMENDED, self.tradeDVHs[who].Latest())

        if len(param) > 0 and param[0].isdigit():
            self.allocationCount = int(param[0])
            logger.info("** Allocated %s ways" % self.allocationCount)
            deal_xml = MakeAllocationTradeXml(deal_xml, [ {} for i in range(self.allocationCount) ])

        if len(param) > 1 and param[1].isdigit():
            for stream_id in ['floatingLeg', 'fixedLeg']:
                deal_xml = SetValue(deal_xml, ".//fpml:swapStream[@id='%s']//fpml:notionalStepSchedule/fpml:initialValue" % stream_id, param[1])

        return self.tradeDVHs[who].session.dealAffirm(self.tradeDVHs[who].Latest(), deal_xml), deal_xml

    def ExpectAffirm(self, who, param, dvh, deal_xml = None):

        newDVH = dvh
        self.tradeDVHs[who].ModifyExclude(remove = ["A"])
        self.agreed[who[0]] = True

        if self.agreed[cpty[who[0]]] and deal_xml is None:
            if self.isCleared:
                # Waiting for the clearing house to declear before going to Done
                self.tradeDVHs.expectNotification(who, None, "Affirm", dvh = newDVH)
                # This came from a free text chat that was sent to old clients to workaround
                # the wrong text being used in the reply to the Affirm
                if not VersionAtLeast(self.tradeDVHs[who].session, 7, 4):
                    self.tradeDVHs.expectNotification(who, None, "Pending", newState = SWDS_AwaitingCptyAction)
                self.tradeDVHs.expectNotification(self.DefCpty(who), None, "Pending", newState = SWDS_AwaitingCptyAction)
                if self.agreed[cpty[who[0]]]:
                    self.tradeDVHs[self.DefCpty(who)].ModifyExclude(remove = ["L"])
                if hasattr(self, 'clearingHouseDVHAs'):
                    self.clearingHouseDVHAs.waitForNotification("Amended", "SentForClearingUpdate")
                    #self.clearingHouseDVHAs.ModifyExclude(add = ["DC"])
                    self.clearingHouseDVHBs.waitForNotification("Amended", "SentForClearingUpdate")
                    #self.clearingHouseDVHBs.ModifyExclude(add = ["DC"])
                self.InControl = "C"
                self.isClearedAndPostTradeEventInProgress = False
            else:
                self.ExpectDone(who)
        else:
            if not self.tradeDVHs.IsSingleSided(cpty[who[0]]):
                self.tradeDVHs[who].ModifyExclude(add = ["L"])
            self.InControl = cpty[who[0]]
            expectedContractState = None
            if getattr(self, 'drafting', False):
                # Affirming Draft
                self.tradeDVHs.expectNotification(who, None, "Sent", dvh = newDVH)
                expectedContractState = self.tradeDVHs[who].LatestContractState()
                if self.tradeDVHs.IsSingleSided(cpty[who[0]]):
                    self.tradeDVHs.expectNotification(who, expectedContractState, "Pending", newState = SWDS_AwaitingCptyAction, dealId = self.dealId)
                    self.tradeDVHs.expectNotification(who, expectedContractState, "Done", newState = SWDS_AffirmedDeal, dealId = self.dealId)
                    self.tradeDVHs.expectNotification(who, expectedContractState, "Done", dealId = self.dealId)
                    for u in self.tradeDVHs.keys():
                        if u[0] in cpty:
                            self.tradeDVHs[u].ModifyExclude(add = ["SFC"]) # You don't have to be picked up to send for clearing

                # Users pickup implied by their submission
                self.InControl = cpty[who[0]]
                self.lastToAffirm = who[0]
                self.pickedUp[who[0]] = True
                self.everPickedUp[who[0]] = True
                self.agreed[who[0]] = True
                if not getattr(self, 'drafting') and not getattr(self, 'draftTransferred', False):
                    self.tradeDVHs[who].ModifyExclude(add = ["M", "W"] if not self.tradeDVHs.IsSingleSided(cpty[who[0]]) else ["M"])
                if self.tradeDVHs.IsSingleSided(cpty[who[0]]):
                    self.tradeDVHs[who].ModifyExclude(add = ["R"])
                    self.dealDone = True
                if not self.tradeDVHs.IsSingleSided(cpty[who[0]]) and self.tradeDVHs[self.DefCpty(who)].session.type != "AI":
                    self.tradeDVHs[self.DefCpty(who)].ModifyExclude(add = ["P", "J", "M"])
            else:
                self.tradeDVHs.expectNotification(who, None, "Affirm", dvh = newDVH)
            if self.everPickedUp[cpty[who[0]]]:
                self.tradeDVHs.expectNotification(self.DefCpty(who), expectedContractState, "CptyAffirm")

            if self.pickedUp[cpty[who[0]]]:
                self.tradeDVHs.expectNotification(self.DefCpty(who), expectedContractState, "Pending", newState = SWDS_AwaitingMyAction)
                self.tradeDVHs[self.DefCpty(who)].ModifyExclude(add = ["A"])
                if self.agreed[cpty[who[0]]]:
                    self.tradeDVHs[self.DefCpty(who)].ModifyExclude(remove = ["L"])
            else:
                if self.tradeDVHs[self.DefCpty(who)].session.type != "AI":
                    self.tradeDVHs.expectNotification(self.DefCpty(who), expectedContractState, "Pending", newState = SWDS_PendingDirectDealWithMe)

            if deal_xml != None:
                self.agreed[cpty[who[0]]] = False
        self.lastToAffirm = who[0]
        if getattr(self, "drafting", False):
            assert self.drafting == who[0]
            self.tradeDVHs[who].ModifyExclude(add = ["M"], remove = ["DD", "DU"])
            if not self.tradeDVHs.IsSingleSided(cpty[who[0]]):
                self.tradeDVHs[who].ModifyExclude(add = ["W"])
            self.drafting = None

    def ClearingStatusUpdate(self, who, param):
        newdvh = self.tradeDVHs[who].session.clearingStatusUpdate(self.tradeDVHs[who].Latest(), \
            self.tradeDVHs[who].DealId(), self.tradeDVHs[who].highestMajorVer)
        self.tradeDVHs[who].Add(newdvh)

        expectedContractState = self.tradeDVHs.latestContractState()

        # May get dealer-api notifications if deal live
        if expectedContractState != "Clearing":
            for s in ("A","B"):
                if not self.tradeDVHs.isReleased(s):
                    if self.dealDone:
                        self.tradeDVHs.expectNotification(self.DefUser(s), expectedContractState, "Done", newState = SWDS_AffirmedDeal)
                    else:
                        self.tradeDVHs.expectNotification(self.DefUser(s), expectedContractState, "Pending", newState = SWDS_AwaitingCptyAction)

        # Always get dealsink notifications
        self.tradeDVHs.expectNotification(self.DefUser("A"), expectedContractState, "UpdatedForClearing")
        self.tradeDVHs.expectNotification(self.DefUser("B"), expectedContractState, "UpdatedForClearing")

    def Declear(self, who, param):
        # This is a little bit of a hack, as under some circumstances you
        # have to declear the previous major version (if the latest MV contract state is
        # not Clearing).  Really should have a way to test this better.
        if not (self.agreed["A"] and self.agreed["B"]) or self.dealDone:
            self.tradeDVHs[who].session.declear(self.tradeDVHs[who].Latest(), \
                self.tradeDVHs[who].DealId(), self.tradeDVHs.highestMajorVer())
            self.clearingHouseDeclearedAfterAmendmentSubmitted = False
        else:
            # Need to go back to last clearing contract state major version
            lastClearingContractVersion = self.tradeDVHs.highestMajorVer() - 1
            while lastClearingContractVersion > 0 and \
                    (lastClearingContractVersion not in self.tradeDVHs.contractStates or \
                    self.tradeDVHs.contractStates[lastClearingContractVersion] != "Clearing"):
                lastClearingContractVersion = lastClearingContractVersion - 1
            if self.tradeDVHs[who].HasDVH(lastClearingContractVersion):
                declearDVH = self.tradeDVHs[who].Latest(lastClearingContractVersion)
            else:
                # Clearing house is "spontaneously" clearing (e.g. from the web page) and
                # thus doesn't have a DVH from this major version
                declearDVH = self.tradeDVHs[who].session.latestDVHFromAppId(self.tradeDVHs[who].DealId())

            self.tradeDVHs[who].session.declear(declearDVH, \
                self.tradeDVHs[who].DealId(), lastClearingContractVersion)
            self.ExpectDone(who)

            # This implicitly picks up the amendment version for the clearing house
            self.clearingHouseDeclearedAfterAmendmentSubmitted = True
            self.clearingHouseDVHAs.ModifyExclude(add = ["SPB"])
            self.clearingHouseDVHBs.ModifyExclude(add = ["SPB"])

        #BUGXXXXX No notifications sent on declear

        self.clearingHouseDVHAs.ModifyExclude(remove = ["DC"])
        self.clearingHouseDVHBs.ModifyExclude(remove = ["DC"])

        #BUG33509 it is not possible to send a deal back for clearing without creating
        # a new major version (e.g. bi-amending it)
        self.isCleared = False

    def DraftUpdate(self, who, param):
        ### Update (R)
        ### R recipient (U - unaddress)
        assert self.drafting == who[0]
        if len(param):
            if param[0] == 'U':
                recip = None
                self.unaddressed = who[0]
            else:
                # readdress
                recip = self.tradeDVHs[param[0]].session
                for u in self.users.keys():
                    if u[0] == who[0]:
                        self.tradeDVHs[u].cpty = recip
                self.setCptys(('A', param[0][0] if len(param[0]) else param[0]))
                self.unaddressed = False
                self.dealXml = ModifyTradeXml(self.dealXml, partyA = self.tradeDVHs[who].session, partyB = recip)
        else:
            recip = self.tradeDVHs[self.DefCpty(who)].session
            self.unaddressed = False
        self.tradeDVHs[who].Add(self.tradeDVHs[who].session.amendDraft(self.tradeDVHs[who].Latest(), recip, self.dealXml))
        if getattr(self, 'drafting', False) and self.isLogoutLogin:
            self.dvhSets.checkConsistent = False

    def MatchDelete(self, who, param):
        dvh = self.tradeDVHs[who].session.matchDelete(self.tradeDVHs[who].Latest())
        self.tradeDVHs.expectNotification(who, None, "Withdrawn", privateVer = self.tradeDVHs[who].lastPrivateVer + 1, dvh = dvh)
        self.tradeDVHs[who].ModifyExclude(remove = ["MD"])
        self.matchDeleted[who[0]] = True

    def MatchUpdate(self, who, param):
        ### MatchUpdate (N) N allocations - default leave unchanged ###
        ## It's not "valid" to pass an empty xml to matchUpdate
        deal_xml = Parse(self.tradeDVHs[who].session.DealGetSWDML(SWML_RECOMMENDED, self.tradeDVHs[who].Latest()))
        fixedRateValueNode = self._getFixedRateNode(deal_xml)
        self.fixedRate[who[0]] = float(fixedRateValueNode.text) + 0.01
        fixedRateValueNode.text = str(self.fixedRate[who[0]])
        if len(param) > 0 and param[0].isdigit():
            self.allocationCount = int(param[0])
            logger.info("** Allocated %s ways" % self.allocationCount)
            deal_xml = MakeAllocationTradeXml(deal_xml, [ {} for i in range(self.allocationCount) ])
        newDVH = self.tradeDVHs[who].session.matchUpdate(self.tradeDVHs[who].Latest(), deal_xml)
        if self.tradeDVHs[who].session.type == "AI" and \
                not self.tradeDVHs[self.DefCpty(who)].Empty() and \
                not self.matchDeleted[cpty[who[0]]] and \
                self.fixedRate[who[0]] == self.fixedRate[cpty[who[0]]]:
            self.tradeDVHs[who].Add(newDVH)
            self.ExpectDone(who)
        else:
            # FIXME: looks broken to me
            if not self.backload:
                self.tradeDVHs.expectNotification(who, None, "Affirm", dvh = newDVH)

    def RefuseDeclear(self, who, param):
        # This is a little bit of a hack, as under some circumstances you
        # have to refuse declear the previous major version (if the latest MV contract state is
        # not Clearing).  Really should have a way to test this better.
        if self.tradeDVHs.latestContractState() == "Clearing":
            self.tradeDVHs[who].session.declearReject(self.tradeDVHs[who].Latest(), \
                self.tradeDVHs[who].DealId(), self.tradeDVHs[who].highestMajorVer)
        else:
            # Need to go back to last clearing contract state major version
            lastClearingContractVersion = self.tradeDVHs.highestMajorVer() - 1
            while lastClearingContractVersion > 0 and \
                    (lastClearingContractVersion not in self.tradeDVHs.contractStates or \
                    self.tradeDVHs.contractStates[lastClearingContractVersion] != "Clearing"):
                lastClearingContractVersion = lastClearingContractVersion - 1
            self.tradeDVHs[who].session.declearReject(self.tradeDVHs[who].Latest(lastClearingContractVersion), \
                self.tradeDVHs[who].DealId(), lastClearingContractVersion)

        self.tradeDVHs.expectNotification(self.DefUser("A"), None, "CptyAffirm")
        self.tradeDVHs.expectNotification(self.DefUser("A"), None, "Pending", newState = SWDS_AwaitingMyAction)
        self.tradeDVHs.expectNotification(self.DefUser("B"), None, "Pending", newState = SWDS_AwaitingCptyAction)
        self.InControl = "A"
        self.agreed["A"] = False
        self.tradeDVHs[self.DefUser("A")].ModifyExclude(add = ["A"])
        self.tradeDVHs[self.DefUser("B")].ModifyExclude(add = ["L"])

        #self.clearingHouseDVHAs.ModifyExclude(remove = ["DC"])
        #self.clearingHouseDVHBs.ModifyExclude(remove = ["DC"])

    def AllocReject(self, who, param):
        assert len(param) == 1
        splitNum = int(param[0])
        tradeDVHs = self.dvhAllocSets[splitNum]
        dvh = tradeDVHs[who].session.dealReject(tradeDVHs[who].Latest())
        self.Withdrawn = True

        for u in self.defaultUsers[who[0]]:
            if u != who:
                if tradeDVHs[u].session.logged_in :
                        tradeDVHs.expectNotification(u, None, "Pending", newState = SWDS_Terminated, dvh=dvh)
                tradeDVHs[u].ModifyExclude(remove = ["P"])
                if not self.allocEverPickedUp[splitNum][who[0]]:
                    tradeDVHs[u].ModifyExclude(remove = ["J", "M"])

        tradeDVHs[who].Add(dvh)
        tradeDVHs[who].ModifyExclude(remove = ["P", "J", "M", "T"])

        expectedDealState = SWDS_Terminated if not self.allocPickedUp[splitNum][cpty[who[0]]] else SWDS_AwaitingAcknowledgement
        tradeDVHs.expectNotification(self.DefCpty(who), "New-Allocation", "Withdrawn", newState = expectedDealState)
        if self.allocPickedUp[splitNum][cpty[who[0]]]:
            tradeDVHs.expectNotification(self.DefCpty(who), "New-Allocation", "Cancelled")

        if not self.allocPickedUp[splitNum][cpty[who[0]]]:
            tradeDVHs[self.DefCpty(who)].ModifyExclude(remove = ["P", "J", "M", "T"])
        else:
            tradeDVHs[self.DefCpty(who)].ModifyExclude(add = ["K"], remove = ["A", "M", "T", "W"])

    def Reject(self, who, param):
        # Can only reject before pickup
        self.tradeDVHs[who].Add(self.tradeDVHs[who].session.dealReject(self.tradeDVHs[who].Latest()))
        self.TerminalState(who)
        self.Withdrawn = True
        expectedPrivateVer = None
        for u in self.defaultUsers[cpty[who[0]]]:
            if expectedPrivateVer == None:
                expectedPrivateVer = self.tradeDVHs[u].lastPrivateVer + 1
            else:
                assert expectedPrivateVer == self.tradeDVHs[u].lastPrivateVer + 1
            if self.pickedUp[u[0]]:
                self.tradeDVHs.expectNotification(u, None, "Withdrawn", newState = SWDS_AwaitingAcknowledgement, privateVer = expectedPrivateVer)
            else:
                self.tradeDVHs.expectNotification(u, None, "Withdrawn", newState = SWDS_Terminated, privateVer = expectedPrivateVer)
                self.tradeDVHs[u].ModifyExclude(remove = ["P"])
            self.awaitingAcknowledgement[u] = True
        self.tradeDVHs.expectNotification(self.defaultUsers[cpty[who[0]]][0], None, "Cancelled", privateVer = expectedPrivateVer)
        if hasattr(self, 'clearingHouseDVHAs'):
            # "Feature", you can't uniamend trades that have a non-picked up later version
            self.clearingHouseDVHAs.ModifyExclude(add = ["SPB"])
            self.clearingHouseDVHBs.ModifyExclude(add = ["SPB"])

        self.tradeDVHs.ModifyExcludeSide(who[0], add = ["SPT"])
        self.tradeDVHs.ModifyExcludeSide(cpty[who[0]], add = ["SPT"])

    def RejectDK(self, who, param):
        self.tradeDVHs[who].Add(self.tradeDVHs[who].session.dealRejectDK(self.tradeDVHs[who].Latest()))
        self.tradeDVHs[who].ModifyExclude(remove = ["JD"])
        if self.pickedUp[who[0]]:
            self.tradeDVHs[who].ModifyExclude(remove = ["A"])
        else:
            self.tradeDVHs[who].ModifyExclude(remove = ["P"])
        expectedPrivateVer = self.tradeDVHs[self.DefCpty(who)].lastPrivateVer + 1
        self.tradeDVHs[self.DefCpty(who)].ModifyExclude(add = ["K"])
        self.tradeDVHs.expectNotification(self.DefCpty(who), None, "Withdrawn", newState = SWDS_AwaitingAcknowledgement, privateVer = expectedPrivateVer)
        self.tradeDVHs.expectNotification(self.DefCpty(who), None, "Cancelled", privateVer = expectedPrivateVer)
        self.Withdrawn = True

    def RejectForClearing(self, who, param):
        newdvh = self.tradeDVHs[who].session.rejectForClearing(self.tradeDVHs[who].Latest(), \
            self.tradeDVHs[who].DealId(), self.tradeDVHs[who].highestMajorVer)
        self.tradeDVHs[who].Add(newdvh)

        for u in itertools.chain(*[self.defaultUsers[s] for s in cpty]):
            self.tradeDVHs.ModifyExcludeSide(u, remove = ["SFC"])
            self.tradeDVHs.expectNotification(u, "Clearing", "RejectedForClearing")

        for chs in [self.clearingHouseDVHAs, self.clearingHouseDVHBs]:
            chs.ModifyExclude(remove = ["AFC", "RFC"])
            chs.clearingRejected[chs.highestMajorVer] = True

        self.clearingHouseRejectedClearing = True

    def Release(self, who, param):
        dvh = self.DoRelease(who, param)
        self.ExpectRelease(who, param, dvh = dvh)

    def DoRelease(self, who, param):

        ### Release (Private data field, Value)
        ### defaults: not change any private data
        dvh = self.tradeDVHs[who].Latest()
        if len(param) == 2:
            change = { self.uniFieldMap[param[0]] : param[1] }
            pd, newdvh_cb = self.tradeDVHs[who].session.setCorrectPrivateData(change)
        else:
            pd, newdvh_cb = '<PrivateData/>', lambda newdvh: newdvh
        dvh = newdvh_cb(self.tradeDVHs[who].session.dealRelease(self.tradeDVHs[who].Latest(), privateData = pd))

        return dvh

    def DealDispute(self, who, param):
        self.SendChatMessage(who, param, dispute = True)

    def SendChatMessage(self, who, param, dispute = False):
        ### MESSAGE ###
        # Sending a text message should not change the private version

        chattyAIHack = False
        # find trade in unmatched folder...
        if self.tradeDVHs[who].session.type == "AI" and not self.everPickedUp[who[0]]:
            dealId = self.tradeDVHs[self.DefCpty(who)].session.participant.dvh2DealId[self.tradeDVHs[self.DefCpty(who)].Latest()]
            latestDVH = self.tradeDVHs[who].session.DealGetVersionHandle(dealId, -1, -1, -1)
            self.tradeDVHs[who].highestMajorVer = 1
            self.tradeDVHs[who].session.participant.dvh2DealId[latestDVH] = dealId
            self.dvhSets.checkConsistent = False
            chattyAIHack = True
        else:
            latestDVH = self.tradeDVHs[who].Latest()

        mDVH = self.tradeDVHs[who].session.sendChatMessage(latestDVH) if not dispute else self.tradeDVHs[who].session.dealDispute(latestDVH)
        if not chattyAIHack:
            self.tradeDVHs[who].Add(mDVH, privateVer = self.tradeDVHs[who].lastPrivateVer)

        if self.everPickedUp[who[0]]:
            self.tradeDVHs.expectNotification(who, None, "Chat")
        if self.everPickedUp[cpty[who[0]]] and not self.tradeDVHs.isReleased(cpty[who[0]]):
            self.tradeDVHs.expectNotification(self.DefCpty(who), None, "CptyChat")

        if self.tradeDVHs[self.DefCpty(who)].session.type == "AI":
            # No notifications - different trade
            # PI Chats - AI never finds out about it :-(
            pass
        elif self.Withdrawn:
            self.tradeDVHs.expectNotification(self.DefCpty(who), None, "Withdrawn")
        elif self.tradeDVHs.isReleased(cpty[who[0]]):
            # No notification - see bug 22253
            pass
        elif self.dealDone:
            if self.pickedUp[cpty[who[0]]]:
                self.tradeDVHs.expectNotification(self.DefCpty(who), None, "Done", newState = SWDS_AffirmedDeal)
            else:
                self.tradeDVHs.expectNotification(self.DefCpty(who), None, "Done", newState = SWDS_IncomingTransfer)
        else:
            if self.InControl == cpty[who[0]]:
                if not self.pickedUp[who[0]] and self.lastToAffirm == cpty[who[0]]:
                    self.tradeDVHs.expectNotification(self.DefCpty(who), None, "Pending", newState = SWDS_PendingDirectDealWithCptyPulled)
                elif self.pickedUp[cpty[who[0]]]:
                    self.tradeDVHs.expectNotification(self.DefCpty(who), None, "Pending", newState = SWDS_AwaitingMyAction)
                elif self.everPickedUp[cpty[who[0]]]:
                    self.tradeDVHs.expectNotification(self.DefCpty(who), None, "Pending", newState = SWDS_IncomingTransfer)
                else:
                    self.tradeDVHs.expectNotification(self.DefCpty(who), None, "Pending", newState = SWDS_PendingDirectDealWithMe)
            else:
                if self.pickedUp[who[0]]:
                    self.tradeDVHs.expectNotification(self.DefCpty(who), None, "Pending", newState = SWDS_AwaitingCptyAction)
                else:
                    self.tradeDVHs.expectNotification(self.DefCpty(who), None, "Pending", newState = SWDS_PendingDirectDealWithCpty)

    def SendForClearing(self, who, param):
        self.tradeDVHs.expectNotification(who, None, "Released", \
            dvh = self.tradeDVHs[who].session.updatePrivateData(self.tradeDVHs[who].Latest(), { "swSendForClearing" : "true" }))

        if self.sentForClearing[cpty[who[0]]]:
            self.tradeDVHs.startNewMajor(contractState="Clearing")
            self.clearingHouseDVHAs.ModifyExclude(add = ["AFC", "RFC"])
            self.clearingHouseDVHBs.ModifyExclude(add = ["AFC", "RFC"])
            self.tradeDVHs.expectNotification(self.DefUser(who[0]), "Clearing", "SentForClearing")
            self.tradeDVHs.expectNotification(self.DefCpty(who[0]), "Clearing", "SentForClearing")
            if hasattr(self, 'clearingHouseDVHAs') and self.clearingHouseDVHAs.session.logged_in:
                self.clearingHouseDVHAs.waitForNotification("Clearing", "SentForClearing")
                self.clearingHouseDVHBs.waitForNotification("Clearing", "SentForClearing")
            self.isClearedAndPostTradeEventInProgress = False
        self.sentForClearing[who[0]] = True

    def SubmitDraftDeal(self, who, param):
        ### Submit (N, T, U)
        ### N allocations - default none ###
        ### T type - default I (IRS), or S (Swaption)
        ### U save unaddressed
        self.drafting = who[0]
        assert self.tradeDVHs[who].Empty()
        if self.tradeDVHs[self.DefCpty(who)].Empty():
            # Not Matching
            self.StartNewMajorVersion()
        trade = 'sample_trades/valid/swdml/3.0/SingleCurrencyInterestRateSwap/Notifications_IRS_3_0.xml.swdml.xml'
        if len(param) > 1 and param[1] == "S":
            trade = "sample_trades/valid/swdml/3.0/Swaption/SWAPTION_USD_BUY_PAYERS.xml.swdml.xml"
        swdml = ModifyTradeXml( \
            LoadTradeXml(trade), \
            partyA = self.tradeDVHs[who].session, partyB = self.tradeDVHs[self.DefCpty(who)].session)
        swdml = Parse(swdml)
        for n in EvalXPath(swdml, '//fpml:notionalStepSchedule'):
            SetValue(n, 'initialValue', self.notional)
        if len(param) > 0 and param[0].isdigit():
            self.allocationCount = int(param[0])
            logger.info("** Allocated %s ways" % self.allocationCount)
            swdml = MakeAllocationTradeXml(swdml, [ {} for i in range(self.allocationCount) ])
# Other one-off tests
#                    MakeAllocationTradeXml(swdml, [{"payerLE": self.tradeDVHs[who].session.legalEntities[1].bic}, {}, {} ])
#                    MakeAllocationTradeXml(swdml, [{"payerLE": "FooBIC"}, {"payerLE": "BarBIC"}, {} ])
#                    MakeAllocationTradeXml(swdml, [{"payerLE": self.tradeDVHs[who].session.legalEntities[1].bic}, {"payerLE" : "BarBIC"}, {} ])
        if self.tradeDVHs[who].session.type == "AI":
            expectedContractState = "New-Match"
            expectedDealState = SWDS_PendingMatchWithCpty
        else:
            expectedContractState = "New"
            expectedDealState = SWDS_UnsentDeal

        if who == "B" and (self.tradeDVHs[who].session.type == "AI" or self.tradeDVHs[self.DefCpty(who)].session.type == "AI"):
            # Swap payer and receiver
            swdml = ReverseDeal(swdml)

        self.fixedRate[who[0]] = float(GetValue(swdml, "//fpml:fixedRateSchedule/fpml:initialValue"))

        if len(param) > 2 and param[2] == "U":
            toParticipant = None
            toUsers = None
        else:
            toParticipant = self.tradeDVHs[self.DefCpty(who)].session.participantId
            toUsers = self.tradeDVHs[self.DefCpty(who)].session.userName

        self.unaddressed = who[0] if toUsers is None else False

        if self.tradeDVHs.IsSingleSided(cpty[who[0]]):
            manualConf = 'true' if not getattr(self, 'unaddressed', False) else 'false'
            swdml = SetValue(swdml, 'swManualConfirmationRequired', manualConf)

        self.dealXml = swdml
        dvh = self.tradeDVHs[who].session.sendDirectDealTo(toParticipant, toUsers, swdml, draft = True)
        self.tradeDVHs[who].Add(dvh, majorVer = 1, newStateStr = "Pending", contractState = expectedContractState)
        logger.info("saved draft trade dvh:" + self.tradeDVHs[who].Latest())
        self.dealId = self.tradeDVHs[who].session.participant.dvh2DealId[self.tradeDVHs[who].Latest()]
        assert self.tradeDVHs[who].session.DealGetDealState(self.tradeDVHs[who].Latest()) == expectedDealState

        if self.ABInSameParticipant:
            dealId, maj, prov, side = self.tradeDVHs[who].session.DealGetIDVersionsAndSide(dvh)
            self.tradeDVHs[who].mySide = side

        if self.tradeDVHs[who].session.type == "AI":
            self.tradeDVHs[who].ModifyExclude(add = ["MD"])
        else:
            self.tradeDVHs[who].ModifyExclude(add = ["A", "DD", "DU"])
        # Users pickup implied by their submission
        self.InControl = who[0]
        self.lastToAffirm = None
        self.pickedUp[who[0]] = True
        self.everPickedUp[who[0]] = True
        self.agreed[who[0]] = False
        self.drafting = who[0]

    def SubmitNewDeal(self, who, param):
        ### Submit (N, T, U)
        ### N allocations - default none ###
        ### T type - default I (IRS), or S (Swaption)
        ### Users - Plus seperated, e.g. B1+B2
        assert self.tradeDVHs[who].Empty()
        if self.tradeDVHs.Empty(cpty[who[0]]):
            # Not Matching
            self.StartNewMajorVersion()
        trade = 'sample_trades/valid/swdml/3.0/SingleCurrencyInterestRateSwap/Notifications_IRS_3_0.xml.swdml.xml'
        self.isSwaption = (len(param) > 1 and param[1] == "S")
        for p in self.tradeDVHs.keys():
            self.tradeDVHs[p].isSwaption = self.isSwaption
        if self.isSwaption:
            trade = "sample_trades/valid/swdml/3.0/Swaption/SWAPTION_USD_BUY_PAYERS.xml.swdml.xml"
        if len(param) > 1 and param[1] == "D":
            self.otcSummary = True
            trade = "sample_trades/valid/swdml/4.9/Offline_Trade_Credit_Summary/NC_MW_004_Summary_OR_CDS-Single-Name.xml.swdml.xml"
        if self.cdsIndex or (len(param) > 1 and param[1] == "C"):
            self.cdsIndex = True
            trade = "sample_trades/valid/swdml/4.9/CDS_Index/CDSIndexTranche_iTraxx_Asia_ex-Japan_Series_Number_2_Version_1.xml.swdml.xml"

        if len(param) > 2:
            addressees = param[2].split("+")
            for u in addressees:
                if u not in self.defaultUsers[cpty[who[0]]]:
                    self.defaultUsers[cpty[who[0]]].append(u)
        elif self.tradeDVHs.Empty(cpty[who[0]]):
            self.defaultUsers[cpty[who[0]]] = [ cpty[who[0]] + "1", ]

        defCpty = self.defaultUsers[cpty[who[0]]][0]

        swdml = ModifyTradeXml( \
            LoadTradeXml(trade), \
            partyA = self.tradeDVHs[who].session, partyB = self.tradeDVHs[defCpty].session,
            partyC = None if not self.otcSummary or self.tradeDVHs[who].session.type == "AI" else self.tradeDVHs["R"].session, otcSummary = self.otcSummary)
        # Set notional to a random value to avoid unexpected matches:
        swdml = Parse(swdml)
        for n in EvalXPath(swdml, '//fpml:notionalStepSchedule'):
            SetValue(n, 'initialValue', self.notional)
        for n in EvalXPath(swdml, '//fpml:protectionTerms'):
            SetValue(n, 'amount', self.notional)

        if self.tradeDVHs.IsSingleSided(cpty[who[0]]):
            swdml = SetValue(swdml, 'swManualConfirmationRequired', 'true')

        if len(param) > 0 and param[0].isdigit():
            self.waitForAllocationAffirm = False if self.allocationCount else True
            self.allocationCount = int(param[0])
            logger.info("** Allocated %s ways" % self.allocationCount)
            swdml = MakeAllocationTradeXml(swdml,
                [ {} if not self.tradeDVHs.IsGSAM(defCpty) else
                        {"receiverLE": self.tradeDVHs[defCpty].session.legalEntities[1].bic} for i in range(self.allocationCount) ])

        if who[0] == "B" and (self.tradeDVHs[who].session.type == "AI" or self.tradeDVHs[self.DefCpty(who)].session.type == "AI"):
            # Swap payer and receiver
            swdml = ReverseDeal(swdml)

        if not self.otcSummary:
            self.fixedRate[who[0]] = float(self._getFixedRateNode(swdml).text)

        dvh = self.tradeDVHs[who].session.sendDirectDealTo(
                        self.tradeDVHs[self.defaultUsers[cpty[who[0]]][0]].session.participantId,
                        [ self.tradeDVHs[u].session.userName for u in self.defaultUsers[cpty[who[0]]] ],
                        swdml,
                        privateData = PrivateData(self.tradeDVHs[who].session, swPrivateTradeId=GenerateNewBrokeredDealId()),
                        backload=self.backload)

        if self.ABInSameParticipant:
            dealId, maj, prov, side = self.tradeDVHs[who].session.DealGetIDVersionsAndSide(dvh)
            self.tradeDVHs[who].mySide = side

        if self.tradeDVHs[who].session.type == "AI":
            expectedContractState = "New-Match"
            expectedDealState = SWDS_PendingMatchWithCpty
        elif self.tradeDVHs.IsSingleSided(cpty[who[0]]):
            expectedContractState = "New"
            expectedDealState = SWDS_AffirmedDeal
        else:
            expectedContractState = "New"
            expectedDealState = SWDS_PendingDirectDealWithCpty

        self.tradeDVHs[who].session.setCorrectPrivateData({})[1](dvh)
        self.tradeDVHs.expectNotification(who, expectedContractState, "Sent", privateVer = 1, dvh = dvh)
        self.dealId = self.tradeDVHs[who].session.participant.dvh2DealId[self.tradeDVHs[who].Latest()]
        anyCptyNotAI = any(self.tradeDVHs[u].session.type != "AI" for u in self.defaultUsers[cpty[who[0]]])
        anyCptyAI = any(self.tradeDVHs[u].session.type == "AI" for u in self.defaultUsers[cpty[who[0]]])
        cptyIsSingleSided = self.tradeDVHs.IsSingleSided(cpty[who[0]])
        if self.tradeDVHs[who].session.type != "AI" and anyCptyNotAI and not cptyIsSingleSided and self.tradeDVHs[self.defaultUsers[cpty[who[0]]][0]].Empty():
            dealState = self.tradeDVHs[who].session.DealGetDealState(self.tradeDVHs[who].Latest())
            assert dealState == expectedDealState, "%s (%s,%s) != %s" % (dealState, self.dealId, self.tradeDVHs[who].Latest(), DealState(expectedDealState))

        if anyCptyNotAI and self.tradeDVHs[who].session.type != "AI":
            # Private matching is not as transparent as it could be - the "payer enters" protocol
            # is ignored and both parties must enter the deal, i.e. as an PI user, you must know
            # if the counterparty is AI or not.
            cpty_dvh = None
            for u in self.defaultUsers[cpty[who[0]]]:
                if self.tradeDVHs[u].session.logged_in and not self.tradeDVHs.IsGSAM(defCpty):
                    cptyuser_dvh = self.tradeDVHs.expectNotification(u, "New", "Pending", newState = SWDS_PendingDirectDealWithMe, \
                        dealId = self.dealId, privateVer = 0)['dvh']
                    assert cpty_dvh == cptyuser_dvh or cpty_dvh == None, "Not all users received the same DVH"
                    cpty_dvh = cptyuser_dvh
                self.tradeDVHs[u].ModifyExclude(add = ["P", "J", "M"])
            if cpty_dvh != None:
                for u in self.defaultUsers[cpty[who[0]]]:
                    self.tradeDVHs[u].session.setCorrectPrivateData({})[1](cpty_dvh)
        if self.tradeDVHs[who].session.type == "AI":
            for u in self.users.keys():
                if u[0] == who[0]:
                    self.tradeDVHs[u].ModifyExclude(add = ["MD"])
            if self.tradeDVHs[defCpty].session.type != "AI":
                for u in self.users.keys():
                    if u[0] == who[0]:
                        self.tradeDVHs[u].ModifyExclude(add = ["M"])
        else:
            self.tradeDVHs[who].ModifyExclude(add = ["L", "W", "M"])
        # Users pickup implied by their submission
        if self.tradeDVHs[who].session.type != "AI":
            self.InControl = cpty[who[0]]
            self.lastToAffirm = who[0]
        self.pickedUp[who[0]] = True
        self.everPickedUp[who[0]] = True
        self.agreed[who[0]] = True

        if cptyIsSingleSided:
            self.pickedUp[cpty[who[0]]] = True
            self.everPickedUp[cpty[who[0]]] = True
            self.agreed[who[0]] = True
            self.dealDone = True
            if self.tradeDVHs.IsGSAM(defCpty):
                self.tradeDVHs[defCpty].ModifyExclude(add = ["W"])

        if ((self.tradeDVHs[who].session.type == "AI" or anyCptyAI) and \
                not self.tradeDVHs[defCpty].Empty() and \
                not self.matchDeleted[cpty[who[0]]] and \
                (self.otcSummary or self.fixedRate[who[0]] == self.fixedRate[cpty[who[0]]])) or \
                cptyIsSingleSided:
            # For private matching, the AI is always the looser, for pure matching, who submitted second is the looser
            if self.tradeDVHs[who].session.type != "AI":
                looser = defCpty
            else:
                looser = who

            if cptyIsSingleSided:
                self.tradeDVHs.expectNotification(who, None, "Pending", newState = SWDS_AwaitingCptyAction)
                self.tradeDVHs.setReleased(cpty[who[0]], 1)

            self.ExpectDone(looser)

    def SubmitAmendment(self, who, param):
        ### Submit (dvh, N) N allocations - default unchanged ###
        ### Adds 20% to the Notional ##
        if len(param) == 0 or (len(param) > 0 and not param[0]):
            dvh = self.tradeDVHs[who].Latest()
            majorVer = self.tradeDVHs[who].highestMajorVer
            if self.tradeDVHs.latestContractState() == "Clearing":
                majorVer = majorVer - 1
            for u in self.tradeDVHs.keys():
                if self.tradeDVHs.isReleased(u[0], majorVer):
                    self.tradeDVHs[u].ModifyExclude(remove = ["SPB"])
                    if self.allocationCount == 0 and self.isSwaption:
                        self.tradeDVHs.ModifyExcludeSide(u, remove = ["SPE"])
            if 'C1' in self.tradeDVHs:
                lastNonWidthdrawnContractVersion = self.tradeDVHs[who].highestMajorVer
                # Umm - doesn't cope with two consecutive withdrawn versions
                if self.Withdrawn:
                    lastNonWidthdrawnContractVersion = lastNonWidthdrawnContractVersion - 1
                if self.tradeDVHs.contractStates[lastNonWidthdrawnContractVersion] == "Clearing" and \
                    not self.clearingHouseRejectedClearing:
                    self.clearingHouseDVHAs.ModifyExclude(remove = ["SPB"])
                    self.clearingHouseDVHBs.ModifyExclude(remove = ["SPB"])
                    self.isClearedAndPostTradeEventInProgress = True

            if self.tradeDVHs.latestContractState() != "Clearing":
                for u in self.tradeDVHs.keys():
                    if self.tradeDVHs.isReleased(u[0], self.tradeDVHs[who].highestMajorVer):
                        self.tradeDVHs[u].ModifyExclude(remove = ["SFC"])
        self.StartNewMajorVersion(contractState="Amended")
        if len(param) > 0 and param[0]:
            assert self.tradeDVHs[who].Empty() and self.tradeDVHs[self.DefCpty(who)].Empty()
            self.tradeDVHs.ModifyExcludeSide(who[0], add = ["SPT"])
            self.tradeDVHs.ModifyExcludeSide(cpty[who[0]], add = ["SPT"])
            if len(param[0]) < 64:
                dvh = self.tradeDVHs[who].session.latestDVHFromAppId(int(param[0]))
            else:
                dvh = param[0]

            dealId, maj, prov, side = self.tradeDVHs[who].session.DealGetIDVersionsAndSide(dvh)
            self.tradeDVHs[who].highestMajorVer = maj
            while not maj+1 in self.tradeDVHs.released:
                self.tradeDVHs.startNewMajor(contractState="Amended")
            self.tradeDVHs[self.DefCpty(who)].highestMajorVer = maj
            infoXml = self.tradeDVHs[who].session.DealGetXML(dvh, swig_pyapi.SW_DEAL_STATE_INFO_1_0, swig_pyapi.SWX_DealStateInfo)

            if GetValue(infoXml, "/DealStateInfo/Deal[1]/swContractState") == "Clearing":
                self.isCleared = True #IAN - check for not decleared
                self.isClearedAndPostTradeEventInProgress = True
            else:
                self.isCleared = False

        swapAB = len(param) > 3 and param[3]
        #originator = GetNodeAttribute("swOriginatorPartyReference", "href") #="#partyA"
        partyA, partyB = (self.tradeDVHs["A1"].session, self.tradeDVHs[self.DefCpty("A1")].session) \
                             if not swapAB else (self.tradeDVHs[self.DefCpty("A1")].session, self.tradeDVHs["A1"].session)
        swdml = ModifyTradeXml( \
            self.tradeDVHs[who].session.DealGetSWDML(SWML_RECOMMENDED, dvh), partyA = partyA, partyB = partyB)
        # Would be nice if this wasn't hard coded as A as the originator
        #    partyA = self.tradeDVHs[who].session, partyB = self.tradeDVHs[self.DefCpty(who)].session)
        swdml = RemoveNovationDeal(swdml)
        if len(param) > 1 and param[1].isdigit():
            self.allocationCount = int(param[1])
            logger.info("** Allocated %s ways" % self.allocationCount)
            swdml = MakeAllocationTradeXml(swdml, [ {} for i in range(self.allocationCount) ])
        if len(param) > 2 and param[2] == 'D':
            self.drafting = who[0]

        if self.drafting and len(param) > 4 and param[4] == "U":
            toUsers = None
        else:
            toUsers = self.tradeDVHs[self.DefCpty(who)].session

        self.unaddressed = who[0] if toUsers is None else False
        self.dealXml = swdml

        dvh = self.tradeDVHs[who].session.sendAmendmentTo(dvh, toUsers, self.dealXml, draft = self.drafting is not None)

        if self.ABInSameParticipant:
            dealId, maj, prov, side = self.tradeDVHs[who].session.DealGetIDVersionsAndSide(dvh)
            self.tradeDVHs[who].mySide = side

        if not self.drafting:
            self.tradeDVHs.expectNotification(who, "Amended", "Sent", privateVer = 1, dvh = dvh)
        else:
            self.tradeDVHs[who].Add(dvh, majorVer = 2)
            self.tradeDVHs[who].contractStates[2] = "Amended"

        logger.info("sent trade dvh:" + self.tradeDVHs[who].Latest())
        self.dealId = self.tradeDVHs[who].session.participant.dvh2DealId[self.tradeDVHs[who].Latest()]
        expectedDealState = self.tradeDVHs[who].session.DealGetDealState(self.tradeDVHs[who].Latest())
        if not self.drafting:
            assert expectedDealState == SWDS_PendingDirectDealWithCpty if not self.tradeDVHs.IsSingleSided(cpty[who[0]]) else SWDS_AffirmedDeal, "%s" % expectedDealState
        else:
            assert expectedDealState == SWDS_UnsentDeal, "%s != SWDS_UnsentDeal" % expectedDealState

        if not self.drafting:
            self.tradeDVHs.expectNotification(self.DefCpty(who), "Amended", "Pending", newState = SWDS_PendingDirectDealWithMe, \
                dealId = self.dealId, privateVer = 0)

            if self.tradeDVHs.IsSingleSided(cpty[who[0]]):
                self.tradeDVHs.expectNotification(who, "Amended", "Pending", newState = SWDS_AwaitingCptyAction, dealId = self.dealId)
                self.tradeDVHs.expectNotification(who, "Amended", "Done", newState = SWDS_AffirmedDeal, dealId = self.dealId)
                self.tradeDVHs.expectNotification(who, "Amended", "Done", dealId = self.dealId)

            if not self.tradeDVHs.IsSingleSided(cpty[who[0]]):
                self.tradeDVHs[self.DefCpty(who)].ModifyExclude(add = ["P", "J", "M"])
                self.tradeDVHs[who].ModifyExclude(add = ["L", "W", "M"])
                self.tradeDVHs.ModifyExcludeSide(cpty[who[0]], remove = ["SPT"])
            else:
                self.tradeDVHs[who].ModifyExclude(add = ["R", "M"])
            self.tradeDVHs.ModifyExcludeSide(who[0], remove = ["SPT"])
            # Users pickup implied by their submission
            self.InControl = cpty[who[0]]
            self.lastToAffirm = who[0]
            self.pickedUp[who[0]] = True
            self.everPickedUp[who[0]] = True
            self.agreed[who[0]] = True

            if self.tradeDVHs.IsSingleSided(cpty[who[0]]):
                self.pickedUp[cpty[who[0]]] = True
                self.everPickedUp[cpty[who[0]]] = True
                self.agreed[who[0]] = True
                self.dealDone = True
        else:
            self.dvhSets.checkNotAllowedFns = False
            self.dvhSets.checkConsistent = False
            self.tradeDVHs[who].ModifyExclude(add = ["A", "DD", "DU"])
            self.tradeDVHs.ModifyExcludeSide(who[0], remove = ["SPT"])
            if not self.tradeDVHs.IsSingleSided(cpty[who[0]]):
                self.tradeDVHs.ModifyExcludeSide(cpty[who[0]], remove = ["SPT"])

    def SubmitPostTradeEvent(self, who, param):
        if len(param) == 0 or (len(param) > 0 and not param[0]):
            dvh = self.tradeDVHs[who].Latest()
        if len(param) > 1 and param[1]:
            assert param[1] in ['A', 'C']
            expectedContractState = "Cancelled" if param[1] == 'C' else "Amended"
            if param[1] == 'A':
                partyA, partyB = (self.tradeDVHs[who].session, self.tradeDVHs[self.DefCpty(who)].session)
                xml = ModifyTradeXml(self.tradeDVHs[who].session.DealGetSWDML(SWML_RECOMMENDED, dvh), partyA = partyA, partyB = partyB)
                if who[0] == "B" and (self.tradeDVHs[who].session.type == "AI" or self.tradeDVHs[self.DefCpty(who)].session.type == "AI"):
                    # Swap payer and receiver
                    xml = ReverseDeal(xml)
            else:
                xml = cancellation()

        if self.tradeDVHs[who].session.type == "PI":
            self.StartNewMajorVersion(contractState=expectedContractState)

        dvh = self.tradeDVHs[who].session.submitPostTradeEvent(dvh, xml, self.tradeDVHs[self.DefCpty(who)].session)

        if self.tradeDVHs[who].session.type == "PI":
            self.tradeDVHs.expectNotification(who, expectedContractState, "Sent", privateVer = 1, dvh = dvh)
        else:
            # TODO Remove hard coded assumption it is user 1
            self.tradeNewDVHs = Trade({who : DVHs(self.users[who]), cpty[who[0]] + "1" : DVHs(self.users[cpty[who[0]] + "1"])})
            self.tradeNewDVHs.startNewMajor(contractState=expectedContractState)
            self.dvhSets.Add(self.tradeNewDVHs[who])
            self.dvhSets.Add(self.tradeNewDVHs[self.DefCpty(who)])
            self.tradeNewDVHs.expectNotification(who, expectedContractState+"-Match", "Sent", dvh = dvh)
            self.tradeNewDVHs[who].ModifyExclude(add = ["MD", "M"])

        logger.info("sent trade dvh:" + self.tradeDVHs[who].Latest())
        self.dealId = self.tradeDVHs[who].session.participant.dvh2DealId[self.tradeDVHs[who].Latest()]

        if self.tradeDVHs[who].session.type == "PI":
            self.tradeDVHs[who].ModifyExclude(add = ["W", "M"])
            self.tradeDVHs.ModifyExcludeSide(who[0], remove = ["SPB", "SPT"])

        if self.tradeDVHs[who].session.type == "PI" and self.tradeDVHs[self.DefCpty(who)].session.type == "PI":
            self.tradeDVHs.expectNotification(self.DefCpty(who), expectedContractState, "Pending", newState = SWDS_PendingDirectDealWithMe, \
                dealId = self.dealId, privateVer = 0)
            self.tradeDVHs[self.DefCpty(who)].ModifyExclude(add = ["P", "J", "M"])
            if self.is_swaption:
                self.tradeDVHs.ModifyExcludeSide(self.DefCpty(who), remove = ["SPE"])
            self.tradeDVHs.ModifyExcludeSide(cpty[who[0]], remove = ["SPB", "SPT"])
            self.tradeDVHs[who].ModifyExclude(add = ["L"])
            # Users pickup implied by their submission
            self.InControl = cpty[who[0]]
            self.lastToAffirm = who[0]
            self.pickedUp[who[0]] = True
            self.everPickedUp[who[0]] = True
            self.agreed[who[0]] = True
        elif self.tradeDVHs[who].session.type == "PI":
            self.tradeDVHs.expectNotification(who, expectedContractState, "Pending", newState = SWDS_AwaitingCptyAction, dealId = self.dealId)
            self.tradeDVHs.expectNotification(self.DefCpty(who), expectedContractState, "PickedUp")

            self.tradeNewDVHs.expectNotification(self.DefCpty(who), expectedContractState+"-Match", "WithdrawnByMatch")

            self.tradeDVHs.expectNotification(who, expectedContractState, "Done", newState = SWDS_AffirmedDeal)
            self.tradeDVHs.expectNotification(who, expectedContractState, "Done")

            self.tradeDVHs.expectNotification(self.DefCpty(who), expectedContractState, "Done")
            self.tradeDVHs.expectNotification(self.DefCpty(who), expectedContractState, "Released")

            self.tradeDVHs[who].ModifyExclude(add = ["R"], remove = ["W"])
            self.tradeNewDVHs[self.DefCpty(who)].ModifyExclude(remove = ["MD"])

    def SubmitPhysicalExercise(self, who, param):
        ### Submit (dvh) ###
        if len(param) == 0:
            for u in cpty:
                if self.tradeDVHs.isReleased(u):
                    self.tradeDVHs.ModifyExcludeSide(u, remove = ["SPB"])
            if hasattr(self, 'clearingHouseDVHAs'):
                if self.tradeDVHs[who].LatestContractState() == "Clearing":
                    self.clearingHouseDVHAs.ModifyExclude(remove = ["SPB"])
                    self.clearingHouseDVHBs.ModifyExclude(remove = ["SPB"])
            if self.tradeDVHs[who].LatestContractState() != "Clearing":
                for u in cpty:
                    if self.tradeDVHs.isReleased(u[0]):
                        self.tradeDVHs.ModifyExcludeSide(u, remove = ["SFC"])
        if self.Withdrawn:
            self.Withdrawn = False
            self.tradeDVHs[who].ModifyExclude(remove = ["K"])
        self.StartNewMajorVersion(contractState="Exercised-Physical")
        if len(param) > 0:
            assert self.tradeDVHs[who].Empty() and self.tradeDVHs[self.DefCpty(who)].Empty()
            if len(param[0]) < 64:
                dvh = self.tradeDVHs[who].session.latestDVHFromAppId(int(param[0]))
            else:
                dvh = param[0]
            dealId, maj, prov, side = self.tradeDVHs[who].session.DealGetIDVersionsAndSide(dvh)
            self.tradeDVHs[who].highestMajorVer = maj
            self.tradeDVHs[self.DefCpty(who)].highestMajorVer = maj
            infoXml = self.tradeDVHs[who].session.DealGetXML(dvh, swig_pyapi.SW_DEAL_STATE_INFO_1_0, swig_pyapi.SWX_DealStateInfo)
            self.isCleared = False
        else:
            dvh = self.tradeDVHs[who].Latest()
        exerciseXml = GetPhysicalExerciseXml(self.tradeDVHs[who].session)
        self.tradeDVHs.expectNotification(who, "Exercised-Physical", "Sent", privateVer = 1, \
            dvh = self.tradeDVHs[who].session.sendExerciseTo(dvh, self.tradeDVHs[self.DefCpty(who)].session, exerciseXml))
        logger.info("sent trade dvh:" + self.tradeDVHs[who].Latest())
        self.dealId = self.tradeDVHs[who].session.participant.dvh2DealId[self.tradeDVHs[who].Latest()]
        assert self.tradeDVHs[who].session.DealGetDealState(self.tradeDVHs[who].Latest()) == SWDS_PendingDirectDealWithCpty

        self.tradeDVHs.expectNotification(self.DefCpty(who), "Exercised-Physical", "Pending", newState = SWDS_PendingDirectDealWithMe, \
            dealId = self.dealId, privateVer = 0)
        self.tradeDVHs[self.DefCpty(who)].ModifyExclude(add = ["P", "J", "M"])
        self.tradeDVHs[who].ModifyExclude(add = ["L", "W", "M"])
        self.tradeDVHs.ModifyExcludeSide(cpty[who[0]], remove=["SPE", "SPT"])
        self.tradeDVHs.ModifyExcludeSide(who[0], remove=["SPE", "SPT"])
        # Users pickup implied by their submission
        self.InControl = cpty[who[0]]
        self.lastToAffirm = who[0]
        self.pickedUp[who[0]] = True
        self.everPickedUp[who[0]] = True
        self.agreed[who[0]] = True
        self.physicalExercise = True

    def Transfer(self, who, param):
        if len(param):
            whoTo = param[0].split("+")
        else:
            whoTo = [ txfrrecip[who], ]

        chattyAIHack = False
        # find trade in unmatched folder...
        if self.tradeDVHs[who].session.type == "AI" and not self.everPickedUp[who[0]]:
            dealId = self.tradeDVHs[self.DefCpty(who)].session.participant.dvh2DealId[self.tradeDVHs[self.DefCpty(who)].Latest()]
            latestDVH = self.tradeDVHs[who].session.DealGetVersionHandle(dealId, -1, -1, -1)
            self.tradeDVHs[who].highestMajorVer = 1
            self.tradeDVHs[who].session.participant.dvh2DealId[latestDVH] = dealId
            self.dvhSets.checkConsistent = False
            chattyAIHack = True
        else:
            latestDVH = self.tradeDVHs[who].Latest()

        self.tradeDVHs[who].Add(self.tradeDVHs[who].session.dealTransfer(latestDVH,
            toRecips = TransferRecipient(UserId=[self.users[u].userName for u in whoTo])))
        if who not in self.defaultUsers[who[0]]:
            # Supertransfer
            for u in whoTo:
                if self.awaitingAcknowledgement[u]:
                    self.tradeDVHs.expectNotification(who, None, "ForceAcknowledge")
                    self.tradeDVHs[u].ModifyExclude(remove = ["K"])
                    self.awaitingAcknowledgement[u] = False
            if self.pickedUp[who[0]]:
                self.tradeDVHs[self.DefUser(who)].ModifyExclude(add = ["K"])
                self.awaitingAcknowledgement[self.DefUser(who)] = True
                for u in self.awaitingAcknowledgement.keys():
                    if self.awaitingAcknowledgement[u]:
                        self.tradeDVHs.expectNotification(u, None, None, newState = SWDS_AwaitingAcknowledgement)
            else:
                # BUG!!!
                for u in self.defaultUsers[who[0]]:
                    self.tradeDVHs.expectNotification(u, None, None, newState = SWDS_PendingDirectDealWithMe)
                    #self.tradeDVHs.expectNotification(u, None, None, newState = SWDS_Terminated)
        if self.tradeDVHs[who].session.type == "AI" or (self.everPickedUp[who[0]] and not getattr(self, 'drafting', False)):
            self.tradeDVHs.expectNotification(who, None, "Transferred")
        if self.dealDone:
            self.tradeDVHs[self.DefUser(who)].ModifyExclude(remove = ["R", "M"])
        elif self.pickedUp[who[0]]:
            if not getattr(self, 'drafting', False):
                self.tradeDVHs[self.DefUser(who)].ModifyExclude(remove = ["W", "M"] if not self.tradeDVHs.IsSingleSided(cpty[who[0]]) else ["M"])
            if self.lastToAffirm == who[0] and self.InControl != who[0]:
                if not self.tradeDVHs.IsSingleSided(cpty[who[0]]):
                    self.tradeDVHs[self.DefUser(who)].ModifyExclude(remove = ["L"])
            else:
                self.tradeDVHs[self.DefUser(who)].ModifyExclude(remove = ["A"])
        else:
            if self.tradeDVHs[self.DefUser(who)].session.type != "AI":
                self.tradeDVHs[self.DefUser(who)].ModifyExclude(remove = ["P"])
        if self.drafting:
            assert self.drafting == who[0]
            self.tradeDVHs[self.DefUser(who)].ModifyExclude(remove = ["DD", "DU"])
        self.pickedUp[who[0]] = False
        self.defaultUsers[who[0]] = whoTo
        for u in whoTo:
            self.tradeDVHs[u].mySide = self.tradeDVHs[self.defaultUsers[who[0]][0]].mySide
            self.tradeDVHs[u].ModifyExclude(add = ["P"])
            self.tradeDVHs[u].contractStates = copy.deepcopy(self.tradeDVHs[who].contractStates)
            if not self.everPickedUp[who[0]]:
                self.tradeDVHs[u].ModifyExclude(add = ["J", "M"])
            if self.tradeDVHs[u].session.logged_in:
                if self.dealDone:
                    self.tradeDVHs.expectNotification(u, None, "Done", newState = SWDS_IncomingTransfer)
                elif not self.everPickedUp[who[0]]:
                    self.tradeDVHs.expectNotification(u, None, "Pending", newState = SWDS_PendingDirectDealWithMe)
                else:
                    if not self.agreed[who[0]] or not self.agreed[cpty[who[0]]]:
                        self.tradeDVHs.expectNotification(u, None, "Pending", newState = SWDS_IncomingTransfer)
                    else:
                        self.tradeDVHs.expectNotification(u, None, "Done", newState = SWDS_IncomingTransfer)
                        # MWDEV- can release before pickup
                        if self.tradeDVHs.IsSingleSided(cpty[who[0]]):
                            self.tradeDVHs[u].ModifyExclude(add = ["R"])

        if not self.dealDone and not self.everPickedUp[who[0]] and self.tradeDVHs[who].session.type != "AI":
            self.tradeDVHs[who].ModifyExclude(remove = ["J", "M"])

        if getattr(self, 'drafting', False):
            self.draftTransferred = True
            self.dvhSets.checkConsistent = False

    uniFieldMap = {
        "AF1"  : "swAdditionalField sequence=\"1\"",
        "AF60" : "swAdditionalField sequence=\"60\"",
        "BI"   : "swBatchId",
        "BK"   : "swTradingBookId",
        "BR"   : "swBrokerPartyId",
        "BS"   : "swPrivateBookingState",
        "CF"   : "swPrivateDealSinkConfirmation",
        "CM"   : "swPrivateDealSinkComment",
        "SC"   : "swSalesCredit",
        "TI"   : "swPrivateTradeId"
        }

    def Uniamend(self, who, param):
        ### Uniamend (Type of Change, Field, Value)
        ### defaults, "P", "AF1", "now"
        ### Type of change can be "P" - Private Version Bumps (DVH changes too), "D" - DVH only, "N" - None
        expectPVBump = len(param) == 0 or param[0] == "P" or param[0] == ""
        expectDVHChange = len(param) == 0 or param[0] != "N"
        if len(param) > 2 and param[1] != "":
            change = { self.uniFieldMap[param[1]] : param[2] }
        else:
            change = { "swAdditionalField sequence=\"1\"" : str(time()) }
        highestMajorVer = self.tradeDVHs[who].highestMajorVer
        majorVer = highestMajorVer + int(param[0]) if len(param) == 1 else None
        olddvh = self.tradeDVHs[who].Latest(majorVer = majorVer)
        newdvh = self.tradeDVHs[who].session.updatePrivateData(olddvh, change)

        if expectDVHChange:
            assert olddvh != newdvh
        else:
            assert olddvh == newdvh, "old %s, new %s" % (olddvh, newdvh)

        if expectPVBump:
            expectedPrivateVer = self.tradeDVHs[who].lastPrivateVer + 1
        else:
            expectedPrivateVer = self.tradeDVHs[who].lastPrivateVer

        if newdvh != None and olddvh != newdvh:
            # Not all paths send a notification of the new DVH, this is probably
            # a bug, but one that's hard to fix and maintain back-compatability
            # unless the dealsink confirmation flag and comment are moved out of
            # pdf (which is probably a good thing in itself)
            self.tradeDVHs[who].Add(newdvh, majorVer = majorVer)

        if expectDVHChange:
            if majorVer and majorVer != highestMajorVer:
                if self.tradeDVHs.isReleased(who[0], majorVer):
                    self.tradeDVHs.expectNotification(who, "New", "Released", dvh = newdvh)
            elif self.Withdrawn or self.matchDeleted[who[0]]:
                for u in self.tradeDVHs.keys():
                    if u[0] == who[0] and self.awaitingAcknowledgement[u]:
                        self.tradeDVHs.expectNotification(u, None, "Withdrawn", newState = SWDS_AwaitingAcknowledgement, dvh = newdvh, privateVer = expectedPrivateVer)
                if expectPVBump:
                    self.tradeDVHs.expectNotification(who, None, "Withdrawn", dvh = newdvh, privateVer = expectedPrivateVer)
            elif self.tradeDVHs.isReleased(who[0]):
                if expectPVBump:
                    self.tradeDVHs.expectNotification(who, None, "Released", dvh = newdvh, privateVer = expectedPrivateVer)
            elif self.dealDone:
                self.tradeDVHs.expectNotification(self.DefUser(who), None, "Done", newState = SWDS_AffirmedDeal, dvh = newdvh, privateVer = expectedPrivateVer)
                if expectPVBump:
                    self.tradeDVHs.expectNotification(who, None, "Done", dvh = newdvh, privateVer = expectedPrivateVer)
            else:
                if self.tradeDVHs[who].session.type != "AI":
                    if self.pickedUp[cpty[who[0]]]:
                        if self.InControl == who[0]:
                            self.tradeDVHs.expectNotification(self.DefUser(who), None, "Pending", newState = SWDS_AwaitingMyAction, dvh = newdvh, privateVer = expectedPrivateVer)
                        else:
                            self.tradeDVHs.expectNotification(self.DefUser(who), None, "Pending", newState = SWDS_AwaitingCptyAction, dvh = newdvh, privateVer = expectedPrivateVer)
                    else:
                        for u in self.defaultUsers[who[0]]:
                            self.tradeDVHs.expectNotification(u, None, "Pending", newState = SWDS_PendingDirectDealWithCpty, dvh = newdvh, privateVer = expectedPrivateVer)
                if expectPVBump:
                    self.tradeDVHs.expectNotification(who, None, "Pending", dvh = newdvh, privateVer = expectedPrivateVer)

    def _getFixedRateNode(self, swdml):
        return GetNode(swdml, "fixedRate" if self.cdsIndex else
                            "//fpml:fixedRateSchedule/fpml:initialValue")



class BrokerDealEngine(DealEngine):

    def __init__(self, users, isPreAccepted=False, isLogoutLogin = False):
        self.isPreAccepted = isPreAccepted
        self.isLogoutLogin = isLogoutLogin
        self.users = users
        self.defaultUsers = PerSide({ "A" : ["A1"], "B" : ["B1"], "K" : ["K1"] })

        self.action_codes = {
            "KW"  : self.Withdraw,
            "KT"  : self.Terminate,
        }

        self.what_codes = {
            "*"   : self.Pause,
            "A"   : self.Affirm,
            "C"   : self.Accept,
            "CA"  : self.AcceptAffirm,
            "GAD"  : self.GetActiveDeals,
            "JD"  : self.RejectDK,
            "K"   : self.Acknowledge,
            "LO"  : self.Logout,
            "LI"  : self.Login,
            "P"   : self.Pickup,
            "R"   : self.Release,
            "RR"  : self.RequestRevision,
            "RS"  : self.ReSubmit,
            "S"   : self.Submit,
            "T"   : self.Transfer,
        }

    def _checkVersions(self):
        if not self.users["K1"].logged_in:
            # not logged in
            return

        versions = (self.users["K1"].DealGetBrokerContractVersionNumber(self.brokerTradeId),
                    self.users["K1"].DealGetBrokerRevisionNumber(self.brokerTradeId))
        info = Parse(self.users["K1"].BrokeredDealGetInfo(self.brokerTradeId))
        xml_versions = (int(GetValue(info, 'ContractVersion')), int(GetValue(info, 'Version')))
        assert versions == xml_versions, "%s != %s" % (versions, xml_versions)
        assert versions[0] == 1, '1 expected, got %s.' % versions[0]
        assert versions[1] == self.revisionNumber, '%s expected, got %s.' % (self.revisionNumber, versions[1])

    def _checkGetInfo(self):
        if not self.users["K1"].logged_in:
            # not logged in
            return

        s2s = dict((v, k) for (k, v) in swig_pyapi.__dict__.items() if k.startswith('SWDDS_'))
        s2xml = {swig_pyapi.SWDDS_Accepted: 'Accepted',
                 swig_pyapi.SWDDS_PickedUp: 'Picked up',
                 swig_pyapi.SWDDS_NotPickedUp: 'Not picked up',
                 swig_pyapi.SWDDS_RequestedRevision: 'Requested Revision',
                 swig_pyapi.SWDDS_Rejected: 'Rejected'}

        def assertEquals(got, expected):
            # Useful for debugging failures
            assert got == expected, '%s after %s: expected "%s", got "%s"' % (dealer, self.lastAction, expected, got)

        dealInfoXml = self.users["K1"].BrokeredDealGetInfo(self.brokerTradeId)

        for i, dealer in enumerate(["A", "B"]):
            # Calculate expected values:
            state = swig_pyapi.SWDDS_NotPickedUp
            if self.everPickedUp[dealer]:
                state = swig_pyapi.SWDDS_PickedUp
            if self.accepted[dealer]:
                state = swig_pyapi.SWDDS_Accepted
            if self.revisionRequested[dealer]:
                state = swig_pyapi.SWDDS_RequestedRevision
            if self.rejected[dealer]:
                state = swig_pyapi.SWDDS_Rejected

            # Get the API values:
            args = (self.brokerTradeId, swig_pyapi.SWS_LATESTVERSION, SWS_LATESTVERSION, '_%s' % (i+1))
            retState = self.users["K1"].BrokeredDealGetStatusByRecipient(*args)
            pui = self.users["K1"].BrokeredDealGetPickupIdentityByRecipient(*args)
            # Note that we only compare the last reject reason given, since they are concatenated
            rejReason = self.users["K1"].BrokeredDealGetRejectReasonByRecipient(*args).split('\n')[-1]

            # Compare with expected values:
            assertEquals(s2s[retState], s2s[state])

            # Might be not picked up because of transfer/resubmit for different party, but still be picked up by previous one
            if self.pickedUpBy[dealer[0]]:
                assertEquals(pui, self.pickedUpBy[dealer[0]].userName)
            else:
                assertEquals(pui, '')

            if state == swig_pyapi.SWDDS_Rejected or self.lastRejection[dealer] == 'reject':
                assertEquals(rejReason, 'by pyapi notifications')
            elif state == swig_pyapi.SWDDS_RequestedRevision or self.lastRejection[dealer] == 'request_revision':
                assertEquals(rejReason, 'Pyapi asks you revise this')
            else:
                assertEquals(rejReason, '')

            # Check if BrokeredDealGetInfo returns the same values
            recipient = EvalXPath(dealInfoXml,
                    "//Recipient[@id='%s']" % {'A': '_1', 'B': '_2'}[dealer])[0]
            def assert_recipient_text(tag, equals):
                assertEquals(GetValue(recipient, tag, default=''), equals)
            assert_recipient_text('RecipientState', s2xml[state])
            assert_recipient_text('PickUpUserId', pui)
            # BrokeredDealGetInfo returns all previous rejection reasons
            assert_recipient_text('RejectReason', '\n'.join(self.allRejReasons[dealer]))

    def _checkDeal(self):
        if self.accepted["A"] and self.accepted["B"] and not self.dealAccepted:
            logger.info("Both Accepted")
            self.tradeDVHs.expectNotification("K1", "", "Accepted", newState = SWDS_Accepted)

            for dealer in itertools.chain(*[self.defaultUsers[s] for s in ["A", "B"]]):
                if not self.tradeDVHs.IsSingleSided(dealer):
                    self.tradeDVHs.expectNotification(dealer, "New", "AcceptedWithThirdParty")

            for dealer in itertools.chain(*[self.defaultUsers[s] for s in ["A", "B"]]):
                if self.isPreAccepted:
                    if self.pickedUp[dealer[0]]:
                        self.tradeDVHs.expectNotification(dealer, "New", "Pending", newState = SWDS_AwaitingCptyAction)
                    else:
                        self.tradeDVHs.expectNotification(dealer, "New", "Pending", newState = SWDS_IncomingTransfer)
                else:
                    if self.autoAffirm[cpty[dealer[0]]]:
                        self.tradeDVHs.expectNotification(self.DefCpty(dealer), "New", "Pending", newState = SWDS_AwaitingCptyAction)
                        if not self.autoAffirm[dealer[0]] and not self.tradeDVHs.IsSingleSided(dealer):
                            self.tradeDVHs.expectNotification(self.DefCpty(dealer), "New", "Affirm")
                            self.tradeDVHs.expectNotification(dealer, "New", "CptyAffirm")
                            self.tradeDVHs.expectNotification(dealer, "New", "Pending", newState = SWDS_AwaitingMyAction)
                    else:
                        self.tradeDVHs[self.DefCpty(dealer)].ModifyExclude(add = ["A"])
                        self.tradeDVHs.expectNotification(self.DefCpty(dealer), "New", "Pending", newState = SWDS_AwaitingMyAction)

            self.dealAccepted = True

        if self.affirmed["A"] and self.affirmed["B"] and not self.dealDone:
            logger.info("Both Affirmed")
            # Both now Affirmed - go to done
            for dealer in itertools.chain(*[self.defaultUsers[s] for s in ["A", "B"]]):
                self.tradeDVHs.expectNotification(dealer, "New", "Done")
                if self.autoAffirm[dealer[0]] or self.isPreAccepted:
                    if self.pickedUp[dealer[0]]:
                        self.tradeDVHs.expectNotification(dealer, "New", "Done", newState = SWDS_AffirmedDeal)
                    else:
                        self.tradeDVHs.expectNotification(dealer, "New", "Done", newState = SWDS_IncomingTransfer)
                if self.autoAffirm[dealer[0]]:
                    self.tradeDVHs[dealer].ModifyExclude(remove = ["L"])
                self.tradeDVHs.ModifyExcludeSide(dealer, add = ["SFC"])
                if self.pickedUp[dealer[0]]:
                    self.tradeDVHs[dealer].ModifyExclude(add = ["R"])

            self.dealDone = True

        self._checkVersions()
        # Check SW_BrokeredDealGet*ByRecipient values:
        self._checkGetInfo()

        self.dvhSets.performEnabledChecks()

    def Withdraw(self, who, param):
        # action == "KW":

        # Brokers can withdraw multiple times and later times just do nothing - by "design"
        self.users["K1"].DealWithdraw(self.brokerTradeId)
        if not self.Withdrawn:
            self.tradeDVHs["K1"].lastDealState = SWDS_Withdrawn
            for dealer in self.tradeDVHs.keys():
                if dealer[0] in cpty:
                    if dealer in self.defaultUsers[dealer[0]]:
                        if self.pickedUp[dealer[0]]:
                            self.tradeDVHs.expectNotification(dealer, "New", "Pending", newState = SWDS_AwaitingBrokerAction)
                            if self.accepted[dealer[0]]:
                                self.tradeDVHs[dealer].ModifyExclude(add = ["RR", "JD"])
                                if self.autoAffirm[dealer[0]]:
                                    self.tradeDVHs[dealer].ModifyExclude(remove = ["L"])
                            else:
                                self.tradeDVHs[dealer].ModifyExclude(remove = ["C"])
                        elif self.everPickedUp[dealer[0]]:
                            self.tradeDVHs.expectNotification(dealer, "New", "Pending", newState = SWDS_IncomingTransfer)
                        else:
                            self.tradeDVHs.expectNotification(dealer, "New", "Pending", newState = SWDS_PendingBrokeredDeal)
        self.Withdrawn = True

    def Terminate(self, who, param):
        # action == "KT":

        self.tradeDVHs["K1"].Add(
            self.users["K1"].DealTerminate(self.brokerTradeId))

        for dealer in itertools.chain(*[ self.defaultUsers[s] for s in ["A", "B"] ]):
            if not self.rejected[dealer[0]]:
                if self.pickedUp[dealer[0]]:
                    self.tradeDVHs.expectNotification(dealer, "New", "Withdrawn", newState = SWDS_AwaitingAcknowledgement)
                    self.tradeDVHs.expectNotification(dealer, "New", "Cancelled")
                    self.tradeDVHs[dealer].ModifyExclude(add = ["K"], remove = ["JD"])
                    if self.accepted[dealer[0]] and not self.Withdrawn:
                        self.tradeDVHs[dealer].ModifyExclude(remove = ["W", "M"])
                    else:
                        self.tradeDVHs[dealer].ModifyExclude(remove = ["RR"])
                else:
                    self.tradeDVHs.expectNotification(dealer, "New", "Withdrawn", newState = SWDS_Terminated)
                    self.tradeDVHs[dealer].ModifyExclude(remove = ["P", "JD"])

    def Submit(self, who, param):
        assert who[0] == "K", "Only Brokers can Submit"

        if len(param) > 0:
            partyA = param[0].split("+")
        else:
            partyA = [ "A1", ]

        if len(param) > 1:
            partyB = param[0].split("+")
        else:
            partyB = [ "B1", ]

        self.defaultUsers["A"] = partyA
        self.defaultUsers["B"] = partyB

        self.brokerTradeId = str(time())

        tradeSource = None
        if self.isPreAccepted:
            tradeSource = "SwitchFix"
        swbml = ModifyTradeXml( \
            LoadTradeXml("sample_trades/valid/swbml/3.0/SingleCurrencyInterestRateSwap/Notitifcations_brokeredtrade.xml.swbml.xml"), \
            broker = self.users[who], brokerTradeId = self.brokerTradeId, partyA = self.users[partyA[0]], partyB = self.users[partyB[0]], \
            tradeSource = tradeSource)
        dvh = self.users[who].submitNewBrokeredDeal(
            GetRecipientXml("_1", self.users[partyA[0]].participantId, [self.users[u].userName for u in partyA]),
            GetRecipientXml("_2", self.users[partyB[0]].participantId, [self.users[u].userName for u in partyB]),
            swbml)

        self.tradeDVHs = Trade()

        self.dvhSets = DVHSets()

        for user in self.users:
            if user not in self.tradeDVHs:
                self.tradeDVHs[user] = DVHs(self.users[user], isPreAccepted = self.isPreAccepted)
                self.dvhSets.Add(self.tradeDVHs[user])

        # Could be A-Pickup A-Accept, B-Pickup, B-Accept or A-Pickup, B-Pickup, A-Accept, B-Accept
        # or even AcceptAffirm for the second step
        self.Withdrawn = False
        self.pickedUpBy = PerSide({ "A" : None, "B" : None })
        self.pickedUp = PerSide({ "A" : False, "B" : False })
        self.everPickedUp = PerSide({ "A" : False, "B" : False })
        self.awaitingAcknowledgement = PerUser()
        self.accepted = PerSide({ "A" : False, "B" : False })
        self.autoAffirm = PerSide({ "A" : False, "B" : False })
        self.affirmed = PerSide({ "A" : False, "B" : False })
        self.rejected = PerSide({ "A" : False, "B" : False })
        self.revisionRequested = PerSide({ "A" : False, "B" : False })
        self.lastRejection = PerSide({ "A" : None, "B": None })
        self.allRejReasons = PerSide({ "A" : [], "B": [] })
        self.cpty = { "A" : "B", "B" : "A" }
        self.lastToAffirm = '-'
        self.dealDone = False
        self.dealAccepted = False
        self.revisionNumber = 0
        for u in self.tradeDVHs:
            if u[0] in cpty:
                self.awaitingAcknowledgement[u] = False
        for s in cpty.keys():
            self.pickedUp[s] = False

        self.tradeDVHs[who].Add(dvh, majorVer = 1)
        self.tradeDVHs[who].brokerTradeId = self.brokerTradeId

        for s in cpty:
            if self.tradeDVHs.IsSingleSided(s):
                self.tradeDVHs.expectNotification(who, "", "Active", newState = SWDS_Active)
                self.tradeDVHs.expectNotification(who, "", "Active", newState = SWDS_Active)
                self.pickedUp[s] = True
                self.pickedUpBy[s] = self.tradeDVHs[self.DefUser(s)].session
                self.everPickedUp[s] = True
                self.accepted[s] = True
                self.affirmed[s] = True
            else:
                for dealer in self.defaultUsers[s]:
                    self.tradeDVHs.expectNotification(dealer, "New", "Pending", newState = SWDS_PendingBrokeredDeal)

        for who in itertools.chain(*[ self.defaultUsers[s] for s in cpty.keys() ]):
            self.tradeDVHs[who].ModifyExclude(add = ["P"])

        if not self.isPreAccepted:
            for who in itertools.chain(*[ self.defaultUsers[s] for s in cpty.keys() ]):
                self.tradeDVHs[who].ModifyExclude(add = ["JD"])

        self.dvhSets.performEnabledChecks()

    def ReSubmit(self, who, param):
        # TODO FIXME
        self.dvhSets.skipBrokenChecksOnBroker = True

        assert who[0] == "K", "Only Brokers can Resubmit"

        party = PerSide({ "A" : ["A1"], "B" : ["B1"]})

        if len(param) > 0:
            party["A"] = param[0].split("+")

        if len(param) > 1:
            party["B"] = param[0].split("+")

        swbml = ModifyTradeXml( \
            LoadTradeXml("sample_trades/valid/swbml/3.0/SingleCurrencyInterestRateSwap/Notitifcations_brokeredtrade.xml.swbml.xml"), \
            broker = self.users[who], brokerTradeId = self.brokerTradeId, \
            partyA = self.users[party["A"][0]], \
            partyB = self.users[party["B"][0]])

        self.tradeDVHs[who].Add(
            self.users[who].reSubmitNewBrokeredDeal(
                GetRecipientXml("_1", self.users[party["A"][0]].participantId, [self.users[u].userName for u in party["A"]]),
                GetRecipientXml("_2", self.users[party["B"][0]].participantId, [self.users[u].userName for u in party["B"]]),
                swbml))

        self.revisionNumber += 1

        # Unusual combination of Pending and SWDS_Terminated arises from the deal still being
        # live, but you no longer being part of it
        for s in ["A", "B"]:
            if self.pickedUp[s] and self.DefUser(s) not in party["A"] and self.DefUser(s) not in party["B"]:
                self.tradeDVHs.expectNotification(self.DefUser(s), "New", "Pending", newState = SWDS_AwaitingAcknowledgement)
                self.tradeDVHs[self.DefUser(s)].ModifyExclude(add = ["K"])
                if not self.rejected[s]:
                    self.tradeDVHs[self.DefUser(s)].ModifyExclude(remove = ["RR", "JD"])
            elif not self.rejected[s]:
                for dealer in self.defaultUsers[s]:
                    if dealer not in party["A"] and dealer not in party["B"]:
                        self.tradeDVHs.expectNotification(dealer, "New", "Pending", newState = SWDS_Terminated)
                        self.tradeDVHs[dealer].ModifyExclude(remove = ["P"])
                        if not self.everPickedUp[s]:
                            self.tradeDVHs[dealer].ModifyExclude(remove = ["JD"])

            for dealer in party[s]:
                if self.rejected[dealer[0]] or dealer not in self.defaultUsers[dealer[0]]:
                    self.tradeDVHs[dealer].ModifyExclude(add = ["JD", "P"])

        # If the intersection of active/transfereed-to users and new users is empty then
        # the dealsink gets a Cancelled notification as the deal moves back to not picked up
        for s in cpty.keys():
            if self.everPickedUp[s] and len(set(party[s]).intersection(self.defaultUsers[s])) == 0:
                self.tradeDVHs.expectNotification(self.defaultUsers[s][0], "New", "Cancelled")
                self.pickedUp[s] = False
                self.everPickedUp[s] = False

            self.defaultUsers[s] = party[s]

        self.Withdrawn = False

        for s in cpty.keys():
            self.rejected[s] = False
            self.accepted[s] = False

        for dealer in itertools.chain(party["A"], party["B"]):
            if self.pickedUp[dealer[0]]:
                self.tradeDVHs.expectNotification(dealer, "New", "Pending", newState = SWDS_BrokeredPickedUp)
                self.tradeDVHs.expectNotification(dealer, "New", "ResubmitPickedUp")
                self.tradeDVHs[dealer].ModifyExclude(add = ["C"])
            else:
                self.tradeDVHs.expectNotification(dealer, "New", "Pending", newState = SWDS_PendingBrokeredDeal)
            self.revisionRequested[dealer[0]] = False
            # If the dealer is singlesided they auto accept/pickup
            singleSided = self.tradeDVHs.IsSingleSided(dealer)
            if singleSided:
                self.accepted[dealer[0]] = self.pickedUp[dealer[0]] = True
                self.tradeDVHs.expectNotification(who, "", "Active", newState = SWDS_Active)
                self.tradeDVHs.expectNotification(who, "", "Active", newState = SWDS_Active)

        # Another pile of bugs lie here - the DVH you get is the DVH of the initially submitted deal
        # The client doesn't get a diff in the ChatRevokeMessage!
        #dvhSets.performEnabledChecks()

    def Pickup(self, who, param):
        assert self.pickedUp[who[0]] == False
        dvh = self.tradeDVHs[who].session.dealPickup(self.tradeDVHs[who].Latest())

        for u in self.defaultUsers[who[0]]:
            if u != who:
                if self.tradeDVHs[u].session.logged_in :
                    self.tradeDVHs.expectNotification(u, None, "Pending", newState = SWDS_Terminated, dvh = dvh)
                self.tradeDVHs[u].ModifyExclude(remove = ["P"])
                if not self.isPreAccepted:
                    self.tradeDVHs[u].ModifyExclude(remove = ["JD"])

        self.defaultUsers[who[0]] = [who]

        self.tradeDVHs[who].ModifyExclude(remove = ["P"])

        if self.everPickedUp[who[0]]:
            self.tradeDVHs.expectNotification(who, "New", "TransferPickUp", dvh = dvh)
        else:
            self.tradeDVHs.expectNotification(who, "New", "PickedUp", dvh = dvh)
            if not self.Withdrawn:
                assert self.tradeDVHs[who].session.DealGetDealState(self.tradeDVHs[who].Latest()) == SWDS_BrokeredPickedUp

        if self.Withdrawn:
            # Can't accept unless the broker resubmits
            self.tradeDVHs.expectNotification("K1", "", "Withdrawn", newState = SWDS_Withdrawn)
            self.tradeDVHs.expectNotification(who, "New", "Pending", newState = SWDS_AwaitingBrokerAction)
            self.tradeDVHs[who].ModifyExclude(add = ["RR"])
        else:
            if not self.dealAccepted:
                self.tradeDVHs.expectNotification("K1", "", "Active", newState = SWDS_Active)
            if self.dealDone:
                self.tradeDVHs[who].ModifyExclude(add = ["R"])
            elif not self.accepted[who[0]] and not self.isPreAccepted:
                self.tradeDVHs[who].ModifyExclude(add = ["C", "RR"])
                if self.everPickedUp[who[0]]:
                    self.tradeDVHs[who].ModifyExclude(add = ["JD"])
            elif self.dealAccepted:
                if self.lastToAffirm == who[0]:
                    self.tradeDVHs[who].ModifyExclude(add = ["L"])
                else:
                    self.tradeDVHs[who].ModifyExclude(add = ["A"])
            elif self.isPreAccepted and not self.affirmed[who[0]]:
                self.tradeDVHs[who].ModifyExclude(add = ["A"])

        self.pickedUp[who[0]] = True
        # Bug 43398: PickedUpIdentity changes behaviour after accepting
        if not (self.pickedUpBy[who[0]] and self.accepted[who[0]]):
            # apparently only the first party that picked up is important if accepted
            self.pickedUpBy[who[0]] = self.tradeDVHs[who].session
        self.pickedUp[who[0]] = True
        self.everPickedUp[who[0]] = True

    def Accept(self, who, param):
        if self.accepted[cpty[who[0]]]:
            newState = SWDS_AwaitingMyAction
        else:
            newState = SWDS_AwaitingCptyAccept
        self.tradeDVHs[who].Add(self.tradeDVHs[who].session.dealAccept(self.tradeDVHs[who].Latest()), newState = newState)

        self.tradeDVHs.expectNotification(who, "New", "Accepted", dvh = self.tradeDVHs[who].Latest())
        self.tradeDVHs[who].ModifyExclude(remove = ["C", "JD", "RR"])

        if self.tradeDVHs.IsSingleSided(cpty[who[0]]):
            self.tradeDVHs.expectNotification(who, "New", "Pending", newState = SWDS_AwaitingMyAction)
            self.tradeDVHs.expectNotification(who, "New", "CptyAffirm")

        self.tradeDVHs.expectNotification("K1", "", "Active", newState = SWDS_Active)
        self.accepted[who[0]] = True
        self.revisionRequested[who[0]] = self.revisionRequested[cpty[who[0]]] = False

    def Affirm(self, who, param):
        newDVH = self.tradeDVHs[who].session.dealAffirm(self.tradeDVHs[who].Latest())
        self.tradeDVHs[who].ModifyExclude(remove = ["A"])
        if self.isPreAccepted:
            # Seems dumb - the Affirm is really an accept (so they should be called "pre-affirmed" trades)
            # and we try and pretend the accept is affirm but then give an Accepted notification
            self.tradeDVHs.expectNotification(who, "New", "Accepted")
            self.tradeDVHs.expectNotification("K1", "", "Active", newState = SWDS_Active)
            self.accepted[who[0]] = True
            if not self.accepted[cpty[who[0]]]:
                self.tradeDVHs[who].Add(newDVH, newState = SWDS_AwaitingCptyAction)
        elif self.affirmed[cpty[who[0]]]:
            self.tradeDVHs[who].Add(newDVH, newState = SWDS_AffirmedDeal)
            if not self.autoAffirm[cpty[who[0]]]:
                self.tradeDVHs.expectNotification(self.DefCpty(who), "New", "Done", newState = SWDS_AffirmedDeal)
                self.tradeDVHs[self.DefCpty(who)].ModifyExclude(remove = ["L"])
        else:
            self.tradeDVHs.expectNotification(who, "New", "Affirm", dvh = newDVH)
            self.tradeDVHs.expectNotification(self.DefCpty(who), "New", "CptyAffirm")
            self.tradeDVHs.expectNotification(self.DefCpty(who), "New", "Pending", newState = SWDS_AwaitingMyAction)
            self.tradeDVHs[who].ModifyExclude(add = ["L"])

        self.affirmed[who[0]] = True
        self.revisionRequested[who[0]] = self.revisionRequested[cpty[who[0]]] = False
        self.lastToAffirm = who[0]

    def AcceptAffirm(self, who, param):
        self.tradeDVHs.expectNotification(who, "New", "Accepted", \
            dvh = self.tradeDVHs[who].session.dealAcceptAffirm(self.tradeDVHs[who].Latest()))
        self.tradeDVHs[who].ModifyExclude(remove = ["C", "JD", "RR"])
        self.autoAffirm[who[0]] = True
        self.tradeDVHs.expectNotification("K1", "", "Active", newState = SWDS_Active)

        self.tradeDVHs[who].ModifyExclude(add = ["L"])

        self.accepted[who[0]] = True
        self.affirmed[who[0]] = True
        self.revisionRequested[who[0]] = False

    def Acknowledge(self, who, param):
        dvh = self.tradeDVHs[who].session.dealAcknowledge(self.tradeDVHs[who].Latest())
        self.tradeDVHs[who].ModifyExclude(remove = ["K"])
        if who in self.defaultUsers[who[0]]:
            self.tradeDVHs.expectNotification(who, "New", "CancelAcknowledged", dvh = dvh)

    def Release(self, who, param):
        self.tradeDVHs.expectNotification(who, "New", "Released", \
            dvh = self.tradeDVHs[who].session.dealRelease(self.tradeDVHs[who].Latest()))
        self.tradeDVHs[who].ModifyExclude(remove = ["R"])
        self.tradeDVHs.ModifyExcludeSide(who, add = ["SPB"])

    def RejectDK(self, who, param):
        self.tradeDVHs[who].Add(self.tradeDVHs[who].session.dealRejectDK(self.tradeDVHs[who].Latest()), newState = SWDS_Terminated)
        self.tradeDVHs[who].ModifyExclude(remove = ["JD"])
        if self.pickedUp[who[0]]:
            self.pickedUp[who[0]] = False
            if not self.Withdrawn:
                self.tradeDVHs[who].ModifyExclude(remove = ["C"])
            self.tradeDVHs[who].ModifyExclude(remove = ["RR"])
            self.tradeDVHs.expectNotification(who, "New", "Rejected")
        else:
            self.tradeDVHs[who].ModifyExclude(remove = ["P"])
        self.tradeDVHs.expectNotification("K1", "", "Withdrawn", newState = SWDS_Withdrawn)
        if not self.rejected[cpty[who[0]]]:
            if self.pickedUp[cpty[who[0]]]:
                self.tradeDVHs.expectNotification(self.DefCpty(who), "New", "Pending", newState = SWDS_AwaitingBrokerAction)
                if not self.revisionRequested[cpty[who[0]]] and not self.revisionRequested[who[0]]:
                    if self.accepted[cpty[who[0]]]:
                        self.tradeDVHs[self.DefCpty(who)].ModifyExclude(add = ["RR", "JD"])
                    else:
                        self.tradeDVHs[self.DefCpty(who)].ModifyExclude(remove = ["C"])
            else:
                self.tradeDVHs.expectNotification(self.DefCpty(who), "New", "Pending", newState = SWDS_PendingBrokeredDeal)
            self.Withdrawn = True
        self.rejected[who[0]] = True
        self.lastRejection[who[0]] = 'reject'
        self.allRejReasons[who[0]].append('by pyapi notifications')

    def RequestRevision(self, who, param):
        self.tradeDVHs[who].Add(self.tradeDVHs[who].session.dealRequestRevision(self.tradeDVHs[who].Latest()))
        self.tradeDVHs.expectNotification("K1", "", "Withdrawn", newState = SWDS_Withdrawn)
        if not self.Withdrawn:
            self.tradeDVHs[who].ModifyExclude(remove = ["C"])
        if not self.rejected[cpty[who[0]]]:
            if self.pickedUp[cpty[who[0]]]:
                self.tradeDVHs.expectNotification(self.DefCpty(who), "New", "Pending", newState = SWDS_AwaitingBrokerAction)
                if not self.revisionRequested[cpty[who[0]]] and not self.revisionRequested[who[0]]:
                    if not self.accepted[cpty[who[0]]]:
                        self.tradeDVHs[self.DefCpty(who)].ModifyExclude(remove = ["C"])
                    else:
                        self.tradeDVHs[self.DefCpty(who)].ModifyExclude(add = ["RR", "JD"])
            elif self.everPickedUp[cpty[who[0]]]:
                self.tradeDVHs.expectNotification(self.DefCpty(who), "New", "Pending", newState = SWDS_IncomingTransfer)
            else:
                self.tradeDVHs.expectNotification(self.DefCpty(who), "New", "Pending", newState = SWDS_PendingBrokeredDeal)
        self.Withdrawn = True
        self.revisionRequested[who[0]] = True
        self.lastRejection[who[0]] = 'request_revision'
        self.allRejReasons[who[0]].append('Pyapi asks you revise this')

    def Transfer(self, who, param):
        if len(param):
            whoTo = param[0]
        else:
            whoTo = txfrrecip[who]
        dvhin = self.tradeDVHs[who].Latest()
        dvhout = self.tradeDVHs[who].session.dealTransfer(dvhin, toRecips = self.users[whoTo])
        # BUG Returns wrong dvh!
        self.tradeDVHs[who].Add(dvhout)
        if who not in self.defaultUsers[who[0]]:
            # Supertransfer
            if self.awaitingAcknowledgement[whoTo]:
                self.tradeDVHs.expectNotification(who, None, "ForceAcknowledge")
                self.tradeDVHs[whoTo].ModifyExclude(remove = ["K"])
                self.awaitingAcknowledgement[whoTo] = False
            if self.pickedUp[who[0]]:
                self.tradeDVHs[self.DefUser(who)].ModifyExclude(add = ["K"])
                self.awaitingAcknowledgement[self.DefUser(who)] = True
                for u in self.awaitingAcknowledgement.keys():
                    if self.awaitingAcknowledgement[u]:
                        self.tradeDVHs.expectNotification(u, None, None, newState = SWDS_AwaitingAcknowledgement)
            else:
                # BUG!!!
                self.tradeDVHs.expectNotification(self.DefUser(who), None, None, newState = SWDS_PendingDirectDealWithMe)
                #self.tradeDVHs.expectNotification(self.DefUser(who), None, None, newState = SWDS_Terminated)
        if self.everPickedUp[who[0]]:
            self.tradeDVHs.expectNotification(who, None, "Transferred")
            if not self.accepted[who[0]]:
                self.tradeDVHs[self.DefUser(who)].ModifyExclude(remove = ["JD"])
        elif not self.isPreAccepted:
            self.tradeDVHs[self.DefUser(who)].ModifyExclude(remove = ["JD"])
            self.tradeDVHs[whoTo].ModifyExclude(add = ["JD"])
        if self.dealDone:
            self.tradeDVHs[self.DefUser(who)].ModifyExclude(remove = ["R"])
        elif not self.accepted[who[0]] and self.everPickedUp[who[0]]:
            self.tradeDVHs[self.DefUser(who)].ModifyExclude(remove = ["C", "RR"])
        elif self.pickedUp[who[0]]:
            if self.dealAccepted:
                if self.lastToAffirm == who[0]:
                    self.tradeDVHs[self.DefUser(who)].ModifyExclude(remove = ["L"])
                else:
                    self.tradeDVHs[self.DefUser(who)].ModifyExclude(remove = ["A"])
        else:
            self.tradeDVHs[self.DefUser(who)].ModifyExclude(remove = ["P"])
        self.pickedUp[who[0]] = False
        self.defaultUsers[who[0]] = [whoTo]
        self.tradeDVHs[whoTo].ModifyExclude(add = ["P"])
        self.tradeDVHs[whoTo].contractStates = copy.deepcopy(self.tradeDVHs[who].contractStates)
        self.tradeDVHs[whoTo].mySide = self.tradeDVHs[who].mySide
        if self.dealDone:
            self.tradeDVHs.expectNotification(whoTo, None, "Done", newState = SWDS_IncomingTransfer)
        elif not self.everPickedUp[who[0]]:
            self.tradeDVHs.expectNotification(whoTo, None, "Pending", newState = SWDS_PendingBrokeredDeal)
        else:
            self.tradeDVHs.expectNotification(whoTo, None, "Pending", newState = SWDS_IncomingTransfer)

class PrimeBrokerDealEngine(DealEngine):

    def __init__(self, users, withdrawStep=None, isLogoutLogin=False, dealId=None):
        dealXml = LoadTradeXml('sample_trades/valid/swdml/3.0/SingleCurrencyInterestRateSwap/Notifications_IRS_3_0.xml.swdml.xml')
        self.dealXml = ModifyTradeXml(dealXml, partyA = users["A1"], partyB = users["B1"], primeBroker = users["P1"])

        self.users = users
        self.isLogoutLogin = isLogoutLogin
        self.dealId = dealId
        self.defaultUsers = PerSide({ "A" : ["A1"], "B" : ["B1"], "P" : ["P1"]})

        self.tradeDVHs = Trade({
            "A1" : DVHs(users["A1"]),
            "B1" : DVHs(users["B1"]),
            "P1" : DVHs(users["P1"]),
            "D1" : DVHs(users["D1"]),
            "E1" : DVHs(users["E1"]),
        })
        self.tradeDVHs.startNewMajor(contractState="PrimeBrokered")

        self.tradeNewDVHs = Trade({
            "A1" : DVHs(users["A1"]),
            "B1" : DVHs(users["B1"]),
        })
        self.tradeNewDVHs.startNewMajor(contractState="New-PrimeBrokered")

        self.tradeNewPrimeDVHs = PerSide({
            "A" : Trade({ "P1" : DVHs(users["P1"])}),
            "B" : Trade({ "P1" : DVHs(users["P1"])}),
        })
        self.tradeNewPrimeDVHs["A"].startNewMajor(contractState="New-PrimeBrokered")
        self.tradeNewPrimeDVHs["B"].startNewMajor(contractState="New-PrimeBrokered")

        self.dvhSets = DVHSets(dvhSets = [self.tradeDVHs["A1"], self.tradeNewDVHs["A1"], self.tradeDVHs["B1"], self.tradeNewDVHs["B1"],
            self.tradeDVHs["P1"], self.tradeNewPrimeDVHs["A"]["P1"], self.tradeNewPrimeDVHs["B"]["P1"]])

        for user in users:
            if user not in self.tradeDVHs:
                self.tradeDVHs[user] = DVHs(users[user])
                self.dvhSets.Add(self.tradeDVHs[user])
            if user[0] != "P":
                if user not in self.tradeNewDVHs:
                    self.tradeNewDVHs[user] = DVHs(users[user])
                    self.dvhSets.Add(self.tradeNewDVHs[user])

        if self.tradeDVHs.IsSingleSided("A") or self.tradeDVHs.IsSingleSided("B"):
            self.dealXml = SetValue(self.dealXml, 'swManualConfirmationRequired', 'true')

        self.action_codes = {
            "PAA"   : self.PrimeAffirmAgainstA,
            "PAB"   : self.PrimeAffirmAgainstB,
            "PC"    : self.PrimeAccept,
            "PCA"   : self.PrimeAcceptAffirm,
            "PJ"    : self.PrimeReject,
            "PP"    : self.PrimePickup,
            "PRA"   : self.PrimeReleaseAgainstA,
            "PRB"   : self.PrimeReleaseAgainstB,
            "PRR"   : self.PrimeRequestRevision,
        }

        self.what_codes = {
            "A"     : self.Affirm,
            "AC"    : self.AffirmWithChanges,
            "AN"    : self.AffirmNew,
            "CNPB"  : self.ContinueWithoutPrime,
            "GAD"   : self.GetActiveDeals,
            "P"     : self.Pickup,
            "PN"    : self.PickupNew,
            "L"     : self.Pull,
            "RN"    : self.Release,
            "W"     : self.Withdraw,
            "K"     : self.Acknowledge,
            "LI"    : self.Login,
            "LO"    : self.Logout,
            "S"     : self.SubmitNewPrimeBrokerDeal,
            "SD"    : self.SubmitDraftNewPrimeBrokerDeal,
            "DD"    : self.DeleteDraft,
            "DU"    : self.DraftUpdate,
            "T"     : self.Transfer,
        }

    # Helper functions
    def SubmitNewPrimeBrokerDeal(self, who, param):
        self.StartNewMajorVersion(contractState="PrimeBrokered", dealId=self.dealId)
        del self.agreed["P"] # PB doesn't need affirm tracking here (all(agreed) means RR is allowed)
        del self.agreed["D"]
        del self.agreed["E"]
        self.originator = who[0]
        self.InControl = cpty[who[0]]
        self.pickedUp[who[0]] = True
        self.everPickedUp[who[0]] = True
        self.agreed[who[0]] = True
        self.lastToAffirm = who[0]
        if not self.dealId:
            self.dealXml = ModifyTradeXml(self.dealXml, partyA = self.users["A1"], partyB = self.users["B1"], primeBroker = self.users["P1"])
            dvh = self.users[who].submitNewPrimeBrokerDeal(self.users["B1"], self.users["P1"], self.dealXml)
        else:
            dvh = self.users[who].latestDVHFromAppId(self.dealId)
            self.dealXml = self.users[who].DealGetSWDML(SWML_RECOMMENDED, dvh)
            self.dealXml = ModifyTradeXml(self.dealXml, partyA = self.users["A1"], partyB = self.users["B1"], primeBroker = self.users["P1"])
            dvh = self.users[who].submitPrimeBrokerAmendment(dvh, self.users["B1"] if who == "A1" else self.users["A1"], self.users["P1"], self.dealXml)
            self.amendToPB = True

        self.tradeDVHs.expectNotification(who, "PrimeBrokered", "Sent", dvh = dvh)
        self.tradeDVHs[who].ModifyExclude(add = ["L", "W", "M"])

        self.dealId = self.users[who].participant.dvh2DealId[self.tradeDVHs[who].Latest()]

        if self.users[self.DefCpty(who)].logged_in:
            self.tradeDVHs.expectNotification(self.DefCpty(who), "PrimeBrokered", "Pending", newState = SWDS_PendingDirectDealWithMe, dealId = self.dealId)
        self.tradeDVHs[self.DefCpty(who)].ModifyExclude(add = ["J", "P", "M"])

        if self.tradeDVHs.IsSingleSided(cpty[who[0]]):
            self.tradeDVHs.expectNotification(who, "PrimeBrokered", "Pending", newState = SWDS_AwaitingCptyAction, dealId = self.dealId)
            self.tradeDVHs.expectNotification(who, "PrimeBrokered", "Pending", newState = SWDS_PrimeBrokerAgreed, dealId = self.dealId)
            self.tradeDVHs.expectNotification(who, "PrimeBrokered", "PrimaryAgree", dealId = self.dealId)
            self.pickedUp[cpty[who[0]]] = True
            self.everPickedUp[cpty[who[0]]] = True
            self.agreed[cpty[who[0]]] = True
            self.tradeDVHs[who].ModifyExclude(remove = ["L"])

        if self.users["P1"].logged_in:
            self.tradeDVHs.expectNotification("P1", "PrimeBrokered", "Pending", newState = SWDS_PendingDirectDealWithMe)
            if self.tradeDVHs.IsSingleSided("B"):
                self.tradeDVHs.expectNotification("P1", "PrimeBrokered", "Pending", newState = SWDS_PendingDirectDealWithMe)
                self.tradeDVHs.expectNotification("P1", "PrimeBrokered", "Pending", newState = SWDS_PendingDirectDealWithMe)

        self.tradeDVHs["P1"].ModifyExclude(add = ["P", "J", "M"])

        self.pickedUpNew = PerSide({ "A" : False, "B" : False, "P" : False})
        self.continuedWithoutPrimeBroker = False
        self.revisionPending = False
        self.primeBrokerRejected = False

        self.dvhSets.performEnabledChecks()

    def SubmitDraftNewPrimeBrokerDeal(self, who, param):
        self.StartNewMajorVersion("PrimeBrokered")
        del self.agreed["P"] # PB doesn't need affirm tracking here (all(agreed) means RR is allowed)
        del self.agreed["D"]
        del self.agreed["E"]
        assert who == "A1"
        if len(param) > 2 and param[2] == "U":
            recipient = None
            primeBroker = None
        else:
            recipient = self.users["B1"]
            primeBroker = self.users["P1"]

        self.unaddressed = True if not recipient or not primeBroker else False

        if self.tradeDVHs.IsSingleSided(cpty[who[0]]):
            manualConf = 'true' if not getattr(self, 'unaddressed', False) else 'false'
            self.dealXml = SetValue(self.dealXml, 'swManualConfirmationRequired', manualConf)

        dvh = self.users[who].submitNewPrimeBrokerDeal(recipient, primeBroker, self.dealXml, draft=True)
        self.tradeDVHs[who].Add(dvh, majorVer = 1, newStateStr = "Pending", contractState = "PrimeBrokered", privateVer = 1)
        logger.info("saved draft trade dvh:" + self.tradeDVHs[who].Latest())
        self.dealId = self.tradeDVHs[who].session.participant.dvh2DealId[self.tradeDVHs[who].Latest()]

        self.tradeDVHs[who].ModifyExclude(add = ["A", "DD", "DU"])
        # Users pickup implied by their submission
        self.InControl = who[0]
        self.lastToAffirm = None
        self.pickedUp[who[0]] = True
        self.everPickedUp[who[0]] = True
        self.agreed[who[0]] = False
        self.drafting = who[0]

        self.pickedUpNew = PerSide({ "A" : False, "B" : False, "P" : False})
        self.continuedWithoutPrimeBroker = False
        self.revisionPending = False
        self.primeBrokerRejected = False

        self.dvhSets.performEnabledChecks()

    def DraftUpdate(self, who, param):
        ### Update (R, P)
        ### R recipient, P primebroker (U - unaddress)
        assert self.drafting == who[0]
        if len(param):
            if param[0] == 'U':
                recip = None
                pb = None
                self.unaddressed = who[0]
            else:
                # readdress
                recip = self.tradeDVHs[param[0]].session
                self.tradeDVHs[who].cpty = recip
                self.setCptys(('A', param[0][0] if len(param[0]) else param[0]))
                pb = self.tradeDVHs[param[1]].session
                self.defaultUsers["P"] = [param[1]]
                self.unaddressed = False
                self.dealXml = ModifyTradeXml(self.dealXml, partyA = self.tradeDVHs[who].session, partyB = recip, primeBroker = pb)
        else:
            recip = self.tradeDVHs[self.DefCpty(who)].session
            pb = self.tradeDVHs[self.DefUser("P1")].session
        self.tradeDVHs[who].Add(self.tradeDVHs[who].session.amendDraftPrimeBroker(self.tradeDVHs[who].Latest(), recip, pb, self.dealXml))
        if getattr(self, 'drafting', False) and self.isLogoutLogin:
            self.dvhSets.checkConsistent = False

    def Transfer(self, who, param):
        if len(param):
            whoTo = param[0].split("+")
        else:
            whoTo = [ txfrrecip[who], ]
        self.tradeDVHs[who].Add(self.tradeDVHs[who].session.dealTransfer(self.tradeDVHs[who].Latest(), toRecips =TransferRecipient(UserId=[self.users[u].userName for u in whoTo])))
        if who not in self.defaultUsers[who[0]]:
            # Supertransfer
            if self.awaitingAcknowledgement[whoTo]:
                self.tradeDVHs.expectNotification(who, None, "ForceAcknowledge")
                self.tradeDVHs[whoTo].ModifyExclude(remove = ["K"])
                self.awaitingAcknowledgement[whoTo] = False
            if self.pickedUp[who[0]]:
                self.tradeDVHs[self.DefUser(who)].ModifyExclude(add = ["K"])
                self.awaitingAcknowledgement[self.DefUser(who)] = True
                for u in self.awaitingAcknowledgement.keys():
                    if self.awaitingAcknowledgement[u]:
                        self.tradeDVHs.expectNotification(u, None, None, newState = SWDS_AwaitingAcknowledgement)
            else:
                # BUG!!!
                self.tradeDVHs.expectNotification(self.DefUser(who), None, None, newState = SWDS_PendingDirectDealWithMe)
                #self.tradeDVHs.expectNotification(self.DefUser(who), None, None, newState = SWDS_Terminated)
        if not getattr(self, 'drafting', False):
            if self.everPickedUp[who[0]]:
                self.tradeDVHs.expectNotification(who, None, "Transferred")
            if self.dealDone:
                self.tradeDVHs[self.DefUser(who)].ModifyExclude(remove = ["R"])
            elif not self.agreed[who[0]] and self.everPickedUp[who[0]]:
                self.tradeDVHs[self.DefUser(who)].ModifyExclude(remove = ["C", "RR"])
            elif self.pickedUp[who[0]]:
                self.tradeDVHs[self.DefUser(who)].ModifyExclude(remove = ["W", "M"]) # will be added by Pickup
                if not self.agreed[cpty[who[0]]] and not getattr(self, "primeBrokerRejected", False):
                    self.tradeDVHs[self.DefUser(who)].ModifyExclude(remove = "L")
            else:
                if getattr(self, "amendToPB", False):
                    self.tradeDVHs.expectNotification(self.DefUser(who), None, "Transferred")
                self.tradeDVHs[self.DefUser(who)].ModifyExclude(remove = ["P", "J", "M"])

        if getattr(self, 'drafting', False):
            assert self.drafting == who[0]
            self.tradeDVHs[self.DefUser(who)].ModifyExclude(remove = ["DD", "DU"])
            if self.pickedUp[who[0]]:
                self.tradeDVHs[self.DefUser(who)].ModifyExclude(remove = ["A"])
                self.dvhSets.checkSWDML = False
                self.dvhSets.checkConsistent = False

        self.pickedUp[who[0]] = False
        self.defaultUsers[who[0]] = whoTo
        for u in whoTo:
            self.tradeDVHs[u].mySide = self.tradeDVHs[self.defaultUsers[who[0]][0]].mySide
            self.tradeDVHs[u].ModifyExclude(add = ["P"])
            self.tradeDVHs[u].contractStates = copy.deepcopy(self.tradeDVHs[who].contractStates)
            if self.dealDone:
                self.tradeDVHs.expectNotification(u, None, "Done", newState = SWDS_IncomingTransfer)
            elif not self.everPickedUp[who[0]]:
                self.tradeDVHs.expectNotification(u, None, "Pending", newState = SWDS_PendingDirectDealWithMe)
                self.tradeDVHs[u].ModifyExclude(add = ["J", "M"])
            else:
                bookingState = "Pending" if not getattr(self, "primeBrokerRejected", False) else "Withdrawn"
                self.tradeDVHs.expectNotification(u, None, bookingState, newState = SWDS_IncomingTransfer)

    def PrimeAffirm(self, who, param, party):
        assert who[0] == "P"
        self.tradeNewPrimeDVHs[party].expectNotification(who, "New-PrimeBrokered", "Done", dvh = self.tradeNewPrimeDVHs[party][who].session.dealAffirm(self.tradeNewPrimeDVHs[party][who].Latest()))
        self.tradeNewPrimeDVHs[party][who].ModifyExclude(add = ["R", "SFC"], remove = ["A", "W"])

        self.tradeNewDVHs.expectNotification(self.DefUser(party), "New-PrimeBrokered", "Done", newState = SWDS_AffirmedDeal if self.pickedUp[party] else SWDS_IncomingTransfer)
        self.tradeNewDVHs.expectNotification(self.DefUser(party), "New-PrimeBrokered", "Done")
        self.tradeNewDVHs[self.DefUser(party)].ModifyExclude(add = ["R", "SFC"], remove = ["W"])

    def PrimeRelease(self, who, param, party):
        assert who[0] == "P"
        dvh = self.tradeNewPrimeDVHs[party][who].session.dealRelease(self.tradeNewPrimeDVHs[party][who].Latest())
        self.tradeNewPrimeDVHs[party].expectNotification(who, "New-PrimeBrokered", "Released", dvh = dvh)
        self.tradeNewPrimeDVHs[party][who].ModifyExclude(add = ["SPB"], remove = ["R", "M"])

    def PrimeRequestRevision(self, who, param):
        self.tradeDVHs[who].Add(self.tradeDVHs[who].session.dealRequestRevision(self.tradeDVHs[who].Latest()))
        self.revisionPending = True
        self.tradeDVHs[who].ModifyExclude(remove = ["RR"])
        self.tradeDVHs.expectNotification(self.DefUser(self.originator), "PrimeBrokered", "Pending", newState = SWDS_AwaitingMyAction)
        # PB Agreed - is this a bug?, shouldn't this be AwaitingCptyAction???
        self.tradeDVHs.expectNotification(self.DefUser(cpty[self.originator]), "PrimeBrokered", "Pending", newState = SWDS_PrimeBrokerAgreed)
        for u in ["A", "B", "P"]:
            self.tradeDVHs.expectNotification(self.DefUser(u), "PrimeBrokered", "RequestRevision")

        for u in ["A", "B"]:
            self.agreed[u] = False
        self.tradeDVHs[self.DefUser(self.originator)].ModifyExclude(add = ["A"])
        self.InControl = self.originator

    # Engine Functions
    def Pickup(self, who, param):
        def onInControl():
            if self.primeBrokerRejected:
                self.tradeDVHs.expectNotification(self.DefCpty(who), "PrimeBrokered", "Withdrawn", newState = SWDS_ContinueWithNoPrimeBroker)
                return True
        transferPickup = self.everPickedUp[who[0]] and not self.pickedUp[who[0]]
        super(PrimeBrokerDealEngine, self).Pickup(who, param, onInControl=onInControl)

        if transferPickup and self.tradeDVHs.IsSingleSided(cpty[who[0]]) and not getattr(self, 'drafting', False):
            self.tradeDVHs[who].ModifyExclude(add = ["W"], remove = ["L"])
            # BUG - the person who the deal was transferred from can suddenly start chatting too
            self.tradeDVHs[who[0] + "1"].ModifyExclude(add = ["M"])
            self.removeMOnWithdraw = True

        if self.pickedUp["P"]:
            self.tradeDVHs.expectNotification("P1", "PrimeBrokered", "Pending", newState = SWDS_PrimeBrokerAgreementPending)
        else:
            if not self.primeBrokerRejected:
                if not transferPickup:
                    self.tradeDVHs.expectNotification(self.DefUser("P1"), "PrimeBrokered", "Pending", newState = SWDS_PendingDirectDealWithMe)
            else:
                if not transferPickup:
                    self.tradeDVHs[who].ModifyExclude(remove = ["A"])
                else:
                    # BUG - the person who the deal was transferred from can suddenly start chatting too
                    if not self.tradeDVHs.IsSingleSided(cpty[who[0]]):
                        self.tradeDVHs[who[0] + "1"].ModifyExclude(add = ["M"])
                        self.removeMOnWithdraw = True

        self.affirmedAfterCptyPU = False

    def PrimePickup(self, who, param):
        self.tradeDVHs.expectNotification(who, "PrimeBrokered", "PickedUp", dvh = self.tradeDVHs[who].session.dealPickup(self.tradeDVHs[who].Latest()))
        self.pickedUp[who[0]] = True
        self.tradeDVHs[who].ModifyExclude(add = ["C"], remove = ["P"]) # BUG 28488 "J" - Don't remove reject
        if all(self.agreed.values()):
            # all agreed - so we can request revision now
            self.tradeDVHs[self.DefUser(who[0])].ModifyExclude(add = ["RR"])
        self.lastState = []
        for party in itertools.chain(*[self.defaultUsers[s] for s in ("A", cpty["A"])]):
            if self.pickedUp[party[0]]:
                if self.agreed[party[0]]:
                    if self.agreed[cpty[party[0]]]:
                        self.tradeDVHs.expectNotification(party, "PrimeBrokered", "Pending", newState = SWDS_PrimeBrokerAgreed)
                    elif self.pickedUp[cpty[party[0]]]:
                        self.tradeDVHs.expectNotification(party, "PrimeBrokered", "Pending", newState = SWDS_AwaitingCptyAction)
                    else:
                        self.tradeDVHs.expectNotification(party, "PrimeBrokered", "Pending", newState = SWDS_PendingDirectDealWithCpty)
                else:
                    if self.InControl == party[0]:
                        if self.pickedUp[cpty[party[0]]]:
                            self.tradeDVHs.expectNotification(party, "PrimeBrokered", "Pending", newState = SWDS_AwaitingMyAction)
                        else:
                            self.tradeDVHs.expectNotification(party, "PrimeBrokered", "Pending", newState = SWDS_PendingDirectDealWithCptyPulled)
                    else:
                        self.tradeDVHs.expectNotification(party, "PrimeBrokered", "Pending", newState = SWDS_AwaitingCptyAction)
            else:
                if not self.everPickedUp[party[0]]:
                    self.tradeDVHs.expectNotification(party, "PrimeBrokered", "Pending", newState = SWDS_PendingDirectDealWithMe)
                else:
                    self.tradeDVHs.expectNotification(party, "PrimeBrokered", "Pending", newState = SWDS_IncomingTransfer)

    def PickupNew(self, who, param):
        transferPickup = self.everPickedUp[who[0]] and not self.pickedUp[who[0]]
        cs = "New" if self.continuedWithoutPrimeBroker else "New-PrimeBrokered"
        self.tradeNewDVHs.expectNotification(who, cs, "PickedUp" if not transferPickup else "TransferPickUp", dvh = self.tradeNewDVHs[who].session.dealPickup(self.tradeNewDVHs[who].Latest()))
        self.pickedUp[who[0]] = True
        self.pickedUpNew[who[0]] = True
        if self.continuedWithoutPrimeBroker:
            self.tradeNewDVHs[who].ModifyExclude(add = ["A", "W"], remove = ["P", "J"])
        else:
            for party in self.defaultUsers[who[0]]:
                if party != who and self.agreed[who[0]]:
                    self.tradeNewDVHs.expectNotification(party, cs, "Done", newState = SWDS_Terminated)
                    self.tradeNewDVHs[party].ModifyExclude(remove = ["P", "R", "M"])
            self.tradeNewDVHs[who].ModifyExclude(remove = ["P"])

        if not transferPickup:
            self.tradeNewDVHs.expectNotification(self.DefCpty(who), cs, "Pending", newState = SWDS_AwaitingCptyAction)

    def PrimeAffirmAgainstA(self, who, param, party="A"):
        self.PrimeAffirm(who, param, party="A")

    def PrimeAffirmAgainstB(self, who, param):
        self.PrimeAffirm(who, param, party="B")

    def Affirm(self, who, param, withChanges=False):
        kwargs = {}
        if withChanges:
            new_notional = randint(10**6, 10**8)
            for node in EvalXPath(self.dealXml, '//fpml:notionalStepSchedule/fpml:initialValue'):
                node.text = str(new_notional)
            kwargs['deal'] = self.dealXml
            if self.agreed[cpty[who[0]]]:
                self.tradeDVHs[self.DefCpty(who)].ModifyExclude(remove = ["L"])
                self.agreed[cpty[who[0]]] = False
        dvh = self.tradeDVHs[who].session.dealAffirm(self.tradeDVHs[who].Latest(), **kwargs)

        self.tradeDVHs[who].ModifyExclude(remove = ["A"])
        if self.agreed[cpty[who[0]]]:
            self.revisionPending = False # both sides agreed - revision no longer pending
            if self.pickedUp["P"]:
                # PB picked up and all agreed now - so we can request revision
                self.tradeDVHs["P1"].ModifyExclude(add = ["RR"])
            for u in self.defaultUsers[cpty[who[0]]]:
                if self.lastToAffirm == u[0] and self.InControl == cpty[u[0]] and self.pickedUp[u[0]]:
                    self.tradeDVHs[u].ModifyExclude(remove = ["L"])
            self.tradeDVHs.expectNotification(who, "PrimeBrokered", "PrimaryAgree", dvh = dvh)
            self.tradeDVHs.expectNotification(self.defaultUsers[cpty[who[0]]][0], "PrimeBrokered", "PrimaryAgree")
            for p in itertools.chain(*[self.defaultUsers[s] for s in (who[0], cpty[who[0]])]):
                if self.pickedUp[p[0]]:
                    self.tradeDVHs.expectNotification(p, "PrimeBrokered", "Pending", newState = SWDS_PrimeBrokerAgreed, dvh = (dvh if p==who else None))
                else:
                    self.tradeDVHs.expectNotification(p, "PrimeBrokered", "Pending", newState = SWDS_IncomingTransfer)
            if self.pickedUp["P"]:
                self.tradeDVHs.expectNotification("P1", "PrimeBrokered", "Pending", newState = SWDS_PrimeBrokerAgreed)
                self.tradeDVHs.expectNotification("P1", "PrimeBrokered", "PrimaryAgree")
            else:
                self.tradeDVHs.expectNotification(self.DefUser("P"), "PrimeBrokered", "Pending", newState = SWDS_PendingDirectDealWithMe)
        else:
            self.InControl = cpty[who[0]]
            self.tradeDVHs[who].ModifyExclude(add = ["L"])
            self.tradeDVHs.expectNotification(who, "PrimeBrokered", "Affirm" if not getattr(self, "drafting", False) else "Sent", dvh=dvh)
            if self.pickedUp[cpty[who[0]]]:
                if self.affirmedAfterCptyPU is not None:
                    # None means after Pull being done after Pickup, when apparently the behaviour is normal
                    self.affirmedAfterCptyPU = True
                self.tradeDVHs[self.DefCpty(who)].ModifyExclude(add = ["A"])
                self.tradeDVHs.expectNotification(self.DefCpty(who), "PrimeBrokered", "CptyAffirm")
            else:
                self.affirmedAfterCptyPU = False
                self.tradeDVHs.expectNotification(self.DefCpty(who), "PrimeBrokered", "Pending", newState = SWDS_PendingDirectDealWithMe)
            if self.pickedUp[cpty[who[0]]]:
                self.tradeDVHs.expectNotification(self.DefCpty(who), "PrimeBrokered", "Pending", newState = SWDS_AwaitingMyAction)
            if self.revisionPending:
                self.tradeDVHs.expectNotification("P1", "PrimeBrokered", "Pending", newState = SWDS_PrimeBrokerRevisionPending)
                # FIXME Bug 40900 - this should arrive only once
                self.tradeDVHs.expectNotification("P1", "PrimeBrokered", "Pending", newState = SWDS_PrimeBrokerRevisionPending)
            elif self.pickedUp["P"]:
                self.tradeDVHs.expectNotification("P1", "PrimeBrokered", "Pending", newState = SWDS_PrimeBrokerAgreementPending)
                # FIXME Bug 40900 - this should arrive only once
                self.tradeDVHs.expectNotification("P1", "PrimeBrokered", "Pending", newState = SWDS_PrimeBrokerAgreementPending)
            else:
                self.tradeDVHs.expectNotification(self.DefUser("P"), "PrimeBrokered", "Pending", newState = SWDS_PendingDirectDealWithMe)
                # FIXME Bug 40900 - this should arrive only once
                if not getattr(self, "drafting", False):
                    self.tradeDVHs.expectNotification("P1", "PrimeBrokered", "Pending", newState = SWDS_PendingDirectDealWithMe)

        self.agreed[who[0]] = True
        self.lastToAffirm = who[0]
        if getattr(self, "drafting", False):
            assert self.drafting == who[0]

            if self.tradeDVHs.IsSingleSided("B"):
                self.tradeDVHs.expectNotification(who, "PrimeBrokered", "Pending", newState = SWDS_AwaitingCptyAction, dealId = self.dealId)
                self.tradeDVHs.expectNotification(who, "PrimeBrokered", "Pending", newState = SWDS_PrimeBrokerAgreed, dealId = self.dealId)
                self.tradeDVHs.expectNotification(who, "PrimeBrokered", "PrimaryAgree", dealId = self.dealId)
                self.pickedUp["B"] = True
                self.everPickedUp["B"] = True
                self.agreed["B"] = True
                self.tradeDVHs[who].ModifyExclude(remove = ["L"])

                self.tradeDVHs.expectNotification("P1", "PrimeBrokered", "Pending", newState = SWDS_PendingDirectDealWithMe)
                # FIXME Bug 40900 - this should arrive only once
                self.tradeDVHs.expectNotification("P1", "PrimeBrokered", "Pending", newState = SWDS_PendingDirectDealWithMe)

            self.tradeDVHs[who].ModifyExclude(add = ["W", "M"], remove = ["DD", "DU"])
            self.tradeDVHs["B1"].ModifyExclude(add = ["J", "P", "M"])
            self.tradeDVHs["P1"].ModifyExclude(add = ["P", "J", "M"])
            self.drafting = None
            self.dvhSets.checkConsistent = False
            self.dvhSets.checkSWDML = False

    def AffirmWithChanges(self, who, param):
        self.Affirm(who, param, withChanges=True)

    def AffirmNew(self, who, param):
        self.tradeNewDVHs.expectNotification(who, "New", "Done", dvh = self.tradeNewDVHs[who].session.dealAffirm(self.tradeNewDVHs[who].Latest()))
        self.tradeNewDVHs[who].ModifyExclude(add = ["R", "SFC"], remove = ["A", "W"])
        self.tradeNewDVHs.expectNotification(self.DefCpty(who), "New", "Done")
        self.tradeNewDVHs.expectNotification(self.DefCpty(who), "New", "Done", newState = SWDS_AffirmedDeal)
        self.tradeNewDVHs[self.DefCpty(who)].ModifyExclude(add = ["R", "SFC"], remove = ["L", "W"])

    def PrimeReject(self, who, param):
        # Prime brokers can reject before or after pickup
        self.tradeDVHs[who].Add(self.tradeDVHs[who].session.dealReject(self.tradeDVHs[who].Latest()))
        if self.pickedUp["P"]:
            self.pickedUp["P"] = False
            self.tradeDVHs[who].ModifyExclude(remove = ["C", "J", "M"])
            if all(self.agreed.values()):
                # picked up and agreed - RR was possible
                self.tradeDVHs[who].ModifyExclude(remove = ["RR"])
            self.tradeDVHs.expectNotification(who, "PrimeBrokered", "Rejected")
        else:
            self.tradeDVHs[who].ModifyExclude(remove = ["P", "J", "M"])

        self.tradeDVHs.expectNotification(self.DefUser(self.originator), "PrimeBrokered", "Withdrawn", newState = SWDS_ContinueWithNoPrimeBroker)
        for who in [self.DefUser(s) for s in ["A", "B"] ]:
            if self.agreed[who[0]] and not self.agreed[cpty[who[0]]] and self.pickedUp[who[0]]:
                self.tradeDVHs[who].ModifyExclude(remove = ["L"])
        if self.pickedUp[cpty[self.originator]]:
            self.tradeDVHs.expectNotification(self.DefUser(cpty[self.originator]), "PrimeBrokered", "Withdrawn", newState = SWDS_AwaitingCptyAction)
            self.tradeDVHs[self.DefUser(cpty[self.originator])].ModifyExclude(remove = ["A"])
        else:
            self.tradeDVHs.expectNotification(self.DefUser(cpty[self.originator]), "PrimeBrokered", "Withdrawn", newState = SWDS_PendingDirectDealWithMe)

            # B can still Pickup after the PJ has rejected
        self.primeBrokerRejected = True


    def Withdraw(self, who, param):
        super(PrimeBrokerDealEngine, self).Withdraw(who, param)

        if getattr(self, "removeMOnWithdraw", False):
            self.tradeDVHs["A1"].ModifyExclude(remove = ["M"])

        if self.originator == "B" and not self.everPickedUp["A"]:
            # Interesting corner case - bug 11334 requires that you should be able to
            # update Widthdrawn trades, but equally you cannot update not-picked up trades
            # But withdrawn before pickup trades fail updates...
            for u in self.defaultUsers["A"]:
                self.tradeDVHs[u].ModifyExclude(remove = ["P", "J"])

        if self.pickedUp["P"]:
            self.tradeDVHs.expectNotification("P1", "PrimeBrokered", "Withdrawn", newState = SWDS_AwaitingAcknowledgement)
            self.tradeDVHs.expectNotification("P1", "PrimeBrokered", "Cancelled")
            self.tradeDVHs["P1"].ModifyExclude(add = ["K"], remove = ["J", "M", "C"])
        elif not self.primeBrokerRejected:
            self.tradeDVHs.expectNotification("P1", "PrimeBrokered", "Withdrawn", newState = SWDS_Terminated, dealId = self.dealId, privateVer = 0)
            self.tradeDVHs["P1"].ModifyExclude(remove = ["P", "J", "M"])

    def ContinueWithoutPrime(self, who, param):
        cptySingleSided = self.tradeDVHs.IsSingleSided(cpty[who[0]])
        self.tradeNewDVHs.resetContractState()
        self.tradeNewDVHs.expectNotification(who, "New", "Sent" if not cptySingleSided else "Done", dvh = self.tradeDVHs[who].session.dealContinueWithNoPrimeBroker(self.tradeDVHs[who].Latest()))
        self.tradeNewDVHs.expectNotification(who, "New", "Pending" if not cptySingleSided else "Done", newState = SWDS_PendingDirectDealWithCpty if not cptySingleSided else SWDS_AffirmedDeal)
        if cptySingleSided:
            self.tradeNewDVHs.expectNotification(who, "New", "Sent")

        self.tradeNewDVHs[who].ModifyExclude(add = ["M"])
        if cptySingleSided:
            self.tradeNewDVHs[who].ModifyExclude(add = ["R", "SFC"]) # SFC is bogus. Admin doesn't let me create CHs
        else:
            self.tradeNewDVHs[who].ModifyExclude(add = ["L", "W"])
        self.tradeDVHs[who].ModifyExclude(remove = ["W", "M"])
        self.tradeDVHs.expectNotification(who, "PrimeBrokered", "Withdrawn")
        if not cptySingleSided:
            expectedDealState = SWDS_AwaitingAcknowledgement if self.pickedUp[cpty[who[0]]] else SWDS_Terminated
            self.tradeDVHs.expectNotification(self.DefCpty(who), "PrimeBrokered", "Withdrawn", newState = expectedDealState)
            if self.pickedUp[cpty[who[0]]]:
                self.tradeDVHs[self.DefCpty(who)].ModifyExclude(add = ["K"])
                self.tradeDVHs.expectNotification(self.DefCpty(who), "PrimeBrokered", "Cancelled")
                self.tradeDVHs[self.DefCpty(who)].ModifyExclude(remove = ["W", "M"])
            else:
                self.tradeDVHs[self.DefUser("B")].ModifyExclude(remove = ["J", "P", "M"])
            self.tradeNewDVHs.expectNotification(self.DefCpty(who), "New", "Pending", newState = SWDS_PendingDirectDealWithMe)
            self.tradeNewDVHs[self.DefCpty(who)].ModifyExclude(add = ["P", "J", "M"])

        if getattr(self, "removeMOnWithdraw", False):
            self.tradeDVHs["A1"].ModifyExclude(remove = ["M"])
            if not cptySingleSided:
                self.tradeDVHs["A2"].ModifyExclude(remove = ["L"])
        self.continuedWithoutPrimeBroker = True

    def PrimeAccept(self, who, param):
        self.tradeDVHs.expectNotification(who, "PrimeBrokered", "Done", dvh = self.tradeDVHs[who].session.dealAccept(self.tradeDVHs[who].Latest()))
        self.tradeDVHs.expectNotification(who, "PrimeBrokered", "Released", newState = SWDS_Released)
        self.tradeDVHs.expectNotification(who, "PrimeBrokered", "Released", dvh = self.tradeDVHs[who].Latest())
        self.tradeDVHs[who].ModifyExclude(add = ["SPB", "SFC"], remove = ["C", "RR", "J", "M"]) # BUG 28488

        for party in [self.DefUser(s) for s in ["A", "B"] ]:
            self.tradeDVHs.expectNotification(party, "PrimeBrokered", "Done", newState = SWDS_AffirmedDeal if self.pickedUp[party[0]] else SWDS_IncomingTransfer)
            self.tradeDVHs.expectNotification(party, "PrimeBrokered", "Done", dvh = self.tradeDVHs[party].Latest())
            if self.pickedUp[party[0]]:
                self.tradeDVHs.expectNotification(party, "PrimeBrokered", "Released", newState = SWDS_Released)
            else:
                self.tradeDVHs.expectNotification(party, "PrimeBrokered", "Done", newState = SWDS_Terminated)
            self.tradeDVHs.expectNotification(party, "PrimeBrokered", "Released")
            self.tradeDVHs[party].ModifyExclude(add = ["SPB", "SFC"])
            if self.pickedUp[party[0]]:
                self.tradeDVHs[party].ModifyExclude(remove = ["M", "W"])
            else:
                self.dvhSets.checkConsistent = False # BUG: Terminated DVH is C Done MEV
                self.tradeDVHs[party].ModifyExclude(remove = ["P"])
            if self.agreed[party[0]] and not self.agreed[cpty[party[0]]] and self.pickedUp[party[0]]:
                self.tradeDVHs[party].ModifyExclude(remove = ["L"])
            if getattr(self, "removeMOnWithdraw", False):
                self.tradeDVHs[party[0] + "1"].ModifyExclude(remove = ["M"])

        if "A1" not in self.defaultUsers["A"]:
            self.tradeDVHs["A1"].ModifyExclude(add = ["SPB"])
        if "B1" not in self.defaultUsers["B"]:
            self.tradeDVHs["B1"].ModifyExclude(add = ["SPB"])

        for party in [self.DefUser(s) for s in ["A", "B"] ]:
            self.tradeNewDVHs.expectNotification(party, "New-PrimeBrokered", "Pending", newState = SWDS_AwaitingCptyAction if self.pickedUp[party[0]] else SWDS_IncomingTransfer)
            self.tradeNewDVHs.expectNotification(party, "New-PrimeBrokered", "PickedUp")
            self.tradeNewDVHs[party].ModifyExclude(add = ["M", "W"])
            if not self.pickedUp[party[0]]:
                self.tradeNewDVHs[party].ModifyExclude(add = ["P"])

            if self.tradeNewDVHs.IsSingleSided(party):
                self.tradeNewPrimeDVHs[party[0]].expectNotification(who, "New-PrimeBrokered", "Pending", newState = SWDS_AwaitingMyAction, swPrimeBrokerTradeId = self.tradeDVHs["P1"].DealId())
            else:
                self.tradeNewPrimeDVHs[party[0]].expectNotification(who, "New-PrimeBrokered", "Pending", newState = SWDS_AwaitingMyAction, dealId = self.tradeNewDVHs[party].DealId())
            self.tradeNewPrimeDVHs[party[0]].expectNotification(who, "New-PrimeBrokered", "Sent")
            self.tradeNewPrimeDVHs[party[0]][who].ModifyExclude(add = ["A", "M", "W"])

    def PrimeAcceptAffirm(self, who, param):
        self.tradeDVHs.expectNotification(who, "PrimeBrokered", "Done", dvh = self.tradeDVHs[who].session.dealAcceptAffirm(self.tradeDVHs[who].Latest()))
        self.tradeDVHs.expectNotification(who, "PrimeBrokered", "Released", newState = SWDS_Released)
        self.tradeDVHs.expectNotification(who, "PrimeBrokered", "Released", dvh = self.tradeDVHs[who].Latest())
        self.tradeDVHs[self.DefUser(who[0])].ModifyExclude(add = ["SPB", "SFC"], remove = ["C", "RR", "J", "M"]) # BUG 28488

        seenBy = {}
        for party in itertools.chain(*[self.defaultUsers[s] for s in ("A", cpty["A"])]):
            self.tradeDVHs.expectNotification(party, "PrimeBrokered", "Done", newState = SWDS_AffirmedDeal if self.pickedUp[party[0]] else SWDS_IncomingTransfer)
            if not seenBy.get(party[0], False):
                self.tradeDVHs.expectNotification(party, "PrimeBrokered", "Done", dvh = self.tradeDVHs[party].Latest())
            if not self.pickedUp[party[0]]:
                self.tradeDVHs.expectNotification(party, "PrimeBrokered", "Done", newState = SWDS_Terminated)
            self.tradeDVHs[party].ModifyExclude(add = ["SPB", "SFC"])
            if self.pickedUp[party[0]]:
                self.tradeDVHs[party].ModifyExclude(remove = ["M", "W"])
            else:
                self.dvhSets.checkConsistent = False # BUG: Terminated DVH is C Done MEV
                self.tradeDVHs[party].ModifyExclude(remove = ["P"])
            if getattr(self, "removeMOnWithdraw", False):
                self.tradeDVHs[party[0] + "1"].ModifyExclude(remove = ["M"])
            if self.agreed[party[0]] and not self.agreed[cpty[party[0]]] and self.pickedUp[party[0]]:
                self.tradeDVHs[party].ModifyExclude(remove = ["L"])
            seenBy[party[0]] = True

        seenBy = {}
        for party in itertools.chain(*[self.defaultUsers[s] for s in ("A", cpty["A"])]):
            if self.pickedUp[party[0]]:
                self.tradeDVHs.expectNotification(party, "PrimeBrokered", "Released", newState = SWDS_Released)
                self.tradeDVHs.expectNotification(party, "PrimeBrokered", "Released", dvh = self.tradeDVHs[party].Latest())
            else:
                if not seenBy.get(party[0], False):
                    self.tradeDVHs.expectNotification(party, "PrimeBrokered", "Released")
            seenBy[party[0]] = True

        for user in self.users.keys():
            if user[0] in ["A", "B"] and user not in self.defaultUsers[user[0]]:
                self.tradeDVHs[user].ModifyExclude(add = ["SPB"])

        seenBy = {}
        for party in itertools.chain(*[self.defaultUsers[s] for s in ("A", cpty["A"])]):
            # Interestingly the PB AcceptAffirm produces different notifications for A and B
            # than PB Accept followed immediately by Affirm - it takes a shortcut
            self.tradeNewDVHs.expectNotification(party, "New-PrimeBrokered", "Done", newState = SWDS_AffirmedDeal if self.pickedUp[party[0]] else SWDS_IncomingTransfer)
            # Wait for dealer-api then dealsink notifications to workaround bug 38987
            if not seenBy.get(party[0], False):
                if not self.tradeNewDVHs.IsSingleSided(party):
                    self.tradeNewDVHs.expectNotification(party, "New-PrimeBrokered", "PickedUp", dealId = self.tradeNewDVHs[party].DealId())
                    self.tradeNewDVHs.expectNotification(party, "New-PrimeBrokered", "Done", dealId = self.tradeNewDVHs[party].DealId())
                else:
                    self.tradeNewDVHs.expectNotification(party, "New-PrimeBrokered", "PickedUp", swPrimeBrokerTradeId = self.tradeDVHs["P1"].DealId())
                    self.tradeNewDVHs.expectNotification(party, "New-PrimeBrokered", "Done", swPrimeBrokerTradeId = self.tradeDVHs["P1"].DealId())
            self.tradeNewDVHs[party].ModifyExclude(add = ["SFC"])
            self.tradeNewDVHs[party].ModifyExclude(add = ["M", "R"])
            if not self.pickedUp[party[0]]:
                self.tradeNewDVHs[party].ModifyExclude(add = ["P"])
            if not seenBy.get(party[0], False):
                if not self.tradeNewDVHs.IsSingleSided(party):
                    self.tradeNewPrimeDVHs[party[0]].expectNotification(who, "New-PrimeBrokered", "Sent", dealId = self.tradeNewDVHs[party].DealId())
                else:
                    self.tradeNewPrimeDVHs[party[0]].expectNotification(who, "New-PrimeBrokered", "Sent", swPrimeBrokerTradeId = self.tradeDVHs["P1"].DealId())
                self.tradeNewPrimeDVHs[party[0]].expectNotification(who, "New-PrimeBrokered", "Done", newState = SWDS_AffirmedDeal, dealId = self.tradeNewPrimeDVHs[party[0]][who].DealId())
            if not seenBy.get(party[0], False):
                self.tradeNewPrimeDVHs[party[0]].expectNotification(who, "New-PrimeBrokered", "Done", dealId = self.tradeNewPrimeDVHs[party[0]][who].DealId())
                self.tradeNewPrimeDVHs[party[0]][who].ModifyExclude(add = ["M", "R", "SFC"])
            seenBy[party[0]] = True

    def Release(self, who, param):
        dvh = self.tradeNewDVHs[who].session.dealRelease(self.tradeNewDVHs[who].Latest())
        if self.continuedWithoutPrimeBroker:
            self.tradeNewDVHs.expectNotification(who, "New", "Released", dvh = dvh)
        else:
            self.tradeNewDVHs.expectNotification(who, "New-PrimeBrokered", "Released", dvh = dvh)
        for user in self.users.keys():
            if user[0] == who[0]:
                self.tradeNewDVHs[user].ModifyExclude(add = ["SPB"])
        self.tradeNewDVHs[who].ModifyExclude(remove = ["R", "M"])

    def PrimeReleaseAgainstA(self, who, param):
        self.PrimeRelease(who, param, party="A")

    def PrimeReleaseAgainstB(self, who, param):
        self.PrimeRelease(who, param, party="B")

    def Acknowledge(self, who, param):
        self.tradeDVHs.expectNotification(who, "PrimeBrokered", "CancelAcknowledged", dvh = self.tradeDVHs[who].session.dealAcknowledge(self.tradeDVHs[who].Latest()))
        self.tradeDVHs[who].ModifyExclude(remove = ["K"])
        if who[0] == 'P' and self.pickedUp[who[0]] and all(self.agreed.values()):
            self.tradeDVHs[who].ModifyExclude(remove = ["RR"])

class NovationDealEngine(DealEngine):

    def __init__(self, users, dealId, pct=100, runChecks=True, novationConsent=False, requiresReaffirm=False,
                       novationConsentRates=False, draftNovate=False, isLogoutLogin = False, isRP = False, checkDUNotAllowed = True):
        # Must have Outgoing, Incoming and Remaining users at a minimum
        self.users = users
        self.allActive = [ "I", "O", "R" ]
        self.defaultUsers = PerSide({ "I" : ["I1"], "O" : ["O1"], "R" : ["R1"] })
        self.dealId = -1
        self.novationConsent = novationConsent
        self.novationConsentRates = novationConsentRates
        self.requiresReaffirm = requiresReaffirm
        self.draftNovate = draftNovate
        self.runChecks = runChecks
        self.pct = pct
        self.novationOf = dealId
        self.isLogoutLogin = isLogoutLogin
        self.isRP = isRP
        self.pulledAnytimeFrom = "-"
        self.earlyAffirm = False
        self.checkDUNotAllowed = False
        self.originallyAddressedTo = { "I" : [], "O" : [], "R" : [] }

        # TODO Remove hard coded assumption it is user 1
        self.initiator = "O1" if not users["O1"].singleSided else "R1"

        self.dvh = users[self.initiator].latestDVHFromAppId(dealId)
        dealId, self.maj, self.prov, _ = users[self.initiator].DealGetIDVersionsAndSide(self.dvh)

        self._preamble()

        self.action_codes = {
            "IA"   : self.IncomingAffirm,
            "OA"   : self.OutgoingAffirm,
            "OA4"  : self.OutgoingAffirm4,
            "IF"   : self.IncomingAdjustsFee,
            "OF"   : self.OutgoingAdjustsFee,
            "IA4"  : self.IncomingAffirm4,
            "RA"   : self.RemainingAffirm,
            "RA4"  : self.RemainingAffirm4,
            "RL"   : self.RemainingPull,
        }

        self.what_codes = {
            "<"    : self.ChecksOff,
            ">"    : self.ChecksOn,
            "*"    : self.Pause,
            "GAD"  : self.GetActiveDeals,
            "GDVH" : self.GetDealVersionHandle,
            "J"    : self.Reject,
            "K"    : self.Acknowledge,
            "M"    : self.Message,
            "P"    : self.Pickup,
            "R"    : self.Release,
            "T"    : self.Transfer,
            "UN"   : self.UniamendsNew,
            "UO"   : self.UniamendsOld,
            "W"    : self.Withdraw,
            "L"    : self.Pull,
            "LI"   : self.Login,
            "LO"   : self.Logout,
            "D"    : self.DealDispute,
            "AC"   : self.AffirmWithChanges,
            "AD"   : self.AffirmDraft,
            "DD"   : self.DeleteDraft,
            "S"    : self.SubmitNovation,
        }

    def SubmitNovation(self, who, param):
        if not self.novationConsent:
            sideRole = PerSide({"O" : "Transferor", "I" : "Transferee", "R" : "RemainingParty"})
            #TODO Remove hard coded assumption that its the first user
            dealXML = self.users[who].DealGetSWDML(SWML_RECOMMENDED, self.dvh)
            if len(param) > 0 and param[0] == "N":
                dealXML = Parse(dealXML)
                dfInfo = swTradeEventReportingDetails(
                            swReportingRegimeInformation(swUniqueTransactionId('', ''),
                            swJurisdiction='DoddFrank',
                            swObligatoryReporting=True,
                            swReportingCounterpartyReference={'href': 'partyB'}))
                dealXML = ImportFragmentAfter(dealXML, '//swml:swLongFormTrade', dfInfo, namespace='swml')
            receiverLE = None
            if self.users["O1"].participantId == self.users["R1"].participantId:
                receiverLE = self.users["R1"].legalEntities[1].bic
            dealXML = ReaddressDirectDeal(dealXML, self.users["R1"], self.users["O1"], self.users["I1"], receiverLE = receiverLE)
            dealXML = MakeNovationTradeXml(dealXML, "2008-10-13", pct = self.pct, initiatedBy = sideRole[who[0]])

        # Special case for credit novation consent trades - the partial novation
        # flag is intentionally ignored and all trades are treated as partial. See
        # bug 41467
        if self.pct != 100 or (self.novationConsent and not self.novationConsentRates):
            self.suffix = "-Partial"
        else:
            self.suffix = ""

        toIncoming = self.users['I1']
        toRemaining = self.users['R1']

        if len(param):
            if len(param) > 1 and param[1]:
                self.originallyAddressedTo['I'] = param[1].split('+')
                toIncoming = [self.users[u].userName for u in self.originallyAddressedTo['I']]
            if len(param) > 2 and param[2]:
                self.originallyAddressedTo['R'] = param[2].split('+')
                toRemaining = [self.users[u].userName for u in self.originallyAddressedTo['R']]

        if not self.novationConsent:
            self.tradeDVHs[self.initiator].Add(self.tradeDVHs[self.initiator].session.sendNovationTo(self.dvh,
                                        self.users["O1"], toIncoming, self.users["I1"].participantId, toRemaining, self.users["R1"].participantId,
                                        dealXML, draftNovate = self.draftNovate), majorVer = 1, privateVer = 1, draftNovate = self.draftNovate)
        else:
            self.tradeDVHs[self.DefUser("O")].Add(self.dvh, majorVer = self.maj, privateVer = self.prov)

        if not self.draftNovate:
            if not self.OldDVHs.IsSingleSided("O"):
                self.OldDVHs.expectNotification(self.DefUser("O"), "Novated" + self.suffix, "Sent") # Major Ver 2 of old deal

            if self.tradeDVHs.IsSingleSided("I"):
                self.tradeDVHs.expectNotification(self.DefUser("O"), "New", "Pending", newState = SWDS_AwaitingCptyAction)
                self.tradeDVHs.expectNotification(self.DefUser("O"), "New", "Pending", newState = SWDS_IncomingRemainingAgreementPending)
                for user in self.users.keys():
                    if user != self.DefUser('R') and user in self.originallyAddressedTo['R']:
                        self.tradeDVHs.expectNotification(user, "New", "Pending", newState = SWDS_PendingDirectDealWithMe)
                        self.tradeDVHs.expectNotification(user, "New", "Pending", newState = SWDS_PendingDirectDealWithMe)
                self.tradeDVHs.expectNotification(self.DefUser("R"), "New", "Pending", newState = SWDS_PendingDirectDealWithMe)
                self.tradeDVHs.expectNotification(self.DefUser("R"), "New", "Pending", newState = SWDS_PendingDirectDealWithMe)
            if self.tradeDVHs.IsSingleSided("R"):
                expectedState = SWDS_PendingDirectDealWithCpty if not self.tradeDVHs.IsSingleSided("I") else SWDS_AwaitingCptyAction
                self.tradeDVHs.expectNotification(self.DefUser("O"), "New", "Pending", newState = expectedState)
                for user in self.users.keys():
                    if user != self.DefUser('I') and user in self.originallyAddressedTo['I']:
                        self.tradeDVHs.expectNotification(user, "New", "Pending", newState = SWDS_PendingDirectDealWithMe)
                self.tradeDVHs.expectNotification(self.DefUser("I"), "New", "Pending", newState = SWDS_PendingDirectDealWithMe)

            for user in self.users.keys():
                if user != self.DefUser('I') and not self.novationConsent and user in self.originallyAddressedTo['I']:
                    self.tradeDVHs.expectNotification(user, "New", "Pending", newState = SWDS_PendingDirectDealWithMe)

            self.tradeDVHs.expectNotification(self.DefUser("I"), "New", "Pending", newState = SWDS_PendingDirectDealWithMe)
            if who[0] != "R":
                for user in self.users.keys():
                    if user != self.DefUser('R') and not self.novationConsent and user in self.originallyAddressedTo['R']:
                        self.tradeDVHs.expectNotification(user, "New", "Pending", newState = SWDS_PendingDirectDealWithMe)
                self.tradeDVHs.expectNotification(self.DefUser('R'), "New", "Pending", newState = SWDS_PendingDirectDealWithMe)
            else:
                self.tradeDVHs.expectNotification(self.DefUser("I"), "New", "Pending", newState = SWDS_PendingDirectDealWithMe)
                self.tradeDVHs.expectNotification(self.DefUser("R"), "New", "Pending", newState = SWDS_AwaitingCptyAction)
                self.OldDVHs.expectNotification(self.DefUser("R"), "Novated" + self.suffix, "Sent") # Major Ver 2 of old deal
                self.NewDVHs.expectNotification(self.DefUser("R"), "New-Novated", "Sent")
                self.OldDVHs.expectNotification(self.DefUser("R"), "Novated" + self.suffix, "Affirm") # Major Ver 2 of old deal
                self.NewDVHs.expectNotification(self.DefUser("R"), "New-Novated", "Affirm")
                self.earlyAffirm = True

            self.tradeDVHs[self.DefUser("O")].ModifyExclude(add = ["L", "W", "M"])

            if self.tradeDVHs.IsSingleSided("I") and self.tradeDVHs.IsSingleSided("R"):
                self.tradeDVHs.expectNotification(self.DefUser("O"), "New", "Done", newState = SWDS_AffirmedDeal) # Nov Conf
                self.OldDVHs.expectNotification(self.DefUser("O"), "Novated" + self.suffix, "Done") # Major Ver 2 of old deal
                self.tradeDVHs[self.DefUser("O")].ModifyExclude(add = ["R"], remove = ["L", "W"])
                self.tradeDVHs.ModifyExcludeSide("O", add = ["SFC"])

            if self.tradeDVHs.IsSingleSided("I"):
                self.tradeDVHs[self.DefUser("I")].ModifyExclude(add = ["W", "M"])
            else:
                for user in self.users.keys():
                    if user != self.DefUser('I') and user in self.originallyAddressedTo['I']:
                        self.tradeDVHs[user].ModifyExclude(add = ["P", "M"])
                self.tradeDVHs[self.DefUser("I")].ModifyExclude(add = ["P", "M"])

            if self.tradeDVHs.IsSingleSided("R"):
                self.tradeDVHs[self.DefUser("R")].ModifyExclude(add = ["W", "M"])
            else:
                for user in self.users.keys():
                    if user != self.DefUser('R') and user in self.originallyAddressedTo['R']:
                        self.tradeDVHs[user].ModifyExclude(add = ["P", "M"] if who[0] != "R" else ["M"])
                self.tradeDVHs[self.DefUser('R')].ModifyExclude(add = ["P", "M"] if who[0] != "R" else ["M"])

            if not self.novationConsent or self.novationConsentRates:
                for user in self.users.keys():
                    if user != self.DefUser('I') and user in self.originallyAddressedTo['I']:
                        self.tradeDVHs[user].ModifyExclude(add = ["J"])
                self.tradeDVHs[self.DefUser("I")].ModifyExclude(add = ["J"])
                for user in self.users.keys():
                    if user != self.DefUser('R') and user in self.originallyAddressedTo['R']:
                        self.tradeDVHs[user].ModifyExclude(add = ["J"] if who[0] != "R" else ["L", "W"])
                self.tradeDVHs[self.DefUser('R')].ModifyExclude(add = ["J"] if who[0] != "R" else ["L", "W"])
        else:
            self.tradeDVHs[who].ModifyExclude(add = ["A", "M"])

        self._postSetup(who)
        self._checkDeal()

    def _preamble(self):
        # Novation Confirmation
        self.IAmOnMultipleSides = self.users["O1"].participantId == self.users["R1"].participantId

        self.tradeDVHs = Trade()

        self.dvhSets = DVHSets(checkConsistent=self.runChecks, checkOldNotAllowed=self.runChecks, checkNotAllowedFns=self.runChecks,
               checkDUNotAllowed = self.checkDUNotAllowed, areNovationConfirmations=True)

        for user in self.users:
            if user not in self.tradeDVHs:
                self.tradeDVHs[user] = DVHs(self.users[user], IAmOnMultipleSides = user[0] != "I" and self.IAmOnMultipleSides)
                self.dvhSets.Add(self.tradeDVHs[user])

        self.tradeDVHs = self.tradeDVHs # Runner uses engine.tradeDVHs for traces

        # Old Trade
        self.OldDVHs = Trade()
        self.OldDVHs.startNewMajor(contractState="Novated")

        # New Trade
        self.NewDVHs = Trade()
        self.NewDVHs.startNewMajor(contractState="New-Novated")

        # There are not enough notifications to keep the DVH sets for the new/old deal consistent,
        # run fewer checks on the new/old deal
        self.dvhSets2 = DVHSets(checkConsistent=self.runChecks, checkOldNotAllowed=False, checkNotAllowedFns=False)

        for user in self.users:
            if user not in self.OldDVHs and user[0] != "I":
                self.OldDVHs[user] = DVHs(
                    self.users[user], initialMajorVer = self.maj + 1,
                    IAmOnMultipleSides = self.IAmOnMultipleSides,
                    cpty = self.users["O1" if user[0] == "R" else "R1"])
                self.dvhSets2.Add(self.OldDVHs[user])
            if user not in self.NewDVHs and user[0] != "O":
                self.NewDVHs[user] = DVHs(self.users[user], cpty = self.users["I1" if user[0] == "R" else "R1"])
                self.dvhSets2.Add(self.NewDVHs[user])

    def _postSetup(self, who):
        self.pickedUp = PerSide({ "I" : True if self.tradeDVHs.IsSingleSided("I") else False,
                          "R" : True if self.tradeDVHs.IsSingleSided("R") or who[0] == "R" else False,
                          "O" : True })

        self.everPickedUp = PerSide({ "I" : True if self.tradeDVHs.IsSingleSided("I") else False,
                              "R" : True if self.tradeDVHs.IsSingleSided("R") or who[0] == "R" else False,
                              "O" : True })
        self.agreed = PerSide({ "O" : True,
                        "I" : True if self.tradeDVHs.IsSingleSided("I") else False,
                        "R" : True if (self.tradeDVHs.IsSingleSided("I") and self.tradeDVHs.IsSingleSided("R")) or who[0] == "R" else False})

        self.released = { "I" : False, "R" : False, "O" : False }
        self.awaitingAcknowledgement = PerUser({k: False for k in self.tradeDVHs.keys()})

        if self.tradeDVHs.IsSingleSided("I"):
            self.feeAgreed = True
        else:
            self.feeAgreed = False
        self.feeReverted = False
        self.inPending = False
        self.novationFeeAmount = 3
        self.inControl = 'I'
        self.lastToAffirm = who[0]
        self.withdrawn = False

    def _checkDeal(self):
        if not self.draftNovate:
            self.dvhSets.performEnabledChecks()
            self.dvhSets2.performEnabledChecks()
        else:
            self.dvhSets.CheckNoNotifications((os.getenv('API_TEST_EXTRA_NOTIFICATIONS') == "1"))
            self.dvhSets2.CheckNoNotifications((os.getenv('API_TEST_EXTRA_NOTIFICATIONS') == "1"))

        if not self.NewDVHs[self.DefUser("R")].Empty():
            self.dealId = self.tradeDVHs[self.DefUser("R")].session.participant.dvh2DealId[self.NewDVHs[self.DefUser("R")].Latest()]
            if self.novationConsent and self.requiresReaffirm and self.tradeDVHs[self.DefUser("O")].session.logged_in:
                with AssertAPIError(swig_pyapi.SWERR_UnknownDeal):
                    dvh = self.tradeDVHs[self.DefUser("O")].session.DealGetVersionHandle(self.dealId, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
                dealQueryXML = self.tradeDVHs[self.DefUser("O")].session.queryDeals(SinkQuery(tradeId=self.dealId, AllVersions=1))
                assert len(EvalXPath(dealQueryXML, "//QueryRow")) == 0

    def _checkDeal_preAction(self, who, what):
        for dvhs in (self.OldDVHs, self.NewDVHs):
            # Bug?????
            if who != "*" and not self.earlyAffirm and (who + what != 'RA') and what not in ['LI', 'LO'] and who in dvhs and not dvhs[who].Empty():
                whoTo = txfrrecip[who]
                # Bug33384
                enableWithdrawRejectWorkaround = True # \#
                    #if self.draftNovate or self.isLogoutLogin or self.initiator[0] == "R" and set(["RW", "RJ", "OW", "IW", "IJ"]).intersection(self.actionSequence.split('_')) else False
                if whoTo in self.users:
                    dvhs[who].checkDealActionUnavailableOnOldOrNewDealDVH(toRecips=self.users[whoTo], enableWithdrawRejectWorkaround=enableWithdrawRejectWorkaround)
                else:
                    dvhs[who].checkDealActionUnavailableOnOldOrNewDealDVH(enableWithdrawRejectWorkaround=enableWithdrawRejectWorkaround)

    # helper functions
    def movePull(self, whoTo):
        if self.lastToAffirm == "R" and self.earlyAffirm:
            # Pull is always available on an early affirm
            pass
        elif self.lastToAffirm != "-" and self.pickedUp[self.lastToAffirm]:
            if not self.novationConsent or self.novationConsentRates or self.lastToAffirm != "I":
                self.tradeDVHs[self.DefUser(self.lastToAffirm)].ModifyExclude(remove = ["L"])
        if not self.novationConsent or self.novationConsentRates or whoTo != "I":
            self.tradeDVHs[self.DefUser(whoTo)].ModifyExclude(add = ["L"])
        return whoTo

    def allAgreed(self):
        return self.agreed["O"] and self.agreed["I"] and self.agreed["R"]

    def onceAllAffirmed(self, whoJustAffirmed, requiresReaffirm = False, novationComplete = False):
        if not self.feeAgreed or not self.agreed["R"] or not self.agreed["I"]:
            return False

        if not requiresReaffirm:
            for u in [self.DefUser(s) for s in self.allActive]:
                if self.pickedUp[u[0]]:
                    self.tradeDVHs[u].ModifyExclude(add = ["R"])
                    if not self.novationConsent or self.novationConsentRates or u[0] == "O":
                        self.tradeDVHs[u].ModifyExclude(remove = ["W"])
                self.tradeDVHs.ModifyExcludeSide(u, add = ["SFC"])

                if u[0] != "I":
                    self.OldDVHs.ModifyExcludeSide(u, add = ["SFC"])
                if u[0] != "O":
                    self.NewDVHs.ModifyExcludeSide(u, add = ["SFC"])

        if not self.novationConsent or self.novationConsentRates or self.lastToAffirm != "I":
            self.tradeDVHs[self.DefUser(self.lastToAffirm)].ModifyExclude(remove = ["L"])

        if whoJustAffirmed != 'R' and not requiresReaffirm:
            if self.pickedUp["R"]:
                self.tradeDVHs.expectNotification(self.DefUser("R"), "New", "Done", newState = SWDS_AffirmedDeal)
            else:
                self.tradeDVHs.expectNotification(self.DefUser("R"), "New", "Done", newState = SWDS_IncomingTransfer)

        if self.lastToAffirm != 'R' and self.pickedUp["R"] and ((not novationComplete and self.earlyAffirm) or (self.inPending and not self.earlyAffirm)):
            self.tradeDVHs[self.DefUser("R")].ModifyExclude(remove = ["L"])

        if not requiresReaffirm:
            if not self.novationConsent:
                self.OldDVHs.expectNotification(self.DefUser("R"), "Novated" + self.suffix, "Done")
            self.NewDVHs.expectNotification(self.DefUser("R"), "New-Novated", "Done")

            # In the RP workflow the OR is last to affirm so it won't get notifications for itself
            if not novationComplete and self.pickedUp["O"]:
                self.tradeDVHs.expectNotification(self.DefUser("O"), "New", "Done", newState = SWDS_AffirmedDeal)
            elif not self.pickedUp["O"]:
                self.tradeDVHs.expectNotification(self.DefUser("O"), "New", "Done", newState = SWDS_IncomingTransfer)

            # In the RP workflow the OR is last to affirm so it won't get notifications for itself
            if not novationComplete:
                self.OldDVHs.expectNotification(self.DefUser("O"), "Novated" + self.suffix, "Done")

            if self.tradeDVHs[self.DefUser("O")].session.groupSubType == "End User":
                self.OldDVHs.expectNotification(self.DefUser("O"), "Novated" + self.suffix, "Released")
                self.tradeDVHs.expectNotification(self.DefUser("O"), "New", "Released", newState = SWDS_Released)
                self.tradeDVHs.ModifyExcludeSide("O", add = ["SPB"])

            if whoJustAffirmed != 'I':
                self.tradeDVHs.expectNotification(self.DefUser("I"), "New", "Done", newState = SWDS_AffirmedDeal)
            self.NewDVHs.expectNotification(self.DefUser("I"), "New-Novated", "Done")

            if self.tradeDVHs[self.DefUser("R")].session.groupSubType == "End User":
                self.tradeDVHs.expectNotification(self.DefUser("R"), "New", "Released", newState = SWDS_Released)
                self.NewDVHs.expectNotification(self.DefUser("R"), "New-Novated", "Released")
                self.OldDVHs.expectNotification(self.DefUser("R"), "Novated", "Released")
                self.tradeDVHs[self.DefUser("R")].ModifyExclude(remove = ["M", "R"])
                self.tradeDVHs.ModifyExcludeSide("R", add = ["SPB"])

            if self.novationConsent and not self.novationConsentRates:
                self.tradeDVHs[self.DefUser("I")].ModifyExclude(remove = ["D"])
                self.tradeDVHs[self.DefUser("R")].ModifyExclude(remove = ["D"])
        else:
            if whoJustAffirmed == "O" and not self.agreed["I"]:
                self.OldDVHs.expectNotification(self.DefUser("O"), "Novated" + self.suffix, "Affirm")

            if self.isRP and whoJustAffirmed == "O" and (not self.agreed["R"] or not self.agreed["I"]):
                for user in self.users.keys():
                    if user[0] == 'R':
                        self.NewDVHs.expectNotification(user, "New-Novated", "CptyAffirm")

            if self.pickedUp["O"]:
                self.tradeDVHs.expectNotification(self.DefUser("O"), "New", "Pending", newState = SWDS_AwaitingMyAction)
            else:
                self.tradeDVHs.expectNotification(self.DefUser("O"), "New", "Pending", newState = SWDS_IncomingTransfer)
            self.OldDVHs.expectNotification(self.DefUser("O"), "Novated" + self.suffix, "CptyAffirm")

            if whoJustAffirmed != "I":
                self.tradeDVHs.expectNotification(self.DefUser("I"), "New", "Pending", newState = SWDS_NovationFeeAgreedWithCounterparty)
                self.NewDVHs.expectNotification(self.DefUser("R"), "New-Novated", "Affirm")
                self.NewDVHs.expectNotification(self.DefUser("I"), "New-Novated", "CptyAffirm")

            if whoJustAffirmed != 'R':
                for user in self.users.keys():
                    if user != self.DefUser('R') and user in self.originallyAddressedTo['R']:
                        self.tradeDVHs.expectNotification(user, "New", "Pending", newState = SWDS_AwaitingCptyAction)
                self.tradeDVHs.expectNotification(self.DefUser('R'), "New", "Pending", newState = SWDS_AwaitingCptyAction)

            if self.pickedUp["O"]:
                self.tradeDVHs[self.DefUser("O")].ModifyExclude(add = ["A"])
            if whoJustAffirmed != "O":
                self.tradeDVHs[self.DefUser("O")].ModifyExclude(remove = ["L"])

            self.inPending = True
            self.inControl = 'O'

        return True

    def Release(self, who, param):
        if self.tradeDVHs[who].session.groupSubType == "End User":
            self.tradeDVHs[who].ModifyExclude(remove= ["R", "M"])
            self.released[who] = True
            return

        self.tradeDVHs[who].Add(self.tradeDVHs[who].session.dealRelease(self.tradeDVHs[who].Latest()))
        if who[0] != "I":
            # Remaining won't get old trade notifications...
            if who[0] != "R" or not self.novationConsent:
                self.OldDVHs.expectNotification(who, "Novated" + self.suffix, "Released")
        if who[0] != "O":
            self.NewDVHs.expectNotification(who, "New-Novated", "Released")
        self.tradeDVHs[who].ModifyExclude(remove = ["R", "M"])
        self.tradeDVHs.ModifyExcludeSide(who[0], add = ["SPB"])
        if who[0] != "I":
            self.OldDVHs.ModifyExcludeSide(who[0], add = ["SPB", "SPT"])
        if who[0] != "O":
            self.NewDVHs.ModifyExcludeSide(who[0], add = ["SPB", "SPT"])
        self.released[who[0]] = True

    def Pickup(self, who, param):
        expectedPrivateVer = 1
        if self.everPickedUp[who[0]]:
            # Transfer - pv doesn't change
            expectedPrivateVer = self.tradeDVHs[who].lastPrivateVer

        pd = '<PrivateData/>'
        if who[0] == 'R' and self.novationConsent and not self.novationConsentRates:
            from time import time
            pd = "<PrivateData><swPrivateTradeId>%s</swPrivateTradeId></PrivateData>" % str(time())
            if self.tradeDVHs[who].lastPrivateVer:
                expectedPrivateVer = self.tradeDVHs[who].lastPrivateVer + 1
                self.NewDVHs[who].lastPrivateVer += 1

        self.tradeDVHs[who].Add(self.tradeDVHs[who].session.dealPickup(self.tradeDVHs[who].Latest(), privateData = pd), privateVer = expectedPrivateVer)
        if who[0] != "O":
            if self.everPickedUp[who[0]]:
                self.NewDVHs.expectNotification(who, "New-Novated", "TransferPickUp")
            else:
                self.NewDVHs.expectNotification(who, "New-Novated", "PickedUp")
        if who[0] != "I":
            if self.everPickedUp[who[0]]:
                if not self.novationConsent or who[0] != "R":
                    self.OldDVHs.expectNotification(who, "Novated" + self.suffix, "TransferPickUp")
            else:
                # Remaining won't get old trade notifications...
                if who[0] != "R" or not self.novationConsent:
                    self.OldDVHs.expectNotification(who, "Novated" + self.suffix, "PickedUp")

        self.tradeDVHs[who].ModifyExclude(remove = ["P"])

        if self.everPickedUp[who[0]]:
            if self.pickedUp[who[0]]:
                self.tradeDVHs[who].ModifyExclude(add = ["M"])
            if self.lastToAffirm == who[0] and not self.allAgreed():
                self.tradeDVHs[who].ModifyExclude(add = ["L"])

        if not self.novationConsent or self.novationConsentRates:
            self.tradeDVHs[who].ModifyExclude(remove = ["J"])

        if (not self.agreed[who[0]] and (who[0] == "R" or who[0] == self.inControl)) \
            or (who[0] == "O" and self.requiresReaffirm and self.allAgreed()):
            self.tradeDVHs[who].ModifyExclude(add = ["A"])

        if self.allAgreed() and not self.requiresReaffirm:
            self.tradeDVHs[who].ModifyExclude(add = ["R"])
        elif not self.novationConsent or self.novationConsentRates or who[0] == "O":
            self.tradeDVHs[who].ModifyExclude(add = ["W"])

        if who[0] != "O" and not self.allAgreed() and (self.novationConsent and not self.novationConsentRates):
            self.tradeDVHs[who].ModifyExclude(add = ["D"])

        if not self.everPickedUp[who[0]]:
            if who[0] == "R": ### REMAINING PICKUP ###
                if self.feeAgreed:
                    for user in self.users.keys():
                        if user != self.DefUser('R') and user in self.originallyAddressedTo['R'] and user not in getattr(self, "transferredAway", []):
                            if not self.novationConsent:
                                self.tradeDVHs.expectNotification(user, "New", "Pending", newState = SWDS_Terminated)
                                self.tradeDVHs[user].ModifyExclude(remove = ["J"])
                            self.tradeDVHs[user].ModifyExclude(remove = ["P", "M"])
                    self.tradeDVHs.expectNotification(self.DefUser("I"), "New", "Pending", newState = SWDS_NovationFeeAgreedWithCounterparty)
                else:
                    if self.pickedUp["I"]:
                        if self.inControl == 'I':
                            self.tradeDVHs.expectNotification(self.DefUser("I"), "New", "Pending", newState = SWDS_AwaitingMyAction)
                        else:
                            self.tradeDVHs.expectNotification(self.DefUser("I"), "New", "Pending", newState = SWDS_AwaitingCptyAction)
                    else:
                        for user in self.users.keys():
                            if user != self.DefUser('I') and user in self.originallyAddressedTo['I'] and user not in getattr(self, "transferredAway", []):
                                if not self.novationConsent:
                                    self.tradeDVHs.expectNotification(user, "New", "Pending", newState = SWDS_PendingDirectDealWithMe)
                        self.tradeDVHs.expectNotification(self.DefUser("I"), "New", "Pending", newState = SWDS_PendingDirectDealWithMe)

                if self.feeAgreed:
                    if self.pickedUp["O"]:
                        self.tradeDVHs.expectNotification(self.DefUser("O"), "New", "Pending", newState = SWDS_IncomingRemainingAgreementPending)
                    elif self.tradeDVHs.IsSingleSided("I"):
                        self.tradeDVHs.expectNotification(self.DefUser("O"), "New", "Pending", newState = SWDS_IncomingTransfer)
                else:
                    if self.pickedUp["O"]:
                        if self.inControl == 'O':
                            if self.everPickedUp["I"]:
                                self.tradeDVHs.expectNotification(self.DefUser("O"), "New", "Pending", newState = SWDS_AwaitingMyAction)
                            else:
                                self.tradeDVHs.expectNotification(self.DefUser("O"), "New", "Pending", newState = SWDS_PendingDirectDealWithCptyPulled)
                        elif self.pickedUp[self.inControl]:
                            self.tradeDVHs.expectNotification(self.DefUser("O"), "New", "Pending", newState = SWDS_AwaitingCptyAction)
                        else:
                            self.tradeDVHs.expectNotification(self.DefUser("O"), "New", "Pending", newState = SWDS_PendingDirectDealWithCpty)
                    else:
                        self.tradeDVHs.expectNotification(self.DefUser("O"), "New", "Pending", newState = SWDS_IncomingTransfer)
            elif who[0] == "I": ### INCOMING PICKUP ###
                for user in self.users.keys():
                    if user != self.DefUser('I') and user in self.originallyAddressedTo['I'] and user not in getattr(self, "transferredAway", []):
                        if not self.novationConsent:
                            self.tradeDVHs.expectNotification(user, "New", "Pending", newState = SWDS_Terminated)
                            self.tradeDVHs[user].ModifyExclude(remove = ["J"])
                        self.tradeDVHs[user].ModifyExclude(remove = ["P", "M"])
                if self.pickedUp["O"]:
                    if self.inControl == 'O':
                        self.tradeDVHs.expectNotification(self.DefUser("O"), "New", "Pending", newState = SWDS_AwaitingMyAction)
                    else:
                        self.tradeDVHs.expectNotification(self.DefUser("O"), "New", "Pending", newState = SWDS_AwaitingCptyAction)
                else:
                    # Bug44030
                    if not self.draftNovate:
                        self.tradeDVHs.expectNotification(self.DefUser("O"), "New", "Pending", newState = SWDS_IncomingTransfer)

                if self.agreed["R"]:
                    if self.pickedUp["R"]:
                        self.tradeDVHs.expectNotification(self.DefUser("R"), "New", "Pending", newState = SWDS_AwaitingCptyAction)
                    else:
                        self.tradeDVHs.expectNotification(self.DefUser("R"), "New", "Pending", newState = SWDS_IncomingTransfer)
                elif self.pickedUp["R"]:
                    self.tradeDVHs.expectNotification(self.DefUser("R"), "New", "Pending", newState = SWDS_NovationFeeAgreementPending)
                else:
                    if self.initiator != "R":
                        for user in self.users.keys():
                            if user != self.DefUser('R') and not self.novationConsent and user in self.originallyAddressedTo['R'] and user not in getattr(self, "transferredAway", []):
                                self.tradeDVHs.expectNotification(user, "New", "Pending", newState = SWDS_PendingDirectDealWithMe)
                        self.tradeDVHs.expectNotification(self.DefUser('R'), "New", "Pending", newState = SWDS_PendingDirectDealWithMe)
                    else:
                        self.tradeDVHs.expectNotification(self.DefUser("R"), "New", "Pending", newState = SWDS_NovationFeeAgreementPending)
        self.pickedUp[who[0]] = True
        self.everPickedUp[who[0]] = True

    def __CheckDisputeSWML(self, who, param):
        assert self.everPickedUp[who[0]]
        dealXML = self.tradeDVHs[who].session.DealGetSWML(SWML_RECOMMENDED, self.tradeDVHs[who].Latest())
        messages = EvalXPath(dealXML, "//swml:swTraderMessage/swml:swSenderReference[@href='traderA']/../swml:swMessageText/text()")
        for m in messages:
            if not m.startswith("ChatMessage") and not m.startswith("Affirmed"):
                assert m in ["NCDISPUTE ECO Dispute message", "NCDEEM ECO Dispute message"]

    def __SendMessage(self, who, param, checkDisputeSWML = False):
        # Sending a text message should not change the private version
        for u in [self.DefUser(s) for s in self.allActive]:
            if u[0] != "I":
                if self.everPickedUp[u[0]]:
                    if u == who:
                        if not self.novationConsent or u[0] != "R":
                            self.OldDVHs.expectNotification(u, "Novated" + self.suffix, "Chat")
                    else:
                        if not self.novationConsent or u[0] != "R":
                            self.OldDVHs.expectNotification(u, "Novated" + self.suffix, "CptyChat")
            if u[0] != "O":
                if self.everPickedUp[u[0]]:
                    if u == who:
                        self.NewDVHs.expectNotification(u, "New-Novated", "Chat")
                    else:
                        self.NewDVHs.expectNotification(u, "New-Novated", "CptyChat")

        for u in [self.DefUser(s) for s in self.allActive]:
            if u != who:
                if self.withdrawn:
                    self.tradeDVHs.expectNotification(u, None, "Withdrawn")
                elif self.released[u[0]]:
                    # No notification - see bug 22253
                    pass
                elif self.allAgreed():
                    if self.pickedUp[u[0]]:
                        if not self.requiresReaffirm:
                            self.tradeDVHs.expectNotification(u, None, "Done", newState = SWDS_AffirmedDeal)
                        else:
                            if u[0] == "I":
                                self.tradeDVHs.expectNotification(u, None, "Pending", newState = SWDS_NovationFeeAgreedWithCounterparty)
                            elif u[0] == "R":
                                self.tradeDVHs.expectNotification(u, None, "Pending", newState = SWDS_AwaitingCptyAction)
                            else:
                                self.tradeDVHs.expectNotification(u, None, "Pending", newState = SWDS_AwaitingMyAction)
                    else:
                        self.tradeDVHs.expectNotification(u, None, "Done", newState = SWDS_IncomingTransfer)
                else:
                    if u[0] == self.inControl or u[0] == "R":
                        if self.pickedUp[u[0]]:
                            if u[0] == "R" and not self.feeAgreed:
                                if not self.earlyAffirm:
                                    self.tradeDVHs.expectNotification(u, None, "Pending", newState = SWDS_NovationFeeAgreementPending)
                                else:
                                    self.tradeDVHs.expectNotification(u, None, "Pending", newState = SWDS_AwaitingCptyAction)
                            else:
                                if u[0] == "O" and not self.pickedUp["I"]:
                                    self.tradeDVHs.expectNotification(u, "New", "Pending", newState = SWDS_PendingDirectDealWithCptyPulled)
                                else:
                                    if u[0] == "R" and u[0] != self.inControl:
                                        if who[0] == "O" and self.tradeDVHs.IsSingleSided("I"):
                                            self.tradeDVHs.expectNotification(u, None, "Pending", newState = SWDS_AwaitingMyAction)
                                        else:
                                            self.tradeDVHs.expectNotification(u, None, "Pending", newState = SWDS_AwaitingCptyAction)
                                    else:
                                        self.tradeDVHs.expectNotification(u, None, "Pending", newState = SWDS_AwaitingMyAction)
                        elif self.everPickedUp[u[0]]:
                            self.tradeDVHs.expectNotification(u, None, "Pending", newState = SWDS_IncomingTransfer)
                        else:
                            self.tradeDVHs.expectNotification(u, None, "Pending", newState = SWDS_PendingDirectDealWithMe)
                    else:
                        if self.pickedUp[u[0]]:
                            if u[0] == "I" and self.feeAgreed:
                                self.tradeDVHs.expectNotification(u, None, "Pending", newState = SWDS_NovationFeeAgreedWithCounterparty)
                            elif u[0] == "O" and self.feeAgreed:
                                self.tradeDVHs.expectNotification(u, None, "Pending", newState = SWDS_IncomingRemainingAgreementPending)
                            elif u[0] == "O" and not self.feeAgreed and not self.pickedUp[self.inControl]:
                                self.tradeDVHs.expectNotification(u, "New", "Pending", newState = SWDS_PendingDirectDealWithCpty)
                            else:
                                self.tradeDVHs.expectNotification(u, None, "Pending", newState = SWDS_AwaitingCptyAction)
                        else:
                            if u[0] == "I":
                                self.tradeDVHs.expectNotification(u, None, "Pending", newState = SWDS_PendingDirectDealWithMe)
                            else:
                                self.tradeDVHs.expectNotification(u, None, "Pending", newState = SWDS_PendingDirectDealWithCpty)

        if checkDisputeSWML:
            self.__CheckDisputeSWML(who, param)

    def Message(self, who, param):
        # Sending a text message should not change the private version
        self.tradeDVHs[who].Add(self.tradeDVHs[who].session.sendChatMessage(self.tradeDVHs[who].Latest()), privateVer = self.tradeDVHs[who].lastPrivateVer)
        self.__SendMessage(who, param)

    def DealDispute(self, who, param):
        # Sending a text message should not change the private version
        self.tradeDVHs[who].Add(self.tradeDVHs[who].session.dealDispute(self.tradeDVHs[who].Latest()), privateVer = self.tradeDVHs[who].lastPrivateVer)
        self.__SendMessage(who, param, checkDisputeSWML = True)

    def Transfer(self, who, param):
        if len(param):
            whoTo = param[0]
        else:
            whoTo = txfrrecip[who]
        self.tradeDVHs[who].Add(self.tradeDVHs[who].session.dealTransfer(self.tradeDVHs[who].Latest(), toRecips = self.users[whoTo]))
        if who not in self.defaultUsers[who[0]]:
            # Supertransfer
            if self.awaitingAcknowledgement[whoTo]:
                self.tradeDVHs.expectNotification(who, None, "ForceAcknowledge")
                self.tradeDVHs[whoTo].ModifyExclude(remove = ["K"])
                self.awaitingAcknowledgement[whoTo] = False
            if self.pickedUp[who[0]]:
                self.tradeDVHs[self.DefUser(who)].ModifyExclude(add = ["K"])
                self.awaitingAcknowledgement[self.DefUser(who)] = True
                for u in self.awaitingAcknowledgement.keys():
                    if self.awaitingAcknowledgement[u]:
                        self.tradeDVHs.expectNotification(u, None, None, newState = SWDS_AwaitingAcknowledgement)
            else:
                # BUG!!!
                self.tradeDVHs.expectNotification(self.DefUser(who), None, None, newState = SWDS_PendingDirectDealWithMe)
                #self.tradeDVHs.expectNotification(self.DefUser(who), None, None, newState = SWDS_Terminated)
        if who[0] != "I":
            if not self.novationConsent or who[0] != "R":
                self.OldDVHs.expectNotification(who, "Novated" + self.suffix, "Transferred")
        if who[0] != "O" and self.pickedUp[who[0]]:
            self.NewDVHs.expectNotification(who, "New-Novated", "Transferred")
        self.tradeDVHs[self.DefUser(who)].ModifyExclude(remove = ["M"])
        if self.lastToAffirm == who[0] and not self.allAgreed():
            self.tradeDVHs[self.DefUser(who)].ModifyExclude(remove = ["L"])
        if self.pickedUp[who[0]] and not self.agreed[who[0]] or (who[0] == "O" and self.requiresReaffirm and self.allAgreed()):
            self.tradeDVHs[self.DefUser(who)].ModifyExclude(remove = ["A"])
        if self.allAgreed() and not self.requiresReaffirm:
            self.tradeDVHs[self.DefUser(who)].ModifyExclude(remove = ["R"])
        elif self.pickedUp[who[0]] and (not self.novationConsent or self.novationConsentRates or who[0] == "O"):
            self.tradeDVHs[self.DefUser(who)].ModifyExclude(remove = ["W"])
        elif not self.pickedUp[who[0]]:
            self.tradeDVHs[self.DefUser(who)].ModifyExclude(remove = ["P"])
            if not self.novationConsent or self.novationConsentRates:
                self.tradeDVHs[self.DefUser(who)].ModifyExclude(remove = ["J"])
        if who[0] != "O" and self.pickedUp[who[0]] and not self.allAgreed() and (self.novationConsent and not self.novationConsentRates):
            self.tradeDVHs[self.DefUser(who)].ModifyExclude(remove = ["D"])
        self.pickedUp[who[0]] = False
        self.defaultUsers[who[0]] = [whoTo]
        self.transferredAway = [who]
        self.tradeDVHs[whoTo].ModifyExclude(add = ["P"])
        if not self.pickedUp[who[0]]:
            self.tradeDVHs[whoTo].ModifyExclude(add = ["M"])
            if not self.novationConsent or self.novationConsentRates:
                self.tradeDVHs[whoTo].ModifyExclude(add = ["J"])
        if self.tradeDVHs[whoTo].session.logged_in:
            if self.allAgreed():
                if self.isRP:
                    self.tradeDVHs.expectNotification(whoTo, "New", "Pending", newState = SWDS_IncomingTransfer)
                else:
                    self.tradeDVHs.expectNotification(whoTo, "New", "Done", newState = SWDS_IncomingTransfer)
            else:
                expectedDealState = SWDS_IncomingTransfer if self.everPickedUp[who[0]] else SWDS_PendingDirectDealWithMe
                for user in self.users.keys():
                    if user not in [whoTo, who] and not self.novationConsent and user in self.originallyAddressedTo[whoTo[0]]:
                        self.tradeDVHs.expectNotification(user, "New", "Pending", newState = expectedDealState)
                self.tradeDVHs.expectNotification(whoTo, "New", "Pending", newState = expectedDealState)

        # FIXME:
        if self.draftNovate:
            self.dvhSets.checkConsistent = False
            self.dvhSets2.checkConsistent = False

    # BUG37715 workaround
    def uniamendWithRetryOnOutOfDate(self, session, dvh):
        try:
            session.updatePrivateData(dvh, rc = [SWERR_Success])
        except APIError,ex:
            if ex.return_code == SWERR_HandleNotLatest:
                logger.info("BUG37715 Workaround invoked")
                dealId, maj, prov, side = session.DealGetIDVersionsAndSide(dvh)
                dvh = session.latestDVHFromAppId(dealId)
                session.participant.dvh2DealId[dvh] = dealId
                session.updatePrivateData(dvh)
            else:
                raise

    def UniamendsOld(self, who, param):
        if who not in self.defaultUsers[who[0]]:
            # Hacky, but gives good coverage of real world behaviour
            self.uniamendWithRetryOnOutOfDate(self.tradeDVHs[who].session, self.OldDVHs[who].Latest())
        else:
            self.OldDVHs[who].Add(self.tradeDVHs[who].session.updatePrivateData(self.OldDVHs[who].Latest()))

        if self.withdrawn:
            for u in self.tradeDVHs.keys():
                if u[0] == who[0] and self.awaitingAcknowledgement[u]:
                    self.tradeDVHs.expectNotification(u, "New", "Withdrawn", newState = SWDS_AwaitingAcknowledgement)
            self.OldDVHs.expectNotification(who, "Novated" + self.suffix, "Withdrawn")
        elif self.released[who[0]]:
            self.OldDVHs.expectNotification(who, "Novated" + self.suffix, "Released")
        elif self.feeAgreed and self.agreed["R"]:
            if not self.requiresReaffirm:
                self.tradeDVHs.expectNotification(self.DefUser(who), "New", "Done", newState = SWDS_AffirmedDeal)
                self.OldDVHs.expectNotification(who, "Novated" + self.suffix, "Done")
            else:
                self.tradeDVHs.expectNotification(self.DefUser(who), "New", "Pending", newState = SWDS_AwaitingMyAction)
                self.OldDVHs.expectNotification(who, "Novated" + self.suffix, "Pending")
        elif self.feeAgreed:
            if who[0] == "O":
                self.tradeDVHs.expectNotification(self.DefUser(who), "New", "Pending", newState = SWDS_IncomingRemainingAgreementPending)
            else:
                self.tradeDVHs.expectNotification(self.DefUser(who), "New", "Pending", newState = SWDS_AwaitingMyAction)
            self.OldDVHs.expectNotification(who, "Novated" + self.suffix, "Pending")
        elif who[0] == "O" and self.pickedUp["I"]:
            if self.inControl == who[0]:
                self.tradeDVHs.expectNotification(self.DefUser(who), "New", "Pending", newState = SWDS_AwaitingMyAction)
            else:
                self.tradeDVHs.expectNotification(self.DefUser(who), "New", "Pending", newState = SWDS_AwaitingCptyAction)
            self.OldDVHs.expectNotification(who, "Novated" + self.suffix, "Pending")
        elif who[0] == "R" and self.pickedUp[who[0]]:
            if self.earlyAffirm:
                self.tradeDVHs.expectNotification(self.DefUser(who), "New", "Pending", newState = SWDS_AwaitingCptyAction)
            else:
                self.tradeDVHs.expectNotification(self.DefUser(who), "New", "Pending", newState = SWDS_NovationFeeAgreementPending)
            self.OldDVHs.expectNotification(who, "Novated" + self.suffix, "Pending")
        else:
            self.tradeDVHs.expectNotification(self.DefUser(who), "New", "Pending", newState = SWDS_PendingDirectDealWithCpty)
            self.OldDVHs.expectNotification(who, "Novated" + self.suffix, "Pending")

    def UniamendsNew(self, who, param):
        if who not in self.defaultUsers[who[0]]:
            # Hacky, but gives good coverage of real world behaviour
            self.uniamendWithRetryOnOutOfDate(self.tradeDVHs[who].session, self.NewDVHs[who].Latest())
        else:
            self.NewDVHs[who].Add(self.tradeDVHs[who].session.updatePrivateData(self.NewDVHs[who].Latest()))

        if self.withdrawn:
            for u in self.tradeDVHs.keys():
                if u[0] == who[0] and self.awaitingAcknowledgement[u]:
                    self.tradeDVHs.expectNotification(u, "New", "Withdrawn", newState = SWDS_AwaitingAcknowledgement)
            self.NewDVHs.expectNotification(who, "New-Novated", "Withdrawn")
        elif self.released[who[0]]:
            self.NewDVHs.expectNotification(who, "New-Novated", "Released")
        elif self.feeAgreed and self.agreed["R"]:
            if not self.requiresReaffirm and self.agreed["I"]:
                self.tradeDVHs.expectNotification(self.DefUser(who), "New", "Done", newState = SWDS_AffirmedDeal)
                self.NewDVHs.expectNotification(who, "New-Novated", "Done")
            else:
                if who[0] == "I":
                    expectedAction = SWDS_AwaitingMyAction if self.inControl == who[0] else SWDS_NovationFeeAgreedWithCounterparty
                    self.tradeDVHs.expectNotification(self.DefUser(who), "New", "Pending", newState = expectedAction)
                else:
                    if self.feeReverted:
                        self.tradeDVHs.expectNotification(self.DefUser(who), "New", "Pending", newState = SWDS_NovationFeeAgreementPending)
                    else:
                        self.tradeDVHs.expectNotification(self.DefUser(who), "New", "Pending", newState = SWDS_AwaitingCptyAction)
                self.NewDVHs.expectNotification(who, "New-Novated", "Pending")
        elif self.feeAgreed:
            if who[0] == "I":
                self.tradeDVHs.expectNotification(self.DefUser(who), "New", "Pending", newState = SWDS_NovationFeeAgreedWithCounterparty)
            else:
                self.tradeDVHs.expectNotification(self.DefUser(who), "New", "Pending", newState = SWDS_AwaitingMyAction)
            self.NewDVHs.expectNotification(who, "New-Novated", "Pending")
        elif self.pickedUp[who[0]]:
            if who[0] == "I" or self.earlyAffirm:
                expectedAction = SWDS_AwaitingMyAction if self.inControl == who[0] else SWDS_AwaitingCptyAction
                self.tradeDVHs.expectNotification(self.DefUser(who), "New", "Pending", newState = expectedAction)
            else:
                self.tradeDVHs.expectNotification(self.DefUser(who), "New", "Pending", newState = SWDS_NovationFeeAgreementPending)
            self.NewDVHs.expectNotification(who, "New-Novated", "Pending")
        else:
            self.tradeDVHs.expectNotification(self.DefUser(who), "New", "Pending", newState = SWDS_PendingDirectDealWithCpty)
            self.NewDVHs.expectNotification(who, "New-Novated", "Pending")

    def Reject(self, who, param):
        # TODO FIXME
        self.dvhSets2.skipBrokenChecksOnNovations = True

        self.tradeDVHs[who].Add(self.tradeDVHs[who].session.dealReject(self.tradeDVHs[who].Latest()))
        self.tradeDVHs[who].ModifyExclude(remove = ["P", "M"])
        if not self.novationConsent or self.novationConsentRates or who[0] == "O":
            self.tradeDVHs[who].ModifyExclude(remove = ["J"])

        self.OldDVHs.ModifyExcludeSide("O", add = ["SPT"])
        self.OldDVHs.ModifyExcludeSide("R", add = ["SPT"])

        if self.lastToAffirm != "-" and self.pickedUp[self.lastToAffirm]:
            self.tradeDVHs[self.DefUser(self.lastToAffirm)].ModifyExclude(remove = ["L"])

        if self.pickedUp[self.inControl]:
            if self.inControl != "R":
                if not self.tradeDVHs.IsSingleSided(self.inControl):
                    self.tradeDVHs[self.DefUser(self.inControl)].ModifyExclude(remove = ["A"])

        if not self.tradeDVHs.IsSingleSided("R") and self.pickedUp["R"] and not self.agreed["R"]:
            self.tradeDVHs[self.DefUser("R")].ModifyExclude(remove = ["A"])

        for u in [self.DefUser(s) for s in self.allActive]:
            if u != who:
                if self.pickedUp[u[0]]:
                    self.tradeDVHs.expectNotification(u, "New", "Withdrawn", newState = SWDS_AwaitingAcknowledgement, privateVer = self.tradeDVHs[u].lastPrivateVer + 1)
                    self.tradeDVHs[u].ModifyExclude(add = ["K"])
                    self.awaitingAcknowledgement[u] = True
                    if not self.novationConsent or self.novationConsentRates or u[0] == "O":
                        self.tradeDVHs[u].ModifyExclude(remove = ["W"])

                    if u[0] != "O":
                        self.NewDVHs.expectNotification(u, "New-Novated", "Cancelled", privateVer = self.NewDVHs[u].lastPrivateVer + 1)
                    if u[0] != "I":
                        if not self.novationConsent or u[0] != "R":
                            self.OldDVHs.expectNotification(u, "Novated" + self.suffix, "Cancelled", privateVer = self.OldDVHs[u].lastPrivateVer + 1)
                else:
                    self.tradeDVHs.expectNotification(u, "New", "Withdrawn", newState = SWDS_Terminated)
                    self.tradeDVHs[u].ModifyExclude(remove = ["P"])

                    if u[0] == self.initiator[0]:
                        self.OldDVHs.expectNotification(u, "Novated" + self.suffix, "Cancelled", privateVer = 2)
                        if u[0] == "R":
                            self.NewDVHs.expectNotification(u, "New-Novated" + self.suffix, "Cancelled", privateVer = 2)
                        if not self.pickedUp[u[0]]:
                            self.tradeDVHs[u].ModifyExclude(remove = ["J", "M"])
                    else:
                        self.tradeDVHs[u].ModifyExclude(remove = ["J"])

                # Seems like a bug to me - you can chat before pickup, but
                # not before transfer pickup
                if self.pickedUp[u[0]] or not self.everPickedUp[u[0]]:
                    self.tradeDVHs[u].ModifyExclude(remove = ["M"])

        self.withdrawn = True
        self.dvhSets2.checkConsistent = False # BUG33384
        if not self.tradeDVHs.IsSingleSided("I"):
            self.dvhSets.checkSWDML = False
            self.dvhSets2.checkSWDML = False
            self.dvhSets.checkNotAllowedFns = False
            self.dvhSets2.checkNotAllowedFns = False

    def Withdraw(self, who, param):
        # TODO FIXME
        self.dvhSets2.skipBrokenChecksOnNovations = True

        self.tradeDVHs[who].Add(self.tradeDVHs[who].session.dealWithdraw(self.tradeDVHs[who].Latest()))

        for u in [self.DefUser(s) for s in self.allActive]:
            self.tradeDVHs[u].ModifyExclude(remove = ["M"])
            if self.pickedUp[u[0]]:
                if not self.novationConsent or self.novationConsentRates or u[0] == "O":
                    self.tradeDVHs[u].ModifyExclude(remove = ["W"])

        if self.pickedUp[self.inControl]:
            self.tradeDVHs[self.DefUser(self.inControl)].ModifyExclude(remove = ["A"])

        if self.pickedUp["R"] and self.inControl != "R" and not self.agreed["R"]:
            self.tradeDVHs[self.DefUser("R")].ModifyExclude(remove = ["A"])

        if self.agreed["R"] and not self.inPending and self.lastToAffirm != "R":
            self.tradeDVHs[self.DefUser("R")].ModifyExclude(remove = ["L"])

        if self.feeAgreed and not self.agreed["R"] and self.lastToAffirm != "I":
            self.tradeDVHs[self.DefUser("I")].ModifyExclude(remove = ["L"])

        if self.lastToAffirm != '-':
            if not self.novationConsent or self.novationConsentRates or (self.lastToAffirm != "I" and not self.inPending):
                self.tradeDVHs[self.DefUser(self.lastToAffirm)].ModifyExclude(remove = ["L"])
            if self.lastToAffirm != "O" and self.requiresReaffirm and not self.inPending:
                self.tradeDVHs[self.DefUser("O")].ModifyExclude(remove = ["L"])

        self.OldDVHs.ModifyExcludeSide("O", add = ["SPT"])
        self.OldDVHs.ModifyExcludeSide("R", add = ["SPT"])

        for u in [self.DefUser(s) for s in self.allActive]:
            if who != u:
                if self.pickedUp[u[0]]:
                    lastPrivateVer = (self.OldDVHs[u].lastPrivateVer if u[0] == "O" else self.NewDVHs[u].lastPrivateVer) + 1
                    self.tradeDVHs.expectNotification(u, "New", "Withdrawn", newState = SWDS_AwaitingAcknowledgement, privateVer = lastPrivateVer)
                    self.tradeDVHs[u].ModifyExclude(add = ["K"])
                    self.awaitingAcknowledgement[u] = True
                else:
                    self.tradeDVHs.expectNotification(u, "New", "Withdrawn", newState = SWDS_Terminated, privateVer = 0)
                    self.tradeDVHs[u].ModifyExclude(remove = ["P"])
                    if not self.novationConsent or self.novationConsentRates or u[0] == "O":
                        self.tradeDVHs[u].ModifyExclude(remove = ["J"])

        if self.pickedUp["I"]:
            if who[0] == 'I':
                self.NewDVHs.expectNotification(self.DefUser("I"), "New-Novated", "Withdrawn", privateVer = self.NewDVHs[self.DefUser("I")].lastPrivateVer + 1)
            else:
                self.NewDVHs.expectNotification(self.DefUser("I"), "New-Novated", "Cancelled", privateVer = self.NewDVHs[self.DefUser("I")].lastPrivateVer + 1)

        if self.pickedUp["R"]:
            if who[0] == 'R':
                self.NewDVHs.expectNotification(self.DefUser("R"), "New-Novated", "Withdrawn", privateVer = self.NewDVHs[self.DefUser("R")].lastPrivateVer + 1)
                if not self.novationConsent:
                    self.OldDVHs.expectNotification(self.DefUser("R"), "Novated" + self.suffix, "Withdrawn", privateVer = self.OldDVHs[self.DefUser("R")].lastPrivateVer + 1)
            else:
                self.NewDVHs.expectNotification(self.DefUser("R"), "New-Novated", "Cancelled", privateVer = self.NewDVHs[self.DefUser("R")].lastPrivateVer + 1)
                if not self.novationConsent:
                    self.OldDVHs.expectNotification(self.DefUser("R"), "Novated" + self.suffix, "Cancelled", privateVer = self.OldDVHs[self.DefUser("R")].lastPrivateVer + 1)

        if self.pickedUp["O"]:
            privateVer = 0 if self.tradeDVHs.IsSingleSided("O") else self.OldDVHs[self.DefUser("O")].lastPrivateVer + 1
            if who[0] == 'O':
                self.OldDVHs.expectNotification(self.DefUser("O"), "Novated" + self.suffix, "Withdrawn", privateVer = privateVer)
            else:
                self.OldDVHs.expectNotification(self.DefUser("O"), "Novated" + self.suffix, "Cancelled", privateVer = privateVer)

        self.withdrawn = True
        self.dvhSets2.checkConsistent = False # BUG33384

    def Acknowledge(self, who, param):
        olddvh = self.tradeDVHs[who].Latest()
        newdvh = self.tradeDVHs[who].session.dealAcknowledge(olddvh)
        if newdvh != olddvh:
            self.tradeDVHs[who].Add(newdvh)
        self.tradeDVHs[who].ModifyExclude(remove = ["K"])
        self.awaitingAcknowledgement[who] = False
        if self.novationConsent and not self.novationConsentRates:
            self.tradeDVHs[who].ModifyExclude(remove = ["D"])
        if not self.pickedUp[who[0]]:
            self.tradeDVHs[who].ModifyExclude(remove = ["P"])
        if who[0] != "O":
            self.NewDVHs.expectNotification(who, "New-Novated", "CancelAcknowledged")
        if who[0] != "I":
            if not self.novationConsent or who[0] != "R":
                self.OldDVHs.expectNotification(who, "Novated" + self.suffix, "CancelAcknowledged")

    def IncomingAffirm(self, who, param):
        newDVH = self.tradeDVHs[who].session.dealAffirm(self.tradeDVHs[self.DefUser("I")].Latest())
        self.tradeDVHs[who].Add(newDVH)
        self.agreed["I"] = True
        self.inControl = 'R'
        self.tradeDVHs[self.DefUser("I")].ModifyExclude(remove = ["A"])

        if self.everPickedUp["R"]:
            if self.tradeDVHs.IsSingleSided("R"):
                self.agreed["R"] = True
            if not self.feeAgreed or self.isRP:
                if not self.novationConsent:
                    self.OldDVHs.expectNotification(self.DefUser("R"), "Novated" + self.suffix, "CptyAffirm")
                self.NewDVHs.expectNotification(self.DefUser("R"), "New-Novated", "CptyAffirm")
        if self.feeAgreed:
            self.tradeDVHs[self.DefUser("I")].Add(newDVH)
            self.lastToAffirm = self.movePull('I')
            if not self.agreed["R"]:
                self.tradeDVHs.expectNotification(self.DefUser("O"), "New", "Pending", newState = SWDS_IncomingRemainingAgreementPending)
                self.tradeDVHs.expectNotification(self.DefUser("R"), "New", "Pending", newState = SWDS_AwaitingMyAction)
                if not self.novationConsent:
                    self.OldDVHs.expectNotification(self.DefUser("R"), "Novated", "CptyAffirm")
                self.NewDVHs.expectNotification(self.DefUser("R"), "New-Novated", "CptyAffirm")
                self.NewDVHs.expectNotification(self.DefUser("I"), "New-Novated", "Affirm")
                self.tradeDVHs[self.DefUser("R")].ModifyExclude(add = ["A"])
            if self.requiresReaffirm:
                self.NewDVHs.expectNotification(self.DefUser("I"), "New-Novated", "Affirm")
            self.onceAllAffirmed('I', self.requiresReaffirm)
        else:
            self.lastToAffirm = self.movePull('I')
            if self.agreed["O"]:
                self.tradeDVHs.expectNotification(self.DefUser("I"), "New", "Pending", newState = SWDS_NovationFeeAgreedWithCounterparty)
                self.feeAgreed = True
                if self.requiresReaffirm:
                    self.tradeDVHs[self.DefUser("O")].ModifyExclude(add = ["L"])

            self.NewDVHs.expectNotification(self.DefUser("I"), "New-Novated", "Affirm")

            if self.pulledAnytimeFrom == "-":
                if self.pickedUp["O"]:
                    if self.feeAgreed:
                        self.tradeDVHs.expectNotification(self.DefUser("O"), "New", "Pending", newState = SWDS_IncomingRemainingAgreementPending)
                    else:
                        self.OldDVHs.expectNotification(self.DefUser("O"), "Novated" + self.suffix, "CptyAffirm")
                        self.tradeDVHs.expectNotification(self.DefUser("O"), "New", "Pending", newState = SWDS_AwaitingMyAction)
                        self.tradeDVHs[self.DefUser("O")].ModifyExclude(add = ["A"])
                else:
                    self.tradeDVHs.expectNotification(self.DefUser("O"), "New", "Pending", newState = SWDS_IncomingTransfer, privateVer = self.tradeDVHs[self.DefUser("O")].lastPrivateVer)
            else:
                if not self.earlyAffirm:
                    self.agreed["R"] = False
                if self.pickedUp["R"] and self.pulledAnytimeFrom == "I":
                    self.tradeDVHs[self.DefUser("R")].ModifyExclude(remove = ["L"])
                self.tradeDVHs.expectNotification(self.DefUser("O"), "New", "Pending", newState = SWDS_IncomingRemainingAgreementPending)

            if not self.pickedUp["R"]:
                if not self.agreed["R"]:
                    for user in self.users.keys():
                        if user != self.DefUser('R') and not self.novationConsent and user in self.originallyAddressedTo['R'] and user not in getattr(self, "transferredAway", []):
                            self.tradeDVHs.expectNotification(user, "New", "Pending", newState = SWDS_PendingDirectDealWithMe)
                            if getattr(self, "transferredAway", []):
                                self.OldDVHs.expectNotification(user, "Novated" + self.suffix, "CptyAffirm")
                    self.tradeDVHs.expectNotification(self.DefUser('R'), "New", "Pending", newState = SWDS_PendingDirectDealWithMe)
                else:
                    self.tradeDVHs.expectNotification(self.DefUser("R"), "New", "Pending", newState = SWDS_IncomingTransfer)
            elif not self.agreed["R"]:
                if self.feeAgreed:
                    self.tradeDVHs.expectNotification(self.DefUser("R"), "New", "Pending", newState = SWDS_AwaitingMyAction)
                else:
                    self.tradeDVHs.expectNotification(self.DefUser("R"), "New", "Pending", newState = SWDS_NovationFeeAgreementPending)
            else: # was an rp early affirm
                if not self.feeReverted or self.earlyAffirm:
                    if not self.tradeDVHs.IsSingleSided("R"):
                        if getattr(self, "rpAffirmedWithChangesOnPhase1", False):
                            self.tradeDVHs.expectNotification(self.DefUser("R"), "New", "Pending", newState = SWDS_AwaitingCptyAction)
                            self.OldDVHs.expectNotification(self.DefUser("R"), "Novated" + self.suffix, "CptyAffirm")
                            self.NewDVHs.expectNotification(self.DefUser("R"), "New-Novated" + self.suffix, "CptyAffirm")
                            self.tradeDVHs[self.DefUser("R")].ModifyExclude(add = ["L"]) # is removed later on
                            self.rpAffirmedWithChangesOnPhase1 = False
                        self.tradeDVHs.expectNotification(self.DefUser("R"), "New", "Pending", newState = SWDS_AwaitingCptyAction)
                        self.earlyAffirm = True
                else:
                    self.tradeDVHs.expectNotification(self.DefUser("R"), "New", "Pending", newState = SWDS_AwaitingMyAction)
                    self.agreed["R"] = False
                    self.earlyAffirm = False

            self.feeReverted = False
            self.pulledAnytimeFrom = "-"
            self.onceAllAffirmed('-', self.requiresReaffirm)

    def OutgoingAffirm(self, who, param):
        newDVH = self.tradeDVHs[who].session.dealAffirm(self.tradeDVHs[self.DefUser("O")].Latest())
        # Affirm without changes should not change the private version

        if self.requiresReaffirm:
            self.tradeDVHs[self.DefUser("O")].Add(newDVH, privateVer = self.tradeDVHs[self.DefUser("O")].lastPrivateVer)

        if self.inPending:
            self.agreed["O"] = True
            self.tradeDVHs[self.DefUser("O")].ModifyExclude(remove = ["A"])
            self.OldDVHs.expectNotification(self.DefUser("O"), "Novated" + self.suffix, "Done")

            self.inControl = 'I'
            if not self.earlyAffirm:
                self.tradeDVHs[self.DefUser("R")].ModifyExclude(add = ["L"])
            if self.lastToAffirm == "O":
                self.tradeDVHs[self.DefUser("O")].ModifyExclude(add = ["L"])

            self.onceAllAffirmed('O', False, True)
            self.requiresReaffirm = False
        else:
            if self.pulledAnytimeFrom == "-":
                if self.agreed["I"]:
                    self.tradeDVHs.expectNotification(self.DefUser("O"), "New", "Pending", newState = SWDS_IncomingRemainingAgreementPending, privateVer = self.OldDVHs[self.DefUser("O")].lastPrivateVer)
                    self.tradeDVHs.expectNotification(self.DefUser("I"), "New", "Pending", newState = SWDS_NovationFeeAgreedWithCounterparty)
                else:
                    self.tradeDVHs[self.DefUser("O")].Add(newDVH, privateVer = self.tradeDVHs[self.DefUser("O")].lastPrivateVer)
                    if self.pickedUp["I"]:
                        self.tradeDVHs.expectNotification(self.DefUser("I"), "New", "Pending", newState = SWDS_AwaitingMyAction)
                        self.NewDVHs.expectNotification(self.DefUser("I"), "New-Novated", "CptyAffirm")
                    else:
                        self.tradeDVHs.expectNotification(self.DefUser("I"), "New", "Pending", newState = SWDS_PendingDirectDealWithMe)
            elif self.pulledAnytimeFrom == "I":
                if self.pickedUp["I"]:
                    self.tradeDVHs.expectNotification(self.DefUser("I"), "New", "Pending", newState = SWDS_AwaitingMyAction)
            elif self.pulledAnytimeFrom == "R":
                self.tradeDVHs.expectNotification(self.DefUser("I"), "New", "Pending", newState = SWDS_NovationFeeAgreedWithCounterparty)
                self.tradeDVHs.expectNotification(self.DefUser("O"), "New", "Pending", newState = SWDS_IncomingRemainingAgreementPending, privateVer = self.OldDVHs[self.DefUser("O")].lastPrivateVer)

            if not self.pickedUp["R"]:
                self.tradeDVHs.expectNotification(self.DefUser("R"), "New", "Pending", newState = SWDS_PendingDirectDealWithMe)
            elif not self.agreed["R"] and not self.agreed["I"] and (self.pulledAnytimeFrom == "-" or self.pulledAnytimeFrom == "I"):
                if not self.novationConsent:
                    self.OldDVHs.expectNotification(self.DefUser("R"), "Novated" + self.suffix, "CptyAffirm")
                self.NewDVHs.expectNotification(self.DefUser("R"), "New-Novated", "CptyAffirm")
                self.tradeDVHs.expectNotification(self.DefUser("R"), "New", "Pending", newState = SWDS_NovationFeeAgreementPending)
            elif not self.agreed["R"]:
                self.tradeDVHs.expectNotification(self.DefUser("R"), "New", "Pending", newState = SWDS_AwaitingMyAction)
                if not self.novationConsent:
                    self.OldDVHs.expectNotification(self.DefUser("R"), "Novated" + self.suffix, "CptyAffirm")
                self.NewDVHs.expectNotification(self.DefUser("R"), "New-Novated", "CptyAffirm")
                if self.tradeDVHs.IsSingleSided("R"):
                    self.agreed["R"] = True
            else: # was an rp early affirm
                if not self.novationConsent:
                    self.OldDVHs.expectNotification(self.DefUser("R"), "Novated" + self.suffix, "CptyAffirm")
                if not self.IAmOnMultipleSides:
                    self.NewDVHs.expectNotification(self.DefUser("R"), "New-Novated", "CptyAffirm")
                else:
                    self.NewDVHs.expectNotification(self.DefUser("R"), "New-Novated", "Affirm")
                self.tradeDVHs.expectNotification(self.DefUser("R"), "New", "Pending", newState = SWDS_AwaitingCptyAction)

            self.lastToAffirm = self.movePull('O')
            self.agreed["O"] = True
            self.tradeDVHs[self.DefUser("O")].ModifyExclude(remove = ["A"])
            self.OldDVHs.expectNotification(self.DefUser("O"), "Novated" + self.suffix, "Affirm")

            # OR pulled but affirm with no change
            if self.pulledAnytimeFrom == "R":
                self.agreed["I"] = True
            elif self.pulledAnytimeFrom == "I":
                self.feeAgreed = False
                self.agreed["I"] = False
                self.NewDVHs.expectNotification(self.DefUser("I"), "New-Novated", "CptyAffirm")

            self.pulledAnytimeFrom = "-"

            if self.agreed["I"]:
                self.feeAgreed = True
                if not self.agreed["R"]:
                    self.tradeDVHs[self.DefUser("I")].ModifyExclude(add = ["L"])

            if self.agreed["I"]:
                self.inControl = 'R'
            else:
                if self.pickedUp["I"]:
                    self.tradeDVHs[self.DefUser("I")].ModifyExclude(add = ["A"])
                self.inControl = 'I'

            if self.agreed["I"] and self.agreed["O"]:
                self.feeAgreed = True

            if self.pulledAnytimeFrom == "-":
                self.onceAllAffirmed('O', self.requiresReaffirm)

    def AffirmDraft(self, who, param):
        newDVH = self.tradeDVHs[who].session.dealAffirm(self.tradeDVHs[who].Latest())
        # Affirm without changes should not change the private version

        self.tradeDVHs[who].Add(newDVH, privateVer = self.tradeDVHs[who].lastPrivateVer)
        for user in self.users.keys():
            if user != self.DefUser('I') and user in self.originallyAddressedTo['I']:
                self.tradeDVHs.expectNotification(user, "New", "Pending", newState = SWDS_PendingDirectDealWithMe)
        self.tradeDVHs.expectNotification(self.DefUser("I"), "New", "Pending", newState = SWDS_PendingDirectDealWithMe)
        if who[0] == "R":
            self.tradeDVHs.expectNotification(self.DefUser("I"), "New", "Pending", newState = SWDS_PendingDirectDealWithMe)
        if who[0] == "O":
            for user in self.users.keys():
                if user != self.DefUser('R') and not self.novationConsent and user in self.originallyAddressedTo['R']:
                    self.tradeDVHs.expectNotification(user, "New", "Pending", newState = SWDS_PendingDirectDealWithMe)
            self.tradeDVHs.expectNotification(self.DefUser("R"), "New", "Pending", newState = SWDS_PendingDirectDealWithMe)

        self.tradeDVHs[who].ModifyExclude(add = ["L", "W"], remove = ["A"])
        self.OldDVHs.expectNotification(who, "Novated" + self.suffix, "Sent", newState = SWDS_DealUpdated)
        if who[0] == "R":
            self.NewDVHs.expectNotification(who, "New-Novated" + self.suffix, "Sent", newState = SWDS_DealUpdated)
            self.OldDVHs.expectNotification(who, "Novated" + self.suffix, "Affirm", newState = SWDS_DealUpdated)
            self.NewDVHs.expectNotification(who, "New-Novated" + self.suffix, "Affirm", newState = SWDS_DealUpdated)
            self.tradeDVHs.expectNotification(who, "New", "Pending", newState = SWDS_AwaitingCptyAction) # Nov Conf

        for user in self.users.keys():
            if user != self.DefUser('I') and user in self.originallyAddressedTo['I']:
                self.tradeDVHs[user].ModifyExclude(add = ["P", "J", "M"])
        self.tradeDVHs[self.DefUser("I")].ModifyExclude(add = ["P", "J", "M"])
        if who[0] == "O":
            for user in self.users.keys():
                if user != self.DefUser('R') and not self.novationConsent and user in self.originallyAddressedTo['R']:
                    self.tradeDVHs[user].ModifyExclude(add = ["P", "J", "M"])
            self.tradeDVHs[self.DefUser("R")].ModifyExclude(add = ["P", "J", "M"])

        self.inControl = 'I'
        if who[0] == "R":
            self.earlyAffirm = True

    def DeleteDraft(self, who, param):
        assert who[0] == 'O'
        newDVH = self.tradeDVHs[who].session.dealDeleteDraft(self.tradeDVHs[who].Latest())

        self._preamble()
        self._postSetup(who)

    def __FeeXML(self, dealXML, who, param):
        novationType = "NovationConsent" if self.novationConsent else "Novation"
        paymentXml = \
            GetPaymentXml(novationType, payer = "partyA" if self.initiator[0] == "O" else "partyB", \
                            receiver = "partyC", amount = self.novationFeeAmount, useHash = not self.novationConsent)
        dealXML = SetNovationFee(dealXML, paymentXml)

        self.novationFeeAmount = self.novationFeeAmount + 11

        return dealXML

    def IncomingAdjustsFee(self, who, param):
        dealXML = self.__FeeXML(self.tradeDVHs[who].session.DealGetSWDML(SWML_RECOMMENDED, self.tradeDVHs[self.DefUser("I")].Latest()), who, param)

        self.tradeDVHs[self.DefUser("I")].Add(self.tradeDVHs[who].session.dealAffirm(self.tradeDVHs[self.DefUser("I")].Latest(), deal = dealXML))
        self.lastToAffirm = self.movePull('I')
        self.inControl = 'O'
        self.agreed["I"] = True
        self.agreed["O"] = False
        self.feeAgreed = False

        self.NewDVHs.expectNotification(self.DefUser("I"), "New-Novated", "Affirm")

        self.tradeDVHs.expectNotification(self.DefUser("O"), "New", "Pending", newState = SWDS_AwaitingMyAction)
        self.OldDVHs.expectNotification(self.DefUser("O"), "Novated" + self.suffix, "CptyAffirm")

        if self.tradeDVHs.IsSingleSided("O"):
            self.agreed["O"] = True
            self.feeAgreed = True
            self.tradeDVHs.expectNotification(self.DefUser("I"), "New", "Pending", newState = SWDS_NovationFeeAgreedWithCounterparty)

        if self.pickedUp["R"]:
            if not self.novationConsent:
                self.OldDVHs.expectNotification(self.DefUser("R"), "Novated" + self.suffix, "CptyAffirm")
            self.NewDVHs.expectNotification(self.DefUser("R"), "New-Novated", "CptyAffirm")

        if self.agreed["R"]:
            self.tradeDVHs.expectNotification(self.DefUser("R"), "New", "Pending", newState = SWDS_AwaitingCptyAction)
            if self.tradeDVHs.IsSingleSided("O"):
                self.tradeDVHs.expectNotification(self.DefUser("R"), "New", "Pending", newState = SWDS_AwaitingCptyAction) # MWDEV-????? - AwaitingMyAction
                self.OldDVHs.expectNotification(self.DefUser("R"), "Novated" + self.suffix, "CptyAffirm")
                self.NewDVHs.expectNotification(self.DefUser("R"), "New-Novated", "CptyAffirm")
        elif self.pickedUp["R"]:
            self.tradeDVHs.expectNotification(self.DefUser("R"), "New", "Pending", newState = SWDS_NovationFeeAgreementPending)
            if self.tradeDVHs.IsSingleSided("O"):
                self.tradeDVHs.expectNotification(self.DefUser("R"), "New", "Pending", newState = SWDS_AwaitingMyAction)
                self.OldDVHs.expectNotification(self.DefUser("R"), "Novated" + self.suffix, "CptyAffirm")
                self.NewDVHs.expectNotification(self.DefUser("R"), "New-Novated", "CptyAffirm")
        else:
            self.tradeDVHs.expectNotification(self.DefUser("R"), "New", "Pending", newState = SWDS_PendingDirectDealWithMe)
            if self.tradeDVHs.IsSingleSided("O"):
                self.tradeDVHs.expectNotification(self.DefUser("R"), "New", "Pending", newState = SWDS_PendingDirectDealWithMe)

        self.tradeDVHs[self.DefUser("I")].ModifyExclude(remove = ["A"])
        self.tradeDVHs[self.DefUser("O")].ModifyExclude(add = ["A"])

        if self.tradeDVHs.IsSingleSided("O"):
            self.onceAllAffirmed('-', self.requiresReaffirm)

    def OutgoingAdjustsFee(self, who, param):
        novationType = "NovationConsent" if self.novationConsent else "Novation"
        receiver = "partyC" if self.novationConsent else None
        paymentXml = \
            GetPaymentXml(novationType, receiver=receiver, amount = self.novationFeeAmount, useHash = not self.novationConsent)
        dealXML = SetNovationFee( \
            self.tradeDVHs[who].session.DealGetSWDML(SWML_RECOMMENDED, self.tradeDVHs[self.DefUser("O")].Latest()), \
            paymentXml)

        self.novationFeeAmount = self.novationFeeAmount + 13

        self.tradeDVHs[self.DefUser("O")].Add(self.tradeDVHs[who].session.dealAffirm(self.tradeDVHs[self.DefUser("O")].Latest(), deal = dealXML))
        if self.inPending:
            if not self.earlyAffirm:
                self.tradeDVHs[self.DefUser("R")].ModifyExclude(add = ["A"])
            else:
                self.tradeDVHs[self.DefUser("R")].ModifyExclude(add = ["L"])
            self.feeReverted = True
            self.inPending = False
            self.feeAgreed = False
            self.agreed["I"] = False

        if not self.feeReverted:
            self.lastToAffirm = self.movePull('O')
        else:
            self.lastToAffirm = "O"
            self.tradeDVHs[self.DefUser("O")].ModifyExclude(add = ["L"])

        self.inControl = 'I'
        self.agreed["O"] = True
        self.agreed["I"] = False
        self.feeAgreed = False

        self.OldDVHs.expectNotification(self.DefUser("O"), "Novated" + self.suffix, "Affirm")

        if self.pickedUp["I"]:
            self.tradeDVHs.expectNotification(self.DefUser("I"), "New", "Pending", newState = SWDS_AwaitingMyAction)
            self.NewDVHs.expectNotification(self.DefUser("I"), "New-Novated", "CptyAffirm")
        else:
            self.tradeDVHs.expectNotification(self.DefUser("I"), "New", "Pending", newState = SWDS_PendingDirectDealWithMe)

        if self.agreed["R"] or self.feeReverted:
            if self.pickedUp["R"]:
                if not self.novationConsent:
                    self.OldDVHs.expectNotification(self.DefUser("R"), "Novated" + self.suffix, "CptyAffirm")
                self.NewDVHs.expectNotification(self.DefUser("R"), "New-Novated", "CptyAffirm")
                if self.earlyAffirm:
                    self.tradeDVHs.expectNotification(self.DefUser("R"), "New", "Pending", newState = SWDS_AwaitingCptyAction)
                else:
                    self.tradeDVHs.expectNotification(self.DefUser("R"), "New", "Pending", newState = SWDS_NovationFeeAgreementPending)
            else:
                self.tradeDVHs.expectNotification(self.DefUser("R"), "New", "Pending", newState = SWDS_PendingDirectDealWithMe)
        elif self.pickedUp["R"]:
            if not self.novationConsent:
                self.OldDVHs.expectNotification(self.DefUser("R"), "Novated" + self.suffix, "CptyAffirm")
            self.NewDVHs.expectNotification(self.DefUser("R"), "New-Novated", "CptyAffirm")
            self.tradeDVHs.expectNotification(self.DefUser("R"), "New", "Pending", newState = SWDS_NovationFeeAgreementPending)
        else:
            self.tradeDVHs.expectNotification(self.DefUser("R"), "New", "Pending", newState = SWDS_PendingDirectDealWithMe)
        self.tradeDVHs[self.DefUser("O")].ModifyExclude(remove = ["A"])
        if self.pickedUp["I"]:
            self.tradeDVHs[self.DefUser("I")].ModifyExclude(add = ["A"])

    def RemainingAffirm(self, who, what):
        # Bug 44401/Bug44402
        pd = "<PrivateData/>"
        expectedPrivateVer = 1
        if self.novationConsent and not self.novationConsentRates:
            from time import time
            pd = "<PrivateData><swPrivateTradeId>%s</swPrivateTradeId></PrivateData>" % str(time())
            if self.tradeDVHs[who].lastPrivateVer:
                expectedPrivateVer = self.tradeDVHs[who].lastPrivateVer + 1
                self.NewDVHs[who].lastPrivateVer += 1

        self.tradeDVHs[self.DefUser("R")].Add(self.tradeDVHs[who].session.dealAffirm(self.tradeDVHs[self.DefUser("R")].Latest(), privateData = pd), privateVer = expectedPrivateVer)

        if self.feeAgreed:
            self.inControl = 'I'
            prevLastToAffirm = self.lastToAffirm
            self.lastToAffirm = self.movePull('R')
            if prevLastToAffirm == "O" and self.requiresReaffirm:
                self.tradeDVHs[self.DefUser("O")].ModifyExclude(add = ["L"])
            if prevLastToAffirm == "O":
                self.tradeDVHs[self.DefUser("I")].ModifyExclude(remove = ["L"])
            self.earlyAffirm = False
            if not self.agreed["I"]:
                self.tradeDVHs.expectNotification(self.DefUser("O"), "New", "Pending", newState = SWDS_IncomingRemainingAgreementPending)
                self.tradeDVHs.expectNotification(self.DefUser("I"), "New", "Pending", newState = SWDS_AwaitingMyAction)
                self.NewDVHs.expectNotification(self.DefUser("I"), "New-Novated", "CptyAffirm")
                self.NewDVHs.expectNotification(self.DefUser("R"), "New-Novated", "Affirm")
                if not self.novationConsent:
                    self.OldDVHs.expectNotification(self.DefUser("R"), "Novated", "Affirm")
        else:
            # BUG33386
            pass

            self.dvhSets2.checkConsistent = False

            self.tradeDVHs[self.DefUser("R")].ModifyExclude(add = ["L"])
            self.earlyAffirm = True
            if not self.novationConsent:
                self.OldDVHs.expectNotification(self.DefUser("R"), "Novated" + self.suffix, "Affirm")
            self.NewDVHs.expectNotification(self.DefUser("R"), "New-Novated", "Affirm")

            if self.initiator[0] == "R":
                if self.everPickedUp["I"]:
                    self.tradeDVHs.expectNotification(self.DefUser("I"), "New", "Pending", newState = SWDS_AwaitingMyAction)
                    self.NewDVHs.expectNotification(self.DefUser("I"), "New-Novated", "CptyAffirm")
                else:
                    self.tradeDVHs.expectNotification(self.DefUser("I"), "New", "Pending", newState = SWDS_PendingDirectDealWithMe)

        self.agreed["R"] = True
        self.tradeDVHs[self.DefUser("R")].ModifyExclude(remove = ["A"])

        self.onceAllAffirmed('R', self.requiresReaffirm)

    def AffirmWithChanges(self, who, param):
        if who[0] == "I":
            self.IncomingAffirmWithChanges(who, param)
        elif who[0] == "O":
            self.OutgoingAffirmWithChanges(who, param)
        else:
            assert who[0] == "R"
            self.RemainingAffirmWithChanges(who, param)

    def __AffirmWithChanges(self, who, param):
        ### Default is 4Way. Parameters can be "4", "ND", "NR", "NA", "NT"
        def ChangeNovationDates():
            swdml = Parse(self.tradeDVHs[who].session.DealGetSWDML(SWML_RECOMMENDED, self.tradeDVHs[who].Latest()))
            novationDate = GetValue(swdml, "novationDate")
            novationTradeDate = GetValue(swdml, "novationTradeDate").split('-')
            novationTradeDate = datetime.date(int(novationTradeDate[0]), int(novationTradeDate[1]), int(novationTradeDate[2]))
            newDate =  (novationTradeDate - datetime.timedelta(-1)).isoformat()
            swdml = SetValue(swdml, "novationTradeDate", newDate)
            return SetValue(swdml, "novationDate", newDate)

        def ChangeNovatedAmount():
            swdml = Parse(self.tradeDVHs[who].session.DealGetSWDML(SWML_RECOMMENDED, self.tradeDVHs[who].Latest()))
            notionalTagName = "//fpml:calculationAmount/fpml:amount" if self.novationConsent else "initialValue"
            return SetValue(swdml, "//fpml:novatedAmount/fpml:amount", str(int(float(GetValue(swdml, notionalTagName)) * 50.0) / 100.0))

        def ChangeNovation4Way():
            swdml = Parse(self.tradeDVHs[who].session.DealGetSWDML(SWML_RECOMMENDED, self.tradeDVHs[who].Latest()))
            tradeTagName = "trade" if not self.novationConsent else "swOfflineTrade"
            return SetNovation4Way(swdml, self.tradeDVHs[self.DefUser("R")].session.legalEntities[1], tradeTagName = tradeTagName, useHash = not self.novationConsent)

        def ChangePartyA():
            swdml = Parse(self.tradeDVHs[who].session.DealGetSWDML(SWML_RECOMMENDED, self.tradeDVHs[who].Latest()))
            swdml = SetValue(swdml, "//fpml:party[@id='partyC']/fpml:partyId", self.tradeDVHs[self.DefUser("I")].session.legalEntities[1].bic)
            return SetValue(swdml, "//fpml:party[@id='partyC']/fpml:partyName", self.tradeDVHs[self.DefUser("I")].session.legalEntities[1].longName)

        def ChangeNewTrade():
            swdml = Parse(self.tradeDVHs[who].session.DealGetSWDML(SWML_RECOMMENDED, self.tradeDVHs[who].Latest()))
            dfInfo = swTradeEventReportingDetails(
                        swReportingRegimeInformation(swUniqueTransactionId('', ''),
                        swJurisdiction='DoddFrank',
                        swObligatoryReporting=True,
                        swReportingCounterpartyReference={'href': 'partyA'}))
            return ImportFragmentAfter(Parse(swdml), '//swml:swLongFormTrade', dfInfo, namespace='swml')

        def ChangeFeeAndNewTrade():
            return self.__FeeXML(ChangeNewTrade(), who, param)

        permittedActions = { "4"  : ChangeNovation4Way,
                             "NR"  : lambda : ToggleNonReliance(self.tradeDVHs[who].session.DealGetSWDML(SWML_RECOMMENDED, self.tradeDVHs[who].Latest()), \
                                          '<nonReliance/>'),
                             "ND"  : ChangeNovationDates,
                             "NA"  : ChangeNovatedAmount,
                             "PA"  : ChangePartyA,
                             "NT"  : ChangeNewTrade,
                             "NFT" : ChangeFeeAndNewTrade,
                           }
        return permittedActions.get(param[0], permittedActions.get("4"))()

    def OutgoingAffirm4(self, who, param):
        ### OUTGOING AFFIRM but toggles 4Way ###
        self.OutgoingAffirmWithChanges(who, ["4"])

    def OutgoingAffirmWithChanges(self, who, param):
        ### Default is 4Way. Parameters can be "4", "ND", "NR", "NA"
        dealXML = self.__AffirmWithChanges(who, param)

        if self.inPending:
            self.feeReverted = True
            self.feeAgreed = False
            self.inPending = False
            self.agreed["I"] = False
            if self.earlyAffirm:
                self.tradeDVHs[self.DefUser("R")].ModifyExclude(add = ["L"])

        self.tradeDVHs[self.DefUser("O")].Add(self.tradeDVHs[who].session.dealAffirm(self.tradeDVHs[self.DefUser("O")].Latest(), deal = dealXML))

        if not self.feeReverted:
            self.lastToAffirm = self.movePull('O')
        else:
            self.lastToAffirm = "O"
            self.tradeDVHs[self.DefUser("O")].ModifyExclude(add = ["L"])

        if self.feeAgreed:
            self.inControl = 'R'
        else:
            self.inControl = 'I'

        # Doesn't affect self.users["O1"]
        self.tradeDVHs[self.DefUser("O")].ModifyExclude(remove = ["A"])

        # if we early affirmed then this will be cancelled so affirm
        # will always be an option if we have picked up, but if we had
        # picked up, but not agreed, then its still an option, so don't
        # try and re-add it!
        if self.pickedUp["R"] and self.agreed["R"]:
            self.tradeDVHs[self.DefUser("R")].ModifyExclude(add = ["A"])
            if not self.feeAgreed and self.earlyAffirm:
                self.tradeDVHs[self.DefUser("R")].ModifyExclude(remove = ["L"])

        if not self.feeAgreed and self.pickedUp["I"]:
            self.tradeDVHs[self.DefUser("I")].ModifyExclude(add = ["A"])

        self.agreed["R"] = False
        self.agreed["O"] = True

        self.OldDVHs.expectNotification(self.DefUser("O"), "Novated" + self.suffix, "Affirm")

        if self.pickedUp["R"]:
            if self.feeAgreed:
                self.tradeDVHs.expectNotification(self.DefUser("R"), "New", "Pending", newState = SWDS_AwaitingMyAction)
            else:
                # if self.users["R1"] has agreed then that should not matter to notification received
                # since it will revert back to the state it was in before
                # because bilateral changes cxl the early affirm
                self.tradeDVHs.expectNotification(self.DefUser("R"), "New", "Pending", newState = SWDS_NovationFeeAgreementPending)
        else:
            self.tradeDVHs.expectNotification(self.DefUser("R"), "New", "Pending", newState = SWDS_PendingDirectDealWithMe)

        if self.pickedUp["R"]:
            if not self.novationConsent:
                self.OldDVHs.expectNotification(self.DefUser("R"), "Novated" + self.suffix, "CptyAffirm")
            self.NewDVHs.expectNotification(self.DefUser("R"), "New-Novated", "CptyAffirm")

        if self.pickedUp["I"]:
            self.NewDVHs.expectNotification(self.DefUser("I"), "New-Novated", "CptyAffirm")
            self.tradeDVHs.expectNotification(self.DefUser("I"), "New", "Pending", newState = SWDS_AwaitingMyAction)
        else:
            self.tradeDVHs.expectNotification(self.DefUser("I"), "New", "Pending", newState = SWDS_PendingDirectDealWithMe)

        self.earlyAffirm = False

    def IncomingAffirm4(self, who, param):
        ### INCOMING AFFIRM but toggles 4Way ###
        self.IncomingAffirmWithChanges(who, ["4"] if not self.novationConsent or self.novationConsentRates else ["NR"])

    def IncomingAffirmWithChanges(self, who, param):
        ### Default is 4Way. Parameters can be "4", "ND", "NR", "NA"
        dealXML = self.__AffirmWithChanges(who, param)

        self.tradeDVHs[self.DefUser("I")].Add(self.tradeDVHs[who].session.dealAffirm(self.tradeDVHs[self.DefUser("I")].Latest(), deal = dealXML))
        self.lastToAffirm = self.movePull('I')

        if param[0] in ["NT"]:
            self.feeAgreed = True

        if self.feeAgreed:
            self.inControl = 'R'
        else:
            self.inControl = 'O'

        # Doesn't affect self.users["O1"]
        self.tradeDVHs[self.DefUser("I")].ModifyExclude(remove = ["A"])

        # if we early affirmed then this will be cancelled so affirm
        # will always be an option if we have picked up, but if we had
        # picked up, but not agreed, then its still an option, so don't
        # try and re-add it!
        if self.pickedUp["R"] and self.agreed["R"]:
            self.tradeDVHs[self.DefUser("R")].ModifyExclude(add = ["A"])
            if not self.feeAgreed and self.earlyAffirm:
                self.tradeDVHs[self.DefUser("R")].ModifyExclude(remove = ["L"])

        if not self.feeAgreed:
            self.tradeDVHs[self.DefUser("O")].ModifyExclude(add = ["A"])

        self.agreed["R"] = False
        self.agreed["I"] = True
        if not self.feeAgreed:
            self.agreed["O"] = False

        self.NewDVHs.expectNotification(self.DefUser("I"), "New-Novated", "Affirm")

        prevFeeAgreed = self.feeAgreed
        if self.tradeDVHs.IsSingleSided("O") and not self.feeAgreed:
            self.agreed["O"] = True
            self.feeAgreed = True
            self.tradeDVHs.expectNotification(self.DefUser("I"), "New", "Pending", newState = SWDS_NovationFeeAgreedWithCounterparty)

        if not self.tradeDVHs.IsSingleSided("R"):
            if self.pickedUp["R"]:
                if self.tradeDVHs.IsSingleSided("O") and not prevFeeAgreed:
                    self.tradeDVHs.expectNotification(self.DefUser("R"), "New", "Pending", newState = SWDS_NovationFeeAgreementPending)
                    self.OldDVHs.expectNotification(self.DefUser("R"), "Novated" + self.suffix, "CptyAffirm")
                    self.NewDVHs.expectNotification(self.DefUser("R"), "New-Novated", "CptyAffirm")

                if not self.novationConsent:
                    self.OldDVHs.expectNotification(self.DefUser("R"), "Novated" + self.suffix, "CptyAffirm")
                self.NewDVHs.expectNotification(self.DefUser("R"), "New-Novated", "CptyAffirm")
                if self.feeAgreed:
                    self.tradeDVHs.expectNotification(self.DefUser("R"), "New", "Pending", newState = SWDS_AwaitingMyAction)
                else:
                    # if self.users["R1"] has agreed then that should not matter to notification received
                    # since it will revert back to the state it was in before
                    # because bilateral changes cxl the early affirm
                    self.tradeDVHs.expectNotification(self.DefUser("R"), "New", "Pending", newState = SWDS_NovationFeeAgreementPending)
            else:
                self.tradeDVHs.expectNotification(self.DefUser("R"), "New", "Pending", newState = SWDS_PendingDirectDealWithMe)
                if self.tradeDVHs.IsSingleSided("O"):
                    self.tradeDVHs.expectNotification(self.DefUser("R"), "New", "Pending", newState = SWDS_PendingDirectDealWithMe)

        if self.feeAgreed:
            self.tradeDVHs.expectNotification(self.DefUser("O"), "New", "Pending", newState = SWDS_IncomingRemainingAgreementPending)
            if param[0] == "NT":
                self.tradeDVHs.expectNotification(self.DefUser("I"), "New", "Pending", newState = SWDS_NovationFeeAgreedWithCounterparty)
                self.tradeDVHs[self.DefUser("R")].ModifyExclude(remove = ["L"])
        else:
            self.OldDVHs.expectNotification(self.DefUser("O"), "Novated" + self.suffix, "CptyAffirm")
            self.tradeDVHs.expectNotification(self.DefUser("O"), "New", "Pending", newState = SWDS_AwaitingMyAction)

    def RemainingAffirm4(self, who, param):
        ### REMAINING AFFIRM but toggles 4Way ###
        self.RemainingAffirmWithChanges(who, ["4"] if not self.novationConsent or self.novationConsentRates else ["NR"])

    def RemainingAffirmWithChanges(self, who, param):
        ### Default is 4Way. Parameters can be "4", "ND", "NR", "NA"
        if self.agreed["R"] and self.tradeDVHs.IsSingleSided("I"):
            return
        dealXML = self.__AffirmWithChanges(who, param)

        self.tradeDVHs[self.DefUser("R")].Add(self.tradeDVHs[who].session.dealAffirm(self.tradeDVHs[self.DefUser("R")].Latest(), deal = dealXML))

        self.rpAffirmedWithChangesOnPhase1 = not self.feeAgreed and self.initiator[0] == "R"

        # Doesn't affect self.users["O1"]
        self.tradeDVHs[self.DefUser("R")].ModifyExclude(remove = ["A"])
        if self.pickedUp["I"] and not self.rpAffirmedWithChangesOnPhase1 and self.inControl != "I":
            self.tradeDVHs[self.DefUser("I")].ModifyExclude(add = ["A"])

        self.lastToAffirm = self.movePull('R')
        self.inControl = 'I'
        self.agreed["R"] = True
        self.agreed["I"] = False if not self.tradeDVHs.IsSingleSided("I") else True

        if not self.novationConsent:
            self.OldDVHs.expectNotification(self.DefUser("R"), "Novated" + self.suffix, "Affirm")
        self.NewDVHs.expectNotification(self.DefUser("R"), "New-Novated", "Affirm")
        self.tradeDVHs.expectNotification(self.DefUser("O"), "New", "Pending", newState = SWDS_IncomingRemainingAgreementPending)

        if self.pickedUp["I"]:
            self.tradeDVHs.expectNotification(self.DefUser("I"), "New", "Pending", newState = SWDS_AwaitingMyAction)
            self.NewDVHs.expectNotification(self.DefUser("I"), "New-Novated", "CptyAffirm")
        else:
            self.tradeDVHs.expectNotification(self.DefUser("I"), "New", "Pending", newState = SWDS_PendingDirectDealWithMe)
        if self.tradeDVHs.IsSingleSided("I"):
            self.onceAllAffirmed('I', self.requiresReaffirm)

    def Pull(self, who, param):
        privateVer = self.tradeDVHs[who].lastPrivateVer if who[0] == "O" else None
        self.tradeDVHs[who].Add(self.tradeDVHs[who].session.dealPull(self.tradeDVHs[who].Latest()), privateVer=privateVer)
        self.tradeDVHs[who].ModifyExclude(add = ["A"], remove = ["L"])
        self.agreed[who[0]] = False
        if self.pickedUp[self.inControl]:
            self.tradeDVHs[self.DefUser(self.inControl)].ModifyExclude(remove = ["A"])
            if who[0] == "O" and self.inControl == "R" and self.feeAgreed:
                self.tradeDVHs.expectNotification(self.DefUser(self.inControl), "New", "Pending", newState = SWDS_NovationFeeAgreementPending)
            else:
                self.tradeDVHs.expectNotification(self.DefUser(self.inControl), "New", "Pending", newState = SWDS_AwaitingCptyAction)
        else:
            self.tradeDVHs.expectNotification(self.DefUser(self.inControl), "New", "Pending", newState = SWDS_PendingDirectDealWithMe)

        if self.feeAgreed:
            if who[0] == "O":
                if self.inControl == "I":
                    self.tradeDVHs.expectNotification(self.DefUser("R"), "New", "Pending", newState = SWDS_NovationFeeAgreementPending)
                else:
                    self.tradeDVHs.expectNotification(self.DefUser("I"), "New", "Pending", newState = SWDS_AwaitingCptyAction)
                self.feeAgreed = False
                if self.requiresReaffirm and self.pickedUp["R"]:
                    self.tradeDVHs[self.DefUser("R")].ModifyExclude(add = ["A"])
                    if self.agreed["R"]:
                        self.tradeDVHs[self.DefUser("R")].ModifyExclude(remove = ["L"])
                self.agreed["I"] = False
                self.agreed["R"] = False
                self.earlyAffirm = False
                self.feeReverted = True
                self.pulledAnytimeFrom = self.inControl

        self.lastToAffirm = "-"
        self.inControl = who[0]

    def RemainingPull(self, who, param):
        # remaining pulling should be invisible to everyone else so do not expect
        # to see much change
        self.tradeDVHs[self.DefUser("R")].Add(self.tradeDVHs[who].session.dealPull(self.tradeDVHs[self.DefUser("R")].Latest()), privateVer = self.tradeDVHs[self.DefUser("R")].lastPrivateVer)
        if self.feeAgreed:
            self.tradeDVHs.expectNotification(self.DefUser(self.inControl), "New", "Pending", newState = SWDS_NovationFeeAgreedWithCounterparty)
            self.agreed["I"] = False
            self.tradeDVHs[self.DefUser("R")].ModifyExclude(add = ["A"])
        else:
            self.tradeDVHs[self.DefUser("R")].ModifyExclude(add = ["A"], remove = ["L"])
        self.agreed["R"] = False

        # hack this for now
        if self.earlyAffirm:
            if self.inControl == "I":
                self.lastToAffirm = "O"
            else:
                self.lastToAffirm == "I"
        self.earlyAffirm = False

class TestNotifications(PyAPITestCase):

    # Create a deal and take it all the way to done
    def completeDirectDeal(self, users, actionSequence = [ "AS", "BP", "BA", "AR", "BR" ],
                           clearing=False, isLogoutLogin=False, backload=False, checkDUNotAllowed = True):
        engine = DirectDealEngine(
            users,
            clearing=clearing,
            isLogoutLogin=isLogoutLogin,
            backload=backload,
            checkDUNotAllowed = checkDUNotAllowed)
        self.test_trace = engine.Run(actionSequence)

        return engine.dealId

    # Create a brokered deal and take it all the way to done
    def completeBrokerDeal(self, users, \
            actionSequence = [ "KS", "AP", "AC", "BP", "BC", "AA", "BA", "AR", "BR" ], \
            isPreAccepted = False, isLogoutLogin = False):

        engine = BrokerDealEngine(users, isPreAccepted, isLogoutLogin)
        self.test_trace = engine.Run(actionSequence)

        #return engine.dealId

    # Create a brokered deal and take it all the way to done
    def completePrimeBrokerDeal(self, users, withdrawStep = None,
            actionSequence = [ "AS", "BP", "BA", "PP", "PC", "PAA", "PRA", "ARN", "PAB", "BRN", "PRB" ], isLogoutLogin=False, dealId=None):

        engine = PrimeBrokerDealEngine(users, withdrawStep, isLogoutLogin=isLogoutLogin, dealId=dealId)
        self.test_trace = engine.Run(actionSequence)

        return engine.dealId

    # Novate a deal and take it all the way to done
    def novateDeal(self, dealId, users, pct = 100,
            actionSequence = [ "OS", "IP", "IA", "RP", "RA", "RR", "IR", "OR" ], runChecks=True, draftNovate=False, isLogoutLogin=False):

        engine = NovationDealEngine(users, dealId, pct, runChecks, draftNovate = draftNovate, isLogoutLogin=isLogoutLogin)
        self.test_trace = engine.Run(actionSequence)

        return engine.dealId

    # Backload and novate a deal and take it all the way to done
    @staticmethod
    def backloadDeal(users, pct = 100, requiresReaffirm = False, rates = False):
        pd = "<PrivateData/>"
        if requiresReaffirm:
            pd = "<PrivateData><swOutgoingReAffirmsNovation>true</swOutgoingReAffirmsNovation></PrivateData>"

        tradeFile = "sample_trades/valid/swdml/4.9/Offline_Trade_Credit/NC_MW_019A_Detail_OR_CDS-Single-Name_SNAC.xml.swdml.xml"
        if rates:
            tradeFile = "sample_trades/valid/swdml/4.2/Offline_Trade_Rates/OTR_NC_irs.xml.swdml.xml"

        xml = Parse(LoadTradeXml(tradeFile))

        if pct != 100:
            xml = SetValue(xml, "//fpml:novatedAmount/fpml:amount", str(int(float(GetValue(xml, "//fpml:calculationAmount/fpml:amount")) * pct) / 100.0))
            xml = ImportFragmentUnder(xml, 'novation', "<swPartialNovationIndicator>true</swPartialNovationIndicator>", namespace='swml')

        dealId = users["O1"].submitNewBackloadAndNovateDeal(users["I1"], users["R1"],
                              xml,
                              privateData = pd)

        return dealId

    def backloadAndNovateDeal(self, users, pct = 100,
            actionSequence = [ "OS", "IP", "IA", "RP", "RA", "RR", "IR", "OR" ], runChecks=True,
            requiresReaffirm = False, rates = False, isLogoutLogin = False, isRP = False):

        dealId = TestNotifications.backloadDeal(users, pct, requiresReaffirm, rates)
        engine = NovationDealEngine(users, dealId, pct, runChecks, True, requiresReaffirm, novationConsentRates=rates, isLogoutLogin = isLogoutLogin, isRP = isRP, checkDUNotAllowed = False)
        self.test_trace = engine.Run(actionSequence)

        return engine.dealId

def genTestName(actionSequence):
    testName = "_".join(actionSequence)
    testName = testName.replace("<", "")
    testName = testName.replace(">", "")
    testName = testName.replace("(", "")
    testName = testName.replace(")", "")
    testName = testName.replace("*", "")
    testName = testName.replace(",", "")
    testName = testName.replace("__", "_")
    testName = testName.replace("-","")
    testName = testName.replace("+","")
    testName = testName.strip("_")

    return testName

def DefineTests(tests, testClass, concurrency, instance, testLogout = False, testUniamend = []):
    """Generate and bind a member function for each permutation"""

    def addFn(testClass, actionSequence):
        # Dynamically create a function that calls runPermutation function and bind it to the class
        testName = genTestName(actionSequence)
        fnName = 'test' + testName
        logger.info("Test: %s" % fnName)
        function = lambda self: self.runPermutation(actionSequence)
        function.func_name = fnName

        setattr(testClass, fnName, function)
        return testName

    def findAction(actionSequence, action, rev=False):
        iter = enumerate(actionSequence)
        if rev:
            iter = reversed(list(iter))

        for idx, a in iter:
            if a == action or (action[0] == "*" and a[1:] == action[1:]):
                return idx

        raise ValueError

    def testPassesPredicate(actionSequence, testPredicate):
        try:
            for m in testPredicate:
                i = findAction(actionSequence, m[0])

                if len(m) == 3:
                    assert m[1] == "<"
                    j = findAction(actionSequence, m[2], rev=True)
                    if j < i:
                        return False

        except ValueError:
            return False
        return True

    testno = 0
    includeLogoutTest = (os.getenv('API_TEST_LOGOUT') == '1')
    # testPredicate may be one of the following:
    # X which means action X must be in the test, e.g.
    # "AM" means that action "AM" must be in the test.  Use * for any user (e.g. "*M").
    # X<Y which mean action X must be in the test before action Y, e.g.
    # "RA<IA" mean that the remaining must affirm before the incoming.
    # if there are multiple X or Ys then it means any X before any Y
    # Predicates may be concatenated with &, e.g. "OM&RA<RI".
    testPredicate = os.getenv('API_TEST_PREDICATE')
    compiledTestPredicate = []
    if testPredicate != None:
        for t in testPredicate.split('&'):
            if "<" in t:
                # in Python 2.5 I could just use "partition"...
                lhs,rhs = t.split("<")
                compiledTestPredicate.append([lhs, "<", rhs])
            else:
                compiledTestPredicate.append([t])

    from itertools import permutations

    allTests = {}
    for actionSequence in tests:
        if includeLogoutTest or testLogout or testUniamend:
            extendedas = []
            if includeLogoutTest or testLogout:
                for a in actionSequence:
                    extendedas.append(a)
                    if a[0] != "*" and a[1:] not in [ "LO", "LI" ]:
                        extendedas = extendedas + [ "*LO", "*LI" ]
            if testUniamend:
                permuteActions = list(permutations(testUniamend))
                uniamendActions = dict((i[0], i) for i in testUniamend)
                for p in permuteActions:
                    extendedas = []
                    pickedUp = set()
                    for a in actionSequence:
                        extendedas.append(a)
                        if len(a) == 2 and a[-1] == 'P':
                            pickedUp.add(a[0])
                        for i in pickedUp:
                            if uniamendActions.get(i):
                                extendedas = extendedas + [uniamendActions[i]]
            if testPredicate is None or testPassesPredicate(extendedas, compiledTestPredicate):
                testno = testno + 1
                if testno % concurrency == instance - 1:
                    testName = addFn(testClass, extendedas)
                    if testName in allTests:
                        assert testName == "", testName
                    allTests[testName] = True
        elif testPredicate is None or testPassesPredicate(actionSequence, compiledTestPredicate):
            testno = testno + 1
            if testno % concurrency == instance - 1:
                testName = addFn(testClass, actionSequence)
                assert testName not in allTests, "%s" % testName
                allTests[testName] = True

