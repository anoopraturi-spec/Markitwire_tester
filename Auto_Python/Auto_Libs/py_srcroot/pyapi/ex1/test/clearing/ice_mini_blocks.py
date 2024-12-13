from pyapi.ex1.deal import Deal
from pyapi.ex1.bdeal import BDeal
from pyapi.ex1.expectation import Expectation
from pyapi.ex1.expectallocation import ExpectAllocation
from pyapi.ex1.clearing_tools import *
from pyapi.ex1.notifications import *
from pyapi.ex1.future import *
from pyapi.ex1 import flows
from pyapi.ex1.lxml_tools import *
from pyapi.ex1.dealstateinfo import assertState
from pyapi.ex1.waitforavailableaction import *

from pyapi.mwxml.mwSinkUpdate import *
from pyapi.util import *
from test_common import *
from pyapi.swxml import ReaddressDirectDeal
from pyapi.mwxml.mwPrivateData import *
from pyapi.mwxml.mwSinkUpdate import *

from pyapi.ex1.mtsession import *
from pyapi.ex1.process import *

from lxml import builder, objectify
from lxml.builder import ElementMaker

E = builder.E

Flow = flows.Flow

deals = [
    "sample_trades/valid/swdml/4.6/CDS_Index/ice_mini_blocks.xml.swdml.xml",
    "py_srcroot/pyapi/ex1/test/clearing/ice_mini_blocks_df.xml.swdml.xml",
    "sample_trades/valid/swdml/4.6/CDS_Matrix/ice_mini_blocks_matrix.xml.swdml.xml"]

CSClearing = ContractState('Clearing')


def dbg(x):
    print x
    return x


def attrFromDump(deal, attr):
    return re.search("^\s*%s: (.*)$" % attr, deal.DealDump(), flags=re.M).group(1)


def makeId():
    return str(uuid.uuid1())


def addAllocations(xml, ids=makeId, n=2):
    lft = xml.swLongFormTrade

    amt = (lft.swStructuredTradeDetails.FpML.trade.creditDefaultSwap.
           protectionTerms.calculationAmount)

    def alloc(cb):
        return E.swAllocation(
            E.buyerPartyReference(href="partyB"),
            E.sellerPartyReference(href="partyA"),
            E.allocatedNotional(
                E.currency(amt.currency.text),
                E.amount(str(amt.amount / n))),
            E.swPrivateTradeId(ids()),
            E.swSalesCredit("100"),
            E.swClearingBroker(
                E.partyId(cb)))

    lft.insert(1, E.swAllocations(*[alloc('IMBEULE1') for _ in xrange(0, n)]))

    return xml


def addAllocationsBML(xml, ids=makeId, n=2):

    hdr = xml.swbHeader
    std = xml.swbStructuredTradeDetails

    amt = std.FpML.trade.creditDefaultSwap.protectionTerms.calculationAmount

    swbml = ElementMaker(nsmap=xml.nsmap)

    def alloc():
        return swbml.swbAllocation(
            swbml.buyerPartyReference(href="partyB"),
            swbml.sellerPartyReference(href="partyA"),
            swbml.allocatedNotional(
                swbml.currency(amt.currency.text),
                swbml.amount(str(amt.amount / n))),
            swbml.swbBrokerTradeId(ids()))
#            swbml.swbSalesCredit("100"))

    allocations = swbml.swbAllocations(*[alloc() for _ in xrange(0, n)])

    xml.insert(1, allocations)

    xml = objectify.fromstring(xml2str(xml))
#            swbml.SWBML(hdr, allocations, std, version=xml.get("version")))))

    return xml


def ClearingServiceLETradeReference(le, id):
    return E.ClearingServiceLETradeReference(
        E.LegalEntityID(le),
        E.TradeReference(id))


def miniBlockDef(children, id):
    components = E.Components()
    notional = 0
    for i in children:
        components.append(E.MatchingServiceTradeReference(str(i.tradeId)))

    return E.SCML(
        E.MiniBlockDefinition(
            components,
            E.MiniBlockCount(str(2)),
            E.Notional(str(1000000))),
        E.MatchingService('SWIRE'),
        E.MiniBlockReference(id))


def miniBlockDefBug(children, id):
    components = E.Components()
    notional = 0
    for i in children:
        components.append(E.MatchingServiceTradeReference(str(i.tradeId)))

    return E.SCML(
        E.MiniBlockDefinition(
            components,
            E.MiniBlockCount(str(2)),
            E.Notional(str(1000000))),
        E.MatchingService('SWIRE'),
        E.MatchingServiceTradeReference(str(children[0].tradeId)))


def miniBlockAccept(id):
    return E.SCML(
        E.Accept(
            ClearingServiceLETradeReference('IMBEBLE1', id),
#            ClearingServiceLETradeReference('IMBEULE1', id),
            E.ClearingHouseUpfrontFeeSettlementDate(date.today().isoformat()),
            E.ClearingHousePreferredISIN('WIBBLE')),
        E.MatchingService('SWIRE'),
        E.MiniBlockReference(id))


def makeMiniBlock(deals):
    ebId = str(uuid.uuid1())

    deals[0] = deals[0].DealUpdate(xml2str(miniBlockDef(deals, ebId)))
    for i in xrange(1, len(deals)):
        deals[i] = deals[i].expect(DealSinkUpdatedForClearing)

    return ebId


def clearMiniBlock(deals, ebId):
    clearedDate = date.today().isoformat()

    for d in deals:
        bsId = str(uuid.uuid1())

        d.DealUpdate(
            E.SCML(
                E.Accept(
                    ClearingServiceLETradeReference('IMBEBLE1', ebId),
                    ClearingServiceLETradeReference('IMBEULE1', bsId),
                    E.ClearingHouseUpfrontFeeSettlementDate(clearedDate),
                    E.ClearingHousePreferredISIN('BLAHBLAH'),
                    E.RegulatoryReportingUpdate(
                        E.ClearingServicePartyUpdate(
                            E.LegalEntityID('IMBEBLE1'),
                            E.ClearedTradeUSI(
                                E.Issuer('111BLAHBLA'),
                                E.TradeID(str(uuid.uuid1()))),
                            E.ClearedTradeUTI(
                                E.Issuer('111BLAHBLA'),
                                E.TradeID(str(uuid.uuid1()))),
                            E.ClearedTradeTimestamp(clearedDate)),
                        E.ClearingServicePartyUpdate(
                            E.LegalEntityID('IMBEULE1'),
                            E.ClearedTradeUSI(
                                E.Issuer('111BOOHOOO'),
                                E.TradeID(str(uuid.uuid1()))),
                            E.ClearedTradeUTI(
                                E.Issuer('111BLAHBLA'),
                                E.TradeID(str(uuid.uuid1()))),
                            E.ClearedTradeTimestamp(clearedDate))),
                    E.AcceptText("I've always loved you.")),
                E.MatchingService('SWIRE'),
                E.MatchingServiceTradeReference(str(d.tradeId))))


def rejectMiniBlock(deals):
    for d in deals:
        d.reject("It's over between us.")


def expectEbAlloc(block, **kwargs):
    # return (block.expect(AllocReleased)().
    #         expect(DealSinkSent,
    #                DealSinkDone,
    #                DealSinkReleased,
    #                DealSinkSentForClearing))

    return ExpectAllocation(block,
                            DealSinkSent,
                            DealSinkDone,
                            DealSinkReleased,
                            DealSinkSentForClearing,
                            **kwargs)


def expectBsAlloc(block, **kwargs):
    # return (block.expect(AllocReleased)().
    #         expect(DealSinkPickedUp,
    #                DealSinkDone,
    #                DealSinkReleased,
    #                DealSinkSentForClearing))

    return ExpectAllocation(block,
                            DealSinkPickedUp,
                            DealSinkDone,
                            DealSinkReleased,
                            DealSinkSentForClearing,
                            **kwargs)


def makeSEFXML(xml, broker, a, b, ccp, cb,
               autoProcessing=False,
               brokerTradeId=None,
               tradeVenue=None,
               tradeSource=None):

    hdr = xml.swbHeader

    if tradeSource is not None:
        hdr.swbTradeSource = tradeSource

    hdr.swbBrokerTradeId = brokerTradeId or str(uuid.uuid1())

    for r in hdr.swbRecipient:
        setattr(r, "swbExecutionMode", "Electronic")

    E = builder.E
    th = E.swbTradeHeader(
        E.swbAutoSendForClearing("true"),
        E.swbClientClearing("true"),
        E.swbClearingHouse(
            E.partyId(ccp)),
        # E.swbPartyClearingBroker(
        #     E.partyReference(href="partyB"),
        #     E.swbClearingBroker(
        #         E.partyId(cb))),
        E.swbExecutingBroker(href="partyA"),
        E.swbClearingClient(href="partyB"),
        E.swbClientFund(
            E.partyId(b.bic)))

    if autoProcessing:
        th.insert(0, E.swbAutoProcessing("true"))

    if tradeVenue is not None:
        th.insert(0, E.swbTradeVenue(tradeVenue))

    etd = xml.swbStructuredTradeDetails.swbExtendedTradeDetails

    if hasattr(etd, "swbTradeHeader"):
        etd.swbTradeHeader = th
    else:
        etd.insert(0, th)

    setattr(
        xml,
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
        xml,
        "swbPrivatePartyTradeEventReportingDetails",
        E.swbPrivatePartyTradeEventReportingDetails(
            E.swbPartyTradeInformation(
                E.swbExecutionVenueType('SEF'))))

    return xml


class IceMiniBlocks(PyAPITestCase):
    @classmethod
    def setUpClass(cls):
        PyAPITestCase.setUpClass()

        cls.eb = GetSession('ice_mini_blocks_eb')
        cls.bs = GetSession('ice_mini_blocks_eu')
        cls.ch = GetSession('ice_mini_blocks_ccp')

        for s in [cls.eb, cls.bs, cls.bs]:
            s.SetCapability("IncludeReportingInfoSWML", True)

    def sampleTrade(self, file):
        return setClearingHouse(
            objectify.fromstring(self.readSrcFile(file)),
            self.ch)

    @staticmethod
    def swAllocationDetails(d):
        xml = objectify.fromstring(d.DealGetSWML())
        return xml.swPrivateData.swAllocationsDetails

    def checkAllocXML(self, xml, total, cleared, rejected):
        self.assertEqual(
            (xml.swTotalNumberOfAllocations,
             xml.swNumberOfAllocationsCleared,
             xml.swNumberOfAllocationsRejected),
            (total, cleared, rejected))

    def submitArgs(self, file=None, xml=None, pd=None, rxml=None, msg=None,
                eule="IMBEULE1"):
        if xml is None:
            xml = self.sampleTrade(file)

        return (
            ReaddressDirectDeal(
                xml2str(xml),
                self.eb,
                self.bs,
                receiverLE=eule),
            pd or PrivateData(),
            rxml or self.bs.getRecipientXml('partyA'),
            msg or '')

    def newDeal(self, **kwargs):
        return Deal.submit(
            self.eb.SubmitNewDirectDeal,
            *self.submitArgs(**kwargs))

    def submit(self, file, ids=makeId, n=2):
        #
        # Original block trade.
        #
        orig = Future()
        eb = Future()
        bs = Future()

        def affirmWithAllocs(d):
            xml = d.DealGetSWDML()
            return d.DealAffirm(
                xml2str(addAllocations(objectify.fromstring(xml), ids, n=n)),
                PrivateData(),
                "")

        flows.run(
            #
            # EB
            #
            Flow(
                self.newDeal(file=file).sample(orig),
                lambda d: (
                    d.  # Pass deal to other threads.
                    expect(
                        DealSinkSent,
                        AwaitingCptyAction,
                        AffirmedDeal,
                        DealSinkDone,
                        Released,
                        DealSinkReleased,
                        DealSinkPickedUp,
                        DealSinkDone,
                        DealSinkReleased).
                    sample(eb))),
            #
            # Buy Side.
            #
            Flow(
                Deal(self.bs, orig()),
                lambda d: (
                    d.expect(PendingDirectDealWithMe).
                    DealPickup(PrivateData()).
                    expect(DealSinkPickedUp).
                    sample(affirmWithAllocs).
                    expect(Released,
                           DealSinkDone,
                           DealSinkReleased,
                           DealSinkSent,
                           DealSinkDone,
                           DealSinkReleased).
                    sample(bs))))

        return (eb(), bs())

    def submitBlock(self, file, affirmF=None):

        def affirm(d):
            return d.DealAffirm('', PrivateData(), '')
        #
        # Original block trade.
        #
        orig = Future()
        eb = Future()
        bs = Future()

        flows.run(
            #
            # EB
            #
            Flow(
                self.newDeal(file=file).sample(orig),
                lambda d: (
                    d.expect(
                        DealSinkSent,
                        AwaitingCptyAction,
                        AffirmedDeal,
                        DealSinkDone,
                        Released,
                        DealSinkReleased,
                        DealSinkSentForClearing).
                    sample(eb))),
            #
            # Buy Side.
            #
            Flow(
                Deal(self.bs, orig()),
                lambda d: (
                    d.expect(PendingDirectDealWithMe).
                    DealPickup(PrivateData()).
                    expect(DealSinkPickedUp).
                    apply(affirmF or affirm).
                    expect(
                        Released,
                        DealSinkDone,
                        DealSinkReleased,
                        DealSinkSentForClearing).
                    sample(bs))))

        return (eb(), bs())

    @staticmethod
    def setNotional(xml, notional):
        (xml.swLongFormTrade.swStructuredTradeDetails.FpML.trade.
         creditDefaultSwap.protectionTerms.calculationAmount.amount) = notional
        return xml

    def testAffirmWithChanges(self):
        """Buy side should not be able to affirm with changes other
        than allocations."""

        def affirmWithChange(d):
            xml = objectify.fromstring(d.DealGetSWDML())
            self.setNotional(xml, 2000000)
            return d.DealAffirm(xml2str(xml), PrivateData(), "")

        with AssertAPIError(
                SWERR_PermissionError,
                specifics="You cannot affirm with changes (other than allocations) against this counterparty."):
            self.submitBlock(deals[0], affirmF=affirmWithChange)

    def testNoBiAmend(self):
        """No biamends in ICE Link"""
        (eb, bs) = self.submitBlock(deals[0])
        #
        # CH rejects consume other notifications.
        #
        eb2 = Future()
        bs2 = Future()
        flows.run(
            Flow(
                CHDeal(self.ch, eb, side=3),
                lambda d: d.expect(DealSinkSentForClearing).reject()),
            Flow(eb, lambda d:
                 d.expect(DealSinkRejectedForClearing).sample(eb2)),
            Flow(bs, lambda d: d.expect(DealSinkRejectedForClearing)))

        eb2 = eb2().getRelated(mv=1, pv=swig_pyapi.SWS_LATESTVERSION)

        with AssertAPIError(SWERR_ActionUnavailable):
            eb2.SubmitAmendment(
                *self.submitArgs(
                    xml=self.setNotional(
                        objectify.fromstring(eb2.DealGetSWDML()),
                        2000000)))

    @gen_curried_tests(n=xrange(0, 3))
    def testBlock(self, n=0):
        """Trade without allocations should not have new XML elements."""
        (eb, _) = self.submitBlock(deals[n])

        ch = CHDeal(self.ch, _, side=3).expect(DealSinkSentForClearing)
        xml = objectify.fromstring(ch.DealGetXML(FpML_4_6, SWX_Clearing))

        self.assertNotIn('swBlockTradeDetails', xml)
        #
        # Test mini block stuff on non-allocated trade. TODO.
        #

    @gen_curried_tests(n=xrange(0, 3))
    def testBlockClearingFlag(self, n=0):
        file = deals[n]
        (ebBlock, bsBlock) = self.submit(file, n=2)

        for n in range(2):
            allocA = expectEbAlloc(ebBlock)
            allocB = expectBsAlloc(bsBlock)

            ch = (CHDeal(self.ch, allocA, side=3).
                  expect(DealSinkSentForClearing).
                  statusUpdate("wibble", block=True))

            allocA = allocA.expect(DealSinkUpdatedForClearing)()
            allocB = allocB.expect(DealSinkUpdatedForClearing)()
            #
            # First time around we should get the block notification.
            #
            if n == 0:
                ebBlock = ebBlock.expect(DealSinkBlockClearingUpdate)
                self.assertEqual(attrFromDump(ebBlock, "Block Cleared"), "true")
                xml = objectify.fromstring(ebBlock.DealGetSWML())
                self.assertEqual(xml.swPrivateData.swBlockClearing.text, "true")

            ch.clear().getRelated(side=4).expect(DealSinkSentForClearing)()

            for d in (allocA, allocB):
                d.expect(DealSinkRegisteredForClearing)()

        for d in (ebBlock, bsBlock):
            d = d.expect(
                DealSinkAllocationsCountUpdate,
                DealSinkAllAllocationsCleared,
                DealSinkAllAllocationsActioned)()

    def processAllocation(self, block, eb, bs, action, allocNtf,
                          blockNtf=None):
        ch = CHDeal(self.ch, eb(), side=3).expect(DealSinkSentForClearing)()
        #
        # Consume the other side for the clearing house just to keep
        # it neat.
        #
        CHDeal(self.ch, eb, side=4).expect(DealSinkSentForClearing)()

        ch = action(ch)

        if blockNtf is not None:
            block = block.expect(blockNtf)

        return (block,
                eb.expect(allocNtf),
                bs.expect(allocNtf),
                ch)

    def testMakeAllocs(self):
        xml2str(addAllocations(self.sampleTrade(deals[0])))

#    @disabled("MWDEV-35378")
    @gen_curried_tests(fileNum=xrange(0, 3))
    def testBuySideAllocates(self, fileNum):
        """Check work flow and clearing counters."""
        file = deals[fileNum]
        (ebBlock, bsBlock) = self.submit(file, n=2)
        #
        # At this  point we should  have 2 allocations with  0 cleared
        # and 0 rejected.
        #
        self.checkAllocXML(self.swAllocationDetails(ebBlock.latest()), 2, 0, 0)
        #
        # CH rejects the first allocation.
        #
        (ebBlock, ebReject, bsReject, _) = self.processAllocation(
            ebBlock,
            expectEbAlloc(ebBlock),
            expectBsAlloc(bsBlock),
            CHDeal.reject,
            DealSinkRejectedForClearing,
            DealSinkAllocationsCountUpdate)
        #
        # We should see this reflected on the ebBlock.
        #
        self.checkAllocXML(self.swAllocationDetails(ebBlock), 2, 0, 1)
        #
        # And BS should see same changes.
        #
        bsBlock = bsBlock.expect(DealSinkAllocationsCountUpdate)
        self.checkAllocXML(self.swAllocationDetails(bsBlock), 2, 0, 1)

        (ebBlock, _, _, _) = self.processAllocation(
            ebBlock,
            expectEbAlloc(ebBlock),
            expectBsAlloc(bsBlock),
            lambda ch: ch.clear(leA='IMBEBLE1', leB='IMBEULE1'),
            DealSinkRegisteredForClearing,
            DealSinkAllocationsCountUpdate)
        #
        # We should see this reflected on the ebBlock.
        #
        self.checkAllocXML(self.swAllocationDetails(ebBlock), 2, 1, 1)

        bsBlock = bsBlock.expect(DealSinkAllocationsCountUpdate)
        self.checkAllocXML(self.swAllocationDetails(bsBlock), 2, 1, 1)
        #
        # At this point we should get AllAllocationsActioned on the block.
        #
        ebBlock = ebBlock.expect(DealSinkAllAllocationsActioned)
        bsBlock = bsBlock.expect(DealSinkAllAllocationsActioned)
        #
        # EB ammends v1 of the rejected alloc.
        #
        ebReject = (ebReject.
                    getRelated(mv=1, pv=swig_pyapi.SWS_LATESTVERSION).
                    DealUpdate(SinkUpdate(swPrivateData(swSalesCredit="20"))))

        ebBlock = ebBlock.expect(DealSinkAllocationsCountUpdate)
        self.checkAllocXML(self.swAllocationDetails(ebBlock), 2, 1, 0)

        bsBlock = bsBlock.expect(DealSinkAllocationsCountUpdate)
        self.checkAllocXML(self.swAllocationDetails(bsBlock), 2, 1, 0)
        #
        # This should be resent for clearing.
        #
        (ebBlock, _, _, _) = self.processAllocation(
            ebBlock,
            ebReject.expect(DealSinkReleased, DealSinkSentForClearing),
            bsReject.expect(DealSinkSentForClearing),
            lambda ch: ch.clear(leA='IMBEBLE1', leB='IMBEULE1'),
            DealSinkRegisteredForClearing,
            DealSinkAllAllocationsCleared)
        #
        # We should have 2 allocations, 2 of which now cleared.
        #
        self.checkAllocXML(self.swAllocationDetails(ebBlock), 2, 2, 0)
        bsBlock = bsBlock.expect(DealSinkAllAllocationsCleared)
        self.checkAllocXML(self.swAllocationDetails(bsBlock), 2, 2, 0)

    #
    # Test across a range of different numbers of allocations. These
    # numbers chosen to avoid rounding errors.
    #
    @gen_curried_tests(n=[1, 2, 4])
    def testAllAllocationCleared(self, n):
        """See what happens if there is only a single allocation. Use
        for debugging."""

        file = deals[0]
        (ebBlock, bsBlock) = self.submit(file, n=n)
        #
        # At this  point we should  have n allocations with  0 cleared
        # and 0 rejected.
        #
        self.checkAllocXML(self.swAllocationDetails(ebBlock.latest()), n, 0, 0)

        for i in xrange(1, n + 1):
            #
            # Clear the one allocation.
            #
            if i == n:
                ntf = DealSinkAllAllocationsCleared
            else:
                ntf = DealSinkAllocationsCountUpdate

            (ebBlock, _, _, _) = self.processAllocation(
                ebBlock,
                expectEbAlloc(ebBlock),
                expectBsAlloc(bsBlock),
                CHDeal.clear,
                DealSinkRegisteredForClearing,
                ntf)
            #
            # We should see this reflected on the ebBlock.
            #
            bsBlock = bsBlock.expect(ntf)
            for d in [ebBlock, bsBlock]:
                self.checkAllocXML(self.swAllocationDetails(d), n, i, 0)
        for d in [ebBlock, bsBlock]:
            d.expect(DealSinkAllAllocationsActioned)

    def checkMiniBlockXML(self, deal, total, cleared, pending, rejected):
        xml = objectify.fromstring(deal.DealGetSWML())

        mbd = xml.swPrivateData.swMiniBlockDetails

        self.assertEqual(
            (mbd.swTotalNumberOfMiniBlocks,
             mbd.swNumberOfMiniBlocksCleared,
             mbd.swNumberOfMiniBlocksPending,
             mbd.swNumberOfMiniBlocksRejected),
            (total, cleared, pending, rejected))

    def setupMiniBlock(self, n=4):
        """Gather up allocs and make them into a mini block."""
        (ebBlock, bsBlock) = self.submit(deals[0], n=n)

        ebs = [expectEbAlloc(ebBlock) for _ in xrange(0, n)]
        bss = [expectBsAlloc(bsBlock) for _ in xrange(0, n)]
        chs = [
            CHDeal(self.ch, d, side=3).expect(DealSinkSentForClearing)
            for d in ebs]
        #
        # Define two mini blocks. Intentionally these are not
        # contiguous.
        #
        return ebBlock, bsBlock, ebs, bss, [chs[0], chs[3]], [chs[1], chs[2]]

    def testMiniBlockMustBeDefinedOnMember(self):
        """Actually test mini blocks."""

        (ebBlock, bsBlock, ebs, bss, mb1, mb2) = self.setupMiniBlock()

        with AssertAPIError(
                SWERR_InvalidXML,
                specifics="Deal not present in mini block components"):
            mb2[0].DealUpdate(xml2str(miniBlockDef(mb1, str(uuid.uuid1()))))

    def testMiniBlockHappyPath(self):
        """Actually test mini blocks."""

        (ebBlock, bsBlock, ebs, bss, mb1, mb2) = self.setupMiniBlock()

        ebId = makeMiniBlock(mb1)
        ebBlock = ebBlock.expect(DealSinkMiniBlocksUpdate)
        self.checkMiniBlockXML(ebBlock, 2, 0, 1, 0)

        clearMiniBlock(mb1, ebId)
        ebBlock = ebBlock.expect(
            DealSinkAllocationsCountUpdate,
            DealSinkAllocationsCountUpdate)
        self.checkMiniBlockXML(ebBlock, 2, 1, 0, 0)

        ebId = makeMiniBlock(mb2)
        ebBlock = ebBlock.expect(DealSinkMiniBlocksUpdate)
        self.checkMiniBlockXML(ebBlock, 2, 1, 1, 0)

        clearMiniBlock(mb2, ebId)
        ebBlock = ebBlock.expect(
            DealSinkAllAllocationsCleared,
            DealSinkAllAllocationsActioned,
            DealSinkAllocationsCountUpdate)
        self.checkMiniBlockXML(ebBlock, 2, 2, 0, 0)

        bsBlock = bsBlock.expect(DealSinkAllocationsCountUpdate,
                                 DealSinkAllocationsCountUpdate,
                                 DealSinkAllocationsCountUpdate)

        bsXml = objectify.fromstring(bsBlock.DealGetSWML())
        self.assertFalse(hasattr(bsXml.swPrivateData, 'swMiniBlockDetails'))

        def childFlow(alloc):
            return assertState(
                alloc.expect(
                    DealSinkUpdatedForClearing,
                    DealSinkRegisteredForClearing),
                CSClearing + Released)

#        Expectation.logging = True
#        flows.run(*[Flow(d, childFlow) for d in ebs + bss])
        [childFlow(d) for d in ebs + bss]

    def testMiniBlockReject(self):
        """Actually test mini blocks."""

        (ebBlock, bsBlock, ebs, bss, mb1, mb2) = self.setupMiniBlock()

        ebId = makeMiniBlock(mb1)
        ebBlock = ebBlock.expect(DealSinkMiniBlocksUpdate)
        self.checkMiniBlockXML(ebBlock, 2, 0, 1, 0)

        clearMiniBlock(mb1, ebId)
        ebBlock = ebBlock.expect(
            DealSinkAllocationsCountUpdate,
            DealSinkAllocationsCountUpdate)
        self.checkMiniBlockXML(ebBlock, 2, 1, 0, 0)

        ebId = makeMiniBlock(mb2)
        ebBlock = ebBlock.expect(DealSinkMiniBlocksUpdate)
        self.checkMiniBlockXML(ebBlock, 2, 1, 1, 0)

        rejectMiniBlock(mb2)
        ebBlock = ebBlock.expect(
            DealSinkAllocationsCountUpdate,
            DealSinkAllocationsCountUpdate)
        self.checkMiniBlockXML(ebBlock, 2, 1, 0, 1)

        (bsBlock.
         expect(DealSinkAllocationsCountUpdate,
                DealSinkAllocationsCountUpdate,
                DealSinkAllocationsCountUpdate))

        #
        # Resubmit failed trades.
        #
        for d in ebs[1:3]:
            (d.expect(DealSinkUpdatedForClearing, DealSinkRejectedForClearing).
             getRelated(mv=1, pv=swig_pyapi.SWS_LATESTVERSION).
             DealUpdate(SinkUpdate(swPrivateData(swSalesCredit="20"))))

        mb2 = [
             CHDeal(self.ch, i, side=3).expect(DealSinkSentForClearing) for
             i in ebs[1:3]]

        ebBlock = ebBlock.expect(DealSinkAllocationsCountUpdate,
                                 DealSinkAllocationsCountUpdate,
                                 DealSinkAllAllocationsActioned)

        ebId = makeMiniBlock(mb2)
        ebBlock = ebBlock.expect(DealSinkMiniBlocksUpdate)
        self.checkMiniBlockXML(ebBlock, 2, 1, 1, 0)

        clearMiniBlock(mb2, ebId)
        ebBlock = ebBlock.expect(
            DealSinkAllAllocationsCleared,
            DealSinkAllAllocationsActioned,
            DealSinkAllocationsCountUpdate)
        self.checkMiniBlockXML(ebBlock, 2, 2, 0, 0)

#    @disabled("MWDEV-35378")
#    @gen_curried_tests(n=xrange(0, 3))
    def testBuySideAllocatesWithoutBlockStuff(self, n=0):
        """Check work flow and clearing counters."""
        file = deals[n]
        (ebBlock, bsBlock) = self.submit(file)
        #
        # CH rejects the first allocation.
        #
        (ebBlock, ebRejected, bsRejected, _) = self.processAllocation(
            ebBlock,
            expectEbAlloc(ebBlock),
            expectBsAlloc(bsBlock),
            CHDeal.reject,
            DealSinkRejectedForClearing,
            DealSinkAllocationsCountUpdate)

        #
        # We should see this reflected on the ebBlock.
        #
        self.checkAllocXML(self.swAllocationDetails(ebBlock), 2, 0, 1)
        #
        # And clears the next.
        #
        (ebBlock, _, _, _) = self.processAllocation(
            ebBlock,
            expectEbAlloc(ebBlock),
            expectBsAlloc(bsBlock),
            CHDeal.clear,
            DealSinkRegisteredForClearing,
            DealSinkAllocationsCountUpdate)
        #
        # EB ammends v1 of the rejected alloc.
        #
        ebRejected = (ebRejected.
                      getRelated(mv=1, pv=swig_pyapi.SWS_LATESTVERSION).
                      DealUpdate(SinkUpdate(swPrivateData(swSalesCredit="20"))).
                      expect(DealSinkReleased, DealSinkSentForClearing))
        #
        # This should be resent for clearing.
        #
        (ebBlock, _, _, _) = self.processAllocation(
            ebBlock,
            ebRejected,
            expectBsAlloc(bsBlock),
            CHDeal.clear,
            DealSinkRegisteredForClearing,
            DealSinkAllAllocationsActioned)
        #
        # And that's it.
        #

    @gen_curried_tests(n=xrange(0, 3))
    def testBuySideSWML(self, n):
        """New SWML elements for ICE Link LEs"""
        file = deals[n]
        (eb, bs) = self.submit(file, n=2)

        def xml(d):
            return objectify.fromstring(d.DealGetSWML()).swPrivateData

        bsXml = xml(bs).swCounterPartyWorkFlowFields

        self.assertIsNotNone(bsXml.swCounterPartyExecutionDateTime)

        self.assertEqual(
            xml(eb).swPrivateTradeId, bsXml.swCounterpartyInternalTradeId)

    def testChatDisable(self):
        """Chat messages shoudl be disabled to ICE Link LEs."""

        with AssertAPIError(
                SWERR_PermissionError,
                specifics="You cannot send a chat message to the counterparty"):
            self.newDeal(file=deals[0], msg='Bomb').DealSendChatMessage('Bomb')

        with AssertAPIError(SWERR_ActionUnavailable):
            self.newDeal(file=deals[0]).DealSendChatMessage('Bomb')

        (self.newDeal(file=deals[0], msg='Not bomb', eule='IMBEULE2').
         DealSendChatMessage('Not bomb'))

    def _testClearingFlags(self):
        """{Auto Send For Clearing} and {Client Clearing} should be set when addressing a deal to an ICE Link LE."""
        file = deals[1]

        xml = self.sampleTrade(file)
        e = xml.swLongFormTrade.swStructuredTradeDetails.swExtendedTradeDetails
        e.swTradeHeader.swClientClearing = 'false'

        with AssertAPIError(
                SWERR_InvalidDeal,
                specifics='Submitted value for Client Clearing Deal [false]'):
            self.newDeal(xml=xml)

        e.swTradeHeader.swClientClearing = 'true'
        e.swTradeHeader.swAutoSendForClearing = 'false'

        with AssertAPIError(
                SWERR_InvalidDeal,
                specifics='Submitted value for Auto Send For Clearing [false]'):
            self.newDeal(xml=xml, eule="IMBEULE1")

#    @disabled("MWDEV-35378")
    @gen_curried_tests(n=xrange(0, 3), xmlVersion=[FpML_4_6, FpML_4_9])
    def testClearingXML(self, n, xmlVersion):
        """New Clearing XML elements for ICE Link"""
        file = deals[n]
        (eb, bs) = self.submit(file)

        child = expectEbAlloc(eb)
        ch = CHDeal(self.ch, child, side=3).expect(DealSinkSentForClearing)

        ebXML = objectify.fromstring(eb.DealGetSWML())
        bsXML = objectify.fromstring(bs.DealGetSWML())

        chXML = objectify.fromstring(
            ch.DealGetXML(xmlVersion, SWX_Clearing)).swBlockTradeDetails

        self.assertEqual(
            chXML.swAllocationCount,
            ebXML.swPrivateData.swAllocationsDetails.swTotalNumberOfAllocations)

        fpml = ebXML.swStructuredTradeDetails.FpML

        self.assertEqual(
            (chXML.swClientBlockPartyId.partyId,
             chXML.swClientBlockPartyId.partyName),
            (fpml.party[1].partyId, fpml.party[1].partyName))

        cds = fpml.trade.creditDefaultSwap
        notional = cds.protectionTerms.calculationAmount

        self.assertEqual(
            (chXML.swBlockNotional.currency, chXML.swBlockNotional.amount),
            (notional.currency, notional.amount))

        upfrontFee = cds.feeLeg.initialPayment.paymentAmount
        self.assertEqual(
            (chXML.swBlockUpfrontFee.currency, chXML.swBlockUpfrontFee.amount),
            (upfrontFee.currency, upfrontFee.amount))

        self.assertEqual(
            (chXML.swBlockInternalTradeId[0].partyId,
             chXML.swBlockInternalTradeId[0].swTradeId),
            (fpml.party[0].partyId, ebXML.swPrivateData.swPrivateTradeId))

        self.assertEqual(
            (chXML.swBlockInternalTradeId[1].partyId,
             chXML.swBlockInternalTradeId[1].swTradeId),
            (fpml.party[1].partyId, bsXML.swPrivateData.swPrivateTradeId))

    def testEBAllocates(self):
        """EB shouldn't be able to allocate."""
        with AssertAPIError(
                SWERR_InvalidDeal,
                specifics="Allocations cannot be submitted"):
            self.newDeal(xml=addAllocations(self.sampleTrade(deals[0])))

    def testSingleRecipient(self):
        """ICE Link deals can only have a single recipient."""
        rxml = E.Recipient(
            E.ParticipantId(self.bs.participantId),
            E.UserId(self.bs.userName),
            E.UserId('ice_mini_blocks_eu2'),
            id='partyA')

        with AssertAPIError(
                SWERR_PermissionError,
                specifics="A trade attempted for clearing using the MarkitWire to ICE-Link Interoperability workflow cannot be sent to multiple addressees."):
            self.newDeal(file=deals[0], rxml=(xml2str(rxml)))

    @gen_curried_tests(n=xrange(0, 3))
    def testUniqIds(self, n):
        """Trade to ICE Link LEs must have uniq alloc IDs."""
        file = deals[n]

        def notUniq():
            return "1"

        with AssertAPIError(
                SWERR_InvalidDeal,
                specifics='Allocated Private Internal Trade IDs must be unique across allocations'):
            self.submit(file, ids=notUniq)

    def testMWDEV36785(self):
        """This is about the clearing counters getting updated
        wrongly. Only happens in prod and looks like it's to do with
        transactions going on in parallel."""
        #
        # Create a bunch of sessions to do the clearing in parallel.
        #
        chSessions = [self.ch,
                      GetSession('ice_mini_blocks_ccp2'),
                      GetSession('ice_mini_blocks_ccp3'),
                      GetSession('ice_mini_blocks_ccp4'),
                      GetSession('ice_mini_blocks_ccp5'),
                      GetSession('ice_mini_blocks_ccp6'),
                      GetSession('ice_mini_blocks_ccp7'),
                      GetSession('ice_mini_blocks_ccp8'),
                      GetSession('ice_mini_blocks_ccp9')]
        #
        # How many allocations to process.
        #
        n = 20

        eb, bs = self.submit(deals[0], n=n)
        #
        # Flows go in here. We're going to work out all the flows in
        # advance then start them all in parallel in order to trigger
        # the bug.
        #
        fs = []

        for i in range(0, n):
            allocA = expectEbAlloc(eb)()
            allocB = expectBsAlloc(bs)()
            #
            # EB and BS both expect the alloc to be cleared.
            #
            for d in (allocA, allocB):
                fs.append(
                    Flow(d, lambda d: d.expect(NSSRegisteredForClearing)()))
            #
            # Round robin the CH sessions to clear each alloc.
            #
            fs.append(
                Flow(CHDeal(chSessions[i % 9], allocA.tradeId, side=3),
                     lambda d: d.expect(NSSSentForClearing).clear()))
        #
        # Set up flows for the block notifications. EB and BS expect n
        # - 1 count updates, an all cleared and an all actioned.
        #
        for d in (eb, bs):
            fs.append(
                Flow(d,
                     lambda d: (
                        d.expect(*([NSSAllocationsCountUpdate] * (n - 1))).
                        expect(NSSAllAllocationsCleared,
                               NSSAllAllocationsActioned)())))
        flows.run(*fs)

    def testSEFClearingXML(self):
        broker = GetSession("ice_clearing_broker")

        path = "sample_trades/valid/swbml/4.6/CDS_Index/SwBML4-6_CDSIndex_CreditBrokerageTestDeal.xml.swbml.xml"

        a = self.eb
        b = self.bs
        b.bic = "IMBEULE1"

        src = self.readSrcFile(path)

        src = etree.tostring(swxml.ReaddressBrokeredDeal(src, broker, a, b))

        xml = objectify.fromstring(src)
#        xml = addAllocationsBML(xml)

        xml = makeSEFXML(
            xml, broker, a, b,
            autoProcessing=True,
            ccp=self.ch.getALegalEntity(),
            cb="ONBBKLEC1")

        recXml = swxml.GetRecipientsXml(
            (a.getRecipientXml("_1"),
             b.getRecipientXml("_2")))

        bDeal = BDeal.submit(
            broker.SubmitNewBrokeredDealEx, xml2str(recXml), xml2str(xml))

        cxml1 = Future()
        cxml2 = Future()

        (CHDeal(self.ch, bDeal, side=4).
         expect(DealSinkSentForClearing).
         sample(cxml1, lambda d: d.DealGetXML(FpML_4_6, SWX_Clearing)).
         statusUpdate("ALLEGE").
         accept().
         sample(cxml2, lambda d: d.DealGetXML(FpML_4_6, SWX_Clearing)).
         getRelated(side=4).  # Consume other side notification.
         expect(DealSinkSentForClearing))

    def makeBrokeredDeal(self):
        broker = GetSession("ice_clearing_broker")

        path = "sample_trades/valid/swbml/4.6/CDS_Index/SwBML4-6_CDSIndex_CreditBrokerageTestDeal.xml.swbml.xml"

        a = self.eb
        b = self.bs
        b.bic = "IMBEULE1"

        src = self.readSrcFile(path)

        return objectify.fromstring(
            etree.tostring(
                swxml.ReaddressBrokeredDeal(src, broker, a, b)))

    @disabled("Allocations not working as yet.")
    def testSEFClearingXMLAllocs(self):
        broker = GetSession("ice_clearing_broker")

        path = "sample_trades/valid/swbml/4.6/CDS_Index/SwBML4-6_CDSIndex_CreditBrokerageTestDeal.xml.swbml.xml"

        a = self.eb
        b = self.bs
        b.bic = "IMBEULE1"

        src = self.readSrcFile(path)

        src = etree.tostring(swxml.ReaddressBrokeredDeal(src, broker, a, b))

        xml = objectify.fromstring(src)
        xml = addAllocationsBML(xml)

        xml = makeSEFXML(
            xml, broker, a, b,
            autoProcessing=True,
            ccp=self.ch.getALegalEntity(),
            cb="ONBBKLEC1")

        recXml = swxml.GetRecipientsXml(
            (a.getRecipientXml("_1"),
             b.getRecipientXml("_2")))

        bDeal = BDeal.submit(
            broker.SubmitNewBrokeredDealEx, xml2str(recXml), xml2str(xml))

        cxml = Future()

        (CHDeal(self.ch, bDeal, side=4).
         expect(DealSinkSentForClearing).
         sample(cxml, lambda d: d.DealGetXML(FpML_4_6, SWX_Clearing)).
         statusUpdate("ALLEGE").
         accept().
         getRelated(side=4).  # Consume other side notification.
         expect(DealSinkSentForClearing))

    def testBrokerSubmitCHReject(self):
        broker = GetSession("ice_clearing_broker")
        a = self.eb
        b = self.bs
        b.bic = "IMBEULE1"

        path = "sample_trades/valid/swbml/4.6/CDS_Index/SwBML4-6_CDSIndex_CreditBrokerageTestDeal.xml.swbml.xml"

        xml = objectify.fromstring(
            etree.tostring(
                swxml.ReaddressBrokeredDeal(
                    self.readSrcFile(path), broker, a, b)))

        xml = makeSEFXML(
            xml, broker, a, b,
            ccp=self.ch.getALegalEntity(),
            cb="ONBBKLEC1")

        recXml = swxml.GetRecipientsXml(
            (a.getRecipientXml("_1"),
             b.getRecipientXml("_2")))

        with Mgr(waitForAvailableAction):
            recXml = GetRecipientsXml(
                (a.getRecipientXml("_1"),
                 b.getRecipientXml("_2")))

            broker = BDeal.submit(
                broker.SubmitNewBrokeredDealEx,
                xml2str(recXml),
                xml2str(xml))

            a = (Deal(a, broker).
                 DealPickup(PrivateData()).
                 DealAccept(PrivateData()))

            b = (Deal(b, broker).
                 DealPickup(PrivateData()).
                 DealAccept(PrivateData()))

            xml = xml2str(
                addAllocations(
                    objectify.fromstring(
                        b.DealGetSWDML())))

            b = b.DealAffirm(xml, PrivateData(), "")

            showQs(a.sess, b.sess)

#            a.sess.DealAffirm = ForceRetry(a.sess.DealAffirm)

            a = (a.waitForN(AwaitingMyAction, 2).
                 DealAffirm("", PrivateData(), ""))
            a = a.DealRelease(PrivateData())

            for _ in range(2):
                alloc = expectEbAlloc(a)

                ch = (CHDeal(self.ch, alloc).
                      expect(DealSinkSentForClearing))

                ch.DealGetClearingXML("4-9")
                ch = ch.reject()


if __name__ == "__main__":
    PyAPITestProgram()
