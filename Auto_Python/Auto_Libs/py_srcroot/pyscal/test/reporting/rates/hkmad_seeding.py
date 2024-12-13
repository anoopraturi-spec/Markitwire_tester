from pyscal.test.reporting import *
from pyscal.test.reporting.rates import *

from hkmad import createTrade, allProducts

from pyscal.test import PyscalTestProgram, PyscalTestCase

class TestCase(PyscalTestCase):

    def testNonDirectSeed(self):
        entity = createTrade(allProducts[0])
        entity['HK Intermediary Via'] = 'DTCCGTR'
        requests = GetHKReportRequests(entity, 'Originator', action='Initial Seed')
        self.assertEqual(len(requests), 1)
        reports = [GenerateReport(request, entity) for request in requests]
        requests = GetHKReportRequests(entity, 'Recipient', action='Initial Seed')
        self.assertEqual(len(requests), 1)

    def testNewTrade(self):
        entity = createTrade(allProducts[0])
        entity['HK Intermediary Via'] = 'DIRECT'
        requests = GetHKReportRequests(entity, 'Originator', action='Initial Seed')
        self.assertEqual(len(requests), 1)
        reports = [GenerateReport(request, entity) for request in requests]
        requests = GetHKReportRequests(entity, 'Recipient', action='Initial Seed')
        self.assertEqual(len(requests), 1)

    def testPTE(self):
        entity = createTrade(allProducts[0])
        entity = amend(entity)
        requests = GetHKReportRequests(entity, 'Originator', action='Initial Seed')
        self.assertEqual(len(requests), 1)
        requests = GetHKReportRequests(entity, 'Recipient', action='Initial Seed')
        self.assertEqual(len(requests), 1)

if __name__ == "__main__":
    PyscalTestProgram()
