from reporting import gtr

from lxml import etree, objectify

from collections import OrderedDict
import unittest
from test_common import TestProgramEx

def get_report(trade_id, event_id=None, reporting_purpose="Confirm",
               originatingEvent="Trade", event_type='trade', notional="100.00",
               retracted=False, regimes=['cftc']):
    fpml_ns = "http://www.fpml.org/FpML-5/recordkeeping"
    E = objectify.ElementMaker(annotate=False, namespace=fpml_ns, nsmap={None : fpml_ns})

    eventId = None
    if event_id:
        eventId = \
        E.eventIdentifier(
            E.partyReference(href="partyA",),
            E.eventId(event_id),
            )

    def get_reporting_regime(name):
        return E.reportingRegime(
                E.supervisorRegistration(
                    E.supervisoryBody(name),
                ),
                E.reportingPurpose(reporting_purpose),
                )
    odrf = get_reporting_regime('ODRF') if 'odrf' in regimes else None
    cftc = get_reporting_regime('CFTC') if 'cftc' in regimes else None
    partyTradeInformation = E.partyTradeInformation(
            E.partyReference(href="partyA"),
            odrf,
            cftc,
            )
    partyTradeIdentifier = E.partyTradeIdentifier(
            E.issuer("ISSUER_A"),
            E.tradeId(trade_id),
            )
    partyA = E.party(
            E.partyId("PartyA"),
            id="partyA",
            )
    onBehalfOf = E.onBehalfOf(
            E.partyReference(href="partyA"),
            )
    tradeHeader = E.tradeHeader(
            partyTradeInformation,
            )
    trade = E.trade(
            tradeHeader,
            E.originatingEvent(originatingEvent),
            E.primaryAssetClass("Equity"),
            E.productId("My::Product::ID"),
            E.notionalAmount(
                E.amount(notional),
                E.currency("USD"),
                ),
            )
    trade.tag = event_type

    r = [onBehalfOf, partyA, partyTradeIdentifier, eventId, trade]
    doc = E.nonpublicExecutionReportRetracted(*r) if retracted else E.nonpublicExecutionReport(*r)

    return etree.tostring(doc)

class TestCase(unittest.TestCase):

    def setUp(self):
        self.gtr = gtr.GTR()

    @property
    def summary(self):
        return objectify.fromstring(etree.tostring(self.gtr.summary()))

    @property
    def position(self):
        return self.gtr.position()

    def testEventsModel(self):
        self.gtr.submit(get_report('1234567890'))
        self.gtr.submit(get_report('1234567890', event_id='1'))
        self.gtr.submit(get_report('1234567890', event_id='2'))
        self.assertEqual(['ISSUER_A-1234567890',], [d.get('usi') for d in self.summary.deal])
        deal = self.summary.deal[0]
        self.assertEqual(['CFTC',], [r.regime for r in deal.regimes])
        self.assertEqual(['New', 1, 2], [e.eventId for e in deal.event])
        self.assertEqual(len(self.position), 1)

    def testIncreaseEvent(self):
        self.gtr.submit(get_report('1234567890'))
        self.gtr.submit(get_report('1234567890', event_id='1', event_type='increase', notional="200.00"))
        self.assertEqual(len(self.position), 1)

    def testSnapshotAddRegime(self):
        self.gtr.submit(get_report('321', regimes=['cftc',]))
        self.assertEqual(len(self.position), 1)
        self.gtr.submit(get_report('321', reporting_purpose='Snapshot', regimes=['cftc',]))
        self.assertEqual(len(self.position), 1)
        self.gtr.submit(get_report('321', reporting_purpose='Snapshot', regimes=['cftc', 'odrf']))
        self.assertEqual(len(self.position), 1)

    def testSnapshotModel(self):
        self.gtr.submit(get_report('321'))
        self.gtr.submit(get_report('321', reporting_purpose='Snapshot'))
        self.assertEqual(len(self.summary.deal), 1)

        self.gtr.submit(get_report('321', reporting_purpose='Snapshot', retracted=True))
        # TODO: assert position closed?

if __name__ == "__main__":
    TestProgramEx()
