"""Functions for running in example deals in parallel."""

from pyapi.util import *
from pyapi.swxml import ReaddressDirectDeal, SampleTradeInfo, Parse, \
                        ReaddressNovationDeal, ReaddressBrokeredDeal, InstallNewBrokeredDealId, \
                        GenerateNewBrokeredDealId, GetRecipientsXml, GetValue, EvalXPath, PrivateData, \
                        GetPartyRoleHrefMap, GetNovationNewPartiesHrefMap, GetOrderedPartyHrefs, \
                        ReaddressPBDeal
from pyapi.deal import CompleteDirectDeal, GetRecXml, GetUserGroupId, CompleteBrokeredDeal, \
                       CompleteSwaptionCashExercise, CompleteNovationDeal, CompletePrimeBrokeredDeal, \
                       CompleteBrokeredStrategyDeal
import os
import os.path
import glob
import traceback

# An enum
class RunType(object):
    RT_NORMAL = 0
    RT_NOVATE = 1
    RT_PRIMEBROKER = 2
    RT_BACKLOADNOVATE = 3
    RT_OTCSUMMARY = 4
    RT_REMAININGNOVATE = 5

# The number of users to run in parallel for each kind of test.
# Each user runs in (total trade count)/(num users) trades.
NUM_SWBML_USERS = 12
NUM_USERS = {}
NUM_USERS[RunType.RT_NORMAL] = 4
NUM_USERS[RunType.RT_NOVATE] = 29
NUM_USERS[RunType.RT_BACKLOADNOVATE] = 2
NUM_USERS[RunType.RT_PRIMEBROKER] = 22
NUM_USERS[RunType.RT_OTCSUMMARY] = 1
NUM_USERS[RunType.RT_REMAININGNOVATE] = 29

PARTICIPANT_NUMS = {}

communities_config = []
community_id = 9000 # use 9000...9999 for sampler

PARTICIPANT_NUMS[RunType.RT_NORMAL] = community_id
for i in xrange(NUM_USERS[RunType.RT_NORMAL]):
    communities_config.append({
        'community_id': community_id,
        'users_nums': {'banks': 2, 'dealerapis': 1, 'clearinghouses': 1},
        'users_config': {
            'mcas': ['All'],
            'permissions': ['BreakOverride.Enter', 'NonDeliverable',  'Trade.AffirmAllocations',
                            'Trade.ZeroCouponIRS'],
            'attributes': {'IndependentAmount': 'T'}
        }
    })
    community_id += 1


PARTICIPANT_NUMS[RunType.RT_NOVATE] = community_id
for i in xrange(NUM_USERS[RunType.RT_NOVATE]):
    communities_config.append({
        'community_id': community_id,
        'users_nums': {'banks': 3, 'dealerapis': 1, 'dealsinks': 1, 'clearinghouses': 1},
        'users_config': {
            'mcas': ['All'],
            'permissions': ['BreakOverride.Enter', 'NonDeliverable', 'Trade.AffirmAllocations',
                            'Trade.CapFloorStraddle', 'Trade.OutsideNovate', 'Trade.ZeroCouponIRS'],
            'attributes': {'IndependentAmount': 'T'},
            'participant_attributes': {'Amortising': 'T','BreakOverride.Accept': 'T',
                                       'Receive.USNotional': 'T', 'Trade.USNotional': 'T'},
        }
    })
    community_id += 1


PARTICIPANT_NUMS[RunType.RT_BACKLOADNOVATE] = community_id
for i in xrange(NUM_USERS[RunType.RT_BACKLOADNOVATE]):
    communities_config.append({
        'community_id': community_id,
        'users_nums': {'banks': 3, 'dealerapis': 1, 'dealsinks': 1, 'clearinghouses': 1},
        'users_config': {
            'mcas': ['All'],
            'permissions': ['BreakOverride.Enter', 'NonDeliverable', 'Trade.AffirmAllocations',
                            'Trade.CapFloorStraddle', 'Trade.OutsideNovate', 'Trade.ZeroCouponIRS'],
            'attributes': {'IndependentAmount': 'T'},
            'participant_attributes': {'Amortising': 'T','BreakOverride.Accept': 'T',
                                       'Receive.USNotional': 'T', 'Trade.USNotional': 'T'},
            'num_banks_le': 2,  # remaining novate
        }
    })
    community_id += 1


PARTICIPANT_NUMS[RunType.RT_PRIMEBROKER] = community_id
for i in xrange(NUM_USERS[RunType.RT_PRIMEBROKER]):
    communities_config.append({
        'community_id': community_id,
        'users_nums': {'banks': 3, 'dealerapis': 1, 'dealsinks': 1, 'clearinghouses': 1},
        'users_config': {
            'mcas': ['All'],
            'permissions': ['BreakOverride.Enter', 'NonDeliverable', 'Trade.AffirmAllocations',
                            'Trade.CapFloorStraddle', 'Trade.ZeroCouponIRS'],
            'attributes': {'IndependentAmount': 'T'},
            'participant_attributes': {'Amortising': 'T', 'BreakOverride.Accept': 'T',
                                       'Receive.USNotional': 'T', 'Trade.USNotional': 'T'},
        }
    })
    community_id += 1


PARTICIPANT_NUMS[RunType.RT_OTCSUMMARY] = community_id
for i in xrange(NUM_USERS[RunType.RT_OTCSUMMARY]):
    communities_config.append({
        'community_id': community_id,
        'users_nums': {'banks': 3, 'dealerapis': 1, 'dealsinks': 1, 'clearinghouses': 1},
        'users_config': {
            'mcas': ['All'],
            'permissions': [],
            'attributes': {},
            'ai_users': ['bankAdapi1'],
        }
    })
    community_id += 1


PARTICIPANT_NUMS[RunType.RT_REMAININGNOVATE] = community_id
for i in xrange(NUM_USERS[RunType.RT_REMAININGNOVATE]):
    communities_config.append({
        'community_id': community_id,
        'users_nums': {'banks': 2, 'singlesided': 1, 'dealerapis': 1, 'dealsinks': 1, 'clearinghouses': 1},
        'users_config': {
            'mcas': ['All'],
            'permissions': ['BreakOverride.Enter', 'NonDeliverable', 'SingleSidedDeal.Trade',
                            'Trade.AffirmAllocations',  'Trade.CapFloorStraddle', 'Trade.OutsideNovate',
                            'Trade.ZeroCouponIRS'],
            'attributes': {'IndependentAmount': 'T'},
            'participant_attributes': {'Amortising': 'T','BreakOverride.Accept': 'T',
                                       'Receive.USNotional': 'T', 'Trade.USNotional': 'T'},
        }
    })
    community_id += 1


PARTICIPANT_NUMS['broker'] = community_id
for i in xrange(NUM_SWBML_USERS):
    communities_config.append({
        'community_id': community_id,
        'users_nums': {'banks': 2, 'brokers': 1, 'dealerapis': 1, 'clearinghouses': 1, 'brokerapis': 1},
        'users_config': {
            'mcas': ['All'],
            'permissions': ['BreakOverride.Enter', 'NonDeliverable', 'Trade.AffirmAllocations',
                            'Trade.ZeroCouponIRS'],
            'attributes': {'IndependentAmount': 'T'},
            'participant_attributes': {'Trade.Strategy': 'T', 'Receive.Strategy': 'T'},
            'noclearing_products': ['Equity Index Option']
        }
    })
    community_id += 1


def GetSamples(sample_trade_wildcards):
    """Get a list of matching files from directories"""
    trades = []
    for sample_trade_wildcard in sample_trade_wildcards:
        trades.extend(glob.glob(PyAPITestCase.srcFilePath(sample_trade_wildcard)))
    return trades

def DivideList(l, n):
    """Split a list into n sublists"""
    return [l[x::n] for x in range(n)]

def GetSWBMLStrategySamples():
    """Get the list of SWBML strategy samples"""
    sample_trade_wildcards = [
        'sample_trades/valid/swbml/*/Equity_*/*Strategy*.xml.swbml.xml',
    ]
    return GetSamples(sample_trade_wildcards)

def GetSWBMLSamples(userNum=None):
    """Get the list of SWBML samples"""
    assert(userNum is None or (userNum > 0 and userNum <= NUM_SWBML_USERS))

    sample_trade_wildcards = [
        'sample_trades/valid/swbml/*/*/*.xml.swbml.xml',
        'sample_trades/invalid/swbml/*/*/*.xml.swbml.xml',
    ]
    samples = GetSamples(sample_trade_wildcards)
    samples = [sample for sample in samples if os.path.split(sample)[1].find('Strategy') == -1]
    if userNum is None:
        return samples
    return DivideList(samples, NUM_SWBML_USERS)[userNum - 1]

FAILING_SF_WORKAROUND = """
3.1/Irs/BRL.xml.swdml.xml
4.9/EquitySwap/_SF_EuPrivFloatNonStubOR4_9.xml.swdml.xml
""".strip().split('\n')

def GetSWDMLSamples(userNum=None, runType=RunType.RT_NORMAL):
    """Get the list of SWDML samples"""
    assert(userNum is None or (userNum > 0 and userNum <= NUM_USERS[runType]))
    sample_trade_wildcards = {}
    sample_trade_wildcards[RunType.RT_NORMAL] = [
        'sample_trades/valid/swdml/*/*/*.xml.swdml.xml',
        'sample_trades/valid/sf_swdml/*/*/*.xml.swdml.xml',
        'sample_trades/invalid/sf_swdml/*/*/*.xml.swdml.xml',
        'sample_trades/invalid/swdml/*/*/*.xml.swdml.xml',
    ]
    sample_trade_wildcards[RunType.RT_BACKLOADNOVATE] = [
        'sample_trades/valid/swdml/4.2/Offline_Trade_Rates/*.xml.swdml.xml',
        'sample_trades/valid/swdml/4.9/Offline_Trade_Credit/*.xml.swdml.xml',
        'sample_trades/invalid/swdml/4.9/Offline_Trade_Credit/*.xml.swdml.xml',
    ]
    sample_trade_wildcards[RunType.RT_OTCSUMMARY] = [
        'sample_trades/valid/swdml/4.9/Offline_Trade_Credit_Summary/*.xml.swdml.xml',
        'sample_trades/invalid/swdml/4.9/Offline_Trade_Credit_Summary/*.xml.swdml.xml'
    ]

    # All directories are included here except "offline_*" in 4.2 and 4.9 and "Dispersion_Variance_Swap" in 4.9.
    sample_trade_wildcards[RunType.RT_NOVATE] = [
        'sample_trades/valid/swdml/3.0/*/*.xml.swdml.xml',
        'sample_trades/valid/swdml/4.2/CapFloor/*.xml.swdml.xml',
        'sample_trades/valid/swdml/4.2/Cross_Currency_Basis_Swap/*.xml.swdml.xml',
        'sample_trades/valid/swdml/4.2/Cross_Currency_IRS/*.xml.swdml.xml',
        'sample_trades/valid/swdml/4.2/FRA/*.xml.swdml.xml',
        'sample_trades/valid/swdml/4.2/OIS/*.xml.swdml.xml',
        'sample_trades/valid/swdml/4.2/SingleCurrencyInterestRateSwap/*.xml.swdml.xml',
        'sample_trades/valid/swdml/4.2/Single_Currency_Basis_Swap/*.xml.swdml.xml',
        'sample_trades/valid/swdml/4.2/Swaption/*.xml.swdml.xml',
        'sample_trades/valid/swdml/4.2/ZC_Inflation_Swap/*.xml.swdml.xml',
        'sample_trades/valid/swdml/4.9/Equity*/*.xml.swdml.xml',
        'sample_trades/valid/swdml/4.9/Index*Swap/*.xml.swdml.xml',
        'sample_trades/valid/swdml/4.9/Share*Swap/*.xml.swdml.xml',
        'sample_trades/valid/swdml/4.9/DispersionVarianceSwap/*.xml.swdml.xml',
    ]

    sample_trade_wildcards[RunType.RT_REMAININGNOVATE] = sample_trade_wildcards[RunType.RT_NOVATE]

    sample_trade_wildcards[RunType.RT_PRIMEBROKER] = [
        'sample_trades/valid/swdml/3.0/FRA/*.xml.swdml.xml',
        'sample_trades/valid/swdml/3.0/OIS/*.xml.swdml.xml',
        'sample_trades/valid/swdml/3.0/SingleCurrencyInterestRateSwap/*.xml.swdml.xml',
        'sample_trades/valid/swdml/3.0/Swaption/*.xml.swdml.xml',
        'sample_trades/valid/swdml/4.2/CapFloor/*.xml.swdml.xml',
        'sample_trades/valid/swdml/4.2/FRA/*.xml.swdml.xml',
        'sample_trades/valid/swdml/4.2/OIS/*.xml.swdml.xml',
        'sample_trades/valid/swdml/4.2/SingleCurrencyInterestRateSwap/*.xml.swdml.xml',
        'sample_trades/valid/swdml/4.2/Single_Currency_Basis_Swap/*.xml.swdml.xml',
        'sample_trades/valid/swdml/4.2/Swaption/*.xml.swdml.xml',
        'sample_trades/valid/swdml/4.2/ZC_Inflation_Swap/*.xml.swdml.xml',
        'sample_trades/valid/swdml/4.6/CDS_*/*.xml.swdml.xml',
        'sample_trades/valid/swdml/4.9/CDS_*/*.xml.swdml.xml',
        #'sample_trades/valid/swdml/*/Index_Dividend_Swap/1_IndexDivSwap001_Europe.xml.swdml.xml',
        #'sample_trades/valid/swdml/*/Index_Dividend_Swap/4.*_IDS_EUR_3period.xml.swdml.xml',
        #'sample_trades/valid/swdml/*/Index_Dividend_Swap/4.*_IDS_JPY.xml.swdml.xml',
        #'sample_trades/valid/swdml/*/Index_Dividend_Swap/4.*_IDS_JPY_RevisedMCA.xml.swdml.xml',
        #'sample_trades/valid/swdml/*/Index_Dividend_Swap/4_SWML_IndexDivSwap001_Europe.xml.swdml.xml',
        #'sample_trades/valid/swdml/*/Index_Dividend_Swap/5_SWML_IndexDivSwap002_Europe.xml.swdml.xml',
        #'sample_trades/valid/swdml/*/Index_Dividend_Swap/6_IDS3_Japan_No_Breakout.xml.swdml.xml',
        #'sample_trades/valid/swdml/*/Share_Dividend_Swap/1_ShareDivSwap001_Europe.xml.swdml.xml',
        #'sample_trades/valid/swdml/*/Share_Dividend_Swap/2_ShareDivSwap002_Europe.xml.swdml.xml',
        #'sample_trades/valid/swdml/*/Share_Dividend_Swap/4.*_SDS_EUR_NoBreakout.xml.swdml.xml',
        #'sample_trades/valid/swdml/*/Share_Dividend_Swap/4_SWML_ShareDivSwap001_Europe.xml.swdml.xml',
    ]

    exclude_samples = []
    wildcards = sample_trade_wildcards[runType]
    # An optimisation, because testing novation also tests the direct deal
    if runType == RunType.RT_NORMAL:
        exclude_list = sample_trade_wildcards[RunType.RT_NOVATE]
        exclude_list.extend(sample_trade_wildcards[RunType.RT_BACKLOADNOVATE])
        exclude_list.extend(sample_trade_wildcards[RunType.RT_OTCSUMMARY])
        exclude_samples = GetSamples(exclude_list)

        # FIXME Bug 45864
        exclude_samples += [PyAPITestCase.srcFilePath(
                              'sample_trades/valid/sf_swdml/%s' % failing)
                            for failing in FAILING_SF_WORKAROUND]

    samples = GetSamples(wildcards)
    samples = [sample for sample in samples if sample not in exclude_samples and not os.path.split(sample)[0].endswith('Strategy')]
    numUsers = NUM_USERS[runType]
    if userNum is None:
        return samples
    return DivideList(samples, numUsers)[userNum - 1]

def SkipNovateByProductType(xml):
    """ Returns True for the list of products that can't be novated """
    skipProductTypes = ["CapFloor"]
    productType = GetValue(xml, "swProductType")
    if productType in skipProductTypes:
        return True
    return False

def SkipByProductTags(xml, skipTags):
    """ Returns True for amortising/accreting and allocation trades """
    for tag in skipTags:
        if EvalXPath(xml, tag):
            return True
    return False

def SkipNovateByProductTags(xml):
    """ Returns True for amortising/accreting and allocation trades """
    skipTags = ["//fpml:notionalStepSchedule/fpml:step", "//fpml:step/fpml:stepDate", "//swml:swAllocations", "//swml:swAutoSendForClearing"]
    return SkipByProductTags(xml, skipTags)

def SkipNovate(xml):
    """ Parse xml and decide if this needs to be skipped """
    return SkipNovateByProductType(xml) or SkipNovateByProductTags(xml)

def DoChecks(step, sessions, inf, draft_dvh=None, dvhs=None, a=None, b=None, swmls=None):
    if not inf.pyapiTags.get('checks', {}).get(step, []):
        return

    def swmls_gen():
        for deal in (dvhs or []):
            dvhA = deal[a]
            dvhB = deal[b]
            yield Parse(sessions[len(sessions)-2].DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, dvhA))
            if dvhB:
                yield Parse(sessions[len(sessions)-1].DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, dvhB))
        for swml in (swmls or []):
            yield Parse(swml)
        if draft_dvh:
            yield Parse(sessions[0].DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, draft_dvh))

    for swml in swmls_gen():
        for chk in inf.pyapiTags.get('checks', {}).get(step, []):
            # Check XPath result
            result = EvalXPath(swml, chk)
            if not result:
                hint = ''
                if '=' in chk:
                    # Try extracting some helpful information besides True/False
                    sub_expr = chk.rsplit('=', 1)[0]
                    try:
                        sub_result = EvalXPath(swml, sub_expr)
                        hint = '; %s=%s' % (sub_expr, sub_result)
                    except Exception as e:
                        pass
                raise NonFatalError("check failed: %s (xpath result '%s' "
                                    "doesn't evaluate to True%s)\n" % (chk, result, hint))


class NonFatalError(Exception):
    pass


def run_on_all_samples(processing_func):
    """
    Decorator to run the processing function on all sample trades.
    1. Iterate over trades; sets self.currentSample
    2. Move on to next trade if non-fatal error
    3. Abort if fatal error
    4. Raise at the end if non-fatal error occurred
    """
    def run_on_all_samples_inner(self, *args, **kwargs):
        self.non_fatal_errors = []
        for sample in self.samples:
            self.currentSample = sample
            sample_path = os.path.relpath(sample, os.getenv('SW_UNIT_TEST_SRCROOT'))
            try:
                # no return
                processing_func(self, *args, **kwargs)
            except NonFatalError as e:
                print 'Sampler: Continuing with remaining trades'
                print
                self.non_fatal_errors.append((sample_path, e))
                continue
            except Exception as e:
                print 'Sampler: Giving up on remaining trades'
                raise
        if self.non_fatal_errors:
            raise Exception("Sampler failed with following errors:\n" + "\n".join([
                    "%s: %s" % (sample_path, error.message)
                    for sample_path, error in self.non_fatal_errors]))
    run_on_all_samples_inner.__name__ = processing_func.__name__
    return run_on_all_samples_inner


def handle_errors(processing_func):
    """
    Decorator to handle errors when processing a single sample trade.
    1. Load sample trade
    2. Reraise as NonFatalErrors:
       a. if loading fails
       b. if processing_func throws NonFatalError
       c. if a non-fatal APIError is raised
       d. if expected error not raised
    3. Log stack trace for non-fatal errors
    4. Reraise everything else as is
    """
    def handle_errors_inner(self, *args, **kwargs):
        sample_path = os.path.relpath(self.currentSample, os.getenv('SW_UNIT_TEST_SRCROOT'))
        try:
            with open(self.currentSample) as opened:
                sample = SampleTradeInfo(opened.read(), self.currentSample).populate()
                self.currentSample = sample
        except Exception as e:
            print '%s: %s' % (sample_path, e)
            print traceback.format_exc()
            raise NonFatalError('Error parsing sample trade: %s' % e)

        try:
            # no return
            processing_func(self, *args, **kwargs)
        except NonFatalError as e:
            print '%s: %s' % (sample_path, e)
            print traceback.format_exc()
            raise
        except APIError as e:
            if e.return_code_str == sample.expectedError:
                # happy path
                return
            elif e.return_code not in self.fatalErrors:
                print '%s: %s "%s"' % (sample_path, e.return_code_str, e.specifics)
                print traceback.format_exc()
                raise NonFatalError('Unexpected error raised: %s' % e)
            else: # e.return_code in self.fatalErrors:
                print '%s: %s "%s"' % (sample_path, e.return_code_str, e.specifics)
                raise
        except Exception as e:
            print '%s: %s' % (sample_path, e)
            # Anything not handled here is treated as fatal
            raise
        else:
            if sample.expectedError is not None:
                msg = 'Expected error not raised: %s' % sample.expectedError
                print '%s: %s' % (sample_path, msg)
                raise NonFatalError(msg)
            # else: happy path
            return
    handle_errors_inner.__name__ = processing_func.__name__
    return handle_errors_inner


# Wrapper functions required to homogenise the SubmitNew*Deal functions
def SubmitOnlyDirectDeal(xml, sessions):
    return sessions[0].SubmitNewDirectDeal(xml, PrivateData(sessions[0]), GetRecXml(sessions[1], '_1'), "")

def SubmitOnlyBrokeredDeal(xml, sessions):
    return sessions[0].SubmitNewBrokeredDeal(GetRecXml(sessions[1], '_1'), GetRecXml(sessions[2], '_2'), xml)

class SampleProcessor(object):
    """ Class to handle common processing tasks for samples """

    fatalErrors = ( swig_pyapi.SWERR_Timeout,
                    swig_pyapi.SWERR_InternalError,
                    swig_pyapi.SWERR_NotLoggedIn,
                    swig_pyapi.SWERR_UserLoggedOut,
                    swig_pyapi.SWERR_LostConnection, )


    def __init__(self, samples):
        self.samples = samples
        self.non_fatal_errors = []


    def _clear_notifications(self, *sessions):
        """ Prevent notification build up from unrelated tests. """
        for session in sessions:
            if session is not None:
                session.clearNotifications()


    @run_on_all_samples
    @handle_errors
    def ProcessSamplesImpl(self, ReaddressDeal, SubmitOnlyDeal, completeFunc, InstallNewBrokeredDealId,
                           users, incoming=None, intermediary=None, newRemainingLE=None, partial=False):
        """Process a set of swdml or swbml sample trades

        ReaddressDeal - Function to call to readdress deal, may be None
        SubmitOnlyDeal - Function to call to submit deal only
        completeFunc - Function to call to complete deal
        InstallNewBrokeredDealId - Should be either swxml.InstallNewBrokeredDealId or None for direct deals
        users - List of user ids, sender/receiverA/receiverB
        """
        inf = self.currentSample
        trade = self.currentSample.path
        self._clear_notifications(incoming, intermediary, newRemainingLE, *users)

        sessions = users[:]
        initial_sessions = sessions[:]
        if incoming: sessions.append(incoming)
        if intermediary: sessions.append(intermediary)

        xml = ReaddressDeal(inf.xml, *sessions) if ReaddressDeal else inf.xml
        draft_dvh = None
        if inf.isShortForm:
            # Submit as draft - that's only way to submit sf directly
            # draft_dvh is used by DoChecks
            draft_dvh = sessions[0].SubmitDraftNewDeal(xml, PrivateData(), sessions[1], '')
            # Our swdml is actually short form swdml, convert it to
            # long form and re-parse the xml
            swdml = sessions[0].GetLongFromShortSWDMLEx(xml, sessions[1],  swig_pyapi.SWML_RECOMMENDED)
            xml = Parse(swdml)

        if sessions[1].singleSided:
            # FIXME: import the element instead if not present
            xml = swxml.SetValue(xml, 'swManualConfirmationRequired', 'true')
            # FIXME: the submit_only is for ClearingTakeUp trades which error with PermissionError on Affirm and
            # then claim the action is unavailable...
            if inf.pyapiTags['submit_only'] or SkipNovate(xml): return

        if InstallNewBrokeredDealId:
            xml, brokerId = InstallNewBrokeredDealId(xml)

        if inf.pyapiTags['submit_only']:
            dvh = SubmitOnlyDeal(xml, sessions)
            #if inf.pyapiTags.get('checks', {}).get('before_affirm') and not dvh:
            #    raise NonFatalError("Cannot do 'before_affirm' checks without DVH. Don't use broker + submit_only + checks.")
            #if dvh:
            #    DoChecks('before_affirm', initial_sessions, inf, draft_dvh, {dvh: {'A': dvh, 'B': None}}, 'A', 'B')
            if inf.pyapiTags.get('checks', {}).get('submitted') and not dvh:
                raise NonFatalError("Checks are forbidden for 'submit_only' trades.")
        else:
            completeDealSessions = sessions
            if intermediary and not inf.pyapiTags['skip_primebroker']:
                # PB requires readdressing after AddGiveUpXML to set party hrefs in allocations
                xml = ReaddressPBDeal(xml, sessions[0], sessions[1], sessions[2])
                CompletePrimeBrokeredDeal(sessions[0], sessions[1], sessions[2], xml)
            else:
                if incoming or intermediary:
                    completeDealSessions = sessions[:-1]
                kwargs = {'withdrawAndResubmit': True, 'swmls': {}}
                if inf.pyapiTags.get('checks', {}).get('before_affirm'):
                    ran = [False] # run once before first affirm
                    def beforeAffirm(dvh, swdml, **kwargs):
                        if not ran[0]:
                            DoChecks('before_affirm', initial_sessions, inf, draft_dvh, swmls=[swdml])
                            # run once before first affirm
                            kwargs['beforeAffirm'].ran[0] = True
                        return dvh
                    beforeAffirm.ran = ran
                    kwargs['beforeAffirm'] = beforeAffirm
                kwargs['affirmWithSwdml'] = True
                deal = completeFunc(*(completeDealSessions+[xml]), **kwargs)
                if inf.pyapiTags['cash_exercise']:
                    outgoingDvh = deal['sender']
                    CompleteSwaptionCashExercise(sessions[0], sessions[1], outgoingDvh)
                skipRemainingNovate = sessions[1].singleSided and \
                                      inf.pyapiTags['skip_remaining_novate']
                if incoming and not inf.pyapiTags['skip_novate'] and not SkipNovate(xml) and not skipRemainingNovate:
                    def do_novation(*args):
                        copy_premium = inf.pyapiTags['copy_premium_to_new_trade']
                        kwargs = {} if copy_premium is None else {'copy_premium_to_new_trade':str(copy_premium).lower()}
                        kwargs['partial'] = partial
                        # receiver is single sided so novate as remaining
                        outgoing, remaining = sessions[0], sessions[1]
                        if sessions[1].singleSided:
                            outgoing, remaining = sessions[1], sessions[0]
                        partyHrefs = GetNovationNewPartiesHrefMap(xml, is4Way=len(args)>0)
                        return CompleteNovationDeal(outgoing, sessions[2], remaining, (outgoingDvh, xml), partyHrefs=partyHrefs, *args, **kwargs)
                    outgoingDvh = deal['sender']
                    if inf.pyapiTags['4way_novate']:
                        do_novation(sessions[1], newRemainingLE)
                    else:
                        do_novation()

    def ProcessSWBMLSamples(self, sender, receiverA, receiverB):
        return self.ProcessSamplesImpl(
                ReaddressBrokeredDeal,
                SubmitOnlyBrokeredDeal,
                CompleteBrokeredDeal,
                InstallNewBrokeredDealId,
                [sender, receiverA, receiverB])

    def ProcessSWBMLSamplesSubmitOnly(self, sender, receiverA, receiverB, noReaddress):
        return self.ProcessSamplesImpl(
                None if noReaddress else ReaddressBrokeredDeal,
                SubmitOnlyBrokeredDeal,
                CompleteBrokeredDeal,
                InstallNewBrokeredDealId,
                [sender, receiverA, receiverB])

    def ProcessSWDMLSamples(self, sender, receiver, incoming=None, intermediary=None, runType=None, newRemainingLE=None, partial=False):
        if runType == RunType.RT_BACKLOADNOVATE:
            return self.ProcessBackloadAndNovateSamples(sender, receiver, incoming, newRemainingLE, False)
        elif runType == RunType.RT_OTCSUMMARY:
            return self.ProcessOTCSummarySamples(sender, receiver, incoming, False)
        else:
            def readdress(swdml, *parties):
                hrefs = GetOrderedPartyHrefs(GetPartyRoleHrefMap(swdml))
                return ReaddressDirectDeal(swdml, *parties, partyHrefs=hrefs)
            return self.ProcessSamplesImpl(
                readdress,
                SubmitOnlyDirectDeal,
                CompleteDirectDeal,
                None,
                [sender, receiver],
                incoming, intermediary, newRemainingLE, partial)

    def ProcessSWDMLSamplesSubmitOnly(self, sender, receiver, noReaddress, incoming,
                                intermediary, newRemainingLE=None, partial=False):
        def readdress(swdml, *parties):
            hrefs = GetOrderedPartyHrefs(GetPartyRoleHrefMap(swdml))
            return ReaddressDirectDeal(swdml, *parties, partyHrefs=hrefs)
        return self.ProcessSamplesImpl(
                None if noReaddress else readdress,
                SubmitOnlyDirectDeal,
                CompleteDirectDeal,
                None,
                [sender, receiver],
                incoming, intermediary, newRemainingLE, partial)


    def ProcessBrokeredStrategies(self, broker, receiverA, receiverB):
        """Process a set of swbml strategy trades

        SWBML strategy trades are a special case as they work completely
        differently to swdml/swbml trades. Each single 'strategy trade'
        is represented by N swbml files, one for each leg of the strategy,
        which need to be submitted to the API one by one with matching
        broker trade IDs before the deal can be completed. The legs of the
        same trade are identified using the swbBrokerTradeId tag, although
        before they are actually submitted this is replaced by a new
        unique generated value.

        """
        trades = {}
        self.ProcessBrokeredStrategiesImpl(trades, broker, receiverA, receiverB)
        if trades:
            raise NonFatalError('trade with broker trade ids %s is incomplete' % trades.keys())


    @run_on_all_samples
    @handle_errors
    def ProcessBrokeredStrategiesImpl(self, trades, broker, receiverA, receiverB):
        inf = self.currentSample
        self._clear_notifications(broker, receiverA, receiverB)

        if not inf.brokerTradeId or not inf.brokerLegId or not inf.totalLegs:
            raise NonFatalError('trade does not have brokerTradeId/brokerLegId/totalLegs')

        # Add a record to trades for the leg, checking for errors
        if inf.brokerTradeId not in trades:
            trades[inf.brokerTradeId] = (inf.totalLegs, {})
        elif trades[inf.brokerTradeId][0] != inf.totalLegs:
            raise NonFatalError('Trade has a different leg total for broker trade id %s' % inf.brokerTradeId)

        legs = trades[inf.brokerTradeId][1]
        if inf.brokerLegId in legs:
            raise NonFatalError('Trade is a repeat of leg %s for broker trade id %s' % (inf.brokerLegId, inf.brokerTradeId))

        legs[inf.brokerLegId] = inf
        if len(legs.keys()) != int(inf.totalLegs):
            return # Haven't collected all legs yet

        legIds = [str(x) for x in range(1, int(inf.totalLegs) + 1)]
        if set(legIds) != set(legs.keys()):
            raise NonFatalError('non-sequential legIds present for broker trade id %s' % inf.brokerTradeId)

        newId = GenerateNewBrokeredDealId()
        address = lambda leg: InstallNewBrokeredDealId(ReaddressBrokeredDeal(leg.xml, broker, receiverA, receiverB), newId)[0]
        swbmls = [address(legs[i]) for i in legIds]
        CompleteBrokeredStrategyDeal(broker, receiverA, receiverB, swbmls, affirmWithSwdml=True)
        del trades[inf.brokerTradeId]


    @run_on_all_samples
    @handle_errors
    def ProcessBackloadAndNovateSamples(self, outgoing, remaining, incoming, newRemainingLE, noReaddress):
        """Submits a backload and novate deal"""
        inf = self.currentSample
        self._clear_notifications(outgoing, remaining, incoming)

        newRemaining=None
        if inf.pyapiTags['4way_novate']:
            partyHrefs = GetNovationNewPartiesHrefMap(inf.xml, True)
            swdml = ReaddressNovationDeal(inf.xml, outgoing, incoming, remaining, True, newRemainingLE,
                    isNovationCurrency=True, group_id_cb=GetUserGroupId, partyHrefs=partyHrefs)
            recipXml = swxml.GetNovationRecipientsXml(swdml, outgoing, incoming, remaining,
                    is4Way=True, partyHrefs=partyHrefs)
            newRemaining = remaining
        else:
            partyHrefs = GetPartyRoleHrefMap(inf.xml)
            partyHrefs.update(GetNovationNewPartiesHrefMap(inf.xml, False))
            recipXml = GetRecipientsXml([GetRecXml(outgoing, partyHrefs['transferor']),
                                         GetRecXml(incoming, partyHrefs['transferee']),
                                         GetRecXml(remaining, partyHrefs['remainingParty'])])
            partyHrefs = GetOrderedPartyHrefs(partyHrefs, is_novation=True)
            swdml = inf.xml if noReaddress else ReaddressDirectDeal(inf.xml, outgoing, incoming, remaining, partyHrefs=partyHrefs)
        dvh = outgoing.SubmitNewBackloadAndNovateDeal(swdml, PrivateData(outgoing), recipXml, "")
        CompleteNovationDeal(outgoing, incoming, remaining, dvh, newRemaining, isNovationConsentDeal=True)


    @run_on_all_samples
    @handle_errors
    def ProcessOTCSummarySamples(self, incoming, outgoing, remaining, noReaddress):
        """Submits an Offline Trade Credit Summary deal"""
        inf = self.currentSample
        self._clear_notifications(incoming, outgoing, remaining)

        if not inf.pyapiTags['submit_only']:
            raise NonFatalError('trade is not marked submit_only')

        # Note rearrangement of incoming/outgoing/remaining user ids. sender is the incoming party;
        # the other two parties are used only for readdressing the deal.
        # Summary trades are currently submit only.

        hrefs = GetPartyRoleHrefMap(inf.xml)
        swdml = ReaddressDirectDeal(inf.xml, outgoing, incoming, remaining)
        outgoing.SubmitNewDirectDeal(swdml, PrivateData(outgoing), GetRecXml(incoming, hrefs['transferee']), '')
        swdml = inf.raw_xml if noReaddress else ReaddressDirectDeal(swdml, incoming, outgoing, remaining)
        incoming.SubmitNewMatchDeal(swdml, PrivateData(outgoing), GetRecXml(outgoing, hrefs['transferor']), '')
