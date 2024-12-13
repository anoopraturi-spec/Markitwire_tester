from pyapi.util import *
from test_common import *
from pyapi.ex1.deal import Deal, Mgr, OutIn, NoOp
from pyapi.ex1.clearing_tools import *
from pyapi.ex1.notifications import *
from pyapi.ex1.flows import *
from pyapi.ex1.future import *

from pyapi.swxml import PrivateData, ReaddressDirectDeal
from pyapi.mwxml.mwSCML import *

from swig_pyapi import *
from lxml import etree, objectify

from Queue import Queue
from threading import Thread

from pyapi.ex1.mtsession import *


def dbg(x):
    print x
    return x


def dbgSess(s):
    print "%s@%s" % (s.userId, s.participantId)


# print DealSinkCptyChat
# print DealSinkAccepted | DealSinkCptyChat


sampleTrade = \
    "py_srcroot/pyapi/ex1/test/clearing/irs_for_fcm_takeup.xml.swdml.xml"

terse = {'newState', 'newStateStr', 'dealId', 'minorVer', 'side', 'privateVer'}

mgrs = [NoOp, OutIn]


class OriginatorSession(session_mgr.session_cls):
    def flow(self, submitDeal):
        self.deal = (submitDeal().
                     expect(DealSinkSent, AwaitingCptyAction, AffirmedDeal, DealSinkDone).
                     DealRelease(PrivateData()).
                     expect(DealSinkReleased, DealSinkSentForClearing))

        return self.deal


class RecipientSession(session_mgr.session_cls):
    def _flow(self, x):
        pass

    def flow(self, receiveDeal):
        self.deal = (receiveDeal().
                     expect(PendingDirectDealWithMe).
                     DealPickup(PrivateData(swClearingBrokerId='ONBFCMB1')).
                     expect(DealSinkPickedUp).
                     DealAffirm("", PrivateData(), "").
                     expect(DealSinkDone).
                     DealRelease(PrivateData()).
                     expect(DealSinkReleased, DealSinkSentForClearing))
        return self.deal


class CBDeal(Deal):
    """Subclass of Deal with clearing broker methods."""

    def accept(self):
        try:
            return (self.
                    DealPickup(PrivateData()).
                    expect(DealSinkPickedUp).
                    DealAccept(PrivateData()).
                    expect(DealSinkAccepted))
        except APIError as ex:
            print self.DealGetInfo()
            raise ex


#
# Special session for CB.
#
class CBSession(session_mgr.session_cls):
    def waitForDeal(self, **kwargs):
        """Wait for and return a clearing broker deal."""
        criteria = {'contractState': 'Clearing-Takeup',
                    'dealId': MatchAny(),
                    'majorVer': 1,
                    'minorVer': 1}
        criteria.update(PendingBrokeredDeal)
        n = self.waitFor(criteria, **kwargs)
        return CBDeal(self, n['dvh'])


class ClearingTakeupNotifications(PyAPITestCase):
    #
    # Inject CB specific method into CB sessions. I've got to do
    # this like this because I don't have access to what the base
    # class setUp method does with sessions.
    #
    orig = GetSession('ONBbankAt27')
    orig.loginName = 'ONBbankAt27'
    orig.__class__ = OriginatorSession

    cbOrig = GetSession('ONBfcmAt1')
    cbOrig.loginName = 'ONBfcmAt1'
    cbOrig.__class__ = CBSession

    recip = GetSession('ONBbankBt27')
    recip.loginName = 'ONBbankBt27'
    recip.__class__ = RecipientSession

    cbRecip = GetSession('ONBfcmBt1')
    cbRecip.loginName = 'ONBfcmBt1'
    cbRecip.__class__ = CBSession

    ch = GetSession('onbchf1user')
    ch.loginName = 'onbchf1user'
    ch.__class__ = CHSession

    def setUp(self):
        """All the tests start with a released deal between orig and recip."""
        #
        # Make sure there aren't any deals hanging around from
        # previous run.
        #
        self.tearDown()

        deal = Future()

        def submit():
            """Actually create the deal on the behalf of the originator"""
            return Deal(
                self.orig.SubmitNewDirectDeal,
                (
                    ReaddressDirectDeal(
                        self.readSrcFile(sampleTrade),
                        self.orig, self.recip),
                    PrivateData(swClearingBrokerId='ONBFCMA1'),
                    self.recip.getRecipientXml('partyA'),
                    '')).sample(deal)

        o = Thread(group=None, target=lambda: self.orig.flow(submit))
        o.start()

        def recieve():
            return Deal(self.recip, deal().tradeId)

        self.recip.flow(recieve)
        # try:
        #     print self.recip.deal.DealCheckClearingEligibility()
        # except Exception as x:
        #     print x

        self.ch.deal = Deal(self.ch, self.recip.deal.tradeId)
        o.join()

    def tearDown(self):
        """Clean out any pending clearing trades before the next run."""
        result = self.ch.query()

        if result.find('QueryRow') is None:
            return

        print "Trades to clear"
        previous = 0
        for i in result.QueryRow:
            if previous == i.tradeId:
                continue
            print i.tradeId
            try:
                CHDeal(self.ch, int(i.tradeId), -1, -1, int(i.side)).reject()
            except APIError as ex:
                #
                # If we have a broken trade we can't do much but better log it
                # for manual clean up.
                #
                print "tearDown() found broken trade %s: %s" % (i.tradeId, ex)
            previous = i.tradeId

    @gen_curried_tests(outIn=[0, 1])
    def testAccept(self, outIn):
        with Mgr(mgrs[outIn]):
            #
            # CB expects a deal from setUp().
            #
            cbOrigDeal = self.cbOrig.waitForDeal()
            cbRecipDeal = self.cbRecip.waitForDeal()

            def results2Ids(r):
                """Pull the tradeIds out of the results if we got any."""
                rows = r.find('QueryRow')
                return [qr.tradeId for qr in rows] if rows is not None else []
            #
            # Clearing house query shouldn't return the original trade yet.
            #
            self.assertNotIn(
                self.orig.deal.tradeId,
                results2Ids(self.ch.query()))
            #
            # Now one CB accepts.
            #
            cbOrigDeal = cbOrigDeal.accept()
            #
            # Still shouldn't see anything after one CB has accepted.
            #
            self.assertNotIn(
                self.orig.deal.tradeId,
                results2Ids(self.ch.query()))
            #
            # Other CB accpets.
            #
            cbRecipDeal = (cbRecipDeal.
                           expect(PendingBrokeredDeal).
                           accept())
            #
            # Now the CH should have got a notification.
            #
            chDealA = self.ch.waitForDeal(self.orig.deal.tradeId, 3)
            #
            # We shouldn't need this call to lastest - but for some reason
            # another version is created which the CH is not notified of.
            #
            chDealB = self.ch.waitForDeal(self.orig.deal.tradeId, 4)
            #
            # Query should now find it.
            #
            ids = results2Ids(self.ch.query())
            self.assertIn(chDealA.tradeId, ids)
            #
            # Filter to just the ones matching the deal we're after.
            #
            ids = [i for i in ids if i == chDealA.tradeId]
            #
            # Should get a row for each side facing the CH. Trade id is
            # the same as the notification.
            #
            self.assertEqual(len(ids), 2)
            self.assertEqual(ids[0], chDealA.tradeId)
            self.assertEqual(ids[1], chDealA.tradeId)
            #
            # Do the clearing.
            #
            chDealA = chDealA.clear()

            (cbOrigDeal.
              expect(AwaitingCptyAction, DealSinkCptyChat, AffirmedDeal).
              DealRelease(PrivateData()).
              expect(DealSinkDone)())

            (cbRecipDeal.
             expect(AffirmedDeal).
             DealRelease(PrivateData()).
             expect(DealSinkDone)())
            #
            # Now the two dealers should get notifications.
            #
            self.orig.deal.expect(
                DealSinkPending, DealSinkPending, DealSinkRegisteredForClearing)

            self.recip.deal.expect(
                DealSinkPending, DealSinkPending, DealSinkRegisteredForClearing)

    def cbReject(self, rejector, other, notifications):
        #
        # If one broker rejects.
        #
        rejectReason = "Testing rejection"
        rejector = rejector.DealReject(rejectReason)
        #
        # The other side should see some notifications.
        #
        notifications(other)

        self.orig.deal = self.orig.deal.waitFor(DealSinkRejectedForClearing)
        self.recip.deal = self.recip.deal.waitFor(DealSinkRejectedForClearing)

        xml = self.orig.deal.DealGetSWML()
        dom = objectify.fromstring(xml)
        #
        # The reject reason should end up in the clearing status.
        #
        self.assertIn(
            rejectReason,
            str(dom.swPrivateData.swClearingStatus),
            msg=("Reject reason (%s) should be in swClearingStatus in XML: %s" %
                 (rejectReason, xml)))

    @staticmethod
    def expectCancelled(d):
        return d.expect(BrokeredPickedUp,
                        DealSinkCptyChat,
                        AwaitingAcknowledgement,
                        DealSinkCancelled)()

    @staticmethod
    def expectTerminated(d):
        return d.expect(PendingBrokeredDeal, Terminated)()

    @staticmethod
    def wait(s):
        return s.waitForDeal()

    @staticmethod
    def pickup(s):
        return (s.waitForDeal().
                DealPickup(PrivateData()).
                expect(DealSinkPickedUp))

    #
    # Here I'm going through permutations of who rejects who picks up,
    # what order these actions happen in and what notifications are
    # expected. I know I could do this computationally but I choose
    # not to in the interests of clarity - if a test fails I know
    # exactly which one.
    #
    @gen_curried_tests(outIn=[0, 1])
    def testCbRejectOrigPostPost(self, outIn):
        with Mgr(mgrs[outIn]):
            self.cbReject(
                self.pickup(self.cbOrig),
                self.pickup(self.cbRecip),
                self.expectCancelled)

    @gen_curried_tests(outIn=[0, 1])
    def testCbRejectOrigPostPre(self, outIn):
        with Mgr(mgrs[outIn]):
            self.cbReject(
                self.pickup(self.cbOrig),
                self.wait(self.cbRecip),
                self.expectTerminated)

    @gen_curried_tests(outIn=[0, 1])
    def testCbRejectOrigPrePost(self, outIn):
        with Mgr(mgrs[outIn]):
            self.cbReject(
                self.wait(self.cbOrig),
                self.pickup(self.cbRecip),
                self.expectCancelled)

    @gen_curried_tests(outIn=[0, 1])
    def testCbRejectOrigPrePre(self, outIn):
        with Mgr(mgrs[outIn]):
            self.cbReject(
                self.wait(self.cbOrig),
                self.wait(self.cbRecip),
                self.expectTerminated)

    @gen_curried_tests(outIn=[0, 1])
    def testCbRejectRecipPostPost(self, outIn):
        with Mgr(mgrs[outIn]):
            self.cbReject(
                self.pickup(self.cbRecip),
                self.pickup(self.cbOrig),
                self.expectCancelled)

    @gen_curried_tests(outIn=[0, 1])
    def testCbRejectRecipPostPre(self, outIn):
        with Mgr(mgrs[outIn]):
            self.cbReject(
                self.pickup(self.cbRecip),
                self.wait(self.cbOrig),
                self.expectTerminated)

    @gen_curried_tests(outIn=[0, 1])
    def testCbRejectRecipPrePost(self, outIn):
        with Mgr(mgrs[outIn]):
            self.cbReject(
                self.wait(self.cbRecip),
                self.pickup(self.cbOrig),
                self.expectCancelled)

    @gen_curried_tests(outIn=[0, 1])
    def testCbRejectRecipPrePre(self, outIn):
        with Mgr(mgrs[outIn]):
            self.cbReject(
                self.wait(self.cbRecip),
                self.wait(self.cbOrig),
                self.expectTerminated)

    def _testNowt(self):
        """Just run the setup to get a trade in for manual testing."""
        pass

    def _testYuvarja(self):
        #
        # Clearing Brokers accept.
        #
        cbOrigDeal = (self.cbOrig.waitForDeal().
                      accept())
        cbRecipDeal = (self.cbRecip.waitForDeal().
                       expect(PendingBrokeredDeal).
                       accept())
        cbOrigDeal = cbOrigDeal.expect(AwaitingCptyAction, DealSinkCptyChat)

        chDealA = self.ch.waitForDeal(self.orig.deal.tradeId, 3)
        chDealB = self.ch.waitForDeal(self.orig.deal.tradeId, 4)

        fpml = objectify.fromstring(
            dbg(chDealA.DealGetXML(FpML_2_0, SWX_Clearing)))

        leA = [p.partyId for p in fpml.FpML.trade.party if p.get('id') == 'partyA']
        leB = [p.partyId for p in fpml.FpML.trade.party if p.get('id') == 'partyB']

        def scmlUpdate(le):
            return SCML(
                StatusUpdate(
                    ClearingServiceLETradeReference(
                        LegalEntityID=le,
                        TradeReference=chDealA.tradeId),
                    ClearingServiceLEStatusUpdate(
                        LegalEntityID=leA,
                        StatusMessage="la de dah")),
                MatchingService="SWIRE",
                MatchingServiceTradeReference=chDealA.tradeId)

        def scmlAccept(le):
            return SCML(
                Accept(
                    ClearingServiceLETradeReference(
                        LegalEntityID=le,
                        TradeReference=chDealA.tradeId),
                    AcceptText="wibble"),
                MatchingService="SWIRE",
                MatchingServiceTradeReference=chDealA.tradeId)

        (chDealA.DealUpdate(scmlUpdate(leA)).
         DealUpdate(scmlUpdate(leB)).
         DealUpdate(scmlAccept(leA)))

    def _testCHReject(self):
        #
        # Clearing Brokers accept.
        #
        cbOrigDeal = self.cbOrig.waitForDeal().accept()
        cbRecipDeal = (self.cbRecip.
                       waitForDeal().
                       expect(PendingBrokeredDeal).
                       accept())
        cbOrigDeal = (cbOrigDeal.
                      expect(AwaitingCptyAction, DealSinkCptyChat))

        chDealA = self.ch.waitForDeal(self.orig.deal.tradeId, 3)
        chDealB = self.ch.waitForDeal(self.orig.deal.tradeId, 4)
        #
        # Clearing house now rejects.
        #
        rejectReason = "testing CH reject"
        chDealA = chDealA.reject(rejectReason)

        (cbOrigDeal.
         expect(AwaitingAcknowledgement, DealSinkCancelled).
         waitFor())

        (cbRecipDeal.
         expect(AwaitingAcknowledgement, DealSinkCancelled).
         waitFor())

        self.orig.deal.expect(
            DealSinkPending, DealSinkPending, DealSinkRejectedForClearing)

        self.recip.deal.expect(
            DealSinkPending, DealSinkPending, DealSinkRejectedForClearing)


if __name__ == "__main__":
    PyAPITestProgram()
