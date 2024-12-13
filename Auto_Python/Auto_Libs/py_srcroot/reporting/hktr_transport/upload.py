import os
import sys
import shutil
import argparse
import getpass
import logging
import traceback
import csv
import subprocess
import smtplib
import ConfigParser
import time
import shutil
import cx_Oracle
import envelope
import base64
import fnmatch

from lxml.etree import XPathEvalError, XMLSyntaxError
from xml.sax.saxutils import escape
from tempfile import mkdtemp
from datetime import datetime
from StringIO import StringIO
from email import encoders
from email.message import Message
from email.mime.base import MIMEBase
from email.mime.application import MIMEApplication
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

import hktr_client
from util import Parse, GetValue, GetNode, HasNode, AsString, NodeDoesNotExist

logging.basicConfig(format='%(asctime)s - %(levelname)08s: %(message)s', level=logging.WARNING)
logger = logging.getLogger('hktr')
logger.setLevel(logging.INFO)


class FileNotAvailable(Exception):

    def __init__(self, report):
        self.report = report

    def __str__(self):
        return '%s: %s' % (self.__class__.__name__, self.report)

lastFileTime = None

class Report(object):

    def __init__(self, payload):
        self.payload = payload
        tree = Parse(payload)
        self.id = '%x' % int(GetValue(tree, '//reporting:header/reporting:messageId'), 16)
        self.reportingParty = envelope.get_reporting_party(tree)
        fileTime = int(time.time() * 100000 - 138300000000000)
        global lastFileTime
        if lastFileTime is not None and fileTime <= lastFileTime:
            fileTime = lastFileTime + 1
        lastFileTime = fileTime
        reference = 'm_%s' % fileTime
        # YYYY-MM-DD -> YYYYMMDD
        date = GetValue(tree, '//reporting:header/reporting:creationTimestamp')[:10].replace('-', '')
        self.filename = 'fpml-%s-%s-%s.xml' % (self.reportingParty.value, date, reference)

    def __str__(self):
        return '<%s reportid=%s>' % (self.__class__.__name__, self.id)


class ReportDispatcher(object):

    def __init__(self, proc_id, hktr_users_skip_first, settings_path, manual, directory, exclude):
        self.manual = manual
        self.exclude = exclude
        self.directory = directory

        settings = ConfigParser.SafeConfigParser()
        settings.read(settings_path)

        if settings.getboolean('Hktr', 'Verbose'):
            logger.setLevel(logging.DEBUG)

        with open('hktr_users.csv') as users_file:
            users = list(csv.DictReader(users_file, ['username', 'password']))
            try:
                # + 1 to skip header too
                row = users[hktr_users_skip_first + proc_id + 1]
            except IndexError:
                logger.error('Not enough rows in hktr_users.csv for %s proc #%s',
                             os.path.basename(__file__), proc_id)
                raise

        self.client = hktr_client.HKTRClient(
                settings.get('Hktr', 'BaseUrl'),
                settings.get('Hktr', 'Participant'),
                settings.get('Hktr', 'KeyFile'),
                settings.get('Hktr', 'CertFile'),
                row['username'], row['password'],
                verbose = settings.getboolean('Hktr', 'Verbose'))

        self.database = settings.get('Database', 'Database')
        self._conn = None

        self.next_file_proc_name = settings.get('Database', 'NextFileProcedure')
        self.outstanding_reports_proc_name = settings.get('Database', 'OutstandingReportsProcedure')
        self.file_sent_proc_name = settings.get('Database', 'FileSentProcedure')
        self.file_manual_proc_name = settings.get('Database', 'FileManualProcedure')
        self.file_failure_proc_name = settings.get('Database', 'FileFailureProcedure')
        self.file_complete_proc_name = settings.get('Database', 'FileCompleteProcedure')

        self._reset_stats()

    def _reset_stats(self):
        self._stats = {'Completed': 0,
                       'Failed': 0,
                       'Waiting': 0}

    @property
    def conn(self):
        if not self._conn:
            logger.info('Connect to database %s', self.database.split('@')[-1])
            self._conn = cx_Oracle.connect(self.database)
        return self._conn

    def callfunc(self, name, returnType, params=[]):
        logger.debug('Calling function %s(%s)', name, ', '.join(str(param) for param in params))
        cursor = self.conn.cursor()
        cursor = cursor.callfunc(name, returnType, params)
        if returnType == cx_Oracle.CURSOR:
            rows = cursor.fetchall()
            logger.debug('Function %s returned %s rows', name, len(rows))
            return rows
        else:
            retval = cursor
            logger.debug('Function %s returned %s', name, retval)
            return retval

    def callproc(self, name, params=[], cursor=None):
        logger.debug('Calling procedure %s(%s)', name, ', '.join(str(param) for param in params))
        if not cursor:
            cursor = self.conn.cursor()
        ret = cursor.callproc(name, params)
        return ret

    def call_next_file_procedure(self):
        logger.info('Querying reports')
        cursor = self.conn.cursor()
        payload = cursor.var(cx_Oracle.CLOB)
        _, payload, no_messages = self.callproc(self.next_file_proc_name, [None, payload, '   '],
                                                cursor=cursor)
        logger.info('Finished querying reports')
        if no_messages.strip() == 'T':
            logger.info('No reports found.')
        else:
            logger.debug('Report: %s', payload)
            report = Report(payload.read())
            logger.info('Found report: %s', report)
            return report

    def call_outstanding_reports_procedure(self):
        logger.debug('Querying outstanding reports')
        cursor = self.conn.cursor()
        message_ids = cursor.var(cx_Oracle.CURSOR)
        _, message_ids = self.callproc(self.outstanding_reports_proc_name, [None, message_ids],
                                                cursor=cursor)
        logger.debug('Finished querying outstanding reports')
        return [message_id[0].encode("hex") for message_id in message_ids]

    def mark_file_sent(self, report_id):
        self.callproc(self.file_sent_proc_name, [report_id])

    def mark_file_manual(self, report_id):
        self.callproc(self.file_manual_proc_name, [report_id])

    def mark_file_failure(self, report_id, message):
        self._stats['Failed'] += 1
        logger.info('Report %s failed: %s', report_id, message)
        self.callproc(self.file_failure_proc_name, [report_id, message])

    def mark_file_complete(self, report_id):
        self._stats['Completed'] += 1
        logger.info('Report %s completed', report_id)
        self.callproc(self.file_complete_proc_name, [report_id])

    def fileRef(self, message_id):
        return base64.b32encode(message_id.decode('hex')).replace('=', '')

    def handle_hktr_connection(func):
        def inner(self, *args, **kwargs):
            while True:
                try:
                    try:
                        return func(self, *args, **kwargs)
                    except hktr_client.HKTRSessionExpired:
                        logger.info('Session expired, relogging in')
                        self.client.login()
                    except hktr_client.HKTRInternalError:
                        logger.info('Internal error, relogging in')
                        self.client.login()
                except hktr_client.HKTRSystemDisabled:
                    logger.info('HKTR System Disabled - waiting for service to be restored')
                    self.client.wait_for_hktr_available()
                    logger.info('HKTR System Restored - retrying')
        return inner

    @handle_hktr_connection
    def send(self, report):
        logger.info('Delivering %s', report)

        if self.directory:
            with open(os.path.join(self.directory, report.filename), 'w') as f:
                f.write(report.payload)
        if self.manual:
            self.mark_file_manual(report.id)
        else:
            filename, contents = envelope.add_envelope(report.reportingParty, [Parse(report.payload)], self.fileRef(report.id))
            self.client.run_upload(filename, contents)
            self.mark_file_sent(report.id)

        logger.info('Finished delivering %s', report)

    @handle_hktr_connection
    def fetch(self, message_id, local_reports):
        logger.debug('Requesting %s', message_id)
        responseDetails = None
        for local_report in local_reports:
            try:
                # Potentially multiple responses per file - must check inReplyTo
                responseDetails = AsString(GetNode(local_report, "//trdoc:responseDocumentDetails/node()[(local-name() = 'eventActivityReportStatus' or local-name() = 'eventActivityReportException') and descendant::reporting:inReplyTo='%s']" % message_id.upper()))
            except NodeDoesNotExist:
                pass
            except XPathEvalError:
                logger.error('Error parsing report %s' % AsString(local_report))
                pass

        if responseDetails is None:
            if self.manual:
                logger.debug('%s not yet manually downloaded' % message_id)
                self._stats['Waiting'] += 1
                return
            fileRef = self.fileRef(message_id)
            try:
                rows = self.client.run_enquiry(fileRef)
            except hktr_client.HKTRRecordNotYetInSystem:
                logger.info('%s not yet in HKTR system' % message_id)
                self._stats['Waiting'] += 1
                return
            status = rows[fileRef]['Processing Status']
            if status == 'In Progress':
                logger.debug('%s still in progress' % message_id)
                self._stats['Waiting'] += 1
                return
            elif status == 'Rejected':
                self.mark_file_failure(message_id, '<rejection><description>%s</description></rejection>' % escape(rows[fileRef]['Error']))
                return
            elif status == 'Finished':
                if self.directory:
                    with open(os.path.join(self.directory, rows[fileRef]['Response File Filename']), 'w') as f:
                        f.write(rows[fileRef]['Response File Contents'])
                rejected_count = rows[fileRef]['No. of Request Rejected']
                if rejected_count == '0':
                    logger.info('%s accepted with no reports rejected' % message_id)
                else:
                    logger.error('%s accepted but %s reports rejected' % (message_id, rejected_count))
                # One response per request - no ambiguity
                tree = Parse(rows[fileRef]['Response File Contents'])
                responseDetails = AsString(GetNode(tree, "//trdoc:responseDocumentDetails/node()[local-name() = 'eventActivityReportStatus' or local-name() = 'eventActivityReportException']"))
            else:
                self._stats['Failed'] += 1
                logger.error('%s Unknown status: %s' % (message_id, status))
                return
        if not self.exclude:
            tree = Parse(responseDetails)
            if HasNode(tree, "//tr:eventActivityReportStatus[tr:status='Completed']"):
                self.mark_file_complete(message_id)
            else:
                self.mark_file_failure(message_id, responseDetails)

    def run_uploader(self):
        while True:
            self._reset_stats()
            try:
                report = self.call_next_file_procedure()
            except Exception as ex:
                logger.error(traceback.format_exc())
                logger.error('Error fetching report.')
                self.conn.rollback()
                continue

            try:
                logger.info('Processing report: %s', report)
                self.send(report)
                logger.info('Finished processing report: %s', report)
            except hktr_client.HKTRAccountDisabledError:
                logger.error('Account disabled: %s', self.client.username)
                self.conn.rollback()
                raise # unrecoverable
            except hktr_client.HKTRDuplicateFilename:
                logger.info('Duplicate filename detected - assuming already sent')
                self.mark_file_sent(report.id)
            except Exception as ex:
                logger.error(traceback.format_exc())
                logger.error('Error processing report %s %s: %s' % (report, ex.__class__.__name__, ex.message or str(ex)))
                self.conn.rollback()
                continue

            self.conn.commit()

    def _get_local_reports(self):
        if not self.directory:
            return

        parsed = []
        bad_files = []
        for root, dirnames, filenames in os.walk(self.directory):
            for filename in fnmatch.filter(filenames, 'trsp-*.xml'):
                path = os.path.join(root, filename)
                with open(path) as response_xml:
                    logger.debug('Parsing file: %s', path)
                    try:
                        parsed.append(Parse(response_xml.read()))
                    except XMLSyntaxError:
                        bad_files.append(path)
        if bad_files:
            logger.info('Some files could not be parsed. Sleeping for 30 seconds before retrying')
            time.sleep(30)
            for path in bad_files:
                with open(path) as response_xml:
                    try:
                        parsed.append(Parse(response_xml.read()))
                    except XMLSyntaxError as ex:
                        logger.error('Could not parse file: %s , %s', path, ex)
                        continue
        logger.info('%s local response files parsed', len(parsed))
        return parsed

    def run_downloader(self):
        while True:
            self._reset_stats()
            try:
                message_ids = self.call_outstanding_reports_procedure()
            except Exception as ex:
                logger.error(traceback.format_exc())
                logger.error('Error fetching outstanding reports.')
                self.conn.rollback()
                continue

            if not message_ids:
                time.sleep(2)
                continue

            logger.info('Start processing %s outstanding reports', len(message_ids))

            local_reports = self._get_local_reports()

            for message_id in message_ids:
                try:
                    logger.debug('Start processing outstanding report: %s', message_id)
                    self.fetch(message_id, local_reports)
                    logger.debug('Finished processing outstanding report: %s', message_id)
                except hktr_client.HKTRAccountDisabledError:
                    logger.error('Account disabled: %s', self.client.username)
                    self.conn.rollback()
                    raise # unrecoverable
                except Exception as ex:
                    logger.error(traceback.format_exc())
                    logger.error('Error processing report %s %s: %s' % (message_id, ex.__class__.__name__, ex.message or str(ex)))
                    self.conn.rollback()
                    continue

                self.conn.commit()
            stats = ', '.join(['%s: %s' % (key, num) for (key, num) in self._stats.items()])
            logger.info('Finished processing %s outstanding reports: %s', len(message_ids), stats)
            if self.manual:
                logger.info('Manual mode - sleeping for 30 seconds')
                time.sleep(30)

    def run(self, fetcher):
        logger.info('Starting server')
        try:
            if fetcher:
                self.run_downloader()
            else:
                self.run_uploader()
        except KeyboardInterrupt as ex:
            logger.info('Stopping server on %s', repr(ex))

        except Exception as ex:
            logger.error(traceback.format_exc())
            logger.error('Stopping server on uncaught exception %s', repr(ex))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--proc-id', action='store', type=int, help='Id of this process')
    parser.add_argument('-s', '--settings', action='store', default='upload.ini',
                        help='Path to settings .ini file (default: "upload.ini")')
    parser.add_argument('-d', '--directory', action='store', metavar='DIRECTORY',
                        help='Directory in which to place copies of the reports (default:'
                             'do not save copies)')
    parser.add_argument('-m', '--manual', action='store_const', default=False, const=True,
                        help='Do not auto upload files (default: auto-upload files)')
    parser.add_argument('--hktr-users-skip-first', action='store', default=0, type=int)
    args = parser.parse_args()
    if args.directory and not os.path.isdir(args.directory):
        print 'Directory "%s" does not exist. Terminating.' % args.directory
        sys.exit(1)
    if args.manual and not args.directory:
        print 'A directory must be specified when running in manual mode.'
        sys.exit(1)

    dispatcher = ReportDispatcher(args.proc_id, args.hktr_users_skip_first,
            args.settings, args.manual, args.directory, False)
    dispatcher.run(fetcher=False)
