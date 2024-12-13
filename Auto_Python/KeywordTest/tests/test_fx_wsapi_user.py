import unittest
import os

from core.parameters import Parameters
from core.utils import AutoAssertionError
from core.json_functions import get_value_from_json

from fx.fx_wsapi_user import FXWSAPIUser
from fx.fx_community import FXCommunity
from fx.fx_xml_message import MessageRecord


class ExtendedTestCase(unittest.TestCase):
    def assertRaisesWithMessage(self, type, msg, func, *args, **kwargs):
        with self.assertRaises(type):
            try:
                func(*args, **kwargs)
                self.assertTrue(False, msg='Function should have raised an Exception by now')
            except Exception as inst:
                if msg in inst.message:
                    raise inst
                else:
                    raise Exception('{} != {}'.format(inst.message, msg))


class FXBA_WSAPIUserTest(ExtendedTestCase):
    def setUp(self):
        self.parameters = Parameters()
        self.parameters.add_parameter('BasePath', r'M:\MarkitWire_QTP')
        self.parameters.add_parameter('fxwebapi', 'https://fxweb-test.mserv.local/fxweb-server/')
        self.parameters.add_parameter('UserMapping', os.path.join(self.parameters.get_parameter('BasePath'),
                                                                  'TestUserMappings',
                                                                  'FX',
                                                                  'FXUserMap.txt'))
        self.parameters.add_parameter('FXService', 'BrokerAffirmation')
        self.parameters.add_parameter('Platform', 'FX-QA2')

        self.community = FXCommunity(parameters=self.parameters)
        self.message_record = MessageRecord()

    def test_wsapi_initialisation(self):
        """
        Verify class initialisation
        """
        test_user = FXWSAPIUser('ReceiverA', community=self.community, products={}, parameters=self.parameters,
                                message_record=self.message_record)
        self.assertIsInstance(test_user, FXWSAPIUser)

    def test_preferences(self):
        """
        Verify method: Preferences
        """
        test_user = FXWSAPIUser('ReceiverA', community=self.community, products={}, parameters=self.parameters,
                                message_record=self.message_record)
        test_user.Login('ReceiverA', ExpectedStatusCode=200)
        response = test_user.Preferences('ReceiverA', ExpectedStatusCode=200)
        test_user.Logout('ReceiverA', ExpectedStatusCode=200)
        self.assertTrue(get_value_from_json(response, 'success'))

    def test_participants(self):
        """
        Verify method: Participants
        """
        test_user = FXWSAPIUser('ReceiverA', community=self.community, products={}, parameters=self.parameters,
                                message_record=self.message_record)
        test_user.Login('ReceiverA', ExpectedStatusCode=200)
        with self.assertRaisesRegexp(AutoAssertionError, 'API success status did not match expected'):
            ret = test_user.Participants('ReceiverA', ExpectedStatusCode=403)
        test_user.Logout('ReceiverA', ExpectedStatusCode=200)

    def test_affirm(self):
        """
        Verify method: Affirm
        """
        test_user = FXWSAPIUser('ReceiverA', community=self.community, products={}, parameters=self.parameters,
                                message_record=self.message_record)
        test_user.Login('ReceiverA', ExpectedStatusCode=200)
        with self.assertRaisesRegexp(AutoAssertionError, 'API success status did not match expected'):
            ret = test_user.Affirm('ReceiverA', ExternalStrategyId='ABCDEF123456', Revision=1, ExpectedStatusCode=401)
        test_user.Logout('ReceiverA', ExpectedStatusCode=200)

    def test_reject(self):
        """
        Verify method: Reject
        """
        test_user = FXWSAPIUser('ReceiverA', community=self.community, products={}, parameters=self.parameters,
                                message_record=self.message_record)
        test_user.Login('ReceiverA', ExpectedStatusCode=200)
        with self.assertRaisesRegexp(AutoAssertionError, 'API success status did not match expected'):
            ret = test_user.Reject('ReceiverA', ExternalStrategyId='ABCDEF123456', Revision=1, ExpectedStatusCode=401)
        test_user.Logout('ReceiverA', ExpectedStatusCode=200)

    def test_strategysearch_fail(self):
        """
        Verify method: StrategySearch
        """
        test_user = FXWSAPIUser('ReceiverA', community=self.community, products={}, parameters=self.parameters,
                                message_record=self.message_record)
        test_user.Login('ReceiverA', ExpectedStatusCode=200)
        with self.assertRaisesRegexp(ValueError, 'No JSON object could be decoded'):
            ret = test_user.StrategySearch('ReceiverA', 'tradeId', 'ABCDEFG12345', ExpectedStatusCode=204)
        test_user.Logout('ReceiverA', ExpectedStatusCode=200)

    def test_getstrategyhistory_no_checks(self):
        """
        Verify method: GetStrategyHistory
        """
        test_user = FXWSAPIUser('ReceiverA', community=self.community, products={}, parameters=self.parameters,
                                message_record=self.message_record)
        test_user.Login('ReceiverA', ExpectedStatusCode=200)
        with self.assertRaisesRegexp(AutoAssertionError, 'API success status did not match expected'):
            ret = test_user.GetStrategyHistory('ReceiverA', ExternalStrategyId='ABCDEF123456',
                                               ExpectedStatusCode=400)
        test_user.Logout('ReceiverA', ExpectedStatusCode=200)

    def test_getstrategyhistory_with_checks(self):
        """
        Verify method: GetStrategyHistory with additional checking
        """
        test_user = FXWSAPIUser('ReceiverA', community=self.community, products={}, parameters=self.parameters,
                                message_record=self.message_record)
        test_user.Login('ReceiverA', ExpectedStatusCode=200)
        with self.assertRaisesRegexp(AutoAssertionError, 'API success status did not match expected'):
            test_user.GetStrategyHistory('ReceiverA',
                                         ExternalStrategyId='ABCDEF123456',
                                         ExpectedStatusCode=400,
                                         CheckData='FX\UnitTests\Check_RevisionHistory.txt')
        test_user.Logout('ReceiverA', ExpectedStatusCode=200)

    def test_getstrategyhistory_fail_check(self):
        """
        Verifies method CheckStrategyHistory. Expected failure on Checks
        """
        test_user = FXWSAPIUser('ReceiverA', community=self.community, products={}, parameters=self.parameters,
                                message_record=self.message_record)
        test_user.Login('ReceiverA', ExpectedStatusCode=200)
        fnArgs = ['ReceiverA', 'ABCDEF123456', 404, 'FX\UnitTests\Check_RevisionHistory_Fail.txt']
        self.assertRaisesWithMessage(AutoAssertionError,
                                     'Assertion failed',
                                     test_user.GetStrategyHistory,
                                     *fnArgs)
        test_user.Logout('ReceiverA', ExpectedStatusCode=200)

    def test_getstrategyhistoryforrevision_no_checks(self):
        """
        Verify method: GetStrategyHistoryForRevision
        """
        test_user = FXWSAPIUser('ReceiverA', community=self.community, products={}, parameters=self.parameters,
                                message_record=self.message_record)
        test_user.Login('ReceiverA', ExpectedStatusCode=200)
        with self.assertRaisesRegexp(ValueError, 'No JSON object could be decoded'):
            test_user.GetStrategyHistoryForRevision('ReceiverA', ExternalStrategyId='ABCDEF123456', Revision=1,
                                                    ExpectedStatusCode=204)
        test_user.Logout('ReceiverA', ExpectedStatusCode=200)

    def test_getstrategyhistoryforrevision_with_checks(self):
        """
        Verifies method GetStrategyHistoryForRevision with additional checking
        """
        test_user = FXWSAPIUser('ReceiverA', community=self.community, products={}, parameters=self.parameters,
                                message_record=self.message_record)
        test_user.Login('ReceiverA', ExpectedStatusCode=200)
        with self.assertRaisesRegexp(ValueError, 'No JSON object could be decoded'):
            test_user.GetStrategyHistoryForRevision('ReceiverA',
                                                    ExternalStrategyId='ABCDEF123456',
                                                    Revision=1,
                                                    ExpectedStatusCode=204,
                                                    CheckData='FX\UnitTests\Check_RevisionHistory.txt')
        test_user.Logout('ReceiverA', ExpectedStatusCode=200)

    def test_getstrategyhistoryforrevision_fail_check(self):
        """
        Verifies method CheckStrategyHistoryForRevision. Expected failure on Checks
        """
        test_user = FXWSAPIUser('ReceiverA', community=self.community, products={}, parameters=self.parameters,
                                message_record=self.message_record)
        test_user.Login('ReceiverA', ExpectedStatusCode=200)
        fnArgs = ['ReceiverA', 'ABCDEF123456', 1, 401, 'FX\UnitTests\Check_RevisionHistory_Fail.txt']
        self.assertRaisesWithMessage(AutoAssertionError,
                                     'Assertion failed',
                                     test_user.GetStrategyHistoryForRevision,
                                     *fnArgs)
        test_user.Logout('ReceiverA', ExpectedStatusCode=200)

    def test_getstrategy_no_checks(self):
        """
        Verify method: GetStrategy
        """
        test_user = FXWSAPIUser('ReceiverA', community=self.community, products={}, parameters=self.parameters,
                                message_record=self.message_record)
        test_user.Login('ReceiverA', ExpectedStatusCode=200)
        with self.assertRaisesRegexp(AutoAssertionError, 'API success status did not match expected'):
            test_user.GetStrategy('ReceiverA', ExternalStrategyId='ABCDEF123456',
                                  ExpectedStatusCode=404)
        test_user.Logout('ReceiverA', ExpectedStatusCode=200)

    def test_getstrategy_with_checks(self):
        """
        Verifies method GetStrategy with additional checking
        """
        test_user = FXWSAPIUser('ReceiverA', community=self.community, products={}, parameters=self.parameters,
                                message_record=self.message_record)
        test_user.Login('ReceiverA', ExpectedStatusCode=200)
        with self.assertRaisesRegexp(AutoAssertionError, 'API success status did not match expected'):
            test_user.GetStrategy('ReceiverA',
                                  ExternalStrategyId='ABCDEF123456',
                                  ExpectedStatusCode=404,
                                  CheckData='FX\UnitTests\Check_Strategy.txt')
        test_user.Logout('ReceiverA', ExpectedStatusCode=200)

    def test_getstrategy_fails_check(self):
        """
        Verifies method GetStrategy. Expected failure on Checks
        """
        test_user = FXWSAPIUser('ReceiverA', community=self.community, products={}, parameters=self.parameters,
                                message_record=self.message_record)
        test_user.Login('ReceiverA', ExpectedStatusCode=200)
        fnArgs = ['ReceiverA', 'ABCDEF123456', 404, 'FX\UnitTests\Check_Strategy_Fail.txt']
        self.assertRaisesWithMessage(AutoAssertionError,
                                     'Assertion failed',
                                     test_user.GetStrategy,
                                     *fnArgs)
        test_user.Logout('ReceiverA', ExpectedStatusCode=200)

    def test_getstrategyevents_with_checks(self):
        """
        Verifies method GetStrategyEvents with additional checking
        """
        test_user = FXWSAPIUser('ReceiverA', community=self.community, products={}, parameters=self.parameters,
                                message_record=self.message_record)
        test_user.Login('ReceiverA', ExpectedStatusCode=200)
        with self.assertRaisesRegexp(AutoAssertionError, 'API success status did not match expected'):
            test_user.GetStrategyEvents('ReceiverA',
                                        ExternalStrategyId='ABCDEF123456',
                                        ExpectedStatusCode=400,
                                        CheckData='FX\UnitTests\Check_StrategyEvents.txt')
        test_user.Logout('ReceiverA', ExpectedStatusCode=200)

    def test_getserverstatus(self):
        """
        Verify method: GetServerStatus
        """
        test_user = FXWSAPIUser('ReceiverA', community=self.community, products={}, parameters=self.parameters,
                                message_record=self.message_record)
        test_user.Login('ReceiverA', ExpectedStatusCode=200)
        status = test_user.GetServerStatus('', ExpectedStatusCode=200)
        self.assertEqual(status, 'Server Ping: OK')
        test_user.Logout('ReceiverA', ExpectedStatusCode=200)

    def test_BlotterFilters(self):
        """
        Verify Methods: SaveBlotterFilter and DeleteBlotterFilter
        """
        test_user = FXWSAPIUser('ReceiverA', community=self.community, products={}, parameters=self.parameters,
                                message_record=self.message_record)
        test_user.Login('ReceiverA', ExpectedStatusCode=200)

        response = test_user.SaveBlotterFilter(test_user, FilterName='UnitTest', DealId='12345')
        response = get_value_from_json(response.text, lookup='data/columnPreferences')
        names = [name['name'] for name in response]
        self.assertIn('UnitTest', names)

        response = test_user.DeleteBlotterFilter(test_user, FilterName='UnitTest')
        response = get_value_from_json(response.text, lookup='data/columnPreferences')
        names = [name['name'] for name in response]
        self.assertNotIn('UnitTest', names)

    def test_GetStrategies(self):
        """
        Verify method: GetStrategies
        """
        test_user = FXWSAPIUser('ReceiverA', community=self.community, products={}, parameters=self.parameters,
                                message_record=self.message_record)
        test_user.Login('ReceiverA', ExpectedStatusCode=200)
        with self.assertRaisesRegexp(ValueError, 'No JSON object could be decoded'):
            test_user.GetStrategies(test_user, Query='?affirmationState=Pending', ExpectedStatusCode=204)
        test_user.Logout('ReceiverA', ExpectedStatusCode=200)

    def test_CheckStrategyStatus(self):
        """
        Verify method: CheckStrategyStatus
        """
        test_user = FXWSAPIUser('ReceiverA', community=self.community, products={}, parameters=self.parameters,
                                message_record=self.message_record)
        test_user.Login('ReceiverA', ExpectedStatusCode=200)
        with self.assertRaisesRegexp(ValueError, 'No JSON object could be decoded'):
            test_user.CheckStrategyStatus(test_user, '12345', 'Pending', ExpectedStatusCode=204)
        test_user.Logout('ReceiverA', ExpectedStatusCode=200)

class FXOE_WSAPIUserTest(ExtendedTestCase):
    def setUp(self):
        self.parameters = Parameters()
        #self.parameters.add_parameter('BasePath', r'M:\MarkitWire_QTP')
        self.parameters.add_parameter('BasePath', r'N:\Perforce\Testing\MarkitWire_QTP')
        self.parameters.add_parameter('FXOEAPIAddress', r'https://fxservices-test2.mserv.local/FXOEService/')
        self.parameters.add_parameter('UserMapping', os.path.join(self.parameters.get_parameter('BasePath'),
                                                                  'TestUserMappings',
                                                                  'FXOE',
                                                                  'FXOEUserMap.txt'))
        self.parameters.add_parameter('FXService', 'OptionsExercise')
        self.parameters.add_parameter('Platform', 'FX-QA2')

        self.community = FXCommunity(parameters=self.parameters)
        self.message_record = MessageRecord()

    def test_wsapi_initialisation(self):
        """
        Verify class initialisation
        """
        test_user = FXWSAPIUser('Dealer', community=self.community, products={}, parameters=self.parameters,
                                message_record=self.message_record)
        self.assertIsInstance(test_user, FXWSAPIUser)

    def test_login(self):
        """
        Verify method: Login
        """
        test_user = FXWSAPIUser('Dealer', community=self.community, products={}, parameters=self.parameters,
                                message_record=self.message_record)
        response = test_user.Login('Dealer', ExpectedStatusCode=200)
        test_user.Logout('Dealer', ExpectedStatusCode=200)
        self.assertTrue(get_value_from_json(response, 'success'))

    def test_GetServerStatus(self):
        """
        Verify method: GetServerStatus
        """
        test_user = FXWSAPIUser('Dealer', community=self.community, products={}, parameters=self.parameters,
                                message_record=self.message_record)
        test_user.Login('Dealer', ExpectedStatusCode=200)
        status = test_user.GetServerStatus(test_user, ExpectedStatusCode=200)
        self.assertTrue(status)
        test_user.Logout('Dealer', ExpectedStatusCode=200)

    def test_GetTradeInformation(self):
        """
        Verify method: GetTradeInformation
        """
        test_user = FXWSAPIUser('Dealer', community=self.community, products={}, parameters=self.parameters,
                                message_record=self.message_record)
        test_user.Login('Dealer', ExpectedStatusCode=200)
        response = test_user.GetTradeInformation(test_user, '12345678', 'ddl6', CheckData=None, ExpectedStatusCode=None)
        self.assertEqual(get_value_from_json(response, lookup='tradeDetailCount'), 0)
        test_user.Logout('Dealer', ExpectedStatusCode=200)

    def test_GetTradeSummary_return_all(self):
        """
        Verify method: GetTradeSummary
        """
        test_user = FXWSAPIUser('Dealer', community=self.community, products={}, parameters=self.parameters,
                                message_record=self.message_record)
        test_user.Login('Dealer', ExpectedStatusCode=200)
        response = test_user.GetTradeSummary(test_user)
        self.assertTrue(get_value_from_json(response, lookup='success'))
        test_user.Logout('Dealer', ExpectedStatusCode=200)

    def test_DetermineCutCentre(self):
        """
        Verify method: DetermineCutCentre
        """
        test_user = FXWSAPIUser('Dealer', community=self.community, products={}, parameters=self.parameters,
                                message_record=self.message_record)
        test_user.Login('Dealer', ExpectedStatusCode=200)
        response = test_user.DetermineCutCentre(test_user, CutType='precut')
        self.assertIsNotNone(response)
        response = test_user.DetermineCutCentre(test_user, CutType='pastcut')
        self.assertIsNotNone(response)
        response = test_user.DetermineCutCentre(test_user, CutType='closed')
        self.assertIsNotNone(response)
        with self.assertRaisesRegexp(AutoAssertionError, 'Supplied CutType not found in list'):
            test_user.DetermineCutCentre(test_user, CutType='invalid')
        test_user.Logout('Dealer', ExpectedStatusCode=200)

    def test_Exercise_Full(self):
        """
        Verify Method: Exercise
        """
        test_user = FXWSAPIUser('Dealer', community=self.community, products={}, parameters=self.parameters,
                                message_record=self.message_record)
        test_user.Login('Dealer', ExpectedStatusCode=200)
        with self.assertRaisesRegexp(AutoAssertionError, 'API success status did not match expected'):
            test_user.Exercise(test_user, '12345', Action='Exercise')
        test_user.Logout('Dealer', ExpectedStatusCode=200)

    def test_Exercise_Partial(self):
        """
        Verify Method: Exercise
        """
        test_user = FXWSAPIUser('Dealer', community=self.community, products={}, parameters=self.parameters,
                                message_record=self.message_record)
        test_user.Login('Dealer', ExpectedStatusCode=200)
        with self.assertRaisesRegexp(AutoAssertionError, 'API success status did not match expected'):
            test_user.Exercise(test_user, '12345', Action='Exercise', Partial=2000)
        test_user.Logout('Dealer', ExpectedStatusCode=200)


class FXNONE_WSAPIUserTest(ExtendedTestCase):
    def setUp(self):
        self.parameters = Parameters()
        #self.parameters.add_parameter('BasePath', r'M:\MarkitWire_QTP')
        self.parameters.add_parameter('BasePath', r'C:\Perforce\Testing\MarkitWire_QTP')
        self.parameters.add_parameter('FXOEAPIAddress', r'https://fxservices-test2.mserv.local/FXOEService/')
        self.parameters.add_parameter('UserMapping', os.path.join(self.parameters.get_parameter('BasePath'),
                                                                  'TestUserMappings',
                                                                  'FXOE',
                                                                  'FXOEUserMap.txt'))
        self.parameters.add_parameter('FXService', '')
        self.message_record = MessageRecord()

    def test_wsapi_invalid_initialisation(self):
        """
        Verify class initialisation
        """
        self.parameters.add_parameter('FXService', 'OptionsExercise')
        self.parameters.add_parameter('Platform', 'FX-QA2')
        self.community = FXCommunity(parameters=self.parameters)
        self.parameters.add_parameter('FXService', '')
        with self.assertRaisesRegexp(AutoAssertionError, 'Unsupported value for FXService'):
            FXWSAPIUser('ReceiverA', community=self.community, products={}, parameters=self.parameters,
                        message_record=self.message_record)

    def test_invalid_fxservice(self):
        """
        Verify exception raised when attempting to load the community when FXService has not been set
        """
        fnArgs = ['', self.parameters]
        self.assertRaisesWithMessage(AutoAssertionError,
                                     'Assertion failed',
                                     FXCommunity,
                                     *fnArgs)


if __name__ == '__main__':
    unittest.main()
