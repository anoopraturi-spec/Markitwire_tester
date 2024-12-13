# Contains all the base class
# from platform_unification.components.mq_gateway.interface import MQGateway_Interface
# from platform_unification.components.requestrouter.interface import RequestRouter_Interface
import random
import os
import hashlib
import time
import json
import re
import requests
import inspect
from nose.tools import eq_
from core.logs import Logger, logged
from core.utils import assertIsNotNone, AutoAssertionError, read_file_contents
from core.base_rest_api import BaseRestAPI
from platform_unification.trade_messages.trade_messages import XMLMessageFactory
from platform_unification.messagegateway.client_app import MessageGatewayClient
from platform_unification.common.env_config import env_config
from platform_unification.trade_messages.trade_messages import get_trade_type
from platform_unification.common.wmq import WMQInterface
from platform_unification.apps.redis_client.redis_client import RedisClient
from platform_unification.trade_messages.message_key.message_key import MessageKey


PARTY_LOWER_LIMIT = 1
PARTY_UPPER_LIMIT = 10


class TestLevelBase(object):
    def __init__(self):
        # include common actions
        self.log = Logger().get_logger()
        self.wmq = ExternalWMQInterface()
        self.get_msg = XMLMessageFactory().using
        self.rest = ComponentInterfaceBase()


class IntegrityLevelBase(TestLevelBase):
    def __init__(self):
        super(IntegrityLevelBase, self).__init__()


class ComponentLevelBase(TestLevelBase):
    def __init__(self):
        super(ComponentLevelBase, self).__init__()
        self.rest = RESTComponentInterface()


class IntegrationLevelBase(TestLevelBase):
    def __init__(self):
        super(IntegrationLevelBase, self).__init__()


class FunctionalLevelBase(TestLevelBase):
    # The primary focus of this class is to collect all component functionality in one place.
    # This way new components can be added into a single class and can be called from any inherited sub class
    def __init__(self):
        from platform_unification.common.db_connections import raw_persistence_db
        super(FunctionalLevelBase, self).__init__()
        self.raw_persistence_db = raw_persistence_db
        self.rest = RESTComponentInterface()

    @classmethod
    def setUpClass(cls):
        cls.msg_key = MessageKey()
        cls.redisc = RedisClient()

    def __del__(self):
        self.log.debug('Cleaning up connections')
        self.raw_persistence_db.closing_db()

    def _submit_message_to_wmq(self, queue, message):
        """
        Submits a message to WebSphere MQ
        """
        if not queue:
            queue = env_config.default_in_queue
        self.wmq.submit_message(message=message, queue_name=queue)
        return message

    @logged()
    def _read_response_message(self, queue=None, **kwargs):
        """
        Constructs a message key regexp to check against redis db
        """
        if not queue:
            queue = env_config.default_out_queue

        # All keys to lowercase
        criteria = dict()
        for key, value in kwargs.iteritems():
            criteria[key.lower()] = value
        if 'message_type' not in criteria:
            # default message type
            criteria['message_type'] = 'confirmationstatus'
        if 'status' in criteria:
            # ensure status is lowercase
            criteria['status'] = criteria['status'].lower()

        allowed = self.msg_key.get_message_description_allowed_fields()
        for key in criteria:
            assert key in allowed

        pattern = self.msg_key.get_message_description_regexp(queue, **criteria)
        self.log.debug('Message Pattern: {p}'.format(p=pattern))
        return self.redisc.get_entry_matching('{p}'.format(p=pattern))

    @logged()
    def Submit_New_Trade_To_MQ(self, trade_message_, updates_=None, switch_party_=None, forceId=None, queue=None):
        """Submit a new trade to MQ
        a.Switch the party based upon switch_party
        b.Update the trade with updates_"""
        if not updates_: updates_ = dict()

        original_updates = dict(updates_)

        trade_message = self._read_trade_message(trade_message_)

        trade_message = self._set_parties(trade_message, switch_party_, forceId)

        self._add_switch_parties_into_updates(trade_message, original_updates, switch_party_)

        xml = self._load_trade_message(trade_message)

        xml._of_type_trade_new(with_updates_=original_updates, switch_party_=switch_party_)

        xml.include_testdetails_on_trade({'TestCase': self._get_executing_testname()})

        return self._submit_message_to_wmq(queue=queue, message=xml.to_xml())

    @logged()
    def Submit_Modified_Trade_To_MQ(self, trade_message_, updates_=None, queue=None):
        """
        Helper function to prepare modified XML message for submission over MQ
        """

        if not updates_: updates_ = dict()

        original_updates = dict(updates_)

        original_updates.update({
            'sendTo': self.Get_Value_From_Message(trade_message_, 'sendTo'),
            'sentBy': self.Get_Value_From_Message(trade_message_, 'sentBy'),
            'partyTradeIdentifier_partyReference': self.Get_Value_From_Message(trade_message_, 'sentBy')})

        trade = self.get_msg(from_=trade_message_).of_type(type_='Trade', status_='Modify',
                                                           with_updates_=original_updates)

        trade.include_testdetails_on_trade({'TestCase': self._get_executing_testname()})

        return self._submit_message_to_wmq(queue=queue, message=trade.to_xml())

    @logged()
    def Submit_Cancelled_Trade_To_MQ(self, trade_message_, updates_=None, queue=None):
        """
        Helper function to prepare cancellation XML message for submission over MQ
        """
        trade = self.get_msg(from_=trade_message_).of_type(type_='Trade', status_='Cancel',
                                                           with_updates_=updates_)

        trade.include_testdetails_on_trade({'TestCase': self._get_executing_testname()})

        return self._submit_message_to_wmq(queue=queue, message=trade.to_xml())

    @logged()
    def Submit_Confirmed_New_Trade(self, trade_message, updates=None, queue=None):
        """ Submit a new Trade and take it to Confirmed status """

        t1 = self.Submit_New_Trade_To_MQ(trade_message, updates, queue=queue)

        t2 = self.Submit_New_Trade_To_MQ(t1, updates, switch_party_=True, queue=queue)

        c1 = self.GetConfirmedMessage(t1, t2, queue=queue)

        c2 = self.GetConfirmedMessage(t2, t1, queue=queue)

        return t1, t2, c1.to_xml(), c2.to_xml()

    @logged()
    def Submit_Amendment_Trade_To_MQ(self, trade, trade_ref_no=None, match_id=None, switch_party=None,
                                     updates=None, fee_flag=True, queue=None):
        """ submit a new amendment trade"""

        xml = self._construct_amendment_xml(trade, trade_ref_no, match_id, switch_party, updates, fee_flag)

        xml.include_testdetails_on_trade({'TestCase': self._get_executing_testname()})

        return self._submit_message_to_wmq(queue=queue, message=xml.to_xml())

    def _construct_amendment_xml(self, trade, trade_ref_no, match_id, switch_party, updates, fee_flag):
        # TODO: This function should be in the trade message class
        if not updates: updates = dict()

        original_updates = dict(updates)

        if not switch_party:
            trade = self._add_supplement_ref_match_id(trade, match_id)

            trade = self._add_amendment_post_trade_details(trade, fee_flag)

            trade = self._upddate_amendment_payment_fee(trade, fee_flag)

        amendment_xml = self._update_trade_ref_match_id(trade, trade_ref_no, match_id)

        self._add_switch_parties_into_updates(amendment_xml, original_updates, switch_party)

        xml = self._load_trade_message(amendment_xml)

        xml._of_type_trade_amendment_new(with_updates_=original_updates, switch_party_=switch_party)

        return xml

    @logged()
    def Submit_PTE_Termination_Trade_To_MQ(self, trade, trade_ref_no=None, match_id=None, updates=None, notional=None,
                                           partial_term=False, partial_percentage='100', switch_party=None, product=None,
                                           queue=None, type=None):
        """Submit a PTE Termination on a Confirmed Trade"""
        xml = trade._of_type_pte_termination_new(trade, trade_ref_no, match_id, updates, switch_party, product,
                                                notional, partial_term, partial_percentage, type)
        return self._submit_message_to_wmq(queue=queue, message=xml.to_xml())

    def Remove_Node_From_Message(self, trade_message, remove_nodes=None):
        """Remove node from trade data"""

        trade_message = self._read_trade_message(trade_message)
        xml = self.get_msg(from_=trade_message)
        if remove_nodes:
            for node_ in remove_nodes:
                xpath_ = xml.field_repo.get_field_xpath(node_)
                xml.remove_node(xpath_)
                self.log.info('check')
        return xml.to_xml()

    @logged()
    def Get_Value_From_Message(self, trade_message_, field_name_, product=None):
        """
        Helper function to get info out of an XML message
        """
        return self.get_msg(from_=trade_message_, product=product).get_field_value(field_name=field_name_)

    @logged()
    def Get_Response_Message_From_MQ(self, queue=None, **kwargs):
        """
        Attempt to find a specific response message and return if found
        """
        return self._read_response_message(queue=queue, message_type='confirmationstatus', **kwargs)

    @logged()
    def Get_Error_Response_From_MQ(self, queue=None, **kwargs):
        """
        """
        return self._read_response_message(queue=queue, message_type='confirmationexception', **kwargs)

    @logged()
    def Get_Trade_Ref_Number(self, xml):
        """ Get the trade reference number for the given trade xml
         The xml could be Unconfirmed/Alleged/Confirmed"""

        # TODO this will work only for new trade, the xpath should be smart to handle any transaction type

        xml_ = self._load_trade_message(xml)
        if xml_.has_node(xml_.field_repo.get_field_xpath('Status')):
            if xml_.get_field_value('Status') == 'Confirmed':
                return xml_.get_field_value('assertedEvent_tradeId_TradeRefNbr')

        return xml_.get_field_value('tradeId_TradeRefNbr')

    @logged()
    def Get_Match_id(self, xml):
        """ Get the Match id for the given trade xml
         The xml could be Unconfirmed/Alleged/Confirmed"""
        # TODO this will work only for new trade, the xpath should be smart to handle any transaction type

        xml_ = self._load_trade_message(xml)
        if xml_.get_field_value('Status') == 'Confirmed':
            return xml_.get_field_value('assertedEvent_tradeId_MatchID')
        else:
            return xml_.get_field_value('MatchID')

    @logged()
    def GetUnconfirmedMessage(self, xml, status=None, queue=None, **response_data):
        if not response_data:
            response_data = self._get_unconfirmed_message_default_parameters(xml, status)
        return self._read_response_message(queue=queue, **response_data)

    @logged()
    def GetAllegedMessage(self, xml, status=None, queue=None, **response_data):
        if not response_data:
            response_data = self._get_alleged_message_default_parameters(xml, status)
        return self._read_response_message(queue=queue, **response_data)

    @logged()
    def GetConfirmedMessage(self, trade1, trade2, status=None, queue=None, **response_data):
        if not response_data:
            response_data = self._get_confirmed_message_default_parameters(trade1, trade2, status)
        return self._read_response_message(queue=queue, **response_data)

    @logged()
    def GetCancelledMessage(self, xml, **response_data):
        #TODO this will work only for new trade, the xpath should be smart to handle any transaction type
        if not response_data:
            response_data = {'status': 'Cancelled',
                            'sendTo': self.Get_Value_From_Message(xml, 'SentBy'),
                            'tradeId_TradeRefNbr': self.Get_Value_From_Message(xml, 'tradeId_TradeRefNbr')}
        return self.Get_Response_Message_From_MQ(**response_data)

    @logged()
    def GetCancelledAllegedMessage(self, xml, **response_data):
        #TODO this will work only for new trade, the xpath should be smart to handle any transaction type
        if not response_data:
             response_data = {'status': 'Cancel-Alleged',
                              'sendTo': self.Get_Value_From_Message(xml, 'SendTo'),
                              'tradeId_TradeRefNbr': self.Get_Value_From_Message(xml, 'tradeId_TradeRefNbr')}
        return self.Get_Response_Message_From_MQ(**response_data)

    @logged()
    def Verify_JSON_Error_Details(self, message, expected_error):
        """
        """
        addl_data = json.loads(message.get_value('//fpml:additionalData/fpml:string'))
        if addl_data['error'] != expected_error:
            raise AutoAssertionError(addl_data['error'], b=expected_error,
                                     msg='Actual error details do not match expected')

    @logged()
    def Verify_Raw_Message_Persisted(self, message):
        """
        Calculate the md5 hash of the message then look it up in DB
        """
        if self.raw_persistence_db.enabled:
            retry_count = 20
            result = []

            hash_ = hashlib.md5(message).hexdigest().upper()
            self.log.debug('Querying raw_persistence table for hash: {hash}'.format(hash=hash_))
            time.sleep(1)
            while retry_count:
                self.log.debug('DB Query Retry Countdowner: {}'.format(retry_count))
                query = "Select ID FROM raw_persistence WHERE message_hash='{hash}'".format(hash=hash_)
                result = self.raw_persistence_db.execute_query(query)
                if result:
                    break
                else:
                    retry_count -= 1
            if not result:
                raise AutoAssertionError('Query returned no result', hash_, 'Check DB')
            return result

    def _add_supplement_ref_match_id(self, xml, match_id):
        """Add supplement reference and match id """

        if get_trade_type(xml) == 'trade':
            amend_xml = self._load_trade_message(xml)
            amend_xml.import_fragment_after(amend_xml.field_repo.get_field_xpath('Trade Reference'),
                                            # add supplement reference number
                                            '<tradeId tradeIdScheme="TradeRefNbrSupplement">SUPP2</tradeId>')
            if match_id:
                amend_xml.import_fragment_after(
                    amend_xml.field_repo.get_field_xpath('Trade Reference Number Supplement'),
                    # add match id
                    '<tradeId tradeIdScheme="MatchID">match</tradeId>')
            xml = amend_xml.to_xml()
        return xml

    def _add_amendment_post_trade_details(self, xml, fee_flag):
        """ Add amendment post trade details based upon the given trade(newtrade/amendment)"""

        if get_trade_type(xml) == 'trade':
            xml = xml.replace('<trade>', '<amendment> \n <trade>')
            xml = xml.replace('</trade>', '</trade> \n</amendment>')
            xml = xml.replace('</amendment>', self._get_amendment_tags(fee_flag) + '\n</amendment> ')
        elif get_trade_type(xml) == 'amendment':
            xml = re.sub('(<\/trade>[\s\S]*?<\/amendment>)',
                         '</trade>' + self._get_amendment_tags(fee_flag) + '</amendment>', xml)

        return xml

    def _upddate_amendment_payment_fee(self, xml, fee_flag):
        """update the amendment fee tags"""

        if fee_flag:
            amend_xml = self._load_trade_message(xml)
            updates = {'Post Trade Transaction Date': amend_xml.get_field_value('Trade Date'),
                       'Post Trade Effective Date': amend_xml.get_field_value('Trade Date'),
                       'Amendment Payment PayerPartyReference': amend_xml.get_field_value('SentBy'),
                       'Amendment Payment ReceiverPartyReference': amend_xml.get_field_value('SendTo')}
            xml = amend_xml.with_updates(updates=updates).to_xml()

        return xml

    def _update_trade_ref_match_id(self, xml, trade_ref_no, match_id):
        """ update the trade reference and match id in a given trade"""

        if trade_ref_no or match_id:
            xml_ = self._load_trade_message(xml)
            update = {'tradeId_TradeRefNbr': trade_ref_no}
            if match_id:
                update['MatchID'] = match_id[:20]  # temporary fix - it's Bug - MCPD-1265

            xml_.with_updates(updates=update)
            xml = xml_.to_xml()
        return xml

    def _get_alleged_message_default_parameters(self, xml, status):
        # TODO this will work only for new trade, the xpath should be smart to handle any transaction type
        if not status: status = 'Alleged'

        return {'status': status,
                'sendTo': self.Get_Value_From_Message(xml, 'SendTo'),
                'tradeId_TradeRefNbr': self.Get_Value_From_Message(xml, 'tradeId_TradeRefNbr')}

    def _get_unconfirmed_message_default_parameters(self, xml, status):
        # TODO this will work only for new trade, the xpath should be smart to handle any transaction type
        if not status: status = 'Unconfirmed'

        return {'status': status,
                'sendTo': self.Get_Value_From_Message(xml, 'SentBy'),
                'tradeId_TradeRefNbr': self.Get_Value_From_Message(xml, 'tradeId_TradeRefNbr')}

    def _get_confirmed_message_default_parameters(self, trade1, trade2, status):
        # TODO this will work only for new trade, the xpath should be smart to handle any transaction type
        if not status: status = 'Confirmed'

        return {'status': status,
                'sendTo': self.Get_Value_From_Message(trade1, 'SentBy'),
                'assertedEvent_tradeId_TradeRefNbr': self.Get_Value_From_Message(trade1, 'tradeId_TradeRefNbr'),
                'proposedMatch_tradeId_TradeRefNbr': self.Get_Value_From_Message(trade2, 'tradeId_TradeRefNbr')}

    def _get_amendment_tags(self, fee_flag):
        amendment_dates = """<agreementDate>2010-10-31</agreementDate>
                                <effectiveDate>2010-10-31</effectiveDate>"""
        payment_details = """\n<!-- Optional Amendment fee element -->
                                <payment>
                                    <payerPartyReference href="MSERV_PARTYA"/>
                                    <receiverPartyReference href="MSERV_PARTYB"/>
                                    <paymentAmount>
                                        <currency>USD</currency>
                                        <amount>1000</amount>
                                    </paymentAmount>
                                    <paymentDate>
                                        <unadjustedDate>2010-10-31</unadjustedDate>
                                        <!-- Business day convention will always be NONE -->
                                        <dateAdjustments>
                                            <businessDayConvention>NONE</businessDayConvention>
                                        </dateAdjustments>
                                    </paymentDate>
                                </payment>"""
        if fee_flag:
            return "{0}{1}".format(amendment_dates, payment_details)
        else:
            return amendment_dates

    def _add_switch_parties_into_updates(self, trade_message, updates, switch_party, product=None):
        """ if the switch_party flag is ON then swap the parties id"""

        if switch_party:
            updates.update({
                'sendTo': self.Get_Value_From_Message(trade_message, 'sentBy'),
                'sentBy': self.Get_Value_From_Message(trade_message, 'sendTo'),
                'partyTradeIdentifier_partyReference': self.Get_Value_From_Message(trade_message, 'sendTo')})

        return updates

    def _load_trade_message(self, trade_message, product=None):
        """ load the xml object and return it's class according to its product"""
        xml = trade_message
        if not product:
            xml = self._read_trade_message(trade_message)
        return self.get_msg(xml, product)

    def _set_parties(self, trade_message, switch_party, forceId):
        """set the parties for the trade """
        if not switch_party:
            id_ = forceId if forceId else '{0:02d}'.format(random.randint(PARTY_LOWER_LIMIT, PARTY_UPPER_LIMIT))
            parties = {
                'partyA':        'MSERV_PARTYA_{}'.format(id_),
                'partyApartyId': 'MSERV_PARTYA_{}'.format(id_),
                'partyB':        'MSERV_PARTYB_{}'.format(id_),
                'partyBpartyId': 'MSERV_PARTYB_{}'.format(id_)}

            trade_message = trade_message % parties
        return trade_message

    def _read_trade_message(self, trade_message):
        """Read the trade data """
        if os.path.isfile(trade_message):
            return read_file_contents(trade_message)
        else:
            return trade_message

    @logged()
    def Submit_Cancellation_PTE_To_MQ(self, trade_message_, confirmed_trade_message_=None, updates_=None,
                                      queue_=None):
        """
        Helper function to prepare Cancellation XML message for submission over MQ when base trade is confirmed
        """
        if not updates_: updates_ = dict()

        matchId = None

        if confirmed_trade_message_:
            matchId = self.Get_Value_From_Message(confirmed_trade_message_, 'assertedEvent_tradeId_MatchID')[
                  :20]  # TODO temporary fix - it's Bug - MCPD-1265

        cancel_message = self.get_msg(trade_message_).of_type(type_='Trade', status_='Cancellation',
                                                              with_updates_=updates_,
                                                              matchId=matchId)
        if confirmed_trade_message_:
            cancel_message.set_value(
                '//fpml:withdrawal/fpml:partyTradeIdentifier/fpml:tradeId[@tradeIdScheme="MatchID"]', matchId)

        cancel_message.include_testdetails_on_trade({'TestCase': self._get_executing_testname()})

        self._submit_message_to_wmq(message=cancel_message.to_xml(), queue=queue_)

        return cancel_message.to_xml()

    def _find_test_methods_in_class(self):
        """
        Find all the tests defined within this class returning unique original test names
        as this is what appears in the stack
        """
        test_funcs = list()
        for item in dir(self):
            func_ = getattr(self, item)
            if hasattr(func_, '__test__'):
                if not inspect.isclass(func_):
                    if hasattr(func_, 'original_testname'):
                        test_funcs.append(getattr(func_, 'original_testname'))
        return list(set(test_funcs))

    def _get_executing_testname(self):
        """
        Get currently executing testname by inspecting stack
        """
        found = list()
        try:
            test_meths = self._find_test_methods_in_class()
            for level_ in inspect.stack():
                for k in test_meths:
                    if k in level_:
                        # found the test in the stack
                        found_ = '{cls}:{meth}'.format(cls=str(self), meth=k)
                        if 'data_' in level_[0].f_locals:
                            data_ = level_[0].f_locals['data_']
                            if 'tradeIndex' in data_:
                                found_ += '_{}'.format(data_['tradeIndex'])
                            if 'dataIndex' in data_:
                                found_ += '_{}'.format(data_['dataIndex'])
                        found.append(found_)
                        break
        except Exception as exc:
            self.log.error(exc.message)
        finally:
            return found


class SystemLevelBase(TestLevelBase):
    # The primary focus of this class is to collect all component functionality in one place.
    # This way new components can be added into a single class and can be called from any inherited sub class
    def __init__(self):
        super(SystemLevelBase, self).__init__()
        # include all known components
        # examples below:
        # self.mq_gateway = MQGateway_Interface()
        # self.req_router = RequestRouter_Interface()


class ComponentInterfaceBase(object):
    def __init__(self):
        # This class provides common abilities to each interface class.
        # E.g. Logging.
        self.log = Logger().get_logger()


class RESTComponentInterface(BaseRestAPI):
    def __init__(self, host='http://%s.%s.%s.mdevlab.com'):
        # This class provides common abilities to each interface class.
        super(RESTComponentInterface, self).__init__(host)
        self.skip_status_check = True

    def check_error(self, response, check_error):
        pass

    def assertOk(self, r):
        self.assertHttpCode(r, requests.codes.ok)

    def assertHttpCode(self, r, http_code):
        eq_(r.status_code, http_code)

    def assertContentType(self, r):
        eq_(r.headers['Content-Type'], 'application/json')

    def assertContentLength(self, r, expected):
        eq_(len(r.json()), expected)

    def assertRequestFunc(self, func):
        """ Pass a pointer to a function that returns true or false depending on success, it should take a request"""
        func()

    def assertJsonContent(self, r, expected):
        """ Pass a pointer to a function that returns true or false depending on success"""
        eq_(r.json(), expected)

    def assertContent(self, r, expected):
        """ Pass a pointer to a function that returns true or false depending on success"""
        eq_(r.content, expected)


class SystemInterfaceBase(object):
    """
    Class to provide higher level system focussed functionality from components
    """
    pass


class ExternalWMQInterface(ComponentInterfaceBase):
    @logged()
    def submit_message(self, queue_cfg=None, queue_id=None, message=None, queue_name=None):
        """
        Connects to WMQ QM, open the queue and puts the supplied message on it, closing and disconnecting afterwards
        """
        assertIsNotNone(message)
        WMQInterface(queue_cfg=queue_cfg, queue_id=queue_id, queue_name=queue_name).submit_message_to_queue(message=message)
