__author__ = 'Stephen.Swannell'

import unittest
import os

from core.utils import read_file_contents, AutoAssertionError, path_join, assertEqual
from core.parameters import Parameters

from fx.fx_xml_message import FXXMLMessage, MessageChecks, MessageRecord
from fx.fx_community import FXCommunity


class FXXMLMessageTest(unittest.TestCase):
    def setUp(self):
        self.parameters = Parameters()
        self.base_path = r'N:\Perforce\testing\MarkitWire_QTP'
        self.parameters.add_parameter('BasePath', self.base_path)
        self.test_files = path_join(self.base_path, 'Auto_Python', 'KeywordTest', 'tests', 'Files',
                                    'test_fx_xml_message')

    def test_message_type_requestTradeService(self):
        message_file = path_join(self.test_files, '1_1_requestTradeService.xml')
        message = FXXMLMessage(message_file)
        self.assertEqual(message.message_type, 'requestTradeService')
        filename = message.build_filename()
        message.write_message_to_file(self.test_files)
        self.assertEqual(read_file_contents(path_join(self.test_files, filename)), message.print_xml())
        message.validate_xml_message('M:\MarkitWire_QTP\SupportFiles\FX\MessageValidation')

    def test_requestTradeService_unique_id(self):
        message_file = path_join(self.test_files, '1_1_requestTradeService.xml')
        message = FXXMLMessage(message_file)
        unique_id = message.update_trade_with_unique_id()
        self.assertEqual(message.get_unique_id_from_trade(), unique_id)

    def test_requestTradeService_unique_messageid(self):
        message_file = path_join(self.test_files, '1_1_requestTradeService.xml')
        message = FXXMLMessage(message_file)
        unique_id = message.update_trade_with_messageId()
        self.assertEqual(message.get_messageId_from_trade(), unique_id)

    def test_requestTradeService_sequence_number(self):
        message_file = path_join(self.test_files, '1_1_requestTradeService.xml')
        message = FXXMLMessage(message_file)
        sequence_number = message.get_sequence_number()
        message.update_to_next_sequence_number()
        self.assertEqual(message.get_sequence_number(), int(sequence_number)+1)

    def test_requestTradeService_action(self):
        message_file = path_join(self.test_files, '1_1_requestTradeService.xml')
        message = FXXMLMessage(message_file)
        message.set_action('Cancel')
        self.assertEqual(message.get_action(), 'Cancel')

    def test_requestTradeService_party_direction(self):
        message_file = path_join(self.test_files, '2_1_requestTradeService.xml')
        message = FXXMLMessage(message_file)
        self.assertEqual(message.party1_direction, 'seller')
        self.assertEqual(message.party2_direction, 'buyer')

    def test_message_type_tradeServiceStatus(self):
        message_file = path_join(self.test_files, '1_1_tradeServiceStatus_Validation_ACK.xml')
        message = FXXMLMessage(message_file)
        self.assertEqual(message.message_type, 'tradeServiceStatus')
        filename = message.build_filename()
        message.write_message_to_file(self.test_files)
        self.assertEqual(read_file_contents(path_join(self.test_files, filename)), message.print_xml())
        message.validate_xml_message('M:\MarkitWire_QTP\SupportFiles\FX\MessageValidation')

    def test_tradeServiceStatus_skipValidation(self):
        message_file = path_join(self.test_files, '1_1_tradeServiceStatus_Affirmation_Rejected.xml')
        message = FXXMLMessage(message_file)
        self.assertEqual(message.message_type, 'tradeServiceStatus')
        filename = message.build_filename()
        message.write_message_to_file(self.test_files)
        self.assertEqual(read_file_contents(path_join(self.test_files, filename)), message.print_xml())
        message.validate_xml_message('M:\MarkitWire_QTP\SupportFiles\FX\MessageValidation')

    def test_tradeServiceStatus_current_state(self):
        message_file = path_join(self.test_files, '1_1_tradeServiceStatus_Validation_ACK.xml')
        message = FXXMLMessage(message_file)
        state = message.get_tradeServiceStatus_fxWebCurrentState()
        self.assertEqual(state, 'Notify_Processing_Send')

    def test_message_type_executionNotification(self):
        message_file = path_join(self.test_files, '1_1_executionNotification.xml')
        message = FXXMLMessage(message_file)
        self.assertEqual(message.message_type, 'executionNotification')
        filename = message.build_filename()
        message.write_message_to_file(self.test_files)
        self.assertEqual(read_file_contents(path_join(self.test_files, filename)), message.print_xml())
        message.validate_xml_message('M:\MarkitWire_QTP\SupportFiles\FX\MessageValidation')

    def test_message_type_executionAcknowledgement(self):
        message_file = path_join(self.test_files, '1_1_executionAcknowledgement.xml')
        message = FXXMLMessage(message_file)
        self.assertEqual(message.message_type, 'executionAcknowledgement')
        filename = message.build_filename()
        message.write_message_to_file(self.test_files)
        self.assertEqual(read_file_contents(path_join(self.test_files, filename)), message.print_xml())
        message.validate_xml_message('M:\MarkitWire_QTP\SupportFiles\FX\MessageValidation')

    def test_message_type_unsupported(self):
        message_file = path_join(self.test_files, '1_1_unsupported.xml')
        with self.assertRaises(AutoAssertionError):
             FXXMLMessage(message_file)


class FXXMLMessageChecks(unittest.TestCase):
    def setUp(self):
        self.parameters = Parameters()
        #self.base_path = self.parameters.get_parameter('BasePath')
        self.base_path = r'N:\Perforce\testing\MarkitWire_QTP'
        self.parameters.add_parameter('BasePath', self.base_path)

        user_mapping = path_join(self.base_path, 'TestUserMappings', 'FX', 'FXUserMap.txt')

        self.parameters.add_parameter('UserMapping', user_mapping)
        self.parameters.add_parameter('FXService', 'BrokerAffirmation')

        self.community = FXCommunity(parameters=self.parameters)
        self.message_record = MessageRecord()
        self.test_files = path_join(self.base_path, 'Auto_Python', 'KeywordTest', 'tests', 'Files',
                                    'test_fx_xml_message')
        request_file = path_join(self.test_files, '9f0c76d41b444230a9e9e2853b7fa1_1_requestTradeService.xml')
        self.message_record.update_message_records(request_file)

    def test_xml_checks_pass(self):
        """
        Test different valid formats of MessageChecks against XML message
        """
        message_file = path_join(self.test_files,
                                 r'9f0c76d41b444230a9e9e2853b7fa1_1_tradeServiceStatus_Validation_ACK.xml')
        check_file = path_join(self.test_files, 'Validation_Ack_MessageChecks.csv')
        self.parameters.add_parameter('MessageId', '9f0c76d41b444230a9e9e2853b7fa1')
        self.message_record.update_message_records(message_file)
        message_checks = MessageChecks(message_file, message_type='XML', parameters=self.parameters,
                                       community=self.community, checks_file=check_file,
                                       message_record=self.message_record)

    def test_json_checks_pass(self):
        """
        Test different valid formats of MessageChecks against JSON message
        """
        message_file = path_join(self.test_files, '9f0c76d41b444230a9e9e2853b7fa1_StrategySearch_json.txt')
        check_file = path_join(self.test_files, 'StrategySearch_comparisons.csv')
        self.parameters.add_parameter('Request_UniqueId', '9f0c76d41b444230a9e9e2853b7fa1')
        self.parameters.add_parameter('Request_DealId', '9f0c76d41b444230a9e9e2853b7fa1')
        message_checks = MessageChecks(message_file, message_type='JSON', parameters=self.parameters,
                                       community=self.community, checks_file=check_file,
                                       message_record=self.message_record, action='StrategySearch')

    def test_xml_checks_fail(self):
        """
        Test of MessageChecks against XML message expecting a failure
        """
        message_file = path_join(self.test_files,
                                 r'9f0c76d41b444230a9e9e2853b7fa1_1_tradeServiceStatus_Validation_ACK.xml')
        check_file = path_join(self.test_files, 'FAIL_Validation_Ack_MessageChecks.csv')
        self.parameters.add_parameter('MessageId', '9f0c76d41b444230a9e9e2853b7fa1')
        self.message_record.update_message_records(message_file)
        with self.assertRaisesRegexp(AutoAssertionError, 'Message Checks reported 4 failures'):
            message_checks = MessageChecks(message_file, message_type='XML', parameters=self.parameters,
                                           community=self.community, checks_file=check_file,
                                           message_record=self.message_record)

    def test_json_checks_fail(self):
        """
        Test of MessageChecks against JSON message expecting a failure
        """
        message_file = path_join(self.test_files, '9f0c76d41b444230a9e9e2853b7fa1_StrategySearch_json.txt')
        check_file = path_join(self.test_files, 'FAIL_StrategySearch_comparisons.csv')
        self.parameters.add_parameter('Request_UniqueId', '9f0c76d41b444230a9e9e2853b7fa1')
        self.parameters.add_parameter('Request_DealId', '9f0c76d41b444230a9e9e2853b7fa1')
        with self.assertRaisesRegexp(AutoAssertionError, 'Message Checks reported 4 failures'):
            message_checks = MessageChecks(message_file, message_type='JSON', parameters=self.parameters,
                                           community=self.community, checks_file=check_file,
                                           message_record=self.message_record, action='StrategySearch')

    def test_json_checks_invalid_leg(self):
        """
        Test of MessageChecks against JSON message expecting a failure
        """
        message_file = path_join(self.test_files, '9f0c76d41b444230a9e9e2853b7fa1_StrategySearch_json.txt')
        check_file = path_join(self.test_files, 'INVALID_LEG_StrategySearch_comparisons.csv')
        self.parameters.add_parameter('Request_UniqueId', '9f0c76d41b444230a9e9e2853b7fa1')
        self.parameters.add_parameter('Request_DealId', '9f0c76d41b444230a9e9e2853b7fa1')
        message_checks = MessageChecks(message_file, message_type='JSON', parameters=self.parameters,
                                       community=self.community, checks_file=check_file,
                                       message_record=self.message_record, action='StrategySearch')
        assertEqual(message_checks.passed, 0)
        assertEqual(message_checks.failed, 0)
        assertEqual(message_checks.skipped, 1)

    def test_xml_checks_using_determined_checks_file(self):
        """
        perform message checks against XML message from the determined checks file based on type of message supplied
        """
        message_file = path_join(self.test_files,
                                 r'9f0c76d41b444230a9e9e2853b7fa1_1_tradeServiceStatus_Validation_ACK.xml')
        self.parameters.add_parameter('MessageId', '9f0c76d41b444230a9e9e2853b7fa1')
        self.message_record.update_message_records(message_file)
        message_checks = MessageChecks(message_file, message_type='XML', parameters=self.parameters,
                                       community=self.community, message_record=self.message_record,
                                       checks_file='Determine')

    def test_json_checks_using_determined_checks_file(self):
        """
        perform message checks against JSON message from the determined checks file based on type of message supplied
        """
        message_file = path_join(self.test_files, '9f0c76d41b444230a9e9e2853b7fa1_StrategySearch_json.txt')
        self.parameters.add_parameter('Request_UniqueId', '9f0c76d41b444230a9e9e2853b7fa1')
        self.parameters.add_parameter('Request_DealId', '9f0c76d41b444230a9e9e2853b7fa1')
        message_checks = MessageChecks(message_file, message_type='JSON', parameters=self.parameters,
                                       community=self.community, message_record=self.message_record,
                                       checks_file='Determine', action='StrategySearch')

    def test_xml_checks_node_not_found(self):
        """
        perform message checks against XML message from the determined checks file based on type of message supplied
        """
        message_file = path_join(self.test_files,
                                 r'9f0c76d41b444230a9e9e2853b7fa1_1_tradeServiceStatus_Validation_ACK.xml')
        check_file = path_join(self.test_files, 'NODE_NOT_FOUND_Validation_Ack_MessageChecks.csv')
        self.parameters.add_parameter('MessageId', '9f0c76d41b444230a9e9e2853b7fa1')
        self.message_record.update_message_records(message_file)
        message_checks = MessageChecks(message_file, message_type='XML', parameters=self.parameters,
                                       community=self.community, message_record=self.message_record,
                                       checks_file=check_file)

if __name__ == '__main__':
    unittest.main()