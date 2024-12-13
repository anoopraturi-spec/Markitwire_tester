from pyapi.util import *
from test_common import *
from pyapi.swxml import Parse, EvalXPath, PrivateData,  GetValue, GetValues, NodeDoesNotExist, GetNodes
from pyapi.mwxml.mwsharedxml import swDSMatchWorkflowFields
from pyapi.mwxml.mwSinkUpdate import *
from pyapi.mwxml.mwSinkQuery import *
from pyapi.mwxml.mwSCML import *
from pyapi.mwxml.mwPML import *
from pyapi.mwxml.mwcancellation import cancellation
from pyapi.mwxml.mwswTradeHeader import swClearingHouse
from pyapi.deal import CompleteDirectDeal, CompleteBrokeredDeal, CompleteNovationDeal, CompletePostTradeEvent, CompleteCancellation, CompletePublishingDeal
from lxml import objectify
from copy import deepcopy
from datetime import datetime, timedelta
import uuid
import time

FAIL_SAME = 'swClearIfEligible and swSendForConfirmation cannot be the same value'
FAIL_CLEAR_INVALID = 'swClearIfEligible must be true or false'
FAIL_PUB_INVALID = 'swSendForConfirmation must be true or false'
FAIL_CLEAR_INVALID_U = 'Invalid value for swClearIfEligible (must be true or false)'
FAIL_PUB_INVALID_U = 'Invalid value for swSendForConfirmation (must be true or false)'
FAIL_SAME_U = 'swClearIfEligible and swSendForConfirmation cannot both be true'
FAIL_NOT_ALLOWED = 'SendForConfirmation cannot be set to True for Broker Initiated trade'
FAIL_BOTH_TRUE = 'The submitted XML fields have invalid content <[SinkUpdate]> <[Invalid value for swSendForConfirmation (swClearIfEligible and swSendForConfirmation cannot both be true)]>'

SCENARIOS_FAIL = (
              {'pd': PrivateData(swClearIfEligible=False, swSendForConfirmation=False),
                'expected': FAIL_SAME},
              {'pd': PrivateData(swClearIfEligible=True, swSendForConfirmation=True),
                'expected': FAIL_SAME},
              {'pd': PrivateData(swClearIfEligible='bogus', swSendForConfirmation=True),
                'expected': FAIL_CLEAR_INVALID},
              {'pd': PrivateData(swClearIfEligible=True, swSendForConfirmation='bogus'),
                'expected': FAIL_PUB_INVALID},
              {'pd': PrivateData(swClearIfEligible='bogus', swSendForConfirmation='bogus'),
                'expected': FAIL_CLEAR_INVALID},
              )

BROKER_SCENARIOS_SUCCESS = (
              {'pd': PrivateData(swClearIfEligible=True), 'genId': True},
              {'pd': PrivateData(swClearIfEligible=True), 'genId': False},
              {'pd': PrivateData(swSendForConfirmation=False, swClearIfEligible=False), 'requires_update': True, 'genId': False},
              {'pd': PrivateData(swSendForConfirmation=False, swClearIfEligible=False), 'requires_update': True, 'genId': True},
              )
BROKER_SCENARIOS_FAIL = (
              {'pd': PrivateData(swClearIfEligible=False, swSendForConfirmation=True),
                'expected': FAIL_NOT_ALLOWED,
                'expectedUpdate': FAIL_NOT_ALLOWED,
                'exception': swig_pyapi.SWERR_ActionUnavailable},
              {'pd': PrivateData(swClearIfEligible=True, swSendForConfirmation=True),
                'expected': FAIL_SAME_U,
                'expectedUpdate': FAIL_BOTH_TRUE,
                'exception': swig_pyapi.SWERR_InvalidXML},
              {'pd': PrivateData(swClearIfEligible='bogus', swSendForConfirmation=True),
                'expected': FAIL_CLEAR_INVALID,
                'expectedUpdate': FAIL_CLEAR_INVALID_U,
                'exception': swig_pyapi.SWERR_InvalidXML},
              {'pd': PrivateData(swClearIfEligible=True, swSendForConfirmation='bogus'),
                'expected': FAIL_PUB_INVALID,
                'expectedUpdate': FAIL_PUB_INVALID_U,
                'exception': swig_pyapi.SWERR_InvalidXML},
              {'pd': PrivateData(swClearIfEligible='bogus', swSendForConfirmation='bogus'),
                'expected': FAIL_CLEAR_INVALID,
                'expectedUpdate': FAIL_CLEAR_INVALID_U,
                'exception': swig_pyapi.SWERR_InvalidXML},
              )

def mkpd(who, pd):
    pd = deepcopy(pd)
    pd.swDSMatchWorkflowFields = who.dsFields
    return pd

def getDirectScenario(pd, otherPd, genId, clientClearing=None, swMTMMessageId=None):
    def getPd(CIE, SFC, swMTMMessageId=None):
        pd = PrivateData()
        if CIE:
            pd.swClearIfEligible = CIE
        if SFC:
            pd.swSendForConfirmation = SFC
        if swMTMMessageId:
            pd.swMTMMessageId = swMTMMessageId
        return pd

    accept, CIE, SFC = pd
    otherCIE, otherSFC = otherPd

    scenario = {}
    scenario['accept'] = accept
    scenario['clientClearing'] = clientClearing
    scenario['pd'] = getPd(CIE, SFC)
    scenario['otherPd'] = getPd(otherCIE, otherSFC, swMTMMessageId)

    if accept:
        scenario['newStateStr'] = swig_pyapi.SWS_NEWSTATE_REGFORPUBLISHING
        scenario['bookingState'] = swig_pyapi.SWS_RELEASED_STATE
    else:
        scenario['newStateStr'] = swig_pyapi.SWS_NEWSTATE_REJFORPUBLISHING
        scenario['bookingState'] = swig_pyapi.SWS_WITHDRAWN_STATE

    scenario['genId'] = genId
    scenario['matchingTradeRef'] = str(uuid.uuid4())
    return scenario


class PublishingBase(PyAPITestCase):

    swMTMMessageId = None

    def setUpComplete(self):
        self.subscriber.SetCapability(swig_pyapi.SW_CAP_INCLUDE_REPORTING_INFO_SWML, 1)
        for who, comment, superId, desk, party, broker in ((self.sender, 'sender', '15', '73', '12', 'oscar'),
                                                           (self.receiver, 'receiver', '19', '33', '89', 'rodger')):
            who.dsFields = swDSMatchWorkflowFields(swDSMatchComment=comment, swDSMatchSuperId=superId,
                                                   swDSMatchDeskId=desk, swDSMatchDesignatedPartyId=party,
                                                   swDSMatchBrokerName=broker)

    ds_matchFields = ('swSendForPublishing', 'swEligibleForPublishing', 'swSubscriberEligible', 'swPartiesEligible', 'swMarkitwireEligible')

    def checkSwml(self, dvh, who, pId, matchTradeRef=None):

        swml = who.DealGetXML(dvh, swig_pyapi.SWML_4_9, swig_pyapi.SWX_SWML)
        swml = objectify.fromstring(swml)
        pdata = swml.swPrivateData

        if pId:
            self.assertEqual(pdata.swPrivateTradeId, pId)
        else:
            self.assertTrue(pdata.swPrivateTradeId)

        for tag in who.dsFields.getelements():
            self.assertEqual(str(getattr(pdata.swDSMatchWorkflowFields, tag)), getattr(who.dsFields, tag))

        pdetail = pdata.swPublishingDetail
        # if the deal is either released or withdrawn
        if matchTradeRef is not None:
            tradeStatus = swml.swHeader.swTradeStatus
            bookingStatus = pdata.swPrivateBookingState
            self.assertEqual(pdata.swPublishingStatus, {swig_pyapi.SWS_RELEASED_STATE: 'Success',
                                                        swig_pyapi.SWS_WITHDRAWN_STATE: '{}: Invalid'.format(matchTradeRef)}[bookingStatus])

            if tradeStatus == 'Publishing' and bookingStatus == swig_pyapi.SWS_RELEASED_STATE:
                self.assertEqual(str(pdetail.swPublishingTradeId), matchTradeRef)
                for f in self.ds_matchFields:
                    self.assertRaises(AttributeError, getattr, swml, f)
            else:
                with self.assertRaises(AttributeError):
                    pdetail.swPublishingTradeId
                for f in self.ds_matchFields:
                    self.assertNotIn(
                        str(getattr(pdetail, f)), ['true', 'false'])
                if hasattr(pdetail,'swSendForPublishingTimestamp'):
                    self.assertTrue(pdetail.swSendForPublishingTimestamp)
        else:
            self.assertTrue(pdetail.swEligibleForPublishing)
#            self.assertFalse(pdetail.swMarkitwireEligible)
            # this can be either true or false.
            # can be false if the counterparty has it set
            # maybe we should pass it down
            self.assertTrue(pdetail.swSendForPublishing in (True,False))
            self.assertTrue(pdetail.swSubscriberEligible)
            self.assertTrue(pdetail.swPartiesEligible)
            if hasattr(pdetail,'swSendForPublishingTimestamp'):
                self.assertTrue(pdetail.swSendForPublishingTimestamp)
            if who == self.receiver and self.swMTMMessageId:
                self.assertTrue(pdetail.swMTMMessageId == self.swMTMMessageId)

    def assertEqualOrNone(self, value, expected):
        # FIXME: this is actually assertEqualOrNotNone?
        if expected:
            self.assertEqual(value, expected)
        else:
            self.assertTrue(value is not None)

    def checkWorkflowFields(self, dvhs, prTIdA, prTIdB):
        # Get the publishing XML and check the workflow fields
        for dvh in dvhs:
            publishing_xml = Parse(self.subscriber.DealGetXML(dvh, "4.9", swig_pyapi.SWX_Publishing))

            for who, party, ptid in ((self.sender,   'A', prTIdA),
                                     (self.receiver, 'B', prTIdB)):
                path = '/mwp:PublishingXML/dtccp:DSMatchPrivateData/dtccp:DSMatchWorkFlowFields[@href="party%s"]' % party
                privateTradeId = GetValue(publishing_xml, path + "/dtccp:swPrivateTradeId")
                self.assertEqualOrNone(privateTradeId, ptid)
                for tag in who.dsFields.getelements():
                    result = GetValue(publishing_xml, path + "/dtccp:%s" % tag.replace('sw', ''))
                    self.assertEqualOrNone(result, getattr(who.dsFields, tag))

                    for k, v, missing_ok in [('dtccp:swPriceFormingEvent', 'false', False),
                                             ('dtccp:swPartyTradeInformation/dtccp:swNonStandardTerms', 'false', False),
                                             ('dtccp:swPartyTradeInformation/dtccp:swCollateralizationType', 'Uncollateralized', True),
                                             ('dtccp:swPartyTradeInformation/dtccp:swExecutionVenueType', 'OffFacility', False),
                                             ('dtccp:swPartyReportingRegimeInformation/dtccp:swEndUserException', 'false', False),
                                             ('dtccp:swPartyReportingRegimeInformation/dtccp:swReportingSpecification[dtccp:swReportingPurpose="RT"]/dtccp:swReportingInstruction', 'Do Not Report', False),
                                             ('dtccp:swPartyReportingRegimeInformation/dtccp:swReportingSpecification[dtccp:swReportingPurpose="PET"]/dtccp:swReportingInstruction', 'Do Not Report', False)]:
                        try:
                            result = GetValue(publishing_xml, path + "/dtccp:swPrivateTradeEventReportingDetails/{}".format(k))
                            self.assertEqual(result, v)
                        except NodeDoesNotExist:
                            if not missing_ok:
                                raise

    def waitFor(self, dealId, state, session=None):
        def checkDvhs(dvh1, dvh2):
            self.assertEqual(dvh1[:32], dvh2[:32])    # Must be same MEV
            self.assertNotEqual(dvh1[32:], dvh2[32:]) # But different sides

        n = {'dealId': dealId, 'newStateStr': state}
        o_dvh = self.sender.waitFor(n)['dvh']
        r_dvh = self.receiver.waitFor(n)['dvh']

        # Subscriber/ClearingHouse should get notified too
        if session:
            feed_1 = session.waitFor(n)['dvh']
            feed_2 = session.waitFor(n)['dvh']

            checkDvhs(feed_1, feed_2)
            return o_dvh, r_dvh, feed_1, feed_2
        return o_dvh, r_dvh


    def takeToPublishingPending(self, deal, case, o_pId):
        r_dvh = deal['receiver']
        #self.checkSwml(r_dvh, self.receiver, None)
        # At this point the deal is not eligible for publishing as it
        # hasn't been picked up, regardless
        publishingResult = Parse(self.receiver.DealCheckEligibility(r_dvh, swig_pyapi.SWE_Publishing))
        expected = "The deal must be picked up in order to check publishing eligibility"
        self.assertEqual(GetValue(publishingResult, 'Message'), expected)
        self.assertEqual(GetValue(publishingResult, 'Status'), 'Failure')

        # Test all pv fail scenarios
        for scenario in SCENARIOS_FAIL:
            pd = mkpd(self.receiver, scenario['pd'])
            with AssertAPIError(swig_pyapi.SWERR_InvalidXML, specifics=scenario['expected']):
                self.receiver.DealPickup(r_dvh, pd)

        pd = mkpd(self.receiver, case['otherPd'])
        r_pId = None
        if case['genId']:
            r_pId = pd.swPrivateTradeId = str(uuid.uuid4())

        r_dvh = self.receiver.DealPickup(r_dvh, pd)
        self.receiver.waitFor({'dealId': deal['dealId'], 'newStateStr': swig_pyapi.SWS_NEWSTATE_PICKEDUP})
        r_dvh = self.receiver.DealAffirm(r_dvh, '', PrivateData(), '')

        # sender waits for new dvh sent, pending, done
        for state in (swig_pyapi.SWS_NEWSTATE_SENT, swig_pyapi.SWS_PENDING_STATE, swig_pyapi.SWS_NEWSTATE_DONE):
            o_dvh = self.sender.waitFor({'dealId': deal['dealId'], 'newStateStr': state})['dvh']

        # Eligibility check
        for who, dvh in ((self.sender, o_dvh), (self.receiver, r_dvh)):
            with AssertAPIError(swig_pyapi.SWERR_ActionUnavailable):
                who.DealCheckEligibility(r_dvh, swig_pyapi.SWE_Publishing)

        # Release and test swml, DealGetVersionHandle
        for who, dvh, pId in ((self.sender, o_dvh, o_pId),
                              (self.receiver, r_dvh, r_pId)):
            self.checkSwml(dvh, who, pId)
            who.DealRelease(dvh, PrivateData())
            who.DealGetVersionHandle(deal['dealId'], -1, -1, -1)
            who.waitFor({'dealId': deal['dealId'], 'newStateStr': swig_pyapi.SWS_NEWSTATE_DONE})

        # Released notifications
        o_dvh, r_dvh = self.waitFor(deal['dealId'], swig_pyapi.SWS_NEWSTATE_RELEASED)

        # now the deal is either in publishing pending or clearing pending, if the latter, reject
        # D2D affirmation credit trades no longer go to clearing
        #if getattr(case['pd'], 'swClearIfEligible', False) and getattr(case['otherPd'], 'swClearIfEligible', False):
        #    self.takeToClearingWithdrawn(deal['dealId'])
        return r_pId


    def takeToClearingOrPublishingPending(self, deal, case, o_pId):
        r_dvh = deal['receiver']
        #self.checkSwml(r_dvh, self.receiver, None)
        # At this point the deal is not eligible for publishing as it
        # hasn't been picked up, regardless
        publishingResult = objectify.fromstring(self.receiver.DealCheckEligibility(r_dvh, swig_pyapi.SWE_Publishing))
        expected = "The deal must be picked up in order to check publishing eligibility"
        self.assertEqual(publishingResult.Result.Message, expected)
        self.assertEqual(publishingResult.Result.Status, 'Failure')

        pd = mkpd(self.receiver, case['otherPd'])
        r_pId = None
        if case['genId']:
            r_pId = pd.swPrivateTradeId = str(uuid.uuid4())

        r_dvh = self.receiver.DealPickup(r_dvh, pd)
        self.receiver.waitFor({'dealId': deal['dealId'], 'newStateStr': swig_pyapi.SWS_NEWSTATE_PICKEDUP})
        if case['clientClearing']:
            r_dvh = self.receiver.DealAffirm(r_dvh, '', PrivateData(swClearingBrokerId = 'ONBBKLEA1', swPrivateFundId = 'ONBEUHF1'), '')
        else:
            r_dvh = self.receiver.DealAffirm(r_dvh, '', PrivateData(), '')

        # sender waits for new dvh sent, pending, done
        for state in (swig_pyapi.SWS_NEWSTATE_SENT, swig_pyapi.SWS_PENDING_STATE, swig_pyapi.SWS_NEWSTATE_DONE):
            o_dvh = self.sender.waitFor({'dealId': deal['dealId'], 'newStateStr': state})['dvh']

        # Eligibility check
        for who, dvh in ((self.sender, o_dvh), (self.receiver, r_dvh)):
            with AssertAPIError(swig_pyapi.SWERR_ActionUnavailable):
                who.DealCheckEligibility(r_dvh, swig_pyapi.SWE_Publishing)

        # Release and test swml, DealGetVersionHandle
        for who, dvh, pId in ((self.sender, o_dvh, o_pId),
                              (self.receiver, r_dvh, r_pId)):
            self.checkSwml(dvh, who, pId)
            if who == self.sender:
                who.DealRelease(dvh, PrivateData())
                who.DealGetVersionHandle(deal['dealId'], -1, -1, -1)
                who.waitFor({'dealId': deal['dealId'], 'newStateStr': swig_pyapi.SWS_NEWSTATE_DONE})

        # Released notifications
        o_dvh, r_dvh = self.waitFor(deal['dealId'], swig_pyapi.SWS_NEWSTATE_RELEASED)

        # now the deal is either in publishing pending or clearing pending, if the latter, reject
        if case['clientClearing']:
            self.takeToClearingWithdrawn(deal['dealId'])
        return r_pId


    def takeToClearingWithdrawn(self, dealId):
        # deal went for clearing, wait for all notifications
        o_dvh, r_dvh, c_dvh_1, c_dvh_2 = self.waitFor(dealId, swig_pyapi.SWS_NEWSTATE_SENTFORCLEARING, self.clearer)

        # Reject use 7029 for not going publishing, 7030 for publishing
        csXml = SCML(Reject(RejectReason(ReasonCode='7030', ReasonText='Your account is locked')),
                     MatchingServiceTradeReference='{}-2'.format(dealId))
        self.clearer.DealUpdate(c_dvh_1, csXml)

        # sender and receiver get notified of the rejection
        self.waitFor(dealId, swig_pyapi.SWS_NEWSTATE_REJFORCLEARING)

    def takeToPMLUpdated(self, dealId, case, o_pId, r_pId, path):
        o_dvh, r_dvh, s_dvh_1, s_dvh_2 = self.waitFor(dealId, swig_pyapi.SWS_NEWSTATE_SENTFORPUBLISHING, self.subscriber)

        # test that back log works, the last deal in the list should be ours
        startTime = datetime.strptime(self.subscriber.GetStaticData('SERVERTIME', ' '), '%Y%m%d%H%M%S')
        startTime -= timedelta(hours=1)
        qXml = SinkQuery(sqPrivateData(swPrivateBookingState='Not Picked Up'), activityType='All',
                         ActivityStartDate=startTime, ContractState='Publishing')
        backlog = GetValues(self.subscriber.QueryDeals(qXml), '//SinkQueryRes/QueryRow/tradeId')
        self.assertTrue(str(dealId) in backlog)
        pml_invalid = []
        if case['accept']:
            pml = PML(Accept(Update(DSMatchReportingData(UPI="1", USI="2")), MatchingTradeReference=case['matchingTradeRef'], AcceptText='Success', ConfirmedTimestamp=str(time.strftime('%d %b %Y %H:%M:%S'))))
            # Test that UPI and USI must both present and not blank
            pml_invalid.append(PML(Accept(Update(DSMatchReportingData(UPI="1")), MatchingTradeReference=case['matchingTradeRef'], AcceptText='Success'),
                                   MarkitWireTradeReference=dealId))
            pml_invalid.append(PML(Accept(Update(DSMatchReportingData(USI="2")), MatchingTradeReference=case['matchingTradeRef'], AcceptText='Success'),
                                   MarkitWireTradeReference=dealId))
            for pi in pml_invalid:
                with AssertAPIError(swig_pyapi.SWERR_InvalidXML):
                    self.subscriber.DealUpdate(s_dvh_1, pi)
        else:
            pml = PML(Reject(RejectReason(ReasonCode=case['matchingTradeRef'], ReasonText='Invalid')))
        pml.MarkitWireTradeReference = dealId
        s_dvh_1 = self.subscriber.DealUpdate(s_dvh_1, pml)
        # the two parties should get the deal withdrawn
        o_dvh, r_dvh = self.waitFor(dealId, case['newStateStr'])
        #originator_swml = self.sender.DealGetSWML("4.9", o_dvh)
        #originator_swml = objectify.fromstring(originator_swml)
        #swml_time = originator_swml.swPrivateData.swPrivateTradeEventReportingDetails.swPartyTradeInformation.swTimestamps.swConfirmed
        #self.assertEqual(str(swml_time), conf_time)

        for dvh, who, pId in ((o_dvh, self.sender, o_pId), (r_dvh, self.receiver, r_pId)):
            major = who.DealGetIDVersionsAndSide(dvh)[1]
            bookingState = who.DealGetPrivateBookingState(dealId, major, swig_pyapi.SWS_MYSIDE)
            self.assertEqual(bookingState, case['bookingState'])
            self.checkSwml(dvh, who, pId, case['matchingTradeRef'])

        # Only deals in Publishing pending can be accepted/rejected
        for pml in [PML(Accept(MatchingTradeReference='123', AcceptText='Success')),
                    PML(Reject(RejectReason(ReasonCode='123', ReasonText='Success')))]:
            pml.MarkitWireTradeReference=dealId
            with AssertAPIError(swig_pyapi.SWERR_ActionUnavailable, specifics='Deal is not Publishing Pending'):
                self.subscriber.DealUpdate(s_dvh_1, pml)

        for who in [self.sender, self.receiver]:
            who.pd = PrivateData(who.dsFields)
        self.tryBilateralAmends(o_dvh, self.sender, self.receiver, path)
        self.tryBilateralAmends(r_dvh, self.receiver, self.sender, path)
        self.tryCancellation(o_dvh, self.sender, self.receiver)
        self.tryCancellation(r_dvh, self.receiver, self.sender)

        self.checkWorkflowFields([s_dvh_1, s_dvh_2], o_pId, r_pId)

    def tryBilateralAmends(self, dvh, tx, rx, path):
        ex = swig_pyapi.SWERR_ActionUnavailable if 'swdml' in path else swig_pyapi.SWERR_InvalidXML
        with AssertAPIError(ex):
            CompletePostTradeEvent(tx, rx, dvh, path)

    def tryCancellation(self, dvh, tx, rx):
        with AssertAPIError(swig_pyapi.SWERR_ActionUnavailable):
            CompleteCancellation(tx, rx, dvh, cancellation())

if __name__ == "__main__":
    PyAPITestProgram()
