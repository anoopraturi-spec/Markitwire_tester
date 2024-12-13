"""
This file demonstrates writing tests using the unittest module. These will pass
when you run "manage.py test".

Replace this with more appropriate tests for your application.
"""


import random
import datetime
import argparse
import sys
import unittest
import time

import cx_Oracle
from lxml import etree

from django.conf import settings
from django.test import TestCase

from reporting import *
from models import *
from util import *



class MockSDRTest(TestCase):

    class Sample(object):
        def __init__(self, trade_id, accepted, report, expected):
            self.filename = report
            self.trade_id = trade_id
            self.accepted = accepted
            with open('samples/' + report) as report:
                self.report = report.read()

            if expected is not None:
                with open('samples/' + expected) as expected:
                    self.expected = expected.read()
            else:
                self.expected = None

        def __repr__(self):
            return self.filename


    samples = [
        Sample(3165975, True, "odrf_rates_3165975.xml", "odrf_rates_3165975_Ack.xml"),
        Sample(3165962, True, "odrf_rates_3165962_cleared.xml", "odrf_rates_3165962_cleared_Ack.xml"),
        Sample(3015721, True, "odrf_rates_3015721.xml", "odrf_rates_3015721_Ack.xml"),
        Sample(3300367, True, "odrf_rates_3300367.xml", "odrf_rates_3300367_Ack.xml"),
        Sample(3166765, False, "odrf_rates_3166765_cleared_error.xml", "odrf_rates_3166765_cleared_error_Ack.xml"),

        Sample(3300368, True, "odrf_equities_3300368.xml", "odrf_equities_3300368_Ack.xml"),
        Sample(3300920, True, "odrf_equities_3300920.xml", "odrf_equities_3300920_Ack.xml"),
        Sample(3506912, True, "odrf_equities_3506912.xml", "odrf_equities_3506912_Ack.xml"),

        Sample(3141593, True, "df_rates_IRSFixFix_NewTrade_RT.xml", "df_rates_IRSFixFix_NewTrade_RT_Ack.xml"),
        Sample(3141594, True, "df_rates_IRSFixFixSwap_NewTrade_PET.xml", "df_rates_IRSFixFixSwap_NewTrade_PET_Ack.xml"),
        Sample(3141595, True, "df_rates_IRSFixFixSwap_NewTrade_Confirm.xml", "df_rates_IRSFixFixSwap_NewTrade_Confirm_Ack.xml"),

        Sample('MARKITWIRE0000000000000003389767', False, "df_equities_duplicate_usi_RT.xml", "df_equities_duplicate_usi_RT_Rej.xml"),

        Sample(3913375, True, "interop_3913375.xml", "interop_3913375.accepted.xml"),
        ]

    samples = {sample.trade_id: sample for sample in samples}

    def setUp(self):
        self.cursor = cx_Oracle.connect(settings.GTW_DB_LOGIN).cursor()


#    @disabled
    def test_xslt(self):
        directives = {
            True: Directive(action=Directive.ACCEPT),
            False: Directive(action=Directive.REJECT),
            None: None,
            }

        queue = OutQueue.objects.get(id=1)
        for sample in self.samples.values():
            print "Running XSLT test:", sample

            report = Report(xml = sample.report, queue = queue)
            report.clean()

            for should_accept, directive in directives.items():
                accepted, response, in_queue = make_response(directive, report)

                self.assertEqual(str(sample.trade_id), str(report.trade_id))
                self.assertEqual(queue.in_queue, in_queue)

                if should_accept is None:
                    self.assertEqual(accepted, sample.accepted)

                if should_accept == sample.accepted and sample.expected:
                    ignore_nodes = [
                        '//sdrh:ReceiveTime|//sdrh:ReleaseTime',
                        '//reporting:additionalData/reporting:string',
                        ]
                    if should_accept is not None:
                        ignore_nodes += [
                            '//reporting:reasonCode',
                            '//reporting:location',
                            '//reporting:description',
                            ]
                    expected = self._remove_nodes(sample.expected, ignore_nodes)
                    response = self._remove_nodes(response, ignore_nodes)
                    diff = DiffXml(expected, response)
                    self.assertEqual(diff, '', msg=diff)


    def _remove_nodes(self, xml, fields):
        xml = Clone(xml)
        for xpath in fields:
            try:
                for node in EvalXPath(xml, xpath):
                    node.getparent().remove(node)
            except etree.XPathEvalError as e:
                pass
        return xml


    def _get_trade_id(self, xml):
        import re
        xml = "".join(xml.splitlines())
        m = re.match('.*<partyReference href="markitSERV"/>\s*<tradeId tradeIdScheme="\w+">(.*)</tradeId>.*', xml)
        if m:
            return int(m.group(1)[:7])


    @disabled
    def test_roundtrip(self):
        print
        self._test_send_broken_message()
        for i in range(1, 1000):
            self._test_sending()
        # We can no longer test responses because tms_server is
        # picking them up from in_queue
        # self._test_receiving()


    def _test_sending(self):
        queue = OutQueue.objects.get(id=1)
        for sample in self.samples.values():
            print "Submitting trade %s..." % sample.filename
            msg_id = send_message(self.cursor, sample.report, queue)


    def _test_send_broken_message(self):
        queue = OutQueue.objects.get(id=1)
        print "Submitting broken trade..."
        msg_id = send_message(self.cursor, '<xml/>', queue)


    def _test_receiving(self):
#        queue = InQueue.objects.get(id=1)
        queue = OutQueue.objects.get(id=1)
        responses = {}
        for i in range(len(self.samples)):
            response = None
            while not response:
                try:
                    response, msg_id = receive_message(self.cursor, queue)
                    break
                except QueueEmpty:
                    sys.stdout.flush()
                    time.sleep(5)
                    self.cursor.close() # seems like we have to reconnect to get latest items
                    self.cursor = cx_Oracle.connect(settings.GTW_DB_LOGIN).cursor()
            trade_id = self._get_trade_id(response)
            responses[trade_id] = response

#        for trade_id, response in responses.items():
#            accepted = self._parse_response(trade_id, response)
#            self._compare_responses(trade_id, response, accepted)



    def _parse_response(self, trade_id, response):
        response = Parse(response)
        if HasNode(response, '//reporting:eventActivityReport'):
            print 'Trade %s is accepted' % trade_id
            return True
        elif HasNode(response, '//reporting:eventActivityReportException'):
            print 'Trade %s is rejected: %s, %s, %s' % (trade_id,
                    GetValue(response, '//reporting:eventActivityReportException//reporting:reasonCode'),
                    GetValue(response, '//reporting:eventActivityReportException//reporting:location'),
                    GetValue(response, '//reporting:eventActivityReportException//reporting:description'),)
            return False
        else:
            print response
            raise ValueError


    def _compare_responses(self, trade_id, response, accepted):
        sample = self.samples[trade_id]
        self.assertEqual(accepted, sample.accepted)
        diff = DiffXml(sample.expected, response)
        self.assertEqual(diff, '')



if __name__ == '__main__':
    args = argparse.ArgumentParser()
    args.add_argument('action', type=str,
                      choices=['xslt',
                               'send',
                               'receive',
                               'both'],
                      nargs='?',
                      default='both')

    args = args.parse_args(sys.argv[1:])

    tester = MockSDRTest()
    if args.action in ['xslt']:
        tester.test_xslt()
    if args.action in ['both', 'send']:
        tester.test_sending()
    if args.action in ['both', 'receive']:
        tester.test_receiving()
