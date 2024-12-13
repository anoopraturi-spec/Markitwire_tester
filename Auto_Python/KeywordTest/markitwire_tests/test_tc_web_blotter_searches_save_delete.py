import unittest
from markitwire.tc_web_rest_api import TCWebRestAPI
from markitwire.mw_api_session import APIKeywordSession
from core import logs
from core import utils


class TestTCWebBlotterSearchesSaveDelete(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        #cls.host_url = 'https://testvip01'
        #cls.host_tms = 'testvip01.mserv.local:9009'
        cls.log = logs.Logger().get_logger()
        cls.host_url = 'http://devbld09.mserv.local:8009'
        cls.host_tms = 'devbld09:9009'

        cls.sender_part = 'TCW000BKA'
        cls.sender_api_user = 'TCW000bankAdapi2_1'
        cls.sender_le = 'TCW000bklegalentityA1'
        cls.sender_tracker_user = 'TCW000bankAtk4_1'

        cls.receiver_part = 'TCW000BKB'
        cls.receiver_api_user = 'TCW000bankBdapi2_1'
        cls.receiver_le = 'MWTESTbklegalentityB2'
        cls.receiver_tracker_user = 'TCW000bankBtk2'

        cls.sender_api = APIKeywordSession()
        cls.sender_api.Connect(cls.host_tms, 240, None)
        cls.sender_api.Login(cls.sender_api_user, cls.sender_api_user)

        cls.receiver_api = APIKeywordSession()
        cls.receiver_api.Connect(cls.host_tms, 240, None)
        cls.receiver_api.Login(cls.receiver_api_user, cls.receiver_api_user)

    @classmethod
    def tearDownClass(cls):
        cls.sender_api.Logout()
        cls.sender_api.Disconnect()
        cls.receiver_api.Logout()
        cls.receiver_api.Disconnect()

    def setUp(self):
        self.sender_tracker = TCWebRestAPI(self.host_url)
        self.sender_tracker.logon(self.sender_tracker_user, self.sender_tracker_user)

    def tearDown(self):
        self.sender_tracker.logoff(expected_status_code=[204, 401])
        self.sender_tracker.logoff(expected_status_code=[204, 401])

    def create_deal(self):
        with open(r'M:\MarkitWire_QTP\TradeData\SWDML\IRS\4.2\TCWeb_Seed\A_42_IRS_DKK.xml.swdml.xml', 'rt') as f:
            self.swdml = f.read()

        self.private_data = '<PrivateData/>'

        self.recipient_xml = """<Recipient id="_1">
                             <ParticipantId>{receiver_part}</ParticipantId>
                             <UserId>{receiver_user}</UserId>
                           </Recipient>""".format(receiver_part=self.receiver_part,
                                                  receiver_user=self.receiver_api_user)

        return self.sender_api.SubmitNewDirectDeal(self.swdml, self.private_data, self.recipient_xml, 'Submitted')

    def test_put_blotter_searches_save_search(self):
        dvh = self.create_deal()

        deal_id = self.sender_api.DealGetIDVersionsAndSide(dvh)[0]
        response_1 = self.sender_tracker.blotter_search('Activity Date|today'.format(d=deal_id),
                                                        search_name='TestSearch')

        self.assertIsNotNone(utils.find_in_list_of_dictionaries(response_1, **{'Trade ID': unicode(deal_id)}))

        response_2 = self.sender_tracker.get_blotter_folders('TestSearch', params={'isSearch': 'true'})

        self.assertIsNotNone(utils.find_in_list_of_dictionaries(response_2, **{'Trade ID': unicode(deal_id)}))
        response_1.sort()
        response_2.sort()
        self.assertEqual(response_1, response_2)

    def test_put_blotter_searches_re_save_saved_search(self):
        dvh = self.create_deal()

        deal_id = self.sender_api.DealGetIDVersionsAndSide(dvh)[0]
        response = self.sender_tracker.blotter_search('Activity Date|today'.format(d=deal_id),
                                                      search_name='TestSearch')

        self.assertIsNotNone(utils.find_in_list_of_dictionaries(response, **{'Trade ID': unicode(deal_id)}))

        self.sender_tracker.blotter_search('Activity Date|today'.format(d=deal_id),
                                           search_name='TestSearch', expected_status_code=[422])

    def test_delete_blotter_searches_delete_search(self):
        dvh = self.create_deal()

        deal_id = self.sender_api.DealGetIDVersionsAndSide(dvh)[0]
        response_1 = self.sender_tracker.blotter_search('Activity Date|today'.format(d=deal_id),
                                                        search_name='DelSearch')

        self.assertIsNotNone(utils.find_in_list_of_dictionaries(response_1, **{'Trade ID': unicode(deal_id)}))

        self.sender_tracker.delete_blotter_searches('DelSearch')

    def test_delete_blotter_searches_re_search_deleted(self):
        dvh = self.create_deal()

        deal_id = self.sender_api.DealGetIDVersionsAndSide(dvh)[0]
        response_1 = self.sender_tracker.blotter_search('Activity Date|today'.format(d=deal_id),
                                                        search_name='DelSearch')

        self.assertIsNotNone(utils.find_in_list_of_dictionaries(response_1, **{'Trade ID': unicode(deal_id)}))

        self.sender_tracker.delete_blotter_searches('DelSearch')

        self.sender_tracker.get_blotter_folders('DelSearch', params={'isSearch': 'true'}, expected_status_code=[422])

    def test_delete_blotter_searches_delete_non_existing_search(self):

        self.sender_tracker.delete_blotter_searches('XSearch', check_error='Saved Search not present',
                                                    expected_status_code=[422])
