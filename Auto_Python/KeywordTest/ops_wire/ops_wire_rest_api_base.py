import logging
import requests
import json

logger = logging.getLogger('OpsTestLogger')
logger.setLevel('DEBUG')
formatter = logging.Formatter('%(asctime)s.%(msecs).03d|%(levelname)-3.3s|%(message)s',
                              datefmt='%m-%d-%Y_%I:%M:%S')
handler = logging.StreamHandler()
handler.setFormatter(formatter)
logger.addHandler(handler)


class OpsWireRestAPIBase(object):
    """ Base class for making Rest api calls through requests. """

    def __init__(self, host, encoding='utf-8'):
        self.host = host
        self.cookies = None
        self.content_type_headers = {'content-type': 'application/json'}
        self.accept_headers = {'Accept': 'application/json'}
        self.encoding = encoding

    def _make_url(self, url):
        """ Return a constructed URL for access to Web Service api calls. """
        return '{host}{url}'.format(host=self.host, url=url)

    def _set_response_encoding(self, response):
        """ This significantly increases the speed of response.json() as it doesn't have to guess the encoding. """
        response.encoding = self.encoding

    def set_cookies(self, cookies):
        """ updates the local cookie store """
        self.cookies = cookies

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

    @staticmethod
    def pretty_response(data):
        try:
            return json.dumps(data.json(), ensure_ascii=True, sort_keys=True, indent=4, separators=(',', ': '))
        except ValueError as e:
            if 'Extra data' or 'No JSON object could be decoded' in e.message:
                return data.content
            raise

    def request(self, method, url, params=None, data=None, headers=None, cookies=None):
        if params:
            param_string = '&'.join(['{k}={v}'.format(k=k, v=v) for k, v in params.iteritems()])
            logger.info('{m} {u}?{ps}'.format(m=method.upper(), u=url, ps=param_string))
        else:
            logger.info('{m} {u}'.format(m=method.upper(), u=url))

        if not headers:
            headers = self.content_type_headers

        if data:
            logger.info('data: {d}'.format(d=data))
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
                                    verify=False)

        self._set_response_encoding(response)
        response.raise_for_status()
        logger.info('Response Status Code: {s}'.format(s=response.status_code))
        if response.text:
            logger.info('Response: {t}'.format(t=self.pretty_response(response)))
        return response
