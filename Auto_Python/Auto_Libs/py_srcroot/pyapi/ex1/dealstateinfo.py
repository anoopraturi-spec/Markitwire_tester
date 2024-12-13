from pyapi.session import DealState
from deal import Deal
from lxml_tools import xml2str
from notifications import Pattern
from notification import Notification
from lxml import objectify


#
# Map from fields in notification to elements in DealStateInfo.
#
notification2DealInfo = {
    'brokerId': None,
    'lh': None,
    'minorVer': None,
    'newStateStr': None,
    'prevDVH': None,
    'side': None,
    'tradeAttrFlags': None,
    'contractState': 'swContractState',
    'dealId': 'tradeId',
    'dvh': 'DealVersionHandle',
    'majorVer': 'swTradeVersionId',
    'newState': 'DealState',
    'privateVer': 'swPrivateDataVersionId',
    'productType': 'productName'
}


def dealInfo2Notification(xml):
    def identity(x):
        return x

    mapping = (("contractState", "swContractState", identity),
               ("dvh", "DealVersionHandle", identity),
               ("newState", "DealState", lambda x: DealState(x)),
               ("dealId", "tradeId", identity),
               ("majorVer", "swTradeVersionId", identity),
               ("productType", "productName", identity),
               ("privateVer", "swPrivateDataVersionId", identity))

    result = {}
    for (output, input, fun) in mapping:
        if hasattr(xml, input):
            result[output] = fun(xml[input])

    return result


class DealStateError(AssertionError):
    def __init__(self, deal, pattern, xml):
        super(DealStateError, self).__init__(
            "Deal %s, expected state: %s, actual state: %s" %
                (deal, pattern, xml))


def assertState(deal, pattern):
    xml = objectify.fromstring(deal.DealGetInfo())

    if not(pattern == dealInfo2Notification(xml.Deal[0])):
        raise DealStateError(deal, pattern, xml2str(xml))

    return deal
