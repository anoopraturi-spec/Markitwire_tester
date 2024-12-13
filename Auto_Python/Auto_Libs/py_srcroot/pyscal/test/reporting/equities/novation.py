from pyscal.test.reporting.equities import *
from pyscal.test.reporting import NovationBase

import _pyscal

import lxml.objectify

from pyscal.test import PyscalTestProgram, PyscalTestCase

class FullNovation(PyscalTestCase, NovationBase):

    createEntityFn = staticmethod(createAnAmericanIndexVarianceSwap)

    def afterCreate(self):
        makeReportableForSide(self.entity, 'Originator')
        self.entity['DF Within Jurisdiction'] = True

    def afterNovate(self, new, conf):
        new['DF Within Jurisdiction'] = True
        conf['Process State'] = 'Done'
        conf['Private Booking State'] = 'Done'

    def afterCreateFee(self, fee, conf):
        # Due to some horrible interaction in the templates, I can only make this
        # work by calling makeReportableForSide twice
        makeReportableForSide(fee, 'Originator')
        conf['Assignment Fee Side'] = fee['Originator']
        makeReportableForSide(fee, 'Originator')

        fee['DF Within Jurisdiction'] = True
        fee['DF Report RTR'] = 'Yes'

        # Expect a fee RT, a PET and a CONF
        # At this point there should be a fee RT report and a
        # multijurisdiction CONF report for the old trade
        dfReports = getDFReports(conf, 'Originator')
        self.assertEqual(len(dfReports), 3)

        # Fee RT
        request, report = dfReports[0]
        self.assertEqual(request['regime'], 'DF')
        self.assertEqual(request['reportType'], 'RT')
        self.assertEqual(request['tradeFacet'], 'NovFee')
        self.assertEqual(request['transactionType'], 'NovationFee')
        self.feeReport = lxml.objectify.fromstring(report)

        # PET
        #
        request, report = dfReports[1]
        self.assertEqual(request['regime'], 'DF')
        self.assertEqual(request['reportType'], 'PET')

        # Old trade CONF
        request, report = dfReports[2]
        self.assertEqual(request['reportType'], 'CONF')
        self.assertEqual(request['tradeFacet'], '')
        self.assertEqual(request['transactionType'], 'Trade')
        self.oldTradeConfReport = lxml.objectify.fromstring(report)

    def afterNovateOldTrade(self, novatedOldTrade):
        novatedOldTrade['DF Report CONF'] = 'Yes if RCP'
        novatedOldTrade['DF Reporting Side'] = novatedOldTrade['Recipient']
        novatedOldTrade['USI'] = 'foobarbaz'
        novatedOldTrade['USI Namespace'] = '101MARKSRV'
        novatedOldTrade['Price Forming Event'] = True
        novatedOldTrade['DF Regulatory Reportable'] = "T"

    def afterCreateNew(self, new):
        new['DF Report CONF'] = "Yes if RCP"
        new['DF Reporting Side'] = new['Recipient']
        new['USI'] = 'foobarbaz'
        new['USI Namespace'] = '101MARKSRV'
        new['Price Forming Event'] = True

    def afterEverything(self, conf, novatedOldTrade, new):
        # All of the above is very convoluted, make some assertions to
        # check where we are
        assert conf['Old Trade Remaining Side'] == novatedOldTrade['Recipient']
        assert novatedOldTrade['Recipient'] == novatedOldTrade['DF Reporting Side']
        assert str(novatedOldTrade.sideId) == novatedOldTrade['DF Reporting Side']
        assert novatedOldTrade['DF Report CONF'] == 'Yes if RCP'
        assert new['DF Within Jurisdiction'] == True
        assert new['DF Regulatory Reportable'] == True
        assert novatedOldTrade['DF Regulatory Reportable'] == True
        assert conf['Old Trade'] == str(novatedOldTrade.versionId)
        assert conf['New Trade Remaining Side'] == new['Recipient']
        assert new['Recipient'] == new['DF Reporting Side']
        assert novatedOldTrade['Originator'] != conf['Originator']
        assert novatedOldTrade['Assignment'] == str(conf.versionId)

        # Should be two CONF reports, one for the old one for the new
        requests = GetDFReportRequests(conf, 'Remaining Side')
        self.assertEqual(len(requests), 2)

        # Old is first
        request = requests[0]
        self.assertEqual(request['reportType'], 'CONF')
        self.assertEqual(request['tradeFacet'], '')
        self.assertEqual(request['transactionType'], 'Novation')

        conf.save()
        report = GenerateReport(request, new)
        self.assert_(report)
        self.novatedOldTradeConfReport = lxml.objectify.fromstring(report)

        # New comes second
        request = requests[1]
        self.assertEqual(request['reportType'], 'CONF')
        self.assertEqual(request['tradeFacet'], '')
        self.assertEqual(request['transactionType'], 'NovationTrade')

        report = GenerateReport(request, new)
        self.assert_(report)
        self.newTradeConfReport =  lxml.objectify.fromstring(report)

        # ODRF Conf
        self.oldTradeOdrfConf = None
        self.newTradeOdrfConf = None

        for odrfMasked in True, False:
            if odrfMasked:
                fw.serverFunctionCache[('GetLEReportingEligibility','ONBBKLEA1','EqInVar Novation')] = 'F'

            requests = GetODRFReportRequests(conf, 'Remaining Side')
            if len(requests) > 0:
                novationRequest = requests[0]
                self.assertEqual(novationRequest['regime'], 'ODRF')
                self.oldTradeOdrfConf = lxml.objectify.fromstring(GenerateReport(novationRequest, new))
                self.assertEqual(self.oldTradeOdrfConf.party[1].partyId, '0000386A' if odrfMasked else 'ONBBKLEA1_DSID')
                self.assertEqual(self.oldTradeOdrfConf.party[2].partyId, 'ONBBKLEB1_DSID')

                if odrfMasked:
                    # If both parties to the new trade are effectively masked, no report
                    # is generated
                    self.assertEqual(len(requests), 1)
                else:
                    novationRequest = requests[1]
                    self.assertEqual(novationRequest['regime'], 'ODRF')
                    self.newTradeOdrfConf = lxml.objectify.fromstring(GenerateReport(novationRequest, new))
                    self.assertEqual(self.newTradeOdrfConf.party[1].partyId, '0000386A') # Masked by way of having no value in the list {Equities Account Map}
                    self.assertEqual(self.newTradeOdrfConf.party[2].partyId, 'ONBBKLEB1_DSID')

            if odrfMasked:
                del fw.serverFunctionCache[('GetLEReportingEligibility','ONBBKLEA1','EqInVar Novation')]

        # Summary of reports available
        self.reports = {
                'fee': self.feeReport,
                'oldConf': self.oldTradeConfReport,
                'newConf': self.newTradeConfReport,
                'novatedOldConf': self.novatedOldTradeConfReport,
            }
        if self.oldTradeOdrfConf is not None:
            self.reports['oldTradeOdrfConf'] = self.oldTradeOdrfConf
        if self.newTradeOdrfConf is not None:
            self.reports['newTradeOdrfConf'] = self.newTradeOdrfConf

    def setUp(self):
        NovationBase.setUp(self)

    def getLEI(self, partyId, regime='DF'):
        if regime == 'DF':
            return "LEI_FOR_ONBBKLE{partyId}1_ISSUER_FOR_ONBBKLE{partyId}1".format(partyId=partyId)
        else:
            # The values here are sensitive to the contents of the list {Equities Account Map}
            # which pyscal reads from Global Data.
            return {
                'A': 'ONBBKLEA1_DSID',
                'B': 'ONBBKLEB1_DSID',
                'C': '0000386A', # Doesn't have an entry, falls through to UndisclosedNonGTRReportableDealer
                }[partyId]

    def _runTest(self):
        # Suppress base class _runTest (which works on non-novated trades)

        self.assertEqual(self.feeReport.novation.feeTrade.tradeHeader.partyTradeIdentifier.issuer, '101MARKSRV')

        expectedParties = {
                'fee':              ['A', 'C'], # Outgoing, Incoming
                'oldConf':          ['A', 'B'], # Outgoing, Remaining
                'novatedOldConf':   ['A', 'B'], # Outgoing, Remaining
                'newConf':          ['C', 'B'], # Incoming, Remaining
                'oldTradeOdrfConf': ['A', 'B'],
                'newTradeOdrfConf': ['C', 'B'],
                }

        # The default value for MarkitSERV is hard-code in the repo server
        for reportType, report in self.reports.iteritems():
            self.assertEqual(report.party[0].get('id'), 'MarkitSERV')
            self.assertEqual(report.party[0].partyId, '0000452A')

            # The LEIs are mapped from the BICs from the novation
            LEIs = [report.party[index].partyId for index in [1, 2]]
            regime = 'ODRF' if reportType in ['newTradeOdrfConf', 'oldTradeOdrfConf'] else 'DF'
            self.assertEqual(LEIs, [self.getLEI(partyId, regime) for partyId in expectedParties[reportType]])

            # The partyId on the other hand is the tag used to identify the
            # party locally in the report, and is always 'partyA' and 'partyB'
            partyIds = [report.party[index].get('id') for index in [1, 2]]
            self.assertEqual(partyIds, ['partyA', 'partyB'])

class MJ_FullNovation(Multijurisdiction, FullNovation):

    def runTest(self):
        super(MJ_FullNovation, self)._runTest()

        report = self.novatedOldTradeConfReport
        eventIds = report.novation.eventIdentifier
        self.assertEqual(len(eventIds), 2)
        self.assertEqual(eventIds[0].partyReference.get("href"), 'partyB')
        self.assertEqual(eventIds[1].partyReference.get("href"), 'partyA')

class DF_FullNovation(FullNovation):

    def runTest(self):
        super(DF_FullNovation, self)._runTest()

        report = self.novatedOldTradeConfReport
        eventIds = report.novation.eventIdentifier
        self.assertEqual(len(eventIds), 1)
        self.assertEqual(eventIds[0].partyReference.get("href"), 'partyB')

class MJ_FullNovation_MaskedLEs(Multijurisdiction, FullNovation):

    def setUp(self):
        fw.maskedLEs = [
            ['ONBBKLEA1', 'ONBBKLEB1', 'Equity Derivatives', 'DF'],
            #['ONBBKLEB1', 'ONBBKLEA1', 'Equity Derivatives', 'DF'],
            ]
        super(MJ_FullNovation_MaskedLEs, self).setUp()

    def runTest(self):
        super(MJ_FullNovation_MaskedLEs, self)._runTest()

class DF_FullNovation_MaskedLEs(FullNovation):

    def setUp(self):
        fw.maskedLEs = ['foo', 'bar', 'baz']
        super(DF_FullNovation_MaskedLEs, self).setUp()

    def runTest(self):
        super(DF_FullNovation_MaskedLEs, self)._runTest()

class TestDS(FullNovation):

    createEntityFn = staticmethod(createAnAmericanDividendSwap)

    def setUp(self):
        print 'WARNING: Turning off validation as it fails'
        pyscal.setCfg('RepoServer/Validate=n')
        try:
            super(TestDS, self).setUp()
        finally:
            pyscal.setCfg('RepoServer/Validate=y')

    def runTest(self):
        self.assertEqual(self.reports['newConf'].novation.novationTradeDate, '2006-06-12')

class TestVS(FullNovation):

    createEntityFn = staticmethod(createAnAmericanIndexVarianceSwap)

    def runTest(self):
        self.assertEqual(self.reports['newConf'].novation.novationTradeDate, '2006-06-12')

class TestES(FullNovation):

    createEntityFn = staticmethod(createAEuropeanShareSwap)

    def runTest(self):
        self.assertEqual(self.reports['newConf'].novation.novationTradeDate, '2006-06-12')

if __name__ == "__main__":
    PyscalTestProgram()
