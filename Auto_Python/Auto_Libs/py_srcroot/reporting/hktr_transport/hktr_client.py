from __future__ import print_function

from httplib import HTTPSConnection, CannotSendRequest, BadStatusLine
import requests
from urllib import urlencode
from lxml import etree
from cStringIO import StringIO
import hashlib
import sys
import random
import mimetypes
import string
import re
import socket
import time
import os
import logging
import urlparse

logger = logging.getLogger('hktr.client')
logger.setLevel(logging.INFO)

class HKTRError(Exception):
    pass

class HKTRAlreadyLoggedIn(HKTRError):
    pass

class HKTRSystemInactive(HKTRError):
    pass

class HKTRSystemDisabled(HKTRError):
    pass

class HKTRDuplicateFilename(HKTRError):
    pass

class HKTRSessionExpired(HKTRError):
    pass

class HKTRInternalError(HKTRError):
    pass

class HKTRAccountDisabledError(HKTRError):
    pass

class HKTRRecordNotYetInSystem(HKTRError):
    pass

class HKTRClient(object):

    def __init__(self, base_url, participant, key_file, cert_file, username, password, verbose=False):
        self.base_url = base_url
        self.participant = participant
        self.key_file = key_file
        self.cert_file = cert_file
        self.username = username
        self.password = password
        self._verbose = verbose
        self._num_responses = 0
        self._session = None
        self._flowExecKey = None


    @property
    def session(self):
        if not self._session:
            logger.info('Connecting to %s using %s and %s', self.base_url,
                    self.key_file, self.cert_file)
            self._session = requests.Session()
            self._session.verify = 'server.pem'
            self._session.cert = (self.cert_file, self.key_file)
        return self._session


    def log(self, response, method, url, action, headers, data=None):
        if not self._verbose:
            return

        filename = 'logs/%02d_%s_%s_%s_%s.html' % (self._num_responses, method,
                response.status_code if response else '000',
                re.sub(r'.*sim/([^?]*).*', r'\1', url), action)

        self._num_responses += 1

        logger.info('Logging request to %s ...', filename)

        with open(filename, 'w') as out:
            def section(text):
                print(file=out)
                print('-' * 20, text, '-' * (40-len(text)), file=out)
                print(file=out)
            def body(*args, **kwargs):
                print(file=out, *args, **kwargs)

            section('Request')
            body('%s %s' % (method, url))
            if data:
                section('Request POST data')
                if isinstance(data, dict):
                    for k, v in data.items():
                        body('%20s: %s' % (k, v))
                else:
                    body(data.replace('\r\n', '\n'))
            section('Request headers')
            for k, v in headers.items():
                body('%20s: %s' % (k, v))
            if response is not None:
                section('Response')
                body('%s %s' % (response.status_code, response.reason))
                section('Response headers')
                for k, v in response.headers.items():
                    body('%20s: %s' % (k, v))
                section('Response body')
                for line in response.text.replace('\r\n', '\n').splitlines():
                    if line.strip():
                        body(line.encode('utf8'))


    def raise_on_error(self, body):
        error_code = re.compile(r'trAddShowError *\( *\[ *\[ *null, *"(.*)"')
        match = error_code.search(body)
        if match:
            error = match.group(1)
            if error.startswith('SE0007: User already login'):
                raise HKTRAlreadyLoggedIn(error)
            if error.startswith('SY0071: System is inactive'):
                raise HKTRSystemInactive(error)
            if error.startswith('SE0226: System is in disabled operating mode'):
                raise HKTRSystemDisabled(error)
            if error.startswith('SY0061: Duplicated file name'):
                raise HKTRDuplicateFilename(error)
            if error.startswith('SE0204: Browser session expired, please logon again') or error.startswith('SE0215: Forced logout or logon session expired, you may try to login again'):
                raise HKTRSessionExpired(error)
            if error.startswith('IN0014: Please retry the operation. If the problem persists, please logout and login again'):
                raise HKTRInternalError(error)
            if error.startswith('SE0004: User account already disabled.'):
                raise HKTRAccountDisabledError(error)
            raise HKTRError(error)


    def _get_url(self, path):
        if not path.startswith('https://truat.cmu.org.hk'):
            return 'https://truat.cmu.org.hk' + path
        else:
            return path

    def POST(self, path='/tr/sim/webflow', data={}, files={}, action='', headers={}):
        url = urlparse.urljoin(self.base_url, path)
        if self._flowExecKey:
            data['_flowExecutionKey'] = self._flowExecKey
        try:
            response = self.session.post(url, data=data, files=files, headers=headers, allow_redirects=False)
            self.log(response, 'POST', url, action, headers, data)
            self.raise_on_error(response.text)
            return response
        except Exception:
            self.log(None, 'POST', url, action, headers, data)
            raise


    def POST_with_302(self, path='/tr/sim/webflow', data={}, files={}, action='', headers={}, redirect=True, headers_200=None):
        response = self.POST(path, data, files, action, headers)
        if response.status_code == 200:
            assert 'System is under maintenance now' in response.text
            raise HKTRSystemDisabled('System is under maintenance now')
        assert response.status_code == 302
        location = response.headers['location']
        flowExecKey = location.split('=')[1]
        if redirect:
            # Browser automatically POSTs a redirect because of 302 Found.
            response = self.POST(location, {}, {}, action, headers_200 if headers_200 is not None else headers)
        self._location = location
        self._flowExecKey = flowExecKey
        return response


    def GET(self, path, action='', headers={}):
        url = urlparse.urljoin(self.base_url, path)
        response = self.session.get(url, headers=headers)
        self.log(response, 'GET', url, action, headers)
        self.raise_on_error(response.text)
        return response


    def _parse_session_id(self, response):
        # Parse another session id
        in_sessionId = False
        for line in response.text.splitlines():
            if line.strip() == 'getSessionId()':
                in_sessionId = True
            if line.strip().startswith('return') and in_sessionId:
                return line.split("'")[1];
        raise HKTRError('Could not find session id')


    def login(self):
        logger.info('Logging in as %s', self.username)
        self._flowExecKey = None

        sha256 = hashlib.new('sha256')
        sha256.update(self.password)
        data = {
            'prticipnt': 'MARKITSE162T',
            'userId': self.username,
            'password': sha256.hexdigest(),
            'passwordDis': '',
            'createNewSessKey': 'Y'
        }

        logger.info('Getting the session id...')
        # First login often complains of 'SE0007: User already login.'
        try:
            response = self.POST('/tr/sim/login', data)
        except HKTRAlreadyLoggedIn:
            # Second login should succeed.
            response = self.POST('/tr/sim/login', data)
        logger.info('Finished getting the session id.')

        if 'System is under maintenance now' in response.text:
            raise HKTRSystemDisabled('System is under maintenance now')

        sessionId = self._parse_session_id(response)

        logger.info('Getting root page...') # which is a frameset - required for further requests to work
        response = self.POST('/tr/sim/root', {'sessionId': sessionId})
        logger.info('Finished getting the root page.')

        self.POST('/tr/sim/top', {'windowType': 'windowTypMain'})
        self.GET('/tr/sim/nav')

        logger.info('Extra POST to get flowExecutionKey...')
        response = self.POST_with_302(
                data={'sessionId': sessionId, '_flowId': 'web-flow'},
                redirect=False)
        logger.info('Finished extra POST.')
        logger.info('Finished logging in.')


    def wait_for_hktr_available(self):
        while True:
            try:
                self.login()
                return
            except HKTRSystemDisabled:
                logger.info('HKTR System Disabled - sleeping for 60 seconds.')
                time.sleep(60)
            except BadStatusLine:
                # FIXME find out why we trigger these when the system is down
                pass

    def run_upload(self, filename, filecontents):
        # Click on "Upload Trade Event Request" in /tr/sim/nav to get the
        # file upload form.
        logger.info('Getting the file upload form...')
        response = self.POST_with_302(data={'_eventId': 'fnR001_sp001_launch'},
                                      action='fnR001_sp001_launch')
        logger.info('Finished getting the file upload form.')

        data = {'_flowExecutionKey': self._flowExecKey,
                '_eventId': 'fnR001_sp001_upldfile'}
        files = {'filePath': (filename, filecontents)}

        logger.info('Submitting the file upload form filename=%s...', filename)
        response = self.POST_with_302(data=data, files=files, action='fnR001_sp001_upldfile', headers_200={})
        logger.info('Finished submitting the file upload form.')
        return


    def run_enquiry(self, fileRef):

        # Click on "Trade Event Request Enquiry" in /tr/sim/nav to get the
        # enquiry form.
        logger.info('Getting the enquiry form...')
        response = self.POST_with_302(
                data={'_eventId': 'fnR002_sp001_launch'},
                action='fnR002_sp001_launch')
        logger.info('Finished getting the enquiry form.')

        logger.info('Submitting the enquiry form fileref=%s...', fileRef)
        response = self.POST_with_302(
                data={'_eventId': 'fnR002_sp001_search',
                      'rptPtyList': '',
                      '_rptPtyList': '1',
                      'rptTimeDateFrom': '2000-01-01',
                      'rptTimeFrom': '00:00:00',
                      'rptTimeDateTo': '2199-12-31',
                      'rptTimeTo': '23:59:59',
                      'fileName': '',
                      'fileRef': fileRef,
                      'procStus': '',
                      'fileFormatList': ',C,X',
                      '_fileFormatList': '1',
                      'submissionChannel': '',},
                action='fnR002_sp001_search')
        logger.info('Finished submitting the enquiry form.')
        rows = self.parse_enquiry_response(response)
        if fileRef not in rows and 'RECORD_NOT_FOUND = true' in response.text:
            raise HKTRRecordNotYetInSystem()
        for row in rows.values():
            if row['Processing Status'] != 'In Progress' and row['Response File'] != '-':
                response = self.POST_with_302(
                        data={'_eventId': 'fnR003_sp001_viewRespFile',
                              'genRptRsltOID': row['Response File']},
                        action='fnR003_sp001_viewRespFile')
                row['Response File Filename'] = response.headers['content-disposition'].split('filename=')[1]
                row['Response File Contents'] = response.text
        return rows


    def parse_enquiry_response(self, response):
        def GetValue(html, xpath, default=''):
            try:
                return td.xpath(xpath)[0].text.strip()
            except AttributeError:
                return td.xpath(xpath)[0].strip()
            except IndexError:
                return default

        htmlparser = etree.HTMLParser()
        tree = etree.parse(StringIO(response.text.encode('utf8')), htmlparser)
        headers = [node.text.strip() for node in tree.xpath(
                '//table[@id="tableRecList"]/thead/tr/th/label')]
        rows = {}
        info_code = "trMessage.info(MSG_INFORMATION,'"
        for tr in tree.xpath('//table[@id="tableRecList"]/tr'):
            tds = tr.xpath('td')
            assert len(tds) == len(headers)
            row = {}
            for header, td in zip(headers, tds):
                text = GetValue(td, '.')
                if td.xpath('a'):
                    text = GetValue(td, 'a')
                    onClick = GetValue(td, 'a/@onclick')
                    if info_code in onClick:
                        text = text + ': ' + onClick.split(info_code)[1].split("'")[0]
                    elif 'actionClicked' in onClick:
                        onClick = [w for w in re.split("[',;() ]", onClick) if w]
                        # File id
                        text = onClick[onClick.index('genRptRsltOID') + 1]
                row[header] = text
            rows[row['File Reference']] = row
        return rows
