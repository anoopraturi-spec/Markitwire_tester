from pyscal.test.reporting.equities import *

import _pyscal

import datetime
from pyscal.test import PyscalTestProgram, PyscalTestCase

from lxml import objectify

fw.serverFunctionCache[('GetDFErrorCorrectionInfo', '*')] = '1;2;3;4;5;6;7;8;9;0'

class TestIncrease(PyscalTestCase):

    def increaseAndGetReports(self, entity, attrs={}):

        # Do the increase
        entity = createNewEntitySide(entity, str(pyscal.static_data.traderB.userName), 'Recipient')
        entity = entity.createNewMajorVersion()
        entity = createNewEntitySide(entity, str(pyscal.static_data.traderA.userName), 'Originator')
        entity['Contract State'] = 'Amended'
        entity['Amendment Reason'] = 'Increase'
        for k, v in attrs.iteritems():
            entity[k] = v

        # RT first (before done)
        makeReportableForSide(entity, 'Originator', conf=False)
        df_reports = getDFReports(entity, 'Originator')
        self.assertEqual(len(df_reports), 1)
        request, report = df_reports[0]
        self.assertEqual(request['reportType'], 'RT')

        # Go to Done
        makeReportableForSide(entity, 'Originator')

        # ODRF 'conf' type report
        odrf_reports = getODRFReports(entity, 'Originator')

        # PET and CONF
        df_reports.extend(getDFReports(entity, 'Originator'))
        self.assertEqual(len(df_reports), 3)

        # PET...
        request, report = df_reports[1]
        self.assertEqual(request['reportType'], 'PET')

        # .. and CONF
        request, report = df_reports[2]
        report = objectify.fromstring(report)
        self.assertEqual(request['transactionType'], 'Increase')
        self.assertEqual(request['reportType'], 'CONF')

        return entity, df_reports, odrf_reports

    def testEIVS(self):
        # Variance Swap increase not suppoted, move along
        pass

    def testEDS(self):
        # Dividend Swap increase not supported. Nothing to see here
        pass

    def testESS(self):

        entity = createAEuropeanShareSwap(fw.factories)

        notional = entity['Notional']
        a_date = '14-05-2007'
        another_date = '15-05-2007'
        modifiedNumberOfShares = 199
        entity, df_reports, odrf_reports = self.increaseAndGetReports(entity,
                {'Execution Time': a_date,
                 'IncTerm Trade Date': another_date,
                 'IncTerm Number Of Shares': modifiedNumberOfShares,
                 'IncTerm Type': 'Increase'})

        report = objectify.fromstring(df_reports[1][1])

        # changeInNotionalAmount should not be present
        self.assertEqual(report.xpath("//rec:changeInNotionalAmount", namespaces={'rec': 'http://www.fpml.org/FpML-5/recordkeeping'}), [])

        # modified number of units
        self.assertEqual(len(report.increase.changeInNumberOfUnits), 1)
        self.assertEqual(report.increase.changeInNumberOfUnits, modifiedNumberOfShares)

        # agreementDate (tied to execution time)
        agreementDate = report.increase.agreementDate.text
        agreementDate = datetime.date(*[int(elem) for elem in agreementDate.split('-')])
        self.assertEqual(agreementDate, entity['IncTerm Trade Date'])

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

        changeInNumberOfOptions = 250
        entity, df_reports, odrf_reports = self.increaseAndGetReports(entity,
                {'Inc/Dec Quantity': changeInNumberOfOptions,
                 'Inc/Dec Type': 'Increase'})

        self.assertEqual(len(odrf_reports), 1)
        self.assertEqual(len(df_reports), 3)

        for request, report in df_reports:
            report = objectify.fromstring(report)

            # changeInNotionalAmount shouldn't be present
            self.assertEqual(report.xpath("//rec:changeInNotionalAmount", namespaces={'rec': 'http://www.fpml.org/FpML-5/recordkeeping'}), [])

            # but changeInNumberOfOptions should be
            self.assertEqual(len(report.increase.changeInNumberOfOptions), 1)
            self.assertEqual(report.increase.changeInNumberOfOptions, changeInNumberOfOptions)

if __name__ == "__main__":
    PyscalTestProgram()
