"""Read report requests from the database and generate the corrsponding reports

The script uses pyscal running in server mode to pull the entities out of the
database and then generate reports for them, but without using the server's
reporting workflow sprocs, which means

1) It's isolated from changes to the db in this area
2) You can call the script repeatedly to regenerate the reports, there's no state
3) You don't need the database to be connected to a GTR

"""
import _pyscal
import pyscal
import pyscal.factoryplus
import pyscal.reporting
from pyscal import util
from pyscal.tools.common import ListForker

import binascii
import datetime
import fileinput
import os
import re
import sys
import uuid
import unittest

from collections import defaultdict

from lxml import etree

srcroot = os.getenv('SW_UNIT_TEST_SRCROOT')
database = os.getenv('TWO_TASK')

# Attach to the 'real' server group factory (that goes to
# the database)
_pyscal._sw_user_RegisterServerGroupFactory()

fw = None

def getFactories():
    global fw
    if fw is None:
        pyscal.setCfg("RepoServer/GetPreviousReportInfoSP=SWREP_OPS.OPEN_PREV_RELATED_MEV_REPO_CUR")
        if options.log_sdr:
            pyscal.setCfg("RepoServer/LogSDR=y")
        if options.validate_reports:
            pyscal.setCfg("RepoServer/Validate=y")
        if options.memcached_port:
            pyscal.setCfg("PDP/ServerEntityFactory/Memcached=y")
            pyscal.setCfg("PDP/ServerEntityFactory/MemcachedOptions=--SERVER=localhost:{} --POOL-MIN=25 --POOL-MAX=25".format(options.memcached_port))
            pyscal.setCfg("PDP/ServerEntityFactory/MemcachedLoad=y")
            pyscal.setCfg("PDP/ServerEntityFactory/MemcachedStore=y")
            pyscal.setCfg("PDP/ServerEntityFactory/MemcachedCheckStale=n")
        fw = pyscal.factoryplus.FactoriesWrapper(isServerFactory=True, runMode=_pyscal.RunFromSourceFiles)
    return fw.factories

class ReportingDb(pyscal.reporting.Db):

    def __init__(self, request, check_consistency, test_future):
        pyscal.reporting.Db.__init__(self, request)
        self.check_consistency = check_consistency
        self.test_future = test_future

column_name_mapping = {
    "APPLICATION_ID": "applicationId",
    "ASSET_CLASS": "assetClass",
    "EVENT_ID": "eventId",
    "ID_CONTEXT": "idContext",
    "ID_VALUE": "id",
    "INITIATOR_ES_ID": "initiatorEsId",
    "LE_BIC_FROM": "fromBic",
    "LE_BIC_TO": "toBic",
    "MESSAGE_TYPE": "messageType",
    "MEV_ID": "mevString",
    "RCP_ES_ID": "rcpEsId",
    "REGULATOR": "regulator",
    "REPORT_REGIME": "regime",
    "REPORT_TO": "reportTo",
    "REPORT_TYPE": "reportType",
    "REQUEST_TYPE": "requestType",
    "TRADE_FACET": "tradeFacet",
    "TRANSACTION_MODE": "transactionMode",
    "TRANSACTION_TYPE": "transactionType",
    "VERIFICATION_STATUS": "verificationStatus",
    "MINUS_JURISDICTION_IND": "minusJurisdiction",
    }

def requests_from_db(filter_):

    import cx_Oracle
    trace("Connecting to: {}".format(database))
    con = cx_Oracle.connect('/@' + database)
    cursor = con.cursor()

    # ok this is kind of horrible. Originally I just did the SELECT with a WHERE
    # clause based on the filter options, which works fine in a sandpit but fails
    # on the overnight because the app doesn't have permission to execute arbitrary
    # SQL, it has to call sprocs. So I created a sproc to do the select instead, but
    # that makes doing a filter on arbitrary columns hard, so as a compromise and
    # based on the observation that when repo.py runs during the pyapi tests it
    # doesn't pass any filters I call the sproc only when there are no filters.
    # The upshot of that is that unless you are running against a sandpit with lax
    # permissions --filter (or --cutoff or --aplication-id) won't work.
    if filter_:
        sql = "SELECT * FROM swapp_owner.report_requests"
        if filter_:
            sql = sql + " WHERE " + " AND ".join(filter_)
        trace(sql)
        cursor.prepare(sql)
        cursor.execute(None,  {})
    else:
        retval = cursor.callproc("swapp_owner.swpyapi.get_report_requests", [cursor.var(cx_Oracle.CURSOR),])
        cursor = retval[0]

    column_names = [field[0] for field in cursor.description]
    column_mapping = [column_name_mapping.get(column_name, None) for column_name in column_names]
    for column in cursor.fetchall():
        request = {}
        for idx, mapping in enumerate(column_mapping):
            if mapping:
                val = '' if column[idx] is None else str(column[idx])
                if mapping in ['rcpEsId', 'mevString', 'initiatorEsId']:
                    val = binascii.hexlify(val).upper()
                elif mapping == 'minusJurisdiction':
                    val = { 'F' : False, 'T' : True }[val]
                request[mapping] = val
        request['mevDateTime'] = datetime.datetime.now().strftime("%Y/%m/%d %H:%M:%S")
        yield request

def get_report_filename_prefix(request, filename_prefixes=set(), voluntaries={}):

    prefix = '{}.{}.{}.{}.{}.{}'.format(
        *[request[v] for v in (
                'applicationId',
                'eventId',
                'regime',
                'reportType',
                'transactionMode',
                'transactionType')])

    suffix = ''
    voluntary = request['initiatorEsId'] not in ('', request['rcpEsId'])

    # thanks to SEF we can have multiple voluntary reports
    # that need distinguishing
    if voluntary:
        count = voluntaries.get(prefix, 0)
        suffix = '.vol' + str(count)
        voluntaries[prefix] = count+1
    elif prefix in filename_prefixes:
        # if we cannot work out a decent name for the report then generate a guid
        prefix = uuid.uuid1().hex

    filename_prefixes.add(prefix)
    return prefix + suffix

def process_reports():

    # Read requests from database
    requests = [request for request in requests_from_db(options.filter)]
    trace('read {} requests from database'.format(len(requests)))

    class_method_deals = get_memcached_data(requests)
    if options.test:
        test_reports(requests, class_method_deals)
    else:
        get_reports(requests)

def create_test_class(cl, class_method_deals, requests):

    # methods unique within a class
    method_deals = dict((m, deals) for ((c, m), deals) in class_method_deals.iteritems() if cl == c)
    method_defs = {}
    def my_test(self, method):
        deals = set(method_deals[method])
        my_requests = (request for request in requests if request['applicationId'] in deals)

        for request in my_requests:
            db = ReportingDb(request, options.consistency, options.test_future)
            continue_processing =_pyscal._repo_server_PublishImpl(
                getFactories().entityFactory,
                db)
            if db.error:
                error('Error processing report for trade id {} - {}'.format(request['applicationId'], db.error))
    for method in method_deals:
        def susp(m):
            m = m
            def test(self):
                my_test(self, m)
            return test

        method_defs[method] = susp(method)

    C = type(cl, (unittest.TestCase,), method_defs)
    suite = unittest.TestLoader().loadTestsFromTestCase(C)
    return suite

def get_memcached_data(requests):

    data = defaultdict(list)
    try:
        import memcache
        memcached_string = 'localhost:{}'.format(options.memcached_port)
        trace('connecting to memcached "{}"'.format(memcached_string))
        client = memcache.Client([memcached_string])
        deal_ids = {request['applicationId']: request for request in requests}
        deal_test_methods = client.get_multi(set(deal_ids), key_prefix = 'api/reporting:')
        for deal_id, api_test_name in deal_test_methods.iteritems():
            deal_ids[deal_id]['api_test_name'] = api_test_name
            class_, method = api_test_name.split('.')
            data[(class_, method)].append(deal_id)
    except Exception, e:
        error('Error getting memcached data: {}'.format(str(e)))
    return data

def test_reports(requests, class_method_deals):

    classes = set(c for (c,m) in class_method_deals)
    suite = unittest.TestSuite(create_test_class(c, class_method_deals, requests) for c in classes)
    unittest.TextTestRunner(verbosity=2).run(suite)

def get_reports(requests):

    # Generate reports
    with ListForker(requests, options.fork_every) as forker:
        trace('processing {} requests'.format(len(forker.jobs)))
        for request in forker.jobs:
            trace('processing request: {}'.format(request))
            if not options.dry_run:
                db = ReportingDb(request, options.consistency, False)
                filename_prefix = get_report_filename_prefix(request)
                continue_processing =_pyscal._repo_server_PublishImpl(
                    getFactories().entityFactory,
                    db)
                if db.error:
                    api_test_name = request.get('api_test_name', '')
                    error('Error processing report for trade id {} ({}): {}'.format(request['applicationId'], filename_prefix, db.error))
                    if 'api_test_name' in request:
                        error('Associated api test for trade id {}: {}'.format(request['applicationId'], request['api_test_name']))
                    db.message = None

                report = db.message

                for object_name in ['report', 'request']:
                    object_ = locals()[object_name]
                    if object_ is not None:
                        if options.pretty and object_name == 'report':
                            xml = etree.ElementTree(etree.XML(object_))
                            object_ = etree.tostring(xml, pretty_print=True)
                        if options.write:
                            filename = '{}.{}'.format(filename_prefix, object_name)
                            trace('Writing {}'.format(filename), True)
                            open(filename, 'w').write(str(object_))
                        if options.printreports:
                            print object_
                            if object_ is not request:
                                print "------------------------------------"

                if options.summary and report is not None:
                    assert gtr
                    trace('submitting report to gtr.py')
                    gtr.submit(report)

    if options.summary:
        assert gtr
        print etree.tostring(gtr.summary(), pretty_print=True)

    if forker.am_child:
        os._exit(0)

def error(s):
    sys.stderr.write(s + "\n")

def trace(s, non_verbose=False):
    if options.verbose or (non_verbose and not options.quiet):
        print s

options = None

def get_options():

    from optparse import OptionParser
    parser = OptionParser(description = __doc__, usage = "Usage: %prog [options]")
    parser.add_option('-i', '--application-id', dest="application_id", help='only generate reports for specific app id')
    parser.add_option('-n', '--dry-run', action="store_true", help='don\'t generate the reports, just parse the log file and print the details')
    parser.add_option('-l', '--log-sdr', action="store_true", help='turn on /RepoServer/LogSDR')
    parser.add_option('-q', '--quiet', action="store_true")
    parser.add_option('--filter', default=[], action="append", dest="filter", help="filter the select from the report request table (\"REPORT_TYPE='RT'\" , \"REPORT_REGIME='ODRF'\" etc.). You can supply multiple --filter options. " + "Supported Columns: " + ", ".join(column_name_mapping.keys()))
    parser.add_option('--validate-reports', action="store_true", help='validate generated reports against schema')
    parser.add_option('-v', '--verbose', action="store_true", help='say things')
    parser.add_option('-p', '--pretty', action="store_true", help = "pretty print the report")
    parser.add_option('-r', '--printreports', action="store_true", help = "Print the request and pretty printed report to screen, used in conjunction with -p, e.g -pri")
    parser.add_option('--memcached-port', dest="memcached_port", help='read entities from memcached server')
    parser.add_option('--fork-every', dest='fork_every',
                      help='linux only - keep forking new processes until each one is processing at most N reports')
    parser.add_option('-w', '--write', dest='write', action='store_true', help='write reports to disk')
    parser.add_option('-c', '--cutoff', dest='cutoff', help='process only <cutoff> reports')
    parser.add_option('-s', '--summary', dest='summary', action='store_true', help='submit reports to gtr.py and generate a position summary')
    parser.add_option('-C', '--consistency', action='store_true', help='check </DF> is consistent with the request')
    parser.add_option('-T', '--test', action='store_true', help='Run consistency checks using same test names as api/reporting.')
    parser.add_option('-F', '--test-future', dest='test_future', action='store_true', help='Check df.template.xml /DF/future is correct')
    options, args = parser.parse_args()

    if options.test:
        options.consistency = True
        if not options.memcached_port:
            parser.error('You need to be generating reports with memcache in order to test against the api/reporting tests.')
    if options.test_future:
        options.test = True
    # option --application-id is really just a shortcut for --filter "APPLICATION_ID=X"
    if options.application_id:
        options.filter.append("APPLICATION_ID={}".format(options.application_id))
    # similarly --cutoff is equivalent to --filter "ROWNUM < X"
    if options.cutoff:
        options.filter.append("ROWNUM<{}".format(options.cutoff))

    return options, args

if __name__ == "__main__":

    options, args = get_options()

    if options.summary:
        import reporting.gtr
        gtr = reporting.gtr.GTR()

    _pyscal._repo_server_RegisterTransforms(os.path.join(srcroot, "sdr", "transform"))

    if len(args) > 0:
        print 'NOTICE: Ignoring command line arguments, repo.py now reads report requests direct from the db not a log file'
    process_reports()
