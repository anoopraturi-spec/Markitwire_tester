from pyscal.test.reporting.equities import *

import _pyscal

from pyscal.test import PyscalTestProgram, PyscalTestCase

from lxml import objectify

class Common(PyscalTestCase):

    def _testReport(self, entity, reportingSideRole):

        # Expect a single conf report
        reports = getDFReports(entity, reportingSideRole)
        confFound = False
        for request_, report_ in reports:
            if request_['reportType'] == 'CONF':
                if confFound:
                    self.assert_(False, 'Multiple CONFs')
                confFound = True
                request, report = request_, report_
        report = objectify.fromstring(report)

        self.assertEqual(request['regime'], self.regime)
        onBehalfOfs = [self.reportingParty,] if self.regime == 'DF' else ['partyA', 'partyB']
        self.assertEqual(getOnBehalfOfs(report), onBehalfOfs)

        # There are three partyTradeInformations: MarkitSERV, partyA and partyB
        self.assertEqual(len(report.trade.tradeHeader.partyTradeInformation), 3)

        # MarkitSERV partyTradeInformation
        pti = report.trade.tradeHeader.partyTradeInformation[0]
        self.assertEqual(pti.partyReference.get('href'), 'MarkitSERV')
        self.assertEqual(len(pti.relatedParty), 4)

        def getRole(party):
            if party == 'MarkitSERV':
                return 'TradeSource'
            return 'ReportingParty' if self.regime == 'DF' and party == self.reportingParty else 'Counterparty'
        mservPartyInfo = [(party, getRole(party)) for party in ['MarkitSERV', 'partyA', 'partyB']]

        for index, (party, role) in enumerate(mservPartyInfo):
            self.assertEqual(pti.relatedParty[index].partyReference.get('href'), party)
            self.assertEqual(pti.relatedParty[index].role, role)

        # The reporting party always comes first
        reportingPartyTradeInfo = report.trade.tradeHeader.partyTradeInformation[1]
        self.assertEqual(reportingPartyTradeInfo.partyReference.get('href'), self.reportingParty)
        expectedReportingRegimes = 1 if self.regime == 'DF' else 2
        self.assertEqual(len(reportingPartyTradeInfo.reportingRegime), expectedReportingRegimes)

        reportingRegimeDF = reportingPartyTradeInfo.reportingRegime[0]
        self.assertEqual(reportingRegimeDF.reportingPurpose, 'Confirm')
        self.assertEqual(reportingRegimeDF.mandatorilyClearable, False)
        self.assertEqual(reportingRegimeDF.reportingRole, self.reportingRole)
        if self.reportingRole == 'ReportingParty':
            self.assertEqual(reportingRegimeDF.supervisorRegistration.supervisoryBody, 'CFTC')
        else:
            self.assert_(not hasattr(reportingRegimeDF, 'supervisorRegistration'))

        if self.regime != 'DF':
            self.assertEqual(reportingPartyTradeInfo.reportingRegime[1].supervisorRegistration.supervisoryBody, 'ODRF')
            self.assertEqual(reportingPartyTradeInfo.reportingRegime[1].reportingPurpose, 'Confirm')
            self.assertEqual(reportingPartyTradeInfo.reportingRegime[1].reportingRole, 'ReportingParty')
            #self.assert_(not hasattr(reportingPartyTradeInfo.reportingRegime[1], 'mandatorilyClearable'))

        # followed by the non reporting party
        nonReportingParty = 'partyA' if self.reportingParty == 'partyB' else 'partyB'
        self.nonReportingPartyTradeInfo = report.trade.tradeHeader.partyTradeInformation[2]
        self.assertEqual(self.nonReportingPartyTradeInfo.partyReference.get('href'), nonReportingParty)
        if self.regime == 'DF':
            self.assert_(not hasattr(self.nonReportingPartyTradeInfo, 'reportingRegime'))
        else:
            # Either ODRF or DF ODRF, either way there should be a reporting regime
            self.assertEqual(len(self.nonReportingPartyTradeInfo.reportingRegime), 1)
            self.assertEqual(self.nonReportingPartyTradeInfo.reportingRegime.supervisorRegistration.supervisoryBody, 'ODRF')
            self.assertEqual(self.nonReportingPartyTradeInfo.reportingRegime.reportingPurpose, 'Confirm')
            self.assertEqual(self.nonReportingPartyTradeInfo.reportingRegime.reportingRole, 'ReportingParty')
            #self.assert_(not hasattr(self.nonReportingPartyTradeInfo.reportingRegime, 'mandatorilyClearable'))

        return reports

class DF_CONF_Originator_RCP(Common):

    regime = 'DF'
    reportingParty = 'partyA'
    reportingRole = 'ReportingParty'

    def runTest(self):
        entity = createAnAmericanIndexVarianceSwap(fw.factories)
        makeReportableForSide(entity, 'Originator', conf=True)
        self._testReport(entity, 'Originator')

class DF_CONF_Originator_Voluntary(Common):

    regime = 'DF'
    reportingParty = 'partyA'
    reportingRole = 'VoluntaryParty'

    def runTest(self):
        entity = createAnAmericanIndexVarianceSwap(fw.factories)
        makeReportableForSide(entity, 'Originator', conf=True)
        entity['DF Reporting Side'] = entity['Recipient']
        self._testReport(entity, 'Originator')

class DF_CONF_Recipient_RCP(Common):

    regime = 'DF'
    reportingParty = 'partyB'
    reportingRole = 'ReportingParty'

    def runTest(self):
        entity = createAnAmericanIndexVarianceSwap(fw.factories)
        entity = createNewEntitySide(entity, "recipient_user", "Recipient")
        makeReportableForSide(entity, 'Recipient', conf=True)
        self._testReport(entity, 'Recipient')

#class DF_CONF_Recipient_Voluntary(RecipientReports, Voluntary_Reports, CONF_Recipient_Voluntary):

#    def runTest(self):
#        super(DF_CONF_Recipient_Voluntary, self)._testReport()

# have bodged this class to check that classification omission works ok
class DF_ODRF_CONF_Originator_RCP(Multijurisdiction, Common):

    regime = 'DF ODRF'
    reportingParty = 'partyA'
    reportingRole = 'ReportingParty'

    def test_with_omission(self):
        self._test_omission(True)

    def test_without_ommission(self):
        self._test_omission(False)

    def _test_omission(self, omit):

        #self.regime = DF_ODRF_CONF_Originator_RCP.regime
        entity = createAnAmericanIndexVarianceSwap(fw.factories)
        makeReportableForSide(entity, 'Originator')

        # formatting where the omit is being set
        def create_omit_override(omit):
            gle = ('GetReportingPreferenceForLE', '*', '*', '*', '*', '*')
            merge = ('GetGlobalAttribute','MergeDFODRFReports')
            level =('GetReportingLevelForLE','*','*','*')
            omit = omit and "true" or "false"
            cache =  {
                gle : "CONF;Yes;DTCC SDR via DTCC GTR;false;false;false;false;false;false;false;false;{}".format(omit), # because you want to omit
                merge : 'T', # because otherwise you won't get DF ODRF
                level : 'FIN' } # in order to put out a classification

            return cache

        from pyscal.test.reporting import OverrideCache, fpml_namespace

        with OverrideCache(fw.serverFunctionCache, create_omit_override(omit)):
            requestReports = Common._testReport(self, entity, 'Originator')

            for request, report in requestReports:
                if request['reportType'] != 'CONF':
                    continue

                report = lxml.etree.fromstring(report)
                #print lxml.etree.tostring(report, pretty_print = True)
                classifications = report.xpath("//fpml:classification/text()", namespaces = fpml_namespace)
                self.assertEqual(len(classifications), 2 - omit)

if __name__ == "__main__":
    PyscalTestProgram()
