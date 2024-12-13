import datetime
import itertools
import time
import sys
import os.path
import fnmatch
import argparse
import re

from lxml import etree
from lxml import objectify

import logging
logger = logging.getLogger('hktr.envelope')

lastFileTime = None

def add_envelope(rp, reports, fileReference = None):
    logger.info('Generating envelope for {} containing {} reports'.format(rp, len(reports)))

    # Generate a unique filename and file reference for each file
    date = datetime.datetime.today().strftime('%Y%m%d')
    if fileReference is None:
        fileTime = int(time.time() * 100000 - 138300000000000)
        global lastFileTime
        if lastFileTime is not None and fileTime <= lastFileTime:
            fileTime = lastFileTime + 1
        lastFileTime = fileTime
        fileReference = 'm_%s' % lastFileTime
    filename = 'treq-MARKITSE162T-%s-%s.xml' % (date, fileReference)

    header = """\
<?xml version="1.0" encoding="utf-8"?>
<trdoc:tradeEventRequestDocument xmlns:trdoc="http://www.hkicl.com.hk/tr-doc" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
    xsi:schemaLocation="http://www.hkicl.com.hk/tr-doc ../extended/hkicl-tr-trade-event-doc.xsd">
    <trdoc:requestDocumentHeader>
        <trdoc:version>5.2</trdoc:version>
        <trdoc:fileReference>{}</trdoc:fileReference>
        <trdoc:submittingParty partyIdScheme="http://www.hkicl.com.hk/scheme/hktr/tr-entity-id">MARKITSE162T</trdoc:submittingParty>
        <trdoc:reportingParty partyIdScheme="{}">{}</trdoc:reportingParty>
        <trdoc:numItems>{}</trdoc:numItems>
        <trdoc:purpose>Reporting</trdoc:purpose>
    </trdoc:requestDocumentHeader>
    <trdoc:requestDocumentDetails>

""".format(fileReference, rp.schema, rp.value, len(reports))

    footer = """\
</trdoc:requestDocumentDetails>
</trdoc:tradeEventRequestDocument>"""

    body = '\n'.join([etree.tostring(report) for report in reports])
    return filename, ''.join([header, body, footer])

def write_envelope(rp, reports, output_dir, embed_dir):
    filename, contents = add_envelope(rp, reports)
    directory = output_dir
    if embed_dir:
        directory = os.path.join(directory, re.sub(r'[^A-Za-z0-9_]', r'_', str(rp.value)), 'Rates')
        if not os.path.exists(directory):
            os.makedirs(directory)
    filename = os.path.join(directory, filename)
    logger.info('Writing {}'.format(filename))
    with open(filename, "w") as f:
        f.write(contents)

nsmap = {'fpml': 'http://www.fpml.org/FpML-5/reporting'}

class PartyId(object):

    def __init__(self, schema, value):
        self.schema = schema
        self.value = value

    def __cmp__(self, other):
        return cmp(self.schema + self.value, other.schema + other.value)

    def __str__(self):
        return '<%s schema="%s" value="%s">' % (self.__class__.__name__,
                                                self.schema, self.value)

def get_reporting_party(report):
    """Return reporting party"""
    obo = report.xpath("fpml:onBehalfOf/fpml:partyReference/@href", namespaces=nsmap)[0]
    schema = report.xpath("fpml:party[@id = '{}']/fpml:partyId/@partyIdScheme".format(obo), namespaces=nsmap)[0]
    value = report.xpath("fpml:party[@id = '{}']/fpml:partyId/text()".format(obo), namespaces=nsmap)[0]
    return PartyId(schema, value)

def chunks(iterable, size):
    """Yield successive n-sized chunks from l"""
    it = iter(iterable)
    item = list(itertools.islice(it, size))
    while item:
        yield item
        item = list(itertools.islice(it, size))

def process_reports(reports, output_dir, embed_dir):
    logger.info('Processing {} reports'.format(len(reports)))
    reports.sort(key=get_reporting_party)
    for rp, reports in itertools.groupby(reports, get_reporting_party):
        for chunk in chunks(reports, 50):
            write_envelope(rp, list(chunk), output_dir, embed_dir)

def glob_requests(paths):
    for path in paths:
        if os.path.isdir(path):
            for root, dirnames, filenames in os.walk(path):
                for filename in fnmatch.filter(filenames, 'fpml-*.xml'):
                    yield os.path.join(root, filename)
        else:
            assert os.path.isfile(path) and os.path.exists(path)
            yield path

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument('src', nargs='+',
                        help='File or directory in which to look for requests (default: current dir)')
    parser.add_argument('-o', '--output-dir', action='store', metavar='DIRECTORY', default='.',
                        help='Directory in which to store the results (default: current dir)')
    parser.add_argument('-e', '--embed-dir', action='store_true',
                        help='Embed the LE "Rates" in the directory for output (default: vanilla path)')
    args = parser.parse_args()
    reports = [objectify.fromstring(open(filename).read()) for filename in sorted(glob_requests(args.src))]
    process_reports(reports, args.output_dir, args.embed_dir)
