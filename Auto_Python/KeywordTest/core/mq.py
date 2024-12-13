__author__ = 'Stephen.Swannell'

import pymqi
import operator
import os

try:
    import CMQC
except ImportError:
    import pymqi.CMQC as CMQC

from core.logs import Logger, logged
from core.utils import read_file_contents, assertIsNotNone, AutoAssertionError


class MQBaseError(AutoAssertionError):
    def __init__(self, msg):
        super(MQBaseError, self).__init__('', None, msg)


class MQBase(object):
    """
    Base class for MQ operations
    """
    def __init__(self,
                 queue_manager=None,
                 channel=None,
                 host=None,
                 port=None,
                 queue_name=None):
        """
        Initialisation method
        """
        self.log = Logger().get_logger()
        self.class_name = self.__class__.__name__
        self.queue_manager = queue_manager
        self.channel = channel
        self.host = host
        self.port = port
        self.queue_name = queue_name
        self.connected = False
        self.browse = None
        self._verify_init_arguments()
        self.log.info('Using queue name={}'.format(self.queue_name))
        self.connection_info = "{host}({port})".format(host=self.host, port=self.port)
        self.log.info('Using MQ connection={}'.format(self.connection_info))

    def _verify_init_arguments(self):
        """
        Verifies no init argument has a value of None
        """
        assertIsNotNone(self.queue_manager, msg='MQ Queue Manager cannot be None')
        assertIsNotNone(self.channel, msg='MQ Channel cannot be None')
        assertIsNotNone(self.host, msg='MQ Host cannot be None')
        assertIsNotNone(self.port, msg='MQ port cannot be None')
        assertIsNotNone(self.queue_name, msg='MQ Queue Name cannot be None')

    def __repr__(self):
        """
        Return a representation of the class instance
        """
        # TODO: Fix queue_name issue
        queue_name = ''
        return '<{name} using {queue_name} at {address}>'.format(name=self.__class__.__name__,
                                                                 queue_name=queue_name,
                                                                 address=hex(id(self)))

    @logged()
    def _connect(self):
        """
        Connect to a MQ Queue Manager
        """
        try:
            self.log.info('Connecting to queue manager={}'.format(self.queue_manager))
            self.queue_connection = pymqi.connect(self.queue_manager, self.channel, self.connection_info)
            self.connected = True
        except pymqi.MQMIError as e:
            self.log.error(e)
            raise MQBaseError("Failed to connect to Queue Manager {}.".format(self.queue_manager))
        return self.queue_connection

    @logged()
    def _get_queue(self, browse=None):
        """
        Gets the required queue and sets the instance attribute queue
        """
        self.log.info('Getting queue {q_name}'.format(q_name=self.queue_name))
        if browse:
            self.queue = pymqi.Queue(self.queue_connection, self.queue_name, pymqi.CMQC.MQOO_BROWSE)
        else:
            self.queue = pymqi.Queue(self.queue_connection, self.queue_name)

    @logged()
    def _put_message_on_queue(self, message, opts=None):
        """
        Puts the supplied message onto the queue
        """
        self.log.info('Submitting message to queue {q_name}'.format(q_name=self.queue_name))
        opts = [] if opts is None else opts
        self.queue.put(message, *opts)

    @logged()
    def _get_message_off_queue(self, maxLength=None, opts=None):
        """
        Gets a message from the queue
        """
        self.log.info('Getting any message from queue {q_name}'.format(q_name=self.queue_name))
        opts = [] if opts is None else opts
        m = self.queue.get(maxLength, *opts)
        return m

    @logged()
    def _get_message_count(self):
        """
        Inquires the queue for number of messages waiting
        """
        self.log.info('Getting message count from queue {q_name}'.format(q_name=self.queue_name))
        try:
            return self.queue.inquire(CMQC.MQIA_CURRENT_Q_DEPTH)
        except pymqi.MQMIError, e:
            raise MQBaseError(e.message)

    @logged()
    def _close_queue(self):
        """
        Closes the queue
        """
        self.log.info('Closing the queue {q_name}'.format(q_name=self.queue_name))
        if self.queue:
            self.queue.close()

    @logged()
    def _disconnect_queuemanager(self):
        """
        Disconnects from the MQ Queue Manager
        """
        self.log.info('Disconnecting from Queue Manager {q_manager}'.format(q_manager=self.queue_manager))
        self.queue_connection.disconnect()
        self.connected = False


class MQMessageDescriptor(pymqi.MD):
    """
    The MQMD structure contains the control information that accompanies the application data when a message travels
    between the sending and receiving applications.
    """
    def __init__(self):
        """
        Initialisation method
        """
        self.log = Logger().get_logger()
        pymqi.MD.__init__(self)


class MQGetMessageOptions(pymqi.GMO):
    """
    The MQGMO structure is used for specifying options when calling the MQ Get function.
    """
    def __init__(self, WaitInterval=5000, Options=None):
        """
        Initialisation method
        """
        self.log = Logger().get_logger()
        self._initialise(WaitInterval, Options)

    @logged()
    def _initialise(self, WaitInterval, Options):
        """
        Additional initialisation method enabling arguments to be logged
        """
        pymqi.GMO.__init__(self)
        self.Options = self._combine_options(Options)
        self.WaitInterval = WaitInterval

    @logged()
    def _combine_options(self, Options):
        """
        Combine the selection of Options provided
        """
        return reduce(operator.or_, Options)

    def __repr__(self):
        """
        Return a representation of the instance
        """
        return '<{name} at {address}>'.format(name=self.__class__.__name__,
                                              address=hex(id(self)))


class MessageBuilder(object):
    """
    Helper to build a message prior to submission.
    """
    def __init__(self, message):
        """
        Initialisation method
        """
        self.log = Logger().get_logger()
        self.message = message
        if os.path.isfile(self.message):
            self.message = read_file_contents(filename=self.message)

    @logged()
    def get_message(self):
        """
        Returns the message attribute
        """
        return self.message

