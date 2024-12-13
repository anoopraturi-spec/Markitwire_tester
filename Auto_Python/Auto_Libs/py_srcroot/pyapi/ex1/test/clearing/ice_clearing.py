from pyapi.ex1.deal import Deal
from pyapi.ex1.clearing_tools import *
from pyapi.ex1.notifications import *
from pyapi.ex1.future import *
from pyapi.ex1.lxml_tools import *
from pyapi.ex1 import flows
from pyapi.swxml import ReaddressDirectDeal
from pyapi.util import *
from pyapi.mwxml.mwSCML import *
from pyapi.mwxml.mwPrivateData import *
from pyapi.mwxml.mwSinkQuery import *
from pyapi.mwxml.mwSinkUpdate import *

from pyapi.ex1.mtsession import *


Flow = flows.Flow

from swig_pyapi import *
from lxml import etree
from lxml import objectify
from lxml import builder


def dbg(x):
    print x
    return x


sampleTrade = \
    "py_srcroot/pyapi/ex1/test/clearing/irs_for_fcm_takeup.xml.swdml.xml"


class IceClearing(PyAPITestCase):
    @classmethod
    def setUpClass(cls):
        PyAPITestCase.setUpClass()

        cls.eb = GetSession('ice_clearing_eb')
        cls.bs = GetSession('ice_clearing_bs')
        cls.ch = GetSession('ice_clearing_ch')

    def sampleTrade(self):
        return cleanXML(
            setClearingHouse(
                objectify.fromstring(self.readSrcFile(sampleTrade)),
                self.ch))

    @staticmethod
    def clearRejectFlow(deal):
        return deal.expect(DealSinkSentForClearing,
                           DealSinkUpdatedForClearing,
                           DealSinkRejectedForClearing)

    @staticmethod
    def clearAcceptFlow(deal):
        return deal.expect(DealSinkSentForClearing,
                           DealSinkUpdatedForClearing,
                           DealSinkRegisteredForClearing)

    def originate(self, dealOut, xml=None):
        if xml is None:
            xml = self.sampleTrade()
        return (
            Deal(
                self.eb.SubmitNewDirectDeal,
                (ReaddressDirectDeal(
                        etree.tostring(xml),
                        self.eb, self.bs),
                 PrivateData(),
                 self.bs.getRecipientXml('partyA'),
                 '')).
            apply(dealOut.set))  # Pass deal to other threads.

    def testAccept(self):
        deal = Future()
        clearedInfo = Future()
        cxml = Future()

        flows.run(
            #
            # EB
            #
            Flow(
                self.originate(deal),
                lambda d: (
                    d.expect(DealSinkSent, AwaitingCptyAction, AffirmedDeal).
                    DealRelease(PrivateData()).
                    expect(DealSinkDone,
                           DealSinkReleased,
                           DealSinkSentForClearing,
                           DealSinkUpdatedForClearing,
                           DealSinkRegisteredForClearing).
                    sample(
                        clearedInfo,
                        lambda d: d.DealGetInfo()))),
            #
            # BS
            #
            Flow(
                Deal(self.bs, deal()),
                lambda d: (
                    d.expect(PendingDirectDealWithMe).
                    DealPickup(PrivateData()).
                    expect(DealSinkPickedUp).
                    DealAffirm("", PrivateData(), "").
                    expect(DealSinkDone).
                    DealRelease(PrivateData()).
                    expect(DealSinkReleased,
                           DealSinkSentForClearing,
                           DealSinkUpdatedForClearing,
                           DealSinkRegisteredForClearing))),
            #
            # CH
            #
            Flow(
                CHDeal(self.ch, deal(), side=3),
                lambda d: (
                    d.expect(DealSinkSentForClearing).
                    sample(
                        cxml, lambda d: d.DealGetXML(FpML_2_0, SWX_Clearing)).
                    statusUpdate("ALLEGE").
                    accept().
                    getRelated(side=4).  # Consume other side notification.
                    expect(DealSinkSentForClearing))))

        self.assertEqual(
            objectify.fromstring(clearedInfo()).Deal.swContractState,
            'Clearing')

    def testBuySideCBReject(self):
        deal = Future()
        allegeIds = Future()
        postResendCXML = Future()

        flows.run(
            Flow(
                self.originate(deal),
                lambda d: (
                    d.expect(DealSinkSent, AwaitingCptyAction, AffirmedDeal).
                    DealRelease(PrivateData()).
                    expect(DealSinkDone,
                           DealSinkReleased,
                           DealSinkSentForClearing,
                           DealSinkUpdatedForClearing,
                           DealSinkRejectedForClearing,
                           DealSinkReleased,
                           DealSinkSentForClearing,
                           DealSinkUpdatedForClearing,
                           DealSinkRegisteredForClearing))),

            Flow(
                Deal(self.bs, deal()),
                lambda d: (
                    d.expect(PendingDirectDealWithMe).
                    DealPickup(PrivateData()).
                    expect(DealSinkPickedUp).
                    DealAffirm("", PrivateData(), "").
                    expect(DealSinkDone).
                    DealRelease(PrivateData()).
                    expect(DealSinkReleased,
                           DealSinkSentForClearing,
                           DealSinkUpdatedForClearing,
                           DealSinkRejectedForClearing,
                           DealSinkReleased).
                    #
                    # Go back to pre-cleared version.
                    #
                    getRelated(mv=1, pv=-1).
                    DealUpdate(
                        SinkUpdate(
                            swPrivateData(swClearingBrokerId="ONBBKLEC1"))).
#                    apply(lambda d: dbg(d.DealDump())).
                    expect(DealSinkReleased,
                           DealSinkSentForClearing,
                           DealSinkUpdatedForClearing,
                           DealSinkRegisteredForClearing))),
            Flow(
                CHDeal(self.ch, deal(), side=3),
                lambda d: (
                    d.expect(DealSinkSentForClearing).
                    getRelated(side=4).  # Consume other side notification.
                    expect(DealSinkSentForClearing).
                    getRelated(side=3).  # Switch back to clearing side A.
                    statusUpdate("ALLEGE", allegeIds).
                    rejectBuySide().
                    expect(DealSinkSentForClearing).
                    getRelated(side=4).  # Consume other side notification.
                    expect(DealSinkSentForClearing).
                    getRelated(side=3).
                    sample(
                        postResendCXML,
                        lambda x: x.DealGetXML(FpML_2_0, SWX_Clearing)).
                    statusUpdate("ALLEGE").
                    accept())))

        xml = objectify.fromstring(postResendCXML())
        #
        # Next allege has the ids before reject.
        #
        (idA, idB) = allegeIds()

        xmlIds = \
            xml.swClearingHouseTradeIdentifiers.swClearingHouseTradeIdentifier

        self.assertEqual(xmlIds[0].swClearingHouseTradeId, idA)
        self.assertEqual(xmlIds[1].swClearingHouseTradeId, idB)

    def testEBCBLockDown(self):

        deal = Future()
        allegeIds = Future()
        postResendCXML = Future()
        updatedInfo = Future()

        flows.run(
            Flow(
                self.originate(deal),
                lambda d: (
                    d.expect(DealSinkSent, AwaitingCptyAction, AffirmedDeal).
                    DealRelease(PrivateData()).
                    expect(DealSinkDone,
                           DealSinkReleased,
                           DealSinkSentForClearing,
                           DealSinkUpdatedForClearing,
                           DealSinkRejectedForClearing).
                    getRelated(mv=1, pv=-1).
                    DealUpdate(
                        SinkUpdate(
                            swPrivateData(swClearingBrokerId="ONBBKLEC1"))).
                    sample(
                        updatedInfo,
                        lambda d: d.DealGetInfo()))),
            Flow(
                Deal(self.bs, deal()),
                lambda d: (
                    d.expect(PendingDirectDealWithMe).
                    DealPickup(PrivateData()).
                    expect(DealSinkPickedUp).
                    DealAffirm("", PrivateData(), "").
                    expect(DealSinkDone).
                    DealRelease(PrivateData()).
                    expect(DealSinkReleased,
                           DealSinkSentForClearing,
                           DealSinkUpdatedForClearing,
                           DealSinkRejectedForClearing))),

            Flow(
                CHDeal(self.ch, deal(), side=3),
                lambda d: (
                    d.expect(DealSinkSentForClearing).
                    statusUpdate("ALLEGE", allegeIds).
                    rejectBuySide())))

    def testEBCBReject(self):
        deal = Future()
        v1XMLAfterReject = Future()

        flows.run(
            Flow(
                self.originate(deal),
                lambda d: (
                    d.expect(DealSinkSent, AwaitingCptyAction, AffirmedDeal).
                    DealRelease(PrivateData()).
                    expect(DealSinkDone,
                           DealSinkReleased,
                           DealSinkSentForClearing,
                           DealSinkUpdatedForClearing,
                           DealSinkRejectedForClearing).
                    getRelated(mv=1, pv=-1).
                    sample(
                        v1XMLAfterReject,
                        lambda d: d.DealGetSWML()).
                    DealUpdate(
                        SinkUpdate(
                            swPrivateData(swClearingBrokerId="ONBBKLEC1"))))),
            Flow(
                Deal(self.bs, deal()),
                lambda d: (
                    d.expect(PendingDirectDealWithMe).
                    DealPickup(PrivateData()).
                    expect(DealSinkPickedUp).
                    DealAffirm("", PrivateData(), "").
                    expect(DealSinkDone).
                    DealRelease(PrivateData()).
                    expect(DealSinkReleased,
                           DealSinkSentForClearing,
                           DealSinkUpdatedForClearing,
                           DealSinkRejectedForClearing))),

            Flow(
                CHDeal(self.ch, deal(), side=3),
                lambda d: (
                    d.expect(DealSinkSentForClearing).
                    statusUpdate("ALLEGE").
                    rejectEB().
                    getRelated(side=4).
                    expect(DealSinkSentForClearing))))

#        print v1XMLAfterReject()

#        showQs(self.eb, self.bs, self.ch)
        #
        # Discard ids for initial allege.
        #
#        chIds.get()
        #
        # Next allege has the ids before reject.
        #
#        (idA, idB) = chIds.get()

#        xmlIds = \
#            xml.swClearingHouseTradeIdentifiers.swClearingHouseTradeIdentifier

#        self.assertEqual(xmlIds[0].swClearingHouseTradeId, idA)
#        self.assertEqual(xmlIds[1].swClearingHouseTradeId, idB)


if __name__ == "__main__":
    PyAPITestProgram()
