from pyscal.test.reporting import *
from pyscal.test.reporting.rates import *

import _pyscal
import pyscal
import pyscal.factoryplus
from reporting import gtr
from pyscal.test import PyscalTestProgram, PyscalTestCase

class TestCase(PyscalTestCase):

    def setUp(self):
        self.gtr = gtr.GTR()
        previous_reports = []

    def testNonDirect(self):
        entity = createIRS()
        entity['HK Within Jurisdiction'] = True
        entity['HK Report CONF'] = 'Yes if HKMA'
        entity['HK Report PTC'] = 'Yes if HKMA'
        entity['HK Intermediary Via'] = 'DTCCGTR'
        entity['HK UTI Namespace'] = '0000452A'
        CompleteDirectDeal(entity)
        requests = GetReportRequests(entity, 'Originator', action='Feed')
        reports = [GenerateReport(request, entity) for request in requests]
        [self.gtr.submit(report) for report in reports]
        self.assertEqual([position_summary(position) for position in self.gtr.position()], [
            ('LEI_FOR_ONBBKLEA1_ISSUER_FOR_ONBBKLEA1', 'MARKITWIRE12345', 'HKMA'),
        ])

if __name__ == "__main__":
    PyscalTestProgram()
