#! /usr/bin/env python
"""API test script for SWBML round tripping"""

import sampler
from pyapi.util import PyAPITestCase, PyAPITestProgram

USER_NUM = 1

class TestSWBMLRoundTrip1(PyAPITestCase):
    users = {'sender': 'swbml_test_strategies',
             'receiverA': 'swbml_recv_strategies_A',
             'receiverB': 'swbml_recv_strategies_B'}

    def testRoundTrip(self):
        samples = sampler.GetSWBMLStrategySamples()
        processor = sampler.SampleProcessor(samples)
        processor.ProcessBrokeredStrategies(self.sender, self.receiverA, self.receiverB)


if __name__ == "__main__":
    PyAPITestProgram()
