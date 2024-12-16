""" PyCOM Notification specific code """

from pyapi.util import *
from collections import deque
from lxml import objectify

class PyCOM_APITestSession(APITestSession):
    """ inherited from APITestSession so we can override notification code without relying on dev code """
    def waitForFilter(self, criteria, saved, n):
        """ Filter messages to keep reporting info notifications """
        print "print using PyCOM_APITestSession waitForFilter"
        keep, discarded  = [], []
        for i in saved:
            if i['dealId'] != n['dealId'] or i['newState'] == swig_pyapi.SWDS_ReportInfo:
                keep.append(i)
            else:
                discarded.append(i)
        return keep, discarded

    def waitFor(self, criteria, maxtime=100, timeout=100, **kwargs):
        """Wait for the notification described, and return it.
           You may pass a set() of values to match in critera; the first matching notification will be returned.
           Prior notifications for the deal(s) that you are waiting on that do not match are always discarded,
           while unrelated deals are left in order in the notitifcations queue."""
        print "print using PyCOM_APITestSession waitFor"
        XPATH_MAP = {'NovationConsentId':"//swml:swExtendedTradeDetails/swml:tradeId[@tradeIdScheme='NovationConsentId']" , \
                     'swClearingTakeupLinkId':"//swml:swExtendedTradeDetails/swml:swTradeHeader/swml:swClearingTakeup/swml:swClient/swml:tradeId" , \
                     'packageNamespace57':"//cxml:swTradePackage/cxml:swTradePackageHeader/fpml:packageIdentifier/fpml:issuer" , \
                     #placeholder key :value,\
                    }
        DEAL_IDS = ('dealId', 'brokerId', 'dvh')
        SWML_IDS = ('linkId', 'swReplacedTradeId', 'swReplacedByTradeId', 'tradeId')
        INFO_IDS = ('swAllocatedParentTradeId', 'swPrimeBrokerTradeId')
        CXML_IDS = ('packageNamespace46',)
        LINK_IDS = SWML_IDS + INFO_IDS + tuple(XPATH_MAP.keys())+ CXML_IDS
        ALL_IDS = DEAL_IDS + LINK_IDS 
        assert any(field in criteria for field in ALL_IDS), ('criteria must include one of: %s' % ','.join(ALL_IDS))
        extra_criteria = { k: criteria[k] for k in LINK_IDS if k in criteria}
        criteria = {k: criteria[k] for k in criteria.keys() if k not in LINK_IDS}
        saved = deque()
        while True:
            for n in self.popNotifications(maxtime, timeout, justOne=True):
                def check(key, value):
                    if isinstance(value, set):
                        return n[key] in value
                    return n[key] == value

                mismatches = [key for key, value in criteria.iteritems() if not check(key, value)]
                if not mismatches:
                    # No mismatches so far. Check extra criteria
                    def extra_check(key, value, dest):
                        if not isinstance(value, set):
                            value = {value}
                        if key in CXML_IDS:
                            cxml = self.DealGetXML(n['dvh'], "4.6", swig_pyapi.SWX_Clearing)
                            cxml = objectify.fromstring(cxml)
                            sActualValue = cxml.swTradePackage.swTradePackageHeader.swPackageIdentifier.swIssuer
                            for v in value:
                                if v == str(sActualValue):
                                    return True                            
                        if key in SWML_IDS:
                            swml = self.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, n['dvh'])
                            for v in value:
                                if swml.find('<%s>%s</%s>' % (key, str(v), key)) != -1:
                                    dest[key] = v
                                    return True
                        #Code added to support CeqC E2E testing  -20/08/2013                               
                        if key in XPATH_MAP:
                            #Get the value using Xpath and compare with the actual value
                            if key == 'packageNamespace57':
                                sSWMLxml = self.DealGetXML(n['dvh'], "5.7", swig_pyapi.SWX_Clearing)
                            else:
                                sSWMLxml = self.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, n['dvh'])
                            sXpath=XPATH_MAP[key]
                            sActualVal=swxml.GetValue(sSWMLxml,sXpath)
                            #For loop is not required however to get the value from 'Set' for loop is the workaround.Refer below link for more ref http://stackoverflow.com/questions/59825/how-to-retrieve-an-element-from-a-set-without-removing-it
                            for v in value:
                                if v==sActualVal:
                                    dest[key]=v
                                    return True
                        else:
                            dealInfo = self.DealGetXML(n['dvh'], swig_pyapi.SW_DEAL_STATE_INFO_1_0, swig_pyapi.SWX_DealStateInfo)
                            for v in value:
                                if  dealInfo.find('<associatedTrade name="%s">%s</associatedTrade>' % (key, str(v))) != -1:
                                    dest[key] = v
                                    return True
                        return False
                    matched_extra = {}
                    mismatches = [key for key, value in extra_criteria.iteritems() if not extra_check(key, value, matched_extra)]
                    if not mismatches:
                        # Matched both criteria, return the notification
                        n.update(matched_extra) # Give the caller the extra criteria that matched
                        keep, discarded = self.waitForFilter(criteria, saved, n)
                        self._pushNotifications(keep)
                        if kwargs.get('returnDiscarded'):
                            return n, discarded
                        return n
                saved.appendleft(n)
    
