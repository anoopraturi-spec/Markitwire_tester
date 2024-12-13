from pyapi.util import *
from pyapi.ex1.deal import Deal
from pyapi.ex1 import flows
from pyapi.swxml import ReaddressDirectDeal
from pyapi.mwxml.mwPrivateData import PrivateData

from pyapi.ex1.mtsession import *

from lxml import etree, objectify

swdmlDir = "sample_trades/valid/swdml"
sfDir = "sample_trades/valid/sf_swdml"


def dbg(x):
    print x
    return x


def tostring(xml):
    objectify.deannotate(xml)
    etree.cleanup_namespaces(xml)

    return etree.tostring(xml)


class ValidationService(PyAPITestCase):

    @classmethod
    def setUpClass(cls):
        PyAPITestCase.setUpClass()

        cls.eb = GetSession('validation_service_eb')
        cls.bs = GetSession('validation_service_bs')
        cls.ch = GetSession('validation_service_ch')

    @staticmethod
    def swClearingHouse(sess):
        E = objectify.E
        return E.swClearingHouse(
            E.partyId(sess.getALegalEntity()),
            E.partyName(sess.participantId))

    def longFormTrade(self):
        sample = swdmlDir + "/3.0/FRA/10_ID0010.xml.swdml.xml"

        xml = objectify.fromstring(self.readSrcFile(sample))
        std = xml.swLongFormTrade.swStructuredTradeDetails
        std.swExtendedTradeDetails.swTradeHeader.append(
            self.swClearingHouse(self.ch))

        fra = std.FpML.trade.fra

        fra.notional.currency = "USD"
        fra.notional.amount = "1000"
        fra.floatingRateIndex = "USD-CMS-Telerate"
        for e in [fra.paymentDate.dateAdjustments.businessCenters,
                  fra.fixingDateOffset.businessCenters]:
            e.businessCenter = "USNY"

        return tostring(xml)

    def shortFormTrade(self):
        sample = sfDir + "/3.0/Irs/GBP.xml.swdml.xml"
        xml = objectify.fromstring(self.readSrcFile(sample))
        xml.swShortFormTrade.append(self.swClearingHouse(self.ch))

        return tostring(xml)

    def doTest(self, args, assertType):
        (Deal(self.eb.SubmitDraftNewDeal, args).
         apply(
                lambda d: assertType(
                    list(
                        etree.fromstring(
                            d.DealCheckEligibility("clearing"))),
                    [])).
         DealDeleteDraft())

    def testSFRecipient(self):
        self.doTest(
            flows.argsToSubmit(self.eb, self.bs, self.shortFormTrade()),
            self.assertEqual)

    def testSFNoRecipient(self):
        self.doTest(
            (ReaddressDirectDeal(self.shortFormTrade(), self.eb, self.bs),
             PrivateData(), '', ''),
            self.assertNotEqual)

    def testLFRecipient(self):
        self.doTest(
            flows.argsToSubmit(self.eb, self.bs, self.longFormTrade()),
            self.assertEqual)

    def testLFNoRecipient(self):
        self.doTest(
            (ReaddressDirectDeal(self.longFormTrade(), self.eb, self.bs),
             PrivateData(), '', ''),
            self.assertNotEqual)

if __name__ == "__main__":
    PyAPITestProgram()
