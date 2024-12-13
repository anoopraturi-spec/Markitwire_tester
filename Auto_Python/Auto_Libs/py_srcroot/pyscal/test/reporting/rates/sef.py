import pyscal
from reporting import gtr

from lxml import objectify

from pyscal.test.reporting.rates import *
from pyscal.test import PyscalTestProgram, PyscalTestCase

def getSefTrade():

    entity = createIRS()
    entity['SEF Trade'] = True
    entity['Broker Side'] = 'F'*32
    entity['Broker Participant'] = pyscal.static_data.bra.id
    entity['Broker'] = pyscal.static_data.brokerA.defaultLE.bic

    # FIXME: Manually insert the broker side into the header
    # The standard mechanism for this is just to save the entity, at which
    # point PDF handles the insertions of the sides into the header, but it
    # does it based on looking for the "side field" properties of each
    # attribute. For example {Participant A} has a side field of "Originator".
    # For this to work {Broker Participant} ought to have side field = "Broker Side"
    # but it doesn't. I don't dare change that without all the api tests passing,
    # and they are currently broekn, hence this temporary hack.
    import _pyscal
    _pyscal.pdf_entity_AddEntitySideToHeader(entity.entity, _pyscal.SideIdType(entity['Broker Side']), _pyscal.GroupId(entity['Broker Participant']))

    entity = entity.createNewMinorVersion(pyscal.static_data.brokerA.userName, 'Broker Side')

    entity['SEF Trade'] = True
    entity['SEF Reporting'] = True
    entity['DF Report CONF'] = 'Yes'
    entity['DF Report LIFECYCLE'] = 'Yes'
    entity['DF Reporting Side'] = entity['Originator']
    entity['DF Within Jurisdiction'] = True
    entity['DF Regulatory Reportable'] = True

    return entity

class TestCase(PyscalTestCase):

    def setUp(self):
        self.gtr = gtr.GTR()
        previous_reports = []

    def testSefNonVoluntaryReporting(self):
        entity = getSefTrade()
        entity = CompleteDirectDeal(entity)
        entity['SEF Reporting'] = False # SEF not reporting
        makeReportableForSide(entity, 'Originator')
        requests = GetReportRequests(entity, 'Originator', action='Feed')
        reports = [GenerateReport(request, entity) for request in requests]
        [self.gtr.submit(report) for report in reports]
        self.assertEqual([position_summary(position) for position in self.gtr.position()], [
            ('LEI_FOR_ONBBKLEA1_ISSUER_FOR_ONBBKLEA1', 'MOCK_USI_VALUE', 'CFTC'), # Not voluntary
            ])

    def testSefVoluntaryReporting(self):
        entity = getSefTrade()
        entity = CompleteDirectDeal(entity)
        entity['SEF Reporting'] = True # SEF reporting
        makeReportableForSide(entity, 'Originator')
        requests = GetReportRequests(entity, 'Originator', action='Feed')
        reports = [GenerateReport(request, entity) for request in requests]
        [self.gtr.submit(report) for report in reports]
        self.assertEqual([position_summary(position) for position in self.gtr.position()], [
            ('LEI_FOR_ONBBKLEA1_ISSUER_FOR_ONBBKLEA1', 'MOCK_USI_VALUE', ''), # Voluntary
            ])

    def testSefTradeHeader(self):

        entity = getSefTrade()
        entity = CompleteDirectDeal(entity)
        requests = GetReportRequests(entity, 'Broker Side', action='Feed')
        reports = [GenerateReport(request, entity) for request in requests]
        [self.gtr.submit(report) for report in reports]
        self.assertEqual([position_summary(position) for position in self.gtr.position()], [
            ('LEI_FOR_ONBBKLEA1_ISSUER_FOR_ONBBKLEA1', 'MOCK_USI_VALUE', 'CFTC'),
            ('LEI_FOR_ONBBKLEB1_ISSUER_FOR_ONBBKLEB1', 'MOCK_USI_VALUE', 'CFTC'),
            ])
        self.assertEqual(len(reports), 1)

        report = objectify.fromstring(reports[0])

        # SEF report is on behalf of the two counterparties
        self.assertEqual([obo.partyReference.get('href') for obo in report.onBehalfOf], ['partyA', 'partyB'])

        # Only three parties have a partyTradeInformation block, the SEF doesn't have one
        # Not sure why it's [partyB, partyA] - possibly because party B is the RCP
        partyTradeInformation = report.trade.tradeHeader.partyTradeInformation
        parties = [pti.partyReference.get('href') for pti in partyTradeInformation]
        self.assertEqual(parties, ['Submitter', 'partyA', 'partyB'])

        # Inside the broker partyTradeInformation we refer to all the other parties, including
        # the SEF (broker) which has a role of 'ExecutionFacility'
        parties = [rp.partyReference.get('href') for rp in partyTradeInformation[0].relatedParty]
        self.assertEqual(parties, ['Submitter', 'partyA', 'partyB', 'broker','ConfirmationPlatform'])

        roles = [rp.role for rp in partyTradeInformation[0].relatedParty]
        self.assertEqual(roles, ['TradeSource', 'ReportingParty', 'Counterparty', 'ExecutionFacility','ConfirmationService'])

        counterpartyTradeInformation = partyTradeInformation[1:]
        parties = [pti.partyReference.get('href') for pti in counterpartyTradeInformation]
        self.assertEqual(parties, ['partyA', 'partyB'])
        supervisoryBodies = [pti.reportingRegime.supervisorRegistration.supervisoryBody for pti in counterpartyTradeInformation]
        self.assertEqual(supervisoryBodies, ['CFTC', 'CFTC'])

        # Only partyA, the rcp, should have the RCP fields in reportingRegime
        for cti in counterpartyTradeInformation:
            if cti.partyReference.get('href') == 'partyA':
                self.assertEqual(cti.reportingRegime.reportingRole, 'ReportingParty')
                self.assertEqual(cti.reportingRegime.reportingPurpose, 'Confirm')
                self.assertEqual(cti.reportingRegime.mandatorilyClearable, False)
                self.assertEqual(cti.reportingRegime.entityClassification, 'Financial')
            else:
                self.assertEqual(cti.partyReference.get('href'), 'partyB')
                self.assertFalse(hasattr(cti.reportingRegime, 'reportingRole'))
                self.assertEqual(cti.reportingRegime.reportingPurpose, 'Confirm')
                self.assertEqual(cti.reportingRegime.mandatorilyClearable, False)
                self.assertEqual(cti.reportingRegime.entityClassification, 'Financial')

        # Parties
        self.assertEqual([elem.get('id') for elem in report.party], ['MarkitSERV', 'partyA', 'partyB', 'broker', 'Submitter','ConfirmationPlatform','beneficiary'])

        # need to put something more in here to differentiate between sef cici vs sef ddrl
        self.assertEqual([elem.partyId for elem in report.party], ['0000452A', 'LEI_FOR_ONBBKLEA1_ISSUER_FOR_ONBBKLEA1', 'LEI_FOR_ONBBKLEB1_ISSUER_FOR_ONBBKLEB1', 'LEI_FOR__ISSUER_FOR_', 'LEI_FOR__ISSUER_FOR_','MarkitSERV','LEI_FOR__ISSUER_FOR_'])

if __name__ == "__main__":
    PyscalTestProgram()
