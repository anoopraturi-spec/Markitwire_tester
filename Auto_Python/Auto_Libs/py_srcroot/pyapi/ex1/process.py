"""Some example work flows using the Deal class."""
from pyapi.ex1.deal import Deal, Mgr, NoOp
from pyapi.ex1.bdeal import BDeal
from pyapi.ex1.flows import argsToSubmit
from pyapi.ex1.notifications import *
from pyapi.ex1.waitforavailableaction import waitForAvailableAction
from pyapi.ex1.lxml_tools import *

from pyapi.deal import CompleteDirectDeal, _convertNovationDeal

import pyapi.swxml

from pyapi.swxml import ReaddressDirectDeal, GetRecipientsXml, ReaddressBrokeredDeal
from pyapi.mwxml.mwPrivateData import *

from swig_pyapi import *


def completeDirectDeal(sessionA, sessionB, xml):
    """This version uses knowledge of the expected notifications to
    co-ordinate work. This expresses pretty much everything you need
    to know about the vanilla direct deal flow."""
    a = (Deal.
         submit(sessionA.SubmitNewDirectDeal,
                *argsToSubmit(sessionA, sessionB, xml)).
         expect(DealSinkSent))

    b = (Deal(sessionB, a).expect(PendingDirectDealWithMe).
         DealPickup(PrivateData()).
         expect(DealSinkPickedUp).
         DealAffirm("", PrivateData(), "").
         expect(DealSinkDone).
         DealRelease(PrivateData()).
         expect(DealSinkReleased))

    a = (a.expect(AwaitingCptyAction, AffirmedDeal).
         DealRelease(PrivateData()).
         expect(DealSinkDone, DealSinkReleased))

    return a, b


def completeDirectDeal2(sessionA, sessionB, xml):
    """This version uses the waitForAvailableAction context
    manager. You don't need to know about notifications for this to
    work. Any action on a deal is automatically preceded by a waitFor
    for that action to be available. This is the simplest way to put a
    flow together. On the other hand it's not always possible to
    complete a flow on the basis of available actions alone."""

    with Mgr(waitForAvailableAction):
        a = (Deal.submit(
                sessionA.SubmitNewDirectDeal,
                *argsToSubmit(sessionA, sessionB, xml)))

        b = (Deal(sessionB, a).
             DealPickup(PrivateData()).
             DealAffirm("", PrivateData(), "").
             DealRelease(PrivateData()))

        a = a.DealRelease(PrivateData())

    return a, b


def completeBrokeredDeal(broker, a, b, xml):
    """Show how you'd implement the brokered flow."""

    with Mgr(waitForAvailableAction), ShowQs(broker, a, b):

        recXml = GetRecipientsXml(
            (a.getRecipientXml("_1"),
             b.getRecipientXml("_2")))

        xml = ReaddressBrokeredDeal(xml, broker, a, b)

        broker = BDeal.submit(
            broker.SubmitNewBrokeredDealEx, xml2str(recXml), xml2str(xml))

        a = (Deal(a, broker).
             DealPickup(PrivateData()).
             DealAccept(PrivateData()))

        b = (Deal(b, broker).
             DealPickup(PrivateData()).
             DealAccept(PrivateData()).
             DealAffirm("", PrivateData(), "").
             DealRelease(PrivateData()))

        a = a.DealRelease(PrivateData())

        return broker, a, b


class CompleteBackloadAndNovateDeal(object):

    def argsForSubmit(self, ):
        swdml, rxml = _convertNovationDeal(
            self.outgoing, self.incoming, self.remaining, swaptionTrade)

        return swdml, PrivateData(), rxml, ""

    def __init__(outgoing, incoming, remaining, xml):
        a = (Deal.submit(
                outgoing.SubmitNewBackloadAndNovateDeal,
                *self.argsForSubmit()))

        b = (Deal(incoming, a).
             expect(PendingDirectDealWithMe).
             DealPickup(PrivateData()).
             DealAffirm("", PrivateData(), "").
             expect(NovationFeeAgreedWithCounterparty)())

        c = (Deal(remaining, a).
             expect(PendingDirectDealWithMe,
                    PendingDirectDealWithMe,
                    PendingDirectDealWithMe).
             DealPickup(PrivateData()).
             DealAffirm("", PrivateData(), "").
             DealRelease(PrivateData()))

        a = (a.expect(AwaitingCptyAction,
                      IncomingRemainingAgreementPending,
                      IncomingRemainingAgreementPending,
                      AffirmedDeal).
             DealRelease(PrivateData()))

        b = (b.expect(NovationFeeAgreedWithCounterparty, AffirmedDeal).
             DealRelease(PrivateData()))

        aOld = (a.expect(CSNovatedPartial).
                expect(DealSinkDone, DealSinkReleased)())

        bNew = (b.expect(CSNewNovated).
                expect(DealSinkAffirm, DealSinkDone, DealSinkReleased))()

        cNew = (c.expect(CSNewNovated).
                expect(DealSinkDone, DealSinkReleased)())

        self.a = a
        self.b = b
        self.c = c
        self.aOld = aOld
        self.bNew = bNew
        self.cNew = cNew

        showQs(self.outgoing, self.incoming, self.remaining)
