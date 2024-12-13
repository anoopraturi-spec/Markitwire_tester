import time
from functools import wraps
from nose.util import tolist
from nose.plugins.skip import SkipTest
from nose.plugins.attrib import attr
from core.utils import assertAllInList
from core.test_decorators import set_test_attrib


allowed_values = {
    'workflow':              ['MQGateway', 'RequestRouter', 'RequestHandler', 'ResponseRouter', 'ResponseHandler',
                              'Notification', 'Audit', 'TradeCache', 'Matching', 'TradeDataUpload', 'AccountDataUpload',
                              'MatchingWorkflow', 'ClearingWorkflow', 'PrimeBrokerWorkflow', 'ReportingWorkflow',
                              'ExerciseWorkflow', 'TradeData', 'MatchData', 'Upload', 'Session', 'Accounts',
                              'Relationships', 'Entitlements', 'RawStorage', 'TradeState', 'EventAudit',
                              'Configuration', 'Logging', 'Metrics', 'UserInterface', 'Messaging', 'Caching',
                              'Indexing', 'APIGateway', 'Authentication', 'Authorisation'],
    'system_type':           ['Matching', 'FXOptionExercise', 'FXAffirmation'],
    'system_function':       ['Bilateral Trade', 'Allocated Trade', 'Single Sided Block Trade', 'PTE: DeClear',
                              'PTE: Cancellation', 'PTE: Amendment', 'PTE: Termination (Full/Partial)',
                              'PTE: Outside Termination', 'PTE: Novation (3-way)', '4-Way Novation',
                              'PTE: Partial Novation', 'PTE: Outside Novation', 'PTE: Exit', 'PTE: Disable',
                              'PTE: Increase', 'PTE: Outside Increase', 'PTE: Credit Exercise', 'FX Exercise',
                              'FX Expiry', 'PTE: Fee Amendment', 'TIW Events', 'VIT', 'Tri-party Ticket',
                              'Bulk Novations', 'Bulk Actions (Reactivate/Amendment)', 'Backloading', 'TRI Rename',
                              'Workflow Update', 'Account Swing', 'Snapshot Messages', 'Reporting Update', 'Netting',
                              'Knockin/out', 'Messaging Functionality (Chat)'],
    'system_workflow':       ['Matching', 'PB Acceptance', 'CB Acceptance'],
    'scenario_type':         ['Positive', 'Negative'],
    'trade_product':         ['FXOption', 'FXNDO', 'Barriers', 'NDBarrier', 'Digitals', 'Spot', 'Forward', 'NDForward',
                              'CDS Single Name', 'CDS Index', 'CDS Index Tranche', 'Index Swaptions',
                              'Single Name Swaptions', 'Recovery Lock', 'Recovery Swap', 'CMBS', 'RMBS', 'ECMBS',
                              'ERMBS', 'LCDS', 'Bullet LCDS', 'ELCDS', 'iBoxx', 'S&P', 'PrimeX', 'MBX', 'IOS', 'PO'],
    'submission':            ['MQ', 'GUI', 'CSV', 'NCM', 'SWIFT'],
    'validation':            ['Schema-v10 (Credit)', 'Schema-v11 (Credit)', 'Schema-v1.1 (FX)', 'Schema-v1.2(FX)',
                              'Data Fields', 'Workflow', 'Business'],
    'reports':               ['TBD'],
    'responses':             ['SubmitterVendor', 'Counterparty', 'Custodian', 'Other'],
    'downstream_delivery':   ['TIW', 'CCP_LCH', 'CCP_CME', 'CCP_HKEX', 'CCP_SGX', 'GTP_CFTC', 'GTR_ESMA', 'GTR_ASIC',
                              'GTR_MAS', 'GTR_Canada', 'GTR_SEC'],
    'transaction_lifecycle': ['New', 'Modify', 'Cancel', 'DK'],
    'service_name':          ['Asset', 'Identity', 'Platform', 'FXRegulatory', 'UIBackends', 'CDS'],
    'fw_functionality':      ['redis', 'messagekey']
}


def story(s_id):
    """ decorator for setting the story attribute for a test """
    s_id = tolist(s_id)
    return set_test_attrib(name='story', value=s_id)


def epic(e_id):
    """ decorator for setting the epic attribute for a test """
    e_id = tolist(e_id)
    return set_test_attrib(name='epic', value=e_id)

def subtask(st_id):
    """decorator for setting the subtask attribute for a test """
    st_id = tolist(st_id)
    return set_test_attrib(name='subtask', value=st_id)

def service_name(s_name):
    """ decorator for setting the micro service name attribute for a test """
    allowed = get_allowed_values_for_decorators('service_name')
    s_name = tolist(s_name)
    assertAllInList(s_name, allowed)
    return set_test_attrib(name='service_name', value=s_name)


def service_function(s_function):
    """decorator for specifying the micro service functions covered by a test"""
    s_function = tolist(s_function)
    return set_test_attrib(name='service_function', value=s_function)


def system_type(s_type):
    """ decorator for setting the system type for a test: Which type of system is applicable here"""
    allowed = get_allowed_values_for_decorators('system_type')
    s_type = tolist(s_type)
    assertAllInList(s_type, allowed)
    return set_test_attrib(name='system_type', value=s_type)


def system_workflow(s_flow):
    """ decorator for setting the system workflow for a test: Trade Workflow type """
    allowed = get_allowed_values_for_decorators('system_workflow')
    s_flow = tolist(s_flow)
    assertAllInList(s_flow, allowed)
    return set_test_attrib(name='workflow', value=s_flow)


def system_function(s_fn):
    """ decorator for setting the system function for a test: Functionality Label at a system level """
    allowed = get_allowed_values_for_decorators('system_function')
    s_fn = tolist(s_fn)
    assertAllInList(s_fn, allowed)
    return set_test_attrib(name='functionality', value=s_fn)


def trade_product(prod):
    """ decorator for setting the trade product for a test """
    allowed = get_allowed_values_for_decorators('trade_product')
    prod = tolist(prod)
    assertAllInList(prod, allowed)
    return set_test_attrib(name='product', value=prod)


def transaction_lifecycle(t_lc):
    """ decorator for setting the Transaction Lifecycle for a test """
    allowed = get_allowed_values_for_decorators('transaction_lifecycle')
    t_lc = tolist(t_lc)
    assertAllInList(t_lc, allowed)
    return set_test_attrib(name='transaction_lifecycle', value=t_lc)


def submission(sub):
    """ decorator for setting the Submission method for a test """
    allowed = get_allowed_values_for_decorators('submission')
    sub = tolist(sub)
    assertAllInList(sub, allowed)
    return set_test_attrib(name='submission', value=sub)


def validation(val):
    """ decorator for setting the Validation operation for a test """
    allowed = get_allowed_values_for_decorators('validation')
    val = tolist(val)
    assertAllInList(val, allowed)
    return set_test_attrib(name='validation', value=val)


def reports(rep):
    """ decorator for setting the Reporting details for a test """
    allowed = get_allowed_values_for_decorators('reports')
    rep = tolist(rep)
    assertAllInList(rep, allowed)
    return set_test_attrib(name='reports', value=rep)


def responses(res):
    """ decorator for setting the Response details for a test """
    allowed = get_allowed_values_for_decorators('responses')
    res = tolist(res)
    assertAllInList(res, allowed)
    return set_test_attrib(name='responses', value=res)


def downstream_delivery(d_del):
    """ decorator for setting the Response details for a test """
    allowed = get_allowed_values_for_decorators('downstream_delivery')
    d_del = tolist(d_del)
    assertAllInList(d_del, allowed)
    return set_test_attrib(name='downstream_delivery', value=d_del)


def smoke():
    """ decorator for setting the smoke test attribute to True """
    return set_test_attrib(name='smoke', value=True)


def debug():
    """ decorator for setting the smoke test attribute to True """
    return set_test_attrib(name='debug', value=True)


def jira_issue(jira_id):
    """ decorator for setting the Jira Id details for a test """
    jira_id = tolist(jira_id)
    return set_test_attrib(name='jira_id', value=jira_id)


def scenario_type(s_type):
    """ decorator for specifying the test scenario as Positive or Negative  """
    allowed = get_allowed_values_for_decorators('scenario_type')
    s_type = tolist(s_type)
    assertAllInList(s_type, allowed)
    return set_test_attrib(name='scenario_type', value=s_type)


def get_allowed_values_for_decorators(dec_name):
    """function for returning list of keys per decorators"""
    try:
        return allowed_values[dec_name]
    except KeyError:
        return []


def disabled(function):
    """ decorator for setting the test to be disabled """
    @wraps(function)
    def run_test(*args, **kwargs):
        raise SkipTest('Test marked as disabled')

    return set_test_attrib('result', 'Skipped')(set_test_attrib('reason', 'Test marked as disabled')(run_test))


def fw_functionality(fw_func):
    """ decorator for specifying the test scenario as Positive or Negative  """
    allowed = get_allowed_values_for_decorators('fw_functionality')
    fw_func = tolist(fw_func)
    assertAllInList(fw_func, allowed)
    return set_test_attrib(name='fw_functionality', value=fw_func)


def retry(ExceptionToCheck, tries=6, delay=0.2, backoff=2, logger=None):
    """Retry calling the decorated function using an exponential backoff.

    http://www.saltycrane.com/blog/2009/11/trying-out-retry-decorator-python/
    original from: http://wiki.python.org/moin/PythonDecoratorLibrary#Retry

    :param ExceptionToCheck: the exception to check. may be a tuple of
        exceptions to check
    :type ExceptionToCheck: Exception or tuple
    :param tries: number of times to try (not retry) before giving up
    :type tries: int
    :param delay: initial delay between retries in seconds
    :type delay: float
    :param backoff: backoff multiplier e.g. value of 2 will double the delay
        each retry
    :type backoff: int
    :param logger: logger to use. If None, print
    :type logger: logging.Logger instance
    """
    def deco_retry(f):

        @wraps(f)
        def f_retry(*args, **kwargs):
            mtries, mdelay = tries, delay
            while mtries > 1:
                try:
                    return f(*args, **kwargs)
                except ExceptionToCheck, e:
                    msg = "{s} -> Retrying in {r:.2f} seconds...".format(s=str(e), r=mdelay)
                    if logger:
                        logger.warning(msg)
                    else:
                        print msg
                    time.sleep(mdelay)
                    mtries -= 1
                    mdelay *= backoff
            return f(*args, **kwargs)

        return f_retry  # true decorator

    return deco_retry