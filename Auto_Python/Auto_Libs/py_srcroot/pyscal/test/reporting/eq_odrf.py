import pyscal.test.reporting
import pyscal
import _pyscal
import pyscal.factoryplus

import os
import sys

from lxml import objectify
from pyscal.test import PyscalTestProgram, PyscalTestCase

fw = pyscal.factoryplus.FactoriesWrapper()
cache = fw.serverFunctionCache
def GetBestIssuerLEI(user, parms):
    return "ISSUER_FOR_{};LEI_FOR_{}_ISSUER_FOR_{}".format(parms[1], parms[1], parms[1])

cache[('GetBestIssuerLEI', '*', '*', '*')] = GetBestIssuerLEI

# The novation process is somewhat sensitive to the current
# date. Let today be Monday 12th June 2006
fw.factories.typeFactory.SetToday(2006, 6, 12)
fw.inPlaceMcas = '9999-01-01;FooBar'

def getTimestamp():
    return _pyscal._sw_comn_DateTime(_pyscal._sw_comn_Date(1, 1, 2008), _pyscal._sw_comn_Time(9, 10, 11))
fw.factories.typeFactory.GetTimeStamp = getTimestamp

# Repo server needs to register the transform stylesheets globally
_pyscal._repo_server_RegisterTransforms(os.path.join(pyscal.static_data.srcroot, 'sdr', 'transform'))

# Repo server validation (of actual reporting messages)
pyscal.setCfg('RepoServer/Validate=false') # overridden per type
pyscal.setCfg('RepoServer/ValidateODRF/Equity=true')
pyscal.setCfg('RepoServer/ValidateDF/Equity=false') # TODO: make work

# Turn these on to spit out intermediate xml docs
#pyscal.setCfg('RepoServer/LogSDR=y')
#pyscal.setCfg('RepoServer/LogGeneratedMessage=y')

# A decorator for methods of a class which adds an
# entry to self.calls for each call containing
# the arguments passed to the method, which is
# basically what we want our mock db class to
# do
def record(fn):
    def retval(self, *args):
        name = fn.__name__
        if name not in self.calls:
            self.calls[name] = []
        self.calls[name].append(args)
        return fn(self, *args)
    return retval

# A mock database interface class
class MyDb(_pyscal.RepoDb):

    def __init__(self):
        _pyscal.RepoDb.__init__(self)
        self.data = None
        self.requests = []
        self.calls = {}

    @record
    def Commit(self):
        pass

    def GetNextReportRequest(self, waitTime, request):
        if len(self.requests) < 1:
            return True # return value is "noRequests"
        for k, v in self.requests[-1].iteritems():
            setattr(request, k, v)
        self.requests = self.requests[:-1]
        return False # noRequests = false, i.e. there are requests

    def ShowRequestSwml(self, request, report):
        pass

    @record
    def GetSwmlData(self, entity, mev, chatEntityId, chatEntitySideId, chatSideId):
        return self.data, _pyscal._sw_chat_SideIdType("A"*32)

    @record
    def InsGeneratedReportRequest(self, messageId, message,internalId):
        pass

    @record
    def SendErrorMessage(self, messageId, errorMessage, externalErrorMessage):
        pass

# Functions for creating entities
# TODO: Use sample trades instead
def createCDSIndex(factories):

    entity = pyscal.Entity("CDS Index", fw.factories)
    entity["Index Source"] = "RED Index"
    entity["Index Name"] = "Dow Jones CDX.NA.HY.4-V1"
    entity["Index Series"] = 4
    entity["Index Version"] = 1
    entity["Index ID"] = "2I65BRAE02005-04-08"
    entity["Index Std ID"] = "2I65BRAE0"
    entity["Fixed Rate"] = 3.60000
    entity["Default Fixed Rate"] = 3.60000
    entity["Start Date"] = "14/04/2005"
    entity["Index Term"] = "5y"
    entity["End Date"] = "20/06/2010"
    entity["Currency"] = "USD"
    entity["Default Currency"] = "USD"
    entity["Index Annex Date"] = "08/04/2005"
    entity["Index Family"] = "CDX"
    entity["Docs Type"] = "CDX NA"
    entity["Default Docs Type"] = "CDX NA"
    entity["Docs Type External Name"] = "CDX.NA"
    entity["Index Category"] = "CDX NA"
    entity["Index Is Trancheable"] = "true"
    entity.nextButton()
    entity.applicationId = 30000
    entity['Participant A'] = pyscal.static_data.bka.id
    entity['Participant B'] = pyscal.static_data.bkb.id
    entity['Party A'] = 'ONBBKLEA1'
    entity['Party B'] = 'ONBBKLEB1'
    entity['Book ID'] = 'Book 1'
    entity['Docs Type Used'] = "STS"
    entity['Notional'] = 1000000
    entity['Fixed First Payment Date'] = '14/05/2004'
    entity['Fixed Payment Freq'] = '3m'
    entity['Applicable STS Publications'] = 'CDX; 20 Mar 2008; true'
    entity['STS Date'] = '20/03/2008'
    entity['STS Name'] = 'CDX'
    entity['Private Internal Trade ID'] = 'FOO53'
    assert entity.isValid(), entity.validate()
    return entity

from pyscal.test.products.equities.entities import createAnAmericanIndexVarianceSwap
from pyscal.test.reporting import createAGenericProduct

class TestPublishImpl(PyscalTestCase):

    def setUp(self):
        self.db = MyDb()

    def testIsCancelled(self):
        # TODO: Need to be able to reset s_cancelled to do this
        pass

    def testNoRequests(self):
        assert len(self.db.requests) == 0
        continue_processing = _pyscal._repo_server_PublishImpl(
            fw.factories.entityFactory,
            self.db)

        # Should return true, not generate any errors and not generate
        # any reports
        self.assertEqual(continue_processing, True)
        self.assert_('SendErrorMessage' not in self.db.calls)
        self.assert_('InsGeneratedReportRequest' not in self.db.calls)
        self.assert_('GetSwmlData' not in self.db.calls)

    def checkInternalError(self, request, errorMessage, externalErrorMessage):
        """Common code for testing that an internal error condition
        is handled properly
        """
        self.db.requests = [request,]
        continue_processing = _pyscal._repo_server_PublishImpl(
            fw.factories.entityFactory,
            self.db)

        self.assertEqual(continue_processing, True)
        self.assert_('InsGeneratedReportRequest' not in self.db.calls)
        self.assert_('GetSwmlData' not in self.db.calls)
        self.assertEqual(len(self.db.calls['Commit']), 1)
        self.assertEqual(len(self.db.calls['SendErrorMessage']), 1)
        messageId, errorString, externalErrorString = self.db.calls['SendErrorMessage'][0]
        self.assertEqual(errorString, errorMessage)
        self.assertEqual(externalErrorString, externalErrorMessage)

    def testDodgyMev(self):
        request = {
                'mevString': 'not a mev',
            }
        self.checkInternalError(request, 'malformed MEV: not a mev', 'Internal Error 1')

    def testUnknownReportType(self):
        request = {
                'mevString': '1'*32,
                'messageType': 'Foo',
            }
        self.checkInternalError(request, 'Unknown message type: Foo', 'Internal Error 2')

    def testUnknownRegime(self):
        request = {
                'mevString': '1'*32,
                'messageType': 'Snapshot',
                'regime': 'Foo',
            }
        self.checkInternalError(request, 'Ignoring unknown report regime: Foo', 'Internal Error 3')

    def _testPublishODRFDirect(self):

        entity = createAnAmericanIndexVarianceSwap(fw.factories)
        self.db.requests.append({
                'assetClass': 'Equity',
                'fromBic': 'FROM_BIC',
                'fromDsMatchId': 'FROM_DS_MATCH_ID',
                'id': 'F'*32,
                'messageId': _pyscal._sw_comn_Guid('1'*32),
                'messageType': 'Confirm',
                'mevString': str(entity.versionId),
                'regime': 'ODRF',
                'toBic': 'TO_BIC',
                'toDsMatchId': 'TO_DS_MATCH_ID',
                'transactionMode': 'New',
                'transactionType': 'Trade',

                # These bits are needed only by the v3 messages (because
                # they use the DF framework)
                'mevDateTime': '2007-01-01',
                'reportType': 'CONF', # ????
                'initiatorEsId': str(entity.sideId),
            })
        self.db.data = _pyscal.GetSwmlDataPtr(entity.entity, entity.getChat())
        result = _pyscal._repo_server_PublishImpl(fw.factories.entityFactory, self.db)

        # Should return true, not generate any errors and not generate
        # any reports
        self.assertEqual(result, True)
        if 'SendErrorMessage' in self.db.calls:
            print self.db.calls['SendErrorMessage']
        self.assert_('SendErrorMessage' not in self.db.calls)
        self.assertEqual(len(self.db.calls['InsGeneratedReportRequest']), 1)
        messageId, message, InternalId = self.db.calls['InsGeneratedReportRequest'][0]
        self.assertEqual(str(messageId), '1'*32)

        # TODO: check the message more fully

    def testPublishODRFDirect_v2(self):
        self._testPublishODRFDirect()

    def testPublishODRFDirect_v3(self):
        # TODO: make work
        self._testPublishODRFDirect()

    def doPublishDFDirect(self, reportType, entityFn=createCDSIndex):
        entity = entityFn(fw.factories)
        entity['Execution Time'] = '2006-06-06'
        esId = str(entity.sideId)
        self.db.requests.append({
                'assetClass': 'Credit',
                'fromBic': 'FROM_BIC',
                'fromDsMatchId': 'FROM_DS_MATCH_ID',
                'id': 'F'*32,
                'initiatorEsId': '',
                'messageId': _pyscal._sw_comn_Guid('1'*32),
                'messageType': 'Confirm',
                'mevDateTime': '2007-01-01',
                'mevString': str(entity.versionId),
                'rcpEsId' : esId,
                'regime': 'DF',
                'reportType': reportType,
                'toBic': 'TO_BIC',
                'toDsMatchId': 'TO_DS_MATCH_ID',
                'transactionMode': 'New',
                'transactionType': 'Trade',
            })
        self.db.data = _pyscal.GetSwmlDataPtr(entity.entity, entity.getChat())
        result = _pyscal._repo_server_PublishImpl(
            fw.factories.entityFactory,
            self.db)

        # Should return true, not generate any errors and not generate
        # any reports
        self.assertEqual(result, True)
        self.assert_('SendErrorMessage' not in self.db.calls)
        self.assertEqual(len(self.db.calls['InsGeneratedReportRequest']), 1)
        messageId, message , internalId = self.db.calls['InsGeneratedReportRequest'][0]
        self.assertEqual(str(messageId), '1'*32)

        # TODO: check the message

    def testDFDirect(self):
        for entityFn in [createCDSIndex, createAGenericProduct]:
            for reportType in ['RT', 'PET', 'CONF', 'STATE']:
                self.setUp()
                self.doPublishDFDirect(reportType, entityFn)

if __name__ == "__main__":
    PyscalTestProgram()
