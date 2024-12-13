import unittest
import hashlib
from ops_wire.ops_wire_rest_api import OpsWireRestAPI, AssertRaisesException
from requests import HTTPError
from ops_wire.env_config import config

class TestPostLoginSignIn(unittest.TestCase):
    @classmethod
    def setUpClass(cls):

        cls.username = config.ow_rw_admin1_username
        cls.password = config.ow_rw_admin1_username
        cls.unencrypted_password = config.ow_rw_admin1_username

    def setUp(self):
        self.ops = OpsWireRestAPI(config.host_url)

    def test_login_success(self):
        self.ops.sign_in(self.username, self.password)

    #def test_login_unencrypted_password(self):
    #    unencrypted_password = self.password

    #    data = {'userName': self.username,
    #            'osdClientBrowser': 'X',
    #            'osdClientBrowserVersion': 'X',
    #            'userAuthData': self.unencrypted_password
    #             }
    #    with AssertRaisesException(HTTPError,
    #                               "{status_code} Client Error: Forbidden for url: {url}/opswire-server/login/signin".
    #                               format(status_code=403, url=config.host_url)):
    #        self.ops._post_login_signin(data=data, headers=self.ops.headers)

    #def test_login_invalid_data(self):
    #    password = hashlib.sha1(self.username).hexdigest()
    #    password = password.upper()

    #    data = {
    #        'userName': self.username,
    #        'userAuthData': password
    #    }
    #    with AssertRaisesException(HTTPError,
    #                               "{status_code} Unauthorized for url: {url}/opswire-server/login/signin".
    #                               format(status_code=401, url=config.host_url)):
    #        self.ops._post_login_signin(data=data, headers=self.ops.headers)

