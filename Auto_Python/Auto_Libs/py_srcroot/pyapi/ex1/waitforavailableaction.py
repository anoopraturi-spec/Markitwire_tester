from deal import Mgr, NoOp
from notifications import Pattern

from lxml import etree

from contextlib import contextmanager

import logging
import pyapi.ex1.logger

logger = logging.getLogger(__name__)
log = logger.debug

actionFunctions = {
    "SW_DealAcceptAffirm",
    "SW_DealAccept",
    "SW_DealAffirm",
    "SW_DealAffirm",
    "SW_DealContinueWithNoPrimeBroker",
    "SW_DealAmendDraft",
    "SW_DealPull",
    "SW_DealReject",
    "SW_DealRejectDK",
    "SW_DealRelease",
    "SW_DealRequestRevision",
    "SW_ReSubmitNewBrokeredDeal",
    "SW_DealSendChatMessage",
    "SW_DealTerminate",
    "SW_DealTransfer",
    "SW_MatchUpdate",
    "SW_DealWithdraw",
    "SW_DealPickup"
    }


class AvailableAction(Pattern):
    "Patterns based on available actions in DealStateInfo."
    def __init__(self, s):
        super(AvailableAction, self).__init__(availableActions=s)


class AvailableActions(list):
    availableActionsXPath = etree.XPath(
        """/DealStateInfo/Deal[DealVersionHandle = $dvh]
           /availableActions/availableAction/@call""")

    def __init__(self, deal):
        self.deal = deal
        self[0:] = self.availableActionsXPath(
            etree.fromstring(deal.DealGetInfo()),
            dvh=deal.dvh)


@contextmanager
def waitForAvailableAction(deal, func, apiArgs):
    """Wait for func to be available before calling it."""

    result = deal
    #
    # Why did we ever choose to strip the "SW_" of API function names?
    #
    name = "SW_" + func.__name__
    #
    # Only wait for possible available actions.
    #
    if name in actionFunctions:
        if name not in AvailableActions(deal):
            log("waiting for %s .", name)
            result = deal.waitFor(AvailableAction(name))
            log("using %s", result)

    yield result
