from swig_pyapi import *
from pyapi.util import *
from pyapi.swxml import *
from pyapi.mwxml.mwSCML import *
from pyapi.mwxml.mwSinkQuery import *
from pyapi.mwxml.mwTransferRecipient import *
from pyapi.mwxml.mwcancellation import cancellation
from pyapi.mwxml.mwExercise import GetPhysicalExerciseXml
from pyapi.mwxml.mwsharedxml import Dispute

from collections import defaultdict
from time import time

import itertools


import logging
import os
from pyapi.session import DealState

PRIVATE_DATA_FIELDS = ('swPrivateBookingState',
                       'swPrivateTradeId',
                       'swTradingBookId',
                       'swBrokerPartyId',
                       'swBrokerTradeId',
                       'swSalesCredit',
                       'swBrokerageAmount',
                       'swSendForClearing',
                       'swNormalisation',
                       'swBatchId',
                       'swInterOpTradeId',
                       'swOtherPartyInterOpTradeId',
                       'swSwaptionExercise',
                       'swAdditionalField',
                       'swClearingBrokerId',
                       'swPrivateFundId',
                       'swClearingBatchId',
                       'swMarginRunPreference',
                       'swNettingString',
                       'swDSMatchWorkflowFields',
                       'swClearIfEligible',
                       'swSendForConfirmation',
                       'swClearingHouseId',
                       'swMTMMessageId')

ALL_DEAL_ACTIONS = [
    "A",    # Affirm
    "AFC",  # AcceptForClearing
    "C",    # Accept
    "CSU",  # ClearingStatusUpdate
    "DC",   # Declear
    "DD",   # DeleteDraft
    "DU",   # AmendDraft (DraftUpdate)
    "J",    # Reject
    "JD",   # RejectDK
    "K",    # Acknowledge
    "L",    # Pull
    "M",    # SendChatMessage
    "MD",   # MatchDelete
    "MU",   # MatchUpdate
    "P",    # Pickup
    "RDC",  # RefuseDeclear
    "RFC",  # RejectForClearing
    "R",    # Release
    "RR",   # RequestRevision
    "S",    # SubmitNewDeal
    "SA",   # SubmitAmendment
    "SPB",  # SetPrivateBookingState
    "SPE",  # SubmitPhysicalExercise
    "SPT",  # SubmitPostTradeEvent
    "SFC",  # SendForClearing
    "T",    # Transfer
    "U",    # Uniamend
    "W",    # Withdraw
    "D",    # DealDispute
]


def init_logging(logger):
    logging.basicConfig(stream=sys.stdout, format="%(message)s")
    levels = {
        0: logging.CRITICAL,
        1: logging.INFO,
        2: logging.DEBUG,
        }
    # Set this to 1 or 2 if you are running this manually and want debug output
    level = os.getenv('API_TEST_LOGGING')
#    level = 2
    try:
        logger.setLevel(levels[int(level)])
    except:
        logger.setLevel(logging.CRITICAL)

logger = logging.getLogger("pyapi_tests")
init_logging(logger)

# Set this to True if you are running this manually and want to retry actions which didn't give the expected return code
expectError_retry = False

# Set this to True if you are running this manually and want to spot extra notifications early
waitForExtraNotifications = (os.getenv('API_TEST_EXTRA_NOTIFICATIONS') == "1")

# Set this to True if you are running this manually and want to just quickly go through actions without additional checks
noChecks = (os.getenv('API_TEST_NO_CHECKS') == "1")

def Debug(msg = "attach debugger"):
    print msg + ", then press enter"
    sys.stdin.readline()

def Complies(s, filters):
    for f in filters:
        if s.index(f[0]) > s.index(f[1]):
            return False
    return True

def Permute(s, filters=()):
    return [list(sequence) for sequence in itertools.permutations(s) if Complies(sequence, filters)]

def Combine(a, b):
    return [x + y for x, y in itertools.product(a, b)]

def LoadTradeXml(tradeXmlFile):
    return Parse(PyAPITestCase.readSrcFile(tradeXmlFile))

def ModifyTradeXml(tradeXml, notused = None, broker = None, primeBroker = None, brokerTradeId = None, \
        partyA = None, partyB = None, partyC = None, tradeSource = None, otcSummary = None, senderLE = None, receiverLE = None):
    assert notused is None # Don't use positional parameters for the parties - python 3 has better syntax
    tradeXml = Parse(tradeXml)
    assert partyC is None or primeBroker is None
    if partyC is None:
        partyC = primeBroker
    if otcSummary:
        primeBroker = partyC
    if tradeSource != None:
        tradeXml = SetValue(tradeXml, "swbTradeSource", tradeSource)

    if broker is None:
        if partyA.participantId == partyB.participantId:
            receiverLE = partyB.legalEntities[1].bic
        tradeXml = ReaddressDirectDeal(tradeXml, partyA, partyB, primeBroker, senderLE = senderLE, receiverLE = receiverLE)
    else:
        assert primeBroker is None
        tradeXml = ReaddressBrokeredDeal(tradeXml, broker, partyA, partyB)
        tradeXml = Parse(tradeXml)
        for node in EvalXPath(tradeXml, '//fpml:trade//fpml:otherPartyPayment'):
            node.getparent().remove(node)
        tradeXml = ImportFragmentUnder(tradeXml, 'trade', GetBrokeragePaymentXml("partyA","broker"), namespace='fpml')
        tradeXml = ImportFragmentUnder(tradeXml, 'trade', GetBrokeragePaymentXml("partyB","broker"), namespace='fpml')

    if broker != None and brokerTradeId is None:
        brokerTradeId = str(time())
    if brokerTradeId != None:
        tradeXml = SetValue(tradeXml, "swbBrokerTradeId", brokerTradeId)
    if primeBroker != None:
        tradeXml = RemoveNode(tradeXml, '//swml:swGiveUp')
        giveUpXML = "<swGiveUp><swCustomerTransaction>" + \
            '<swCustomer href="#partyB" />' + \
            '<swPrimeBroker href="#partyC" />' + \
            '</swCustomerTransaction>' + \
            '<swInterDealerTransaction>' + \
            '<swExecutingDealer href="#partyA" />' + \
            '<swPrimeBroker href="#partyC" />' + \
            '</swInterDealerTransaction></swGiveUp>'
        tradeXml = ImportFragmentBefore(tradeXml, 'swStructuredTradeDetails', giveUpXML, namespace='swml')
    return Parse(tradeXml)

# novationDate is "2008-07-24"
def MakeNovationTradeXml(xml, novationDate, fourWay = False, pct = 100, initiatedBy = "Transferor"):
    xml = Parse(xml)

    novationXML = "<novation>" + \
        "<transferor href=\"#partyB\"/>" + \
        "<transferee href=\"#partyC\"/>" + \
        "<remainingParty href=\"#partyA\"/>"

    if fourWay:
        # four way novation
        novationXML = novationXML + "<otherRemainingParty href=\"#partyD\"/>"

    stream_node = GetNode(xml, '//fpml:swapStream[1]')
    dealCurrency = GetValue(stream_node, "currency")
    dealAmount = GetValue(stream_node, "initialValue")

    novationXML = novationXML + "<novationDate>" + novationDate + "</novationDate>" + \
        "<novationTradeDate>" + novationDate + "</novationTradeDate>" + \
        "<novatedAmount><currency>" + dealCurrency + "</currency>" + \
        "<amount>" + str(int(float(dealAmount) * pct) / 100.0) + "</amount>" + \
        "</novatedAmount>" + \
        "<fullFirstCalculationPeriod>true</fullFirstCalculationPeriod>" + \
        "<nonReliance/>"
    if pct != 100:
        novationXML = novationXML + "<swPartialNovationIndicator>true</swPartialNovationIndicator>"

    initiatedByHref = "#partyB" if initiatedBy == "Transferor" else \
                          "#partyC" if initiatedBy == "Transferee" else "#partyA" if initiatedBy == "RemainingParty" else "#partyD"
    novationXML = novationXML + "<swNovationInitiatorReference href='%s'/>" % initiatedByHref
    novationXML = novationXML + "</novation>"

    logger.info(novationXML + " " + Print(xml))

    if HasNode(xml, 'novation'):
        # Remove any old novation entry (for novating a novation)
        xml = RemoveNode(xml, 'novation')

    xml = ImportFragmentBefore(xml, "swStructuredTradeDetails", novationXML, namespace='fpml')
    return xml


def VersionAtLeast(session, major, minor, build=0):
    ver = session.GetLibraryVersionEx().split('_')
    ver_no = map(lambda s: int(filter(lambda c: c.isdigit(), s)), ver[1:])
    if ver[0] == "SW":
        return ver_no >= [major, minor, build]
    elif ver[0] == "DEV":
        return ver_no >= [major, minor]
    assert False, 'unrecognised version type'


class Participant(object):
    def __init__(self):
        self.dvh2DealId = {}
        self.dealInfo = {}
        self.draftXML = {}
        self.sessions = set()

Participants = defaultdict(Participant)

class Session(sessions.session_cls):

    def __init__(self, host=None):
        super(Session, self).__init__(host=host)
        self.PDs = {}

    def post_login(self, user):
        super(Session, self).post_login(user)

        self.participant = Participants[self.participantId]
        self.participant.sessions.add(self)
        self.user = user

    def expectError(self, fn, rc, *args):
        def EqualsOrIn(x, y):
            try:
                return x in y
            except TypeError:
                return x == y

        try:
            rv = fn(*args)
            if not EqualsOrIn(SWERR_Success, rc):
                logging.critical("%s: error=succeded (expected %s) for user=%s" % (fn, str(rc), self.user))
                if expectError_retry:
                    logging.critical("About to retry unexpected behaviour - attach debugger, then press enter")
                    sys.stdin.readline()
                    fn(*args)
                assert False
            return rv
        except APIError,ex:
            if not EqualsOrIn(ex.return_code, rc):
                logging.debug("%s: error=%d (expected %s) for user=%s, specifics=%s" % (fn, ex.return_code, str(rc), self.user, ex.specifics))
                if expectError_retry:
                    logging.critical("About to retry unexpected behaviour - attach debugger, then press enter")
                    sys.stdin.readline()
                    fn(*args)
                raise

    def sendDirectDealTo(self, participant, users, dealXml, privateData="<PrivateData/>", draft = False, backload = False):
        recipXML = ""
        if participant != None:
            recipXML = GetRecipientXml("partyB", participant, users)
        if draft:
            newdvh = self.SubmitDraftNewDeal(dealXml, privateData, recipXML, "")
            dealId, maj, prov, side = self.DealGetIDVersionsAndSide(newdvh)
            self.participant.dvh2DealId[newdvh] = dealId
            return newdvh
        elif self.type == "PI":
            return self.SubmitNewDirectDeal(dealXml, privateData, recipXML, "")
        elif self.type == "AI":
            if not backload:
                return self.SubmitNewMatchDeal(dealXml, privateData, recipXML, "")
            else:
                return self.SubmitBackloadDeal(dealXml, privateData, recipXML, "")
        else:
            assert False, "type %s not AI nor PI" % (self.type, )

    def sendAmendmentTo(self, dvh, who, dealXml, privateData="<PrivateData/>", draft = False):
        recipXML = ""
        if who != None:
            recipXML = GetRecipientXml("partyA", who.participantId, who.userName)
        if draft:
            newdvh = self.SubmitDraftAmendment(dvh, dealXml, privateData, recipXML, "")
            dealId, maj, prov, side = self.DealGetIDVersionsAndSide(newdvh)
            self.participant.dvh2DealId[newdvh] = dealId
            return newdvh
        else:
            return self.SubmitAmendment(dvh, dealXml, privateData, recipXML, "")

    def sendExerciseTo(self, dvh, who, exerciseXml, privateData="<PrivateData/>", rc=SWERR_Success):
        return self.expectError(self.SubmitExercise, rc, dvh, exerciseXml, privateData, GetRecipientXml("partyA", who.participantId, who.userName), "")

    def sendNovationTo(self, dvh, outgoing, toIncoming, incomingParticipantId, toRemaining, remainingParticipantId, dealXml, privateData="<PrivateData/>", draftNovate=False):
        assert dvh in self.participant.dvh2DealId
        submitNovation = self.SubmitNovation if not draftNovate else self.SubmitDraftNovation

        def roleUsers(users):
            if Session in users.__class__.__bases__ :
                return users.userName
            else:
                return users

        newdvh = submitNovation(dvh, dealXml, privateData, \
            GetRecipientsXml( [ \
                GetRecipientXml("partyA", remainingParticipantId, roleUsers(toRemaining)), \
                GetRecipientXml("partyB", outgoing.participantId, outgoing.userName), \
                GetRecipientXml("partyC", incomingParticipantId, roleUsers(toIncoming)) ]), "")
        assert newdvh not in self.participant.dvh2DealId
        dealId, maj, prov, side = self.DealGetIDVersionsAndSide(newdvh)
        self.participant.dvh2DealId[newdvh] = dealId
        return newdvh

    def submitNewBackloadAndNovateDeal(self, incoming, remaining, dealXml, privateData="<PrivateData/>"):
        parties = GetNovationPartiesHrefMap(dealXml, self, incoming, remaining)

        swdml = ReaddressDirectDeal2(dealXml, ((partyId, party.getALegalEntity()) for party, partyId in parties))
        recipXml = GetRecipientsXml([party.getRecipientXml(partyId) for party, partyId in parties])
        dvh = self.SubmitNewBackloadAndNovateDeal(swdml, privateData, recipXml, "")
        dealId, maj, prov, side = self.DealGetIDVersionsAndSide(dvh)
        self.participant.dvh2DealId[dvh] = dealId
        return dealId

    def submitNewBrokeredDeal(self, user1, user2, dealXml):
        dvh =  self.SubmitNewBrokeredDealEx(GetRecipientsXml([user1, user2]), dealXml)
        brokerTradeId = GetValue(dealXml, "swbBrokerTradeId")
        dealId = self.GetSwapsWireIDfromBrokerID(brokerTradeId)
        self.participant.dvh2DealId[dvh] = dealId
        return dvh

    def reSubmitNewBrokeredDeal(self, user1, user2, dealXml):
        return self.ReSubmitNewBrokeredDealEx(GetRecipientsXml([user1, user2]), dealXml)

    def submitNewPrimeBrokerDeal(self, recipient, primeBroker, dealXml, privateData="<PrivateData/>", draft=False):
        recipientsXML = ""
        if recipient and primeBroker:
            recipientsXML = GetRecipientsXml( [ \
                GetRecipientXml("partyA", self.participantId, self.userName), \
                GetRecipientXml("partyB", recipient.participantId, recipient.userName), \
                GetRecipientXml("partyC", primeBroker.participantId, primeBroker.userName) ])
        submitPB = self.SubmitNewPrimeBrokerDeal if not draft else self.SubmitDraftNewPrimeBrokerDeal
        newdvh = submitPB(dealXml, privateData, recipientsXML, "")
        assert newdvh not in self.participant.dvh2DealId
        dealId, maj, prov, side = self.DealGetIDVersionsAndSide(newdvh)
        self.participant.dvh2DealId[newdvh] = dealId
        return newdvh

    def latestDVHFromAppId(self, dealId, major = SWS_LATESTVERSION):
        return self.DealGetVersionHandle(dealId, major, SWS_LATESTVERSION, SWS_MYSIDE)

    def amendDraft(self, dvh, who, dealXml, privateData="<PrivateData/>", rc = SWERR_Success):
        recipXML = ""
        if who != None:
            recipXML = GetRecipientXml("partyA", who.participantId, who.userName)
        if dealXml == None:
            assert rc != SWERR_Success
            dealId = self.participant.dvh2DealId[dvh]
            if dealId not in self.participant.draftXML:
                self.participant.draftXML[dealId] = self.DealGetSWDML(SWML_RECOMMENDED, dvh)
            dealXml = self.participant.draftXML[dealId]
        newdvh = self.expectError(self.DealAmendDraft, rc, dvh, dealXml, privateData, recipXML, "")
        self.participant.dvh2DealId[newdvh] = self.participant.dvh2DealId[dvh]
        return newdvh

    def amendDraftPrimeBroker(self, dvh, recipient, primeBroker, dealXml, privateData="<PrivateData/>", rc = SWERR_Success):
        recipXML = ""
        if recipient != None and primeBroker != None:
            recipXML = GetRecipientsXml( [ \
                GetRecipientXml("partyA", self.participantId, self.userName), \
                GetRecipientXml("partyB", recipient.participantId, recipient.userName), \
                GetRecipientXml("partyC", primeBroker.participantId, primeBroker.userName) ])
        if dealXml == None:
            assert rc != SWERR_Success
            dealId = self.participant.dvh2DealId[dvh]
            if dealId not in self.participant.draftXML:
                self.participant.draftXML[dealId] = self.DealGetSWDML(SWML_RECOMMENDED, dvh)
            dealXml = self.participant.draftXML[dealId]
        newdvh = self.expectError(self.DealAmendDraftPrimeBroker, rc, dvh, dealXml, privateData, recipXML, "")
        self.participant.dvh2DealId[newdvh] = self.participant.dvh2DealId[dvh]
        return newdvh

    def submitPrimeBrokerAmendment(self, dvh, recipient, primeBroker, dealXml, privateData="<PrivateData/>", rc = SWERR_Success):
        recipXML = ""
        if recipient != None and primeBroker != None:
            recipXML = GetRecipientsXml( [ \
                GetRecipientXml("partyA", self.participantId, self.userName), \
                GetRecipientXml("partyB", recipient.participantId, recipient.userName), \
                GetRecipientXml("partyC", primeBroker.participantId, primeBroker.userName) ])
        newdvh = self.expectError(self.SubmitPrimeBrokerAmendment, rc, dvh, dealXml, privateData, recipXML, "")
        self.participant.dvh2DealId[newdvh] = self.participant.dvh2DealId[dvh]
        return newdvh

    def setCorrectPrivateData(self, elems):
        pd = "<PrivateData>"
        for elemName, elemValue in elems.iteritems():
            pd += "<" + elemName + ">" + elemValue + "</"+ elemName.split(' ')[0] + ">"
        pd += "</PrivateData>"
        def cb(newdvh):
            self.PDs[newdvh] = pd
            return newdvh
        return pd, cb

    def updatePrivateData(self, dvh, elems = None, rc = SWERR_Success):
        # Construct the SinkUpdate XML
        if elems is None:
            elems = {"swPrivateTradeId" : str(time()), "swAdditionalField sequence=\"1\"" : str(time()) }
        pd, newdvh_cb = self.setCorrectPrivateData(elems)

        privateData = "<SinkUpdate>%s</SinkUpdate>" % pd.replace('PrivateData>', 'swPrivateData>')
        logger.info(privateData)
        newdvh = self.expectError(self.DealUpdate, rc, dvh, privateData)
        if rc == SWERR_Success and newdvh != dvh:
            assert newdvh not in self.participant.dvh2DealId
            self.participant.dvh2DealId[newdvh] = self.participant.dvh2DealId[dvh]
        newdvh_cb(newdvh)
        return newdvh

    def _clearingUpdate(self, dvh, dealId, majorVer, csXml, rc):
        newdvh = self.expectError(self.DealUpdate, rc, dvh, csXml)
        if rc == SWERR_Success:
            assert newdvh not in self.participant.dvh2DealId
            self.participant.dvh2DealId[newdvh] = self.participant.dvh2DealId[dvh]
        return newdvh

    def clearingStatusUpdate(self, dvh, dealId, majorVer, rc = SWERR_Success):
        id = "%d-%d" % (dealId, majorVer)
        csXml = SCML(StatusUpdate(ClearingServiceTradeReference="CH"+id, ClearingServiceStatusUpdate="Status Updated"),
                     MatchingServiceTradeReference=id)
        return self._clearingUpdate(dvh, dealId, majorVer, csXml, rc)

    def acceptForClearing(self, dvh, dealId, majorVer, rc = SWERR_Success):
        id = "%d-%d" % (dealId, majorVer)
        csXml = SCML(Accept(LchMatchedTradeReference="CH"+id, AcceptText="None"),
                     MatchingServiceTradeReference=id)
        return self._clearingUpdate(dvh, dealId, majorVer, csXml, rc)

    def rejectForClearing(self, dvh, dealId, majorVer, rc = SWERR_Success):
        csXml = SCML(Reject(), MatchingServiceTradeReference="%d-%d" % (dealId, majorVer))
        return self._clearingUpdate(dvh, dealId, majorVer, csXml, rc)

    def declear(self, dvh, dealId, majorVer, rc = SWERR_Success):
        csXml = SCML(AcceptDeclear='', MatchingServiceTradeReference=("%d-%d" % (dealId, majorVer)))
        self.expectError(self.DealUpdateClearing, rc, dvh, csXml)

    def declearReject(self, dvh, dealId, majorVer, rc = SWERR_Success):
        csXml = SCML(RejectDeclear=Reject(), MatchingServiceTradeReference=("%d-%d" % (dealId, majorVer)))
        self.expectError(self.DealUpdateClearing, rc, dvh, csXml)

    def sendChatMessage(self, dvh, chatMessage = None, rc = SWERR_Success):
        if chatMessage is None:
            chatMessage = "ChatMessage " + str(time())
        newdvh = self.expectError(self.DealSendChatMessage, rc, dvh, chatMessage)
        if rc == SWERR_Success:
            assert newdvh not in self.participant.dvh2DealId
            self.participant.dvh2DealId[newdvh] = self.participant.dvh2DealId[dvh]
        return newdvh

    def dealDispute(self, dvh, disputeType = None, rc = SWERR_Success):
        if disputeType is None:
            disputeType = 'Novation'
        disputeXML = Dispute(Type=disputeType, Message='Dispute message')
        newdvh = self.expectError(self.DealDispute, rc, dvh, disputeXML)
        if rc == SWERR_Success:
            assert newdvh not in self.participant.dvh2DealId
            self.participant.dvh2DealId[newdvh] = self.participant.dvh2DealId[dvh]
        return newdvh

    def dealPickup(self, dvh, privateData = "<PrivateData/>", rc = SWERR_Success):
        # Pickup the deal
        newdvh = self.expectError(self.DealPickup, rc, dvh, privateData)
        if rc == SWERR_Success:
            assert newdvh not in self.participant.dvh2DealId
            self.participant.dvh2DealId[newdvh] = self.participant.dvh2DealId[dvh]
        return newdvh

    def dealDeleteDraft(self, dvh, rc = SWERR_Success):
        # Pickup the deal
        newdvh = self.expectError(self.DealDeleteDraft, rc, dvh)
        if rc == SWERR_Success:
            assert newdvh not in self.participant.dvh2DealId
            self.participant.dvh2DealId[newdvh] = self.participant.dvh2DealId[dvh]
        return newdvh

    def dealAffirm(self, dvh, deal = None, privateData = "<PrivateData/>", rc = SWERR_Success):
        if deal is None:
            deal = ""
        else:
            from lxml import etree
            if not etree.iselement(deal):

                SaveXml(deal)
                raise Exception
        newdvh = self.expectError(self.DealAffirm, rc, dvh, deal, privateData, "Affirmed by pyapi")
        if rc == SWERR_Success:
            assert newdvh not in self.participant.dvh2DealId
            self.participant.dvh2DealId[newdvh] = self.participant.dvh2DealId[dvh]
        return newdvh

    def matchUpdate(self, dvh, deal = None, privateData = "<PrivateData/>", rc = SWERR_Success):
        if deal is None:
            deal = ""
        newdvh = self.expectError(self.MatchUpdate, rc, dvh, deal, privateData, "MatchUpdate by pyapi")
        if rc == SWERR_Success:
            assert newdvh not in self.participant.dvh2DealId
            self.participant.dvh2DealId[newdvh] = self.participant.dvh2DealId[dvh]
        return newdvh

    def dealAccept(self, dvh, privateData = "<PrivateData/>", rc = SWERR_Success):
        newdvh = self.expectError(self.DealAccept, rc, dvh, privateData)
        if rc == SWERR_Success:
            assert newdvh not in self.participant.dvh2DealId
            self.participant.dvh2DealId[newdvh] = self.participant.dvh2DealId[dvh]
        return newdvh

    def dealAcceptAffirm(self, dvh, privateData = "<PrivateData/>", rc = SWERR_Success):
        newdvh = self.expectError(self.DealAcceptAffirm, rc, dvh, privateData)
        if rc == SWERR_Success:
            assert newdvh not in self.participant.dvh2DealId
            self.participant.dvh2DealId[newdvh] = self.participant.dvh2DealId[dvh]
        return newdvh

    def dealContinueWithNoPrimeBroker(self, dvh, rc = SWERR_Success):
        newdvh = self.expectError(self.DealContinueWithNoPrimeBroker, rc, dvh)
        if rc == SWERR_Success:
            assert newdvh not in self.participant.dvh2DealId
            # The returned DVH is the DVH of the replacement trade and does not have
            # the same Deal ID as the original trade
        return newdvh

    def dealRelease(self, dvh, privateData = "<PrivateData/>", rc = SWERR_Success):
        newdvh = self.expectError(self.DealRelease, rc, dvh, privateData)
        if rc == SWERR_Success:
            assert newdvh not in self.participant.dvh2DealId
            self.participant.dvh2DealId[newdvh] = self.participant.dvh2DealId[dvh]
        return newdvh

    def dealRequestRevision(self, dvh, msg = "Pyapi asks you revise this", rc = SWERR_Success):
        newdvh = self.expectError(self.DealRequestRevision, rc, dvh, msg)
        if rc == SWERR_Success:
            assert newdvh not in self.participant.dvh2DealId
            self.participant.dvh2DealId[newdvh] = self.participant.dvh2DealId[dvh]
        return newdvh

    def dealPull(self, dvh, rc = SWERR_Success):
        newdvh = self.expectError(self.DealPull, rc, dvh)
        if rc == SWERR_Success and VersionAtLeast(self, 8, 1):
            assert newdvh not in self.participant.dvh2DealId
            self.participant.dvh2DealId[newdvh] = self.participant.dvh2DealId[dvh]
        return newdvh

    def dealTransfer(self, dvh, privateData = "<PrivateData/>", toRecips = None, msg = "Transfer by pyapi", rc = SWERR_Success):
        if Session in toRecips.__class__.__bases__ :
            recipXML = TransferRecipient(UserId=toRecips.userName)
        elif hasattr(toRecips, "toxml") and callable(toRecips.toxml):
            recipXML = toRecips.toxml('UTF-8')
        else:
            recipXML = toRecips
        assert dvh in self.participant.dvh2DealId
        newdvh = self.expectError(self.DealTransfer, rc, dvh, privateData, recipXML, msg)
        if rc == SWERR_Success:
            # Pre-pickup transfer doesn't change DVH
            #assert newdvh not in self.participant.dvh2DealId
            if newdvh not in self.participant.dvh2DealId:
                self.participant.dvh2DealId[newdvh] = self.participant.dvh2DealId[dvh]
        return newdvh

    def dealWithdraw(self, dvh, rc = SWERR_Success):
        newdvh = self.expectError(self.DealWithdraw, rc, dvh)
        if rc == SWERR_Success:
            assert newdvh not in self.participant.dvh2DealId
            self.participant.dvh2DealId[newdvh] = self.participant.dvh2DealId[dvh]
        return newdvh

    def matchDelete(self, dvh, rc = SWERR_Success):
        newdvh = self.expectError(self.MatchDelete, rc, dvh)
        if rc == SWERR_Success:
            assert newdvh not in self.participant.dvh2DealId
            if newdvh not in self.participant.dvh2DealId:
                self.participant.dvh2DealId[newdvh] = self.participant.dvh2DealId[dvh]
        return newdvh

    def dealReject(self, dvh, msgText = "", rc = SWERR_Success):
        newdvh = self.expectError(self.DealReject, rc, dvh, msgText)
        if rc == SWERR_Success:
            assert newdvh not in self.participant.dvh2DealId
            self.participant.dvh2DealId[newdvh] = self.participant.dvh2DealId[dvh]
        return newdvh

    def dealRejectDK(self, dvh, msgText = "by pyapi notifications", rc = SWERR_Success):
        newdvh = self.expectError(self.DealRejectDK, rc, dvh, msgText)
        if rc == SWERR_Success:
            assert newdvh not in self.participant.dvh2DealId
            self.participant.dvh2DealId[newdvh] = self.participant.dvh2DealId[dvh]
        return newdvh

    def dealAcknowledge(self, dvh, rc = SWERR_Success):
        newdvh = self.expectError(self.DealAcknowledge, rc, dvh)
        if rc == SWERR_Success:
            # When acknowledging a deal that is not withdrawn, the dvh is unchanged
            assert dvh == newdvh or newdvh not in self.participant.dvh2DealId
            self.participant.dvh2DealId[newdvh] = self.participant.dvh2DealId[dvh]
        return newdvh

    def submitPostTradeEvent(self, dvh, postTradeXml, receiver, privateData = '<PrivateData/>', rc = SWERR_Success):
        newdvh = self.expectError(self.SubmitPostTradeEvent, rc, dvh, postTradeXml, privateData, receiver, '')
        if rc == SWERR_Success:
            assert newdvh not in self.participant.dvh2DealId
        return newdvh

    def poll(self, maxtimems, timeoutms):
        self.disable_verbose_calls = True
        self.Poll(maxtimems, timeoutms)
        self.disable_verbose_calls = False

    def queryDeals(self, sinkQueryXML):
        logger.debug(sinkQueryXML)
        resultxml = self.QueryDeals(sinkQueryXML)
        logger.debug(resultxml)
        return Parse(resultxml)

    def __associatedTradeId(self, dvh, dealId, key = 'swPrimeBrokerTradeId'):
        dealInfo = self.DealGetXML(dvh, swig_pyapi.SW_DEAL_STATE_INFO_1_0, swig_pyapi.SWX_DealStateInfo)
        if dealInfo.find('<associatedTrade name="%s">%s</associatedTrade>' % (key, str(dealId))) != -1:
            return True
        else:
            return False

    def waitForNotification(self, contractState, newStateStr, reserved = None, newState = SWDS_DealUpdated, \
            dvh = None, dealId = None, privateVer = None, remove = True, side = None, IAmOnMultipleSides = False, \
            swPrimeBrokerTradeId = None, notSide = None):
        assert notSide == None or notSide != side
        import time
        assert reserved is None
        startTime = (time.time(), time.asctime())
        tryCount = 2 * 60 * 10 # How about compromising on 2 minutes or more - much lower than that causes false positives on slower machines
        while tryCount > 0:
            self.poll(100,100)
            for notification in self.notifications:
                if (contractState is None or notification["contractState"] == contractState) and \
                        (newStateStr is None or notification["newStateStr"] == newStateStr) and \
                        (notification["newState"] in newState if hasattr(newState, '__iter__') else \
                                       notification["newState"] == newState) and \
                        (dvh is None or notification["dvh"] == dvh) and \
                        (dealId is None or ((isinstance(dealId, set) and notification["dealId"] in dealId) or notification["dealId"] == dealId)) and \
                        (privateVer is None or notification["privateVer"] == privateVer) and \
                        (side is None or notification["side"] == side) and \
                        (notSide is None or notification["side"] != notSide) and \
                        (swPrimeBrokerTradeId is None or self.__associatedTradeId(notification['dvh'], swPrimeBrokerTradeId)):
                    logger.info(self.user + " waited for notification: " + str(notification))
                    # FIXME: Broker Use of DVH's is incomplete
                    if self.groupSubType != "Broker":
                        dvh = notification["dvh"]
                    if dvh != None and dvh != "":
                        assert dvh not in self.participant.dvh2DealId or self.participant.dvh2DealId[dvh] == notification["dealId"]
                        self.participant.dvh2DealId[dvh] = notification["dealId"]
                        if not noChecks:
                            # Check that the given deal, major ver, private ver and side are a valid combination, avoid regression of bugs 22358 or 24184
                            if notification["contractState"] != "Novated" and notification["contractState"] != "New-Novated":
                                self.DealGetVersionHandle(notification["dealId"], notification["majorVer"], notification["privateVer"], notification["side"])
                            if not IAmOnMultipleSides:
                                mySide = self.DealGetMySide(notification["dealId"], notification["majorVer"])
                                assert mySide == notification["side"], "Expected mySide %s to match %s for user %s" % (str(mySide), notification["side"], self.user)

                    if remove:
                        self.notifications.remove(notification)
                    return notification
            tryCount = tryCount - 1
        if len(self.notifications) == 0:
            errmsg = "No notifications received for " + self.user + " elapsedTime: %s sec, start time: %s" % (time.time() - startTime[0], startTime[1])
        else:
            errmsg = "No matching notifications received for " + self.user + ".  Available notifications: " + str(self.notifications)
        errmsg = errmsg + "\nLooking for: contractState '%s', newStateStr '%s', newState '%s', dvh '%s', dealId '%s', privateVer '%s', side '%s', not side '%s'" % \
                (contractState, newStateStr, DealState(newState), str(dvh), str(dealId), str(privateVer), str(side), str(notSide))
        assert not errmsg, errmsg

    def dealStateCB(self, dealData):
        try:
            self.notifications.append(dealData)
            dealData['newState'] = DealState(dealData['newState'])
            if self.verbose:
                logger.info("%s got notification: %s" % (self.userName, str(dealData)))
            dealId = dealData["dealId"]
            majorVer = dealData["majorVer"]
            dvh = dealData["dvh"]
            side = dealData["side"]

            # If we have seen the DVH before, it must refer to the same deal as before
            if dvh in self.participant.dvh2DealId:
                assert[self.participant.dvh2DealId[dvh] == dealId]
            else:
                self.participant.dvh2DealId[dvh] = dealId

            if dealId not in self.participant.dealInfo:
                self.participant.dealInfo[dealId] = {}
            if majorVer not in self.participant.dealInfo[dealId]:
                self.participant.dealInfo[dealId][majorVer] = {}
            if side not in self.participant.dealInfo[dealId][majorVer]:
                self.participant.dealInfo[dealId][majorVer][side] = {"dvhs" : []}
            self.participant.dealInfo[dealId][majorVer][side]["dvhs"].append(dvh)
        except:
            logger.info("Unexpected error:" + str(sys.exc_info()[0]))

sessions.session_cls = Session

class TraceSession(Session):

    """Temporary class which persists notification state on a session.

    Once all tests are using the engine framework we can migrate this class behaviour
    to the Session superclass.
    """

    def __init__(self, host=None):

        Session.__init__(self, host)
        self.waited_notifications = []

    @staticmethod
    def downcast(session):

        assert isinstance(session, Session)
        if session.__class__ == Session:
            session.__class__ = TraceSession

        setattr(session, 'waited_notifications', [])

    def waitForNotification(self, *args, **keywords):
        notification = Session.waitForNotification(self, *args, **keywords)
        self.waited_notifications.append(notification)
        return notification

class DVHs(object):
    def __init__(self, session, p = None, excludeFns = None, initialMajorVer = 1, IAmOnMultipleSides = False,
                 isPreAccepted = False, contractState = None, cpty = None, isSwaption = False, checkDraftUnavailable = True):
        assert p is None
        self.IAmOnMultipleSides = IAmOnMultipleSides
        self.session = session
        self.addressed = False
        self.cpty = cpty
        self.isSwaption = isSwaption
        self.dvhspermv = {}
        self.highestMajorVer = initialMajorVer - 1
        self.latestContractState = None
        self.lastDealState = None
        self.lastNewStateStr = None
        self.mySide = None
        self.contractStates = {}
        if contractState is not None:
            self.contractStates[initialMajorVer] = contractState
        self.clearingRejected = {}
        self.lastPrivateVer = 0
        self.isPreAccepted = isPreAccepted
        if excludeFns is None:
            self.excludeFns = set()
        else:
            self.excludeFns = excludeFns

    def DealId(self):
        return self.session.participant.dvh2DealId[self.Latest()]

    # Wait's for the notification and appends any DVH to the set of DVHs
    def waitForNotification(self, contractState, newStateStr, reserved = None, newState = SWDS_DealUpdated, dvh = None, dealId = None, privateVer = None, remove = True, swPrimeBrokerTradeId = None):
        assert reserved is None
        assert not self.session.singleSided

        if dealId is None and not self.Empty():
            if self.session.groupSubType != "Broker": # FIXME: Broker DVHs not yet consistent
                dealId = self.session.participant.dvh2DealId[self.Latest()]
            else:
                dealId = self.session.GetSwapsWireIDfromBrokerID(self.brokerTradeId)
        if contractState is None and self.highestMajorVer in self.contractStates:
            contractState = self.contractStates[self.highestMajorVer]
        #assert self.mySide != None or not self.IAmOnMultipleSides or newState != SWDS_DealUpdated, "The first notification for users on multiple sides cannot be a SWDS_DealUpdated if their side is unknown"
        notification = self.session.waitForNotification(contractState, newStateStr, \
            newState = newState, dvh = dvh, dealId = dealId, privateVer = privateVer, \
            side = self.mySide, IAmOnMultipleSides = self.IAmOnMultipleSides, remove = remove, swPrimeBrokerTradeId = swPrimeBrokerTradeId)
        self.mySide = notification["side"]
        edvh = notification["dvh"]
        majorVer = notification["majorVer"]
        if edvh != "":
            self.Add(edvh, majorVer = notification["majorVer"])
        self.lastPrivateVer = notification["privateVer"]
        if newState != SWDS_DealUpdated:
            self.lastDealState = notification["newState"]
            self.lastNewStateStr = notification["newStateStr"]
        return notification

    def Empty(self, majorVer = None):
        if majorVer is None:
            majorVer = self.highestMajorVer
        return majorVer not in self.dvhspermv or len(self.dvhspermv[majorVer]) == 0

    def ModifyExclude(self, x = None, add = None, remove = None):
        if self.session.singleSided: return
        assert x is None
        if add != None:
            logger.debug("Adding %s to %s for %s" % (add, self.excludeFns, self.session.user))
            for f in add:
                assert f in ALL_DEAL_ACTIONS
                assert f not in self.excludeFns, "%s already in excludeFns" % f
                self.excludeFns.add(f)
        if remove != None:
            logger.debug("Removing %s from %s for %s" % (remove, self.excludeFns, self.session.user))
            for f in remove:
                assert f in ALL_DEAL_ACTIONS
                self.excludeFns.remove(f)

    def Add(self, dvh, dontUse = None, newState = None, newStateStr = None, majorVer = None, privateVer = 0, contractState = None, draftNovate = None):
        assert dontUse is None
        assert len(dvh) == 64
        self.lastDealState = newState
        self.lastNewStateStr = newStateStr
        self.lastPrivateVer = privateVer
        if self.lastDealState != None:
            assert self.session.DealGetDealState(dvh) == self.lastDealState
        if majorVer is None:
            majorVer = self.highestMajorVer
        assert majorVer >= 1
        if contractState != None:
            assert majorVer not in self.contractStates or self.contractStates[majorVer] == contractState
            self.contractStates[majorVer] = contractState
        logger.info("%s adding %s %d" % (self.session.user, dvh, majorVer))
        if majorVer not in self.dvhspermv:
            # We shouldn't first find out about an older major version
            # after knowing of a newer one
            assert majorVer >= self.highestMajorVer
            self.dvhspermv[majorVer] = []
            self.highestMajorVer = majorVer
        dvhs = self.dvhspermv[majorVer]
        if dvh in self.dvhspermv[majorVer]:
            if dvh == dvhs[-1]:
                logger.info("Warning: Duplicate DVH")
            else:
                logger.info("Warning: Duplicate DVH - GOING BACKWARDS!")
            # Remove it and add it again to move to the end
            dvhs.remove(dvh)
        else:
            if len(dvhs) > 0:
                lastesid = dvhs[-1][-32:]
                thisesid = dvh[-32:]
                assert lastesid == thisesid or draftNovate, ("ESID changed from " + lastesid + " to " + thisesid + \
                    " user " + self.session.user + " dealId " + str(self.session.participant.dvh2DealId[dvhs[-1]]))
        dvhs.append(dvh)

    def Latest(self, majorVer = None):
        if self.session.singleSided: return
        if majorVer is None:
            majorVer = self.highestMajorVer
        for i in xrange(majorVer, -1, -1):
            try:
                return self.dvhspermv[majorVer][-1]
            except (KeyError, IndexError):
                pass
        assert False, 'No dvh found for any major version up to %d' % majorVer

    def HasDVH(self, majorVer = None):
        if majorVer is None:
            majorVer = self.highestMajorVer
        return majorVer in self.dvhspermv and len(self.dvhspermv[majorVer]) > 0

    def LatestContractState(self):
        return self.latestContractState

    def Oldest(self, majorVer = None):
        if majorVer is None:
            majorVer = self.highestMajorVer
        return self.dvhspermv[majorVer][0]

    def Old(self, majorVer = None):
        if majorVer is None:
            majorVer = self.highestMajorVer
        if majorVer in self.dvhspermv:
            return self.dvhspermv[majorVer][0:-2]
        return []

    def All(self, majorVer = None):
        if majorVer is None:
            majorVer = self.highestMajorVer
        return self.dvhspermv[majorVer]

    def checkOldDVHsNotAllowed(self, exclude = []):
        for dvh in self.Old():
            session = self.session
            if self.session.groupSubType == "Broker":
                return # FIXME: Broker DVH use is not yet consistent
            logger.info(session.user + " Checking not allowed functions for old DVH " + dvh)
            if session.type == "AI":
                eairc = SWERR_HandleNotLatest
                epirc = SWERR_WrongUserType
            else:
                eairc = SWERR_WrongUserType
                epirc = SWERR_HandleNotLatest
            if "P" not in exclude:
                session.dealPickup(dvh, rc = epirc)
            if "A" not in exclude:
                session.dealAffirm(dvh, rc = epirc)
            if "C" not in exclude:
                session.dealAccept(dvh, rc = epirc)
            if "DD" not in exclude:
                session.dealDeleteDraft(dvh, rc = epirc)
            if "DU" not in exclude and session.groupSubType != "Clearing House":
                session.amendDraft(dvh, None, None, rc = epirc)
            if "R" not in exclude:
                session.dealRelease(dvh, rc = epirc)
            if "K" not in exclude:
                session.dealAcknowledge(dvh, rc = epirc)
            if "J" not in exclude:
                session.dealReject(dvh, rc = epirc)
            if "RejectDK" not in exclude:
                session.dealRejectDK(dvh, rc = epirc)
            if "W" not in self.excludeFns:
                session.dealWithdraw(dvh, rc = epirc)
            if "MD" not in self.excludeFns:
                session.matchDelete(dvh, rc = eairc)
            if "MU" not in self.excludeFns:
                session.matchUpdate(dvh, rc = eairc)
            if "M" not in self.excludeFns:
                session.sendChatMessage(dvh, rc = SWERR_HandleNotLatest)
            # BUG The minor version may not have changed on a bilateral change so this function
            # often gives unexpected results
            # if "SFC" not in self.excludeFns:
            #    session.updatePrivateData(dvh, { "swSendForClearing" : "true" }, rc = SWERR_HandleNotLatest)
            # BUG The minor version may not have changed on a bilateral change so this function
            # often gives unexpected results
            # if "SPB" not in exclude:
            #    session.updatePrivateData(dvh, { "swPrivateBookingState" : "XXXX" }, rc = SWERR_HandleNotLatest)


    def checkDealActionUnavailableOnOldOrNewDealDVH(self, **kwargs):
        """Bug 30993 - Deal actions (excluding uniamends) act on the novation confirmation
        DVH, not old or new deal DVH."""

        session = self.session
        logger.info(session.user + " Checking unavailable deal actions on DVH of old or new deal")

        actions = (
                        'dealReject',
                        'sendChatMessage',
                        'dealPickup',
                        'dealRelease',
                        'dealTransfer',
                        'dealWithdraw',
                        'dealPull',
                        'dealDispute',
                        'dealAffirm',
                        'dealAccept',
                        'dealAcknowledge',
                        'dealRequestRevision',
                        'dealAcceptAffirm',
                        'dealContinueWithNoPrimeBroker',
                        'dealRejectDK',
                    )

        for action in actions:
            for dvh in self.All():
                logger.info("Checking %s deal actions on DVH (%s) of old or new deal for user %s, with latest (%s)" % (action, dvh, session.user, self.Latest()))
                rc = (SWERR_ActionUnavailable, SWERR_HandleNotLatest) if dvh == self.Latest() else (SWERR_HandleNotLatest, SWERR_ActionUnavailable)
                rc = (rc[0] if not kwargs['enableWithdrawRejectWorkaround'] else rc)
                try:
                    if action == 'dealTransfer':
                        if 'toRecips' in kwargs:
                            session.dealTransfer(dvh, toRecips = kwargs['toRecips'], rc = rc)
                    else:
                        getattr(session, action)(dvh, rc = rc)
                except APIError,ex:
                    # Bug 33384
                    if kwargs['enableWithdrawRejectWorkaround'] and ex.return_code in rc:
                        logger.info("%s returned when expecting %s for action %s" % (ex.return_code, rc[0], action))
                        continue
                    raise

    def checkNotAllowedFunctions(self, isClearedAndPostTradeEventInProgress = False, checkDUNotAllowed = True, latestContractState = "New", highestMajorVer = 1):
        if not self.Empty() and self.session.logged_in:
            dvh = self.Latest()
            session = self.session
            if session.type == "AI":
                eairc = SWERR_ActionUnavailable
                epirc = SWERR_WrongUserType
            else:
                eairc = SWERR_WrongUserType
                epirc = SWERR_ActionUnavailable
            logger.info(session.user + " Checking not allowed functions for latest known DVH " + dvh)
            try:
                self._checkNotAllowedFunctions(session, dvh, eairc, epirc, \
                    isClearedAndPostTradeEventInProgress = isClearedAndPostTradeEventInProgress,
                    checkDUNotAllowed = checkDUNotAllowed,
                    latestContractState = latestContractState,
                    highestMajorVer = highestMajorVer)
            except APIError,ex:
                if ex.return_code != SWERR_HandleNotLatest:
                    raise
                dealId, maj, prov, side = session.DealGetIDVersionsAndSide(dvh)
                dvh2 = session.DealGetVersionHandle(dealId, -1, -1, -1)
                assert dvh2 != dvh, "Got out of date error, but latest dvh is unchanged: %s" % dvh
                logger.info(session.user + " DVH claimed out of date - checking not allowed functions for new latest DVH " + dvh2)
                self._checkNotAllowedFunctions(session, dvh2, eairc, epirc, \
                    isClearedAndPostTradeEventInProgress = isClearedAndPostTradeEventInProgress,
                    checkDUNotAllowed = checkDUNotAllowed,
                    latestContractState = latestContractState,
                    highestMajorVer = highestMajorVer)

    def _checkNotAllowedFunctions(self, session, dvh, eairc, epirc, isClearedAndPostTradeEventInProgress = False, checkDUNotAllowed = True, latestContractState = "New", highestMajorVer = 1):
            if self.lastDealState != None:
                if session.groupSubType == "Broker":
                    retState = session.BrokeredDealGetState(self.brokerTradeId, -1, -1)
                    assert retState == self.lastDealState,\
                            '%s != %s' % (DealState(retState), self.lastDealState)
                else:
                    retState = session.DealGetDealState(dvh)
                    assert self.lastDealState == SWDS_Terminated or retState == self.lastDealState, '%s != %s for %s' % (retState, self.lastDealState, session.userName)
            if "P" not in self.excludeFns:
                if self.session.groupSubType == "Broker":
                    pass # FIXME: Brokers shouldn't be allowed to call this function (never valid)
                else:
                    session.dealPickup(dvh, rc = epirc)
            if "A" not in self.excludeFns:
                if self.session.groupSubType == "Broker":
                    pass # FIXME: Brokers shouldn't be allowed to call this function (never valid)
                else:
                    session.dealAffirm(dvh, rc = epirc)
            if "C" not in self.excludeFns:
                if session.groupSubType == "Broker":
                    pass # FIXME: Brokers shouldn't be allowed to call this function (never valid)
                elif self.isPreAccepted:
                    session.dealAccept(dvh, rc = SWERR_PreAcceptedAcceptAffirm)
                else:
                    session.dealAccept(dvh, rc = epirc)
            if "DD" not in self.excludeFns:
                if self.session.groupSubType == "Broker":
                    pass # TODO: drafts not implemented for brokers
                else:
                    session.dealDeleteDraft(dvh, rc = epirc)
            if "DU" not in self.excludeFns and session.groupSubType != "Clearing House":
                if self.session.groupSubType == "Broker" or not checkDUNotAllowed:
                    pass # TODO: drafts not implemented for brokers
                else:
                    # epirc the expected error
                    # however due to partial implementation will usually see SWERR_PermissionError
                    # when transferring will get SWERR_NoRecipients
                    # frankly - the error does not matter too much. What matters is simply that get an error.
                    # FIXME: Pass valid parameters according to the scenario to get better errors
                    # Double FIXME: SWERR_InternalError: "Attempted to change the value of 'Force Mandatory Clearing' in entity
                    session.amendDraft(dvh, None, None, rc = (epirc, SWERR_PermissionError, SWERR_NoRecipients, SWERR_InvalidDeal, SWERR_InternalError))
            if "R" not in self.excludeFns:
                if self.session.groupSubType == "Broker":
                    pass # FIXME: Brokers shouldn't be allowed to call this function (never valid)
                else:
                    session.dealRelease(dvh, rc = epirc)
            if "RR" not in self.excludeFns:
                if self.session.groupSubType == "Broker":
                    pass # FIXME: Brokers shouldn't be allowed to call this function (never valid)
                else:
                    session.dealRequestRevision(dvh, rc = epirc)
            if "L" not in self.excludeFns:
                if self.session.groupSubType == "Broker":
                    pass # FIXME: Brokers shouldn't be allowed to call this function (never valid)
                else:
                    session.dealPull(dvh, rc = epirc)
            if "K" not in self.excludeFns:
                if self.session.groupSubType == "Broker":
                    pass # FIXME: Brokers shouldn't be allowed to call this function (never valid)
                else:
                    session.dealAcknowledge(dvh, epirc)
            if "W" not in self.excludeFns:
                if self.session.groupSubType == "Broker":
                    pass # TODO should have some kind of test here
                else:
                    session.dealWithdraw(dvh, rc = epirc)
            if "MD" not in self.excludeFns:
                if self.session.groupSubType == "Broker":
                    pass # FIXME: Brokers shouldn't be allowed to call this function (never valid)
                else:
                    session.matchDelete(dvh, rc = eairc)
            if "MU" not in self.excludeFns:
                #BUG34482 misleading - it always returns SWERR_ActionUnavailable if the SWDML is empty!
                #BUG34484 it returns internal error if it isn't
                #session.matchUpdate(dvh, rc = eairc)
                pass
            if "J" not in self.excludeFns:
                if self.session.groupSubType == "Broker":
                    pass # FIXME: Brokers shouldn't be allowed to call this function (never valid)
                else:
                    session.dealReject(dvh, rc = epirc)
            if "JD" not in self.excludeFns:
                if self.session.groupSubType == "Broker":
                    pass # FIXME: Brokers shouldn't be allowed to call this function (never valid)
                else:
                    session.dealRejectDK(dvh, rc = epirc)
            if "M" not in self.excludeFns:
                if self.session.groupSubType == "Broker":
                    pass # TODO: Not implemented for brokers
                else:
                    session.sendChatMessage(dvh, rc = SWERR_ActionUnavailable)
            if "D" not in self.excludeFns:
                if self.session.groupSubType == "Broker":
                    pass # FIXME: Brokers shouldn't be allowed to call this function (never valid)
                else:
                    session.dealDispute(dvh, rc = SWERR_ActionUnavailable)
            if "SPB" not in self.excludeFns:
                # You can only update the private booking state when its released
                if session.groupSubType == "Broker":
                    pass # FIXME: Brokers shouldn't be allowed to call this function (never valid)
                else:
                    session.updatePrivateData(dvh, { "swPrivateBookingState" : "XXXX" }, rc = (SWERR_ActionUnavailable, SWERR_ActionNotYetAvailable))
            if "SPT" not in self.excludeFns and self.cpty:
                if session.groupSubType == "Broker":
                    pass # FIXME: Brokers shouldn't be allowed to call this function (never valid)
                else:
                    session.submitPostTradeEvent(dvh, cancellation(), self.cpty, rc = SWERR_ActionUnavailable)
            assert self.isSwaption or "SPE" not in self.excludeFns
            if (not self.isSwaption or "SPE" not in self.excludeFns) and self.cpty:
                if session.groupSubType == "Broker":
                    pass # FIXME: Brokers shouldn't be allowed to call this function (never valid)
                else:
                    exerciseXml = GetPhysicalExerciseXml(session)
                    session.sendExerciseTo(dvh, self.cpty, exerciseXml, rc = SWERR_ActionUnavailable)
            if "SFC" not in self.excludeFns:
                if session.groupSubType == "Broker":
                    pass # FIXME: Brokers shouldn't be allowed to call this function (never valid)
                elif session.groupSubType != "Clearing House" and latestContractState == "Clearing":
                    pass # Clearing house may have rejected which changes error (incorrectly?)
                    ### TODO ###
                    #session.updatePrivateData(dvh, { "swSendForClearing" : "true" }, rc = SWERR_DealNotEligibleToClear)
                else:
                    session.updatePrivateData(dvh, { "swSendForClearing" : "true" }, \
                                rc = (SWERR_ActionUnavailable, SWERR_DealNotEligibleToClear))
            if "AFC" not in self.excludeFns:
                if session.groupSubType == "Broker":
                    pass # FIXME: Brokers shouldn't be allowed to call this function (never valid)
                elif session.groupSubType != "Clearing House":
                    session.acceptForClearing(dvh, self.DealId(), highestMajorVer, rc = SWERR_InvalidPermissions)
                elif latestContractState != "Clearing":
                    session.acceptForClearing(dvh, self.DealId(), highestMajorVer, rc = (SWERR_TradeIsNotCleared,SWERR_AlreadyRegisteredForClearing,SWERR_AlreadyDeCleared,SWERR_AlreadyRejectedForClearing))
                elif "DC" in self.excludeFns:
                    session.acceptForClearing(dvh, self.DealId(), highestMajorVer, rc = SWERR_AlreadyRegisteredForClearing)
                elif self.clearingRejected.get(self.highestMajorVer, False):
                    session.acceptForClearing(dvh, self.DealId(), highestMajorVer, rc = SWERR_AlreadyRejectedForClearing)
                else:
                    session.acceptForClearing(dvh, self.DealId(), highestMajorVer, rc = SWERR_AlreadyDeCleared)
            if "RFC" not in self.excludeFns:
                if session.groupSubType == "Broker":
                    pass # FIXME: Brokers shouldn't be allowed to call this function (never valid)
                elif session.groupSubType != "Clearing House":
                    session.rejectForClearing(dvh, self.DealId(), highestMajorVer, rc = SWERR_InvalidPermissions)
                elif latestContractState != "Clearing":
                    session.rejectForClearing(dvh, self.DealId(), highestMajorVer, rc = (SWERR_TradeIsNotCleared,SWERR_AlreadyRegisteredForClearing,SWERR_AlreadyDeCleared,SWERR_AlreadyRejectedForClearing))
                elif "DC" in self.excludeFns:
                    session.rejectForClearing(dvh, self.DealId(), highestMajorVer, rc = SWERR_AlreadyRegisteredForClearing)
                elif self.clearingRejected.get(self.highestMajorVer, False):
                    session.rejectForClearing(dvh, self.DealId(), highestMajorVer, rc = SWERR_AlreadyRejectedForClearing)
                else:
                    session.rejectForClearing(dvh, self.DealId(), highestMajorVer, rc = SWERR_AlreadyDeCleared)
            if "CSU" not in self.excludeFns:
                if session.groupSubType == "Broker":
                    pass # FIXME: Brokers shouldn't be allowed to call this function (never valid)
                elif session.groupSubType != "Clearing House":
                    session.clearingStatusUpdate(dvh, self.DealId(), highestMajorVer, rc = SWERR_InvalidPermissions)

class DVHSets(object):
    def __init__(self, doNotUse = None, dvhSets = None, checkConsistent = True,
                 checkOldNotAllowed = True, checkNotAllowedFns = True, checkSWDML = True,
                 checkNoExtraBogusDVHs = True, checkActionOnOldOrNewDealDVH = False, checkDUNotAllowed = True,
                 areNovationConfirmations = False, checkActiveDeals = True):
        assert doNotUse is None
        self.dvhSets = dvhSets if dvhSets != None else []
        self.checkConsistent = checkConsistent
        self.checkOldNotAllowed = checkOldNotAllowed
        self.checkSWDML = checkSWDML
        self.checkNotAllowedFns = checkNotAllowedFns
        self.checkNoExtraBogusDVHs = checkNoExtraBogusDVHs
        self.checkActiveDeals = checkActiveDeals
        self.dvh2SWDML = {}
        self.dvh2ClearingXML = {}
        self.dvh2SWML = {}
        self.checkDUNotAllowed = checkDUNotAllowed
        # FIXME: Only used to avoid PV checks on nov-conf DVHs
        self.areNovationConfirmations = areNovationConfirmations

    def CheckNoNotifications(self, wait=False):
        sessions = [dvh.session for dvh in self.dvhSets]
        if len(sessions) == 0:
            return

        if wait:
            logger.info("Checking for No notifications for 1s")
            sessions[0].poll(1000, 1000)

        unexpectedExtra = ""
        for session in sessions:
            if session.notifications:
                unexpectedExtra = unexpectedExtra + "User %s has %d unexpected Extra Notifications: %s\n" % (session.user, len(session.notifications), str(session.notifications))
                session.notifications.clear()
        assert not unexpectedExtra, unexpectedExtra

    def CheckActionsComplete(self):
        self.CheckNoNotifications(False)
        for dvhs in self.dvhSets:
            if dvhs.session != None and not dvhs.Empty():
                if dvhs.session.groupSubType == "Broker":
                    continue # FIXME: Brokers use of DVHs is not yet consistent
                logger.info("CheckActionsComplete: %s trade %d is %s" % (dvhs.session.user, dvhs.DealId(), str(dvhs.excludeFns)))
                for allowedAtEnd in ["SPB", "SFC", "DC", "SPE", "SPT"]:
                    dvhs.excludeFns.discard(allowedAtEnd)
                #BUG?????
                if dvhs.session.type == "AI" and "M" in dvhs.excludeFns:
                    dvhs.excludeFns.remove("M")
                #BUG?????-END
                assert len(dvhs.excludeFns) == 0, 'excludeFns not empty: %s' % (dvhs.excludeFns, )

        if self.checkSWDML:
            self.checkSWDMLCorrect(True)
        if self.checkActiveDeals:
            self.checkNoActiveDeals()

    def Add(self, dvhs):
        self.dvhSets.append(dvhs)

    def SetCheckConsistent(self, state):
        oldState = self.checkConsistent
        self.checkConsistent = state
        return oldState

    def SetCheckOldNotAllowed(self, state):
        oldState = self.checkOldNotAllowed
        self.checkOldNotAllowed = state
        return oldState

    def checkSWDMLCorrect(self, checkAll = False):
        def CheckSWML(old_xml, xml, fixupfn):
            if old_xml != xml:
                xml = fixupfn(xml)
                xml2= fixupfn(old_xml)
                diff = DiffXml(xml, xml2, ignore_namespaces=True)
                assert diff == '', diff

        def CheckPD(correct_pd, pd):
            def _get_field_xml(xml, is_correct=False):
                stub = Parse('<pyapiStubNoTagHere/>')
                try:
                    node = GetNode(xml, field)
                except NodeDoesNotExist:
                    return stub

                if 'fieldName' in node.attrib:
                    del node.attrib['fieldName']
                is_bool = 'swAdditionalField' in field and '60' in field
                if is_bool:
                    assert node.text in ['true', 'T', 'F'], 'boolean additional field must have true/T/F value (is "%s")' % node.text
                    # false in boolean fields means empty value
                    is_empty = node.text == 'F'
                else:
                    is_empty = not node.text

                if is_correct:
                    if is_empty:
                        # ignore empty nodes in correct node - they should be removed from output
                        return stub
                    elif is_bool and node.text == 'T':
                        # in swml we output 'true'
                        node.text = 'true'
                return node

            for field in PRIVATE_DATA_FIELDS + ("//swAdditionalField[@sequence='1']", "//swAdditionalField[@sequence='60']"):
                if field in ('swTradingBookId', 'swPrivateBookingState', 'swAdditionalField', 'swPrivateTradeId'):
                    # don't compare - book can be set by default book property,
                    # and swPrivateBookingState changes with booking state
                    continue
                # empty values in the modifying PD should cause no values in resulting PD:
                field1 = _get_field_xml(correct_pd, is_correct=True)
                field2 = _get_field_xml(pd)
                diff = DiffXml(field1, field2, ignore_namespaces=True)
                assert diff == '', diff

        def SetOrCheck(xmlmap, checkAll, getfn, fixupfn = lambda x: x):
            """Puts xml in map if it's not there or checks sw(d)ml or
            private data for correctness.

            @param checkAll: whether to compare SWML
            @return: swml from map, which should be the first one retrieved
                     from server ever"""
            # check pd if it's stored:
            checkPD = dvh in dvhs.session.PDs
            if dvh not in xmlmap:
                # first appearance of any swml - add it to map
                first = current = xmlmap[dvh] = getfn()
            else:
                first = xmlmap[dvh]
                if checkAll or checkPD:
                    # get current swml to compare with expected one
                    current = getfn()
                if checkAll:
                    # compare with first appearance
                    CheckSWML(first, current, fixupfn)
            if checkPD:
                # compare with expected private data that is set by Session.setCorrectPrivateData's callback
                new_pd = Print(GetNode(current, 'swPrivateData')).replace('swPrivateData', 'PrivateData')
                new_pd = StripNamespaces(new_pd)
                pd = StripNamespaces(dvhs.session.PDs[dvh])
                CheckPD(pd, new_pd)
                # check only once after update:
                del dvhs.session.PDs[dvh]
            return first

        def SWDMLWorkarounds(dealXML):
            xml = Parse(dealXML)
            # Remove any broken tags for now
            # BUG 33562
            xml = RemoveNode(xml, "party[@id='partyC']")
            return xml

        def SWMLWorkarounds(dealXML):
            xml = Parse(dealXML)
            # Remove any broken tags for now
            # BUG 29768, 29818, 33562
            for node in (EvalXPath(xml, "//swml:swTraderMessage") +
                         EvalXPath(xml, "//swml:swTrader")  +
                         EvalXPath(xml, "//fpml:party[@id='partyC']")):
                node.getparent().remove(node)
            return xml

        # SWDML should be unchanging over time for a given DVH...
        if os.getenv('API_TEST_NOSWDML') == "1":
            return
        for dvhs in self.dvhSets:
            if not dvhs.Empty() and dvhs.session.logged_in:
                if dvhs.session.groupSubType == 'Clearing House':
                    for dvh in dvhs.All():
                        SetOrCheck(self.dvh2ClearingXML, checkAll, lambda: dvhs.session.DealGetClearingXML(dvh, '4-2'))
                else:
                    for dvh in dvhs.All():
                        swml = SetOrCheck(self.dvh2SWML, checkAll, lambda: dvhs.session.DealGetSWML(SWML_RECOMMENDED, dvh), SWMLWorkarounds)
                        SetOrCheck(self.dvh2SWDML, checkAll, lambda: dvhs.session.GetSWDMLfromSWML(swml), SWDMLWorkarounds)
                    if dvhs.lastNewStateStr != None and dvhs.session.groupSubType != 'Broker':
                        # broker's PrivateBookingState has different meaning than newStateStr
                        result_xml = Parse(self.dvh2SWML[dvhs.Latest()])
                        newStateStr = GetValue(result_xml, "swPrivateBookingState")
                        assert dvhs.lastDealState == SWDS_Terminated or dvhs.lastNewStateStr == newStateStr, '%s %s!=%s for %s' % (dvhs.Latest(), dvhs.lastNewStateStr, newStateStr, dvhs.session.userName)
                        if not self.areNovationConfirmations:
                            # FIXME: Cant check PV on the conf notifications, as the PVs that
                            # come back are from the old/new trade (I presume, they dont match at least)
                            privateVer = long(GetValue(result_xml, "swPrivateDataVersionId"))
                            assert dvhs.lastPrivateVer == privateVer, '%s %s %s!=%s' % (dvhs.session.userName, dvhs.Latest(), dvhs.lastPrivateVer, privateVer)

    def checkOldDVHsNotAllowed(self):
        for dvhs in self.dvhSets:
            if not dvhs.Empty() and dvhs.session.logged_in:
                dvhs.checkOldDVHsNotAllowed()

    def checkDVHsConsistent(self):
        for dvhs in self.dvhSets:
            if dvhs.session.groupSubType == "Broker":
                continue # FIXME: Broker Use of DVH's is incomplete
            if not dvhs.Empty() and dvhs.session.logged_in:
                participant = dvhs.session.participant
                dealId = participant.dvh2DealId[dvhs.Latest()]
                # Bug 42945
                # dvhs.session.DealGetPrivateBookingState(dealId, -1, -1)
                dealId2, maj2, prov2, side2 = dvhs.session.DealGetIDVersionsAndSide(dvhs.Oldest())
                assert dealId == dealId2
                assert maj2 == dvhs.highestMajorVer
                advhs = dvhs.session.DealGetAllVersionHandles(dealId, maj2, side2)
                bdvhs = dvhs.All()[:]
                anyBogus = False
                for i in advhs:
                    if i not in bdvhs:
                        logger.info("DealGetAllVersionHandles returned an unexpected DVH (one for which no notification was received) " + i)
                        dvhs.session.participant.dvh2DealId[i] = dealId
                        anyBogus = True
                if anyBogus:
                    dvhs.dvhspermv[dvhs.highestMajorVer] = advhs
                    dvhs.dvhspermv[dvhs.highestMajorVer].reverse()
                    dealId2, maj2, prov2, side2 = dvhs.session.DealGetIDVersionsAndSide(dvhs.Oldest())
                    assert dealId == dealId2
                    assert maj2 == dvhs.highestMajorVer
                if not getattr(self, 'skipBrokenChecksOnNovations', False) and not getattr(self, 'skipBrokenChecksOnBroker', False):
                    for i in bdvhs:
                        assert i in advhs, "%s not in DealGetAllVersionHandles for trade %s and session %s" % (i, dealId, dvhs.session.userName)
#                assert dealId2 not in participant.dealInfo or \
#                    maj2 not in participant.dealInfo[dealId2] or \
#                    side2 not in participant.dealInfo[dealId2][maj2] or \
#                    dvhs.Oldest() in participant.dealInfo[dealId2][maj2][side2]["dvhs"]
                for dvh in dvhs.All()[1:]:
                    dealId3, maj3, prov3, side3 = dvhs.session.DealGetIDVersionsAndSide(dvh)
                    assert dealId2 == dealId3
                    assert maj2 == maj3
                    assert prov3 >= prov2
                    prov2 = prov3
                    assert side2 == side3
#                    assert dealId2 not in participant.dealInfo or \
#                        maj2 not in participant.dealInfo[dealId2] or \
#                        side2 not in participant.dealInfo[dealId2][maj2] or \
#                        dvh in participant.dealInfo[dealId2][maj2][side2]["dvhs"]
                    side4 = dvhs.session.DealGetMySide(dealId2, maj2)
                    assert side3 == side4
                    dvh2 = dvhs.session.DealGetVersionHandle(dealId3, maj3, prov3, side3)
                    # If the trade has been Affirmed with changes, the Minor version will have changed, but not the PV
                    # and thus the DVH can be different
                    if dvh != dvh2:
                        assert advhs.count(dvh2) == 1
                    dealInfoXML = dvhs.session.DealGetXML(dvh, swig_pyapi.SW_DEAL_STATE_INFO_1_0, swig_pyapi.SWX_DealStateInfo)
                    dealInfoXML = Parse(dealInfoXML)
                    dealNode = GetNode(dealInfoXML, '/DealStateInfo/Deal[1]')
                    assert GetValue(dealNode, "tradeId") == unicode(dealId3)
                    assert GetValue(dealNode, "swTradeVersionId") == unicode(maj3)
                    #DVH to private version is not a 1:1 mapping
                    #assert GetValue(dealNode, "swPrivateDataVersionId") == unicode(prov3)
                    dealDVH = GetValue(dealNode, "DealVersionHandle")
                    assert dealDVH == unicode(dvhs.Latest()), ("dealDVH %s, latestDVH %s" % (dealDVH, dvhs.Latest()))

                if not getattr(self, 'checkQueryDeals', None):
                    self.checkQueryDeals = True
                    if os.getenv('SW_UNIT_TEST_HOST') is not None:
                        apiHosts = os.getenv('SW_UNIT_TEST_HOST').split(';')
                        self.checkQueryDeals = apiHosts[0].split(':')[1][:3] == '180'
                if self.checkQueryDeals:
                    self.CheckQueryDeals(dvhs, side2, prov2)

    def CheckQueryDeals(self, dvhs, side, prov):
        participant = dvhs.session.participant
        dealId = participant.dvh2DealId[dvhs.Latest()]
        maj = dvhs.highestMajorVer
        dealQueryXML = dvhs.session.queryDeals(SinkQuery(tradeId=dealId, AllVersions=1))

        # Another rabbit hole of buggyness to dissapear down - If you don't have
        # ViewNonPickedUpTrades permission, then lots of functions still let you "see" non-picked up trades
        # Some combinations of query don't give the results you would expect - try searching for just
        # 1 non picked up trade!
        #if len(EvalXPath(dealQueryXML, "//QueryRow")) == 0:
        #    # Try for non-picked up
        #    qXml = SinkQuery(sqPrivateData(swPrivateBookingState="Not Picked Up"), AllVersions=0,
        #                     tradeId=dealId, EndTradeId=dealId)
        #    dealQueryXML = Parse(dvhs.session.QueryDeals(qXml)
        rows = EvalXPath(dealQueryXML, "//QueryRow")
        if len(rows) != 0:
            # NOTE: There may be a major version after this which is not-picked up, which even though
            # you have ViewNonPickedUpTrades permission, you are not shown.
            FoundMyMajorVersion = False
            for row in rows:
                # Trade id should be the same in all rows
                assert GetValue(row, "tradeId") == unicode(dealId)
                if GetValue(row, "swTradeVersionId") == unicode(maj):
                    # This major version
                    if not dvhs.IAmOnMultipleSides:
                        assert GetValue(row, "side") == unicode(side)
                        assert GetValue(row, "swPrivateDataVersionId") == unicode(prov)
                    FoundMyMajorVersion = True
            # Withdrawn before pickup?, another ill defined meeting of corner cases
            if not FoundMyMajorVersion and dvhs.lastNewStateStr != "Withdrawn":
                # BUG start end end trade id's are ignored
                #    qXml = SinkQuery(sqPrivateData(swPrivateBookingState="Not Picked Up"),
                #                     tradeId=dealId, EndTradeId=dealId)
                # npu = dvhs.session.queryDeals(qXml)
                # assert GetValue(npu, "tradeId") == unicode(dealId)
                # assert GetValue(npu, "side") == unicode(side)
                # assert GetValue(npu, "swTradeVersionId") == unicode(maj)
                # assert GetValue(npu, "swPrivateDataVersionId") == unicode(prov)
                # BUG ELSE
                qXml = SinkQuery(sqPrivateData(swPrivateBookingState="Not Picked Up"),
                                 tradeId=dealId, EndTradeId=dealId + 1)
                npu = dvhs.session.queryDeals(qXml)

                resultRow = EvalXPath(npu, "//*[tradeId='%s']" % dealId)[0]
                assert GetValue(resultRow, "tradeId") == unicode(dealId)
                if not dvhs.IAmOnMultipleSides:
                    assert GetValue(resultRow, "side") == unicode(side)
                assert GetValue(resultRow, "swTradeVersionId") == unicode(maj)
                assert GetValue(resultRow, "swPrivateDataVersionId") == unicode(prov)

    def checkNoActiveDeals(self):
        for dvhs in self.dvhSets:
            if dvhs.session != None and dvhs.session.logged_in and dvhs.session.groupSubType != "Broker" and not dvhs.Empty():
                dealInfo = EvalXPath(dvhs.session.GetActiveDealInfo(), '//Deal')
                deals = [GetValue(deal, 'tradeId') for deal in dealInfo]
                assert dvhs.DealId() not in deals, "%s" % dvhs.DealId()

    def checkNotAllowedFunctions(self, isClearedAndPostTradeEventInProgress = False, latestContractState = "New", highestMajorVer = 1):
        for dvhs in self.dvhSets:
            if not dvhs.Empty():
                dvhs.checkNotAllowedFunctions(isClearedAndPostTradeEventInProgress = isClearedAndPostTradeEventInProgress,
                                              checkDUNotAllowed = self.checkDUNotAllowed,
                                              latestContractState = latestContractState,
                                              highestMajorVer = highestMajorVer)

    def performEnabledChecks(self, notused = None, isDraft = None,
                             isClearedAndPostTradeEventInProgress = False,
                             latestContractState = "New",
                             highestMajorVer = 1):
        assert notused == None
        self.CheckNoNotifications(waitForExtraNotifications)
        if noChecks:
            return
        if self.checkConsistent:
            self.checkDVHsConsistent()
        if self.checkOldNotAllowed:
            self.checkOldDVHsNotAllowed()
        if self.checkSWDML and not isDraft:
            self.checkSWDMLCorrect()
        if self.checkNotAllowedFns:
            self.checkNotAllowedFunctions(isClearedAndPostTradeEventInProgress = isClearedAndPostTradeEventInProgress,
                                          latestContractState = latestContractState,
                                          highestMajorVer = highestMajorVer)

