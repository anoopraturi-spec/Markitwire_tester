import time
import pymqi
import logging
try:
    import CMQC
except ImportError:
    import pymqi.CMQC as CMQC

from core.mq import MQBase, MessageBuilder, MQMessageDescriptor, MQGetMessageOptions


LOG_CATEGORY = __name__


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
    def __init__(self, queue_manager='QMA', channel='A1.QA', host='10.35.224.72', port=1414, wait_for_message=200):
        """
        Initialisation method
        """
        self.log = logging.getLogger(LOG_CATEGORY)
        self.queue_manager = queue_manager
        self.channel = channel
        self.host = host
        self.port = port
        self.wait_for_message = wait_for_message

    def submit_message_to_queue(self, queue_name, message):
        """
        Constructs a message and sends it to the queue.
        """
        message = MessageBuilder(message).get_message()
        md = pymqi.md()
        md.Format = pymqi.CMQC.MQFMT_STRING
        request_q = WMQ(queue_manager=self.queue_manager,
                             channel=self.channel,
                             host=self.host,
                             port=self.port,
                             queue_name=queue_name)
        with request_q:
            request_q._put_message_on_queue(message, opts=[md])

    def read_messages_from_queue(self, queue_name, wait=0.1, retry=2, initial_delay=0.5):
        """
        Reads all messages found on queue and returns list of message contents
        :param queue_name: Queue name to read messages from
        :param wait: Delay after no message found
        :param retry: Number of retries when no message is found
        :param initial_delay: Initial delay before processing queue messages
        :return: list of messages read from queue
        """
        messages = []
        retry_loop = retry
        response_q = WMQ(queue_manager=self.queue_manager,
                         channel=self.channel,
                         host=self.host,
                         port=self.port,
                         queue_name=queue_name)
        with response_q(browse=False):
            time.sleep(initial_delay)
            md = MQMessageDescriptor()
            gmo = MQGetMessageOptions(WaitInterval=self.wait_for_message,
                                      Options=[CMQC.MQGMO_WAIT, CMQC.MQGMO_FAIL_IF_QUIESCING])

            keep_running = True
            while keep_running:
                try:
                    message = response_q._get_message_off_queue(opts=[md, gmo])
                    if message:
                        retry_loop = retry # reset retry loop
                        messages.append(message.split('\xff')[-1])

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
        return messages


