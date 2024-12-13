#! /usr/bin/env python
"""Code for actions on deals
"""

from pyapi.util import *
from pyapi.session import ERRCODE_2_STR, DealState
from swig_pyapi import *
from pyapi.mwxml.mwPML import *
from pyapi.mwxml.mwswbMultiPartDealId import swbMultiPartDealId
from pyapi.swxml import Print
from pyapi import swxml
import os
import string
import sys
import time
import itertools
from collections import deque

_dumpXmlsCounter = 0
def _dumpXmls(xmlType):
    def decorator(fn):
        def run(*args, **kwargs):
            ret = fn(*args, **kwargs)
            global _dumpXmlsCounter
            if fn.__name__ == 'getPD':
                session, dvh, func = args
                filename = '%02d_%s_%s_%s.xml' % (_dumpXmlsCounter, xmlType, session.userId, func.__name__)
            else:
                filename = '%02d_%s.xml' % (_dumpXmlsCounter, xmlType)
            _dumpXmlsCounter += 1
            dumpDir = os.getenv('SW_PYAPI_DUMP_XMLS')
            if dumpDir == 'stdout':
                print filename
                print Print(ret)
            elif dumpDir:
                if not os.path.exists(dumpDir):
                    os.makedirs(dumpDir)
                swxml.SaveXml(ret, os.path.join(dumpDir, filename))
            return ret
        return run
    return decorator

@_dumpXmls('pd')
def getPD(session, dvh, func):
    """ Get the private data for a session """
    assert not session.singleSided
    if not hasattr(session, 'pd'):
        # Default to just the sessions book
        return swxml.PrivateData(session)
    if callable(session.pd):
        # Allow the caller to determine what to return based on the deal/function being called
        return session.pd(session, dvh, func)
    # Return what was set by the caller
    return session.pd

def getReaddressFn(sender, receiver):
    def readdress(swdml):
        return swxml.ReaddressDirectDeal(swdml, sender, receiver)
    return readdress

def listArg(arg):
    """Make interface for Complete*Deal functions simpler (without this they accept either single argument or list)"""
    if not isinstance(arg, (list, )):
        return [arg]
    return arg

@_dumpXmls('deal')
def _convertDeal(deal, readdressFn=None, alwaysReaddress=False, **kwargs):
    shouldReaddress = alwaysReaddress
    if isinstance(deal, basestring) and deal.startswith('{{') and deal.endswith('}}'):
        # {{File name}} provided: Load the deal
        shouldReaddress = True
        path = deal[2:-2]
        if os.path.isabs(path):
            deal = open(path).read()
        else:
            deal = PyAPITestCase.readSrcFile(deal[2:-2])
    if shouldReaddress and readdressFn:
        deal = readdressFn(deal)
    override = kwargs.get('override', False)
    if override:
        if callable(override):
            # The user wants to do some custom munging
            deal = override(deal)
        else:
            # Override is a dict of path:value to override in the deal
            deal = swxml.CreateTradeXml(deal, override)
    if kwargs.get('allocations'):
        # allocations is a dict of allocations to add to the deal.
        deal = swxml.MakeAllocationTradeXml(deal, kwargs.get('allocations'))
    overrideAllocs = kwargs.get('overrideAllocs', False)
    if overrideAllocs:
        if callable(overrideAllocs):
            # The user wants to do some custom munging to allocations
            deal = overrideAllocs(deal)
        else:
            # overrideAllocs is a dict of path:value to override in the deal
            deal = swxml.CreateTradeXml(deal, overrideAllocs)
    return deal

def CompleteDirectDeal(sender, receiver, swdml, **kwargs):
    """Take one or more direct deals between sender/receiver to completion.
       If affirmWithSwdml is True, it gets and affirms with the deal SWDML.
       Returns a dict of pretty id to 'sender' & 'receiver' DVHs"""

    if kwargs.get('submitFn'):
        fn = kwargs['submitFn']
    elif kwargs.get('isDraft'):
        fn = sender.SubmitDraftNewDeal
    elif sender.type == 'AI':
        fn = sender.SubmitNewMatchDeal
    else:
        fn = sender.SubmitNewDirectDeal

    swdml = _convertDeal(swdml, getReaddressFn(sender, receiver), **kwargs)
    if kwargs.get('shortForm', False):
        swdml = sender.GetLongFromShortSWDML(swdml, receiver)
    dvh = fn(swdml, getPD(sender, None, fn), receiver, 'By pyapi')

    if kwargs.get('afterSubmit'):
        dvh = kwargs['afterSubmit'](who=sender, dvh=dvh, swdml=swdml, **kwargs)

    if kwargs.get('submitOnly', False) or kwargs.get('isDraft', False) or sender.type == 'AI' or receiver.type == 'AI':
        dealId = sender.DealGetIDVersionsAndSide(dvh)[0]
        if kwargs.get('isDraft', False) or receiver.singleSided or sender.type == 'AI' or receiver.type == 'AI':
            rec_dvh = None
        else:
            rec_dvh = receiver.waitFor({'dealId':dealId, 'newStateStr':'Pending'})['dvh']
        return { 'dealId': dealId, 'majorVer': 1, 'sender': dvh, 'receiver': rec_dvh }
    return CompleteSubmittedDeal(sender, receiver, dvh, **kwargs)

def CompleteOTCSDeal(sender, receiver, remaining, path, **kwargs):
    def readdress(swdml):
        return swxml.ReaddressDirectDeal(swdml, sender, receiver, remaining)
    override = kwargs.pop('override', None)
    swdml = _convertDeal(path, readdress, override=override, **kwargs)
    return CompleteDirectDeal(sender, receiver, swdml, **kwargs)

def CompletePositionChange(sender, receiver, dvh, posXml, waitForRecipient=True, **kwargs):
    posXml = _convertDeal(posXml, getReaddressFn(sender, receiver), **kwargs)
    fn = sender.SubmitPositionChange
    dvh = fn(dvh, posXml, getPD(sender, None, fn), receiver, 'By pyapi')
    if kwargs.get('submitOnly', False) or sender.type == 'AI' or receiver.type == 'AI':
        dealId = sender.DealGetIDVersionsAndSide(dvh)[0]
        if receiver.singleSided or sender.type == 'AI' or receiver.type == 'AI':
            rec_dvh = None
        else:
            if waitForRecipient == True:
                rec_dvh = receiver.waitFor({'dealId':dealId, 'newState':SWDS_PendingDirectDealWithMe})['dvh']
            else:
                rec_dvh = None
        return { 'dealId': dealId, 'majorVer': 1, 'sender': dvh, 'receiver': rec_dvh }
    return CompleteSubmittedDeal(sender, receiver, dvh, **kwargs)


def CompleteAmendment(sender, receiver, dvh, swdml, **kwargs):
    ver = kwargs.get('swdmlVersion', swig_pyapi.SWML_RECOMMENDED)
    if swdml == '':
        swdml = sender.DealGetSWDML(ver, dvh)

    if kwargs.get('submitFn'):
        fn = kwargs['submitFn']
    elif kwargs.get('isDraft'):
        fn = sender.SubmitDraftAmendment
    elif sender.type == 'AI':
        fn = sender.SubmitMatchAmendment
    else:
        fn = sender.SubmitAmendment

    swdml = _convertDeal(swdml, getReaddressFn(sender, receiver), **kwargs)
    if kwargs.get('continueDraft'):
        dvh = sender.DealAffirm(dvh, swdml, getPD(sender, dvh, sender.DealAffirm), 'By pyapi')
    else:
        dvh = fn(dvh, swdml, getPD(sender, dvh, fn), receiver, 'By pyapi')

    if kwargs.get('submitOnly', False) or kwargs.get('isDraft', False) or sender.type == 'AI' or receiver.type == 'AI':
        dealId = sender.DealGetIDVersionsAndSide(dvh)[0]
        if kwargs.get('isDraft', False) or receiver.singleSided or sender.type == 'AI' or receiver.type == 'AI':
            rec_dvh = None
        else:
            rec_dvh = receiver.waitFor({'dealId':dealId, 'newState':SWDS_PendingDirectDealWithMe})['dvh']
        return { 'dealId': dealId, 'majorVer': 1, 'sender': dvh, 'receiver': rec_dvh }
    return CompleteSubmittedDeal(sender, receiver, dvh, **kwargs)

def CompleteCancellation(sender, receiver, dvh, cancellationFeeXml, **kwargs):
    fn = sender.SubmitCancellation
    dvh = fn(dvh, cancellationFeeXml, getPD(sender, dvh, fn), receiver, 'By pyapi')
    return CompleteSubmittedDeal(sender, receiver, dvh, **kwargs)

def CompleteExit(sender, receiver, dvh, exitReason, **kwargs):
    fn = sender.SubmitExit
    dvh = fn(dvh, exitReason, getPD(sender, dvh, fn), receiver, 'By pyapi')
    return CompleteSubmittedDeal(sender, receiver, dvh, **kwargs)

def CompletePostTradeEvent(sender, receiver, dvh, eventXML, **kwargs):
    """Complete a post trade event between sender and receiver.
    @param sender:          APITestSession of originator of the swaption.
    @param receiver:        APITestSession of receiver of the swaption.
    @param dvh:            The dvh of the released deal to act on.
    @param eventXML:       Event XML, e.g. cancellation or exercise XML.
    """
    eventXML = _convertDeal(eventXML, getReaddressFn(sender, receiver), **kwargs)
    fn = sender.SubmitUnderlying if 'underlying' in kwargs else sender.SubmitPostTradeEvent
    dvh = fn(dvh, eventXML, getPD(sender, dvh, fn), receiver, 'By pyapi')
    if kwargs.get('submitOnly', False) or kwargs.get('isDraft', False):
        dealId = sender.DealGetIDVersionsAndSide(dvh)[0]
        if kwargs.get('isDraft', False) or receiver.singleSided or sender.type == 'AI' or receiver.type == 'AI':
            rec_dvh = None
        else:
            rec_dvh = receiver.waitFor({'dealId':dealId, 'newState':SWDS_PendingDirectDealWithMe})['dvh']
        return { 'dealId': dealId, 'majorVer': 1, 'sender': dvh, 'receiver': rec_dvh }
    return CompleteSubmittedDeal(sender, receiver, dvh, **kwargs)

def CompleteUnderlyingDeal(sender, receiver, dvh, swdml, **kwargs):
    kwargs['underlying'] = True
    return CompletePostTradeEvent(sender, receiver, dvh, swdml, **kwargs)

def CompleteSwaptionExercise(sender, receiver, dvh, exerciseXml, **kwargs):
    return CompletePostTradeEvent(sender, receiver, dvh, exerciseXml, **kwargs)

def CompleteSwaptionPhysicalExercise(sender, receiver, dvh, **kwargs):
    from pyapi.mwxml.mwExercise import GetPhysicalExerciseXml
    return CompleteSwaptionExercise(sender, receiver, dvh, GetPhysicalExerciseXml(sender), **kwargs)

def CompleteSwaptionCashExercise(sender, receiver, dvh, **kwargs):
    from pyapi.mwxml.mwExercise import GetCashExerciseXml
    return CompleteSwaptionExercise(sender, receiver, dvh, GetCashExerciseXml(), **kwargs)

class DealsNotMatched(Exception):
    def __init__(self, *deals):
        self.deals = deals
    def __str__(self):
        return ', '.join([str(deal['dealId']) for deal in self.deals])
    def __getitem__(self, index):
        return self.deals[index]

class ProxyNotGenerated(DealsNotMatched):
    pass

def CompleteSubmittedMatchDeal(sender, receiver, dealA, dealB, **kwargs):
    if all(who.type != 'AI' or swig_pyapi.SW_CAP_MATCHINFO_NOTIFICATIONS in who.GetCapabilities()
           for who in [sender, receiver]):
        return CompleteSubmittedMatchDealMatchInfo(sender, receiver, dealA, dealB, **kwargs)
    else:
        return CompleteSubmittedMatchDealNormal(sender, receiver, dealA, dealB, **kwargs)

def CompleteSubmittedMatchDealMatchInfo(sender, receiver, dealA, dealB, **kwargs):
    parties = [who for who in [sender, receiver] if who.type == 'AI']
    deals = {deal['dealId']: deal for deal in [dealA, dealB]}

    def getRole(who, deal):
        return 'sender' if deal['sentBy'] == who else 'receiver'

    while True:
        for who in parties:
            ntf = who.waitFor({'dealId': set(deals.keys()), 'newState': swig_pyapi.SWDS_MatchInfo})
            for dealId, deal in deals.items():
                role = getRole(who, deal)
                if 'matchUpdates' not in deal:
                    deal['matchUpdates'] = {'sender': [], 'receiver': []}
                deal['matchUpdates'][role] += ntf['matchUpdates'][dealId]

        if all(deal['matchUpdates'][getRole(who, deal)]
               for deal in deals.values()
               for who in parties):
            # Received updates for both sides for both deals
            break

    def getRole(who, deal):
        return 'sender' if deal['sentBy'] == who else 'receiver'

    def getUpdates(deal):
        return list(itertools.chain.from_iterable(deal['matchUpdates'].values()))

    if 'Done' in getUpdates(dealA):
        released, withdrawn = dealA, dealB
    elif 'Done' in getUpdates(dealB):
        released, withdrawn = dealB, dealA
    else:
        raise DealsNotMatched(dealA, dealB)

    deal = {'dealId': released['dealId'], 'majorVer': 1, 'sentBy': released['sentBy']}

    for who, role in [(sender, 'sender'), (receiver, 'receiver')]:
        if who.type == 'PI':
            # Private matching - PI's deal is the surviving trade
            ntf = who.waitFor({'dealId': released['dealId'],
                             'newState': swig_pyapi.SWDS_DealUpdated, 'newStateStr': 'Done'})
            who.DealRelease(ntf['dvh'], getPD(who, ntf['dvh'], who.DealRelease))
        else: # who.type == 'AI'
            assert 'Done' in released['matchUpdates'][getRole(who, released)]
            assert 'MatchWithdrawn' not in released['matchUpdates'][getRole(who, released)]
            assert 'Done' not in withdrawn['matchUpdates'][getRole(who, withdrawn)]
            assert 'MatchWithdrawn' in withdrawn['matchUpdates'][getRole(who, withdrawn)]
        ntf = who.waitFor({'dealId': deal['dealId'],
                           'newState': swig_pyapi.SWDS_DealUpdated,
                           'newStateStr': 'Released'})
        deal[role] = ntf['dvh']
    return deal

def CompleteSubmittedMatchDealNormal(sender, receiver, dealA, dealB, **kwargs):
    """ Return the surviving match deal from the two candidates submitted using CompleteDirectDeal,
        update the non surviving candidates DVH to the latest (withdrawn) version """
    deal = {}
    isOutsideNovation = kwargs.get('isOutsideNovation', False)
    for who, role, candidate in ((sender, 'sender', dealA), (receiver, 'receiver', dealB)):
        if who.type == 'PI':
            # Private matching - PI's deal is the surviving trade
            n = who.waitFor({'dealId': candidate['dealId'],
                             'newState': swig_pyapi.SWDS_DealUpdated, 'newStateStr': 'Done'})
            who.DealRelease(n['dvh'], getPD(who, n['dvh'], who.DealRelease))
        n = who.waitFor({'dealId': set((dealA['dealId'], dealB['dealId'])),
                         'newState': swig_pyapi.SWDS_DealUpdated, 'newStateStr': 'Released'})

        deal['dealId'] = n['dealId']
        deal['majorVer'] = n['majorVer']
        deal[role] = n['dvh']
        if deal['dealId'] != candidate['dealId']:
            n = who.waitFor({'dealId': candidate['dealId'], 'newStateStr': 'WithdrawnByMatch'})
            candidate['majorVer'] = n['majorVer']
        candidate['sender'] = n['dvh']
    deal['sentBy'] = sender if deal['dealId'] == dealA['dealId'] else receiver
    return deal

def _getMungeNotional():
    notional_xpaths = ['//fpml:notionalStepSchedule/fpml:initialValue',
                       '//fpml:protectionTerms/fpml:calculationAmount/fpml:amount']
    notional = str(int(time.strftime('%Y%j%H%M%S')) - 2010000000000) + '.' + str(int(time.time() * 100) % 100)
    def override(swdml):
        return swxml.SetValues(swdml, '|'.join(notional_xpaths), notional)
    return override

def _getMungeEquitiesSwap():
    numberOfUnits = random.randint(1, 9999999)
    unitPrice = random.randint(1, 99999)
    notional = numberOfUnits * unitPrice
    return {'//fpml:underlyer/fpml:singleUnderlyer/fpml:openUnits':            numberOfUnits,
            '//fpml:rateOfReturn/fpml:initialPrice/fpml:netPrice/fpml:amount': unitPrice,
            '//fpml:returnLeg/fpml:notional/fpml:notionalAmount/fpml:amount':  notional }

def _dictToFn(override):
    if not callable(override):
        return lambda swdml: swxml.CreateTradeXml(swdml, override)
    return override

def CompleteMatchDeal(sender, receiver, path, override={}, overrideA={}, overrideB={}, munge=True,
                      submitOnly=False, submitOneSideOnly=False, isBackloaded=False, **kwargs):
    inf = swxml.SampleTradeInfo(xml=None, path=path)
    if not munge:
        munge = {}
    elif inf.productType in ['Equity Index Swap', 'Equity Share Swap']:
        munge = _getMungeEquitiesSwap()
    else:
        munge = _getMungeNotional()

    overrideA = _dictToFn(overrideA)
    overrideB = _dictToFn(overrideB)
    override = _dictToFn(override)
    munge = _dictToFn(munge)

    # munge will have the unique notionals in its closure scope
    overrideAFn = lambda swdml: overrideA(override(munge(swdml)))
    overrideBFn = lambda swdml: swxml.ReverseDeal(overrideB(override(munge(swdml))))

    def _submitMatchDeal(sender, receiver, path, override):
        swdml = _convertDeal(path, getReaddressFn(sender, receiver), override=override, **kwargs)

        if isBackloaded:
            fn = sender.SubmitBackloadDeal
        elif sender.type == 'AI':
            fn = sender.SubmitNewMatchDeal
        else:
            fn = sender.SubmitNewDirectDeal

        dvh = fn(swdml, getPD(sender, None, fn), receiver, 'By pyapi')

        if kwargs.get('afterSubmit'):
            dvh = kwargs['afterSubmit'](who=sender, dvh=dvh, swdml=swdml, **kwargs)

        dealId = sender.DealGetIDVersionsAndSide(dvh)[0]
        return {'dealId': dealId, 'majorVer': 1, 'sender': dvh, 'receiver': None, 'sentBy': sender}

    dealA = _submitMatchDeal(sender, receiver, path, overrideAFn)
    if submitOneSideOnly:
        return dealA

    dealB = _submitMatchDeal(receiver, sender, path, overrideBFn)
    if submitOnly:
        return (dealA, dealB)

    return CompleteSubmittedMatchDeal(sender, receiver, dealA, dealB, **kwargs)

def CompleteMatchAmendmentDeal(sender, receiver, senderDvh, receiverDvh, deal, override={}, overrideA={}, overrideB={}, munge=True,
                               submitOnly=False, submitOneSideOnly=False, **kwargs):
    inf = swxml.SampleTradeInfo(xml=deal, path=None)
    if not munge:
        munge = {}
    elif inf.productType in ['Equity Index Swap', 'Equity Share Swap']:
        munge = _getMungeEquitiesSwap()
    else:
        munge = _getMungeNotional()

    overrideA = _dictToFn(overrideA)
    overrideB = _dictToFn(overrideB)
    override = _dictToFn(override)
    munge = _dictToFn(munge)

    # munge will have the unique notionals in its closure scope
    overrideAFn = lambda swdml: overrideA(override(munge(swdml)))
    REVERSE_TAGS = [('swOriginatorPartyReference', None),]
    overrideBFn = lambda swdml: swxml.ReverseDeal(overrideB(override(munge(swdml))), tags=REVERSE_TAGS)

    def _submitMatchDeal(sender, receiver, dvh, path, override):
        swdml = _convertDeal(path, getReaddressFn(sender, receiver), override=override, **kwargs)

        fn = sender.SubmitMatchAmendment
        dvh = fn(dvh, swdml, getPD(sender, None, fn), receiver, 'By pyapi')

        if kwargs.get('afterSubmit'):
            dvh = kwargs['afterSubmit'](who=sender, dvh=dvh, swdml=swdml, **kwargs)

        dealId = sender.DealGetIDVersionsAndSide(dvh)[0]
        return {'dealId': dealId, 'majorVer': 1, 'sender': dvh, 'receiver': None, 'sentBy': sender}

    dealA = _submitMatchDeal(sender, receiver, senderDvh, deal, overrideAFn)
    if submitOneSideOnly:
        return dealA

    dealB = _submitMatchDeal(receiver, sender, receiverDvh, deal, overrideBFn)
    if submitOnly:
        return (dealA, dealB)

    return CompleteSubmittedMatchDeal(sender, receiver, dealA, dealB, **kwargs)

def CompleteSubmittedMatchProxyPostTradeEvent(affirmer, matcher, proxyDeal, matcherDeal, baseDeal, **kwargs):
    proxyDeal = CompleteSubmittedMatchProxyDeal(affirmer, matcher, proxyDeal, matcherDeal, **kwargs)
    for who, role in [(affirmer, 'sender'), (matcher, 'receiver')]:
        baseDeal[role] = who.waitFor({'dealId': baseDeal['dealId'],
                                      'contractState': 'Amended',
                                      'newState': swig_pyapi.SWDS_DealUpdated,
                                      'newStateStr': 'Released'})['dvh']
    return proxyDeal, baseDeal

def CompleteMatchProxyPostTradeEvent(affirmer, matcher, baseDeal, path,
        override={}, submitOnly=False, completeFn=CompletePostTradeEvent, **kwargs):
    proxyDeal, matcherDeal = CompleteMatchProxyDeal(affirmer, matcher, path, dvh=baseDeal['receiver'],
            override=override, submitOnly=True, completeFn=completeFn, **kwargs)
    if submitOnly:
        return proxyDeal, matcherDeal
    return CompleteSubmittedMatchProxyPostTradeEvent(affirmer, matcher,
            proxyDeal, matcherDeal, baseDeal, **kwargs)

def CompleteSubmittedMatchProxyDeal(affirmer, matcher, affirmerDeal, matcherDeal, **kwargs):
    assert matcher.type == 'AI' and affirmer.type == 'PI'
    # Matcher uses matching workflow, no action required.
    # Affirmer uses affirming workflow. affirmerDeal is the proxy deal.
    # We run affirmerDeal through DealProcess to get the affirmer to release the deal.

    # The proxy deal always survives. The matching deal is withdrawn, so not processed here.
    parties = _makeParties({affirmer: 'receiver'})
    prettyIds = [(affirmerDeal['dealId'], 1)]
    affirmerDeal.update(DealProcess(parties, prettyIds, **kwargs)[0])

    if swig_pyapi.SW_CAP_MATCHINFO_NOTIFICATIONS in matcher.GetCapabilities():
        ntf = matcher.waitFor({'newState': SWDS_MatchInfo,
                'dealId': affirmerDeal['dealId'], 'matchUpdates': 'Done'})
        assert ntf['matchUpdates'][matcherDeal['dealId']] == ['AllegeUpdated', 'MatchWithdrawn']
        matchInfo = swxml.Parse(ntf['newStateStr'])
        matcherDeal['sender'] = swxml.GetValue(matchInfo,
                '//tradeIdentifier[@id="MW-%s"]/fpml:tradeId[contains(@tradeIdScheme, "dvh")]' % matcherDeal['dealId'])

    for who, role in [(affirmer, 'sender'), (matcher, 'receiver')]:
        affirmerDeal[role] = who.waitFor({'dealId': affirmerDeal['dealId'],
                                          'contractState': {'New', 'Cancelled'},
                                          'newState': swig_pyapi.SWDS_DealUpdated,
                                          'newStateStr': 'Released'})['dvh']
    return affirmerDeal

def CompleteMatchProxyDeal(affirmer, matcher, path, override={}, submitOnly=False,
                           completeFn=CompleteMatchDeal, dvh=None, **kwargs):
    assert matcher.type == 'AI' and affirmer.type == 'PI'
    # Equity Swap Matching workflow:
    #
    #     Matcher submits a matching deal.
    #     If matcher is payer:
    #         Create a proxy (affirmation) deal
    #         Affirmer picks up, affirms, and releases the proxy deal
    #         Matcher gets 'Done' deal sink notification
    #     Else:
    #         Matching deal stays unmatched, until affirmer submits
    #         deal, then go to private matching.
    #         No proxy is created.
    #
    # This function handles only proxy workflow. For private matching
    # workflow, use CompleteMatchDeal.

    if completeFn == CompleteMatchDeal:
        def overrideFn(swdml):
            return swxml.ReverseDeal(_dictToFn(override)(swdml))
        matcherDeal = completeFn(matcher, affirmer, path,
                override=overrideFn, submitOneSideOnly=True, **kwargs)
    else:
        def overrideFn(swdml):
            return _dictToFn(override)(swdml)
        matcherDeal = completeFn(matcher, affirmer, dvh, path,
                override=overrideFn, submitOnly=True, **kwargs)
    matcherDeal['sentBy'] = matcher

    # Get the dvh that has swLinkedId in the SWML.
    if swig_pyapi.SW_CAP_MATCHINFO_NOTIFICATIONS in matcher.GetCapabilities():
        criteria = {'dealId': matcherDeal['dealId'],
                    'newState': SWDS_MatchInfo,
                    'matchUpdates': 'Alleged'}
    else:
        criteria = {'dealId': matcherDeal['dealId'],
                    'newState': SWDS_DealUpdated,
                    'newStateStr': 'Affirm'}
    matcherDeal['sender'] = matcher.waitFor(criteria)['dvh']

    swml = matcher.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, matcherDeal['sender'])
    try:
        proxyId = int(swxml.GetValue(swml, 'swLinkedId'))
    except swxml.NodeDoesNotExist:
        raise ProxyNotGenerated(matcherDeal)

    affirmerDeal = {'dealId': proxyId, 'majorVer': 1, 'sender': None, 'receiver': None, 'sentBy': affirmer}

    if swig_pyapi.SW_CAP_MATCHINFO_NOTIFICATIONS in matcher.GetCapabilities():
        criteria = {'newState': SWDS_MatchInfo,
                    'dealId': affirmerDeal['dealId'],
                    'matchUpdates': {'CptyAlleged', 'CptyAllegePulled'}}
        affirmerDeal['receiver'] = matcher.waitFor(criteria)['dvh']

    if submitOnly:
        return affirmerDeal, matcherDeal

    return CompleteSubmittedMatchProxyDeal(affirmer, matcher, affirmerDeal, matcherDeal, **kwargs)

SW_UNIT_TEST_SWML_IGS = os.getenv('SW_UNIT_TEST_SWML_IGS') == '1'

def GetUserGroupId(user):
    if not SW_UNIT_TEST_SWML_IGS or \
        'strategies' in user.userId or \
        ('_send_' in user.userId and not '_otc_summary_' in user.userId):
        # - enable interest groups only if env var is set to 1
        # - there is only one set of users for swbml strategies
        # - we don't use groups for senders
        #   (apart from otcs where sender is used as a recipient)
        return None

    interestGroupsXml = swxml.Parse(user.GetMyInterestGroups())
    interestGroups = [e.text for e in swxml.EvalXPath(interestGroupsXml, "fpml:GroupId")]
    swml_groups = filter(lambda ig: ig.startswith('swml '), interestGroups)
    assert len(swml_groups) == 1, '%s - groups = %s' % (user.userId, swml_groups)

    return swml_groups[0]

def GetRecXml(user, recipientId):
    return user.getRecipientXml(recipientId=recipientId, IG=GetUserGroupId(user))

def _makeParties(parties):
    return dict((k, v) for (k, v) in parties.iteritems() if not k.singleSided)

def CompleteSubmittedDeal(sender, receiver, dvh, **kwargs):
    """ Take a list of submitted deals to double sided users through to completion.
    @param sender:          APITestSession of originator of the deal.
    @param receiver:        APITestSession of receiver of the deal.
    @param dvh:             The dvh (one deal) returned from the submit call.
    """
    assert not sender.singleSided
    return DealProcess(_makeParties({sender:'sender', receiver:'receiver'}), MapDVHtoPrettyId(sender, [dvh]), **kwargs)[0]

def _completeBrokeredDealImpl(broker, receiverA, receiverB, receiverC, swbmls, **kwargs):
    assert not broker.singleSided

    isResubmit = kwargs.get('resubmit', False)
    fn = broker.ReSubmitNewBrokeredDealEx if isResubmit else broker.SubmitNewBrokeredDealEx

    def readdress(deal):
        if receiverC is not None and len(swxml.EvalXPath(deal, "//swml:swbGiveUp")) == 0:
            execDealer = None if kwargs.get('receiverD', None) is None else 'D'
            deal = swxml.AddGiveUpXML(deal, execDealer=execDealer)
        deal = swxml.ReaddressBrokeredDeal(deal, broker, receiverA, receiverB, receiverC, receiverD=kwargs.get('receiverD', None))
        return swxml.InstallNewBrokeredDealId(deal, brokerId=kwargs.get('brokerId', None))[0]
    swbmls = map(lambda swbml: _convertDeal(swbml, readdress, **kwargs), listArg(swbmls))

    isPrimeBrokered = receiverC is not None

    recips = [receiverA, receiverB]
    if isPrimeBrokered:
        recips.append(receiverC)
        kwargs['isPrimeBrokered'] = True
    recXml = swxml.GetRecipientsXml(recips)

    # Determine strategy mode by first trade in list
    # This is clearly wrong
    isBrokeredStrategy = len(swxml.EvalXPath(swbmls[0], '//swml:swbStrategyType')) > 0
    kwargs['isBrokeredStrategy'] = isBrokeredStrategy

    # Broker sends all the deals, storing the pretty Ids...
    prettyIds = []
    for deal in swbmls:
        brokerId = swxml.GetValue(deal, 'swml:swbHeader/swml:swbBrokerTradeId')
        if swxml.HasNode(deal, 'swbBrokerLegId'):
            legId = swxml.GetValue(deal, 'swml:swbHeader/swml:swbBrokerLegId')
            brokerId = swbMultiPartDealId(brokerId, legId)

        fn(recXml, deal)
        # if this is a strategy then we only need to pickup and affirm the first leg
        if not isBrokeredStrategy or (swbmls.index(deal) == 0) :
            prettyIds.append([broker.GetSwapsWireIDfromBrokerID(brokerId), 1])

        if kwargs.get('withdrawAndResubmit'):
            broker.DealWithdraw(brokerId)
            broker.ReSubmitNewBrokeredDealEx(recXml, deal)

    if kwargs.get('submitOnly', False):
        brokerId = broker.GetBrokerIDfromSwapsWireID(prettyIds[0][0])
        if 'swbMultiPartDealId' in brokerId:
            brokerId = swxml.GetValue(brokerId, 'swbBrokerTradeId')
        criteria = {'brokerId': brokerId, 'newStateStr':'Pending'} if isResubmit else {'brokerId': brokerId}
        recA_dvh = None if receiverA.singleSided else receiverA.waitFor(criteria)['dvh']
        recB_dvh = None if receiverB.singleSided else receiverB.waitFor(criteria)['dvh']
        return {'dealId': prettyIds[0][0], 'brokerId': brokerId, 'majorVer': 1, 'receiverA': recA_dvh, 'receiverB': recB_dvh}

    if isPrimeBrokered:
        parties = {receiverA : 'execBroker', receiverB : 'endUser', receiverC: 'primeBroker'}
    else:
        parties = {receiverA : 'receiverA', receiverB : 'receiverB'}

    dvhs = DealProcess(_makeParties(parties), prettyIds, **kwargs)

    if isPrimeBrokered:
        # Trilateral. Return in the same way as a pb deal
        if kwargs.get('continueWithNoPB'):
            parent, direct = dvhs
            dvhs = {'parent': parent, 'direct': direct}
        else:
            parent, ebchild, euchild = dvhs
            if 'endUser' in ebchild:
                ebchild, euchild = euchild, ebchild
            dvhs = {'parent': parent, 'ebchild': ebchild, 'euchild': euchild}
        parent['brokerId'] = broker.GetBrokerIDfromSwapsWireID(parent['dealId'])
    else:
        # Normal brokered, return the only deal with the broker id included
        assert len(dvhs) == 1
        dvhs = dvhs[0]
        dvhs['brokerId'] = broker.GetBrokerIDfromSwapsWireID(dvhs['dealId'])
    return dvhs

def CompleteBrokeredDeal(broker, receiverA, receiverB, swbml, **kwargs):
    return _completeBrokeredDealImpl(broker, receiverA, receiverB, None, [swbml], **kwargs)

def CompleteBrokeredStrategyDeal(broker, receiverA, receiverB, swbmls, **kwargs):
    return _completeBrokeredDealImpl(broker, receiverA, receiverB, None, swbmls, **kwargs)

def CompleteTrilateralBrokeredDeal(broker, receiverA, receiverB, receiverC, swbml, **kwargs):
    return _completeBrokeredDealImpl(broker, receiverA, receiverB, receiverC, [swbml], **kwargs)

def CompleteBilateralFeedDeal(sender, receiver, clearer, deal, sinkXmls, chXml, **kwargs):
    """ Take a deal completed by CompleteXXX and (if chXml is given), accept or reject for clearing """
    isAutoClear = kwargs.get('isAutoClear', False)
    isPublishing = kwargs.get('isPublishing', False)
    if not isinstance(sinkXmls, (list, )):
        sinkXmls = [sinkXmls, sinkXmls]
    if 'receiver' in deal:
        partyA, partyB = ('sender','receiver') # Direct
    elif 'receiverA' in deal:
        partyA, partyB = ('receiverA', 'receiverB') # Brokered
    elif 'outgoing' in deal:
        partyA, partyB = ('outgoing', 'remaining') # Old novation
    elif 'incoming' in deal:
        partyA, partyB = ('remaining', 'incoming') # New novation
    elif sinkXmls[0] == '' and sinkXmls[1] == '' and isAutoClear:
        # No trader action required up front, so add keys upon notification reciept
        partyA, partyB = ('sender','receiver')
    else:
        assert False, 'unknown deal structure, keys: %s' % deal.keys()
    # Send the deal for clearing, wait for notifications and update the deals DVHs/major
    for who, party, i in ((sender, partyA, 0), (receiver, partyB, 1)):
        if sinkXmls[i] is not None and sinkXmls[i] != '':
            # Use retryWithLatest since we can't always have the latest released DVH (e.g. novations)
            deal[party] = who.DealUpdate(deal[party], sinkXmls[i], retryWithLatest=True)
    for who, party, i in ((sender, partyA, 0), (receiver, partyB, 1)):
        if (isAutoClear or isPublishing) or (sinkXmls[not i] is not None and sinkXmls[not i] != ''):
            newStateStr = 'SentForPublishing' if isPublishing else 'SentForClearing'
            n = who.waitFor({'dealId':deal['dealId'], 'newStateStr': newStateStr})
            deal[party] = n['dvh']
            deal['majorVer'] = n['majorVer']
            deal['clearer'] = clearer.waitFor({'dealId':deal['dealId'], 'newStateStr': newStateStr})['dvh']

    def beforeOrAfter(arg):
        if kwargs.get(arg, None) is not None:
            for who, party in ((sender, partyA), (receiver, partyB), (clearer, 'clearer')):
                deal[party] = kwargs[arg](who = who, dvh = deal[party], **kwargs)

    beforeOrAfter('beforeUpdate')
    if chXml is not None and chXml != '':
        deal['clearer'] = clearer.DealUpdate(deal['clearer'], chXml)
        feedStates = set(['RegisteredForPublishing','RejectedForPublishing']) if isPublishing  else \
                                        set(['RegisteredForClearing','RejectedForClearing','UpdatedForClearing'])
        for who, party in ((sender, partyA), (receiver, partyB)):
            deal[party] = who.waitFor({'dealId':deal['dealId'], 'newStateStr': feedStates})['dvh']
    beforeOrAfter('afterUpdate')
    return deal


def GetPMLAccept(matchingTradeRef, mwTradeRef):
    return PML(Accept(Update(DSMatchReportingData(UPI="1", USI="2")), MatchingTradeReference=matchingTradeRef, AcceptText='Success'), MarkitWireTradeReference=mwTradeRef)

def CompleteBilateralClearingDeal(sender, receiver, clearer, deal, sinkXmls, chXml, **kwargs):
    return CompleteBilateralFeedDeal(sender, receiver, clearer, deal, sinkXmls, chXml, **kwargs)

def CompleteBilateralPublishingDeal(sender, receiver, subscriber, deal, sinkXmls, subXml, **kwargs):
    kwargs['isPublishing'] = True
    return CompleteBilateralFeedDeal(sender, receiver, subscriber, deal, sinkXmls, subXml, **kwargs)

def CompletePublishingDeal(sender, receiver, subscriber, path, ref='123'):
    deal = CompleteDirectDeal(sender, receiver, path)
    pml = GetPMLAccept(ref, deal['dealId'])
    return CompleteBilateralPublishingDeal(sender, receiver, subscriber, deal, None, pml)

def MapDVHtoPrettyId(who, dvhs):
    """Returns a list of pretty ids/major versions from dvhs"""
    ids = []
    for dvh in dvhs:
        dealId, major, _, _ = who.DealGetIDVersionsAndSide(dvh)
        ids.append([dealId, major])
    return ids

def DealProcess1(who, dvh, **kwargs):
    """Process 1 deal as far along the happy path as the given user can,
       return DVH if it reaches release, NULL otherwise"""

    # Around each action, the caller is given the option of doing something before or after the action
    # (e.g. beforePickup, beforeAffirm, afterPickup, afterAffirm), returning a new DVH if they modify the deal.
    # If they return None from the before, they don't want the action called this time and another side
    # will be processed next.
    # If they return None from the after, they don't further actions called for this side this
    # time and another side will be processed next.
    # Note that to return NULL from either function the function *must* perform some action
    # that will cause a notification to enqueue for other side or the processing will stall.
    # NB. afterRelease is not permitted to return None.

    isBrokeredStrategy = kwargs.get('isBrokeredStrategy', False)
    isClearingTakeup = kwargs.get('isClearingTakeup', False)
    ver = kwargs.get('swdmlVersion', swig_pyapi.SWML_RECOMMENDED)
    state = kwargs['state']
    dealId = kwargs['dealId'] if kwargs.has_key('dealId') else who.DealGetIDVersionsAndSide(dvh)[0]
    newState = kwargs['newState'] if kwargs.has_key('newState') else who.DealGetDealState(dvh)
    def skipOrder(func):
        """ Determine if our ordering allows us to call a function yet """
        if func not in state['order']:
            return False # Not a function we need to order
        for fn in state['order']:
            if fn == func:
                return False # All pre-requisites have been called
            if not state['called'].get(fn, False):
                return True # This pre-requisite hasn't been called yet

    def setCalled(func):
        state['called'][func] = True

    def AmIThePB(who, dvh):
        # NB The PB can be any side - (rare) intermittant failures arise if you assume otherwise
        swml = who.DealGetSWML(ver, dvh)
        return swxml.EvalXPath(swml, "//swml:swGiveUp//swml:swPrimeBroker[@href=//swml:swPrivateData/fpml:partyReference[1]/@href]")

    while True:
        try:
            if newState == swig_pyapi.SWDS_PendingDirectDealWithMe:
                if skipOrder(who.DealPickup):
                    return None, True
                if kwargs.get('beforePickup'):
                    dvh = kwargs['beforePickup'](who = who, dvh = dvh, **kwargs)
                    if dvh == None:
                        return None, False
                dvh = who.DealPickup(dvh, getPD(who, dvh, who.DealPickup))
                setCalled(who.DealPickup)
                if kwargs.get('afterPickup'):
                    dvh = kwargs['afterPickup'](who = who, dvh = dvh, **kwargs)
                    if dvh == None:
                        return None, False
                if kwargs.get('continueWithNoPB') and AmIThePB(who, dvh):
                    if skipOrder(who.DealReject):
                        return None, True
                    dvh = who.DealReject(dvh, "Rejected by pyapi")
                    setCalled(who.DealReject)
                    return dvh, False
            elif newState == swig_pyapi.SWDS_PendingBrokeredDeal:
                if skipOrder(who.DealPickup):
                    return None, True
                try:
                    dvh = who.DealPickup(dvh, getPD(who, dvh, who.DealPickup))
                    setCalled(who.DealPickup)
                except APIError, ex:
                    # If the raised exception is to do with incomplete strategy trades then continue until
                    # all legs of the trade are available.
                    if isBrokeredStrategy and ex.return_code == swig_pyapi.SWERR_BrokerStrategyTradeIsIncomplete:
                        return None, False
                    raise
            # Ugh. For PB deals, the PB and EB and EU all get the same state, but only the PB
            # can do anything - lets work out if I am the PB
            elif ((newState == swig_pyapi.SWDS_BrokeredPickedUp and not kwargs.get('preAccepted', False)) or
                  (newState == swig_pyapi.SWDS_PrimeBrokerAgreed and AmIThePB(who, dvh)) or
                  (newState == swig_pyapi.SWDS_AwaitingMyAction and isClearingTakeup)):
                fn = who.DealAcceptAffirm if kwargs.get('acceptAffirm', False) else who.DealAffirm if kwargs.get('preAccepted', False) else who.DealAccept
                if skipOrder(fn):
                    return None, True
                if kwargs.get('beforeAccept'):
                    dvh = kwargs['beforeAccept'](who = who, dvh = dvh, **kwargs)
                    if dvh == None:
                        return None, False
                dvh = fn(dvh, getPD(who, dvh, fn))
                setCalled(fn)
                if kwargs.get('afterAccept'):
                    dvh = kwargs['afterAccept'](who = who, dvh = dvh, **kwargs)
                    if dvh == None:
                        return None, False
            elif (newState == swig_pyapi.SWDS_AwaitingMyAction or
                  (newState == swig_pyapi.SWDS_NovationFeeAgreementPending and kwargs.get('earlyAffirm', False)) or
                  (newState == swig_pyapi.SWDS_BrokeredPickedUp and kwargs.get('preAccepted', False))):
                if skipOrder(who.DealAffirm):
                    return None, True
                 # Affirm with swml if given (but only once for each user)
                swdml = ''
                affirmWithSwdml = kwargs.get('affirmWithSwdml', False)
                affirmed = state.get('affirmedWithSwdml', {}).get(who.userName, [])
                if affirmWithSwdml and dealId not in affirmed:
                    affirmed.append(dealId)
                    if isinstance(affirmWithSwdml, bool):
                        swml = who.DealGetSWML(ver, dvh)
                        # keep swdml for future use, if required by caller (otherwise just put it into throwaway empty dict)
                        # (used by DE tests for checking DealDate)
                        kwargs.get('swmls', {})[who.userName] = swml
                        swdml = who.GetSWDMLfromSWML(swml)
                    elif callable(affirmWithSwdml):
                        affirmWithSwdml = _dumpXmls('deal')(affirmWithSwdml)
                        # User wants to perform some specific munging
                        swdml = who.GetSWDMLfromSWML(who.DealGetSWML(ver, dvh))
                        swdml = affirmWithSwdml(who, dvh, swdml)
                    else:
                        swdml = affirmWithSwdml
                if kwargs.get('beforeAffirm'):
                    dvh = kwargs['beforeAffirm'](who = who, dvh = dvh, swdml = swdml, **kwargs)
                    if dvh == None:
                        return None, False
                dvh = who.DealAffirm(dvh, swdml, getPD(who, dvh, who.DealAffirm), 'By pyapi')
                setCalled(who.DealAffirm)
                state['affirmedWithSwdml'][who.userName] = affirmed # Don't affirm with swml again for this deal
                if kwargs.get('afterAffirm'):
                    dvh = kwargs['afterAffirm'](who = who, dvh = dvh, swdml = swdml, **kwargs)
                    if dvh == None:
                        return None, False
            elif newState == swig_pyapi.SWDS_ContinueWithNoPrimeBroker and kwargs.get('continueWithNoPB'):
                if skipOrder(who.DealContinueWithNoPrimeBroker):
                    return None, True
                who.DealContinueWithNoPrimeBroker(dvh)
                setCalled(who.DealContinueWithNoPrimeBroker)
                return None, False
            elif newState == swig_pyapi.SWDS_AffirmedDeal:
                if skipOrder(who.DealRelease):
                    return None, True
                if kwargs.get('beforeRelease'):
                    dvh = kwargs['beforeRelease'](who = who, dvh = dvh, **kwargs)
                    if dvh == None:
                        return None,  False
                dvh = who.DealRelease(dvh, getPD(who, dvh, who.DealRelease))
                setCalled(who.DealRelease)
                if kwargs.get('afterRelease'):
                    dvh = kwargs['afterRelease'](who = who, dvh = dvh, **kwargs)
                    assert dvh != None
                # I released
                return dvh, False
            elif newState in (swig_pyapi.SWDS_Released, swig_pyapi.SWDS_Transferred):
                # Auto-release or transferred away from this user
                return dvh, False
            else:
                # Nothing for me to do - wait for another side
                return None, False
        except APIError,ex:
            # Handle the DVH being out of date by moving our state machine
            # forward.
            if ex.return_code not in (SWERR_ActionUnavailable, SWERR_HandleNotLatest):
                raise

            # Our DVH is out date. We don't know if the error was raise by tc_lib because
            # it got a later notification, or the server and tc_lib has not yet been updated.
            # Until tc_lib is updated, we will not get a new DVH to work on, so give it up
            # to 2 seconds to receive an process the notification before we declare a bug.
            olddvh = dvh
            oldState = newState
            for retry in xrange(20): # 2 * 100 ms = 2s
                who.Poll(100, 100)
                dvh = who.DealGetVersionHandle(dealId, SWS_LATESTVERSION, SWS_LATESTVERSION, SWS_MYSIDE)
                newState = who.DealGetDealState(dvh)
                if olddvh != dvh or oldState != newState:
                    break # latest DVH has changed or the state of the deal has: Try again

            if olddvh != dvh or oldState != newState:
                continue # Retry with new dvh/changed state

            if newState == swig_pyapi.SWDS_NovationFeeAgreementPending and kwargs.get('earlyAffirm', False):
                # We have attempted an early affirm with bilateral changes. Re-throw as
                # this is not valid (the affirm action is valid, but only with no changes)
                raise

            # Either:
            # 1) Everything is so slow that an outstanding notification hasn't been processed.
            # 2) All due notifications have been processed and the failure to update the deals
            #    DVH/state is a bug.
            # Assert in either case since both are likely a regression.
            state = who.DealStateStr(newState)
            err = ERRCODE_2_STR.get(ex.return_code)
            print 'deal %d [%s][%s]: %s received but unchanged after 2s for %s' % (dealId, dvh, state, err, who.userName)
            raise

        newState = who.DealGetDealState(dvh)

def DealProcess(parties, prettyIds, **kwargs):
    """Process deals"""

    isBrokeredStrategy = kwargs.get('isBrokeredStrategy', False)
    isPrimeBrokered = kwargs.get('isPrimeBrokered', False)
    isNovation = kwargs.get('isNovation', False)
    isAcceptAffirmPB = isPrimeBrokered and kwargs.get('acceptAffirm', False)
    continueWithNoPB = kwargs.get('continueWithNoPB', False)
    ver = kwargs.get('swdmlVersion', swig_pyapi.SWML_RECOMMENDED)
    majors = [id[1] for id in prettyIds]
    prettyIds = [id[0] for id in prettyIds]
    order = kwargs.get('order', [])
    kwargs['state'] = {'affirmedWithSwdml': {}, 'order': order, 'called': {k: False for k in order}}

    def index_or_none(seq, obj):
        try:
            return seq.index(obj)
        except ValueError:
            return None

    def all_released(released):
        if isNovation:
            return True # Novations only process the conf for which we don't see 'Released'
        any_checked = False
        for i in released:
            for party in i.keys():
                if party not in ['brokerId','dealId','release_seen_by']:
                    if party not in i['release_seen_by']:
                        return False # Not all parties have seen release
                    any_checked = True
        return any_checked

    # Set up our results
    released = [{'dealId': id, 'release_seen_by': set()} for id in prettyIds]

    irrelevant_deals = set() # Holds deal ids we don't care about

    if type(parties) != dict:
        # Assume we are being called by someone who just wants a deal progressed.
        # stick our results into a dict named by the parties usernames rather than roles.
        parties = dict([(x, x.userId) for x in parties])

    toProcess = 0
    i = len(prettyIds)
    for who, party in parties.iteritems():
        if not who.singleSided:
            toProcess = toProcess + i
    if isPrimeBrokered and not continueWithNoPB:
        # Sub-Trades - PB holds both sides, others autorelease
        toProcess += 4 * i
    try:
        saved = dict((who, deque()) for who in parties.keys())
        onHold = []
        while toProcess > 0 or not all_released(released):
            for who, party in parties.iteritems():
                for args in onHold:
                    dvh, skipped = DealProcess1(args[0], args[1], **args[2])
                    if not skipped:
                        onHold.remove(args)
                for ntf in who.popNotifications(100, 100):
                    dealId = ntf['dealId']
                    dvh = ntf['dvh']
                    newState = ntf['newState']
                    kwargs['isClearingTakeup'] = (ntf['contractState'] == 'Clearing-Takeup')

                    if newState in [ swig_pyapi.SWDS_ReportInfo , swig_pyapi.SWDS_MatchInfo ]:
                        idx = None
                    else:
                        idx = index_or_none(prettyIds, dealId)
                    if idx is not None:
                        if ntf['majorVer'] < majors[idx]:
                            continue # Discard notifications for previous majors
                        if ntf['newStateStr'] == 'Released':
                            released[idx]['release_seen_by'].add(party) # Record that we have seen the release notification
                            if party in released[idx]:
                                released[idx][party] = dvh
                        if newState != swig_pyapi.SWDS_DealUpdated:
                            kwargs['party'] = party
                            dvh, skipped = DealProcess1(who, ntf['dvh'], newState = newState, dealId = ntf['dealId'], **kwargs)
                            if dvh != None:
                                if party not in released[idx]:
                                    # First time we have seen released for this trade
                                    toProcess -= 1
                                if parties[who] == 'primeBroker' and continueWithNoPB:
                                    for whom, partyName in parties.iteritems():
                                        released[idx]['release_seen_by'].add(partyName)
                                        released[idx][partyName] = 'rejected' # Deal was rejected, no dvh
                                # Store the release (or reject) DVH
                                released[idx][party] = dvh
                            elif skipped:
                                onHold.append([who, ntf['dvh'], dict(newState = newState, dealId = ntf['dealId'], **kwargs)])
                        elif party in released[idx]['release_seen_by']:
                            saved[who].appendleft(ntf) # Save post release notifications for this deal
                    elif dealId not in irrelevant_deals:
                        path = None
                        if ntf['contractState'] == 'New-PrimeBrokered' and (newState == swig_pyapi.SWDS_AwaitingMyAction or
                            (isAcceptAffirmPB and newState == swig_pyapi.SWDS_AffirmedDeal and ntf['newStateStr'] == 'Done')):
                            path = '//swml:swHeader//swml:swGiveUpTradeId[1]'
                        elif newState == swig_pyapi.SWDS_PendingDirectDealWithMe and continueWithNoPB and ntf['contractState'] == 'New':
                            path = '//swml:swHeader//swml:swReplacedTradeId[1]'
                        if path:
                            # Could be a New-PrimeBrokered deal of mine, or a new continued PB deal of mine
                            swml = who.DealGetSWML(ver, dvh)
                            parentTradeId = int(swxml.EvalXPath(swml, path)[0].text)
                            if parentTradeId in prettyIds:
                                prettyIds.append(dealId)
                                released.append({'dealId': dealId, 'release_seen_by': set()})
                                majors.append(1)
                                idx = len(released)-1
                                dvh, skipped = DealProcess1(who, ntf['dvh'], newState = newState, dealId = ntf['dealId'], **kwargs)
                                if dvh != None:
                                    released[idx][party] = dvh
                                    toProcess -= 1
                                    continue
                                elif skipped:
                                    onHold.append([who, ntf['dvh'], dict(newState = newState, dealId = ntf['dealId'], **kwargs)])
                            else:
                                irrelevant_deals.add(dealId) # Don't care about this deal
                        saved[who].appendleft(ntf)
                    else:
                        saved[who].appendleft(ntf)

        for who in parties.keys():
            who._pushNotifications(saved[who])
        for i in xrange(len(released)):
            del released[i]['release_seen_by']
            released[i]['majorVer'] = majors[i]
        return released

    # Begin Debug code
    except PyAPIError,ex:
        print "Begin PyAPIError %s" % str(ex)
        for dealId in prettyIds: # XXX
            print "Trade %d" % dealId
            for who, party in parties.iteritems():
                try:
                    dvh = who.DealGetVersionHandle(dealId, SWS_LATESTVERSION, SWS_LATESTVERSION, SWS_MYSIDE)
                    newState = DealState(who.DealGetDealState(dvh))
                    print "%s (%s) dvh %s newState %s" % (party, who.userName, dvh, newState)
                except APIError, ex2:
                    print "%s (%s) failed to get info (%s)" % (party, who.userName, str(ex2))
        print 'to process', toProcess, ',released:', released
        print format_last_sw_calls()
        print "End PyAPIError"
        raise
    #end debug code

def _convertNovationDeal(outgoing, incoming, remaining, path, newRemaining=None, newRemainingLE=None,
                         partial=False, override={}, **kwargs):
    is4Way = bool(newRemaining is not None)

    def getHrefMap(swdml):
        return swxml.GetNovationNewPartiesHrefMap(swdml, is4Way=is4Way)

    def readdress(swdml):
        swdml = swxml.ReaddressNovationDeal(swdml,
                outgoing, incoming, remaining, newRemaining, newRemainingLE,
                partial=partial, group_id_cb=GetUserGroupId, partyHrefs=getHrefMap(swdml),
                **kwargs)
        return swdml

    swdml = _convertDeal(path, readdress, override=override, alwaysReaddress=True, **kwargs)
    recXml = swxml.GetNovationRecipientsXml(swdml,
            outgoing, incoming, remaining, is4Way=is4Way, partyHrefs=getHrefMap(swdml), **kwargs)

    return swdml, recXml

def CompleteBackloadAndNovateDeal(outgoing, incoming, remaining, path, newRemaining=None, newRemainingLE=None,
                                  partial=False, **kwargs):
    swdml, recXml = _convertNovationDeal(outgoing, incoming, remaining, path,
                                         newRemaining, newRemainingLE, partial, **kwargs)

    fn = outgoing.SubmitNewBackloadAndNovateDeal
    dvh = fn(swdml, getPD(outgoing, None, fn), recXml, "By pyapi")
    if kwargs.get('afterSubmit'):
        dvh = kwargs['afterSubmit'](who=outgoing, dvh=dvh, swdml=swdml, **kwargs)
    return CompleteNovationDeal(outgoing, incoming, remaining, dvh, newRemaining, newRemainingLE,
                                isNovationConsentDeal=True, partial=partial, **kwargs)


def CompleteNovationDeal(outgoing, incoming, remaining, deal, newRemaining=None, newRemainingLE=None,
                         isNovationConsentDeal=False, partial=False, partyHrefs=None, **kwargs):
    """Completes a novation of a deal, from readdressing to released for all
      parties. It expects 3 parties for a standard novation or 4 for a 4-way novation
      and a tuple (or list thereof) of dvh and
      swdml, returning a dict of a dict of all new
      novated dealids to a DVH for each party """

    initiatorSession = outgoing if not outgoing.singleSided else remaining
    ver = kwargs.get('swdmlVersion', swig_pyapi.SWML_RECOMMENDED)

    # FIXME: Differentiate between novation consent deals and user submitted novations (e.g. draft->affirm)

    if isNovationConsentDeal:
        # Novation has been created already
        dvh = deal
    elif kwargs.get('continueDraft'):
        fn = initiatorSession.DealAffirm
        dvh, swdml = deal
        if swdml == '':
            swdml = initiatorSession.DealGetSWDML(ver, dvh)
        swdml = _convertDeal(swdml, **kwargs) # Read any '{{' '}}' files
        dvh = fn(dvh, swdml, getPD(initiatorSession, dvh, fn), "By pyapi")
        if kwargs.get('afterSubmit'):
            dvh = kwargs['afterSubmit'](who=initiatorSession, dvh=dvh, swdml=swdml, **kwargs)
    else:
        # Address first and then outgoing submits all novation
        fn = initiatorSession.SubmitDraftNovation if kwargs.get('isDraft', False) else initiatorSession.SubmitNovation
        # will need generalisation for hat trade
        if initiatorSession != outgoing:
            kwargs["initiatorRole"] = "remainingParty"
        dvh, swdml = deal
        if swdml == '':
            swdml = initiatorSession.DealGetSWDML(ver, dvh)

        swdml, recXml = _convertNovationDeal(outgoing, incoming, remaining, swdml,
                                             newRemaining, newRemainingLE, partial, **kwargs)

        dvh = fn(dvh, swdml, getPD(initiatorSession, dvh, fn), recXml, "By pyapi")
        if kwargs.get('afterSubmit'):
            dvh = kwargs['afterSubmit'](who=initiatorSession, dvh=dvh, swdml=swdml, **kwargs)

    # Retrieve the pretty id(s) of the novation confirmation
    prettyIds = MapDVHtoPrettyId(initiatorSession, [dvh])
    parties = {outgoing:'outgoing', incoming:'incoming', remaining:'remaining'}

    if kwargs.get('submitOnly', False) or kwargs.get('isDraft', False):
        dealId = prettyIds[0][0]
        rem_dvh = inc_dvh = None, None
        if not kwargs.get('isDraft', False) and not remaining.singleSided:
            expectedState = SWDS_PendingDirectDealWithMe if not outgoing.singleSided else SWDS_AwaitingCptyAction
            rem_dvh = remaining.waitFor({'dealId':dealId, 'newState':expectedState})['dvh']
        if not kwargs.get('isDraft', False) and not incoming.singleSided:
            inc_dvh = incoming.waitFor({'dealId':dealId, 'newState':SWDS_PendingDirectDealWithMe})['dvh']

        released = {'confirmation': { 'dealId': dealId, 'majorVer':  prettyIds[0][1],
                                      'outgoing': dvh, 'incoming': inc_dvh, 'remaining': rem_dvh},
                    'olddeal': {}, 'newdeal': {}}
        try:
            if kwargs.get('isDraft', False):
                raise swxml.SessionIsMock
            return GetNovationDealInfo(outgoing, incoming, remaining, newRemaining, prettyIds, released)
        except swxml.SessionIsMock:
            return released

    if kwargs.get('earlyAffirm', False):
        # Can't early affirm if outgoing or incoming is single sided
        assert not outgoing.singleSided and not incoming.singleSided
        assert len(kwargs.get('order', [])) == 0
        # Ensure the remaining affirms before incoming picks up
        kwargs['order'] = [remaining.DealPickup, remaining.DealAffirm, incoming.DealPickup]

    kwargs['isNovation'] = True
    released = DealProcess(_makeParties(parties), prettyIds, **kwargs)[0]
    released = {'confirmation': released, 'olddeal': {}, 'newdeal': {}}

    # Get the information about the novation deal
    released = GetNovationDealInfo(outgoing, incoming, remaining, newRemaining, prettyIds, released)
    # Wait for Released notifications on the old and new deals
    # Note that novation consent only sends a released notification for the incoming user
    # FIXME: Should use the release DVH here instead of getting it in GetNovationInfo
    for who,party in ((outgoing, 'outgoing'), (remaining, 'remaining')):
        if not isNovationConsentDeal and not who.singleSided:
            released['olddeal'][party] = who.waitFor({'dealId':released['olddeal']['dealId'], 'majorVer':released['olddeal']['majorVer'], 'newStateStr':'Released'})['dvh']
    sessions = ((incoming, 'incoming'), (remaining, 'remaining')) if not isNovationConsentDeal else ((remaining, 'remaining'),)
    for who, party in sessions:
        if not who.singleSided:
            released['newdeal'][party] = who.waitFor({'dealId':released['newdeal']['dealId'], 'majorVer':released['newdeal']['majorVer'], 'newStateStr':'Released'})['dvh']
    return released

def _completePrimeBrokeredDealImpl(execBroker, endUser, primeBroker, dvh, swdml, **kwargs):
    assert kwargs.get('submitOnly', False) or not endUser.singleSided

    # if either possible LE for the Prime Broker is specified, treat the deal as 4way prime broker
    fourway = True if "pb2eble" in kwargs or "pb2eule" in kwargs else False

    def readdress(deal):
        return swxml.ReaddressPBDeal(deal, execBroker, endUser, primeBroker, **kwargs)

    if fourway:
        recXml = swxml.GetRecipientsXml([GetRecXml(endUser, "partyB"), GetRecXml(primeBroker, "partyC"), GetRecXml(primeBroker, "partyD")])
    else:
        recXml = swxml.GetRecipientsXml([GetRecXml(endUser, "partyB"), GetRecXml(primeBroker, "partyC")])

    swdml = _convertDeal(swdml, readdress, **kwargs)

    if not dvh:
        # Submission: execBroker submits the PB trade
        fn = execBroker.SubmitDraftNewPrimeBrokerDeal if kwargs.get('isDraft', False) else execBroker.SubmitNewPrimeBrokerDeal
        dvh = fn(swdml, getPD(execBroker, None, fn), recXml, 'By pyapi')
        if kwargs.get('afterSubmit'):
            dvh =kwargs['afterSubmit'](who=execBroker, dvh=dvh, swdml=swdml, **kwargs)
    else:
        # Amendment: execBroker amends the trade to PB
        fn = execBroker.SubmitPrimeBrokerAmendment
        dvh = fn(dvh, swdml, getPD(execBroker, dvh, fn), recXml, 'By pyapi')
        if kwargs.get('afterSubmit'):
            dvh =kwargs['afterSubmit'](who=execBroker, dvh=dvh, swdml=swdml, **kwargs)

    parties = {execBroker:'execBroker', endUser:'endUser', primeBroker:'primeBroker'}
    prettyIds = MapDVHtoPrettyId(execBroker, [dvh])

    if kwargs.get('submitOnly', False) or kwargs.get('isDraft', False):
        dealId = prettyIds[0][0]
        eu_dvh = pb_dvh = None
        if not kwargs.get('isDraft', False) and not endUser.singleSided:
            eu_dvh = endUser.waitFor({'dealId':dealId, 'newState':SWDS_PendingDirectDealWithMe})['dvh']
        if not kwargs.get('isDraft', False) and not primeBroker.singleSided:
            pb_dvh = primeBroker.waitFor({'dealId':dealId, 'newState':SWDS_PendingDirectDealWithMe})['dvh']
        return {'parent': {'dealId': dealId, 'majorVer': prettyIds[0][1],
                           'primeBroker': pb_dvh, 'endUser': eu_dvh, 'execBroker': dvh},
                'ebchild': {}, 'euchild': {}}

    kwargs['isPrimeBrokered'] = True
    dvhs = DealProcess(_makeParties(parties), prettyIds, **kwargs)

    if kwargs.get('continueWithNoPB'):
        parent, direct = dvhs
        dvhs = {'parent': parent, 'direct': direct}
    else:
        parent, ebchild, euchild = dvhs
        if 'endUser' in ebchild:
            ebchild, euchild = euchild, ebchild
        dvhs = {'parent': parent, 'ebchild': ebchild, 'euchild': euchild}
    return dvhs

def CompletePrimeBrokeredDeal(execBroker, endUser, primeBroker, swdml, **kwargs):
    return _completePrimeBrokeredDealImpl(execBroker, endUser, primeBroker, None, swdml, **kwargs)

def CompleteAmendToPrimeBrokered(execBroker, endUser, primeBroker, dvh, swdml, **kwargs):
    ver = kwargs.get('swdmlVersion', swig_pyapi.SWML_RECOMMENDED)
    if swdml == '':
        swdml = execBroker.DealGetSWDML(ver, dvh)
    return _completePrimeBrokeredDealImpl(execBroker, endUser, primeBroker, dvh, swdml, **kwargs)

def GetNovationDealInfo(outgoing, incoming, remaining, newRemaining, prettyIds, released):
    """ This function is responsible for extracting information that is required about the novation deal in a way which
        hides the true ugliness of whats actually going on from the calling function.  If we are performing a novation in which
        the remaining party is single sided this causes us problem.  Traditionally in a novation the remaining party would collect
        infomation about the old deal and the new deal, as its the only party that has access to both sides of the deal.  However
        if the remaining party is a single sided user then we can't log in as them thus can't access this information.  The work
        around is to log in as the outgoing user, who has access to the old deal ID, then log in as the incoming, user who has
        access to the new deal id.
    """

    def getXml(session, id):
        dvh = session.DealGetVersionHandle( id, SWS_LATESTVERSION,SWS_LATESTVERSION, SWS_MYSIDE)
        return swxml.Parse(session.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, dvh))


    def mapNovId(new_or_old, id, xml):
        dealId = int(swxml.EvalXPath(xml, '//fpml:' + new_or_old + 'TransactionReference/fpml:partyTradeIdentifier/fpml:tradeId')[0].text)
        majorVer = int(swxml.EvalXPath(xml, '//swml:swHeader/swml:swTradeVersionId')[0].text)
        released[new_or_old+'deal'] = {'dealId': dealId, 'novId': id[0], 'majorVer': majorVer}
        return dealId

#    def mapNovId(new_or_old, id, xml):
#        dealId = int(swxml.EvalXPath(xml, '//fpml:' + new_or_old + 'TransactionReference/fpml:partyTradeIdentifier/fpml:tradeId')[0].text)
#        majorVer = 1 # New-Novated is always major 1
#        if new_or_old == 'old':
#            # Novated or Partial-Novated is the next major after the one we were given to novate
#            majorVer = int(swxml.EvalXPath(xml, '//swml:swHeader/swml:swTradeVersionId')[0].text) + 1
#        released[new_or_old+'deal'] = {'dealId': dealId, 'novId': id[0], 'majorVer': majorVer}
#        return dealId

    is4Way = newRemaining is not None
    parties = {outgoing : 'outgoing', incoming : 'incoming'}
    nonRemainingSingleSided = outgoing.singleSided or incoming.singleSided
    for id in prettyIds:
        if not is4Way and not remaining.singleSided:
#            xml1 = xml2 = getXml(remaining, id[0])
            # we need the Novated or Novated-Partial swml to get the correct Major Version for the old trade
            # previously the code was getting the major version for the old trade from the New-Novated trade (1) and adding one
            # this was broken where the trade being novated was not at major 1
            xml1 = getXml(outgoing if not nonRemainingSingleSided else remaining, id[0])
            xml2 = getXml(remaining, id[0])
            parties[remaining] = 'remaining'
        elif is4Way and not newRemaining.singleSided:
            xml1 = getXml(outgoing if not nonRemainingSingleSided else remaining, id[0])
            xml2 = getXml(remaining, id[0])
            parties[newRemaining] = 'remaining'
        else:
            xml1 = getXml(outgoing, id[0])
            xml2 = getXml(incoming, id[0])
            parties[remaining] = 'remaining'

        # FIXME: I have no idea why this is required only in this one case
        SS_HACK = not outgoing.singleSided and not incoming.singleSided and remaining.singleSided

        for new_or_old, xml in {'old': xml1, 'new': xml2}.iteritems():
            tradeId = mapNovId(new_or_old, id, xml)

            # Capture the Release DVHs of the old and new trade
            for session, party in parties.iteritems():
                if not session.singleSided and not ((new_or_old == 'old' and party == 'incoming') or (new_or_old == 'new' and party == 'outgoing')):
                    if SS_HACK and session == outgoing:
                        released[new_or_old + 'deal']['majorVer'] -= 1
                    dvh = session.DealGetVersionHandle(tradeId, released[new_or_old + 'deal']['majorVer'], SWS_LATESTVERSION, SWS_MYSIDE)
                    released[new_or_old + 'deal'][party] = dvh

    return released
