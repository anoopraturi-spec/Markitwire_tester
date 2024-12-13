from pyscal.test.reporting.equities import *

import _pyscal

from pyscal.test import PyscalTestProgram, PyscalTestCase

gac['MergeDFODRFReports'] = 'T'
c[('GetDFErrorCorrectionInfo', '*')] = '1;2;3;4;5;6;7;8;9;0'
c[('GetPreviousReportInfo', '*', '*', '*', '*', '*', '*', '*')] = GetPreviousReportInfo

class TestCase(PyscalTestCase):

    def setUp(self):
        # Mask the LE for DF to make sure it doesn't affect the ODRF reporting
        fw.maskedLEs = [
            ['ONBBKLEB1', 'ONBBKLEA1', 'Equity Derivatives', 'DF'],
            ]
        super(TestCase, self).setUp()

    def tearDown(self):
        fw.maskedLEs = []
        clear_previous_reports()

    def check(self, requests, *expected):
        self.assertEqual([summary(request) for request in requests], list(expected))

    def test_DFODRF_to_ODRF(self):

        entity = createAnAmericanIndexVarianceSwap(fw.factories)
        makeReportableForSide(entity, 'Originator')

        # Reports are merged, hence GetODRFReportRequests returns nothing
        self.assertEqual(GetODRFReportRequests(entity, 'Originator'), [])

        # GetDFReportRequests returns both ODRF and DF reports
        # 1) a DF PET
        # 2) a DF/ODRF CONF
        df_requests = GetDFReportRequests(entity, 'Originator')
        self.check(df_requests,
            ['DF', 'PET', 'New', 'Trade', ''],
            ['DF ODRF', 'CONF', 'New', 'Trade', ''],
            )

        reports = [GenerateReport(request, entity) for request in df_requests]

        # Amend the trade
        entity = amend(entity)
        makeReportableForSide(entity, 'Originator', conf=True)

        # Switch to ODRF only, i.e. turn off DF reporting
        for type_ in ['RTR', 'CONF', 'LIFECYCLE', 'PET']:
            entity['DF Report {}'.format(type_)] = 'No'

        # Reports are merged, hence GetODRFReportRequests returns nothing
        self.assertEqual(GetODRFReportRequests(entity, 'Originator'), [])

        # DF reporting switched off, ODRF CONF only
        df_requests = GetDFReportRequests(entity, 'Originator', caller='ChatAffirm') # caller essential
        self.check(df_requests,
            ['DF ODRF', 'STATE', 'New', 'Exit', ''],
            ['ODRF', 'CONF', 'New', 'Trade', ''],
            )

        reports = [GenerateReport(request, entity) for request in df_requests]

    def test_ODRF_only(self):

        entity = createAnAmericanIndexVarianceSwap(fw.factories)
        makeReportableForSide(entity, 'Originator')

        # DF Reporting off
        for type_ in ['RTR', 'CONF', 'LIFECYCLE', 'PET']:
            entity['DF Report {}'.format(type_)] = 'No'

        # As report merging is on the ODRF report is returned by GetDFReportRequests
        odrf_requests = GetODRFReportRequests(entity, 'Originator')
        self.assertEqual(len(odrf_requests), 0)

        df_requests = GetDFReportRequests(entity, 'Originator', caller='ChatAffirm') # caller essential
        self.check(df_requests,
            ['ODRF', 'CONF', 'New', 'Trade', ''],
            )

        reports = [GenerateReport(request, entity) for request in df_requests]

if __name__ == "__main__":
    PyscalTestProgram()
