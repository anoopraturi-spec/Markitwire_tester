import os
import numpy
import time
import re
import json
from lxml import etree
from core.msxml import XML, MultipleNodesReturned, NodeDoesNotExist
from core.logs import logged, Logger
from core.jmes_path import get_value_using_jmes
from core.utils import AutoAssertionError, assertIsNotNone, get_guid, get_field_using_re, format_datetime, \
    get_todays_datetime
from platform_unification.trade_messages.fx_option_field_repo import (fx_options_fields, fx_ndo_fields,
    fx_barrier_fields, fx_ndbarrier_fields)
from platform_unification.trade_messages.fx_digitaloption_field_repo import fx_digital_fields
from platform_unification.trade_messages.fx_cash_field_repo import fx_forward_fields, fx_ndf_fields, fx_spot_fields
from platform_unification.trade_messages.fx_other_field_repo import fx_confirmation_exception_fields, fx_default_product_fields
from platform_unification.trade_messages.fx_termination_field_repo import fx_termination_fields
from platform_unification.trade_messages.field_repository import FieldRepository
from platform_unification.common.env_config import env_config
from core.compare_xml import CompareXML


xsd_basepath = os.path.join(env_config.schema_base_path,'fx')


def check_xml_supplied(xml):
    try:
        # When matching_data decorator is applied it
        xml = xml[0]['tradeFile']
    except (IndexError, AttributeError, KeyError, TypeError):
        pass

    if isinstance(xml, XML):
        xml_ = xml
    else:
        xml_ = XML(xml, namespaces={'fpml': 'http://www.fpml.org/FpML-5/confirmation'})

    return xml_


def get_product(xml):
    """
    returns the product name retrieved from xml message
    """
    xml_ = check_xml_supplied(xml)
    xpath = '//fpml:productType'
    try:
        product = xml_.get_value(xpath)
    except MultipleNodesReturned:
        product = xml_.get_value('(' + xpath + ')[1]')
    except NodeDoesNotExist as exc:
        if xml_.has_node('//fpml:confirmationException'):
            product = 'confirmationException'
        elif xml_.has_node('//fpml:termination'):
            product = 'termination'
        else:
            product = 'default'
    return product.lower()


def get_message_type(xml):
    """
    returns the type of the supplied message
    """
    xml_ = check_xml_supplied(xml)
    if xml_.has_node('//fpml:requestConfirmation'):
        type_ = 'requestConfirmation'
    elif xml_.has_node('//fpml:confirmationStatus'):
        type_ = 'confirmationStatus'
    elif xml_.has_node('//fpml:requestConfirmationRetracted'):
        type_ = 'requestConfirmationRetracted'
    elif xml_.has_node('//fpml:confirmationException'):
        type_ = 'confirmationException'
    elif xml_.has_node('//fpml:requestConsent'):
        type_ = 'requestConsent'
    else:
        raise AutoAssertionError(a=xml, msg='Unable to get message type')
    return type_.lower()


def get_message_status(xml):
    """
    returns the status from the supplied message
    """
    xml_ = check_xml_supplied(xml)
    if xml_.has_node('//fpml:confirmationStatus'):
        status_ = xml_.get_value('//fpml:confirmationStatus/fpml:status')
    else:
        raise AutoAssertionError(a=xml, msg='Unable to get message status')
    return status_.lower()


def get_trade_type(xml):
    """
    returns the trade type from the supplied message
    """
    xml_ = check_xml_supplied(xml)
    if xml_.has_node('//fpml:amendment/fpml:trade'):
        trade_type = 'amendment'
    elif xml_.has_node('//fpml:withdrawal'):
        trade_type = 'cancel'
    elif xml_.has_node('//fpml:termination'):
        trade_type = 'term'
    elif xml_.has_node('//fpml:optionExercise'):
        trade_type = 'exercise'
    elif xml_.has_node('//fpml:optionExpiry'):
        trade_type = 'expiry'
    elif xml_.has_node('//fpml:trade'):
        trade_type = 'trade'
    else:
        raise AutoAssertionError(a=xml, msg='Unable to get trade type')
    return trade_type.lower()


def get_fpml_version(xml):
    """
    returns the fpml version from the supplied message
    """
    xml_ = check_xml_supplied(xml)
    xpath = '//fpml:requestConfirmation/@fpmlVersion'
    try:
        fpml_version = xml_.get_value(xpath)
    except MultipleNodesReturned:
        fpml_version = xml_.get_value('(' + xpath + ')[1]')
    return str(fpml_version)


def get_value_from_cdata_xml(field_name, message):
    """
    returns the value of the supplied field out of the Additional Data String element of the supplied message
      if Additional Data String element text contains CDATA
    """
    actual = None
    if field_name.startswith('CDATA'):
        field_name = field_name[len('CDATA '):]
        cdata_xml = get_field_using_re(message, r'CDATA\[([^]]+)\]')
        cdata_xml = XMLMessageFactory().using(cdata_xml)
        xpath_ = cdata_xml.field_repo.get_field_xpath(field_name=field_name)
        actual = cdata_xml.get_value(xpath=xpath_)
    return actual


def get_field_json(field_name):
    """
    Just to keep us on our toes it seems there are multiple formats of JSON messages
    """
    if field_name.lower() == 'message id':
        return ('rawFpMLMessageId', 'MCPMsgEnvelope.body.eventSide[*].rawFpMLMessageId')
    elif field_name.lower() == 'tradeid_traderefnbr':
        return ("interestedParty[*].tradeId[?tradeIdType=='TradeReferenceNumber'].id[]",
                "MCPMsgEnvelope.body.eventSide[*].interestedParty[].tradeId[].id")
    else:
        return ('', '')


def get_value_from_confirmationexception_cause(field_name, message):
    """
    returns the value of the supplied field out of the Additional Data String element of the supplied message
    """
    message = XMLMessageFactory().using(message)
    if field_name.startswith('CAUSE'):
        field_name = field_name[len('CAUSE '):]
    if field_name.startswith('CDATA'):
        field_name = field_name[len('CDATA '):]
    xpath_ = message.field_repo.get_field_xpath(field_name='Additional Data String')
    cause = message.get_value(xpath=xpath_)
    try:
        # try getting xml from cause first
        cause_xml = XMLMessageFactory().using(cause)
        xpath_ = cause_xml.field_repo.get_field_xpath(field_name=field_name)
        actual = cause_xml.get_value(xpath=xpath_)
    except Exception:
        # Cannot load as xml so try JSON
        cause_json = json.loads(cause)
        json_, alternative_ = get_field_json(field_name)
        actual = get_value_using_jmes(json_, cause_json)
        if not actual:
            # try alternative json
            actual = get_value_using_jmes(alternative_, cause_json)
        actual = ''.join(actual)
    return actual


@logged()
def calculate_unique_id():
    """
    Returns a 30 character length Unique Id from a UUID
    """
    return str(get_guid()).replace('-', '')


@logged()
def unique_message_id(use_=None):
    """
    Returns a unique value in the required format for MessageId
    """
    length_ = 30
    if use_:
        return str(use_).zfill(length_)[:length_]
    return calculate_unique_id()[:length_]


@logged()
def unique_trade_ref_number(use_=None):
    """
    Returns a unique value in the required format for Trade Reference Number
    alphanumeric(40)
    """
    milliseconds = str(int(round(time.time() * 1000)))
    length_ = 40
    ref_nbr = str(use_) if use_ else calculate_unique_id()
    ref_nbr += milliseconds

    if len(ref_nbr) > length_:
        ref_nbr = ref_nbr[:length_]
    return ref_nbr.zfill(length_)


@logged()
def unique_trade_rate(use_=None):
    """
    Returns a unique value in the required format for the Rate field
    Positive number. 8 whole numbers and 8 decimals.
    """
    if not use_:
        use_ = numpy.random.uniform(0.00000001, 99999999.99999999)
    formatted = list('{0:8.8f}'.format(use_))
    if formatted[-1] == '0':
        formatted[-1] = '1'
    return ''.join(formatted)


class XMLMessageFactory(object):
    @staticmethod
    def using(from_, product=None):
        # load xml temporarily in order to find out product
        if isinstance(from_, FXTradeMessage):
            from_ = from_.to_xml()

        product = get_product(from_)
        if product in ['fxoption', 'fxnondeliverableoption', 'fxnondeliverableforward', 'fxforward', 'fxdigitaloption',
                       'fxbarrieroption', 'fxspot', 'fxnondeliverablebarrieroption', 'confirmationexception',
                       'termination', 'default']:
            return FXTradeMessage(from_, product=product)
        else:
            raise AutoAssertionError(product, msg='Determined product is not supported.')


class XMLMessage(XML):
    def __init__(self, xml, namespaces=None, product=None):
        super(XMLMessage, self).__init__(xml, namespaces=namespaces)
        self.ns = etree.FunctionNamespace(None)
        field_list = self.get_product_field_list(product)
        self.field_repo = FieldRepository(field_list)

    def get_product_field_list(self, product=None):
        assertIsNotNone(product, msg='When getting product field list the product cannot be None')
        mapping = {
            'fxoption': fx_options_fields,
            'fxnondeliverableoption': fx_ndo_fields,
            'fxnondeliverableforward': fx_ndf_fields,
            'fxbarrieroption': fx_barrier_fields,
            'fxforward': fx_forward_fields,
            'fxdigitaloption': fx_digital_fields,
            'fxspot': fx_spot_fields,
            'fxnondeliverablebarrieroption': fx_ndbarrier_fields,
            'confirmationexception': fx_confirmation_exception_fields,
            'termination': fx_termination_fields,
            'default': fx_default_product_fields,
        }

        try:
            return mapping[product.lower()]
        except KeyError as e:
            self.log.error('Unsupported product specified. Add to list')
            raise e

    @logged()
    def split_xpath(self, xpath):
        splitted = xpath.split('/')
        if splitted[-1][0:1] == '@':
            attrib_ = splitted[-1][1:]
            xpath = '/'.join(splitted[:-1])
            return xpath, attrib_
        return xpath, None

    @logged()
    def with_updates(self, updates, **kwargs):
        self.log.debug('Applying updates: {}'.format(updates))
        if not updates:
            return self
        for field_, value_ in updates.iteritems():
            xpath_ = self.field_repo.get_field_xpath(field_).format(**kwargs)
            if not xpath_:
                raise AutoAssertionError(a=field_, b=None, msg='Xpath for field not found')

            xpath_, attrib_ = self.split_xpath(xpath_)
            if attrib_:
                self.log.debug('setting attribute: {}[@{}]={}'.format(xpath_, attrib_, value_))
                self.set_attribute(xpath_, attrib_, value_)
            else:
                self.log.debug('setting value: {}={}'.format(xpath_, value_))
                self.set_value(xpath_, value_)
        return self

    def to_xml(self):
        return self.print_xml()

    @logged()
    def get_field_value(self, field_name):
        xpath_ = self.field_repo.get_field_xpath(field_name)
        if not xpath_:
            raise AutoAssertionError(a=field_name, b=None, msg='Xpath for field not found')
        xpath_, attrib_ = self.split_xpath(xpath_)
        if attrib_:
            return self.get_attribute(xpath_, attrib_)
        else:
            return self.get_value(xpath_)

    @logged()
    def of_type(self, type_=None, status_=None, starting_from_=None, with_updates_=None, apply_unique_=True, **kwargs):
        # Make sure type, status and starting_from is not None.
        assertIsNotNone(type_)
        assertIsNotNone(status_)
        type_ = type_.lower()
        status_ = status_.lower()
        try:
            return getattr(self, '_of_type_{t}_{s}'.format(t=type_, s=status_))(starting_from_=starting_from_,
                                                                                with_updates_=with_updates_,
                                                                                apply_unique_=apply_unique_,
                                                                                **kwargs)

        except AttributeError as e:
            self.log.error('_of_type_{t}_{s}() not found in class'.format(t=type_, s=status_))
            raise e

    @logged()
    def _get_message_type(self):
        """
        Returns the type of message that was loaded at initialisation
        """
        msg_type = [
                    ['//fpml:confirmationStatus',            'confirmationStatus'],
                   ]

        for xpath_, type_ in msg_type:
            if self.has_node(xpath_):
                return type_


        raise AutoAssertionError(self.xml, None, 'Failed to find supported message type')

    @logged()
    def _get_schema_file(self):
        """
        Returns the schema location for specific message type
        """
        schema_files = {
            'confirmationStatus':      os.path.join('xmls', 'OTC', 'soap-envelope.xsd')
        }
        try:
            return schema_files[self._get_message_type()]
        except KeyError:
            return False

    @logged()
    def _validate_soap_envelope(self):
        schema_file = self._get_schema_file()
        if schema_file:
                schema_file = os.path.join(xsd_basepath, '{}'.format(schema_file))
                self.validate_against_schema(schema_file)

    @logged()
    def _validate_otc_fragment(self):

        self.xml_bkup = self.xml #  the <env:Envelope> node will removed so take backup
        otc = self.get_node('//mtc:OTC_Matching')
        self.xml = self.load_xml(etree.tostring(otc, pretty_print=True))
        schema_file = os.path.join(xsd_basepath, 'xmls', 'OTC', 'OTC_Matching_FX_1-2.xsd')
        self.validate_against_schema(schema_file)
        self.xml = self.xml_bkup

    @logged()
    def _check_validation_enabled(self):
        return env_config.xml_validation_enabled

    @logged()
    def validate_xml_message(self):
        if self._check_validation_enabled():
            self._validate_soap_envelope()
            self._validate_otc_fragment()

    @logged()
    def compare_xml_message(self, test_run_data, baselineFile=None, exceptionFile=None, baselinePrefix=None):

        if env_config.xml_comparision_enabled:
            exception_file =os.path.join(env_config.trade_msg_base_path, 'fx', 'exceptions', 'Exceptionfile.txt' ) #get exception file
            actual_xml = self.to_xml()
            base_line_file = self.get_baseline_response_file(test_run_data, baselinePrefix, baselineFile)
            CompareXML(base_line_file, actual_xml, exception_file)

    @logged()
    def get_baseline_response_file(self, test_run_data, baselinePrefix=None, baselineFile=None):
        """
        Get the baseline response file and compare the xml file
        """
        if baselineFile:
            os.path.isfile(baselineFile)
            return baselineFile
        appendPrefix = '{}__'.format(baselinePrefix) if baselinePrefix else ''
        baselineFile = os.path.join(os.path.dirname(test_run_data['tradeFile']), 'base_line',
                       '{pr}{ti}__{di}__{fn}'.format(ti=test_run_data['tradeIndex'],
                                                     di=test_run_data['dataIndex'],
                                                     fn=os.path.basename(test_run_data['tradeFile']),
                                                     pr=appendPrefix))
        os.path.isfile(baselineFile)
        return baselineFile

    @logged()
    def remove_node_from_message(self, **kwargs):
        """
        """
        for k, v in kwargs.iteritems():
            if k == 'node':
                xpath_ = self.field_repo.get_field_xpath(v)
            if not xpath_:
                raise AutoAssertionError(a=v, b=None, msg='Xpath for field not found')
        self.remove_node(xpath_)
        return self

    def include_comment(self, comment, xpath):
        """
        add comment tag to just before xpath
        """
        comment_tag = etree.Comment(comment)
        node = self.get_node(xpath)
        node.addprevious(comment_tag)

    def include_testdetails_on_trade(self, test_details):
        if not isinstance(test_details, dict):
            test_details = {test_details: ''}
        testdetails = ''
        for key, value in test_details.iteritems():
            testdetails += '{k}: {v}\n'.format(k=key, v=value)
        self.include_comment(testdetails, '//env:Envelope/env:Body')


class FXTradeMessage(XMLMessage):

    def __init__(self, message, namespaces=None, product=None):
        namespaces = {'fxwebfpml': 'http://www.markitserv.com/fxweb/documents/fpml-extensions',
                      'ns1':       'http://www.fpml.org/FpML-5/confirmation',
                      'xsi':       'http://www.w3.org/2001/XMLSchema-instance',
                      'mservfx':   'http://www.markitserv.com/mservfx',
                      'env':       'http://schemas.xmlsoap.org/soap/envelope/',
                      'mtc':       'OTC_Matching_FX_1-2',
                      'fpml':      'http://www.fpml.org/FpML-5/confirmation'}

        if not product:
            product = get_product(message)
        self.product = product
        self.msg_type = get_message_type(message)

        super(FXTradeMessage, self).__init__(xml=message, namespaces=namespaces, product=product)

        self.ns['settlement_date'] = self.settlement_date
        self.ns['currency_1'] = self.currency_1
        self.ns['currency_2'] = self.currency_2
        self.ns['barrier_type'] = self.barrier_type
        self.ns['barrier_level'] = self.barrier_level
        self.ns['barrier_event_rate_source'] = self.barrier_event_rate_source
        self.ns['cash_quotebasis'] = self.cash_quotebasis
        self.ns['quote_basis'] = self.quote_basis
        self.ns['barrier_2_type'] = self.barrier_2_type
        self.ns['barrier_2_level'] = self.barrier_2_level
        self.ns['barrier_2_event_rate_source'] = self.barrier_2_event_rate_source
        self.ns['activity'] = self.activity
        self.ns['rate'] = self.rate
        self.ns['exercise_style'] = self.exercise_style

    ##############################################
    # XPath Functions
    ##############################################
    def settlement_date(self, context):
        """ determines settlement date xpath for both european and american style exercise
        """
        xpath = ''
        if self.has_node('//fpml:europeanExercise'):
            xpath = '//fpml:europeanExercise/fpml:valueDate'
        elif self.has_node('//fpml:americanExercise'):
            xpath = '//fpml:americanExercise/fpml:latestValueDate'
        elif self.has_node('//fpml:fxSingleLeg'):
            xpath = '//fpml:fxSingleLeg/fpml:valueDate'
        if xpath:
            return self.xml.xpath(xpath, namespaces=self.namespaces)
        raise AutoAssertionError(a='xpath', msg='is empty in settlement_date()')

    def currency_1(self, context):
        """
        determines currency 1 xpath is European or American
        """
        xpath = ''
        if self.has_node('//fpml:trigger'):
            xpath = '//fpml:trigger[1]/fpml:quotedCurrencyPair/fpml:currency1'
        elif self.has_node('//fpml:touch'):
            xpath = '//fpml:touch[1]/fpml:quotedCurrencyPair/fpml:currency1'
        if xpath:
            return self.xml.xpath(xpath, namespaces=self.namespaces)

    def currency_2(self, context):
        """
        determines currency 2 xpath is European or American
        """
        xpath = ''
        if self.has_node('//fpml:trigger'):
            xpath = '//fpml:trigger[1]/fpml:quotedCurrencyPair/fpml:currency2'
        elif self.has_node('//fpml:touch'):
            xpath = '//fpml:touch[1]/fpml:quotedCurrencyPair/fpml:currency2'
        if xpath:
            return self.xml.xpath(xpath, namespaces=self.namespaces)

    def barrier_type(self, context):
        """
        determines barrier type xpath is European or American
        """
        xpath = ''
        if self.has_node('//fpml:trigger'):
            xpath = '//fpml:trigger[1]/fpml:triggerCondition'
        elif self.has_node('//fpml:touch'):
            xpath = '//fpml:touch[1]/fpml:touchCondition'
        if xpath:
            return self.xml.xpath(xpath, namespaces=self.namespaces)

    def barrier_2_type(self, context):
        """
        determines barrier type xpath is European or American
        """
        xpath = ''
        if self.has_node('//fpml:trigger'):
            xpath = '//fpml:trigger[2]/fpml:triggerCondition'

        elif self.has_node('//fpml:touch'):
             xpath = '//fpml:touch[2]/fpml:touchCondition'
        if xpath:
            return self.xml.xpath(xpath, namespaces=self.namespaces)

    def barrier_level(self, context):
        """
        determines barrier level xpath is European or American
        """
        xpath = ''
        if self.has_node('//fpml:trigger'):
            xpath = '//fpml:trigger[1]/fpml:triggerRate'
        elif self.has_node('//fpml:touch'):
            xpath = '//fpml:touch[1]/fpml:triggerRate'
        if xpath:
            return self.xml.xpath(xpath, namespaces=self.namespaces)

    def barrier_2_level(self, context):
        """
        determines barrier level xpath is European or American
        """
        xpath = ''
        if self.has_node('//fpml:trigger'):
            xpath = '//fpml:trigger[2]/fpml:triggerRate'
        elif self.has_node('//fpml:touch'):
            xpath = '//fpml:touch[2]/fpml:triggerRate'
        if xpath:
            return self.xml.xpath(xpath, namespaces=self.namespaces)

    def cash_quotebasis(self, context):
        """ determines cash Quote basis xpath for both euorpean and american style exercise
        """
        xpath = ''
        if self.has_node('//fpml:europeanExercise'):
            xpath = '//fpml:trigger[1]/fpml:quotedCurrencyPair/fpml:quoteBasis'
        elif self.has_node('//fpml:americanExercise'):
            xpath = '//fpml:touch[1]/fpml:quotedCurrencyPair/fpml:quoteBasis'
        if xpath:
            return self.xml.xpath(xpath, namespaces=self.namespaces)

    def barrier_event_rate_source(self, context):
        """
        determines barrier event rate xpath is European or American
        """
        xpath = ''
        if self.has_node('//fpml:trigger'):
            xpath = '//fpml:trigger[1]/fpml:informationSource/fpml:rateSource'
        elif self.has_node('//fpml:touch'):
            xpath = '//fpml:touch[1]/fpml:informationSource/fpml:rateSource'
        if xpath:
            return self.xml.xpath(xpath, namespaces=self.namespaces)

    def barrier_2_event_rate_source(self, context):
        """
        determines barrier event rate xpath is European or American
        """
        xpath = ''
        if self.has_node('//fpml:trigger'):
            xpath = '//fpml:trigger[2]/fpml:informationSource/fpml:rateSource'
        elif self.has_node('//fpml:touch'):
            xpath = '//fpml:touch[2]/fpml:informationSource/fpml:rateSource'
        if xpath:
            return self.xml.xpath(xpath, namespaces=self.namespaces)

    def currency_pair(self, context):
        """ determines currency pair xpath for both european and american style exercise
        """
        pass

    def activity(self, context):
        """ determines activity value for trade message
        """
        if self.has_node('//fpml:requestConfirmation'):
            return self.xml.xpath('//fpml:requestConfirmation', namespaces=self.namespaces)
        raise AutoAssertionError(a='xpath', msg='is empty in activity()')

    def rate(self, context):
        """ determines value of rate field for trade message
        """
        return self.xml.xpath(self._get_rate_xpath(), namespaces=self.namespaces)

    def _get_rate_xpath(self):
        """ determines xpath for rate dependent on message product
        """
        if self.product in ['fxoption', 'fxbarrieroption', 'fxnondeliverableoption', 'fxnondeliverablebarrieroption']:
            return self.field_repo.get_field_xpath('Strike Price')
        if self.product in ['fxspot', 'fxforward', 'fxnondeliverableforward']:
            return self.field_repo.get_field_xpath('Rate')
        if self.product in ['fxdigitaloption']:
            return self.field_repo.get_field_xpath('Barrier 1 Level')
        raise AutoAssertionError(self.product, msg='Unsupported product')

    def quote_basis(self, context):
        """
        determines xpath for quote basis dependent on message product
        """
        xpath = ''
        if self.has_node('//fpml:trigger'):
            xpath = '//fpml:trigger[1]/fpml:quotedCurrencyPair/fpml:quoteBasis'
        elif self.has_node('//fpml:touch'):
            xpath = '//fpml:touch[1]/fpml:quotedCurrencyPair/fpml:quoteBasis'
        if xpath:
            return self.xml.xpath(xpath, namespaces=self.namespaces)

    def exercise_style(self, context):
        """
        determines xpath for exercise_style dependent on message product
        """
        xpath = ''
        if self.has_node('//fpml:trigger'):
            xpath = '//fpml:europeanExercise'
        elif self.has_node('//fpml:touch'):
            xpath = '//fpml:americanExercise'
        if xpath:
            return self.xml.xpath(xpath, namespaces=self.namespaces)

    @logged()
    def _apply_unique_values(self, apply_=None, **kwargs):
        """
        update certain fields in xml with unique values
        """
        unique_id = self._apply_unique_messageid()
        if not kwargs.get('switch_party_', None):
            # Only apply unique matching data if we are not switching parties
            self._apply_unique_matching_data()
        if apply_:
            uniques_ = {
                'tradeId_TradeRefNbr': unique_trade_ref_number(unique_id)
            }
            self.with_updates(updates=uniques_)

    @logged()
    def _apply_unique_messageid(self, messageid=None):
        """
        apply the unique messageid to the xml
        """
        if not messageid:
            messageid = unique_message_id()
        self.with_updates(updates={'message Id': messageid})
        return messageid

    @logged()
    def _apply_unique_matching_data(self):
        """
        """
        self._apply_unique_rate()

    @logged()
    def _apply_unique_rate(self):
        """
        """
        self.set_value('rate()', unique_trade_rate())

    @logged()
    def _of_type_trade_new(self, starting_from_=None, with_updates_=None, apply_unique_=True, **kwargs):
        """
        constructs XML message for New Trade
        """
        self._apply_unique_values(apply_unique_, **kwargs)
        self.with_updates(updates=with_updates_)

        return self

    @logged()
    def _of_type_trade_modify(self, starting_from_=None, with_updates_=None, apply_unique_=None, **kwargs):
        """
        constructs XML message for New Trade
        """
        self._apply_unique_messageid()
        self.with_updates(updates={'isCorrection': 'true'})
        self.with_updates(updates=with_updates_)

        return self

    @logged()
    def _of_type_trade_cancel(self, starting_from_=None, with_updates_=None, apply_unique_=None, **kwargs):
        """
        constructs XML message for Cancel Trade
        """
        self._apply_unique_messageid()
        self.xml_replace('requestConfirmation', 'requestConfirmationRetracted')
        if self.has_node('//fpml:isCorrection'):
            self.remove_node('//fpml:isCorrection')
        self.with_updates(updates=with_updates_)

        return self

    @logged()
    def _of_type_trade_amendment_new(self, with_updates_, switch_party_, starting_from_=None, apply_unique_=None,
                                     **kwargs):
        """
        constructs XML message for Amendment Trade
        """
        if not switch_party_:
            self._apply_unique_matching_data()
            messageid = unique_message_id()
            with_updates_['message Id'] = messageid
            with_updates_['Trade Reference Number Supplement'] = messageid[1:16]

        self.with_updates(updates=with_updates_)

    @logged()
    def _of_type_pte_termination_new(self, trade, trade_ref_no, match_id, updates, switch_party, product,
                                     notional, partial_term, partial_percentage, type):
        if not updates: updates = dict()
        original_updates = dict(updates)

        if not switch_party:
            messageid = unique_message_id()
            original_updates['message Id'] = messageid
            original_updates['trade_reference_nbr_sup'] = messageid[1:16]
            xml = self._construct_pte_termination_xml(trade, notional, partial_term, partial_percentage, type)
            self.with_updates(updates=original_updates)
        trade = self._update_trade_ref_match_id_terminations(trade, trade_ref_no, match_id, product)
        trade = XMLMessageFactory().using(trade, product=product)
        trade._update_switch_parties_termination(trade, original_updates, switch_party, product)

        return trade

    @logged()
    def _construct_pte_termination_xml(self, trade, notional, partial_term, partial_percentage, type):
        """construct a PTE termination xml from the confirmed base trade"""
        trade = self._add_termination_post_trade_details(unconf_term_xml=trade, notional=notional,
                                                         partial_term=partial_term,
                                                         partial_percentage=partial_percentage,
                                                         type=type)
        return trade

    @logged()
    def _add_termination_post_trade_details(self, unconf_term_xml, notional, partial_term, partial_percentage,
                                            type='TERMWITHFEE'):
        """modify the xml to include tags specific to termination"""
        # 1. fetch the parts that are required
        remove_nodes = ['assertedEvent', 'InReplyTo', 'Status', 'SendTo', 'SentBy', 'tradeRepository']
        trade_identifier_fragment = unconf_term_xml.get_fragment('partyTradeIdentifier')
        put_currency_fragment = unconf_term_xml.get_fragment('putCurrencyAmount')
        call_currency_fragment = unconf_term_xml.get_fragment('callCurrencyAmount')
        premium_receiver = unconf_term_xml.get_field_value(field_name='asserted_premiumReceiver')
        premium_payer = unconf_term_xml.get_field_value(field_name='asserted_premiumPayer')

        # 2. format fetched fragments as per requirement
        unconf_term_xml.xml_replace('confirmationStatus', 'requestConfirmation')
        trade_identifier_fragment = trade_identifier_fragment.replace('partyTradeIdentifier', 'tradeIdentifier')
        put_currency_fragment = put_currency_fragment.replace('putCurrencyAmount', 'changeInNotionalAmount')
        call_currency_fragment = call_currency_fragment.replace('callCurrencyAmount', 'changeInNotionalAmount')
        outstanding_put_fragment = put_currency_fragment.replace('changeInNotionalAmount', 'outstandingNotionalAmount')
        outstanding_call_fragment = call_currency_fragment.replace('changeInNotionalAmount',
                                                                   'outstandingNotionalAmount')
        unconf_term_xml.remove_node(unconf_term_xml.field_repo.get_field_xpath('proposedMatch'))

        # 3. Create the termination fragment
        termination_fragment = self._construct_termination_fragment(trade_identifier_fragment=trade_identifier_fragment)
        termination_with_fee_fragment = self._construct_termination_with_fee_fragment(unconf_term_xml)

        # 4. remove unwanted fragments
        for node_ in remove_nodes:
            unconf_term_xml.remove_node(unconf_term_xml.field_repo.get_field_xpath(node_))

        # 5. Import the fragments in xml
        unconf_term_xml.import_fragment_before(unconf_term_xml.field_repo.get_field_xpath('correlationId'),
                                               '<isCorrection>false</isCorrection>')
        unconf_term_xml.import_fragment_after(unconf_term_xml.field_repo.get_field_xpath('sequenceNumber'),
                                              termination_fragment)
        unconf_term_xml.import_fragment_after(unconf_term_xml.field_repo.get_field_xpath('Message Id'),
                                              '<sentBy messageAddressScheme="OriginatorID">MSERV_PARTYA</sentBy>')
        unconf_term_xml.import_fragment_after(unconf_term_xml.field_repo.get_field_xpath('SentBy'),
                                              '<sendTo messageAddressScheme="CounterpartyID">MSERV_PARTYB</sendTo>')
        unconf_term_xml.import_fragment_after(unconf_term_xml.field_repo.get_field_xpath('trade_reference'),
                                              '<tradeId tradeIdScheme="TradeRefNbrSupplement">SUPP2</tradeId>')
        unconf_term_xml.import_fragment_after(unconf_term_xml.field_repo.get_field_xpath('term_effectiveDate'),
                                              put_currency_fragment)
        unconf_term_xml.import_fragment_after(unconf_term_xml.field_repo.get_field_xpath('term_changeInNotional'),
                                              call_currency_fragment)
        unconf_term_xml.import_fragment_after(unconf_term_xml.field_repo.get_field_xpath('term_changeInNotional'),
                                              outstanding_put_fragment)
        unconf_term_xml.import_fragment_after(unconf_term_xml.field_repo.get_field_xpath('term_outstandingNotional'),
                                              outstanding_call_fragment)
        unconf_term_xml.set_values(unconf_term_xml.field_repo.get_field_xpath('term_outstandingNotionalAmount'),
                                   '0.0')

        # 6 Insert Termination With Fee fragment if required
        if type == 'TERMWITHFEE':
            unconf_term_xml.import_fragment_after(unconf_term_xml.field_repo.get_field_xpath('term_effectiveDate'),
                                                  termination_with_fee_fragment)
        # 7. For Partial Termination calculate and update the changeInNotional and OutstandingNotional amt
        if partial_term == True and float(partial_percentage) > 0 and float(partial_percentage) < 100:
            unconf_term_xml = self._calculate_notionals_for_termination(trade=unconf_term_xml,
                                                                        partial_percentage=partial_percentage,
                                                                        notional=notional)
        # 8 Add final party informations
        unconf_term_xml.import_fragment_under('//fpml:party[1]', '<partyName>PartyA</partyName>')
        unconf_term_xml.import_fragment_under('//fpml:party[2]', '<partyName>PartyB</partyName>')
        unconf_term_xml.set_values(unconf_term_xml.field_repo.get_field_xpath('SendTo'), premium_receiver)
        unconf_term_xml.set_values(unconf_term_xml.field_repo.get_field_xpath('SentBy'), premium_payer)
        unconf_term_xml.set_value(unconf_term_xml.field_repo.get_field_xpath('term_matchID'), 'matchId')
        return unconf_term_xml

    @logged()
    def _construct_termination_fragment(self, trade_identifier_fragment):
        """
        constructs the termination fragments and returns it
        """
        fragment = """<termination>
                                {ti}
                                <agreementDate>{ad}</agreementDate>
                                <effectiveDate>{ed}</effectiveDate>
                            </termination>""".format(ti=trade_identifier_fragment,
                                                     ad=format_datetime(date_=get_todays_datetime()),
                                                     ed=format_datetime(date_=get_todays_datetime()))
        return fragment

    @logged()
    def _construct_termination_with_fee_fragment(self, trade):
        """ constructs the payment fragment when termination type=WithFee """
        trade = XMLMessageFactory.using(trade)
        fragment = """
                    <payment>
                        <payerPartyReference href="{pp}"/>
                        <receiverPartyReference href="{rp}"/>
                        <paymentAmount>
                            <currency>{pc}</currency>
                            <amount>{pa}</amount>
                        </paymentAmount>
                        <paymentDate>
                            <unadjustedDate>{pd}</unadjustedDate>
                            <dateAdjustments>
                                <businessDayConvention>NONE</businessDayConvention>
                            </dateAdjustments>
                        </paymentDate>
                    </payment>
                    """.format(pp=trade.get_field_value(field_name='Premium Payer'),
                               rp=trade.get_field_value(field_name='Premium Receiver'),
                               pa=trade.get_field_value(field_name='Premium Amount'),
                               pc=trade.get_field_value(field_name='Premium Currency'),
                               pd=trade.get_field_value(field_name='Premium Payment Date'))
        return fragment

    @logged()
    def _calculate_notionals_for_termination(self, trade, partial_percentage, notional):
        """calculates the value for outstandingNotionalAmount and changeInNotionalAmount"""
        partial_amount = (float(notional) / 100.0) * float(partial_percentage)
        remaining_amount = float(notional) - partial_amount
        trade.set_values(trade.field_repo.get_field_xpath('term_changeInNotionalAmount'), partial_amount)
        trade.set_values(trade.field_repo.get_field_xpath('term_outstandingNotionalAmount'), remaining_amount)
        return trade

    @logged()
    def _update_switch_parties_termination(self, trade_message, updates, switch_party, product=None):
        """ if the switch_party flag is ON then swap the parties id
        specifically required for Termination since only sendTo and sentBy fields are changed"""
        if switch_party:
            trade = XMLMessageFactory.using(trade_message, product=product)
            updates.update({
                'sendTo': trade.get_field_value(field_name='sentBy'),
                'sentBy': trade.get_field_value(field_name='sendTo'),
                'termTradeIdentifier_partyReference': trade.get_field_value(field_name='sendTo')})
            return self.with_updates(updates=updates)
        return self

    @logged()
    def _update_trade_ref_match_id_terminations(self, xml, trade_ref_no, match_id, product):
        """ update the trade reference and match id in a given trade"""
        if trade_ref_no or match_id:
            xml_ = XMLMessageFactory.using(xml, product=product)
            update = {'trade_reference': trade_ref_no}
            if match_id:
                update['term_matchID'] = match_id[:20]  # temporary fix - it's Bug - MCPD-1265

            xml_.with_updates(updates=update)
            xml = xml_.to_xml()
        return xml

    @logged()
    def _of_type_trade_something(self, starting_from_=None, with_updates_=None, apply_unique_=None, **kwargs):
        """
        constructs XML message for New Trade
        """
        self.log.debug('starting from msg: {s}'.format(s=starting_from_))
        if kwargs:
            # kwargs allow the _makemsg_... methods to accept different arguments.
            self.log.debug('extra args = {}'.format(kwargs))

        currency_details = kwargs['CurrencyDetails'] if 'CurrencyDetails' in kwargs else None
        exercise_style = kwargs['ExerciseStyle'] if 'ExerciseStyle' in kwargs else None
        cut_details = kwargs['CutDetails'] if 'CutDetails' in kwargs else None

        message = FXTradeMessage(starting_from_)
        message.with_updates({'Status': 'Unconfirmed2'})

        #if currency_details:
        #    put_currency, call_currency, premium_currency = message.get_currency_details(currency_details)
        #    message.set_putcall_details('putamount', message.generate_unique_notional(), put_currency)
        #    message.set_putcall_details('callamount', message.generate_unique_notional(), call_currency)
        #    if message.has_node('//fpml:fxOption/fpml:premium'):
        #        message.set_premium_details(currency=premium_currency)
        #    if exercise_style:
        #        message.set_exercise_details(exercise_style, cut_details)

        if with_updates_:
            message.with_updates(with_updates_)

        return message.print_xml()

    @logged()
    def _of_type_trade_cancellation(self, starting_from_=None, with_updates_=None, apply_unique_=None, **kwargs):
        """
        constructs XML message for Cancellation Trade when base trade is confirmed
        """
        sentBy_partyId = self.get_field_value('SentBy')
        traderefnbr = self.get_field_value('tradeId_TradeRefNbr')
        traderefnbr_suppl = traderefnbr[1:16]
        matchId = kwargs.pop('matchId')
        effectiveDate = format_datetime(date_=get_todays_datetime())

        self.import_fragment_after("//fpml:sequenceNumber", self._construct_withdrawal(traderefnbr, traderefnbr_suppl, sentBy_partyId, matchId, effectiveDate))

        # Remove unwanted trade section
        self.remove_node('//fpml:trade')

        self._apply_unique_messageid()

        self.with_updates(updates=with_updates_)

        return self

    @logged()
    def _construct_withdrawal(self, traderefnbr, traderefnbr_suppl, partyId, matchId, effectiveDate):
        return """
            <withdrawal>
                <partyTradeIdentifier>
                    <partyReference href="{party_id}"/>
                    <tradeId tradeIdScheme="TradeRefNbr">{tr}</tradeId>
                    <tradeId tradeIdScheme="TradeRefNbrSupplement">{fr}</tradeId>
                    <tradeId tradeIdScheme="MatchID">{matchId}</tradeId>
                </partyTradeIdentifier>
                <!-- Effective Date will correspond to the Submission Date -->
                <effectiveDate>{effectiveDate}</effectiveDate>
            </withdrawal>
            """.format(fr=traderefnbr_suppl, party_id=partyId, tr=traderefnbr, matchId=matchId, effectiveDate=effectiveDate) if matchId \
            else """<withdrawal>
                <partyTradeIdentifier>
                    <partyReference href="{party_id}"/>
                    <tradeId tradeIdScheme="TradeRefNbr">{tr}</tradeId>
                    <tradeId tradeIdScheme="TradeRefNbrSupplement">{fr}</tradeId>
                </partyTradeIdentifier>
                <effectiveDate>{effectiveDate}</effectiveDate>
            </withdrawal>
            """.format(fr=traderefnbr_suppl, party_id=partyId, tr=traderefnbr, effectiveDate=effectiveDate)

    @logged()
    def _construct_trade_identifier_fragment(self):
        """
        """
        fragment = """
        <partyTradeIdentifier>
            <issuer issuerIdScheme="http://www.fpml.org/coding-scheme/external/cftc/issuer-identifier">1027777778</issuer>
            <tradeId tradeIdScheme="http://www.fpml.org/coding-scheme/external/unique-transaction-identifier">12345678901234567890123456789013</tradeId>
        </partyTradeIdentifier>
        <partyTradeIdentifier>
            <issuer issuerIdScheme="http://www.fpml.org/coding-scheme/external/issuer-identifier">1027777778</issuer>
            <tradeId tradeIdScheme="http://www.fpml.org/coding-scheme/external/unique-transaction-identifier">12345678901234567890123456789013</tradeId>
        </partyTradeIdentifier>
        """
        return fragment

    @logged()
    def _construct_payment_fragment(self, payerPartyReference, receiverPartyReference):
        """
        """
        fragment = """<agreementDate>2010-10-31</agreementDate>
                <effectiveDate>2010-10-31</effectiveDate>
                <payment>
                    <payerPartyReference href="{p}"/>
                    <receiverPartyReference href="{r}"/>
                    <paymentAmount>
                        <currency>USD</currency>
                        <amount>1000</amount>
                    </paymentAmount>
                    <paymentDate>
                        <unadjustedDate>2010-10-31</unadjustedDate>
                        <dateAdjustments>
                            <businessDayConvention>NONE</businessDayConvention>
                        </dateAdjustments>
                    </paymentDate>
                </payment>""".format(p=payerPartyReference, r=receiverPartyReference)
        return fragment

    @logged()
    def _construct_party_copyfragment(self):
        """
        """
        fragment = """
        <party id="EXECVENID">
            <partyId partyIdScheme="http://www.fpml.org/coding-scheme/external/cftc/interim-compliant-identifier">ZNHTL6O2WODTKMPF1Z48</partyId>
            <partyName>ExecutionFacility</partyName>
        </party>
        """
        return fragment

    @logged()
    def _construct_tradeIdScheme(self, trade_xml):
        """
        """
        #traderefnbr = trade_xml.get_value("""//fpml:assertedEvent/fpml:trade/fpml:tradeHeader/fpml:partyTradeIdentifier/fpml:tradeId[@tradeIdScheme='TradeRefNbr']/text()""")

        traderefnbr = trade_xml.get_value("""//fpml:tradeHeader/fpml:partyTradeIdentifier/fpml:tradeId[@tradeIdScheme='TradeRefNbr']/text()""")
        traderefnbr_suppl = traderefnbr[::-1][:16]
        fragment = """
                <tradeId tradeIdScheme="TradeRefNbrSupplement">{fr}</tradeId>
                <tradeId tradeIdScheme="MatchID">matchId</tradeId>
                <tradeId tradeIdScheme="DealLinkId">ExampleDeal</tradeId>
                <tradeId tradeIdScheme="StrategyLinkId">ExampleStrategy</tradeId>
                """.format(fr=traderefnbr_suppl)
        return fragment
