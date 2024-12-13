from pyscal.test.reporting import *

import _pyscal

from pyscal.test import PyscalTestProgram, PyscalTestCase

from lxml import objectify, etree

class TestGP(PyscalTestCase):

    def runTest(self):

        entity = pyscal.Entity("Generic Product", fw.factories)
        entity.nextButton()
        entity['Primary Asset Class'] = 'Equity Derivatives'
        entity['Participant A'] = pyscal.static_data.bka.id
        entity['Participant B'] = pyscal.static_data.bkb.id
        entity['Party A'] = pyscal.static_data.traderA.defaultLE.bic
        entity['Party B'] = pyscal.static_data.traderB.defaultLE.bic
        entity['Book ID'] = 'Book 1'
        entity['Effective Date'] = '2004-12-12'
        entity['Product ID Type'] = 'ISDA'
        entity['Product ID'] = 'Equity:Option:ParameterReturnDividend:Basket'
        entity['Reportable Price'] = 15
        entity['Rep Price Types'] = 'Level'
        entity['Payment Frequency Multiplier'] = '1'
        entity['Payment Frequency Period'] = 't'
        entity['Reset Frequency Multiplier'] = '1'
        entity['Reset Frequency Period'] = 't'
        entity['Currency'] = 'USD'
        entity['Notional'] = 100
        entity['Option Direction A'] = 'We'
        entity['Settlement Currency'] = 'USD'
        entity['Termination Date'] = '2020-12-12'

        entity['Underlier Row ID'] = '1'
        entity['Underlier Direction A'] = 'Pay'
        entity['Underlier Type'] = 'Equity'
        entity['Underlier Description'] = 'foo'

        makeReportableForSide(entity, 'Originator')
        entity.save()
        if not entity.isValid():
            print entity.validate()
        assert entity.isValid()

        reports = getDFReports(entity, 'Originator')

class Test40327(PyscalTestCase):
    def test40327(self):
        entity = pyscal.Entity("Generic Product", fw.factories)
        entity.nextButton()
        entity['Primary Asset Class'] = 'Equity Derivatives'
        entity['Participant A'] = pyscal.static_data.bka.id
        entity['Participant B'] = pyscal.static_data.bkb.id
        entity['Party A'] = pyscal.static_data.traderA.defaultLE.bic
        entity['Party B'] = pyscal.static_data.traderB.defaultLE.bic
        entity['Book ID'] = 'Book 1'
        entity['Effective Date'] = '2004-12-12'
        entity['Product ID Type'] = 'ISDA'
        entity['Product ID'] = 'Equity:Option:ParameterReturnDividend:Basket'
        entity['Reportable Price'] = 15
        entity['Rep Price Types'] = 'Level'
        entity['Payment Frequency Multiplier'] = '1'
        entity['Payment Frequency Period'] = 't'
        entity['Reset Frequency Multiplier'] = '1'
        entity['Reset Frequency Period'] = 't'
        entity['Currency'] = 'USD'
        entity['Notional'] = 100
        entity['Option Direction A'] = 'We'
        entity['Settlement Currency'] = 'USD'
        entity['Termination Date'] = '2020-12-12'
        entity['Master Agreement Version'] = 'ISDA 1992'

        entity['Underlier Row ID'] = '1'
        entity['Underlier Direction A'] = 'Pay'
        entity['Underlier Type'] = 'Equity'
        entity['Underlier Description'] = 'foo'

        makeReportableForSide(entity, 'Originator')
        entity.save()
        assert entity.isValid(), entity.validate()

        requests = GetReportRequests(entity, 'Originator')
        for request in requests:
            report = GenerateReport(request, entity)
            self.assertTrue(report)
            doc = objectify.fromstring(report)
            #print(etree.tostring(doc, pretty_print=True))
            # Verify only the year is reported
            self.assertEqual(doc['{http://www.fpml.org/FpML-5/recordkeeping}trade'].documentation.masterAgreement.masterAgreementVersion, 1992)


if __name__ == "__main__":
    PyscalTestProgram()
