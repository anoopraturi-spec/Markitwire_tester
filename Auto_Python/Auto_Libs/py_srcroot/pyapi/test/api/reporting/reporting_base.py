"""Utilities for testing reporting eligibility."""

from pyapi.util import *
from pyapi.swxml import (PrivateData, ImportFragmentAfter, HasNode, GetNode, RemoveNode, Parse, Print,
                         GetPaymentXml, SetNovationFee, ReverseDeal, GetValue, SetValue, SetValues, SampleTradeInfo,
                         SetNovationMidMarketPrice)
from pyapi.deal import CompleteDirectDeal, CompleteAmendment, CompleteNovationDeal, CompletePrimeBrokeredDeal
from pyapi.deal import CompleteAmendToPrimeBrokered, CompleteBilateralClearingDeal, CompleteExit, CompleteCancellation
from pyapi.deal import CompletePositionChange
from pyapi.mwxml.mwPrivateData import swFeeDFReporting, swPriorDFReporting, swESMAReporting, swPriorESMAReporting, swHKMAReporting, swPriorHKMAReporting, swJFSAReporting, swPriorJFSAReporting
from pyapi.mwxml.mwSCML import *
from pyapi.mwxml.mwSinkUpdate import *
from pyapi.mwxml.mwswTradeEventReportingDetails import *
from pyapi.mwxml.mwReportingStatusQuery import *
from pyapi.mwxml.mwadditionalPayment import *
from pyapi.mwxml.mwswBusinessConductDetails import *
from test_common import *

import time
from uuid import uuid4
from copy import deepcopy
import csv
import pprint
import functools

from __builtin__ import delattr as __builtin__delattr
def delattr(obj, attr):
    if hasattr(obj, attr):
        __builtin__delattr(obj, attr)

# Assume the eligibility works the same for all eligible products,
# and therefore there is no need to run all workflow tests on all products
# (Only the direct deal test will be run against all products to ensure
#  product support is correct).
#
# You may want to set this to False for testing if you change the eligibility
# logic to be product specific. Be warned: *very slow*.
#
ASSUME_PRODUCT_AGNOSTIC = True

# Assume the checks for (partyA vs PartyB) are the same as for (PartyB vs PartyA),
# and therefore avoid testing the inverse combinations of eligibility.
#
# You may want to set this to False for testing if you change the eligibility
# logic or its symmetry in the code. Be warned: *very slow*.
ASSUME_SYMMETRIC = True

HISTORY_COLS = None

# Novation Fee payment fragment
class payment(additionalPayment):
    root = 'payment'

class Venue(object):
    def __init__(self, regime, regulator, venue, longName=''):
        self.regime = regime
        self.regulator = regulator
        self.venue = venue
        self.longName = longName
    def __repr__(self):
        return '<%s %s>' % (self.__class__.__name__,
                            ', '.join([self.regime, self.regulator, self.venue, self.longName]))

# The Dodd-Frank regime/venue for DF reports
DF = Venue('DF', 'CFTC', 'DTCC SDR', 'DoddFrank')
ESMA = Venue('EMIR', 'ESMA', 'DTCC ETR', 'ESMA')
ESMA_GLOBAL_UTI_NAMESPACE = '0000452A'
HKMA = Venue('HKMA', 'HKMA', 'DTCC HKTR', 'HKMA')
HKMA_GLOBAL_UTI_NAMESPACE = '0000452A'
JFSA = Venue('JFSA', 'JFSA', 'JTR', 'JFSA')
JFSA_GLOBAL_UTI_NAMESPACE = '0000452A'

def waitForFilter(self, criteria, saved, n):
    """ Filter messages to keep reporting info notifications """
    keep, discarded  = [], []
    for i in saved:
        if i['dealId'] != n['dealId'] or i['newState'] == swig_pyapi.SWDS_ReportInfo:
            keep.append(i)
        else:
            discarded.append(i)
    return keep, discarded

def visibleMethod(self):
    """ Shortcut to show if a user is a visible LE """
    return self.test.isVisible(self.bic)

def esmaExemptMethod(self):
    """ Shortcut to show if a user is a ESMA exempt LE """
    return self.test.isESMAExempt(self.bic)
def esmaObligatedMethod(self):
    """ Shortcut to show if a user is a visble LE """
    return self.test.isESMAObligated(self.bic)
def esmaUTIMethod(self):
    """ Shortcut to show if a user is a visble LE """
    return self.test.isESMAUTI(self.bic)

def hkmaExemptMethod(self):
    """ Shortcut to show if a user is a hkma exempt LE """
    return self.test.isHKMAExempt(self.bic)
def hkmaObligatedMethod(self):
    """ Shortcut to show if a user is a visble LE """
    return self.test.isHKMAObligated(self.bic)
def hkmaUTIMethod(self):
    """ Shortcut to show if a user is a visble LE """
    return self.test.isHKMAUTI(self.bic)

def jfsaExemptMethod(self):
    """ Shortcut to show if a user is a JFSA exempt LE """
    return self.test.isJFSAExempt(self.bic)
def jfsaObligatedMethod(self):
    """ Shortcut to show if a user is a visble LE """
    return self.test.isJFSAObligated(self.bic)
def jfsaUTIMethod(self):
    """ Shortcut to show if a user is a visble LE """
    return self.test.isJFSAUTI(self.bic)


midMarketPriceCases = make_test_cases(
    fields=['type',       'ccy', 'price'],
    cases=[('Price',      'GBP', '123.450000'),
           ('Level',       None, '456.782222'),
           ('Percentage',  None, '789.013333'),
           ('BasisPoints', None, '234.568888'),
           (None,          None,  None)])


class ReportCSVFilter(set):
    """ Class to filter reports to only those we are interested in, namely:
        Those for the reporting venue we are testing """

    def __init__(self, venue, reportType, facets=None):
        self.venue = venue
        self.reportType = reportType
        self.facets = facets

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
        else:
            match = ',%s,%s,%s,%s,' % (self.venue.regime, self.venue.regulator, self.venue.venue, self.reportType)
            matched = match in value
        if not matched:
            return False # Different regime, venue or report type
        if (self.facets and not any((',%s,' % facet) in value for facet in self.facets)) or (not self.facets and any((',%s,' % facet) in value for facet in ['Beta', 'Gamma'])):
            return False
        if ',Requested,' in value:
            return True # Rates/Equities ODRF & DF
        if self.venue.regime == 'ODRF' and self.venue.regulator == 'Credit' and any(str in value for str in ('Sent,','Completed,',',Error,')):
            return True # Credit GTR
        return False

class ReportCache(object):
    """Caching that can persist itself.

    The api/reporting tests generate a ton of requests.
    Those requests can be turned by repo.py into reports.
    Sometimes those reports are wrong.
    But how do you know which test generated this report?
    Generally we run repo.py with memcache on large tests as it's so much faster.
    For small stuff we don't. Either way, using file or memcache, if we map the test case name to
    the request (or just deal id) then there is enough information to start drilling down on what is going wrong."""

    from os import environ
    cache_file = None
    repo_trace = environ.get('REPO_TRACE', None)
    if repo_trace == '':
        import __main__
        if hasattr(__main__, '__file__'):
            repo_trace = __main__.__file__.replace('.py', '.log')

    if repo_trace:
        cache_file = open(repo_trace, 'w')

    mcd = environ.get('REPO_MCD', None)
    memcache_client = None
    if mcd:
        import memcache
        memcache_client = memcache.Client([mcd])

    def __init__(self):

        self.impl = dict()

    def reset(self):
        self.impl = {}

    def __setitem__(self, key, value):

        self.impl[key] = value

    def __getitem__(self, key):

        return self.impl[key]

    def __contains__(self, key):
        return key in self.impl

    def __iter__(self):
        return (key for key in self.impl)

    def dump(self, testCase):

        testCase = testCase.replace('__main__.', '')
        if self.cache_file:
            for key in self.impl:
                print >> self.cache_file, '{}-{}'.format(testCase, key)

        if self.memcache_client:
            deal_ids = set( key.split(',')[1] for key in self.impl)
            d = { deal_id : testCase for deal_id in deal_ids }
            self.memcache_client.set_multi(d, key_prefix = 'api/reporting:')


def SetAmendmentType(swdml, amendType):
    """ Set the amendment type on an amendment """
    swdml = Parse(swdml)
    path = '//swml:swStub' if HasNode(swdml, '//swml:swStub') else '//swml:swTradeHeader'
    return ImportFragmentAfter(swdml, path, '<swAmendmentType>%s</swAmendmentType>' % amendType, namespace='swml')

def SetEC(swdml):
    return SetAmendmentType(swdml, 'ErrorCorrection')

def SetManualConf(swdml):
    return SetValue(swdml, '//swml:swManualConfirmationRequired', 'true')


class ReportCSVUsiFilter(ReportCSVFilter):
    def __init__(self, venue, reportType, report, usi):
        super(ReportCSVUsiFilter, self).__init__(venue, reportType)
        self.report = ','.join([ReportingBase.TransactionTypeMap[report[1:]],
                                ReportingBase.TransactionModeMap[report[0]]])
        self.usi = usi

    def __contains__(self, value):
        if not super(ReportCSVUsiFilter, self).__contains__(value):
            return False
        return self.report in value and self.usi in value


# Unlike USI, UTI can refer to either ESMA, HKMA or JFSA so venue must be specified by caller
def getUSI(swml, path, jurisdiction = 'DoddFrank'):
    if path in ('DoddFrank', 'JFSA', 'ESMA', 'HKMA'):
        path = 'swTradeEventReportingDetails/swml:swReportingRegimeInformation[swml:swJurisdiction="%s"]/swml:swUniqueTransactionId' % path
    elif path in ('PriorUSI', 'PriorUTI', 'BlockUSI', 'BlockUTI'):
        path = 'swPartyReportingRegimeInformation[swml:swJurisdiction="%s"]/swml:swRelatedTradeId[swml:swRelationshipType="%s"]' % (jurisdiction, path)
    g = lambda end: GetValue(swml, '//swml:' + path + '//swml:' + end)
    return swUniqueTransactionId(g('swIssuer'), g('swTradeId'))

def DF_GetRegimeInfo(tradeId, obligatory, party='partyA', swMandatoryClearingIndicator=False):
    """ Helper to return a DoddFrank swReportingRegimeInformation element """
    info = swReportingRegimeInformation(swUniqueTransactionId('101ABCDEFG', tradeId),
                                        swJurisdiction='DoddFrank',
                                        swObligatoryReporting=obligatory,
                                        swReportingCounterpartyReference={'href': party})
    if obligatory and swMandatoryClearingIndicator is not None:
        info.swMandatoryClearingIndicator = swMandatoryClearingIndicator
    return info

# By default UTI reuses the USI.
# USI and UTI are allowed to differ, but UTI values must match across jurisdictions.
def ES_GetRegimeInfo(tradeId):
    """ Helper to return a ESMA swReportingRegimeInformation element """
    info = swReportingRegimeInformation(swUniqueTransactionId('101ABCDEFG', tradeId),
                                        swJurisdiction='ESMA')
    return info

def HK_GetRegimeInfo(tradeId):
    """ Helper to return a HKMA swReportingRegimeInformation element """
    info = swReportingRegimeInformation(swUniqueTransactionId('101ABCDEFG', tradeId),
                                        swJurisdiction='HKMA')
    return info

def JF_GetRegimeInfo(tradeId):
    """ Helper to return a JFSA swReportingRegimeInformation element """
    info = swReportingRegimeInformation(swUniqueTransactionId('101ABCDEFG', tradeId),
                                        swJurisdiction='JFSA')
    return info

def DF_GetPD(rt, pet=None, conf=None, lifecycle=None, ptcESMA=None, confESMA=None, ptcHKMA=None, confHKMA=None, ptcJFSA=None, confJFSA=None, location=None):
    """ Helper to return private data enabling DF reports """
    pdRegimeInfo = swDFReporting(swEndUserException='false', swReportRT=rt)
    for k,v in {'swReportPET':pet, 'swReportCONF':conf, 'swReportLIFECYCLE':lifecycle}.iteritems():
        setattr(pdRegimeInfo, k, 'Do Not Report' if v is None else v)
    pdESRegimeInfo = swESMAReporting()
    for k,v in {'swReportPTC':ptcESMA, 'swReportCONF':confESMA}.iteritems():
        setattr(pdESRegimeInfo, k, 'Do Not Report' if v is None else v)
    pdHKRegimeInfo = swHKMAReporting()
    for k,v in {'swReportPTC':ptcHKMA, 'swReportCONF':confHKMA}.iteritems():
        setattr(pdHKRegimeInfo, k, 'Do Not Report' if v is None else v)
    pdJFRegimeInfo = swJFSAReporting(swEndUserException='false')
    for k,v in {'swReportPTC':ptcJFSA, 'swReportCONF':confJFSA}.iteritems():
        setattr(pdJFRegimeInfo, k, 'Do Not Report' if v is None else v)
    pd = PrivateData(pdRegimeInfo, swPriceFormingEvent=True,
                     swExecutionDateTime='2012-01-31T11:34:12Z',
                     swExecutionVenueType='OffFacility',
                     swOffPlatformVerificationType='Electronic',
#                     swOffPlatformConfirmationType='Electronic', swOffPlatformConfirmedTimestamp='1/1/2012 11:34:12',
                     swNonStandardTerms=False,
                     swCollateralized='Uncollateralized',
                     swESMAReporting=pdESRegimeInfo,
                     swHKMAReporting=pdHKRegimeInfo,
                     swJFSAReporting=pdJFRegimeInfo)
    if location is not None:
        pd.swTraderLocation = location
    return pd

class SetDFData(object):
    """ A class to setup DF reports etc in private data """
    def __init__(self, test, every=None, rt='Yes if RCP', pet='Do Not Report', conf='Do Not Report',
                 lifecycle='Do Not Report', pfe=True, voluntary=False, nonstandard=False,
                 collateralized='Uncollateralized', opv=None, opc=None, fee=None, brokered=False,
                 everyESMA=None, ptcESMA='Do Not Report', confESMA='Do Not Report',
                 everyJFSA=None,  ptcJFSA='Do Not Report', confJFSA='Do Not Report',
                 everyHKMA=None, ptcHKMA='Do Not Report', confHKMA='Do Not Report',
                 regulatoryReportable=None, largeSizeTrade=None, reportableHKMA=False):
        self.users = [who for who in test.users.values() if who.bic]
        if every is not None:
            rt, pet, conf, lifecycle = every, every, every, every
        self.pdItems = {'swReportRT':rt, 'swReportPET':pet, 'swReportCONF':conf, 'swReportLIFECYCLE':lifecycle}
        self.pfe = pfe
        self.voluntary = voluntary
        self.fee = fee
        self.nonstandard = nonstandard
        self.collateralized = collateralized
        self.opv = opv
        self.opc = opc
        self.brokered=brokered
        self.regulatoryReportable = regulatoryReportable
        self.largeSizeTrade = largeSizeTrade
        self.reportableHKMA = reportableHKMA

        if everyESMA is not None:
            ptcESMA, confESMA = everyESMA, everyESMA
        self.pdESItems = {'swReportPTC':ptcESMA, 'swReportCONF':confESMA}

        if everyHKMA is not None:
            ptcHKMA, confHKMA = everyHKMA, everyHKMA
        self.pdHKItems = {'swReportPTC':ptcHKMA, 'swReportCONF':confHKMA}

        if everyJFSA is not None:
            ptcJFSA, confJFSA = everyJFSA, everyJFSA
        self.pdJFItems = {'swReportPTC':ptcJFSA, 'swReportCONF':confJFSA}

    def __enter__(self):
        for user in self.users:
            if hasattr(user, 'pd'):
                del user.pd
            if user.bic:
                rt = 'Yes if RCP' if user.isVisible() else 'Do Not Report'
                user.pd = DF_GetPD(rt, location='USA')
            if not self.reportableHKMA:
                self._disableHKMA()

            voluntary = getattr(user, 'voluntary', False) and self.voluntary
            for k, v in self.pdItems.iteritems():
                if voluntary == 'noConf' and k == 'swReportCONF':
                    value = 'Do Not Report'
                elif user.reporting:
                    value = v
                elif voluntary and k != 'swReportRT':
                    value = 'Yes'
                else:
                    value = 'Do Not Report'
                setattr(user.pd.swDFReporting, k, value)

            if user.reporting and self.pfe is not None:
                user.pd.swPriceFormingEvent = self.pfe
            else:
                delattr(user.pd, 'swPriceFormingEvent')
            if self.fee is not None and (user.reportingFee or user.voluntaryFee):
                user.pd.swFeeDFReporting = swFeeDFReporting(swReportRT='Yes' if user.voluntaryFee else self.fee)
            else:
                delattr(user.pd, 'swFeeDFReporting')

            if user.reporting and self.nonstandard is not None:
                user.pd.swNonStandardTerms = self.nonstandard
            else:
                delattr(user.pd, 'swNonStandardTerms')
            if user.reporting and self.collateralized is not None:
                user.pd.swCollateralized = self.collateralized
            else:
                delattr(user.pd, 'swCollateralized')
            if user.reporting and self.opv is not None:
                user.pd.swOffPlatformVerificationType = self.opv
            else:
                delattr(user.pd, 'swOffPlatformVerificationType')
            if user.reporting and self.opc is not None:
                user.pd.swOffPlatformConfirmationType = self.opc
            else:
                delattr(user.pd, 'swOffPlatformConfirmationType')

            if self.brokered:
                delattr(user.pd, 'swExecutionDateTime')
            else:
                user.pd.swDFReporting.swRegulatoryReportable = user.reporting if self.regulatoryReportable == None else self.regulatoryReportable

            if self.largeSizeTrade is not None:
                user.pd.swDFReporting.swLargeSizeTrade = self.largeSizeTrade
            else:
                delattr(user.pd, 'swLargeSizeTrade')

            if getattr(user.pd, 'swESMAReporting', False):
                reportingESMA = getattr(user, 'reportingESMA', None)
                if reportingESMA not in [None, 'Exempt']:
                    user.pd.swESMAReporting.swObligatoryReporting = bool(reportingESMA)
                if reportingESMA != 'Exempt':
                    for k,v in self.pdESItems.iteritems():
                        setattr(user.pd.swESMAReporting, k, v)

            if getattr(user.pd, 'swHKMAReporting', False) and self.reportableHKMA:
                reportingHKMA = getattr(user, 'reportingHKMA', None)
                if reportingHKMA not in [None, 'Exempt']:
                    user.pd.swHKMAReporting.swObligatoryReporting = bool(reportingHKMA)
                if reportingHKMA != 'Exempt':
                    for k,v in self.pdHKItems.iteritems():
                        setattr(user.pd.swHKMAReporting, k, v)

            if getattr(user.pd, 'swJFSAReporting', False):
                reportingJFSA = getattr(user, 'reportingJFSA', None)
                if reportingJFSA not in [None, 'Exempt']:
                    user.pd.swJFSAReporting.swObligatoryReporting = bool(reportingJFSA)
                if reportingJFSA != 'Exempt':
                    for k,v in self.pdJFItems.iteritems():
                        setattr(user.pd.swJFSAReporting, k, v)

        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        for user in self.users:
            if not hasattr(user, 'pd') or callable(user.pd):
                return # Caller has overridden/deleted P, don't try to restore
            for k in self.pdItems.keys():
                setattr(user.pd.swDFReporting, k, 'Do Not Report')
            if user.reporting:
                user.pd.swPriceFormingEvent = True
            else:
                delattr(user.pd, 'swPriceFormingEvent')

            delattr(user.pd, 'swFeeDFReporting')

            if user.reporting:
                user.pd.swNonStandardTerms = False
            else:
                delattr(user.pd, 'swNonStandardTerms')
            if user.reporting:
                user.pd.swCollateralized = 'Uncollateralized'
            else:
                delattr(user.pd, 'swCollateralized')

            delattr(user.pd, 'swOffPlatformVerificationType')
            delattr(user.pd, 'swOffPlatformConfirmationType')
            delattr(user.pd.swDFReporting, 'swRegulatoryReportable')

            if hasattr(user.pd, 'swESMAReporting'):
                delattr(user.pd.swESMAReporting, 'swObligatoryReporting')
                delattr(user, 'reportingESMA')
                for k in self.pdESItems.keys():
                    setattr(user.pd.swESMAReporting, k, 'Do Not Report')

            if hasattr(user.pd, 'swHKMAReporting'):
                delattr(user.pd.swHKMAReporting, 'swObligatoryReporting')
                delattr(user, 'reportingHKMA')
                for k in self.pdHKItems.keys():
                    setattr(user.pd.swHKMAReporting, k, 'Do Not Report')

            if hasattr(user.pd, 'swJFSAReporting'):
                delattr(user.pd.swJFSAReporting, 'swObligatoryReporting')
                delattr(user, 'reportingJFSA')
                for k in self.pdJFItems.keys():
                    setattr(user.pd.swJFSAReporting, k, 'Do Not Report')

    def _disableHKMA(self):
        # Temporary - to be replaced by SetDFData fixes
        for who in self.users:
            if hasattr(who, "pd") and hasattr(who.pd, "swHKMAReporting"):
                del who.pd.swHKMAReporting
            if hasattr(who, "reportingHKMA"):
                del who.reportingHKMA


class ReportingBase(PyAPITestCase):

    # kwargs for CompleteXXXDeal functions to add DF info to the deal
    DFINFO = swTradeEventReportingDetails(DF_GetRegimeInfo('', True))
    ESINFO = swTradeEventReportingDetails(ES_GetRegimeInfo(''))
    HKINFO = swTradeEventReportingDetails(HK_GetRegimeInfo(''))
    JFINFO = swTradeEventReportingDetails(JF_GetRegimeInfo(''))
    dfinfo = ''
    esinfo = ''
    hkinfo = ''
    jfinfo = ''
    usi = ''
    esuti = ''
    hkuti = ''
    jfuti = ''

    swdmlVersion = swig_pyapi.SWDML_4_2

    def _generateUSI(self):
        return uuid4().hex.upper()

    def _generateNotional(self):
        """generate a notional based on current time - allowing matching to be unique"""
        return str(int(time.strftime('%Y%j%H%M%S')) - 2010000000000) + '.' + \
            str(int(time.time() * 100) % 100)

    def _mungeNotional(self, swdml, notional):
        """set the notional on the passed in swdml"""
        swdml = SetValues(swdml, '//fpml:notionalStepSchedule/fpml:initialValue|//fpml:protectionTerms/fpml:calculationAmount/fpml:amount', notional)
        return swdml

    def _mungeFn(self, swdml, notional, summary=False, reverseRCP=True):
        """set the notional and reverse the direction of the new message"""
        swdml = self._mungeNotional(swdml, notional)

        tags = [('receiverPartyReference','payerPartyReference'),
                ('buyerPartyReference', 'sellerPartyReference'),
                ('calculationAgentPartyReference', None)]
        if summary:
            tags.remove(('buyerPartyReference', 'sellerPartyReference'))
        if reverseRCP:
            tags.append(('swReportingCounterpartyReference',None))
        return ReverseDeal(swdml, tags=tags)

    def changeUSIFn(self, who, dvh, swdml, changeContext=False, usi=None, uti=None, venues=[DF]):
        """ Change the USI or USI context on affirm """
        swdml = RemoveNode(swdml, '//swml:SWDML/swml:swTradeEventReportingDetails')

        for venue, uid, info in [
                (DF,   usi, self.dfinfo),
                (JFSA, uti, self.jfinfo),
                (ESMA, uti, self.esinfo),
                (HKMA, uti, self.hkinfo)]:
            node = info.swReportingRegimeInformation.swUniqueTransactionId
            if venue in venues:
                if changeContext:
                    node.swIssuer = '101ABCDEFH' if uid is None else uid
                else:
                    node.swTradeId = self._generateUSI() if uid is None else uid

        regInfo = self.concatVenues(venues)
        return ImportFragmentAfter(swdml, '//swml:swLongFormTrade', regInfo, namespace='swml')

    def changeRCPFn(self, who, dvh, swdml, receiverOnly=True):
        """ Change the reporting counterparty on affirm """
        if not receiverOnly or who == self.receiver:
            swdml = Parse(swdml)
            party = GetNode(swdml, '//swml:swReportingCounterpartyReference')
            party.set('href', {
                'partyB' : 'partyA',
                '#partyB' : '#partyA',
                'partyA' : 'partyB',
                '#partyA' : '#partyB'
                }[party.get('href')])
        return swdml

    def concatVenues(self, venues):
        VENUE_REGIME_INFO = {DF: self.dfinfo, ESMA: self.esinfo, HKMA: self.hkinfo, JFSA: self.jfinfo}
        regimeInfo = ''.join([VENUE_REGIME_INFO[k].toxml(includeRoot=False) for k in venues])
        regimeInfo = '<%s>%s</%s>' % (swTradeEventReportingDetails.root, regimeInfo, swTradeEventReportingDetails.root)
        return regimeInfo

    def regimeInfo(self, makeId, addUSI, addESMAUTI, addHKMAUTI, addJFSAUTI, venues=[DF]):
        self.dfinfo = deepcopy(self.DFINFO)
        self.esinfo = deepcopy(self.ESINFO)
        self.hkinfo = deepcopy(self.HKINFO)
        self.jfinfo = deepcopy(self.JFINFO)
        if makeId:
            # By default UTI reuses the USI.
            # USI and UTI are allowed to differ, but UTI values must match across jurisdictions.
            self.usi = self._generateUSI()
            self.esuti = self.usi
            self.hkuti = self.usi
            self.jfuti = self.usi

        for info, addUniqueId, uniqueId in [(self.dfinfo, addUSI, self.usi),
                                            (self.esinfo, addESMAUTI, self.esuti),
                                            (self.hkinfo, addHKMAUTI, self.hkuti),
                                            (self.jfinfo, addJFSAUTI, self.jfuti)]:
            if addUniqueId:
                info.swReportingRegimeInformation.swUniqueTransactionId.swTradeId = uniqueId
            else:
                del info.swReportingRegimeInformation.swUniqueTransactionId

        return self.concatVenues(venues)

    def fnArgs(self, makeId=True, addUSI=True, addESMAUTI=True, addHKMAUTI=True, addJFSAUTI=True, venues=[DF]):
        regimeInfo = self.regimeInfo(makeId, addUSI, addESMAUTI, addHKMAUTI, addJFSAUTI, venues)
        def AddReportingInfo(swdml):
            swdml = RemoveNode(Parse(swdml), '//swml:SWDML/swml:swTradeEventReportingDetails')
            return ImportFragmentAfter(swdml, '//swml:swLongFormTrade', regimeInfo,  namespace='swml')
        fnArgs = {'override': AddReportingInfo,
                  'swdmlVersion': self.swdmlVersion }
        return fnArgs

    def extArgs(self, ext, makeId=True, addUSI=True, addESMAUTI=True, addHKMAUTI=True, addJFSAUTI=True, venues=[DF]):
        """ Add dfInfo and any extra kwargs we need such as submitOnly """
        kwargs = self.fnArgs(makeId, addUSI, addESMAUTI, addHKMAUTI, addJFSAUTI, venues)
        if 'override' in ext and 'override' in kwargs:
            """ Call the original override function and then the users """
            origFn = kwargs['override']
            newFn = ext['override']
            ext['override'] = lambda swdml: newFn(origFn(swdml))
        kwargs.update(ext)
        return kwargs

    def isVisible(self, le):
        """Return True if le should be able to see reports"""
        return le.endswith(('REP', 'RCP', 'ERLY', 'EQRP', 'EQES', 'ESRS', 'JFRS', 'UTI', 'HKRS','HKDIR', 'CRES'))

    def isESMAExempt(self, le):
        return le.endswith(('ESEX',))
    def isESMAObligated(self, le):
        return le.endswith(('ESRS', 'ESUTI', 'EQES', 'CRES'))
    def isESMAUTI(self, le):
        return le.endswith('ESUTI')

    def isHKMAExempt(self, le):
        return le.endswith(('HKEX',))
    def isHKMAObligated(self, le):
        return le.endswith(('HKRS', 'HKUTI','HKDIR'))
    def isHKMAUTI(self, le):
        return le.endswith('HKUTI')

    def isJFSAExempt(self, le):
        return le.endswith(('JFEX',))
    # UTI was renamed as JFUTI on new communities, but keep for now until create_communities.py can remove/update communities.
    def isJFSAObligated(self, le):
        return le.endswith(('JFRS', 'JFUTI')) or (le.endswith(('UTI')) and not le.endswith(('ESUTI')))
    def isJFSAUTI(self, le):
        return le.endswith('JFUTI') or (le.endswith(('UTI')) and not le.endswith(('ESUTI')))

    def getReportSequence(self, sequence):
        """Return the expected list of message types from a short mapping string"""
        mapping = self.GetReportMapping()
        if type(sequence) != list:
            sequence = list(sequence)
        return [mapping[c] for c in sequence]

    TransactionTypeMap = {
        'TR':'Trade', 'AM':'Amend', 'IN':'Increase', 'TE':'Termination',
        'GC':'Global Cancel', 'NO': 'Novation', 'NT': 'NovationTrade',
        'FN':'FullNovation', 'PN':'PartialNovation', 'PB':'PrimeBrokered',
        'NF':'NovationFee', 'EX':'Exit', 'CORP':'Corporate-Action',
        'CA': 'Cancel', 'EC': 'Exercise', 'BK': 'Backload' }
    TransactionModeMap = {'N':'New','C':'Cancel'}

    def getDFReportSequence(self, sequence):
        """Return the expected list of DF message types from a short mapping string"""
        return ['%s %s' % (self.TransactionModeMap[str[0]], self.TransactionTypeMap[str[1:]])
                for str in sequence]

    def getLEReportSequence(self, who, sequence, isReported = True):
        if not isReported or not who.isVisible():
            return [] # Not reported/not visible to this user
        return self.getReportSequence(sequence)

    def setUpComplete(self):
        """ Called once before all tests run """
        # Enable reporting notifications and DF swml visibility for all users,
        # set up a filter function to preserve reporting notifications while
        # processing trade notifications normally in CompleteXXXDeal funcs.
        for user in self.users.values():
            import types
            user.test = self
            user.isVisible = types.MethodType(visibleMethod, user)
            user.isESMAExempt = types.MethodType(esmaExemptMethod, user)
            user.isESMAObligated = types.MethodType(esmaObligatedMethod, user)
            user.isESMAUTI = types.MethodType(esmaUTIMethod, user)
            user.isHKMAExempt = types.MethodType(hkmaExemptMethod, user)
            user.isHKMAObligated = types.MethodType(hkmaObligatedMethod, user)
            user.isHKMAUTI = types.MethodType(hkmaUTIMethod, user)
            user.isJFSAExempt = types.MethodType(jfsaExemptMethod, user)
            user.isJFSAObligated = types.MethodType(jfsaObligatedMethod, user)
            user.isJFSAUTI = types.MethodType(jfsaUTIMethod, user)
            user.waitForFilter = types.MethodType(waitForFilter, user)
            if not user.singleSided:
                user.SetCapability(swig_pyapi.SW_CAP_REPORTINFO_NOTIFICATIONS, 1)
                user.SetCapability(swig_pyapi.SW_CAP_INCLUDE_REPORTING_INFO_SWML, 1)
            user.reportingFee = False
            user.voluntaryFee = False

        self.report_cache = ReportCache()

    def tearDown(self):
        self.report_cache.dump(self.id())

    def setupLEs(self):
        """Convert short LE abbreviations into full LE names"""

    def setRCP(self, sender, receiver, firstParty='partyA', secondParty='partyB'):
        """ Set the RCP for a test case. By default partyA is the RCP unless they
            are not a reporter and partyB is. If neither is a reporter the deal is not DF eligible.
            Masked users who are not the reporting party are set to be voluntary reporters. """

        for user in self.users.values():
            user.reporting = False
        if not sender.isVisible() and receiver.isVisible():
            rcp = secondParty
            sender.reporting, receiver.reporting = False, True
        else:
            rcp = firstParty
            sender.reporting, receiver.reporting = sender.isVisible(), False
        self.DFINFO.swReportingRegimeInformation.swObligatoryReporting = sender.reporting or receiver.reporting
        if self.DFINFO.swReportingRegimeInformation.swObligatoryReporting:
            self.DFINFO.swReportingRegimeInformation.swReportingCounterpartyReference = {'href': rcp}
        else:
            if hasattr(self.DFINFO.swReportingRegimeInformation, 'swReportingCounterpartyReference'):
                del self.DFINFO.swReportingRegimeInformation.swReportingCounterpartyReference
            if hasattr(self.DFINFO.swReportingRegimeInformation, 'swMandatoryClearingIndicator'):
                del self.DFINFO.swReportingRegimeInformation.swMandatoryClearingIndicator

        sender.voluntary, receiver.voluntary = False, False
        if 'MASK' in sender.bic:
            sender.voluntary = (not self.DFINFO.swReportingRegimeInformation.swObligatoryReporting or rcp==secondParty)
        if 'MASK' in receiver.bic:
            receiver.voluntary = (not self.DFINFO.swReportingRegimeInformation.swObligatoryReporting or rcp==firstParty)

        creditLE = sender.bic.endswith(('CREP', 'DREP')) or receiver.bic.endswith(('CREP', 'DREP'))

        isESMAExempt = self.isESMAExempt(sender.bic) or self.isESMAExempt(receiver.bic)
        if isESMAExempt:
            sender.reportingESMA, receiver.reportingESMA = 'Exempt', 'Exempt'
        else:
            if not self.isESMAObligated(sender.bic):
                sender.reportingESMA = sender.isVisible() and not creditLE
            if not self.isESMAObligated(receiver.bic):
                receiver.reportingESMA = receiver.isVisible() and not creditLE

        isHKMAExempt = self.isHKMAExempt(sender.bic) or self.isHKMAExempt(receiver.bic)
        if isHKMAExempt:
            sender.reportingHKMA, receiver.reportingHKMA = 'Exempt', 'Exempt'
        else:
            if not self.isHKMAObligated(sender.bic):
                sender.reportingHKMA = sender.isVisible() and not creditLE
            if not self.isHKMAObligated(receiver.bic):
                receiver.reportingHKMA = receiver.isVisible() and not creditLE

        isJFSAExempt = self.isJFSAExempt(sender.bic) or self.isJFSAExempt(receiver.bic)
        if isJFSAExempt:
            sender.reportingJFSA, receiver.reportingJFSA = 'Exempt', 'Exempt'
        else:
            if not self.isJFSAObligated(sender.bic):
                sender.reportingJFSA = sender.isVisible() and not creditLE
            if not self.isJFSAObligated(receiver.bic):
                receiver.reportingJFSA = receiver.isVisible() and not creditLE

    def _getUsiReports(self, who):
        return []

    def getReportHistory(self, who, appId, venue, reportType, basic=False, cache=True, facets=None):
        """Return the reporting history of a deal"""
        global HISTORY_COLS
        if HISTORY_COLS is None:
            HISTORY_COLS = who.GetStaticData(swig_pyapi.SW_SD_CATEGORY_CSV_REPORTING_COLUMNS,
                                             swig_pyapi.SW_SD_TYPE_CSV_REPORTING_COLUMNS).split(',')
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
        # additionally don't process blank lines
        lines = [l for l in hist if l != '' and l in ReportCSVFilter(venue, reportType, facets)]
        return [l for l in csv.DictReader(lines, HISTORY_COLS)]

    def assertNotificationConsistent(self, who, n, line):
        dealId, major, private, side = who.DealGetIDVersionsAndSide(n['dvh'])
        self.assertEqual(dealId, n['dealId'])
        self.assertEqual(major, n['majorVer'])
        self.assertEqual(private, n['privateVer'])
        self.assertEqual(side, n['side'])
        self.assertEqual(int(line['MajorVersion']), n['majorVer'])
        self.assertEqual(int(line['MinorVersion']), n['minorVer'])

    def assertQueryMatchesNotifications(self, lines, notifications):
        # Notifications can arrive in any order, so sort before comparing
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

    def assertReportingState(self, who, dealId, sequence, venue, **kwargs):
        """Ensure the reported state(s) of a deal matches the expected state(s)"""
        lines = self.getReportHistory(who, dealId, venue, 'CONF')
        values = ['%s %s %s' % (l['MsgType'], l['TransactionMode'], l['TransactionType']) for l in lines]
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

    def assertESMAReportingState(self, who, dealId, expected, reportType, leFilter=None, facets=None, matchTradeId=False, cache=True, skipNotifications=False):
        return self.assertDFReportingState(who, dealId, expected, reportType, leFilter, facets, matchTradeId, cache, ESMA, skipNotifications)

    def assertHKMAReportingState(self, who, dealId, expected, reportType, leFilter=None, facets=None, matchTradeId=False, cache=True, skipNotifications=False):
        return self.assertDFReportingState(who, dealId, expected, reportType, leFilter, facets, matchTradeId, cache, HKMA, skipNotifications)

    def assertJFSAReportingState(self, who, dealId, expected, reportType, leFilter=None, facets=None, matchTradeId=False, cache=True, skipNotifications=False):
        return self.assertDFReportingState(who, dealId, expected, reportType, leFilter, facets, matchTradeId, cache, JFSA, skipNotifications)

    def assertDFReportingState(self, who, dealId, expected, reportType, leFilter=None, facets=None, matchTradeId=False, cache=True, venue=DF, skipNotifications=False):
        """Ensure the DF reported state(s) of a deal matches the expected state(s)"""
        lines = self.getReportHistory(who, dealId, venue, reportType, cache=cache, facets=facets)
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
        lines = [l for l in lines if lineFilter(l)]
        actual = ['%s %s' % (l['TransactionMode'], l['TransactionType']) for l in lines]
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
                                     'newStateStr': ReportCSVFilter(venue, reportType, facets)})
                    line = [i for i in csv.DictReader([n['newStateStr']], HISTORY_COLS) if lineFilter(i)]
                # Check that the notification data is correct
                notifications.extend(line)
                self.assertNotificationConsistent(who, n, notifications[-1])

            self.assertQueryMatchesNotifications(lines, notifications)
        return lines

    def assertNoDFReports(self, who, dealId):
        for rt in ['RT', 'PET', 'CONF', 'STATE']:
            self.assertEqual(self.getReportHistory(who, dealId, DF, rt), [])

    def assertBilateralLEReportingState(self, partyA, partyB, dealId, sequence, isReported, venue):
        """Verify that partyA and partyB see the correct view of a deal"""
        self.assertReportingState(partyA, dealId, self.getLEReportSequence(partyA, sequence, isReported), venue)
        self.assertReportingState(partyB, dealId, self.getLEReportSequence(partyB, sequence, isReported), venue)

    def assertDirectDeal(self, path, sender, receiver, isReported, venue, ext={}):
        """Complete a direct deal and verify it is reported/not reported correctly"""
        deal = CompleteDirectDeal(sender, receiver, path, **self.extArgs(ext))
        expected = self.GetDirectDealReportingSequence(venue)
        self.assertBilateralLEReportingState(sender, receiver, deal['dealId'], expected, isReported, venue)
        return deal

    def assertStandardDFDirectReports(self, sender, receiver, dealId, extras=tuple(), skip=tuple()):
        """ Verify that the standard RT|PET|CONF reports for a new deal are sent """
        reps = lambda rt: ['NTR','NTR'] if rt in extras else ['NTR']
        for who in (self.sender, self.receiver):
            if 'RT' not in skip:
                self.assertDFReportingState(who, dealId, reps('RT') if who.reporting else [], 'RT')
            for rt in ('PET', 'CONF'):
                if rt not in skip:
                    expected = ['NTR'] if who.voluntary else reps(rt) if who.reporting else []
                    self.assertDFReportingState(who, dealId, expected, rt)
            if 'STATE' not in skip:
                self.assertDFReportingState(who, dealId, [], 'STATE')

    def setIncomingRCP(self, outgoing, remaining, incoming, newRemaining, swMandatoryClearingIndicator=False, venues=[DF]):
        """ Set the reporting party for the novation fee and new novated deal"""
        for who in (outgoing, remaining, incoming, newRemaining):
            if who is not None:
                who.reportingNew, who.voluntaryNew, who.reportingFee, who.voluntaryFee = False, False, False, False
        # Fee
        if outgoing.isVisible() or not incoming.isVisible():
            rcp = 'partyA'
            outgoing.reportingFee = True
        else:
            rcp = 'partyB'
            incoming.reportingFee = incoming.isVisible()
        self.DFINFO.swNovationFeeTradeReportingDetails = swNovationFeeTradeReportingDetails(DF_GetRegimeInfo(self._generateUSI(), True, swMandatoryClearingIndicator=swMandatoryClearingIndicator))
        self.DFINFO.swNovationFeeTradeReportingDetails.swReportingRegimeInformation.swObligatoryReporting = DF in venues and (outgoing.reportingFee or incoming.reportingFee)
        if 'MASK' in outgoing.bic:
            outgoing.voluntaryFee = (not self.DFINFO.swNovationFeeTradeReportingDetails.swReportingRegimeInformation.swObligatoryReporting or rcp=='partyB')
        if 'MASK' in incoming.bic:
            incoming.voluntaryFee = (not self.DFINFO.swNovationFeeTradeReportingDetails.swReportingRegimeInformation.swObligatoryReporting or rcp=='partyA')
        self.DFINFO.swNovationFeeTradeReportingDetails.swReportingRegimeInformation.swReportingCounterpartyReference = {'href': rcp}
        # New novated
        if remaining.isVisible() or not incoming.isVisible():
            rcp = 'partyA'
            remaining.reportingNew = True
        else:
            rcp = 'partyB'
            incoming.reportingNew = incoming.isVisible()
        newNovUsi = self._generateUSI()
        self.DFINFO.swNewNovatedTradeReportingDetails = swNewNovatedTradeReportingDetails(DF_GetRegimeInfo(newNovUsi, True, swMandatoryClearingIndicator=swMandatoryClearingIndicator))
        self.DFINFO.swNewNovatedTradeReportingDetails.swReportingRegimeInformation.swObligatoryReporting = DF in venues and (remaining.reportingNew or incoming.reportingNew)
        if 'MASK' in remaining.bic:
            remaining.voluntaryNew = (not self.DFINFO.swNewNovatedTradeReportingDetails.swReportingRegimeInformation.swObligatoryReporting or rcp=='partyB')
        if 'MASK' in incoming.bic:
            incoming.voluntaryNew = (not self.DFINFO.swNewNovatedTradeReportingDetails.swReportingRegimeInformation.swObligatoryReporting or rcp=='partyA')
        self.DFINFO.swNewNovatedTradeReportingDetails.swReportingRegimeInformation.swReportingCounterpartyReference = {'href': rcp}
        self.ESINFO.swNewNovatedTradeReportingDetails = swNewNovatedTradeReportingDetails(ES_GetRegimeInfo(newNovUsi))
        self.ESINFO.swNewNovatedTradeReportingDetails.swReportingRegimeInformation.swObligatoryReporting = remaining.reportingNew or incoming.reportingNew
        self.ESINFO.swNewNovatedTradeReportingDetails.swReportingRegimeInformation.swReportingCounterpartyReference = {'href': rcp}

        self.HKINFO.swNewNovatedTradeReportingDetails = swNewNovatedTradeReportingDetails(HK_GetRegimeInfo(self._generateUSI()))
        self.HKINFO.swNewNovatedTradeReportingDetails.swReportingRegimeInformation.swObligatoryReporting = remaining.reportingNew or incoming.reportingNew
        self.HKINFO.swNewNovatedTradeReportingDetails.swReportingRegimeInformation.swReportingCounterpartyReference = {'href': rcp}

        self.JFINFO.swNewNovatedTradeReportingDetails = swNewNovatedTradeReportingDetails(JF_GetRegimeInfo(newNovUsi))
        self.JFINFO.swNewNovatedTradeReportingDetails.swReportingRegimeInformation.swObligatoryReporting = remaining.reportingNew or incoming.reportingNew
        self.JFINFO.swNewNovatedTradeReportingDetails.swReportingRegimeInformation.swReportingCounterpartyReference = {'href': rcp}


    def alterRCPs(self, mappings, outgoing):
        mappings = dict(mappings)

        def munge(which, a, b, INFO, info):
            inf = INFO if which == '' else getattr(INFO, which)
            inf = getattr(inf, 'swReportingRegimeInformation')
            if hasattr(inf, 'swReportingCounterpartyReference'):
                who = a if inf.swReportingCounterpartyReference['href'] == 'partyA' else b
                inf = info if which == '' else getattr(info, which)
                inf.swReportingRegimeInformation.swReportingCounterpartyReference['href'] = mappings[who]

        munge('', outgoing, self.receiver, self.DFINFO, self.dfinfo)
        munge('swNovationFeeTradeReportingDetails', outgoing, self.incoming, self.DFINFO, self.dfinfo)
        munge('swNewNovatedTradeReportingDetails', self.receiver, self.incoming, self.DFINFO, self.dfinfo)

        munge('', outgoing, self.receiver, self.ESINFO, self.esinfo)
        munge('swNewNovatedTradeReportingDetails', self.receiver, self.incoming, self.ESINFO, self.esinfo)

        munge('', outgoing, self.receiver, self.HKINFO, self.hkinfo)
        munge('swNewNovatedTradeReportingDetails', self.receiver, self.incoming, self.HKINFO, self.hkinfo)

        munge('', outgoing, self.receiver, self.JFINFO, self.jfinfo)
        munge('swNewNovatedTradeReportingDetails', self.receiver, self.incoming, self.JFINFO, self.jfinfo)

    def addNovationFee(self, swdml, addFee, feeXml, feeLEs):
        if not addFee:
            return swdml
        inf = SampleTradeInfo(swdml)
        if feeLEs is not None:
            # Allow the LE used for the Fee to be overridden
            # FeeLEs must be [bicA, bicB] for payer and receiver of the fee
            feeXml.payerPartyReference = {'href': inf.findOrAddParty(feeLEs[0])}
            feeXml.receiverPartyReference = { 'href': inf.findOrAddParty(feeLEs[1])}
        if feeXml is None:
            feeXml = GetPaymentXml("Novation", payer="partyA", receiver="partyB", useHash=False)
            self.assertEqual(feeLEs is None, True)
        return SetNovationFee(inf.xml, feeXml)

    def makeMidMarketPrice(self, price, typ, ccy):
        mmp = swMidMarketPrice(swUnit=typ, swAmount=price)
        if typ == 'Price':
            mmp.swCurrency = ccy
        return swBusinessConductDetails(mmp)

    def verifyMMPrice(self, swml, price, typ, ccy):
        root='//swml:swBusinessConductDetails/swml:swMidMarketPrice'
        if typ is None:
            self.assertFalse(HasNode(swml, root))
            return
        root = root + '/swml:'
        self.assertEqual(GetValue(swml, root + 'swAmount'), price)
        self.assertEqual(GetValue(swml, root + 'swUnit'), typ)
        if typ == 'Price':
            self.assertEqual(GetValue(swml, root + 'swCurrency'), ccy)

    def addMMPrice(self, swdml, mpp):
        return ImportFragmentAfter(swdml,
                                    '//swml:SWDML//swml:swStructuredTradeDetails//swml:swExtendedTradeDetails',
                                    mpp, namespace='swml')

    def addNovationMidMarketPrice(self, swdml, mmp):
        if mmp is None:
            return swdml
        return SetNovationMidMarketPrice(swdml, self.makeMidMarketPrice(*mmp))

    def fnArgsNov(self, outgoing, submitOnly=False, generateNewTradeUSI=True,
                  generateNewTradeESMAUTI=True, generateNewTradeHKMAUTI=True, generateNewTradeJFSAUTI=True,
                  generateFeeUSI=True, addFee=False, feeXml=None, feeLEs=None, feeRCPParty=None,
                  earlyAffirm=False, remainingAffirmWithChanges=False, venues=[DF]):
        self.dfinfo = deepcopy(self.DFINFO)
        self.esinfo = deepcopy(self.ESINFO)
        self.hkinfo = deepcopy(self.HKINFO)
        self.jfinfo = deepcopy(self.JFINFO)
        if generateFeeUSI:
            self.feeusi = self._generateUSI()
        usigen = self._generateUSI()
        if generateNewTradeUSI:
            self.newusi = usigen
        if generateNewTradeESMAUTI:
            self.newesuti = usigen
        if generateNewTradeHKMAUTI:
            self.newhkuti = usigen
        if generateNewTradeJFSAUTI:
            self.newjfuti = usigen

        # Set the RCPs according to the roles that are present in the initial submission and
        # remove the new trade reporting info from the outgoing's submission
        self.alterRCPs([(outgoing, 'partyA'), (self.receiver, 'partyC'), (self.incoming, 'partyB')], outgoing)
        # Override the fee RCP party if asked to
        if feeRCPParty is not None:
            self.dfinfo.swNovationFeeTradeReportingDetails.swReportingRegimeInformation.swReportingCounterpartyReference = {'href':feeRCPParty}

        self.dfinfo.swReportingRegimeInformation.swUniqueTransactionId.swTradeId = self.usi
        if generateFeeUSI:
            self.dfinfo.swNovationFeeTradeReportingDetails.swReportingRegimeInformation.swUniqueTransactionId.swTradeId = self.feeusi
        else:
            del self.dfinfo.swNovationFeeTradeReportingDetails.swReportingRegimeInformation.swUniqueTransactionId

        if generateNewTradeUSI:
            self.dfinfo.swNewNovatedTradeReportingDetails.swReportingRegimeInformation.swUniqueTransactionId.swTradeId = self.newusi

        self.esinfo.swReportingRegimeInformation.swUniqueTransactionId.swTradeId = self.esuti
        if generateNewTradeESMAUTI:
            self.esinfo.swNewNovatedTradeReportingDetails.swReportingRegimeInformation.swUniqueTransactionId.swTradeId = self.newesuti

        self.hkinfo.swReportingRegimeInformation.swUniqueTransactionId.swTradeId = self.hkuti
        if generateNewTradeHKMAUTI:
            self.hkinfo.swNewNovatedTradeReportingDetails.swReportingRegimeInformation.swUniqueTransactionId.swTradeId = self.newhkuti

        self.jfinfo.swReportingRegimeInformation.swUniqueTransactionId.swTradeId = self.jfuti
        if generateNewTradeJFSAUTI:
            self.jfinfo.swNewNovatedTradeReportingDetails.swReportingRegimeInformation.swUniqueTransactionId.swTradeId = self.newjfuti

        dfnt = self.dfinfo.swNewNovatedTradeReportingDetails
        esnt = self.esinfo.swNewNovatedTradeReportingDetails
        hknt = self.hkinfo.swNewNovatedTradeReportingDetails
        jfnt = self.jfinfo.swNewNovatedTradeReportingDetails
        del self.dfinfo.swNewNovatedTradeReportingDetails
        del self.esinfo.swNewNovatedTradeReportingDetails
        del self.hkinfo.swNewNovatedTradeReportingDetails
        del self.jfinfo.swNewNovatedTradeReportingDetails
        oldRepoInfo = self.concatVenues(venues)
        self.dfinfo.swNewNovatedTradeReportingDetails = dfnt
        self.esinfo.swNewNovatedTradeReportingDetails = esnt
        self.hkinfo.swNewNovatedTradeReportingDetails = hknt
        self.jfinfo.swNewNovatedTradeReportingDetails = jfnt

        # forcing remaining to affirm with changes means incoming has to re-affirm to take to Done
        self.remainingAffirmWithChanges = remainingAffirmWithChanges

        def overrideFn(swdml):
            swdml = ImportFragmentAfter(Parse(swdml), '//swml:swLongFormTrade', oldRepoInfo, namespace='swml')
            swdml = self.addNovationFee(swdml, addFee=addFee, feeXml=feeXml, feeLEs=feeLEs)
            return swdml

        # We use hackConfSWDML to poke in the correct df info for incoming & remaining when affirming
        return {'override': overrideFn,
                'affirmWithSwdml': self.hackConfSWDML if not outgoing.singleSided else None,
                'swdmlVersion': self.swdmlVersion,
                'submitOnly': submitOnly,
                'earlyAffirm': earlyAffirm,}

    def hackPrivateData(self, who, dvh, func, isFee=False, regulatoryReportable=None, reportableHKMA=False):
        """ Hack out novation specific private data when completing the old/new deal """
        pd = deepcopy(self.receiver.oldpd if hasattr(self, 'receiver2') and who == self.receiver2 else who.oldpd)
        if func == who.SubmitNovation or func == who.DealPickup:
            if who != self.incoming:
                # Outgoing/remaining STATE report the old trade as they did for the direct deal.
                value = 'Yes if RCP' if who.reporting else 'Yes' if who.voluntary else 'Do Not Report'
                pd.swPriorDFReporting = swPriorDFReporting(swReportLIFECYCLE=value, swRegulatoryReportable=who.reporting if regulatoryReportable is None else regulatoryReportable)
                value = 'Yes if ESMA' if who.isVisible() else "Do Not Report"
                pd.swPriorESMAReporting = swPriorESMAReporting(swReportPTC=value, swReportCONF=value)
                if reportableHKMA:
                    value = 'Yes if HKMA' if who.isVisible() else "Do Not Report"
                    pd.swPriorHKMAReporting = swPriorHKMAReporting(swReportPTC=value, swReportCONF=value)
                value = 'Yes if JFSA' if who.isVisible() else "Do Not Report"
                pd.swPriorJFSAReporting = swPriorJFSAReporting(swReportPTC=value, swReportCONF=value)

                if who == self.sender:
                    del pd.swDFReporting # Outgoing doesn't report new
                    if hasattr(who.pd, 'swESMAReporting'):
                        del pd.swESMAReporting
                    if hasattr(who.pd, 'swHKMAReporting'):
                        del pd.swHKMAReporting
                    if hasattr(who.pd, 'swJFSAReporting'):
                        del pd.swJFSAReporting

                elif func == who.DealPickup:
                    # Can't change uni-usi on pickup
                    try:
                        del pd.swDFReporting.swUSI
                    except AttributeError: pass
            if who != self.sender:
                # swDFReporting is the new trade reporting details for incoming/remaining
                for k in ('swReportPET', 'swReportCONF', 'swReportLIFECYCLE'):
                    value = 'Yes if RCP' if who.reportingNew else 'Yes' if who.voluntaryNew else 'Do Not Report'
                    setattr(pd.swDFReporting, k, value)
                for k in ('swReportPTC', 'swReportCONF'):
                    value = 'Yes if ESMA' if who.isVisible() and not isFee else 'Do Not Report'
                    setattr(pd.swESMAReporting, k, value)
                setattr(pd.swESMAReporting, 'swObligatoryReporting', 'true' if who.isVisible() else 'false')
                if reportableHKMA:
                    for k in ('swReportPTC', 'swReportCONF'):
                        value = 'Yes if HKMA' if who.isVisible() and not isFee else 'Do Not Report'
                        setattr(pd.swHKMAReporting, k, value)
                    setattr(pd.swHKMAReporting, 'swObligatoryReporting', 'true' if who.isVisible() else 'false')
                for k in ('swReportPTC', 'swReportCONF'):
                    value = 'Yes if JFSA' if who.isVisible() and not isFee else 'Do Not Report'
                    setattr(pd.swJFSAReporting, k, value)
                setattr(pd.swJFSAReporting, 'swObligatoryReporting', 'true' if who.isVisible() else 'false')
                del pd.swDFReporting.swRegulatoryReportable
                del pd.swDFReporting.swReportRT

            # For reporting fee on novations the PFE must be set in true to generate reports
            if who.reportingFee:
                pd.swPriceFormingEvent = True

            return pd
        if func == who.DealAffirm and who != self.sender:
            return PrivateData(swDFReporting(swRegulatoryReportable=not isFee and (who.reportingNew if regulatoryReportable is None else regulatoryReportable)))
        # Leave the private data alone
        return PrivateData()

    def hackConfSWDML(self, who, dvh, swdml, venues=[ESMA, HKMA, JFSA, DF]):
        """ Hack out novation specific private data when completing the old/new deal """
        if swdml.find('<novation>') == -1:
            return swdml
        self.alterRCPs(swxml.GetNovationPartiesHrefMap(swdml, self.sender, self.incoming, self.receiver), self.sender)
        swdml = RemoveNode(swdml, '//swml:SWDML/swml:swTradeEventReportingDetails')
        dfinfo = deepcopy(self.dfinfo)
        esinfo = deepcopy(self.esinfo)
        hkinfo = deepcopy(self.hkinfo)
        jfinfo = deepcopy(self.jfinfo)
        for info in (self.dfinfo, self.esinfo, self.jfinfo, self.hkinfo):
            if who != self.sender and hasattr(info, 'swNewNovatedTradeReportingDetails'):
                info.swReportingRegimeInformation = info.swNewNovatedTradeReportingDetails.swReportingRegimeInformation
                delattr(info, 'swNewNovatedTradeReportingDetails')
        # concatenate with DF last so that swNovationFeeTradeReportingDetails (which is DF only) gets to be after both
        # venues' swReportingRegimeInformation tag - a kludge for now which passes schema validation.
        regInfo = self.concatVenues(venues)
        swdml = ImportFragmentAfter(swdml, '//swml:swLongFormTrade', regInfo, namespace='swml')
        self.dfinfo = dfinfo
        self.esinfo = esinfo
        self.hkinfo = hkinfo
        self.jfinfo = jfinfo
        if who == self.receiver and self.remainingAffirmWithChanges == True:
            swdml = RemoveNode(swdml, '//swml:SWDML//swml:nonReliance')
        return swdml

    def setNovRCP(self, sender, receiver, firstParty='partyA', secondParty='partyB'):
        self.setRCP(sender, receiver, firstParty, secondParty)
        # Cleanup any reporting from tests that ran prior to us
        for confRep in ('swNovationFeeTradeReportingDetails', 'swNewNovatedTradeReportingDetails'):
            if hasattr(self.DFINFO, confRep):
                delattr(self.DFINFO, confRep)

        if hasattr(self.ESINFO, 'swNewNovatedTradeReportingDetails'):
            delattr(self.ESINFO, 'swNewNovatedTradeReportingDetails')

        if hasattr(self.HKINFO, 'swNewNovatedTradeReportingDetails'):
            delattr(self.HKINFO, 'swNewNovatedTradeReportingDetails')

        if hasattr(self.JFINFO, 'swNewNovatedTradeReportingDetails'):
            delattr(self.JFINFO, 'swNewNovatedTradeReportingDetails')

    def hackNovPD(self, outgoing, incoming, remaining, newRemaining=None, regulatoryReportable=None,reportableHKMA=False):
        """ Install the hack to munge private data through the novation process """
        # Remaining can't set PFE/Fee reporting, so remove it
        for who in [remaining, newRemaining]:
            if hasattr(who, 'pd'):
                for k in ('swPriceFormingEvent', 'swFeeDFReporting'):
                    delattr(who.pd, k)
        for who in [outgoing, remaining, incoming, newRemaining]:
            if hasattr(who, 'pd'):
                who.oldpd = who.pd
                who.pd = functools.partial(self.hackPrivateData, regulatoryReportable=regulatoryReportable, reportableHKMA=reportableHKMA)


class PrimeBrokeredReportingBase(ReportingBase):
    def hackPBPrivateData(self, who, dvh, func, eb, pb, eu):
        """ Hack out PFE and PB/client reporting values for PB child deals """
        if not dvh:
            return who.oldpd # Initial submission
        isChildTrade = who.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, dvh).find('<swGiveUpTradeId>') != -1
        if isChildTrade and who == pb:
            # Determine if this is the EB-PB or PB-EU trade for the PB
            childId = pb.DealGetIDVersionsAndSide(dvh)[0]
            try:
                eb.DealGetVersionHandle(childId, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
                isEBPBTrade = True # EB can see it -> EB/PB child
            except APIError:
                isEBPBTrade = False # EB can't see it -> PB/EU child
            if isEBPBTrade:
                # Use the parent PD for the PB/EB child, removing PFE which can't be set,
                # and swPBClientDFReporting which only applies to the parent
                pd = deepcopy(who.oldpd)
                if hasattr(pd, 'swPriceFormingEvent'):
                    del pd.swPriceFormingEvent
                if hasattr(pd, 'swPBClientDFReporting'):
                    del pd.swPBClientDFReporting
                return pd # Use the parent PD for the PB/EB child
        elif not isChildTrade and who == eu:
            # The EB affirms the parent deal with the reporting prefs for their child
            pd = deepcopy(who.childpd)
            if hasattr(pd.swDFReporting, 'swRegulatoryReportable'):
                del pd.swDFReporting.swRegulatoryReportable
            if func == who.DealAffirm or func == who.DealAcceptAffirm:
                pd.swDFReporting.swRegulatoryReportable = who.reportingPBEU
            return pd
        elif not isChildTrade and who == pb:
            pd = deepcopy(who.oldpd)
            if hasattr(pd, 'swPBClientDFReporting'):
                if hasattr(pd.swPBClientDFReporting, 'swRegulatoryReportable'):
                    del pd.swPBClientDFReporting.swRegulatoryReportable
                if func == who.DealAccept or func == who.DealAcceptAffirm:
                    pd.swPBClientDFReporting.swRegulatoryReportable = who.reportingPBEU
            else:
                if func == who.DealAccept or func == who.DealAcceptAffirm:
                    pd.swPBClientDFReporting = swPBClientDFReporting(swRegulatoryReportable = who.reportingPBEU)
            return pd

        return getattr(who, 'childpd' if isChildTrade else 'oldpd', who.oldpd)

    def setPBRCP(self, eb, pb, eu, everyESMA='Yes if ESMA', everyHKMA='Yes if HKMA', everyJFSA='Yes if JFSA',
                 addUSI=True, addESMAUTI=True, addHKMAUTI=True, addJFSAUTI=True, venues=[DF], regulatoryReportable=None, reportableHKMA=None):
        """ Set the reporting party for the EB-PB and PB-EU deals"""
        for who in (eb, pb, eu):
            who.reportingPBEU, who.voluntaryPBEU = False, False
        # PB-EU
        ebBIC, pbBIC, euBIC = eb.bic, pb.bic, eu.bic
        self.setRCP(eu, pb, firstParty='partyB', secondParty='partyA')
        overrideRegulatoryReportable = regulatoryReportable if regulatoryReportable != None else True
        eu.reportingPBEU, eu.voluntaryPBEU, pb.reportingPBEU, pb.voluntaryPBEU = eu.reporting and overrideRegulatoryReportable, eu.voluntary, pb.reporting and overrideRegulatoryReportable, pb.voluntary
        self.fnArgs(addUSI=addUSI, addESMAUTI=addESMAUTI,addHKMAUTI=addHKMAUTI, addJFSAUTI=addJFSAUTI, venues=venues)
        self.dfinfoPBEU = self.concatVenues(venues)
        with SetDFData(self, every='Yes if RCP', everyESMA=everyESMA, everyHKMA=everyHKMA, everyJFSA=everyJFSA, pfe=None,
                       regulatoryReportable=regulatoryReportable if regulatoryReportable != None else None,
                       reportableHKMA=reportableHKMA if reportableHKMA != None else None):
            for who in (eu, pb):
                who.childpd = deepcopy(who.pd)
        # EB-PB
        eu.reporting, eu.voluntary = False, False
        eb.bic, pb.bic, eu.bic = ebBIC, pbBIC, euBIC
        self.setRCP(eb, pb, secondParty='partyC')

    def hackPBWDML(self, who, dvh, swdml):
        """ Hack in the EUs reporting data when they affirm the parent PB deal/amendment """
        if who != self.incoming or swdml.find('<swGiveUpTradeId>') != -1:
            return swdml
        swdml = RemoveNode(swdml, '//swml:SWDML/swml:swTradeEventReportingDetails')
        swdml = ImportFragmentAfter(swdml, '//swml:swLongFormTrade', self.dfinfoPBEU, namespace='swml')
        return swdml

    def submitPreamble(self, eb, pb, eu):
        for who in (eb, pb, eu):
            if hasattr(who.pd.swDFReporting, 'swRegulatoryReportable'):
                del who.pd.swDFReporting.swRegulatoryReportable
            if who == pb and (pb.reportingPBEU or pb.voluntaryPBEU):
                value = 'Yes if RCP' if pb.reportingPBEU else 'Yes if DF'
                pb.pd.swPBClientDFReporting = swPBClientDFReporting(swReportPET=value, swReportCONF=value)
            if who == pb:
                reporting = not who.isESMAExempt() and not eu.isESMAExempt() and who.isVisible()
                value = 'Yes if ESMA' if reporting else 'Do Not Report'
                pb.pd.swPBClientESMAReporting = swPBClientESMAReporting(swReportPTC=value, swReportCONF=value)
                reporting = not who.isHKMAExempt() and not eu.isHKMAExempt() and who.isVisible()
                value = 'Yes if HKMA' if reporting else 'Do Not Report'
                pb.pd.swPBClientHKMAReporting = swPBClientHKMAReporting(swReportPTC=value, swReportCONF=value)
                reporting = not who.isJFSAExempt() and not eu.isJFSAExempt() and who.isVisible()
                value = 'Yes if JFSA' if reporting else 'Do Not Report'
                pb.pd.swPBClientJFSAReporting = swPBClientJFSAReporting(swReportPTC=value, swReportCONF=value)
            who.oldpd = who.pd
            who.pd = lambda who, dvh, func: self.hackPBPrivateData(who, dvh, func, eb, pb, eu)

    def submitPostamble(self, eb, pb, eu):
        for who in (eb, pb, eu):
            who.pd = who.oldpd
            if hasattr(who.pd, 'swPBClientDFReporting'):
                del who.pd.swPBClientDFReporting
            if hasattr(who.pd, 'swPBClientESMAReporting'):
                del who.pd.swPBClientESMAReporting
            if hasattr(who.pd, 'swPBClientHKMAReporting'):
                del who.pd.swPBClientHKMAReporting
            if hasattr(who.pd, 'swPBClientJFSAReporting'):
                del who.pd.swPBClientJFSAReporting

    def submitDirectToPB(self, eb, pb, eu, path, **args):
        """ Submit a direct to PB deal handling private data munging """
        self.submitPreamble(eb, pb, eu)
        dvhs = CompletePrimeBrokeredDeal(eb, eu, pb, path, **args)
        self.submitPostamble(eb, pb, eu)
        return dvhs



def RunTestsIfEnabled():
    # Only run the test if our server is configured to run reports
    try:
        enabled = LoadConfigFile('tms_server.ini')['/server/enqueuereports']
    except KeyError:
        enabled = 'f'
    if enabled.lower() in ['y','yes','1','t','true']:
        PyAPITestProgram()
    else:
        print 'Skipping report eligibility tests, not enabled on tms'

