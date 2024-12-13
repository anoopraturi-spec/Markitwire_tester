#!/usr/bin/env python

import unittest
import chat.process.factory as factory
from chat.protocols.test import Helper

class TestDirect(Helper, unittest.TestCase):

    def __init__(self, methodName):

        unittest.TestCase.__init__(self, methodName)
        Helper.__init__(self, 'direct', __file__)

    def testProVsXml(self):

        import chat.protocols.direct.pro as pro

        excludes = [
            'transfer',
            'transferPickup',
            'uniamend'
             ]

        self.checkProcessEquivalentToXml(uri = 'protocol:chat.protocols.direct.pro.direct', xml_exclude = excludes)

    def testEuImitation(self):

        self.checkImitation('eu', traces_module = 'chat.protocols.direct.eu_traces')

    def testTrace(self):

        """The model doesn't care about biamends. So strip out biamends and then direct:algebra should be able to do everything that the trace can do."""

        P, _, _ = factory.create('algebra:direct')

        def is_not_biamend(trace):

            return not any (action.what == 'SA' for action in trace)


        import chat.process.trace as t
        Q = t.get_protocol('direct', 'chat.protocols.direct.direct_traces', filter = is_not_biamend)

        import chat.process.process as process

        # notification tests now include a clearing role that is not actually used in the ordinary direct tests
        exclude_roles = set(['clearing'])

        self.checkPtracesQ(P, Q, exclude_roles = exclude_roles)

    def testUrl(self):

        from chat.process.browser import Process
        P = Process('algebra:direct')
        Q = Process('algebra:direct.sender')

    def testTraceProjection(self):

        self.checkTraceProjection(exclude = ['submitDraft' ])

if __name__ == '__main__':
    unittest.main()
