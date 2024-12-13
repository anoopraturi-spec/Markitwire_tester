#! /usr/bin/env python
"""API test script for SWBML round tripping"""

import sampler
from pyapi.util import PyAPITestCase, PyAPITestProgram
from pyapi.test.api.swml import allcase

USER_NUM = None

class TestSWBMLRoundTripN(PyAPITestCase):
    users = lambda: allcase.TestSWMLAllCase.swbml_users(USER_NUM)
    users = staticmethod(users)

    def testRoundTrip(self):
        samples = sampler.GetSWBMLSamples(USER_NUM)
        processor = sampler.SampleProcessor(samples)
        processor.ProcessSWBMLSamples(self.sender, self.receiverA, self.receiverB)


def main(userNum):
    global USER_NUM
    USER_NUM = userNum
    PyAPITestProgram(module=__name__)

