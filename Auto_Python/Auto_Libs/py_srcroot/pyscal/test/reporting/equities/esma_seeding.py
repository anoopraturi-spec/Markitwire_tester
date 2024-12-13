from pyscal.test.reporting import *
from pyscal.test.reporting.equities import *

from pyscal.test import PyscalTestProgram, PyscalTestCase

from lxml import objectify

class TestCase(PyscalTestCase):

    def testEventTypes(self):
        entity = createAEuropeanShareSwap(fw.factories)
        entity['Is Historical Rates Trade'] = True
        entity['Contract State'] = 'Clearing'
        #entity['USI'] = get_guid()
        entity['ES Within Jurisdiction'] = True
        entity['ES Report CONF'] = 'Yes if ESMA'
        entity['ES Report PTC'] = 'Yes if ESMA'
        #entity['ES Intermediary Via'] = 'DTCCGTR'
        entity['ES UTI Namespace'] = '0000452A'
        requests = GetReportRequests(entity, 'Originator', action='Initial Seed')

        self.assertTrue('EMIR' in [request['regime'] for request in requests])

        for request in requests:
            r = GenerateReport(request, entity)
            report = objectify.fromstring(r)
            if request['regime'] == 'EMIR':
                if request['transactionType'] == 'Backload':
                    self.assertEqual(report.originatingEvent, 'Trade')
                    self.assertEqual(report.tradingEvent.eventType, 'Backload')
            else:
                self.assertEqual(report.originatingEvent, 'Backload')
                self.assertEqual(report.tradingEvent.eventType, 'Trade')

if __name__ == "__main__":
    PyscalTestProgram()
