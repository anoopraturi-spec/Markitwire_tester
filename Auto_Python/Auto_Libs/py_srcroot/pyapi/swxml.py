#! /usr/bin/env python

"""Code for manipulating SwapsWire XML
"""

import re
import datetime
import time
from operator import attrgetter
import uuid
from os import getenv
from collections import OrderedDict
from lxml import etree
from pyapi.mwxml.mwPrivateData import * # Bring in private data for all users

class SampleTradeInfo(object):
    """ A class to collect the various bits of information that can be gleaned from a sample trade """

    dealerData = {
    }

    brokerData = {
        'brokerTradeId': '//swml:swbHeader/swml:swbBrokerTradeId',
        'brokerLegId':   '//swml:swbHeader/swml:swbBrokerLegId',
        'totalLegs':     '//swml:swbHeader/swml:swbTotalLegs',
    }

    currencyPaths = {
         "Offline Trade Credit Summary" : "//fpml:novatedAmount/fpml:currency",
         "Offline Trade Credit" : "//fpml:novatedAmount/fpml:currency",
         "Share Variance Swap" : "//fpml:varianceAmount/fpml:currency",
         "Index Variance Swap" : "//fpml:varianceAmount/fpml:currency",
         "FRA" : "//fpml:notional/fpml:currency",
         "Equity Index Option" : "//fpml:paymentAmount/fpml:currency",
         "Equity Share Option" : "//fpml:paymentAmount/fpml:currency",
         "Equity Index Option Strategy" : "//fpml:paymentAmount/fpml:currency",
         "Equity Share Option Strategy" : "//fpml:paymentAmount/fpml:currency" ,
         "Equity Index Swap" : "//fpml:notionalAmount/fpml:currency",
         "Equity Share Swap" : "//fpml:notionalAmount/fpml:currency",
         "Offline Trade Rates" : "//fpml:notional/fpml:currency",
         "CDS Index": "//fpml:calculationAmount/fpml:currency",
         "CDS Matrix": "//fpml:calculationAmount/fpml:currency",
         "CDS Master": "//fpml:calculationAmount/fpml:currency",
         "Index Dividend Swap": "//fpml:settlementCurrency", # Currency is from the equity, which we can't look up
         "Share Dividend Swap": "//fpml:settlementCurrency", # Currency is from the equity, which we can't look up
         "Dispersion Variance Swap": "//fpml:settlementCurrency", # Currency is from the equity, which we can't look up
         "Cross Currency IRS":
            ("//*[name()='notionalStepSchedule' or"
             "    name()='fxLinkedNotionalSchedule']"
             "/child::*[name()='currency' or "
             "          name()='varyingNotionalCurrency']"),
         "Cross Currency Basis Swap":
            ("//*[name()='notionalStepSchedule' or"
             "    name()='fxLinkedNotionalSchedule']"
             "/child::*[name()='currency' or "
             "          name()='varyingNotionalCurrency']"),
         "Generic Product": "//swml:swGenericProduct/fpml:notional/fpml:currency",
    }

    amountPaths = {
         "Offline Trade Credit" : "//fpml:novatedAmount/fpml:amount",
         "Offline Trade Credit Summary" : "//fpml:novatedAmount/fpml:amount",
         "Share Variance Swap" : "//fpml:varianceAmount/fpml:amount",
         "Index Variance Swap" : "//fpml:varianceAmount/fpml:amount",
         "FRA" : "//fpml:notional/fpml:amount",
         "Equity Index Option" : "//fpml:numberOfOptions",
         "Equity Share Option" : "//fpml:numberOfOptions",
         "Equity Index Option Strategy" : "//fpml:numberOfOptions",
         "Equity Share Option Strategy" : "//fpml:numberOfOptions" ,
         "Equity Index Swap" : "//fpml:openUnits",
         "Equity Share Swap" : "//fpml:openUnits",
         "Index Dividend Swap": "//fpml:openUnits",
         "Share Dividend Swap": "//fpml:openUnits",
         "Dispersion Variance Swap": "//fpml:varianceAmount/fpml:amount",
         "Offline Trade Rates" : "//fpml:notional/fpml:amount",
         "CDS Index": "//fpml:calculationAmount/fpml:amount",
         "CDS Matrix": "//fpml:calculationAmount/fpml:amount",
         "CDS Master": "//fpml:calculationAmount/fpml:amount",
         "Cross Currency IRS":
            ("//*[name()='notionalStepSchedule' or"
             "  name()='fxLinkedNotionalSchedule']"
             "/fpml:initialValue"),
         "Cross Currency Basis Swap":
            ("//*[name()='notionalStepSchedule' or"
             "  name()='fxLinkedNotionalSchedule']"
             "/fpml:initialValue"),
         "Generic Product": "//swml:swGenericProduct/fpml:notional/fpml:amount",
    }

    tradeDatePaths = {
        'Offline Trade Rates' : '//swml:swTradeDate',
        'Equity Index Swap' : '//fpml:returnLeg/fpml:effectiveDate/fpml:adjustableDate/fpml:unadjustedDate',
        'Equity Share Swap' : '//fpml:returnLeg/fpml:effectiveDate/fpml:adjustableDate/fpml:unadjustedDate',
    }

    allocStreamRefs = ('SingleCurrencyInterestRateSwap', 'OIS', 'Single Currency Basis Swap')
    streamLookup = { 'Single Currency Basis Swap': ('floatingLeg', 'floatingLeg2') }

    pyapiTagsRegex = re.compile('(?P<tagname>[^= ]*)="(?P<value>[^"]*)"')

    def __init__(self, xml, path=None, collectProductData=False):
        """ Ctor collects the most common information """
        self.path = path
        if self.path is not None:
            if self.path.startswith('{{'):
                self.path = self.path[2:-2] # Strip {{}}
            if xml is None:
                xml = open(getenv('SW_UNIT_TEST_SRCROOT') + self.path).read()
        self.raw_xml = xml
        self.xml = Parse(xml)
        self.isSWDML = HasNode(self.xml, 'SWDML')
        self.isShortForm = self.isSWDML and HasNode(xml, 'swShortFormTrade')
        self.isSWBML = not self.isSWDML
        self.xmlType = ('SWBML','SWDML')[self.isSWDML]
        self.prefix = ('swb','sw')[self.isSWDML]
        self.version = GetAttribute(self.xml, self.xmlType, 'version')
        self.namespace = 'swml' if int(self.version[0]) >= 5 else 'fpml'
        hashMap = { 'SWBML' : ('1-0','2-0','2-1','3-0','','3-1'), 'SWDML': ('3-0','3-1') }
        self.hash = ('', '#')[self.version in hashMap[self.xmlType]]
        if self.isShortForm:
            return # Not yet capturing any data for SF trades
        try:
            self.productType = GetValue(self.xml, self.prefix + 'ProductType')
        except NodeDoesNotExist:
            # SWBML 5.x uses swProductType even if other nodes might use swb prefix
            self.productType = GetValue(self.xml, 'swProductType')

        # Set our members depending on what kind of deal we are
        for k, v in (self.brokerData, self.dealerData)[self.isSWDML].items():
            setattr(self, k, GetValue(self.xml, v, default=''))

    def getPartyRef(self, which):
        """ Return #partyA or partyA etc as appropriate """
        return self.hash + 'party' + which

    def getTagName(self, name):
        """ Return swName, swbName etc as appropriate """
        return self.prefix + name

    def _getProductElements(self, productMap, default):
        """ Return the value of an element for a specific product """
        path = productMap.get(self.productType, default)
        elems = EvalXPath(self.xml, path)
        if len(elems) == 0 and self.productType in productMap:
            # Didn't find the product specific element - try the default.
            elems = EvalXPath(self.xml, default)
            assert len(elems), 'no product elements found for deal'
        return [x.text for x in elems]

    def populate(self):
        """ Collect more expensive-to-compute members """
        self._parsePyapiTags()
        self.expectedError = self.pyapiTags.get('expect_error')
        if self.isShortForm:
            return self # Not yet capturing any data for SF trades
        self.currencies = self._getProductElements(self.currencyPaths, "//fpml:notionalStepSchedule/fpml:currency")
        self.currency = self.currencies[0]
        self.amounts = self._getProductElements(self.amountPaths, "//fpml:notionalStepSchedule/fpml:initialValue")
        # Some products need currencies match amounts, e.g. Cross Currency Basis Swap
        if len(self.currencies) != len(self.amounts) and len(self.amounts) == 1:
            self.amounts = self.amounts * len(self.currencies)
        self.amount = self.amounts[0]
        self.tradeDates = self._getProductElements(self.tradeDatePaths, "//fpml:tradeDate")
        self.tradeDate = self.tradeDates[0]
        self.allocationsRequireStreamRefs = self.productType in self.allocStreamRefs
        self.streams = tuple()
        if self.allocationsRequireStreamRefs:
            self.streams = self.streamLookup.get(self.productType, ('fixedLeg', 'floatingLeg'))
        return self

    def _parsePyapiTags(self):
        """ Parse pyapi specic tags such as submit_only, expect_error etc """
        tags = ('submit_only', 'skip_novate', 'skip_primebroker', '4way_novate',
                'cash_exercise', 'copy_premium_to_new_trade', 'expect_error', 'novation_hrefs', 'skip_remaining_novate')
        self.pyapiTags = dict([(tag, None) for tag in tags])

        for comment in self.xml.itersiblings(tag=etree.Comment, preceding=True):
            text = comment.text.strip()
            if not text.startswith('pyapi:'):
                continue
            for line in [l.strip() for l in text[len('pyapi:'):].split('\n')]:
                if ':' in line:
                    param, arg = [x.strip() for x in line.split(':', 1)]
                    if param.startswith('check'):
                        chtype = param[len('check'):]
                        if not chtype:
                            chtype = 'before_affirm'
                        self.pyapiTags.setdefault('checks', {}).setdefault(chtype, []).append(arg)
                    else:
                        raise ValueError('error: cannot parse pyapi: tag line "%s"' % line)
                else:
                    for k,v in self.pyapiTagsRegex.findall(line):
                        if k not in self.pyapiTags:
                            raise ValueError('error: unknown pyapi: tag "%s"' % k)
                        if v == 'true':
                            v = True
                        elif v == 'false':
                            v = False
                        self.pyapiTags[k] = v
        if self.pyapiTags.get('expect_error'):
            self.pyapiTags['submit_only'] = True # Errors should occur on submitting

    def getPartyHrefByBIC(self, bic):
        return self.hash + GetAttribute(self.xml, '//fpml:party[fpml:partyId = "%s"]' % bic, 'id')

    def findOrAddParty(self, partyLE, partyName=None):
        ''' Returns existing or new partyId to a SampleTradeInfo. Returns the party href'''
        try:
            return self.getPartyHrefByBIC(partyLE)
        except NodeDoesNotExist as e:
            pass

        if partyName is None:
            partyName = partyLE

        newPartyId = GenerateNewPartyHrefs(GetPartyRoleHrefMap(self.xml)).next()

        newPartyXML = '<party id="%s">' % newPartyId + \
            "<partyId>%s</partyId>" % partyLE+ \
            "<partyName>%s</partyName>" % partyName + \
            "</party>"
        if self.hash:
            parent = 'trade'
        elif self.namespace == 'swml':
            parent = 'dataDocument'
        else:
            parent = 'FpML'
        self.xml = ImportFragmentUnder(self.xml, parent, newPartyXML, namespace='fpml')
        return self.hash + newPartyId


def GetRecipientXml(recipientId, participantId, userIds, groupIds=None):
    """Return recipient XML

    >>> rxml = GetRecipientXml('one', 'JPMLN', ['Guy Gurden', 'Christian Kjaeldgaard'], 'EURSwap')
    >>> print etree.tostring(rxml)
    <Recipient id="one"><ParticipantId>JPMLN</ParticipantId><GroupId>EURSwap</GroupId>\
<UserId>Guy Gurden</UserId><UserId>Christian Kjaeldgaard</UserId></Recipient>
    """

    rxml = etree.Element('Recipient', id=recipientId)
    for tag, ids in [('ParticipantId', participantId), ('GroupId', groupIds), ('UserId', userIds)]:
        if ids is not None:
            if isinstance(ids, basestring): ids = [ids, ]
            for id in ids:
                elem = etree.Element(tag)
                elem.text = id
                rxml.append(elem)

    return rxml

def GetRecipientsXml(recipients):
    """Return recipients xml

    >>> rxml = GetRecipientsXml([GetRecipientXml('one', 'JPMLN', ['Guy Gurden', 'Christian Kjaeldgaard'], 'EURSwap'), GetRecipientXml('two', 'MegaBank', ['Fred Smith', 'Tim Jones'], 'EURSWAPS') ])
    >>> print etree.tostring(rxml)
    <Recipients><Recipient id="one"><ParticipantId>JPMLN</ParticipantId><GroupId>EURSwap</GroupId>\
<UserId>Guy Gurden</UserId><UserId>Christian Kjaeldgaard</UserId></Recipient>\
<Recipient id="two"><ParticipantId>MegaBank</ParticipantId><GroupId>EURSWAPS</GroupId>\
<UserId>Fred Smith</UserId><UserId>Tim Jones</UserId></Recipient></Recipients>
    """

    rsxml = etree.Element('Recipients')
    recip_id = 1
    for recip in recipients:
        if hasattr(recip, "getRecipientXml") and callable(recip.getRecipientXml):
            recip = recip.getRecipientXml('_%d' % recip_id)
        else:
            recip = Parse(recip)
        recip_id += 1
        rsxml.append(recip)
    return rsxml

def GetPartyXml(who, partyId, short=False, partyLE=None, xml=None):
    """Return Party XML for 'who' (which should be an APITestSession/MockSession)"""
    class party(XMLObject):
        root, root_attributes, elements = 'party', 'id="%s"' % partyId, ['partyId', 'partyName']

    p = party(partyId = partyLE or who.getALegalEntity())
    if not short:
        p.partyName = who.participantId

    p = p.toxml()
    if xml is not None:
        def filt(t):
            if type(t) is etree._ElementStringResult:
                return True
            return not str(t.tag).endswith('partyId') and not str(t.tag).endswith('partyName')
        extra = filter(filt, [t for t in EvalXPath(xml, "//fpml:party[@id='%s']/node()" % partyId)])
        extraTags = ''.join([t if type(t) is etree._ElementStringResult else etree.tostring(t, pretty_print=True) for t in extra])
        p = p.replace('</party>', '%s</party>' % extraTags)

    return Parse(p)

def GetPartyHrefByTag(xml, tag):
    """Return the value of the href attributes of a set of elements"""
    return GetAttribute(xml, tag, 'href').strip('#')

def GetNovationPartiesHrefMap(xml, OR, EE, RP, otherRP=None):
    parties = [(OR, GetPartyHrefByTag(xml, 'transferor')),
               (EE, GetPartyHrefByTag(xml, 'transferee')),
               (RP, GetPartyHrefByTag(xml, 'remainingParty')),]
    if otherRP:
        parties.append((otherRP, GetPartyHrefByTag(xml, 'otherRemainingParty')))
    return parties

def GenerateNewPartyHrefs(href_map):
    """ Generator to create new unique party hrefs for a trade. """
    import string
    hrefs = sorted(set(href_map['all']))
    for letter in string.ascii_uppercase[len(hrefs):]:
        if 'party' + letter not in hrefs:
            yield 'party' + letter


def GetOrderedPartyHrefs(href_map, is_novation=False):
    """ This function infers an ordered list of party hrefs to be used
    by ReaddressDirectDeal(), from an href dict created by
    GetPartyRoleHrefMap().
    """
    new_parties = []
    if is_novation:
        for tag in ['transferor',
                    'transferee',
                    'remainingParty',
                    'otherRemainingParty']:
            if tag in href_map:
                new_parties.append(href_map[tag])
    else:
        new_parties = [
            href_map['sender'],
            href_map['receiver'],
            ]

    if 'allocations' in href_map:
        new_parties += href_map['allocations']

    if 'unknown' in href_map:
        new_parties += href_map['unknown']

    itr = GenerateNewPartyHrefs(href_map)
    while len(new_parties) < 4:
        new_parties.append(itr.next())

    return new_parties


def GetPartyRoleHrefMap(inf):
    """ Returns parties in a sample trade as a dict {role: href}. This
    is a reflection of what is in the trade xml, ie it won't try to
    guess which party should be assigned to a role not present in the
    xml. The dict is used by readdressing functions to avoid
    hardcoding partyA/partyB etc.
    """
    try:
        xml = inf.xml
    except AttributeError:
        xml = inf
        inf = SampleTradeInfo(xml)
        inf.populate()

    href_map = {'all': sorted(set(EvalXPath(xml, '//fpml:party/@id')))}

    if inf.isSWBML:
        receivers = EvalXPath(xml,
               '''//fpml:trade//*[contains(local-name(), "PartyReference")
                                  and not(contains(local-name(), "broker"))
                                  and not(ancestor::fpml:otherPartyPayment)]/@href''')
        receivers = {href.strip('#') for href in receivers}

        other_payment_parties = set(EvalXPath(xml,
               '//fpml:trade//fpml:otherPartyPayment/*[contains(local-name(), "PartyReference")]/@href'))
        other_payment_parties = {href.strip('#') for href in other_payment_parties}

        href_map['broker'] = (other_payment_parties - receivers).pop()
        href_map['receiverA'], href_map['receiverB'] = sorted(receivers)

    else:
        href_map['sender'] = GetPartyHrefByTag(xml, 'swOriginatorPartyReference')

        novation_tags = ['transferor',
                         'transferee',
                         'remainingParty',
                         'otherRemainingParty']

        if HasNode(xml, 'novation'):
            novation = GetNode(xml, 'novation')
            for tag in novation_tags:
                if HasNode(novation, tag):
                    href_map[tag] = GetPartyHrefByTag(novation, tag)
        else:
            original_parties = EvalXPath(xml,
                    '(//fpml:trade|//swml:swShortFormTrade)//*[contains(local-name(), "PartyReference")]/@href')
            original_parties = {party.strip('#') for party in original_parties}
            assert len(original_parties) == 2, repr(original_parties)
            original_parties.remove(href_map['sender'])
            href_map['receiver'] = original_parties.pop()

        if inf.pyapiTags['novation_hrefs']:
            itr = iter(inf.pyapiTags['novation_hrefs'].split('/'))
            overrides = dict(zip(itr, itr)) # key/value/key/value/...
            for tag in novation_tags:
                if tag in overrides:
                    href_map[tag] = overrides[tag]
            href_map['novation_sender'] = overrides['originatorPartyReference']

    unknown = [href for href in href_map['all'] if href not in href_map.values()]

    if HasNode(xml, 'swAllocations'):
        allocs = []
        allocs_in_xml = [href.strip('#') for href in EvalXPath(xml,
                '//swAllocations//*[contains(local-name(), "PartyReference")]/@href')]
        for href in unknown[:]:
            if href in allocs_in_xml:
                unknown.remove(href)
                allocs.append(href)
        if allocs:
            href_map['allocations'] = allocs

    if unknown:
        href_map['unknown'] = unknown

    return href_map



def InstallNewBrokeredDealId(xml, brokerId=None):
    """ Install a new broker Id in xml and return it"""
    xml = Parse(xml)
    if brokerId is None:
        brokerId = GenerateNewBrokeredDealId()

    if brokerId.startswith('<swbMultiPartDealId>'):
        # Multipart deal id xml passed in, extract broker id and leg id from it
        brokerIdXml = Parse(brokerId)
        brokerId = GetValue(brokerIdXml, 'swbBrokerTradeId')
        legId = GetValue(brokerIdXml, 'swbBrokerLegId')
    else:
        legId = None
        # 40 is _swig_pyapi.SWB_DEAL_ID_MAXLEN, but we don't want to import pyapi here
        if len(brokerId) > 40:
            brokerId = brokerId[-40:] # last 40 chars

    xml = SetValue(xml, '//swml:swbHeader/swml:swbBrokerTradeId', brokerId)
    for node in EvalXPath(xml, '//fpml:tradeId') + EvalXPath(xml, '//swml:swbBrokerTradeId'):
        node.text = unicode(brokerId)

    # For strategy legs trades, broker id and leg id are in multipart deal id xml
    legIdDefault = GetValue(xml, '//swml:swbHeader/swml:swbBrokerLegId', default=None)

    if legIdDefault or legId:
        # Install leg id in xml
        if not legId:
            legId = legIdDefault
        xml = SetValue(xml, '//swml:swbHeader/swml:swbBrokerLegId', legId)
        for node in EvalXPath(xml, '//swml:swbBrokerLegId'):
            node.text = legId

        brokerId = '''<swbMultiPartDealId>
                          <swbBrokerTradeId>%s</swbBrokerTradeId>
                          <swbBrokerLegId>%s</swbBrokerLegId>
                      </swbMultiPartDealId>''' % (brokerId, legId)

    return xml, brokerId


def GetswbRecipientXml(recip_id, href, extra_vals):
    result = '<swbRecipient id="%s"><partyReference href="%s"/>' % (recip_id, href)
    for key, value in extra_vals:
        result += '<%s>%s</%s>' % (key, value, key)
    result += '</swbRecipient>'
    return Parse(result)

def GetLegalEntityQueryXml(participantIds):
    """Return "Legal Entity Query XML"
    Legal Entity Query XML is used, for example, when calling SW_GetLegalEntities.

    >>> xml = GetLegalEntityQueryXml('MyParticipant')
    >>> print etree.tostring(xml)
    <LegalEntityListQuery><ParticipantId>MyParticipant</ParticipantId></LegalEntityListQuery>

    >>> # Can also pass a list of participants
    >>> xml = GetLegalEntityQueryXml(['MyParticipant', 'YourParticipant'])
    >>> print etree.tostring(xml)
    <LegalEntityListQuery><ParticipantId>MyParticipant</ParticipantId>\
<ParticipantId>YourParticipant</ParticipantId></LegalEntityListQuery>
    """

    if type(participantIds) is str: participantIds = [participantIds, ]

    lexml = etree.Element('LegalEntityListQuery')
    for participantId in participantIds:
        elem = etree.Element('ParticipantId')
        elem.text = participantId
        lexml.append(elem)
    return lexml

def GetPaymentAmountXML(currency=None, amount=None):
    if currency is None:
        currency = "GBP"
    if amount is None:
        amount = 50
    return "<paymentAmount><currency>%s</currency><amount>%d</amount></paymentAmount>" % (currency, amount)

def GetBrokeragePaymentXml(payerPartyRef, receiverPartyRef, currency=None, amount=None):
    return Parse("""
        <otherPartyPayment>
            <payerPartyReference href=\"#%s\"/>
            <receiverPartyReference href="#%s"/>
            %s
        </otherPartyPayment>""" % (payerPartyRef, receiverPartyRef, GetPaymentAmountXML(currency, amount)))

def GetPaymentXml(type, payer="partyA", receiver=None, currency=None, amount=50, useHash=True):
    if receiver is None:
        if type == "Novation":
            receiver = "partyC"
        else:
            receiver = "partyB"
    payer = "#" + payer if useHash else payer
    receiver = "#" + receiver if useHash else receiver
    paymentXML = \
        """
        <payment>
            <payerPartyReference href=\"%s\"/>
            <receiverPartyReference href=\"%s\"/>
            %s
            <paymentDate>
                <unadjustedDate>2008-10-13</unadjustedDate>
                <dateAdjustments>
                    <businessDayConvention>MODFOLLOWING</businessDayConvention>
                    <businessCenters>
                        <businessCenter>GBLO</businessCenter>
                    </businessCenters>
                </dateAdjustments>
            </paymentDate>
            <paymentType>%s</paymentType>
        </payment>
        """ % (payer, receiver, GetPaymentAmountXML(currency, amount), type)
    return Parse(paymentXML)

def SetNovation4Way(tradeXml, le, mode = None, tradeTagName = "trade", useHash = True):
    tradeXml = Parse(tradeXml)
    trade = GetNode(tradeXml, tradeTagName)

    old4Way = EvalXPath(tradeXml, "//fpml:novation/fpml:otherRemainingParty")
    if old4Way:
        id = old4Way[0].get("id")
        old4Way[0].getparent().remove(old4Way[0])
        for party in EvalXPath(trade, ".//fpml:party[@id='%s']" % id):
            trade.remove(party)

    if (not old4Way and not mode == False) or mode == True:
        partyRef = "#" + "partyD" if useHash else "partyD"
        tradeXml = ImportFragmentAfter(tradeXml, "//fpml:novation/fpml:remainingParty",
                "<otherRemainingParty href=\"%s\"/>" % partyRef, namespace='fpml')
        tradeXml = ImportFragmentUnder(tradeXml, tradeTagName,
                '<party id="partyD">' +
                '  <partyId>%s</partyId>' % le.bic +
                '  <partyName>%s</partyName>' % le.longName +
                '</party>', namespace='fpml')
    return tradeXml

def SetNovationFee(tradeXml, paymentXml, feeRCPParty=None):
    tradeXml = Parse(tradeXml)
    paymentXml = Parse(paymentXml)
    novation = EvalXPath(tradeXml, '//fpml:novation')[0]
    oldPayment = EvalXPath(novation, 'fpml:payment')
    if oldPayment:
        novation.insert(novation.index(oldPayment[0]), paymentXml)
        novation.remove(oldPayment[0])
    else:
        novation.append(paymentXml)
    if feeRCPParty is not None:
        transfereeXml = '<swFeeTransferee href="%s"/>' % feeRCPParty
        ImportFragmentBefore(novation, '//fpml:novationDate', transfereeXml, namespace='fpml')
    return tradeXml

def SetNovationMidMarketPrice(tradeXml, mmpXml):
    tradeXml = Parse(tradeXml)
    novation = EvalXPath(tradeXml, '//fpml:novation')[0]
    mmpXml = Parse(mmpXml)
    payment =EvalXPath(novation, 'fpml:payment')
    if payment:
        ImportFragmentAfter(novation, '//fpml:payment', mmpXml, namespace='fpml')
    else:
        novation.append(mmpXml)
    return tradeXml

def ToggleNonReliance(tradeXml, nonRelianceXml):
    tradeXml = Parse(tradeXml)
    nonRelianceXml = Parse(nonRelianceXml)
    novation = EvalXPath(tradeXml, '//fpml:novation')[0]
    oldNonReliance = EvalXPath(novation, 'fpml:nonReliance')
    if oldNonReliance:
        novation.remove(oldNonReliance[0])
    else:
        novation.append(nonRelianceXml)
    return tradeXml

def AddGiveUpXML(xml, customerPB="C", dealerPB="C", execDealer=None):
    """ Add give up (prime brokerage) XML to a deal """
    inf = SampleTradeInfo(xml)
    party = lambda which: {'href': inf.getPartyRef(which) }
    if inf.isSWDML:
        from pyapi.mwxml.mwswGiveUp import swGiveUp, swCustomerTransaction, swInterDealerTransaction
        giveUp = swGiveUp(swCustomerTransaction(swCustomer=party('B'), swPrimeBroker=party(customerPB)),
                          swInterDealerTransaction(swExecutingDealer=party('A'), swPrimeBroker=party(dealerPB)))
    else:
        from pyapi.mwxml.mwswbGiveUp import swbGiveUp, swbCustomerTransaction, swbInterDealerTransaction, swbExecutingDealerCustomerTransaction
        giveUp = swbGiveUp(swbCustomerTransaction(swbCustomer=party('B'), swbPrimeBroker=party(customerPB)),
                           swbInterDealerTransaction(swbExecutingDealer=party('A'), swbPrimeBroker=party(dealerPB)))
        if execDealer is not None:
            giveUp.set(swbExecutingDealerCustomerTransaction(party(execDealer)))

    allocsNodes = EvalXPath(inf.xml, '//fpml:' + inf.getTagName('Allocations'))
    if len(allocsNodes):
        parent = allocsNodes[0]
    else:
        parent = EvalXPath(inf.xml, '//fpml:' + inf.getTagName('StructuredTradeDetails'))[0]
    parent.addprevious(Clone(str(giveUp)))
    return Print(inf.xml)

def AddOutsideNovationXML(xml, transferorLE):
    """Add outside novation XML to a deal."""

    inf = SampleTradeInfo(xml).populate()
    return ImportFragmentUnder(xml, 'swExtendedTradeDetails', '''
        <swOutsideNovation>
          <swTransferor>
            <partyId>%s</partyId>
          </swTransferor>
          <transferee href="partyB"/>
          <remainingParty href="partyA"/>
          <novationDate>%s</novationDate>
          <novationTradeDate>%s</novationTradeDate>
        </swOutsideNovation>
''' % (transferorLE, inf.tradeDate, inf.tradeDate), 'swml')


def ReaddressDirectDeal2(xml, bics):
    """Readdress a direct deal"""
    xml = Parse(xml)
    partyElems = EvalXPath(xml, '//fpml:party')
    for partyId, bic in bics:
        for partyElem in partyElems:
            if partyElem.get('id') == partyId:
                partyIdElem = EvalXPath(partyElem, 'fpml:partyId')[0]
                partyIdElem.text = bic
    return xml

def ReaddressDirectDeal(xml, sender, receiver, thirdParty=None, fourthParty=None, fourthPartyLE=None,
                        thirdPartyLE=None, receiverLE=None, senderLE=None, partyHrefs=["partyA", "partyB", "partyC", "partyD"]):
    """Readdress a direct deal (in SWDML) between two, three or 4 parties"""

    # "None" LEs are defaulted to the first LE
    xml = Parse(xml)
    partyXpath = '//fpml:party'
    assert HasNode(xml, partyXpath), 'ReaddressDirectDeal passed a xml with no parties'

    # Some trades (short form) don't have partyName elements. If there
    # are none in the existing doc then we don't want to put any in the
    # replacements
    isShort = HasNode(xml, 'swShortFormTrade') and not HasNode(xml, partyXpath + '/fpml:partyName')
    # Create a list of new party XML nodes to replace the existing ones
    newParties = []
    newParties.append(GetPartyXml(sender, partyHrefs[0], short=isShort, partyLE=senderLE, xml=xml))
    newParties.append(GetPartyXml(receiver, partyHrefs[1], short=isShort, partyLE=receiverLE, xml=xml))

    if thirdParty is not None:
        newParties.append(GetPartyXml(thirdParty, partyHrefs[2], short=isShort, partyLE=thirdPartyLE, xml=xml))
    if fourthParty is not None:
        newParties.append(GetPartyXml(fourthParty, partyHrefs[3], short=isShort, partyLE=fourthPartyLE, xml=xml))
    # Allocations - the splits may be referenced by partyA-Z but we only have partyA and B
    # to use so replace partyC-Z with A or B as appropriate
    if HasNode(xml, 'swAllocations'):

        def getSubstituteLeg(productType):
            zeroIndexProducts = ['Cross Currency Basis Swap', 'Basis Swap', 'CapFloor', 'CDS Index']
            legIndex = 0 if productType in zeroIndexProducts else 1
            streamName = '//fpml:capFloorStream' if productType == 'CapFloor' else '//fpml:swapStream'
            if productType in ['CDS Index']:
                streamName = '//fpml:creditDefaultSwap/fpml:generalTerms'
            streams = EvalXPath(xml, streamName)
            if legIndex < len(streams):
                return streams[legIndex]
            return None

        # Get the fixed leg (or float leg for basis products)
        productType = GetValue(xml, "swProductType")
        leg = getSubstituteLeg(productType)
        if leg is not None:

            ref1, ref2 = ('sellerPartyReference', 'buyerPartyReference') if productType in ['CapFloor', 'CDS Index'] else \
                         ('payerPartyReference', 'receiverPartyReference')

            # Update allocations:
            def ED2PB(party):
                """PB deals are between A and B, with C as intermediary, but allocations are specified between C and B"""
                ed = EvalXPath(xml, '//swml:swExecutingDealer')
                pb = EvalXPath(xml, '//swml:swPrimeBroker')
                return pb[0].get('href') if (ed and pb and ed[0].get('href') == party) else party

            # Replace payerPartyReference in the splits with the value from the leg
            payers = EvalXPath(xml, '//swml:swAllocation//fpml:' + ref1)
            for partyRef in payers:
                partyRef.set('href', ED2PB(EvalXPath(leg, 'fpml:%s' % (ref1 if productType in ['CDS Index'] else 'payerPartyReference'))[0].get('href')))

            # Replace receiverPartyReference in the splits with the value from the leg
            receivers = EvalXPath(xml, '//swml:swAllocation//fpml:' + ref2)
            for partyRef in receivers:
                partyRef.set('href', ED2PB(EvalXPath(leg, 'fpml:%s' % (ref2 if productType in ['CDS Index'] else 'receiverPartyReference'))[0].get('href')))

            # Replace payerPartyReference in the splits with the value from the leg
            payers = EvalXPath(xml, '//swml:swAllocation//fpml:independentAmount//fpml:payerPartyReference')
            for partyRef in payers:
                partyRef.set('href', ED2PB(EvalXPath(leg, '//fpml:independentAmount//fpml:payerPartyReference')[0].get('href')))

            # Replace receiverPartyReference in the splits with the value from the leg
            receivers = EvalXPath(xml, '//swml:swAllocation//fpml:independentAmount//fpml:receiverPartyReference')
            for partyRef in receivers:
                partyRef.set('href', ED2PB(EvalXPath(leg, '//fpml:independentAmount//fpml:receiverPartyReference')[0].get('href')))

            # Remove partyC..Z from partyTradeIdentifiers
            identifiers = EvalXPath(xml, '//fpml:partyTradeIdentifier')
            identifierParent = identifiers[0].getparent()
            for identifier in identifiers:
                href = GetAttribute(identifier, 'partyReference', 'href')
                if 'partyA' not in href and 'partyB' not in href:
                    identifierParent.remove(identifier)

    xml = ReplaceNodes(xml, partyXpath, newParties, namespace='fpml', remove_all_existing=True)

    return xml

def ReaddressPBDeal(deal, execBroker, endUser, primeBroker, **kwargs):
    fourway = True if "pb2eble" in kwargs or "pb2eule" in kwargs else False
    if not fourway:
        if len(EvalXPath(deal, "//swml:swGiveUp")) == 0:
            deal = AddGiveUpXML(deal)
        return ReaddressDirectDeal(deal, execBroker, endUser, primeBroker, None, None, None, kwargs.get("eule", None), kwargs.get("eble", None))
    if len(EvalXPath(deal, "//swml:swGiveUp")) == 0:
        deal = AddGiveUpXML(deal, "D")
    return ReaddressDirectDeal(deal, execBroker, endUser, primeBroker, primeBroker, kwargs.get("pb2eule", None), kwargs.get("pb2eble", None), kwargs.get("eule", None), kwargs.get("eble", None))

class RecXMLInterface(object):
    """Semi-'interface' allowing subclasses to provide acting as containers
    of recipient XML data (to be used by SubmitNewDirectDeal, etc.)

    Subclasses need to define userName and participantId attributes.  """

    def getRecipientXml(self, recipientId, IG=None):
        """Return our RecipientXML"""
        if IG or hasattr(self, 'group'):
            if not IG:
                IG = self.group
            return GetRecipientXml(recipientId, self.participantId, None, groupIds=IG)
        else:
            assert self.userName, 'You must use either IG, group or userName'
            return GetRecipientXml(recipientId, self.participantId, self.userName)


class SessionIsMock(Exception):
    pass


class MockSession(RecXMLInterface):
    """Various functions take APITestSession instances as arguments, but
    sometimes you don't need or want an actual session. A MockSession
    instance can be passed instead.

    It can be passed to various readdressing and submitting functions.
    """

    def __init__(self, participantId, legalEntity, userName=None, group=None):
        self.singleSided = True # Act as a single sided user for use in CompleteXXX
        self.participantId = participantId
        self.legalEntity = legalEntity
        if group:
            self.group = group
        if userName:
            self.userName = userName

    def getALegalEntity(self):
        return self.legalEntity

    def __getattr__(self, attr_name):
        # Called for any attributes/methods not explicitly set.
        raise SessionIsMock()

    def __repr__(self):
        items = [(self.__class__.__name__,)]
        for attr in ['userName', 'legalEntity', 'participantId', 'group']:
            if hasattr(self, attr):
                items.append((attr, getattr(self, attr)))
        return '<%s>' % (' '.join('='.join(i) for i in items))


def ReaddressBrokeredDeal(xml, broker, receiverA, receiverB, receiverC=None, receiverD=None):
    """Readdress a brokered deal (in SWBML) between two or three/four (trilateral clearing) parties"""
    xml = Parse(xml)

    # Find the version and therefor the location of the parties/href style
    partyXpath = '//fpml:trade'
    hash = ''
    swbmlVer = GetAttribute(xml, 'SWBML', 'version')
    if swbmlVer in ['4-0','4-1','4-2','4-4','4-5','4-6','4-9']: # FIXME: other versions?
        partyXpath = '//fpml:FpML'
    elif swbmlVer.startswith('5'):
        partyXpath = '//fpml:dataDocument'

    if swbmlVer in ['1-0','2-0','2-1','3-0','','3-1']:
        hash = '#' # Old versions use a hash in their hrefs
    partyXpath += '/fpml:party'

    # Replace the existing parties:
    # a) From the brokerage header
    swbHeader = EvalXPath(xml, '//swml:swbHeader')[0]
    recipientElements = EvalXPath(xml, '//swml:swbRecipient')

    # Remember the values from the recipient tags before we remove them
    def get_extras(index):
        retval = []
        for tag_name in 'swbTradingBookId', 'swbExecutionMode':
            try:
                value = GetValue(recipientElements[index], tag_name)
                retval.append((tag_name, value))
            except NodeDoesNotExist:
                pass # We may be e.g. Re-addressing a bilateral deal as trilateral
            except IndexError:
                pass
        return retval

    index_party_names = [(0, 'partyA'), (1, 'partyB')]
    if receiverC is not None:
        index_party_names.append((2, 'partyC'))
    if receiverD is not None:
        index_party_names.append((3, 'partyD'))

    new_recipient_tags = [('_%i' % (index + 1), hash + party_name, get_extras(index)) for index, party_name in index_party_names]

    # Remove old recipient tags
    for party in EvalXPath(xml, '//swml:swbRecipient'):
        swbHeader.remove(party)

    # Recreate recipient tags
    for recip_id, href, extra_vals in new_recipient_tags:
        rec_xml = GetswbRecipientXml(recip_id, href, extra_vals)
        xml = ImportFragmentUnder(xml, 'swbHeader', rec_xml, namespace='swml')

    # b) From the trade details

    newParties = [GetPartyXml(broker, 'broker'),
                  GetPartyXml(receiverA, 'partyA'),
                  GetPartyXml(receiverB, 'partyB'),]
    if receiverC is not None:
        newParties.append(GetPartyXml(receiverC, 'partyC'))
    if receiverD is not None:
        newParties.append(GetPartyXml(receiverD, 'partyD'))

    xml = ReplaceNodes(xml, partyXpath, newParties, namespace='fpml', remove_all_existing=False)

    return xml


def MakeNovationCurrencyAmountXml(productType, currency, amount):
    nonRates = [
        "Share Variance Swap",
        "Index Variance Swap",
        "Equity Index Option",
        "Equity Share Option",
        "Equity Index Option Strategy",
        "Equity Share Option Strategy",
        "Equity Index Swap",
        "Equity Share Swap",
        "Index Dividend Swap",
        "Share Dividend Swap", ]
    if productType in nonRates:
        return amount
    return "<currency>%s</currency><amount>%s</amount>" % (currency, amount)


def GetNovationNewPartiesHrefMap(xml, is4Way=False):
    """ Returns novation parties as an OrderedDict of {role: href}. If
    the xml does not contain a novation node, it returns the original
    sender/receiver as well as new hrefs when needed. """
    href_map = GetPartyRoleHrefMap(xml)

    roles = [('transferor', 'sender'),
             ('transferee', 'receiver'),
             ('remainingParty', None)
             ]
    if is4Way:
        roles.append(('otherRemainingParty', None))

    unknown = iter(href_map['unknown']) if 'unknown' in href_map else None
    new_parties = GenerateNewPartyHrefs(href_map)

    new_map = OrderedDict()
    for nov_role, orig_role in roles:
        if nov_role in href_map:
            href = href_map[nov_role]
        elif orig_role in href_map:
            href = href_map[orig_role]
        elif unknown:
            href = unknown.next()
        else:
            href = new_parties.next()
        new_map[nov_role] = href

    new_map['sender'] = href_map.get('novation_sender') or href_map['sender']

    return new_map


#TODO: Finish up support for partial novated amount
def MakeNovationDealXml(inf, partyHrefs, tradeDate, currencies, amounts, partial=False, **kwargs):
    novationAmountPaths = {
        "Share Variance Swap" : "novatedVarianceAmount",
        "Index Variance Swap" : "novatedVarianceAmount",
        "Equity Index Option" : "novatedNumberOfOptions",
        "Equity Share Option" : "novatedNumberOfOptions",
        "Equity Index Option Strategy" : "novatedNumberOfOptions",
        "Equity Share Option Strategy" : "novatedNumberOfOptions",
        "Equity Index Swap" : "swNovatedUnits",
        "Equity Share Swap" : "swNovatedUnits",
        "Index Dividend Swap" : "swNovatedUnits",
        "Share Dividend Swap" : "swNovatedUnits",
    }

    novationAmount2Paths = {
        'Offline Trade Rates' : 'swNovatedAmount',
        'Cross Currency IRS' : 'swNovatedAmount',
        'Cross Currency Basis Swap' : 'swNovatedAmount',
    }

    novationAmountXml = novationAmountPaths.get(inf.productType, "novatedAmount")

    offlineProductTypes = GetValues(inf.xml, "swOfflineProductType")

    productType = inf.productType
    if 'FRA' in offlineProductTypes:
        # swNovatedAmount element not valid for offline product types of Cap, FRA, Floor, Swaption.
        # (p4c 92737, Bug 35991)
        productType = None
    novationAmount2Xml= novationAmount2Paths.get(productType, None)

    novationXml = '<novation>'
    eventId = '<eventId eventIdScheme="http://www.swapswire.com/spec/2001/trade-id-1-0"/>'
    startDate = tradeDate if not 'startDate' in kwargs else kwargs['startDate']
    novationXml = (novationXml + eventId
                   + ''.join('<%s href="%s"/>' % (role, inf.hash + href) for (role, href) in partyHrefs.items())
                   + '<novationDate>%s</novationDate><novationTradeDate>%s</novationTradeDate>' % (startDate, tradeDate))

    for i, amountXml in enumerate([novationAmountXml, novationAmount2Xml]):
        if amountXml is not None:
            novationXml = novationXml + '<' + amountXml + '>'
            if partial and kwargs.get('novated_amount'):
                novationXml = novationXml + MakeNovationCurrencyAmountXml(productType, currencies[i], kwargs.get('novated_amount'))
            else:
                novationXml = novationXml + MakeNovationCurrencyAmountXml(productType, currencies[i], amounts[i])
            novationXml = novationXml + '</' + amountXml + '>'

    if kwargs.get('sw_novated_amount') and productType == 'SingleCurrencyInterestRateSwap':
        novationXml = novationXml + \
            '<swNovatedAmount>%s</swNovatedAmount>' % \
            MakeNovationCurrencyAmountXml(productType, currencies[0], kwargs.get('sw_novated_amount'))

    fullFirstCalculationPeriod = 'true' if not 'fullFirstCalculationPeriod' in kwargs else kwargs['fullFirstCalculationPeriod']

    novationXml = novationXml +'<fullFirstCalculationPeriod>'+ fullFirstCalculationPeriod +'</fullFirstCalculationPeriod><nonReliance/>'
    if partial:
        novationXml = novationXml + '<swPartialNovationIndicator>true</swPartialNovationIndicator>'

    if kwargs.get('copy_premium_to_new_trade'):
        novationXml = novationXml + \
            '<swCopyPremiumToNewTrade>%s</swCopyPremiumToNewTrade>' % \
                kwargs['copy_premium_to_new_trade']

    if kwargs.get('bilateral_clearing_house'):
        novationXml = novationXml + \
            '<swBilateralClearingHouse><partyId>%s</partyId><partyName>DOESNOTMATTER</partyName></swBilateralClearingHouse>' \
            % kwargs['bilateral_clearing_house']

    if kwargs.get('initiatorRole'):
        novationXml += "<swNovationInitiatorReference href='%s'/>" % (inf.hash + partyHrefs[kwargs['initiatorRole']])

    novationXml = novationXml + '</novation>'

    return Parse(novationXml)

def RemoveNovationDeal(xml):
    xml = Parse(xml)
    # if what we are novating is actually a novation remove all novation nodes
    for node in EvalXPath(xml, '//fpml:novation'):
        node.getparent().remove(node)
    return xml


def _GetDefaultNovationPartyHrefs(is4Way):
    partyHrefs = [("transferor", "A"),
                  ("transferee", "B"),
                  ("remainingParty", "C"),]
    if is4Way:
        partyHrefs.append(("otherRemainingParty", "D"))
    partyHrefs = OrderedDict([(role, 'party' + href)
                              for role, href in partyHrefs])
    return partyHrefs

def ReaddressNovationDeal(xml, outgoing, incoming, remaining, newRemaining=None, newRemainingLE=None,
                          isNovationCurrency=False, partial=False, partyHrefs=None, **kwargs):
    # FIXME support partial novations and 4 way (and different version of swdml)
    inf = SampleTradeInfo(xml).populate()

    if not partyHrefs:
        # Old behaviour with hardcoded party hrefs - to be replaced by GetNovationNewPartiesHrefMap()
        partyHrefs = _GetDefaultNovationPartyHrefs(newRemaining)

    if 'sender' in partyHrefs:
        inf.xml = SetAttribute(inf.xml, '//swml:swOriginatorPartyReference',
                               'href', inf.hash + partyHrefs['sender'])
        del partyHrefs['sender']

    amounts = inf.amounts if not partial else map(lambda v: str(int(float(v)/2)), inf.amounts)

    novationXml = MakeNovationDealXml(inf, partyHrefs, inf.tradeDate, inf.currencies, amounts, partial=partial, **kwargs)
    xml, novationXml = _parse_and_fix_ns(xml, novationXml, namespace='fpml')

    xml = RemoveNovationDeal(xml)

    # Put the novation tag in the correct place
    newParent = None

    def IsRatesProduct(productType):
        return productType in ['SingleCurrencyInterestRateSwap', 'FRA', 'CapFloor',
                            'OIS', 'Swaption', 'Cross Currency Basis Swap', 'Offline Trade Rates',
                            'ZC Inflation Swap', 'Single Currency Basis Swap', 'Cross Currency IRS']

    def IsEquitiesProduct(productType):
        return productType in ['Share Variance Swap', 'Index Variance Swap', 'Equity Index Option',
                               'Equity Share Option', 'Equity Index Swap', 'Equity Share Swap']

    for p in ['swAllocations', 'swIndependentAmountPercentage', 'swBackLoadingFlag',
              'swMigrationReference', 'swComplianceElection', 'swStructuredTradeDetails']:
        newParentList = EvalXPath(xml, '//fpml:' + p)
        if IsRatesProduct(inf.productType) and p == 'swBackLoadingFlag':
            continue
        if IsEquitiesProduct(inf.productType) and p == 'swIndependentAmountPercentage':
            continue
        if newParentList:
            newParent = newParentList[0]
            break

    npp = newParent.getparent()
    npp.insert(npp.index(newParent), novationXml)

    if newRemaining:
        if newRemainingLE is None:
            newRemainingLE = next(le.bic for le in remaining.legalEntities if le.bic != remaining.getALegalEntity())
        xml = ReaddressDirectDeal(xml, outgoing, incoming, remaining, remaining, newRemainingLE, partyHrefs=partyHrefs.values())
    else:
        xml = ReaddressDirectDeal(xml, outgoing, incoming, remaining, partyHrefs=partyHrefs.values())
    return xml

def GetNovationRecipientsXml(xml, outgoing, incoming, remaining, is4Way=False, partyHrefs=None, **kwargs):
    if not partyHrefs:
        # Old behaviour with hardcoded party hrefs - to be replaced by GetNovationNewPartiesHrefMap()
        partyHrefs = _GetDefaultNovationPartyHrefs(is4Way)

    def get_rec(party, user):
        if 'group_id_cb' in kwargs and kwargs['group_id_cb'](user):
            return GetRecipientXml(party, user.participantId, None, groupIds=kwargs['group_id_cb'](user))
        else:
            return GetRecipientXml(party, user.participantId, user.userName)
    parties = [get_rec(partyHrefs['transferor'], outgoing),
               get_rec(partyHrefs['transferee'], incoming),
               get_rec(partyHrefs['remainingParty'], remaining),]
    if is4Way:
        parties.append(get_rec(partyHrefs['otherRemainingParty'], remaining))
    return GetRecipientsXml(parties)


def MakeAllocationTradeXml(xml, allocations):
    """ Convert a non-allocated swdml or swbml trade into an allocated trade.
        allocated is an array of dicts, one for each allocation, containing:
        'payerLE', 'receiverLE', 'currency' and 'amount'. These default
        sensibly to partyA/B, deal currency and notional/the number of allocations.
        For brokered deals you must install the broker id before calling this function.
        You may also pass DF reporting info in 'reporting', in which case this must
        be an object that supports toxml, such as mwxml.swAllocationReportingDetails. """

    inf = SampleTradeInfo(xml).populate()
    simpletag = lambda name, value: '<%s>%s</%s>\n' % (name, value, name)
    tag = lambda name, value: simpletag(inf.getTagName(name), value)

    remainingAmount = float(inf.amount)
    brokerTradeId = getattr(inf, 'brokerTradeId', '')
    brokerTradeId = tag('BrokerTradeId', brokerTradeId) if len(brokerTradeId) else ''

    if inf.productType in ('Swaption', 'CDS Index', 'CDS Matrix', 'FRA', 'CapFloor', 'Equity Index Option', 'Equity Share Option'):
        streamRef = ''
        party1, party2 = 'buyer', 'seller'
        if inf.productType == 'CapFloor':
            xpath = '//fpml:capFloorStream/fpml:receiverPartyReference', '//fpml:capFloorStream/fpml:payerPartyReference'
        else:
            xpath = '//fpml:%sPartyReference' % party1, '//fpml:%sPartyReference' % party2
    elif inf.productType == 'Generic Product':
        streamRef = ''
        party1, party2 = 'payer', 'receiver'
        xpath = '//fpml:%sPartyReference' % party1, '//fpml:%sPartyReference' % party2
    else:
        href_leg = 'floatingLeg' if inf.productType == 'Single Currency Basis Swap' else 'fixedLeg'
        streamRef = '<%s href="%s%s"/>\n' % (inf.getTagName('StreamReference'), inf.hash, href_leg)
        party1, party2 = 'payer', 'receiver'
        xpath = ('//fpml:swapStream[@id="%s"]//fpml:%sPartyReference' % (href_leg, party1),
                 '//fpml:swapStream[@id="%s"]//fpml:%sPartyReference' % (href_leg, party2))
        if inf.productType == 'Equity Index Swap':
            href_leg = 'returnLeg'
            streamRef = '<%s href="%s%s"/>\n' % (inf.getTagName('StreamReference'), inf.hash, href_leg)
            xpath = ('//fpml:returnLeg[@legIdentifier="%s"]//fpml:%sPartyReference' % (href_leg, party1),
                     '//fpml:returnLeg[@legIdentifier="%s"]//fpml:%sPartyReference' % (href_leg, party2))
    partyRefs = EvalXPath(xml, xpath[0])[0].get('href'), EvalXPath(xml, xpath[1])[0].get('href')

    unallocatedCount = 0
    if isinstance(allocations, XMLObject):
        allocationsXML = allocations.toxml()
    else:
        allocationsXML = ""
        for alloc in allocations:
            if 'amount' in alloc:
                remainingAmount = remainingAmount - alloc['amount']
            else:
                unallocatedCount = unallocatedCount + 1

        if unallocatedCount > 0:
            remainingAmountPerAllocation = int(remainingAmount / unallocatedCount)

        for alloc in allocations:
            if 'stream' in alloc:
                raise NotImplemented

            if 'amount' in alloc:
                amount = alloc['amount']
            elif unallocatedCount == 1:
                amount = remainingAmount
            else:
                assert unallocatedCount > 1
                amount = remainingAmountPerAllocation
                remainingAmount = remainingAmount - amount
                unallocatedCount = unallocatedCount - 1

            fragment = streamRef

            if inf.productType == 'Generic Product':
                fragment += '<swStreamReference href="partyA"/>\n'

            for who, ref, party in (('payer', partyRefs[0], party1), ('receiver', partyRefs[1], party2)):
                if who+'LE' in alloc:
                    partyBIC = alloc[who+'LE']
                    partyName = alloc[who+'Name'] if who+'Name' in alloc else partyBIC
                    ref = inf.findOrAddParty(partyBIC, partyName)
                fragment += '<%sPartyReference href="%s"/>\n' % (party, ref)

            if inf.productType in ('Equity Index Option', 'Equity Share Option', 'Equity Index Option Strategy', 'Equity Share Option Strategy'):
                fragment += tag('AllocatedNumberOfOptions', int(amount))
            elif inf.productType == 'Equity Index Swap':
                fragment += tag('AllocatedUnits', int(amount))
            else:
                amount = simpletag('amount', '%.2f' % amount)
                currency = simpletag('currency', getattr(alloc, 'currency', inf.currency))
                fragment += simpletag('allocatedNotional', currency + amount)

            if 'tradeId' in alloc:
                fragment += tag('PrivateTradeId', alloc['tradeId'])

            clearing = ''
            if 'cb' in alloc:
                for cb in alloc['cb'] if type(alloc['cb']) is list else [alloc['cb']]:
                    if hasattr(cb, "toxml") and callable(cb.toxml):
                        clearing += cb.toxml()
                    else:
                        clearing += tag('ClearingBroker', simpletag('partyId', cb))

            if 'ns' in alloc:
                for ns in alloc['ns'] if type(alloc['ns']) is list else [alloc['ns']]:
                    if hasattr(ns, "toxml") and callable(ns.toxml):
                        clearing += ns.toxml()
                    else:
                        clearing += tag('NettingString', ns)

            reportInfo = alloc['reporting'].toxml() if 'reporting' in alloc else ''
            allocationsXML += tag('Allocation', fragment + brokerTradeId + clearing + reportInfo)
        allocationsXML = tag('Allocations', allocationsXML)

    inf.xml = RemoveNode(inf.xml, inf.getTagName('Allocations')) # Remove any existing allocations
    inf.xml = RemoveNode(inf.xml, inf.getTagName('BackLoadingFlag')) # Remove <swBackLoadingFlag> which would invalidate content model

    xml = ImportFragmentBefore(inf.xml, inf.getTagName('StructuredTradeDetails'), allocationsXML, namespace='fpml')
    if inf.namespace == 'fpml':
        return xml
    else:
        nss = XPathNamespaces(xml)
        def ResetNamespace(xml, xpath_or_node_name, new_ns):
            node = GetNode(xml, xpath_or_node_name)
            node = ForceNamespace(node, nss[new_ns])
            ReplaceNode(xml, xpath_or_node_name, node, namespace=new_ns)
        ResetNamespace(xml, 'swAllocations', new_ns='swml')
        for swAllocation in GetNodes(xml, 'swAllocation'):
            ResetNamespace(swAllocation, 'currency', new_ns='fpml')
            ResetNamespace(swAllocation, 'amount', new_ns='fpml')
        return xml


def GenerateNewBrokeredDealId():
    """Genarates a new unique broker id."""
    return str(uuid.uuid4())

REVERSE_TAGS = [('receiverPartyReference', 'payerPartyReference'),
                ('buyerPartyReference', 'sellerPartyReference'),
                ('calculationAgentPartyReference', None),
                ('swReportingCounterpartyReference', None),
                ('swPartyReference', None),]
def ReverseDeal(deal, tags=REVERSE_TAGS, limit_to_parent=None):
    """Reverse all @href values of pairs of tags specified in tags argument.
    If second tag is None, simple partyA<->partyB swap is performed on the
    given tag."""
    deal = Clone(deal)
    def get_filtered_elements(tag_name):
        parent_expr = ('//fpml:%s' % limit_to_parent) if limit_to_parent else ''
        ret = EvalXPath(deal, '%s//fpml:%s' % (parent_expr, tag_name))
        return ret

    for r, p in tags:
        r_els = get_filtered_elements(r)
        if p:
            p_els = get_filtered_elements(p)
            for rEl, pEl in zip(r_els, p_els):
                rpr = rEl.get('href')
                ppr = pEl.get('href')
                rEl.set('href', ppr)
                pEl.set('href', rpr)
        else:
            for rEl in r_els:
                reversed_parties = {'partyA': 'partyB',
                                    'partyB': 'partyA',
                                    '#partyA': '#partyB',
                                    '#partyB': '#partyA',}
                rVal = rEl.get('href')
                rEl.set('href', reversed_parties[rVal])
    return deal

def ReverseDealReceiverPayer(deal):
    return ReverseDeal(deal, (('receiverPartyReference', 'payerPartyReference'),))


def GeneratePositionChangeXML(deal,
        amendmentType='Termination', terminationType='Full',
        priceCurrency=None, paymentCurrency=None, iaType=None, iaValue=None,
        effectiveDate=None,
        dcQuantity=None, dcDelta=None, dcPrice=None,
        numberOfUnits=10000, newNumberOfUnits=None, pricePerUnit=1,
        posChangeEntry=None,
        payerPartyReference=None, receiverPartyReference=None):

    from pyapi.mwxml.mwPositionChange import (equityNotional, newEquityNotional,
            pricePerOption, price,future, positionChangeIndependentAmount,
            deltaCross, terminationFee, positionChangeFee,equityPremium, equityOption,
            varianceSwap, equitySwap, equity, PositionChange, paymentAmount)

    _equityOptionNodes = {
        'productNodes': [equity, equityOption],
        'numberOfUnits': 'numberOfOptions',
        'newNumberOfUnits': 'newNumberOfOptions',
        'feeNode': equityPremium,
        'perUnitNode': pricePerOption,
        'effectiveDate': None,
        'price': False,
        'in_paymentCurrency': '//fpml:equityPremium/fpml:paymentAmount/fpml:currency',
        'in_numberOfUnits': '//fpml:numberOfOptions',
        'in_notionalCurrency': None,
        'amendmentTypes': {'Termination': 'Decrease', 'TerminationAmendment': 'DecreaseAmendment'},
        }
    _equityVarianceSwapNodes = {
        'productNodes': [equity, varianceSwap],
        'numberOfUnits': 'vegaNotionalAmount',
        'newNumberOfUnits': 'newVegaNotionalAmount',
        'feeNode': terminationFee,
        'perUnitNode': None,
        'effectiveDate': None,
        'price': False,
        'in_paymentCurrency': '//fpml:varianceAmount/fpml:currency',
        'in_numberOfUnits': '//fpml:vegaNotionalAmount',
        'in_notionalCurrency': None,
        'amendmentTypes': {},
        }
    _equitySwapNodes = {
        'productNodes': [equity, equitySwap],
        'numberOfUnits': 'numberOfUnits',
        'newNumberOfUnits': 'newNumberOfUnits',
        'feeNode': positionChangeFee,
        'perUnitNode': None,
        'effectiveDate': 'product',
        'price': True,
        'in_paymentCurrency': '//fpml:paymentCurrency/fpml:currency',
        'in_numberOfUnits': '//fpml:openUnits',
        'in_notionalCurrency': '//fpml:equity/fpml:currency | //fpml:notionalAmount/fpml:currency',
        'amendmentTypes': {},
        }
    _positionChangeNodesByProduct = {
        ('4-9', 'Equity Share Option'): _equityOptionNodes,
        ('4-9', 'Equity Index Option'): _equityOptionNodes,
        ('4-9', 'Share Variance Swap'): _equityVarianceSwapNodes,
        ('4-9', 'Index Variance Swap'): _equityVarianceSwapNodes,
        ('4-9', 'Equity Share Swap'): _equitySwapNodes,
        ('4-9', 'Equity Index Swap'): _equitySwapNodes,
        }

    deal = Parse(deal)
    version = GetAttribute(deal, '//swml:SWDML | //swml:SWBML', 'version')
    prodType = GetValue(deal, '//swml:swProductType | //swml:swbProductType')

    nodes = _positionChangeNodesByProduct[(version, prodType)]

    if paymentCurrency is None:
        paymentCurrency = GetValue(deal, nodes['in_paymentCurrency'])
    if priceCurrency is None:
        if nodes['in_notionalCurrency']:
            priceCurrency = GetValues(deal, nodes['in_notionalCurrency'])[0]
        else:
            priceCurrency = 'USD'
    if newNumberOfUnits is None:
        newNumberOfUnits = int(float(GetValue(deal, nodes['in_numberOfUnits']))) - int(numberOfUnits)

    bics = sorted(GetValues(deal, '//fpml:party/fpml:partyId'))
    payerBIC = payerPartyReference or bics[0]
    receiverBIC = receiverPartyReference or bics[1]

    if effectiveDate is None:
        startDate = GetValues(deal, '//fpml:effectiveDate//fpml:unadjustedDate | //fpml:tradeDate')[0]
        startDate = datetime.datetime(*(time.strptime(startDate, '%Y-%m-%d')[:6]))
    else:
        startDate = datetime.datetime(*(time.strptime(effectiveDate, '%Y-%m-%d')[:6]))
    tradeDate = (startDate + datetime.timedelta(days=7)).strftime('%Y-%m-%d')

    if 'Termination' not in amendmentType:
        posChangeType = amendmentType
    else:
        posChangeType = terminationType + nodes['amendmentTypes'].get(amendmentType, amendmentType)

    posChangeNode = PositionChange(tradeDate=tradeDate,
                                   positionChangeType=posChangeType)

    productNode = posChangeNode
    for nodeType in nodes['productNodes']:
        node = nodeType()
        productNode.set(node)
        productNode = node

    setattr(productNode, nodes['numberOfUnits'], numberOfUnits)
    setattr(productNode, nodes['newNumberOfUnits'], newNumberOfUnits)

    docsType = ''
    if prodType == 'Equity Index Option':
        docsType = GetValue(deal, '//fpml:documentation/fpml:masterConfirmation/fpml:masterConfirmationType')

    if nodes['effectiveDate'] == 'product':
        productNode.effectiveDate = tradeDate if effectiveDate is None else effectiveDate

    if docsType in ['EquitySpreadOptionAmericasPrivate', 'EquitySpreadOptionAmericasISDA2008', 'EquitySpreadOptionAmericasISDA2009']:
        equityNotionalAmount = 10000
        newEquityNotionalAmount = int(float(GetValue(deal, '//fpml:notional/fpml:amount'))) - equityNotionalAmount
        productNode.set(equityNotional(currency=paymentCurrency,
                                       amount=equityNotionalAmount))
        productNode.set(newEquityNotional(currency=paymentCurrency,
                                          amount=newEquityNotionalAmount))

    if nodes['price']:
        productNode.set(price(currency=priceCurrency, amount=11.0))
        productNode.referencePrice = 14.3
        productNode.referenceFXRate = 1.3

    feeAmount = newNumberOfUnits
    if feeAmount == '0':
        # FullTermination requires a fee for some products (variance) but cannot be zero
        feeAmount = '0.01'

    feeNode = nodes['feeNode'](paymentAmount(currency=paymentCurrency,
                                             amount=feeAmount),
                               payerPartyReference=payerBIC,
                               receiverPartyReference=receiverBIC,
                               paymentDate=tradeDate)
    productNode.set(feeNode)

    if nodes['perUnitNode']:
        perUnitNode = nodes['perUnitNode'](currency=paymentCurrency, amount=pricePerUnit)
        feeNode.set(perUnitNode)

    # Delta cross node: added for Options
    if dcQuantity != None:
        instrumentId = GetValue(deal, '//fpml:instrumentId')
        scheme = GetAttribute(deal, '//fpml:index/fpml:instrumentId', 'instrumentIdScheme')
        productNode.set(deltaCross(
                price(currency=paymentCurrency,
                      amount=dcPrice),
                future(maturity=tradeDate,
                       instrumentId={'text': instrumentId,
                                     'instrumentIdScheme': scheme}),
                sellerPartyReference=payerBIC,
                buyerPartyReference=receiverBIC,
                quantity=dcQuantity))
        if dcDelta != None:
            productNode.deltaCross.delta = dcDelta

    if iaType != None:
        posChangeNode.set(positionChangeIndependentAmount(
                paymentAmount(currency=paymentCurrency,
                              **{iaType: iaValue}),
                payerPartyReference=payerBIC,
                receiverPartyReference=receiverBIC))

    if posChangeEntry != None:
        posChangeNode.pcEntry=posChangeEntry

    return _parse_and_fix_ns(deal, posChangeNode.toxml(), namespace='fpml')[1]


def CreateTradeXml(xml, override):
    """Modify the passed XML by setting the path:value pairs in override"""
    xml = Clone(xml)
    if callable(override):
        xml = override(xml)
    else:
        for k, v in override.iteritems():
            if v is not None:
                xml = SetValue(xml, k, v)
            else:
                xml = RemoveNode(xml, k)
    return xml


class NodeDoesNotExist(ValueError):
    pass

class MultipleNodesReturned(ValueError):
    pass

class XPathEvalError(etree.XPathEvalError):
    def __init__(self, orig_exc, xpath):
        self.message = orig_exc.message
        self.xpath = xpath
    def __str__(self):
        return '%s, xpath: %s' % (self.message, self.xpath)


def _set_old_swml_compatible_namespace(xml, xpath):
    swml_version = xml.xpath('string(/*/@version)')
    if swml_version[:1] in ['1', '2', '3']:
        # FpML 1.x-3.x documents don't use namespaces.
        xpath = xpath.replace('fpml:', '')
        xpath = xpath.replace('swml:', '')
    elif swml_version.startswith('4'):
        # FpML 4.x documents use a single default FpML namespaces.
        xpath = xpath.replace('swml:', 'fpml:')
    return xpath


def EvalXPath(xml, xpath, allow_empty=True, allow_multiple=True):
    """Evaluate an xpath expression using the element as context node"""
    xml = Parse(xml)
    nss = XPathNamespaces(xml)
    xpath = _set_old_swml_compatible_namespace(xml, xpath)
    try:
        nodes = xml.xpath(xpath, namespaces=nss)
        try:
            # different errors for >1 nodes and 0 nodes
            if len(nodes) == 0 and not allow_empty:
                raise NodeDoesNotExist("xpath %s returned no node" % xpath)
            elif len(nodes) > 1 and not allow_multiple:
                raise MultipleNodesReturned("xpath %s returned %s nodes" % (xpath, len(nodes)))
            else:
                return nodes
        except TypeError:
            # result is not a list
            return nodes
    except etree.XPathEvalError as e:
        # Reraise to put xpath in the error message
        raise XPathEvalError(e, xpath)


class XPathNamespaces(dict):
    def __init__(self, xml):
        xml = Parse(xml)
        nsmap = self._collect_nsmap(xml)
        for prefix, ns in nsmap:
            if 'fpml' in ns and 'FpML' in ns:
                self['fpml'] = ns
            elif ns == 'http://www.markitserv.com/swml':
                self['swml'] = ns
            elif 'markitserv' in ns and 'ClearingXML' in ns:
                self['cxml'] = ns
            elif 'markitserv' in ns and 'PublishingXML' in ns:
                self['mwp'] = ns
            elif 'markitserv' in ns and 'matchInfo' in ns:
                self['mi'] = ns
            elif 'dtcc' in ns and 'PublishingXML' in ns:
                self['dtccp'] = ns
            elif prefix:
                self[prefix] = ns

    def _collect_nsmap(self, element):
        nsmap = []
        for child in element:
            nsmap += self._collect_nsmap(child)
        nsmap += element.nsmap.items()
        return nsmap


def _namespace_prefix_to_etree_notation(xml, node_name, nsmap):
    node_name = _set_old_swml_compatible_namespace(xml, node_name)
    if ':' in node_name:
        ns_prefix, node_name = node_name.split(':')
        node_name = '{%s}%s' % (nsmap[ns_prefix], node_name)
    return node_name


def _lxmlCreateNode(xml, xpath):
    nsmap = XPathNamespaces(xml)
    try:
        xpath_to_parent, node_name = xpath.rsplit('/', 1)
        parent = GetNode(xml, xpath_to_parent)
    except ValueError:
        raise NodeDoesNotExist("Could not find parent node for %s" % xpath)
    node_name = _namespace_prefix_to_etree_notation(xml, node_name, nsmap)
    node = parent.makeelement(node_name, nsmap=nsmap)
    parent.append(node)
    return node


def _get_xpath_GetNode(xpath_or_node_name):
    # FIXME: This check is too lax - people are using broken xpath
    # with say [] when any xpath is meant to be full/valid.
    if xpath_or_node_name.isalnum():
        # assuming it's a node_name without namespace prefix
        return 'descendant-or-self::*[local-name()="%s"]' % xpath_or_node_name
    else:
        return xpath_or_node_name


def GetNodes(xml, xpath_or_node_name, allow_empty=True):
    xpath = _get_xpath_GetNode(xpath_or_node_name)
    return EvalXPath(xml, xpath, allow_empty=allow_empty)


def GetNode(xml, xpath_or_node_name):
    xpath = _get_xpath_GetNode(xpath_or_node_name)
    return EvalXPath(xml, xpath, allow_empty=False, allow_multiple=False)[0]


def RemoveNode(xml, xpath_or_node_name):
    xml = Parse(xml)
    try:
        node = GetNode(xml, xpath_or_node_name)
    except NodeDoesNotExist:
        return xml
    node.getparent().remove(node)
    return xml


def ReplaceNodes(xml, xpath_or_node_name, fragments, namespace, remove_all_existing):
    xml = Parse(xml)
    fixed_fragments = []
    for fragment in fragments:
        xml, fragment = _parse_and_fix_ns(xml, fragment, namespace)
        fixed_fragments.append(fragment)
    fragments = fixed_fragments

    existing_nodes = GetNodes(xml, xpath_or_node_name, allow_empty=False)
    parent = existing_nodes[0].getparent()
    for node in existing_nodes:
        assert parent is node.getparent()

    index = parent.index(existing_nodes[0])

    for node in existing_nodes[:len(existing_nodes) if remove_all_existing
                                else len(fragments)]:
        parent.remove(node)

    for fragment in reversed(fragments):
        parent.insert(index, fragment)
    return xml


def ReplaceNode(xml, xpath_or_node_name, fragment, namespace):
    xml, fragment = _parse_and_fix_ns(xml, fragment, namespace)
    node = GetNode(xml, xpath_or_node_name)
    parent = node.getparent()
    parent.replace(node, fragment)
    return xml


def HasNode(xml, xpath_or_node_name):
    try:
        node = GetNode(xml, xpath_or_node_name)
        return True
    except MultipleNodesReturned:
        return True
    except NodeDoesNotExist:
        return False


def _parse_and_fix_ns(xml, fragment, namespace):
    """ Returns xml and fragment as etree objects, with namespaces of
        all nodes in fragment reset to one that matches the xml.

        namespace:
            One of ['fpml', 'swml', '', None]. '' removes any existing
            namespace. None keeps all existing namespaces.
        """
    xml = Parse(xml)
    nss = XPathNamespaces(xml)
    fragment = Parse(fragment)

    if namespace and namespace.isalpha():
        prefix = namespace + ':'
        prefix = _set_old_swml_compatible_namespace(xml, prefix)
        prefix = prefix[:-1]
        if prefix:
            namespace = nss[prefix]
        else:
            namespace = ''

    if namespace is not None:
        fragment = ForceNamespace(fragment, namespace)

    return xml, fragment


def ImportFragmentUnder(xml, xpath_or_node_name, fragment, namespace):
    xml, fragment = _parse_and_fix_ns(xml, fragment, namespace)
    parent = GetNode(xml, xpath_or_node_name)
    parent.append(fragment)
    return xml


def ImportFragmentBefore(xml, xpath_or_node_name, fragment, namespace):
    xml, fragment = _parse_and_fix_ns(xml, fragment, namespace)
    node = GetNodes(xml, xpath_or_node_name, allow_empty=False)[0]
    parent = node.getparent()
    parent.insert(parent.index(node), fragment)
    return xml


def ImportFragmentAfter(xml, xpath_or_node_name, fragment, namespace):
    xml, fragment = _parse_and_fix_ns(xml, fragment, namespace)
    node = GetNodes(xml, xpath_or_node_name, allow_empty=False)[-1]
    parent = node.getparent()
    parent.insert(parent.index(node) + 1, fragment)
    return xml


def GetValue(xml, xpath_or_node_name, **kwargs):
    """ xpath_or_node_name:
            Either
                an xpath expression with namespace prefixes, that points to a node (as opposed to text(), attributes, etc.)
            or
                a node_name without namespace prefix, in which case it's converted to xpath expression .//fpml:node_name
            The node must exist and be unique in the document (or ValueError).
        default:
            NodeDoesNotExist if not set.
        Returns node.text """
    xml = Parse(xml)
    # Have to use kwargs to differentiate between no default and default=None.
    use_default = "default" in kwargs
    default = kwargs.get("default", "")
    try:
        node = GetNode(xml, xpath_or_node_name)
    except NodeDoesNotExist:
        if use_default:
            return default
        else:
            raise
    # return default if node.text is '' or None
    return node.text or default


def GetValues(xml, xpath_or_node_name):
    return [node.text for node in GetNodes(xml, xpath_or_node_name)]


def SetValue(xml, xpath_or_node_name, value):
    """ xpath_or_node_name: same as in GetValue(), but...
        if the node exists
            set node.text = value
        else
            xpath_or_node_name must be an xpath expression of the form xpath_to_parent/node_name (or ValueError)
            xpath_to_parent must point to an existing and unique node (or ValueError)
            create node under parent and set node.text = value

        Returns modified etree object. """
    xml = Parse(xml)
    try:
        node = GetNode(xml, xpath_or_node_name)
    except NodeDoesNotExist:
        node = _lxmlCreateNode(xml, xpath_or_node_name)
    node.text = unicode(value)
    return xml


def SetValues(xml, xpath_or_node_name, value, allow_empty=False):
    xml = Parse(xml)
    for node in GetNodes(xml, xpath_or_node_name, allow_empty=allow_empty):
        node.text = unicode(value)
    return xml


def GetAttribute(xml, xpath_or_node_name, attr):
    xml = Parse(xml)
    node = GetNode(xml, xpath_or_node_name)
    return node.get(attr)


def SetAttribute(xml, xpath_or_node_name, attr, value):
    xml = Parse(xml)
    node = GetNode(xml, xpath_or_node_name)
    node.set(attr, value)
    return xml


def DiffXml(old, new, ignore_namespaces=False):
    """ Returns a string comparison of two xml documents in unidiff style. """
    def tostring(xml):
        xml = Parse(Print(xml), remove_blank_text=True)
        if ignore_namespaces:
            xml = StripNamespaces(xml)
        return Print(xml).splitlines()
    import difflib
    diff_lines = difflib.unified_diff(
            tostring(old), tostring(new),
            fromfile='<old>', tofile='<new>', lineterm='')
    return '\n'.join(diff_lines)


def StripNamespaces(xml):
    xml = Parse(xml)
    xslt = etree.XML("""\
<?xml version="1.0" encoding="UTF-8"?>
<xsl:stylesheet version="1.0" xmlns:xsl="http://www.w3.org/1999/XSL/Transform">
  <xsl:output method="xml" version="1.0" encoding="UTF-8" indent="yes"/>
    <xsl:template match="*">
      <!-- remove element prefix (if any) -->
      <xsl:element name="{local-name()}">
        <!-- process attributes -->
        <xsl:for-each select="@*">
          <!-- remove attribute prefix (if any) -->
          <xsl:attribute name="{local-name()}">
            <xsl:value-of select="."/>
          </xsl:attribute>
        </xsl:for-each>
        <xsl:apply-templates/>
      </xsl:element>
  </xsl:template>
</xsl:stylesheet>""")
    transform = etree.XSLT(xslt)
    return etree.tostring(transform(xml))


def ForceNamespace(xml, namespace):
    if namespace:
        namespace = ' namespace="%s"' % namespace
    else:
        namespace = ''
    xml = Parse(xml)
    xslt = """\
<?xml version="1.0" encoding="UTF-8"?>
<xsl:stylesheet version="1.0" xmlns:xsl="http://www.w3.org/1999/XSL/Transform">
  <xsl:output method="xml" version="1.0" encoding="UTF-8" indent="yes"/>
    <xsl:template match="*">
      <!-- force element prefix -->
      <xsl:element name="{local-name()}" %s>
        <xsl:for-each select="@*">
          <xsl:copy/>
        </xsl:for-each>
        <xsl:apply-templates/>
      </xsl:element>
  </xsl:template>
</xsl:stylesheet>""" % namespace
    transform = etree.XSLT(Parse(xslt))
    return Parse(str(transform(xml)))


def Parse(xml, remove_blank_text=False):
    if etree.iselement(xml):
        return xml
    elif hasattr(xml, 'toxml'):
        xml = xml.toxml()
    parser = etree.XMLParser(remove_blank_text=remove_blank_text)
    return etree.fromstring(xml, parser)


def Clone(xml):
    return Parse(Print(xml, pretty_print=False))


def Print(xml, pretty_print=True):
    """ Pretty-prints the xml into a string. """
    xml = Parse(xml, remove_blank_text=True)
    return etree.tostring(xml, pretty_print=pretty_print)


def SaveXml(xml, file_='debug.xml'):
    import os.path
    print('Writing xml to {}'.format(os.path.abspath(file_)))
    with open(file_, 'w') as f:
        f.write(Print(xml))


# If this file is invoked as a script, run the inbuilt doctests
if __name__ == "__main__":
    import doctest
    doctest.testmod()
