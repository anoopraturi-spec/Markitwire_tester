from pyscal.test.reporting.rates import *
from reporting import gtr

from pyscal.test import PyscalTestProgram, PyscalTestCase

class TestMultiJurisdiction(PyscalTestCase):

    def setUp(self):
        self.gtr = gtr.GTR()
        previous_reports = []

    def testMJ(self):
        entity = createIRS()

        entity['DF Report CONF'] = 'Yes if RCP'
        entity['DF Report LIFECYCLE'] = 'Yes if RCP'
        entity['DF Reporting Side'] = entity['Originator']
        entity['DF Within Jurisdiction'] = True
        entity['DF Regulatory Reportable'] = True

        unilateralRegimes = ['JFSA', 'HKMA']
        for regime in unilateralRegimes:
            abbreviation = regime[:2]
            entity['{} Within Jurisdiction'.format(abbreviation)] = True
            entity['{} Report CONF'.format(abbreviation)] = 'Yes if {}'.format(regime)
            entity['{} UTI Namespace'.format(abbreviation)] = '0000452A'

        entity['HK Intermediary Via'] = 'DTCCGTR'
        entity['USI To UTI Copy Enabled'] = True

        entity = CompleteDirectDeal(entity)
        requests = GetReportRequests(entity, 'Originator', action='Feed')
        [self.gtr.submit(GenerateReport(request, entity)) for request in requests]

        positions = self.gtr.position(csv=False)
        self.assertEqual(len(positions), 1)
        position = positions[0]
        self.assertEqual(position['Submitted For'], 'LEI_FOR_ONBBKLEA1_ISSUER_FOR_ONBBKLEA1')
        self.assertEqual(position['USI Value'], 'MOCK_USI_VALUE')
        allRegimes = unilateralRegimes + ['CFTC',]
        self.assertEqual(position['Regulators'], set(allRegimes))

if __name__ == "__main__":
    PyscalTestProgram()
