""" Session object for NFT test team.
    Note that this interface must NOT be refactored, since doing so will break the NFT test suite! """

import time

from pyapi.util import APIError
from pyapi.session import APISession
from pyapi.swxml import MockSession, PrivateData, EvalXPath, GetValue, Parse
from pyapi.deal import CompleteDirectDeal, CompleteBrokeredDeal, CompletePrimeBrokeredDeal, CompleteNovationDeal, CompleteAmendment
from pyapi.mwxml.mwSinkQuery import *
from pyapi.mwxml.mwSinkUpdate import *
from swig_pyapi import *

class NFTSessionBase(APISession):

    # release state changes
    statechanges = { SWS_XMLTAG_BKSTATE_RELEASED: SWS_XMLTAG_BKSTATE_RECEIVED,
                     SWS_XMLTAG_BKSTATE_RECEIVED: SWS_XMLTAG_BKSTATE_VALIDATED,
                     SWS_XMLTAG_BKSTATE_ERROR:    SWS_XMLTAG_BKSTATE_RELEASED }

    def __init__(self, ini=None):
        # Set self.getswml to True to get swml before every deal action
        self.getswml = False
        if ini is not None:
            APISession.__init__(self, iniFile=ini)
        else:
            APISession.__init__(self)

    def loginfo(self, msg):
        pass

    def logerror(self, msg):
        pass

    def logwarning(self, msg):
        pass

    def getMemoryInfo(self):
        return ''

    def _recip(self, recip, suffix = ''):
        """ Get a mock recipient """
        if 'addressee'+suffix in recip:
            mock = MockSession(recip['participant'+suffix], recip['LE'+suffix], recip['addressee'+suffix])
        else:
            mock = MockSession(recip['participant'+suffix], recip['LE'+suffix], None, recip['group'+suffix])
        mock.singleSided = True # Don't wait for notifications for this user
        return mock

    def _latest(self, dealId):
        """ Get the latest DVH for a deal Id """
        return self.DealGetVersionHandle(dealId, SWS_LATESTVERSION, SWS_LATESTVERSION, SWS_MYSIDE)

    def MWReadConfigValue(self, param):
        """ Use telemetry to get a config value from the server"""
        cmdXml = '<TelemetryCommand><Command>ReadConfigValue</Command><Data>%s</Data></TelemetryCommand>' % param
        return GetValue(self.SendTelemetry(cmdXml), 'TelemetryResults')

    def MWActionActive(self, dvh, state):
        """ Process an active deal along the happy path to released """
        DealAffirm = lambda dvh, pd: self.DealAffirm(dvh, '', pd, '"NFT Affirmed')

        lookup = {SWDS_PendingDirectDealWithMe: (self.DealPickup, 'PickupDirect'),
                  SWDS_PendingBrokeredDeal:     (self.DealPickup, 'PickupBrokered'),
                  SWDS_BrokeredPickedUp:        (self.DealAccept, 'AcceptBrokered'),
                  SWDS_AwaitingMyAction:        (DealAffirm,      'Affirm'),
                  SWDS_AffirmedDeal:            (self.DealRelease,'Release')}
        if state in lookup:
            if self.getswml:
                try:
                    self.DealGetSWML(SWML_RECOMMENDED, dvh)
                except APIError, ex:
                    pass
            try:
                action = lookup[state][1]
                dvh = lookup[state][0](dvh, PrivateData())
            except APIError, ex:
                if ex.return_code == SWERR_ActionUnavailable: # see pyapi/deal.DealProcess1, needed for novations
                    pass
                elif ex.return_code != SWERR_HandleNotLatest:
                    raise
            dealId = self.DealGetIDVersionsAndSide(dvh)[0]
            self.loginfo('action, id=%s, action=%s, dvh=%s' % (dealId, action, dvh))
        return dvh

    def MWProcessActive(self, action=True):
        """ Get our active deals, and optionally action them """

        self.loginfo('GetActiveDealInfo')
        deals = EvalXPath(self.GetActiveDealInfo(), '//Deal')
        for deal in deals:
            dealId, dvh, state = [EvalXPath(deal, k)[0].text for k in ('tradeId', 'DealVersionHandle', 'DealState')]
            self.loginfo("Got Active, tid=%s, state=%s" % (dealId, state))
            if action:
                try:
                    self.MWActionActive(dvh, int(state))
                except Exception, e:
                    self.logerror("MWActionActive-MWProcessActive Error|%s|%s|" % (dealId, e))
        self.loginfo("ProcessActive, count=%d, memused=%s" % (len(deals), self.getMemoryInfo()))

    def MWCheckActive(self):
        """ Process any notifications for this session """
        for n in self.popNotifications(1000, 1000):
            self.loginfo("notification, %s" % n)
            try:
                dvh = self._latest(n['dealId'])
                self.MWActionActive(dvh, self.DealGetDealState(dvh))
            except Exception, e:
                self.logerror("MWActionActive-MWCheckActive Error|%s|%s|" % (n['dealId'], e))

    def MWSendPB(self, path, endUser, primeBroker):
        """ Send a prime brokered deal """
        self.pd = PrivateData(swAdditionalField={'sequence':1, 'text':'NFTTest'})
        self.loginfo("submitting pb, %s" % path)
        try:
            deal = CompletePrimeBrokeredDeal(self, self._recip(endUser), self._recip(primeBroker),
                                             '{{'+path+'}}', submitOnly=True)['parent']
        except Exception, e:
            self.logerror("SubmitPrimeBrokerError|%s|%s|" % (path, e))
            raise
        self.loginfo("submitted pb, id=%s, memused=%s" % (deal['dealId'], self.getMemoryInfo()))
        return deal

    def MWSendDirect(self, path, recipient, num_allocations=0):
        """ Send a direct deal """
        self.pd = PrivateData(swAdditionalField={'sequence':1, 'text':'NFTTest'})
        self.loginfo("submitting direct, %s" % path)
        kwargs = {} if num_allocations == 0 else { 'allocations': [{}] * num_allocations }
        kwargs['submitOnly'] = True
        try:
            deal = CompleteDirectDeal(self, self._recip(recipient), '{{'+path+'}}', **kwargs)
        except Exception, e:
            self.logerror("SubmitDirectError|%s|%s|" % (path, e))
            raise
        self.loginfo("submitted direct, id=%s, memused=%s" % (deal['dealId'], self.getMemoryInfo()))
        return deal

    def MWSendBrokered(self, path, recipients):
        """ Send a brokered deal"""
        self.loginfo("submitting brokered, %s" % path)
        try:
            deal = CompleteBrokeredDeal(self, self._recip(recipients, '1'), self._recip(recipients, '2'), '{{'+path+'}}', submitOnly=True)
        except Exception, e:
            self.logerror("SubmitBrokeredError|%s|%s|" % (path, e))
            raise
        self.loginfo("submitted brokered, id=%s, memused=%s" % (deal['dealId'], self.getMemoryInfo()))
        return deal

    def GetOtherPartyLE(self, dvh):
        partyElems = EvalXPath(Parse(self.DealGetSWDML(SWML_RECOMMENDED, dvh)), '//fpml:party')
        partyA_LE, partyB_LE = [EvalXPath(partyElems[n], 'fpml:partyId')[0].text for n in (0, 1)]
        my_LE = self.getALegalEntity()
        return partyB_LE if my_LE == partyA_LE else partyA_LE

    def MWBiamend(self, dvh, otherParty):
        """ Biamend a deal """
        if callable(otherParty):
            otherParty = otherParty(self.GetOtherPartyLE(dvh))
        deal = CompleteAmendment(self, self._recip(otherParty), dvh, '', submitOnly=True)
        self.loginfo("Biamend, newdvh=%s" % deal['sender'])
        return deal

    def MWNovate(self, dvh, incoming, remaining):
        """ Novate the given dvh to incoming, partyB will remain, partyA is current user"""
        if callable(remaining):
            remaining = otherParty(self.GetOtherPartyLE(dvh))
        deal = CompleteNovationDeal(self, self._recip(incoming), self._recip(remaining), (dvh,''), submitOnly=True)['confirmation']
        self.loginfo("Novate, newdvh=%s" % deal['outgoing'])
        return deal

    def MWActionReleased(self, dvh, state):
        """ Update a deals private data, and change its state """
        dealId = self.DealGetIDVersionsAndSide(dvh)[0]
        if hasattr(self, 'deal_ids') and dealId not in self.deal_ids:
            return # limit to any deal ids if given
        self.loginfo("DealUpdatePrivateData, id=%s, newstate=%s" % (dealId, state))
        self.DealUpdatePrivateData(dvh, SinkUpdate(swPrivateData(swPrivateTradeId=time.strftime("%Y%m%d-%H%M%S"), swPrivateBookingState=state)))

    def MWProcessReleased(self, startDate):
        """ Process existing deals in released state """
        if type(startDate) is not str:
            startDate = startDate.strftime('%Y%m%d%H%M%S')
        for state, newstate in self.statechanges.iteritems():
            self.loginfo("QueryDeals - %s" % state)
            queryXml = SinkQuery(sqPrivateData(swPrivateBookingState=state), ActivityStartDate=startDate, ExtendedInfo=1)
            for dvh in [r.text for r in EvalXPath(self.QueryDeals(queryXml), "//swTemplatedField[@id='DVH']")]:
                self.MWActionReleased(dvh, newstate)

    def MWCheckReleased(self):
        """ Process any notifications for released"""
        for n in self.popNotifications(1000, 1000):
            self.loginfo("notification, %s" % n)
            # DealGetPrivateBookingState broken for pre 8.1 client(MWDEV-21978), so use QueryDeals instead
            #dvh = self.DealGetVersionHandle(dealId,SWS_LATESTVERSION, SWS_LATESTVERSION, SWS_MYSIDE)
            #state = self.DealGetPrivateBookingState(dealId,SWS_LATESTVERSION, SWS_MYSIDE)
            for row in EvalXPath(self.QueryDeals(SinkQuery(tradeId=n['dealId'], ExtendedInfo=1)), '//QueryRow'):
                dvh, state = [EvalXPath(row, k)[0].text for k in ("//swTemplatedField[@id='DVH']", 'swPrivateBookingState')]
                if state in self.statechanges:
                    self.MWActionReleased(dvh, self.statechanges[state])

    def MWQueryDeals(self, count, queryXml):
        """ Return specified number of dvhs for given query XML """
        return dict([(int(r.text), self._latest(int(r.text))) for r in EvalXPath(self.QueryDeals(queryXml), '//tradeId')[0:count]])

    def MWDealExtract(self, queryXml, count, stop_flag):
        """ Imitate DealExtractor """
        self.loginfo("QueryDeals")
        processed = 0
        for dealId, dvh in self.MWQueryDeals(count, queryXml).iteritems():
            if stop_flag.value == 1:
                break
            processed += 1
            try:
                self.DealGetSWML(SWML_RECOMMENDED, dvh)
            except Exception, e:
                self.logerror("DealGetSWML|%d|%s|" % (dealId, e))
        self.loginfo("QueryDeals, count=%d, memused=%s" % (processed, self.getMemoryInfo()))

