__author__ = 'Stephen.Swannell'

import CMQC
import pymqi

from ConfigParser import ConfigParser
from core.mq import MQBase, MessageBuilder, MQMessageDescriptor, MQGetMessageOptions
from core.logs import Logger, logged
from core.utils import assertFileExists
from fx_xml_message import FXXMLMessage


class FXQueue(MQBase):
    """
    FX specific implementation of a MQ setup
    """
    def __init__(self, parameters, queue_cfg_file=None, cfg_section=None):
        """
        Initialisation method
        """
        self.log = Logger().get_logger()
        self.parameters = parameters
        self.wait_for_message = 25000
        self._get_queue_configuration(queue_cfg_file, cfg_section)
        super(FXQueue, self).__init__(queue_manager=self.queue_manager,
                                      channel=self.channel,
                                      host=self.host,
                                      port=self.port,
                                      queue_name=self.queue_name)

    @logged()
    def _get_queue_configuration(self, queue_cfg_file=None, cfg_section=None):
        """
        Get the MQ configuration from file
        """
        self.log.info('Getting Queue Cfg from {section} in {file}'.format(section=cfg_section, file=queue_cfg_file))
        assertFileExists(queue_cfg_file)
        Config = ConfigParser()
        Config.read(queue_cfg_file)
        self.queue_manager = Config.get(cfg_section, 'queue_manager')
        self.channel = Config.get(cfg_section, 'channel')
        self.host = Config.get(cfg_section, 'host')
        self.port = Config.get(cfg_section, 'port')
        self.queue_name = Config.get(cfg_section, 'queue_name')

    @logged()
    def submit_message_to_queue(self, message):
        """
        Constructs a message and sends it to the queue.
        """
        message = MessageBuilder(message).get_message()
        self.queue_connection = self._connect()
        self._get_queue()
        message_file = FXXMLMessage(message).write_message_to_file(self.parameters.get_parameter('MQRequestMessages'))
        self._put_message_on_queue(message)
        self._close_queue()
        self._disconnect_queuemanager()
        return message_file

    @logged()
    def submit_fix_file_to_queue(self,fix_msg):
        """
        Constructsamessageandsendsittothequeue.
        """
        fix_msg_create=MessageBuilder(fix_msg).get_message()
        self.queue_connection=self._connect()
        self._get_queue()
        self._put_message_on_queue(fix_msg_create)
        self._close_queue()
        self._disconnect_queuemanager()

    @logged()

    def get_message_count(self):
        """
        Returns the number of messages currently on a queue
        """
        self.queue_connection = self._connect()
        self._get_queue()
        count = self._get_message_count()
        self._close_queue()
        self._disconnect_queuemanager()
        return count

    @logged()
    def get_all_messages_from_queue(self):
        """
        Gets all messages off the queue and saves them to disk.
        Then parse the files looking for the correct responses.
        """
        self.queue_connection = self._connect()
        self._get_queue()

        md = MQMessageDescriptor()

        gmo = MQGetMessageOptions(WaitInterval=self.wait_for_message,
                                  Options=[CMQC.MQGMO_WAIT, CMQC.MQGMO_FAIL_IF_QUIESCING])

        keep_running = True
        # TODO: Rather than a infinite loop which we break when no message are found,
        # instead loop for a certain number of iterations / seconds.
        while keep_running:
            try:
                message = self._get_message_off_queue(opts=[md, gmo])
                if message:
                    dir_ = self.parameters.get_parameter('MQResponseMessages')
                    message_file = FXXMLMessage(message).write_message_to_file(dir_)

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

        self._close_queue()
        self._disconnect_queuemanager()