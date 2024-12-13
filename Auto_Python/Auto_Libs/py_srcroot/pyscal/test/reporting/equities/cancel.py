from pyscal.test.reporting.equities import *

import _pyscal

from pyscal.test import PyscalTestProgram, PyscalTestCase

from lxml import objectify

class TestCancel(PyscalTestCase):

    def runTest(self):

        # Set up a cancelled trade
        entity = createAnAmericanIndexVarianceSwap(fw.factories)
        entity.save()
        entity = createNewEntitySide(entity, str(pyscal.static_data.traderB.userName), 'Recipient')
        entity = entity.createNewMajorVersion()
        entity.save()
        entity = createNewEntitySide(entity, str(pyscal.static_data.traderA.userName), 'Originator')
        entity['Contract State'] = 'Cancelled'
        makeReportableForSide(entity, 'Originator')
        entity.save()

        # Expect a single Global Cancel STATE report
        reports = getDFReports(entity, 'Originator')
        self.assertEqual(len(reports), 1)
        request, report = reports[0]
        self.assertEqual(request['transactionType'], 'Global Cancel')
        self.assertEqual(request['reportType'], 'STATE')

        # Expect a withdrawal element with <requestedAction>RetainRecords</requestedAction>
        # There was talk of having ExpungeRecords for global cancel, but DTCC aren't supporting it
        report = objectify.fromstring(report)
        self.assertEqual(report.withdrawal.requestedAction, 'RetainRecords')

        self.assertEqual(report.party[0].get('id'), 'MarkitSERV')
        self.assertEqual(report.party[1].get('id'), 'partyA')
        self.assertEqual(report.party[2].get('id'), 'partyB')

        self.assertEqual(report.party[0].partyId, '0000452A')
        self.assertEqual(report.party[1].partyId, 'LEI_FOR_ONBBKLEA1_ISSUER_FOR_ONBBKLEA1')
        self.assertEqual(report.party[2].partyId, 'LEI_FOR_ONBBKLEB1_ISSUER_FOR_ONBBKLEB1')

        self.assertEqual(report.party[0].partyId.get('partyIdScheme'), 'http://www.dtcc.com/coding-scheme/party-id')
        self.assertEqual(report.party[1].partyId.get('partyIdScheme'), 'http://www.markitwire.com/spec/2012/coding-scheme/legal-entity-name')
        self.assertEqual(report.party[2].partyId.get('partyIdScheme'), 'http://www.markitwire.com/spec/2012/coding-scheme/legal-entity-name')

if __name__ == "__main__":
    PyscalTestProgram()
