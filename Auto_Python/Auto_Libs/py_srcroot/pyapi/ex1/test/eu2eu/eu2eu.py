from pyapi.ex1.deal import Deal
from pyapi.ex1.flows import *
from pyapi.ex1.future import Future
from pyapi.ex1.notifications import *
from pyapi.util import *
from pyapi.swxml import GetRecipientsXml
from pyapi.swxml import ReaddressBrokeredDeal
from pyapi.mwxml.mwPrivateData import *

from pyapi.ex1 import flows

from pyapi.ex1.mtsession import *

from lxml import etree
from lxml import objectify

import uuid
from Queue import Queue
from threading import Thread


def dbg(x):
    print x
    return x

terse = {'newState', 'newStateStr', 'dealId', 'majorVer', 'minorVer', 'side',
         'privateVer'}


dml = "sample_trades/valid/swdml/3.0/SingleCurrencyInterestRateSwap/10_IRS015.xml.swdml.xml"
bml = "sample_trades/valid/swbml/3.0/SingleCurrencyInterestRateSwap/1D_TRADE_ELL.xml.swbml.xml"


class EU2EU(PyAPITestCase):

    @classmethod
    def setUpClass(cls):
        PyAPITestCase.setUpClass()

        cls.broker = GetSession('brokeractions')
        cls.a = GetSession('bug31540recv_eu')
        cls.b = GetSession('bug38226EU')

    def testDirect(self):
        initialDeal = Future()
        xml = self.readSrcFile(dml)

        flows.run(
            Flow(
                Deal(self.a.SubmitNewDirectDeal,
                     argsToSubmit(self.a, self.b, xml)),
                lambda d: (
                    d.apply(initialDeal.set).  # To B.
                    apply(flows.euOriginate()))),
            Flow(
                Deal(self.b, initialDeal.get()),
                lambda d: d.apply(flows.euReceive())))

        flows.run(a, b)

        for s in [self.broker, self.a, self.b]:
            print len(s.notifications), s.notifications

    def testBrokered(self):
        initialDeal = Future()
        xml = objectify.fromstring(self.readSrcFile(bml))

        xml.swbHeader.swbBrokerTradeId = str(uuid.uuid1())
        objectify.deannotate(xml)
        etree.cleanup_namespaces(xml)

        xml = etree.tostring(xml)

        broker = Flow(
            Deal(
                self.broker.SubmitNewBrokeredDealEx,
                (GetRecipientsXml([self.a, self.b]),
                 ReaddressBrokeredDeal(xml, self.broker, self.a, self.b))),
            lambda d: (
                d.apply(initialDeal.set).
                dbg(msg="broker").info()))

        a = Flow(
            Deal(self.a, initialDeal()),
            lambda d: (
                d.expect(PendingBrokeredDeal).dbg(msg="a").
                DealPickup(PrivateData()).
                expect(DealSinkPickedUp).
                DealAccept(PrivateData()).
                expect(AwaitingMyAction,
                       DealSinkAccepted,
                       DealSinkAcceptedWithThirdParty).
                DealAffirm('', PrivateData(), '').
                expect(Released,
                       DealSinkCptyAffirm,
                       DealSinkDone,
                       Released,
                       DealSinkReleased)))

        b = Flow(
            Deal(self.b, initialDeal()),
            lambda d: (
                expect(PendingBrokeredDeal).dbg(msg="b").
                DealPickup(PrivateData()).
                expect(DealSinkPickedUp).
                DealAccept(PrivateData()).
                expect(AwaitingMyAction,
                       DealSinkAccepted,
                       DealSinkAcceptedWithThirdParty).
                DealAffirm('', PrivateData(), '').
                expect(DealSinkAffirm,
                       AffirmedDeal,
                       DealSinkDone,
                       Released)))

        flows.run(broker, a, b)

        for s in [self.broker, self.a, self.b]:
            print len(s.notifications), s.notifications


if __name__ == "__main__":
    PyAPITestProgram()
