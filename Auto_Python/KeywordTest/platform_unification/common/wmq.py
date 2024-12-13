import os
import time
import pymqi
from core.msxml import NodeDoesNotExist
from nose.util import tolist
try:
    import CMQC
except ImportError:
    import pymqi.CMQC as CMQC

from core.mq import MQBase, MessageBuilder, MQMessageDescriptor, MQGetMessageOptions
from core.logs import Logger, logged
from core.utils import assertIsNotNone, AutoAssertionError, write_file, path_join, make_path, get_field_using_re
from platform_unification.trade_messages.trade_messages import XMLMessageFactory, get_value_from_cdata_xml
from platform_unification.common.env_config import env_config


class WMQ(MQBase):
    def __call__(self, browse=None):
        self.browse = browse
        return self

    def __enter__(self):
        self.queue_connection = self._connect()
        self._get_queue(browse=self.browse)
        return self.queue_connection

    def __exit__(self, type, value, traceback):
        self._close_queue()
        time.sleep(0.5)
        self._disconnect_queuemanager()


class WMQInterface(object):
    """
    Interface class for communicating with IBM Websphere MQ
    """
    def __init__(self, queue_cfg=None, queue_id=None, queue_name=None, wait_for_message=200):
        """
        Initialisation method
        """
        self.log = Logger().get_logger()
        self.wait_for_message = wait_for_message
        if queue_name == 'entitlement':
            self._get_queue_configuration_for_entitlement()
        else:
            self._get_queue_configuration()
        self.request_q = WMQ(queue_manager=self.queue_manager,
                             channel=self.channel,
                             host=self.host,
                             port=self.port,
                             queue_name=self.request_q_name)
        self.response_q = WMQ(queue_manager=self.queue_manager,
                              channel=self.channel,
                              host=self.host,
                              port=self.port,
                              queue_name=self.response_q_name)

    @logged()
    def _get_queue_configuration(self):
        """
        Get the MQ configuration from file
        """
        self.queue_manager = 'QMA'
        self.channel = 'A1.QA'
        self.host = '10.35.224.72'
        self.port = 1414
        env_name = env_config.get_kubernetes_namespace()
        self.request_q_name = 'A1.{}.IN.1'.format(env_name)
        self.response_q_name = 'A1.{}.OUT.1'.format(env_name)

    @logged()
    def _get_queue_configuration_for_entitlement(self):
        """
        Get the MQ configuration from file
        Queue configuration specific to MCPC-209 to be used by MSERV_PARTYA_012 user only
        """
        self.queue_manager = 'QMA'
        self.channel = 'A1.QA'
        self.host = '10.35.224.72'
        self.port = 1414
        env_name = env_config.get_kubernetes_namespace()
        self.request_q_name = 'A1.{}.IN.2'.format(env_name)
        self.response_q_name = 'A1.{}.OUT.2'.format(env_name)

    @logged()
    def submit_message_to_queue(self, message):
        """
        Constructs a message and sends it to the queue.
        """
        message = MessageBuilder(message).get_message()
        md = pymqi.md()
        md.Format = pymqi.CMQC.MQFMT_STRING
        with self.request_q:
            self.request_q._put_message_on_queue(message, opts=[md])

    @logged()
    def check_message_details(self, message, **kwargs):
        """
        checks the supplied message against supplied checks.
        checks are supplied as arguments. E.g. Status=Unconfirmed, SendTo=MSERV_PARTYA
        """
        if not message:
            return

        msg_xml = XMLMessageFactory().using(message)

        if 'Message Type' in kwargs:
            if msg_xml.msg_type != kwargs['Message Type']:
                return
            del kwargs['Message Type']

        for key, value in kwargs.iteritems():
            try:
                if key.startswith('CDATA'):
                    actual = get_value_from_cdata_xml(key, message)
                else:
                    xpath_ = msg_xml.field_repo.get_field_xpath(field_name=key)
                    actual = msg_xml.get_value(xpath=xpath_)
                if str(value) != actual:
                    # we found something which didnt match so no point continuing
                    return
            except AttributeError as exc:
                # Ignore AttributeErrors and proceed to next message
                return
            except NodeDoesNotExist as exc:
                # Ignore and proceed
                return
        return message

    @logged()
    def write_message_to_file(self, message):
        """
        Prepares filename for message then writes message to disk
        """
        msg_xml = XMLMessageFactory().using(message)
        filename = msg_xml.get_filename_by_message_type()
        self.log.debug('Generated filename: {}'.format(filename))
        dir_path = path_join(env_config.message_store_base_path, self.response_q.queue_name)
        make_path(dir_path)
        # Windows API limits path to 260 characters
        file_extension = os.path.splitext(filename)[1]
        filename_len = 258 - len(dir_path) - len(file_extension)
        filename = filename[:filename_len] + file_extension
        write_file(path_join(dir_path, filename), msg_xml.print_xml())

    # Can be removed when reading from FileStore
    @logged()
    def browse_for_required_message(self, **kwargs):
        """
        Open response queue in browse mode to find the MsgId of any message matching the criteria
        """
        found_msgid = None
        retry_loop = 100
        with self.response_q(browse=True):
            md = MQMessageDescriptor()
            md.Format = pymqi.CMQC.MQFMT_STRING
            gmo = MQGetMessageOptions(WaitInterval=self.wait_for_message,
                                      Options=[CMQC.MQGMO_BROWSE_NEXT])

            keep_running = True
            while keep_running:
                try:
                    message = self.response_q._get_message_off_queue(opts=[md, gmo])
                    msg_parts = message.split('\xff')
                    # Actual xml message should be contained in last item in list
                    if self.check_message_details(msg_parts[-1], **kwargs):
                        found_msgid = md.MsgId
                        break

                    # Reset the MsgId, CorrelId & GroupId so that we can reuse
                    # the same 'md' object again.
                    md.MsgId = CMQC.MQMI_NONE
                    md.CorrelId = CMQC.MQCI_NONE
                    md.GroupId = CMQC.MQGI_NONE

                except pymqi.MQMIError, e:
                    if e.comp == CMQC.MQCC_FAILED and e.reason == CMQC.MQRC_NO_MSG_AVAILABLE:
                        # No messages, that's OK, we can ignore it.
                        retry_loop -= 1
                        if not retry_loop:
                            break
                        else:
                            self.log.debug('Failed to find required message retrying...{}'.format(retry_loop))
                            time.sleep(0.5)
                    else:
                        # Some other error condition.
                        raise
        if found_msgid:
            return found_msgid
        else:
            criteria = dict(**kwargs)
            raise AutoAssertionError(criteria, msg='Failed to find expected message using criteria supplied')

    # Can be removed when reading from FileStore
    @logged()
    def get_message_from_queue(self, msgId=None):
        """
        Get a specific message from the queue using the supplied MsgId
        """
        assertIsNotNone(msgId, msg='msgId cannot be None when requesting a specific message')

        with self.response_q(browse=False):
            md = MQMessageDescriptor()
            md.MsgId = msgId
            gmo = MQGetMessageOptions(WaitInterval=self.wait_for_message,
                                      Options=[CMQC.MQMO_MATCH_MSG_ID, CMQC.MQGMO_WAIT, CMQC.MQGMO_FAIL_IF_QUIESCING])

            keep_running = True
            while keep_running:
                try:
                    message = self.response_q._get_message_off_queue(opts=[md, gmo])
                    if message:
                        msg_parts = message.split('\xff')
                        # Actual xml message should be contained in last item in list
                        return msg_parts[-1]

                    # Reset the CorrelId & GroupId so that we can reuse the same 'md' object again.
                    md.CorrelId = CMQC.MQCI_NONE
                    md.GroupId = CMQC.MQGI_NONE

                except pymqi.MQMIError, e:
                    if e.comp == CMQC.MQCC_FAILED and e.reason == CMQC.MQRC_NO_MSG_AVAILABLE:
                        # No messages, that's OK, we can ignore it.
                        break
                    else:
                        # Some other error condition.
                        raise

    # Can be removed when reading from FileStore
    @logged()
    def get_all_messages_using_message_id(self, message_ids):
        """
        Open response queue in browse mode to find all the MsgId of any message with a message_id equal to one of
        the supplied message_ids.
        """
        found_msgids = []
        with self.response_q(browse=True):
            md = MQMessageDescriptor()
            md.Format = pymqi.CMQC.MQFMT_STRING
            gmo = MQGetMessageOptions(WaitInterval=self.wait_for_message,
                                      Options=[CMQC.MQGMO_BROWSE_NEXT])

            keep_running = True
            while keep_running:
                try:
                    message = self.response_q._get_message_off_queue(opts=[md, gmo])
                    msg_parts = message.split('\xff')
                    # Actual xml message should be contained in last item in list
                    message_id_ = XMLMessageFactory().using(msg_parts[-1]).get_field_value('inReplyTo')
                    if message_id_ in message_ids:
                        found_msgids.append(md.MsgId)

                    # Reset the MsgId, CorrelId & GroupId so that we can reuse
                    # the same 'md' object again.
                    md.MsgId = CMQC.MQMI_NONE
                    md.CorrelId = CMQC.MQCI_NONE
                    md.GroupId = CMQC.MQGI_NONE

                except pymqi.MQMIError, e:
                    if e.comp == CMQC.MQCC_FAILED and e.reason == CMQC.MQRC_NO_MSG_AVAILABLE:
                        # No messages, that's OK, we can ignore it.
                        break
                    else:
                        # Some other error condition.
                        raise
        return found_msgids

    # Can be removed when reading from FileStore
    @logged()
    def get_multiple_messages_from_queue(self, msgId=None):
        """
        Get a specific message from the queue using the supplied MsgId
        """
        assertIsNotNone(msgId, msg='msgId cannot be None when requesting a specific message')
        msgId = tolist(msgId)
        if not msgId:
            # Empty list
            return
        with self.response_q(browse=False):
            for msgId_ in msgId:
                md = MQMessageDescriptor()
                md.MsgId = msgId_
                gmo = MQGetMessageOptions(WaitInterval=self.wait_for_message,
                                          Options=[CMQC.MQMO_MATCH_MSG_ID, CMQC.MQGMO_WAIT, CMQC.MQGMO_FAIL_IF_QUIESCING])

                keep_running = True
                while keep_running:
                    try:
                        self.log.debug('Clearing message with msgId: {}'.format(msgId))
                        message = self.response_q._get_message_off_queue(opts=[md, gmo])
                        if message:
                            msg_parts = message.split('\xff')
                            # Actual xml message should be contained in last item in list
                            return msg_parts[-1]

                        # Reset the CorrelId & GroupId so that we can reuse the same 'md' object again.
                        md.CorrelId = CMQC.MQCI_NONE
                        md.GroupId = CMQC.MQGI_NONE

                    except pymqi.MQMIError, e:
                        if e.comp == CMQC.MQCC_FAILED and e.reason == CMQC.MQRC_NO_MSG_AVAILABLE:
                            # No messages, that's OK, we can ignore it.
                            break
                        else:
                            # Some other error condition.
                            raise

    # Can be removed when reading from FileStore
    @logged()
    def browse_all_messages(self, output=True):
        """
        Open response queue in browse mode to find the MsgId of any message matching the criteria
        """
        found_msgids = []
        retry_loop = 50
        with self.response_q(browse=True):
            md = MQMessageDescriptor()
            md.Format = pymqi.CMQC.MQFMT_STRING
            gmo = MQGetMessageOptions(WaitInterval=self.wait_for_message,
                                      Options=[CMQC.MQGMO_BROWSE_NEXT])

            keep_running = True
            while keep_running:
                try:
                    message = self.response_q._get_message_off_queue(opts=[md, gmo])
                    found_msgids.append(md.MsgId)
                    if output:
                        msg_parts = message.split('\xff')
                        self.log.debug('While looking for any message on queue the following was found:')
                        self.log.debug(msg_parts[-1])

                    # Reset the MsgId, CorrelId & GroupId so that we can reuse
                    # the same 'md' object again.
                    md.MsgId = CMQC.MQMI_NONE
                    md.CorrelId = CMQC.MQCI_NONE
                    md.GroupId = CMQC.MQGI_NONE

                except pymqi.MQMIError, e:
                    if e.comp == CMQC.MQCC_FAILED and e.reason == CMQC.MQRC_NO_MSG_AVAILABLE:
                        # No messages, that's OK, we can ignore it.
                        retry_loop -= 1
                        if not retry_loop:
                            break
                        else:
                            self.log.debug('Failed to find required message retrying...{}'.format(retry_loop))
                            time.sleep(2)
                    else:
                        # Some other error condition.
                        raise
        return found_msgids

    @logged()
    def store_all_messages(self, wait=0.1, retry=2, initial_delay=2):
        wait = wait if wait else 0.1
        retry = retry if retry else 2
        initial_delay = initial_delay if initial_delay else 2

        retry_loop = retry
        with self.response_q(browse=False):
            time.sleep(initial_delay)
            md = MQMessageDescriptor()
            gmo = MQGetMessageOptions(WaitInterval=self.wait_for_message,
                                      Options=[CMQC.MQGMO_WAIT, CMQC.MQGMO_FAIL_IF_QUIESCING])

            keep_running = True
            while keep_running:
                try:
                    message = self.response_q._get_message_off_queue(opts=[md, gmo])
                    if message:
                        retry_loop = retry # reset retry loop
                        msg_parts = message.split('\xff')
                        # Actual xml message should be contained in last item in list
                        self.write_message_to_file(msg_parts[-1])

                    # Reset the CorrelId & GroupId so that we can reuse the same 'md' object again.
                    md.CorrelId = CMQC.MQCI_NONE
                    md.GroupId = CMQC.MQGI_NONE
                    md.MsgId = CMQC.MQMI_NONE

                except pymqi.MQMIError, e:
                    if e.comp == CMQC.MQCC_FAILED and e.reason == CMQC.MQRC_NO_MSG_AVAILABLE:
                        # No messages, that's OK, we can ignore it.
                        retry_loop -= 1
                        if not retry_loop:
                            break
                        else:
                            self.log.debug('Failed to any message retrying...{}'.format(retry_loop))
                            time.sleep(wait)
                    else:
                        # Some other error condition.
                        raise

    @logged()
    def read_message_file(self):
        pass

