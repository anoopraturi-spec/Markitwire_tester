#!/usr/bin/env python

"""Given a piece of swml, spit out an sdr message for it. Put in suitably obvious nonsense mappings where we need them."""

from pyscal.tools.common import xmlFileDiff

import sys
import os
from lxml import etree

def now():

    from datetime import datetime
    d = datetime.utcnow().strftime('%Y-%m-%dT%H:%M:%SZ')
    return d

def find_root():

    root = os.getenv('SW_UNIT_TEST_SRCROOT')
    if not root:
        raise Exception('error: SW_UNIT_TEST_SRCROOT has to be defined')

    return root

root = find_root()

schematron_dependencies = {
    'reporting' : [ 'header', 'body' ],
    'header' : [],
    'body' : [ 'report' ],
    'report' : [ 'trade' ],
    'trade' : [],
    'ird-recordkeeping' : [] }

class Transformer(object):

    def __init__(self, name, stylesheet, schema):

        self.name = name
        self.stylesheet = stylesheet
        self.schema_path = schema
        self.transform = None
        self.schema = None
        self.schematron = None

    def get_transform(self):

        if self.transform:
            return self.transform

        xsl = etree.ElementTree(file = os.path.join(root, 'sdr', 'transform', self.stylesheet))

        self.transform = etree.XSLT(xsl)

        return self.transform

    def get_schema(self, options):

        if self.schema:
            return self.schema

        self.schema = etree.XMLSchema(
            file = os.path.join(root, 'sdr', 'schema', *self.schema_path))

        return self.schema

    def assert_schema(self, options, message):

        if not options.validate:
            return

        try:
            self.get_schema(options).assertValid(message)
        except:
            p = os.path.join(root, 'sdr', 'schema', *self.schema_path)
            print >> sys.stderr, "Schema (%s) not satisfied by: " % p
            print >> sys.stderr, etree.tostring(message, pretty_print = True)
            raise

    def assert_schematron_schema(self, options, message):

        if not options.semantic:
            return

        schematron = self.get_schematron_schema()
        if not schematron:
            return

        try:
            schematron.assertValid(message)
        except:
            p = os.path.join(root, 'sdr', 'schema', *self.schema_path)
            print >> sys.stderr, "Schema (%s) not satisfied by: " % p
            print >> sys.stderr, etree.tostring(message, pretty_print = True)
            raise

        if self.name in schematron_dependencies:
            for child in schematron_dependencies[self.name]:
                transformers[child].assert_schematron_schema(options, message)

    def get_schematron_schema(self):

        if self.schematron:
            return self.schematron

        if self.name not in schematron_dependencies:
            return

        schematron_stylesheet = self.stylesheet.replace('.xsl', '-semantics.xsl')

        from lxml.isoschematron import Schematron
        file = os.path.join(root, 'sdr', 'semantics', schematron_stylesheet)

        try:
            return Schematron(file = file)
        except:
            print >> sys.stderr, 'In: ', file
            raise

    def __call__(self, options, message, params):

        mess = self.get_transform()(message, **params)
        self.assert_schema(options, mess)
        self.assert_schematron_schema(options, mess)
        return mess

class DFTransformer(Transformer):
    """A transformer which validates an embedded document (because no schema for outer one)."""

    def __init__(self, name, stylesheet, schema, xpath):

        Transformer.__init__(self, name, stylesheet, schema)

        xsl = etree.ElementTree(file = os.path.join(root, 'sdr', 'transform', 'df-extract.xsl'))

        self.extract = etree.XSLT(xsl)

    def assert_schema(self, options, message):

        if not options.validate:
            return

        try:
            message = self.extract(message)

            self.get_schema(options).assertValid(message)
        except:
            p = os.path.join(root, 'sdr', 'schema', *self.schema_path)
            print >> sys.stderr, "Schema (%s) not satisfied by: " % p
            print >> sys.stderr, etree.tostring(message, pretty_print = True)
            raise



class LazySchemaTransformer(Transformer):

    def __init__(self, name, stylesheet, schema):

        Transformer.__init__(self, name, stylesheet, schema)

    def get_schema(self, options):

        # lazily choose which schema path we really have
        # a bit confusing ... but saves having to make initialisation of Transformers
        # dependent on knowing the options

        if self.schema:
            return self.schema

        self.schema_path = self.schema_path[options.reportType]

        return Transformer.get_schema(self, options)

confirm = Transformer(
    name = 'confirm',
    stylesheet = 'report_to_confirm.xsl',
    schema = [ '..', '..', 'api', 'files', 'fpml-main-5-2.xsd' ])

transparency = Transformer(
    name = 'transparency',
    stylesheet = 'recordkeeping-to-transparency.xsl',
    schema = [ 'transparency', 'fpml-main-5-5.xsd' ])

# decision as to which schema to use depends on reportType
ird_message = LazySchemaTransformer(
    name = 'ird-message',
    stylesheet = 'df-ird-message.xsl',
    schema = {
        'RT' : [ 'transparency', 'fpml-main-5-5.xsd' ],
        'PET' : [ 'recordkeeping', 'fpml-main-5-5.xsd' ],
        'CONF' : [ 'recordkeeping', 'fpml-main-5-5.xsd' ],
        'STATE' : [ 'recordkeeping', 'fpml-main-5-5.xsd' ]}) # sample messages show that NOT using confirm view

ird_recordkeeping = Transformer(
    name = 'ird-recordkeeping',
    stylesheet = 'df-ird-recordkeeping.xsl',
    schema = [ 'recordkeeping', 'fpml-main-5-5.xsd' ])

ird_inject = DFTransformer(
    name = 'ird-inject',
    stylesheet = 'df-inject-reporting-details.xsl',
    schema = [ '..', '..', 'api', 'files', 'swml-ird-main-4-2.xsd' ],
    xpath = '/DF')

header = Transformer(
    name = 'header',
    stylesheet = 'sdr-header.xsl',
    schema = [ 'reporting', 'SDR_Report_Header_1-0.xsd' ])

body = Transformer(
    name = 'body',
    stylesheet = 'sdr-body.xsl',
    schema = [ 'reporting', 'SDR_Report_Body_1-0.xsd' ])

report = Transformer(
    name = 'report',
    stylesheet = 'fpml-report.xsl',
    schema = [ 'reporting', 'fpml-main-5-2.xsd' ])

trade = Transformer(
    name = 'trade',
    stylesheet = 'fpml-trade.xsl',
    schema = [ 'reporting', 'trade-type-wrapper.xsl' ])

class ReportingTransformer(Transformer):

    def __init__(self):

        Transformer.__init__(self, 'reporting', 'sdr-envelope.xsl', [ 'reporting', 'soap-envelope.xsd' ] )

    def __call__(self, options, message, params):

        mess = Transformer.__call__(self, options, message, params)
        self.assert_confirm_schema(options, mess)
        return mess

    def assert_confirm_schema(self, options, message):

        if options.confirm:
            validate = options.validate
            options.validate = True
            ignored_confirm_message = confirm(options, message, params = {})
            options.validate = validate

    def get_transform(self):

        if self.transform:
            return self.transform

        xsl = etree.ElementTree(file = os.path.join(root, 'sdr', 'transform', self.stylesheet))

        namespaces = {
                'env' : 'http://schemas.xmlsoap.org/soap/envelope/',
                'xsi' : "http://www.w3.org/2001/XMLSchema-instance",
                'xsl' : 'http://www.w3.org/1999/XSL/Transform' }

        envelope = xsl.find('xsl:template/env:Envelope', namespaces = namespaces)
        xsiLocation = '{%s}schemaLocation' % namespaces['xsi']
        crap_locations = envelope.attrib[xsiLocation]
        better_locations = crap_locations.replace('/xmls/SDR', os.path.join(root, 'sdr', 'schema'))
        envelope.attrib[xsiLocation] = better_locations

        self.transform = etree.XSLT(xsl)

        return self.transform

reporting = ReportingTransformer()

transformers = {
    'confirm' : confirm,
    'transparency' : transparency,
    'ird-message' : ird_message,
    'ird-recordkeeping' : ird_recordkeeping,
    'ird-inject' : ird_inject,
    'reporting' : reporting,
    'header' : header,
    'body' : body,
    'report' : report,
    'trade' : trade }

transformer_dependencies = {
    'transparency' : 'ird-recordkeeping',
    'ird-recordkeeping' : 'ird-inject',
    'ird-message' : 'ird-inject',
    'confirm' : 'reporting' }

def get_transformer_chain(source, target):

    chain = [ target ]

    t = target
    while t in transformer_dependencies and (t != source or source is None):
        s = transformer_dependencies[t]
        chain.append(s)
        t = s

    return list(reversed([transformers[name] for name in chain ]))

def create_transform_params(options, message):

    # if it has a wrapper then we only override values which have been explicitly supplied
    # otherwise we supply defaults for workflow, partyA and partyB if none

    def string_params(params):
        return { t : "'%s'" % params[t] for t in params }

    # df params
    if options.target in ('ird-recordkeeping', 'ird-message'):
        return string_params({ 'df.type' : options.reportType })

    transform_params = {}



    # odrf params

    workflow = options.workflow and options.workflow[0].upper() + options.workflow[1:].lower()

    # if you do not supply anything here then the templates will pick the tradeId
    if options.usi:
        transform_params['usi'] = options.usi

    # these next options have defaults which are supplied by the params stylesheet
    # we rarely need to override
    if options.markitSERV:
        transform_params['markitSERV'] = options.markitSERV
    if options.maskedG14:
        transform_params['maskedG14'] = options.maskedG14
    if options.maskedNonG14:
        transform_params['maskedNonG14'] = options.maskedNonG14
    if options.maskedCCP:
        transform_params['maskedCCP'] = options.maskedCCP

    # the remaining values would usually be set
    # but for generating test messages we do not really care what goes in them (except maybe timestamp to make diffing easier)
    # if /SDR then we override if nec. If no /SDR wrapper then we supply defaults in this script
    if message.xpath('/SDR'):
        if options.workflow is not None:
            transform_params['workflow'] = workflow
        if options.messageId is not None:
            transform_params['messageId'] = options.messageId
        if options.partyA is not None:
            transform_params['dtccFromParty'] = options.partyA
        if options.partyB is not None:
            transform_params['dtccToParty'] = options.partyB
        if options.tradeIdA is not None:
                transform_params['tradeIdA'] = options.tradeIdA
        if options.tradeIdB is not None:
            transform_params['tradeIdB'] = options.tradeIdB
        if options.timestamp is not None:
            transform_params['creationTimeStamp'] = options.timestamp

    else:
        transform_params['workflow'] = workflow or 'Snapshot'
        transform_params['messageId'] = options.messageId is not None and options.messageId or 'M12345-UNIQUE-MESSAGE'
        transform_params['partyA'] = options.partyA is not None and options.partyA or 'DTCC-ID-PARTYA'
        transform_params['partyB'] = options.partyB is not None and options.partyB or 'DTCC-ID-PARTYB'
        transform_params['tradeIdA'] = options.tradeIdA is not None and options.tradeIdA or 'A-TRADE-ID'
        transform_params['tradeIdB'] = options.tradeIdB is not None and options.tradeIdB or 'B-TRADE-ID'
        transform_params['creationTimeStamp'] = options.timestamp or now()

    return string_params(transform_params)

def process_files(parser, options, args):

    if not args:
        parser.error('You must supply some input swml filenames')

    source, target = options.source, options.target

    if source and source not in transformers:
        parser.error('not a recognised source transform')
    if target not in transformers:
        parser.error('not a recognised target transform')

    transformer_chain = get_transformer_chain(source, target)

    for file in args:
        message = etree.ElementTree(file = file)
        params = create_transform_params(options, message)

        try:
            for transformer in transformer_chain:
                message = transformer(options, message, params)
        except:
            print >> sys.stderr, 'In file: %s' % file
            print >> sys.stderr
            print >> sys.stderr
            raise

        xml = etree.tostring(message, pretty_print = options.pretty)

        output_filename = file + '.mess'

        if options.update:
            with open(output_filename, 'w') as f:
                f.write(xml)

        elif options.check:
            diff_lines = xmlFileDiff(xml, output_filename)
            if diff_lines:
                print >> sys.stderr, 'error: diffs encountered processing "%s"' % output_filename
                print >> sys.stderr, '\n'.join(diff_lines)
                exit(-1)

        elif options.display:
            print xml

if __name__ == '__main__':

    from optparse import OptionParser

    parser = OptionParser(description=__doc__, usage = "Usage: %prog [options] <swml1 ... swmln>")

    workflows = [ 'snapshot', 'exit', 'termination' ]

    report_types = [ 'RT', 'PET', 'CONF', 'STATE' ]

    transform_args = '|'.join(sorted(transformers))

    parser.add_option('-e', '--equities', dest = 'equities', action = 'store_true', default = False,
                      help = 'input file is an equity trade')

    parser.add_option('-s', '--source', default = None,
                      help = 'name the first transform: <%s>' % transform_args +  '(default is calculated from the target)')

    parser.add_option('-t', '--target', default = 'reporting',
                      help = 'name the last transform: <%s>' % transform_args + '(default %default)')

    parser.add_option('-v', '--validate', action = 'store_true', default = False,
                      help = 'validate the generated trade against the relevant schema (default %default)')

    parser.add_option('-V', '--validate-confirm', dest = 'confirm', action = 'store_true', default = False,
                      help = 'transform the generated message into a confirm dataDocument and validate')

    parser.add_option('-S', '--semantic', action = 'store_true', default = False,
                      help = 'validate the generated trade using schematron semantic constraints')

    parser.add_option('-n', '--no-out', dest = 'display', action = 'store_false', default = True,
                      help = 'do not spit out the messages')

    parser.add_option('-p', '--pretty', action = 'store_true', default = False,
                      help = 'pretty print the output xml')

    parser.add_option('-c', '--check', action = 'store_true', default = False,
                      help = 'check the result of transforming input file f against f.mess')

    parser.add_option('-u', '--update', action = 'store_true', default = False,
                      help = 'store the result of transforming input file f as f.mess')

    parser.add_option('-w', '--workflow',
                      help = ('one of %s' %  '|'.join(workflows)) + '. Defaults to /SDR/workflow or else Snapshot')

    parser.add_option('--usi',
                      help = 'The trade USI, which is placed in the partyTradeIdentifier/partyReference for markitSERV. Defaults to /SDR/usi or else the tradeId')

    parser.add_option('--markitSERV',
                      help = 'override the default markitSERV identifier')

    parser.add_option('--maskedG14',
                      help = 'override the default DTCC Id for a masked G14 counterparty')

    parser.add_option('--maskedNonG14',
                      help = 'override the default DTCC Id for a masked non-G14 counterparty')

    parser.add_option('--maskedCCP',
                      help = 'override the default DTCC Id for a masked clearing house (aka clearing counterparty or CCP)')

    parser.add_option('-m', '--messageId',
                      help = 'the eventActivityReport unique messageId connecting fpml messages to responses or errors')

    parser.add_option('-A', '--partyA',
                      help = 'DTCC Id for partyA. Defaults to /SDR/partyA or else DTCC-ID-PARTYA')

    parser.add_option('-B', '--partyB',
                      help = 'DTCC Id for partyB. Defaults to /SDR/partyB or else DTCC-ID-PARTYB')

    parser.add_option('', '--tradeIdA',
                      help = 'Private trade Id for party A. Defaults to /SDR/tradeIdA or else A-TRADE-ID')

    parser.add_option('', '--tradeIdB',
                      help = 'Private trade Id for party B. Defaults to /SDR/tradeIdB or else B-TRADE-ID')

    parser.add_option('', '--timestamp',
                      help = 'Current timestamp in yyyy-mm-ddThh:mm:ssZ format. Defaults to /SDR/creationTimeStamp or else time now')

    parser.add_option('', '--reportType', default='PET',
                      help = 'DF argument. One of %s' % '|'.join(report_types) + ' (default %default)')

    (options, args) = parser.parse_args()

    if options.reportType not in report_types:
        parser.error('%s not a valid reportType' % options.reportType)

    process_files(parser, options, args)

