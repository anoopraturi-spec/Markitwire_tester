__author__ = 'Stephen.Swannell'

import csv
import os
import glob

from core.test_user import TestUser
from core.logs import Logger, logged
from core.msxml import XML
from core.utils import (path_join, assertEqual, read_file_into_list, AutoAssertionError, assertIsNotNone,
                        get_todays_datetime, format_datetime, creation_timestamp, assertInList)

from fx_mq import FXQueue
from fx_xml_message import FXXMLMessage, MessageChecks
from fx_service import assertFXBAOnly, assertFXOEOnly, assertFIXOnly
from fx_party import set_data_for_party, get_data_from_party

false = False
true = True


class FXMQInterface(TestUser):
    """
    User class for a user with app type as MQ
    """
    def __init__(self, user, community, products, parameters, message_record):
        """
        Initialisation method
        """
        self.log = Logger().get_logger()
        self.message_record = message_record
        super(FXMQInterface, self).__init__(user, community)
        self.community = community
        self.products = products
        self.parameters = parameters
        self.base_path = self.parameters.get_parameter('BasePath')
        self._add_paths_to_parameters()

    def __repr__(self):
        """
        Representation of class instance
        """
        name = self.__class__.__name__
        # TODO: Fix this function to show relevant info
        username = '' #self.community.get_property_of_user(self.user, 'UserName')

        return '<{name} {alias} {username} at {address}>'.format(name=name,
                                                                 alias='', #self.user,
                                                                 username=username,
                                                                 address=hex(id(self)))

    @logged()
    def Login(self, User, RequestSection=None, ResponseSection=None):
        """
        This function can perform any extra user initialisation required.
        Login itself is not necessary for an MQ User although we may want to check the state of queues here
        or perform a Server ping to check state of server.
        """
        self._initialise_queues(RequestSection, ResponseSection)

    @logged()
    def Logout(self, User):
        """
        Placeholder function. No actions currently performed.
        """
        pass


    @logged()
    def SubmitFIXfile(self, User, FixMessage):

        assertFIXOnly(self.parameters)
        self.log.info('Submitting FIX message {b} from the user = {a}'.format(a=User, b=FixMessage))

        self._check_queues_configured()

        self.request_queue.submit_fix_file_to_queue(fix_msg=FixMessage)



    @logged()
    def SubmitNewBrokeredDeal(self, User, ReAddressDataFile, Scenario='Default', UpdateData=None):
        """
        Update the Trade Data file and submit it over MQ
        """
        assertFXBAOnly(self.parameters)

        self._check_queues_configured()

        trade_xml = self._readdress_trade(self.parameters.get_parameter('DealData'),
                                          ReAddressDataFile, Scenario)

        message = FXXMLMessage(trade_xml)

        unique_id = message.update_trade_with_unique_id()

        if message.is_trade_first_leg():
            self.parameters.add_parameter('DealId', unique_id)
            self.parameters.add_parameter('DealId2', '')
        else:
            message.update_trade_with_deal_id(self.parameters.get_parameter('DealId'))

        if UpdateData is not None:
            self._update_xml(message, UpdateData)

        self.log.info('Submitting trade with unique Id: {unique}'.format(unique=unique_id))
        message.write_message_to_file(self.parameters.get_parameter('SubmissionMessages'))

        self._add_message_to_request_queue(message.print_xml())

        return unique_id

    @logged()
    def ReSubmitBrokeredDeal(self, User, DealId, SequenceNumber='1', UpdateData=None):
        """
        Modifies an existing brokered deal and resubmits
        """
        assertFXBAOnly(self.parameters)

        file_pattern = os.path.join(
            self.parameters.get_parameter('MQRequestMessages'),
            '{deal_id}_{sequence_number}_requestTradeService.xml'.format(deal_id=DealId,
                                                                         sequence_number=SequenceNumber))
        matches = self._get_files_matching_pattern(file_pattern)[0]
        self.log.info('{}'.format(matches))

        message = FXXMLMessage(matches)

        message.update_to_next_sequence_number()

        unique_id = message.update_trade_with_unique_id()

        if UpdateData is not None:
            self._update_xml(message, UpdateData)

        message.write_message_to_file(self.parameters.get_parameter('SubmissionMessages'))

        self._add_message_to_request_queue(message.print_xml())

        return unique_id

    @logged()
    def CancelBrokeredDeal(self, User, DealId, SequenceNumber='1'):
        """
        Cancels an existing Brokered Deal
        """
        assertFXBAOnly(self.parameters)

        file_pattern = os.path.join(
            self.parameters.get_parameter('MQRequestMessages'),
            '{deal_id}_{sequence_number}_requestTradeService.xml'.format(deal_id=DealId,
                                                                         sequence_number=SequenceNumber))
        match = self._get_files_matching_pattern(file_pattern)[0]
        self.log.info('{}'.format(match))

        message = FXXMLMessage(match)

        message.update_to_next_sequence_number()

        message.update_trade_with_messageId()

        message.set_action(action='Cancel')

        message.write_message_to_file(self.parameters.get_parameter('SubmissionMessages'))

        self._add_message_to_request_queue(message.print_xml())

        return DealId

    @logged()
    def CheckResponse(self, User, DealId, Party='*', SequenceNumber='1', MessageType='*', StatusCode='*',
                      CheckData=None, ReturnXPath=None):
        """
        Using the supplied details attempt to find an MQ Response that matches
        """
        return self._find_required_response_message(deal_id=DealId, party=Party, sequence_number=SequenceNumber,
                                                    message_type=MessageType, status_code=StatusCode,
                                                    check_data=CheckData, return_field=ReturnXPath)

    @logged()
    def CheckNoResponse(self, User, DealId, Party='*', SequenceNumber='1', MessageType='*', StatusCode='*'):
        """
        Using the supplied details attempt to not find an MQ Response that matches
        """
        found = self._find_required_response_message(deal_id=DealId, party=Party, sequence_number=SequenceNumber,
                                                     message_type=MessageType, status_code=StatusCode,
                                                     raise_not_found=False)
        if found:
            raise AutoAssertionError(found, None, msg='Found an unexpected response file.')

    @logged()
    def SubmitNOEAckMessage(self, User, DealId, Party='*', CheckData=None):
        """
        Finds the required NOE message then transforms it in to an NOEAck message and submits it
        """
        assertFXBAOnly(self.parameters)

        # 1. Find NOE Message
        noe_file = self._find_required_response_message(deal_id=DealId, party=Party,
                                                        message_type='executionNotification')
        assertEqual(len(noe_file), 1, 'Expected to only find a single NOE message')

        # 2. Transform it
        noe_message = FXXMLMessage(noe_file[0])
        transform_file = path_join(self.parameters.get_parameter('BasePath'), 'SupportFiles', 'FX', 'MessageValidation',
                                   'Dealers', 'NOE2NOEAck.xsl')
        noeack = noe_message.transform_xml(transform_file)

        noeack_message = FXXMLMessage(noeack)
        noeack_message.write_message_to_file(self.parameters.get_parameter('SubmissionMessages'))
        # Perform checks on NOE Ack generated
        self._process_checks(noeack, checks_file=CheckData)

        # 3. Submit NOE Ack
        self._add_message_to_request_queue(noeack_message.print_xml())

    @logged()
    def SubmitUnconfirmedDeal(self, User, SubmittingParty, BuyerLE, BuyerDSMatchName, SellerLE, SellerDSMatchName,
                              CustodianLE, CustodianDSMatchName, CheckData=None, ExerciseStyle='European',
                              CutDetails=None, CurrencyDetails=None):
        """
        Updates the xml from parameter DealData in order to submit an Unconfirmed deal via MQ
        """
        assertFXOEOnly(self.parameters)

        trade_xml = self.parameters.get_parameter("DealData")

        message = FXXMLMessage(trade_xml)

        message = self._readdress_trade_message(message, submitting_party=SubmittingParty, buyer_le=BuyerLE,
                                                buyer_dsmatchname=BuyerDSMatchName, seller_le=SellerLE,
                                                seller_dsmatchname=SellerDSMatchName, custodian_le=CustodianLE,
                                                custodian_dsmatchname=CustodianDSMatchName)

        unique_id = message.update_trade_with_unique_id()
        self.parameters.add_parameter('Unconfirmed_UniqueId', unique_id)
        set_data_for_party(self.parameters.get_parameter('__Buyer'), 'trade_ref_nbr', unique_id)
        set_data_for_party(self.parameters.get_parameter('__Buyer'), 'deal_id', unique_id)
        set_data_for_party(self.parameters.get_parameter('__Seller'), 'trade_ref_nbr', unique_id[::-1])
        set_data_for_party(self.parameters.get_parameter('__Seller'), 'deal_id', unique_id)
        # TODO: Remove eventually
        self.parameters.add_parameter('Seller_TradeRefNbr', unique_id[::-1])
        self.parameters.add_parameter('Buyer_TradeRefNbr', unique_id)

        message.set_status('Unconfirmed')

        put_currency, call_currency, premium_currency = message.get_currency_details(currency_details=CurrencyDetails)

        message.set_putcall_details('putamount', message.generate_unique_notional(), put_currency)
        message.set_putcall_details('callamount', message.generate_unique_notional(), call_currency)

        if message.has_node('//fpml:fxOption/fpml:premium'):
            message.set_premium_details(currency=premium_currency)

        message.set_exercise_details(style=ExerciseStyle, cut_details=CutDetails)

        self.log.info('Submitting trade with unique Id: {unique}'.format(unique=unique_id))
        unconfirmed_file = message.write_message_to_file(self.parameters.get_parameter('SubmissionMessages'))
        self.parameters.add_parameter('UnconfirmedTrade', unconfirmed_file)

        self._process_checks(unconfirmed_file, CheckData)

        self._add_message_to_request_queue(message.print_xml())

        return unique_id

    @logged()
    def SubmitAllegedDeal(self, User, DealId='*', SequenceNumber=1, CheckData=None):
        """
        Updates the xml from unconfirmed submission for supplied DealId in order to submit an Alleged deal via MQ
        """
        assertFXOEOnly(self.parameters)

        # Find unconfirmed submission file
        file_pattern = os.path.join(
            self.parameters.get_parameter('MQRequestMessages'),
            '{deal_id}_{sequence_number}_*_confirmationStatus_Unconfirmed.xml'.format(deal_id=DealId,
                                                                                      sequence_number=SequenceNumber))
        match = self._get_files_matching_pattern(file_pattern)[0]
        self.log.info('Using Unconfirmed file: {}'.format(match))

        message = FXXMLMessage(match)

        message.xml_replace('assertedEvent', 'allegedEvent')

        message.set_status('Alleged')

        custodian_le_mservid = message.get_value('//fpml:header/fpml:sendTo')
        message.set_sendTo('CounterpartyID', custodian_le_mservid)

        self.log.info('Submitting trade with unique Id: {unique}'.format(unique=DealId))
        alleged_file = message.write_message_to_file(self.parameters.get_parameter('SubmissionMessages'))
        self.parameters.add_parameter('AllegedTrade', alleged_file)

        self._process_checks(alleged_file, CheckData)

        self._add_message_to_request_queue(message.print_xml())

        return DealId

    @logged()
    def SubmitConfirmedMessagesFromUnconfirmed(self, User, DealId='*', SequenceNumber=1, MatchId=None, CheckData=None):
        """
        Updates the xml from unconfirmed submission for supplied DealId with data from the alleged deal
        in order to submit a confirmed deal via MQ
        """
        assertFXOEOnly(self.parameters)

        match_id = self.SubmitSellerConfirmedMessage(User=User, DealId=DealId, SequenceNumber=SequenceNumber,
                                                     MatchId=MatchId)
        self.SubmitBuyerConfirmedMessage(User=User, DealId=DealId, SequenceNumber=SequenceNumber, MatchId=match_id,
                                         CheckData=CheckData)
        self.parameters.add_parameter('Trade_MatchId', match_id)
        return match_id

    @logged()
    def construct_confirmed_deal_message(self, deal_id, sequence_number, match_id=None, party_role=''):
        """
        Construct a confirmed message for deal from the unconfirmed message for
        either buyer or seller
        """
        assertFXOEOnly(self.parameters)
        assertInList(party_role.lower(), ['buyer', 'seller'], msg='party_role must be a valid value.')

        # Find unconfirmed submission file
        file_pattern = os.path.join(
            self.parameters.get_parameter('MQRequestMessages'),
            '{i}_{s}_*_confirmationStatus_Unconfirmed.xml'.format(i=deal_id,
                                                                  s=sequence_number))
        unconfirmed_match = self._get_files_matching_pattern(file_pattern)[0]
        self.log.info('Using Unconfirmed file: {}'.format(unconfirmed_match))

        deal_xml = FXXMLMessage(unconfirmed_match)
        proposed_fragment = deal_xml.get_fragment('assertedEvent')
        proposed_fragment = proposed_fragment.replace('assertedEvent', 'proposedMatch')

        match_id = deal_xml.generate_match_id(match_id)
        set_data_for_party(self.parameters.get_parameter('__Buyer'), 'match_id', match_id)
        set_data_for_party(self.parameters.get_parameter('__Seller'), 'match_id', match_id)

        # Add proposed fragment into xml
        deal_xml.import_fragment_after('//fpml:assertedEvent', proposed_fragment)

        confirmed_timestamp = creation_timestamp()
        # Work out party info
        if party_role == 'seller':
            # Update assertEvent section with details of Seller
            assertedEvent_party = self.parameters.get_parameter('__Seller')
            confirmed_asserted_fragment = self.construct_confirmed_timestamp_fragment(party_role='Seller',
                                                                                      timestamp=confirmed_timestamp)
            # Update proposedMatch section with details of Buyer
            proposedMatch_party = self.parameters.get_parameter('__Buyer')
            confirmed_proposed_fragment = self.construct_confirmed_timestamp_fragment(party_role='Buyer',
                                                                                      timestamp=confirmed_timestamp)
        else:
            # Update assertEvent section with details of Buyer
            assertedEvent_party = self.parameters.get_parameter('__Buyer')
            confirmed_asserted_fragment = self.construct_confirmed_timestamp_fragment(party_role='Buyer',
                                                                                      timestamp=confirmed_timestamp)
            # Update proposedMatch section with details of Seller
            proposedMatch_party = self.parameters.get_parameter('__Seller')
            confirmed_proposed_fragment = self.construct_confirmed_timestamp_fragment(party_role='Seller',
                                                                                      timestamp=confirmed_timestamp)

        # Now update assertedEvent fragment
        fragments = [['assertedEvent', assertedEvent_party],
                     ['proposedMatch', proposedMatch_party]]
        common_path = 'fpml:trade/fpml:tradeHeader/fpml:partyTradeIdentifier'
        match_fragment = '<tradeId tradeIdScheme="MatchID">{}</tradeId>'.format(match_id)

        for parent_tag, party_info in fragments:
            # Update partyReference
            deal_xml.set_attribute('//fpml:{pt}/{cp}/fpml:partyReference'.format(pt=parent_tag,
                                                                                 cp=common_path),
                                   'href', get_data_from_party(party_info, 'le_mservid'))

            # Update Trade_Ref_Nbr
            deal_xml.set_value('//fpml:{pt}/{cp}/fpml:tradeId[@tradeIdScheme="TradeRefNbr"]'.format(pt=parent_tag,
                                                                                                    cp=common_path),
                               get_data_from_party(party_info, 'trade_ref_nbr'))

            # Insert Match Id
            deal_xml.import_fragment_after('//fpml:{pt}/{cp}/fpml:tradeId[@tradeIdScheme="TradeRefNbr"]'.format(
                pt=parent_tag,
                cp=common_path), match_fragment)

        # Updates message with confirmed timestamp fragment
        deal_xml.import_fragment_after('//fpml:assertedEvent/fpml:trade/fpml:tradeHeader/fpml:partyTradeIdentifier',
                                       confirmed_asserted_fragment)
        deal_xml.import_fragment_after('//fpml:proposedMatch/fpml:trade/fpml:tradeHeader/fpml:partyTradeIdentifier',
                                       confirmed_proposed_fragment)

        # Update creationTimestamp tag with real-time value
        deal_xml.set_value('//fpml:header/fpml:creationTimestamp', creation_timestamp())

        deal_xml.set_status('Confirmed')
        return deal_xml

    @logged()
    def SubmitSellerConfirmedMessage(self, User, DealId='*', SequenceNumber=1, MatchId=None, CheckData=None):
        """
        Updates the xml from unconfirmed submission for supplied DealId with data from the alleged deal
        in order to submit a confirmed deal via MQ
        """
        assertFXOEOnly(self.parameters)

        confirmed_xml = self.construct_confirmed_deal_message(deal_id=DealId, sequence_number=SequenceNumber,
                                                              match_id=MatchId, party_role='seller')

        match_id = confirmed_xml.get_match_id_from_trade()

        # Save it file
        confirmed_file = confirmed_xml.write_message_to_file(self.parameters.get_parameter('SubmissionMessages'))
        self.parameters.add_parameter('ConfirmedTrade-Seller', confirmed_file)

        self._process_checks(confirmed_file, CheckData)

        # Submit to queue
        self._add_message_to_request_queue(confirmed_xml.print_xml())

        return match_id

    @logged()
    def SubmitBuyerConfirmedMessage(self, User, DealId='*', SequenceNumber=1, MatchId=None, CheckData=None):
        """
        Updates the xml from unconfirmed submission for supplied DealId with data from the alleged deal
        in order to submit a confirmed deal via MQ
        """
        assertFXOEOnly(self.parameters)

        confirmed_xml = self.construct_confirmed_deal_message(deal_id=DealId, sequence_number=SequenceNumber,
                                                              match_id=MatchId, party_role='buyer')

        match_id = confirmed_xml.get_match_id_from_trade()

        # Save it file
        confirmed_file = confirmed_xml.write_message_to_file(self.parameters.get_parameter('SubmissionMessages'))
        self.parameters.add_parameter('ConfirmedTrade-Buyer', confirmed_file)

        self._process_checks(confirmed_file, checks_file=CheckData)

        # Submit to queue
        self._add_message_to_request_queue(confirmed_xml.print_xml())

        return match_id

    @logged()
    def SubmitUnconfirmedExercise(self, User, TradeRefId, SubmittingParty, BuyerLE=None, BuyerDSMatchName=None,
                                  SellerLE=None, SellerDSMatchName=None, CustodianLE=None, CustodianDSMatchName=None,
                                  CheckData=None, Partial=None, MatchId=None):
        """
        Updates the xml from default Exercise XML in order to submit an unconfirmed Exercise event message via MQ
        """
        assertFXOEOnly(self.parameters)

        exercise_xml = self.construct_unconfirmed_exercise_message(submitting_party=SubmittingParty,
                                                                   buyer_le=BuyerLE,
                                                                   buyer_dsmatchname=BuyerDSMatchName,
                                                                   seller_le=SellerLE,
                                                                   seller_dsmatchname=SellerDSMatchName,
                                                                   custodian_le=CustodianLE,
                                                                   custodian_dsmatchname=CustodianDSMatchName,
                                                                   partial_exercise=Partial,
                                                                   deal_id=TradeRefId)

        exercise_uniqueid = self.parameters.get_parameter('Exercise_UniqueId')
        self.log.info('Submitting trade with unique Id: {unique}'.format(unique=exercise_uniqueid))
        unconfirmed_file = exercise_xml.write_message_to_file(self.parameters.get_parameter('SubmissionMessages'))
        self.parameters.add_parameter('UnconfirmedExercise', unconfirmed_file)

        self._process_checks(unconfirmed_file, CheckData)

        self._add_message_to_request_queue(exercise_xml.print_xml())

        return exercise_uniqueid

    @logged()
    def SubmitAllegedExercise(self, User, UnconfirmedExerciseId, SequenceNumber='1', CheckData=None):
        """
        Updates the xml from unconfirmed Exercise XML in order to submit an alleged Exercise event message via MQ
        """
        assertFXOEOnly(self.parameters)

        exercise_xml = self.construct_alleged_event_message(unconfirmed_event_id=UnconfirmedExerciseId,
                                                            sequence_number=SequenceNumber)

        self.log.info('Submitting trade with unique Id: {unique}'.format(unique=UnconfirmedExerciseId))
        alleged_file = exercise_xml.write_message_to_file(self.parameters.get_parameter('SubmissionMessages'))
        self.parameters.add_parameter('AllegedExercise', alleged_file)

        self._process_checks(alleged_file, CheckData)

        self._add_message_to_request_queue(exercise_xml.print_xml())

        return UnconfirmedExerciseId

    @logged()
    def SubmitConfirmedExercise(self, User, UnconfirmedExerciseId='*', SequenceNumber=1, CheckData=None):
        """
        Updates the xml from unconfirmed exercise submission for supplied DealId with data from the alleged deal
        in order to submit a confirmed deal via MQ
        """
        assertFXOEOnly(self.parameters)

        match_id = self.SubmitSellerExerciseConfirmedMessage(User=User, UnconfirmedExerciseId=UnconfirmedExerciseId,
                                                             SequenceNumber=SequenceNumber)
        self.SubmitBuyerExerciseConfirmedMessage(User=User, UnconfirmedExerciseId=UnconfirmedExerciseId,
                                                 SequenceNumber=SequenceNumber, CheckData=CheckData)
        return match_id

    @logged()
    def SubmitSellerExerciseConfirmedMessage(self, User, UnconfirmedExerciseId='*', SequenceNumber=1, CheckData=None):
        """
        Updates the xml from exercise unconfirmed submission for supplied DealId with data from the alleged deal
        in order to submit a confirmed deal via MQ
        """
        assertFXOEOnly(self.parameters)

        confirmed_xml = self.construct_confirmed_exercise_message(unconfirmed_event_id=UnconfirmedExerciseId,
                                                                  sequence_number=SequenceNumber, party_role='seller')

        # Save it to file
        self.log.info('Submitting trade with match Id: {match}'.format(match=UnconfirmedExerciseId))
        confirmed_file = confirmed_xml.write_message_to_file(self.parameters.get_parameter('SubmissionMessages'))
        self.parameters.add_parameter('ConfirmedExercise-Seller', confirmed_file)

        self._process_checks(confirmed_file, CheckData)

        # Submit to queue
        self._add_message_to_request_queue(confirmed_xml.print_xml())

        return UnconfirmedExerciseId

    @logged()
    def SubmitBuyerExerciseConfirmedMessage(self, User, UnconfirmedExerciseId='*', SequenceNumber=1, CheckData=None):
        """
        Updates the xml from unconfirmed submission for supplied DealId with data from the alleged deal
        in order to submit a confirmed deal via MQ
        """
        assertFXOEOnly(self.parameters)

        confirmed_xml = self.construct_confirmed_exercise_message(unconfirmed_event_id=UnconfirmedExerciseId,
                                                                  sequence_number=SequenceNumber, party_role='buyer')

        # Save it to file
        self.log.info('Submitting trade with match Id: {match}'.format(match=UnconfirmedExerciseId))
        confirmed_file = confirmed_xml.write_message_to_file(self.parameters.get_parameter('SubmissionMessages'))
        self.parameters.add_parameter('ConfirmedExercise-Buyer', confirmed_file)

        self._process_checks(confirmed_file, checks_file=CheckData)

        # Submit to queue
        self._add_message_to_request_queue(confirmed_xml.print_xml())

        return UnconfirmedExerciseId

    @logged()
    def SubmitSellerExerciseMismatchMessage(self, User, UnconfirmedExerciseId='*', SequenceNumber=1, CheckData=None,
                                            Supplement=None):
        """
        Updates the xml from exercise unconfirmed submission for supplied DealId with data from the alleged deal
        in order to submit a mismatch message via MQ
        """
        assertFXOEOnly(self.parameters)

        mismatch_xml = self.construct_mismatch_event_message(unconfirmed_event_id=UnconfirmedExerciseId,
                                                             sequence_number=SequenceNumber, party_role='seller',
                                                             supplement=Supplement)

        # Save it to file
        self.log.info('Submitting trade with match Id: {match}'.format(match=UnconfirmedExerciseId))
        confirmed_file = mismatch_xml.write_message_to_file(self.parameters.get_parameter('SubmissionMessages'))
        self.parameters.add_parameter('MismatchExercise-Seller', confirmed_file)

        self._process_checks(confirmed_file, CheckData)

        # Submit to queue
        self._add_message_to_request_queue(mismatch_xml.print_xml())

        return UnconfirmedExerciseId

    @logged()
    def SubmitBuyerExerciseMismatchMessage(self, User, UnconfirmedExerciseId='*', SequenceNumber=1, CheckData=None,
                                           Supplement=None):
        """
        Updates the xml from unconfirmed submission for supplied DealId with data from the alleged deal
        in order to submit a mismatch message via MQ
        """
        assertFXOEOnly(self.parameters)

        mismatch_xml = self.construct_mismatch_event_message(unconfirmed_event_id=UnconfirmedExerciseId,
                                                             sequence_number=SequenceNumber, party_role='buyer',
                                                             supplement=Supplement)

        # Save it to file
        self.log.info('Submitting trade with match Id: {match}'.format(match=UnconfirmedExerciseId))
        confirmed_file = mismatch_xml.write_message_to_file(self.parameters.get_parameter('SubmissionMessages'))
        self.parameters.add_parameter('MismatchExercise-Buyer', confirmed_file)

        self._process_checks(confirmed_file, checks_file=CheckData)

        # Submit to queue
        self._add_message_to_request_queue(mismatch_xml.print_xml())

        return UnconfirmedExerciseId

    @logged()
    def SubmitUnconfirmedExpiry(self, User, TradeRefId, SubmittingParty, MatchId=None, BuyerLE=None,
                                BuyerDSMatchName=None, SellerLE=None, SellerDSMatchName=None,
                                CustodianLE=None, CustodianDSMatchName=None, CheckData=None):
        """
        Updates the xml from default Expiry XML in order to submit an unconfirmed Expiry event message via MQ
        """
        assertFXOEOnly(self.parameters)
        #TODO: Remove MatchId from function parameters
        expiry_xml = self.construct_unconfirmed_expiry_message(submitting_party=SubmittingParty,
                                                               buyer_le=BuyerLE,
                                                               buyer_dsmatchname=BuyerDSMatchName,
                                                               seller_le=SellerLE,
                                                               seller_dsmatchname=SellerDSMatchName,
                                                               custodian_le=CustodianLE,
                                                               custodian_dsmatchname=CustodianDSMatchName)

        expiry_uniqueid = self.parameters.get_parameter('Expiry_UniqueId')
        self.log.info('Submitting trade with unique Id: {unique}'.format(unique=expiry_uniqueid))
        unconfirmed_file = expiry_xml.write_message_to_file(self.parameters.get_parameter('SubmissionMessages'))
        self.parameters.add_parameter('UnconfirmedExpiry', unconfirmed_file)

        self._process_checks(unconfirmed_file, CheckData)

        self._add_message_to_request_queue(expiry_xml.print_xml())

        return expiry_uniqueid

    @logged()
    def SubmitAllegedExpiry(self, User, UnconfirmedExpiryId, SequenceNumber='1', CheckData=None):
        """
        Updates the xml from unconfirmed Expiry XML in order to submit an alleged Expiry event message via MQ
        """
        assertFXOEOnly(self.parameters)

        expiry_xml = self.construct_alleged_event_message(unconfirmed_event_id=UnconfirmedExpiryId,
                                                          sequence_number=SequenceNumber)

        self.log.info('Submitting trade with unique Id: {unique}'.format(unique=UnconfirmedExpiryId))
        alleged_file = expiry_xml.write_message_to_file(self.parameters.get_parameter('SubmissionMessages'))
        self.parameters.add_parameter('AllegedExpiry', alleged_file)

        self._process_checks(alleged_file, CheckData)

        self._add_message_to_request_queue(expiry_xml.print_xml())

        return UnconfirmedExpiryId

    @logged()
    def SubmitConfirmedExpiry(self, User, UnconfirmedExpiryId='*', SequenceNumber=1, CheckData=None):
        """
        Updates the xml from unconfirmed expiry submission for supplied DealId with data from the alleged deal
        in order to submit a confirmed deal via MQ
        """
        assertFXOEOnly(self.parameters)

        match_id = self.SubmitSellerExpiryConfirmedMessage(User=User, UnconfirmedExpiryId=UnconfirmedExpiryId,
                                                           SequenceNumber=SequenceNumber)
        self.SubmitBuyerExpiryConfirmedMessage(User=User, UnconfirmedExpiryId=UnconfirmedExpiryId,
                                               SequenceNumber=SequenceNumber, CheckData=CheckData)
        return match_id

    @logged()
    def SubmitSellerExpiryConfirmedMessage(self, User, UnconfirmedExpiryId='*', SequenceNumber=1, CheckData=None):
        """
        Updates the xml from expiry unconfirmed submission for supplied DealId with data from the alleged deal
        in order to submit a confirmed deal via MQ
        """
        assertFXOEOnly(self.parameters)

        confirmed_xml = self.construct_confirmed_expiry_message(unconfirmed_event_id=UnconfirmedExpiryId,
                                                                sequence_number=SequenceNumber, party_role='seller')

        # Save it to file
        self.log.info('Submitting trade with match Id: {match}'.format(match=UnconfirmedExpiryId))
        confirmed_file = confirmed_xml.write_message_to_file(self.parameters.get_parameter('SubmissionMessages'))
        self.parameters.add_parameter('ConfirmedExpiry-Seller', confirmed_file)

        self._process_checks(confirmed_file, CheckData)

        # Submit to queue
        self._add_message_to_request_queue(confirmed_xml.print_xml())

        return UnconfirmedExpiryId

    @logged()
    def SubmitBuyerExpiryConfirmedMessage(self, User, UnconfirmedExpiryId='*', SequenceNumber=1, CheckData=None):
        """
        Updates the xml from unconfirmed submission for supplied DealId with data from the alleged deal
        in order to submit a confirmed deal via MQ
        File 5.xml
        """
        assertFXOEOnly(self.parameters)

        confirmed_xml = self.construct_confirmed_expiry_message(unconfirmed_event_id=UnconfirmedExpiryId,
                                                                sequence_number=SequenceNumber, party_role='buyer')

        # Save it to file
        self.log.info('Submitting trade with match Id: {match}'.format(match=UnconfirmedExpiryId))
        confirmed_file = confirmed_xml.write_message_to_file(self.parameters.get_parameter('SubmissionMessages'))
        self.parameters.add_parameter('ConfirmedExpiry-Buyer', confirmed_file)

        self._process_checks(confirmed_file, checks_file=CheckData)

        # Submit to queue
        self._add_message_to_request_queue(confirmed_xml.print_xml())

        return UnconfirmedExpiryId

    @logged()
    def SubmitExpiryCancelledMessage(self, User, SendTo, UnconfirmedExpiryId='*', CheckData=None):
        """
        Prepares an Expiry Cancelled XML message and submits it to MQ
        """
        assertFXOEOnly(self.parameters)

        # 1. Use Mismatch message
        cancel_xml = FXXMLMessage(self.parameters.get_parameter('MismatchExercise-Seller'))

        # 2. remove unwanted parts
        expiry_fragment = cancel_xml.get_fragment('optionExpiry', add_tag=True)
        expiry_fragment = '<assertedEvent>{}</assertedEvent>'.format(expiry_fragment)
        cancel_xml.remove_node('//fpml:assertedEvent')
        cancel_xml.remove_node('//fpml:proposedMatch')
        cancel_xml.import_fragment_after('//fpml:status', expiry_fragment)

        # 3. set status
        cancel_xml.set_status('Cancelled')

        # 4 . update creationTimestamp tag with real-time value
        cancel_xml.set_value('//fpml:header/fpml:creationTimestamp', creation_timestamp())

        # 5. submit
        self.log.info('Submitting trade with unique Id: {unique}'.format(unique=UnconfirmedExpiryId))
        cancel_file = cancel_xml.write_message_to_file(self.parameters.get_parameter('SubmissionMessages'))
        self.parameters.add_parameter('ExpiryCancelled', cancel_file)

        self._process_checks(cancel_file, CheckData)

        self._add_message_to_request_queue(cancel_xml.print_xml())

        return UnconfirmedExpiryId

    @logged()
    def SubmitExpiryCancelAllegedMessage(self, User, SendTo, UnconfirmedExpiryId='*', CheckData=None):
        """
        Prepares an Expiry Cancel Alleged XML message and submits it to MQ
        """
        assertFXOEOnly(self.parameters)

        # 1. Use Mismatch message
        alleged_xml = FXXMLMessage(self.parameters.get_parameter('MismatchExercise-Seller'))

        # 2. remove unwanted parts
        expiry_fragment = alleged_xml.get_fragment('optionExpiry', add_tag=True)
        expiry_fragment = '<allegedEvent>{}</allegedEvent>'.format(expiry_fragment)
        alleged_xml.remove_node('//fpml:assertedEvent')
        alleged_xml.remove_node('//fpml:proposedMatch')
        alleged_xml.import_fragment_after('//fpml:status', expiry_fragment)

        # 3. set status
        alleged_xml.set_status('Cancel-Alleged')

        # 4. address
        custodian_mserv_id = alleged_xml.get_value('//fpml:sendTo[@messageAddressScheme="OriginatorID"]')
        alleged_xml.set_sendTo('CounterpartyID', custodian_mserv_id)

        # 5 . update creationTimestamp tag with real-time value
        alleged_xml.set_value('//fpml:header/fpml:creationTimestamp', creation_timestamp())

        # 6. submit
        self.log.info('Submitting trade with unique Id: {unique}'.format(unique=UnconfirmedExpiryId))
        alleged_file = alleged_xml.write_message_to_file(self.parameters.get_parameter('SubmissionMessages'))
        self.parameters.add_parameter('ExpiryCancelAlleged', alleged_file)

        self._process_checks(alleged_file, CheckData)

        self._add_message_to_request_queue(alleged_xml.print_xml())

        return UnconfirmedExpiryId

    @logged()
    def SubmitExerciseCancelledMessage(self, User, SendTo, UnconfirmedExerciseId='*', CheckData=None):
        """
        Prepares an ExerciseCancelled message and submits it to MQ
        """

        assertFXOEOnly(self.parameters)

        # 1. Use Mismatch message
        cancel_xml = FXXMLMessage(self.parameters.get_parameter('MismatchExercise-Seller'))

        # 2. remove unwanted parts and insert what we need
        exercise_fragment = cancel_xml.get_fragment('optionExercise', add_tag=True)
        exercise_fragment = '<assertedEvent>{}</assertedEvent>'.format(exercise_fragment)
        cancel_xml.remove_node('//fpml:assertedEvent')
        cancel_xml.remove_node('//fpml:proposedMatch')
        cancel_xml.import_fragment_after('//fpml:status', exercise_fragment)

        # 3. set status
        cancel_xml.set_status('Cancelled')

        # 4. address
        #cancel_xml.set_sendTo('OriginatorID', get_data_from_party(self.parameters.get_parameter('__{}'.format(SendTo)),
        #                                                          'le_mservid')))

        # 5 . update creationTimestamp tag with real-time value
        cancel_xml.set_value('//fpml:header/fpml:creationTimestamp', creation_timestamp())

        # 6. submit
        self.log.info('Submitting trade with unique Id: {unique}'.format(unique=UnconfirmedExerciseId))
        cancel_file = cancel_xml.write_message_to_file(self.parameters.get_parameter('SubmissionMessages'))
        self.parameters.add_parameter('ExerciseCancelled', cancel_file)

        self._process_checks(cancel_file, CheckData)

        self._add_message_to_request_queue(cancel_xml.print_xml())

        return UnconfirmedExerciseId

    @logged()
    def SubmitExerciseCancelledAllegedMessage(self, User, SendTo, UnconfirmedExerciseId='*', CheckData=None):
        """
        Prepares an ExerciseCancelledAlleged message and submits it to MQ
        """

        assertFXOEOnly(self.parameters)

        # 1. Use Mismatch message
        alleged_xml = FXXMLMessage(self.parameters.get_parameter('MismatchExercise-Seller'))

        # 2. remove unwanted parts
        exercise_fragment = alleged_xml.get_fragment('optionExercise', add_tag=True)
        exercise_fragment = '<allegedEvent>{}</allegedEvent>'.format(exercise_fragment)
        alleged_xml.remove_node('//fpml:assertedEvent')
        alleged_xml.remove_node('//fpml:proposedMatch')
        alleged_xml.import_fragment_after('//fpml:status', exercise_fragment)

        # 3. set status
        alleged_xml.set_status('Cancel-Alleged')

        # 4. address
        custodian_mserv_id = alleged_xml.get_value('//fpml:sendTo[@messageAddressScheme="OriginatorID"]')
        alleged_xml.set_sendTo('CounterpartyID', custodian_mserv_id)

        # 5 . update creationTimestamp tag with real-time value
        alleged_xml.set_value('//fpml:header/fpml:creationTimestamp', creation_timestamp())

        # 6. submit
        self.log.info('Submitting trade with unique Id: {unique}'.format(unique=UnconfirmedExerciseId))
        alleged_file = alleged_xml.write_message_to_file(self.parameters.get_parameter('SubmissionMessages'))
        self.parameters.add_parameter('ExerciseCancelledAlleged', alleged_file)

        self._process_checks(alleged_file, CheckData)

        self._add_message_to_request_queue(alleged_xml.print_xml())

        return UnconfirmedExerciseId

    @logged()
    def SubmitDirectBuyerExpiryConfirmedMessage(self, User, ConfirmedExpiryId='*', CheckData=None):
        """
        Constructs an ExpiryConfirmed message from mismatch message and submits it to MQ
        """
        assertFXOEOnly(self.parameters)

        # 1. Use Mismatch message
        confirmed_expiry_xml = FXXMLMessage(self.parameters.get_parameter('MismatchExercise-Seller'))


        # 2. remove unwanted parts and update what's required
        proposed_fragment = confirmed_expiry_xml.get_fragment('proposedMatch')
        proposed_fragment = proposed_fragment.replace('optionExercise', 'optionExpiry')
        proposed_fragment = proposed_fragment.replace('exerciseDate', 'date')
        proposed_fragment = proposed_fragment.replace('exerciseTime', 'time')
        confirmed_expiry_xml.remove_node('//fpml:proposedMatch')

        # Add proposed fragment into xml
        confirmed_expiry_xml.import_fragment_after('//fpml:assertedEvent', proposed_fragment)

        if confirmed_expiry_xml.has_node('//fpml:proposedMatch/fpml:optionExpiry/fpml:fullExercise'):
            confirmed_expiry_xml.remove_node('//fpml:proposedMatch/fpml:optionExpiry/fpml:fullExercise')
        else:
            confirmed_expiry_xml.remove_node('//fpml:proposedMatch/fpml:optionExpiry/fpml:exerciseInNotionalAmount')
            confirmed_expiry_xml.remove_node('//fpml:proposedMatch/fpml:optionExpiry/fpml:outstandingNotionalAmount')

        # 3. set status
        confirmed_expiry_xml.set_status('Confirmed')

        # 4. update expiry specific tags
        date_ = confirmed_expiry_xml.get_value('//fpml:assertedEvent/fpml:optionExpiry/fpml:date')
        confirmed_expiry_xml.set_value('//fpml:proposedMatch/fpml:optionExpiry/fpml:date', date_)

        time_ = confirmed_expiry_xml.get_value('//fpml:assertedEvent/fpml:optionExpiry/fpml:time')
        confirmed_expiry_xml.set_value('//fpml:proposedMatch/fpml:optionExpiry/fpml:time', time_)

        confirmed_expiry_xml.set_value('//fpml:header/fpml:creationTimestamp', creation_timestamp())

        # 5. submit
        self.log.info('Submitting trade with unique Id: {unique}'.format(unique=ConfirmedExpiryId))
        confirmed_expiry_file = confirmed_expiry_xml.write_message_to_file(self.parameters.get_parameter('SubmissionMessages'))
        self.parameters.add_parameter('ConfirmedExpiry', confirmed_expiry_file)

        self._process_checks(confirmed_expiry_file, CheckData)

        self._add_message_to_request_queue(confirmed_expiry_xml.print_xml())

        return ConfirmedExpiryId

    @logged()
    def SubmitDirectSellerExpiryConfirmedMessage(self, User, ConfirmedExpiryId='*', CheckData=None):
        """
        Constructs an ExpiryConfirmed message from mismatch message and submits it to MQ
        """
        assertFXOEOnly(self.parameters)

        # 1. Use Mismatch message
        confirmed_expiry_xml = FXXMLMessage(self.parameters.get_parameter('MismatchExercise-Buyer'))


        # 2. remove unwanted parts
        asserted_fragment = confirmed_expiry_xml.get_fragment('assertedEvent')
        asserted_fragment = asserted_fragment.replace('optionExercise', 'optionExpiry')
        asserted_fragment = asserted_fragment.replace('exerciseDate', 'date')
        asserted_fragment = asserted_fragment.replace('exerciseTime', 'time')
        confirmed_expiry_xml.remove_node('//fpml:assertedEvent')

        # Add proposed fragment into xml
        confirmed_expiry_xml.import_fragment_before('//fpml:proposedMatch', asserted_fragment)

        if confirmed_expiry_xml.has_node('//fpml:assertedEvent/fpml:optionExpiry/fpml:fullExercise'):
            confirmed_expiry_xml.remove_node('//fpml:assertedEvent/fpml:optionExpiry/fpml:fullExercise')
        else:
            confirmed_expiry_xml.remove_node('//fpml:assertedEvent/fpml:optionExpiry/fpml:exerciseInNotionalAmount')
            confirmed_expiry_xml.remove_node('//fpml:assertedEvent/fpml:optionExpiry/fpml:outstandingNotionalAmount')

        # 3. set status
        confirmed_expiry_xml.set_status('Confirmed')

        # 4. update expiry specific tags
        date_ = confirmed_expiry_xml.get_value('//fpml:proposedMatch/fpml:optionExpiry/fpml:date')
        confirmed_expiry_xml.set_value('//fpml:assertedEvent/fpml:optionExpiry/fpml:date', date_)

        time_ = confirmed_expiry_xml.get_value('//fpml:proposedMatch/fpml:optionExpiry/fpml:time')
        confirmed_expiry_xml.set_value('//fpml:assertedEvent/fpml:optionExpiry/fpml:time', time_)

        confirmed_expiry_xml.set_value('//fpml:header/fpml:creationTimestamp', creation_timestamp())

        # 5. submit
        self.log.info('Submitting trade with unique Id: {unique}'.format(unique=ConfirmedExpiryId))
        confirmed_expiry_file = confirmed_expiry_xml.write_message_to_file(self.parameters.get_parameter('SubmissionMessages'))
        self.parameters.add_parameter('ConfirmedExpiry', confirmed_expiry_file)

        self._process_checks(confirmed_expiry_file, CheckData)

        self._add_message_to_request_queue(confirmed_expiry_xml.print_xml())

        return ConfirmedExpiryId

    @logged()
    def SubmitUnconfirmedTermination(self, User, SubmittingParty, MatchId='*', CheckData=None, Type=None, FeeAmount=None,
                                     FeeCurrency=None):
        """
        Constructs an UnconfirmedTermination message from unconfirmed deal message and submits it to MQ
        """
        assertFXOEOnly(self.parameters)
        party_role = self.parameters.get_parameter('__{}'.format(SubmittingParty))

        # 1. Construct asserted event fragment for termination event
        unconfirmed_termination_xml = self.construct_unconfirmed_termination(party_role=party_role,
                                                                             type=Type,
                                                                             fee_amount=FeeAmount,
                                                                             fee_currency=FeeCurrency)

        # 2. submit
        self.log.info('Submitting unconfirmed termination with match Id: {unique}'.format(unique=MatchId))
        unconfirmed_termination_file = unconfirmed_termination_xml.write_message_to_file(
            self.parameters.get_parameter('SubmissionMessages'))
        self.parameters.add_parameter('UnconfirmedTermination', unconfirmed_termination_file)

        self._process_checks(unconfirmed_termination_file, CheckData)

        self._add_message_to_request_queue(unconfirmed_termination_xml.print_xml())

        return MatchId

    @logged()
    def SubmitAllegedTermination(self, User, MatchId='*', CheckData=None, Type=None, FeeAmount=None, FeeCurrency=None):
        """
        Constructs an ExpiryConfirmed message from mismatch message and submits it to MQ
        """
        assertFXOEOnly(self.parameters)
        party_role = self.parameters.get_parameter('__Seller')

        # 1. Construct asserted event fragment for termination event
        alleged_termination_xml = self.construct_unconfirmed_termination(party_role=party_role,
                                                                         type=Type,
                                                                         fee_amount=FeeAmount,
                                                                         fee_currency=FeeCurrency)

        # 2. Make necessary modification to the xml to make it an alleged termination event xml
        sentTo_id = alleged_termination_xml.get_value('//fpml:header/fpml:sendTo')
        alleged_termination_xml.set_sendTo('CounterpartyID', sentTo_id)
        alleged_termination_xml.set_status('Alleged')
        alleged_termination_xml.rename_node('//fpml:assertedEvent', 'allegedEvent')

        # 3. submit
        self.log.info('Submitting alleged termination with match Id: {unique}'.format(unique=MatchId))
        alleged_termination_file = alleged_termination_xml.write_message_to_file(
            self.parameters.get_parameter('SubmissionMessages'))
        self.parameters.add_parameter('AllegedTermination', alleged_termination_file)

        self._process_checks(alleged_termination_file, CheckData)

        self._add_message_to_request_queue(alleged_termination_xml.print_xml())

        return MatchId

    @logged()
    def SubmitCancellation(self, User, DealId='*', CheckData=None):
        """
        Submits cancellation message before confirming of the base trade
        """
        # 1. Use unconfirmed trade message
        cancelled_xml = FXXMLMessage(self.parameters.get_parameter('UnconfirmedTrade'))

        # 2. set status
        cancelled_xml.set_status('Cancelled')

        # 3 . update creationTimestamp tag with real-time value
        cancelled_xml.set_value('//fpml:header/fpml:creationTimestamp', creation_timestamp())

        # 4. Submit message
        self.log.info('Submitting trade with deal Id: {deal}'.format(deal=DealId))
        cancelled_file = cancelled_xml.write_message_to_file(self.parameters.get_parameter('SubmissionMessages'))
        self.parameters.add_parameter('Cancelled', cancelled_file)

        self._process_checks(cancelled_file, CheckData)
        self._add_message_to_request_queue(cancelled_xml.print_xml())

        return DealId

    @logged()
    def SubmitCancellationAlleged(self, User, DealId='*', CheckData=None):
        """
        Submits cancellation-alleged message before confirming of the base trade
        """
        # 1. Use cancelled message
        cancel_alleged_xml = FXXMLMessage(self.parameters.get_parameter('Cancelled'))

         # 2. Make necessary modification to the xml to make it an alleged termination event xml
        sentTo_id = cancel_alleged_xml.get_value('//fpml:header/fpml:sendTo')
        cancel_alleged_xml.set_sendTo('CounterpartyID', sentTo_id)
        cancel_alleged_xml.set_status('Cancel-Alleged')
        cancel_alleged_xml.rename_node('//fpml:assertedEvent', 'allegedEvent')

        # 3 . update creationTimestamp tag with real-time value
        cancel_alleged_xml.set_value('//fpml:header/fpml:creationTimestamp', creation_timestamp())

        # 4. Submit message
        self.log.info('Submitting trade with deal Id: {deal}'.format(deal=DealId))
        cancel_alleged_file = cancel_alleged_xml.write_message_to_file(self.parameters.get_parameter('SubmissionMessages'))
        self.parameters.add_parameter('Cancel-Alleged', cancel_alleged_file)

        self._process_checks(cancel_alleged_file, CheckData)
        self._add_message_to_request_queue(cancel_alleged_xml.print_xml())

        return DealId

    @logged()
    def SubmitBilateralCancelMessages(self, User, SubmittingParty, DealId):
        """
        Submits Bilateral Cancellation messages
        """

        self.SubmitUnconfirmedBilateralCancelMessage(User=User, SubmittingParty=SubmittingParty, DealId=DealId)
        dealId = self.SubmitAllegedBilateralCancelMessage(User=User, SubmittingParty=SubmittingParty, DealId=DealId)

        return dealId

    @logged()
    def SubmitUnconfirmedBilateralCancelMessage(self, User, SubmittingParty, DealId):
        """
        Constructs Unconfirmed Bilateral Cancel message from Buyer-Confirmed trade and submits it
        """
        # 1. Use confirmed trade message
        unconfirmed_bilateral_cancel_xml = FXXMLMessage(self.parameters.get_parameter('ConfirmedTrade-Buyer'))
        party_info = self.parameters.get_parameter('__{}'.format(SubmittingParty.lower()))

        # 2. Remove unwanted fragments and update
        unconfirmed_bilateral_cancel_xml.remove_node('//fpml:proposedMatch')
        unconfirmed_bilateral_cancel_xml.remove_node('//fpml:assertedEvent/fpml:trade/fpml:fxOption')
        unconfirmed_bilateral_cancel_xml.remove_node('//fpml:assertedEvent/fpml:trade/fpml:calculationAgent')
        unconfirmed_bilateral_cancel_xml.remove_node('//fpml:assertedEvent/fpml:trade/fpml:documentation')
        unconfirmed_bilateral_cancel_xml.remove_node('//fpml:assertedEvent/fpml:trade/fpml:tradeHeader/fpml:partyTradeInformation')
        #unconfirmed_bilateral_cancel_xml.rename_node('//fpml:assertedEvent/fpml:trade/fpml:tradeHeader/fpml:partyTradeIdentifier',
                                                     #'tradeIdentifier')

        trade_identifier_fragment = unconfirmed_bilateral_cancel_xml.get_fragment('partyTradeIdentifier', add_tag=True)
        unconfirmed_bilateral_cancel_xml.remove_node('//fpml:assertedEvent/fpml:trade/fpml:tradeHeader')
        unconfirmed_bilateral_cancel_xml.rename_node('//fpml:assertedEvent/fpml:trade', 'withdrawal')
        unconfirmed_bilateral_cancel_xml.import_fragment_under('//fpml:withdrawal', trade_identifier_fragment)

        dt = format_datetime(date_=get_todays_datetime())
        effective_date_fragment = '<effectiveDate>{}</effectiveDate>'.format(dt)
        unconfirmed_bilateral_cancel_xml.import_fragment_after('//fpml:partyTradeIdentifier', effective_date_fragment)

        # Add Supplement
        supplement = get_data_from_party(party_info, 'trade_ref_nbr')[:16]
        set_data_for_party(party_info, 'trade_ref_nbr_supplement', supplement)
        supplement_fragment = '<tradeId tradeIdScheme="TradeRefNbrSupplement">{}</tradeId>'.format(supplement)
        unconfirmed_bilateral_cancel_xml.import_fragment_under('//fpml:partyTradeIdentifier', supplement_fragment)

        # 3. set-status of the xml-message
        unconfirmed_bilateral_cancel_xml.set_status('Unconfirmed')
        unconfirmed_bilateral_cancel_xml.set_value('//fpml:header/fpml:creationTimestamp', creation_timestamp())

        # 4. Submit message
        self.log.info('Submitting Unconfirmed-BilateralCancel with deal Id: {deal}'.format(deal=DealId))
        unconfirmed_bilateral_cancel_file = unconfirmed_bilateral_cancel_xml.write_message_to_file(
            self.parameters.get_parameter('SubmissionMessages'))
        self.parameters.add_parameter('UnconfirmedBilateral-Cancel', unconfirmed_bilateral_cancel_file)
        self._add_message_to_request_queue(unconfirmed_bilateral_cancel_xml.print_xml())
        
        return DealId

    @logged()
    def SubmitAllegedBilateralCancelMessage(self, User, SubmittingParty, DealId):
        """
        Constructs an AllegedBilateralCancelMessage and submits it
        """
        # 1. Use unconfirmed bilateral cancel xml
        alleged_bilateral_cancel_xml = FXXMLMessage(self.parameters.get_parameter('UnconfirmedBilateral-Cancel'))

        # 2. Make necessary modifications in xml to convert it into an AllegedBilateralCancel
        sentTo_id = alleged_bilateral_cancel_xml.get_value('//fpml:header/fpml:sendTo')
        alleged_bilateral_cancel_xml.set_sendTo('CounterpartyID', sentTo_id)
        alleged_bilateral_cancel_xml.rename_node('//fpml:assertedEvent', 'allegedEvent')

        # 3. set-status of the xml
        alleged_bilateral_cancel_xml.set_status('Alleged')
        alleged_bilateral_cancel_xml.set_value('//fpml:header/fpml:creationTimestamp', creation_timestamp())

        # 4. Submit message
        self.log.info('Submitting Alleged-BilateralCancel with deal Id: {deal}'.format(deal=DealId))
        alleged_bilateral_cancel_file = alleged_bilateral_cancel_xml.write_message_to_file(
            self.parameters.get_parameter('SubmissionMessages'))
        self.parameters.add_parameter('AllegedBilateral-Cancel', alleged_bilateral_cancel_file)
        self._add_message_to_request_queue(alleged_bilateral_cancel_xml.print_xml())

        return DealId

    @logged()
    def SubmitBuyerConfirmedBilateralCancel(self, User, MatchId, CheckData=None):
        """
        Uses the unconfirmed UnconfirmedBilateral-Cancel to construct ConfirmedBilateralCancel-Buyer message
        """
        confirmed_xml = self.construct_confirmed_bilateral_cancel_message(match_id=MatchId, party_role='buyer')

        #Save it to a file
        confirmed_file = confirmed_xml.write_message_to_file(self.parameters.get_parameter('SubmissionMessages'))
        self.parameters.add_parameter('ConfirmedBilateralCancel-Buyer', confirmed_file)

        self._process_checks(confirmed_file, checks_file=CheckData)

        # Submit to queue
        self._add_message_to_request_queue(confirmed_xml.print_xml())

        return MatchId

    @logged()
    def SubmitSellerConfirmedBilateralCancel(self, User, MatchId, CheckData=None):
        """
        Uses the unconfirmed UnconfirmedBilateral-Cancel to construct ConfirmedBilateralCancel-Buyer message
        """
        confirmed_xml = self.construct_confirmed_bilateral_cancel_message(match_id=MatchId, party_role='seller')

        #Save it to a file
        confirmed_file = confirmed_xml.write_message_to_file(self.parameters.get_parameter('SubmissionMessages'))
        self.parameters.add_parameter('ConfirmedBilateralCancel-Seller', confirmed_file)

        self._process_checks(confirmed_file, checks_file=CheckData)

        # Submit to queue
        self._add_message_to_request_queue(confirmed_xml.print_xml())

        return MatchId

    @logged()
    def SubmitBuyerConfirmedTermination(self, User, MatchId=None, CheckData=None):
        """
        Updates the xml from unconfirmed termination for supplied DealId with data from the unconfirmed termination in
        order to submit a confirmed termination via MQ
        """
        assertFXOEOnly(self.parameters)

        confirmed_xml = self.construct_confirmed_termination_message(match_id=MatchId, party_role='buyer')

        # Save it to a file
        confirmed_file = confirmed_xml.write_message_to_file(self.parameters.get_parameter('SubmissionMessages'))
        self.parameters.add_parameter('ConfirmedTermination-Buyer', confirmed_file)

        self._process_checks(confirmed_file, checks_file=CheckData)

        # Submit to queue
        self._add_message_to_request_queue(confirmed_xml.print_xml())

        return MatchId

    @logged()
    def SubmitSellerConfirmedTermination(self, User, MatchId=None, CheckData=None):
        """
        Updates the xml from unconfirmed termination for supplied DealId with data from the unconfirmed termination in
        order to submit a confirmed termination via MQ
        """
        assertFXOEOnly(self.parameters)

        confirmed_xml = self.construct_confirmed_termination_message(match_id=MatchId, party_role='seller')

        # Save it to a file
        confirmed_file = confirmed_xml.write_message_to_file(self.parameters.get_parameter('SubmissionMessages'))
        self.parameters.add_parameter('ConfirmedTermination-Seller', confirmed_file)

        self._process_checks(confirmed_file, checks_file=CheckData)

        # Submit to queue
        self._add_message_to_request_queue(confirmed_xml.print_xml())

        return MatchId

    @logged()
    def SubmitModifyUnconfirmedDeal(self, User, DealId, ExerciseStyle='European', CCYPair=None, ExpirationDate=None,
                                    CutCentre=None, NotionalAmount=None, StrikePrice=None, SettlementDate=None,
                                    CheckData=None):
        """
        Modify the previously submitted unconfirmed trade
        """
        unconfirmed_modify_trade_xml = FXXMLMessage(self.parameters.get_parameter('UnconfirmedTrade'))

        # 1. update xml as per arguments for modifying unconfirmed trade
        unconfirmed_modify_trade_xml.modify_exercise_style(message=unconfirmed_modify_trade_xml,
                                                           exercise_style=ExerciseStyle)

        unconfirmed_modify_trade_xml.modify_currency_pair(message=unconfirmed_modify_trade_xml,
                                                          ccy_pair=CCYPair)

        unconfirmed_modify_trade_xml.modify_expiration_date(message=unconfirmed_modify_trade_xml,
                                                            exp_date=ExpirationDate,
                                                            exercise_style=ExerciseStyle)

        unconfirmed_modify_trade_xml.modify_notional_amount(message=unconfirmed_modify_trade_xml,
                                                            notional_amt=NotionalAmount)

        unconfirmed_modify_trade_xml.modify_strike_price(message=unconfirmed_modify_trade_xml,
                                                         strike_price=StrikePrice)

        unconfirmed_modify_trade_xml.modify_settlement_date(message=unconfirmed_modify_trade_xml,
                                                             settlement_date=SettlementDate)

        # 2. submit
        self.log.info('Submitting trade with unique Id: {unique}'.format(unique=DealId))
        unconfirmed_modify_file = unconfirmed_modify_trade_xml.write_message_to_file(self.parameters.get_parameter('SubmissionMessages'))
        self.parameters.add_parameter('UnconfirmedModifiedTrade', unconfirmed_modify_file)

        self._process_checks(unconfirmed_modify_file, CheckData)

        self._add_message_to_request_queue(unconfirmed_modify_trade_xml.print_xml())

        return DealId

    @logged()
    def SubmitModifyAllegedDeal(self, User, DealId='*', SequenceNumber=1, CheckData=None):
        """
        Updates the xml from unconfirmed submission for supplied DealId in order to submit an Alleged deal via MQ
        """
        assertFXOEOnly(self.parameters)

        # Find unconfirmed submission file
        alleged_xml = FXXMLMessage(self.parameters.get_parameter('UnconfirmedModifiedTrade'))

        alleged_xml.xml_replace('assertedEvent', 'allegedEvent')

        alleged_xml.set_status('Alleged')
        alleged_xml.set_value('//fpml:header/fpml:creationTimestamp', creation_timestamp())

        custodian_le_mservid = alleged_xml.get_value('//fpml:header/fpml:sendTo')
        alleged_xml.set_sendTo('CounterpartyID', custodian_le_mservid)

        self.log.info('Submitting trade with unique Id: {unique}'.format(unique=DealId))
        modify_alleged_file = alleged_xml.write_message_to_file(self.parameters.get_parameter('SubmissionMessages'))
        self.parameters.add_parameter('ModifyAllegedTrade', modify_alleged_file)

        self._process_checks(modify_alleged_file, CheckData)

        self._add_message_to_request_queue(alleged_xml.print_xml())

        return DealId

    @logged()
    def ModifyTRI(self, User, CheckData=None):
        """
        Fetches the correct message and calls method to submit TRI changed messages
        """
        # 1. Fetch the ConfirmedTrade-Buyer message or YourTRIChanged message
        if self.parameters.parameter_exists('YourTRIChanged'):
            message = FXXMLMessage(self.parameters.get_parameter('YourTRIChanged'))
            message.remove_node('//fpml:assertedEvent/fpml:trade/fpml:tradeHeader/fpml:partyTradeIdentifier/'
            'fpml:tradeId[@tradeIdScheme="OldTradeRefNbr"]')
        else:
            message = FXXMLMessage(self.parameters.get_parameter('ConfirmedTrade-Buyer'))

        # 2. Update message with new unique_id and add the oldTradeRefNbr tag
        oldTradeRefNbr = message.get_value('//fpml:assertedEvent/fpml:trade/fpml:tradeHeader/fpml:partyTradeIdentifier'
                                                  '/fpml:tradeId[@tradeIdScheme="TradeRefNbr"]')

        oldTradeRefNbr_fragment = '<tradeId tradeIdScheme="OldTradeRefNbr">{trade_ref}</tradeId>'.format(trade_ref=oldTradeRefNbr)

        unique_id = message.calculate_unique_id()
        message.set_value('//fpml:assertedEvent/fpml:trade/fpml:tradeHeader/fpml:partyTradeIdentifier/'
                                'fpml:tradeId[@tradeIdScheme="TradeRefNbr"]', unique_id)

        message.import_fragment_under('//fpml:assertedEvent/fpml:trade/fpml:tradeHeader/fpml:partyTradeIdentifier',
                                            oldTradeRefNbr_fragment)
        self.parameters.add_parameter('Modified_UniqueId', unique_id)
        set_data_for_party(self.parameters.get_parameter('__Buyer'), 'trade_ref_nbr', unique_id)

        # 3. call methods to submit "YourTRIChanged' and 'ContraTRIChanged' messages
        yourtrichanged_message = self._submit_your_tri_changed_message(message=message)

        contratrichanged_message = self._submit_contra_tri_changed_message(message=message)

        return unique_id

    @logged()
    def SubmitPBUnconfirmedDeal(self, User, BuyerLE, ParticipantLE, ParticipantDSMatchName, SellerLE,
                                CounterpartyLE, CounterpartyDSMatchName, CutDetails, CurrencyDetails,
                                ExerciseStyle='European', CheckData=None):
        """
        Constructs a PrimeBroker unconfirmed deal amd submits it
        """
        unconfirmed_primebroker = self._construct_unconfirmed_primebroker_trade(buyer_le=BuyerLE,
                                                                                participant_le=ParticipantLE,
                                                                                participant_dsmatch_name=ParticipantDSMatchName,
                                                                                seller_le=SellerLE,
                                                                                counterparty_le=CounterpartyLE,
                                                                                counterparty_dsmatch_name=CounterpartyDSMatchName)
        # Use a new trade_id for the primebroker_unconfirmed deal
        unique_id = unconfirmed_primebroker.update_trade_with_unique_id()
        self.parameters.add_parameter('Unconfirmed_UniqueId', unique_id)

        # Update currencies for put call and remove unwanted tags from xml
        put_currency, call_currency, premium_currency = unconfirmed_primebroker.get_currency_details(currency_details=CurrencyDetails)

        unconfirmed_primebroker.set_putcall_details('putamount', unconfirmed_primebroker.generate_unique_notional(),
                                                    put_currency)
        unconfirmed_primebroker.set_putcall_details('callamount', unconfirmed_primebroker.generate_unique_notional(),
                                                    call_currency)

        unconfirmed_primebroker.set_exercise_details(style=ExerciseStyle, cut_details=CutDetails)
        unconfirmed_primebroker.remove_node("//fpml:calculationAgent")
        unconfirmed_primebroker.remove_node("//fpml:fxOption/fpml:premium")


        # update creationTimestamp and trade date
        unconfirmed_primebroker.set_value('//fpml:assertedEvent/fpml:trade/fpml:tradeHeader/fpml:tradeDate',
                                          format_datetime(date_=get_todays_datetime()))
        unconfirmed_primebroker.set_value('//fpml:header/fpml:creationTimestamp', creation_timestamp())


        # Save it to a file
        self.log.info('Submitting trade with unique Id: {unique}'.format(unique=unique_id))
        unconfirmed_primebroker_file = unconfirmed_primebroker.write_message_to_file(self.parameters.get_parameter('SubmissionMessages'))
        self.parameters.add_parameter('UnconfirmedTrade', unconfirmed_primebroker_file)

        self._process_checks(unconfirmed_primebroker_file, checks_file=CheckData)

        # Submit to queue
        self._add_message_to_request_queue(unconfirmed_primebroker.print_xml())

        return unique_id

    @logged()
    def SubmitBuyerConfirmedPBMessage(self, User, DealId='*', SequenceNumber=1, MatchId=None, CheckData=None):
        """
        Updates the xml from unconfirmed submission for supplied DealId with data from the alleged deal
        in order to submit a confirmed deal via MQ
        """
        assertFXOEOnly(self.parameters)

        confirmed_xml = self.construct_confirmed_deal_message(deal_id=DealId, sequence_number=SequenceNumber,
                                                              match_id=MatchId, party_role='buyer')
        confirmed_xml.set_value('//fpml:assertedEvent/fpml:trade/fpml:tradeHeader/fpml:partyTradeIdentifier/'
                                'fpml:tradeId[@tradeIdScheme="TradeRefNbr"]', DealId)

        match_id = confirmed_xml.get_match_id_from_trade()

        # fetch confirmedTimestamp fragment and remove unwanted nodes from xml
        confirmation_timestamp = """<timestamps>
                                    <confirmed>{ts}</confirmed>
                                </timestamps>""".format(ts=creation_timestamp())

        confirmed_xml.remove_node("//fpml:assertedEvent/fpml:trade/fpml:tradeHeader/fpml:partyTradeInformation[1]/fpml:timestamps")
        confirmed_xml.remove_node("//fpml:proposedMatch/fpml:trade/fpml:tradeHeader/fpml:partyTradeInformation[1]/fpml:timestamps")
        confirmed_xml.remove_node("//fpml:assertedEvent/fpml:trade/fpml:tradeHeader/fpml:partyTradeInformation[1]")
        confirmed_xml.remove_node("//fpml:proposedMatch/fpml:trade/fpml:tradeHeader/fpml:partyTradeInformation[1]")

        # insert partyTradeIdentifier fragment, confirmedTimestamp and other necessary tags in xml
        validation_tag = """<to_be_removed>
                                <validation validationScheme="PrimeBrokerAcceptance">Pending</validation>
                            </to_be_removed>"""

        tradeIdentifier_fragment = self._construct_party_trade_identifier_fragment(message=confirmed_xml, utid=DealId)

        confirmed_xml.import_fragment_after("//fpml:assertedEvent/fpml:trade/fpml:tradeHeader/fpml:partyTradeIdentifier",
                                            tradeIdentifier_fragment)
        confirmed_xml.import_fragment_after("//fpml:proposedMatch/fpml:trade/fpml:tradeHeader/fpml:partyTradeIdentifier",
                                            tradeIdentifier_fragment)
        confirmed_xml.import_fragment_under("//fpml:assertedEvent/fpml:trade/fpml:tradeHeader/fpml:partyTradeInformation[1]",
                                            confirmation_timestamp)
        confirmed_xml.import_fragment_under("//fpml:proposedMatch/fpml:trade/fpml:tradeHeader/fpml:partyTradeInformation[2]",
                                            confirmation_timestamp)
        confirmed_xml.import_fragment_after("//fpml:header", validation_tag)

        # remove unnecessary tags
        out = confirmed_xml.print_xml().replace('<to_be_removed>', '')
        out = out.replace('</to_be_removed>', '')
        out = out.replace('<party_placeholder/>', '')
        confirmed_xml.xml = confirmed_xml.load_xml(out)

        # Save it to a file
        confirmed_file = confirmed_xml.write_message_to_file(self.parameters.get_parameter('SubmissionMessages'))
        self.parameters.add_parameter('ConfirmedTrade-Buyer', confirmed_file)

        self._process_checks(confirmed_file, checks_file=CheckData)

        # Submit to queue
        self._add_message_to_request_queue(confirmed_xml.print_xml())

        return match_id

    @logged()
    def SubmitSellerConfirmedPBMessage(self, User, DealId='*', SequenceNumber=1, MatchId=None, CheckData=None):
        """
        Updates the xml from ConfirmedTrade-Buyer xml for supplied DealId
        """
        assertFXOEOnly(self.parameters)

        confirmed_xml = FXXMLMessage(self.parameters.get_parameter('ConfirmedTrade-Buyer'))

        # 1. interchange assertedEvent fragment with proposedMatch fragment
        proposed_fragment = confirmed_xml.get_fragment('assertedEvent')
        proposed_fragment = proposed_fragment.replace('assertedEvent', 'proposedMatch')
        asserted_fragment = confirmed_xml.get_fragment('proposedMatch')
        asserted_fragment = asserted_fragment.replace('proposedMatch', 'assertedEvent')

        confirmed_xml.remove_node("//fpml:assertedEvent")
        confirmed_xml.import_fragment_after("//fpml:status", asserted_fragment)

        confirmed_xml.remove_node("//fpml:proposedMatch")
        confirmed_xml.import_fragment_after("//fpml:assertedEvent", proposed_fragment)

        # 2 . update creationTimestamp tag with real-time value
        confirmed_xml.set_value('//fpml:header/fpml:creationTimestamp', creation_timestamp())

        # Save it to a file
        confirmed_file = confirmed_xml.write_message_to_file(self.parameters.get_parameter('SubmissionMessages'))
        self.parameters.add_parameter('ConfirmedTrade-Seller', confirmed_file)

        self._process_checks(confirmed_file, checks_file=CheckData)

        # Submit to queue
        self._add_message_to_request_queue(confirmed_xml.print_xml())

        return DealId

    @logged()
    def SubmitParticipantConfirmedMessage(self, User, DealId='*', SequenceNumber=1, MatchId=None, CheckData=None):
        """
        Updates the xml from unconfirmed submission for supplied DealId with data from the alleged deal
        in order to submit a confirmed deal via MQ
        """
        assertFXOEOnly(self.parameters)

        confirmed_xml = FXXMLMessage(self.parameters.get_parameter('ConfirmedTrade-Buyer'))

        # Update the validation_tag to PB_Accepted
        confirmed_xml.set_value("//fpml:validation", 'PB_Accepted')
        confirmed_xml.set_value('//fpml:header/fpml:creationTimestamp', creation_timestamp())

        # Save it to a file
        confirmed_file = confirmed_xml.write_message_to_file(self.parameters.get_parameter('SubmissionMessages'))
        self.parameters.add_parameter('ConfirmedPrimeBrokerTrade-Participant', confirmed_file)

        self._process_checks(confirmed_file, checks_file=CheckData)

        # Submit to queue
        self._add_message_to_request_queue(confirmed_xml.print_xml())

        return DealId

    @logged()
    def SubmitCounterpartyConfirmedMessage(self, User, DealId='*', SequenceNumber=1, MatchId=None, CheckData=None):
        """
        Updates the xml from unconfirmed submission for supplied DealId with data from the alleged deal
        in order to submit a confirmed deal via MQ
        """
        assertFXOEOnly(self.parameters)

        confirmed_xml = FXXMLMessage(self.parameters.get_parameter('ConfirmedPrimeBrokerTrade-Participant'))

        # 1. interchange assertedEvent fragment with proposedMatch fragment
        proposed_fragment = confirmed_xml.get_fragment('assertedEvent')
        proposed_fragment = proposed_fragment.replace('assertedEvent', 'proposedMatch')
        asserted_fragment = confirmed_xml.get_fragment('proposedMatch')
        asserted_fragment = asserted_fragment.replace('proposedMatch', 'assertedEvent')

        confirmed_xml.remove_node("//fpml:assertedEvent")
        confirmed_xml.import_fragment_after("//fpml:status", asserted_fragment)

        confirmed_xml.remove_node("//fpml:proposedMatch")
        confirmed_xml.import_fragment_after("//fpml:assertedEvent", proposed_fragment)

        # 2 . update creationTimestamp tag with real-time value
        confirmed_xml.set_value('//fpml:header/fpml:creationTimestamp', creation_timestamp())


        # Save it to a file
        confirmed_file = confirmed_xml.write_message_to_file(self.parameters.get_parameter('SubmissionMessages'))
        self.parameters.add_parameter('ConfirmedPrimeBrokerTrade-Counterparty', confirmed_file)

        self._process_checks(confirmed_file, checks_file=CheckData)

        # Submit to queue
        self._add_message_to_request_queue(confirmed_xml.print_xml())

        return DealId

    @logged()
    def _submit_your_tri_changed_message(self, message):
        """
        """

        # 1. Update trade status
        message.set_status('YourTRIChanged')
        message.set_value('//fpml:header/fpml:creationTimestamp', creation_timestamp())

        # 2. Save message to file and submit
        tri_changed_file = message.write_message_to_file(self.parameters.get_parameter('SubmissionMessages'))
        self.parameters.add_parameter('YourTRIChanged', tri_changed_file)

        self._add_message_to_request_queue(message.print_xml())

        return message

    @logged()
    def _submit_contra_tri_changed_message(self, message):
        """
        """
        # 1. Update trade status
        message.set_status('ContraTRIChanged')
        message.set_value('//fpml:header/fpml:creationTimestamp', creation_timestamp())

        # 2. Update tags
        sentTo_id = message.get_value('//fpml:header/fpml:sendTo')
        message.set_sendTo('CounterpartyID', sentTo_id)

        # 3. Save message to file and submit
        contra_tri_changed_file = message.write_message_to_file(self.parameters.get_parameter('SubmissionMessages'))
        self.parameters.add_parameter('ContraTRIChanged', contra_tri_changed_file)

        self._add_message_to_request_queue(message.print_xml())

        return message

    @logged()
    def _add_message_to_request_queue(self, message):
        """
        Adds the supplied message to the request_queue and updates trade record
        """
        message_file = self.request_queue.submit_message_to_queue(message)
        self.message_record.update_message_records(message_file)

    @logged()




    def _find_required_response_message(self, deal_id, party='*', sequence_number='1', message_type='*',
                                        status_code='*', check_data=None, raise_not_found=True, return_field=None):
        """
        Looks in MQResponseMessages for any messages matching specified criteria.
        If a match is found then it is inserted into the MessageRecord dict and
        its contents is checked against the original request message.
        """
        # Trigger a download of all messages
        self._get_all_messages()

        # Find all files matching pattern
        file_pattern = os.path.join(
            self.parameters.get_parameter('MQResponseMessages'),
            '{deal_id}_{sequence_number}_{party_id}_{message_type}*{status_code}.xml'.format(
                deal_id=deal_id,
                sequence_number=sequence_number,
                party_id=party,
                message_type=message_type,
                status_code=status_code))
        file_pattern = self.parameters.replace_parameter(file_pattern)
        file_pattern = self.community.replace_community_parameter(file_pattern)
        matches = self._get_files_matching_pattern(file_pattern, raise_not_found=raise_not_found)

        # Perform Validation and Data checks on messages found
        for match in matches:
            self.log.info('Matched file: {}'.format(match))
            self.message_record.update_message_records(match)
            self.log.debug('MessageRecord: {}'.format(self.message_record.get_message_records()))
            self._process_checks(match, checks_file='Determine')
            self._process_checks(match, checks_file=check_data)

        if return_field:
            return ''.join([FXXMLMessage(match).get_value(return_field) for match in matches])
        return matches

    @logged()
    def _add_paths_to_parameters(self):
        """
        Add message directories into parameters
        """
        self.parameters.add_parameter('SubmissionMessages', r'\\lnp6fas001dv01-cifs2\robots\FX\Submissions')
        self.parameters.add_parameter('MQRequestMessages', r'\\lnp6fas001dv01-cifs2\robots\FX\MQRequests')
        self.parameters.add_parameter('MQResponseMessages', r'\\lnp6fas001dv01-cifs2\robots\FX\MQResponses')

    @logged()
    def _create_address_map(self, map_file, scenario):
        """
        Returns a dictionary of rows from map_file which have the Scenario value equal to scenario.
        """
        addressMap = dict()
        map_file = path_join(self.parameters.get_parameter('BasePath'), 'TradeData', map_file)
        self.log.info('Reading address map from {}'.format(map_file))
        input_file = csv.DictReader(open(map_file), delimiter=',')
        try:
            for row in input_file:
                if row['Scenario'] == scenario:
                    addressMap[row['Id']] = row
        except KeyError, e:
            raise Exception('Scenario must be specified in Address Mapping file.')
        except:
            raise
        return addressMap

    @logged()
    def _readdress_trade(self, trade_file, readdress_file, scenario='Default'):
        """
        Returns the supplied trade data with updated addressing info
        """
        trade_xml = trade_file

        address_map = self._create_address_map(readdress_file, scenario)

        for party in ['Broker', 'Party1', 'Party2']:
            party_info = address_map[party]
            party_info['MarkitSERVEntityId'] = self.community.get_property_of_legal_entity(
                party_info['MarkitSERVEntityId'],
                'mservid')
            party_info['MarkitSERVBranchId'] = self.community.get_property_of_branch(
                party_info['MarkitSERVBranchId'],
                'mservid')
            party_info['MarkitSERVUserId'] = self.community.get_property_of_user(
                party_info['MarkitSERVUserId'],
                'mservid')

            trade_xml = self._update_trade_with_all_party_info(trade_xml, party_info)

        return trade_xml

    @logged()
    def _update_trade_with_all_party_info(self, trade_xml, party_info):
        """
        Updates specific party info in the trade_xml
        """
        if party_info['Id'] == 'Broker':
            trade_xml = self._update_trade_with_broker_info(trade_xml, party_info)
        elif party_info['Id'] == 'Party1':
            trade_xml = self._update_trade_with_party_info(trade_xml, party_info, 'Party1', 'TraderId1')
        elif party_info['Id'] == 'Party2':
            trade_xml = self._update_trade_with_party_info(trade_xml, party_info, 'Party2', 'TraderId2')
        return trade_xml

    @logged()
    def _update_trade_with_broker_info(self, trade_xml, broker_info):
        """
        Updates the trade_xml with Broker information
        """
        xpaths = ['//ns1:header/ns1:sentBy[@messageAddressScheme="ExecutionVenue"]',
                  '//ns1:party[@id="Party1ArrangingBroker"]/ns1:partyId[@partyIdScheme="MarkitSERVEntityId"]',
                  '//ns1:party[@id="Party2ArrangingBroker"]/ns1:partyId[@partyIdScheme="MarkitSERVEntityId"]',
                  '//ns1:party[@id="ExecutionVenue"]/ns1:partyId[@partyIdScheme="MarkitSERVEntityId"]',]
        fx_xml = FXXMLMessage(trade_xml)
        for xpath in xpaths:
            fx_xml.set_values(xpath, broker_info['MarkitSERVEntityId'])
        return fx_xml.print_xml()

    @logged()
    def _update_trade_with_party_info(self, trade_xml, party_info, partyId, personId):
        """
        Updates the trade_xml with party information
        """
        parent_xpath = '//fxwebfpml:requestTradeService/ns1:party[@id="{partyId}"]'.format(partyId=partyId)
        updates = [['/ns1:partyId[@partyIdScheme="MarkitSERVEntityId"]',
                        party_info['MarkitSERVEntityId']],
                   ['/ns1:businessUnit/ns1:businessUnitId[@unitScheme="MarkitSERVBranchId"]',
                        party_info['MarkitSERVBranchId']],
                   ['/ns1:person[@id="{pId}"]/ns1:personId[@personIdScheme="MarkitSERVUserId"]'.format(pId=personId),
                        party_info['MarkitSERVUserId']]]
        fx_xml = FXXMLMessage(trade_xml)
        for xpath, value in updates:
            fx_xml.set_values('{parent}{child}'.format(parent=parent_xpath, child=xpath), value)
        return fx_xml.print_xml()

    @logged()
    def _get_all_messages(self):
        """
        Trigger a download of all messages from Response Queue
        """
        self.response_queue.get_all_messages_from_queue()

    @logged()
    def _check_queues_configured(self):
        """
        Quick check to see if queues are initialised
        """
        if not hasattr(self, 'request_queue'):
            raise Exception('Request Queue has not been initialised.')
        if not hasattr(self, 'response_queue'):
            raise Exception('Response Queue has not been initialised.')

    @logged()
    def _initialise_queues(self, request_section=None, response_section=None):
        """
        Initialises the MQ queues for requests and responses
        """
        if request_section is not None:
            self.request_queue = FXQueue(self.parameters,
                                         queue_cfg_file=self.parameters.get_parameter('mqsetup'),
                                         cfg_section=request_section)

        if response_section is not None:
            self.response_queue = FXQueue(self.parameters,
                                          queue_cfg_file=self.parameters.get_parameter('mqsetup'),
                                          cfg_section=response_section)

    @logged()
    def _get_files_matching_pattern(self, pattern, raise_not_found=True):
        """
        Returns list of files matching specified pattern
        """
        matches = glob.glob(pattern)
        if raise_not_found and not matches:
            raise Exception('No files found matching filename: {}'.format(pattern))
        return matches

    @logged()
    def _process_checks(self, message, checks_file=None):
        """
        Performs message checks
        """
        message_checks = MessageChecks(message,
                                       message_type='XML',
                                       checks_file=checks_file,
                                       parameters=self.parameters,
                                       community=self.community,
                                       message_record=self.message_record)

    @logged()
    def _update_xml(self, xml, update_file=None):
        """
        Perform the updates within the update_file to the supplied xml
        """
        update_file = path_join(self.parameters.get_parameter('BasePath'), 'TradeData', 'TradeActions', update_file)
        updates = read_file_into_list(update_file)
        for update in updates:
            update = self.parameters.replace_parameter(update)
            update = self.community.replace_community_parameter(update)
            self.log.info('Performing xml update {update} against {xml}'.format(update=update, xml=xml))
            xpath, value = update.split('==')
            xml.set_value(xpath, value)

    @logged()
    def _readdress_trade_message(self, message, submitting_party, buyer_le, buyer_dsmatchname, seller_le,
                                 seller_dsmatchname, custodian_le, custodian_dsmatchname):
        """
        Update the Unconfirmed message with specific party information
        """
        assertIsNotNone(buyer_le, msg='buyer_le must be specified when submitting over MQ.')
        assertIsNotNone(seller_le, msg='seller_le must be specified when submitting over MQ.')
        assertIsNotNone(custodian_le, msg='custodian_le must be specified when submitting over MQ.')
        assertInList(submitting_party.lower(), ['buyer', 'seller'], msg='submitting_party must be buyer or seller')

        message = self._insert_party_details(message, buyer_le, buyer_dsmatchname, seller_le, seller_dsmatchname,
                                             custodian_le, custodian_dsmatchname)

        # Currently premium directions are set as
        # premium_payer = dealer
        # premium_receiver = buyside

        buyer_party = self.parameters.get_parameter('__Buyer')
        seller_party = self.parameters.get_parameter('__Seller')

        # insert calculation agent party reference fragment
        calculationAgentPartyReference_fragment = """
            <calculationAgent>
                <calculationAgentPartyReference href="{id1}"/>
                <calculationAgentPartyReference href="{id2}"/>
            </calculationAgent>
        """.format(id1=get_data_from_party(buyer_party, 'le_mservid'),
                   id2=get_data_from_party(seller_party, 'le_mservid'))
        message.remove_node('//fpml:calculationAgent')
        message.import_fragment_after('//fpml:trade/fpml:fxOption', calculationAgentPartyReference_fragment)

        # insert premium fragment
        if message.has_node('//fpml:fxOption/fpml:premium'):
            premium_party_fragment = """
                <to_be_removed>
                    <payerPartyReference href="{payer_id}"/>
                    <receiverPartyReference href="{receiver_id}"/>
                </to_be_removed>
            """.format(payer_id=get_data_from_party(seller_party, 'le_mservid'),
                       receiver_id=get_data_from_party(buyer_party, 'le_mservid'))
            message.remove_node('//fpml:premium/fpml:payerPartyReference')
            message.remove_node('//fpml:premium/fpml:receiverPartyReference')
            message.import_fragment_before('//fpml:fxOption/fpml:premium/fpml:paymentDate', premium_party_fragment)

        # insert buyer/seller fragment
        buyer_seller_fragment = """
            <to_be_removed>
                <buyerPartyReference href="{buyer}"/>
                <sellerPartyReference href="{seller}"/>
            </to_be_removed>
        """.format(buyer=get_data_from_party(buyer_party, 'le_mservid'),
                   seller=get_data_from_party(seller_party, 'le_mservid'))
        message.remove_node('//fpml:fxOption/fpml:buyerPartyReference')
        message.remove_node('//fpml:fxOption/fpml:sellerPartyReference')
        message.import_fragment_after('//fpml:fxOption/fpml:productType', buyer_seller_fragment)

        # TODO: Remove if all pass
        #self.parameters.add_parameter('Buyer_LE', buyer_le_mservid)
        #self.parameters.add_parameter('Seller_LE', seller_le_mservid)

        # additional tags which require changing
        custodian_ds_match_id = self.community.get_property_of_legal_entity(custodian_le, 'DSMatchId')
        message.set_sendTo('OriginatorID', custodian_ds_match_id)

        # update for submitting party
        message.set_attribute('//fpml:tradeHeader/fpml:partyTradeIdentifier/fpml:partyReference', 'href',
                              get_data_from_party(self.parameters.get_parameter('__{}'.format(submitting_party)),
                                                  'le_mservid'))

        # remove unnecessary tags
        out = message.print_xml().replace('<to_be_removed>', '')
        out = out.replace('</to_be_removed>', '')
        message.xml = message.load_xml(out)

        return message

    @logged()
    def _readdress_event_message(self, message, buyer_le, buyer_dsmatchname, seller_le, seller_dsmatchname, custodian_le,
                                 custodian_dsmatchname):
        """
        Update the Exercise/Expiry message with specific party information
        """
        message = self._insert_party_details(message, buyer_le, buyer_dsmatchname, seller_le, seller_dsmatchname,
                                             custodian_le, custodian_dsmatchname)

        # additional tags which require changing
        custodian_ds_match_id = self.community.get_property_of_legal_entity(custodian_le, 'DSMatchId')
        message.set_sendTo('OriginatorID', custodian_ds_match_id)
        # TODO: Remove if all pass
        #message.set_attribute('//fpml:{p}/fpml:tradeIdentifier/fpml:partyReference'.format(p=message.get_trade_type()),
        #                      'href', buyer_le_mservid)
        return message

    @logged()
    def _insert_party_details(self, message, buyer_le, buyer_dsmatchname, seller_le, seller_dsmatchname, custodian_le,
                              custodian_dsmatchname):
        """

        """
        # Remove existing nodes prior to updates
        message.import_fragment_before('//fpml:party[1]', '<party_placeholder/>')
        message.remove_node('//fpml:party')

        # add buyer info to party fragment
        buyer_ds_match_id = self.community.get_property_of_legal_entity(buyer_le, 'DSMatchId')
        buyer_ds_match_name = self.community.get_property_of_participant(buyer_dsmatchname, 'LongPartName')
        party_fragment = """
            <party id="{id}">
                <partyId partyIdScheme="MarkitSERV">{id}</partyId>
                <partyName>{name}</partyName>
            </party>
        """.format(id=buyer_ds_match_id, name=buyer_ds_match_name)
        buyer_party = self.parameters.get_parameter('__Buyer')
        set_data_for_party(buyer_party, 'le_name', buyer_ds_match_name)
        set_data_for_party(buyer_party, 'le_mservid', buyer_ds_match_id)
        set_data_for_party(buyer_party, 'le_code', self.community.get_property_of_legal_entity(buyer_le, 'MS Entity ID'))

        # add seller info to party fragment
        seller_ds_match_id = self.community.get_property_of_legal_entity(seller_le, 'DSMatchId')
        seller_ds_match_name = self.community.get_property_of_participant(seller_dsmatchname, 'LongPartName')
        party_fragment += """
            <party id="{id}">
                <partyId partyIdScheme="MarkitSERV">{id}</partyId>
                <partyName>{name}</partyName>
            </party>
        """.format(id=seller_ds_match_id, name=seller_ds_match_name)
        seller_party = self.parameters.get_parameter('__Seller')
        set_data_for_party(seller_party, 'le_name', seller_ds_match_name)
        set_data_for_party(seller_party, 'le_mservid', seller_ds_match_id)
        set_data_for_party(seller_party, 'le_code', self.community.get_property_of_legal_entity(seller_le, 'MS Entity ID'))

        # add custodian info to party fragment
        custodian_ds_match_id = self.community.get_property_of_legal_entity(custodian_le, 'DSMatchId')
        custodian_ds_match_name = self.community.get_property_of_participant(custodian_dsmatchname, 'LongPartName')
        party_fragment += """
            <party id="{id}">
                <partyId partyIdScheme="MarkitSERV">{id}</partyId>
                <partyName>{name}</partyName>
            </party>
        """.format(id=custodian_ds_match_id, name=custodian_ds_match_name)

        # insert party fragment
        party_fragment = '<to_be_removed>{}</to_be_removed>'.format(party_fragment)
        message.import_fragment_after('//fpml:confirmationStatus/fpml:party_placeholder', party_fragment)

        # remove unnecessary tags
        out = message.print_xml().replace('<to_be_removed>', '')
        out = out.replace('</to_be_removed>', '')
        out = out.replace('<party_placeholder/>', '')
        message.xml = message.load_xml(out)

        return message

    @logged()
    def construct_unconfirmed_exercise_message(self, submitting_party, buyer_le=None, buyer_dsmatchname=None,
                                               seller_le=None, seller_dsmatchname=None,
                                               custodian_le=None, custodian_dsmatchname=None,
                                               partial_exercise=None, deal_id=None):
        """
        Construct an unconfirmed message for either an exercise or an expiry event
        """
        assertFXOEOnly(self.parameters)

        assertIsNotNone(buyer_le, msg='buyer_le must be specified when submitting over MQ.')
        assertIsNotNone(seller_le, msg='seller_le must be specified when submitting over MQ.')
        assertIsNotNone(custodian_le, msg='custodian_le must be specified when submitting over MQ.')
        assertInList(submitting_party.lower(), ['buyer', 'seller'], msg='submitting_party must be buyer or seller')

        event_xml = FXXMLMessage(path_join(self.base_path, 'TradeData', 'FXOE', 'FX Option',
                                           'FXOption_Exercise_Unconfirmed.xml'))

        event_xml = self._readdress_event_message(event_xml, buyer_le=buyer_le, buyer_dsmatchname=buyer_dsmatchname,
                                                  seller_le=seller_le, seller_dsmatchname=seller_dsmatchname,
                                                  custodian_le=custodian_le, custodian_dsmatchname=custodian_dsmatchname)

        party_info = self.parameters.get_parameter('__{}'.format(submitting_party.lower()))

        # Add in a unique value into tag <inReplyTo messageIdScheme="MessageID">
        unique_id = event_xml.update_trade_with_reply_to()
        self.parameters.add_parameter('Exercise_UniqueId', unique_id)

        # Update tags specific to this party
        common_path = '//fpml:assertedEvent/fpml:optionExercise/fpml:tradeIdentifier'

        # Update partyReference
        event_xml.set_attribute('{cp}/fpml:partyReference'.format(cp=common_path), 'href',
                                get_data_from_party(party_info, 'le_mservid'))

        # Update Trade_Ref_Nbr
        event_xml.set_value('{cp}/fpml:tradeId[@tradeIdScheme="TradeRefNbr"]'.format(cp=common_path),
                            get_data_from_party(party_info, 'trade_ref_nbr'))

        # Insert Match Id
        event_xml.set_value('{cp}/fpml:tradeId[@tradeIdScheme="MatchID"]'.format(cp=common_path),
                            get_data_from_party(party_info, 'match_id'))

        # Update Supplement
        try:
            supplement = get_data_from_party(party_info, 'trade_ref_nbr_supplement')
        except AttributeError:
            supplement = get_data_from_party(party_info, 'trade_ref_nbr')[:16]
            set_data_for_party(party_info, 'trade_ref_nbr_supplement', supplement)

        event_xml.set_value('{cp}/fpml:tradeId[@tradeIdScheme="TradeRefNbrSupplement"]'.format(cp=common_path),
                            supplement)

        # Update Exercise tags
        event_xml.set_value('//fpml:optionExercise/fpml:exerciseDate', format_datetime(date_=get_todays_datetime()))
        event_xml.set_value('//fpml:optionExercise/fpml:exerciseTime', format_datetime(date_=get_todays_datetime(),
                                                                                       format_='%H:%M:%S'))

        if partial_exercise:
            # Remove any reference to full
            if event_xml.has_node('//fpml:optionExercise/fpml:fullExercise'):
                event_xml.remove_node('//fpml:optionExercise/fpml:fullExercise')
            partial_fragment = self.construct_partial_exercise_fragment(deal_id=deal_id, sequence_number=1,
                                                                        partial_percentage=partial_exercise)
            event_xml.import_fragment_after('//fpml:optionExercise/fpml:exerciseTime', partial_fragment)

            out = event_xml.print_xml().replace('<to_be_removed>', '').replace('</to_be_removed>', '')
            event_xml.xml = event_xml.load_xml(out)
        else:
            # Remove any reference to partial
            if event_xml.has_node('//fpml:exerciseInNotionalAmount'):
                event_xml.remove_node('//fpml:exerciseInNotionalAmount')
            if event_xml.has_node('//fpml:outstandingNotionalAmount'):
                event_xml.remove_node('//fpml:outstandingNotionalAmount')
            event_xml.set_value('//fpml:optionExercise/fpml:fullExercise', 'true')

        event_xml.set_value('//fpml:header/fpml:creationTimestamp', creation_timestamp())

        return event_xml

    @logged()
    def construct_unconfirmed_expiry_message(self, submitting_party, buyer_le=None, buyer_dsmatchname=None,
                                             seller_le=None, seller_dsmatchname=None,
                                             custodian_le=None, custodian_dsmatchname=None):
        """
        Construct an unconfirmed message for an expiry event
        """
        assertFXOEOnly(self.parameters)

        assertIsNotNone(buyer_le, msg='buyer_le must be specified when submitting over MQ.')
        assertIsNotNone(seller_le, msg='seller_le must be specified when submitting over MQ.')
        assertIsNotNone(custodian_le, msg='custodian_le must be specified when submitting over MQ.')
        assertInList(submitting_party.lower(), ['buyer', 'seller'], msg='submitting_party must be buyer or seller')

        event_xml = FXXMLMessage(path_join(self.base_path, 'TradeData', 'FXOE', 'FX Option',
                                           'FXOption_Expiry_Unconfirmed.xml'))

        self._readdress_event_message(event_xml, buyer_le=buyer_le, buyer_dsmatchname=buyer_dsmatchname,
                                      seller_le=seller_le, seller_dsmatchname=seller_dsmatchname,
                                      custodian_le=custodian_le, custodian_dsmatchname=custodian_dsmatchname)

        party_info = self.parameters.get_parameter('__{}'.format(submitting_party.lower()))

        # Add in a unique value into tag <inReplyTo messageIdScheme="MessageID">
        unique_id = event_xml.update_trade_with_reply_to()
        self.parameters.add_parameter('Expiry_UniqueId', unique_id)

        # Update tags specific to this party
        common_path = '//fpml:assertedEvent/fpml:optionExpiry/fpml:tradeIdentifier'

        # Update partyReference
        event_xml.set_attribute('{cp}/fpml:partyReference'.format(cp=common_path), 'href',
                                get_data_from_party(party_info, 'le_mservid'))

        # Update Trade_Ref_Nbr
        event_xml.set_value('{cp}/fpml:tradeId[@tradeIdScheme="TradeRefNbr"]'.format(cp=common_path),
                            get_data_from_party(party_info, 'trade_ref_nbr'))

        # Insert Match Id
        event_xml.set_value('{cp}/fpml:tradeId[@tradeIdScheme="MatchID"]'.format(cp=common_path),
                            get_data_from_party(party_info, 'match_id'))

        # Update Supplement
        try:
            supplement = get_data_from_party(party_info, 'trade_ref_nbr_supplement')
        except AttributeError:
            supplement = get_data_from_party(party_info, 'trade_ref_nbr')[:16]
            set_data_for_party(party_info, 'trade_ref_nbr_supplement', supplement)
        event_xml.set_value('{cp}/fpml:tradeId[@tradeIdScheme="TradeRefNbrSupplement"]'.format(cp=common_path),
                            supplement)

        # Update Expiry specific tags
        event_xml.set_value('//fpml:optionExpiry/fpml:date', format_datetime(date_=get_todays_datetime()))
        event_xml.set_value('//fpml:optionExpiry/fpml:time', format_datetime(date_=get_todays_datetime(),
                                                                             format_='%H:%M:%S'))

        #  update creationTimestamp tag with real-time value
        event_xml.set_value('//fpml:header/fpml:creationTimestamp', creation_timestamp())

        return event_xml

    @logged()
    def construct_alleged_event_message(self, unconfirmed_event_id, sequence_number):
        """
        Construct an alleged message for either an exercise or an expiry event from the unconfirmed message
        """
        # Find unconfirmed submission file
        file_pattern = os.path.join(
            self.parameters.get_parameter('MQRequestMessages'),
            '{i}_{s}_*_confirmationStatus_Unconfirmed.xml'.format(i=unconfirmed_event_id,
                                                                  s=sequence_number))
        unconfirmed_match = self._get_files_matching_pattern(file_pattern)[0]
        self.log.info('Using Unconfirmed file: {}'.format(unconfirmed_match))

        event_xml = FXXMLMessage(unconfirmed_match)

        sentTo_id = event_xml.get_value('//fpml:header/fpml:sendTo')
        event_xml.set_sendTo('CounterpartyID', sentTo_id)
        event_xml.set_status('Alleged')
        event_xml.rename_node('//fpml:assertedEvent', 'allegedEvent')

        #  update creationTimestamp tag with real-time value
        event_xml.set_value('//fpml:header/fpml:creationTimestamp', creation_timestamp())

        return event_xml

    def construct_confirmed_exercise_message(self, unconfirmed_event_id, sequence_number, party_role=''):
        """
        Construct a confirmed message for exercise from the unconfirmed message for
        either buyer or seller
        """
        assertFXOEOnly(self.parameters)
        assertInList(party_role.lower(), ['buyer', 'seller'], msg='party_role must be a valid value.')

        # Find unconfirmed submission file
        file_pattern = os.path.join(
            self.parameters.get_parameter('MQRequestMessages'),
            '{i}_{s}_*_confirmationStatus_Unconfirmed.xml'.format(i=unconfirmed_event_id,
                                                                  s=sequence_number))
        unconfirmed_match = self._get_files_matching_pattern(file_pattern)[0]
        self.log.info('Using Unconfirmed file: {}'.format(unconfirmed_match))

        exercise_xml = FXXMLMessage(unconfirmed_match)

        proposed_fragment = exercise_xml.get_fragment('assertedEvent')
        proposed_fragment = proposed_fragment.replace('assertedEvent', 'proposedMatch')

        # Add proposed fragment into xml
        exercise_xml.import_fragment_after('//fpml:assertedEvent', proposed_fragment)

        # Work out party info
        if party_role == 'seller':
            # Update assertEvent section with details of Seller
            assertedEvent_party = self.parameters.get_parameter('__Seller')
            # Update proposedMatch section with details of Buyer
            proposedMatch_party = self.parameters.get_parameter('__Buyer')
        else:
            # Update assertEvent section with details of Buyer
            assertedEvent_party = self.parameters.get_parameter('__Buyer')
            # Update proposedMatch section with details of Seller
            proposedMatch_party = self.parameters.get_parameter('__Seller')

        # Now update assertedEvent fragment
        fragments = [['assertedEvent', assertedEvent_party],
                     ['proposedMatch', proposedMatch_party]]
        common_path = 'fpml:optionExercise/fpml:tradeIdentifier'

        for parent_tag, party_info in fragments:
            # Update partyReference
            exercise_xml.set_attribute('//fpml:{pt}/{cp}/fpml:partyReference'.format(
                pt=parent_tag,
                cp=common_path), 'href', get_data_from_party(party_info, 'le_mservid'))

            # Update Trade_Ref_Nbr
            exercise_xml.set_value('//fpml:{pt}/{cp}/fpml:tradeId[@tradeIdScheme="TradeRefNbr"]'.format(
                pt=parent_tag,
                cp=common_path), get_data_from_party(party_info, 'trade_ref_nbr'))

            # Insert Match Id
            exercise_xml.set_value('//fpml:{pt}/{cp}/fpml:tradeId[@tradeIdScheme="MatchID"]'.format(
                pt=parent_tag,
                cp=common_path), get_data_from_party(party_info, 'match_id'))

            # Update Supplement
            try:
                supplement = get_data_from_party(party_info, 'trade_ref_nbr_supplement')
            except AttributeError:
                supplement = get_data_from_party(party_info, 'trade_ref_nbr')[:16]
                set_data_for_party(party_info, 'trade_ref_nbr_supplement', supplement)
            exercise_xml.set_value('//fpml:{pt}/{cp}/fpml:tradeId[@tradeIdScheme="TradeRefNbrSupplement"]'.format(
                pt=parent_tag,
                cp=common_path), supplement)

        exercise_xml.set_status('Confirmed')
        exercise_xml.set_value('//fpml:header/fpml:creationTimestamp', creation_timestamp())

        return exercise_xml

    def construct_confirmed_expiry_message(self, unconfirmed_event_id, sequence_number, party_role=''):
        """
        Construct a confirmed message for expiry from the unconfirmed message for
        either buyer or seller
        """
        assertFXOEOnly(self.parameters)
        assertInList(party_role.lower(), ['buyer', 'seller'], msg='party_role must be a valid value.')

        # Find unconfirmed submission file
        file_pattern = os.path.join(
            self.parameters.get_parameter('MQRequestMessages'),
            '{i}_{s}_*_confirmationStatus_Unconfirmed.xml'.format(i=unconfirmed_event_id,
                                                                  s=sequence_number))
        unconfirmed_match = self._get_files_matching_pattern(file_pattern)[0]
        self.log.info('Using Unconfirmed file: {}'.format(unconfirmed_match))

        expiry_xml = FXXMLMessage(unconfirmed_match)

        proposed_fragment = expiry_xml.get_fragment('assertedEvent')
        proposed_fragment = proposed_fragment.replace('assertedEvent', 'proposedMatch')

        # Add proposed fragment into xml
        expiry_xml.import_fragment_after('//fpml:assertedEvent', proposed_fragment)

        # Work out party info
        if party_role == 'seller':
            # Update assertEvent section with details of Seller
            assertedEvent_party = self.parameters.get_parameter('__Seller')
            # Update proposedMatch section with details of Buyer
            proposedMatch_party = self.parameters.get_parameter('__Buyer')
        else:
            # Update assertEvent section with details of Buyer
            assertedEvent_party = self.parameters.get_parameter('__Buyer')
            # Update proposedMatch section with details of Seller
            proposedMatch_party = self.parameters.get_parameter('__Seller')

        # Now update assertedEvent fragment
        fragments = [['assertedEvent', assertedEvent_party],
                     ['proposedMatch', proposedMatch_party]]
        common_path = 'fpml:optionExpiry/fpml:tradeIdentifier'

        for parent_tag, party_info in fragments:
            # Update partyReference
            expiry_xml.set_attribute('//fpml:{pt}/{cp}/fpml:partyReference'.format(
                pt=parent_tag,
                cp=common_path), 'href', get_data_from_party(party_info, 'le_mservid'))

            # Update Trade_Ref_Nbr
            expiry_xml.set_value('//fpml:{pt}/{cp}/fpml:tradeId[@tradeIdScheme="TradeRefNbr"]'.format(
                pt=parent_tag,
                cp=common_path), get_data_from_party(party_info, 'trade_ref_nbr'))

            # Insert Match Id
            expiry_xml.set_value('//fpml:{pt}/{cp}/fpml:tradeId[@tradeIdScheme="MatchID"]'.format(
                pt=parent_tag,
                cp=common_path), get_data_from_party(party_info, 'match_id'))

            # Update Supplement
            try:
                supplement = get_data_from_party(party_info, 'trade_ref_nbr_supplement')
            except AttributeError:
                supplement = get_data_from_party(party_info, 'trade_ref_nbr')[:16]
                set_data_for_party(party_info, 'trade_ref_nbr_supplement', supplement)
            expiry_xml.set_value('//fpml:{pt}/{cp}/fpml:tradeId[@tradeIdScheme="TradeRefNbrSupplement"]'.format(
                pt=parent_tag,
                cp=common_path), supplement)

        expiry_xml.set_status('Confirmed')

        #  update creationTimestamp tag with real-time value
        expiry_xml.set_value('//fpml:header/fpml:creationTimestamp', creation_timestamp())

        return expiry_xml

    @logged()
    def construct_mismatch_event_message(self, unconfirmed_event_id, sequence_number, party_role='',
                                         status='Mismatched', supplement=None):
        """
        Construct a mismatch message for either an exercise or an expiry event from the unconfirmed message for
        either buyer or seller
        """
        assertFXOEOnly(self.parameters)
        assertInList(party_role.lower(), ['buyer', 'seller'], msg='party_role must be a valid value.')

        optionExercise_party = self.parameters.get_parameter('__Buyer')
        optionExpire_party = self.parameters.get_parameter('__Seller')

        # Determine parent tag for each fragment
        if party_role == 'buyer':
            optionExercise_parent = 'assertedEvent'
            optionExpiry_parent = 'proposedMatch'
        else:
            optionExercise_parent = 'proposedMatch'
            optionExpiry_parent = 'assertedEvent'

        # Find unconfirmed submission file
        file_pattern = os.path.join(
            self.parameters.get_parameter('MQRequestMessages'),
            '{i}_{s}_*_confirmationStatus_Unconfirmed.xml'.format(i=unconfirmed_event_id,
                                                                  s=sequence_number))
        unconfirmed_match = self._get_files_matching_pattern(file_pattern)[0]
        self.log.info('Using Unconfirmed file: {}'.format(unconfirmed_match))

        # Load unconfirmed file into XML object
        event_xml = FXXMLMessage(unconfirmed_match)

        # Get optionExercise fragment from src
        option_exercise_fragment = event_xml.get_fragment('optionExercise')
        option_exercise_fragment = '<{pt}>{fr}</{pt}>'.format(pt=optionExercise_parent, fr=option_exercise_fragment)

        # Construct optionExpire fragment
        option_expiry_fragment = self.construct_optionExpiry_fragment(
            party_id=get_data_from_party(optionExpire_party, 'le_mservid'),
            trade_reference=get_data_from_party(optionExpire_party, 'trade_ref_nbr'),
            match_id=get_data_from_party(optionExpire_party, 'match_id'),
            trade_supplement=get_data_from_party(optionExpire_party, 'trade_ref_nbr_supplement'))
        option_expiry_fragment = '<{pt}>{fr}</{pt}>'.format(pt=optionExpiry_parent, fr=option_expiry_fragment)

        # Remove existing assertedEvent tag
        event_xml.remove_node('//fpml:assertedEvent')

        # Insert fragments according to parent
        if optionExercise_parent == 'assertedEvent':
            event_xml.import_fragment_after('//fpml:status', option_exercise_fragment)
            event_xml.import_fragment_after('//fpml:assertedEvent', option_expiry_fragment)
        else:
            event_xml.import_fragment_after('//fpml:status', option_expiry_fragment)
            event_xml.import_fragment_after('//fpml:assertedEvent', option_exercise_fragment)

        event_xml.set_status(status)
        event_xml.set_value('//fpml:header/fpml:creationTimestamp', creation_timestamp())

        out = event_xml.print_xml().replace('<to_be_removed>', '').replace('</to_be_removed>', '')
        event_xml.xml = event_xml.load_xml(out)

        return event_xml

    @logged()
    def construct_optionExercise_fragment(self, party_id, trade_reference, match_id, trade_supplement, exercise_date,
                                          exercise_time, full_exercise):
        """
        Constructs and returns an optionExercise fragment
        """
        fragment = """
            <optionExercise>
                {ti}
                <exerciseDate>{dt}</exerciseDate>
                <exerciseTime>{tm}</exerciseTime>
                <fullExercise>{fe}</fullExercise>
            </optionExercise>
        """.format(ti=self.construct_tradeIdentifier_fragment(party_id, trade_reference, match_id, trade_supplement),
                   dt=exercise_date,
                   tm=exercise_time,
                   fe=full_exercise)
        return fragment

    @logged()
    def construct_optionExpiry_fragment(self, party_id, trade_reference, match_id, trade_supplement):
        """
        Constructs and returns an optionExercise fragment
        """
        fragment = """
            <optionExpiry>
                {ti}
                <date>{dt}</date>
                <time>{tm}</time>
            </optionExpiry>
        """.format(ti=self.construct_tradeIdentifier_fragment(party_id, trade_reference, match_id, trade_supplement),
                   dt=format_datetime(date_=get_todays_datetime()),
                   tm='00:00:00')
        return fragment

    @logged()
    def construct_tradeIdentifier_fragment(self, party_id, trade_reference, match_id, trade_supplement):
        """
        Constructs and returns the tradeIdentifier fragment
        """
        fragment = """
            <tradeIdentifier>
                <partyReference href="{ph}"/>
                <tradeId tradeIdScheme="TradeRefNbr">{tr}</tradeId>
                <tradeId tradeIdScheme="MatchID">{mi}</tradeId>
                <tradeId tradeIdScheme="TradeRefNbrSupplement">{ts}</tradeId>
            </tradeIdentifier>
        """.format(ph=party_id,
                   tr=trade_reference,
                   mi=match_id,
                   ts=trade_supplement)
        return fragment

    @logged()
    def construct_partial_exercise_fragment(self, deal_id, sequence_number, partial_percentage):
        """
        Constructs and returns the partial exercise fragment
        """
        # Find the unconfirmed trade in order to get necessary details
        file_pattern = os.path.join(
            self.parameters.get_parameter('MQRequestMessages'),
            '{i}_{s}_*_confirmationStatus_Unconfirmed.xml'.format(i=deal_id,
                                                                  s=sequence_number))
        unconfirmed_match = self._get_files_matching_pattern(file_pattern)[0]
        self.log.info('Using Unconfirmed file: {}'.format(unconfirmed_match))

        unconfirmed_xml = FXXMLMessage(unconfirmed_match)
        currency = unconfirmed_xml.get_value('//fpml:putCurrencyAmount/fpml:currency')
        total = float(unconfirmed_xml.get_value('//fpml:putCurrencyAmount/fpml:amount'))

        #  TODO: Formatting of numbers
        partial_amount = (total / 100.0) * float(partial_percentage)
        remaining_amount = total - partial_amount

        fragment = """
            <to_be_removed>
                <exerciseInNotionalAmount>
                    <currency>{ccy}</currency>
                    <amount>{p}</amount>
                </exerciseInNotionalAmount>
                <outstandingNotionalAmount>
                    <currency>{ccy}D</currency>
                    <amount>{r}</amount>
                </outstandingNotionalAmount>
            </to_be_removed>
            """.format(ccy=currency, p=partial_amount, r=remaining_amount)
        return fragment

    @logged()
    def construct_confirmed_timestamp_fragment(self, party_role, timestamp):
        """
        Constructs confirmed timestamp fragment
        """
        le_mservid = get_data_from_party(self.parameters.get_parameter('__{pr}'.format(pr=party_role)), 'le_mservid')

        fragment = """
             <partyTradeInformation>
                <partyReference href="{le}"/>
                    <timestamps>
                        <confirmed>{ts}</confirmed>
                   </timestamps>
             </partyTradeInformation>""".format(le=le_mservid, ts=timestamp)

        return fragment

    @logged()
    def construct_termination_fragment(self, party_role, type):
        """
        constructs the termination fragments and returns it
        """
        fragment = """
            <termination>
                {ti}
                <agreementDate>{ad}</agreementDate>
                <effectiveDate>{ed}</effectiveDate>
            </termination>
        """.format(ti=self.construct_tradeIdentifier_fragment(
            party_id=get_data_from_party(party_role, 'le_mservid'),
            trade_reference=get_data_from_party(party_role, 'trade_ref_nbr'),
            match_id=get_data_from_party(party_role, 'match_id'),
            trade_supplement=type),
                   ad=format_datetime(date_=get_todays_datetime()),
                   ed=format_datetime(date_=get_todays_datetime()))

        return fragment

    @logged()
    def construct_termination_with_fee_fragment(self, fee_amount, fee_currency):
        """
        constructs the payment fragment when termination type=WithFee
        """
        fragment = """
            <payment>
                <payerPartyReference href="{payer}"/>
                <receiverPartyReference href="{receiver}"/>
                <paymentAmount>
                    <currency>{fee_cr}</currency>
                    <amount>{fee_amt}</amount>
                </paymentAmount>
                <paymentDate>
                    <unadjustedDate>{dt}</unadjustedDate>
                    <dateAdjustments>
                        <businessDayConvention>NONE</businessDayConvention>
                    </dateAdjustments>
                </paymentDate>
            </payment>
            """.format(payer=get_data_from_party(self.parameters.get_parameter('__buyer'), 'le_mservid'),
                       receiver=get_data_from_party(self.parameters.get_parameter('__seller'), 'le_mservid'),
                       fee_cr=fee_currency,
                       fee_amt=fee_amount,
                       dt=format_datetime(date_=get_todays_datetime()))

        return fragment
    @logged()
    def construct_unconfirmed_termination(self, party_role, type, fee_amount, fee_currency):
        """
        Constructs the unconfirmed termination xml from unconfirmed trade message
        """
        assertFXOEOnly(self.parameters)

        # 1. Use Mismatch message
        unconfirmed_termination_xml = FXXMLMessage(self.parameters.get_parameter('unconfirmedtrade'))

        # 2. fetch the parts that are required
        put_currency_fragment = unconfirmed_termination_xml.get_fragment('putCurrencyAmount')
        call_currency_fragment = unconfirmed_termination_xml.get_fragment('callCurrencyAmount')

        # 3. remove unwanted parts from xml
        unconfirmed_termination_xml.remove_node('//fpml:assertedEvent/fpml:trade')

        # 4. format fetched fragments as per requirement
        put_currency_fragment = put_currency_fragment.replace('putCurrencyAmount', 'changeInNotionalAmount')
        call_currency_fragment = call_currency_fragment.replace('callCurrencyAmount', 'changeInNotionalAmount')
        outstanding_put_fragment = put_currency_fragment.replace('changeInNotionalAmount', 'outstandingNotionalAmount')
        outstanding_call_fragment = call_currency_fragment.replace('changeInNotionalAmount',
                                                                   'outstandingNotionalAmount')

        # 3. construct termination fragment
        termination_fragment = self.construct_termination_fragment(party_role=party_role,
                                                                   type=type)

        # 4. Import the fragments in xml
        unconfirmed_termination_xml.import_fragment_under('//fpml:assertedEvent',
                                                          termination_fragment)
        unconfirmed_termination_xml.import_fragment_after('//fpml:assertedEvent/fpml:termination/fpml:effectiveDate',
                                                          put_currency_fragment)
        unconfirmed_termination_xml.import_fragment_after(
            '//fpml:assertedEvent/fpml:termination/fpml:changeInNotionalAmount',
            call_currency_fragment)
        unconfirmed_termination_xml.import_fragment_after(
            '//fpml:assertedEvent/fpml:termination/fpml:changeInNotionalAmount',
            outstanding_put_fragment)
        unconfirmed_termination_xml.import_fragment_after(
            '//fpml:assertedEvent/fpml:termination/fpml:outstandingNotionalAmount',
            outstanding_call_fragment)
        unconfirmed_termination_xml.set_values(
            '//fpml:assertedEvent/fpml:termination/fpml:outstandingNotionalAmount/fpml:amount',
            '0')

        # 5. construct Termination-WithFee fragment
        if type=='TERMWITHFEE':
            termination_with_fee_fragment = self.construct_termination_with_fee_fragment(fee_amount=fee_amount,
                                                                                         fee_currency=fee_currency)
            unconfirmed_termination_xml.import_fragment_after('//fpml:assertedEvent/fpml:termination/fpml:effectiveDate',
                                                              termination_with_fee_fragment)

        # 6. add creation timestamp
        unconfirmed_termination_xml.set_value('//fpml:header/fpml:creationTimestamp', creation_timestamp())

        return unconfirmed_termination_xml

    @logged()
    def construct_confirmed_termination_message(self, match_id, party_role):
        """
        Constructs a ConfirmedTermination message from an UnconfirmedTermination message
        """

        assertFXOEOnly(self.parameters)
        confirmed_xml = FXXMLMessage(self.parameters.get_parameter('UnconfirmedTermination'))

        # 1. Construct asserted event fragment for termination event
        proposed_fragment = confirmed_xml.get_fragment('assertedEvent')
        proposed_fragment = proposed_fragment.replace('assertedEvent', 'proposedMatch')

        match_id = confirmed_xml.generate_match_id(match_id)
        set_data_for_party(self.parameters.get_parameter('__Buyer'), 'match_id', match_id)
        set_data_for_party(self.parameters.get_parameter('__Seller'), 'match_id', match_id)

        # Add proposed fragment into xml
        confirmed_xml.import_fragment_after('//fpml:assertedEvent', proposed_fragment)

        # Work out party info
        if party_role == 'seller':
            # Update assertEvent section with details of Seller
            assertedEvent_party = self.parameters.get_parameter('__Seller')
            # Update proposedMatch section with details of Buyer
            proposedMatch_party = self.parameters.get_parameter('__Buyer')
        else:
            # Update assertEvent section with details of Buyer
            assertedEvent_party = self.parameters.get_parameter('__Buyer')
            # Update proposedMatch section with details of Seller
            proposedMatch_party = self.parameters.get_parameter('__Seller')

        # Now update assertedEvent fragment
        fragments = [['assertedEvent', assertedEvent_party],
                     ['proposedMatch', proposedMatch_party]]
        common_path = 'fpml:termination/fpml:tradeIdentifier'

        for parent_tag, party_info in fragments:
            # Update partyReference
            confirmed_xml.set_attribute('//fpml:{pt}/{cp}/fpml:partyReference'.format(pt=parent_tag,
                                                                                      cp=common_path),
                                        'href', get_data_from_party(party_info, 'le_mservid'))

            # Update Trade_Ref_Nbr
            confirmed_xml.set_value('//fpml:{pt}/{cp}/fpml:tradeId[@tradeIdScheme="TradeRefNbr"]'.format(pt=parent_tag,
                                                                                                         cp=common_path),
                                    get_data_from_party(party_info, 'trade_ref_nbr'))


        # Update creationTimestamp tag with real-time value
        confirmed_xml.set_value('//fpml:header/fpml:creationTimestamp', creation_timestamp())

        confirmed_xml.set_status('Confirmed')

        return confirmed_xml

    @logged()
    def construct_confirmed_bilateral_cancel_message(self, match_id, party_role):
        """
        Constructs ConfirmedBilateralCancel message from UnconfirmedBilateralCancel
        """

        assertFXOEOnly(self.parameters)
        confirmed_xml = FXXMLMessage(self.parameters.get_parameter('UnconfirmedBilateral-Cancel'))

        # 1. Construct proposed event fragment for bilateral-cancellation event
        proposed_fragment = confirmed_xml.get_fragment('assertedEvent')
        proposed_fragment = proposed_fragment.replace('assertedEvent', 'proposedMatch')

        match_id = confirmed_xml.generate_match_id(match_id)
        set_data_for_party(self.parameters.get_parameter('__Buyer'), 'match_id', match_id)
        set_data_for_party(self.parameters.get_parameter('__Seller'), 'match_id', match_id)

        # Add proposed fragment into xml
        confirmed_xml.import_fragment_after('//fpml:assertedEvent', proposed_fragment)

        # Work out party info
        if party_role == 'seller':
            # Update assertedEvent section with details of Seller
            assertedEvent_party = self.parameters.get_parameter('__Seller')
            # Update proposedMatch section with details of Buyer
            proposedMatch_party = self.parameters.get_parameter('__Buyer')
        else:
            # Update assertedEvent section with details of Buyer
            assertedEvent_party = self.parameters.get_parameter('__Buyer')
            # Update proposedMatch section with details of Seller
            proposedMatch_party = self.parameters.get_parameter('__Seller')

        # Now update assertedEvent fragment
        fragments = [['assertedEvent', assertedEvent_party],
                     ['proposedMatch', proposedMatch_party]]
        common_path = 'fpml:withdrawal/fpml:partyTradeIdentifier'

        for parent_tag, party_info in fragments:
            # Update partyReference
            confirmed_xml.set_attribute('//fpml:{pt}/{cp}/fpml:partyReference'.format(pt=parent_tag,
                                                                                      cp=common_path),
                                        'href', get_data_from_party(party_info, 'le_mservid'))

            # Update Trade_Ref_Nbr
            confirmed_xml.set_value('//fpml:{pt}/{cp}/fpml:tradeId[@tradeIdScheme="TradeRefNbr"]'.format(pt=parent_tag,
                                                                                                         cp=common_path),
                                    get_data_from_party(party_info, 'trade_ref_nbr'))


        # Update creationTimestamp tag with real-time value
        confirmed_xml.set_value('//fpml:header/fpml:creationTimestamp', creation_timestamp())

        confirmed_xml.set_status('Confirmed')
        confirmed_xml.set_value('//fpml:header/fpml:creationTimestamp', creation_timestamp())


        return confirmed_xml

    @logged()
    def _construct_unconfirmed_primebroker_trade(self, buyer_le, participant_le, participant_dsmatch_name,
                                                 seller_le, counterparty_le, counterparty_dsmatch_name):
        """
        """
        unconfirmed_primebroker = FXXMLMessage(self.parameters.get_parameter("UnconfirmedTrade"))

        unconfirmed_primebroker = self._insert_primebroker_party_details(message=unconfirmed_primebroker,
                                                                        participant_le=participant_le,
                                                                        participant_dsmatch_name=participant_dsmatch_name,
                                                                        counterparty_le=counterparty_le,
                                                                        counterparty_dsmatch_name=counterparty_dsmatch_name)

        message_fragment = self._construct_unconfirmed_primebroker_fragments(buyer_le=buyer_le,
                                                                            participant_le=participant_le,
                                                                            seller_le=seller_le,
                                                                            counterparty_le=counterparty_le)

        unconfirmed_primebroker.import_fragment_after("//fpml:assertedEvent/fpml:trade/fpml:tradeHeader/"
                                                      "fpml:partyTradeIdentifier", '<party_placeholder/>')

        message_fragment = '<to_be_removed>{}</to_be_removed>'.format(message_fragment)

        unconfirmed_primebroker.import_fragment_after("//fpml:assertedEvent/fpml:trade/fpml:tradeHeader/fpml:party_placeholder",
                                                      message_fragment)
        # remove unnecessary tags
        out = unconfirmed_primebroker.print_xml().replace('<to_be_removed>', '')
        out = out.replace('</to_be_removed>', '')
        out = out.replace('<party_placeholder/>', '')
        unconfirmed_primebroker.xml = unconfirmed_primebroker.load_xml(out)

        return unconfirmed_primebroker

    @logged()
    def _insert_primebroker_party_details(self, message, participant_le, participant_dsmatch_name, counterparty_le,
                                          counterparty_dsmatch_name):
        """
        """
        message.import_fragment_after('//fpml:party[2]', '<party_placeholder/>')

        # add participant primebroker info to party fragment
        participant_ds_match_id = self.community.get_property_of_legal_entity(participant_le, 'DSMatchId')
        participant_ds_match_name = self.community.get_property_of_participant(participant_dsmatch_name, 'LongPartName')
        party_fragment = """
            <party id="{id}">
                <partyId partyIdScheme="MarkitSERV">{id}</partyId>
                <partyName>{name}</partyName>
            </party>""".format(id=participant_ds_match_id, name=participant_ds_match_name)

        participant = self.parameters.get_parameter('__Buyer')
        set_data_for_party(participant, 'participant_le_name', participant_ds_match_name)
        set_data_for_party(participant, 'participant_le_mservid', participant_ds_match_id)
        set_data_for_party(participant, 'participant_le_code',
                           self.community.get_property_of_legal_entity(participant_le, 'MS Entity ID'))

        # add counterparty primebroker info to party fragment
        counterparty_ds_match_id = self.community.get_property_of_legal_entity(counterparty_le, 'DSMatchId')
        counterparty_ds_match_name = self.community.get_property_of_participant(counterparty_dsmatch_name, 'LongPartName')
        party_fragment += """
            <party id="{id}">
                <partyId partyIdScheme="MarkitSERV">{id}</partyId>
                <partyName>{name}</partyName>
            </party>""".format(id=counterparty_ds_match_id, name=counterparty_ds_match_name)
        counterparty = self.parameters.get_parameter('__Seller')
        set_data_for_party(counterparty, 'counterparty_le_name', counterparty_ds_match_name)
        set_data_for_party(counterparty, 'counterparty_le_mservid', counterparty_ds_match_id)
        set_data_for_party(counterparty, 'counterparty_le_code', self.community.get_property_of_legal_entity(counterparty_le, 'MS Entity ID'))

        # insert party fragment
        party_fragment = '<to_be_removed>{}</to_be_removed>'.format(party_fragment)
        message.import_fragment_after('//fpml:confirmationStatus/fpml:party_placeholder', party_fragment)

        # remove unnecessary tags
        out = message.print_xml().replace('<to_be_removed>', '')
        out = out.replace('</to_be_removed>', '')
        out = out.replace('<party_placeholder/>', '')
        message.xml = message.load_xml(out)

        return message

    @logged()
    def _construct_unconfirmed_primebroker_fragments(self, buyer_le, participant_le, seller_le, counterparty_le):
        """
        """
        fragment = """
            <partyTradeInformation>
                <partyReference href="{buyer_ds_match_id}"/>
                <relatedParty>
                    <partyReference href="{participant_pb}"/>
                    <role partyRoleScheme="http://www.fpml.org/coding-scheme/party-role">PrimeBroker</role>
                </relatedParty>
            </partyTradeInformation>
            <partyTradeInformation>
                <partyReference href="{seller_ds_match_id}"/>
                <relatedParty>
                    <partyReference href="{counterparty_pb}"/>
                    <role partyRoleScheme="http://www.fpml.org/coding-scheme/party-role">PrimeBroker</role>
                </relatedParty>
            </partyTradeInformation>""".format(
            buyer_ds_match_id=self.community.get_property_of_legal_entity(buyer_le, 'DSMatchId'),
            participant_pb=self.community.get_property_of_legal_entity(participant_le, 'DSMatchId'),
            seller_ds_match_id=self.community.get_property_of_legal_entity(seller_le, 'DSMatchId'),
            counterparty_pb=self.community.get_property_of_legal_entity(counterparty_le, 'DSMatchId'))

        return fragment

    @logged()
    def _construct_party_trade_identifier_fragment(self, message, utid):
        """
        """
        fragment = """
            <partyTradeIdentifier>
                <issuer issuerIdScheme="http://www.fpml.org/coding-scheme/external/issuer-identifier">MARKITSERV</issuer>
                <tradeId tradeIdScheme="http://www.fpml.org/coding-scheme/external/unique-transaction-identifier">{utid}</tradeId>
            </partyTradeIdentifier>""".format(utid=utid)

        return fragment