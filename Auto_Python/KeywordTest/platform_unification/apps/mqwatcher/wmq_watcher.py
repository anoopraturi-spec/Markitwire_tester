import os
import json
import jmespath
import multiprocessing
from time import sleep
import pymqi
try:
    import CMQC
except ImportError:
    import pymqi.CMQC as CMQC

from core.mq import MQMessageDescriptor, MQGetMessageOptions
from core.logs import Logger
from platform_unification.apps.redis_client.redis_client import RedisClient
from platform_unification.common.env_config import env_config
from platform_unification.trade_messages.message_key.message_key import MessageKey


class WMQListener(object):
    def __init__(self, queue_manager='QMA', channel='A1.QA', host='10.35.224.72', port=1414, queue_name=None, wait_for_message=200):
        """
        Initialisation method
        """
        self.log = Logger().get_logger()
        self.reinitialise()
        self.queue_manager = queue_manager
        self.channel = channel
        self.host = host
        self.port = port
        self.wait_for_message = wait_for_message
        self.queue_name = queue_name
        assert self.queue_name is not None
        self.connection_delay = 10
        self.message_cache = RedisClient(host='qa-redis', port=6379)

    def __del__(self):
        self.close_queue()
        self.disconnect_queuemanager()

    def reinitialise(self):
        """
        reinitialise variables if an error occurs
        """
        self.connected = False
        self.queue_connection = None
        self.queue = None

    def connect_to_queue_manager(self):
        """
        Connect to the queue manager
        """
        if not self.connected:
            # Only attempt to connect if not already connected
            self.log.info('Connecting to Queue Manager {qm} on channel {ch} at {ho}({po})'.format(
                          qm=self.queue_manager, ch=self.channel, ho=self.host, po=self.port))
            self.queue_connection = pymqi.connect(self.queue_manager, self.channel,
                                                  '{ho}({po})'.format(ho=self.host, po=self.port))
            self.connected = True
            self.log.info('Successfully connected to Queue Manager')

    def disconnect_queuemanager(self):
        """
        Disconnects from the MQ Queue Manager
        """
        self.log.info('Disconnecting from Queue Manager {qm}'.format(qm=self.queue_manager))
        self.queue_connection.disconnect()
        self.connected = False

    def connect_to_queue(self):
        """
        Connect to the required queue
        """
        if not self.queue:
            self.log.info('Connecting to queue {q}'.format(q=self.queue_name))
            self.queue = pymqi.Queue(self.queue_connection, self.queue_name)

    def close_queue(self):
        """
        Close the queue
        """
        if self.queue:
            self.log.info('Closing the queue {q}'.format(q=self.queue_name))
            self.queue.close()

    def get_message_from_queue(self):
        """
        Return single message from queue
        """
        md = MQMessageDescriptor()
        gmo = MQGetMessageOptions(WaitInterval=self.wait_for_message,
                                  Options=[CMQC.MQGMO_WAIT, CMQC.MQGMO_FAIL_IF_QUIESCING])
        message = None
        try:
            opts = [md, gmo]
            message = self.queue.get(None, *opts)
            if message:
                message = message.split('\xff')[-1]
        except pymqi.MQMIError, e:
            if e.comp == CMQC.MQCC_FAILED and e.reason == CMQC.MQRC_NO_MSG_AVAILABLE:
                # No messages, that's OK, we can ignore it.
                pass
        except Exception as e:
            self.log.debug(e)
        finally:
            return message

    def get_message_cache_key(self, message):
        """
        Determine the message cache key from the message
        """
        return MessageKey().get_message_description(message=message, queue=self.queue_name)

    def add_message_to_cache(self):
        """
        Adds a message to the global cache
        """
        m = self.get_message_from_queue()
        if m:
            cache_key = '{k}'.format(k=self.get_message_cache_key(m))
            self.log.info('Adding message using key: {k}'.format(k=cache_key))
            self.message_cache.set_entry(cache_key, m)

    def read(self):
        """
        maintain a constant connection and read any message found on queue
        """
        while True:
            try:
                # Ensure always connected
                self.connect_to_queue_manager()
                # connect to queue
                self.connect_to_queue()
                # store any message in cache
                self.add_message_to_cache()
            except Exception as exc:
                # catch all exceptions, log and ignore
                self.log.error(exc)
                sleep(self.connection_delay)
                self.reinitialise()


def queue_reader(**kwargs):
    """thread worker function"""
    WMQListener(queue_manager=str(kwargs.get('queue_manager')),
                channel=str(kwargs.get('channel')),
                host=str(kwargs.get('host')),
                port=kwargs.get('port'),
                queue_name=str(kwargs.get('queue_name'))).read()


class WMQWatcher(object):
    def __init__(self):
        """
        Initialisation
        """
        self.log = Logger().get_logger()
        self.jobs = []
        self.known_queues = []
        self.wmq_cfg = self.load_configuration()

    def __del__(self):
        """
        Terminate jobs
        It is important to join() the process after terminating it in order to give the background machinery time to
        update the status of the object to reflect the termination.
        """
        for job in self.jobs:
            job.terminate()
            job.join()

    def load_configuration(self):
        """
        Load the WMQ configuration from config.json based on cluster id (a1|a2|test)
        """
        # TODO: cluster id hardcoded for test purposes
        aws_cluster_id = 'test'
        cfg_file = os.path.join(env_config.pu_base_path, 'apps', 'mqwatcher', 'config.json')
        with open(cfg_file) as f:
            wmq_cfg = jmespath.search(aws_cluster_id, json.loads(f.read()), options=None)
            self.log.info('Loaded configuration: {c}'.format(c=wmq_cfg))
        return wmq_cfg

    def continuous_running(self):
        """
        Run for ever
        """
        while True:
            try:
                for q in self.wmq_cfg['queues']:
                    if q not in self.known_queues:
                        self.known_queues.append(q)
                        run_args = self.wmq_cfg
                        run_args['queue_name'] = q
                        self.log.info('Starting Queue Reading process for {q}'.format(q=q))
                        p = multiprocessing.Process(target=queue_reader, kwargs=run_args)
                        self.jobs.append(p)
                        p.start()
            except Exception as e:
                self.log.error(e)


if __name__ == '__main__':
    WMQWatcher().continuous_running()
