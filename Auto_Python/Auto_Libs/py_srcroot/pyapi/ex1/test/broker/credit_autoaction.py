from pyapi.util import *
from test_common import *
from pyapi.mwxml.mwswbTradeEventReportingDetails import *
from pyapi.swxml import PrivateData, ImportFragmentAfter
from pyapi.deal import CompleteBrokeredDeal

from pyapi.ex1.deal import Deal
from pyapi.ex1.bdeal import BDeal
from pyapi.ex1 import flows
from pyapi.ex1.lxml_tools import *
from pyapi.ex1.notifications import *
from pyapi.ex1.dealstateinfo import *
from pyapi.ex1.expectation import Expectation

from pyapi.ex1.mtsession import *

from lxml import etree
from lxml import objectify
from lxml import builder
E = builder.E

import uuid


def dbg(x):
    print x
    return x


def setAutos(sess, bicBase, autos):
    """Setup a session to use auto flags."""
    pickup, accept, affirm, release = [c != "_" for c in autos]
    sess.autos = {"pickup": pickup,
                  "accept": accept,
                  "affirm": affirm,
                  "release": release}
    sess.bic = bicBase + "_" + autos


def isAuto(d, flag):
    return d.sess.autos[flag] and d


class DealGroup(object):
    """Holds the views of the three parties involved in a brokered
    deal. This is an encapsultation and simplification of the code
    that was originally part of the test class."""
    def __init__(self, broker, a, b):
        self.broker = broker
        self.a = a
        self.b = b

    @staticmethod
    def submit(xml, broker, a, b, bCriteria=PendingBrokeredDeal):
        """Submit a brokered deal and get the DVHs for the two recipients."""
        recXml = swxml.GetRecipientsXml(
            (a.getRecipientXml("_1"),
             b.getRecipientXml("_2")))

        broker = BDeal(
            broker.SubmitNewBrokeredDealEx, (xml2str(recXml), xml2str(xml)))

        return (DealGroup(broker, Deal(a, broker), Deal(b, broker)).
                wait(bCriteria))

    def wait(self, criteria, bCriteria=None, **kwargs):
        return DealGroup(
            (bCriteria and self.broker.waitFor(bCriteria, **kwargs)) or
               self.broker,
            self.a.waitFor(criteria, **kwargs),
            self.b.waitFor(criteria, **kwargs))

    def pickUp(self):
        for d in (self.a, self.b):
            isAuto(d, "pickup") or d.DealPickup(PrivateData())

        return self.wait(NSSPickedUp, Active)

    def accept(self):
        for d in (self.a, self.b):
            isAuto(d, "accept") or d.DealAccept(PrivateData())

        return (self.wait(NSSAccepted, Accepted).
                wait(NSSAcceptedWithThirdParty))

    def affirm(self):
        #
        # Two different ways to affirm. If we go first...
        #
        def affirm1st(d):
            return d.DealAffirm("", PrivateData(), "")

        #
        # If we go second we should waitFor the notification from the
        # other side before acting.
        #
        def affirm2nd(d):
            return (d.waitFor(AwaitingMyAction).
                    DealAffirm("", PrivateData(), ""))
        #
        # Four different sets of actions depending of the states of
        # the affirm flags for the two sides.
        #
        actions = {(False, False): (lambda: affirm1st(self.a),
                                    lambda: affirm2nd(self.b)),
                   (False, True): (lambda: affirm2nd(self.a),
                                   lambda: None),
                   (True, False): (lambda: None,
                                   lambda: affirm2nd(self.b)),
                   (True, True): (lambda: None,
                                  lambda: None)}

        [f() for f in actions[(bool(isAuto(self.a, "affirm")),
                               bool(isAuto(self.b, "affirm")))]]

        return self.wait(NSSDone)

    def release(self):
        return DealGroup(
            self.broker,
            *[(isAuto(d, "release") or
               d.DealRelease(PrivateData()).
               waitFor(NSSReleased)) for d in (self.a, self.b)])

    def transfer(self, doIt, newA, newB):
        if not doIt:
            return self

        def impl(d, rec):
            d.DealTransfer(PrivateData(), rec.userId, "")
            return (Deal(rec, d).
                    waitFor(IncomingTransfer).
                    DealPickup(PrivateData()).
                    waitFor(NSSTransferPickUp))

        return DealGroup(
            self.broker,
            impl(self.a, newA),
            impl(self.b, newB))

trades = {
    "cds": "sample_trades/valid/swbml/4.6/CDS_Index/SwBML4-6_CDSIndex_CreditBrokerageTestDeal.xml.swbml.xml",
    "swaption": "sample_trades/valid/swbml/4.2/Swaption/o_SWAPTION_USD_PAYERS_NO_MASTER_SWBML_42.xml.swbml.xml"
}


class TestCreditAutoAction(PyAPITestCase):
    users = {"broker": "credit_autoactions_broker",
             "A1": "credit_autoactions_a1",
             "A2": "credit_autoactions_a2",
             "B1": "credit_autoactions_b1",
             "B2": "credit_autoactions_b2",
             "B3": "credit_autoactions_b3"
             }

    def makeXML(self, broker, a, b,
                preAgreed=False,
                brokerTradeId=None,
                tradeVenue=None,
                tradeSource=None,
                path=trades["cds"]):

        xml = objectify.fromstring(
            etree.tostring(
                swxml.ReaddressBrokeredDeal(
                    self.readSrcFile(path), broker, a, b)))

        hdr = xml.swbHeader

        if tradeSource is not None:
            hdr.swbTradeSource = tradeSource

        hdr.swbBrokerTradeId = brokerTradeId or str(uuid.uuid1())

        th = E.swbTradeHeader(
            E.swbAutoSendForClearing("true"),
            E.swbClientClearing("true"),
            E.swbClearingHouse(
                E.partyId("ONBCHLEC1")),
            E.swbPartyClearingBroker(
                E.partyReference(href="partyB"),
                E.swbClearingBroker(
                    E.partyId("AAA12345"))),
            E.swbExecutingBroker(href="partyA"),
            E.swbClearingClient(href="partyB"),
            E.swbClientFund(E.partyId(b.bic)))

        if preAgreed:
            th.insert(0, E.swbAutoProcessing("true"))

        if tradeVenue is not None:
            th.insert(0, E.swbTradeVenue(tradeVenue))

        etd = xml.swbStructuredTradeDetails.swbExtendedTradeDetails

        if hasattr(etd, "swbTradeHeader"):
            etd.swbTradeHeader = th
        else:
            etd.insert(0, th)

        return xml

    def submit(self, xml=None,
               broker=None,
               a=None,
               b=None,
               bCriteria=PendingBrokeredDeal):
        broker = broker or self.broker
        a = a or self.A1
        b = b or self.B1

        if xml is None:
            xml = self.makeXML(broker, a, b)

        result = DealGroup.submit(xml, broker, a, b, bCriteria)

        return result

    #
    # If I generated full set of all combinations of cases the test
    # would run for 40 minutes. So I'm limiting to auto affirm and
    # release. Other combinations can easily be re-enabled.
    #
    aAutos = ["".join(t) for t in itertools.product("P", "A", "_A", "_R")]
    #
    # Party B is an EU therefore is always auto release.
    #
    bAutos = ["".join(t) for t in itertools.product("P", "A", "_A", "R")]

    @gen_curried_tests(aAutos=aAutos, bAutos=bAutos)
    def testNonTransferAutoActions(self, aAutos, bAutos):
        setAutos(self.A1, "CAAA", aAutos)
        setAutos(self.B1, "CAAB", bAutos)
        self.broker.bic = "credit_autoactions_broker"

        self.submit().pickUp().accept().affirm().release()

    cases = make_test_cases(
        ["receiverA", "receiverB", "transferAfter"],
        [("P___", "P__R", "PickUp"),
         ("PA__", "PA_R", "Accept"),
#         ("__A_", "__AR", "Affirm"),
         ("_A__", "_A_R", "Accept")])

    @gen_curried_tests(case=cases)
    def testTransferAutoActions(self, case):
        aAutos, bAutos, transferAfter = case
        setAutos(self.A1, "CAAA", aAutos)
        setAutos(self.A2, "CAAA", aAutos)
        setAutos(self.B1, "CAAB", bAutos)
        setAutos(self.B2, "CAAB", bAutos)

        self.broker.bic = "credit_autoactions_broker"

        (self.submit().
         pickUp().
         transfer(transferAfter == "PickUp", self.A2, self.B2).
         accept().
         transfer(transferAfter == "Accept", self.A2, self.B2).
         affirm().
         transfer(transferAfter == "Affirm", self.A2, self.B2).
         release())

    def testNoBook(self):
        """Test that early failure in private data produces sensible
        error back to broker. Missing book should be an error at
        accept."""
        self.broker.bic = "credit_autoactions_broker"
        setAutos(self.A1, "CAAA", "PAAR")
        #
        # User B3 has no default book set.
        #
        setAutos(self.B3, "CAAB", "PAAR")

        with AssertAPIError(SWERR_InvalidDeal, specifics="Book is required"):
            self.submit(b=self.B3)

    def testNoFund(self):
        """Test that late faulure in private data produces sensible
        error back to broker. Missing fund should be an error at
        release."""
        self.broker.bic = "credit_autoactions_broker"
        setAutos(self.A1, "CAAA", "PAAR")
        setAutos(self.B1, "CAAB", "PAAR")

        xml = objectify.fromstring(
            xml2str(self.makeXML(self.broker, self.A1, self.B1)))

        th = (xml.swbStructuredTradeDetails.
              swbExtendedTradeDetails.swbTradeHeader)

        th.remove(th.swbClientFund)

        with AssertAPIError(SWERR_InvalidDeal, specifics="Fund is required"):
            #
            # Should fail because fund is required.
            #
            self.submit(xml=xml)

    def testMWDEV35507(self):
        """In which RejectDK crashes when Dealer and EU are configured
        as auto everything."""
        a = self.A1
        b = self.B1
        broker = self.broker
        self.broker.bic = "credit_autoactions_broker"

        a.bic = "CAAA_PAAR"
        b.bic = "CAAB_P_AR"

        deal = self.submit()

        (deal.b.
         expect(BrokeredPickedUp, DealSinkPickedUp).
         DealRejectDK("Uhh").
         expect(DealSinkRejected).
         apply(assertState, Terminated))  # Kind of makes sense.

        deal.a = (deal.a.
                  expect(BrokeredPickedUp,
                         DealSinkPickedUp,
                         DealSinkAccepted,
                         AwaitingBrokerAction))

        (deal.broker.expect(Active, Active, Active, Active, Withdrawn).
         DealTerminate())

        (deal.a.
         expect(AwaitingAcknowledgement + NSSWithdrawn, DealSinkCancelled).
         apply(assertState, AwaitingAcknowledgement))  # This is obviously wrong.

    def _makeSEFTrade(self, swbml):
        E = builder.E

        swbml = objectify.fromstring(swbml)

        setattr(
            swbml,
            "swbTradeEventReportingDetails",
            E.swbTradeEventReportingDetails(
                E.swbReportingRegimeInformation(
                    E.swbJurisdiction("DoddFrank"),
                    E.swbUniqueTransactionId(
                        E.swbIssuer(
                            '101ABCDEFG',
                            issuerIdScheme="http://www.fpml.org/coding-scheme/external/cftc/issuer-identifier"),
                        E.swbTradeId(
                            uuid.uuid4().hex.upper(),
                            tradeIdScheme="http://www.fpml.org/coding-scheme/external/unique-transaction-identifier")),
                    E.swbObligatoryReporting('false'))))

        setattr(
            swbml,
            "swbPrivatePartyTradeEventReportingDetails",
            E.swbPrivatePartyTradeEventReportingDetails(
                E.swbPartyTradeInformation(
                    E.swbExecutionVenueType('SEF'))))

        return swbml

    @gen_curried_tests(path=trades.itervalues())
    def testPreAgreed(self, path):
        """In which auto-everything is set as an attribute on the
        trade."""
        setAutos(self.A1, "CAAA", "____")
        setAutos(self.B1, "CAAB", "____")
        self.broker.bic = "credit_autoactions_broker"

        xml = self.makeXML(self.broker, self.A1, self.B1, preAgreed=True)
        xml = self._makeSEFTrade(xml2str(xml))

        deal = self.submit(xml=xml, bCriteria=NSSPickedUp)

        print deal.a

        deal.a.waitFor(NSSReleased)
        #[d.waitFor(NSSPickedUp) for d in (deal.a, deal.b)]

        swml = objectify.fromstring(deal.a.DealGetSWML())

        self.assertTrue(
            swml.swStructuredTradeDetails.swExtendedTradeDetails.
            swTradeHeader.swAutoProcessing)


    # def testICE(self):
    #     self.ICE_A.bic = "IMBEBLE1"
    #     self.ICE_B.bic = "IMBEULE1"
    #     self.broker.bic = "credit_autoactions_broker"

    #     xml = self.makeXML(self.broker, self.ICE_A, self.ICE_B, preAgreed=True)
    #     xml = self._makeSEFTrade(xml2str(xml))
    #     deal = self.submit(xml=xml, a=self.ICE_A, b=self.ICE_B, bCriteria=NSSPickedUp)

    #     deal.a.waitFor(NSSReleased)
    #     #[d.waitFor(NSSPickedUp) for d in (deal.a, deal.b)]

    #     swml = objectify.fromstring(deal.a.DealGetSWML())

    #     self.assertTrue(
    #         swml.swStructuredTradeDetails.swExtendedTradeDetails.
    #         swTradeHeader.swAutoProcessing)
    def testResubmit(self):
        """Try to figure out why resubmits don't work."""

        setAutos(self.A1, "CAAA", "____")
        setAutos(self.B1, "CAAB", "____")
        self.broker.bic = "credit_autoactions_broker"
        xml = self.makeXML(self.broker, self.A1, self.B1)
        deal = self.submit(xml=xml)
        deal.broker.DealWithdraw()

        #
        # Fix up the XML so it now contains the autoprocessing flag.
        #
        th = xml.swbStructuredTradeDetails.swbExtendedTradeDetails.swbTradeHeader
        th.insert(0, E.swbAutoProcessing("true"))
        xml = self._makeSEFTrade(xml2str(xml))
        #
        # Resubmit.
        #
        deal.broker.sess.ReSubmitNewBrokeredDeal(self.A1, self.B1, xml2str(xml))
        #
        # A and B should now see the deal released.
        #
        [d.waitFor(NSSReleased) for d in (deal.a, deal.b)]

    def testMWDEV36936(self):
        """This is to do with actions performed on a pre-accepted
        trade which has been resubmitted. This test doesn't reproduce
        the problem yet. In fact it's not a test as such it just
        submits a pre-accepted trade which can be used for later
        manual testing."""
        setAutos(self.A1, "CAAA", "____")
        setAutos(self.B1, "CAAB", "____")
        self.broker.bic = "credit_autoactions_broker"

        deal = self.submit(
            xml=self.makeXML(
                self.broker,
                self.A1,
                self.B1,
                tradeSource="TPMatch",
                path="sample_trades/valid/swbml/4.2/SingleCurrencyInterestRateSwap/IRS_USD_TRADINGBOOK_SWBML_42.xml.swbml.xml"))

#        print deal.a


if __name__ == "__main__":
    PyAPITestProgram()
