import unittest
import CMQC

from core.logs import Logger
from core.utils import AutoAssertionError, read_file_contents
from core.mq import MQBase, MQBaseError, MessageBuilder, MQGetMessageOptions, MQMessageDescriptor


class MQTest(unittest.TestCase):
    mock_mq = {'QueueManager': 'MSERVFXT01',
               'Channel':      'TST.TRADESTP.C2',
               'Host':         'msmqtest01.mserv.local',
               'Port':         '1410',
               'QueueName':    'TST.UNIT.TEST.IN.QL.01'}

    invalid_mq = {'QueueManager': 'QueueManager',
                  'Channel':      'Channel',
                  'Host':         'Host',
                  'Port':         'Port',
                  'QueueName':    'QueueName'}

    none_mq = {'QueueManager': None,
               'Channel':      None,
               'Host':         None,
               'Port':         None,
               'QueueName':    None}

    def test_queue_manager_equals_none(self):
        """
        Verifies assertion exception when no queue manager is provided
        """
        with self.assertRaises(AutoAssertionError):
            MQBase(queue_manager=None,
                   channel=self.mock_mq['Channel'],
                   host=self.mock_mq['Host'],
                   port=self.mock_mq['Port'],
                   queue_name=self.mock_mq['QueueName'])

    def test_channel_equals_none(self):
        """
        Verifies assertion exception when no channel is provided
        """
        with self.assertRaises(AutoAssertionError):
            MQBase(queue_manager=self.mock_mq['QueueManager'],
                   channel=None,
                   host=self.mock_mq['Host'],
                   port=self.mock_mq['Port'],
                   queue_name=self.mock_mq['QueueName'])

    def test_host_equals_none(self):
        """
        Verifies assertion exception when no host is provided
        """
        with self.assertRaises(AutoAssertionError):
            MQBase(queue_manager=self.mock_mq['QueueManager'],
                   channel=self.mock_mq['Channel'],
                   host=None,
                   port=self.mock_mq['Port'],
                   queue_name=self.mock_mq['QueueName'])

    def test_port_equals_none(self):
        """
        Verifies assertion exception when no port is provided
        """
        with self.assertRaises(AutoAssertionError):
            MQBase(queue_manager=self.mock_mq['QueueManager'],
                   channel=self.mock_mq['Channel'],
                   host=self.mock_mq['Host'],
                   port=None,
                   queue_name=self.mock_mq['QueueName'])

    def test_queue_name_equals_none(self):
        """
        Verifies assertion exception when no queue name is provided
        """
        with self.assertRaises(AutoAssertionError):
            MQBase(queue_manager=self.mock_mq['QueueManager'],
                   channel=self.mock_mq['Channel'],
                   host=self.mock_mq['Host'],
                   port=self.mock_mq['Port'],
                   queue_name=None)

    def test_instance_creation(self):
        """
        Verifies MQBase instance created successfully
        """
        self.log = Logger().get_logger()
        test_mq = MQBase(queue_manager=self.mock_mq['QueueManager'],
                         channel=self.mock_mq['Channel'],
                         host=self.mock_mq['Host'],
                         port=self.mock_mq['Port'],
                         queue_name=self.mock_mq['QueueName'])
        self.log.debug(test_mq)
        self.assertIsInstance(test_mq, MQBase)

    def test_connect_success(self):
        """
        Verifies a successful connection
        """
        test_mq = MQBase(queue_manager=self.mock_mq['QueueManager'],
                         channel=self.mock_mq['Channel'],
                         host=self.mock_mq['Host'],
                         port=self.mock_mq['Port'],
                         queue_name=self.mock_mq['QueueName'])
        test_mq._connect()
        test_mq._disconnect_queuemanager()

    def test_connect_invalid_host(self):
        """
        Verifies an unsuccessful connection
        """
        test_mq = MQBase(queue_manager=self.mock_mq['QueueManager'],
                         channel=self.mock_mq['Channel'],
                         host=self.invalid_mq['Host'],
                         port=self.mock_mq['Port'],
                         queue_name=self.mock_mq['QueueName'])
        with self.assertRaises(MQBaseError):
            test_mq._connect()

    def test_get_queue_invalid_queue(self):
        """
        Verifies an unsuccessful queue retrieval
        """
        test_mq = MQBase(queue_manager=self.mock_mq['QueueManager'],
                         channel=self.mock_mq['Channel'],
                         host=self.mock_mq['Host'],
                         port=self.mock_mq['Port'],
                         queue_name=self.invalid_mq['QueueName'])
        test_mq._connect()
        test_mq._get_queue()
        with self.assertRaises(MQBaseError):
            test_mq._get_message_count()

    #@unittest.skip("skipping until unit test queue has been setup")
    def test_put_then_get_message(self):
        """
        Verify putting a message on a queue and getting it off again
        """
        test_mq = MQBase(queue_manager=self.mock_mq['QueueManager'],
                         channel=self.mock_mq['Channel'],
                         host=self.mock_mq['Host'],
                         port=self.mock_mq['Port'],
                         queue_name=self.mock_mq['QueueName'])
        test_mq._connect()
        test_mq._get_queue()
        put_message = 'Test Message'
        test_mq._put_message_on_queue(message=put_message)
        test_mq._close_queue()
        test_mq._disconnect_queuemanager()
        test_mq = MQBase(queue_manager=self.mock_mq['QueueManager'],
                         channel=self.mock_mq['Channel'],
                         host=self.mock_mq['Host'],
                         port=self.mock_mq['Port'],
                         queue_name=self.mock_mq['QueueName'])
        test_mq._connect()
        test_mq._get_queue()
        get_message = test_mq._get_message_off_queue()
        test_mq._close_queue()
        test_mq._disconnect_queuemanager()
        self.assertEqual(get_message, put_message)

    def test_message_builder_str(self):
        """
        Verified message returned from string input
        """
        mb = MessageBuilder('Test Message')
        self.assertEqual(mb.get_message(), 'Test Message')

    def test_message_builder_file(self):
        """
        Verified message returned from file input
        """
        message_file = r'N:\Perforce\testing\MarkitWire_QTP\EnvSetup\bin\Release\config.xml'
        mb = MessageBuilder(message_file)
        expected = read_file_contents(message_file)
        self.assertEqual(mb.get_message(), expected)

    def test_message_options(self):
        """
        Verify MQGetMessageOptions class
        """
        test_mo = MQGetMessageOptions(WaitInterval=6500, Options=[CMQC.MQGMO_WAIT, CMQC.MQGMO_FAIL_IF_QUIESCING])
        self.assertEqual(test_mo.WaitInterval, 6500)
        self.assertEqual(test_mo.Options, 8193)

    def test_message_options_empty_options(self):
        """
        Verify MQGetMessageOptions class
        """
        with self.assertRaises(TypeError):
            test_mo = MQGetMessageOptions(Options=[])

    def test_message_descriptor(self):
        """
        Verify MQMessageDescriptor class
        """
        test_md = MQMessageDescriptor()
        self.assertIsInstance(test_md, MQMessageDescriptor)


if __name__ == '__main__':
    unittest.main()
