"""
base lib for all auto tests

#TODO List
1. MJ Stuff
2. Build a class to hold ReportComparison and MSO failures/Warnings
3. Raise an exception when error or warning detected in MSO string
4. Rewrite auto_CompareRegReportCSVs.py
"""

from pyapi.test.api.reporting.reporting_base import *
from pyapi.swxml import ReverseDeal, Parse, GetValue, EvalXPath
import pyapi.util
import unittest
#from mwtest_libs.mw_csv import *
#from mwtest_libs.mw_time import *
#from mwtest_libs.mw_type import *
#from mwtest_libs.db_ops import *
#from pyUtilities.compare_DFReportCSVs import *
import csv
import datetime
from auto_testbase import *
from auto_csv import writeToCSV, str2bool
from auto_CompareRegReportCSVs import setupDefaultArgs, startComparison
from auto_db import DBCursor
from auto_xml import compareXML

HISTORY_COLS = None
PERMISSION_SET = True
FAILS = []
REPCOMPAREFAILS = []
MSOERRORS = []
MSOWARNINGS = []
MSOXMLCOMPAREFAILS = []

DF = Venue('DF', 'CFTC', 'DTCC SDR', 'DoddFrank')
ESMA = Venue('EMIR', 'ESMA', 'DTCC ETR', 'ESMA')
HKMA = Venue('HKMA', 'HKMA', 'DTCC HKTR', 'HKMA')
JFSA = Venue('JFSA', 'JFSA', 'JTR', 'JFSA')
ASIC = Venue('ASIC', 'ASIC', 'DTCC AUTR', 'ASIC')
MAS = Venue('MAS', 'MAS', 'MASTR', 'MAS')

class RepCompException(Exception):
    pass

class MSOXMLComparisonEx(Exception):
    pass

REP_BASELINE_FILES_PATH = os.path.join(MARKITWIRE_QTP_PATH, 'SupportFiles', 'Reports', 'Reporting_Baseline', '10.0')
MSOXML_BASELINE_FILES_PATH = os.path.join(MARKITWIRE_QTP_PATH, 'SupportFiles', 'MSOXML', 'PyAPI')

class AutoAssertionError(AssertionError):
    def __init__(self, a, b, msg):
        print 'AutoAssertionError raised'
        bInfo  = ' and %s' % (b) if (b is not None) else ''
        super(AutoAssertionError, self).__init__("Assertion failed: %s%s - %s" % (a, bInfo, msg))

def assertEqual(a, b, msg='Are not equal'):
    if not(a == b):
        raise AutoAssertionError(a, b, msg)
    return True

def assertNotEqual(a, b, msg='Are equal'):
    if (a == b):
        raise AutoAssertionError(a, b, msg)
    return True

def assertIsNotNone(a, msg='Is None'):
    if (a == None):
        raise AutoAssertionError(a, None, msg)
    return True

class AutoReportingTestBase(AutoTestBase, ReportingBase):
    REPORT_DELAY = 80

    repActualPath = os.path.join(r'\\lnp6fas001dv01-cifs2\robots\Logs', os.environ['COMPUTERNAME'], 'Reports')
    USIUTIPATH = '//swml:swTradeEventReportingDetails/swml:swReportingRegimeInformation[swml:swJurisdiction='
    PRIORBLOCKPATH = '//swml:swPartyReportingRegimeInformation[swml:swJurisdiction='
    NOVFEEPATH = '//swml:swNovationFeeTradeReportingDetails/swml:swReportingRegimeInformation'

    SW_USIDF = USIUTIPATH + '"DoddFrank"]/swml:swUniqueTransactionId/'
    SW_USIESMA = USIUTIPATH +'"ESMA"]/swml:swUniqueTransactionId/'
    SW_PRIORUSI = PRIORBLOCKPATH +'"DoddFrank"]/swml:swRelatedTradeId[swml:swRelationshipType="PriorUSI"]/'
    SW_BLOCKUSI = PRIORBLOCKPATH +'"DoddFrank"]/swml:swRelatedTradeId[swml:swRelationshipType="BlockUSI"]/'
    SW_PRIORUTI_ES = PRIORBLOCKPATH +'"ESMA"]/swml:swRelatedTradeId[swml:swRelationshipType="PriorUTI"]/'
    SW_BLOCKUTI_ES = PRIORBLOCKPATH +'"ESMA"]/swml:swRelatedTradeId[swml:swRelationshipType="BlockUTI"]/'
    SW_USINOVFEE_DF = NOVFEEPATH +'[swml:swJurisdiction="DoddFrank"]/swml:swUniqueTransactionId/'
    SW_PRIORUSINOVFEE_ESMA = NOVFEEPATH + PRIORBLOCKPATH + '"DoddFrank"]/swml:swRelatedTradeId[swml:swRelationshipType="PriorUSI"]/'
    SW_BLOCKUSINOVFEE = NOVFEEPATH + PRIORBLOCKPATH + '"DoddFrank"]/swml:swRelatedTradeId[swml:swRelationshipType="BlockUSI"]/'

    USIVALUE = 'swTradeId'
    USINAMESPACE = 'swIssuer'

    def setUp(self):
        self.log.debug('auto: AutoReportingTestBase.setUp')
        super(AutoReportingTestBase, self).setUp()
        self.creditFns = CreditFns()
        global FAILS
        global REPCOMPAREFAILS
        global MSOERRORS
        global MSOWARNINGS
        global MSOXMLCOMPAREFAILS

        FAILS = []
        REPCOMPAREFAILS = []
        MSOERRORS = []
        MSOWARNINGS = []
        MSOXMLCOMPAREFAILS = []

    def tearDown(self):
        self.log.debug('auto: AutoReportingTestBase.tearDown')
        self.outputTestFailures()
        super(AutoReportingTestBase, self).tearDown()

    #FIXME: produce a class for assetCLass
    def waitForReportInfoNotification(self, who, criteria, venue, reportType, reportStatus='Completed', \
                                      assetClass=None, transType=None, transMode=None):
        self.log.debug('auto: AutoReportingTestBase.waitForReportInfoNotification')
        #FIXME: Waiting for a Completed notification when in fact we get a Warning notification wastes a lot of time.
        # - Get a notification and see if it is either Completed or Warning.
        # - For purposes of testing the test test_ESMA_AutoMatch generates Warning notifications
        try:
            who.GetMyUserInfo()
            _timeout = who.timeout
            who.timeout = 580
            criteria.update({'newState': swig_pyapi.SWDS_ReportInfo,
                             'newStateStr': ReportCSVFilter(venue, reportType,
                                                            reportStatus=reportStatus,
                                                            assetClass=assetClass,
                                                            transType=transType,
                                                            transMode=transMode)})
            #FIXME: Better logging of function parameters
            self.log.debug('Notification criteria: %s' % (criteria))
            self.log.debug('Venue: %s' % (venue))
            self.log.debug('ReportType: %s' % (reportType))
            self.log.debug('ReportStatus: %s' % (reportStatus))
            self.log.debug('AssetClass: %s' % (assetClass))
            self.log.debug('TransactionType: %s' % (transType))
            self.log.debug('TransactionMode: %s' % (transMode))
            who.waitFor(criteria)
            who.timeout = _timeout
        except PyAPIError, e:
            self.log.error('waitForReportInfoNotification(): %s' % str(e))
            pass

    def delayForReports(self, delay=REPORT_DELAY):
        self.log.debug('auto: delayForReports')
        self.timerCountdown(delay)

    def showReports(self, reports):
        print '--- Reports ---'
        for report in reports:
            print '%s\n' %(report)
        print '---------------'

    def assertDFReports(self, who, dealId, expected, reportType, leFilter=None, facets=None, matchTradeId=False, \
                        cache=False, skipNotifications=False, reportChecks=None, showReports=True, reportStatus=None, \
                        checkMSOforErrors=True):
        self.log.debug('auto: AutoReportingTestBase.assertDFReports')
        return self.assertReports(who, dealId, expected, reportType, leFilter, facets, matchTradeId, cache, DF, \
                                  skipNotifications, reportChecks, showReports, reportStatus, checkMSOforErrors)

    def assertESMAReports(self, who, dealId, expected, reportType, leFilter=None, facets=None, matchTradeId=False, \
                          cache=False, skipNotifications=False, reportChecks=None, showReports=True, reportStatus=None, \
                          checkMSOforErrors=True):
        self.log.debug('auto: AutoReportingTestBase.assertESMAReports')
        return self.assertReports(who, dealId, expected, reportType, leFilter, facets, matchTradeId, cache, ESMA, \
                                  skipNotifications, reportChecks, showReports, reportStatus, checkMSOforErrors)

    def assertJFSAReports(self, who, dealId, expected, reportType, leFilter=None, facets=None, matchTradeId=False, \
                          cache=False, skipNotifications=False, reportChecks=None, showReports=True, reportStatus=None, \
                          checkMSOforErrors=True):
        print 'auto: AutoReportingTestBase.assertJFSAReports'
        return self.assertReports(who, dealId, expected, reportType, leFilter, facets, matchTradeId, cache, JFSA, \
                                  skipNotifications, reportChecks, showReports, reportStatus, checkMSOforErrors)

    def assertHKMAReports(self, who, dealId, expected, reportType, leFilter=None, facets=None, matchTradeId=False, \
                          cache=False, skipNotifications=False, reportChecks=None, showReports=True, reportStatus=None, \
                          checkMSOforErrors=True):
        print 'auto: AutoReportingTestBase.assertHKMAReports'
        return self.assertReports(who, dealId, expected, reportType, leFilter, facets, matchTradeId, cache, HKMA, \
                                  skipNotifications, reportChecks, showReports, reportStatus, checkMSOforErrors)

    def assertASICReports(self, who, dealId, expected, reportType, leFilter=None, facets=None, matchTradeId=False, \
                          cache=False, skipNotifications=False, reportChecks=None, showReports=True, reportStatus=None, \
                          checkMSOforErrors=True):
        print 'auto: AutoReportingTestBase.assertASICReports'
        return self.assertReports(who, dealId, expected, reportType, leFilter, facets, matchTradeId, cache, ASIC, \
                                  skipNotifications, reportChecks, showReports, reportStatus, checkMSOforErrors)

    def assertMASReports(self, who, dealId, expected, reportType, leFilter=None, facets=None, matchTradeId=False, \
                          cache=False, skipNotifications=False, reportChecks=None, showReports=True, reportStatus=None, \
                          checkMSOforErrors=True):
        print 'auto: AutoReportingTestBase.assertMASReports'
        return self.assertReports(who, dealId, expected, reportType, leFilter, facets, matchTradeId, cache, MAS, \
                                  skipNotifications, reportChecks, showReports, reportStatus, checkMSOforErrors)

    def assertReports(self, who, dealId, expected, reportType, leFilter=None, facets=None, matchTradeId=False, \
                      cache=False, venue=DF, skipNotifications=False, reportChecks=None, showReports=True, \
                      reportStatus=None, checkMSOforErrors=True):
        """Ensure the DF reported state(s) of a deal matches the expected state(s)
        Also supports additional report data checks"""
        self.log.debug('auto: AutoReportingTestBase.assertReports')
        lines = self.assertDFReportingState(who, dealId, expected, reportType, leFilter, facets, matchTradeId, cache, venue, skipNotifications, reportStatus)
        if showReports: self.showReports(lines)
        if reportChecks:
            for key in reportChecks.keys():
                actual = map(lambda l: '%s' % (l[key]), lines)
                try:
                    self.assertEqual(actual, reportChecks[key])
                except AssertionError:
                    self.log.error('assertDFReportingState %s failed for %s on deal %s' %
                                   (reportType, who.userName, dealId))
                    raise
        if checkMSOforErrors:
            """Check for MSO Errors"""
            self.log.debug('Checking MSO Reports for Errors & Warnings')
            mso = MSOReport()
            mso.checkMSOForBadReports(dealId)

        return lines

    def assertDFReportingState(self, who, dealId, expected, reportType, leFilter=None, facets=None, matchTradeId=False, cache=False, venue=DF, skipNotifications=False, reportStatus=None):
        """Ensure the DF reported state(s) of a deal matches the expected state(s)"""
        self.log.debug('auto: AutoReportingTestBase.assertDFReportingState')
        global HISTORY_COLS
        lines = self.getReportHistory(who, dealId, venue, reportType, cache=cache, facets=facets, reportStatus=reportStatus)

        # lines is a list of dictionaries, where each dict is a report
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
            self.log.error('assertDFReportingState(): %s failed for %s on deal %s' % (reportType, who.userName, dealId))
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
        self.log.debug('auto: AutoReportingTestBase.assertQueryMatchesNotifications')
        def compare(left, right):
            for k in HISTORY_COLS:
                if cmp(left[k],right[k]):
                    return cmp(left[k],right[k])
            return 0
        if sorted(lines, compare) != sorted(notifications, compare):
            self.log.error(sorted(lines, compare))
            self.log.error(sorted(notifications, compare))
        self.assertEqual(sorted(lines, compare), sorted(notifications, compare))

    def getReportHistoryCols(self, who):
        """Returns the reporting history columns"""
        return who.GetStaticData(swig_pyapi.SW_SD_CATEGORY_CSV_REPORTING_COLUMNS,
                                             swig_pyapi.SW_SD_TYPE_CSV_REPORTING_COLUMNS).split(',')

    def getReportHistory(self, who, appId, venue, reportType, basic=False, cache=False, facets=None, reportStatus=None, filter=True):
        """Return the reporting history of a deal"""
        self.log.debug('auto: AutoReportingTestBase.getReportHistory')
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

        return [l for l in csv.DictReader(lines, HISTORY_COLS)]

    def fileExists(self, file):
        """Check specified file exists"""
        try:
            self.assertTrue(os.path.isfile(file), msg=file)
        except AssertionError, ae:
            #FIXME: Should not be a RepCompException
            raise RepCompException('File not found: [%s]' % str(file))

    def compareESMAReportingDetails(self, who, dealId, **kwargs):
        """Ensure the ESMA reported detail(s) of a deal matches the expected detail(s)"""
        self.log.debug('auto: AutoReportingTestBase.compareESMAReportingDetails')
        kwargs.update({'venues': [ESMA]})
        self.compareReportingDetails(who, dealId, **kwargs)

    def compareMSOReportingXML(self, dealId, expected, actual, regime, reportType, version=1, status='Generated', exceptions='default'):
        """Ensure the ESMA report xml of a deal matches the expected xml(s)"""
        self.log.debug('auto: AutoReportingTestBase.compareMSOReportingXML')

        mso = MSOReport()
        mso.CompareMSOXML(dealId, expected=expected, actual=actual, regime=regime, reportType=reportType, version=version, status=status, exceptions=exceptions)

    def compareDFReportingDetails(self, who, dealId, **kwargs):
        """Ensure the DF reported detail(s) of a deal matches the expected detail(s)"""
        self.log.debug('auto: AutoReportingTestBase.compareDFReportingDetails')
        kwargs.update({'venues': [DF]})
        self.compareReportingDetails(who, dealId, **kwargs)

    def compareHKMAReportingDetails(self, who, dealId, **kwargs):
        """Ensure the ESMA reported detail(s) of a deal matches the expected detail(s)"""
        self.log.debug('auto: AutoReportingTestBase.compareHKMAReportingDetails')
        kwargs.update({'venues': [HKMA]})
        self.compareReportingDetails(who, dealId, **kwargs)

    def compareJFSAReportingDetails(self, who, dealId, **kwargs):
        """Ensure the ESMA reported detail(s) of a deal matches the expected detail(s)"""
        self.log.debug('auto: AutoReportingTestBase.compareJFSAReportingDetails')
        kwargs.update({'venues': [JFSA]})
        self.compareReportingDetails(who, dealId, **kwargs)

    def compareASICReportingDetails(self, who, dealId, **kwargs):
        """Ensure the ESMA reported detail(s) of a deal matches the expected detail(s)"""
        self.log.debug('auto: AutoReportingTestBase.compareASICReportingDetails')
        kwargs.update({'venues': [ASIC]})
        self.compareReportingDetails(who, dealId, **kwargs)

    def compareMASReportingDetails(self, who, dealId, **kwargs):
        """Ensure the ESMA reported detail(s) of a deal matches the expected detail(s)"""
        self.log.debug('auto: AutoReportingTestBase.compareMASReportingDetails')
        kwargs.update({'venues': [MAS]})
        self.compareReportingDetails(who, dealId, **kwargs)

    def compareReportingDetails(self, who, dealId, **kwargs):
        """Ensure the reported detail(s) of a deal matches the expected detail(s)"""
        self.log.debug('auto: AutoReportingTestBase.compareReportingDetails')
        try:
            global REPCOMPAREFAILS
            #FIXME: Test Notification baselines
            """baseline"""
            baseline = kwargs.get('baseline', '')
            self.fileExists(baseline)

            """actual"""
            if not os.path.exists(self.repActualPath):
                os.makedirs(self.repActualPath)
            actual = os.path.join(self.repActualPath, '%s_Actual.csv' % datetime.now().strftime("%d-%m-%Y_%H_%M_%S.%f"))

            # Get all reports
            venues = kwargs.get('venues', None)
            if type(venues) is not list:
                # More than one venue specified
                venues = [venues]
            outHeader = True
            for venue in venues:
                kwargs['venue'] = venue
                self.log.debug('getting report history at: %s' % str(datetime.now()))
                lines = self.getReportHistory(who, dealId, venue, 'All', cache=False, filter=False)
                # Only write header first time
                writeToCSV(actual, header=HISTORY_COLS, outHeader=outHeader, data=lines, mode='ab+')
                outHeader = None

            """gateway status'"""
            repGateways = ReportingGateway()
            repGatewayStates = repGateways.getGatewayStates()

            """report comparison"""
            compareArgs = {'csv1': baseline,
                           'csv2': actual,
                           'logFile': '%s_ComparisonOutput' % datetime.now().strftime("%d-%m-%Y_%H_%M_%S.%f")}
            compareArgs.update(repGatewayStates)
            compareArgs = setupDefaultArgs(**compareArgs)
            self.log.info('Report Comparison output: %s' % compareArgs.defaultLogFile)
            exitCode = startComparison(compareArgs)

            try:
                self.assertEqual(0, exitCode)
                self.log.info('Report Comparison passed.')
            except AssertionError, ae:
                msg = 'Report Comparison Failed with code: %s for file: %s' % (str(exitCode), compareArgs.resultFileHTML)
                #print msg
                raise RepCompException(msg)
        except RepCompException, rce:
            REPCOMPAREFAILS.append(rce)
            pass
        finally:
            if kwargs.get('checkMSOforErrors', True):
                """Check for MSO Errors"""
                self.log.info('Checking MSO Reports for Errors & Warnings')
                mso = MSOReport()
                mso.checkMSOForBadReports(dealId)

    def outputTestFailures(self):
        self.log.debug('auto: AutoReportingTestBase.outputTestFailures')
        global FAILS
        global REPCOMPAREFAILS
        global MSOWARNINGS
        global MSOERRORS
        global MSOXMLCOMPAREFAILS

        if REPCOMPAREFAILS:
            for failure in REPCOMPAREFAILS:
                self.log.error('Report Comparison Failures: %s' % str(failure))
            FAILS.append(REPCOMPAREFAILS)

        if MSOWARNINGS:
            for warnings in MSOWARNINGS:
                self.log.warning('MSO Warning Check found: %s' % str(warnings))

        if MSOERRORS:
            for errors in MSOERRORS:
                self.log.error('MSO Error Check found: %s' % str(errors))
            FAILS.append(MSOERRORS)

        if MSOXMLCOMPAREFAILS:
            for failure in MSOXMLCOMPAREFAILS:
                self.log.error('MSOXML Comparison Failures: %s' % str(failure))
            FAILS.append(MSOXMLCOMPAREFAILS)

        if FAILS:
            self.fail(FAILS)

class CreditFns(object):
    def __init__(self):
        self.log = AutoLogger().getAutoLogger()
        self.log.debug('auto: CreditFns.__init__()')

    def ReverseDealReceiverPayer(self, deal):
        self.log.debug('auto: CreditFns.ReverseDealReceiverPayer()')
        return ReverseDeal(deal, (('receiverPartyReference', 'payerPartyReference'),))

    def ReverseDealBuyerSeller(self, deal):
        self.log.debug('auto: CreditFns.ReverseDealBuyerSeller()')
        return ReverseDeal(deal, (('sellerPartyReference', 'buyerPartyReference'),))

    def ReverseCalcAgent(self, deal):
        self.log.debug('auto: CreditFns.ReverseCalcAgent()')
        return ReverseDeal(deal, (('calculationAgentPartyReference', None),))

    def _generateNotional(self):
        self.log.debug('auto: CreditFns._generateNotional()')
        return str(int(time.strftime('%Y%j%H%M%S')) - 2010000000000) + '.' + str(int(time.time() * 100) % 100)

    def _updateNotional(self, swdml, notional):
        self.log.debug('auto: CreditFns._updateNotional()')
        swdml = Parse(swdml)
        product = GetValue(swdml, 'swProductType')
        if product == 'CDS Index' or product == 'CDS Matrix':
            xpath = '//fpml:protectionTerms/fpml:calculationAmount/fpml:amount'
        else:
            raise ValueError('unhandled product type: %s' % product)

        for node in EvalXPath(swdml, xpath):
            node.text = unicode(notional)
        return swdml

    def _updateNotionalAndSwitchDir(self, swdml, notional):
        self.log.debug('auto: CreditFns._updateNotionalAndSwitchDir()')
        # Original SWDML
        #print Print(swdml)
        # Update Notional
        ret_swdml = self._updateNotional(swdml, notional)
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
        self.log.debug('auto: CreditFns.getMatchResult()')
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
        self.log.debug('survivor: %s' % deal['dealId'])
        self.log.debug('loser: %s' % withdrawn['dealId'])
        return deal['dealId'], withdrawn['dealId']

    def checkMatch(self, who, deal, withdrawn):
        """
        perform some checks on surviving and withdrawn deals
        """
        self.log.debug('auto: CreditFns.checkMatch()')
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
                    assertEqual(GetValue(swml, xpath), expected)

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

class ReportingGateway():
    """
    class for querying reporting gateways
    """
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

    def __init__(self):
        self.log = AutoLogger().getAutoLogger()
        self.gatewayStates = None
        if self.gatewayStates == None:
            self.gatewayStates = self.__returnGatewayStatus()

    def getGatewayStates(self, forceUpdate=False):
        if forceUpdate:
            self.gatewayStates = self.__returnGatewayStatus()
        return self.gatewayStates

    def __getRepGatewayStatus(self, gateway, secGateway=None, show=True):
        if not self.RepGatewayMapping.has_key(gateway):
            raise Exception('Unrecognised gateway: [%s]' % str(gateway))
        if secGateway is not None:
            if not self.RepGatewayMapping.has_key(secGateway):
                raise Exception('Unrecognised second gateway: [%s]' % str(secGateway))

        with DBCursor() as cursor:
            sql = self.sqlGetGatewayStatus % (self.RepGatewayMapping[gateway], gateway, self.RepGatewayMapping[gateway])
            if secGateway is not None:
                sql = self.sqlGet2GatewayStatus % (self.RepGatewayMapping[gateway], gateway, self.RepGatewayMapping[secGateway], secGateway, self.RepGatewayMapping[gateway], self.RepGatewayMapping[secGateway])
            cursor.execute(sql)
            result = cursor.fetchall()
            if show: print result
            return str2bool(result[0][1]) if secGateway is None else str2bool(result[0][1]) and str2bool(result[1][1])

    def __returnGatewayStatus(self):
        self.log.debug('auto: ReportingGateway.returnGatewayStatus')
        return {'ODRFRatesGateway':  str(self.__getRepGatewayStatus('ODRF_RATES')),
                'ODRFEquityGateway': str(self.__getRepGatewayStatus('ODRF_DF_EQ_HI')),
                'ODRFCreditGateway': str(self.__getRepGatewayStatus('ODRF_DF_CR_HI')),
                'DFRatesGateway':    str(self.__getRepGatewayStatus('DF_RATES_HI', 'DF_RATES_STD')),
                'DFEquityGateway':   str(self.__getRepGatewayStatus('ODRF_DF_EQ_HI', 'DF_EQ_STD')),
                'DFCreditGateway':   str(self.__getRepGatewayStatus('ODRF_DF_CR_HI', 'DF_CR_STD')),
                'JFSARatesGateway':  str(self.__getRepGatewayStatus('DF_RATES_HI', 'DF_RATES_STD')),
                'ESMARatesGateway':  str(self.__getRepGatewayStatus('DF_RATES_HI', 'DF_RATES_STD')),}

class MSOReport():
    #FIXME: This sql seems to bring back every error for different Reporting Venues (e.g. JTR, DTCC ETR). We may want to specify specific venues
    sqlGetMSOReports_ErrorOrWarning = """
        SELECT rownum,  rr.application_id ,rr.report_type,To_Char(SUBSTR(xmltype.getClobVal(rrld.detail_data),
        instr(xmltype.getClobVal(rrld.detail_data),'Error'), 800)) XML ,rr.report_to,rr.asset_class,rrl_ws.name
        ,rr.transaction_type FROM swapp_owner.report_requests rr, swapp_owner.report_request_log rrl,
        swapp_owner.report_request_log_details rrld, swref_owner.workflow_statuses ws,
        swref_owner.workflow_statuses rrl_ws WHERE rrl.rr_id = rr.id AND rr.current_ws_id = ws.id
         AND rrl.ws_id = rrl_ws.id
         AND rrl.id = rrld.rrl_id
         AND application_id IN ('%s')
         AND rrl.ws_id IN (SELECT id FROM swref_owner.workflow_statuses WHERE name IN ('%s'))
         ORDER BY rrl.created_date_time
        """

    sqlMSOXML_GetLength = """
        SELECT LENGTH(rrld.detail_data.getclobval())
        FROM swapp_owner.report_requests rr, swapp_owner.report_request_log rrl,
        swapp_owner.report_request_log_details rrld, swref_owner.workflow_statuses ws,
        swref_owner.workflow_statuses rrl_ws,SWAPP_OWNER.message_entity_versions msgentv
        WHERE rrl.rr_id = rr.id
        AND rr.current_ws_id = ws.id
        AND rrl.ws_id = rrl_ws.id
        AND rrl.id = rrld.rrl_id
        AND application_id IN ('%s')
        AND msgentv.id=rr.mev_id
        AND msgentv.major_version_number=%s
        AND report_regime='%s'
        AND report_type='%s'
        AND rrl.ws_id IN (SELECT id FROM swref_owner.workflow_statuses WHERE rrl_ws.name IN ('%s'))
        AND rownum = 1"""

    sqlMSOXML_GetPart = """
        SELECT To_Char(SUBSTR(rrld.detail_data.getclobval(),%s,%s))
        FROM swapp_owner.report_requests rr, swapp_owner.report_request_log rrl,
        swapp_owner.report_request_log_details rrld, swref_owner.workflow_statuses ws,
        swref_owner.workflow_statuses rrl_ws,SWAPP_OWNER.message_entity_versions msgentv
        WHERE rrl.rr_id = rr.id
        AND rr.current_ws_id = ws.id
        AND rrl.ws_id = rrl_ws.id
        AND rrl.id = rrld.rrl_id
        AND application_id IN ('%s')
        AND msgentv.id=rr.mev_id
        AND msgentv.major_version_number=%s
        AND report_regime='%s'
        AND report_type='%s'
        AND rrl.ws_id IN (SELECT id FROM swref_owner.workflow_statuses WHERE rrl_ws.name IN ('%s'))
        AND rownum = 1
        ORDER BY minor_version_number desc"""

    def __init__(self):
        global MARKITWIRE_QTP_PATH
        self.log = AutoLogger().getAutoLogger()
        self.queryResult = None
        self.MSO_XMLExceptions = os.path.join(MARKITWIRE_QTP_PATH, 'SupportFiles', 'XMLCompare', 'MSOXMLCompare_XPathExceptions.txt')

    def checkMSOForBadReports(self, dealId):
        self.checkMSOReportsForErrors(dealId)
        self.checkMSOReportsForWarnings(dealId)

    def checkMSOReportsForErrors(self, dealId):
        global MSOERRORS

        self.log.debug('MSOReport.checkMSOReportsForErrors()')
        self.checkMSOReports(dealId, 'Error')
        for row in self.queryResult:
            if 'Error' in str(row):
                msg = "%s" % (str(row))
                MSOERRORS.append(msg)
            else:
                msg = "Query returned no errors for %s" % (str(dealId))
            self.log.info('MSOReport.checkMSOReportsForErrors: %s' % msg)

    def checkMSOReportsForWarnings(self, dealId):
        global MSOWARNINGS

        self.log.debug('MSOReport.checkMSOReportsForWarnings()')
        self.checkMSOReports(dealId, 'Warning')
        for row in self.queryResult:
            if 'Warning' in str(row):
                msg = "%s" % (str(row))
                MSOWARNINGS.append(msg)
            else:
                msg = "Query returned no warnings for %s" % (str(dealId))
            self.log.info('MSOReport.checkMSOReportsForWarnings: %s' % msg)

    def checkMSOReports(self, dealId, workflowStatus):
        self.log.debug('MSOReport.checkMSOReports()')
        with DBCursor() as cursor:
            try:
                sql = self.sqlGetMSOReports_ErrorOrWarning % (dealId, workflowStatus)
                self.log.debug(sql)
                cursor.execute(sql)
                self.queryResult = cursor.fetchall()
            except Exception, e:
                print e

    def MSOXMLGetLength(self, dealId, version, status, regime, reportType):
        self.log.debug('MSOReport.MSOXMLGetLength()')
        sql = self.sqlMSOXML_GetLength % (dealId, version, regime, reportType, status)
        row = self.ReadFirstRowFromCursor(sql)
        return int(row[0]) if row else None

    def MSOXMLGetPart(self, dealId, version, status, num1, num2, regime, reportType):
        self.log.debug('MSOReport.MSOXMLGetPart()')
        sql = self.sqlMSOXML_GetPart % (num1, num2, dealId, version, regime, reportType, status)
        row = self.ReadFirstRowFromCursor(sql)
        return row[0] if row else None

    def ReadFirstRowFromCursor(self, sql):
        self.log.debug('MSOReport.ReadFirstRowFromCursor()')
        with DBCursor() as cursor:
            try:
                self.log.debug(sql)
                cursor.execute(sql)
                results = cursor.fetchall()
                for row in results:
                    return row
            except TypeError, e:
                return None
            except Exception, e:
                print e

    def GetMSOXML(self, dealId, version, status, filename, regime, reportType):
        self.log.debug('MSOReport.GetMSOXML()')
        xmlLength = self.MSOXMLGetLength(dealId, version, status, regime, reportType)
        assertIsNotNone(xmlLength, msg='GetLength of MSOXML returned None')

        start  = 1
        length = 2000
        result = ''

         # Read in the MSO XML in 2000 character long blocks as it's from a CLOB in the Database
        while start < xmlLength:
            if xmlLength - start < 2000:
                length = xmlLength - start + 1

            ret = self.MSOXMLGetPart(dealId, version, status, start, length, regime, reportType)
            assertIsNotNone(ret, msg='GetPart of MSOXML returned None')
            result += ret

            start += 2000

        with open(filename, "w") as f:
            f.write(result)

    def CompareMSOXML(self, dealId, expected=None, actual=None, regime=None, reportType=None, version=1, status='Generated', exceptions='default'):
        try:
            #FIXME: test_ESMA_Transfer passes in additional sql within regime parameter
            global MSOXMLCOMPAREFAILS
            self.log.debug('MSOReport.CompareMSOXML()')

            assertIsNotNone(expected, msg='parameter [expected] is None')
            assertIsNotNone(actual, msg='parameter [actual] is None')
            assertIsNotNone(regime, msg='parameter [regime] is None')
            assertIsNotNone(reportType, msg='parameter [reportType] is None')

            exceptions = self.MSO_XMLExceptions if exceptions == 'default' else exceptions

            self.log.debug('Expected Result File: %s' % (expected))
            self.log.debug('Actual Result File: %s' % (actual))
            if not os.path.exists(os.path.dirname(actual)):
                os.makedirs(actual)

            self.GetMSOXML(dealId, version, status, actual, regime, reportType)

            result = compareXML(expected, actual, exceptions)
            #FIXME: Include XML differences in Exception Text
            try:
                assertEqual(0, int(result))
                self.log.info('MSOXML Comparison passed.')
            except AssertionError, ae:
                msg = 'MSOXML Comparison Failed with code: %s' % (str(result))
                #print msg
                raise MSOXMLComparisonEx(msg)
        except MSOXMLComparisonEx, xce:
            MSOXMLCOMPAREFAILS.append(xce)
            pass