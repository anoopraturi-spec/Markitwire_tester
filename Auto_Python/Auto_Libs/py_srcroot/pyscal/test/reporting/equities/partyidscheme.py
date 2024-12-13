from pyscal.test.reporting.equities import *

from pyscal.test import PyscalTestProgram, PyscalTestCase

import lxml.objectify

class TestPartyIdSchemeMapping(PyscalTestCase):

    expectedMapping = {
        'Global LEI': 'http://www.fpml.org/coding-scheme/external/iso17442',
        'AVOX': 'http://www.fpml.org/coding-scheme/external/party-id/AVID',
        'CFTC': 'http://www.fpml.org/coding-scheme/external/cftc/interim-compliant-identifier',
        'DDRL': 'http://www.dtcc.com/coding-scheme/party-id',
    }
    expectedDefault = 'http://www.markitwire.com/spec/2012/coding-scheme/legal-entity-name'

    def tearDown(self):
        fw.issuers = {}

    def getReport(self):

        requests = self.GetRequests(self.entity, 'Originator')
        self.assertEqual(len(requests), 1)
        request = requests[0]
        self.assertEqual(request['regime'], self.regime)
        self.assertEqual(request['reportType'], self.reportType)

        report = GenerateReport(request, self.entity)
        self.assert_(report)
        return lxml.objectify.fromstring(report)

    def _runTest(self):

        self.entity = createAnAmericanIndexVarianceSwap(fw.factories)
        makeReportableForSide(self.entity, 'Originator', conf=False)

        # Fix issuer for party a, iterate over issuers for party b
        fw.issuers[self.entity['Party A']] = 'Global LEI'
        for issuer, uri in self.expectedMapping.iteritems():
            fw.issuers[self.entity['Party B']] = issuer

            report = self.getReport()

            self.assertEqual(report.party[1].get('id'), 'partyA')
            self.assertEqual(report.party[1].partyId, 'LEI_FOR_ONBBKLEA1_Global_LEI')

            self.assertEqual(report.party[2].get('id'), 'partyB')
            self.assertEqual(report.party[2].partyId, 'LEI_FOR_ONBBKLEB1_{}'.format(issuer.replace(" ", "_")))

        # Try a default (unknown) one
        fw.issuers[self.entity['Party B']] = 'unknown_issuer'
        report = self.getReport()

        self.assertEqual(report.party[2].get('id'), 'partyB')
        self.assertEqual(report.party[2].partyId, 'LEI_FOR_ONBBKLEB1_unknown_issuer')
        self.assertEqual(report.party[2].partyId.get('partyIdScheme'), self.expectedDefault)

class TestPartyIdSchemeMapping_DF(TestPartyIdSchemeMapping):

    regime = 'DF'
    reportType = 'RT'

    def GetRequests(self, entity, sideId):
        return GetDFReportRequests(entity, sideId)

    def runTest(self):
        super(TestPartyIdSchemeMapping_DF, self)._runTest()

class TestPartyIdSchemeMapping_ODRF(TestPartyIdSchemeMapping):

    regime = 'ODRF'
    reportType = 'CONF'

    def GetRequests(self, entity, sideId):
        return GetODRFReportRequests(entity, sideId)

    def runTest(self):
        super(TestPartyIdSchemeMapping_ODRF, self)._runTest()

if __name__ == "__main__":
    PyscalTestProgram()

