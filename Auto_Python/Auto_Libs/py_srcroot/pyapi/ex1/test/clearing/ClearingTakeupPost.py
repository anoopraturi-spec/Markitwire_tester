"""MWDEV-27977 LCH Clearing Takeup Post CCP Submission"""

import pdb

from pyapi.util import *
from test_common import *
from pyapi.swxml import ReaddressDirectDeal, PrivateData

from lxml import objectify
from lxml import etree
from lxml import builder

from pyapi.ex1.flows import *
from pyapi.ex1 import deal
from pyapi.ex1.deal import Deal, Mgr, OutIn, NoOp
from pyapi.ex1.future import *
from pyapi.ex1.lxml_tools import *

from pyapi.ex1.mtsession import *

from pyapi.ex1.notifications import *

terse = {'contractState', 'newState', 'newStateStr', 'dealId', 'majorVer',
         'minorVer', 'side', 'privateVer'}

sampleTradesSCIRS = "sample_trades/valid/swdml/4.2/SingleCurrencyInterestRateSwap"

vanillaDeal = sampleTradesSCIRS + '/MWDEV_27977_ClearingTakeupPost.xml.swdml.xml'
transferOutDeal = sampleTradesSCIRS + '/MWDEV_27977_ClearingTakeupPost_TransferOut.xml.swdml.xml'
ClearingTakeup = ContractState('Clearing-Takeup')

mgrs = [deal.NoOp, deal.OutIn]


def dbg(x):
    print x
    return x


class TestClearingTakeupPost(PyAPITestCase):

    @classmethod
    def setUpClass(cls):
        PyAPITestCase.setUpClass()

        cls.sender = GetSession('bug_MWDEV_27977A')
        cls.sender.loginName = 'bug_MWDEV_27977A'
        cls.receiver = GetSession('bug_MWDEV_27977B')
        cls.receiver.loginName = 'bug_MWDEV_27977B'

    def assertBookingStates(self, expected, *args):
        # Verify the booking state is as expected for both parties
        for d in (args):
            swml = d.DealGetSWML(swig_pyapi.SWML_RECOMMENDED)
            self.assertNotEqual(
                swml.find('<swPrivateBookingState>%s</swPrivateBookingState>' % expected), -1)

    def _submitDeal(self, xml):
        # Sender submits the deal
        swdml = ReaddressDirectDeal(xml, self.sender, self.receiver)

        a = Deal(
            self.sender.SubmitNewDirectDeal,
            (swdml, PrivateData(), self.receiver, '')).waitFor()

        # Receiver gets it
        b = Deal(self.receiver, a.tradeId).expect(ClearingTakeup + NSSPending)

        # Booking state is 'Pending' for both users
        self.assertBookingStates('Pending', a, b)
        return a, b

    def release(self, a, b):
        a.DealRelease(PrivateData())
        b.DealRelease(PrivateData())

    def makeTransferOutDeal(self):
        return self.readSrcFile(transferOutDeal)

    def makeVanillaDeal(self):
        return self.readSrcFile(vanillaDeal)

    def makePTEDeal(self):
        xml = objectify.fromstring(self.readSrcFile(vanillaDeal))

        clearingTakeup = (xml.swLongFormTrade.swStructuredTradeDetails.
                          swExtendedTradeDetails.swTradeHeader.swClearingTakeup)

        swOriginatingEvent = etree.Element("swOriginatingEvent")
        swOriginatingEvent.text = "INCOMING"
        clearingTakeup.insert(4, swOriginatingEvent)

        objectify.deannotate(xml)
        etree.cleanup_namespaces(xml)

        return etree.tostring(xml)

    def _submitInitialTransferOutDeal(self):
        return self._submitDeal(self.makeTransferOutDeal())

    def _submitInitialDeal(self):
        return self._submitDeal(self.makeVanillaDeal())

    def _testSubmit(self):
        swdml = ReaddressDirectDeal(
            self.readSrcFile(vanillaDeal), self.sender, self.receiver)

        a = Deal(
            self.sender.SubmitNewDirectDeal,
            (swdml, PrivateData(), self.receiver, '')).waitFor()

    @gen_curried_tests(outIn=[0, 1])
    def testPTEAccept(self, outIn):
        with Mgr(mgrs[outIn]):
            swdml = ReaddressDirectDeal(
                self.makePTEDeal(), self.sender, self.receiver)

            deal = Future()

            run(
                Flow(
                    Deal(
                        self.sender.SubmitNewDirectDeal,
                        (swdml, PrivateData(), self.receiver, '')).sample(deal),
                    lambda d: (
                        d.
                        expect(ClearingTakeup + DealSinkSent,
                               ClearingTakeup + AwaitingCptyAction,
                               ClearingTakeup + AwaitingMyAction).
                        DealAccept(PrivateData()).
                        expect(ClearingTakeup + AffirmedDeal,
                               ClearingTakeup + DealSinkDone).
                        DealRelease(PrivateData()).
                        expect(ClearingTakeup + DealSinkReleased))),
                Flow(
                    Deal(self.receiver, deal()),
                    lambda d: (
                        d.expect(ClearingTakeup + AwaitingAcknowledgement,
                                 ClearingTakeup + DealSinkPickedUp,
                                 ClearingTakeup + DealSinkAccepted,
                                 ClearingTakeup + DealSinkDone,
                                 ClearingTakeup + DealSinkReleased))))

    @gen_curried_tests(outIn=[0, 1])
    def testTransferOutOriginatorAccept(self, outIn):
        with Mgr(mgrs[outIn]):
            a, b = self._submitInitialTransferOutDeal()
            # Sender accepts
            a = a.DealAccept(PrivateData())
            # Sender receives a CptyAccept notification, both parties see
            # booking state 'Pending'
            a = a.expect(DealSinkCptyAccepted)
            self.assertBookingStates('Pending', a, b)
            a = a.expect(AffirmedDeal, DealSinkDone)
            b = b.expect(
                DealSinkPickedUp, DealSinkAccepted, AffirmedDeal, DealSinkDone)

            # Deal goes to Done
            self.assertBookingStates('Done', a, b)
            # Ensure deal can be completed
            self.release(a, b)

    @gen_curried_tests(outIn=[0, 1])
    def testAssociatedTrades(self, outIn):
        with Mgr(mgrs[outIn]):

            swdml = objectify.fromstring(self.readSrcFile(transferOutDeal))
            #
            # Build an associated trade structuire.
            #
            E = builder.E
            atOrig = E.swAssociatedTrades(
                E.swAssociatedTrade('1234', name="NettedParent"),
                E.swAssociatedTrade('1235', name="NettedParent"),
                E.swAssociatedTrade('1236', name="NettedParent"))
            #
            # Add it into our SWDML.
            #
            (swdml.swLongFormTrade.swStructuredTradeDetails.swExtendedTradeDetails.
             swTradeHeader.append(atOrig))
            #
            # Save it for later.
            #
            atOrig = objectify.fromstring(xml2str(atOrig))
            #
            # Now submit etc...
            #
            a, b = self._submitDeal(xml2str(swdml))
            a = (a.DealAccept(PrivateData()).
                 expect(DealSinkCptyAccepted, AffirmedDeal, DealSinkDone))
            b = b.expect(
                DealSinkPickedUp, DealSinkAccepted, AffirmedDeal, DealSinkDone)

            #
            # Check that the deals have the associcated trades in them.
            #
            def associatedTrades(d):
                xml = objectify.fromstring(b.DealGetSWML())
                etd = xml.swStructuredTradeDetails.swExtendedTradeDetails
                return etd.swTradeHeader.swAssociatedTrades.swAssociatedTrade

            for d in (a, b):
                for i, j in zip(atOrig.swAssociatedTrade, associatedTrades(d)):
                    self.assertEqual(i, j)
                    self.assertEqual(i.get("name"), j.get("name"))

            self.release(a, b)

    @gen_curried_tests(outIn=[0, 1])
    def testBothPartyAccept(self, outIn):
        with Mgr(mgrs[outIn]):
            a, b = self._submitInitialDeal()

            # Receiver picks up & accepts
            b = (b.DealPickup(PrivateData()).
                 expect(DealSinkPickedUp).
                 DealAccept(PrivateData()))

            # Sender receives a CptyAccept notification, both parties see
            # booking state 'Pending'
            a = a.expect(AwaitingCptyAction, AwaitingMyAction, DealSinkCptyAccepted)

            self.assertBookingStates('Pending', a, b)

            # Sender accepts, both parties get done notifications
            a = (a.DealSendChatMessage("Wibble Wibble").
                 expect(DealSinkChat).
                 DealAccept(PrivateData()).
                 expect(AffirmedDeal, DealSinkDone))

            b = b.expect(
                DealSinkAccepted,
                AwaitingCptyAction,
                DealSinkCptyChat,
                AffirmedDeal)

            # Deal goes to Done
            self.assertBookingStates('Done', a, b)
            # Ensure deal can be completed
            self.release(a, b)

    @gen_curried_tests(outIn=[0, 1])
    def testCptyReject(self, outIn):
        with Mgr(mgrs[outIn]):
            a, b = self._submitInitialDeal()

            # Receiver rejects, sender gets withdrawn notification
            b = b.DealReject('Test Reject Path')
            a = a.expect(
                AwaitingAcknowledgement + NSSWithdrawn,
                DealSinkCancelled)
            # Both parties see booking state 'Withdrawn'
            self.assertBookingStates('Withdrawn', a, b)

    def testMWDEV35914(self):
        """Danske bank reporting withdrawn deal cannont be uni-amended"""

        a, b = self._submitInitialDeal()

        b = (b.DealPickup(PrivateData()).
             expect(DealSinkPickedUp))
        a = a.expect(AwaitingCptyAction + NSSPending)

        b = b.DealRejectDK('Test Reject Path')
        a = a.expect(
            AwaitingAcknowledgement + NSSWithdrawn,
            DealSinkCancelled)()

        E = builder.E
        b.DealUpdate(
            E.SinkUpdate(
                E.swPrivateData(
                    E.swPrivateDealSinkComment("wibble wibble wibble"))))

    def _testCptyRejectAfterCHAccept(self):
        a, b = self._submitInitialDeal()

        a = a.DealAccept(PrivateData())

        # Receiver rejects, sender gets withdrawn notification
        b = b.DealReject('Test Reject Path')
        a = a.expect(
            AwaitingAcknowledgement + Withdrawn,
            DealUpdated + Cancelled)
        # Both parties see booking state 'Withdrawn'
        self.assertBookingStates('Withdrawn', a, b)

    @gen_curried_tests(withRecieverPickup=[False, True], outIn=[0, 1])
    def testSenderWithdraw(self, withRecieverPickup, outIn):
        with Mgr(mgrs[outIn]):
            a, b = self._submitInitialDeal()

            if withRecieverPickup:
                # Receiver picks up, sender gets pending notification
                b = (b.DealPickup(PrivateData()).
                     expect(DealSinkPickedUp))
                a = a.expect(AwaitingCptyAction + NSSPending)
                # Sender withdraws, receiver gets withdrawn notification
                a = a.DealWithdraw()
                b = b.expect(AwaitingAcknowledgement + NSSWithdrawn)
                #
                # Check that uni-amend works on withdrawn trade.
                #
                E = builder.E
                b.DealUpdate(
                    E.SinkUpdate(
                        E.swPrivateData(
                            E.swPrivateDealSinkComment("wibble wibble wibble"))))

            else:
                # Sender withdraws, receiver gets withdrawn notification
                a = a.DealWithdraw()
                b = b.expect(Terminated + NSSWithdrawn)
            # Both parties see booking state 'Withdrawn'
            self.assertBookingStates('Withdrawn', a, b)


if __name__ == "__main__":
    PyAPITestProgram()
