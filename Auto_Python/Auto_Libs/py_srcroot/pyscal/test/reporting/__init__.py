import _pyscal
import pyscal
import pyscal.factoryplus
import pyscal.reporting

import datetime
import os
import sys

import lxml

# Validation
pyscal.setCfg('RepoServer/Validate=y')

# Logging
#pyscal.setCfg('RepoServer/LogSDR=y')
#pyscal.setCfg('RepoServer/LogGeneratedMessage=y')

# Necessary repo initialisation
_pyscal._repo_server_RegisterTransforms(os.path.join(pyscal.static_data.srcroot, 'sdr', 'transform'))

def error(s):
    sys.stderr.write(s + "\n")

fpml_namespace = { 'fpml': 'http://www.fpml.org/FpML-5/recordkeeping' }

fw = pyscal.factoryplus.FactoriesWrapper()

def createNewEntitySide(entity, username, sideAttribute):
    return entity.createNewMinorVersion(_pyscal.UserName(username), sideAttribute)

def makeReportableForSide(entity, sideRole, conf=True, overrides={}, report_option='Yes'):
    # Switch on all reports unconditionally
    entity['USI'] = 'mock_usi_value'
    entity['USI Namespace'] = '101MARKSRV'
    for type_ in ['RTR', 'CONF', 'LIFECYCLE', 'PET']:
        entity['DF Report {}'.format(type_)] = overrides.get(type_, report_option)
    if conf:
        entity['Process State'] = 'Done'
        entity['Private Booking State'] = 'Done'
    entity['DF Reporting Side'] = entity[sideRole]
    entity['Price Forming Event'] = True

class OverrideCache(object):

    def __init__(self, cache, overrides):

        self.cache = cache
        self.overrides = overrides
        self.previous = {}

    def __enter__(self):

        for key in self.overrides:
            self.previous[key] = self.cache.get(key, None)
            self.cache[key] = self.overrides[key]

    def __exit__(self, type, value, traceback):

        for key in self.previous:
            if self.previous[key] is None:
                del(self.cache[key])
            else:
                self.cache[key] = self.previous[key]

# Mock database for repo server code
class ReportingDb(pyscal.reporting.Db):

    def __init__(self, request):
        pyscal.reporting.Db.__init__(self, request)

    def GetSwmlData(self, mev, entity, chatEntityId, chatEntitySideId, chatSideId):
        # The reason we can't use the default implementation of this
        # method is that it calls into C++ code that makes a direct
        # call to the db to get the chat
        chatEntity = fw.factories.entityFactory.FindInCache(mev)
        chatEntity = pyscal.Entity(chatEntity, fw.factories)
        chat = chatEntity.getNovationChat() if 'Remaining Side' in chatEntity else chatEntity.getChat()
        swmlData = _pyscal.GetSwmlDataPtr(entity, chat)
        return swmlData, _pyscal._sw_chat_SideIdType("A"*32)

def GetDFReportRequests(entity, sideRole, caller=None, action='Feed'):
    return _GetReportRequests(entity, sideRole, 'GetDFReportType("{}", null)'.format(action), caller)

def GetESReportRequests(entity, sideRole, caller=None, action='Feed'):
    return _GetReportRequests(entity, sideRole, 'GetESReportType("{}", null)'.format(action), caller)

def GetJFReportRequests(entity, sideRole, caller=None, action='Feed'):
    return _GetReportRequests(entity, sideRole, 'GetJFReportType("{}", null)'.format(action), caller)

def GetHKReportRequests(entity, sideRole, caller=None, action='Feed'):
    return _GetReportRequests(entity, sideRole, 'GetHKReportType("{}", null)'.format(action), caller)

def GetODRFReportRequests(entity, sideRole, caller=None, action='Feed'):
    return _GetReportRequests(entity, sideRole, 'GetReportType("{}", null)'.format(action), caller)

def GetReportRequests(entity, sideRole, caller=None, action='Feed'):
    """Return report requests for all jurisdictions.
    """
    requests = []
    requests += GetDFReportRequests(entity, sideRole, caller, action)
    requests += GetESReportRequests(entity, sideRole, caller, action)
    requests += GetJFReportRequests(entity, sideRole, caller, action)
    requests += GetHKReportRequests(entity, sideRole, caller, action)
    requests += GetODRFReportRequests(entity, sideRole, caller, action)
    return requests

def getDFReports(entity, sideRole):
    return [(request, GenerateReport(request, entity)) for request in GetDFReportRequests(entity, sideRole)]

def getESReports(entity, sideRole):
    return [(request, GenerateReport(request, entity)) for request in GetESReportRequests(entity, sideRole)]

def getODRFReports(entity, sideRole):
    return [(request, GenerateReport(request, entity)) for request in GetODRFReportRequests(entity, sideRole)]

def _GetReportRequests(entity, sideRole, pooscal, caller):

    # Create an expression environment and set REPORTING_ACTIONING_SIDE
    sideId = _pyscal.SideIdType(entity[sideRole])
    env = _pyscal.ExpressionEnvironment(entity.entity, entity.sideId)
    entity.evaluate("SetEnv('REPORTING_ACTIONING_SIDE', '{}')".format(str(sideId)), env=env)
    if caller is not None:
        entity.evaluate("SetEnv('REPORTING_CALLER', '{}')".format(caller), env=env)

    # Call the pooscal function to generate the DF report request, and unpack it
    # into a dict
    requestString = entity.evaluate(pooscal, env=env)
    if requestString is None:
        return []
    requestStrings = requestString.split(',')
    requests = []
    for rs in requestStrings:
        requestData = rs.split('|')
        assert len(requestData) == 20

        # You need to magically know the ordering
        fields = [
            "mevString",
            "applicationId",
            "regime",
            "regulator",
            "reportTo",
            "reportType",
            "assetClass",
            "fromBic",
            "toBic",
            "idContext",
            "id",
            "messageType",
            "transactionType",
            "transactionMode",
            "rcpEsId",
            "initiatorEsId",
            "tradeFacet",
            "verificationStatus",
            "eventId",
            "requestType",
        ]
        request = {field: requestData[index] for (index, field) in enumerate(fields)}

        # These parameters are normally generated by the database itself, which means
        # they can't be gleaned from the request generated by pooscal, so we have to
        # hard-code them here
        request['mevDateTime'] = datetime.datetime.now().isoformat()
        request['fromDsMatchId'] = 'FROM_DS_MATCH_ID'
        request['toDsMatchId'] = 'TO_DS_MATCH_ID'
        request['minusJurisdiction'] = False
        messageId = _pyscal._sw_comn_Guid("A"*32)
        messageId.generate()
        request['messageId'] = messageId
        requests.append(request)

    return requests

# This is just a mapping of fields in a report request to fields in
# a response to GetPreviousReportInfo
def request_to_previous(request, major_version):
    fields = (
        "reportType",
        "messageType",
        "transactionType",
        "transactionMode",
        "idContext",
        "id",
        "eventId",
        "tradeFacet",
        "rcpEsId",
        "initiatorEsId",
        "fromBic",
        "toBic",
        "verificationStatus",
        "mevString",
        "applicationId",
        )
    vals = [request[field] for field in fields]
    vals.append(str(major_version)) # not in request, needs to be passed explicitly
    return ";".join(vals)

previous_reports = []
def clear_previous_reports():
    global previous_reports
    previous_reports = []

def FindEntity(mev):
    return pyscal.Entity(fw.factories.entityFactory.FindInCache(_pyscal.VersionIdType(mev)), fw.factories)

def log_gpri(s):
    pass
    #print s

# Emulation of sproc of the same name
# see Oracle/dbaccess_lib/SWrep_ops.spb
def open_prev_related_mev_bic_cur(
        mev_id_in,
        report_to_in,
        report_regime_in,
        regulator_in,
        reporter_es_id_in,
        report_type_in):

    log_gpri("open_prev_related_mev_bic_cur mev_id_in={}, report_to_in={},\
             report_regime_in={}, regulator_in={}, reporter_es_id_in={},\
             report_type_in={}".format(mev_id_in, report_to_in, report_regime_in,
             regulator_in, reporter_es_id_in, report_type_in))

    entity_in = FindEntity(mev_id_in)

    candidates = {}
    highest_reported_major = -1
    for report, major_ in previous_reports:
        log_gpri("checking previous report: {} {}".format(report, major_))
        mev = report['mevString']
        reported_entity = FindEntity(report['mevString'])
        if reported_entity.majorVersion < highest_reported_major:
            log_gpri("reported_entity.majorVersion ({}) < highest_reported_major ({})".format(reported_entity.majorVersion, highest_reported_major))
            continue
        if reported_entity.applicationId != entity_in.applicationId:
            log_gpri("reported_entity.applicationId != entity_in.applicationId")
            continue
        if reported_entity.majorVersion > entity_in.majorVersion:
            log_gpri("reported_entity.majorVersion > entity_in.majorVersion")
            continue
        if reported_entity.majorVersion == entity_in.majorVersion:
            if reported_entity.minorVersion > entity_in.minorVersion:
                log_gpri("reported_entity.minorVersion > entity_in.minorVersion ({} > {})".format(reported_entity.minorVersion, entity_in.minorVersion))
                continue
        if report_to_in != report['reportTo']:
            log_gpri("report_to_in != report['reportTo'] ({} != {})".format(report_to_in, report['reportTo']))
            continue
        if report_regime_in != report['regime']:
            log_gpri("report_regime_in != report['regime']")
            continue
        if regulator_in != report['regulator']:
            log_gpri("regulator_in != report['regulator']")
            continue
        if reporter_es_id_in:
            if reporter_es_id_in != (report['initiatorEsId'] or report['rcpEsId']):
                log_gpri("reporter_es_id_in ({}) != (report['initiatorEsId'] ({}) or report['rcpEsId'] ({}))".format(reporter_es_id_in, report['initiatorEsId'], report['rcpEsId']))
                continue
        if report_type_in:
            if report_type_in != report['reportType']:
                log_gpri("report_type_in ({}) != report['reportType'] ({})".format(report_type_in, report['reportType']))
                continue
        log_gpri("*MATCH")
        highest_reported_major = reported_entity.majorVersion
        log_gpri("highest_reported_major now {}".format(highest_reported_major))
        key = (report['id'], report['idContext'])
        # overwrite earlier ones for the same USI
        # the sproc orders them by timestamp, for pyscal I reckon it's enough
        # to order them by when they were submitted
        candidates[key] = (report, major_)
        log_gpri("candidates now: {}".format(candidates))

    return candidates.values()

def GetPreviousReportInfo(user, args):
    log_gpri("--------- GetPreviousReportInfo")
    rows = []
    function_name, mev, regime, regulator, report_to, report_type, reporter, major = args
    for row, major_ in open_prev_related_mev_bic_cur(mev, report_to, regime, regulator, reporter, report_type):
        row = request_to_previous(row, major_)
        if major and int(major) != int(major_):
            log_gpri("skipping row due to major mismatch ({} != {})".format(major, major_))
            continue
        rows.append(row)
    retval = ';'.join(rows)
    log_gpri("GetPreviousReportInfo: {}".format(retval))
    log_gpri("--------- done")
    return retval

def GenerateReport(request, entity):
#   if request['mevString'] != str(entity.versionId):
#       print "{} not equal {} for facet {}".format(request['mevString'], str(entity.versionId), request['tradeFacet'])
#   else:
#       print 'mevs line up'
    db = ReportingDb(request)
    continue_processing = _pyscal._repo_server_PublishImpl(
        fw.factories.entityFactory,
        db)
    if db.error:
        error('Error processing report for trade id {}: {}'.format(request['applicationId'], db.error))
        db.message = None
    else:
        previous_reports.append((request, entity.entity.GetMajorVersionNo()))
    return db.message

def novateEntity(entity, fourway=False):
    novation_confirmation = entity.createNovationConfirmation()
    novation_confirmation['Old Trade'] = str(entity.versionId)
    novation_confirmation['Old Trade Side'] = str(entity.sideId)
    novation_confirmation['Old Trade Outgoing Side'] = str(entity.sideId)
    assert pyscal.static_data.traderA.defaultLE.bic == 'ONBBKLEA1'
    assert pyscal.static_data.traderB.defaultLE.bic == 'ONBBKLEB1'
    assert pyscal.static_data.traderC.defaultLE.bic == 'ONBBKLEC1'
    entity['Participant A'] = pyscal.static_data.bka.id
    entity['Participant B'] = pyscal.static_data.bkb.id
    entity['Participant C'] = pyscal.static_data.bkc.id
    novation_confirmation['Party A'] = pyscal.static_data.traderA.defaultLE.bic # Outgoing
    novation_confirmation['Party B'] = pyscal.static_data.traderC.defaultLE.bic # Incoming
    novation_confirmation['Party C'] = pyscal.static_data.traderB.defaultLE.bic # Remaining
    if fourway:
        novation_confirmation['4 Way Novation'] = True
        novation_confirmation['Party D'] = traderB2.defaultLE # New remaining
    novation_confirmation['Book ID' ] = 'Book 1'
    novation_confirmation['Participant B'] = pyscal.static_data.bkc.id
    novation_confirmation['Start Date'] = '2006-10-02'
    if not novation_confirmation.isValid():
        print novation_confirmation.validate()
    assert novation_confirmation.isValid()

    new_trade = entity.novate(pyscal.static_data.traderC.userName, pyscal.static_data.bkc.groupId, novation_confirmation)
    new_trade['Book ID'] = 'Book 1' # Must one have a default book to novate?
    if not new_trade.isValid():
        print 'new trade not valid: {}'.format(new_trade.validate())
    #assert new_trade.isValid()

    return novation_confirmation, new_trade

def createAGenericProduct(factories):
    entity = pyscal.Entity("Generic Product", factories)
    entity.nextButton()
    entity['Primary Asset Class'] = 'Equity Derivatives'
    entity['Book ID'] = 'Book 1'
    entity['Participant A'] = pyscal.static_data.bka.id
    entity['Participant B'] = pyscal.static_data.bkb.id
    entity['Party A'] = pyscal.static_data.traderA.defaultLE.bic
    entity['Party B'] = pyscal.static_data.traderB.defaultLE.bic
    entity['Effective Date'] = '2004-12-12'
    entity['Trade Date'] = '2004-12-12'
    entity['Termination Date'] = '2005-12-12'
    entity['Currency'] = 'USD'
    entity['Notional'] = 1000000
    entity['Option Direction A'] = 'We'
    entity['Settlement Currency'] = 'USD'
    entity['Underlier Row ID'] = '1'
    assert entity.isValid(), entity.validate()
    return entity

def summary(request, fields=['regime', 'reportType', 'transactionMode', 'transactionType', 'tradeFacet']):
    """Interesting subset of fields from report request"""
    return [request[field] for field in fields]

def amend(entity, amendment_reason='Amendment'):
    # Amend the trade
    entity = createNewEntitySide(entity, str(pyscal.static_data.traderB.userName), 'Recipient')
    entity = entity.createNewMajorVersion()
    entity = createNewEntitySide(entity, str(pyscal.static_data.traderA.userName), 'Originator')
    entity['Contract State'] = 'Amended'
    entity['Amendment Reason'] = amendment_reason
    return entity

class NovationBase(object):

    def afterCreate(self):
        pass

    def afterNovate(self, new, conf):
        pass

    def afterCreateFee(self, fee, conf):
        pass

    def afterNovateOldTrade(self, novatedOldTrade):
        pass

    def afterCreateNew(self, new):
        pass

    def afterEverything(self, conf, novatedOldTrade, new):
        pass

    def setUp(self):
        self.entity = self.createEntityFn(fw.factories)
        if not self.entity.isValid():
            print self.entity.validate()
        self.assertEqual(self.entity.isValid(), True)
        self.afterCreate()

        conf, new = novateEntity(self.entity)
        self.afterNovate(new, conf)

        fee = fw.factories.entityFactory.CreateNovationFeeEntity(
                pyscal.static_data.traderB.userName,
                pyscal.static_data.bkb.groupId,
                conf.entity,
                self.entity.entity,
                _pyscal.NIR_Transferor)
        fee = pyscal.Entity(fee, fw.factories)
        self.afterCreateFee(fee, conf)

        # Create novated old trade
        novatedOldTrade = createNewEntitySide(self.entity, "or_user", "Recipient")
        conf['Old Trade'] = str(novatedOldTrade.versionId)
        conf['Old Trade Remaining Side'] = novatedOldTrade['Recipient']
        novatedOldTrade['Contract State'] = 'Novated'
        novatedOldTrade['Process State'] = 'Done'
        novatedOldTrade['Private Booking State'] = 'Done'

        self.afterNovateOldTrade(novatedOldTrade)

        conf = createNewEntitySide(conf, "incoming_user", "Recipient") # recipient pickup
        conf = createNewEntitySide(conf, "remaining_user", "Remaining Side") # rp pickup
        conf['Process State'] = 'Done'
        conf['Private Booking State'] = 'Done'
        new = createNewEntitySide(new, "X_foo_user", "Recipient")
        conf['Old Trade'] = str(novatedOldTrade.versionId)
        conf['New Trade'] = str(new.versionId)
        novatedOldTrade['Assignment'] = str(conf.versionId)
        conf['New Trade Incoming Side'] = new['Originator']
        conf['New Trade Remaining Side'] = new['Recipient']
        new['Process State'] = 'Done'
        new['Private Booking State'] = 'Done'

        self.afterCreateNew(new)

        self.afterEverything(conf, novatedOldTrade, new)

