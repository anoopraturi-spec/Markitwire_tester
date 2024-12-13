import unittest
import os

from ConfigParser import NoSectionError
from lxml import etree
from core.parameters import Parameters
from core.utils import AutoAssertionError, path_join, assertFileExists
from core.msxml import NodeDoesNotExist
from core.mq import MQBaseError
from fx.fx_mq import FXQueue
from test_fx_wsapi_user import ExtendedTestCase

class MQTest(ExtendedTestCase):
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

    parameters = Parameters()
    parameters.add_parameter('BasePath', r'N:\Perforce\Testing\MarkitWire_QTP')
    parameters.add_parameter('MQRequestMessages', r'\\lnp6fas001dv01-cifs2\robots\FX\UnitTests')
    parameters.add_parameter('MQResponseMessages', r'\\lnp6fas001dv01-cifs2\robots\FX\UnitTests')
    queue_cfg = r'N:\Perforce\testing\MarkitWire_QTP\SupportFiles\FX\MQSetup\QA1_MQSetup.ini'

    def test_fxqueue_good_configuration(self):
        """
        Verifies instance of FXQueue created successfully
        """
        fx_queue = FXQueue(parameters=self.parameters, queue_cfg_file=self.queue_cfg, cfg_section='UnitTestIn')
        self.assertIsInstance(fx_queue, FXQueue)

    def test_fxqueue_no_queue_cfg_file(self):
        """
        Verifies error when no queue configuration file is provided
        """
        with self.assertRaises(TypeError):
            fx_queue = FXQueue(parameters=self.parameters, cfg_section='UnitTestIn')

    def test_fxqueue_invalid_queue_cfg_file(self):
        """
        Verifies error when empty queue configuration file path is provided
        """
        with self.assertRaises(AutoAssertionError):
            fx_queue = FXQueue(parameters=self.parameters, queue_cfg_file='', cfg_section='UnitTestIn')

    def test_fxqueue_invalid_queue_section(self):
        """
        Verifies error when invalid cfg section is provided
        """
        with self.assertRaises(NoSectionError):
            fx_queue = FXQueue(parameters=self.parameters, queue_cfg_file=self.queue_cfg, cfg_section='Invalid')

    def test_fxqueue_no_queue_section(self):
        """
        Verifies error when no cfg section is provided
        """
        with self.assertRaises(NoSectionError):
            fx_queue = FXQueue(parameters=self.parameters, queue_cfg_file=self.queue_cfg)

    def test_fxqueue_submit_nonxml_message(self):
        """
        Verifies error when message is not xml format
        """
        fx_queue = FXQueue(parameters=self.parameters, queue_cfg_file=self.queue_cfg, cfg_section='UnitTestIn')
        with self.assertRaises(etree.XMLSyntaxError):
            fx_queue.submit_message_to_queue(message='test_fxqueue_submit_then_get_message')

    def test_fxqueue_submit_unsupportedxml_message(self):
        """
        Verify error when unsupported xml is supplied when submitting a message
        """
        message_file = path_join(self.parameters.get_parameter('BasePath'),
                                 'TradeData',
                                 'FX',
                                 'UnitTests',
                                 'Invalid.xml')
                                     
        fx_queue = FXQueue(parameters=self.parameters, queue_cfg_file=self.queue_cfg, cfg_section='UnitTestIn')
        fnArgs = [message_file]
        self.assertRaisesWithMessage(AutoAssertionError,
                                     'Failed to find supported message type',
                                     fx_queue.submit_message_to_queue,
                                     *fnArgs)

    @unittest.skip('Issues with return xml content')
    def test_fxqueue_get_unsupportedxml_message(self):
        """
        Verify error when unsupported xml is retrieved from queue
        """
        message_file = path_join(self.parameters.get_parameter('BasePath'),
                                 'TradeData',
                                 'FX',
                                 'UnitTests',
                                 'Invalid_get.xml')
        fx_queue = FXQueue(parameters=self.parameters, queue_cfg_file=self.queue_cfg, cfg_section='UnitTestOut')
        fx_queue.submit_message_to_queue(message=message_file)
        self.assertRaisesWithMessage(MQBaseError,
                                     'Unknown message type',
                                     fx_queue.get_all_messages_from_queue)

    @unittest.skip('Issues with return xml content')
    def test_fxqueue_get_tradeServiceStatus_message(self):
        """

        """
        output_file = os.path.join(self.parameters.get_parameter('MQResponseMessages'),
                                   'UNIT_TEST_002_Party1_1234567890.xml')
        if os.path.isfile(output_file):
            os.remove(output_file)
        message_file = path_join(self.parameters.get_parameter('BasePath'),
                                 'TradeData',
                                 'FX',
                                 'UnitTests',
                                 'Valid_tradeServiceStatus.xml')
        fx_queue = FXQueue(parameters=self.parameters, queue_cfg_file=self.queue_cfg, cfg_section='UnitTestIn')
        fx_queue.submit_message_to_queue(message=message_file)
        fx_queue.get_all_messages_from_queue()
        assertFileExists(output_file)


if __name__ == '__main__':
    unittest.main()
