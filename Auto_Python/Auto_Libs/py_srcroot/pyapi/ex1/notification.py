import sys

from pyapi.session import DealState

from pyapi.ex1.deal import Deal
import swig_pyapi
from lxml import objectify
from lxml import etree


def dbg(x):
    print x
    return x


class Notification(dict):
    def __init__(self, session, data=None, *args, **kwargs):
        self.update(data or kwargs)
        if 'newState' in self:
            self['newState'] = DealState(self['newState'])
        self.deal = Deal(
            session,
            self.get("dealId"),
            dvh=self.get("dvh"),
            side=self.get("side"),
            mv=self.get("majorVer"),
            pv=self.get("privateVer"))

    def _getInfo(self):
        return etree.fromstring(
            self.DealGetXML(
                swig_pyapi.SW_DEAL_STATE_INFO_1_0,
                swig_pyapi.SWX_DealStateInfo))

    def _getSwml(self):
        return etree.fromstring(self.DealGetSWML())

    lazyAttrs = {"info": _getInfo, "swml": _getSwml}

    def __getattr__(self, name):
        """Lazily get XML and allow a notification to act as a proxy
        for a deal."""
        if name in self.lazyAttrs:
            v = self.__dict__[name] = self.lazyAttrs[name](self)
            return v
        #
        # Otherwise forward calls onto the deal.
        #
        return getattr(self.deal, name)

    associatedTradeXPath = etree.XPath(
        "/DealStateInfo/Deal/associatedTrades/associatedTrade[@name=$name]")

    def _getAssociatedTrade(self, name):
        """Pull out an id from the DealStateInfo."""
        result = self.associatedTradeXPath(self.info, name=name)
        if len(result) == 0:
            return None
        return int(result[0].text)

    def _getSwAllocatedParentTradeId(self):
        return self._getAssociatedTrade("swAllocatedParentTradeId")

    def _getSwPrimeBrokerTradeId(self):
        return self._getAssociatedTrade("swPrimeBrokerTradeId")

    availableActionsXPath = etree.XPath(
        """/DealStateInfo/Deal[DealVersionHandle = $dvh]
           /availableActions/availableAction/@call""")

    def _getAvailableActions(self):
        """Pull the available actions out of the DealStateInfo."""
        result = self.availableActionsXPath(self.info, dvh=self["dvh"])
        if len(result) == 0:
            return None
        return result

    def xPathAttr(src, path):
        """Decorator to create notification attributes based on XPath
        into SWML"""
        #
        # Use etree.XPath to create a function which pull out the
        # required path.
        #
        def impl(self):
            """The xpath function will return a possibly empty list."""
            xml = getattr(self, src)

            nsmap = {}
            nsmap.update(xml.nsmap)

            for k, v in xml.nsmap.iteritems():
                if v.startswith("http://www.fpml.org"):
                    nsmap["fpml"] = v
                    break

            del nsmap[None]

            result = xml.xpath(path, namespaces=nsmap)

            if len(result) == 0:
                return None
            return int(result[0].text)

        def result(f):
            return impl
        return result

    @xPathAttr("swml", "//linkId")
    def _getLinkId(self):
        pass

    @xPathAttr("swml", "//swReplacedTradeId")
    def _getSwReplacedTradeId(self):
        pass

    @xPathAttr("swml", "//swReplacedByTradeId")
    def _getSwReplacedByTradeId(self):
        pass

    @xPathAttr(
        "swml",
        "//fpml:newTransactionReference/fpml:partyTradeIdentifier/fpml:tradeId")
    def _getNewTransactionReference(self):
        pass

    @xPathAttr(
        "swml",
        "//fpml:oldTransactionReference/fpml:partyTradeIdentifier/fpml:tradeId")
    def _getOldTransactionReference(self):
        pass

    @xPathAttr("swml", "//fpml:novation/fpml:eventId")
    def _getEventId(self):
        pass

    lazyItems = {
        "swAllocatedParentTradeId": _getSwAllocatedParentTradeId,
        "swPrimeBrokerTradeId": _getSwPrimeBrokerTradeId,
        "linkId": _getLinkId,
        "swReplacedTradeId": _getSwReplacedTradeId,
        "swReplacedByTradeId": _getSwReplacedByTradeId,
        "newTransactionReference": _getNewTransactionReference,
        "oldTransactionReference": _getOldTransactionReference,
        "eventId": _getEventId
        }

    #
    # These can change for a given notification depending on what
    # state the deal is now and therefore cannot be cached.
    #
    dynamicItems = {"availableActions": _getAvailableActions}

    def __getitem__(self, key):
        """Initialise various expensive attributes on first use. Or
        pass on to deal in notification."""
        #
        # Try standard look up first.
        #
        try:
            return super(Notification, self).__getitem__(key)
        except KeyError:
            #
            # If that fails try lazy items. If this fails allow the
            # key error escape.
            #
            fun = self.lazyItems.get(key, None)
            if fun is not None:
                v = fun(self)
                if v is not None:
                    self[key] = v
                return v
            else:
                return self.dynamicItems[key](self)

    #
    # Compare the the notifications in a combination of cost
    # order and frequency of use.
    #
    allCriteria = (
        #
        # Built-in notification items.
        #
        "dealId", "brokerId", "side", "newState", "newStateStr",
        "contractState", "majorVer", "minorVer", "privateVer",
        "productType", "tradeAttrFlags",
        #
        # The following are included for completeness but aren't
        # really useful.
        #
        "dvh", "lh", "prevDVH",
        #
        # Criteria from deal state info.
        #
        "swAllocatedParentTradeId", "swPrimeBrokerTradeId", "availableActions",
        #
        # From SWML.
        #
        "linkId", "swReplacedTradeId", "swReplacedByTradeId",
        "newTransactionReference", "oldTransactionReference", "eventId"
        )

    def __eq__(self, rhs):
        """Compare a notification with some criteria."""
        # print "Comparing %s with %s" % (self, rhs)

        for k in self.allCriteria:
            if k not in rhs:
                continue
            v = rhs[k]
            src = self[k]
            #
            # Criteria is a set.
            #
            if isinstance(v, set):
                if src not in v:
                    return False
            #
            # Content of notification is a list - chiefly available actions.
            #
            elif isinstance(src, list):
                if v not in src:
                    return False
            #
            # Plain old values.
            #
            else:
                if src != v:
                    return False

        # print "notification %s matched %s" % (self, rhs)
        return True

    def __ne__(self, rhs):
        return not(self == rhs)
