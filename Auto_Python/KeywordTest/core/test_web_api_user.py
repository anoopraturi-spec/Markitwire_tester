import requests
import json
import json_functions
import test_user
from core.logs import logged
from core.utils import assertInList


class TestWebApiUser(test_user.TestUser):
    """ Class for performing low level Web Service API Calls. """

    @logged()
    def __init__(self, user, community, parameters, host, encoding='utf-8'):
        """ Initialise class instance attributes. """

        super(TestWebApiUser, self).__init__(user, community)

        self.content_type_headers = {'content-type': 'application/json'}
        self.accept_headers = {'Accept': 'application/json'}
        self.parameters = parameters
        self.host = host
        self.cookies = None
        self.encoding = encoding
        self.add_HTTP_status_codes_to_parameters()

    @logged()
    def _make_url(self, url):
        """ Return a constructed URL for access to Web Service api calls. """

        return '{host}{url}'.format(host=self.host, url=url)

    @logged()
    def _assert_response_status_code(self, response, expected_status_code):
        """ Asserts response code received matches expected response code. """

        if isinstance(expected_status_code, str):
            expected_status_code = int(expected_status_code)
        if expected_status_code is None:
            expected_status_code = requests.codes.ok
        if not isinstance(expected_status_code, list):
            expected_status_code = [expected_status_code]

        error_text = 'Status codes differ. Expected[{e}] != Actual[{a}]'.format(e=expected_status_code,
                                                                                a=response.status_code)
        assertInList(int(response.status_code), expected_status_code, error_text)

    @logged()
    def _get(self, url, params=None, expected_status_code=None, headers=None, suppress_response=False, download=False):
        """ Perform a get call on the specified url. """

        response = requests.get(self._make_url(url),
                                params=params,
                                verify=False,
                                cookies=self.cookies,
                                headers=self.accept_headers if headers is None else headers)

        self._set_response_encoding(response)
        response_text = response.text
        try:
            if not suppress_response:
                response_text = json_functions.pretty_print_json(response.json())
        except ValueError:
            pass

        if not download:
            self.log.info('[Get] response text: {text}'.format(text=response_text))

        self._assert_response_status_code(response, expected_status_code)

        return response

    @logged()
    def _post(self, url, data=None, params=None, expected_status_code=None, headers=None, data_to_json=True,
              suppress_response=False):
        """ Perform a post call on the specified url. """

        url = self._make_url(url)

        if data_to_json:
            data = json.dumps(data)

        if headers is None:
            headers = self.content_type_headers

        self.log.info('url={url} \n headers={headers} \n data={data} \n params={params}'.
                      format(url=url, headers=headers, data=data, params=params))

        response = requests.post(url,
                                 data=data,
                                 headers=headers,
                                 params=params,
                                 verify=False,
                                 allow_redirects=True,
                                 cookies=self.cookies)

        self._set_response_encoding(response)
        response_text = response.text
        try:
            if not suppress_response:
                response_text = json_functions.pretty_print_json(response.json())
        except ValueError:
            pass

        self.log.info('[Post] response text: {text}'.format(text=response_text))

        self._assert_response_status_code(response, expected_status_code)

        return response

    @logged()
    def _patch(self, url, data=None, params=None, expected_status_code=None, suppress_response=False):
        """ Perform a patch call on the specified url. """

        response = requests.patch(self._make_url(url),
                                  data=json.dumps(data),
                                  headers=self.content_type_headers,
                                  params=params,
                                  verify=False,
                                  allow_redirects=True,
                                  cookies=self.cookies)

        self._set_response_encoding(response)
        response_text = response.text
        try:
            if not suppress_response:
                response_text = json_functions.pretty_print_json(response.json())
        except ValueError:
            pass

        self.log.info('[Patch] response text: {text}'.format(text=response_text))

        self._assert_response_status_code(response, expected_status_code)

        return response

    @logged()
    def _put(self, url, data=None, params=None, expected_status_code=None, suppress_response=False):
        """ Perform a put call on the specified url. """

        response = requests.put(self._make_url(url),
                                data=json.dumps(data),
                                headers=self.content_type_headers,
                                params=params,
                                verify=False,
                                allow_redirects=True,
                                cookies=self.cookies)

        self._set_response_encoding(response)
        response_text = response.text
        try:
            if not suppress_response:
                response_text = json_functions.pretty_print_json(response.json())
        except ValueError:
            pass

        self.log.info('[Put] response text: {text}'.format(text=response_text))

        self._assert_response_status_code(response, expected_status_code)

        return response

    @logged()
    def _delete(self, url, data=None, params=None, expected_status_code=None, suppress_response=False):
        """ Perform a delete call on the specified url. """
        response = requests.delete(self._make_url(url),
                                   data=data,
                                   headers=self.content_type_headers,
                                   params=params,
                                   verify=False,
                                   allow_redirects=True,
                                   cookies=self.cookies)

        self._set_response_encoding(response)
        response_text = response.text
        try:
            if not suppress_response:
                response_text = json_functions.pretty_print_json(response.json())
        except ValueError:
            pass

        self.log.info('[Delete] response text: {text}'.format(text=response_text))

        self._assert_response_status_code(response, expected_status_code)

        return response

    def _set_response_encoding(self, response):
        """ This is used to set the encoding of the response from requests. 
        
            Setting the encoding significantly increases the speed of response.json() as it doesn't have to guess the encoding.
        """

        response.encoding = self.encoding

    def add_HTTP_status_codes_to_parameters(self):
        """
        Add the necessary HTTP Status Codes to parameters instance
        """
        http_status_codes = {'HTTP_Code_200': requests.codes.ok,
                             'HTTP_Code_201': requests.codes.created,
                             'HTTP_Code_303': requests.codes.other,
                             'HTTP_Code_304': requests.codes.not_modified,
                             'HTTP_Code_400': requests.codes.bad_request,
                             'HTTP_Code_401': requests.codes.unauthorized,
                             'HTTP_Code_403': requests.codes.forbidden,
                             'HTTP_Code_404': requests.codes.not_found,
                             'HTTP_Code_405': requests.codes.not_allowed,
                             'HTTP_Code_410': requests.codes.gone,
                             'HTTP_Code_415': requests.codes.unsupported_media,
                             'HTTP_Code_422': requests.codes.unprocessable,
                             'HTTP_Code_429': requests.codes.too_many_requests}
        for _key, _value in http_status_codes.iteritems():
            self.parameters.add_parameter(_key, _value)
