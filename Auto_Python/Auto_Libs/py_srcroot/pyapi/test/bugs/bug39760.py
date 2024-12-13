""" API test script for Bug 39760, segfault with QueryDeals"""
from pyapi.util import PyAPITestCase, PyAPITestProgram
from pyapi.mwxml.mwSinkQuery import SinkQuery
from datetime import datetime, timedelta

class TestBug39760(PyAPITestCase):
    users = {'extractor': 'bug39760_extractor'}

    def testBug39760(self):
        startTime = datetime.strptime(self.extractor.GetStaticData('SERVERTIME', ' '), '%Y%m%d%H%M%S')
        startTime -= timedelta(hours=1)
        query = SinkQuery(ActivityStartDate=startTime, ExtendedInfo=1, activityType='All', ResultBatchSize=1)

        called = [False]

        def callback(result):
            called[0] = True

        self.extractor.QueryDeals(query, callback)
        while not called[0]:
            self.extractor.Poll(100, 100)

if __name__ == "__main__":
    PyAPITestProgram()
