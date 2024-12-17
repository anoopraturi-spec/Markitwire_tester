import sys
sys.path.append('C:\\pycom\\py_srcroot\\pyapi\\test\\api\\reporting')
from rates_gtr import *
from reporting_base import *
from pyapi.swxml import ReverseDeal, Parse, GetValue, EvalXPath, SetValue
import pyapi.util
from mwtest_libs.mw_csv import *
from mwtest_libs.mw_time import *
from mwtest_libs.mw_type import *
from mwtest_libs.db_ops import *
from pyUtilities.compare_DFReportCSVs import *
import csv
import datetime
from mso_CheckForError import *
import logging
from socket import gethostname
from time import gmtime, strftime

HISTORY_COLS = None
PERMISSION_SET = True
FAILS = []
GATEWAY_STATES = None

MARKITWIRE_QTP_PATH = r"M:\MarkitWire_QTP"
#MARKITWIRE_QTP_PATH = r"C:\Perforce\testing\MarkitWire_QTP"
#MARKITWIRE_QTP_PATH = r"N:\Perforce\testing\MarkitWire_QTP"
REP_BASELINE_FILES_PATH = os.path.join(MARKITWIRE_QTP_PATH, r"SupportFiles\Reports\Reporting_Baseline\10.0")


def GetLatestDVH(session, dealId, major=swig_pyapi.SWS_LATESTVERSION):
    return session.DealGetVersionHandle(dealId, major,
                                        swig_pyapi.SWS_LATESTVERSION,
                                        swig_pyapi.SWS_MYSIDE)

def WaitForDoneThenRelease(session, dealId):
    """Wait for a 'Done' notification, then release deal"""
    dvh = session.waitFor({'dealId':dealId, 'newState':swig_pyapi.SWDS_AffirmedDeal})['dvh']
    return session.DealRelease(dvh, PrivateData())

class RepCompException(Exception):
    pass

def GetPyAPILogger():
    """Get a logger to be used during the tests and format the output"""
    logFormatter = logging.Formatter('%(asctime)s|%(levelname)-3.3s|%(message)s', datefmt='%m/%d/%Y %I:%M:%S %p')
    rootLogger = logging.getLogger()
    rootLogger.setLevel('INFO')
    timeString = strftime("%d-%m-%Y %I.%M.%S %p", gmtime())

    # If can't write to filerc-wyn then write it to the C drive
    try:
        fileHandler = logging.FileHandler("\\\\filerc-wyn\\robots\\Logs\\" + gethostname() + "\\QTPLogs\\" + timeString + "_" + gethostname() + "_PyAPIDebugLog.txt")
    except IOError:
        fileHandler = logging.FileHandler("C:\\Temp\\" + timeString + "_" + gethostname() + "_PyAPIDebugLog.txt")

    fileHandler.setFormatter(logFormatter)
    rootLogger.addHandler(fileHandler)

    # Add a logger which outputs to the console
    consoleHandler = logging.StreamHandler()
    consoleHandler.setFormatter(logFormatter)

    rootLogger.addHandler(consoleHandler)

    return rootLogger

class AutoReportingBase(RatesReportingBase,MSO_CheckErrors):
    log = GetPyAPILogger()

    REPORT_DELAY = 80
    permDefaultDelay = 10
    permSetScript = os.path.join(MARKITWIRE_QTP_PATH, r"TestPermissions\Script\qtp_permissions.py")
    repFileCompareScript = r'C:\PyCOM\qtp\pyUtilities\compare_DFReportCSVs.py'
    repActualPath = os.path.join(r'\\filerc-wyn\robots\Logs', os.environ['COMPUTERNAME'], 'Reports')
    db = MSO_CheckErrors(os.environ.get('SW_UNIT_TEST_DB'))

    #FIXME: produce a class for assetCLass
    def waitForReportInfoNotification(self, who, criteria, venue, reportType, reportStatus='Completed', assetClass=None, transType=None, transMode=None):
        print 'auto: waitForReportInfoNotification'
        print 'checking for reportInfo notifications at: ' + str(datetime.datetime.now())
        try:
            _timeout = who.timeout
            who.timeout = 520
            criteria.update({'newState': swig_pyapi.SWDS_ReportInfo,
                         'newStateStr': ReportCSVFilter(venue, reportType, reportStatus=reportStatus,
                                                            assetClass=assetClass,
                                                            transType=transType,
                                                            transMode=transMode)})
            print criteria, venue, reportType, reportStatus, assetClass, transType, transMode
            who.waitFor(criteria)
            who.timeout = _timeout
        except PyAPIError, e:
            print 'waitForReportInfoNotification: %s' % str(e)
            pass

    def delayForReports(self, delay=REPORT_DELAY):
        print'auto: delayForReports'
        self.timerCountdown(delay)

    def showReports(self, reports):
        print '--- Reports ---'
        for report in reports:
            print '%s\n' %(report)
        print '---------------'

    def setupLEs(self, setPD=True):
        """ - overriden method - Convert short LE abbreviations into full LE names"""
        print 'auto: setupLEs'
        for name in self.users.keys():
            user = self.__dict__[name]
            if hasattr(user, 'pd'):
                del user.pd
            if hasattr(user, 'defaultLE'):
                user.bic = user.defaultLE
                if setPD:
                    rt = 'Yes if RCP' if self.isVisible(user.defaultLE) else 'Do Not Report'
                    user.pd = DF_GetPD(rt, location='USA')

    def isVisible(self, le):
        return True

    def assertESMAReports(self, who, dealId, expected, reportType, leFilter=None, facets=None, matchTradeId=False, cache=False, skipNotifications=False, reportChecks=None, showReports=None, reportStatus=None, checkMSOforErrors=True):
        print 'auto: assertESMAReports'
        return self.assertReports(who, dealId, expected, reportType, leFilter, facets, matchTradeId, cache, ESMA, skipNotifications, reportChecks, showReports, reportStatus, checkMSOforErrors)

    def assertDFReports(self, who, dealId, expected, reportType, leFilter=None, facets=None, matchTradeId=False, cache=False, skipNotifications=False, reportChecks=None, showReports=None, reportStatus=None, checkMSOforErrors=True):
        print 'auto: assertDFReports'
        return self.assertReports(who, dealId, expected, reportType, leFilter, facets, matchTradeId, cache, DF, skipNotifications, reportChecks, showReports, reportStatus, checkMSOforErrors)

    def assertJFSAReports(self, who, dealId, expected, reportType, leFilter=None, facets=None, matchTradeId=False, cache=False, skipNotifications=False, reportChecks=None, showReports=None, reportStatus=None, checkMSOforErrors=True):
        print 'auto: assertJFSAReports'
        return self.assertReports(who, dealId, expected, reportType, leFilter, facets, matchTradeId, cache, JFSA, skipNotifications, reportChecks, showReports, reportStatus, checkMSOforErrors)

    def assertHKMAReports(self, who, dealId, expected, reportType, leFilter=None, facets=None, matchTradeId=False, cache=False, skipNotifications=False, reportChecks=None, showReports=None, reportStatus=None, checkMSOforErrors=True):
        print 'auto: assertJFSAReports'
        return self.assertReports(who, dealId, expected, reportType, leFilter, facets, matchTradeId, cache, HKMA, skipNotifications, reportChecks, showReports, reportStatus, checkMSOforErrors)

    def assertReports(self, who, dealId, expected, reportType, leFilter=None, facets=None, matchTradeId=False, cache=True, venue=DF, skipNotifications=False, reportChecks=None, showReports=None, reportStatus=None, checkMSOforErrors=True):
        """Ensure the DF reported state(s) of a deal matches the expected state(s)
        Also supports additional report data checks"""
        print 'auto: assertReports'
        print 'checking for reports at: ' + str(datetime.datetime.now())
        lines = self.assertDFReportingState(who, dealId, expected, reportType, leFilter, facets, matchTradeId, cache, venue, skipNotifications, reportStatus, checkMSOforErrors)
        if showReports: self.showReports(lines)
        if reportChecks:
            for key in reportChecks.keys():
                actual = map(lambda l: '%s' % (l[key]), lines)
                try:
                    self.assertEqual(actual, reportChecks[key])
                except AssertionError:
                    print "assertDFReportingState ", reportType, " Failed for ", who.userName, "on deal", dealId
                    raise
        if checkMSOforErrors:
            """Check for MSO Errors"""
            self.db.MSOQueryForError(dealId)

        return lines

    def assertDFReportingState(self, who, dealId, expected, reportType, leFilter=None, facets=None, matchTradeId=False, cache=True, venue=DF, skipNotifications=False, reportStatus=None, checkMSOforErrors=True):
        """Ensure the DF reported state(s) of a deal matches the expected state(s)"""
        print 'auto: assertDFReportingState'
        global HISTORY_COLS
        lines = self.getReportHistory(who, dealId, venue, reportType, cache=cache, facets=facets, reportStatus=reportStatus, checkMSOforErrors=checkMSOforErrors)

        # lines is a list of dictionaries, where eah dict is a report
        # Filter reports to those generated by a given user
        if leFilter is None:
            leFilter = (who.bic,)
        def lineFilter(line):
            if (facets is None and line['Facet'] != '') or (facets is not None and line['Facet'] not in facets):
                return False
            else:
                if line['InitiatorLE'] != '':
                    if line['InitiatorLE'] not in leFilter:
                        return False # Voluntary report
                elif line['ReporterLE'] not in leFilter:
                    return False # RCP report
            return not matchTradeId or line['TradeID'] == str(dealId)
        lines = filter(lineFilter, lines)
        actual = map(lambda l: '%s %s' % (l['TransactionMode'], l['TransactionType']), lines)
        try:
            self.assertEqual(actual, self.getDFReportSequence(expected))
        except AssertionError:
            print "assertDFReportingState ", reportType, " Failed for ", who.userName, "on deal", dealId
            raise

        if cache and not skipNotifications:
            # Wait for the matching reporting status notifications for this event, and
            # verify that they return the same info to the user as the reporting status call
            notifications = []
            for l in lines:
                line = []
                while len(line) == 0:
                    n = who.waitFor({'dealId': long(l['TradeID']), 'majorVer': long(l['MajorVersion']),
                                     'minorVer': long(l['MinorVersion']), 'newState': swig_pyapi.SWDS_ReportInfo,
                                     'newStateStr': ReportCSVFilter(venue, reportType, facets, reportStatus)})
                    line = filter(lineFilter, [i for i in csv.DictReader([n['newStateStr']], HISTORY_COLS)])
                # Check that the notification data is correct
                notifications.extend(line)
                self.assertNotificationConsistent(who, n, notifications[-1])
            self.assertQueryMatchesNotifications(lines, notifications)
        return lines

    def assertQueryMatchesNotifications(self, lines, notifications):
        # Notifications can arrive in any order, so sort before comparing
        print 'auto: assertQueryMatchesNotifications'
        def compare(left, right):
            for k in HISTORY_COLS:
                if cmp(left[k],right[k]):
                    return cmp(left[k],right[k])
            return 0
        if sorted(lines, compare) != sorted(notifications, compare):
            print 'error:'
            print sorted(lines, compare)
            print '------------------------:'
            print sorted(notifications, compare)
        self.assertEqual(sorted(lines, compare), sorted(notifications, compare))

    def getReportHistoryCols(self, who):
        """Returns the reporting history columns"""
        return who.GetStaticData(swig_pyapi.SW_SD_CATEGORY_CSV_REPORTING_COLUMNS,
                                             swig_pyapi.SW_SD_TYPE_CSV_REPORTING_COLUMNS).split(',')

    def getReportHistory(self, who, appId, venue, reportType, basic=False, cache=False, facets=None, reportStatus=None, filter=True, checkMSOforErrors=True):
        """Return the reporting history of a deal"""
        print 'auto: getReportHistory'
        global HISTORY_COLS
        if HISTORY_COLS is None:
            HISTORY_COLS = self.getReportHistoryCols(who)

        #key shouldnt need venue, as query doesnt either
        items = [who.userName, str(appId), venue.regime, venue.regulator]
        key = ','.join(items)
        if cache and key in self.report_cache:
            hist = deepcopy(self.report_cache[key])
        else:
            args = {"reportRegime":venue.regime, "regulator":venue.regulator}
            # we should not need the venue for the test
            qXml = ReportingStatusQuery(deals(tradeId=appId), **args)
            hist = who.DealGetReportingStatus(qXml, 0)
            if cache:
                self.report_cache[key] = deepcopy(hist)

        if basic:
            return hist
        hist = hist.split('\n')
        if filter:
            # additionally don't process blank lines
            lines = [l for l in hist if l != '' and l in ReportCSVFilter(venue, reportType, facets, reportStatus)]
        else:
            lines = hist

        """Check for MSO Errors"""
        if checkMSOforErrors:
            self.db.MSOQueryForError(appId)

        return [l for l in csv.DictReader(lines, HISTORY_COLS)]

    def timerCountdown(self, delay):
        print 'auto: timerCountdown',
        for i in range(int(delay), 0, -1):
            print i,
            time.sleep(1)
        print '\n'

    def runPermissionFiles(self, filenames, delay=permDefaultDelay):
        print 'auto: runPermissionFiles'
        assert os.getenv('SW_UNIT_TEST_DB') != None
        for filename in filenames:
            print 'On DB[%s] running Permission File: %s' % (os.getenv('SW_UNIT_TEST_DB'), filename)
            os.system("%s -f %s -d %s" % (self.permSetScript, filename, os.getenv('SW_UNIT_TEST_DB')))

        self.timerCountdown(int(delay))

    def setUp(self):
        print 'auto: setUp'
        global PERMISSION_SET
        if getattr(self, 'permissionFiles', None) and PERMISSION_SET:
            PERMISSION_SET = False
            delay = getattr(self, 'permissionDelay', self.permDefaultDelay)
            self.runPermissionFiles(self.permissionFiles, delay)
        # Automatically log on users
        if getattr(self, 'users', None):
            super(AutoReportingBase, self).setUp()



    def fileExists(self, file):
        """Check specified file exists"""
        try:
            self.assertTrue(os.path.isfile(file), msg=file)
        except AssertionError, ae:
            raise RepCompException('File not found: [%s]' % str(file))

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
        change_db(os.getenv('SW_UNIT_TEST_DB'))
        if secGateway is None:
            result = executeSQL(self.sqlGetGatewayStatus % (self.RepGatewayMapping[gateway], gateway, self.RepGatewayMapping[gateway]))
            if show: print result
            return str2bool(result[0][1])
        else:
            result = executeSQL(self.sqlGet2GatewayStatus % (self.RepGatewayMapping[gateway], gateway, self.RepGatewayMapping[secGateway], secGateway, self.RepGatewayMapping[gateway], self.RepGatewayMapping[secGateway]))
            if show: print result
            return str2bool(result[0][1]) and str2bool(result[1][1])

    def getGatewayStatus(self):
        print 'auto: getGatewayStatus'
        global GATEWAY_STATES
        if GATEWAY_STATES is None:
            GATEWAY_STATES = {
                'ODRFRatesGateway':  str(self.getRepGatewayStatus('ODRF_RATES')),
                'ODRFEquityGateway': str(self.getRepGatewayStatus('ODRF_DF_EQ_HI')),
                'ODRFCreditGateway': str(self.getRepGatewayStatus('ODRF_DF_CR_HI')),
                'DFRatesGateway':    str(self.getRepGatewayStatus('DF_RATES_HI', 'DF_RATES_STD')),
                'DFEquityGateway':   str(self.getRepGatewayStatus('ODRF_DF_EQ_HI', 'DF_EQ_STD')),
                'DFCreditGateway':   str(self.getRepGatewayStatus('ODRF_DF_CR_HI', 'DF_CR_STD')),
                'JFSARatesGateway':  str(self.getRepGatewayStatus('DF_RATES_HI', 'DF_RATES_STD')),
                'ESMARatesGateway':  str(self.getRepGatewayStatus('DF_RATES_HI', 'DF_RATES_STD')),}

    def compareDFReportingDetails(self, who, dealId, **kwargs):
        print 'auto: compareDFReportingDetails'

        kwargs.update({'venues':DF})
        return self.compareReportingDetails(who,dealId,**kwargs)

    def compareESMAReportingDetails(self, who, dealId,**kwargs):
        print 'auto: compareESMAReportingDetails'

        kwargs.update({'venues':ESMA})
        return self.compareReportingDetails(who,dealId,**kwargs)

    def compareJFSAReportingDetails(self, who, dealId, **kwargs):
        print 'auto: compareJFSAReportingDetails'

        kwargs.update({'venues': JFSA})
        return self.compareReportingDetails(who,dealId,**kwargs)

    def compareHKMAReportingDetails(self, who, dealId, **kwargs):
        print 'auto: compareHKMAReportingDetails'

        kwargs.update({'venues': HKMA})
        return self.compareReportingDetails(who,dealId,**kwargs)


    def compareReportingDetails(self, who, dealId,**kwargs):
        """Ensure the ESMA reported detail(s) of a deal matches the expected detail(s)"""
        #TODO: Create generic function that can be called specifically for ESMA regime
        print 'auto: compareReportingDetails'
        try:
            # <TODO>: Test Notification baselines
            global FAILS
            global HISTORY_COLS

            """mso checks"""
            checkMSOforErrors = kwargs.get('checkMSOforErrors', False)

            """baseline"""
            baseline = kwargs.get('baseline', '')
            self.fileExists(baseline)

            """actual"""
            actual = os.path.join(self.repActualPath, '%s_Actual.csv' % datetime.datetime.now().strftime("%d-%m-%Y_%H_%M_%S.%f"))

            # Get all reports
            venues = kwargs.get('venues', '')
            print venues
            if type(venues) is not list:
                # More than one venue specified
                venues = [venues]
            outHeader = True
            for venue in venues:
                kwargs['venue'] = venue
                print 'getting report history at: ' + str(datetime.datetime.now())
                lines = self.getReportHistory(who, dealId, venue, 'All', cache=False, filter=False, checkMSOforErrors=checkMSOforErrors)
                # Only write header first time
                writeToCSV(actual, header=HISTORY_COLS, outHeader=outHeader, data=lines, mode='ab+')
                outHeader = None

            """gateway status'"""
            self.getGatewayStatus()

            """report comparison"""
            compareArgs = {'csv1': baseline,
                           'csv2': actual,
                           'logFile': '%s_ComparisonOutput' % datetime.datetime.now().strftime("%d-%m-%Y_%H_%M_%S.%f")}
            compareArgs.update(GATEWAY_STATES)
            compareArgs = setupDefaultArgs(**compareArgs)
            print 'Report Comparison output: %s' % compareArgs.defaultLogFile
            exitCode = startComparison(compareArgs)

            try:
                self.assertEqual(0, exitCode)
                print 'Report Comparison passed.'
            except AssertionError, ae:
                msg = 'Report Comparison Failed with code: %s for file: %s' % (str(exitCode), compareArgs.defaultLogFile)
                #print msg
                raise RepCompException(msg)
        except RepCompException, rce:
            FAILS.append(rce)
            pass



    def outputRepCompFailures(self):
        global FAILS
        global MSOERRORS
        global MSOWARNINGS

        failed = False

        if MSOWARNINGS:
            print '*'*70
            for warnings in MSOWARNINGS:
                print "MSO Checks for Warnings found: %s" % str(warnings)
            print '*'*70

        if FAILS:
            print '*'*70
            for failure in FAILS:
                print 'Failures in report comparisons: %s' % str(failure)
            print '*'*70
            failed=True

        if MSOERRORS:
            print '*'*70
            for errors in MSOERRORS:
                print 'MSO errors: %s' % str(errors)
            print '*'*70
            failed=True
            FAILS.append(MSOERRORS)

        if failed:
            self.fail(FAILS)




class CreditAutoReportingBase(AutoReportingBase):
    def ReverseDealReceiverPayer(self, deal):
        return ReverseDeal(deal, (('receiverPartyReference', 'payerPartyReference'),))

    def ReverseDealBuyerSeller(self, deal):
        return ReverseDeal(deal, (('sellerPartyReference', 'buyerPartyReference'),))

    def ReverseCalcAgent(self, deal):
        return ReverseDeal(deal, (('calculationAgentPartyReference', None),))

    def _generateNotional(self):
        return str(int(time.strftime('%Y%j%H%M%S')) - 2010000000000) + '.' + str(int(time.time() * 100) % 100)

    def setTradeDateToToday(self, deal):
        return SetValue(deal, '//fpml:tradeHeader/fpml:tradeDate', datetime.date.today())

    def _updateNotional(self, swdml, notional, todayTradeDate=False):
        swdml = Parse(swdml)
        product = GetValue(swdml, 'swProductType')
        if product == 'CDS Index' or product == 'CDS Matrix':
            xpath = '//fpml:protectionTerms/fpml:calculationAmount/fpml:amount'
        else:
            raise ValueError('unhandled product type: %s' % product)

        for node in EvalXPath(swdml, xpath):
            node.text = unicode(notional)

        if todayTradeDate:
            swdml = self.setTradeDateToToday(swdml)

        return swdml

    def _updateNotionalAndSwitchDir(self, swdml, notional, todayTradeDate=False):
        # Original SWDML
        #print Print(swdml)
        # Update Notional
        ret_swdml = self._updateNotional(swdml, notional, todayTradeDate)
        #print Print(ret_swdml)

        # Switch payer/receiver
        ret_swdml = self.ReverseDealReceiverPayer(ret_swdml)
        #print Print(ret_swdml)

        # Switch seller/buyer
        ret_swdml = self.ReverseDealBuyerSeller(ret_swdml)

        # Switch CalculationAgent
        ret_swdml = self.ReverseCalcAgent(ret_swdml)

        #print Print(ret_swdml)
        return ret_swdml

    def getMatchResult(self, deal_a_info, deal_b_info):
        """
        return tuple of surviving and withdrawn deal ids
        """
        deal = {}
        withdrawn = {}
        ignore, ignore, deal_a = (deal_a_info)
        ignore, ignore, deal_b = (deal_b_info)
        for who, role, candidate in (deal_a_info), deal_b_info:
            n = who.waitFor({'dealId':set((deal_a['dealId'], deal_b['dealId'])),
                             'contractState':'New-Match', 'newState':swig_pyapi.SWDS_DealUpdated, 'newStateStr':'Released'})
            deal['dealId'] = n['dealId']
            deal['majorVer'] = n['majorVer']
            deal[role] = n['dvh']
            if deal['dealId'] != candidate['dealId']:
                withdrawn['dealId'] = candidate['dealId']
        print 'survivor: ', deal
        print 'loser: ', withdrawn
        return deal['dealId'], withdrawn['dealId']

    def checkMatch(self, who, deal, withdrawn):
        """
        perform some checks on surviving and withdrawn deals
        """
        survivingChecks = (('//swml:swPrivateData/swml:swPrivateBookingState', 'Released'),
                           ('//swml:swHeader/swml:swTradeStatus', 'New-Match'),
                           ('//swml:swHeader/swml:swTradeVersionId', '1'),
                           ('//swml:swHeader/swml:swReplacedTradeId', str(withdrawn['dealId'])),)
        withdrawnChecks = (('//swml:swPrivateData/swml:swPrivateBookingState', 'Withdrawn'),
                           ('//swml:swHeader/swml:swTradeStatus', 'New-Match'),
                           ('//swml:swHeader/swml:swTradeVersionId', '1'),)

        for user in who:
            for adeal in (deal, withdrawn):
                adeal['dvh'] = user.DealGetVersionHandle(adeal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
                swml = user.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, adeal['dvh'])
                xmlChecks = survivingChecks if adeal['dealId'] == deal['dealId'] else withdrawnChecks
                for xpath, expected in xmlChecks:
                    self.assertEqual(GetValue(swml, xpath), expected)

class ReportCSVFilter(set):
    """ Class to filter reports to only those we are interested in, namely:
        Those for the reporting venue we are testing """

    def __init__(self, venue, reportType, facets=None, reportStatus=None, assetClass=None, repMsgType='', transType=None, transMode=None):
        self.venue = venue
        self.reportType = reportType
        self.facets = facets
        self.reportStatus = ',%s,' %(reportStatus if reportStatus else 'Requested')
        self.assetClass = assetClass
        self.repMsgType = repMsgType
        self.transType = transType
        self.transMode = transMode

    # We only want the requested reports to test reporting eligibility,
    # filter out anything else (failures/acks etc) in case the repo server
    # is running and processing our reported MEVs.
    def __contains__(self, value):
        matched = False
        # special case for HKMA. the venue.venue can be either 'HKMA DIRECT' or 'DTCC HKTR'
        # so we match on only the regime, regulator and reportType instead
        if self.venue.regime == "HKMA":
            match1 = ',%s,%s,' % (self.venue.regime, self.venue.regulator)
            match2 = ',%s,' % (self.reportType)
            matched = (match1 in value) and (match2 in value)
        elif self.transMode is not None:
            match = ',%s,%s,%s,%s,%s,%s,%s,%s' % (self.venue.regime, self.venue.regulator, self.venue.venue, self.reportType, self.assetClass, self.repMsgType, self.transType, self.transMode)
            matched = match in value
        else:
            match = ',%s,%s,%s,%s,' % (self.venue.regime, self.venue.regulator, self.venue.venue, self.reportType)
            matched = match in value
        if not matched:
            return False # Different regime, venue or report type
        if (self.facets and not any((',%s,' % facet) in value for facet in self.facets)) or (not self.facets and any((',%s,' % facet) in value for facet in ['Beta', 'Gamma'])):
            return False
        if self.reportStatus in value:
            return True
        if self.venue.regime == 'ODRF' and self.venue.regulator == 'Credit' and any(str in value for str in ('Sent,','Completed,',',Error,')):
            return True # Credit GTR
        return False

def PickupAndAffirm(receiver, dealId, cState, sender = None):
    """Wait for, then Pickup and Affirm a deal with no changes"""
    dvh = receiver.waitFor({'dealId':dealId, 'contractState':cState, 'newState':swig_pyapi.SWDS_PendingDirectDealWithMe})['dvh']

    dvh = receiver.DealPickup(dvh, receiver.pd)

    if sender:
        sender.waitFor({'dealId': dealId, 'contractState': cState, 'newStateStr': 'Pending'})

    dvh = receiver.DealAffirm(dvh, '', receiver.pd, '')
    return dvh

