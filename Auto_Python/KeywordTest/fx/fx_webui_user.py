__author__ = 'rohan.mehta'

import time


from core.test_web_user import TestWebUser
from core.logs import Logger, logged
from core.utils import AutoAssertionError, assertEqual, assertTrue, assertInList, assertKeyExists
from fx.fx_service import getFXService, isFXOptionsExerciseTest
from fx.fx_party import PartyFactory, set_data_for_party
from selenium.webdriver import ActionChains

from selenium.common.exceptions import TimeoutException


class FXWSGUIUser(TestWebUser):

    def __init__(self, user, community, parameters):
        """
        Initialise logger
        """
        self.log = Logger().get_logger()

        super(FXWSGUIUser, self).__init__(user, community, parameters)

        if isFXOptionsExerciseTest(self.parameters):
            self.host = self.parameters.get_parameter('FXOEUIAddress')
        else:
            raise AutoAssertionError('Unsupported value for FXService', None, 'Please check C:\MSTestConfig\FXConf.ini')

        self.ui_controls = self._initialise_control_lookup()

        self.window_titles = self._initialise_window_titles()

        self.element_color = self._initialise_color_lookup()

        self.window_handles = dict()

        self.list_views= ['Dashboard','Panel']

        self.list_cut_type = ['Precut','Pastcut','Closed']

        self.list_rt_mouse_click = ['Yes','No']

    @logged()
    def _initialise_control_lookup(self):
        """
        Returns the control lookup dictionary
        """
        lookup = {
            'Login.Username':           '//input[contains(@ng-model, "model.username")]',
            'Login.Password':           '//input[contains(@ng-model, "model.password")]',
            'Login.SignIn':             '//button[contains(@ng-click, "login()")]',
            'Login.Welcome':            '//div[@class="welcome ng-binding"]',
            'Login.LaunchApp':          '//button[@class="btn btn-start animated fadeIn ng-scope"]',
            'Main.CutCentres':          '//li[contains(@class, "button dropdown selected last cut-time ng-binding")]',
            'Main.CutCentre.Select':    '//li[contains(@class, "cut-time ng-scope")]/div[text()="{cut}"]',
            'Main.CurrencyPair':        '//div[@class="ccy-pair"]//div[text()="{ccy_pair}"]',
            'Main.Currency':            '//div[@class="ccy-pair"]//div[@class="text ng-binding"]',
            'Main.DropDown':            '//div[@click-outside="menu.collapse()"]',
            'Main.Logout':              '//li[text()="Logout"]',
            'Main.PanelExpand':         '//div[@class="text ng-scope" and text()="Expand"]',
            'Main.PanelCollapse':       '//div[@class="text ng-scope" and text()="Collapse"]',
            'Main.AmericanTab':         '//ul[@class="style-toggle"]/li[@class="button toggle selected last"'\
                                        ' and text()="American"]',
            'Main.TodayTab':            '//ul[@class="style-toggle"]/li[@class="button toggle first"]',
            'Main.Panel.Filter':        '//div[text()="{filter}"]/parent::div/child::div[@class="filter btn-dropdown"]'
                                        '/i[@class="fa fa-filter"]',
            'Main.Panel.Filter.Button': '//div[text()="{filter}"]/parent::div/child::div[@class="filter btn-dropdown"]'\
                                        '/div/div/div[@class="btn-group"]/div[contains(@class,"button my-button")'\
                                        ' and text()="{button}"]',
            'Main.Panel.ExReq.Btn':     '//div[@class="side col-lg-6 col-md-6 col-sm-6 col-xs-6 cuddle left buttons"]'\
                                        '/ul[@id="exercise-control"]/li[@class="button ng-binding ng-scope active'\
                                        ' secondary-interaction first" and text()="Exercise Request"]',
            'Main.Panel.PartExReq.Btn': '//div[@class="side col-lg-6 col-md-6 col-sm-6 col-xs-6 cuddle left buttons"]'\
                                        '/ul[@id="exercise-control"]/li[@class="button ng-binding ng-scope active'\
                                        ' secondary-interaction red" and text()="Partial Request"]',
            'Main.Panel.Expire.Btn':    '//div[@class="side col-lg-6 col-md-6 col-sm-6 col-xs-6 cuddle left buttons"]'\
                                        '/ul[@id="exercise-control"]/li[@class="button ng-binding ng-scope active'\
                                        ' secondary-interaction" and text()="Expire"]',
            'Main.Panel.ClrSel.Btn':    '//div[@class="side col-lg-6 col-md-6 col-sm-6 col-xs-6 cuddle left buttons"]'\
                                        '/ul[@id="exercise-control"]/li[@class="button ng-binding ng-scope active '\
                                        'secondary-interaction last" and text()="Clear Selected"]',
            'Main.Panel.AccReq.Btn':    '//div[@class="side col-lg-6 col-md-6 col-sm-6 col-xs-6 cuddle left buttons"]'\
                                        '/ul[@id="exercise-control"]/li[@class="button ng-binding ng-scope active'\
                                        ' secondary-interaction first" and text()="Accept Request"]',
            'Main.Panel.RejReq.Btn':    '//div[@class="side col-lg-6 col-md-6 col-sm-6 col-xs-6 cuddle left buttons"]'\
                                        '/ul[@id="exercise-control"]/li[@class="button ng-binding ng-scope active'\
                                        ' secondary-interaction" and text()="Reject Request"]',
            'Main.Panel.SelectCB':      '//div[@class="cell control stop-propagation"]/div[@class="input-group-addon"]'\
                                        '/input[@class="checkbox"]',
            'Main.Panel.Ex.Btn':        '//div[@class="side col-lg-6 col-md-6 col-sm-6 col-xs-6 cuddle left buttons"]'\
                                        '/ul[@id="exercise-control"]/li[@class="button ng-binding ng-scope active'\
                                        ' secondary-interaction first" and text()="Exercise"]',
            'Main.Panel.PartEx.Btn':    '//div[@class="side col-lg-6 col-md-6 col-sm-6 col-xs-6 cuddle left buttons"]'\
                                        '/ul[@id="exercise-control"]/li[@class="button ng-binding ng-scope active'\
                                        ' secondary-interaction red" and text()="Partial"]',
            'Main.Panel.PartExAmount':  '//div[@class="partial ng-scope"]/div[@class="input-area"]/input'\
                                        '[@class="enter-partial show notional ng-pristine ng-untouched ng-valid"]',
            'Main.Panel.PartExAction':  '//div[@class="confirmation"]/div[@class="buttons"]/div[@class="action-button"]',
            'Main.Panel.PartExLabel':   '//div[@class="cell control stop-propagation"]'\
                                        '/div[@class="input-group-addon"]/div[@class="badge partial" and text()="P"]',
            'Main.Panel.Withdraw':      '//div[@class="side col-lg-6 col-md-6 col-sm-6 col-xs-6 cuddle left buttons"]'\
                                        '/ul[@id="exercise-control"]/li[@class="button ng-binding ng-scope active'\
                                        ' secondary-interaction first" and text()="Withdraw"]',
            'Main.Panel.ExpAll':        '//div[@class="side col-lg-6 col-md-6 col-sm-6 col-xs-6 cuddle left buttons"]'\
                                        '/ul[@id="exercise-control"]/li[@class="button active secondary-interaction'\
                                        ' active first last" and text()="Expire All"]',
            'MiniMap.Status_ExPend':    '//div[@title="Exercise Pending" and text()="Ex-Pend"]',
            'MiniMap.Status_ExpPend':   '//div[@title="Expiry Pending" and text()="Exp-Pend"]',
            'MiniMap.Status':           '//div[@class="cell status ng-binding" and text()="{status}"]',
            'MiniMap.Exercise':         '//div[@class="buttons ng-scope"]/ul[@id="exercise-control"]'
                                        '/li[@class="button ng-binding ng-scope active secondary-interaction first"'\
                                        'and text()="Exercise"]',
            'MiniMap.Exercise.Request': '//div[@class="buttons ng-scope"]/ul[@id="exercise-control"]/li'\
                                        '[@class="button ng-binding ng-scope active secondary-interaction first" '\
                                        'and text()="Exercise Request"]',
            'MiniMap.Expire':           '//div[@class="buttons ng-scope"]/ul[@id="exercise-control"]'
                                        '/li[@class="button ng-binding ng-scope active secondary-interaction"'\
                                        ' and text()="Expire"]',
            'MiniMap.PartialExercise':  '//li[@class="button ng-binding ng-scope active secondary-interaction"'\
                                        ' and text()="Partial"]',
            'MiniMap.PartialEx.Req':    '//li[@class="button ng-binding ng-scope active secondary-interaction red"'\
                                        ' and text()="Partial Request"]',
            'MiniMap.PartialExAmount':  '//div[@class="cell partial-exercised"]/div[@class="partial ng-scope"]'\
                                        '/input[@type="text" and'\
                                        ' @class="enter-partial ng-pristine ng-valid ng-touched"]',
            'MiniMap.PartExAmtCntrl':   '//div[@class="cell partial-exercised"]/div[@class="partial ng-scope"]'\
                                        '/input[@class="enter-partial ng-pristine ng-untouched ng-valid"]',
            'MiniMap.PartExLabel':      '//div[@class="cell control stop-propagation"]'\
                                        '/div[@class="input-group-addon"]/div[@class="badge partial" and text()="P"]',
            'MiniMap.PartExAction':     '//div[@class="confirmation"]/div[@class="buttons"]/div[@class="action-button"]',
            'MiniMap.SelectCB':         '//div[@class="cell control stop-propagation"]/div[@class="input-group-addon"]'\
                                        '/input[@class="checkbox"]',
            'MiniMap.ClearSelected':    '//ul[@id="exercise-control"]'\
                                        '/li[@class="button ng-binding ng-scope active secondary-interaction last"'\
                                        ' and text()="Clear Selected"]',
            'MiniMap.AcceptRequest':    '//ul[@id="exercise-control"]'\
                                        '/li[@class="button ng-binding ng-scope active secondary-interaction first"'\
                                        ' and text()="Accept Request"]',
            'MiniMap.RejectRequest':    '//ul[@id="exercise-control"]/li'\
                                        '[@class="button ng-binding ng-scope active secondary-interaction"'\
                                        ' and text()="Reject Request"]',
            'MiniMap.Withdraw':         '//div[@class="buttons ng-scope"]/ul[@id="exercise-control"]/li'\
                                        '[@class="button ng-binding ng-scope active secondary-interaction first"'\
                                        ' and text()="Withdraw"]',
            'MiniMap.ExpireAll':        '//ul[@id="exercise-control"]/li'\
                                        '[@class="button ng-binding ng-scope active secondary-interaction first last"'\
                                        ' and text()="Expire All"]',
            'MiniMap.ExpireAll.button': '//div[@class="buttons"]/div[contains(@class,"-button") and text()="{button}"]',
            'Main.Filters':             '//div[text()="{filter}"]/parent::div/child::div[@class="filter btn-dropdown"]'
                                        '/i[@class="fa fa-filter"]',
            'MiniMap.Filters':          '//span[text()="{filter}"]/parent::div/child::div' \
                                        '[contains(@class,"filter btn-dropdown")]/i[@class="fa fa-filter"]',
            'MiniMap.SelectAll':        '//span[text()="{filter}"]/parent::div/child::div'\
                                        '[contains(@class,"filter btn-dropdown")]/div/div/div/ul/li/'\
                                        'span[@class="checkbox"]/input[@class="ng-pristine ng-untouched ng-valid"]',
            'MiniMap.Filter.Button':    '//span[text()="{filter}"]/parent::div/child::div[contains'\
                                        '(@class,"filter btn-dropdown")]/div/div//div[@class="btn-group"]'\
                                        '/div[contains(@class,"button my-button")and text()="{button}"]',
            'MiniMap.Trade.Control':    '//div[contains(@class,"row ng-scope ng-isolate-scope")]',
            'MiniMap.TradeInfo':        '//a[@role="menuitem" and text()="Trade Information"]',
            'MiniMap.Tradeinfo.Close':  '//div[@class="close"]/div[@class="close-btn"]',
            'MiniMap.Expand':           '//div[@class="collapse ng-scope"]/i[@class="fa fa-arrow-circle-right"]',
            'MiniMap.SelMul.Trade':     '//div[contains(@data-target,"menu")]',
            'Rt.Mouse.Exercise':        '//ul[@class="dropdown-menu"]/li[@class="ng-scope"]/a'\
                                        '[@class="pointer ng-binding" and text()="Exercise"]',
            'Rt.Mouse.PartialExercise': '//ul[@class="dropdown-menu"]/li[@class="ng-scope"]/a'\
                                        '[@class="pointer ng-binding" and text()="Partial"]',
            'Rt.Mouse.ExerciseReq':     '//ul[@class="dropdown-menu"]/li[@class="ng-scope"]/a'\
                                        '[@class="pointer ng-binding" and text()="Exercise Request"]',
            'Rt.Mouse.PartExerciseReq': '//ul[@class="dropdown-menu"]/li[@class="ng-scope"]/a'\
                                        '[@class="pointer ng-binding" and text()="Partial Request"]',
            'Rt.Mouse.Expire':          '//ul[@class="dropdown-menu"]/li[@class="ng-scope"]/a'\
                                        '[@class="pointer ng-binding" and text()="Expire"]',
            'Rt.Mouse.AcceptReq':       '//ul[@class="dropdown-menu"]/li[@class="ng-scope"]/a'
                                        '[@class="pointer ng-binding" and text()="Accept Request"]',
            'Rt.Mouse.RejectReq':       '//ul[@class="dropdown-menu"]/li[@class="ng-scope"]/a'
                                        '[@class="pointer ng-binding" and text()="Exercise Request"]',
            'Rt.Mouse.ClearSelected':   '//ul[@class="dropdown-menu"]/li[@class="ng-scope"]/a'\
                                        '[@class="pointer ng-binding" and text()="Clear Selected"]',
            'Rt.Mouse.TradeInfo':       '//ul[@class="dropdown-menu"]/li/a[@class="pointer" and '\
                                        'text()="Trade Information"]'
        }
        return lookup

    @logged()
    def _initialise_window_titles(self):
        """
        Returns the window titles
        """
        titles = {
            'WelcomeBETA':      'Markit FX Options Exercise - LoginBETA',
            'LoginBETA':        'Markit FX Options Exercise ({u}) - LoginBETA',
            'DashboardBETA':    'Markit FX Options Exercise ({u}) - DashboardBETA',
            'CutCentreBETA':    'Markit FX Options Exercise ({u}) - {c} ({f})BETA',
        }
        return titles

    @logged()
    def _initialise_color_lookup(self):
        """
        Returns the R,G,B value of the color
        """
        self.color = {
            'Orange':     'rgb(255, 128, 0)',
            'Blue':       'rgb(0, 175, 219)',
            'Grey':       'rgb(128, 128, 128)',
            'Red':        'rgb(255, 0, 0)'
        }
        return self.color


    # Process Sheet Functions
    @logged()
    def Login(self, User):
        """
        Login the user as per the parameter
        """
        username = self.community.get_property_of_user(User, 'LoginName')
        password = self.community.get_property_of_user(User, 'Password')
        first_name = self.community.get_property_of_user(User, 'FirstName')
        last_name = self.community.get_property_of_user(User, 'LastName')
        self.log.info('Logging in user {username} to {server}'.format(username=username,
                                                                      server=self.host))

        party = PartyFactory(getFXService(self.parameters), username=username, role=User)
        self.parameters.add_parameter('__{}UI'.format(User), party)
        set_data_for_party(self.parameters.get_parameter('__{}UI'.format(User)),
                           'LongPartName',
                           self.community.get_property_of_user(user=User, property_='LongPartName'))
        set_data_for_party(self.parameters.get_parameter('__{}UI'.format(User)),
                           'PartName',
                           self.community.get_property_of_user(user=User, property_='PartName'))
        set_data_for_party(self.parameters.get_parameter('__{}UI'.format(User)),
                           'username',
                           self.community.get_property_of_user(user=User, property_='LoginName'))

        #self.browser.set_page_load_timeout(.000000001)
        self._load_login_page()

        self._login_user(username=username, password=password, first_name=first_name, last_name=last_name)

        return True

    @logged()
    def Logout(self, User):
        """
        Select the drop box and the press logout
        2 ways to logout
        1. On Dashboard via menu
        2. On Login page via Logout button
        """
        self.log.info('Logging out user {}'.format(User))
        username = self.community.get_property_of_user(User, 'LoginName')

        #set focus to dashboard window
        self.browser.switch_to.window(self.browser.window_handles[1])

        #select drop down
        self._click_element_by_xpath(self._control_xpath_lookup('Main.DropDown'))

        #logout
        self._click_element_by_xpath(self._control_xpath_lookup('Main.Logout'))

        time.sleep(1)
        #check once logged out the page has moved to Login page
        title = self._window_title_lookup('LoginBETA').format(u=username)
        self.browser.switch_to.window(self.browser.window_handles[0])
        assertTrue(title in self._get_browser_title())
        self.browser.quit()

    #Process Sheet function
    @logged()
    def LaunchApplication(self, User):
        """
        Once the user has logged in, it lauches the application
        """
        self.log.info('Click Launch Application')
        self._click_element_by_xpath(self._control_xpath_lookup('Login.LaunchApp'))
        username = self.community.get_property_of_user(User, 'LoginName')
        self._show_main_dashboard(username=username)

    #Process sheet function
    @logged()
    def SelectCutCentreTime(self, User, CutCentre):
        """
        Expands cut centre menu then select required cut centre time
        """

        self.log.info('Selecting Cut Centre Time {}'.format(CutCentre))

        # select the Today's Tab
        #self._click_element_by_xpath(self._control_xpath_lookup('Main.TodayTab'))

        # expand menu
        self._click_element_by_xpath(self._control_xpath_lookup('Main.CutCentres'))
        time.sleep(0.5)

        self._click_element_by_xpath(self._control_xpath_lookup('Main.CutCentre.Select').format(cut=CutCentre))
        time.sleep(0.5)

    #Process Sheet function
    @logged()
    def SelectCurrencyPair(self, Currency, User):
        """
        Selects the currency pair
        """
        currency_pair = Currency[:7].replace(":", "")
        fetch = self._fetch_currency_time()
        self.log.info('Select Currency Pair')
        self._click_element_by_xpath(self._control_xpath_lookup('Main.CurrencyPair').format(ccy_pair=currency_pair))

        time.sleep(2)

        self.browser.switch_to.window(self.browser.window_handles[-1])
        self._add_window_handle(self._get_browser_title(), self.browser.window_handles[-1])

        #check if new dashboard opens
        title = self._window_title_lookup('CutCentreBETA').format(u=self.community.get_property_of_user(User, 'LoginName'),
                                                                  c=currency_pair,
                                                                  f=fetch)
        assertTrue(title in self._get_browser_title())


    #Process sheet function
    @logged()
    def CloseCutCentreCurrency(self, User, Currency, CutCentre):
        """
        Close the cut centre window if its the current browser page
        """
        currency_pair = Currency[:7].replace(":", "")
        title = self._window_title_lookup('CutCentreBETA').format(u=self.community.get_property_of_user(User, 'LoginName'),
                                                                  c=currency_pair,
                                                                  f=CutCentre)
        handle_ = self._get_handle_of_window(window_title=title)
        self.browser.switch_to.window(handle_)
        self.log.debug('')
        self.browser.close()

    @logged()
    def ExerciseUI(self, User, View, CutType, RtMouseClick=None):
        """
        perform exercise operation
        """
        cut_type = CutType
        rt_mouse_click = RtMouseClick

        assertInList(View, self.list_views)

        if View == 'Dashboard':
            self._exercise_dashboard(cut_type, rt_mouse_click)
        elif View == 'Panel':
            self._exercise_panel(cut_type, rt_mouse_click)

    @logged()
    def ExpireUI(self, User, View, CutType, RtMouseClick=None):
        """
        Perform expiration
        """
        cut_type = CutType
        rt_mouse_click = RtMouseClick

        assertInList(View, self.list_views)

        if View == 'Dashboard':
            self._expire_dashboard(cut_type, rt_mouse_click)
        elif View == 'Panel':
            self._expire_panel(cut_type, rt_mouse_click)

    @logged()
    def PartialExerciseUI(self, User, Amount, View, CutType, RtMouseClick=None):
        """
        Perform partial exercise in UI
        """

        cut_type = CutType
        amount = Amount
        rt_mouse_click = RtMouseClick

        assertInList(View, self.list_views)

        if View == 'Dashboard':
            self._partial_exercise_dashboard(cut_type, amount, rt_mouse_click)
        elif View == 'Panel':
            self._partial_exercise_panel(cut_type, amount, rt_mouse_click)

    @logged()
    def ClearSelected(self, User, View):
        """
        Clear checkbox for Selected Trades
        """

        assertInList(View, self.list_views)

        if View == 'Dashboard':
            self._clear_selected_dashboard()
        elif View == 'Panel':
            self._clear_selected_panel()


    @logged()
    def ExpireAllUI(self, User, SelectButton, View):
        """
        Expires all trades that are in Closed
        """

        assertInList(View, self.list_views)

        if View == 'Dashboard':
            self._expire_all_dashboard(SelectButton)


    @logged()
    def CheckStatus(self, User, Status, Color=None):
        """
        Check the status of the deal in UI
        """
        self.log.info('Check Status for - {s} and Color - {c}'.format(s=Status, c=Color))

        element_name = self._get_text_of_control_by_xpath(self._control_xpath_lookup('MiniMap.Status').format(status=Status))
        assertEqual(element_name, Status)

        time.sleep(3)

        if Color != None:
            assertKeyExists(self.color, Color)
            actual_element_color = self._get_webelement_color(self._control_xpath_lookup('MiniMap.Status')
                                                          .format(status=Status))
            expected_element_color = self._element_color_lookup(Color)
            assertEqual(actual_element_color, expected_element_color)

    @logged()
    def SelectFilter(self, User, FilterName, SelectButton, View):
        """
        Selects the desired filter for a particular view
        """
        self.log.info('Select the filter - (f) from View - {v}'.format(f=FilterName,
                                                                       v=View))
        assertInList(View, self.list_views)

        if View == 'Dashboard':
            self._click_element_by_xpath(self._control_xpath_lookup('MiniMap.Filters').format(filter=FilterName))
            self._click_element_by_xpath(self._control_xpath_lookup('MiniMap.Filter.Button').format(filter=FilterName,
                                                                                                    button=SelectButton))
        elif View == 'Panel':
            self._click_element_by_xpath(self._control_xpath_lookup('Main.Panel.Filters').format(filter=FilterName))
            self._click_element_by_xpath(self._control_xpath_lookup('Main.Panel.Filter.Button').format(filter=FilterName,
                                                                                                       button=SelectButton))

    @logged()
    def WithdrawUI(self, User, View, RtMouseClick):
        """
        Perform Withdraw operation on exercise rejected deal
        """
        rt_mouse_click = RtMouseClick
        assertInList(View, self.list_views)

        if View == 'Dashboard':
            self._withdraw_dashboard(rt_mouse_click)
        elif View == 'Panel':
            self._withdraw_panel(rt_mouse_click)

    @logged()
    def AcceptRequest(self, User, View, RtMouseClick=None):
        """
        Seller accepts the request in Past-Cut Scenario
        """
        rt_mouse_click = RtMouseClick

        assertInList(View, self.list_views)

        if View == 'Dashboard':
            self._accept_request_dashboard(rt_mouse_click)
        elif View == 'Panel':
            self._accept_request_panel(rt_mouse_click)

    @logged()
    def RejectRequest(self, User, View, RtMouseClick=None):
        """
        Seller performs rejection on the Exercised trade
        """
        rt_mouse_click = RtMouseClick
        assertInList(View, self.list_views)

        if View == 'Dashboard':
            self._reject_request_dashboard(rt_mouse_click)
        elif View == 'Panel':
            self._reject_request_panel(rt_mouse_click)

    @logged()
    def GetTradeInformationUI(self, User):
        """
        Get the trade information
        """

        self.log.info('Select Trade to get Trade information')
        select_trade = self._click_element_by_xpath(self._control_xpath_lookup('MiniMap.SelectCB'))

        actions = ActionChains(self.browser)
        actions.context_click(select_trade)
        actions.perform()

        self.log.info('Click Trade Information from dropdown menu')
        self._click_element_by_xpath(self._control_xpath_lookup('Rt.Mouse.TradeInfo'))

        self.log.info('Close the Trade Info window')
        self._click_element_by_xpath(self._control_xpath_lookup('MiniMap.Tradeinfo.Close'))

        #TODO extract information  ?

    @logged()
    def SelectMultipleTrades(self, User, Count):
        """
        Selects multiple trades
        """
        self.log.info('Select Multiple Trades')
        checkboxes = self.browser.find_elements_by_xpath(self._control_xpath_lookup('MiniMap.SelMul.Trade'))
        #checkboxes = self._control_xpath_lookup('MiniMap.SelMul.Trade')

        if int(Count) <= len(checkboxes):
            for checkbox in checkboxes[:int(Count)]:
                checkbox.click()
        else:
            AutoAssertionError(int(Count), len(checkboxes), 'Count specified is more than available')

    @logged()
    def CheckResponse(self, User, DealId, Party='*', SequenceNumber='1', MessageType='*', StatusCode='*',
                      CheckData=None, ReturnXPath=None):
        pass

    # Helper Functions
    @logged()
    def _add_window_handle(self, window_title, window_handle):
        """
        Inserts the window handle for the specified window title
        """
        self.window_handles[window_title] = window_handle

    @logged()
    def _get_handle_of_window(self, window_title):
        """
        Returns the handle for the specified window
        """
        return self.window_handles[window_title]

    @logged()
    def _control_xpath_lookup(self, key):
        """
        Returns the xpath for the required key from the ui control dictionary
        """
        return self.ui_controls.get(key)

    @logged()
    def _window_title_lookup(self, key):
        """
        Returns the window title for the supplied key
        """
        return self.window_titles.get(key)

    @logged()
    def _element_color_lookup(self, key):
        """
        Returns the web element color for the supplied key
        """
        return self.element_color.get(key)

    @logged()
    def _load_login_page(self):
        """
        Loads the login page
        """

        self.browser.get(self.host)
        self._add_window_handle(self._get_browser_title(), self.browser.window_handles[-1])

    @logged()
    def _login_user(self, username, password, first_name, last_name):
        """
        fetch the username and password of the users and logs in the application
        """
        #check if webpage has loaded sucessfuly, else an exception is thrown

        #check if login page title
        self.log.info('Login Page Load')
        title = self._window_title_lookup('WelcomeBETA')
        assertTrue(title in self._get_browser_title())

        self.log.info('Enter the username')
        self._set_text_box_by_xpath(self._control_xpath_lookup('Login.Username'), username)

        self.log.info('Enter the password')
        self._set_text_box_by_xpath(self._control_xpath_lookup('Login.Password'), password)


        self.log.info('Click to SignIn')
        self._click_element_by_xpath(self._control_xpath_lookup('Login.SignIn'))

        # TODO: Verify login was successful?
        welcome_user = self._get_text_of_control_by_xpath(self._control_xpath_lookup('Login.Welcome'))
        assertEqual(welcome_user, 'Welcome, {f} {l}'.format(f = first_name, l = last_name))


    @logged()
    def _show_main_dashboard(self, username):
        """
        Opens a new dashboard when the application is launched
        """
        #switch control to new dashboard
        self.browser.switch_to.window(self.browser.window_handles[-1])
        self._add_window_handle(self._get_browser_title(), self.browser.window_handles[-1])

        time.sleep(2)

        #check if a new dashboard is loaded after launch application
        title = self._window_title_lookup('DashboardBETA').format(u=username)
        assertTrue(title in self._get_browser_title())

        self.browser.maximize_window()


    @logged()
    def _fetch_currency_time(self):
        """
        Extracts the currency and the cut time.
        """
        return self._get_text_of_control_by_xpath(self._control_xpath_lookup('Main.CutCentres'))

    @logged()
    def _expand_dashboard_menu(self):
        """
        Expands the dashboard menu
        """
        return self._click_element_by_xpath(self._control_xpath_lookup('Main.PanelExpand'))

    @logged()
    def _collapse_dashboard_menu(self):
        """
        Collapses the menu dashboard menu
        """
        return self._click_element_by_xpath(self._control_xpath_lookup('Main.PanelCollapse'))

    @logged()
    def _exercise_dashboard(self, cut_type, rt_mouse_click):
        """
        Perform exercise depending upon the Cut Type
        """
        assertInList(cut_type, self.list_cut_type)

        if cut_type == 'Precut':
            self._exercise_dashboard_precut(rt_mouse_click)
        elif cut_type == 'Pastcut':
            self._exercise_dashboard_pastcut(rt_mouse_click)

    @logged()
    def _expire_dashboard(self, cut_type, rt_mouse_click):
        """
        Perform expire depending upon the Cut Type
        """
        assertInList(cut_type, self.list_cut_type)

        if cut_type in ['Precut','Pastcut']:
            self._expire_dashboard_cut_type(rt_mouse_click)


    @logged()
    def _partial_exercise_dashboard(self, cut_type, amount, rt_mouse_click):
        """
        perform partial exercise depending upon the cut type
        """

        assertInList(cut_type, self.list_cut_type)

        if cut_type == 'Precut':
            self._partial_exercise_dashboard_precut(amount, rt_mouse_click)
        elif cut_type == 'Pastcut':
            self._partial_exercise_dashboard_pastcut(amount, rt_mouse_click)

    @logged()
    def _exercise_panel(self, cut_type, rt_mouse_click):
        """
        Perform exercise via panel view
        """
        assertInList(cut_type, self.list_cut_type)

        if cut_type == 'Precut':
            self._exercise_panel_precut(rt_mouse_click)
        elif cut_type == 'Pastcut':
            self._exercise_panel_pastcut(rt_mouse_click)

    @logged()
    def _expire_panel(self, cut_type, rt_mouse_click):
        """
        """
        assertInList(cut_type, self.list_cut_type)

        if cut_type in ['Precut','Pastcut']:
            self._expire_panel_cut_type(rt_mouse_click)

    @logged()
    def _partial_exercise_panel(self, cut_type, amount, rt_mouse_click):
        """
        Perform partial exercise via Panel
        """
        assertInList(cut_type, self.list_cut_type)

        if cut_type == 'Precut':
            self._partial_exercise_panel_precut(amount, rt_mouse_click)
        elif cut_type == 'Pascut':
            self._partial_exercise_panel_pastcut(amount, rt_mouse_click)

    @logged()
    def _exercise_dashboard_precut(self, rt_mouse_click):
        """
        Perform exercise depending upon Button click or right mouse click operation
        """

        self.log.info('Select trade for Exercise')
        select_trade = self._click_element_by_xpath(self._control_xpath_lookup('MiniMap.SelectCB'))

        assertInList(rt_mouse_click, self.list_rt_mouse_click)

        if rt_mouse_click == 'Yes':
            self._perform_rt_mouse_click(select_trade)
            self._click_element_by_xpath(self._control_xpath_lookup('Rt.Mouse.Exercise'))
        else:
            self.log.info('Click Exericse')
            self._click_element_by_xpath(self._control_xpath_lookup('MiniMap.Exercise'))

    @logged()
    def _expire_dashboard_cut_type(self, rt_mouse_click):
        """
        Perform expire on Precut using dashboard view
        """
        self._click_element_by_xpath(self._control_xpath_lookup('MiniMap.SelectCB'))
        select_trade = self._click_element_by_xpath(self._control_xpath_lookup('MiniMap.SelectCB'))

        assertInList(rt_mouse_click, self.list_rt_mouse_click)

        if rt_mouse_click == 'Yes':
            self._perform_rt_mouse_click(select_trade)
            self._click_element_by_xpath(self._control_xpath_lookup('Rt.Mouse.Expire'))
        else:
            self.log.info('Click Expire')
            self._click_element_by_xpath(self._control_xpath_lookup('MiniMap.Expire'))

    @logged()
    def _expire_panel_cut_type(self, rt_mouse_click):
        """
        Perform expire action on panel view
        """
        self.log.info('Select Trade to perform Expiry')
        select_trade = self._click_element_by_xpath(self._control_xpath_lookup('Main.Panel.SelectCB'))

        if rt_mouse_click == 'Yes':
            self._perform_rt_mouse_click(select_trade)
            self._click_element_by_xpath(self._control_xpath_lookup('Rt.Mouse.Expire'))
        else:
            self.log.info('Click Expire')
            self._click_element_by_xpath(self._control_xpath_lookup('Main.Panel.Expire.Btn'))

    @logged()
    def _partial_exercise_dashboard_precut(self, amount, rt_mouse_click):
        """
        Perform partial exercise on Precut using dashboard view
        """
        self.log.info('Select Trade to perform Partial Exercise')
        select_trade = self._click_element_by_xpath(self._control_xpath_lookup('MiniMap.SelectCB'))

        assertInList(rt_mouse_click, self.list_rt_mouse_click)

        if rt_mouse_click == 'Yes':
            self._perform_rt_mouse_click(select_trade)
            self._click_element_by_xpath(self._control_xpath_lookup('Rt.Mouse.PartialExercise'))
        else:
            self.log.info('Click Partial Expire')
            self._click_element_by_xpath(self._control_xpath_lookup('MiniMap.PartialExercise'))


        self.log.info('Enter the partial exercise amount')
        self._set_text_box_by_xpath(self._control_xpath_lookup('MiniMap.PartExAmtCntrl'), amount)

        self.log.info('Click Action Button')
        self._click_element_by_xpath(self._control_xpath_lookup('MiniMap.PartExAction'))

        self.log.info('Check [P] sign at the start of the row')
        self._click_element_by_xpath(self._control_xpath_lookup('MiniMap.PartExLabel'))


    @logged()
    def _partial_exercise_dashboard_pastcut(self, amount, rt_mouse_click):
        """
        Perform partial exercise on Precut using dashboard view
        """
        self.log.info('Select Trade to perform Partial Exercise Request')
        select_trade = self._click_element_by_xpath(self._control_xpath_lookup('MiniMap.SelectCB'))

        assertInList(rt_mouse_click, self.list_rt_mouse_click)

        if rt_mouse_click == 'Yes':
            self._perform_rt_mouse_click(select_trade)
            self._click_element_by_xpath(self._control_xpath_lookup('Rt.Mouse.ExerciseReq'))
        else:
            self.log.info('Click Partial Expire')
            self._click_element_by_xpath(self._control_xpath_lookup('MiniMap.PartialEx.Req'))


        self.log.info('Enter the partial exercise amount')
        self._set_text_box_by_xpath(self._control_xpath_lookup('MiniMap.PartExAmtCntrl'), amount)

        self.log.info('Click Action Button')
        self._click_element_by_xpath(self._control_xpath_lookup('MiniMap.PartExAction'))

        self.log.info('Check [P] sign at the start of the row')
        self._click_element_by_xpath(self._control_xpath_lookup('MiniMap.PartExLabel'))


    @logged()
    def _exercise_dashboard_pastcut(self, rt_mouse_click):
        """
        Perform exercise request on a Pastcut trade
        """

        self.log.info('Select Trade to perform Exercise Request')
        select_trade = self._click_element_by_xpath(self._control_xpath_lookup('MiniMap.SelectCB'))

        assertInList(rt_mouse_click, self.list_rt_mouse_click)

        if rt_mouse_click == 'Yes':
            self._perform_rt_mouse_click(select_trade)
            self._click_element_by_xpath(self._control_xpath_lookup('Rt.Mouse.ExerciseReq'))

        else:
            self.log.info('Click Exericse Request')
            self._click_element_by_xpath(self._control_xpath_lookup('MiniMap.Exercise.Request'))


    @logged()
    def _reject_request_dashboard(self, rt_mouse_click):
        """
        Reject an exercise past cut trade
        """
        self.log.info('Select Trade to perform Reject Request')
        select_trade = self._click_element_by_xpath(self._control_xpath_lookup('MiniMap.SelectCB'))

        assertInList(rt_mouse_click, self.list_rt_mouse_click)

        if rt_mouse_click == 'Yes':
            self._perform_rt_mouse_click(select_trade)
            self._click_element_by_xpath(self._control_xpath_lookup('Rt.Mouse.RejectReq'))
        else:
            self.log.info('Perform Accept Request on the trade')
            self._click_element_by_xpath(self._control_xpath_lookup('MiniMap.RejectRequest'))


    @logged()
    def _accept_request_dashboard(self, rt_mouse_click):
        """
        Perform accept on a past cut exercised deal
        """
        self.log.info('Select Trade to perform Accept Request')
        select_trade = self._click_element_by_xpath(self._control_xpath_lookup('MiniMap.SelectCB'))

        assertInList(rt_mouse_click, self.list_rt_mouse_click)

        if rt_mouse_click == 'Yes':
            self._perform_rt_mouse_click(select_trade)
            self._click_element_by_xpath(self._control_xpath_lookup('Rt.Mouse.AcceptReq'))
        else:
            self.log.info('Perform Accept Request on the trade')
            self._click_element_by_xpath(self._control_xpath_lookup('MiniMap.AcceptRequest'))



    @logged()
    def _withdraw_dashboard(self, rt_mouse_click):
        """
        perform withdraw on dashboard
        """
        self.log.info('Select trade to withdraw')
        select_trade = self._click_element_by_xpath(self._control_xpath_lookup('MiniMap.SelectCB'))

        assertInList(rt_mouse_click, self.list_rt_mouse_click)

        if rt_mouse_click == 'Yes':
            self._perform_rt_mouse_click(select_trade)
            #self._click_element_by_xpath(self._control_xpath_lookup('Rt.Mouse.Exercise'))
        else:
            self.log.info('Perform Withdraw on the trade')
            self._click_element_by_xpath(self._control_xpath_lookup('MiniMap.Withdraw'))

    @logged()
    def _expire_all_dashboard(self, SelectButton):
        """
        """
        self.log.info('Click Expire All for Closed trades')
        self._click_element_by_xpath(self._control_xpath_lookup('MiniMap.ExpireAll'))

        self.log.info('Select Action or Cancel Button')
        self._click_element_by_xpath(self._control_xpath_lookup('MiniMap.ExpireAll.button').format(button=SelectButton))

    @logged()
    def _exercise_panel_precut(self, rt_mouse_click):
        """
        Perform exercise on a Pre Cut Trade
        """
        self.log.info('Select a trade')
        select_trade = self._click_element_by_xpath(self._control_xpath_lookup('Main.Panel.SelectCB'))

        if rt_mouse_click == 'Yes':
            self._perform_rt_mouse_click(select_trade)
            self._click_element_by_xpath(self._control_xpath_lookup('Rt.Mouse.Exercise'))
        else:
            self.log.info('Click Exericse')
            self._click_element_by_xpath(self._control_xpath_lookup('Main.Panel.Ex.Btn'))

    @logged()
    def _exercise_panel_pastcut(self, rt_mouse_click):
        """
        Perform exercise on a Pre Cut Trade
        """

        self.log.info('Select a trade to perform Exercise')
        select_trade = self._click_element_by_xpath(self._control_xpath_lookup('Main.Panel.SelectCB'))

        assertInList(rt_mouse_click, self.list_rt_mouse_click)

        if rt_mouse_click == 'Yes':
            self._perform_rt_mouse_click(select_trade)
            self._click_element_by_xpath(self._control_xpath_lookup('Rt.Mouse.ExerciseReq'))
        else:
            self.log.info('Click Exericse')
            self._click_element_by_xpath(self._control_xpath_lookup('Main.Panel.ExReq.Btn'))

    @logged()
    def _accept_request_panel(self, rt_mouse_click):
        """
        Perform accept from seller side on a Past cut exercised deal
        """

        self.log.info('Select the trade')
        select_trade = self._click_element_by_xpath(self._control_xpath_lookup('Main.Panel.SelectCB'))

        assertInList(rt_mouse_click, self.list_rt_mouse_click)

        if rt_mouse_click == 'Yes':
            self._perform_rt_mouse_click(select_trade)
            self._click_element_by_xpath(self._control_xpath_lookup('Rt.Mouse.AcceptReq'))
        else:
            self.log.info('Perform Accept Request on the trade')
            self._click_element_by_xpath(self._control_xpath_lookup('Main.Panel.AccReq.Btn'))

    @logged()
    def _reject_request_panel(self, rt_mouse_click):
        """
        Reject an exercise past cut trade
        """
        self.log.info('Select the trade to reject')
        select_trade = self._click_element_by_xpath(self._control_xpath_lookup('Main.Panel.SelectCB'))

        assertInList(rt_mouse_click, self.list_rt_mouse_click)

        if rt_mouse_click == 'Yes':
            self._perform_rt_mouse_click(select_trade)
            self._click_element_by_xpath(self._control_xpath_lookup('Rt.Mouse.RejectReq'))
        else:
            self.log.info('Perform Reject Request on the trade')
            self._click_element_by_xpath(self._control_xpath_lookup('Main.Panel.RejReq.Btn'))

    @logged()
    def _partial_exercise_panel_precut(self, amount, rt_mouse_click):
        """
        Perform partial cut on a pre cut deal via panel view
        """

        self.log.info('Select trade to perform Partial Exercise')
        select_trade = self._click_element_by_xpath(self._control_xpath_lookup('Main.Panel.SelectCB'))

        assertInList(rt_mouse_click, self.list_rt_mouse_click)

        if rt_mouse_click == 'Yes':
            self._perform_rt_mouse_click(select_trade)
            self._click_element_by_xpath(self._control_xpath_lookup('Rt.Mouse.PartialExercise'))
        else:
            self.log.info('Click Partial Expire')
            self._click_element_by_xpath(self._control_xpath_lookup('Main.Panel.PartEx.Btn'))

        self.log.info('Enter the partial exercise amount')
        self._set_text_box_by_xpath(self._control_xpath_lookup('Main.Panel.PartExAmount'), amount)

        self.log.info('Click Action Button')
        self._click_element_by_xpath(self._control_xpath_lookup('Main.Panel.PartExAction'))

        self.log.info('Check for [P] sign at the start of the row')
        self._click_element_by_xpath(self._control_xpath_lookup('Main.Panel.PartExLabel'))


    @logged()
    def _partial_exercise_panel_pastcut(self, amount, rt_mouse_click):
        """
        Perform partial cut on a pre cut deal via panel view
        """

        self.log.info('Select trade to perform Partial Exercise Request')
        select_trade = self._click_element_by_xpath(self._control_xpath_lookup('Main.Panel.SelectCB'))

        assertInList(rt_mouse_click, self.list_rt_mouse_click)

        if rt_mouse_click == 'Yes':
            self._perform_rt_mouse_click(select_trade)
            self._click_element_by_xpath(self._control_xpath_lookup('Rt.Mouse.PartExerciseReq'))
        else:
            self.log.info('Click Partial Exercise Request')
            self._click_element_by_xpath(self._control_xpath_lookup('Main.Panel.PartExReq.Btn'))

        self.log.info('Enter the partial exercise amount')
        self._set_text_box_by_xpath(self._control_xpath_lookup('Main.Panel.PartExAmount'), amount)

        self.log.info('Click Action Button')
        self._click_element_by_xpath(self._control_xpath_lookup('Main.Panel.PartExAction'))

        self.log.info('Check for [P] sign at the start of the row')
        self._click_element_by_xpath(self._control_xpath_lookup('Main.Panel.PartExLabel'))


    @logged()
    def _clear_selected_dashboard(self):
        """
        Un checks a previously selected trade via dashboard view
        """
        self.log.info('Clears previously selected trades')
        self._click_element_by_xpath(self._control_xpath_lookup('MiniMap.ClearSelected'))

    @logged()
    def _clear_selected_panel(self):
        """
        Un-checks a previously selected trade via panel view
        """
        self.log.info('Clears previously selected trades')
        self._click_element_by_xpath(self._control_xpath_lookup('Main.Panel.ClrSel.Btn'))

    @logged()
    def _withdraw_panel(self, rt_mouse_click):
        """
        Perform Withdraw on a deal using panel view
        """
        self.log.info('Select the deal to perform Withdraw')
        select_trade = self._click_element_by_xpath(self._control_xpath_lookup('Main.Panel.SelectCB'))

        assertInList(rt_mouse_click, self.list_rt_mouse_click)

        if rt_mouse_click == 'Yes':
            self._perform_rt_mouse_click(select_trade)
            #self._click_element_by_xpath(self._control_xpath_lookup('Rt.Mouse.Exercise'))
        else:
            self.log.info('Perform Accept Request on the trade')
            self._click_element_by_xpath(self._control_xpath_lookup('Main.Panel.Withdraw'))