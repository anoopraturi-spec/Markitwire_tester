from pyapi.swxml import *
from collections import OrderedDict

def GenerateNewPartyHrefs(hrefs):
    """ Generator to create new unique party hrefs for a trade. """
    import string
    hrefs = sorted(set(hrefs))
    for letter in string.ascii_uppercase[len(hrefs):]:
        if 'party' + letter not in hrefs:
            yield 'party' + letter
            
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
    new_parties = GenerateNewPartyHrefs(href_map['all'])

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