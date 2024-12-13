import time
from collections import OrderedDict
from lxml import etree
from core import msxml, utils
from core.logs import logged


class SWXML(msxml.XML):
    """ A class to represent SWML, SWDML or SWBML in the test framework.

        It takes as a base class msxml.XML.
    """
    def __init__(self, xml):
        self.xml = self.load_xml(xml)

        version = self.get_swxml_version()

        fpml_namespaces = {'4-2': 'http://www.fpml.org/2005/FpML-4-2',
                           '4-3': 'http://www.fpml.org/2007/FpML-4-3',
                           '4-4': 'http://www.fpml.org/2007/FpML-4-4',
                           '4-5': 'http://www.fpml.org/2008/FpML-4-5',
                           '4-6': 'http://www.fpml.org/2009/FpML-4-6',
                           '4-7': 'http://www.fpml.org/2009/FpML-4-7',
                           '4-9': 'http://www.fpml.org/2010/FpML-4-9',
                           '5-3': 'http://www.fpml.org/FpML-5/confirmation',
                           '5-11': 'http://www.fpml.org/FpML-5/confirmation'                           
                           }

        if version[:1] in ['1', '2', '3']:
            if self.is_netting_instruction_xml():
                namespaces = {'fpml': fpml_namespaces['4-2']}
            else:
                namespaces = {}
                self.xpath_replacement = self.xpath_replacement_fpml_version_3
        elif version[:1] == '4':
            namespaces = {'fpml': fpml_namespaces[version]}

            self.xpath_replacement = self.xpath_replacement_fpml_version_4
        elif version == '5-3':
            namespaces = {'swml': 'http://www.markitserv.com/swml',
                          'fpml': fpml_namespaces[version],
                          'sw':   'http://www.markitserv.com/swml'}

            self.xpath_replacement = self.xpath_replacement_fpml_version_5
        elif version == '5-11':
            namespaces = {'swml': 'http://www.markitserv.com/swml-5-11',
                          'fpml': fpml_namespaces[version],
                          'sw':   'http://www.markitserv.com/swml'}

            self.xpath_replacement = self.xpath_replacement_fpml_version_5
            
            
        else:
            raise Exception('Unknown SWXML version: {version}'.format(version=version))

        super(SWXML, self).__init__(xml, namespaces)

    @logged()
    def xpath_replacement_fpml_version_3(self, value):
        """ Remove fpml: and swml: from xpaths for compatibility with version 3 SWML. """

        return value.replace('fpml:', '').replace('swml:', '')

    @logged()
    def xpath_replacement_fpml_version_4(self, value):
        """ Replace swml: with fpml: in xpaths for compatibility with version 4 SWML. """

        return value.replace('swml:', 'fpml:')

    @logged()
    def namespace_node_name(self, node_name):
        """ Get namespace node name after replacing xpath prefixes for SWML compatibility. """

        return super(SWXML, self).namespace_node_name(self.xpath_replacement(node_name))

    @logged()
    def xpath_replacement_fpml_version_5(self, value):
        """ No replacement for prefixes is required for version 5 SWML. """

        return value

    @logged()
    def get_node(self, xpath):
        """ Get node after replacing xpath prefixes for SWML compatibility. """

        xpath = self.xpath_replacement(xpath)

        return super(SWXML, self).get_node(xpath)

    @logged()
    def get_nodes(self, xpath):
        """ Get nodes after replacing xpath prefixes for SWML compatibility. """

        xpath = self.xpath_replacement(xpath)

        return super(SWXML, self).get_nodes(xpath)

    @logged()
    def get_swxml_version(self):
        """ Get swxml version of the XML. """

        return self.xml.xpath('string(/*/@version)')

    @logged()
    def replace_party(self, party, lebic, le_name):
        """ Replace party IDs for party with lebic and le_name. """

        self.set_value("//fpml:party[@id='" + party + "']/fpml:partyId",   lebic)

        self.set_value("//fpml:party[@id='" + party + "']/fpml:partyName", le_name)

    @logged()
    def add_party(self, party, lebic, le_name):
        """ Add the party with lebic and le_name. """

        if not self.has_node("//fpml:party[@id='" + party + "']/fpml:partyId"):
            party_xml = self.get_party_xml(party, lebic, le_name)

            product = self.get_trade_product()

            currency = self.get_trade_currency()

            if product == 'SingleCurrencyInterestRateSwap' and currency == 'BRL':
                self.xml_replace('<calculationAgent>', party_xml + '<calculationAgent>')
            elif self.get_swxml_version() == '3-0':
                self.xml_replace('</trade>', party_xml + '</trade>')
            else:
                self.xml_replace('</FpML>', party_xml + '</FpML>')
        else:
            self.replace_party(party, lebic, le_name)

    @logged()
    def get_party_xml(self, party, lebic, le_name):
        """ Generate party node XML for party with lebic and le_name. """

        return ('<party id="' + party + '">\n'
                '<partyId>'   + lebic + '</partyId>\n'
                '<partyName>' + le_name + '</partyName>\n'
                '</party>\n')

    @logged()
    def get_trade_product(self):
        """ Return product name from the XML. """

        return self.get_value('//swml:swProductType')

    @logged()
    def get_trade_date(self):
        """ Return trade date from the XML. """

        return self.get_value('//fpml:tradeHeader/fpml:tradeDate')

    @logged()
    def trade_currency_xpath(self, product):
        """ Return the xpath for currency for the given product. """

        rates_xpath = ('//fpml:swapStream[@id=\'floatingLeg\']/fpml:calculationPeriodAmount'
                       '/fpml:calculation/fpml:notionalSchedule/fpml:notionalStepSchedule/fpml:currency')

        cross_currency_xpath = ('//fpml:swapStream[@id=\'fixedLeg\']/fpml:calculationPeriodAmount'
                                '/fpml:calculation/fpml:notionalSchedule/fpml:notionalStepSchedule/fpml:currency')

        product_lookup = {
            'SingleCurrencyInterestRateSwap': rates_xpath,
            'OIS': rates_xpath,
            'Swaption': rates_xpath,
            'ZC Inflation Swap': rates_xpath,
            'Single Currency Basis Swap': rates_xpath,
            'Cross Currency Basis Swap': rates_xpath,
            'CapFloor': rates_xpath,
            'Cross Currency IRS': cross_currency_xpath,
            'FRA': '//fpml:notional/fpml:currency',
            'Equity Share Swap': '//fpml:notional/fpml:notionalAmount/fpml:currency',
            'Equity Index Swap': '//fpml:notional/fpml:notionalAmount/fpml:currency',
            'Equity Index Option': '//fpml:settlementCurrency',
            'Equity Share Option': '//fpml:settlementCurrency',
            'Share Dividend Swap': '//fpml:settlementCurrency',
            'Index Variance Swap': '//fpml:equityAmount/fpml:paymentCurrency/fpml:currency',
            'Share Variance Swap': '//fpml:equityAmount/fpml:paymentCurrency/fpml:currency',
            'Index Dividend Swap': '//fpml:fixedPayment/fpml:paymentAmount/fpml:currency',
            'Repurchase': '//fpml:nearLeg[@id="Purchase"]/fpml:settlementAmount/fpml:currency',
            
        }

        if product in product_lookup:
            return product_lookup[product]
        else:
            raise Exception('Unknown product: ' + str(product))

    @logged()
    def get_trade_currency(self):
        """ Return trade currency from the XML. """

        product = self.get_trade_product()

        xpath = self.trade_currency_xpath(product)

        return self.get_value(xpath)

    @logged()
    def trade_amount_xpath(self, product):
        """ Return the xpath for amount for the given product. """

        rates_xpath = ('//fpml:swapStream[@id=\'floatingLeg\']/fpml:calculationPeriodAmount'
                       '/fpml:calculation/fpml:notionalSchedule/fpml:notionalStepSchedule/fpml:initialValue')
                       

        cross_currency_xpath = ('//fpml:swapStream[@id=\'fixedLeg\']/fpml:calculationPeriodAmount'
                                '/fpml:calculation/fpml:notionalSchedule/fpml:notionalStepSchedule/fpml:initialValue')

        ivs_svs = ('//fpml:equitySwapTransactionSupplement/fpml:varianceLeg/fpml:equityAmount/fpml:variance'
                   '/fpml:vegaNotionalAmount')

        product_lookup = {
            'IRS': rates_xpath,
            'OIS': rates_xpath,
            'SWP': rates_xpath,
            'ZCIS': rates_xpath,
            'BSW': rates_xpath,
            'XBSW': rates_xpath,
            'XBS': rates_xpath,
            'CFL': rates_xpath,
            'XIRS': cross_currency_xpath,
            'REPURCHASE': '//fpml:floatingRateCalculation/fpml:spreadSchedule/fpml:initialValue', 
            'ESS': '//fpml:underlyer/fpml:singleUnderlyer/fpml:openUnits',
            'EIS': '//fpml:underlyer/fpml:singleUnderlyer/fpml:openUnits',
            'SDS': '//fpml:underlyer/fpml:singleUnderlyer/fpml:openUnits',
            'IDS': '//fpml:underlyer/fpml:singleUnderlyer/fpml:openUnits',
            'EIO': '//fpml:equityOptionTransactionSupplement/fpml:numberOfOptions',
            'ESO': '//fpml:equityOptionTransactionSupplement/fpml:numberOfOptions',
            'FRA': '//fpml:notional/fpml:amount',
            'XBS_2': '//fpml:fxLinkedNotionalSchedule/fpml:varyingNotionalCurrency',
            'IVS': ivs_svs,
            'SVS': ivs_svs,
            'DVS': ('//fpml:varianceLeg[fpml:legIdentifier/fpml:legId="0"]//fpml:amount//fpml:variance/'
                    'fpml:varianceAmount/fpml:amount'),
            'GenericProduct': '//sw:swGenericProduct/fpml:notional[@id="NotionalID_1"]/fpml:amount'
        }

        if product in product_lookup:
            return product_lookup[product]
        else:
            raise Exception('Unknown product: ' + str(product))

    @logged()
    def get_deal_amount(self, product):
        """ Return trade amount from the XML. """

        xpath = self.trade_amount_xpath(product)

        return self.get_value(xpath)

    @logged()
    def set_deal_amount(self, product, amount):
        """ Set trade amount in the XML. """

        self.set_value(self.trade_amount_xpath(product), str(amount))

    @logged()
    def remove_novation(self):
        """ Remove novation node from the XML. """

        self.remove_node('//fpml:novation')

    @logged()
    def get_swxml_party_hash(self):
        """ Workout the party prefix depending on XML version. """

        if self.get_swxml_version() == '3-0':
            return '#'
        else:
            return ''

    @logged()
    def get_payer(self, product):
        """ Return the payer reference from the XML. """

        if product in ['IRS', 'OIS']:
            xpath = "//fpml:swap/fpml:swapStream[@id='fixedLeg']/fpml:payerPartyReference"
        elif product == 'XBS':
            xpath = "//fpml:swapStream[@id='floatingLeg']/fpml:payerPartyReference"
        elif product in ['EIO', 'ESO']:
            xpath = '//fpml:equityOptionTransactionSupplement/fpml:buyerPartyReference'
        elif product == 'FRA':
            xpath = '//fpml:fra/fpml:buyerPartyReference'
        elif product == 'SWP':
            xpath = '//fpml:swaption/fpml:buyerPartyReference'
        else:
            raise Exception('Unsupported product: ' + str(product))

        return self.get_attribute(xpath, 'href')

    @logged()
    def get_party_payer(self, product):
        """ Return the party payer from the XML. """

        party_hash = self.get_swxml_party_hash()

        if self.get_payer(product) == party_hash + 'partyA':
            return self.party_info_side('A', 'B', party_hash)
        else:
            return self.party_info_side('B', 'A', party_hash)

    @logged()
    def party_info_side(self, party1, party2, party_hash):
        """ Return party side information from the XML. """

        return {'OriginalPayer':    party_hash + 'party' + party1,
                'OriginalReceiver': party_hash + 'party' + party2,
                'PayerLE':          self.get_value("//party[@id='party" + party1 + "']/partyId"),
                'ReceiverLE':       self.get_value("//party[@id='party" + party2 + "']/partyId")}

    @logged()
    def modify(self, modification, add_namespace='fpml'):
        """ Modify the XML and add the fpml prefix to the xpath if required. """
        super(SWXML, self).modify(modification, add_namespace)

    @logged()
    def check_xml(self, checks, add_namespace='fpml'):
        """ Check the XML using checks.

            Add the fpml prefix to the xpath if required.
        """
        new_checks = []
        for check in checks.split(';'):
            assert '==' in check, ('Check must use "==" to separate xpath and value '
                                   'and must not be blank. checks: {d}'.format(d=checks.split(';')))

            xpath, expected = check.rsplit('==', 1)

            if add_namespace:
                xpath = self.add_namespace_to_xpath(xpath, add_namespace)

            new_checks.append('{xpath}=={expected}'.format(xpath=xpath, expected=expected))

        super(SWXML, self).check_xml(';'.join(new_checks))

    @logged()
    def swxml_type(self):
        if self.has_node('//swml:SWML'):
            return 'SWML'
        elif self.has_node('//swml:SWDML'):
            return 'SWDML'
        elif self.has_node('//swml:SWBML'):
            return 'SWBML'
        else:
            raise Exception('XML must contain SWML, SWDML or SWBML node')

    @logged()
    def is_netting_instruction_xml(self):
        """
        type something here
        """
        self.xpath_replacement = self.xpath_replacement_fpml_version_4
        self.namespaces = {'fpml': 'http://www.fpml.org/2005/FpML-4-2'}
        if self.has_node('//fpml:NettingInstruction'):
            return True
        return False

    @logged()
    def get_xsd_file(self):
        """ Returns the xsd file for the xml"""
        xml_type = self.swxml_type()
        node = self.get_node('//swml:{t}'.format(t=xml_type))
        xsi_namespace = '{'+ node.nsmap['xsi']+ '}'
        xsd_attr = "{n}schemaLocation".format(n=xsi_namespace)
        return utils.get_field(node.get(xsd_attr), " ", 1)

    @logged()
    def add_pb_amendment_to_swdml(self):
        """ Append PB Amendment xml tags into existing swdml"""

        pbxml= """<swGiveUp>
                <swCustomerTransaction>
                    <swCustomer href="{version}partyB" />
                    <swPrimeBroker href="{version}partyC" />
                </swCustomerTransaction>

                <swInterDealerTransaction>
                    <swExecutingDealer href="{version}partyA" />
                    <swPrimeBroker href="{version}partyC" />
                </swInterDealerTransaction>
                </swGiveUp>""".format(version=self.get_swxml_party_hash())

        self.import_fragment_before('//swStructuredTradeDetails', pbxml)

class MatchInfoXML(msxml.XML):
    """ A class for processing match info XML. """

    def __init__(self, xml):
        super(MatchInfoXML, self).__init__(xml, {'fpml': 'http://www.fpml.org/2010/FpML-4-9',
                                                 'mi': 'http://www.markitserv.com/2011/matchInfo-1-0'})


class PositionChangeXML(msxml.XML):
    """ A class for processing position change XML. """

    def __init__(self, xml):
        super(PositionChangeXML, self).__init__(xml, {'fpml': 'http://www.fpml.org/2010/FpML-4-9'})

    @logged()
    def modify(self, modification, add_namespace='fpml'):
        super(PositionChangeXML, self).modify(modification, add_namespace)


@logged()
def get_ds_update_field(field):
    """ Return XML node names for deal sink update values. """

    return {'Private Booking State': 'swPrivateBookingState',
            'Private State Comment': 'swPrivateDealSinkComment',
            'Private Deal Sink Confirmation': 'swPrivateDealSinkConfirmation',
            'Private Internal Trade ID': 'swPrivateTradeId',
            'Book ID': 'swTradingBookId',
            'Broker': 'swBrokerPartyId',
            'Sales Credit Amount': 'swSalesCredit',
            'Private Will Clear': 'swSendForClearing',
            'Additional Field': 'swAdditionalField',
            'Brokerage Amount Currency': 'currency',
            'Brokerage Amount': 'amount',
            'DF Reporting Parent': 'swDFReporting',
            'Private USI': 'swUSI',
            'OPV Type': 'swOffPlatformVerificationType'}[field]


@logged()
def convert_ds_update_fields_to_xpath(fields):
    """ Return xpaths for deal sink update nodes. """

    result = ''
    for f in fields.split(';'):
        if f != '':
            field, value = f.split('=')
            
            if '|' in field:
                field = field.split('|')[1]

            if 'Additional Field' in field:
                add_fld_seq = utils.get_field(field, ' ', 2)
                
                xpath = "swAdditionalField" + add_fld_seq + '=' + value
            else:
                xpath = get_ds_update_field(field) + '=' + value

            result = utils.merge_string(result, xpath, ';')
    
    return result


@logged()
def get_sink_update(base_path, tc_field_str='', ds_updates=''):
    """ Generate deal sink update XML. """

    sink_update = utils.merge_string(ds_updates, convert_ds_update_fields_to_xpath(tc_field_str), ';')

    values = {}
    for item in sink_update.split(";"):
        if item != '':
            key, value = item.split("=")
            values[key] = value

    private_data = build_private_data_node(private_data_node='swPrivateData', **values)

    sink_update_xml = '<?xml version="1.0"?><SinkUpdate>{private_data}</SinkUpdate>'.format(private_data=private_data)

    sink_update_xml = msxml.XML(sink_update_xml)

    xslt = utils.read_file_contents(utils.path_join(base_path,
                                                    'SupportApps',
                                                    'XMLTransformation',
                                                    'xsl_files',
                                                    'sinkupdate.xsl'))

    xslt = msxml.XML(xslt)

    transform = etree.XSLT(xslt.xml)

    return etree.tostring(transform(sink_update_xml.xml), pretty_print=True)


@logged()
def get_private_data(base_path,
                     PrivateDataFile=None,
                     privateDataXML= None,
                     **kwargs):
    """ Generate private data XML. """

    if PrivateDataFile:
            private_data = utils.read_file_contents(utils.path_join(base_path, 'TradeData', PrivateDataFile))
            return private_data
    
    elif privateDataXML:
        private_data = privateDataXML
        return private_data

    else:
        private_data = build_private_data_node(private_data_node='PrivateData', **kwargs)

        private_data = '<?xml version="1.0"?>{node}'.format(node=private_data)

    private_data = msxml.XML(private_data)

    xslt = utils.read_file_contents(utils.path_join(base_path, 
                                                    'SupportApps',
                                                    'XMLTransformation',
                                                    'xsl_files',
                                                    'privatedata.xsl'))
    xslt = msxml.XML(xslt)

    transform = etree.XSLT(xslt.xml)

    return etree.tostring(transform(private_data.xml), pretty_print=True)


@logged()
def build_private_data_node(private_data_node='PrivateData', **kwargs):
    """ Generate private data node XML. """

    private_data = msxml.XML('<{node}></{node}>'.format(node=private_data_node))

    if 'swTradingBookId' not in kwargs:
        kwargs['swTradingBookId'] = 'Book1'

    normalisation_nodes = ['swNormalisationDate', 'swOriginalTradeDate', 'swOriginalEffectiveDate',
                           'swOriginalTerminationDate']

    futures_nodes = ['swFutureName', 'swQuantity', 'swMaturity', 'swDescription', 'swPrice']

    broker_amount_nodes = ['amount', 'currency']

    ds_match_nodes = ['swDSMatchComment', 'swDSMatchSuperId', 'swDSMatchDeskId', 'swDSMatchDesignatedPartyId',
                      'swDSMatchBrokerName']

    credit_novation_clearing_nodes = ['swCreditNovationClearingStatus', 'swCCPClearingStatus',
                                      'swCCPClearingFailureReason', 'swEECCPTradeId', 'swRPCCPTradeId',
                                      'swEEClearedTradeUSI', 'swEEClearedTradeUSINamespace', 'swRPClearedTradeUSI',
                                      'swRPClearedTradeUSINamespace']

    df_reporting_nodes = ['swUSI', 'swUSINamespace']


    private_data_node = '//' + private_data_node

    # Sort the kwargs dictionary by value
    # This ensures swAdditionalFields will be in the right order
    # Other fields will be put in the right order when the xml is transformed by the calling function
    items = OrderedDict(sorted(kwargs.items(), key=lambda x: x[1]))

    for key, value in items.iteritems():
        if key in broker_amount_nodes:
            private_data.add_parent_node_and_value(private_data_node, 'swBrokerageAmount', key, value)
        elif key in normalisation_nodes:
            private_data.add_parent_node_and_value(private_data_node, 'swNormalisation', key, value)
        elif key in futures_nodes:
            private_data.add_parent_node_and_value(private_data_node, 'swAssociatedFuture', key, value)
        elif key in ds_match_nodes:
            private_data.add_parent_node_and_value(private_data_node, 'swDSMatchWorkflowFields', key, value)
        elif key in credit_novation_clearing_nodes:
            private_data.add_parent_node_and_value(private_data_node, 'swCreditNovationClearingStatus', key, value)
        elif key in df_reporting_nodes:
            private_data.add_parent_node_and_value(private_data_node, 'swDFReporting', key, value)
        elif 'swAdditionalField' in key:
            additional_field = '<swAdditionalField sequence="{seq}">{value}</swAdditionalField>'.format(seq=key[-1:],
                                                                                                        value=value)
            private_data.import_fragment_under(private_data_node, additional_field)
        else:
            private_data.add_node(private_data_node, key)
            private_data.set_value(private_data_node + '/' + key, kwargs[key])

    return private_data.print_xml()


@logged()
def novated_amount_node(product):
    """ Return novated amount node name. """

    if product in ['IRS', 'FRA', 'OIS', 'SWP', 'ZCIS', 'BSW', 'XIRS', 'XBSW', 'XBS']:
        return 'novatedAmount'
    if product in ['EIO', 'ESO']:
        return 'novatedNumberOfOptions'
    if product in ['EIS', 'ESS']:
        return 'swNovatedUnits'
    if product == 'IDS':
        return 'swNovatedUnits'
    if product in ['IVS', 'SVS']:
        return 'novatedVarianceAmount'

    raise Exception('Unknown product: ' + str(product))


@logged()
def set_generic_product_position_change(swdml, product, position_change_type):
    """ Set position change amount for a generic product. """

    amount = float(swdml.get_deal_amount(product))

    if position_change_type == 'Increase':
        amount += 100000
    elif position_change_type == 'PartialTermination':
        amount -= 100000
    else:
        raise Exception('Unknown position_change_type: ' + str(position_change_type))

    swdml.set_value('//swml:swExtendedTradeDetails/swml:swAmendmentType', position_change_type)

    swdml.set_deal_amount(product, str(amount))


@logged()
def get_equity_swap_position_change(position_change_type,
                                    trade_date,
                                    number_of_options,
                                    new_number_of_options,
                                    currency,
                                    payer,
                                    receiver):
    """ Get position change XML for an equity swap product. """



    if position_change_type in ['FullTerminationAmendment',
                                'PartialTerminationAmendment',
                                'IncreaseAmendment']:
        pc_entry = '<pcEntry>1</pcEntry>\n'
    else:
        pc_entry = ''

    return """{pc_entry}<equity>
                <equitySwap>
                  <effectiveDate>{trade_date}</effectiveDate>
                  <numberOfUnits>{number_of_options}</numberOfUnits>
                  <newNumberOfUnits>{new_number_of_options}</newNumberOfUnits>
                  <price>
                    <currency>{currency}</currency>
                    <amount>11.0</amount>
                  </price>
                  <referencePrice>14.3</referencePrice>
                  <referenceFXRate>1.3</referenceFXRate>
                  <positionChangeFee>
                    <payerPartyReference>{payer}</payerPartyReference>
                    <receiverPartyReference>{receiver}</receiverPartyReference>
                    <paymentAmount>
                      <currency>{currency}</currency>
                      <amount>9999</amount>
                    </paymentAmount>
                    <paymentDate>{trade_date}</paymentDate>
                  </positionChangeFee>
                </equitySwap>
              </equity>""".format(pc_entry=pc_entry, trade_date=trade_date, number_of_options=number_of_options,
                                  currency=currency, new_number_of_options=new_number_of_options,
                                  payer=payer, receiver=receiver)


@logged()
def get_dividend_swap_position_change(trade_date, number_of_options, new_number_of_options, payer, receiver):
    """ Get position change XML for an dividend swap product. """

    return """<equity>
                <dividendSwap>
                  <numberOfUnits>{number_of_options}</numberOfUnits>
                  <newNumberOfUnits>{new_number_of_options}</newNumberOfUnits>
                  <positionChangeFee>
                    <payerPartyReference>{payer}</payerPartyReference>
                    <receiverPartyReference>{receiver}</receiverPartyReference>
                      <paymentAmount>
                        <currency>GBP</currency>
                        <amount>300</amount>
                      </paymentAmount>
                    <paymentDate>{trade_date}</paymentDate>
                  </positionChangeFee>
                </dividendSwap>
              </equity>""".format(number_of_options=number_of_options, new_number_of_options=new_number_of_options,
                                  payer=payer, receiver=receiver, trade_date=trade_date)


@logged()
def get_variance_swap_position_change(trade_date, number_of_options, new_number_of_options, payer, receiver):
    """ Get position change XML for an variance swap product. """

    return """<equity>
                <varianceSwap>
                  <vegaNotionalAmount>{number_of_options}</vegaNotionalAmount>
                  <newVegaNotionalAmount>{new_number_of_options}</newVegaNotionalAmount>
                  <terminationFee>
                    <payerPartyReference>{payer}</payerPartyReference>
                    <receiverPartyReference>{receiver}</receiverPartyReference>
                    <paymentAmount>
                      <currency>EUR</currency>
                      <amount>22500.0</amount>
                    </paymentAmount>
                    <paymentDate>{trade_date}</paymentDate>
                  </terminationFee>
                </varianceSwap>
              </equity>""".format(number_of_options=number_of_options,
                                  new_number_of_options=new_number_of_options,
                                  payer=payer, receiver=receiver, trade_date=trade_date)


@logged()
def get_equity_option_position_change(trade_date, number_of_options, new_number_of_options, currency, payer, receiver):
    """ Get position change XML for an equity option product. """

    return """<equity>
                <equityOption>
                  <numberOfOptions>{number_of_options}</numberOfOptions>
                  <newNumberOfOptions>{new_number_of_options}</newNumberOfOptions>
                  <equityPremium>
                    <payerPartyReference>{payer}</payerPartyReference>
                    <receiverPartyReference>{receiver}</receiverPartyReference>
                    <paymentAmount>
                      <currency>{currency}</currency>
                      <amount>12000</amount>
                    </paymentAmount>
                    <paymentDate>{trade_date}</paymentDate>
                    <pricePerOption>
                      <currency>{currency}</currency>
                      <amount>10.0</amount>
                    </pricePerOption>
                  </equityPremium>
                </equityOption>
              </equity>""".format(number_of_options=number_of_options, new_number_of_options=new_number_of_options,
                                 payer=payer, receiver=receiver, currency=currency, trade_date=trade_date)


@logged()
def calculate_number_of_options(position_change_type, number_of_options=0.0, new_number_of_options=0.0,
                                number_of_options_swdml=0.0, pending_pc_units=0.0):
    """ Calculate number of options for an equity position change. """

    if number_of_options == 0.0:
        if position_change_type in ['PartialDecrease', 'PartialDecreaseAmendment', 'PartialTermination',
                                    'PartialTerminationAmendment']:
            number_of_options = -1
        elif position_change_type == 'Increase':
            number_of_options = 1
        elif position_change_type == 'IncreaseAmendment':
            number_of_options = 2

    if new_number_of_options == 0.0:
        new_number_of_options = float(number_of_options_swdml) + float(number_of_options) + float(pending_pc_units)

    if position_change_type in ['FullDecrease', 'Decrease', 'DecreaseAmendment', 'FullTermination',
                                'FullDecreaseAmendment', 'FullTerminationAmendment']:
        number_of_options = new_number_of_options
        new_number_of_options = 0

    elif position_change_type in ['PartialDecreaseAmendment','PartialTerminationAmendment']:
        number_of_options = abs(number_of_options) + 1

    return str(abs(float(number_of_options))), str(abs(float(new_number_of_options)))


@logged()
def get_cash_exercise_xml():
    """ Generate cash exercise XML. """

    return """<Exercise>
                <exerciseDate>{today}</exerciseDate>
                <Swaption>
                  <swaptionExerciseType>
                    <cashExercise>
                      <settlementRate>10</settlementRate>
                    </cashExercise>
                  </swaptionExerciseType>
                </Swaption>
              </Exercise>""".format(today=time.strftime("%Y-%m-%d"))


@logged()
def get_cancellation_xml(product_short_code, booked_in_error=None):
    """ Generate cancellation XML. """
    if product_short_code in ['ESO', 'EIO', 'ESS', 'EIS', 'GenericProduct',
                              'SVS', 'IVS', 'SDS', 'IDS', 'SVO', 'IVO', 'DVS']:
        # Products which do not require a Cancellation Fee
        return ''

    today = time.strftime('%Y-%m-%d')

    tomorrow = time.strftime('%Y-%m-%d', time.localtime(time.time() + 24*3600))

    result = """<cancellation xmlns="http://www.fpml.org/2005/FpML-4-2"
                              xmlns:dsig="http://www.w3.org/2000/09/xmldsig#"
                              xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
                              xsi:schemaLocation="http://www.fpml.org/2005/FpML-4-2 Cancellation.xsd">
                <cancellationFee>
                  <payReceiveDirection>Pay</payReceiveDirection>
                    <paymentAmount>
                      <currency>GBP</currency>
                      <amount>1000000</amount>
                    </paymentAmount>
                  <paymentDate>
                    <unadjustedDate>{today}</unadjustedDate>
                    <dateAdjustments>
                      <businessDayConvention>FOLLOWING</businessDayConvention>
                       <businessCenters>
                        <businessCenter>GBLO</businessCenter>
                      </businessCenters>
                    </dateAdjustments>
                  </paymentDate>
                </cancellationFee>""".format(today=today)

    if booked_in_error == 'True':
        result += '<swCancellationType>BookedInError</swCancellationType>'

    result += """<swModificationTradeDate>{today}</swModificationTradeDate>
                 <swModificationEffectiveDate>{tomorrow}</swModificationEffectiveDate>
                 </cancellation>""".format(today=today, tomorrow=tomorrow)

    return result


@logged()
def get_full_exercise_xml(swdml, product):
    """ Generate full exercise XML. """

    number_of_options = swdml.get_deal_amount(product)

    today = time.strftime('%Y-%m-%d')

    return """<?xml version="1.0" encoding="UTF-8" ?>
              <Exercise>
                <exerciseDate>{today}</exerciseDate>
                <Equity xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">
                  <exerciseType>FullExercise</exerciseType>
                  <equityOptionExercise>
                    <exerciseNumberOfOptions>{number_of_options}</exerciseNumberOfOptions>
                  </equityOptionExercise>
                </Equity>
              </Exercise>""".format(today=today, number_of_options=number_of_options)


@logged()
def get_partial_exercise_xml(swdml, product, exercise_number_of_options=None):
    """ Generate partial exercise XML."""

    number_of_options = swdml.get_deal_amount(product)
    if not exercise_number_of_options:
        exercise_number_of_options = 1
    # Added support for partial exercise from process sheet
    remaining_number_of_options = int(number_of_options) - int(exercise_number_of_options)

    today = time.strftime('%Y-%m-%d')

    return """<?xml version="1.0" encoding="UTF-8" ?>
              <Exercise xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">
                <exerciseDate>{today}</exerciseDate>
                <Equity>
                  <exerciseType>PartialExercise</exerciseType>
                  <equityOptionExercise>
                    <exerciseNumberOfOptions>{exercise_number_of_options}</exerciseNumberOfOptions>
                    <remainingNumberOfOptions>{remaining_number_of_options}</remainingNumberOfOptions>
                  </equityOptionExercise>
                </Equity>
              </Exercise>""".format(today=today, exercise_number_of_options=exercise_number_of_options,
                                    remaining_number_of_options=remaining_number_of_options)


@logged()
def get_physical_exercise_xml(OneStep=False):
    """ Generate physical exercise XML. """

    return """<Exercise>
                <exerciseDate>{today}</exerciseDate>
                <Swaption>
                  <swaptionExerciseType>
                    <physicalExercise>
                      <createAffirmReleaseSwap>{one_step}</createAffirmReleaseSwap>
                      <book>Book1</book>
                    </physicalExercise>
                  </swaptionExerciseType>
                </Swaption>
              </Exercise>""".format(today=time.strftime('%Y-%m-%d'), one_step='true' if OneStep else 'false')


@logged()
def get_error_correction_xml(swdml):
    """Error Correction XML
    :rtype : object
    """
    today = time.strftime('%Y-%m-%d')

    post_trade_fragment =  """<to_be_removed>
    <swAmendmentType>ErrorCorrection</swAmendmentType>
    <swModificationTradeDate>{dt}</swModificationTradeDate>
    <swModificationEffectiveDate>{dt}</swModificationEffectiveDate>
    </to_be_removed>""".format(dt=today)
    #Import fragment after a particular tag
    swdml.import_fragment_after("//fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swTradeHeader",
                                        post_trade_fragment)
    out = swdml.print_xml().replace('<to_be_removed>', '')
    out = out.replace('</to_be_removed>', '')
    swdml.xml = swdml.load_xml(out)
    return swdml.print_xml()

@logged()
def convert_blotter_name_to_deal_info_xpath(checks):
    """ Get the xpath to represent a blotter name. """

    conversions = {'TRADE ID': '//DealStateInfo/Deal[1]/tradeId',
                   'PRODUCT': '//DealStateInfo/Deal[1]/productName',
                   'VERSION': '//DealStateInfo/Deal[1]/swTradeVersionId',
                   'PRIVATE VERSION': '//DealStateInfo/Deal[1]/swPrivateDataVersionId',
                   'CONTRACT STATE': '//DealStateInfo/Deal[1]/swContractState',
                   'TRADER': '//DealStateInfo/Deal[1]/Recipient/swUserName',
                   'BOOKING STATE': '//fpml:swPrivateData/fpml:swPrivateBookingState',
                   'MATCHING TRADE ID': '//fpml:swReplacedTradeId',
                   'TRADE MODE': '//DealStateInfo/Deal[1]/swTradeMode',
                   'COUNTERPARTY L/E': '//fpml:party[@id="partyB"]/fpml:partyName'}
    result = ''

    for check in checks.split(';'):
        field, value = check.split('=')

        check = '{xpath}=={value}'.format(xpath=conversions[field.upper()], value=value)

        result = utils.merge_string(result, check, ';')

    return result


@logged()
def get_unadjusted_date(swdml, product):
    """ Return unadjusted date from the XML. """

    if product in ['IRS', 'FRA', 'ZCIRS', 'ZCIS', 'OIS', 'XIRS', 'XBS',
                   'SWP', 'BSW', 'IVS', 'SVS', 'EIO', 'ESS', 'IDS']:
        return swdml.get_values('//fpml:unadjustedDate')[0]
    else:
        raise Exception('Unsupported product: ' + str(product))


@logged()
def calculate_partial_amount(swdml, partial_percentage, product=''):
    """ Calculate partial amount. """

    amount = float(swdml.get_deal_amount(product))

    amount = (amount / 100) * float(partial_percentage)

    if product in ['EIS', 'ESS', 'IDS']:
        return str(int(round(amount, 0)))
    else:
        return str(round(amount, 2))


@logged()
def get_novation_currency_amount_xml(swdml, currency='', product='', partial_percentage=100):
    """ Get novation currency amount node XML. """

    amount = calculate_partial_amount(swdml, partial_percentage, product)

    if product in ['SVS', 'IVS', 'EIO', 'ESO', 'EIS', 'ESS', 'IDS']:
        return amount
    else:
        return '<currency>' + str(currency) + '</currency>\n<amount>' + amount + '</amount>'


@logged()
def get_novated_fv_xml(product, currency, swdml):
    """ Get novated future value node XML. """

    if product == 'IRS' and currency == 'BRL':
        fv_amount = swdml.get_value('/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails'
                                    '/fpml:swExtendedTradeDetails/fpml:swFutureValue'
                                    '/fpml:swNotionalFutureValue/fpml:amount')

        return '<swNovatedFV>\n<currency>BRL</currency>\n<amount>' + fv_amount + '</amount></swNovatedFV>'
    else:
        return ''


@logged()
def get_cross_currency_novated_amount_xml(swdml, product, reporting=None):
    """ Get cross currency novated amount node XML. """

    if product in ['XIRS', 'XBS']:
        initial_value_xpath = ('//fpml:swapStream[@id="floatingLeg"]/fpml:calculationPeriodAmount'
                               '/fpml:calculation/fpml:notionalSchedule/fpml:notionalStepSchedule/fpml:initialValue')
        currency_xpath = ('//fpml:swapStream[@id="floatingLeg"]/fpml:calculationPeriodAmount'
                              '/fpml:calculation/fpml:notionalSchedule/fpml:notionalStepSchedule/fpml:currency')

        if product == 'XIRS' and reporting == True:
            currency_xpath = ('//fpml:swapStream[@id="floatingLeg"]/fpml:calculationPeriodAmount'
                              '/fpml:calculation/fpml:fxLinkedNotionalSchedule/fpml:varyingNotionalCurrency')
            initial_value_xpath = ('//fpml:swapStream[@id="floatingLeg"]/fpml:calculationPeriodAmount'
                                   '/fpml:calculation/fpml:fxLinkedNotionalSchedule/fpml:initialValue')

        if product == 'XBS':
            if reporting == True:
                currency_xpath = ('//fpml:swapStream[@id="floatingLeg2"]/fpml:calculationPeriodAmount'
                                  '/fpml:calculation/fpml:notionalSchedule/fpml:notionalStepSchedule/fpml:currency')
            else:
                currency_xpath = ('//fpml:swapStream[@id="floatingLeg2"]/fpml:calculationPeriodAmount'
                                  '/fpml:calculation/fpml:fxLinkedNotionalSchedule/fpml:varyingNotionalCurrency')

        return """<swNovatedAmount>
                    <currency>{currency}</currency>
                    <amount>{value}</amount>
                    </swNovatedAmount>""".format(currency=swdml.get_value(currency_xpath),
                                               value=swdml.get_value(initial_value_xpath))
    else:
        return ''


@logged()
def get_business_day_convention(swdml, product):
    """ Return business day convention from the XML. """

    if product in ['IRS', 'FRA', 'ZCIS', 'OIS', 'XIRS', 'XBS', 'SWP', 'BSW', 'IVS', 'EIO']:
        return swdml.get_values('//fpml:businessDayConvention')[0]
    elif product in ['ESS', 'SVS']:
        return 'NotApplicable'
    else:
        raise Exception('Unsupported product: ' + str(product))


@logged()
def get_business_center(swdml, product):
    """ Return business center from the XML. """

    if product in ['IRS', 'FRA', 'ZCIS', 'OIS', 'XIRS', 'XBS', 'SWP', 'BSW']:
        return swdml.get_values('//fpml:businessCenter')[0]
    elif product in ['EIO', 'ESS', 'SVS']:
        return ''
    else:
        raise Exception('Unsupported product: ' + str(product))


@logged()
def get_novation_clearing_xml(product, add_data_string):
    """ Get novation clearing node XML. """

    clearing_xml = ''

    if product in ['IRS', 'OIS', 'FRA', 'BSW'] and add_data_string:
        for item in add_data_string.split(';'):
            if utils.get_field(item, '=', 0) == '//swBilateralClearingHouse/partyId':
                clearing_xml += '<swBilateralClearingHouse><partyId>' + utils.get_field(item, '=', 1) + '</partyId>' + clearing_xml
            elif utils.get_field(item, '=', 0) == '//swBilateralClearingHouse/partyName':
                clearing_xml += '<partyName>' + utils.get_field(item, '=', 1) + '</partyName>\n</swBilateralClearingHouse>'

    return clearing_xml


@logged()
def get_novation_xml(swdml, product, partial_perc, menu_user_type, four_way, add_data_string='',
                     novation_fee='False', fee_amount='5000.0', reporting=None):
    """ Generate novation XML. """

    novation_date = swdml.get_trade_date()

    novation_trade_date = swdml.get_trade_date()

    fee_currency = swdml.get_trade_currency()

    party_hash = swdml.get_swxml_party_hash()

    novation_xml = """<novation>
                        <transferor href="{hash}partyA"/>
                        <transferee href="{hash}partyC"/>
                        <remainingParty href="{hash}partyB"/>""".format(hash=party_hash)

    if four_way:
        novation_xml += '<otherRemainingParty href="{hash}partyD"/>\n'.format(hash=party_hash)

    node_name = novated_amount_node(product)

    novation_currency_amount_xml = get_novation_currency_amount_xml(swdml, fee_currency, product, partial_perc)

    novation_xml += """<novationDate>{novation_date}</novationDate>
                       <novationTradeDate>{novation_trade_date}</novationTradeDate>
                       <{node_name}>{novation_currency_amount_xml}</{node_name}>
                       """.format(novation_date=novation_date,
                                  novation_trade_date=novation_trade_date,
                                  node_name=node_name,
                                  novation_currency_amount_xml=novation_currency_amount_xml)

    novation_xml += get_novated_fv_xml(product, fee_currency, swdml)

    novation_xml += get_cross_currency_novated_amount_xml(swdml, product, reporting)

    novation_xml += '<fullFirstCalculationPeriod>true</fullFirstCalculationPeriod><nonReliance/>'

    if partial_perc != 100:
        novation_xml += '<swPartialNovationIndicator>true</swPartialNovationIndicator>'

    novation_xml += get_novation_clearing_xml(product, add_data_string)

    if menu_user_type:
        if menu_user_type.lower() == 'remaining':
            novation_xml += '<swNovationInitiatorReference href="' + party_hash + 'partyB"/>'
        elif menu_user_type.lower() == 'incoming':
            novation_xml += '<swNovationInitiatorReference href="' + party_hash + 'partyC"/>'

    if novation_fee == 'True':
        unadjusted_date = get_unadjusted_date(swdml, product)

        business_day_convention = get_business_day_convention(swdml, product)

        # None not valid convention for fee payments
        if business_day_convention == 'NONE':
            business_day_convention = 'MODFOLLOWING'

        business_center = get_business_center(swdml, product)

        if business_center:
            business_center = '<businessCenters><businessCenter>{bc}</businessCenter></businessCenters>'.format(
                bc=business_center)

        payment_xml = """<payment>
                           <payerPartyReference href="{hash}partyA"/>
                           <receiverPartyReference href="{hash}partyC"/>
                           <paymentAmount>
                             <currency>{currency}</currency>
                             <amount>{amount}</amount>
                           </paymentAmount>
                           <paymentDate>
                             <unadjustedDate>{date}</unadjustedDate>
                             <dateAdjustments>
                               <businessDayConvention>{convention}</businessDayConvention>
                               {center}
                             </dateAdjustments>
                           </paymentDate>
                           <paymentType>Novation</paymentType>
                         </payment>""".format(hash=party_hash, currency=fee_currency, amount=fee_amount,
                                              date=unadjusted_date, convention=business_day_convention,
                                              center=business_center)
        novation_xml += payment_xml

    novation_xml += '</novation>'

    return novation_xml


@logged()
def get_position_change_type(post_trade_event):
    """ Return position change XML name. """

    return {'partial decrease': 'PartialDecrease',
            'partial decrease amendment': 'PartialDecreaseAmendment',
            'increase': 'Increase',
            'increase amendment': 'IncreaseAmendment',
            'decrease': 'FullDecrease',
            'full decrease': 'FullDecrease',
            'full decrease amendment': 'FullDecreaseAmendment',
            'full termination': 'FullTermination',
            'full termination amendment': 'FullTerminationAmendment',
            'partial termination': 'PartialTermination',
            'partial termination amendment': 'PartialTerminationAmendment',
            'termination': 'Termination',
            'extension': 'Extension',
            're-rate': 'Re-rate'}[post_trade_event.lower()]


@logged()
def get_transfer_recipient_xml(user_ids, include_xml_tag=True):
    """ Return transfer recipient XML. """

    transfer_xml = ''

    if include_xml_tag:
        transfer_xml = '<?xml version="1.0"?>'

    transfer_xml += '<TransferRecipient>'

    for user_id in user_ids.split(';'):
        if user_id != '':
            transfer_xml += '<UserId>' + user_id + '</UserId>'

    transfer_xml += '</TransferRecipient>'

    return transfer_xml


@logged()
def construct_allocation_xml(payer, receiver, currency, amount, party_hash, reporting_party=''):
    """ Generate allocation XML. """

    result = """<swAllocation>
                  <swStreamReference href="{party_hash}fixedLeg"/>
                  <payerPartyReference href="{payer}"/>
                  <receiverPartyReference href="{receiver}"/>
                  <allocatedNotional>
                    <currency>{currency}</currency>
                    <amount>{amount}</amount>
                  </allocatedNotional>""".format(party_hash=party_hash, payer=payer, 
                                                 receiver=receiver, currency=currency, amount=amount)

    if reporting_party != '':
        result += """<swAllocationReportingDetails>
                       <swObligatoryReporting>true</swObligatoryReporting>
                       <swReportingCounterpartyReference href="%s"/>
                     </swAllocationReportingDetails>""" % reporting_party

    result += '</swAllocation>\n'

    return result





