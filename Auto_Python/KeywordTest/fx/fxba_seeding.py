__author__ = 'Stephen.Swannell'

"""
Use required lines in provided spreadsheet to submit FXBA trades into the required environment.
"""

import xlrd
import os
from core.parameters import BaseParameters
from core.logs import Logger
from core.utils import assertInList
from fx_mq_user import FXMQInterface
from fx_community import FXCommunity
from fx_xml_message import MessageRecord, FXXMLMessage


log = Logger().get_logger()

MANDATORY_COLUMNS = ['ReferenceId',
                     'ProcessLine',
                     'TradeDataFile',
                     'ExecutionSource',
                     'ExecutionType',
                     'ExecutionVenueID',
                     'party1EntityID',
                     'party1BranchID',
                     'party1UserID',
                     'party2EntityID',
                     'party2BranchID',
                     'party2UserID']


def setup_parameters(environ):
    assertInList(environ, ['None', 'FX-QA1', 'FX-QA2', 'FX-QA3'])

    parameters = BaseParameters()
    parameters.add_parameter('BasePath', r'M:\MarkitWire_QTP')
    parameters.add_parameter('FXService', 'BrokerAffirmation')
    parameters.add_parameter('platform', environ)
    parameters.add_parameter('UserMapping', r'M:\MarkitWire_QTP\TestUserMappings\FX\FXUserMap.txt')

    submit_trades = True
    if environ == 'None':
        submit_trades = False
        parameters.add_parameter('platform', 'FX-QA1')  # Needed to load a community file which is not used!
        parameters.add_parameter('mqsetup', r'M:\MarkitWire_QTP\SupportFiles\FX\MQSetup\QA1_MQSetup.ini')
    if environ == 'FX-QA1':
        parameters.add_parameter('mqsetup', r'M:\MarkitWire_QTP\SupportFiles\FX\MQSetup\QA1_MQSetup.ini')
    if environ == 'FX-QA2':
        parameters.add_parameter('mqsetup', r'M:\MarkitWire_QTP\SupportFiles\FX\MQSetup\QA2_MQSetup.ini')
    if environ == 'FX-QA3':
        parameters.add_parameter('mqsetup', r'M:\MarkitWire_QTP\SupportFiles\FX\MQSetup\QA3_MQSetup.ini')
    parameters.add_parameter('submit_trades', submit_trades)
    return parameters


def check_mandatory_columns(header_row):
    diffs = set(MANDATORY_COLUMNS) - set(header_row)
    if diffs:
        raise Exception(msg='Mandatory column check failed. Check your src spreadsheet. {}'.format(diffs))


def process_spreadsheet_workbook(spreadsheet, worksheet, environ):
    parameters = setup_parameters(environ)
    header_row = []
    broker_info = dict()
    party1_info = dict()
    party2_info = dict()
    for line_ in get_spreadsheet_line(spreadsheet, worksheet):
        if not header_row:
            header_row = line_
            check_mandatory_columns(header_row)
        else:
            # time to process a line
            data_dict = dict(zip(header_row, line_))

            if data_dict['ProcessLine'].lower() != 'y':
                break

            log.info('Processing data: {}'.format(data_dict))

            # Trade Data updates
            trade_xml = data_dict['TradeDataFile']

            # Broker
            broker = FXMQInterface('broker', FXCommunity(parameters=parameters), '', parameters, MessageRecord())
            broker.Login('broker', RequestSection='IDBFileInput', ResponseSection='IDBFileOutput')
            broker_info['MarkitSERVEntityId'] = data_dict['ExecutionVenueID']
            party1_info['MarkitSERVEntityId'] = data_dict['party1EntityID']
            party1_info['MarkitSERVUserId'] = data_dict['party1UserID']
            party1_info['MarkitSERVBranchId'] = data_dict['party1BranchID']
            party2_info['MarkitSERVEntityId'] = data_dict['party2EntityID']
            party2_info['MarkitSERVUserId'] = data_dict['party2UserID']
            party2_info['MarkitSERVBranchId'] = data_dict['party2BranchID']

            trade_xml = broker._update_trade_with_broker_info(trade_xml, broker_info)
            trade_xml = broker._update_trade_with_party_info(trade_xml, party1_info, 'Party1', 'TraderId1')
            trade_xml = broker._update_trade_with_party_info(trade_xml, party2_info, 'Party2', 'TraderId2')

            message = FXXMLMessage(trade_xml)

            unique_id = message.update_trade_with_unique_id()

            if message.is_trade_first_leg():
                parameters.add_parameter('DealId', unique_id)
                parameters.add_parameter('DealId2', '')
            else:
                message.update_trade_with_deal_id(parameters.get_parameter('DealId'))

            if data_dict['ExecutionSource']:
                message.set_value('//fxwebfpml:executionSource', data_dict['ExecutionSource'])

            if data_dict['ExecutionType']:
                message.set_value('//fxwebfpml:executionType', data_dict['ExecutionType'])

            log.info('*Storing trade xml in {dir}'.format(dir=parameters.get_parameter('SubmissionMessages')))
            message.write_message_to_file(parameters.get_parameter('SubmissionMessages'))

            if parameters.get_parameter('submit_trades'):
                log.info('Submitting trade with unique Id: {unique}'.format(unique=unique_id))

                broker._add_message_to_request_queue(message.print_xml())

                #Skipped the status check so that we can pu the messages in queue for data creation fast.
                #un-comment the below lines for dubug purpose.

                """
                broker._find_required_response_message(deal_id=parameters.get_parameter('DealId'),
                                                       party=data_dict['party1EntityID'],
                                                       sequence_number='1',
                                                       message_type='tradeServiceStatus',
                                                       status_code='Validation_ACK')

                broker._find_required_response_message(deal_id=parameters.get_parameter('DealId'),
                                                       party=data_dict['party1EntityID'],
                                                       sequence_number='1',
                                                       message_type='tradeServiceStatus',
                                                       status_code='Notify_Delivered')
                broker._find_required_response_message(deal_id=parameters.get_parameter('DealId'),
                                                       party=data_dict['party1EntityID'],
                                                       sequence_number='1',
                                                       message_type='tradeServiceStatus',
                                                       status_code='Affirmation_Delivered')
                broker._find_required_response_message(deal_id=parameters.get_parameter('DealId'),
                                                       party=data_dict['party2EntityID'],
                                                       sequence_number='1',
                                                       message_type='tradeServiceStatus',
                                                       status_code='Validation_ACK')
                #broker._find_required_response_message(deal_id=parameters.get_parameter('DealId'),
                 #                                      party=data_dict['party2EntityID'],
                #                                       sequence_number='1',
                 #                                      message_type='tradeServiceStatus',
                #                                       status_code='Notify_Delivered')
                broker._find_required_response_message(deal_id=parameters.get_parameter('DealId'),
                                                       party=data_dict['party2EntityID'],
                                                       sequence_number='1',
                                                       message_type='tradeServiceStatus',
                                                       status_code='Affirmation_Delivered')
                """

def get_spreadsheet_line(spreadsheet, worksheet):
    with xlrd.open_workbook(spreadsheet) as workbook:
        data = workbook.sheet_by_name(worksheet)._cell_values
        for row in data:
            yield row


if __name__ == "__main__":
    import argparse

    os.environ['SW_UNIT_TEST_AUTOLIBS'] = os.path.join(r'M:\MarkitWire_QTP',
                                                       'Auto_Python',
                                                       'KeywordTest')
    os.environ['PYTHONPATH'] = os.pathsep.join([os.getenv('PYTHONPATH'), os.environ['SW_UNIT_TEST_AUTOLIBS']])

    parser = argparse.ArgumentParser(description='FXBA Trade Seeding parameters.')
    parser.add_argument('--xls', type=str, help='full path to trade seeding spreadsheet')
    parser.add_argument('--sheet', type=str, help='sheet name to process within xls')
    parser.add_argument('--env', type=str, choices=['None', 'FX-QA1', 'FX-QA2', 'FX-QA3'], default='None',
                        help='environment to seed on. Set to "None" if no submit.')

    args = parser.parse_args()

    process_spreadsheet_workbook(args.xls, args.sheet, args.env)