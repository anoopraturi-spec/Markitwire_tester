import sys
sys.path.append('C:\\pycom\\py_srcroot\\pyapi\\test\\api\\reporting')
from rates_gtr import *
from reporting_base import *
from pprint import pprint
from mwtest_libs.mw_csv import *
from mwtest_libs.mw_time import *
from mwtest_libs.mw_type import *
from mwtest_libs.db_ops import *
from pyUtilities.compare_DFReportCSVs import *
from time import *

FAILS = []
GATEWAY_STATES = None

ODRF = Venue('ODRF', 'Rates', 'DTCC GTR', 'ODRF')
ALL_VENUES = [ODRF, DF, JFSA]

# TODO: Maybe a report comparison class
# it could maintain paths to files and results etc.

class RepCompException(Exception):
    pass

class TestReportingBase(RatesReportingBase):
    REPORT_DELAY = 120
    db = 'TST01MSV'
    
    RepGatewayMapping = {'ODRF_RATES':      'GTR_LINK_OWNER.GTR_LINK_QUEUE_OUT',
                         'ODRF_DF_EQ_HI':   'GTR_LINK_OWNER.GTR_EQ_LINK_QUEUE_OUT',
                         'DF_RATES_HI':     'GTR_LINK_OWNER.GTR_RT_DF_HI_QUEUE_OUT',
                         'DF_RATES_STD':    'GTR_LINK_OWNER.GTR_RT_DF_STD_QUEUE_OUT',
                         'DF_EQ_STD':       'GTR_LINK_OWNER.GTR_EQ_DF_STD_QUEUE_OUT',
                         'ODRF_DF_CR_HI':   'GTR_LINK_OWNER.GTR_CR_HI_QUEUE_OUT',
                         'DF_CR_STD':       'GTR_LINK_OWNER.GTR_CR_DF_STD_QUEUE_OUT'}

    sqlGetGatewayStatus = "select decode(source,\'%s\', \'%s\', source) source, decode(SCHEDULE_DISABLED,'Y','False','True') DTCC_enabled" + \
                   " from swapp_owner.gtr_gtw_mgw_schedules where 1=1 " + \
                   "and source in (\'%s\')"
    sqlGet2GatewayStatus = "select decode(source,\'%s\', \'%s\', \'%s\', \'%s\', source) source, decode(SCHEDULE_DISABLED,'Y','False','True') DTCC_enabled" + \
                   " from swapp_owner.gtr_gtw_mgw_schedules where 1=1 " + \
                   "and source in (\'%s\', \'%s\')"

    def getRepGatewayStatus(self, gateway, secGateway=None, show=None):
        if not self.RepGatewayMapping.has_key(gateway):
            raise Exception('Unrecognised gateway: [%s]' % str(gateway))
        if secGateway is not None:
            if not self.RepGatewayMapping.has_key(secGateway):
                raise Exception('Unrecognised second gateway: [%s]' % str(secGateway))
        change_db(self.db)
        if secGateway is None:
            result = executeSQL(self.sqlGetGatewayStatus % (self.RepGatewayMapping[gateway], gateway, self.RepGatewayMapping[gateway]))
            if show: print result
            return str2bool(result[0][1])
        else:
            result = executeSQL(self.sqlGet2GatewayStatus % (self.RepGatewayMapping[gateway], gateway, self.RepGatewayMapping[secGateway], secGateway, self.RepGatewayMapping[gateway], self.RepGatewayMapping[secGateway]))
            if show: print result
            return str2bool(result[0][1]) and str2bool(result[1][1])
        
    def delayForReports(self, delay=REPORT_DELAY, show=True):
        delayFor(delay, show)
        
    def setupLEs(self, setPD=True):
        """ - overriden method - Convert short LE abbreviations into full LE names"""
        for name in self.users.keys():
            user = self.__dict__[name]
            if hasattr(user, 'pd'):
                del user.pd
            if hasattr(user, 'defaultLE'):
                user.bic = user.defaultLE
                if setPD:
                    rt = 'Yes if RCP' if self.isVisible(user.defaultLE) else 'Do Not Report'
                    user.pd = DF_GetPD(rt, location='USA')

    def getReportHistoryCols(self, who):
        """Returns the reporting history columns"""
        return who.GetStaticData(swig_pyapi.SW_SD_CATEGORY_CSV_REPORTING_COLUMNS,
                                             swig_pyapi.SW_SD_TYPE_CSV_REPORTING_COLUMNS).split(',')
        
    def getReportStatus(self, who, appId, basic=False, **kwargs):
        """Return the reporting history of a deal"""
        global HISTORY_COLS
        if HISTORY_COLS is None:
            HISTORY_COLS = self.getReportHistoryCols(who)
        venue = kwargs.get('venue', False)
        qXml = ReportingStatusQuery(deals(tradeId=appId), reportRegime=venue.regime, regulator=venue.regulator, reportVenue=venue.venue)
        hist = who.DealGetReportingStatus(qXml, 0)
        if basic:
            return hist
        hist = hist.split('\n')
        return [l for l in csv.DictReader(hist, HISTORY_COLS)]

    def compareDFReportingDetails(self, who, dealId, **kwargs):
        """Ensure the DF reported detail(s) of a deal matches the expected detail(s)"""
        try:
            # <TODO>: Test Notification baselines
            global FAILS
            global HISTORY_COLS
            baseline = kwargs.get('baseline', '')
            try:
                self.assertEquals(1, os.path.isfile(baseline))
            except AssertionError, ae:
                raise RepCompException('Baseline file not found: [%s]' % str(baseline))
            basepath = os.path.dirname(baseline)
            actual = os.path.join(basepath, '%s_Actual.csv' % getTimestamp(fomrat='%Y-%m-%d_%H-%M-%S'))
            
            # Get all reports
            venues = kwargs.get('venues', DF)
            if type(venues) is not list:
                # More than one venue specified
                venues = [venues]
                print 'venue list found'
            print 'venues', venues
            outHeader = True
            for venue in venues:
                print 'using...', venue
                kwargs['venue'] = venue
                lines = self.getReportStatus(who, dealId, **kwargs)
                # Only write header first time
                writeToCSV(actual, header=HISTORY_COLS, outHeader=outHeader, data=lines, mode='ab+')
                outHeader = None

            global GATEWAY_STATES
            if GATEWAY_STATES is None:
                GATEWAY_STATES = {'ODRFRatesGateway': str(self.getRepGatewayStatus('ODRF_RATES', show=True)),
                               'ODRFEquityGateway': str(self.getRepGatewayStatus('ODRF_DF_EQ_HI', show=True)),
                               'ODRFCreditGateway': str(self.getRepGatewayStatus('ODRF_DF_CR_HI', show=True)),
                               'DFRatesGateway': str(self.getRepGatewayStatus('DF_RATES_HI', 'DF_RATES_STD', show=True)),
                               'DFEquityGateway': str(self.getRepGatewayStatus('ODRF_DF_EQ_HI', 'DF_EQ_STD', show=True)),
                               'DFCreditGateway': str(self.getRepGatewayStatus('ODRF_DF_CR_HI', 'DF_CR_STD', show=True)),
                               'JFSARatesGateway': str(self.getRepGatewayStatus('DF_RATES_HI', 'DF_RATES_STD', show=True)),
                               'ESMARatesGateway': str(self.getRepGatewayStatus('DF_RATES_HI', 'DF_RATES_STD', show=True)),}
            
            compareArgs = {'csv1': baseline,
                           'csv2': actual,
                           'logFile': '%s_ComparisonOutput' % str(getTimestamp(fomrat='%Y-%m-%d_%H-%M-%S'))}
            compareArgs.update(GATEWAY_STATES)
            args = setupDefaultArgs(**compareArgs)
            print 'Report Comparison output: %s' % args.defaultLogFile
            exitCode = startComparison(args)
            try:
                self.assertEqual(0, exitCode)
                print 'Report Comparison passed.'
            except AssertionError, ae:
                print 'Report Comparison Failed with code: %s' % str(exitCode)
                raise RepCompException('Report Comparison Failed with code: %s' % str(exitCode))
        except RepCompException, rce:
            FAILS.append(rce)
            pass

    def outputRepCompFailures(self):
        global FAILS
        if FAILS:
            print '~'*70
            for failure in FAILS:
                print 'Report Comparison Failure: %s' % str(failure)
            print '~'*70
            self.fail(FAILS)
                
    def assertReportingState(self, who, dealId, sequence, venue, **kwargs):
        """Ensure the reported state(s) of a deal matches the expected state(s)"""
        
        lines = self.override_getReportHistory(who, dealId, venue, 'CONF', **kwargs)
        values = map(lambda l: '%s %s %s' % (l['MsgType'], l['TransactionMode'], l['TransactionType']), lines)
        self.assertEqual(values, sequence)
        if not kwargs.get('skipNotifications', False):
            # Wait for the matching reporting status notifications for this event, and
            # verify that they return the same info to the user as the reporting status call
            notifications = []
            for l in lines:
                n = who.waitFor({'dealId': long(l['TradeID']), 'majorVer': long(l['MajorVersion']),
                                 'minorVer': long(l['MinorVersion']), 'newState': swig_pyapi.SWDS_ReportInfo,
                                 'newStateStr': ReportCSVFilter(venue, 'CONF')})
                # Check that the notification data is correct
                notifications.extend([i for i in csv.DictReader([n['newStateStr']], HISTORY_COLS)])
                self.assertNotificationConsistent(who, n, notifications[-1])

            self.assertQueryMatchesNotifications(lines, notifications)
        return lines
    
class override_ReportCSVFilter(set):
    """ Class to filter reports to only those we are interested in, namely:
        Those for the reporting venue we are testing """

    def __init__(self, venue, reportType, reportStatus):
        self.venue = venue
        self.reportType = reportType
        self.reportStatus = reportStatus

    # We only want the requested reports to test reporting eligibility,
    # filter out anything else (failures/acks etc) in case the repo server
    # is running and processing our reported MEVs.
    def __contains__(self, value):
        match = ',%s,%s,%s,%s,' % (self.venue.regime, self.venue.regulator, self.venue.venue, self.reportType)
        if match not in value:
            return False # Different regime, venue or report type
        if ',%s,' % (self.reportStatus) in value:
            return True # Rates/Equities ODRF & DF
        if self.venue.regime == 'ODRF' and self.venue.regulator == 'Credit' and any(str in value for str in ('Sent,','Completed,',',Error,')):
            return True # Credit GTR
        return False
    