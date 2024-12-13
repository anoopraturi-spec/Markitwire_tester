import zmq
import json
import os
import re
import time
from socket import gethostname
from cache import Cache
from wmq import WMQInterface
from core.logs import Logger
from platform_unification.trade_messages.trade_messages import XMLMessageFactory, get_message_description_regexp
from platform_unification.common.env_config import env_config


NO_MSG_FOUND = 'NOMESSAGEFOUND'


class MessageGateway():
    def __init__(self):
        self.log = Logger().get_logger()
        self.port = os.getenv('QA_WMQ_MESSAGEGATEWAY_PORT', 5050)
        self.no_msg_found = 'NOMESSAGEFOUND'

        self.wmq_qmanager, self.wmq_channel, self.wmq_host, self.wmq_port = env_config.get_wmq_details_for_cluster()
        self.msg_cache = Cache()

        self.context = zmq.Context()
        self.socket = self.context.socket(zmq.REP)
        self.socket.bind('tcp://*:{}'.format(self.port))

    def show_startup_message(self):
        """
        Outputs a startup message with running info
        """
        self.log.info('|================================================|')
        self.log.info('|   WMQ Message Gateway                          |')
        self.log.info('|------------------------------------------------|')
        self.log.info('| Running on: {}          |'.format(gethostname()))
        self.log.info('| Listening on port: {}                        |'.format(self.port))
        self.log.info('|================================================|')

    def process_requests(self):
        """
        All requests come in here and are process accordingly
        """
        self.show_startup_message()
        self.log.info('Processing Requests Loop')
        while True:
            time.sleep(1)
            msg = self.socket.recv()
            operation, queue_name, data = msg.split('::')
            if operation.upper() == 'WRITE':
                self.log.info('Submitting msg to MQ...{}'.format(data))
                self.write_message_to_mq(queue_name, data)
                self.socket.send('WRITEACK')
            elif operation.upper() == 'READ':
                self.log.info('Reading msg from MQ...{}'.format(data))
                msg = self.read_message_from_mq(queue_name, data)
                self.socket.send(msg)
            elif operation.upper() == 'SHOWCACHE':
                self.log.info('Received show cache msg')
                self.show_cache()
                self.socket.send('SHOWACK')
            elif operation.upper() == 'HEARTBEAT':
                self.log.info('Received heartbeat msg')
                self.socket.send('ALIVE')

    def write_message_to_mq(self, queue_name, message):
        """
        Writes the required message to the required queue
        """
        WMQInterface(queue_manager=self.wmq_qmanager,
                     channel=self.wmq_channel,
                     host=self.wmq_host,
                     port=self.wmq_port).submit_message_to_queue(queue_name, message)

    def find_cache_entry_by_regexp(self, pattern):
        """
        Using defined pattern look in cache for any entries that match
        """
        found = None
        check = re.compile(pattern)
        for item, value in self.msg_cache.entries.iteritems():
            if check.match(item):
                found = item
                break
        return found

    def read_message_from_mq(self, queue_name, data):
        """
        Look in cache for message, if not found read all message from defined queue then check again
        """
        def get_cached_message(pattern):
            key = self.find_cache_entry_by_regexp(pattern)
            self.log.info('Cache lookup for key: {}'.format(key))
            msg = self.msg_cache.read_entry(key)
            if msg:
                self.log.info('+'*100)
                self.log.info(' Successfully found required message')
                self.log.info('+'*100)
                return msg
            self.log.info('*** Failed to find key in cache ***')
            return NO_MSG_FOUND

        data = json.loads(data)
        pattern = get_message_description_regexp(**data)
        self.log.info('Key pattern is: {}'.format(pattern))
        msg = get_cached_message(pattern)
        if msg != NO_MSG_FOUND:
            return msg

        # Message not found in cache so connect to MQ to get all messages
        # Rather than looping within MQ connection we should loop here
        retry_count = 5
        if retry_count:
            messages = WMQInterface(queue_manager=self.wmq_qmanager,
                                    channel=self.wmq_channel,
                                    host=self.wmq_host,
                                    port=self.wmq_port).read_messages_from_queue(queue_name)
            for message in messages:
                # work out cache key and store
                key = self.determine_message_cache_key(message)
                self.log.info('Caching message with key: {}'.format(key))
                self.msg_cache.add_entry(key, message, 1200)

            # Debug perhaps
            self.show_cache()

            self.log.info('Rechecking for Key pattern is: {}'.format(pattern))
            msg = get_cached_message(pattern)
            if msg:
                retry_count = 0
            else:
                retry_count -= 1

        return msg

    def determine_message_cache_key(self, message):
        """
        returns the calculated cache key for message
        """
        msg_xml = XMLMessageFactory().using(message)
        return msg_xml.get_description_by_message_type()

    def show_cache(self):
        """
        Outputs the contents of the cache to stdout
        """
        self.log.info('='*100)
        self.log.info('CACHE CONTENTS')
        self.log.info('-'*100)
        for key, value in self.msg_cache.entries.iteritems():
            self.log.info('Cache Key: {}'.format(key))
            self.log.info('*'*100)
        self.log.info('='*100)

if __name__ == '__main__':
    MessageGateway().process_requests()