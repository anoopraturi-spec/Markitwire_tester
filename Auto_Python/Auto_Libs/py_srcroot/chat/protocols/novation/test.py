#!/usr/bin/env python

import unittest
from chat.protocols.test import Helper
import chat.process.factory as factory

class TestNovation(Helper, unittest.TestCase):

    def __init__(self, methodName):

        unittest.TestCase.__init__(self, methodName)
        Helper.__init__(self, 'novation', __file__)

    # def testProVsXml(self):

    #     import chat.protocols.direct.pro as pro

    #     excludes = []

    #     self.checkProcessEquivalentToXml(uri = 'protocol:chat.protocols.direct.pro.novation', xml_exclude = excludes)

    def testTrace(self):

        Xml,_,_ = factory.create(self.get_xml_uri())
        traces,_,_ = factory.create('trace:novation:chat.protocols.novation.novation_traces')

        #self.checkPtracesQ(Xml, traces)


    def testImitation(self):
        pass

    def testAlgebraEquivalentToXml(self):
        self.checkProcessEquivalentToXml(xml_exclude = [ 'withdraw', 'reject' ])

if __name__ == '__main__':
    unittest.main()
