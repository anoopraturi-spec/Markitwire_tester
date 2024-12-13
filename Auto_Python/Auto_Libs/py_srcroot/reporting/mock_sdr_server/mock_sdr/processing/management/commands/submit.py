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
from django.core.management.base import BaseCommand, CommandError

from mock_sdr.processing.reporting import *
from mock_sdr.processing.models import *
from mock_sdr.processing.util import *



class Command(BaseCommand):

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

        Sample(3506912, False, "df_equities_duplicate_usi_RT.xml", "df_equities_duplicate_usi_RT_Rej.xml"),

        Sample(601445, True, "interop_3913375.xml", "interop_3913375.accepted.xml"),
        ]

    samples = {sample.trade_id: sample for sample in samples}


    def handle(self, num_submits=1, **kwargs):
        num_submits = int(num_submits)
        self.cursor = cx_Oracle.connect(settings.GTW_DB_LOGIN).cursor()

        self._test_send_broken_message()
        for i in range(0, num_submits):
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
