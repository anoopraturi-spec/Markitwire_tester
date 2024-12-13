from core.logs import Logger, logged
from platform_unification.trade_messages.trade_messages import (XMLMessageFactory, get_message_type, get_trade_type, get_message_status,
                            get_value_from_confirmationexception_cause)


class MessageKey(object):
    def __init__(self):
        self.log = Logger().get_logger()
        self._initialise_field_info()
        self.confirmationstatus_key = '{mt}::{tt}::{st}::{rt}::{by}::{to}::{ae}::{pm}'
        self.requestconsent_key = '{mt}::{tt}::{by}::{to}::{oe}::{sp}'
        self.confirmationexception_key = '{mt}::{rt}::{by}::{to}::{ae}::{rc}::{dc}'
        self.field_map = {
            'message_type':                                   'mt',
            'trade_type':                                     'tt',
            'status':                                         'st',
            'inreplyto':                                      'rt',
            'sentby':                                         'by',
            'sendto':                                         'to',
            'tradeid_traderefnbr':                            'ae',
            'assertedevent_tradeid_traderefnbr':              'ae',
            'proposedmatch_tradeid_traderefnbr':              'pm',
            'allegedevent_tradeid_traderefnbr':               'ae',
            'amendment_assertedevent_tradeid_traderefnbr':    'ae',
            'amendment_proposedmatch_tradeid_traderefnbr':    'pm',
            'amendment_allegedevent_tradeid_traderefnbr':     'ae',
            'cancellation_assertedevent_tradeid_traderefnbr': 'ae',
            'cancellation_proposedmatch_tradeid_traderefnbr': 'pm',
            'cancellation_allegedevent_tradeid_traderefnbr':  'ae',
            'cancellation_tradeid_traderefnbr':               'ae',
            'term_assertedevent_traderefnbr':                 'ae',
            'term_allegedevent_traderefnbr':                  'ae',
            'term_proposedmatch_traderefnbr':                 'pm',
            'optionexercise_tradeid_traderefnbr':             'oe',
            'optionexercise_tradeid_traderefnbrsupplement':   'sp',
            'reason code':                                    'rc',
            'description':                                    'dc',
            'cdata message id':                               'rt',
            'cdata tradeid_traderefnbr':                      'ae',
        }

    def _initialise_field_info(self):
        self.description_info = {}
        self.regexp_criteria = {}
        self.message = None

    def get_message_description(self, message, queue):
        self._initialise_field_info()
        self._set_description_info(message)
        return '{q}::{m}'.format(q=queue, m=self.message_key.format(**self.description_info))

    def get_message_description_regexp(self, queue, **criteria):
        self._initialise_field_info()
        self._check_criteria(**criteria)
        self._set_message_regexp()
        return '{q}::{m}'.format(q=queue, m=self.message_key.format(**self.description_info))

    def get_message_description_allowed_fields(self):
        self._initialise_field_info()
        return self.field_map.keys()

    def _check_criteria(self, **criteria):
        """
        checks and reformats the supplied criteria
        """
        for key, value in criteria.iteritems():
            self.regexp_criteria[key.lower()] = value

    def _set_message_regexp(self):
        """
        Sets the message regexp based on message type
        """
        if self.regexp_criteria['message_type'].lower() == 'confirmationstatus':
            self.message_key = self.confirmationstatus_key
        elif self.regexp_criteria['message_type'].lower() == 'requestconsent':
            self.message_key = self.requestconsent_key
        elif self.regexp_criteria['message_type'].lower() == 'confirmationexception':
            self.message_key = self.confirmationexception_key
        else:
            self.message_key = ''
        self.regexp_criteria['message_type'] = self.regexp_criteria['message_type'].lower()
        self._update_description_info_with_regexp_criteria()

    def _update_description_info_with_regexp_criteria(self):
        """
        """
        self._default_description_keys(default='(.*)')
        for name_, value_ in self.regexp_criteria.iteritems():
            # if provided name is found in field_map
            if name_ in self.field_map.keys():
                if self.field_map[name_] in self.description_info:
                    self.description_info[self.field_map[name_]] = value_

    def _default_description_keys(self, default='*'):
        keys_ = [k[1:3] for k in self.message_key.split('::')]
        self.description_info = dict((el, default) for el in keys_)

    def _set_description_info(self, message):
        """
        Processes message in order to populate values into the description_info dict
        """
        self._load_message(message)
        message_type = get_message_type(self.message)
        if message_type == 'confirmationstatus':
            self.message_key = self.confirmationstatus_key
            self._default_description_keys()

            self._set_common_message_info()
            self._set_confirmationstatus_message_info()
            self._set_party_message_info()
            self._set_trade_message_info()
            self._set_amendment_message_info()
            self._set_cancellation_message_info()
            self._set_termination_message_info()
        elif message_type == 'requestconsent':
            self.message_key = self.requestconsent_key
            self._default_description_keys()

            self._set_common_message_info()
            self._set_requestconsent_message_info()
            self._set_party_message_info()
            self._set_optionexercise_message_info()
        elif message_type == 'confirmationexception':
            self.message_key = self.confirmationexception_key
            self._default_description_keys()

            self._set_common_message_info()
            self._set_confirmationexception_message_info()
            self._set_party_message_info()
            self._set_exception_message_info()
            self._set_exception_cause_message_info()

    def _load_message(self, message):
        """
        Loads the provided message into an XML Message Object
        """
        self.message = XMLMessageFactory().using(message)

    def _set_common_message_info(self):
        """
        Populates common message info needed to determine other fields and description details
        """
        try:
            self.description_info['mt'] = get_message_type(self.message)
        except Exception as e:
            self.log.error(e)

    def _set_confirmationstatus_message_info(self):
        """
        Populates message info details specific for a confirmation status message
        """
        try:
            self.description_info['tt'] = get_trade_type(self.message)
            self.description_info['st'] = get_message_status(self.message)
            self.description_info['rt'] = self.message.get_field_value('InReplyTo')   # original message id
        except Exception as e:
            self.log.error(e)

    def _set_requestconsent_message_info(self):
        """
        Populates message info details specific for a request consent message
        """
        try:
            self.description_info['tt'] = get_trade_type(self.message)
        except Exception as e:
            self.log.error(e)

    def _set_confirmationexception_message_info(self):
        """
        Populates common message info needed to determine other fields and description details
        """
        try:
            ## Cannot use below while inreplyto tag is not being populated so go get it direct from source of error
            #self.description_info['rt'] = self.message.get_field_value('InReplyTo')   # original message id
            self.description_info['rt'] = get_value_from_confirmationexception_cause('Message Id', self.message.to_xml())
        except Exception as e:
            self.log.error(e)

    def _set_party_message_info(self):
        """
        Populates message address info into description info
        """
        try:
            self.description_info['by'] = self.message.get_field_value('SentBy')
            self.description_info['to'] = self.message.get_field_value('SendTo')
        except Exception as e:
            self.log.error(e)

    def _set_trade_message_info(self):
        """
        Populates message info specific for trade type messages
        """
        if self.description_info['tt'] != 'trade':
            return

        try:
            status = self.description_info['st']
            if status in ['confirmed']:
                self.description_info['ae'] = self.message.get_field_value('assertedEvent_tradeId_TradeRefNbr')
                self.description_info['pm'] = self.message.get_field_value('proposedMatch_tradeId_TradeRefNbr')
            elif status in ['unconfirmed', 'cancelled', 'pending']:
                self.description_info['ae'] = self.message.get_field_value('assertedEvent_tradeId_TradeRefNbr')
            elif status in ['alleged', 'cancel-alleged']:
                self.description_info['ae'] = self.message.get_field_value('allegedEvent_tradeId_TradeRefNbr')
        except Exception as e:
            self.log.error(e)

    def _set_amendment_message_info(self):
        """
        Populates message info specific for amendment type messages
        """
        if self.description_info['tt'] != 'amendment':
            return

        try:
            status = self.description_info['st']
            if status in ['confirmed']:
                self.description_info['ae'] = self.message.get_field_value('amendment_assertedEvent_tradeId_TradeRefNbr')
                self.description_info['pm'] = self.message.get_field_value('amendment_proposedMatch_tradeId_TradeRefNbr')
            elif status in ['unconfirmed', 'cancelled']:
                self.description_info['ae'] = self.message.get_field_value('amendment_assertedEvent_tradeId_TradeRefNbr')
            elif status in ['alleged', 'cancel-alleged']:
                self.description_info['ae'] = self.message.get_field_value('amendment_allegedEvent_tradeId_TradeRefNbr')
            elif status in ['pending']:
                self.description_info['ae'] = self.message.get_field_value('assertedEvent_tradeId_TradeRefNbr')
        except Exception as e:
            self.log.error(e)

    def _set_cancellation_message_info(self):
        """
        Populates message info specific for cancellation type messages
        """
        if self.description_info['tt'] != 'cancel':
            return

        try:
            status = self.description_info['st']
            if status in ['confirmed']:
                self.description_info['ae'] = self.message.get_field_value('cancellation_assertedEvent_tradeId_TradeRefNbr')
                if self.message.has_node(self.message.field_repo.get_field_xpath('cancellation_proposedMatch_tradeId_TradeRefNbr')):
                    self.description_info['pm'] = self.message.get_field_value('cancellation_proposedMatch_tradeId_TradeRefNbr')
            elif status in ['unconfirmed', 'cancelled']:
                self.description_info['ae'] = self.message.get_field_value('cancellation_assertedEvent_tradeId_TradeRefNbr')
            elif status in ['alleged', 'cancel-alleged']:
                self.description_info['ae'] = self.message.get_field_value('cancellation_allegedEvent_tradeId_TradeRefNbr')
            elif status in ['pending']:
                self.description_info['ae'] = self.message.get_field_value('assertedEvent_tradeId_TradeRefNbr')
        except Exception as e:
            self.log.error(e)

    def _set_termination_message_info(self):
        """
        Populates message info specific for termination type messages
        """
        if self.description_info['tt'] != 'term':
            return

        try:
            status = self.description_info['st']
            if status in ['confirmed']:
                self.description_info['ae'] = self.message.get_field_value('term_assertedEvent_traderefnbr')
                self.description_info['pm'] = self.message.get_field_value('term_proposedMatch_traderefnbr')
            elif status in ['unconfirmed', 'cancelled']:
                self.description_info['ae'] = self.message.get_field_value('term_assertedevent_traderefnbr')
            elif status in ['alleged', 'cancel-alleged', 'pending-alleged']:
                self.description_info['ae'] = self.message.get_field_value('term_allegedevent_traderefnbr')
            elif status in ['pending']:
                self.description_info['ae'] = self.message.get_field_value('assertedEvent_tradeId_TradeRefNbr')
        except Exception as e:
            self.log.error(e)

    def _set_optionexercise_message_info(self):
        """
        Populates message info specific for option exercise type messages
        """
        if self.description_info['tt'] != 'exercise':
            return

        try:
            self.description_info['oe'] = self.message.get_field_value('optionExercise_tradeId_TradeRefNbr')
            self.description_info['sp'] = self.message.get_field_value('optionExercise_tradeId_TradeRefNbrSupplement')
        except Exception as e:
            self.log.error(e)

    def _set_exception_message_info(self):
        """
        Populates error details into description info
        """
        try:
            self.description_info['rc'] = self.message.get_field_value('Reason Code')
            self.description_info['dc'] = self.message.get_field_value('Description')
        except Exception as e:
            self.log.error(e)

    def _set_exception_cause_message_info(self):
        """
        Populates details from the exception cause XML
        """
        try:
            # Is cause of message in xml or cdata?
            self.description_info['ae'] = get_value_from_confirmationexception_cause('CAUSE tradeId_TradeRefNbr',
                                                                                     self.message.to_xml())
        except Exception as e:
            self.log.error(e)

