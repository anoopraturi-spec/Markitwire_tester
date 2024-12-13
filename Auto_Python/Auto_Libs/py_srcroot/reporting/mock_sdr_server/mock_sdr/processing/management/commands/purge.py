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

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError

from mock_sdr.processing.reporting import *
from mock_sdr.processing.models import *
from mock_sdr.processing.util import *



class Command(BaseCommand):

    def handle(self, *args, **kwargs):
        self.cursor = cx_Oracle.connect(settings.GTW_DB_LOGIN).cursor()
        for queue in OutQueue.objects.all():
            self._purge_messages(queue)

        count = Report.objects.filter(active=True).update(active=False)
        print ("%s reports in Django DB deactivated." % count)


    def _purge_messages(self, queue):
        sql = '''
        DECLARE
            v_dequeue_options    DBMS_AQ.DEQUEUE_OPTIONS_T;
            v_message_properties DBMS_AQ.MESSAGE_PROPERTIES_T;
            v_payload            SYS.MGW_BASIC_MSG_T;
        BEGIN
            v_dequeue_options.wait := DBMS_AQ.NO_WAIT;
            v_dequeue_options.consumer_name := :consumer_name;
            DBMS_AQ.DEQUEUE(
                    queue_name         => :queue_name,
                    dequeue_options    => v_dequeue_options,
                    message_properties => v_message_properties,
                    payload            => v_payload,
                    msgid              => :msg_id);
            :payload := v_payload.text_body.large_value;
            COMMIT;
        END;
        '''
        count = 0
        try:
            while True:
                payload = self.cursor.var(cx_Oracle.CLOB)
                msg_id = self.cursor.var(cx_Oracle.STRING)
                self.cursor.execute(sql,
                        queue_name=queue.name,
                        consumer_name=queue.consumer_name,
                        payload=payload,
                        msg_id=msg_id)
                count += 1
        except cx_Oracle.DatabaseError as e:
            if e.args[0].code == 25228:
                print("%s messages purged from gateway AQ %s" % (count, queue.name))
                return
            raise
