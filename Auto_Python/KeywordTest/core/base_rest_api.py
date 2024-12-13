import requests
import json
from logs import Logger, logged
from core import utils
from urllib import urlencode
import urlparse


def log_request():
    """ A decorator to output argument details to debug log as well as return value. """

    log = Logger().get_logger()

    def decorator(fn):
        """ A decorator generator function. """
        def pretty_response(data):
            try:
                return json.dumps(data.json(), ensure_ascii=True, sort_keys=True, indent=4, separators=(',', ': '))
            except ValueError as e:
                if 'Extra data' or 'No JSON object could be decoded' in e.message:
                    return data.content if len(data.content) < 9000 else '[TRUNCATED]{}...'.format(data.content[:9000])
                raise

        def run(*args, **kwargs):
            """ Function to run the passed in function fn, logging the inputs and outputs to the log. """

            log.debug("begin: {func}({args},{kwargs})".format(func=fn.__name__, args=args, kwargs=kwargs))

            ret = fn(*args, **kwargs)

            log.debug("end: {func} with {ret}".format(func=fn.__name__, ret=pretty_response(ret)))

            return ret
        return run
    return decorator


class BaseRestAPI(object):
    """ Base class for making Rest api calls through requests. """

    def __init__(self, host, encoding='utf-8'):
        self.host = host
        self.cookies = None
        self.content_type_headers = {'Content-Type': 'application/json'}
        self.accept_headers = {'Accept': 'application/json'}
        self.encoding = encoding
        self.skip_status_check = False

    @logged()
    def _make_url(self, url):
        """ Return a constructed URL for access to Web Service api calls. """
        return '{host}{url}'.format(host=self.host, url=url)

    def _set_response_encoding(self, response):
        """ This is used to set the encoding of the response from requests.

            This significantly increases the speed of response.json() as it doesn't have to guess the encoding.
        """
        response.encoding = self.encoding

    @logged()
    def _set_cookies(self, cookies):
        """ updates the local cookie store """
        self.cookies = cookies

    @staticmethod
    def check_status_code(response, expected_status_code):
        if not expected_status_code:
            expected_status_code = [requests.codes.ok]
        
        msg = 'Actual Status code is not in allowed list. Actual[{a}] Allowed[{e}]'.format(a=response.status_code,
                                                                                           e=expected_status_code)
        utils.assertInList(response.status_code, expected_status_code, msg=msg)

    def check_error(self, response, check_error):
        """ Must be implemented in derived class. """
        raise NotImplementedError

    @staticmethod
    def check_content(response, check_content=None):
        if check_content:
            utils.assertEqual(check_content, response.content)

    def post(self, url, **kwargs):
        return self.request('post', url, **kwargs)

    def put(self, url, **kwargs):
        return self.request('put', url, **kwargs)

    def patch(self, url, **kwargs):
        return self.request('patch', url, **kwargs)

    def delete(self, url, **kwargs):
        return self.request('delete', url, **kwargs)

    def get(self, url, **kwargs):
        if 'headers' not in kwargs:
            kwargs['headers'] = self.accept_headers
        return self.request('get', url, **kwargs)

    @log_request()
    def request(self, method, url, params=None, data=None, headers=None, cookies=None, check_error=True,
                check_content=None, expected_status_code=None, auth=None, proxies=None, files=None):
        """ perform the required call via requests """
        print 'anoopheader-{}'.format(headers)
        if not headers and not files:
            print 'inside and cond'
            headers = self.content_type_headers

        if data:
            if headers['Content-Type'] == 'application/json':
                print 'inside data'
                data = json.dumps(data)

        if not cookies:
            cookies = self.cookies

        response = requests.request(method,
                                    self._make_url(url),
                                    params=params,
                                    data=data,
                                    headers=headers,
                                    cookies=cookies,
                                    allow_redirects=True,
                                    verify=False,
                                    auth=auth,
                                    proxies=proxies,
                                    files=files)
        print 'anoopheader-{}'.format(headers)
        print 'anoopparams-{}'.format(params)                                    
        print 'anoopresponse-{}'.format(response.json())
        self._set_response_encoding(response)

        if not self.skip_status_check:
            self.check_status_code(response, expected_status_code)

        self.check_error(response, check_error)

        self.check_content(response, check_content)

        return response

class BaseRestAPISession(BaseRestAPI):
    """ Base class for making Rest api calls through requests session. """

    def __init__(self, host, encoding='utf-8'):
        super(BaseRestAPISession, self).__init__(host, encoding)
        self.session = requests.Session()
        self._token = None

    @logged()
    def _set_cookies(self, cookies):
        """ updates the local cookie store """
        self.cookies = cookies

    @logged()
    def _build_url(self, url, **query):
        """ adds url and optionally query to defined host """
        if query:
            url += ('?' + urlencode(query))
        return urlparse.urljoin(self.host, url)

    @logged()
    def get_oauth_token(self):
        """ Requires overriding as diff apps use different mechanism """
        pass

    @logged()
    def _get_auth_header(self):
        return {'Accept':        'application/json, text/plain, */*',
                'Authorization': 'Bearer {token}'.format(token=self._token)}

    def check_error(self, response, check_error):
        """ Must be implemented in derived class. """
        raise NotImplementedError

    @log_request()
    def request(self, method, url, params=None, data=None, headers=None, cookies=None, check_error=True,
                check_content=None, expected_status_code=None, build_url=True, auth=None, proxies=None ):

        """ perform the required call via requests """
        url = self._build_url(url) if build_url else url
        response = self.session.request(method,
                                        url,
                                        params=params,
                                        data=data,
                                        headers=headers,
                                        allow_redirects=True,
                                        verify=False)
        print 'anoopheader-{}'.format(headers)
        print 'anoopparams-{}'.format(params)
        print 'anoopresponse-{}'.format(response.json())
        self._set_response_encoding(response)

        self.check_status_code(response, expected_status_code)

        self.check_error(response, check_error)

        self.check_content(response, check_content)

        return response

    def _get(self, url, with_auth=True, **kwargs):
        headers, kwargs = self._request_args(with_auth, **kwargs)
        return self.request('get', url, headers=headers, **kwargs)

    def _post(self, url, with_auth=True, **kwargs):
        headers, kwargs = self._request_args(with_auth, **kwargs)
        return self.request('post', url, headers=headers, **kwargs)

    def _delete(self, url, with_auth=True, **kwargs):
        headers, kwargs = self._request_args(with_auth, **kwargs)
        return self.request('delete', url, headers=headers, **kwargs)

    def _request_args(self, with_auth=True, **kwargs):
        headers = kwargs.pop('headers', {})
        if with_auth:
            if self._token is None:
                self.get_oauth_token()
            if self._token:
                headers['Authorization'] = 'Bearer {token}'.format(token=self._token)
        if not headers.get('Accept', ''):
            # Accept was not supplied in headers so default it
            headers['Accept'] = 'application/json, text/plain, */*'

        return headers, kwargs