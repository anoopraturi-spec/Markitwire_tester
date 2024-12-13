import os
os.environ['PATH'] = os.environ['PATH'].replace(r'C:\Program Files (x86)\HP\Unified Functional Testing\bin', '')
import swig_pyapi
import mw_xml
from core import msxml
from core.logs import Logger, logged
from core.utils import AutoAssertionError
from pyapi.session import APISession, ERRCODE_2_STR, APIError, DealState
from pyapi.util import PyAPIError, get_last_timed_call, set_last_sw_call

try:
    # Remove log handlers from the RootLogger which are added by pyapi and result in duplicate log messages
    from pyapi.util import getLogger

    getLogger('AutoPython.TestBase').parent.handlers = []
# Prior to pyapi/util.py#215 getLogger did not exist so it throws ImportError
except ImportError:
    pass

from time import time


class APIKeywordSession(APISession):
    """ Modified version of APISession to include the checkCall timeout functionality from APITestSession.

        Also improved notification handling of report info notifications.
    """

    def __init__(self, timeout=100, verbose=False, singleSided=False, iniFile=None):
        self.timeout = timeout

        self.log = Logger.get_logger()

        APISession.__init__(self, verbose=verbose, singleSided=singleSided, iniFile=iniFile)

        self.xpath_lookup = {'linkId': '//swml:linkId',
                             'swReplacedTradeId': '//swml:swReplacedTradeId',
                             'swReplacedByTradeId': '//swml:swReplacedByTradeId',
                             'tradeId': '//swml:tradeId',
                             'NovationConsentId': '//swml:tradeId[@tradeIdScheme="NovationConsentId"]',
                             'swClearingTakeupLinkId': '//swml:swClearingTakeup/swml:swClient/swml:tradeId'
                             }

        self.xpath_clearing = {'packageNamespace57': '//cxml:swTradePackage//cxml:swTradePackageHeader//cxml:swPackageIdentifier//cxml:swIssuer'}
        self.deal_ids = ('dealId', 'brokerId', 'dvh')
        self.swml_ids = ('linkId', 'swReplacedTradeId', 'swReplacedByTradeId', 'tradeId')
        self.info_ids = ('swAllocatedParentTradeId', 'swPrimeBrokerTradeId')
        self.link_ids = self.swml_ids + self.info_ids + tuple(self.xpath_lookup.keys()) + tuple(self.xpath_clearing.keys())
        self.all_ids = self.deal_ids + self.link_ids

        self.report_csv_columns = []

    def Login(self, *args):
        """ Overridden version which gets the report csv columns on login. """

        super(APIKeywordSession, self).Login(*args)

        self.report_csv_columns = self.GetStaticData('REPORTCSVCOLUMNS', 'REPORTCSVCOLUMNS').split(',')

        self.log.info('REPORTCSVCOLUMNS: {s}'.format(s=self.report_csv_columns))

    def checkedCall(self, function, *args, **kwargs):
        """ Adds pyapi timeout to checkedCall.

            Only allow a continuous poll loop for self.timeout.

            This prevents missing notifications from hanging tests.
        """
        last_function, last_time = get_last_timed_call(self, function)
        if last_time is not None and time() - last_time > self.timeout:
            raise PyAPIError('Internal pyapi error: {} loop exceeded timeout ({}s)'.format(last_function, self.timeout))
        try:
            ret = APISession.checkedCall(self, function, *args, **kwargs)
            set_last_sw_call(self, function)
            return ret
        except APIError as ex:
            set_last_sw_call(self, function, ex)
            raise

    def checkedCallImpl(self, function, *args):
        """ Call api function with *args and return the result. """

        name = function.__name__
        
        args = self.convertArgs(args)
        
        result = function(*args)

        self.get_deal_state_result(name, result)

        output, return_code, return_values = self.format_api_call_result(result, name)

        self.log.info('{user}.{name}({args}) returned {output}'.format(user=self.userName.encode('utf-8', 'replace'),
                                                                       name=name,
                                                                       args=', '.join(map(self.formatArg, args)),
                                                                       output=output.encode("utf-8")))

        # If an error code was returned, raise an exception
        if return_code != 0:
            raise APIError(name,
                           [self.formatArg(arg) for arg in args],
                           return_code,
                           return_values,
                           self.GetLastErrorSpecificsEx(),
                           self)
        
        if type(return_values) == list and len(return_values) == 1:
            return return_values[0]
        return return_values

    def get_deal_state_result(self, name, result):
        """ Format the result of a call to SW_DealGetDealState. """

        if name == 'SW_DealGetDealState':
            result[1] = DealState(result[1])

    def format_api_call_result(self, result, name):
        """ Format the return value of the API call. """

        if type(result) != list:
            if type(result) != int or (name in self.NoOutputParamFunctions and result >= 0):
                return '0, {}'.format(str(result)), 0, result
            else:
                return ERRCODE_2_STR.get(result, str(result)), result, None
        else:
            return '', result[0], result[1:]

    @logged()
    def check_notification(self, notification, criteria, match_info_checks=None):
        """ Check whether each item in the check criteria matches the notification. """

        for key, value in criteria.iteritems():
            if key in self.report_csv_columns:
                if notification['newState'] == swig_pyapi.SWDS_ReportInfo:
                    index = self.report_csv_columns.index(key)
                    report_notification_value = notification['newStateStr'].split(',')[index]
                    if report_notification_value != value:
                        return False
                else:
                    return False
            elif notification[key] != value:
                return False
        if match_info_checks:
            if notification['newState'] == swig_pyapi.SWDS_MatchInfo:
                xml = mw_xml.MatchInfoXML(notification['newStateStr'])

                try:
                    xml.check_xml(match_info_checks)
                except AutoAssertionError:
                    return False
            else:
                return False
        return True

    @logged()
    def extra_check_notification(self, notification, criteria):
        """ Process extra notification checks, specified as values to check in XML related to the deal. """

        matches = {}
        mismatches = False
        for key, value in criteria.iteritems():
            if key in self.xpath_lookup:
                xml = mw_xml.SWXML(self.DealGetSWML(swig_pyapi.SWML_RECOMMENDED,
                                                    notification['dvh']))

                xpath = self.xpath_lookup[key]
            elif key in self.xpath_clearing:
                xml = msxml.XML(self.DealGetXML(notification['dvh'],
                                                swig_pyapi.FpML_4_6,
                                                swig_pyapi.SWX_Clearing),namespaces = {'cxml': 'http://www.markitserv.com/2009/ClearingXML-1-0'})
                xpath = self.xpath_clearing[key]

            else:
                xml = msxml.XML(self.DealGetXML(notification['dvh'],
                                                swig_pyapi.SW_DEAL_STATE_INFO_1_0,
                                                swig_pyapi.SWX_DealStateInfo))

                xpath = '//associatedTrade[@name="{key}"]'.format(key=key)

            if value in xml.get_values(xpath):
                matches[key] = value
            else:
                mismatches = True

        return matches, mismatches

    def check_contains_mandatory_criteria(self, criteria):
        """ Check that the notification check criteria includes at least one of the mandatory criteria. """

        message = 'criteria must include one of: {ids}'.format(ids=','.join(self.all_ids))

        assert any(field in criteria for field in self.all_ids), message

    def get_extra_criteria(self, criteria):
        """ If one of link ids is in criteria then copy it to extra_criteria and delete it from criteria. """

        result = {}
        for k in self.link_ids:
            if k in criteria:
                result[k] = criteria[k]
                criteria.pop(k)
        return result

    @logged()
    def waitFor(self, criteria, maxtime=100, timeout=100, match_info_checks=None, **kwargs):
        """ Wait for the notification described, and return it.

            While unrelated deals are left in order in the notifications queue.
        """
        self.check_contains_mandatory_criteria(criteria)

        extra_criteria = self.get_extra_criteria(criteria)

        popped = []
        result = None
        try:
            while not result:
                for notification in self.popNotifications(maxtime, timeout, justOne=True):
                    if self.check_notification(notification, criteria, match_info_checks):
                        matches, mismatches = self.extra_check_notification(notification, extra_criteria)

                        if not mismatches:

                            notification.update(matches)
                            result = notification
                            break
                    popped.append(notification)
        finally:
            self._pushNotifications(popped)

        return result


