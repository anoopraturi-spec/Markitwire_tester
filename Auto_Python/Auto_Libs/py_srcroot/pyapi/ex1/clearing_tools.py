from pyapi.util import *

#from pyapi.mwxml.mwSinkQuery import *
#from pyapi.mwxml.mwSCML import *

from pyapi.ex1.deal import Deal
from pyapi.ex1.notifications import *
from pyapi.ex1.lxml_tools import *

from pyapi.ex1.mtsession import *

from lxml import etree, objectify, builder
E = builder.E

from datetime import date

import uuid


def dbg(x):
    print x
    return x


class CHSession(session_mgr.session_cls):
    def query(self):
        """Find the deals for a clearing house should be injected into
        clearing house APISession."""

        return objectify.fromstring(
            self.QueryDeals(
                E.SinkQuery(
                    E.ActivityStartDate("20090101000001"),
                    E.swPrivateData(
                        E.swPrivateBookingState("Not Picked Up")))))

    def waitForDeal(self, tradeId, side, **kwargs):
        """Wait for and return a clearing house deal."""
        return CHDeal(
            self,
            self.waitFor(
                {'dealId': tradeId,
                 'contractState': 'Clearing',
                 'side': side,
                 'newStateStr': 'SentForClearing'}, **kwargs)['dvh'])


class CHDeal(Deal):
    @staticmethod
    def sentForClearing(sess, deal):
        return CHDeal(sess, deal).expect(DealSinkSentForClearing)

    def scml(self, content):
        return E.SCML(
            content,
            E.MatchingService("SWIRE"),
            E.MatchingServiceTradeReference(str(self.tradeId)))

    def txIds(self, ids):
        idA = str(uuid.uuid1())
        idB = str(uuid.uuid1())

        if ids is not None:
            ids((idA, idB))

        return idA, idB

    def statusUpdate(self, event, ids=None, block=None):
        (idA, idB) = self.txIds(ids)

        def msg(id):
            return "ICE Clear Credit_%s_%s" % (id, event)

        return self.DealUpdate(
            self.scml(
                E.StatusUpdate(
                    E.ClearingServicePartyATradeReference(idA),
                    E.ClearingServicePartyBTradeReference(idB),
                    E.ClearingServicePartyAStatusUpdate(msg(idA)),
                    E.ClearingServicePartyBStatusUpdate(msg(idB)),
                    E.BlockClearing(str(block)))))

    def clear(self, ids=None, leA=None, leB=None, acceptText=None, xml=None):
        """Update with clearing Accept XML"""

        (idA, idB) = self.txIds(ids)

        clearedDate = date.today().isoformat()

        accept = E.Accept(
            E.ClearingServicePartyATradeReference(idA),
            E.ClearingServicePartyBTradeReference(idB),
            E.ClearingHouseUpfrontFeeSettlementDate(clearedDate))

        if leA is not None and leB is not None:
            accept.append(
                E.RegulatoryReportingUpdate(
                    E.ClearingServicePartyUpdate(
                        E.LegalEntityID(leA),
                        E.ClearedTradeUSI(
                            E.Issuer('111BLAHBLA'),
                            E.TradeID(str(uuid.uuid1()))),
                        E.ClearedTradeTimestamp(clearedDate)),
                    E.ClearingServicePartyUpdate(
                        E.LegalEntityID('IMBEULE1'),
                        E.ClearedTradeUSI(
                            E.Issuer('111BOOHOOO'),
                            E.TradeID(str(uuid.uuid1()))),
                        E.ClearedTradeTimestamp(clearedDate))))

        if acceptText is not None:
            accept.append(E.AcceptText(acceptText))

        return self.DealUpdate(xml2str(self.scml(accept)))

    def reject(self, reason="No reason"):
        return self.DealUpdate(
            self.scml(
                E.Reject(
                    E.RejectReason(
                        E.ReasonCode('42'),
                        E.ReasonText(reason)))))

    def rejectBuySide(self):
        return self.reject(
            'ICE Clear Europe_%s_BuySide_FCM_Rejected_' % self.tradeId)

    def rejectEB(self):
        return self.reject(
            'ICE Clear Europe_%s_EB_CB_Rejected_' % self.tradeId)

    def accept(self, ids=None):
        (idA, idB) = self.txIds(ids)

        return self.DealUpdate(
            self.scml(
                E.Accept(
                    E.ClearingServicePartyATradeReference(idA),
                    E.ClearingServicePartyBTradeReference(idB))))


def setClearingHouse(xml, sess=None, le=None, name=None):
    swTradeHeader = (xml.swLongFormTrade.swStructuredTradeDetails.
                     swExtendedTradeDetails.swTradeHeader)

    if swTradeHeader.find('swClearingHouse') is not None:
        swClearingHouse = swTradeHeader.swClearingHouse

        swClearingHouse.partyId = le or sess.getALegalEntity()
        swClearingHouse.partyName = name or sess.participantId
        return xml

    E = builder.E
    swTradeHeader.append(
        E.swClearingHouse(
            E.partyId(le or sess.getALegalEntity()),
            E.partyName(name or sess.participantId)))

    return xml


def clearRejectExpect(deal):
    return deal.expect(DealSinkSentForClearing,
                       DealSinkUpdatedForClearing,
                       DealSinkRejectedForClearing)


def clearAcceptExpect(deal):
    return deal.expect(DealSinkSentForClearing,
                       DealSinkUpdatedForClearing,
                       DealSinkRegisteredForClearing)
