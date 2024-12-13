#!/usr/bin/env python

import unittest
import networkx as nx
import chat.process.factory as factory
import chat.process.process as process
from chat.tool.imitate import Imitation # ugly bringing in a class from tool
from chat.process.browser import Process
from chat.process.trace_if import Traces

class Helper(object):

    def __init__(self, protocol, file):

        self.protocol = protocol
        self.traces_module = 'chat.protocols.%s.%s_traces' % (protocol, protocol)
        self.file = file

    def get_xml_uri(self):

        from os.path import dirname, abspath,join
        directory = dirname(self.file)
        xml = abspath(join(directory, self.protocol + '.xml'))
        return 'xml:' + xml

    def checkTraceProjection(self, module = None, protocol = None, exclude = None):
        """Traces should not shrink in size when projected.

        If they shrink then the visibilities must have been constructed incorrectly."""

        import chat.process.trace as t

        module = module or self.traces_module
        protocol = protocol or self.protocol

        uri = 'trace:%s:%s' % (protocol, module)
        Unprojected = Process(uri = uri, project = False)
        Projected = Process(uri = uri, project = True)

        if exclude:
            Unprojected.exclude(exclude, deep = True)
            Projected.exclude(exclude, deep = True)
        for child in Projected:
            u_edges = Unprojected[child].PG.G.number_of_edges()
            p_edges = Projected[child].PG.G.number_of_edges()

            self.assertEqual(u_edges, p_edges)

    def testTraceProjection(self):

        self.checkTraceProjection()

    def checkPtracesQ(self, P, Q, exclude_roles = None):

        for name in Q:

            if exclude_roles and name in exclude_roles:
                continue

            Pchild = P[name]
            Qchild = Q[name]

            traced = process.trace(Pchild, Qchild)

            num_traced = len(traced)
            num_to_trace = Qchild.G.number_of_edges()
            there_should_at_least_be = Pchild.G.number_of_edges()

            self.assert_(num_to_trace >= there_should_at_least_be)
            self.assertEqual(num_traced, num_to_trace)

    def checkImitation(self, protocol, traces_module):

        imitation = Imitation(protocol, traces_module)

        num_equivalents = len(imitation.equivalents)
        num_shared = len(imitation.shared)

        self.assertEqual(num_equivalents, num_shared)

    def testImitation(self):

        self.checkImitation(self.protocol, self.traces_module)

    def checkProcessEquivalentToXml(self, uri = None, xml_exclude = None):

        if not uri:
            uri = 'algebra:' + self.protocol
        xml_uri = self.get_xml_uri()

        P = Process(uri = uri, project = True)
        Xml = Process(uri = xml_uri, project = True)

        if xml_exclude:
            Xml.exclude(actions = xml_exclude, deep = True)

        P.minimise(deep=True)
        Xml.minimise(deep=True)

        from chat.process.process import trace

        PG = P.PG
        XG = Xml.PG

        p_edges = PG.G.number_of_edges()
        x_edges = XG.G.number_of_edges()

        self.assertEqual(p_edges, x_edges)

        traced1 = trace(PG, XG)
        traced2 = trace(XG, PG)

        self.assertEqual(len(traced1), x_edges)
        self.assertEqual(len(traced2), p_edges)

    def testAlgebraEquivalentToXml(self):

        self.checkProcessEquivalentToXml()

    def testMinimised(self):

        def get_leaf_size(process):
            hierarchy = process.get_hierarchy()
            return dict((path, P.PG.G.number_of_nodes()) \
                        for path, P in process.get_hierarchy().iteritems() if P.is_leaf())

        uri = self.get_xml_uri()
        process = Process(uri = uri)

        size = get_leaf_size(process)

        for P in process.get_hierarchy().values():

            P.minimise()

        minimised_size = get_leaf_size(process)

        self.assertEqual(size, minimised_size)

    def testProjected(self):

        def get_num_edges(process):

            return dict((path, P.PG.G.number_of_edges()) for path, P in process.get_hierarchy().iteritems())

        process = Process(uri = self.get_xml_uri(), project = False)
        projected = Process(uri = self.get_xml_uri(), project = True)

        size = get_num_edges(process)
        projected_size = get_num_edges(projected)

        self.assertEqual(size, projected_size)

class Coverage(unittest.TestCase):

    """Test to give me some idea of how much coverage of the notifications api we have.

    Coverage is measured by looking at what proportion of the notification traces can be imitated.
    Wrap this up in one test because really this is as much a utility to measure how far we have got as it is a test."""

    def test(self):

        from chat.tool.coverage import get_protocol_coverage

        coverage = get_protocol_coverage()

        total_traced, total_traces = 0, 0
        for num_traced, num_traces in coverage.values():
            total_traced += num_traced
            total_traces += num_traces

        # this is our working condition - idea is to bump up the pct every day by, say, 2.5%
        pct = (100.0 * total_traced) / total_traces
        self.assert_(pct > 42.5)

if __name__ == '__main__':
    unittest.main()
