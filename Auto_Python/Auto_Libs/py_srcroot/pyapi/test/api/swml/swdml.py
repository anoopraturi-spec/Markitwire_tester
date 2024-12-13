#! /usr/bin/env python
"""API test script for SWDML round tripping"""

import sampler
from sampler import RunType
from pyapi.util import PyAPITestCase, PyAPITestProgram
from pyapi.test.api.swml import allcase


# globals
USER_NUM = None
RUNTYPE = RunType.RT_NORMAL

class TestSWDMLRoundTripN(PyAPITestCase):
    users = lambda: allcase.TestSWMLAllCase.swdml_users(USER_NUM, RUNTYPE)
    users = staticmethod(users)

    def testRoundTrip(self):
        samples = sampler.GetSWDMLSamples(USER_NUM, RUNTYPE)
        processor = sampler.SampleProcessor(samples)
        processor.ProcessSWDMLSamples(self.sender, self.receiver, self.incoming, self.intermediary, RUNTYPE)


def main(userNum, runType = RunType.RT_NORMAL):
    global USER_NUM, RUNTYPE
    USER_NUM = userNum
    RUNTYPE = runType
    PyAPITestProgram(module=__name__)
