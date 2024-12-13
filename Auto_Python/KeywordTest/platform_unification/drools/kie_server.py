__author__ = 'joshua.john'
from core.base_rest_api import BaseRestAPI
from xml.sax.saxutils import unescape

class DroolsEngine(BaseRestAPI):

    def __init__(self, host):
        super(DroolsEngine, self).__init__(host)
        self.headers = {'Content-Type': 'application/xml'}

    def fire_rule(self, **kwargs):

        return self.request(headers=self.headers, method='post', **kwargs)

    def format_response_text(self, text):

        return str(str(unescape(text)))

    def check_error(self, response, check_error):
        """ Must be implemented in derived class. """
        pass
