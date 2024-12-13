from pyscal.test.reporting.equities import *

import _pyscal

from pyscal.test import PyscalTestProgram, PyscalTestCase

from lxml import objectify

fw.serverFunctionCache[('GetDFErrorCorrectionInfo', '*')] = '1;2;3;4;5;6;7;8;9;0'

class TestAmendment(PyscalTestCase):

    def amendAndGetReports(self, entity, attrs={}):

        # Do the amend
        entity = amend(entity)
        for k, v in attrs.iteritems():
            entity[k] = v

        # RT first (before done)
        makeReportableForSide(entity, 'Originator', conf=False)
        df_reports = getDFReports(entity, 'Originator')

        self.assertEqual([r[0]['reportType'] for r in df_reports], ['RT',])

        # Go to Done
        makeReportableForSide(entity, 'Originator', conf=True)

        # ODRF 'conf' type report
        odrf_reports = getODRFReports(entity, 'Originator')

        # PET and CONF
        df_reports.extend(getDFReports(entity, 'Originator'))
        self.assertEqual([r[0]['reportType'] for r in df_reports], ['RT', 'PET', 'CONF'])
        self.assertEqual([r[0]['transactionType'] for r in df_reports], ['Amend', 'Amend', 'Amend'])

        return entity, df_reports, odrf_reports

    def testEIVS(self):
        # Variance Swap increase not supported, move along
        pass

    def testEDS(self):
        # Dividend Swap increase not supported. Nothing to see here
        pass

    def testESS(self):

        entity = createAEuropeanShareSwap(fw.factories)

        notional = entity['Equity Notional']
        new_notional = notional + 1000
        entity, df_reports, odrf_reports = self.amendAndGetReports(entity,
                {'Equity Notional': new_notional})

        report = objectify.fromstring(df_reports[1][1])

        self.assertEqual(report.amendment.trade["{http://www.dtcc.com/ext}equitySwapTransactionSupplementDTCC"]["{http://www.fpml.org/FpML-5/recordkeeping}interestLeg"].notional.notionalAmount.amount, new_notional)

    def testESO(self):

        entity = createAnAmericanShareOption(fw.factories)
        # Fixup entity so it's valid. Difficult to do this in the create
        # function as other tests now rely on it being broken
        entity['Participant A'] = pyscal.static_data.bka.id
        entity['Participant B'] = pyscal.static_data.bkb.id
        entity['Party A'] = pyscal.static_data.traderA.defaultLE.bic
        entity['Party B'] = pyscal.static_data.traderB.defaultLE.bic
        entity['Book ID'] = 'Book 1'
        entity['Docs Sub Type'] = '2007 ISDA'
        entity['Master Confirmation Date'] = '2006-01-01'
        entity['Option Expiration Date'] = '2020-01-02'
        entity['Option Quantity'] = 100
        entity['Option Type'] = 'C'
        entity['Premium Payment Amount'] = 123
        entity['Premium'] = 0
        entity['Strike'] = 69

        strike = entity['Strike']
        new_strike = strike + 1000
        entity, df_reports, odrf_reports = self.amendAndGetReports(entity,
                {'Strike': new_strike})

        self.assertEqual(len(df_reports), 3)

        report = objectify.fromstring(df_reports[1][1])

        self.assertEqual(report.amendment.trade["{http://www.dtcc.com/ext}equityOptionTransactionSupplementDTCC"]["{http://www.fpml.org/FpML-5/recordkeeping}strike"].strikePrice, new_strike)

if __name__ == "__main__":
    PyscalTestProgram()
