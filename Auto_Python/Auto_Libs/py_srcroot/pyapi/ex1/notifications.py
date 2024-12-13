from pyapi.session import DealState
from swig_pyapi import *

from contextlib import contextmanager

import logging
import pyapi.ex1.logger

logger = logging.getLogger(__name__)
log = logger.debug


def showQs(*sessions):
    for s in sessions:
        print "Pending notifications for: ", s
        s.Poll(100, 100)
        for i in s.notifications:
            print terse(i)

        # if len(s.notifications):
        #     for
        #     print s.notifications


@contextmanager
def ShowQs(*sessions):
    yield
    showQs(*sessions)


def showQsDecorator(f, *sessions):
    def impl(*args, **kwargs):
        with ShowQs(*sessions):
            f(*args, **kwargs)

    return impl


@contextmanager
def clearQs(*sessions):
    yield
    for s in sessions:
        s.notifications.clear()


class MatchAny(object):
    """Object that matches anything"""
    def __cmp__(self, _):
        return 0


def dealCriteria(self, deal):
    """Make the criteria specific to a given deal."""
    #
    # By default pass this back to the deal to sort out. This
    # allows brokered deals to behave differently to dealer deals.
    #
    return deal.makeCriteria()


class Pattern(dict):
    def __init__(self, **kwargs):
        super(Pattern, self).__init__(**kwargs)

    def __eq__(self, n):
        """This code unfortunately copied from session.waitFor(). Really
        the notification should be a proper object and this should be a
        method on it. Then I would be able to reuse it."""
        for key, value in self.iteritems():
            log("Pattern.__eq__: Comparing %s, %s to %s", key, value, n[key])
            if isinstance(value, set):
                log("Pattern.__eq__: Comparing set.")
                if n[key] not in value:
                    return False
            elif n[key] != value:
                return False
        return True

    def __add__(self, other):
        result = Pattern(**self.copy())
        result.update(other)
        return result

    def dealCriteria(self, deal):
        """Make the criteria specific to a given deal."""
        #
        # By default pass this back to the deal to sort out. This
        # allows brokered deals to behave differently to dealer deals.
        #
        return deal.makeCriteria()

        result = {"dealId": deal.tradeId}
        #
        # Only match on side if we have a real value for it.
        #
        if deal.side != SWS_MYSIDE:
            result["side"] = deal.side
        return result

    def instantiate(self, deal):
        """Make a pattern instance from a pattern template."""
        result = self.dealCriteria(deal)
        result.update(self)
        return result

    def waitFor(self, sess):
        sess.wai


class ContractState(Pattern):
    "Patterns based on contractState."
    def __init__(self, s):
        super(ContractState, self).__init__(contractState=s)


#
# Shorthand dictionaries used for notifications.
#
# Patterns based on newState.
#
class NewState(Pattern):
    def __init__(self, s):
        super(NewState, self).__init__(newState=DealState(s))

Active = NewState(SWDS_Active)
Accepted = NewState(SWDS_Accepted)
AffirmedDeal = NewState(SWDS_AffirmedDeal)
AwaitingAcknowledgement = NewState(SWDS_AwaitingAcknowledgement)
AwaitingBrokerAction = NewState(SWDS_AwaitingBrokerAction)
AwaitingCptyAction = NewState(SWDS_AwaitingCptyAction)
AwaitingMyAction = NewState(SWDS_AwaitingMyAction)
BrokeredPickedUp = NewState(SWDS_BrokeredPickedUp)
DealUpdated = NewState(SWDS_DealUpdated)
IncomingTransfer = NewState(SWDS_IncomingTransfer)
IncomingRemainingAgreementPending = NewState(SWDS_IncomingRemainingAgreementPending)
NovationFeeAgreedWithCounterparty = NewState(SWDS_NovationFeeAgreedWithCounterparty)
PendingBrokeredDeal = NewState(SWDS_PendingBrokeredDeal)
PendingDirectDeal = NewState(SWDS_PendingDirectDeal)
PendingDirectDealWithMe = NewState(SWDS_PendingDirectDealWithMe)
Released = NewState(SWDS_Released)
Terminated = NewState(SWDS_Terminated)
Withdrawn = NewState(SWDS_Withdrawn)


class NewStateStr(Pattern):
    "Patterns based on newStateStr."
    def __init__(self, s):
        super(NewStateStr, self).__init__(newStateStr=s)

NSSAccepted = NewStateStr("Accepted")
NSSAcceptedWithThirdParty = NewStateStr("AcceptedWithThirdParty")
NSSAffirm = NewStateStr("Affirm")
NSSAllAllocationsActioned = NewStateStr("AllAllocationsActioned")
NSSAllAllocationsCleared = NewStateStr("AllAllocationsCleared")
NSSAllocationsCountUpdate = NewStateStr("AllocationsCountUpdate")
NSSBlockClearingUpdate = NewStateStr("BlockClearingUpdate")
NSSCancelled = NewStateStr("Cancelled")
NSSChat = NewStateStr("Chat")
NSSCptyAccepted = NewStateStr("CptyAccepted")
NSSCptyAffirm = NewStateStr("CptyAffirm")
NSSCptyChat = NewStateStr("CptyChat")
NSSDone = NewStateStr("Done")
NSSMiniBlocksUpdate = NewStateStr("MiniBlocksUpdate")
NSSPending = NewStateStr("Pending")
NSSPickedUp = NewStateStr("PickedUp")
NSSRegisteredForClearing = NewStateStr("RegisteredForClearing")
NSSRejected = NewStateStr("Rejected")
NSSRejectedForClearing = NewStateStr("RejectedForClearing")
NSSReleased = NewStateStr("Released")
NSSSent = NewStateStr("Sent")
NSSSentForClearing = NewStateStr("SentForClearing")
NSSTransferPickUp = NewStateStr("TransferPickUp")
NSSUpdatedForClearing = NewStateStr("UpdatedForClearing")
NSSWithdrawn = NewStateStr("Withdrawn")

#
# These are all dealsink notifications.
#
DealSinkAccepted = DealUpdated + NSSAccepted
DealSinkAcceptedWithThirdParty = DealUpdated + NSSAcceptedWithThirdParty
DealSinkAffirm = DealUpdated + NSSAffirm
DealSinkAllAllocationsActioned = DealUpdated + NSSAllAllocationsActioned
DealSinkAllAllocationsCleared = DealUpdated + NSSAllAllocationsCleared
DealSinkAllocationsCountUpdate = DealUpdated + NSSAllocationsCountUpdate
DealSinkBlockClearingUpdate = DealUpdated + NSSBlockClearingUpdate
DealSinkCancelled = DealUpdated + NSSCancelled
DealSinkChat = DealUpdated + NSSChat
DealSinkCptyAccepted = DealUpdated + NSSCptyAccepted
DealSinkCptyAffirm = DealUpdated + NSSCptyAffirm
DealSinkCptyChat = DealUpdated + NSSCptyChat
DealSinkDone = DealUpdated + NSSDone
DealSinkMiniBlocksUpdate = DealUpdated + NSSMiniBlocksUpdate
DealSinkPending = DealUpdated + NSSPending
DealSinkPickedUp = DealUpdated + NSSPickedUp
DealSinkRegisteredForClearing = DealUpdated + NSSRegisteredForClearing
DealSinkRejected = DealUpdated + NSSRejected
DealSinkRejectedForClearing = DealUpdated + NSSRejectedForClearing
DealSinkReleased = DealUpdated + NSSReleased
DealSinkSent = DealUpdated + NSSSent
DealSinkSentForClearing = DealUpdated + NSSSentForClearing
DealSinkUpdatedForClearing = DealUpdated + NSSUpdatedForClearing
DealSinkWithdrawn = DealUpdated + NSSWithdrawn


class AllocPattern(Pattern):
    def dealCriteria(self, deal):
        return {"swAllocatedParentTradeId": deal.tradeId}


AllocReleased = AllocPattern(contractState="New-Allocation",
                             newStateStr="Released")


def terse():
    fields = {"contractState", "newState", "minorVer", "lh", "dealId",
              "majorVer", "side", "privateVer", "newStateStr"}

    def impl(data):
        return dict([(i, data[i]) for i in data.viewkeys() & fields])

    return impl


terse = terse()
