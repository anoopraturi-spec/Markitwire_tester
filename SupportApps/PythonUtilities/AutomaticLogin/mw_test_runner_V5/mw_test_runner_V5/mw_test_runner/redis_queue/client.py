import sys
import os
import time
import simplejson
import redis
from hotqueue import HotQueue
from com_mw.logs import Logger
from redis_client.redis_client import RedisPortForwarder



class RedisQueueClient(HotQueue):
    """
    Client for communication with the RedisQueue
    """
    def __init__(self, host='qa-redis', port='6379', db=0, serializer=simplejson, ui_queue=None,
                 queue_name=None):
        self.log = Logger().get_logger()
        self.host = host
        self.port = port
        self.db = db
        self.serializer = serializer
        self.std_queue_name = 'testexecutionrequests'
        self.ui_queue_name = 'uitestexecutionrequests'
        if queue_name:
            self.queue_name = queue_name
        else:
            self.queue_name = self.ui_queue_name if ui_queue else self.std_queue_name
        self.make_connection()

    def make_connection(self):
        """
        make connection to redis server
        """
        self.connect_time = time.time()
        self.control_port_forwarder()
        super(RedisQueueClient, self).__init__(name=self.queue_name,
                                               host=self.host,
                                               port=self.port,
                                               db=self.db,
                                               serializer=self.serializer)
        self.log.debug('Connected to {h}:{p}'.format(h=self.host, p=self.port))
        self.log.debug('Queue Name initialised to: {q}'.format(q=self.queue_name))

    def check_connection(self):
        """
        check if connection needs to be remade
        """
        while True:
            try:
                resp = self._HotQueue__redis.ping()
                return resp
            except redis.exceptions.ConnectionError:
                self.log.error(sys.exc_info())
                self.make_connection()
                self.check_connection()

    def running_locally(self):
        """
        Are the tests being run locally or through test-runner?
        """
        return os.getenv("QA_LOCAL_EXECUTION", "False")

    def control_port_forwarder(self):
        """
        If running a test locally (e.g. from desktop) need to setup port forwarding
        """
        if self.running_locally():
            self.log.debug('Local Execution Set: Running Port Forwarder')
            self.port_forward = RedisPortForwarder()
            self.port = self.port_forward.port
            self.host = 'localhost'

    def get_queue_depth(self):
        """
        get current number of messages on the queue
        """
        self.log.debug('Getting depth for queue: {q}'.format(q=self.queue_name))
        return self.__len__()

    def add_msg_to_queue(self, msg):
        """
        put a message on the queue
        """
        self.log.debug('For queue ({q}) adding msg: {m}'.format(q=self.queue_name, m=msg))
        self.check_connection()
        self.put(msg)

    def get_msg_from_queue(self):
        """
        get a message from the queue
        """
        self.check_connection()
        msg = self.get()
        self.log.debug('From queue ({q}) got msg: {m}'.format(q=self.queue_name, m=msg))
        return msg

    def consume_with_timeout(self):
        """
        block until a message is retrieved from queue or until 120 seconds has passed
        """
        self.log.debug('Waiting for a message on queue ({q})...'.format(q=self.queue_name))
        self.make_connection()
        for msg in self.consume(timeout=120):
            self.log.debug('From queue ({q}) got msg: {m}'.format(q=self.queue_name, m=msg))
            return msg
        else:
            return None

    def wait_for_msg(self):
        """
        continuously wait for a message
        """
        while True:
            msg = self.consume_with_timeout()
            if msg:
                return msg


def checks_get_redisqueue_depth():
    q = RedisQueueClient()
    import time
    while True:
        print 'RedisQueue depth: {}'.format(q.get_queue_depth())
        time.sleep(2)


def clear_the_queue():
    q = RedisQueueClient()
    q_count = q.get_queue_depth()
    while q_count > 0:
        print 'RedisQueue depth: {}'.format(q.get_queue_depth())
        print 'Clearing the a message from queue'
        q.get_msg_from_queue()
        q_count = q.get_queue_depth()


def check_no_message_clash():
    import json
    import time
    q = RedisQueueClient()
    while True:
        time.sleep(2)
        m = q.wait_for_msg()
        print m
        print type(m)
        print m['testsetstatus']['labels']['type']


def check_consume_timeout():
    import os
    os.environ['QA_LOCAL_EXECUTION'] = 'True'
    q = RedisQueueClient()
    msg = q.wait_for_msg()
    print msg
    q.add_msg_to_queue('Hello from python test')
    msg = q.wait_for_msg()
    print msg
    msg = q.wait_for_msg()
    print msg


def put_a_msg_on():
    import os
    os.environ['QA_LOCAL_EXECUTION'] = 'True'
    q = RedisQueueClient()
    q.add_msg_to_queue('Hello from python test')


if __name__ == '__main__':
    #check_consume_timeout()
    #put_a_msg_on()
    #checks_get_redisqueue_depth()
    #clear_the_queue()
    #check_no_message_clash()
    pass