from pyscal.test.reporting import *
from pyscal.test.reporting.rates import *

from pyscal.test import PyscalTestProgram, PyscalTestCase

from lxml import objectify

class TestCase(PyscalTestCase):

    def testEventTypes(self):
        entity = createIRS()
        entity['Is Historical Rates Trade'] = True
        entity['HK Intermediary Via'] = 'DTCCGTR'
        entity['Contract State'] = 'Clearing'
        requests = GetReportRequests(entity, 'Originator', action='Initial Seed')
        self.assertTrue('EMIR' in [request['regime'] for request in requests])

        for request in requests:
            r = GenerateReport(request, entity)
            report = objectify.fromstring(r)#GenerateReport(request, entity))
            if request['regime'] == 'EMIR':
                if request['transactionType'] == 'Backload':
                    self.assertEqual(report.originatingEvent, 'Trade')
                    self.assertEqual(report.tradingEvent.eventType, 'Backload')
            else:
                self.assertEqual(report.originatingEvent, 'Backload')
                self.assertEqual(report.tradingEvent.eventType, 'Trade')

if __name__ == "__main__":
    PyscalTestProgram()
