import json
import os.path
from datetime import datetime

import cx_Oracle
from lxml import etree

from django.conf import settings

from models import *
from util import *


class QueueEmpty(Exception):
    pass


def send_message(cursor, message, queue):

    sql = '''
        DECLARE
            v_enqueue_options    DBMS_AQ.ENQUEUE_OPTIONS_T;
            v_message_properties DBMS_AQ.MESSAGE_PROPERTIES_T;
            v_recipients         DBMS_AQ.AQ$_RECIPIENT_LIST_T;
            v_payload            SYS.MGW_BASIC_MSG_T;
        BEGIN
            v_payload := SYS.MGW_BASIC_MSG_T(
                    header =>    SYS.MGW_NAME_VALUE_ARRAY_T(),
                    text_body => SYS.MGW_TEXT_VALUE_T(NULL, :payload),
                    raw_body =>  NULL);
            IF :consumer_name IS NOT NULL THEN
                v_recipients(1) := SYS.AQ$_AGENT(:consumer_name, NULL, 0);
                v_message_properties.recipient_list := v_recipients;
            END IF;
            DBMS_AQ.ENQUEUE(
                    queue_name         => :queue_name,
                    enqueue_options    => v_enqueue_options,
                    message_properties => v_message_properties,
                    payload            => v_payload,
                    msgid              => :msg_id);
            COMMIT;
        END;
    '''

    payload = cursor.var(cx_Oracle.CLOB)
    payload.setvalue(0, message)
    msg_id = cursor.var(cx_Oracle.STRING, 256)

    cursor.execute(sql,
            queue_name=queue.name,
            consumer_name=queue.consumer_name,
            payload=payload,
            msg_id=msg_id)

    msg_id = msg_id.getvalue()
    return msg_id


def receive_message(cursor, queue):

    sql = '''
        DECLARE
            v_dequeue_options    DBMS_AQ.DEQUEUE_OPTIONS_T;
            v_message_properties DBMS_AQ.MESSAGE_PROPERTIES_T;
            v_payload            SYS.MGW_BASIC_MSG_T;
        BEGIN
            IF :consumer_name IS NOT NULL THEN
                v_dequeue_options.consumer_name := :consumer_name;
            END IF;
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

    payload = cursor.var(cx_Oracle.CLOB)
    msg_id = cursor.var(cx_Oracle.STRING)
    try:
        cursor.execute(sql,
                queue_name=queue.name,
                consumer_name=queue.consumer_name,
                payload=payload,
                msg_id=msg_id)
    except cx_Oracle.DatabaseError as e:
        if e.args[0].code == 25228:
            # Empty queue
            # ORA-25228: timeout or end-of-fetch during message dequeue
            raise QueueEmpty()
        raise

    msg = payload.getvalue().read()
    msg_id = msg_id.getvalue()
    return msg, msg_id


def open_xsl(filename):
    with open(os.path.join(settings.BASE_DIR, 'xslt', filename)) as f:
        return f.read()

accept_xsl = open_xsl('accept.xsl')
reject_xsl = open_xsl('reject.xsl')


exceptions = {
    'TRT0036': {
            'reasonCode': 'TRT0036',
            'location': 'Business Exception',
            'description': 'Both Party1 and Party2 cannot be Private Clients',
            }
}


class DiscardReport(Exception):
    pass


def always_reject(directive, msg, data):
    return False, data


def always_accept(directive, msg, data):
    return True, {}


def run_mock_rules(report_type, msg):
    if report_type == Report.INTEROP:
        return True, {}
        
    xpath = "//reporting:party[@id='%s']/reporting:partyId"

    try:
        party1 = GetValue(msg, xpath % 'Party1')
        party2 = GetValue(msg, xpath % 'Party2')
    except NodeDoesNotExist:
        return True, {}

    if party1 == party2 == '0000385A':
        return False, exceptions['TRT0036']
    else:
        return True, {}


def run_evaled_rules(directive, msg):
    evaled_func = eval(directive.eval_func)
    data = json.loads(directive.eval_data)
    return evaled_func(directive, msg, data)


def make_response(directive, report):
    msg = Parse(report.xml)

    if not directive or directive.action == 'M':
        accepted, xslt_params = run_mock_rules(report.type, msg)

    elif directive.action == 'E':
        accepted, xslt_params = run_evaled_rules(directive, msg)

    elif directive.action == 'D':
        raise DiscardReport()

    elif directive.action == 'A':
        accepted = True
        xslt_params = {}

    elif directive.action == 'R':
        accepted = False
        xslt_params = {
                'reasonCode': directive.reason_code,
                'location': directive.location,
                'description': directive.description,
                }

    else:
        raise ValueError('Unknown directive action: %s' % directive.action)

    xslt_params['currentTime'] = datetime.now().isoformat()[:-7] + 'Z'
    xslt_params = {str(k): etree.XSLT.strparam(v)
                   for k, v in xslt_params.items()}

    xslt = accept_xsl if accepted else reject_xsl
    xslt = etree.XSLT(Parse(xslt))
    response = etree.tostring(xslt(msg, **xslt_params))

    return accepted, response, report.queue.in_queue
