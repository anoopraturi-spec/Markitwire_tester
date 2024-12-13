__author__ = 'Stephen.Swannell'

import requests
import datetime
import pytz
import json
import glob
import os

from random import randint
from core.test_web_api_user import TestWebApiUser
from core.logs import Logger, logged
from core.json_functions import get_value_from_json, get_json_repr, get_python_repr
from core.utils import (AutoAssertionError, assertInList, assertFileExists, convert_str_to_bool, get_guid,
                        assertIsNotNone, assertTrue, assertEqual, assertRegexMatches, CSVCompare,
                        populate_csv_file, populate_csv_from_list_of_dicts, creation_timestamp,get_todays_datetime,
                        format_datetime, path_join)
from fx.fx_xml_message import MessageChecks, FXXMLMessage
from fx.fx_service import (assertFXBAOnly, assertFXOEOnly, getFXService, isFXOptionsExerciseTest,
                                     isFXBrokerAffirmationTest)
from fx.fx_messages import MessageChecking
from fx.fx_party import PartyFactory, set_data_for_party, get_data_from_party
from urlparse import urlparse
from fx.fx_database_connection import FXDatabaseConnection



false = False
true = True


class FXWSAPIUser(TestWebApiUser):
    """
    User class for performing high level Web Service API Calls
    """
    def __init__(self, user, community, products, parameters, message_record, read_db):
        """
        Initialise logger
        """
        self.log = Logger().get_logger()
        self.message_record = message_record

        self.parameters = parameters
        if isFXBrokerAffirmationTest(self.parameters):
            url = urlparse(self.parameters.get_parameter('fxwebapi'))
            host = '{scheme}://{netloc}/'.format(scheme=url.scheme, netloc=url.netloc)
        elif isFXOptionsExerciseTest(self.parameters):
            host = self.parameters.get_parameter('FXOEAPIAddress')
        else:
            raise AutoAssertionError('Unsupported value for FXService', None, 'Please check C:\MSTestConfig\FXConf.ini')

        super(FXWSAPIUser, self).__init__(user, community, parameters, host=host)

        self.community = community
        self.base_path = self.parameters.get_parameter('BasePath')
        self._add_paths_to_parameters()
        self.read_db = read_db



    @logged()
    def _add_paths_to_parameters(self):
        """
        Add message directories into parameters
        """
        self.parameters.add_parameter('MQRequestMessages', r'\\lnp6fas001dv01-cifs2\robots\FX\MQRequests')
        self.parameters.add_parameter('MQResponseMessages', r'\\lnp6fas001dv01-cifs2\robots\FX\MQResponses')
        self.parameters.add_parameter('MessageContentChecks', r'M:\MarkitWire_QTP\SupportFiles\FX\MessageChecks')
        self.parameters.add_parameter('SubmissionMessages', r'\\lnp6fas001dv01-cifs2\robots\FX\Submissions')
        self.parameters.add_parameter('DatabaseResponseMessages', r'\\lnp6fas001dv01-cifs2\robots\FX\DBResponse')

    @logged()
    def Login(self, User, ExpectedStatusCode=None):
        """
        Perform Login for User through the Web Service API
        """


        username = self.community.get_property_of_user(User, 'LoginName')
        password = self.community.get_property_of_user(User, 'Password')
        self.log.info('Logging in user {username} to {server}'.format(username=username,
                                                                      server=self.host))
        response = self._login(username=username, password=password, expected_status_code=ExpectedStatusCode)
        self._assert_action_success(response.text)

        party = PartyFactory(getFXService(self.parameters), username=username, role=User)
        self.parameters.add_parameter('__{}'.format(User), party)
        set_data_for_party(self.parameters.get_parameter('__{}'.format(User)),
                           'LongPartName',
                           self.community.get_property_of_user(user=User, property_='LongPartName'))
        set_data_for_party(self.parameters.get_parameter('__{}'.format(User)),
                           'PartName',
                           self.community.get_property_of_user(user=User, property_='PartName'))

        return response.text

    @logged()
    def Logout(self, User, ExpectedStatusCode=None):
        """
        Perform Logout for User through the Web Service API
        """
        username = self.community.get_property_of_user(User, 'UserName')
        self.log.info('Logging out user {username}'.format(username=username))
        response = self._logout(expected_status_code=ExpectedStatusCode)
        self._assert_action_success(response.text)
        return response.text

    @logged()
    def Preferences(self, User, ExpectedStatusCode=None):
        """
        Perform the Web Service API Call: [Get] Preferences
        """
        self.log.info('Getting users preferences')
        response = self._get_preferences(expected_status_code=ExpectedStatusCode)
        self._assert_action_success(response.text)
        return response.text

    @logged()
    def Participants(self, User, ExpectedStatusCode=None):
        """
        Perform the Web Service API Call: [Get] Participants
        """
        self.log.info('Getting Participants')
        response = self._get_participants(expected_status_code=ExpectedStatusCode)
        self._assert_action_success(response.text)
        return response.text

    @logged()
    def Affirm(self, User, ExternalStrategyId, Revision=1, SuppressNOE=false, ExpectedStatusCode=None):
        """
        Perform the Web Service API Call: [Post] Affirm
        """
        assertFXBAOnly(self.parameters)
        self.log.info('Affirming strategy {strategy}'.format(strategy=ExternalStrategyId))
        affirm_data = {
            'revision': Revision,
            'strategyId': ExternalStrategyId,
            'suppressNOE': SuppressNOE,
            'action': 'Accept'
        }
        response = self._post_strategies_externalStrategyId_affirm(ExternalStrategyId, affirm_data,
                                                                   expected_status_code=ExpectedStatusCode)
        self._assert_action_success(response.text)
        return response.text

    @logged()
    def Reject(self, User, ExternalStrategyId, Revision=0, RejectReason='Rejecting', ExpectedStatusCode=None):
        """
        Perform the Web Service API Call: [Post] Reject
        """
        assertFXBAOnly(self.parameters)
        self.log.info('Rejecting strategy {strategy}'.format(strategy=ExternalStrategyId))
        reject_data = {'revision': Revision,
                       'strategyId': ExternalStrategyId,
                       'rejectReason': RejectReason,
                       'suppressNOE': false,
                       'action': 'Reject'
                      }
        response = self._post_strategies_externalStrategyId_affirm(ExternalStrategyId, reject_data,
                                                                   expected_status_code=ExpectedStatusCode)
        self._assert_action_success(response.text)
        return response.text

    @logged()
    def StrategySearch(self, User, SearchField, SearchValue, Operator='equals',
                       ReturnField='data/list/externalStrategyId', ExpectedStatusCode=None, CheckData=None):
        """
        Perform the Web Service API Call: [Post] Strategy/Search and return requested value from response
        """

        assertFXBAOnly(self.parameters)
        self.log.info('Searching for a Strategy using {field} {operator} {value}'.format(field=SearchField,
                                                                                         operator=Operator,
                                                                                         value=SearchValue))
        search_criteria = {
            'filters': [{
                'name': SearchField,
                'values': [SearchValue],
                'operator': Operator
            }]
        }
        response = self._post_strategies_search(search_criteria, expected_status_code=ExpectedStatusCode)
        self._assert_action_success(response.text)
        if response.text:
            self._process_checks(response.text, action='StrategySearch', checks_file='Determine')
            self._process_checks(response.text, action='StrategySearch', checks_file=CheckData)

            return get_value_from_json(response.text, ReturnField)
        return None

    @logged()
    def GetStrategyHistory(self, User, ExternalStrategyId, ExpectedStatusCode=None, CheckData=None):
        """
        Perform the Web Service API Call: [Get] Strategy/History and return response
        """
        assertFXBAOnly(self.parameters)
        self.log.info('Getting the history of a Strategy {strategy}'.format(strategy=ExternalStrategyId))
        response = self._get_strategies_externalStrategyId_history(external_strategy_id=ExternalStrategyId,
                                                                   expected_status_code=ExpectedStatusCode)
        self._assert_action_success(response.text)
        self._process_checks(response.text, action='StrategySearch', checks_file=CheckData)
        return response.text

    @logged()
    def GetStrategyHistoryForRevision(self, User, ExternalStrategyId, Revision, ExpectedStatusCode=None,
                                      CheckData=None):
        """
        Perform the Web Service API Call: [Get] Strategy/History/Revision and return response
        """
        assertFXBAOnly(self.parameters)
        self.log.info('Getting revision {revision} of Strategy {strategy}'.format(revision=Revision,
                                                                                  strategy=ExternalStrategyId))

        response = self._get_strategies_externalStrategyId_history_revision(
            external_strategy_id=ExternalStrategyId,
            revision=Revision,
            expected_status_code=ExpectedStatusCode)
        self._assert_action_success(response.text)
        self._process_checks(response.text, action='StrategySearch', checks_file=CheckData)
        return response.text

    @logged()
    def GetStrategy(self, User, ExternalStrategyId, ExpectedStatusCode=None, CheckData=None):
        """
        Performs the Web Service API Call [Get] Strategy/{ExternalStrategyId} and checks the response against supplied
        data if supplied
        """
        assertFXBAOnly(self.parameters)
        self.log.info('Get Strategy {strategy}'.format(strategy=ExternalStrategyId))
        response = self._get_strategies_externalStrategyId(external_strategy_id=ExternalStrategyId,
                                                           expected_status_code=ExpectedStatusCode)
        self._assert_action_success(response.text)
        self._process_checks(response.text, action='StrategySearch', checks_file=CheckData)
        return response.text

    @logged()
    def GetStrategyEvents(self, User, ExternalStrategyId, ExpectedStatusCode=None, CheckData=None):
        """
        Performs the Web Service API Call [Get] Strategy/{ExternalStrategyId}/Events and checks the response against
        supplied data if supplied
        """
        assertFXBAOnly(self.parameters)
        self.log.info('Get Strategy Events {strategy}'.format(strategy=ExternalStrategyId))
        response = self._get_strategies_externalStrategyId_events(external_strategy_id=ExternalStrategyId,
                                                                  expected_status_code=ExpectedStatusCode)
        self._assert_action_success(response.text)
        self._process_checks(response.text, action='StrategyEvents', checks_file=CheckData)
        return response.text

    @logged()
    def GetServerStatus(self, User, ExpectedStatusCode=None):
        """
        Get the server status from the response of a ping call
        """
        response = self._ping(expected_status_code=ExpectedStatusCode)
        if response.status_code == int(self.parameters.get_parameter('HTTP_Code_200')):
            if isFXBrokerAffirmationTest(self.parameters):
                lookup = 'responseMessage'
            elif isFXOptionsExerciseTest(self.parameters):
                lookup = 'success'
            else:
                raise AutoAssertionError(getFXService(self.parameters), None,
                                         msg='Unable to determine FX Service for logging in')
            return get_value_from_json(json_repr=response.text, lookup=lookup)
        return False

    @logged()
    def GetStrategies(self, User, Query='', ExpectedStatusCode=None, CheckData=None):
        """
        Performs the Web Service API Call [Get] Strategies and checks the response against the supplied
        data if required
        """
        assertFXBAOnly(self.parameters)
        self.log.info('Get Strategies {query_string}'.format(query_string=Query))
        response = self._get_strategies_query(query_string=Query, expected_status_code=ExpectedStatusCode)
        self._assert_action_success(response.text)
        self._process_checks(response.text, action='StrategySearch', checks_file=CheckData)

        return response.text

    @logged()
    def CheckStrategyStatus(self, User, ExternalStrategyId, Tab, ExpectedStatusCode=None, CheckData=None):
        """
        API Equivalent of checking the required ExternalStrategyId exists in the required Tab in GUI.
        """
        assertFXBAOnly(self.parameters)
        tab_list = ['pending', 'accepted', 'rejected', 'unactioned']
        if Tab.lower() not in tab_list:
            raise AutoAssertionError(Tab, None, msg='value not found in list of supported values. {}'.format(tab_list))

        response_text = self.GetStrategies(User, Query='?affirmationState={tab}'.format(tab=Tab),
                                           ExpectedStatusCode=ExpectedStatusCode, CheckData=None)
        self._assert_action_success(response_text)
        use_index = -1
        deals = get_value_from_json(response_text, 'data')
        for idx, deal in enumerate(deals):
            if deal['externalStrategyId'] == ExternalStrategyId:
                use_index = idx
                break

        if use_index == -1:
            raise AutoAssertionError(ExternalStrategyId, None, msg='ExternalStrategyId not found in returned item list')

        deal_data = {'data': []}
        deal_data['data'].append(get_value_from_json(response_text, 'data/list[{}]'.format(use_index)))
        self._process_checks(get_json_repr(deal_data), action='StrategySearch', checks_file=CheckData)

    @logged()
    def ExportAndCompareStrategies(self, User, Type, AffirmationState, ProductGroup, ExpectedStatusCode=None):
        """
        API equivalent of export-to-excel of deals in GUI
        """
        params = {'affirmationState': AffirmationState,
                  'productGroup': ProductGroup}
        
        actual = self._get_exportstrategy(export_type=Type, affirmation_state=AffirmationState,
                                          product_group=ProductGroup,
                                          expected_status_code=ExpectedStatusCode)
        self.log.info('Response from export strategy={}'.format(actual.text))

        lines = str(actual.text).split('\n')

        actual_filename = populate_csv_file(lines)

        visible_columns = self._get_expected_columnslist(product_group=ProductGroup)

        response = self._get_strategies(params=params, expected_status_code=None)

        strategies = get_value_from_json(response.text, lookup='data')

        data = self._convert_strategy_json_into_csv_format(visible_columns, strategy_input=strategies)

        expected_filename = populate_csv_from_list_of_dicts(data)

        response = CSVCompare(actual_filename, expected_filename)
        
        return response
    
    @logged()
    def SaveBlotterFilter(self, User, FilterName, DealId, ExpectedStatusCode=None):
        """
        Saves the specified blotter filter
        """
        assertFXBAOnly(self.parameters)
        new_filter = self._construct_blotter_filter(FilterName[:15], DealId)
        response = self._insert_blotter_filter(new_filter, expected_status_code=ExpectedStatusCode)
        self._assert_action_success(response.text)
        return response

    @logged()
    def DeleteBlotterFilter(self, User, FilterName, ExpectedStatusCode=None):
        """
        Deletes the specified blotter filter
        """
        assertFXBAOnly(self.parameters)
        response = self._remove_blotter_filter(FilterName[:15], expected_status_code=ExpectedStatusCode)
        self._assert_action_success(response.text)
        return response

    @logged()
    def ConvertData(self, User, Source, Require):
        """

        """
        assertFXBAOnly(self.parameters)
        if Require.lower() == 'mservstrategyid':
            return Source.split('-')[0]

    @logged()
    def SetLEAffirmPreferences(self, User, Service, AlwaysAutoAffirmSEFTrades=True,
                               AlwaysAutoAffirmOffFacilityTrades=True, ExpectedStatusCode=None):
        """
        Sets the required affirm preferences for the specified Legal Entity
        True = AutoAffirm directly addressed trade
        False = Manual Affirmation Required
        """
        assertFXBAOnly(self.parameters)
        return self._set_affirmation_preferences(
            service=Service,
            always_auto_affirm_sef_trades=AlwaysAutoAffirmSEFTrades,
            always_auto_affirm_offfacility_trades=AlwaysAutoAffirmOffFacilityTrades,
            expected_status_code=ExpectedStatusCode)

    @logged()
    def SetAdminAffirmPreferences(self, User, RequestedUser, AutoAffirmSEFTrades, AutoAffirmOffFacilityTrades, TradeType,
                                  ExpectedStatusCode=None):
        """
        Updates the LE configuration in admin as per arguments
        """
        le = 'ReceiverALE' if RequestedUser == 'ReceiverA' else 'ReceiverBLE'

        data_id = self.community.get_property_of_legal_entity(le, 'mservid') + "-D"

        return self._set_admin_id_service(user=User,
                                          mservEntityDataId=data_id,
                                          auto_affirm_sef_trades=AutoAffirmSEFTrades,
                                          auto_affirm_off_facility_trades=AutoAffirmOffFacilityTrades,
                                          trade_type=TradeType)

    @logged()
    def GetTradeSummary(self, User, ExpiryCategory='TODAY', SearchField=None, SearchValue=None, ReturnField=None,
                        ExpectedStatusCode=None):
        """
        Perform the api call [GET] tradesummaries and return specific detail of a trade if required
        """
        response = self._get_trade_tradesummaries(company=self.community.property_of_user(User, 'UserName'),
                                                  expiration_category_in=ExpiryCategory,
                                                  expected_status_code=ExpectedStatusCode)
        self.log.debug(response.text)
        self._assert_action_success(response.text)

        if ReturnField is None:
            return response.text
        else:
            assertIsNotNone(SearchField, msg='If ReturnField is specified then SearchField is mandatory')
            assertIsNotNone(SearchValue, msg='If ReturnField is specified then SearchValue is mandatory')
            trades = get_python_repr(response.text)['trades']
            for trade_ in trades:
                if str(trade_[SearchField]) == str(SearchValue):
                    return trade_[ReturnField]
            raise AutoAssertionError(SearchField, SearchValue, msg='Supplied SearchField not found in trade summary')

    @logged()
    def GetTradeInformation(self, User, TradeId, BranchId=None, CheckData=None, ExpectedStatusCode=None,
                            ReturnField=None, CheckSheetNames=None):
        """
        Equivalent of right clicking a Trade and selecting Trade Information from context menu in UI
        """
        assertFXOEOnly(self.parameters)
        self.log.info('Get Trade Information for {t}'.format(t=TradeId))
        set_data_for_party(self.parameters.get_parameter('__{}'.format(User)), 'trade_id', TradeId)
        executing_username = get_data_from_party(self.parameters.get_parameter('__{}'.format(User)), 'username')
        legalentity_id = get_data_from_party(self.parameters.get_parameter('__{}'.format(User)), 'le_code')
        response = self._get_trade_tradedetails(trade_id=TradeId,
                                                branch_id=BranchId,
                                                executing_usr_id=executing_username,
                                                legal_entity_id=legalentity_id,
                                                expected_status_code=ExpectedStatusCode)
        self._assert_action_success(response.text)
        self.parameters.add_parameter('TradeDetailsResponse', response.text)

        self._process_checks(message=response.text, action='TradeDetailsResponse', checks_file=CheckData)
        self._process_message_checks(message=response.text, response_type='TradeDetailsResponse',
                                     check_file='Determine', check_sheet_names=CheckSheetNames)

        if ReturnField:
            value = get_value_from_json(json_repr=response.text, lookup=ReturnField)
            return value
        return response.text

    @logged()
    def Expiration(self, User, TradeId, Action='Expire', CheckData=None, ExpectedStatusCode=None, Success=True,
                   ErrorMessage=None):
        """
        Perform an expiry event against the supplied Trade Id
        """
        assertFXOEOnly(self.parameters)
        expiration_data = {
            "operation_id": get_guid(),
            "trades": [{
                "trade_id": TradeId,
                "action": Action
            }]
        }
        response = self._post_trade_exerciseexpiry(ex_data=expiration_data, expected_status_code=ExpectedStatusCode)
        self._assert_action_success(response.text, expected=Success)
        self._assert_alert_description(response.text, lookup='alerts/list/description', expected=ErrorMessage)
        if convert_str_to_bool(str(Success)):
            self._process_checks(response.text, action='TradeSummaryResponse', checks_file='Determine')
        self._process_checks(response.text, action='TradeSummaryResponse', checks_file=CheckData)
        return response.text

    @logged()
    def Exercise(self, User, TradeId, Action='Exercise', Partial=None, CheckData=None, ExpectedStatusCode=None):
        """
        Perform an exercise event against the supplied Trade Id
        """
        assertFXOEOnly(self.parameters)

        exercise_data = {
            "operation_id": get_guid(),
            "trades": [{
                "trade_id": TradeId,
                "action": Action
            }]
        }
        if Partial is not None:
            amount = self.GetTradeSummary(User=User, SearchField='id', SearchValue=TradeId, ReturnField='baseCcyAmount')
            exercise_data['trades'][0]['partialAmount'] = (amount / 100.0) * float(Partial)
        response = self._post_trade_exerciseexpiry(ex_data=exercise_data, expected_status_code=ExpectedStatusCode)
        self._assert_action_success(response.text)
        self._process_checks(response.text, action='TradeSummaryResponse', checks_file='Determine')
        self._process_checks(response.text, action='TradeSummaryResponse', checks_file=CheckData)
        return response.text

    @logged()
    def Withdraw(self, User, TradeId, Action='Withdraw', CheckData=None, ExpectedStatusCode=None, Success=True,
                 ErrorMessage=None):
        """
        Perform a withdraw event against the supplied Trade Id
        """
        assertFXOEOnly(self.parameters)
        withdraw_data = {
            "operation_id": get_guid(),
            "trades": [{
                "trade_id": TradeId,
                "action": Action
            }]
        }
        response = self._post_trade_exerciseexpiry(ex_data=withdraw_data, expected_status_code=ExpectedStatusCode)
        self._assert_action_success(response.text, expected=Success)
        self._assert_alert_description(response.text, lookup='alerts/list/description', expected=ErrorMessage)
        if convert_str_to_bool(str(Success)):
            self._process_checks(response.text, action='TradeSummaryResponse', checks_file='Determine')
        self._process_checks(response.text, action='TradeSummaryResponse', checks_file=CheckData)
        return response.text

    @logged()
    def DetermineCutCentre(self, User, CutType='precut'):
        """
        Return the first valid cut centre and time for the required cut
        CutType terminology:
            precut - time now is before cut time for a centre
            pastcut - time now is between cut time and cut window for a cut centre
            closed - time now is after cut window for a cut centre
        """
        def nothing(params):
            return params

        assertFXOEOnly(self.parameters)
        assertInList(CutType.lower(), ['precut', 'closed', 'pastcut'], msg='Supplied CutType not found in list')

        utcNow_dt = datetime.datetime.now(pytz.utc)
        self.log.info('UTC Now: {}'.format(utcNow_dt))

        cut_times = self._get_cuttime(executing_user_id=self.community.property_of_user(User, 'UserName'))
        cut_times = get_python_repr(cut_times.text)['cutTimes']

        # Work out timezone for each centre and add it to cut and roll utc timestamps
        format_ = '%Y-%m-%dT%H:%M:%S.%f'
        listIteratorFn = nothing if CutType.lower() == 'precut' else reversed
        for cut_time in listIteratorFn(cut_times):
            if cut_time['cutName'].startswith('NZWE'):
                continue

            if cut_time['cutName'] == 'USNY 15:00':
                pass

            tz = self._get_timezone_for_centre(cut_time['cutName'])
            tzinfo = pytz.timezone(tz[0])

            cut_time['utcCutTimeTZ'] = datetime.datetime.strptime(cut_time['utcCutTime'], format_).replace(
                tzinfo=tzinfo)
            cut_time['utcRollTimeTZ'] = datetime.datetime.strptime(cut_time['utcRollTime'], format_)

            self.log.debug('{n}[{c}] cut[{ct}] roll[{rt}]'.format(n=cut_time['cutName'],
                                                                  c=cut_time['id'],
                                                                  ct=cut_time['utcCutTimeTZ'],
                                                                  rt=cut_time['utcRollTimeTZ']))

            cut_time['now_dt'] = utcNow_dt.replace(tzinfo=None)
            cut_time['cut_dt'] = cut_time['utcCutTimeTZ'].replace(tzinfo=None)
            cut_time['roll_dt'] = cut_time['utcRollTimeTZ'].replace(tzinfo=None)
            cut_time['cut_type'] = CutType.lower()

            if self._skip_cut_centre(cut_time):
                continue

            if self._is_precut_criteria_met(cut_time):
                return cut_time['cutName']

            if self._is_pastcut_criteria_met(cut_time):
                return cut_time['cutName']

            if self._is_closed_criteria_met(cut_time):
                return cut_time['cutName']

        raise AutoAssertionError(CutType, None, msg='Cannot determine a cut centre from supplied type.')

    @logged()
    def GetCurrenciesForCutCentre(self, User, CutCentre, Product='FXOption'):
        """
        """
        #   Centre  Put:Call:Premium
        currencies = {
            'AUSY': 'AUD:USD:AUD',
            'BRSP': 'USD:BRL:USD',
            'CNBE': 'USD:CNY:USD',
            'EUTA': 'EUR:USD:EUR',
            'GBLO': 'GBP:USD:GBP',
            'HKHK': 'USD:JPY:USD',
            'HUBU': 'EUR:HUF:EUR',
            'ILTA': 'USD:ILS:USD',
            'JPTO': 'JPY:USD:USD',
            'KRSE': 'USD:KRW:USD',
            'NZWE': 'NZD:USD:USD',
            'PLWA': 'EUR:PLN:EUR',
            'RUMO': 'USD:RUB:USD',
            'SGSI': 'USD:SGD:USD',
            'TRIS': 'EUR:TRY:EUR',
            'USNY': 'EUR:USD:EUR',
            'INMU': 'INR:USD:INR',
            'MXMC': 'EUR:USD:EUR',
            'CHZU': 'EUR:CHF:EUR'
        }
        ndo_currencies = {
            'NDO1': 'USD:BRL:USD',
            'NDO2': 'USD:CNY:USD',
            'NDO3': 'USD:INR:USD',
            'NDO4': 'USD:KRW:USD',
            'NDO5': 'USD:RUB:USD',
        }
        if Product == 'FXNDO':
            return ndo_currencies['NDO{}'.format(randint(1,5))]
        else:
            return currencies[CutCentre[:4]]

    @logged()
    def SubmitUnconfirmedDeal(self, User, SubmittingParty, BuyerLE, BuyerDSMatchName, SellerLE, SellerDSMatchName,
                              CustodianLE, CustodianDSMatchName, CheckData=None, ExerciseStyle='European',
                              CutDetails=None, CurrencyDetails=None):
        """
        Updates the xml from parameter DealData in order to submit an Unconfirmed deal via MQ
        """

        assertFXOEOnly(self.parameters)

        trade_xml = self.parameters.get_parameter("DealData")

        message = FXXMLMessage(trade_xml)

        message = self._readdress_trade_message(message, submitting_party=SubmittingParty, buyer_le=BuyerLE,
                                                buyer_dsmatchname=BuyerDSMatchName, seller_le=SellerLE,
                                                seller_dsmatchname=SellerDSMatchName, custodian_le=CustodianLE,
                                                custodian_dsmatchname=CustodianDSMatchName)

        unique_id = message.update_trade_with_unique_id()
        self.parameters.add_parameter('Unconfirmed_UniqueId', unique_id)
        set_data_for_party(self.parameters.get_parameter('__Buyer'), 'trade_ref_nbr', unique_id)
        set_data_for_party(self.parameters.get_parameter('__Buyer'), 'deal_id', unique_id)
        set_data_for_party(self.parameters.get_parameter('__Seller'), 'trade_ref_nbr', unique_id[::-1])
        set_data_for_party(self.parameters.get_parameter('__Seller'), 'deal_id', unique_id)
        # TODO: Remove eventually
        self.parameters.add_parameter('Seller_TradeRefNbr', unique_id[::-1])
        self.parameters.add_parameter('Buyer_TradeRefNbr', unique_id)

        message.set_status('Unconfirmed')

        put_currency, call_currency, premium_currency = message.get_currency_details(currency_details=CurrencyDetails)

        message.set_putcall_details('putamount', message.generate_unique_notional(), put_currency)
        message.set_putcall_details('callamount', message.generate_unique_notional(), call_currency)

        if message.has_node('//fpml:fxOption/fpml:premium'):
            message.set_premium_details(currency=premium_currency)

        message.set_exercise_details(style=ExerciseStyle, cut_details=CutDetails)

        self.log.info('Submitting trade with unique Id: {unique}'.format(unique=unique_id))
        unconfirmed_file = message.write_message_to_file(self.parameters.get_parameter('SubmissionMessages'))
        self.parameters.add_parameter('UnconfirmedTrade', unconfirmed_file)

        self._process_checks_response(unconfirmed_file, CheckData)

        #Perform RestAPI call to send the Request Message
        self._submit_deal_fxoes(message.print_xml())

        return unique_id

    @logged()
    def SubmitAllegedDeal(self, User, DealId='*', SequenceNumber=1, CheckData=None):
        """
        Updates the xml from unconfirmed submission for supplied DealId in order to submit an Alleged deal via MQ
        """
        assertFXOEOnly(self.parameters)

        # Find unconfirmed submission file
        file_pattern = os.path.join(
            self.parameters.get_parameter('SubmissionMessages'),
            '{deal_id}_{sequence_number}_*_confirmationStatus_Unconfirmed.xml'.format(deal_id=DealId,
                                                                                      sequence_number=SequenceNumber))
        match = self._get_files_matching_pattern(file_pattern)[0]
        self.log.info('Using Unconfirmed file: {}'.format(match))

        message = FXXMLMessage(match)

        message.xml_replace('assertedEvent', 'allegedEvent')

        message.set_status('Alleged')

        custodian_le_mservid = message.get_value('//fpml:header/fpml:sendTo')
        message.set_sendTo('CounterpartyID', custodian_le_mservid)

        self.log.info('Submitting trade with unique Id: {unique}'.format(unique=DealId))
        alleged_file = message.write_message_to_file(self.parameters.get_parameter('SubmissionMessages'))
        self.parameters.add_parameter('AllegedTrade', alleged_file)

        self._process_checks_response(alleged_file, CheckData)

        #Perform RestAPI call to send the Request Message
        self._submit_deal_fxoes(message.print_xml())

        return DealId

    @logged()
    def SubmitConfirmedMessagesFromUnconfirmed(self, User, DealId='*', SequenceNumber=1, MatchId=None, CheckData=None):
        """
        Updates the xml from unconfirmed submission for supplied DealId with data from the alleged deal
        in order to submit a confirmed deal via MQ
        """
        assertFXOEOnly(self.parameters)

        match_id = self.SubmitSellerConfirmedMessage(User=User, DealId=DealId, SequenceNumber=SequenceNumber,
                                                     MatchId=MatchId)
        self.SubmitBuyerConfirmedMessage(User=User, DealId=DealId, SequenceNumber=SequenceNumber, MatchId=match_id,
                                         CheckData=CheckData)
        self.parameters.add_parameter('Trade_MatchId', match_id)
        return match_id

    @logged()
    def SubmitSellerConfirmedMessage(self, User, DealId='*', SequenceNumber=1, MatchId=None, CheckData=None):
        """
        Updates the xml from unconfirmed submission for supplied DealId with data from the alleged deal
        in order to submit a confirmed deal via MQ
        """
        assertFXOEOnly(self.parameters)

        confirmed_xml = self.construct_confirmed_deal_message(deal_id=DealId, sequence_number=SequenceNumber,
                                                              match_id=MatchId, party_role='seller')

        match_id = confirmed_xml.get_match_id_from_trade()

        # Save it file
        confirmed_file = confirmed_xml.write_message_to_file(self.parameters.get_parameter('SubmissionMessages'))
        self.parameters.add_parameter('ConfirmedTrade-Seller', confirmed_file)

        self._process_checks_response(confirmed_file, CheckData)

        #Perform RestAPI call to send the Request Message
        self._submit_deal_fxoes(confirmed_xml.print_xml())

        return match_id

    @logged()
    def SubmitBuyerConfirmedMessage(self, User, DealId='*', SequenceNumber=1, MatchId=None, CheckData=None):
        """
        Updates the xml from unconfirmed submission for supplied DealId with data from the alleged deal
        in order to submit a confirmed deal via MQ
        """
        assertFXOEOnly(self.parameters)

        confirmed_xml = self.construct_confirmed_deal_message(deal_id=DealId, sequence_number=SequenceNumber,
                                                              match_id=MatchId, party_role='buyer')

        match_id = confirmed_xml.get_match_id_from_trade()

        # Save it file
        confirmed_file = confirmed_xml.write_message_to_file(self.parameters.get_parameter('SubmissionMessages'))
        self.parameters.add_parameter('ConfirmedTrade-Buyer', confirmed_file)

        self._process_checks_response(confirmed_file, CheckData)

        #Perform RestAPI call to send the Request Message
        self._submit_deal_fxoes(confirmed_xml.print_xml())

        return match_id

    @logged()
    def SubmitUnconfirmedExercise(self, User, TradeRefId, SubmittingParty, BuyerLE=None, BuyerDSMatchName=None,
                                  SellerLE=None, SellerDSMatchName=None, CustodianLE=None, CustodianDSMatchName=None,
                                  CheckData=None, Partial=None, MatchId=None):
        """
        Updates the xml from default Exercise XML in order to submit an unconfirmed Exercise event message via MQ
        """
        assertFXOEOnly(self.parameters)

        exercise_xml = self.construct_unconfirmed_exercise_message(submitting_party=SubmittingParty,
                                                                   buyer_le=BuyerLE,
                                                                   buyer_dsmatchname=BuyerDSMatchName,
                                                                   seller_le=SellerLE,
                                                                   seller_dsmatchname=SellerDSMatchName,
                                                                   custodian_le=CustodianLE,
                                                                   custodian_dsmatchname=CustodianDSMatchName,
                                                                   partial_exercise=Partial,
                                                                   deal_id=TradeRefId)

        exercise_uniqueid = self.parameters.get_parameter('Exercise_UniqueId')
        self.log.info('Submitting trade with unique Id: {unique}'.format(unique=exercise_uniqueid))
        unconfirmed_file = exercise_xml.write_message_to_file(self.parameters.get_parameter('SubmissionMessages'))
        self.parameters.add_parameter('UnconfirmedExercise', unconfirmed_file)

        self._process_checks_response(unconfirmed_file, CheckData)

        self._submit_deal_fxoes(exercise_xml.print_xml())

        return exercise_uniqueid

    @logged()
    def SubmitAllegedExercise(self, User, UnconfirmedExerciseId, SequenceNumber='1', CheckData=None):
        """
        Updates the xml from unconfirmed Exercise XML in order to submit an alleged Exercise event message via MQ
        """
        assertFXOEOnly(self.parameters)

        exercise_xml = self.construct_alleged_event_message(unconfirmed_event_id=UnconfirmedExerciseId,
                                                            sequence_number=SequenceNumber)

        self.log.info('Submitting trade with unique Id: {unique}'.format(unique=UnconfirmedExerciseId))
        alleged_file = exercise_xml.write_message_to_file(self.parameters.get_parameter('SubmissionMessages'))
        self.parameters.add_parameter('AllegedExercise', alleged_file)

        self._process_checks_response(alleged_file, CheckData)

        self._submit_deal_fxoes(exercise_xml.print_xml())

        return UnconfirmedExerciseId


    @logged()
    def SubmitConfirmedExercise(self, User, UnconfirmedExerciseId='*', SequenceNumber=1, CheckData=None):
        """
        Updates the xml from unconfirmed exercise submission for supplied DealId with data from the alleged deal
        in order to submit a confirmed deal via MQ
        """
        assertFXOEOnly(self.parameters)

        match_id = self.SubmitSellerExerciseConfirmedMessage(User=User, UnconfirmedExerciseId=UnconfirmedExerciseId,
                                                             SequenceNumber=SequenceNumber)
        self.SubmitBuyerExerciseConfirmedMessage(User=User, UnconfirmedExerciseId=UnconfirmedExerciseId,
                                                 SequenceNumber=SequenceNumber, CheckData=CheckData)
        return match_id

    @logged()
    def SubmitSellerExerciseConfirmedMessage(self, User, UnconfirmedExerciseId='*', SequenceNumber=1, CheckData=None):
        """
        Updates the xml from exercise unconfirmed submission for supplied DealId with data from the alleged deal
        in order to submit a confirmed deal via MQ
        """
        assertFXOEOnly(self.parameters)

        confirmed_xml = self.construct_confirmed_exercise_message(unconfirmed_event_id=UnconfirmedExerciseId,
                                                                  sequence_number=SequenceNumber, party_role='seller')

        # Save it to file
        self.log.info('Submitting trade with match Id: {match}'.format(match=UnconfirmedExerciseId))
        confirmed_file = confirmed_xml.write_message_to_file(self.parameters.get_parameter('SubmissionMessages'))
        self.parameters.add_parameter('ConfirmedExercise-Seller', confirmed_file)

        self._process_checks_response(confirmed_file, CheckData)

        self._submit_deal_fxoes(confirmed_xml.print_xml())

        return UnconfirmedExerciseId

    @logged()
    def SubmitBuyerExerciseConfirmedMessage(self, User, UnconfirmedExerciseId='*', SequenceNumber=1, CheckData=None):
        """
        Updates the xml from unconfirmed submission for supplied DealId with data from the alleged deal
        in order to submit a confirmed deal via MQ
        """
        assertFXOEOnly(self.parameters)

        confirmed_xml = self.construct_confirmed_exercise_message(unconfirmed_event_id=UnconfirmedExerciseId,
                                                                  sequence_number=SequenceNumber, party_role='buyer')

        # Save it to file
        self.log.info('Submitting trade with match Id: {match}'.format(match=UnconfirmedExerciseId))
        confirmed_file = confirmed_xml.write_message_to_file(self.parameters.get_parameter('SubmissionMessages'))
        self.parameters.add_parameter('ConfirmedExercise-Buyer', confirmed_file)

        self._process_checks_response(confirmed_file, CheckData)

        self._submit_deal_fxoes(confirmed_xml.print_xml())

        return UnconfirmedExerciseId

    @logged()
    def SubmitSellerExerciseMismatchMessage(self, User, UnconfirmedExerciseId='*', SequenceNumber=1, CheckData=None,
                                            Supplement=None):
        """
        Updates the xml from exercise unconfirmed submission for supplied DealId with data from the alleged deal
        in order to submit a mismatch message via MQ
        """
        assertFXOEOnly(self.parameters)

        mismatch_xml = self.construct_mismatch_event_message(unconfirmed_event_id=UnconfirmedExerciseId,
                                                             sequence_number=SequenceNumber, party_role='seller',
                                                             supplement=Supplement)

        # Save it to file
        self.log.info('Submitting trade with match Id: {match}'.format(match=UnconfirmedExerciseId))
        confirmed_file = mismatch_xml.write_message_to_file(self.parameters.get_parameter('SubmissionMessages'))
        self.parameters.add_parameter('MismatchExercise-Seller', confirmed_file)

        self._process_checks_response(confirmed_file, CheckData)

        self._submit_deal_fxoes(mismatch_xml.print_xml())

        return UnconfirmedExerciseId

    @logged()
    def SubmitBuyerExerciseMismatchMessage(self, User, UnconfirmedExerciseId='*', SequenceNumber=1, CheckData=None,
                                           Supplement=None):
        """
        Updates the xml from unconfirmed submission for supplied DealId with data from the alleged deal
        in order to submit a mismatch message via MQ
        """
        assertFXOEOnly(self.parameters)

        mismatch_xml = self.construct_mismatch_event_message(unconfirmed_event_id=UnconfirmedExerciseId,
                                                             sequence_number=SequenceNumber, party_role='buyer',
                                                             supplement=Supplement)

        # Save it to file
        self.log.info('Submitting trade with match Id: {match}'.format(match=UnconfirmedExerciseId))
        confirmed_file = mismatch_xml.write_message_to_file(self.parameters.get_parameter('SubmissionMessages'))
        self.parameters.add_parameter('MismatchExercise-Buyer', confirmed_file)

        self._process_checks_response(confirmed_file, CheckData)

        self._submit_deal_fxoes(mismatch_xml.print_xml())

        return UnconfirmedExerciseId

    @logged()
    def SubmitUnconfirmedExpiry(self, User, TradeRefId, SubmittingParty, MatchId=None, BuyerLE=None,
                                BuyerDSMatchName=None, SellerLE=None, SellerDSMatchName=None,
                                CustodianLE=None, CustodianDSMatchName=None, CheckData=None):
        """
        Updates the xml from default Expiry XML in order to submit an unconfirmed Expiry event message via MQ
        """
        assertFXOEOnly(self.parameters)
        #TODO: Remove MatchId from function parameters
        expiry_xml = self.construct_unconfirmed_expiry_message(submitting_party=SubmittingParty,
                                                               buyer_le=BuyerLE,
                                                               buyer_dsmatchname=BuyerDSMatchName,
                                                               seller_le=SellerLE,
                                                               seller_dsmatchname=SellerDSMatchName,
                                                               custodian_le=CustodianLE,
                                                               custodian_dsmatchname=CustodianDSMatchName)

        expiry_uniqueid = self.parameters.get_parameter('Expiry_UniqueId')
        self.log.info('Submitting trade with unique Id: {unique}'.format(unique=expiry_uniqueid))
        unconfirmed_file = expiry_xml.write_message_to_file(self.parameters.get_parameter('SubmissionMessages'))
        self.parameters.add_parameter('UnconfirmedExpiry', unconfirmed_file)

        self._process_checks_response(unconfirmed_file, CheckData)

        self._submit_deal_fxoes(expiry_xml.print_xml())

        return expiry_uniqueid

    @logged()
    def SubmitAllegedExpiry(self, User, UnconfirmedExpiryId, SequenceNumber='1', CheckData=None):
        """
        Updates the xml from unconfirmed Expiry XML in order to submit an alleged Expiry event message via MQ
        """
        assertFXOEOnly(self.parameters)

        expiry_xml = self.construct_alleged_event_message(unconfirmed_event_id=UnconfirmedExpiryId,
                                                          sequence_number=SequenceNumber)

        self.log.info('Submitting trade with unique Id: {unique}'.format(unique=UnconfirmedExpiryId))
        alleged_file = expiry_xml.write_message_to_file(self.parameters.get_parameter('SubmissionMessages'))
        self.parameters.add_parameter('AllegedExpiry', alleged_file)

        self._process_checks_response(alleged_file, CheckData)

        self._submit_deal_fxoes(expiry_xml.print_xml())

        return UnconfirmedExpiryId

    @logged()
    def SubmitConfirmedExpiry(self, User, UnconfirmedExpiryId='*', SequenceNumber=1, CheckData=None):
        """
        Updates the xml from unconfirmed expiry submission for supplied DealId with data from the alleged deal
        in order to submit a confirmed deal via MQ
        """
        assertFXOEOnly(self.parameters)

        match_id = self.SubmitSellerExpiryConfirmedMessage(User=User, UnconfirmedExpiryId=UnconfirmedExpiryId,
                                                           SequenceNumber=SequenceNumber)
        self.SubmitBuyerExpiryConfirmedMessage(User=User, UnconfirmedExpiryId=UnconfirmedExpiryId,
                                               SequenceNumber=SequenceNumber, CheckData=CheckData)
        return match_id

    @logged()
    def SubmitSellerExpiryConfirmedMessage(self, User, UnconfirmedExpiryId='*', SequenceNumber=1, CheckData=None):
        """
        Updates the xml from expiry unconfirmed submission for supplied DealId with data from the alleged deal
        in order to submit a confirmed deal via MQ
        """
        assertFXOEOnly(self.parameters)

        confirmed_xml = self.construct_confirmed_expiry_message(unconfirmed_event_id=UnconfirmedExpiryId,
                                                                sequence_number=SequenceNumber, party_role='seller')

        # Save it to file
        self.log.info('Submitting trade with match Id: {match}'.format(match=UnconfirmedExpiryId))
        confirmed_file = confirmed_xml.write_message_to_file(self.parameters.get_parameter('SubmissionMessages'))
        self.parameters.add_parameter('ConfirmedExpiry-Seller', confirmed_file)

        self._process_checks_response(confirmed_file, CheckData)

        self._submit_deal_fxoes(confirmed_xml.print_xml())

        return UnconfirmedExpiryId

    @logged()
    def SubmitBuyerExpiryConfirmedMessage(self, User, UnconfirmedExpiryId='*', SequenceNumber=1, CheckData=None):
        """
        Updates the xml from unconfirmed submission for supplied DealId with data from the alleged deal
        in order to submit a confirmed deal via MQ
        File 5.xml
        """
        assertFXOEOnly(self.parameters)

        confirmed_xml = self.construct_confirmed_expiry_message(unconfirmed_event_id=UnconfirmedExpiryId,
                                                                sequence_number=SequenceNumber, party_role='buyer')

        # Save it to file
        self.log.info('Submitting trade with match Id: {match}'.format(match=UnconfirmedExpiryId))
        confirmed_file = confirmed_xml.write_message_to_file(self.parameters.get_parameter('SubmissionMessages'))
        self.parameters.add_parameter('ConfirmedExpiry-Buyer', confirmed_file)

        self._process_checks_response(confirmed_file, CheckData)

        self._submit_deal_fxoes(confirmed_xml.print_xml())

        return UnconfirmedExpiryId

    @logged()
    def SubmitExpiryCancelledMessage(self, User, SendTo, UnconfirmedExpiryId='*', CheckData=None):
        """
        Prepares an Expiry Cancelled XML message and submits it to MQ
        """
        assertFXOEOnly(self.parameters)

        # 1. Use Mismatch message
        cancel_xml = FXXMLMessage(self.parameters.get_parameter('MismatchExercise-Seller'))

        # 2. remove unwanted parts
        expiry_fragment = cancel_xml.get_fragment('optionExpiry', add_tag=True)
        expiry_fragment = '<assertedEvent>{}</assertedEvent>'.format(expiry_fragment)
        cancel_xml.remove_node('//fpml:assertedEvent')
        cancel_xml.remove_node('//fpml:proposedMatch')
        cancel_xml.import_fragment_after('//fpml:status', expiry_fragment)

        # 3. set status
        cancel_xml.set_status('Cancelled')

        # 4 . update creationTimestamp tag with real-time value
        cancel_xml.set_value('//fpml:header/fpml:creationTimestamp', creation_timestamp())

        # 5. submit
        self.log.info('Submitting trade with unique Id: {unique}'.format(unique=UnconfirmedExpiryId))
        cancel_file = cancel_xml.write_message_to_file(self.parameters.get_parameter('SubmissionMessages'))
        self.parameters.add_parameter('ExpiryCancelled', cancel_file)

        self._process_checks_response(cancel_file, CheckData)

        self._submit_deal_fxoes(cancel_xml.print_xml())

        return UnconfirmedExpiryId

    @logged()
    def SubmitExpiryCancelAllegedMessage(self, User, SendTo, UnconfirmedExpiryId='*', CheckData=None):
        """
        Prepares an Expiry Cancel Alleged XML message and submits it to MQ
        """
        assertFXOEOnly(self.parameters)

        # 1. Use Mismatch message
        alleged_xml = FXXMLMessage(self.parameters.get_parameter('MismatchExercise-Seller'))

        # 2. remove unwanted parts
        expiry_fragment = alleged_xml.get_fragment('optionExpiry', add_tag=True)
        expiry_fragment = '<allegedEvent>{}</allegedEvent>'.format(expiry_fragment)
        alleged_xml.remove_node('//fpml:assertedEvent')
        alleged_xml.remove_node('//fpml:proposedMatch')
        alleged_xml.import_fragment_after('//fpml:status', expiry_fragment)

        # 3. set status
        alleged_xml.set_status('Cancel-Alleged')

        # 4. address
        custodian_mserv_id = alleged_xml.get_value('//fpml:sendTo[@messageAddressScheme="OriginatorID"]')
        alleged_xml.set_sendTo('CounterpartyID', custodian_mserv_id)

        # 5 . update creationTimestamp tag with real-time value
        alleged_xml.set_value('//fpml:header/fpml:creationTimestamp', creation_timestamp())

        # 6. submit
        self.log.info('Submitting trade with unique Id: {unique}'.format(unique=UnconfirmedExpiryId))
        alleged_file = alleged_xml.write_message_to_file(self.parameters.get_parameter('SubmissionMessages'))
        self.parameters.add_parameter('ExpiryCancelAlleged', alleged_file)

        self._process_checks_response(alleged_file, CheckData)

        self._submit_deal_fxoes(alleged_xml.print_xml())

        return UnconfirmedExpiryId

    @logged()
    def SubmitExerciseCancelledMessage(self, User, SendTo, UnconfirmedExerciseId='*', CheckData=None):
        """
        Prepares an ExerciseCancelled message and submits it to MQ
        """

        assertFXOEOnly(self.parameters)

        # 1. Use Mismatch message
        cancel_xml = FXXMLMessage(self.parameters.get_parameter('MismatchExercise-Seller'))

        # 2. remove unwanted parts and insert what we need
        exercise_fragment = cancel_xml.get_fragment('optionExercise', add_tag=True)
        exercise_fragment = '<assertedEvent>{}</assertedEvent>'.format(exercise_fragment)
        cancel_xml.remove_node('//fpml:assertedEvent')
        cancel_xml.remove_node('//fpml:proposedMatch')
        cancel_xml.import_fragment_after('//fpml:status', exercise_fragment)

        # 3. set status
        cancel_xml.set_status('Cancelled')

        # 4. address
        #cancel_xml.set_sendTo('OriginatorID', get_data_from_party(self.parameters.get_parameter('__{}'.format(SendTo)),
        #                                                          'le_mservid')))

        # 5 . update creationTimestamp tag with real-time value
        cancel_xml.set_value('//fpml:header/fpml:creationTimestamp', creation_timestamp())

        # 6. submit
        self.log.info('Submitting trade with unique Id: {unique}'.format(unique=UnconfirmedExerciseId))
        cancel_file = cancel_xml.write_message_to_file(self.parameters.get_parameter('SubmissionMessages'))
        self.parameters.add_parameter('ExerciseCancelled', cancel_file)

        self._process_checks_response(cancel_file, CheckData)

        self._submit_deal_fxoes(cancel_xml.print_xml())

        return UnconfirmedExerciseId

    @logged()
    def SubmitExerciseCancelledAllegedMessage(self, User, SendTo, UnconfirmedExerciseId='*', CheckData=None):
        """
        Prepares an ExerciseCancelledAlleged message and submits it to MQ
        """

        assertFXOEOnly(self.parameters)

        # 1. Use Mismatch message
        alleged_xml = FXXMLMessage(self.parameters.get_parameter('MismatchExercise-Seller'))

        # 2. remove unwanted parts
        exercise_fragment = alleged_xml.get_fragment('optionExercise', add_tag=True)
        exercise_fragment = '<allegedEvent>{}</allegedEvent>'.format(exercise_fragment)
        alleged_xml.remove_node('//fpml:assertedEvent')
        alleged_xml.remove_node('//fpml:proposedMatch')
        alleged_xml.import_fragment_after('//fpml:status', exercise_fragment)

        # 3. set status
        alleged_xml.set_status('Cancel-Alleged')

        # 4. address
        custodian_mserv_id = alleged_xml.get_value('//fpml:sendTo[@messageAddressScheme="OriginatorID"]')
        alleged_xml.set_sendTo('CounterpartyID', custodian_mserv_id)

        # 5 . update creationTimestamp tag with real-time value
        alleged_xml.set_value('//fpml:header/fpml:creationTimestamp', creation_timestamp())

        # 6. submit
        self.log.info('Submitting trade with unique Id: {unique}'.format(unique=UnconfirmedExerciseId))
        alleged_file = alleged_xml.write_message_to_file(self.parameters.get_parameter('SubmissionMessages'))
        self.parameters.add_parameter('ExerciseCancelledAlleged', alleged_file)

        self._process_checks_response(alleged_file, CheckData)

        self._submit_deal_fxoes(alleged_xml.print_xml())

        return UnconfirmedExerciseId

    @logged()
    def SubmitDirectBuyerExpiryConfirmedMessage(self, User, ConfirmedExpiryId='*', CheckData=None):
        """
        Constructs an ExpiryConfirmed message from mismatch message and submits it to MQ
        """
        assertFXOEOnly(self.parameters)

        # 1. Use Mismatch message
        confirmed_expiry_xml = FXXMLMessage(self.parameters.get_parameter('MismatchExercise-Seller'))


        # 2. remove unwanted parts and update what's required
        proposed_fragment = confirmed_expiry_xml.get_fragment('proposedMatch')
        proposed_fragment = proposed_fragment.replace('optionExercise', 'optionExpiry')
        proposed_fragment = proposed_fragment.replace('exerciseDate', 'date')
        proposed_fragment = proposed_fragment.replace('exerciseTime', 'time')
        confirmed_expiry_xml.remove_node('//fpml:proposedMatch')

        # Add proposed fragment into xml
        confirmed_expiry_xml.import_fragment_after('//fpml:assertedEvent', proposed_fragment)

        if confirmed_expiry_xml.has_node('//fpml:proposedMatch/fpml:optionExpiry/fpml:fullExercise'):
            confirmed_expiry_xml.remove_node('//fpml:proposedMatch/fpml:optionExpiry/fpml:fullExercise')
        else:
            confirmed_expiry_xml.remove_node('//fpml:proposedMatch/fpml:optionExpiry/fpml:exerciseInNotionalAmount')
            confirmed_expiry_xml.remove_node('//fpml:proposedMatch/fpml:optionExpiry/fpml:outstandingNotionalAmount')

        # 3. set status
        confirmed_expiry_xml.set_status('Confirmed')
        confirmed_expiry_xml.set_value('//fpml:header/fpml:creationTimestamp', creation_timestamp())

        # 4. update expiry specific tags
        date_ = confirmed_expiry_xml.get_value('//fpml:assertedEvent/fpml:optionExpiry/fpml:date')
        confirmed_expiry_xml.set_value('//fpml:proposedMatch/fpml:optionExpiry/fpml:date', date_)

        time_ = confirmed_expiry_xml.get_value('//fpml:assertedEvent/fpml:optionExpiry/fpml:time')
        confirmed_expiry_xml.set_value('//fpml:proposedMatch/fpml:optionExpiry/fpml:time', time_)

        # 5. submit
        self.log.info('Submitting trade with unique Id: {unique}'.format(unique=ConfirmedExpiryId))
        confirmed_expiry_file = confirmed_expiry_xml.write_message_to_file(self.parameters.get_parameter('SubmissionMessages'))
        self.parameters.add_parameter('ConfirmedExpiry', confirmed_expiry_file)

        self._process_checks_response(confirmed_expiry_file, CheckData)

        self._submit_deal_fxoes(confirmed_expiry_xml.print_xml())

        return ConfirmedExpiryId

    @logged()
    def SubmitDirectSellerExpiryConfirmedMessage(self, User, ConfirmedExpiryId='*', CheckData=None):
        """
        Constructs an ExpiryConfirmed message from mismatch message and submits it to MQ
        """
        assertFXOEOnly(self.parameters)

        # 1. Use Mismatch message
        confirmed_expiry_xml = FXXMLMessage(self.parameters.get_parameter('MismatchExercise-Buyer'))


        # 2. remove unwanted parts
        asserted_fragment = confirmed_expiry_xml.get_fragment('assertedEvent')
        asserted_fragment = asserted_fragment.replace('optionExercise', 'optionExpiry')
        asserted_fragment = asserted_fragment.replace('exerciseDate', 'date')
        asserted_fragment = asserted_fragment.replace('exerciseTime', 'time')
        confirmed_expiry_xml.remove_node('//fpml:assertedEvent')

        # Add proposed fragment into xml
        confirmed_expiry_xml.import_fragment_before('//fpml:proposedMatch', asserted_fragment)

        if confirmed_expiry_xml.has_node('//fpml:assertedEvent/fpml:optionExpiry/fpml:fullExercise'):
            confirmed_expiry_xml.remove_node('//fpml:assertedEvent/fpml:optionExpiry/fpml:fullExercise')
        else:
            confirmed_expiry_xml.remove_node('//fpml:assertedEvent/fpml:optionExpiry/fpml:exerciseInNotionalAmount')
            confirmed_expiry_xml.remove_node('//fpml:assertedEvent/fpml:optionExpiry/fpml:outstandingNotionalAmount')

        # 3. set status
        confirmed_expiry_xml.set_status('Confirmed')
        confirmed_expiry_xml.set_value('//fpml:header/fpml:creationTimestamp', creation_timestamp())

        # 4. update expiry specific tags
        date_ = confirmed_expiry_xml.get_value('//fpml:proposedMatch/fpml:optionExpiry/fpml:date')
        confirmed_expiry_xml.set_value('//fpml:assertedEvent/fpml:optionExpiry/fpml:date', date_)

        time_ = confirmed_expiry_xml.get_value('//fpml:proposedMatch/fpml:optionExpiry/fpml:time')
        confirmed_expiry_xml.set_value('//fpml:assertedEvent/fpml:optionExpiry/fpml:time', time_)

        # 5. submit
        self.log.info('Submitting trade with unique Id: {unique}'.format(unique=ConfirmedExpiryId))
        confirmed_expiry_file = confirmed_expiry_xml.write_message_to_file(self.parameters.get_parameter('SubmissionMessages'))
        self.parameters.add_parameter('ConfirmedExpiry', confirmed_expiry_file)

        self._process_checks_response(confirmed_expiry_file, CheckData)

        self._submit_deal_fxoes(confirmed_expiry_xml.print_xml())

        return ConfirmedExpiryId

    @logged()
    def SubmitUnconfirmedTermination(self, User, SubmittingParty, MatchId='*', CheckData=None, Type=None, FeeAmount=None,
                                     FeeCurrency=None):
        """
        Constructs an UnconfirmedTermination message from unconfirmed deal message and submits it to MQ
        """
        assertFXOEOnly(self.parameters)
        party_role = self.parameters.get_parameter('__{}'.format(SubmittingParty))

        # 1. Construct asserted event fragment for termination event
        unconfirmed_termination_xml = self.construct_unconfirmed_termination(party_role=party_role,
                                                                             type=Type,
                                                                             fee_amount=FeeAmount,
                                                                             fee_currency=FeeCurrency)

        # 2. submit
        self.log.info('Submitting unconfirmed termination with match Id: {unique}'.format(unique=MatchId))
        unconfirmed_termination_file = unconfirmed_termination_xml.write_message_to_file(
            self.parameters.get_parameter('SubmissionMessages'))
        self.parameters.add_parameter('UnconfirmedTermination', unconfirmed_termination_file)

        self._process_checks_response(unconfirmed_termination_file, CheckData)

        self._submit_deal_fxoes(unconfirmed_termination_xml.print_xml())

        return MatchId

    @logged()
    def SubmitAllegedTermination(self, User, MatchId='*', CheckData=None, Type=None, FeeAmount=None, FeeCurrency=None):
        """
        Constructs an ExpiryConfirmed message from mismatch message and submits it to MQ
        """
        assertFXOEOnly(self.parameters)
        party_role = self.parameters.get_parameter('__Seller')

        # 1. Construct asserted event fragment for termination event
        alleged_termination_xml = self.construct_unconfirmed_termination(party_role=party_role,
                                                                         type=Type,
                                                                         fee_amount=FeeAmount,
                                                                         fee_currency=FeeCurrency)

        # 2. Make necessary modification to the xml to make it an alleged termination event xml
        sentTo_id = alleged_termination_xml.get_value('//fpml:header/fpml:sendTo')
        alleged_termination_xml.set_sendTo('CounterpartyID', sentTo_id)
        alleged_termination_xml.set_status('Alleged')
        alleged_termination_xml.rename_node('//fpml:assertedEvent', 'allegedEvent')

        # 3. submit
        self.log.info('Submitting alleged termination with match Id: {unique}'.format(unique=MatchId))
        alleged_termination_file = alleged_termination_xml.write_message_to_file(
            self.parameters.get_parameter('SubmissionMessages'))
        self.parameters.add_parameter('AllegedTermination', alleged_termination_file)

        self._process_checks_response(alleged_termination_file, CheckData)

        #self._add_message_to_request_queue(alleged_termination_xml.print_xml())
        self._submit_deal_fxoes(alleged_termination_xml.print_xml())

        return MatchId

    @logged()
    def SubmitCancellation(self, User, DealId='*', CheckData=None):
        """
        Submits cancellation message before confirming of the base trade
        """
        # 1. Use unconfirmed trade message
        cancelled_xml = FXXMLMessage(self.parameters.get_parameter('UnconfirmedTrade'))

        # 2. set status
        cancelled_xml.set_status('Cancelled')

        # 3 . update creationTimestamp tag with real-time value
        cancelled_xml.set_value('//fpml:header/fpml:creationTimestamp', creation_timestamp())

        # 4. Submit message
        self.log.info('Submitting trade with deal Id: {deal}'.format(deal=DealId))
        cancelled_file = cancelled_xml.write_message_to_file(self.parameters.get_parameter('SubmissionMessages'))
        self.parameters.add_parameter('Cancelled', cancelled_file)

        self._process_checks_response(cancelled_file, CheckData)

        self._submit_deal_fxoes(cancelled_xml.print_xml())

        return DealId

    @logged()
    def SubmitCancellationAlleged(self, User, DealId='*', CheckData=None):
        """
        Submits cancellation-alleged message before confirming of the base trade
        """
        # 1. Use cancelled message
        cancel_alleged_xml = FXXMLMessage(self.parameters.get_parameter('Cancelled'))

         # 2. Make necessary modification to the xml to make it an alleged termination event xml
        sentTo_id = cancel_alleged_xml.get_value('//fpml:header/fpml:sendTo')
        cancel_alleged_xml.set_sendTo('CounterpartyID', sentTo_id)
        cancel_alleged_xml.set_status('Cancel-Alleged')
        cancel_alleged_xml.rename_node('//fpml:assertedEvent', 'allegedEvent')

        # 3 . update creationTimestamp tag with real-time value
        cancel_alleged_xml.set_value('//fpml:header/fpml:creationTimestamp', creation_timestamp())

        # 4. Submit message
        self.log.info('Submitting trade with deal Id: {deal}'.format(deal=DealId))
        cancel_alleged_file = cancel_alleged_xml.write_message_to_file(self.parameters.get_parameter('SubmissionMessages'))
        self.parameters.add_parameter('Cancel-Alleged', cancel_alleged_file)

        self._process_checks_response(cancel_alleged_file, CheckData)

        self._submit_deal_fxoes(cancel_alleged_xml.print_xml())

        return DealId

    @logged()
    def SubmitBilateralCancelMessages(self, User, SubmittingParty, DealId):
        """
        Submits Bilateral Cancellation messages
        """

        self.SubmitUnconfirmedBilateralCancelMessage(User=User, SubmittingParty=SubmittingParty, DealId=DealId)
        dealId = self.SubmitAllegedBilateralCancelMessage(User=User, SubmittingParty=SubmittingParty, DealId=DealId)

        return dealId

    @logged()
    def SubmitUnconfirmedBilateralCancelMessage(self, User, SubmittingParty, DealId):
        """
        Constructs Unconfirmed Bilateral Cancel message from Buyer-Confirmed trade and submits it
        """
        # 1. Use confirmed trade message
        unconfirmed_bilateral_cancel_xml = FXXMLMessage(self.parameters.get_parameter('ConfirmedTrade-Buyer'))
        party_info = self.parameters.get_parameter('__{}'.format(SubmittingParty.lower()))

        # 2. Remove unwanted fragments and update
        unconfirmed_bilateral_cancel_xml.remove_node('//fpml:proposedMatch')
        unconfirmed_bilateral_cancel_xml.remove_node('//fpml:assertedEvent/fpml:trade/fpml:fxOption')
        unconfirmed_bilateral_cancel_xml.remove_node('//fpml:assertedEvent/fpml:trade/fpml:calculationAgent')
        unconfirmed_bilateral_cancel_xml.remove_node('//fpml:assertedEvent/fpml:trade/fpml:documentation')
        unconfirmed_bilateral_cancel_xml.remove_node('//fpml:assertedEvent/fpml:trade/fpml:tradeHeader/fpml:partyTradeInformation')
        #unconfirmed_bilateral_cancel_xml.rename_node('//fpml:assertedEvent/fpml:trade/fpml:tradeHeader/fpml:partyTradeIdentifier',
                                                    # 'tradeIdentifier')

        trade_identifier_fragment = unconfirmed_bilateral_cancel_xml.get_fragment('partyTradeIdentifier', add_tag=True)
        unconfirmed_bilateral_cancel_xml.remove_node('//fpml:assertedEvent/fpml:trade/fpml:tradeHeader')
        unconfirmed_bilateral_cancel_xml.rename_node('//fpml:assertedEvent/fpml:trade', 'withdrawal')
        unconfirmed_bilateral_cancel_xml.import_fragment_under('//fpml:withdrawal', trade_identifier_fragment)

        dt = format_datetime(date_=get_todays_datetime())
        effective_date_fragment = '<effectiveDate>{}</effectiveDate>'.format(dt)
        unconfirmed_bilateral_cancel_xml.import_fragment_after('//fpml:partyTradeIdentifier', effective_date_fragment)

        # Add Supplement
        supplement = get_data_from_party(party_info, 'trade_ref_nbr')[:16]
        set_data_for_party(party_info, 'trade_ref_nbr_supplement', supplement)
        supplement_fragment = '<tradeId tradeIdScheme="TradeRefNbrSupplement">{}</tradeId>'.format(supplement)
        unconfirmed_bilateral_cancel_xml.import_fragment_under('//fpml:partyTradeIdentifier', supplement_fragment)

        # 3. set-status of the xml-message
        unconfirmed_bilateral_cancel_xml.set_status('Unconfirmed')
        unconfirmed_bilateral_cancel_xml.set_value('//fpml:header/fpml:creationTimestamp', creation_timestamp())

        # 4. Submit message
        self.log.info('Submitting Unconfirmed-BilateralCancel with deal Id: {deal}'.format(deal=DealId))
        unconfirmed_bilateral_cancel_file = unconfirmed_bilateral_cancel_xml.write_message_to_file(
            self.parameters.get_parameter('SubmissionMessages'))
        self.parameters.add_parameter('UnconfirmedBilateral-Cancel', unconfirmed_bilateral_cancel_file)

        self._submit_deal_fxoes(unconfirmed_bilateral_cancel_xml.print_xml())

        return DealId

    @logged()
    def SubmitAllegedBilateralCancelMessage(self, User, SubmittingParty, DealId):
        """
        Constructs an AllegedBilateralCancelMessage and submits it
        """
        # 1. Use unconfirmed bilateral cancel xml
        alleged_bilateral_cancel_xml = FXXMLMessage(self.parameters.get_parameter('UnconfirmedBilateral-Cancel'))

        # 2. Make necessary modifications in xml to convert it into an AllegedBilateralCancel
        sentTo_id = alleged_bilateral_cancel_xml.get_value('//fpml:header/fpml:sendTo')
        alleged_bilateral_cancel_xml.set_sendTo('CounterpartyID', sentTo_id)
        alleged_bilateral_cancel_xml.rename_node('//fpml:assertedEvent', 'allegedEvent')

        # 3. set-status of the xml
        alleged_bilateral_cancel_xml.set_status('Alleged')
        alleged_bilateral_cancel_xml.set_value('//fpml:header/fpml:creationTimestamp', creation_timestamp())

        # 4. Submit message
        self.log.info('Submitting Alleged-BilateralCancel with deal Id: {deal}'.format(deal=DealId))
        alleged_bilateral_cancel_file = alleged_bilateral_cancel_xml.write_message_to_file(
            self.parameters.get_parameter('SubmissionMessages'))
        self.parameters.add_parameter('AllegedBilateral-Cancel', alleged_bilateral_cancel_file)

        self._submit_deal_fxoes(alleged_bilateral_cancel_xml.print_xml())

        return DealId

    @logged()
    def SubmitBuyerConfirmedBilateralCancel(self, User, MatchId, CheckData=None):
        """
        Uses the unconfirmed UnconfirmedBilateral-Cancel to construct ConfirmedBilateralCancel-Buyer message
        """
        confirmed_xml = self.construct_confirmed_bilateral_cancel_message(match_id=MatchId, party_role='buyer')

        #Save it to a file
        confirmed_file = confirmed_xml.write_message_to_file(self.parameters.get_parameter('SubmissionMessages'))
        self.parameters.add_parameter('ConfirmedBilateralCancel-Buyer', confirmed_file)

        self._process_checks_response(confirmed_file, checks_file=CheckData)

        self._submit_deal_fxoes(confirmed_xml.print_xml())

        return MatchId

    @logged()
    def SubmitSellerConfirmedBilateralCancel(self, User, MatchId, CheckData=None):
        """
        Uses the unconfirmed UnconfirmedBilateral-Cancel to construct ConfirmedBilateralCancel-Buyer message
        """
        confirmed_xml = self.construct_confirmed_bilateral_cancel_message(match_id=MatchId, party_role='seller')

        #Save it to a file
        confirmed_file = confirmed_xml.write_message_to_file(self.parameters.get_parameter('SubmissionMessages'))
        self.parameters.add_parameter('ConfirmedBilateralCancel-Seller', confirmed_file)

        self._process_checks_response(confirmed_file, checks_file=CheckData)

        self._submit_deal_fxoes(confirmed_xml.print_xml())

        return MatchId

    @logged()
    def SubmitBuyerConfirmedTermination(self, User, MatchId=None, CheckData=None):
        """
        Updates the xml from unconfirmed termination for supplied DealId with data from the unconfirmed termination in
        order to submit a confirmed termination via MQ
        """
        assertFXOEOnly(self.parameters)

        confirmed_xml = self.construct_confirmed_termination_message(match_id=MatchId, party_role='buyer')

        # Save it to a file
        confirmed_file = confirmed_xml.write_message_to_file(self.parameters.get_parameter('SubmissionMessages'))
        self.parameters.add_parameter('ConfirmedTermination-Buyer', confirmed_file)

        self._process_checks_response(confirmed_file, CheckData)

        self._submit_deal_fxoes(confirmed_xml.print_xml())

        return MatchId

    @logged()
    def SubmitSellerConfirmedTermination(self, User, MatchId=None, CheckData=None):
        """
        Updates the xml from unconfirmed termination for supplied DealId with data from the unconfirmed termination in
        order to submit a confirmed termination via MQ
        """
        assertFXOEOnly(self.parameters)

        confirmed_xml = self.construct_confirmed_termination_message(match_id=MatchId, party_role='seller')

        # Save it to a file
        confirmed_file = confirmed_xml.write_message_to_file(self.parameters.get_parameter('SubmissionMessages'))
        self.parameters.add_parameter('ConfirmedTermination-Seller', confirmed_file)

        self._process_checks_response(confirmed_file, CheckData)

        self._submit_deal_fxoes(confirmed_xml.print_xml())

        return MatchId

    @logged()
    def SubmitModifyUnconfirmedDeal(self, User, DealId, ExerciseStyle='European', CCYPair=None, ExpirationDate=None,
                                    CutCentre=None, NotionalAmount=None, StrikePrice=None, SettlementDate=None,
                                    CheckData=None):
        """
        Modify the previously submitted unconfirmed trade
        """
        unconfirmed_modify_trade_xml = FXXMLMessage(self.parameters.get_parameter('UnconfirmedTrade'))

        # 1. update xml as per arguments for modifying unconfirmed trade
        unconfirmed_modify_trade_xml.modify_exercise_style(message=unconfirmed_modify_trade_xml,
                                                           exercise_style=ExerciseStyle)

        unconfirmed_modify_trade_xml.modify_currency_pair(message=unconfirmed_modify_trade_xml,
                                                          ccy_pair=CCYPair)

        unconfirmed_modify_trade_xml.modify_expiration_date(message=unconfirmed_modify_trade_xml,
                                                            exp_date=ExpirationDate,
                                                            exercise_style=ExerciseStyle)

        unconfirmed_modify_trade_xml.modify_notional_amount(message=unconfirmed_modify_trade_xml,
                                                            notional_amt=NotionalAmount)

        unconfirmed_modify_trade_xml.modify_strike_price(message=unconfirmed_modify_trade_xml,
                                                         strike_price=StrikePrice)

        unconfirmed_modify_trade_xml.modify_settlement_date(message=unconfirmed_modify_trade_xml,
                                                             settlement_date=SettlementDate)

        # 2. submit
        self.log.info('Submitting trade with unique Id: {unique}'.format(unique=DealId))
        unconfirmed_modify_file = unconfirmed_modify_trade_xml.write_message_to_file(self.parameters.get_parameter('SubmissionMessages'))
        self.parameters.add_parameter('UnconfirmedModifiedTrade', unconfirmed_modify_file)

        self._process_checks_response(unconfirmed_modify_file, CheckData)

        self._submit_deal_fxoes(unconfirmed_modify_trade_xml.print_xml())

        return DealId

    @logged()
    def SubmitModifyAllegedDeal(self, User, DealId='*', SequenceNumber=1, CheckData=None):
        """
        Updates the xml from unconfirmed submission for supplied DealId in order to submit an Alleged deal via MQ
        """
        assertFXOEOnly(self.parameters)

        # Find unconfirmed submission file
        alleged_xml = FXXMLMessage(self.parameters.get_parameter('UnconfirmedModifiedTrade'))

        alleged_xml.xml_replace('assertedEvent', 'allegedEvent')

        alleged_xml.set_status('Alleged')
        alleged_xml.set_value('//fpml:header/fpml:creationTimestamp', creation_timestamp())

        custodian_le_mservid = alleged_xml.get_value('//fpml:header/fpml:sendTo')
        alleged_xml.set_sendTo('CounterpartyID', custodian_le_mservid)

        self.log.info('Submitting trade with unique Id: {unique}'.format(unique=DealId))
        modify_alleged_file = alleged_xml.write_message_to_file(self.parameters.get_parameter('SubmissionMessages'))
        self.parameters.add_parameter('ModifyAllegedTrade', modify_alleged_file)

        self._process_checks_response(modify_alleged_file, CheckData)

        self._submit_deal_fxoes(alleged_xml.print_xml())

        return DealId

    @logged()
    def ModifyTRI(self, User, CheckData=None):
        """
        Fetches the correct message and calls method to submit TRI changed messages
        """
        # 1. Fetch the ConfirmedTrade-Buyer message or YourTRIChanged message
        if self.parameters.parameter_exists('YourTRIChanged'):
            message = FXXMLMessage(self.parameters.get_parameter('YourTRIChanged'))
            message.remove_node('//fpml:assertedEvent/fpml:trade/fpml:tradeHeader/fpml:partyTradeIdentifier/'
            'fpml:tradeId[@tradeIdScheme="OldTradeRefNbr"]')
        else:
            message = FXXMLMessage(self.parameters.get_parameter('ConfirmedTrade-Buyer'))

        # 2. Update message with new unique_id and add the oldTradeRefNbr tag
        oldTradeRefNbr = message.get_value('//fpml:assertedEvent/fpml:trade/fpml:tradeHeader/fpml:partyTradeIdentifier'
                                                  '/fpml:tradeId[@tradeIdScheme="TradeRefNbr"]')

        oldTradeRefNbr_fragment = '<tradeId tradeIdScheme="OldTradeRefNbr">{trade_ref}</tradeId>'.format(trade_ref=oldTradeRefNbr)

        unique_id = message.calculate_unique_id()
        message.set_value('//fpml:assertedEvent/fpml:trade/fpml:tradeHeader/fpml:partyTradeIdentifier/'
                                'fpml:tradeId[@tradeIdScheme="TradeRefNbr"]', unique_id)

        message.import_fragment_under('//fpml:assertedEvent/fpml:trade/fpml:tradeHeader/fpml:partyTradeIdentifier',
                                            oldTradeRefNbr_fragment)
        self.parameters.add_parameter('Modified_UniqueId', unique_id)
        set_data_for_party(self.parameters.get_parameter('__Buyer'), 'trade_ref_nbr', unique_id)

        # 3. call methods to submit "YourTRIChanged' and 'ContraTRIChanged' messages
        yourtrichanged_message = self._submit_your_tri_changed_message(message=message)

        contratrichanged_message = self._submit_contra_tri_changed_message(message=message)

        return unique_id

    @logged()
    def SubmitPBUnconfirmedDeal(self, User, BuyerLE, ParticipantLE, ParticipantDSMatchName, SellerLE,
                                CounterpartyLE, CounterpartyDSMatchName, CutDetails, CurrencyDetails,
                                ExerciseStyle='European', CheckData=None):
        """
        Constructs a PrimeBroker unconfirmed deal amd submits it
        """
        unconfirmed_primebroker = self._construct_unconfirmed_primebroker_trade(buyer_le=BuyerLE,
                                                                                participant_le=ParticipantLE,
                                                                                participant_dsmatch_name=ParticipantDSMatchName,
                                                                                seller_le=SellerLE,
                                                                                counterparty_le=CounterpartyLE,
                                                                                counterparty_dsmatch_name=CounterpartyDSMatchName)
        # Use a new trade_id for the primebroker_unconfirmed deal
        unique_id = unconfirmed_primebroker.update_trade_with_unique_id()
        self.parameters.add_parameter('Unconfirmed_UniqueId', unique_id)

        # Update currencies for put call and remove unwanted tags from xml
        put_currency, call_currency, premium_currency = unconfirmed_primebroker.get_currency_details(currency_details=CurrencyDetails)

        unconfirmed_primebroker.set_putcall_details('putamount', unconfirmed_primebroker.generate_unique_notional(),
                                                    put_currency)
        unconfirmed_primebroker.set_putcall_details('callamount', unconfirmed_primebroker.generate_unique_notional(),
                                                    call_currency)

        unconfirmed_primebroker.set_exercise_details(style=ExerciseStyle, cut_details=CutDetails)
        unconfirmed_primebroker.remove_node("//fpml:calculationAgent")
        unconfirmed_primebroker.remove_node("//fpml:fxOption/fpml:premium")


        # update creationTimestamp and trade date
        unconfirmed_primebroker.set_value('//fpml:assertedEvent/fpml:trade/fpml:tradeHeader/fpml:tradeDate',
                                          format_datetime(date_=get_todays_datetime()))
        unconfirmed_primebroker.set_value('//fpml:header/fpml:creationTimestamp', creation_timestamp())


        # Save it to a file
        self.log.info('Submitting trade with unique Id: {unique}'.format(unique=unique_id))
        unconfirmed_primebroker_file = unconfirmed_primebroker.write_message_to_file(self.parameters.get_parameter('SubmissionMessages'))
        self.parameters.add_parameter('UnconfirmedTrade', unconfirmed_primebroker_file)

        self._process_checks_response(unconfirmed_primebroker_file, checks_file=CheckData)

        self._submit_deal_fxoes(unconfirmed_primebroker.print_xml())

        return unique_id

    @logged()
    def SubmitBuyerConfirmedPBMessage(self, User, DealId='*', SequenceNumber=1, MatchId=None, CheckData=None):
        """
        Updates the xml from unconfirmed submission for supplied DealId with data from the alleged deal
        in order to submit a confirmed deal via MQ
        """
        assertFXOEOnly(self.parameters)

        confirmed_xml = self.construct_confirmed_deal_message(deal_id=DealId, sequence_number=SequenceNumber,
                                                              match_id=MatchId, party_role='buyer')
        confirmed_xml.set_value('//fpml:assertedEvent/fpml:trade/fpml:tradeHeader/fpml:partyTradeIdentifier/'
                                'fpml:tradeId[@tradeIdScheme="TradeRefNbr"]', DealId)

        match_id = confirmed_xml.get_match_id_from_trade()

        # fetch confirmedTimestamp fragment and remove unwanted nodes from xml
        confirmation_timestamp = """<timestamps>
                                    <confirmed>{ts}</confirmed>
                                </timestamps>""".format(ts=creation_timestamp())

        confirmed_xml.remove_node("//fpml:assertedEvent/fpml:trade/fpml:tradeHeader/fpml:partyTradeInformation[1]/fpml:timestamps")
        confirmed_xml.remove_node("//fpml:proposedMatch/fpml:trade/fpml:tradeHeader/fpml:partyTradeInformation[1]/fpml:timestamps")
        confirmed_xml.remove_node("//fpml:assertedEvent/fpml:trade/fpml:tradeHeader/fpml:partyTradeInformation[1]")
        confirmed_xml.remove_node("//fpml:proposedMatch/fpml:trade/fpml:tradeHeader/fpml:partyTradeInformation[1]")

        # insert partyTradeIdentifier fragment, confirmedTimestamp and other necessary tags in xml
        validation_tag = """<to_be_removed>
                                <validation validationScheme="PrimeBrokerAcceptance">Pending</validation>
                            </to_be_removed>"""

        tradeIdentifier_fragment = self._construct_party_trade_identifier_fragment(message=confirmed_xml, utid=DealId)

        confirmed_xml.import_fragment_after("//fpml:assertedEvent/fpml:trade/fpml:tradeHeader/fpml:partyTradeIdentifier",
                                            tradeIdentifier_fragment)
        confirmed_xml.import_fragment_after("//fpml:proposedMatch/fpml:trade/fpml:tradeHeader/fpml:partyTradeIdentifier",
                                            tradeIdentifier_fragment)
        confirmed_xml.import_fragment_under("//fpml:assertedEvent/fpml:trade/fpml:tradeHeader/fpml:partyTradeInformation[1]",
                                            confirmation_timestamp)
        confirmed_xml.import_fragment_under("//fpml:proposedMatch/fpml:trade/fpml:tradeHeader/fpml:partyTradeInformation[2]",
                                            confirmation_timestamp)
        confirmed_xml.import_fragment_after("//fpml:header", validation_tag)

        # remove unnecessary tags
        out = confirmed_xml.print_xml().replace('<to_be_removed>', '')
        out = out.replace('</to_be_removed>', '')
        out = out.replace('<party_placeholder/>', '')
        confirmed_xml.xml = confirmed_xml.load_xml(out)

        # Save it to a file
        confirmed_file = confirmed_xml.write_message_to_file(self.parameters.get_parameter('SubmissionMessages'))
        self.parameters.add_parameter('ConfirmedTrade-Buyer', confirmed_file)

        self._process_checks_response(confirmed_file, checks_file=CheckData)

        self._submit_deal_fxoes(confirmed_xml.print_xml())

        return match_id

    @logged()
    def SubmitSellerConfirmedPBMessage(self, User, DealId='*', SequenceNumber=1, MatchId=None, CheckData=None):
        """
        Updates the xml from ConfirmedTrade-Buyer xml for supplied DealId
        """
        assertFXOEOnly(self.parameters)

        confirmed_xml = FXXMLMessage(self.parameters.get_parameter('ConfirmedTrade-Buyer'))

        # 1. interchange assertedEvent fragment with proposedMatch fragment
        proposed_fragment = confirmed_xml.get_fragment('assertedEvent')
        proposed_fragment = proposed_fragment.replace('assertedEvent', 'proposedMatch')
        asserted_fragment = confirmed_xml.get_fragment('proposedMatch')
        asserted_fragment = asserted_fragment.replace('proposedMatch', 'assertedEvent')

        confirmed_xml.remove_node("//fpml:assertedEvent")
        confirmed_xml.import_fragment_after("//fpml:status", asserted_fragment)

        confirmed_xml.remove_node("//fpml:proposedMatch")
        confirmed_xml.import_fragment_after("//fpml:assertedEvent", proposed_fragment)

        # 2 . update creationTimestamp tag with real-time value
        confirmed_xml.set_value('//fpml:header/fpml:creationTimestamp', creation_timestamp())

        # Save it to a file
        confirmed_file = confirmed_xml.write_message_to_file(self.parameters.get_parameter('SubmissionMessages'))
        self.parameters.add_parameter('ConfirmedTrade-Seller', confirmed_file)

        self._process_checks_response(confirmed_file, checks_file=CheckData)

        self._submit_deal_fxoes(confirmed_xml.print_xml())

        return DealId

    @logged()
    def SubmitParticipantConfirmedMessage(self, User, DealId='*', SequenceNumber=1, MatchId=None, CheckData=None):
        """
        Updates the xml from unconfirmed submission for supplied DealId with data from the alleged deal
        in order to submit a confirmed deal via MQ
        """
        assertFXOEOnly(self.parameters)

        confirmed_xml = FXXMLMessage(self.parameters.get_parameter('ConfirmedTrade-Buyer'))

        # Update the validation_tag to PB_Accepted
        confirmed_xml.set_value("//fpml:validation", 'PB_Accepted')
        confirmed_xml.set_value('//fpml:header/fpml:creationTimestamp', creation_timestamp())

        # Save it to a file
        confirmed_file = confirmed_xml.write_message_to_file(self.parameters.get_parameter('SubmissionMessages'))
        self.parameters.add_parameter('ConfirmedPrimeBrokerTrade-Participant', confirmed_file)

        self._process_checks_response(confirmed_file, checks_file=CheckData)

        self._submit_deal_fxoes(confirmed_xml.print_xml())

        return DealId

    @logged()
    def SubmitCounterpartyConfirmedMessage(self, User, DealId='*', SequenceNumber=1, MatchId=None, CheckData=None):
        """
        Updates the xml from unconfirmed submission for supplied DealId with data from the alleged deal
        in order to submit a confirmed deal via MQ
        """
        assertFXOEOnly(self.parameters)

        confirmed_xml = FXXMLMessage(self.parameters.get_parameter('ConfirmedPrimeBrokerTrade-Participant'))

        # 1. interchange assertedEvent fragment with proposedMatch fragment
        proposed_fragment = confirmed_xml.get_fragment('assertedEvent')
        proposed_fragment = proposed_fragment.replace('assertedEvent', 'proposedMatch')
        asserted_fragment = confirmed_xml.get_fragment('proposedMatch')
        asserted_fragment = asserted_fragment.replace('proposedMatch', 'assertedEvent')

        confirmed_xml.remove_node("//fpml:assertedEvent")
        confirmed_xml.import_fragment_after("//fpml:status", asserted_fragment)

        confirmed_xml.remove_node("//fpml:proposedMatch")
        confirmed_xml.import_fragment_after("//fpml:assertedEvent", proposed_fragment)

        # 2 . update creationTimestamp tag with real-time value
        confirmed_xml.set_value('//fpml:header/fpml:creationTimestamp', creation_timestamp())


        # Save it to a file
        confirmed_file = confirmed_xml.write_message_to_file(self.parameters.get_parameter('SubmissionMessages'))
        self.parameters.add_parameter('ConfirmedPrimeBrokerTrade-Counterparty', confirmed_file)

        self._process_checks_response(confirmed_file, checks_file=CheckData)

        self._submit_deal_fxoes(confirmed_xml.print_xml())

        return DealId

    @logged()
    def CheckResponse(self, User, DealId, Party='*', SequenceNumber='1', MessageType='*', StatusCode='*',
                      CheckData=None, ReturnXPath=None):
        """
        Using the supplied details attempt to find an MQ Response that matches
        """
        return self._find_required_response_message(deal_id=DealId, party=Party, sequence_number=SequenceNumber,
                                                    message_type=MessageType, status_code=StatusCode,
                                                    check_data=CheckData, return_field=ReturnXPath)

    @logged()
    def construct_confirmed_deal_message(self, deal_id, sequence_number, match_id=None, party_role=''):
        """
        Construct a confirmed message for deal from the unconfirmed message for
        either buyer or seller
        """
        assertFXOEOnly(self.parameters)
        assertInList(party_role.lower(), ['buyer', 'seller'], msg='party_role must be a valid value.')

        # Find unconfirmed submission file
        file_pattern = os.path.join(
            self.parameters.get_parameter('SubmissionMessages'),
            '{i}_{s}_*_confirmationStatus_Unconfirmed.xml'.format(i=deal_id,
                                                                  s=sequence_number))
        unconfirmed_match = self._get_files_matching_pattern(file_pattern)[0]
        self.log.info('Using Unconfirmed file: {}'.format(unconfirmed_match))

        deal_xml = FXXMLMessage(unconfirmed_match)
        proposed_fragment = deal_xml.get_fragment('assertedEvent')
        proposed_fragment = proposed_fragment.replace('assertedEvent', 'proposedMatch')

        match_id = deal_xml.generate_match_id(match_id)
        set_data_for_party(self.parameters.get_parameter('__Buyer'), 'match_id', match_id)
        set_data_for_party(self.parameters.get_parameter('__Seller'), 'match_id', match_id)

        # Add proposed fragment into xml
        deal_xml.import_fragment_after('//fpml:assertedEvent', proposed_fragment)

        confirmed_timestamp = creation_timestamp()
        # Work out party info
        if party_role == 'seller':
            # Update assertEvent section with details of Seller
            assertedEvent_party = self.parameters.get_parameter('__Seller')
            confirmed_asserted_fragment = self.construct_confirmed_timestamp_fragment(party_role='Seller',
                                                                                      timestamp=confirmed_timestamp)
            # Update proposedMatch section with details of Buyer
            proposedMatch_party = self.parameters.get_parameter('__Buyer')
            confirmed_proposed_fragment = self.construct_confirmed_timestamp_fragment(party_role='Buyer',
                                                                                      timestamp=confirmed_timestamp)
        else:
            # Update assertEvent section with details of Buyer
            assertedEvent_party = self.parameters.get_parameter('__Buyer')
            confirmed_asserted_fragment = self.construct_confirmed_timestamp_fragment(party_role='Buyer',
                                                                                      timestamp=confirmed_timestamp)
            # Update proposedMatch section with details of Seller
            proposedMatch_party = self.parameters.get_parameter('__Seller')
            confirmed_proposed_fragment = self.construct_confirmed_timestamp_fragment(party_role='Seller',
                                                                                      timestamp=confirmed_timestamp)

        # Now update assertedEvent fragment
        fragments = [['assertedEvent', assertedEvent_party],
                     ['proposedMatch', proposedMatch_party]]
        common_path = 'fpml:trade/fpml:tradeHeader/fpml:partyTradeIdentifier'
        match_fragment = '<tradeId tradeIdScheme="MatchID">{}</tradeId>'.format(match_id)

        for parent_tag, party_info in fragments:
            # Update partyReference
            deal_xml.set_attribute('//fpml:{pt}/{cp}/fpml:partyReference'.format(pt=parent_tag,
                                                                                 cp=common_path),
                                   'href', get_data_from_party(party_info, 'le_mservid'))

            # Update Trade_Ref_Nbr
            deal_xml.set_value('//fpml:{pt}/{cp}/fpml:tradeId[@tradeIdScheme="TradeRefNbr"]'.format(pt=parent_tag,
                                                                                                    cp=common_path),
                               get_data_from_party(party_info, 'trade_ref_nbr'))

            # Insert Match Id
            deal_xml.import_fragment_after('//fpml:{pt}/{cp}/fpml:tradeId[@tradeIdScheme="TradeRefNbr"]'.format(
                pt=parent_tag,
                cp=common_path), match_fragment)

        # Updates message with confirmed timestamp fragment
        deal_xml.import_fragment_after('//fpml:assertedEvent/fpml:trade/fpml:tradeHeader/fpml:partyTradeIdentifier',
                                       confirmed_asserted_fragment)
        deal_xml.import_fragment_after('//fpml:proposedMatch/fpml:trade/fpml:tradeHeader/fpml:partyTradeIdentifier',
                                       confirmed_proposed_fragment)

        # Update creationTimestamp tag with real-time value
        #deal_xml.set_value('//fpml:header/fpml:creationTimestamp', creation_timestamp())

        deal_xml.set_status('Confirmed')
        deal_xml.set_value('//fpml:header/fpml:creationTimestamp', creation_timestamp())

        return deal_xml

    @logged()
    def construct_confirmed_timestamp_fragment(self, party_role, timestamp):
        """
        Constructs confirmed timestamp fragment
        """
        le_mservid = get_data_from_party(self.parameters.get_parameter('__{pr}'.format(pr=party_role)), 'le_mservid')

        fragment = """
             <partyTradeInformation>
                <partyReference href="{le}"/>
                    <timestamps>
                        <confirmed>{ts}</confirmed>
                   </timestamps>
             </partyTradeInformation>""".format(le=le_mservid, ts=timestamp)

        return fragment


    @logged()
    def construct_mismatch_event_message(self, unconfirmed_event_id, sequence_number, party_role='',
                                         status='Mismatched', supplement=None):
        """
        Construct a mismatch message for either an exercise or an expiry event from the unconfirmed message for
        either buyer or seller
        """
        assertFXOEOnly(self.parameters)
        assertInList(party_role.lower(), ['buyer', 'seller'], msg='party_role must be a valid value.')

        optionExercise_party = self.parameters.get_parameter('__Buyer')
        optionExpire_party = self.parameters.get_parameter('__Seller')

        # Determine parent tag for each fragment
        if party_role == 'buyer':
            optionExercise_parent = 'assertedEvent'
            optionExpiry_parent = 'proposedMatch'
        else:
            optionExercise_parent = 'proposedMatch'
            optionExpiry_parent = 'assertedEvent'

        # Find unconfirmed submission file
        file_pattern = os.path.join(
            self.parameters.get_parameter('SubmissionMessages'),
            '{i}_{s}_*_confirmationStatus_Unconfirmed.xml'.format(i=unconfirmed_event_id,
                                                                  s=sequence_number))
        unconfirmed_match = self._get_files_matching_pattern(file_pattern)[0]
        self.log.info('Using Unconfirmed file: {}'.format(unconfirmed_match))

        # Load unconfirmed file into XML object
        event_xml = FXXMLMessage(unconfirmed_match)

        # Get optionExercise fragment from src
        option_exercise_fragment = event_xml.get_fragment('optionExercise')
        option_exercise_fragment = '<{pt}>{fr}</{pt}>'.format(pt=optionExercise_parent, fr=option_exercise_fragment)

        # Construct optionExpire fragment
        option_expiry_fragment = self.construct_optionExpiry_fragment(
            party_id=get_data_from_party(optionExpire_party, 'le_mservid'),
            trade_reference=get_data_from_party(optionExpire_party, 'trade_ref_nbr'),
            match_id=get_data_from_party(optionExpire_party, 'match_id'),
            trade_supplement=get_data_from_party(optionExpire_party, 'trade_ref_nbr_supplement'))
        option_expiry_fragment = '<{pt}>{fr}</{pt}>'.format(pt=optionExpiry_parent, fr=option_expiry_fragment)

        # Remove existing assertedEvent tag
        event_xml.remove_node('//fpml:assertedEvent')

        # Insert fragments according to parent
        if optionExercise_parent == 'assertedEvent':
            event_xml.import_fragment_after('//fpml:status', option_exercise_fragment)
            event_xml.import_fragment_after('//fpml:assertedEvent', option_expiry_fragment)
        else:
            event_xml.import_fragment_after('//fpml:status', option_expiry_fragment)
            event_xml.import_fragment_after('//fpml:assertedEvent', option_exercise_fragment)

        event_xml.set_status(status)
        event_xml.set_value('//fpml:header/fpml:creationTimestamp', creation_timestamp())

        out = event_xml.print_xml().replace('<to_be_removed>', '').replace('</to_be_removed>', '')
        event_xml.xml = event_xml.load_xml(out)

        return event_xml

    @logged()
    def construct_optionExpiry_fragment(self, party_id, trade_reference, match_id, trade_supplement):
        """
        Constructs and returns an optionExercise fragment
        """
        fragment = """
            <optionExpiry>
                {ti}
                <date>{dt}</date>
                <time>{tm}</time>
            </optionExpiry>
        """.format(ti=self.construct_tradeIdentifier_fragment(party_id, trade_reference, match_id, trade_supplement),
                   dt=format_datetime(date_=get_todays_datetime()),
                   tm='00:00:00')
        return fragment

    @logged()
    def construct_tradeIdentifier_fragment(self, party_id, trade_reference, match_id, trade_supplement):
        """
        Constructs and returns the tradeIdentifier fragment
        """
        fragment = """
            <tradeIdentifier>
                <partyReference href="{ph}"/>
                <tradeId tradeIdScheme="TradeRefNbr">{tr}</tradeId>
                <tradeId tradeIdScheme="MatchID">{mi}</tradeId>
                <tradeId tradeIdScheme="TradeRefNbrSupplement">{ts}</tradeId>
            </tradeIdentifier>
        """.format(ph=party_id,
                   tr=trade_reference,
                   mi=match_id,
                   ts=trade_supplement)
        return fragment

    @logged()
    def construct_unconfirmed_exercise_message(self, submitting_party, buyer_le=None, buyer_dsmatchname=None,
                                               seller_le=None, seller_dsmatchname=None,
                                               custodian_le=None, custodian_dsmatchname=None,
                                               partial_exercise=None, deal_id=None):
        """
        Construct an unconfirmed message for either an exercise or an expiry event
        """
        assertFXOEOnly(self.parameters)

        assertIsNotNone(buyer_le, msg='buyer_le must be specified when submitting over MQ.')
        assertIsNotNone(seller_le, msg='seller_le must be specified when submitting over MQ.')
        assertIsNotNone(custodian_le, msg='custodian_le must be specified when submitting over MQ.')
        assertInList(submitting_party.lower(), ['buyer', 'seller'], msg='submitting_party must be buyer or seller')

        event_xml = FXXMLMessage(path_join(self.base_path, 'TradeData', 'FXOE', 'FX Option',
                                           'FXOption_Exercise_Unconfirmed.xml'))

        event_xml = self._readdress_event_message(event_xml, buyer_le=buyer_le, buyer_dsmatchname=buyer_dsmatchname,
                                                  seller_le=seller_le, seller_dsmatchname=seller_dsmatchname,
                                                  custodian_le=custodian_le, custodian_dsmatchname=custodian_dsmatchname)

        party_info = self.parameters.get_parameter('__{}'.format(submitting_party.lower()))

        # Add in a unique value into tag <inReplyTo messageIdScheme="MessageID">
        unique_id = event_xml.update_trade_with_reply_to()
        self.parameters.add_parameter('Exercise_UniqueId', unique_id)

        # Update tags specific to this party
        common_path = '//fpml:assertedEvent/fpml:optionExercise/fpml:tradeIdentifier'

        # Update partyReference
        event_xml.set_attribute('{cp}/fpml:partyReference'.format(cp=common_path), 'href',
                                get_data_from_party(party_info, 'le_mservid'))

        # Update Trade_Ref_Nbr
        event_xml.set_value('{cp}/fpml:tradeId[@tradeIdScheme="TradeRefNbr"]'.format(cp=common_path),
                            get_data_from_party(party_info, 'trade_ref_nbr'))

        # Insert Match Id
        event_xml.set_value('{cp}/fpml:tradeId[@tradeIdScheme="MatchID"]'.format(cp=common_path),
                            get_data_from_party(party_info, 'match_id'))

        # Update Supplement
        try:
            supplement = get_data_from_party(party_info, 'trade_ref_nbr_supplement')
        except AttributeError:
            supplement = get_data_from_party(party_info, 'trade_ref_nbr')[:16]
            set_data_for_party(party_info, 'trade_ref_nbr_supplement', supplement)

        event_xml.set_value('{cp}/fpml:tradeId[@tradeIdScheme="TradeRefNbrSupplement"]'.format(cp=common_path),
                            supplement)

        # Update Exercise tags
        event_xml.set_value('//fpml:optionExercise/fpml:exerciseDate', format_datetime(date_=get_todays_datetime()))
        event_xml.set_value('//fpml:optionExercise/fpml:exerciseTime', format_datetime(date_=get_todays_datetime(),
                                                                                       format_='%H:%M:%S'))

        if partial_exercise:
            # Remove any reference to full
            if event_xml.has_node('//fpml:optionExercise/fpml:fullExercise'):
                event_xml.remove_node('//fpml:optionExercise/fpml:fullExercise')
            partial_fragment = self.construct_partial_exercise_fragment(deal_id=deal_id, sequence_number=1,
                                                                        partial_percentage=partial_exercise)
            event_xml.import_fragment_after('//fpml:optionExercise/fpml:exerciseTime', partial_fragment)

            out = event_xml.print_xml().replace('<to_be_removed>', '').replace('</to_be_removed>', '')
            event_xml.xml = event_xml.load_xml(out)
        else:
            # Remove any reference to partial
            if event_xml.has_node('//fpml:exerciseInNotionalAmount'):
                event_xml.remove_node('//fpml:exerciseInNotionalAmount')
            if event_xml.has_node('//fpml:outstandingNotionalAmount'):
                event_xml.remove_node('//fpml:outstandingNotionalAmount')
            event_xml.set_value('//fpml:optionExercise/fpml:fullExercise', 'true')

        event_xml.set_value('//fpml:header/fpml:creationTimestamp', creation_timestamp())

        return event_xml

    @logged()
    def construct_partial_exercise_fragment(self, deal_id, sequence_number, partial_percentage):
        """
        Constructs and returns the partial exercise fragment
        """
        # Find the unconfirmed trade in order to get necessary details
        file_pattern = os.path.join(
            self.parameters.get_parameter('SubmissionMessages'),
            '{i}_{s}_*_confirmationStatus_Unconfirmed.xml'.format(i=deal_id,
                                                                  s=sequence_number))
        unconfirmed_match = self._get_files_matching_pattern(file_pattern)[0]
        self.log.info('Using Unconfirmed file: {}'.format(unconfirmed_match))

        unconfirmed_xml = FXXMLMessage(unconfirmed_match)
        currency = unconfirmed_xml.get_value('//fpml:putCurrencyAmount/fpml:currency')
        total = float(unconfirmed_xml.get_value('//fpml:putCurrencyAmount/fpml:amount'))

        #  TODO: Formatting of numbers
        partial_amount = (total / 100.0) * float(partial_percentage)
        remaining_amount = total - partial_amount

        fragment = """
            <to_be_removed>
                <exerciseInNotionalAmount>
                    <currency>{ccy}</currency>
                    <amount>{p}</amount>
                </exerciseInNotionalAmount>
                <outstandingNotionalAmount>
                    <currency>{ccy}D</currency>
                    <amount>{r}</amount>
                </outstandingNotionalAmount>
            </to_be_removed>
            """.format(ccy=currency, p=partial_amount, r=remaining_amount)
        return fragment

    @logged()
    def construct_alleged_event_message(self, unconfirmed_event_id, sequence_number):
        """
        Construct an alleged message for either an exercise or an expiry event from the unconfirmed message
        """
        # Find unconfirmed submission file
        file_pattern = os.path.join(
            self.parameters.get_parameter('SubmissionMessages'),
            '{i}_{s}_*_confirmationStatus_Unconfirmed.xml'.format(i=unconfirmed_event_id,
                                                                  s=sequence_number))
        unconfirmed_match = self._get_files_matching_pattern(file_pattern)[0]
        self.log.info('Using Unconfirmed file: {}'.format(unconfirmed_match))

        event_xml = FXXMLMessage(unconfirmed_match)

        sentTo_id = event_xml.get_value('//fpml:header/fpml:sendTo')
        event_xml.set_sendTo('CounterpartyID', sentTo_id)
        event_xml.set_status('Alleged')
        event_xml.rename_node('//fpml:assertedEvent', 'allegedEvent')

        #  update creationTimestamp tag with real-time value
        event_xml.set_value('//fpml:header/fpml:creationTimestamp', creation_timestamp())

        return event_xml

    @logged()
    def construct_unconfirmed_expiry_message(self, submitting_party, buyer_le=None, buyer_dsmatchname=None,
                                             seller_le=None, seller_dsmatchname=None,
                                             custodian_le=None, custodian_dsmatchname=None):
        """
        Construct an unconfirmed message for an expiry event
        """
        assertFXOEOnly(self.parameters)

        assertIsNotNone(buyer_le, msg='buyer_le must be specified when submitting over MQ.')
        assertIsNotNone(seller_le, msg='seller_le must be specified when submitting over MQ.')
        assertIsNotNone(custodian_le, msg='custodian_le must be specified when submitting over MQ.')
        assertInList(submitting_party.lower(), ['buyer', 'seller'], msg='submitting_party must be buyer or seller')

        event_xml = FXXMLMessage(path_join(self.base_path, 'TradeData', 'FXOE', 'FX Option',
                                           'FXOption_Expiry_Unconfirmed.xml'))

        self._readdress_event_message(event_xml, buyer_le=buyer_le, buyer_dsmatchname=buyer_dsmatchname,
                                      seller_le=seller_le, seller_dsmatchname=seller_dsmatchname,
                                      custodian_le=custodian_le, custodian_dsmatchname=custodian_dsmatchname)

        party_info = self.parameters.get_parameter('__{}'.format(submitting_party.lower()))

        # Add in a unique value into tag <inReplyTo messageIdScheme="MessageID">
        unique_id = event_xml.update_trade_with_reply_to()
        self.parameters.add_parameter('Expiry_UniqueId', unique_id)

        # Update tags specific to this party
        common_path = '//fpml:assertedEvent/fpml:optionExpiry/fpml:tradeIdentifier'

        # Update partyReference
        event_xml.set_attribute('{cp}/fpml:partyReference'.format(cp=common_path), 'href',
                                get_data_from_party(party_info, 'le_mservid'))

        # Update Trade_Ref_Nbr
        event_xml.set_value('{cp}/fpml:tradeId[@tradeIdScheme="TradeRefNbr"]'.format(cp=common_path),
                            get_data_from_party(party_info, 'trade_ref_nbr'))

        # Insert Match Id
        event_xml.set_value('{cp}/fpml:tradeId[@tradeIdScheme="MatchID"]'.format(cp=common_path),
                            get_data_from_party(party_info, 'match_id'))

        # Update Supplement
        try:
            supplement = get_data_from_party(party_info, 'trade_ref_nbr_supplement')
        except AttributeError:
            supplement = get_data_from_party(party_info, 'trade_ref_nbr')[:16]
            set_data_for_party(party_info, 'trade_ref_nbr_supplement', supplement)
        event_xml.set_value('{cp}/fpml:tradeId[@tradeIdScheme="TradeRefNbrSupplement"]'.format(cp=common_path),
                            supplement)

        # Update Expiry specific tags
        event_xml.set_value('//fpml:optionExpiry/fpml:date', format_datetime(date_=get_todays_datetime()))
        event_xml.set_value('//fpml:optionExpiry/fpml:time', format_datetime(date_=get_todays_datetime(),
                                                                             format_='%H:%M:%S'))

        #  update creationTimestamp tag with real-time value
        event_xml.set_value('//fpml:header/fpml:creationTimestamp', creation_timestamp())

        return event_xml

    @logged()
    def construct_confirmed_expiry_message(self, unconfirmed_event_id, sequence_number, party_role=''):
        """
        Construct a confirmed message for expiry from the unconfirmed message for
        either buyer or seller
        """
        assertFXOEOnly(self.parameters)
        assertInList(party_role.lower(), ['buyer', 'seller'], msg='party_role must be a valid value.')

        # Find unconfirmed submission file
        file_pattern = os.path.join(
            self.parameters.get_parameter('SubmissionMessages'),
            '{i}_{s}_*_confirmationStatus_Unconfirmed.xml'.format(i=unconfirmed_event_id,
                                                                  s=sequence_number))
        unconfirmed_match = self._get_files_matching_pattern(file_pattern)[0]
        self.log.info('Using Unconfirmed file: {}'.format(unconfirmed_match))

        expiry_xml = FXXMLMessage(unconfirmed_match)

        proposed_fragment = expiry_xml.get_fragment('assertedEvent')
        proposed_fragment = proposed_fragment.replace('assertedEvent', 'proposedMatch')

        # Add proposed fragment into xml
        expiry_xml.import_fragment_after('//fpml:assertedEvent', proposed_fragment)

        # Work out party info
        if party_role == 'seller':
            # Update assertEvent section with details of Seller
            assertedEvent_party = self.parameters.get_parameter('__Seller')
            # Update proposedMatch section with details of Buyer
            proposedMatch_party = self.parameters.get_parameter('__Buyer')
        else:
            # Update assertEvent section with details of Buyer
            assertedEvent_party = self.parameters.get_parameter('__Buyer')
            # Update proposedMatch section with details of Seller
            proposedMatch_party = self.parameters.get_parameter('__Seller')

        # Now update assertedEvent fragment
        fragments = [['assertedEvent', assertedEvent_party],
                     ['proposedMatch', proposedMatch_party]]
        common_path = 'fpml:optionExpiry/fpml:tradeIdentifier'

        for parent_tag, party_info in fragments:
            # Update partyReference
            expiry_xml.set_attribute('//fpml:{pt}/{cp}/fpml:partyReference'.format(
                pt=parent_tag,
                cp=common_path), 'href', get_data_from_party(party_info, 'le_mservid'))

            # Update Trade_Ref_Nbr
            expiry_xml.set_value('//fpml:{pt}/{cp}/fpml:tradeId[@tradeIdScheme="TradeRefNbr"]'.format(
                pt=parent_tag,
                cp=common_path), get_data_from_party(party_info, 'trade_ref_nbr'))

            # Insert Match Id
            expiry_xml.set_value('//fpml:{pt}/{cp}/fpml:tradeId[@tradeIdScheme="MatchID"]'.format(
                pt=parent_tag,
                cp=common_path), get_data_from_party(party_info, 'match_id'))

            # Update Supplement
            try:
                supplement = get_data_from_party(party_info, 'trade_ref_nbr_supplement')
            except AttributeError:
                supplement = get_data_from_party(party_info, 'trade_ref_nbr')[:16]
                set_data_for_party(party_info, 'trade_ref_nbr_supplement', supplement)
            expiry_xml.set_value('//fpml:{pt}/{cp}/fpml:tradeId[@tradeIdScheme="TradeRefNbrSupplement"]'.format(
                pt=parent_tag,
                cp=common_path), supplement)

        expiry_xml.set_status('Confirmed')

        #  update creationTimestamp tag with real-time value
        expiry_xml.set_value('//fpml:header/fpml:creationTimestamp', creation_timestamp())

        return expiry_xml

    @logged()
    def construct_unconfirmed_termination(self, party_role, type, fee_amount, fee_currency):
        """
        Constructs the unconfirmed termination xml from unconfirmed trade message
        """
        assertFXOEOnly(self.parameters)

        # 1. Use Mismatch message
        unconfirmed_termination_xml = FXXMLMessage(self.parameters.get_parameter('unconfirmedtrade'))

        # 2. fetch the parts that are required
        put_currency_fragment = unconfirmed_termination_xml.get_fragment('putCurrencyAmount')
        call_currency_fragment = unconfirmed_termination_xml.get_fragment('callCurrencyAmount')

        # 3. remove unwanted parts from xml
        unconfirmed_termination_xml.remove_node('//fpml:assertedEvent/fpml:trade')

        # 4. format fetched fragments as per requirement
        put_currency_fragment = put_currency_fragment.replace('putCurrencyAmount', 'changeInNotionalAmount')
        call_currency_fragment = call_currency_fragment.replace('callCurrencyAmount', 'changeInNotionalAmount')
        outstanding_put_fragment = put_currency_fragment.replace('changeInNotionalAmount', 'outstandingNotionalAmount')
        outstanding_call_fragment = call_currency_fragment.replace('changeInNotionalAmount',
                                                                   'outstandingNotionalAmount')

        # 3. construct termination fragment
        termination_fragment = self.construct_termination_fragment(party_role=party_role,
                                                                   type=type)

        # 4. Import the fragments in xml
        unconfirmed_termination_xml.import_fragment_under('//fpml:assertedEvent',
                                                          termination_fragment)
        unconfirmed_termination_xml.import_fragment_after('//fpml:assertedEvent/fpml:termination/fpml:effectiveDate',
                                                          put_currency_fragment)
        unconfirmed_termination_xml.import_fragment_after(
            '//fpml:assertedEvent/fpml:termination/fpml:changeInNotionalAmount',
            call_currency_fragment)
        unconfirmed_termination_xml.import_fragment_after(
            '//fpml:assertedEvent/fpml:termination/fpml:changeInNotionalAmount',
            outstanding_put_fragment)
        unconfirmed_termination_xml.import_fragment_after(
            '//fpml:assertedEvent/fpml:termination/fpml:outstandingNotionalAmount',
            outstanding_call_fragment)
        unconfirmed_termination_xml.set_values(
            '//fpml:assertedEvent/fpml:termination/fpml:outstandingNotionalAmount/fpml:amount',
            '0')

        # 5. construct Termination-WithFee fragment
        if type=='TERMWITHFEE':
            termination_with_fee_fragment = self.construct_termination_with_fee_fragment(fee_amount=fee_amount,
                                                                                         fee_currency=fee_currency)
            unconfirmed_termination_xml.import_fragment_after('//fpml:assertedEvent/fpml:termination/fpml:effectiveDate',
                                                              termination_with_fee_fragment)

        # 6. add creation timestamp
        unconfirmed_termination_xml.set_value('//fpml:header/fpml:creationTimestamp', creation_timestamp())

        return unconfirmed_termination_xml

    @logged()
    def construct_termination_fragment(self, party_role, type):
        """
        constructs the termination fragments and returns it
        """
        fragment = """
            <termination>
                {ti}
                <agreementDate>{ad}</agreementDate>
                <effectiveDate>{ed}</effectiveDate>
            </termination>
        """.format(ti=self.construct_tradeIdentifier_fragment(
            party_id=get_data_from_party(party_role, 'le_mservid'),
            trade_reference=get_data_from_party(party_role, 'trade_ref_nbr'),
            match_id=get_data_from_party(party_role, 'match_id'),
            trade_supplement=type),
                   ad=format_datetime(date_=get_todays_datetime()),
                   ed=format_datetime(date_=get_todays_datetime()))

        return fragment

    @logged()
    def construct_termination_with_fee_fragment(self, fee_amount, fee_currency):
        """
        constructs the payment fragment when termination type=WithFee
        """
        fragment = """
            <payment>
                <payerPartyReference href="{payer}"/>
                <receiverPartyReference href="{receiver}"/>
                <paymentAmount>
                    <currency>{fee_cr}</currency>
                    <amount>{fee_amt}</amount>
                </paymentAmount>
                <paymentDate>
                    <unadjustedDate>{dt}</unadjustedDate>
                    <dateAdjustments>
                        <businessDayConvention>NONE</businessDayConvention>
                    </dateAdjustments>
                </paymentDate>
            </payment>
            """.format(payer=get_data_from_party(self.parameters.get_parameter('__buyer'), 'le_mservid'),
                       receiver=get_data_from_party(self.parameters.get_parameter('__seller'), 'le_mservid'),
                       fee_cr=fee_currency,
                       fee_amt=fee_amount,
                       dt=format_datetime(date_=get_todays_datetime()))

        return fragment

    @logged()
    def construct_confirmed_bilateral_cancel_message(self, match_id, party_role):
        """
        Constructs ConfirmedBilateralCancel message from UnconfirmedBilateralCancel
        """

        assertFXOEOnly(self.parameters)
        confirmed_xml = FXXMLMessage(self.parameters.get_parameter('UnconfirmedBilateral-Cancel'))

        # 1. Construct proposed event fragment for bilateral-cancellation event
        proposed_fragment = confirmed_xml.get_fragment('assertedEvent')
        proposed_fragment = proposed_fragment.replace('assertedEvent', 'proposedMatch')

        match_id = confirmed_xml.generate_match_id(match_id)
        set_data_for_party(self.parameters.get_parameter('__Buyer'), 'match_id', match_id)
        set_data_for_party(self.parameters.get_parameter('__Seller'), 'match_id', match_id)

        # Add proposed fragment into xml
        confirmed_xml.import_fragment_after('//fpml:assertedEvent', proposed_fragment)

        # Work out party info
        if party_role == 'seller':
            # Update assertedEvent section with details of Seller
            assertedEvent_party = self.parameters.get_parameter('__Seller')
            # Update proposedMatch section with details of Buyer
            proposedMatch_party = self.parameters.get_parameter('__Buyer')
        else:
            # Update assertedEvent section with details of Buyer
            assertedEvent_party = self.parameters.get_parameter('__Buyer')
            # Update proposedMatch section with details of Seller
            proposedMatch_party = self.parameters.get_parameter('__Seller')

        # Now update assertedEvent fragment
        fragments = [['assertedEvent', assertedEvent_party],
                     ['proposedMatch', proposedMatch_party]]
        common_path = 'fpml:withdrawal/fpml:partyTradeIdentifier'

        for parent_tag, party_info in fragments:
            # Update partyReference
            confirmed_xml.set_attribute('//fpml:{pt}/{cp}/fpml:partyReference'.format(pt=parent_tag,
                                                                                      cp=common_path),
                                        'href', get_data_from_party(party_info, 'le_mservid'))

            # Update Trade_Ref_Nbr
            confirmed_xml.set_value('//fpml:{pt}/{cp}/fpml:tradeId[@tradeIdScheme="TradeRefNbr"]'.format(pt=parent_tag,
                                                                                                         cp=common_path),
                                    get_data_from_party(party_info, 'trade_ref_nbr'))


        # Update creationTimestamp tag with real-time value
        confirmed_xml.set_value('//fpml:header/fpml:creationTimestamp', creation_timestamp())

        confirmed_xml.set_status('Confirmed')
        confirmed_xml.set_value('//fpml:header/fpml:creationTimestamp', creation_timestamp())

        return confirmed_xml

    @logged()
    def construct_confirmed_exercise_message(self, unconfirmed_event_id, sequence_number, party_role=''):
        """
        Construct a confirmed message for exercise from the unconfirmed message for
        either buyer or seller
        """
        assertFXOEOnly(self.parameters)
        assertInList(party_role.lower(), ['buyer', 'seller'], msg='party_role must be a valid value.')

        # Find unconfirmed submission file
        file_pattern = os.path.join(
            self.parameters.get_parameter('SubmissionMessages'),
            '{i}_{s}_*_confirmationStatus_Unconfirmed.xml'.format(i=unconfirmed_event_id,
                                                                  s=sequence_number))
        unconfirmed_match = self._get_files_matching_pattern(file_pattern)[0]
        self.log.info('Using Unconfirmed file: {}'.format(unconfirmed_match))

        exercise_xml = FXXMLMessage(unconfirmed_match)

        proposed_fragment = exercise_xml.get_fragment('assertedEvent')
        proposed_fragment = proposed_fragment.replace('assertedEvent', 'proposedMatch')

        # Add proposed fragment into xml
        exercise_xml.import_fragment_after('//fpml:assertedEvent', proposed_fragment)

        # Work out party info
        if party_role == 'seller':
            # Update assertEvent section with details of Seller
            assertedEvent_party = self.parameters.get_parameter('__Seller')
            # Update proposedMatch section with details of Buyer
            proposedMatch_party = self.parameters.get_parameter('__Buyer')
        else:
            # Update assertEvent section with details of Buyer
            assertedEvent_party = self.parameters.get_parameter('__Buyer')
            # Update proposedMatch section with details of Seller
            proposedMatch_party = self.parameters.get_parameter('__Seller')

        # Now update assertedEvent fragment
        fragments = [['assertedEvent', assertedEvent_party],
                     ['proposedMatch', proposedMatch_party]]
        common_path = 'fpml:optionExercise/fpml:tradeIdentifier'

        for parent_tag, party_info in fragments:
            # Update partyReference
            exercise_xml.set_attribute('//fpml:{pt}/{cp}/fpml:partyReference'.format(
                pt=parent_tag,
                cp=common_path), 'href', get_data_from_party(party_info, 'le_mservid'))

            # Update Trade_Ref_Nbr
            exercise_xml.set_value('//fpml:{pt}/{cp}/fpml:tradeId[@tradeIdScheme="TradeRefNbr"]'.format(
                pt=parent_tag,
                cp=common_path), get_data_from_party(party_info, 'trade_ref_nbr'))

            # Insert Match Id
            exercise_xml.set_value('//fpml:{pt}/{cp}/fpml:tradeId[@tradeIdScheme="MatchID"]'.format(
                pt=parent_tag,
                cp=common_path), get_data_from_party(party_info, 'match_id'))

            # Update Supplement
            try:
                supplement = get_data_from_party(party_info, 'trade_ref_nbr_supplement')
            except AttributeError:
                supplement = get_data_from_party(party_info, 'trade_ref_nbr')[:16]
                set_data_for_party(party_info, 'trade_ref_nbr_supplement', supplement)
            exercise_xml.set_value('//fpml:{pt}/{cp}/fpml:tradeId[@tradeIdScheme="TradeRefNbrSupplement"]'.format(
                pt=parent_tag,
                cp=common_path), supplement)

        exercise_xml.set_status('Confirmed')
        exercise_xml.set_value('//fpml:header/fpml:creationTimestamp', creation_timestamp())

        return exercise_xml

    @logged()
    def construct_confirmed_termination_message(self, match_id, party_role):
        """
        Constructs a ConfirmedTermination message from an UnconfirmedTermination message
        """

        assertFXOEOnly(self.parameters)
        confirmed_xml = FXXMLMessage(self.parameters.get_parameter('UnconfirmedTermination'))

        # 1. Construct asserted event fragment for termination event
        proposed_fragment = confirmed_xml.get_fragment('assertedEvent')
        proposed_fragment = proposed_fragment.replace('assertedEvent', 'proposedMatch')

        match_id = confirmed_xml.generate_match_id(match_id)
        set_data_for_party(self.parameters.get_parameter('__Buyer'), 'match_id', match_id)
        set_data_for_party(self.parameters.get_parameter('__Seller'), 'match_id', match_id)

        # Add proposed fragment into xml
        confirmed_xml.import_fragment_after('//fpml:assertedEvent', proposed_fragment)

        # Work out party info
        if party_role == 'seller':
            # Update assertEvent section with details of Seller
            assertedEvent_party = self.parameters.get_parameter('__Seller')
            # Update proposedMatch section with details of Buyer
            proposedMatch_party = self.parameters.get_parameter('__Buyer')
        else:
            # Update assertEvent section with details of Buyer
            assertedEvent_party = self.parameters.get_parameter('__Buyer')
            # Update proposedMatch section with details of Seller
            proposedMatch_party = self.parameters.get_parameter('__Seller')

        # Now update assertedEvent fragment
        fragments = [['assertedEvent', assertedEvent_party],
                     ['proposedMatch', proposedMatch_party]]
        common_path = 'fpml:termination/fpml:tradeIdentifier'

        for parent_tag, party_info in fragments:
            # Update partyReference
            confirmed_xml.set_attribute('//fpml:{pt}/{cp}/fpml:partyReference'.format(pt=parent_tag,
                                                                                      cp=common_path),
                                        'href', get_data_from_party(party_info, 'le_mservid'))

            # Update Trade_Ref_Nbr
            confirmed_xml.set_value('//fpml:{pt}/{cp}/fpml:tradeId[@tradeIdScheme="TradeRefNbr"]'.format(pt=parent_tag,
                                                                                                         cp=common_path),
                                    get_data_from_party(party_info, 'trade_ref_nbr'))


        # Update creationTimestamp tag with real-time value
        confirmed_xml.set_value('//fpml:header/fpml:creationTimestamp', creation_timestamp())

        confirmed_xml.set_status('Confirmed')

        return confirmed_xml


    def _get_timezone_for_centre(self, centre_code):
        """
        Returns the timezone for the specified centre_code
        """
        if centre_code.startswith('EUTA'):
            return pytz.country_timezones('DE')
        else:
            return pytz.country_timezones(centre_code[:2])


    def _skip_cut_centre(self, cut_time):
        """
        Returns True if specified cut centre should be skipped due to logic failing.
        """
        #if (now_dt > roll_dt) or (now_dt.day != roll_dt.day):
        if cut_time['now_dt'] > cut_time['roll_dt']:
            # Now has gone passed current roll time
            return True
        if cut_time['now_dt'].day != cut_time['roll_dt'].day:
            if cut_time['roll_dt'].hour > 6:
                return True

    def _is_precut_criteria_met(self, cut_time):
        """
        Returns True if the pre-cut criteria is met
        """
        if cut_time['cut_type'] != 'precut':
            return False

        # If now is before the cut time then its a valid pre-cut
        if cut_time['now_dt'] < cut_time['cut_dt']:
            return True
        return False

    def _is_pastcut_criteria_met(self, cut_time):
        """
        Returns True if the pastcut criteria is met
        120 minute window in test. Will be 15 minutes in Prod
        """
        if cut_time['cut_type'] != 'pastcut':
            return False

        boundary_dt = cut_time['cut_dt'] + datetime.timedelta(minutes=120)
        if (cut_time['now_dt'] > cut_time['cut_dt']) and (cut_time['now_dt'] < boundary_dt):
            # If now is within boundary of the cut time
            return True
        return False

    def _is_closed_criteria_met(self, cut_time):
        """
        Returns True if the closed criteria is met
        """
        if cut_time['cut_type'] != 'closed':
            return False

        boundary_dt = cut_time['cut_dt'] + datetime.timedelta(minutes=120)
        if cut_time['now_dt'] > boundary_dt:
            # Now has gone over cut time
            return True
        return False

    @logged()
    def _assert_action_success(self, json_repr, lookup='success', expected=True):
        """
        Assert the success status of response for an action is True
        """
        assertEqual(get_value_from_json(json_repr=json_repr, lookup=lookup), convert_str_to_bool(str(expected)),
                    msg='API success status did not match expected')

    @logged()
    def _assert_alert_description(self, json_repr, expected, lookup='alerts/list/description'):
        """
        Assert the alert description received is the same as expected
        """
        if expected is not None:
            assertRegexMatches(get_value_from_json(json_repr=json_repr, lookup=lookup), expected,
                               msg='Alert descriptions did not match')

    @logged()
    def _assertWebServerUp(self):
        """
        Verifies connection to Web Server
        """
        try:
            response = self._ping(expected_status_code=[200, 400, 401, 404])
            if response.status_code == 200:
                if isFXBrokerAffirmationTest(self.parameters):
                    assertInList(get_value_from_json(json_repr=response.text, lookup='responseMessage'),
                                 ['Server Ping: OK', 'Login Required'])
                if isFXOptionsExerciseTest(self.parameters):
                    assertInList(get_value_from_json(json_repr=response.text, lookup='status'), 'OK')
            elif response.status_code == 401:
                self.log.info('Login required before pinging server')
            else:
                raise AutoAssertionError('Cannot connect to server', response.status_code, response.text)
        except requests.ConnectionError, e:
            raise AutoAssertionError('Cannot connect to server', None, e.message)

    @logged()
    def _ping(self, expected_status_code=None):
        """
        Perform the [Get] api/ping call and return response
        """
        if isFXBrokerAffirmationTest(self.parameters):
            parent_resource = 'fxweb-server'
        elif isFXOptionsExerciseTest(self.parameters):
            parent_resource = 'FXOEService'

        return self._get('{}/api/ping'.format(parent_resource), expected_status_code=expected_status_code)

    @logged()
    def _login(self, username, password, expected_status_code=None):
        """
        Perform the necessary calls for a user to login via Web Service api
        """
        if isFXBrokerAffirmationTest(self.parameters):
            return self._login_broker_affirmations(username, password, expected_status_code)
        elif isFXOptionsExerciseTest(self.parameters):
            return self._login_options_exercise(username, password, expected_status_code)
        else:
            raise AutoAssertionError(getFXService(self.parameters), None,
                                     msg='Unable to determine FX Service for logging in')

    @logged()
    def _login_broker_affirmations(self, username, password, expected_status_code=None):
        """
        Performs the necessary calls for a user to login to Broker Affirmations via REST api call
        """
        # Initial Login Request
        get_headers = {
            'Accept': 'application/json',
            'Accept-Encoding': 'gzip, deflate, sdch',
            'Accept-Language': 'en-US,en;q=0.8'
        }

        response = self._get('fxweb-authentication/api/login',
                             expected_status_code=[self.parameters.get_parameter('HTTP_Code_200'),
                                                   self.parameters.get_parameter('HTTP_Code_404')],
                             headers=get_headers)
        self.cookies = response.cookies

        self.log.info('Submitting username and password')
        # Submit username and password
        request_params = {'j_username': username,
                          'j_password': password}
        security_check_headers = {
            'Accept': 'application/json',
            'Content-Type': 'application/x-www-form-urlencoded',
            'Accept-Encoding': 'gzip, deflate',
            'Accept-Language': 'en-US,en;q=0.8',
        }
        response = self._post('fxweb-authentication/j_security_check', data=request_params,
                              headers=security_check_headers, data_to_json=False)

        self.cookies = response.history[0].cookies
        assertTrue(get_value_from_json(json_repr=response.text, lookup='success'), msg='Login did not succeed')
        response2 = self._get('fxweb-server/api/summary/')
        return response

    @logged()
    def _login_options_exercise(self, username, password, expected_status_code=None):
        """
        Performs the necessary calls for a user to login to Options Exercise via REST api call
        """
        get_headers = {
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
        }
        response = self._get('j_security_check', expected_status_code=expected_status_code, headers=get_headers)
        self.cookies = response.cookies

        self.log.info('Submitting username and password')
        request_params = {'j_username': username,
                          'j_password': password}
        headers = {'Accept': 'application/json',
                   'Cache-Control': 'no-cache',
                   'content-type': 'application/x-www-form-urlencoded'}

        response = self._post('j_security_check', data=request_params, expected_status_code=expected_status_code,
                              headers=headers, data_to_json=False)

        self.log.info(response)
        return response

    @logged()
    def _logout(self, expected_status_code=None):
        """
        Perform the [Get] api/auth/logout call and return response
        """
        if isFXBrokerAffirmationTest(self.parameters):
            parent_resource = 'fxweb-authentication/'
        elif isFXOptionsExerciseTest(self.parameters):
            parent_resource = ''

        return self._get('{}api/auth/logout'.format(parent_resource), expected_status_code=expected_status_code)

    @logged()
    def _get_preferences(self, expected_status_code=requests.codes.ok):
        """
        Perform the [Get] api/preferences call and return response
        """
        return self._get('fxweb-server/api/preferences', expected_status_code=expected_status_code)

    @logged()
    def _get_participants(self, expected_status_code=None):
        """
        Perform the [Get] admin/participants call and return response
        """

        return self._get('fxweb-server/api/admin/participants', expected_status_code=expected_status_code)

    @logged()
    def _post_strategies_search(self, search_criteria, expected_status_code=None):
        """
        Perform the [Post] api/strategies/search call and return response
        """
        return self._post('fxweb-server/api/strategies/search', data=search_criteria, expected_status_code=expected_status_code)

    @logged()
    def _post_strategies_externalStrategyId_affirm(self, external_strategy_id, affirm_data,
                                                  expected_status_code=None):
        """
        Perform the [Post] api/strategies/{externalStrategyId{/affirm call and return response
        """
        if expected_status_code is None:
            expected_status_code = self.parameters.get_parameter('HTTP_Code_201')
        return self._post('fxweb-server/api/strategies/{}/affirm'.format(external_strategy_id), data=affirm_data,
                          expected_status_code=expected_status_code)

    @logged()
    def _get_strategies_externalStrategyId_history(self, external_strategy_id, expected_status_code=None):
        """
        Perform the [Get] api/strategies/{externalStrategyId}/history call and return response
        """
        return self._get('fxweb-server/api/strategies/{}/history'.format(external_strategy_id),
                         expected_status_code=expected_status_code)

    @logged()
    def _get_strategies_externalStrategyId_history_revision(self, external_strategy_id, revision,
                                                           expected_status_code=None):
        """
        Perform the [Get] api/strategies/{externalStrategyId}/history/{revision} call and return response
        """
        return self._get('fxweb-server/api/strategies/{strategyId}/history/{revision}'.format(strategyId=external_strategy_id,
                                                                                 revision=revision),
                         expected_status_code=expected_status_code)

    @logged()
    def _get_strategies_externalStrategyId(self, external_strategy_id, expected_status_code=None):
        """
        Perform the [Get] api/strategies/{externalStrategyId} call and return response
        """
        return self._get('fxweb-server/api/strategies/{strategyId}'.format(strategyId=external_strategy_id),
                         expected_status_code=expected_status_code)

    @logged()
    def _get_strategies_externalStrategyId_events(self, external_strategy_id, expected_status_code=None):
        """
        Perform the [Get] api/strategies/{externalStrategyId}/events call and return response
        """
        return self._get('fxweb-server/api/strategies/{strategyId}/events'.format(strategyId=external_strategy_id),
                         expected_status_code=expected_status_code)

    @logged()
    def _get_strategies_query(self, query_string='', expected_status_code=None):
        """
        Perform the [Get] api/strategies call and return response
        """
        return self._get('fxweb-server/api/strategies/{query_string}'.format(query_string=query_string),
                         expected_status_code=expected_status_code)

    @logged()
    def _get_strategies(self, params, expected_status_code=None):
        """
        Perform the [Get] api/strategies call and return response
        """
        return self._get('fxweb-server/api/strategies', params=params, expected_status_code=expected_status_code)

    @logged()
    def _lookup_request_file(self, deal_id, leg_id, sequence_number, message_id):
        request_file = self.message_record.get_value(deal_id, leg_id, sequence_number, message_id, 'message_src')
        self.log.debug('Using Request file {} for comparisons'.format(request_file))
        assertFileExists(request_file)
        return request_file

    @logged()
    def _get_blotter_filters(self, expected_status_code=None):
        """
        Returns the current blotter filters for a user
        """
        return self._get_preferences_id_service('MarkitSERV.FX.UI', 'TradeBlotter',
                                                expected_status_code=expected_status_code).text

    @logged()
    def _get_preferences_id_service(self, preference_id, preference_service, expected_status_code=None):
        """
        Perform the [Get] preferences/{id}/{service} call and return response
        """
        return self._get('fxweb-server/api/preferences/{pref_id}/{pref_service}'.format(pref_id=preference_id,
                                                                                        pref_service=preference_service),
                         expected_status_code=expected_status_code)

    @logged()
    def _put_preferences_id_service(self, preference_id, preference_service, data, expected_status_code=None):
        """
        Perform the [Get] preferences/{id}/{service} call and return response
        """
        return self._put('fxweb-server/api/preferences/{pref_id}/{pref_service}'.format(pref_id=preference_id,
                                                                           pref_service=preference_service),
                         data=data,
                         expected_status_code=expected_status_code)

    @logged()
    def _construct_blotter_filter(self, filter_name, deal_id):
        """
        Returns the necessary dictionary format for creating a blotter filter
        """
        # TODO: Support other blotter filter criteria
        blotter_filter = \
            {
                'fixedColumns': [],
                'dynamicColumns':
                [
                    'instrument', 'tradeId', 'product', 'dealId', 'executionVenue', 'tradeDate', 'receivedDateTime',
                    'executionSource', 'counterparty', 'we', 'trader', 'ccyPair', 'direction', 'dealtAmt', 'dealtCcy',
                    'rate', 'spot', 'strike', 'fwdPoints', 'volatility', 'counterAmt', 'valueDate', 'expiry',
                    'fixingDate', 'premiumPayer', 'premiumAmount', 'brokerageCcy', 'brokerageAmount', 'premiumCcy',
                    'premiumReceiver', 'premiumPaymentDate', 'exercise', 'start', 'feature1Type', 'expiryTime',
                    'feature2Type', 'feature1Direction', 'feature2Direction', 'feature1Style', 'feature2Style',
                    'feature1TriggerRate', 'feature2TriggerRate', 'payoutStyle', 'affirmationState',
                    'counterpartyAction', 'affirmationType', 'rejectReason', 'noeStatus', 'noeReference', 'usi', 'uti',
                    'repository', 'regulator', 'reportingCounterparty', 'executionTimestamp', 'effectiveDate'
                ],
                'name': filter_name,
                'criteria':
                    {
                        'dealId':
                            {
                                'value': deal_id,
                                'type': 'text'
                            }
                    }
            }
        return blotter_filter

    @logged()
    def _insert_blotter_filter(self, new_filter, expected_status_code=None):
        """
        Inserts the required blotter filter into the existing filter list
        """
        filters = get_python_repr(self._get_blotter_filters())['data']

        filters['columnPreferences'].append(new_filter)

        response = self._put_preferences_id_service('MarkitSERV.FX.UI', 'TradeBlotter', data=filters,
                                                    expected_status_code=expected_status_code)
        return response

    @logged()
    def _remove_blotter_filter(self, filter_name, expected_status_code=None):
        """
        Removes the required blotter filter from existing filter list
        """
        filterFound = False
        filters = get_python_repr(self._get_blotter_filters())['data']

        for single_filter in list(filters['columnPreferences']):
            if single_filter['name'] == filter_name:
                filters['columnPreferences'].remove(single_filter)
                filterFound = True
                break

        if not filterFound:
            raise AutoAssertionError(filter_name, None, msg='Filter {} not found in existing filters'.format(filter_name))

        response = self._put_preferences_id_service('MarkitSERV.FX.UI', 'TradeBlotter', data=filters,
                                                    expected_status_code=expected_status_code)
        return response
    
    @logged()
    def _set_affirmation_preferences(self, service='Affirmation', always_auto_affirm_sef_trades='True',
                                     always_auto_affirm_offfacility_trades='True', expected_status_code=None):
        """
        Gets current affirm preferences, updates them then submits them to server
        """
        entity_data = get_python_repr(self._get_preferences_id_service('MarkitSERV.FX.UI', service).text)
        entity_data = dict((str(key), value) for key, value in entity_data['data'].iteritems())
        
        self.log.info('Entity_Data={}'.format(entity_data))
        
        entity_data['alwaysAutoAffirmSEFTrades'] = convert_str_to_bool(always_auto_affirm_sef_trades)
        entity_data['alwaysAutoAffirmOffFacilityTrades'] = convert_str_to_bool(always_auto_affirm_offfacility_trades)
        
        return self._put_preferences_id_service('MarkitSERV.FX.UI', service, data=entity_data,
                                                expected_status_code=expected_status_code)

    @logged()
    def _get_trade_tradedetails(self, trade_id, branch_id, executing_usr_id, legal_entity_id, operation_id=None,
                                expected_status_code=None):
        """
        Returns the response from api call [GET] api/trade/tradeDetails
        """
        if operation_id is None:
            operation_id = str(get_guid())
        params = {'trade_id': trade_id,
                  'branch_id': branch_id,
                  'executing_usr_id': executing_usr_id,
                  'operation_id': operation_id,
                  'legal_entity_id': legal_entity_id}
        return self._get('api/trade/tradeDetails', params=params, expected_status_code=expected_status_code)

    @logged()
    def _get_cuttime(self, executing_user_id, operation_id=None, expiration_category_in='TODAY',
                     expected_status_code=None):
        """
        Returns the response from api call [GET] api/cuttime
        """
        if operation_id is None:
            operation_id = str(get_guid())
        params = {'executing_usr_id': executing_user_id,
                  'expiration_category_in': expiration_category_in,
                  'operation_id': operation_id}
        response = self._get('api/cuttime', params=params, expected_status_code=expected_status_code)
        self._assert_action_success(response.text)
        return response

    @logged()
    def _get_trade_tradesummaries(self, company, operation_id=None, expiration_category_in='TODAY',
                                  start='0', limit='10000', expected_status_code=None):
        """
        Returns the response from api call [GET] api/trade/tradeSummaries
        """
        if operation_id is None:
            operation_id = str(get_guid())
        params = {'operation_id': operation_id,
                  'start': start,
                  'limit': limit,
                  'company': company,
                  'expiration_category_in': expiration_category_in}
        return self._get('api/trade/tradeSummaries', params=params, expected_status_code=expected_status_code)

    @logged()
    def _post_trade_exerciseexpiry(self, ex_data, expected_status_code=None):
        """
        Returns the response from api call [POST] api/trade/exerciseExpiry
        """
        return self._post('api/trade/exerciseExpiry', data=ex_data, expected_status_code=expected_status_code)

    @logged()
    def _get_exportstrategy(self, export_type, affirmation_state, product_group, expected_status_code=None):
        """
        Returns the API call [GET] export\list\{type}
        """
        params = {'affirmationState': affirmation_state,
                  'productGroup': product_group}
        
        headers = {'Accept': 'text/plain'}
        response = self._get('fxweb-server/api/export/list/{type}'.format(type=export_type),
                             params=params,
                             headers=headers,
                             expected_status_code=expected_status_code)

        return response
    
    @logged()
    def _get_expected_columnslist(self, product_group, service='Affirmation'):
        """
        Returns the API call [GET] api\preferences\'MarkitSERV.FX.UI'\T
         """
        all_columns = get_python_repr(self._get_preferences_id_service('MarkitSERV.FX.UI', service).text)

        for column_preference in all_columns['data']['columnPreferences']:
            if column_preference['colFor'] == product_group:
                result = column_preference['dynamicColumns'] + column_preference['fixedColumns']
                return [str(x) for x in result]
        return []
            
    @logged()
    def _convert_strategy_json_into_csv_format(self, visible_columns, strategy_input):
        """
        Given an object returned a json response, this mapping function will be used to lookup various important info
        Saves the JSON response into a CSV file using the mapping from def_strategy_map()
        """
        #   [Blotter Column Name,  JSON Path,                                         CSV Header Name,      Format]
        mapping = [
            ['dealId',            'deal/list/dealId',                                 'DealId',              None],
            ['ccyPair',           'deal/list/leg/list[{l}]/ccyPair',                  'Ccy Pair',            None],
            ['dealtAmt',          'deal/list/leg/list[{l}]/dealtCcyAmount',           'Dealt Amt',           None],
            ['dealtCcy',          'deal/list/leg/list[{l}]/dealtCcy',                 'Dealt Ccy',           None],
            ['strike',            'deal/list/leg/list[{l}]/strikeRate',               'Strike',              None],
            ['direction',         'deal/list/leg/list[{l}]/dealtAction',              'Direction',           None],
            ['counterAmt',        'deal/list/leg/list[{l}]/counterCcyAmount',         'Counter Amt',         None],
            ['spot',              'deal/list/leg/list[{l}]/spotRate',                 'Spot',                None],
            ['valueDate',         'deal/list/leg/list[{l}]/valueDate',                'Value Date',          'Date'],
            ['volatility',        'deal/list/leg/list[{l}]/volatility',               'Volatility',          None],
            ['tradeDate',         'deal/list/leg/list[{l}]/tradeDate',                'Trade Date',          'Date'],
            ['counterparty',      'deal/list/leg/list[{l}]/counterpartyName',         'Counterparty',        None],
            ['we',                'deal/list/leg/list[{l}]/dealerName',               'Our Entity',          None],
            ['product',           'deal/list/productType',                            'Product',             None],
            ['expiry',            'deal/list/leg/list[{l}]/expiryDate',               'Expiry',              'Date'],
            ['status',            'deal/list/leg/list[{l}]/action',                   'Status',              None],
            ['brokerageAmount',   'deal/list/leg/list[{l}]/brokerageAmount',          'Brokerage',           None],
            ['brokerageCcy',      'deal/list/leg/list[{l}]/brokerageCurrency',        'Brokerage CCY',       None],
            ['trader',            'deal/list/leg/list[{l}]/traderName',               'Trader',              None],
            ['exercise',          'deal/list/leg/list[{l}]/exerciseStyle',            'Exercise',            None],
            ['premiumPayer',      'deal/list/leg/list[{l}]/premiumPayerName',         'Premium Payer',       None],
            ['premiumAmount',     'deal/list/leg/list[{l}]/premiumAmount',            'Premium',             None],
            ['premiumCcy',        'deal/list/leg/list[{l}]/premiumCcy',               'Premium Ccy',         None],
            ['fixingDate',        'deal/list/leg/list[{l}]/cashSettlementFixingDate', 'Fixing Date',         'Date'],
            ['actionedBy',        'deal/list/leg/list[{l}]/actionedBy',               'Actioned By',         None],
            ['actionedDateTime',  'affirmationStateTimeStamp',                        'Actioned Timestamp',  'DateTime'],
            ['feature1Type',      'deal/list/leg/list[{l}]/feature1Type',             'Feature1 Type',       None],
            ['feature2Type',      'deal/list/leg/list[{l}]/feature2Type',             'Feature2 Type',       None],
            ['feature1Direction', 'deal/list/leg/list[{l}]/feature1Direction',        'Feature1 Direction',  None],
            ['feature2Direction', 'deal/list/leg/list[{l}]/feature2Direction',        'Feature2 Direction',  None],
            ['feature1Style',     'deal/list/leg/list[{l}]/feature1Style',            'Feature1 Style',      None],
            ['feature2Style',     'deal/list/leg/list[{l}]/feature2Style',            'Feature2 Style',      None],
            ['product',           'deal/list/leg/list[{l}]/instrumentType',           'Instrument',          None],
            ['noeStatus',         'deal/list/leg/list[{l}]/noeStatus',                'NoE Status',          None],
            ['noeReference',      'deal/list/leg/list[{l}]/noeReference',             'NoE Reference',       None],
            ['fwdPoints',         'deal/list/leg/list[{l}]/forwardPoints',            'Fwd Points',          None],
            ['rate',              'deal/list/leg/list[{l}]/rate',                     'Rate',                None],
            ['affirmationType',   'affirmationType',                                  'Affirmation Type',    None],
            ['actionedBy',        'affirmationUserName',                              'Actioned By',         None],
            ['counterpartyAction','counterpartyAction',                               'Counterparty Action', None]
        ]

        extras = [
            ['',                    'deal/list/leg/list[{l}]/arrangingBrokerName',      'Execution Venue',    None]
        ]

        results = []
        deal_index = -1
        for deal in strategy_input:
            deal_index += 1
            number_legs = get_value_from_json(get_json_repr(strategy_input),
                                              lookup='list[{}]/totalLegs'.format(deal_index))

            json_repr = get_json_repr(deal)
            for legs in xrange(0, number_legs):
                _leg = {}
                self.log.info('Leg {} of the trade'.format(legs))
                for blotter_column, json_path, csv_header, data_format in extras:
                    json_path = json_path.format(l=legs)
                    _leg[csv_header] = str(get_value_from_json(json_repr, json_path))

                # Loop through the visible columns
                for required_column in visible_columns:
                    # Loop through the mapping to find data for required column
                    for blotter_column, json_path, csv_header, data_format in mapping:
                        json_path = json_path.format(l=legs)
                        if required_column == blotter_column:
                            self.log.debug('Processing mapping: {bc}, {jp}, {ch}'.format(bc=blotter_column,
                                                                                         jp=json_path,
                                                                                         ch=csv_header))
                            _leg[csv_header] = self._format_value_for_csv(json_repr, json_path, data_format)
                results.append(_leg)

        self.log.info('Appended deal list={}'.format(results))

        return results

    @logged()
    def _format_value_for_csv(self, json_repr, json_path, data_format):
        """
        Format values for expected csv file as per the format specified in the mapping dicitonary
        """
        # Lookup up value from json
        value = str(get_value_from_json(json_repr, json_path))
        if value == '<<FIELD_VALUE_BLANK>>':
            # Field value is blank so just return an empty string
            return ''
        if data_format is None:
            # No formatting needed
            return value
        elif data_format.lower() == 'datetime':
            # Format as date and time
            value = datetime.datetime.strptime(value, '%Y-%m-%dT%H:%M:%S.%fZ')
            value = value.strftime(format='%d-%b-%Y %H:%M:%S.%f')[:24]
            return value
        elif data_format.lower() == 'date':
            # Format as date only
            value = datetime.datetime.strptime(value, '%Y-%m-%d')
            value = value.strftime(format='%d-%b-%Y')
            return value
        else:
            raise AutoAssertionError(data_format, None, msg='Unknown value for data format.')


    @logged()
    def _process_checks(self, message, action, checks_file=None):
        """

        """
        message_checks = MessageChecks(message,
                                       message_type='JSON',
                                       checks_file=checks_file,
                                       parameters=self.parameters,
                                       community=self.community,
                                       message_record=self.message_record,
                                       action=action)

    @logged()
    def _get_admin_id_service(self, user, mservEntityDataId, expected_status_code=None):
        """
        Perform the [Get] /entities/{mservEntityId}/data call and return response
        """
        get_headers = {
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8'
        }

        username = self.community.get_property_of_user(user, 'UserName')
        password = self.community.get_property_of_user(user, 'Password')

        request_params = {'username': username,
                          'password': password}

        response = self._get('fxweb-admin/api/entities/data/{data_id}'.format(data_id=mservEntityDataId),
                             params=request_params,
                             expected_status_code=expected_status_code,
                             headers=get_headers)
        return response.text

    @logged()
    def _set_admin_id_service(self, user, mservEntityDataId, auto_affirm_sef_trades, auto_affirm_off_facility_trades,
                              trade_type, expected_status_code=None):
        """
        Performs the [PUT] /entities/{mservEntityId}/data call for setting admin preferences
        """
        exclude = ['lastUpdatedDateTime', 'mservId', 'affirmPreferences', 'lastUpdatedBy', 'actions', 'createdBy',
                   'adminElementType', 'noeDealPreferences', 'noePreferences', 'createdDateTime']
        dict_ = {}

        response = self._get_admin_id_service(user=user, mservEntityDataId=mservEntityDataId)

        post_response = get_value_from_json(json_repr=response, lookup='data/list[0]')
        self.log.info('AffirmPreferencesConfig={}'.format(post_response))

        for key in post_response:
            value = post_response[key]
            if str(key) not in exclude:
                if str(key) == 'revision':
                    dict_[str(key)] = int(value)
                elif value == False:
                    dict_[str(key)] = 'false'
                elif value == True:
                    dict_[str(key)] = 'true'
                else:
                    dict_[str(key)] = str(value)

        dict_["affirmPreferences"] = [{"tradeType": "Auto",
                                       "sourceType": "SEF",
                                       "value": "{}".format(auto_affirm_sef_trades)},
                                      {"tradeType": "Auto",
                                       "sourceType": "OffFacility",
                                       "value": "{}".format(auto_affirm_off_facility_trades)}]

        dict_["noeDealPreferences"] = [{"sendModifyTrade": "true",
                                        "dealType": "FXNONDELIVERABLESWAP",
                                        "sendNewTrade": "true",
                                        "sendCancelTrade": "true"}]

        dict_["noePreferences"] = [ {
                                        "instrument": "FXVANILLAOPTION",
                                        "sendNewTrade": "true",
                                        "sendModifyTrade": "true",
                                        "sendCancelTrade": "true"
                                    },
                                    {
                                        "instrument": "FXFORWARD",
                                        "sendNewTrade": "true",
                                        "sendModifyTrade": "true",
                                        "sendCancelTrade": "true"
                                    },
                                    {
                                        "instrument": "FXDIGITALOPTION",
                                        "sendNewTrade": "true",
                                        "sendModifyTrade": "true",
                                        "sendCancelTrade": "true"
                                    },
                                    {
                                        "instrument": "FXNDBARRIEROPTION",
                                        "sendNewTrade": "true",
                                        "sendModifyTrade": "true",
                                        "sendCancelTrade": "true"
                                    },
                                    {
                                        "instrument": "FXNDF",
                                        "sendNewTrade": "true",
                                        "sendModifyTrade": "true",
                                        "sendCancelTrade": "true"
                                    },
                                    {
                                        "instrument": "FXNDVANILLAOPTION",
                                        "sendNewTrade": "true",
                                        "sendModifyTrade": "true",
                                        "sendCancelTrade": "true"
                                    },
                                    {
                                        "instrument": "FXBARRIEROPTION",
                                        "sendNewTrade": "true",
                                        "sendModifyTrade": "true",
                                        "sendCancelTrade": "true"
                                    },
                                    {
                                        "instrument": "FXSPOT",
                                        "sendNewTrade": "true",
                                        "sendModifyTrade": "true",
                                        "sendCancelTrade": "true"
                                    }]

        dict_["mservEntityDataId"] = "{}".format(mservEntityDataId)

        self.log.info('Put_JSON={}'.format(dict_))

        return self._put('fxweb-admin/api/entities/data/{data_id}'.format(data_id=mservEntityDataId), data=dict_)

    @logged()
    def _process_message_checks(self, message, response_type, check_file=None, check_sheet_names=None):
        """
        Perform message checks extracted from worksheet
        """
        if check_sheet_names is not None:
            MessageChecking(message=message,
                            check_file=check_file,
                            parameters=self.parameters,
                            community=self.community,
                            response_type=response_type,
                            check_sheet_names=check_sheet_names)

    @logged()
    def _submit_deal_fxoes(self, message, expected_status_code=204):
        """
        Submits the xml to the FXOE Service
        """
        request_headers = {'content-type': 'application/xml'}
        response = self._post('api/test/fpml/custodian', headers=request_headers, data=message, suppress_response=True,
                              data_to_json=False, expected_status_code=expected_status_code)

        return response

    @logged()
    def _construct_unconfirmed_primebroker_trade(self, buyer_le, participant_le, participant_dsmatch_name,
                                                 seller_le, counterparty_le, counterparty_dsmatch_name):
        """
        """
        unconfirmed_primebroker = FXXMLMessage(self.parameters.get_parameter("UnconfirmedTrade"))

        unconfirmed_primebroker = self._insert_primebroker_party_details(message=unconfirmed_primebroker,
                                                                        participant_le=participant_le,
                                                                        participant_dsmatch_name=participant_dsmatch_name,
                                                                        counterparty_le=counterparty_le,
                                                                        counterparty_dsmatch_name=counterparty_dsmatch_name)

        message_fragment = self._construct_unconfirmed_primebroker_fragments(buyer_le=buyer_le,
                                                                            participant_le=participant_le,
                                                                            seller_le=seller_le,
                                                                            counterparty_le=counterparty_le)

        unconfirmed_primebroker.import_fragment_after("//fpml:assertedEvent/fpml:trade/fpml:tradeHeader/"
                                                      "fpml:partyTradeIdentifier", '<party_placeholder/>')

        message_fragment = '<to_be_removed>{}</to_be_removed>'.format(message_fragment)

        unconfirmed_primebroker.import_fragment_after("//fpml:assertedEvent/fpml:trade/fpml:tradeHeader/fpml:party_placeholder",
                                                      message_fragment)
        # remove unnecessary tags
        out = unconfirmed_primebroker.print_xml().replace('<to_be_removed>', '')
        out = out.replace('</to_be_removed>', '')
        out = out.replace('<party_placeholder/>', '')
        unconfirmed_primebroker.xml = unconfirmed_primebroker.load_xml(out)

        return unconfirmed_primebroker

    @logged()
    def _insert_primebroker_party_details(self, message, participant_le, participant_dsmatch_name, counterparty_le,
                                          counterparty_dsmatch_name):
        """
        """
        message.import_fragment_after('//fpml:party[2]', '<party_placeholder/>')

        # add participant primebroker info to party fragment
        participant_ds_match_id = self.community.get_property_of_legal_entity(participant_le, 'DSMatchId')
        participant_ds_match_name = self.community.get_property_of_participant(participant_dsmatch_name, 'LongPartName')
        party_fragment = """
            <party id="{id}">
                <partyId partyIdScheme="MarkitSERV">{id}</partyId>
                <partyName>{name}</partyName>
            </party>""".format(id=participant_ds_match_id, name=participant_ds_match_name)

        participant = self.parameters.get_parameter('__Buyer')
        set_data_for_party(participant, 'participant_le_name', participant_ds_match_name)
        set_data_for_party(participant, 'participant_le_mservid', participant_ds_match_id)
        set_data_for_party(participant, 'participant_le_code',
                           self.community.get_property_of_legal_entity(participant_le, 'MS Entity ID'))

        # add counterparty primebroker info to party fragment
        counterparty_ds_match_id = self.community.get_property_of_legal_entity(counterparty_le, 'DSMatchId')
        counterparty_ds_match_name = self.community.get_property_of_participant(counterparty_dsmatch_name, 'LongPartName')
        party_fragment += """
            <party id="{id}">
                <partyId partyIdScheme="MarkitSERV">{id}</partyId>
                <partyName>{name}</partyName>
            </party>""".format(id=counterparty_ds_match_id, name=counterparty_ds_match_name)
        counterparty = self.parameters.get_parameter('__Seller')
        set_data_for_party(counterparty, 'counterparty_le_name', counterparty_ds_match_name)
        set_data_for_party(counterparty, 'counterparty_le_mservid', counterparty_ds_match_id)
        set_data_for_party(counterparty, 'counterparty_le_code', self.community.get_property_of_legal_entity(counterparty_le, 'MS Entity ID'))

        # insert party fragment
        party_fragment = '<to_be_removed>{}</to_be_removed>'.format(party_fragment)
        message.import_fragment_after('//fpml:confirmationStatus/fpml:party_placeholder', party_fragment)

        # remove unnecessary tags
        out = message.print_xml().replace('<to_be_removed>', '')
        out = out.replace('</to_be_removed>', '')
        out = out.replace('<party_placeholder/>', '')
        message.xml = message.load_xml(out)

        return message

    @logged()
    def _construct_unconfirmed_primebroker_fragments(self, buyer_le, participant_le, seller_le, counterparty_le):
        """
        """
        fragment = """
            <partyTradeInformation>
                <partyReference href="{buyer_ds_match_id}"/>
                <relatedParty>
                    <partyReference href="{participant_pb}"/>
                    <role partyRoleScheme="http://www.fpml.org/coding-scheme/party-role">PrimeBroker</role>
                </relatedParty>
            </partyTradeInformation>
            <partyTradeInformation>
                <partyReference href="{seller_ds_match_id}"/>
                <relatedParty>
                    <partyReference href="{counterparty_pb}"/>
                    <role partyRoleScheme="http://www.fpml.org/coding-scheme/party-role">PrimeBroker</role>
                </relatedParty>
            </partyTradeInformation>""".format(
            buyer_ds_match_id=self.community.get_property_of_legal_entity(buyer_le, 'DSMatchId'),
            participant_pb=self.community.get_property_of_legal_entity(participant_le, 'DSMatchId'),
            seller_ds_match_id=self.community.get_property_of_legal_entity(seller_le, 'DSMatchId'),
            counterparty_pb=self.community.get_property_of_legal_entity(counterparty_le, 'DSMatchId'))

        return fragment

    @logged()
    def _construct_party_trade_identifier_fragment(self, message, utid):
        """
        """
        fragment = """
            <partyTradeIdentifier>
                <issuer issuerIdScheme="http://www.fpml.org/coding-scheme/external/issuer-identifier">MARKITSERV</issuer>
                <tradeId tradeIdScheme="http://www.fpml.org/coding-scheme/external/unique-transaction-identifier">{utid}</tradeId>
            </partyTradeIdentifier>""".format(utid=utid)

        return fragment

    @logged()
    def _readdress_trade_message(self, message, submitting_party, buyer_le, buyer_dsmatchname, seller_le,
                                 seller_dsmatchname, custodian_le, custodian_dsmatchname):
        """
        Update the Unconfirmed message with specific party information
        """
        assertIsNotNone(buyer_le, msg='buyer_le must be specified when submitting over MQ.')
        assertIsNotNone(seller_le, msg='seller_le must be specified when submitting over MQ.')
        assertIsNotNone(custodian_le, msg='custodian_le must be specified when submitting over MQ.')
        assertInList(submitting_party.lower(), ['buyer', 'seller'], msg='submitting_party must be buyer or seller')

        message = self._insert_party_details(message, buyer_le, buyer_dsmatchname, seller_le, seller_dsmatchname,
                                             custodian_le, custodian_dsmatchname)

        # Currently premium directions are set as
        # premium_payer = dealer
        # premium_receiver = buyside

        buyer_party = self.parameters.get_parameter('__Buyer')
        seller_party = self.parameters.get_parameter('__Seller')

        # insert calculation agent party reference fragment
        calculationAgentPartyReference_fragment = """
            <calculationAgent>
                <calculationAgentPartyReference href="{id1}"/>
                <calculationAgentPartyReference href="{id2}"/>
            </calculationAgent>
        """.format(id1=get_data_from_party(buyer_party, 'le_mservid'),
                   id2=get_data_from_party(seller_party, 'le_mservid'))
        message.remove_node('//fpml:calculationAgent')
        message.import_fragment_after('//fpml:trade/fpml:fxOption', calculationAgentPartyReference_fragment)

        # insert premium fragment
        if message.has_node('//fpml:fxOption/fpml:premium'):
            premium_party_fragment = """
                <to_be_removed>
                    <payerPartyReference href="{payer_id}"/>
                    <receiverPartyReference href="{receiver_id}"/>
                </to_be_removed>
            """.format(payer_id=get_data_from_party(seller_party, 'le_mservid'),
                       receiver_id=get_data_from_party(buyer_party, 'le_mservid'))
            message.remove_node('//fpml:premium/fpml:payerPartyReference')
            message.remove_node('//fpml:premium/fpml:receiverPartyReference')
            message.import_fragment_before('//fpml:fxOption/fpml:premium/fpml:paymentDate', premium_party_fragment)

        # insert buyer/seller fragment
        buyer_seller_fragment = """
            <to_be_removed>
                <buyerPartyReference href="{buyer}"/>
                <sellerPartyReference href="{seller}"/>
            </to_be_removed>
        """.format(buyer=get_data_from_party(buyer_party, 'le_mservid'),
                   seller=get_data_from_party(seller_party, 'le_mservid'))
        message.remove_node('//fpml:fxOption/fpml:buyerPartyReference')
        message.remove_node('//fpml:fxOption/fpml:sellerPartyReference')
        message.import_fragment_after('//fpml:fxOption/fpml:productType', buyer_seller_fragment)

        # TODO: Remove if all pass
        #self.parameters.add_parameter('Buyer_LE', buyer_le_mservid)
        #self.parameters.add_parameter('Seller_LE', seller_le_mservid)

        # additional tags which require changing
        custodian_ds_match_id = self.community.get_property_of_legal_entity(custodian_le, 'DSMatchId')
        message.set_sendTo('OriginatorID', custodian_ds_match_id)

        # update for submitting party
        message.set_attribute('//fpml:tradeHeader/fpml:partyTradeIdentifier/fpml:partyReference', 'href',
                              get_data_from_party(self.parameters.get_parameter('__{}'.format(submitting_party)),
                                                  'le_mservid'))

        # remove unnecessary tags
        out = message.print_xml().replace('<to_be_removed>', '')
        out = out.replace('</to_be_removed>', '')
        message.xml = message.load_xml(out)

        return message

    @logged()
    def _readdress_event_message(self, message, buyer_le, buyer_dsmatchname, seller_le, seller_dsmatchname, custodian_le,
                                 custodian_dsmatchname):
        """
        Update the Exercise/Expiry message with specific party information
        """
        message = self._insert_party_details(message, buyer_le, buyer_dsmatchname, seller_le, seller_dsmatchname,
                                             custodian_le, custodian_dsmatchname)

        # additional tags which require changing
        custodian_ds_match_id = self.community.get_property_of_legal_entity(custodian_le, 'DSMatchId')
        message.set_sendTo('OriginatorID', custodian_ds_match_id)
        # TODO: Remove if all pass
        #message.set_attribute('//fpml:{p}/fpml:tradeIdentifier/fpml:partyReference'.format(p=message.get_trade_type()),
        #                      'href', buyer_le_mservid)
        return message

    @logged()
    def _insert_party_details(self, message, buyer_le, buyer_dsmatchname, seller_le, seller_dsmatchname, custodian_le,
                              custodian_dsmatchname):
        """

        """
        # Remove existing nodes prior to updates
        message.import_fragment_before('//fpml:party[1]', '<party_placeholder/>')
        message.remove_node('//fpml:party')

        # add buyer info to party fragment
        buyer_ds_match_id = self.community.get_property_of_legal_entity(buyer_le, 'DSMatchId')
        buyer_ds_match_name = self.community.get_property_of_participant(buyer_dsmatchname, 'LongPartName')
        party_fragment = """
            <party id="{id}">
                <partyId partyIdScheme="MarkitSERV">{id}</partyId>
                <partyName>{name}</partyName>
            </party>
        """.format(id=buyer_ds_match_id, name=buyer_ds_match_name)
        buyer_party = self.parameters.get_parameter('__Buyer')
        set_data_for_party(buyer_party, 'le_name', buyer_ds_match_name)
        set_data_for_party(buyer_party, 'le_mservid', buyer_ds_match_id)
        set_data_for_party(buyer_party, 'le_code', self.community.get_property_of_legal_entity(buyer_le, 'MS Entity ID'))

        # add seller info to party fragment
        seller_ds_match_id = self.community.get_property_of_legal_entity(seller_le, 'DSMatchId')
        seller_ds_match_name = self.community.get_property_of_participant(seller_dsmatchname, 'LongPartName')
        party_fragment += """
            <party id="{id}">
                <partyId partyIdScheme="MarkitSERV">{id}</partyId>
                <partyName>{name}</partyName>
            </party>
        """.format(id=seller_ds_match_id, name=seller_ds_match_name)
        seller_party = self.parameters.get_parameter('__Seller')
        set_data_for_party(seller_party, 'le_name', seller_ds_match_name)
        set_data_for_party(seller_party, 'le_mservid', seller_ds_match_id)
        set_data_for_party(seller_party, 'le_code', self.community.get_property_of_legal_entity(seller_le, 'MS Entity ID'))

        # add custodian info to party fragment
        custodian_ds_match_id = self.community.get_property_of_legal_entity(custodian_le, 'DSMatchId')
        custodian_ds_match_name = self.community.get_property_of_participant(custodian_dsmatchname, 'LongPartName')
        party_fragment += """
            <party id="{id}">
                <partyId partyIdScheme="MarkitSERV">{id}</partyId>
                <partyName>{name}</partyName>
            </party>
        """.format(id=custodian_ds_match_id, name=custodian_ds_match_name)

        # insert party fragment
        party_fragment = '<to_be_removed>{}</to_be_removed>'.format(party_fragment)
        message.import_fragment_after('//fpml:confirmationStatus/fpml:party_placeholder', party_fragment)

        # remove unnecessary tags
        out = message.print_xml().replace('<to_be_removed>', '')
        out = out.replace('</to_be_removed>', '')
        out = out.replace('<party_placeholder/>', '')
        message.xml = message.load_xml(out)
        return message

    @logged()
    def _get_files_matching_pattern(self, pattern, raise_not_found=True):
        """
        Returns list of files matching specified pattern
        """
        matches = glob.glob(pattern)
        if raise_not_found and not matches:
            raise Exception('No files found matching filename: {}'.format(pattern))
        return matches

    @logged()
    def _submit_your_tri_changed_message(self, message):
        """
        """

        # 1. Update trade status
        message.set_status('YourTRIChanged')
        message.set_value('//fpml:header/fpml:creationTimestamp', creation_timestamp())

        # 2. Save message to file and submit
        tri_changed_file = message.write_message_to_file(self.parameters.get_parameter('SubmissionMessages'))
        self.parameters.add_parameter('YourTRIChanged', tri_changed_file)

        self._submit_deal_fxoes(message.print_xml())

        return message

    @logged()
    def _submit_contra_tri_changed_message(self, message):
        """
        """
        # 1. Update trade status
        message.set_status('ContraTRIChanged')
        message.set_value('//fpml:header/fpml:creationTimestamp', creation_timestamp())

        # 2. Update tags
        sentTo_id = message.get_value('//fpml:header/fpml:sendTo')
        message.set_sendTo('CounterpartyID', sentTo_id)

        # 3. Save message to file and submit
        contra_tri_changed_file = message.write_message_to_file(self.parameters.get_parameter('SubmissionMessages'))
        self.parameters.add_parameter('ContraTRIChanged', contra_tri_changed_file)

        self._submit_deal_fxoes(message.print_xml())

        return message

    @logged()
    def _find_required_response_message(self, deal_id, party='*', sequence_number='1', message_type='*',
                                        status_code='*', check_data=None, raise_not_found=True, return_field=None):
        """
        Looks in MQResponseMessages for any messages matching specified criteria.
        If a match is found then it is inserted into the MessageRecord dict and
        its contents is checked against the original request message.
        """
        # Trigger a download of all messages
        #self._get_all_messages()
        if self.read_db:
            xml = self.read_db.get_response_message(deal_id, message_type)
            if xml:
                dir_ = self.parameters.get_parameter('DatabaseResponseMessages')
                message_file = FXXMLMessage(xml).write_message_to_file(dir_)
            else:
                raise

        # Find all files matching pattern
        file_pattern = os.path.join(
            self.parameters.get_parameter('DatabaseResponseMessages'),
            '{deal_id}_{sequence_number}_{party_id}_{message_type}*{status_code}.xml'.format(
                deal_id=deal_id,
                sequence_number=sequence_number,
                party_id=party,
                message_type=message_type,
                status_code=status_code))
        file_pattern = self.parameters.replace_parameter(file_pattern)
        file_pattern = self.community.replace_community_parameter(file_pattern)
        matches = self._get_files_matching_pattern(file_pattern, raise_not_found=raise_not_found)

        # Perform Validation and Data checks on messages found
        for match in matches:
            self.log.info('Matched file: {}'.format(match))
            self.message_record.update_message_records(match)
            self.log.debug('MessageRecord: {}'.format(self.message_record.get_message_records()))
            self._process_checks_response(match, checks_file='Determine')
            self._process_checks_response(match, checks_file=check_data)

        if return_field:
            return ''.join([FXXMLMessage(match).get_value(return_field) for match in matches])
        return matches

    @logged()
    def _process_checks_response(self, message, checks_file=None):
        """
        Performs message checks
        """
        message_checks = MessageChecks(message,
                                       message_type='XML',
                                       checks_file=checks_file,
                                       parameters=self.parameters,
                                       community=self.community,
                                       message_record=self.message_record)