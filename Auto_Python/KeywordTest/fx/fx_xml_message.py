__author__ = 'Stephen.Swannell'

import os
import time
import csv
import re
from collections import defaultdict

from core.msxml import XML, NodeDoesNotExist
from core.logs import logged, Logger
from core.utils import (AutoAssertionError, write_file, assertFileExists, assertIsNotNone, path_join, get_field,
                        read_file_contents, convert_str_to_bool, get_guid, get_todays_datetime, modify_date,
                        format_datetime, assertEqual, remove_bad_characters_from_filename)
from core.json_functions import get_value_from_json, pretty_print_json, get_json_repr

from fx.fx_products import get_standard_product_name, get_standard_trade_tag, get_standard_product_type
from fx.fx_party import update_check_with_party_data


Tree = lambda: defaultdict(Tree)


class FXXMLMessage(XML):
    """
    Class for performing operations on FX XML messages.
    """
    def __init__(self, xml):
        """
        Initialisation method
        """
        namespaces = {'fxwebfpml': 'http://www.markitserv.com/fxweb/documents/fpml-extensions',
                      'ns1':       'http://www.fpml.org/FpML-5/confirmation',
                      'xsi':       'http://www.w3.org/2001/XMLSchema-instance',
                      'mservfx':   'http://www.markitserv.com/mservfx',
                      'env':       'http://schemas.xmlsoap.org/soap/envelope/',
                      'mtc':       'OTC_Matching_FX_1-2',
                      'fpml':      'http://www.fpml.org/FpML-5/confirmation'}

        super(FXXMLMessage, self).__init__(xml, namespaces)
        # Get key information about the trade file
        self.message_src = xml
        self.message_type = self.get_message_type()
        self.status_code = self.get_tradeServiceStatus_statusCode()
        self.product_name = self.get_product_name()
        self.product_type = self.get_product_type()
        self.trade_tag = self.get_trade_tag()
        self.strategy_id = self.get_strategy_id()
        self.sequence_number = self.get_sequence_number()
        self.deal_id = self.get_deal_id_from_trade()
        self.sendTo = self._get_sendTo()
        self.current_partyId = self.get_current_partyId()
        self.party1_direction = self._get_party_direction('Party1')
        self.party1_mservid = self._get_party_mservid('Party1')
        self.party2_direction = self._get_party_direction('Party2')
        self.party2_mservid = self._get_party_mservid('Party2')
        self.reply_id = self.get_reply_id_from_trade()

    @logged()
    def get_message_type(self):
        """
        Returns the type of message that was loaded at initialisation
        """
        msg_type = [['//fxwebfpml:tradeServiceStatus',       'tradeServiceStatus'],
                    ['//fxwebfpml:requestTradeService',      'requestTradeService'],
                    ['//mservfx:executionNotification',      'executionNotification'],
                    ['//mservfx:executionAcknowledgement',   'executionAcknowledgement'],
                    ['//fpml:confirmationStatus',            'confirmationStatus'],
                    ['//fpml:requestConfirmation',           'requestConfirmation'],
                    ['//fpml:requestConfirmationRetracted',  'requestConfirmationRetracted'],
                    ['//mservfx:executionRetracted',         'executionRetracted']]

        for xpath_, type_ in msg_type:
            if self.has_node(xpath_):
                return type_

        raise AutoAssertionError(self.xml, None, 'Failed to find supported message type')

    @logged()
    def get_event_parent_tag(self):
        """
        Returns the name of the parent tag for the required status
        """
        parent_tags = {'alleged':           'allegedEvent',
                       'unconfirmed':       'assertedEvent',
                       'confirmed':         'assertedEvent',
                       'mismatched':        'assertedEvent',
                       'cancel-alleged':    'allegedEvent',
                       'cancelled':         'assertedEvent',
                       'yourtrichanged':    'assertedEvent',
                       'contratrichanged':  'assertedEvent'}
        return parent_tags[self.get_status().lower()]

    @logged()
    def get_trade_type(self):
        """
        Returns 'trade' or 'optionExercise' depending on trade xml
        """
        trade_types = ['trade', 'optionExercise', 'optionExpiry', 'termination', 'withdrawal']
        for type_ in trade_types:
            if self.has_node('//fpml:{pt}/fpml:{t}'.format(pt=self.get_event_parent_tag(), t=type_)):
                return type_

    @logged()
    def build_filename(self):
        """
        returns a filename for storing the message
        """
        filename = '{}.xml'.format(get_guid())  # temporary filename
        if self.message_type == 'tradeServiceStatus':
            unique_id = self.get_value('//fxwebfpml:tradeServiceStatus/fpml:header/fxwebfpml:uniqueTradeId')
            side_le_mservid = self.get_value('//fxwebfpml:tradeServiceStatus/fpml:party[@id=//fxwebfpml:tradeServiceStatus/fpml:header/fxwebfpml:side]/fpml:partyId[@partyIdScheme="MarkitSERVEntityId"]', default='')
            seq_num = self.get_value('//fxwebfpml:tradeServiceStatus/fpml:header/fxwebfpml:sequenceNumber')
            status_code = self.get_value('//fpml:header/fxwebfpml:status/fxwebfpml:statusCode')
            filename = '{id}_{seq_num}_{le}_tradeServiceStatus_{code}.xml'.format(
                id=unique_id,
                seq_num=seq_num,
                le=side_le_mservid,
                code=status_code).replace(':', '')
        elif self.message_type == 'requestTradeService':
            uniqueId = self.get_value('//fxwebfpml:requestTradeService/fpml:header/fxwebfpml:uniqueTradeId')
            seq_num = self.get_value('//fxwebfpml:requestTradeService/fpml:header/fxwebfpml:sequenceNumber')
            filename = '{id}_{seq_num}_requestTradeService.xml'.format(id=uniqueId, seq_num=seq_num)
        elif self.message_type == 'executionNotification':
            unique_id = self.get_value('//fpml:partyTradeIdentifier/fpml:tradeId[@tradeIdScheme="ExecutionVenueDealId"]')
            send_to = self.get_value('//fpml:header/fpml:sendTo[@messageAddressScheme="MarkitSERV"]')
            seq_num = self.get_value('//mservfx:executionNotification/fpml:sequenceNumber')
            filename = '{id}_{seq_num}_{send_to}_executionNotification.xml'.format(
                id=unique_id,
                seq_num=seq_num,
                send_to=send_to).replace(':', '')
        elif self.message_type == 'executionAcknowledgement':
            uniqueId = self.get_value('//mservfx:executionAcknowledgement/fpml:correlationId')
            seq_num = self.get_value('//mservfx:executionAcknowledgement/fpml:sequenceNumber')
            sent_by = self.get_value('//mservfx:executionAcknowledgement/fpml:header/fpml:sentBy')
            filename = '{id}_{seq_num}_{sent_by}_executionAcknowledgement.xml'.format(
                id=uniqueId,
                seq_num=seq_num,
                sent_by=sent_by)
        elif self.message_type == 'confirmationStatus':
            uniqueId = self.get_value('//mtc:OTC_Matching/fpml:confirmationStatus/fpml:header/fpml:inReplyTo')
            seq_num = self.get_value('//mtc:OTC_Matching/fpml:confirmationStatus/fpml:sequenceNumber')
            status = self.get_value('//mtc:OTC_Matching/fpml:confirmationStatus/fpml:status')

            event_tag = self.get_event_parent_tag()
            trade_type = self.get_trade_type()
            if trade_type == 'trade':
                party_xpath = '/fpml:trade/fpml:tradeHeader/fpml:partyTradeIdentifier/fpml:partyReference'
            elif trade_type == 'withdrawal':
                party_xpath = '/fpml:{t}/fpml:partyTradeIdentifier/fpml:partyReference'.format(t=trade_type)
            else:
                party_xpath = '/fpml:{t}/fpml:tradeIdentifier/fpml:partyReference'.format(t=trade_type)
            party_xpath = '//fpml:{pt}{px}'.format(pt=event_tag, px=party_xpath)

            party = self.get_attribute(party_xpath, 'href') + '_'
            send_to = self.get_value('//fpml:confirmationStatus/fpml:header/fpml:sendTo')
            filename = '{id}_{seq_num}_{send_to}_{party}confirmationStatus_{status}.xml'.format(
                id=uniqueId,
                seq_num=seq_num,
                status=status,
                send_to=send_to,
                party=party)
        elif self.message_type == 'requestConfirmation':
            uniqueId = self.get_value('//fpml:tradeIdentifier/fpml:tradeId[@tradeIdScheme="TradeRefNbr"]', default='')
            if not uniqueId:
                 uniqueId = self.get_value('//mtc:OTC_Matching/fpml:requestConfirmation/fpml:header/fpml:messageId')
            seq_num = self.get_value('//mtc:OTC_Matching/fpml:requestConfirmation/fpml:sequenceNumber')
            sent_by = self.get_value('//mtc:OTC_Matching/fpml:requestConfirmation/fpml:header/fpml:sentBy')
            send_to = self.get_value('//mtc:OTC_Matching/fpml:requestConfirmation/fpml:header/fpml:sendTo')
            filename = '{id}_{seq_num}_{sent_by}_{send_to}_requestConfirmation.xml'.format(
                id=uniqueId,
                seq_num=seq_num,
                sent_by=sent_by,
                send_to=send_to)
        elif self.message_type == 'requestConfirmationRetracted':
            uniqueId = self.get_value('//fpml:tradeIdentifier/fpml:tradeId[@tradeIdScheme="TradeRefNbr"]', default='')
            if not uniqueId:
                uniqueId = self.get_value('//mtc:OTC_Matching/fpml:requestConfirmationRetracted/fpml:header/fpml:messageId')
            seq_num = self.get_value('//mtc:OTC_Matching/fpml:requestConfirmationRetracted/fpml:sequenceNumber')
            sent_by = self.get_value('//mtc:OTC_Matching/fpml:requestConfirmationRetracted/fpml:header/fpml:sentBy')
            send_to = self.get_value('//mtc:OTC_Matching/fpml:requestConfirmationRetracted/fpml:header/fpml:sendTo')
            filename = '{id}_{seq_num}_{sent_by}_{send_to}_xrequestConfirmationRetracted.xml'.format(
                id=uniqueId,
                seq_num=seq_num,
                sent_by=sent_by,
                send_to=send_to)
        return remove_bad_characters_from_filename(filename)


    @logged()
    def write_message_to_file(self, write_dir):
        """
        Writes the message xml to a file in the specified directory
        """
        output_file = os.path.join(write_dir, self.build_filename())
        self.log.info('Outputting message to {file}'.format(file=output_file))
        write_file(output_file, self.print_xml())
        return output_file

    @logged()
    def get_value_for_leg(self, path, leg=None, default=None):
        """
        Wrapper function to mimic json function
        """
        return self.get_value(path, default=default)

    @logged()
    def get_sequence_number(self):
        """
        Returns the sequence number from the trade_xml
        """
        if self.message_type == 'executionNotification':
            sequence_number_xpath = '//mservfx:{}/fpml:sequenceNumber'.format(self.message_type)
        elif self.message_type == 'confirmationStatus':
            sequence_number_xpath = '//fpml:sequenceNumber'
        else:
            sequence_number_xpath = '//fxwebfpml:{}/fpml:header/fxwebfpml:sequenceNumber'.format(self.message_type)
        try:
            return int(self.get_value(sequence_number_xpath))
        except NodeDoesNotExist:
            return False

    @logged()
    def set_sequence_number(self, sequence_number):
        """
        Updates the trade_xml with a sequence number
        """
        sequence_number_xpath = '//fpml:header/fxwebfpml:sequenceNumber'
        self.set_values(sequence_number_xpath, sequence_number)

    @logged()
    def update_to_next_sequence_number(self):
        """
        Updates the sequence number to the next integer value
        """
        next_sequence_number = self.get_sequence_number() + 1
        self.set_sequence_number(next_sequence_number)
        return next_sequence_number

    @logged()
    def get_tradeServiceStatus_fxWebCurrentState(self):
        """
        Returns the value of fxWebCurrentState if it exist in xml
        """
        xpath = '//fxwebfpml:tradeServiceStatus/fpml:header/fxwebfpml:status/fxwebfpml:fxWebState/' \
                'fxwebfpml:fxWebCurrentState'
        return self.get_value(xpath, default=False)

    @logged()
    def get_status_code(self):
        """
        Wrapper around get_tradeServiceStatus_statusCode() to match JSON class
        """
        return self.get_tradeServiceStatus_statusCode()

    @logged()
    def get_tradeServiceStatus_statusCode(self):
        """
        Returns the value of statusCode if it exist in xml
        """
        xpath = '//fxwebfpml:tradeServiceStatus/fpml:header/fxwebfpml:status/fxwebfpml:statusCode'
        return self.get_value(xpath, default=False)

    @logged()
    def _get_sendTo(self):
        """
        Returns the recipient of the XML
        """
        xpath = '//fpml:header/fpml:sendTo'
        return self.get_value(xpath, default=False)

    @logged()
    def get_side(self):
        """
        Returns the side of the XML
        """
        xpath = '//fpml:header/fxwebfpml:side'
        return self.get_value(xpath, default=False)

    @logged()
    def get_current_partyId(self):
        """
        Returns the partyId of the recipient of the XML
        """
        xpath = '//fpml:party[fpml:partyId="{}"]/@id'.format(self.sendTo)
        return self.get_value(xpath, default=False)

    @logged()
    def _get_buyer_party_href(self):
        """
        Returns the href of the buyer party from the XML
        """
        xpath = '(//fpml:buyerPartyReference/@href)[1]'
        return self.get_value(xpath, default=False)

    @logged()
    def _get_seller_party_href(self):
        """
        Returns the href of the seller party from the XML
        """
        xpath = '(//fpml:sellerPartyReference/@href)[1]'
        return self.get_value(xpath, False)

    @logged()
    def _get_payer_party_href(self):
        """
        Returns the href of the payer party from the XML
        """
        xpath = '//fpml:exchangedCurrency1/fpml:payerPartyReference/@href'
        return self.get_value(xpath, False)

    @logged()
    def _get_receiver_party_href(self):
        """
        Returns the href of the receiver party from the XML
        """
        xpath = '//fpml:exchangedCurrency1/fpml:receiverPartyReference/@href'
        return self.get_value(xpath, False)

    @logged()
    def _get_party_direction(self, party_id):
        """
        Returns the party direction of the specified party from the XML
        """
        buyer_href = self._get_buyer_party_href()
        if buyer_href == party_id:
            return 'buyer'
        seller_href = self._get_seller_party_href()
        if seller_href == party_id:
            return 'seller'
        payer_href = self._get_payer_party_href()
        if payer_href == party_id:
            return 'payer'
        receiver_href = self._get_receiver_party_href()
        if receiver_href == party_id:
            return 'receiver'
        return False

    @logged()
    def _get_party_mservid(self, party_id):
        """
        Returns the mservid of the specified party from the XML
        """
        xpath = '//fpml:party[@id="{}"]/fpml:partyId[@partyIdScheme="MarkitSERVEntityId"]'.format(party_id)
        return self.get_value(xpath, default=False)

    @logged()
    def set_party1_partyId(self, partyId):
        """

        """
        self._set_party_partyId('party1', partyId)

    @logged()
    def set_party2_partyId(self, partyId):
        """

        """
        self._set_party_partyId('party2', partyId)

    @logged()
    def set_custodian_partyId(self, partyId):
        """

        """
        self._set_party_partyId('custodian', partyId)

    @logged()
    def _set_party_partyId(self, party, partyId):
        """

        """
        xpath = '//fpml:party[@id="{}"]/fpml:partyId'.format(party)
        self.set_values(xpath, partyId)

    @logged()
    def set_party1_partyName(self, partyName):
        """

        """
        self._set_party_partyName('party1', partyName)

    @logged()
    def set_party2_partyName(self, partyName):
        """

        """
        self._set_party_partyName('party2', partyName)

    @logged()
    def set_custodian_partyName(self, partyName):
        """

        """
        self._set_party_partyName('custodian', partyName)

    @logged()
    def _set_party_partyName(self, party, partyName):
        """

        """
        xpath = '//fpml:party[@id="{}"]/fpml:partyName'.format(party)
        self.set_values(xpath, partyName)

    @logged()
    def get_strategy_id(self):
        """
        Returns the StrategyId from the XML
        """
        xpath = '//mservfx:executionNotification/fpml:trade/fpml:tradeHeader/fpml:partyTradeIdentifier/' \
                'fpml:partyReference[@href="MarkitSERV"]/../fpml:tradeId[@tradeIdScheme="StrategyId"]'
        return self.get_value(xpath, default=False)

    def check_number_of_legs(self, leg):
        """
        Not relevant for XML only for JSON
        """
        return True

    @logged()
    def skip_validation(self):
        """
        This method provides an ability to skip validation for known issues
        """
        if self.message_type == 'tradeServiceStatus':
            # TODO: Update once below issues are fixed:
            # FXWEBUI-895 - Affirmation_Rejected
            unsupported_status_codes = ['Affirmation_Rejected']

            if self.get_tradeServiceStatus_statusCode() in unsupported_status_codes:
                self.log.info('Skipping validation of message due to FXWEBUI-895')
                return True
        return False

    @logged()
    def get_schema_file(self):
        """
        Returns the schema location for specific message type
        """
        schema_files = {
            'tradeServiceStatus':       path_join('ExecutionVenues', 'markitserv-fxwebfpml-extensions-1-0.xsd'),
            'requestTradeService':      path_join('ExecutionVenues', 'markitserv-fxwebfpml-extensions-1-0.xsd'),
            'executionNotification':    path_join('Dealers', 'markitserv-fx-notify-1-0.xsd'),
            'executionAcknowledgement': path_join('Dealers', 'markitserv-fx-notify-1-0.xsd'),
            'confirmationStatus':       path_join('OptionsExercise', 'xmls', 'OTC', 'soap-envelope.xsd'),
            'requestConfirmation':      path_join('OptionsExercise', 'xmls', 'OTC', 'soap-envelope.xsd')
        }
        try:
            return schema_files[self.message_type]
        except KeyError:
            return False

    @logged()
    def validate_xml_message(self, xsd_basepath):
        """
        Validate xml against schema file
        """
        if self.skip_validation():
            return True
        schema_file = self.get_schema_file()
        if schema_file:
            schema_file = path_join(xsd_basepath, '{}'.format(schema_file))
            self.validate_against_schema(schema_file)

    @logged()
    def calculate_unique_id(self):
        """
        Returns a 30 character length Unique Id from a UUID
        """
        return str(get_guid()).replace('-', '')[:30]

    @logged()
    def update_trade_with_unique_id(self):
        """
        Updates the trade_xml with a unique id
        """
        xpaths = [
            '//fpml:header/fpml:messageId[@messageIdScheme="MessageId"]',
            '//fpml:header/fxwebfpml:uniqueTradeId',
            '//fpml:tradeId[@tradeIdScheme="http://www.fpml.org/coding-scheme/external/unique-transaction-identifier"]',
            '//fpml:tradeId[@tradeIdScheme="uniqueTradeId"]'
        ]
        if self.message_type == 'confirmationStatus' or self.message_type == 'requestConfirmation':
            xpaths = [
                '//mtc:OTC_Matching/fpml:{t}/fpml:header/fpml:inReplyTo[@messageIdScheme="MessageID"]'.format(
                    t=self.message_type),
                '//fpml:partyTradeIdentifier/fpml:tradeId[@tradeIdScheme="TradeRefNbr"]',
            ]
        unique_id = self.calculate_unique_id()
        for xpath in xpaths:
            self.set_values(xpath, unique_id)
        if self.is_trade_first_leg():
            self.update_trade_with_deal_id(unique_id)
        return unique_id

    @logged()
    def update_trade_with_reply_to(self, reply_to=None):
        """
        Updates the trade_xml with a unique reply to value
        """
        if not reply_to:
            reply_to = self.calculate_unique_id()
        self.set_value('//fpml:header/fpml:inReplyTo[@messageIdScheme="MessageID"]', reply_to)
        return reply_to

    @logged()
    def update_trade_with_reference_number(self, reference_number=None):
        """
        Updates the trade_xml with a unique reference number
        """
        if not reference_number:
            reference_number = self.calculate_unique_id()
        self.set_value('//fpml:tradeIdentifier/fpml:tradeId[@tradeIdScheme="TradeRefNbr"]', reference_number)
        return reference_number

    @logged()
    def get_trade_reference_number(self):
        """
        Updates the trade_xml with a unique reference number
        """
        return self.get_value('//fpml:tradeIdentifier/fpml:tradeId[@tradeIdScheme="TradeRefNbr"]')

    @logged()
    def get_supplement_from_trade(self):
        """
        Returns the supplement value from the trade_xml
        """
        return self.get_value('//fpml:tradeIdentifier/fpml:tradeId[@tradeIdScheme="TradeRefNbrSupplement"]')

    @logged()
    def update_trade_with_supplement(self, supplement=None, parent_tag=''):
        """
        Updates the trade_xml with a unique supplement value
        """
        if not supplement:
            supplement = self.calculate_unique_id()
        if parent_tag:
            parent_tag = 'fpml:{p}/'.format(p=parent_tag)
        xpath = '//{p}fpml:{t}/fpml:tradeIdentifier/' \
                'fpml:tradeId[@tradeIdScheme="TradeRefNbrSupplement"]'.format(p=parent_tag, t=self.get_trade_type())
        self.set_value(xpath, supplement[:16])
        return supplement

    @logged()
    def get_unique_id_from_trade(self):
        """
        Returns the unique id from trade_xml
        """
        try:
            if self.message_type == 'confirmationStatus':
                xpath = '//fpml:tradeHeader/fpml:partyTradeIdentifier/fpml:tradeId[@tradeIdScheme="TradeRefNbr"]'
            else:
                xpath = '//fpml:header/fxwebfpml:uniqueTradeId'
            return self.get_values(xpath)[0]
        except (NodeDoesNotExist, IndexError):
            return False

    @logged()
    def generate_match_id(self, match_id=None):
        """
        If match_id is not specified then create a unique one
        """
        if match_id is None:
            match_id = self.calculate_unique_id()
            match_id = 'MSERV{}'.format(match_id[:19])
        return match_id

    @logged()
    def update_trade_with_match_id(self, match_id=None):
        """
        Updates the trade_xml with a match id
        """
        match_id = self.generate_match_id(match_id)
        trade_type = self.get_trade_type()
        if trade_type == 'trade':
            match_fragment = '<tradeId tradeIdScheme="MatchID">{}</tradeId>'.format(match_id)
            xpath = '//fpml:assertedEvent/fpml:trade/fpml:tradeHeader/fpml:partyTradeIdentifier/' \
                    'fpml:tradeId[@tradeIdScheme="TradeRefNbr"]'
            self.import_fragment_after(xpath, match_fragment)
        else:
            self.set_value('//fpml:{t}/fpml:tradeIdentifier/fpml:tradeId[@tradeIdScheme="MatchID"]'.format(
                t=trade_type), match_id)

        return match_id

    @logged()
    def get_match_id_from_trade(self):
        """
        Returns the match id from the trade xml
        """
        trade_type = self.get_trade_type()
        if trade_type == 'trade':
            xpath = '//fpml:assertedEvent/fpml:trade/fpml:tradeHeader/fpml:partyTradeIdentifier/' \
                    'fpml:tradeId[@tradeIdScheme="MatchID"]'
        else:
            xpath = '//fpml:{t}/fpml:tradeIdentifier/fpml:tradeId[@tradeIdScheme="MatchID"]'.format(t=trade_type)
        return self.get_value(xpath)

    @logged()
    def update_trade_with_deal_id(self, deal_id):
        """
        Updates the trade_xml with the specified deal id
        """
        xpath = '//fpml:tradeId[@tradeIdScheme="dealId"]'
        self.set_value(xpath, deal_id)

    @logged()
    def get_deal_id_from_trade(self):
        """
        Returns the deal id from trade_xml
        """
        if self.message_type == 'executionNotification':
            xpath = '//fpml:tradeHeader/fpml:partyTradeIdentifier/fpml:tradeId[@tradeIdScheme="ExecutionVenueDealId"]'
        elif self.message_type == 'confirmationStatus':
            trade_type = self.get_trade_type()
            if trade_type == 'trade':
                xpath = '//fpml:{ct}/fpml:{tt}/fpml:tradeHeader/fpml:partyTradeIdentifier/fpml:tradeId[@tradeIdScheme="TradeRefNbr"]'.format(ct=self.get_confirmation_type(),                                                                                                                        tt=trade_type)
            else:
                xpath = '//fpml:{ct}/fpml:{tt}/fpml:tradeIdentifier/fpml:tradeId[@tradeIdScheme="TradeRefNbr"]'.format(ct=self.get_confirmation_type(),
                                                                                                                       tt=trade_type)
        else:
            xpath = '//fpml:tradeId[@tradeIdScheme="dealId"]'
        return self.get_value(xpath, default=False)

    @logged()
    def update_trade_with_messageId(self):
        """
        Updates the Unique MessageId in the supplied xml
        """
        unique_id = self.calculate_unique_id()
        xpath = '//fpml:header/fpml:messageId[@messageIdScheme="MessageId"]'
        self.set_values(xpath, unique_id)
        return unique_id

    @logged()
    def get_messageId_from_trade(self):
        """
        Returns the unique message id from trade_xml
        """
        if self.message_type == 'confirmationStatus':
            xpath = '//fpml:header/fpml:inReplyTo[@messageIdScheme="MessageID"]'
        else:
            xpath = '//fpml:header/fpml:messageId'
        return self.get_value(xpath, default=False)

    @logged()
    def get_leg_id_from_trade(self):
        """
        Returns the Leg Id from trade xml
        """
        if self.message_type == 'executionNotification':
            xpath = '//fpml:tradeHeader/fpml:partyTradeIdentifier/fpml:linkId[@linkIdScheme="LegNumber"]'
            return self.get_value(xpath, default='1/1')
        if self.trade_tag:
            xpath = '//fpml:{trade_tag}/@id'.format(trade_tag=self.trade_tag)
            return self.get_value(xpath, default='1/1')
        return '1/1'

    @logged()
    def get_submission_message_id(self):
        """
        Returns the message id of the submission request
        """
        if self.message_type == 'executionNotification':
            return self.get_execution_venue_leg_id()
        else:
            return self.get_reply_id_from_trade()

    @logged()
    def get_execution_venue_leg_id(self):
        """
        Returns the Execution Venue Leg Id from trade xml
        """
        xpath = '//fpml:tradeHeader/fpml:partyTradeIdentifier/fpml:tradeId[@tradeIdScheme="ExecutionVenueLegId"]'
        return self.get_value(xpath, default=False)

    @logged()
    def get_reply_id_from_trade(self):
        """
        Returns the Reply To Id from trade xml
        """
        if self.message_type == 'executionAcknowledgement':
            xpath = '//fpml:header/fpml:inReplyTo[@messageIdScheme="MarkitSERV"]'
        else:
            xpath = '//fpml:header/fpml:inReplyTo[@messageIdScheme="MessageId"]'
        return self.get_value(xpath, default=False)

    @logged()
    def is_trade_first_leg(self):
        """
        Returns True if the trade is the first leg of multiple submissions
        """
        if self.message_type == 'confirmationStatus':
            return False
        leg_id = self.get_leg_id_from_trade()
        if leg_id == '1/1':
            return True
        if int(leg_id.split('/')[0]) > 1:
            return False
        return True

    @logged()
    def get_action(self):
        """
        Returns the action tag value from the trade xml
        """
        action_xpath = '//fxwebfpml:requestTradeService/fpml:header/fxwebfpml:action'
        return self.get_value(action_xpath, default=False)

    @logged()
    def set_action(self, action='Send'):
        """
        Updates the action tag in the trade xml
        """
        action_xpath = '//fxwebfpml:requestTradeService/fpml:header/fxwebfpml:action'
        self.set_values(action_xpath, action)

    @logged()
    def get_product_name(self):
        """
        Returns the standardised product name
        """
        try:
            product_xpath = '(//fpml:productType)[1]'
            product = self.get_value(product_xpath)
            return get_standard_product_name(product)
        except NodeDoesNotExist:
            return ''

    @logged()
    def get_product_type(self):
        """
        Returns the standardised product type
        """
        try:
            if self.message_type == 'executionNotification':
                type_xpath = '//fpml:productType[@productTypeScheme="MarkitSERVProductType"]'
            else:
                type_xpath = '//fpml:productType[@productTypeScheme="DealType"]'
            type_ = self.get_value(type_xpath)
            return get_standard_product_type(type_)
        except NodeDoesNotExist:
            return ''

    @logged()
    def get_trade_tag(self):
        """
        Returns the standardised trade tag
        """
        if self.product_name:
            return get_standard_trade_tag(self.product_name)
        return ''

    @logged()
    def get_status(self):
        """
        Returns the status tag in the xml
        """
        xpath = '//mtc:OTC_Matching/fpml:confirmationStatus/fpml:status'
        return self.get_value(xpath)

    @logged()
    def set_status(self, status):
        """
        Updates the status tag in the xml
        """
        xpath = '//mtc:OTC_Matching/fpml:confirmationStatus/fpml:status'
        self.set_values(xpath, status)

    @logged()
    def set_sendTo(self, attribute, value):
        """
        Sets the value of the messageAddressScheme attribute of the sendTo tag in the xml
        """
        xpath = '//fpml:header/fpml:sendTo'
        self.set_attribute(xpath, 'messageAddressScheme', attribute)
        self.set_values(xpath, value)

    @logged()
    def set_sentBy(self, attribute, value):
        """
        Sets the value of the messageAddressScheme attribute of the sentBy tag in the xml
        """
        xpath = '//fpml:header/fpml:sentBy'
        self.set_attribute(xpath, 'messageAddressScheme', attribute)
        self.set_values(xpath, value)

    @logged()
    def get_currency_details(self, currency_details=None):
        """
        Returns put, call and premium currency details
        """
        if currency_details:
            put_currency = currency_details.split(':')[0]
            call_currency = currency_details.split(':')[1]
            premium_currency = currency_details.split(':')[2]
        else:
            put_currency = self.get_value('//fpml:putCurrencyAmount/fpml:currency')
            call_currency = self.get_value('//fpml:callCurrencyAmount/fpml:currency')
            premium_currency = self.get_value('//fpml:premium/fpml:paymentAmount/fpml:currency')
        return put_currency, call_currency, premium_currency

    @logged()
    def set_putcall_details(self, field, value, currency):
        """
        Sets the put/call details on the trade xml
        """
        fields = {'putamount':   '//fpml:putCurrencyAmount',
                  'callamount':  '//fpml:callCurrencyAmount'}
        try:
            self.set_value('{}/fpml:amount'.format(fields[field]), value)
            self.set_value('{}/fpml:currency'.format(fields[field]), currency)
        except KeyError:
            raise AutoAssertionError(field, None, msg='Unsupported field supplied')

    @logged()
    def set_premium_details(self, currency=None):
        """
        Sets the premium details on the trade xml
        """
        if currency:
            self.set_value('//fpml:premium/fpml:paymentAmount/fpml:currency', currency)

    @logged()
    def generate_unique_notional(self):
        """
        MOVE to a diff location?
        """
        return str(int(time.time()))[-8:]

    @logged()
    def get_confirmation_type(self):
        """
        Returns the message confirmation type
        """
        confirmation_types = [['assertedEvent', '//fpml:confirmationStatus/fpml:assertedEvent'],
                              ['allegedEvent',  '//fpml:confirmationStatus/fpml:allegedEvent']]
        for type_, xpath in confirmation_types:
            if self.has_node(xpath):
                return type_
        raise AutoAssertionError('Confirmation Type', None, msg='Cannot get confirmation type from xml.')

    @logged()
    def delete_exercise_node(self):
        """
        Deletes the exercise node from xml
        """
        for node_ in ['//fpml:americanExercise', '//fpml:europeanExercise']:
            try:
                self.remove_node(node_)
            except NodeDoesNotExist:
                pass

    @logged()
    def set_exercise_details(self, style='European', cut_details=None):
        """
        Determines which exercise style details to construct
        """
        if cut_details:
            cut_centre = cut_details.split(' ')[0]
            cut_time = cut_details.split(' ')[1] + ':00'
        else:
            cut_centre = self.get_value('//fpml:expiryTime/fpml:businessCenter')
            cut_time = self.get_value('//fpml:expiryTime/fpml:hourMinuteTime')

        self.delete_exercise_node()

        if style.lower() == 'european':
            self.set_european_exercise_details(cut_centre, cut_time)
        elif style.lower() == 'american':
            self.set_american_exercise_details(cut_centre, cut_time)
        else:
            raise AutoAssertionError(style, None, msg='Unsupported value for exercise style')

    @logged()
    def set_european_exercise_details(self, cut_centre, cut_time):
        """
        Sets the european exercise details in xml
        """
        exercise_fragment = """
            <europeanExercise>
                <expiryDate>{ed}</expiryDate>
                <expiryTime>
                    <hourMinuteTime>{et}</hourMinuteTime>
                    <businessCenter>{bc}</businessCenter>
                </expiryTime>
                <valueDate>{vd}</valueDate>
            </europeanExercise>
        """.format(ed=format_datetime(date_=get_todays_datetime()),
                   et=cut_time,
                   bc=cut_centre,
                   vd=format_datetime(modify_date(date_=get_todays_datetime(), days=1)))
        self.import_fragment_after(xpath='//fpml:fxOption/fpml:sellerPartyReference',
                                   text=exercise_fragment)

    @logged()
    def set_american_exercise_details(self, cut_centre, cut_time):
        """
        Sets the american exercise details in xml
        """
        exercise_fragment = """
            <americanExercise>
                <commencementDate>
                    <adjustableDate>
                        <unadjustedDate>{ud}</unadjustedDate>
                        <dateAdjustments>
                            <businessDayConvention>{dc}</businessDayConvention>
                        </dateAdjustments>
                    </adjustableDate>
                </commencementDate>
                <expiryDate>{ed}</expiryDate>
                <expiryTime>
                    <hourMinuteTime>{et}</hourMinuteTime>
                    <businessCenter>{bc}</businessCenter>
                </expiryTime>
                <latestValueDate>{vd}</latestValueDate>
            </americanExercise>
        """.format(ud=format_datetime(date_=get_todays_datetime()),
                   dc='NotApplicable',
                   ed=format_datetime(date_=get_todays_datetime()),
                   et=cut_time,
                   bc=cut_centre,
                   vd=format_datetime(date_=get_todays_datetime()))
        self.import_fragment_after(xpath='//fpml:fxOption/fpml:sellerPartyReference',
                                   text=exercise_fragment)

    @logged()
    def modify_exercise_style(self, message, exercise_style=None):
        """
        Modifies the exercise style in the UnconfirmedTrade asserted fragment
        """

        if exercise_style == 'American':
            if message.has_node('//fpml:assertedEvent/fpml:trade/fpml:fxOption/fpml:europeanExercise'):
                cut_time=message.get_value('//fpml:assertedEvent/fpml:trade/fpml:fxOption/fpml:europeanExercise'
                                           '/fpml:expiryTime/fpml:hourMinuteTime')
                cut_centre=message.get_value('//fpml:assertedEvent/fpml:trade/fpml:fxOption/fpml:europeanExercise'
                                             '/fpml:expiryTime/fpml:businessCenter')
                message.remove_node('//fpml:assertedEvent/fpml:trade/fpml:fxOption/fpml:europeanExercise')
                self.set_american_exercise_details(cut_centre=cut_centre, cut_time=cut_time)

        elif exercise_style == 'European':
            if message.has_node('//fpml:assertedEvent/fpml:trade/fpml:fxOption/fpml:americanExercise'):
                cut_time=message.get_value('//fpml:assertedEvent/fpml:trade/fpml:fxOption/fpml:americanExercise'
                                           '/fpml:expiryTime/fpml:hourMinuteTime')
                cut_centre=message.get_value('//fpml:assertedEvent/fpml:trade/fpml:fxOption/fpml:americanExercise'
                                             '/fpml:expiryTime/fpml:businessCenter')
                message.remove_node('//fpml:assertedEvent/fpml:trade/fpml:fxOption/fpml:americanExercise')
                self.set_european_exercise_details(cut_centre=cut_centre, cut_time=cut_time)


        return message

    @logged()
    def modify_currency_pair(self, message, ccy_pair=None):
        """
        Modifies the currency_pair in the UnconfirmedTrade asserted fragment
        """
        if ccy_pair:
            message.set_value('//fpml:assertedEvent/fpml:trade/fpml:fxOption/fpml:putCurrencyAmount/fpml:currency',
                                          ccy_pair[:3])
            message.set_value('//fpml:assertedEvent/fpml:trade/fpml:fxOption/fpml:callCurrencyAmount/fpml:currency',
                                          ccy_pair[3:])

        return message

    @logged()
    def modify_expiration_date(self, message, exp_date=None, exercise_style=None):
        """
        Modifies the expiration_date in the UnconfirmedTrade asserted fragment
        """
        if exp_date:
            message.set_value('//fpml:assertedEvent/fpml:trade/fpml:fxOption/fpml:{}/fpml:expiryDate'.
                                          format(exercise_style.lower()+'Exercise'), exp_date)

        return message

    @logged()
    def modify_notional_amount(self, message, notional_amt=None):
        """
        Modifies the notional_amount in the UnconfirmedTrade asserted fragment
        """
        if notional_amt:
            message.set_value('//fpml:assertedEvent/fpml:trade/fpml:fxOption/fpml:putCurrencyAmount/fpml:amount',
                                          notional_amt)
            message.set_value('//fpml:assertedEvent/fpml:trade/fpml:fxOption/fpml:callCurrencyAmount/fpml:amount',
                                          notional_amt)

        return message

    @logged()
    def modify_strike_price(self, message, strike_price=None):
        """
        Modifies the strike_price in the UnconfirmedTrade asserted fragment
        """
        if strike_price:
            message.set_value('//fpml:assertedEvent/fpml:trade/fpml:fxOption/fpml:strike/fpml:rate',
                                          strike_price)

        return message

    @logged()
    def modify_settlement_date(self, message, settlement_date=None):
        """
        Modifies the settlement_date in the UnconfirmedTrade asserted fragment
        """
        if settlement_date:
            message.set_value('//fpml:assertedEvent/fpml:trade/fpml:fxOption/fpml:premium/fpml:paymentDate'
                              '/fpml:adjustableDate/fpml:unadjustedDate', settlement_date)

        return message

    @logged()
    def get_parties(self, remove_used_parties=True):
        """
        Returns the parties on the trade
        Can optionally remove parties used within a trade in order to determine who is the outstanding party
        """
        parties = self.get_nodes('//fpml:party/@id')
        if remove_used_parties:
            remove = [self.get_attribute('//fpml:{et}/fpml:tradeIdentifier/fpml:partyReference'.format(
                et=self.get_trade_type()), 'href'), self.get_value('//fpml:header/fpml:sendTo')]
            party = list(set(parties) - set(remove))
            assertEqual(len(party), 1, msg='Removing unwanted parties resulted in more than 1 remaining')
            return party
        return parties

class SingleMessageInfo(object):
    def __init__(self):
        """
        Class Initialisation method
        """
        self.message_info = Tree()

    def get_message_info(self):
        """
        Returns the current message info
        """
        return self.message_info

    def update_message_info(self, message):
        """
        Creates a message info dictionary with details from specified message and returns result
        """
        self._populate_message_info(message)
        return self.get_message_info()

    def _populate_message_info(self, message):
        """
        Creates a message info entry from specified message
        """
        message_xml = FXXMLMessage(message)
        #TODO: Some use functions some use attributes. One or the other please!
        info = [['message_id',      message_xml.get_messageId_from_trade()],
                ['unique_id',       message_xml.get_unique_id_from_trade()],
                ['deal_id',         message_xml.get_deal_id_from_trade()],
                ['sequence_number', message_xml.get_sequence_number()],
                ['strategy_id',     message_xml.get_strategy_id()],
                ['leg_id',          message_xml.get_leg_id_from_trade()],
                ['side',            message_xml.get_side()],
                ['message_src',     message_xml.message_src],
                ['message_type',    message_xml.message_type],
                ['reply_id',        message_xml.get_reply_id_from_trade()]]
        for key_, value_ in info:
            self.message_info[key_] = value_


class MessageRecord(object):
    """
    Implementation of singleton class to hold all Message Records for a test
    """
    class SingleMessageRecord(object):
        def __init__(self):
            """
            Class Initialisation method
            """
            self.log = Logger().get_logger()
            self.message_records = Tree()

        def prettyprint_message_record(self):
            """
            Output the message record in a 'readable' format
            """
            # TODO: Not as pretty as i would like
            self.log.info(pretty_print_json(get_json_repr(self.message_records)))

        def populate_record(self, message):
            """
            Populates the message record with details from specified message
            """
            message_info = SingleMessageInfo().update_message_info(message)
            # if message is response work out where to store it
            if message_info['message_type'] in ['tradeServiceStatus', 'executionAcknowledgement']:
                deal_id, leg_id, sequence_number, _ = self._lookup_location(message_info['reply_id'])
            else:
                deal_id = message_info['deal_id']
                leg_id = message_info['leg_id']
                sequence_number = message_info['sequence_number']
            message_id = message_info['message_id']
            self.message_records[deal_id][leg_id[:1]][sequence_number][message_id] = message_info

        def _lookup_location(self, key_):
            """
            Returns the location of a message_id that matches the specified key
            """
            for dealid_key, dealid_values in self.message_records.iteritems():
                for legid_key, legid_values in dealid_values.iteritems():
                    for sequencenumber_key, sequencenumber_values in legid_values.iteritems():
                        if key_ in sequencenumber_values:
                            return dealid_key, legid_key, sequencenumber_key, sequencenumber_values[key_]['message_id']
            return False, False, False, False

    instance = None

    def __init__(self):
        """
        Class Initialisation method
        """
        self.log = Logger().get_logger()
        if not MessageRecord.instance:
            MessageRecord.instance = MessageRecord.SingleMessageRecord()

    def __repr__(self):
        """
        Returns the representation of the class instance
        """
        return '<MessageRecord {}>'.format(MessageRecord.instance.message_records)

    @staticmethod
    def update_message_records(message):
        """
        Updates the MessageRecord dictionary with details from the specified message
        """
        MessageRecord.instance.populate_record(message)
        MessageRecord.instance.prettyprint_message_record()
        return MessageRecord.instance.message_records

    @staticmethod
    def get_message_records():
        """
        Returns the contents of the MessageRecord dictionary
        """
        return MessageRecord.instance.message_records

    @staticmethod
    def get_value(deal_id, leg_id, sequence_number, message_id, key_):
        """
        Gets the value of a specific key for a specific message in the MessageRecord dictionary
        """
        return MessageRecord.instance.message_records[deal_id][leg_id[:1]][int(sequence_number)][message_id][key_]

    @staticmethod
    def set_value(deal_id, leg_id, sequence_number, message_id, key_, value):
        """
        Sets the value of a specific key for a specific message in the MessageRecord dictionary
        """
        MessageRecord.instance.message_records[deal_id][leg_id[:1]][int(sequence_number)][message_id][key_] = value

    @staticmethod
    def lookup_deal_request_file(message_key):
        """
        Lookup the specific message key in the Trade Record and return the corresponding trade submission file path
        """
        if not message_key:
            return message_key
        dealid_key, legid_key, sequencenumber_key, message_id = MessageRecord.instance._lookup_location(message_key)
        return MessageRecord.instance.message_records[dealid_key][legid_key[:1]][int(sequencenumber_key)][message_id]['message_src']


class FXJSONMessage(object):
    def __init__(self, message, action='StrategySearch'):
        if os.path.isfile(message): # TODO: os.path.join(base_path...
            message = read_file_contents(message)
        self.message = message
        self.action = action
        assertIsNotNone(self.action, msg='FXJSON action cannot be None.')
        self.log = Logger().get_logger()
        self.log.debug(pretty_print_json(message))
        self.product_name = self.get_product_name()
        self.product_type = self.get_product_type()
        self.external_strategy_id = self.get_external_strategy_id()

    @logged()
    def get_value(self, path):
        """
        Returns the value of path from the API response dictionary
        """
        return get_value_from_json(json_repr=self.message, lookup=path)

    @logged()
    def get_value_for_leg(self, path, leg, default=None):
        """
        Returns the value of path for the specified leg from the API response dictionary
        """
        if 'data/list/deal/list/leg/list/' in path:
            # Get correct leg section from json
            py_section = self._get_all_leg_info(leg)
            path = path.replace('data/list/deal/list/leg/list/', '')
            return get_value_from_json(json_repr=get_json_repr(py_section), lookup=path)
        else:
            return self.get_value(path)

    @logged()
    def get_product_name(self, leg='1'):
        """
        Returns the product name from the API response dictionary
        """
        if self.action == 'StrategySearch':
            leg_info = self._get_all_leg_info(leg)
            return leg_info['instrumentType']
        elif self.action == 'StrategyEvents':
            return self.get_value('data/list/instrument')
        elif self.action in ['TradeInformation', 'TradeSummaryResponse', 'TradeDetailsResponse']:
            return 'FXOption'
        else:
            raise AutoAssertionError(self.action, None, msg='Unsupported value for action')

    @logged()
    def get_product_type(self):
        """
        Returns the product type from the API response dictionary
        """
        try:
            if self.action == 'StrategySearch':
                product_type= self.get_value('data/list/deal/list/leg/list/legSubProductType')
                if product_type =='<<FIELD_VALUE_BLANK>>':
                    #For NDF/NDS Issue get product type from outside of leg info
                    product_type=self.get_value('data/list/deal/list/productType')
                return product_type
            elif self.action == 'TradeDetailsResponse':
                return self.get_value('tradeDetails/list/productName')
            elif self.action == 'TradeSummaryResponse':
                return self.get_value('trades/list/productName')
            elif self.action == 'StrategyEvents':
                return ''
            else:
                raise AutoAssertionError(self.action, None, msg='Unsupported value for action')
        except KeyError:
            return ''

    @logged()
    def get_external_strategy_id(self):
        """
        Returns the external strategy id from the API response dictionary
        """
        if self.action == 'TradeDetailsResponse':
            return self.get_value('tradeDetails/list/tradeReference')
        elif self.action == 'TradeSummaryResponse':
            return self.get_value('trades/list/tradeReference')
        else:
            return self.get_value('data/list/externalStrategyId')

    @logged()
    def get_deal_id(self):
        """
        Returns the dealId value from the API response dictionary
        """
        return self.get_value('data/list/deal/list/dealId')

    @logged()
    def get_number_of_legs(self):
        """
        Returns the totalLegs value from the API response dictionary
        """
        total_legs = self.get_value('data/list/totalLegs')
        if total_legs == '<<FIELD_VALUE_BLANK>>':
            total_legs = 1
        return int(total_legs)

    @logged()
    def get_leg_id_for_leg(self, leg='1'):
        """
        Returns the tradeNo for the specified leg from the API response dictionary
        """
        leg_info = self._get_all_leg_info(leg)
        return leg_info['tradeNo']

    @logged()
    def get_unique_id_from_trade(self):
        """
        Returns the unique id from the API response dictionary
        """
        return self.get_value('data/list/deal/list/leg/list[0]/legUniqueId')

    @logged()
    def get_submission_message_id(self):
        """
        Returns the message id of the submission request
        """
        # Not Implemented
        return False

    @logged()
    def get_sequence_number_for_leg(self, leg='1'):
        """
        Returns the sequenceNumber for the specified leg from the API response dictionary
        """
        leg_info = self._get_all_leg_info(leg)
        return leg_info['sequenceNumber']

    @logged()
    def get_message_id_for_leg(self, leg='1'):
        """
        Returns the messageId for the specified leg from the API response dictionary
        """
        if self.action in ['TradeInformation', 'TradeSummaryResponse']:
            # FXOE doesnt contain messageId's
            return False
        else:
            leg_info = self._get_all_leg_info(leg)
            return leg_info['messageId']

    @logged()
    def get_strategy_id(self):
        """
        Returns the StrategyId from the JSON
        """
        # Not Implemented
        return False

    @logged()
    def _reformat_leg_id(self, leg):
        """
        Reformats specified leg into format for lookup in the API response dictionary
        """
        if not leg:
            return 0
        leg = int(leg[:1])
        return leg - 1

    @logged()
    def _get_all_leg_info(self, leg='1'):
        """
        The order of the Legs in a JSON response is not guaranteed so this gets the correct leg info
        """
        leg = self._reformat_leg_id(leg)
        leg_count = self.get_number_of_legs()
        for leg_index in xrange(0, leg_count):
            leg_info = self.get_value('data/list/deal/list/leg/list[{}]'.format(leg_index))
            if leg_info == '<<FIELD_VALUE_BLANK>>':
                return self.message
            if leg_info['legIndicator'] == leg + 1:
                return leg_info
        raise AutoAssertionError(leg, None, msg='Could not locate required leg info in json response')

    @logged()
    def check_number_of_legs(self, leg):
        """
        Checks that the required leg number exist on trade
        """
        leg = self._reformat_leg_id(leg)
        leg_count = self.get_number_of_legs()
        if leg >= leg_count:
            self.log.info('Cannot get info for Leg{} due to total legs being {}'.format(leg,leg_count))
            return False
        return True        

    def get_message_type(self):
        """
        Not implemented for JSON message
        """
        pass

    def get_status_code(self):
        """
        Not implemented for JSON message
        """
        pass


class MessageChecks(object):
    def __init__(self, message, message_type, checks_file='Determine', parameters=None, community=None,
                 message_record=None, action=None):
        self.log = Logger().get_logger()
        if checks_file is None:
            self.log.info('No check file specified. Exiting early.')
            return
        assertIsNotNone(parameters, msg='Parameters cannot be None')
        self.parameters = parameters
        assertIsNotNone(community, msg='Community cannot be None')
        self.community = community
        assertIsNotNone(message_record, msg='Message Record cannot be None')
        self.message_record = message_record
        self.loaded_request_file = None
        self.action = action

        base_path = self.parameters.get_parameter('BasePath')
        self.checks_base_dir = path_join(base_path, 'SupportFiles', 'FX', 'MessageChecks')
        self.validation_base_dir = path_join(base_path, 'SupportFiles', 'FX', 'MessageValidation')
        self.passed = 0
        self.failed = 0
        self.skipped = 0

        if checks_file == 'Determine' and self.action == 'TradeInformation':
            if get_value_from_json(message, lookup='tradeDetailCount') == 0:
                self.log.info('Check file determination cannot be performed when 0 trades returned.')
                return
        self.load_message(message=message, message_type=message_type)

        self.process_message_checks(checks_file=checks_file)

    def load_message(self, message, message_type):
        """
        Loads the supplied message into an object ready for comparisons
        """
        self.message_src = message
        self.message_type = message_type
        if self.message_type == 'XML':
            self.message = FXXMLMessage(self.message_src)
            self.message.validate_xml_message(self.validation_base_dir)
        elif self.message_type == 'JSON':
            self.message = FXJSONMessage(self.message_src, action=self.action)
        else:
            raise AutoAssertionError(self.message_type, None, msg='Unsupported message type')
        self.parameters.add_parameter('Message_StrategyId', self.message.get_strategy_id())

    @logged()
    def check_legs(self, check):
        """
        Only continue a check if Leg we are interested in is present for trade
        """
        if self.message_type == 'JSON' and not self.message.check_number_of_legs(leg=check['comparisonMessageLeg']):
            # skip processing the check
            return False
        return True

    @logged()
    def load_request(self, check):
        """
        Find the request file from the trade record and loads into object ready for comparisons
        """
        if check['comparisonMessage'] == 'CANNOT_CHECK' and \
                not check['messageCheckCriteria'].startswith('{comparisonMessage}'):
            # no point in trying to load a request file because its not going to be used.
            self.log.info('Not loading request file as comparisonMessage value is CANNOT_CHECK')
            return

        if self.message_type == 'JSON':
            request_file = self.message_record.lookup_deal_request_file(
                self.message.get_message_id_for_leg(leg=check['comparisonMessageLeg']))
        else:
            request_file = self.message_record.lookup_deal_request_file(self.message.get_submission_message_id())

        if not request_file:
            self.log.info('No request file found')
            self.request = None
            return

        if self.loaded_request_file == request_file:
            self.log.info('{r} request file already loaded - not reloading'.format(r=request_file))
        else:
            self.loaded_request_file = request_file
            self.log.info('Using Request file {r} for comparisons'.format(r=request_file))
            self.request = FXXMLMessage(request_file)
            self.parameters.add_parameter('Request_UniqueId', self.request.get_unique_id_from_trade())
            self.parameters.add_parameter('Request_DealId', self.request.get_deal_id_from_trade())
            self.parameters.add_parameter('Request_SequenceNumber', self.request.get_sequence_number())
            self.parameters.add_parameter('Request_StrategyId', self.request.get_strategy_id())
            self.parameters.add_parameter('Request_MessageId', self.request.get_messageId_from_trade())
            self.parameters.add_parameter('Request_LegId', self.request.get_leg_id_from_trade())

    def prepare_message_checks(self, checks_file):
        """
        Gets and prepares all check data
        """
        checks = self.get_message_checks_from_file(checks_file)
        return checks

    def get_message_checks_from_file(self, checks_file='Determine'):
        """
        Returns the contents of the specified file
        """
        result = {}
        if checks_file is None:
            return result
        if checks_file == 'Determine':
            if self.message_type == 'JSON':
                filename = '{a}_comparisons.csv'.format(a=self.action)
            else:
                filename = '{t}_{c}_comparisonXpaths.csv'.format(t=self.message.get_message_type(),
                                                                 c=self.message.get_status_code())

            product_type = self.message.get_product_type()
            if product_type == '<<FIELD_VALUE_BLANK>>':
                product_type = ''

            checks_file = path_join(self.message.get_product_name(), product_type, filename)

        checks_file = path_join(self.checks_base_dir, checks_file)

        assertFileExists(checks_file)

        self.log.info('Reading Message Checks from {}'.format(checks_file))
        checks = csv.DictReader(open(checks_file))

        for row in checks:
            self.check_message_columns(row)
            key = row['key']
            if key in result:
                raise AutoAssertionError(key, None, msg='Duplicate Key in Message Check file {}.'.format(checks_file))
            result[key] = row
        return result

    def check_message_columns(self, check):
        """
        Checks for the existence of specific keys in check dictionary, creating them if they dont exist
        """
        keys_ = ['key', 'messageCheck', 'messageCheckCriteria', 'requestTradeServiceLeg', 'requestTradeService',
                 'comparisonMessage', 'comparisonMessageLeg']
        for key_ in keys_:
            if key_ not in check:
                check[key_] = ''
        # Tidy up existing checks with new column names
        if not check['comparisonMessage'] and check['requestTradeService']:
            check['comparisonMessage'] = check['requestTradeService']
            del check['requestTradeService']
        if not check['comparisonMessageLeg'] and check['requestTradeServiceLeg']:
            check['comparisonMessageLeg'] = check['requestTradeServiceLeg']
            del check['requestTradeServiceLeg']
        if '{requestTradeService}' in check['messageCheckCriteria']:
            check['messageCheckCriteria'] = check['messageCheckCriteria'].replace('{requestTradeService}',
                                                                                  '{comparisonMessage}')

    def update_message_checks(self, check):
        """
        Updates message checks replacing $Param and $Community values etc
        """
        for key, data in check.iteritems():
            data = update_check_with_party_data(data, self.parameters)
            data = self.community.replace_community_parameter(data)
            check[key] = self.parameters.replace_parameter(data)
        return check

    def process_message_checks(self, checks_file):
        """
        processes the message checks triggering a comparison if necessary
        """
        checks = self.prepare_message_checks(checks_file)
        for key_, check in checks.iteritems():
            self.log.info('{k}: Processing Message Check: {c}'.format(k=check['key'], c=check))
            if self.check_legs(check):
                self.load_request(check)
                check = self.update_message_checks(check)
                if self.determine_message_check(check):
                    msg_path, msg_expected = self.split_message_check(check['messageCheck'])
                    if msg_expected != '<<EXPECTED_MISSING>>':
                        # Perform checking of msg_path against expected value
                        self.perform_message_check(check_id=check['key'], msg=self.message, path=msg_path,
                                                   expected=msg_expected, leg=check['comparisonMessageLeg'])

                    if not check['comparisonMessage']:
                        raise AutoAssertionError(check, None, msg='Contents of comparisonMessage column cannot be empty')
                    elif check['comparisonMessage'] == 'CANNOT_CHECK':
                        pass
                    else:
                        if self.request:
                            req_path = check['comparisonMessage']
                            req_expected = self.request.get_value_for_leg(req_path, leg=check['comparisonMessageLeg'])

                            # Perform checking of msg_path against req_path value
                            self.perform_message_check(check_id=check['key'], msg=self.message, path=msg_path,
                                                       expected=req_expected, leg=check['comparisonMessageLeg'])

                else:
                    self.skipped += 1
                    self.log.info('{k}: Skipping Message check as criteria not met: {c}'.format(k=check['key'],
                                                                                                c=check))
            else:
                self.skipped += 1
                self.log.info('{k}: Skipping Message check as requested Leg is not present on the message: {c}'.format(
                    k=check['key'],
                    c=check))

        self.summarise_message_check_results()
        
    @logged()
    def split_message_check(self, message_check, separator='=='):
        """
        Splits the message check string into path and expected by separator character
        """
        separator_count = message_check.count(separator)
        if separator_count <= 1:
            check_path = get_field(message_check, separator, 0)
            check_expected = get_field(message_check, separator, 1, not_found='<<EXPECTED_MISSING>>')
            return check_path, check_expected
        else:
            raise AutoAssertionError(message_check, None, msg='Multiple occurrences of == found.')

    def expected_node_not_found(self, expected):
        """

        """
        supported_values = [['<<NODE_SHOULD_NOT_EXIST>>',  True],
                            ['<<SKIP_IF_NODE_NOT_FOUND>>', False]]
        for text_, return_ in supported_values:
            if expected == text_:
                return return_
        raise AutoAssertionError(expected, None,
                                 msg='Unsupported value for expected result of get_value.')

    def determine_message_check(self, check):
        """
        Process the CheckCriteria column data in order to determine whether to process with the check or not
        """
        if check.get('messageCheckCriteria', ''):
            for single_check in check['messageCheckCriteria'].split('#'):
                check_path = ''
                criteria_result = True
                try:
                    # Test the check criteria
                    if not self.message.check_number_of_legs(leg=check['comparisonMessageLeg']):
                        # If required leg id is not present in message then skip this check
                        expected = check['comparisonMessageLeg']
                        actual = self.message.get_number_of_legs()
                    elif single_check.startswith('{messageCheck}'):
                        # If criteria is to be applied to the source message
                        check_path, expected = self.split_message_check(single_check[len('{messageCheck}'):])
                        actual = self.message.get_value_for_leg(check_path, leg=check['comparisonMessageLeg'])
                    elif single_check.startswith('{comparisonMessage}'):
                        # If criteria is to be applied to the request message
                        check_path, expected = self.split_message_check(single_check[len('{comparisonMessage}'):])
                        actual = self.request.get_value_for_leg(check_path, leg=check['comparisonMessageLeg'])
                    else:
                        raise AutoAssertionError(single_check, None,
                                                 msg='messageCheckCriteria does not include known prefix')

                    criteria_result = self.compare_values(expected, actual)

                except NodeDoesNotExist:
                    # If get_value raises a NodeDoesNotExist exception compare it to supported expected results.
                    criteria_result = self.expected_node_not_found(expected)
                    actual = '<<NODE_NOT_FOUND>>'

                finally:
                    # Log the result
                    criteria_result = 'Pass' if criteria_result else 'Fail'
                    msg = '{k}: Message Criteria: Result[{r}] Key[{k}] Path[{p}] Expected[{e}] Actual[{a}]'
                    self.log.info(msg.format(
                        r=criteria_result,
                        k=check['key'],
                        p=check_path,
                        e=expected,
                        a=actual))
                    if criteria_result == 'Fail':
                        return False
        return True

    def reformat_value(self, value):
        """
        Reformats types ready for comparison
        """
        if isinstance(value, float):
            # if value is of type float then standardise format
            return '{0:.6f}'.format(float(value))
        value = str(value)

        if value.lower() in ['true', 'false']:
            # if value is boolean in text then convert to true boolean
            return convert_str_to_bool(value)

        try:
            # if value can be interpreted as a float then convert to float
            return '{0:.6f}'.format(float(value))
        except ValueError:
            return value

    def compare_values(self, expected, actual):
        """
        Returns the result of a comparison between expected and actual
        """
        return True if self.reformat_value(expected) == self.reformat_value(actual) else False

    def perform_message_check(self, check_id=None, msg=None, path=None, expected=None, leg='1'):
        """
        Performs the comparison of actual to expected, logging the result
        """
        actual = msg.get_value_for_leg(path, leg=leg)
        result = self.compare_values(expected, actual)
        if result:
            result = 'Pass'
            self.passed += 1
        else:
            result = 'Fail'
            self.failed += 1

        self.log.info('{k}: Message Checks: Result[{r}] Key[{k}] Path[{p}] Expected[{e}] Actual[{a}]'.format(
            r=result,
            k=check_id,
            p=path,
            e=expected,
            a=actual))

    def summarise_message_check_results(self):
        """
        Produces a summary of the check results
        """
        self.log.info('Message Check Summary: [{t}]Total [{p}]Passed [{f}]Failed [{s}]Skipped'.format(
            t=self.passed + self.failed + self.skipped,
            p=self.passed,
            f=self.failed,
            s=self.skipped
        ))
        if self.failed > 0:
            raise AutoAssertionError('Message Checks reported {f} failures'.format(f=self.failed), None, None)
