"""
TODO: Detect when page has loaded !
TODO: Can we get text colour ?
TODO: Read data from grid
TODO: Select the trade we want based on Trade Data - Done
TODO: Try different browsers - Fail
TODO: Automate Blotter
TODO: Add in another user to a UC.
TODO:
"""


__author__ = 'Stephen.Swannell'

import unittest
import re
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.support.ui import WebDriverWait
from contextlib import contextmanager

from core.parameters import Parameters
from core.test_web_user import TestWebUser
from core.community import Community
from core.utils import path_join
from core.logs import Logger


class FXOECommunity(Community):
    def property_of_user(self, user, name):
        return self.property_of_entity('Users', user, name)


@contextmanager
def wait_for_new_window(driver, timeout=30):
    handles_before = driver.window_handles
    yield
    WebDriverWait(driver, timeout).until(
        lambda driver: len(handles_before) != len(driver.window_handles))


def switchToWindow(driver, regex):
    print 'looking window matching {}'.format(regex)
    regex = re.escape(regex)
    p = re.compile(regex)

    windows = driver.window_handles
    for window in windows:
        driver.switch_to.window(window)
        current_url = driver.current_url
        if bool(p.search(current_url)):
            print "Switched to window {}".format(current_url)


class FXOptionsDemo(unittest.TestCase):
    log = Logger.get_logger()
    parameters = Parameters()
    parameters.add_parameter('BasePath', r'N:\Perforce\Testing\MarkitWire_QTP')
    parameters.add_parameter('UserMapping', r'N:\Perforce\Testing\MarkitWire_QTP\TestUserMappings\FXOE\DemoUserMap.txt')
    parameters.add_parameter('Browser', 'Firefox')
    #FAIL parameters.add_parameter('Browser', 'Internet Explorer')
    #FAIL parameters.add_parameter('Browser', 'Chrome')

    community_file = path_join(parameters.get_parameter('BasePath'), 'TestUserMappings', 'FXOE', 'DemoCommunity.xls')
    community = FXOECommunity(community_file, parameters)

    url = 'https://fxservices-test2.mserv.local/options/#/'

    control_lookup = {
        'Login.Username':                  '//input[contains(@ng-model, "model.username")]',
        'Login.Password':                  '//input[contains(@ng-model, "model.password")]',
        'Login.SignIn':                    '//button[contains(@ng-click, "login()")]',
        'Login.Error':                     '//div[contains(@class, "error")]',
        'Main.WelcomeUser':                '//div[@class="user-panel"]//div//div[@class="body ng-binding"]',
        'Main.Preferences.DropDown':       '//div[contains(@class, "dropdown")]',
        'Main.Logout':                     '//li[text()="Logout"]',
        'Main.CurrencyPair':               '//div[@class="ccy-pair"]//div[text()="{ccy_pair}"]',
        'MiniMap.Panel.CurrencyPair':      '//div[@class="currency"]//div[@class="name ng-binding"]',
        'MiniMap.Panel.LockSpotRate':      '//div[@class="button lock-spot"]',
        'MiniMap.Panel.UnlockSpotRate':    '//div[@class="button lock-spot paused"]',
        'MiniMap.Panel.SetSpotRate':       '//input[@class="ng-pristine ng-valid"]',
        'MiniMap.SpotBar.SetSpotRate':     '//input[@class="slot input ng-pristine ng-valid"]',
        'MiniMap.SpotBar.Above':           '//li[text()="Above"]',
        'MiniMap.SpotBar.Below':           '//li[text()="Below"]',
        'MiniMap.Filter.Menu':             '//li[@class="button dropdown first ng-binding"]',
        'MiniMap.Filter.Select':           '//li[@class="button dropdown first ng-binding"]//ul//li[text()="{select}"]',
        'MiniMap.Filter.Reset':            '//li[@class="button dropdown first ng-binding"]//span//span[text()="x"]',
        'MiniMap.Status.Menu':             '//li[@class="button dropdown last ng-binding"]',
        'MiniMap.Status.Select':           '//li[@class="button dropdown last ng-binding"]//ul//li[text()="{select}"]',
        'MiniMap.Status.Reset':            '//li[@class="button dropdown last ng-binding"]//span//span[text()="x"]',
        'MiniMap.Trades.ExerciseFull':     '//li[text()="Exercise Full"]',
        'MiniMap.Trades.ExercisePartial':  '//li[text()="Exercise Partial"]',
        'MiniMap.Trades.Expire':           '//li[text()="Expire"]',
        'MiniMap.Trades.ClearSelected':    '//li[text()="Clear Selected"]',
        'MiniMap.Confirmation.Action':     '//div[@class="confirmation"]/div/div[contains(@class, "action-button")]',
        'MiniMap.Confirmation.Cancel':     '//div[@class="confirmation"]/div/div[contains(@class, "cancel-button")]',
        'MiniMap.Confirmation.PartialAmount': '//div[contains(@class, "cell numeric n-base")]/'
                                              'div[contains(@class, "partial")]/'
                                              'input[contains(@class, "enter-partial")]',
        'MiniMap.Trades.Checkbox':         '//div[@class="input-group-addon"]//input[@class="checkbox"]',
        'MiniMap.Bought.Trade.InOut':      '//div[contains(@class, "bought")]/div[contains(@class, "rows")]/'
                                           'div[contains(@class, "row ng-scope")][{rowId}]/'
                                           'div[contains(@class, "cell in-out")]/div/span',
        'MiniMap.Bought.Trade.Strike':     '//div[contains(@class, "bought")]/div[contains(@class, "rows")]/'
                                           'div[contains(@class, "row ng-scope")][{rowId}]/'
                                           'div[contains(@class, "cell numeric strike")]',
        'MiniMap.Bought.Trade.NBase':      '//div[contains(@class, "bought")]/div[contains(@class, "rows")]/'
                                           'div[contains(@class, "row ng-scope")][{rowId}]/'
                                           'div[contains(@class, "cell numeric n-base")]',
        'MiniMap.Bought.Trade.PC':         '//div[contains(@class, "bought")]/div[contains(@class, "rows")]/'
                                           'div[contains(@class, "row ng-scope")][{rowId}]/'
                                           'div[contains(@class, "cell p-c")]',
        'MiniMap.Bought.Trade.Cpty':       '//div[contains(@class, "bought")]/div[contains(@class, "rows")]/'
                                           'div[contains(@class, "row ng-scope")][{rowId}]/'
                                           'div[contains(@class, "cell cpty")]',
        'MiniMap.Bought.Trade.Percentage': '//div[contains(@class, "bought")]/div[contains(@class, "rows")]/'
                                           'div[contains(@class, "row ng-scope")][{rowId}]/'
                                           'div[contains(@class, "cell numeric percent")]',
        'MiniMap.Bought.Trade.Status':     '//div[contains(@class, "bought")]/div[contains(@class, "rows")]/'
                                           'div[contains(@class, "row ng-scope")][{rowId}]/'
                                           'div[contains(@class, "cell status")]',
        'MiniMap.Bought.Trade.ExpDate':    '//div[contains(@class, "bought")]/div[contains(@class, "rows")]/'
                                           'div[contains(@class, "row ng-scope")][{rowId}]/'
                                           'div[contains(@class, "cell date")]',
        'MiniMap.Bought.RowData':          '//div[contains(@class, "bought")]/div[contains(@class, "rows")]/'
                                           'div[contains(@class, "row ng-scope")][{rowId}]/*',
        'MiniMap.Bought.AllRowData':       '//div[contains(@class, "bought")]/div[contains(@class, "rows")]/*',
        'Blotter.Expand':                  '//div[@class="collapse-area"]/div[@class="collapse-expand"]/'
                                           'div[@class="text ng-scope" and text()="Expand"]',
        'Blotter.Collapse':                '//div[@class="collapse-area"]/div[@class="collapse-expand"]/'
                                           'div[@class="text ng-scope" and text()="Collapse"]',
        'Blotter.CurrencyPair.Menu':       '//ul[@class="filter-dropdowns"]/'
                                           'li[@class="button dropdown first ng-binding"]',
        'Blotter.CurrencyPair.Select':     '//ul[@class="filter-dropdowns"]/'
                                           'li[@class="button dropdown first ng-binding"]/ul/li[text()="{select}"]',
        'Blotter.CurrencyPair.Reset':      '//ul[@class="filter-dropdowns"]/'
                                           'li[@class="button dropdown first ng-binding"]/span/span[text()="x"]',
        'Blotter.Filter.Menu':             '//li[@class="button dropdown ng-binding"]',
        'Blotter.Filter.Select':           '//li[@class="button dropdown ng-binding"]//ul//li[text()="{select}"]',
        'Blotter.Filter.Reset':            '//li[@class="button dropdown ng-binding"]//span//span[text()="x"]',
        'Blotter.Status.Menu':             '//li[@class="button dropdown last ng-binding"]',
        'Blotter.Status.Select':           '//li[@class="button dropdown last ng-binding"]//ul//li[text()="{select}"]',
        'Blotter.Status.Reset':            '//li[@class="button dropdown last ng-binding"]//span//span[text()="x"]',
        'Blotter.Confirmation.Action':     '//div[@class="confirmation"]/div[contains(@class, "action-button")]'
    }

    def testUseCase1(self):
        """
        UC1: Invalid Login
        """
        self.log.info('Running UC1: Invalid Login')
        self.log.info('Step 1: Open {browser} and go to url:{url}'.format(
            browser=self.parameters.get_parameter('Browser'),
            url=self.url))
        demo = TestWebUser('ReceiverA', self.community, self.parameters)
        demo.browser.get(self.url)

        self.log.info('Step 2: Enter invalid username')
        control = demo.browser.find_element_by_xpath(self.control_lookup['Login.Username'])
        demo._set_text_box(control, 'Steve')

        self.log.info('Step 3: Enter invalid passed')
        control = demo.browser.find_element_by_xpath(self.control_lookup['Login.Password'])
        demo._set_text_box(control, 'Steve')

        self.log.info('Step 4: Click the Sign In button')
        demo._click_element_by_xpath(self.control_lookup['Login.SignIn'])

        self.log.info('Check 1: Verify expected error test')
        control = demo.browser.find_element_by_xpath(self.control_lookup['Login.Error'])
        self.assertEqual(control.text, 'User or password is incorrect')

        self.log.info('Step 5: Close browser')
        demo.browser.quit()

    def testUseCase2(self):
        """
        UC2: Valid Login
        """
        self.log.info('Running UC2: Valid Login')
        self.log.info('Step 1: Open {browser} and go to url:{url}'.format(
            browser=self.parameters.get_parameter('Browser'),
            url=self.url))
        demo = TestWebUser('ReceiverA', self.community, self.parameters)
        demo.browser.get(self.url)

        self.log.info('Step 2: Enter valid username')
        control = demo.browser.find_element_by_xpath(self.control_lookup['Login.Username'])
        demo._set_text_box(control, 'CITI')

        self.log.info('Step 3: Enter valid password')
        control = demo.browser.find_element_by_xpath(self.control_lookup['Login.Password'])
        demo._set_text_box(control, 'CITI')

        self.log.info('Step 4: Click the Sign In button')
        demo._click_element_by_xpath(self.control_lookup['Login.SignIn'])

        self.log.info('Check 1: Verify page loaded')
        # TODO: Detect main page has loaded

        self.log.info('Check 2: Verify name on page')
        control = demo.browser.find_element_by_xpath(self.control_lookup['Main.WelcomeUser'])
        self.assertEqual(control.text, 'Welcome, CITI')

        self.log.info('Step 5: Hover over user name to show drop down menu')
        # Expand menu by hovering over it
        control = demo.browser.find_element_by_xpath(self.control_lookup['Main.Preferences.DropDown'])
        hover = ActionChains(demo.browser).move_to_element(control)
        hover.perform()

        demo.browser.implicitly_wait(30)

        self.log.info('Step 6: Select the Logout menu item')
        demo._click_element_by_xpath(self.control_lookup['Main.Logout'])

        self.log.info('Step 7: Close browser')
        demo.browser.quit()

    def testUseCase3(self):
        """
        UC3: Select Currency Pair. Apply & reset Filters
        """
        self.log.info('Running UC3: Select Currency Pair. Apply & reset Filters')
        self.log.info('Step 1: Open {browser} and go to url:{url}'.format(
            browser=self.parameters.get_parameter('Browser'),
            url=self.url))
        demo = TestWebUser('ReceiverA', self.community, self.parameters)
        demo.browser.get(self.url)

        self.log.info('Step 2: Enter valid username')
        control = demo.browser.find_element_by_xpath(self.control_lookup['Login.Username'])
        demo._set_text_box(control, 'CITI')

        self.log.info('Step 3: Enter valid password')
        control = demo.browser.find_element_by_xpath(self.control_lookup['Login.Password'])
        demo._set_text_box(control, 'CITI')

        self.log.info('Step 4: Click the Sign In button')
        demo._click_element_by_xpath(self.control_lookup['Login.SignIn'])

        self.log.info('Check 1: Verify page loaded')
        # TODO: Detect main page has loaded

        self.log.info('Check 2: Verify name on page')
        control = demo.browser.find_element_by_xpath(self.control_lookup['Main.WelcomeUser'])
        self.assertEqual(control.text, 'Welcome, CITI')

        self.log.info('Step 5: Click on Currency Pair')
        demo._click_element_by_xpath(self.control_lookup['Main.CurrencyPair'].format(ccy_pair='EURGBP'))

        self.log.info('Check 3: Verify minimap for currency pair is shown')
        minimap_wname = '{url}app?user={user}&pair={ccy_pair}&minimap=true'.format(url=self.url,
                                                                                   user='CITI',
                                                                                   ccy_pair='EURGBP')
        switchToWindow(demo.browser, minimap_wname)
        control = demo.browser.find_element_by_xpath(self.control_lookup['MiniMap.Panel.CurrencyPair'])
        self.assertEqual(control.text, 'EURGBP')

        self.log.info('Step 6: Filter by Pending')
        filter_by = 'Pending'
        control = demo.browser.find_element_by_xpath(self.control_lookup['MiniMap.Filter.Menu'])
        hover = ActionChains(demo.browser).move_to_element(control)
        hover.perform()
        demo._click_element_by_xpath(self.control_lookup['MiniMap.Filter.Select'].format(select=filter_by))

        self.log.info('Step 7: Reset Filter')
        demo._click_element_by_xpath(self.control_lookup['MiniMap.Filter.Reset'])

        self.log.info('Step 8: Set Status')
        status = 'Unconfirmed'
        control = demo.browser.find_element_by_xpath(self.control_lookup['MiniMap.Status.Menu'])
        hover = ActionChains(demo.browser).move_to_element(control)
        hover.perform()
        demo._click_element_by_xpath(self.control_lookup['MiniMap.Status.Select'].format(select=status))

        self.log.info('Step 9: Reset Status')
        demo._click_element_by_xpath(self.control_lookup['MiniMap.Status.Reset'])

        self.log.info('Step 10: Close the minimap')
        demo.browser.close()

        main_wname = '{url}app?user={user}'.format(url=self.url,
                                                   user='CITI')
        switchToWindow(demo.browser, main_wname)

        self.log.info('Step 11: Hover over user name to show drop down menu')
        control = demo.browser.find_element_by_xpath(self.control_lookup['Main.Preferences.DropDown'])
        hover = ActionChains(demo.browser).move_to_element(control)
        hover.perform()

        demo.browser.implicitly_wait(30)

        self.log.info('Step 12: Select the Logout menu item')
        demo._click_element_by_xpath(self.control_lookup['Main.Logout'])

        self.log.info('Step 13: Close browser')
        demo.browser.quit()

    def testUseCase4(self):
        """
        UC4: Select Currency Pair. Enter spot rate
        """
        self.log.info('Running UC4: Select Currency Pair. Enter spot rate')
        self.log.info('Step 1: Open {browser} and go to url:{url}'.format(
            browser=self.parameters.get_parameter('Browser'),
            url=self.url))
        demo = TestWebUser('ReceiverA', self.community, self.parameters)
        demo.browser.get(self.url)

        self.log.info('Step 2: Enter valid username')
        control = demo.browser.find_element_by_xpath(self.control_lookup['Login.Username'])
        demo._set_text_box(control, 'CITI')

        self.log.info('Step 3: Enter valid password')
        control = demo.browser.find_element_by_xpath(self.control_lookup['Login.Password'])
        demo._set_text_box(control, 'CITI')

        self.log.info('Step 4: Click the Sign In button')
        demo._click_element_by_xpath(self.control_lookup['Login.SignIn'])

        self.log.info('Check 1: Verify page loaded')
        # TODO: Detect main page has loaded

        self.log.info('Check 2: Verify name on page')
        control = demo.browser.find_element_by_xpath(self.control_lookup['Main.WelcomeUser'])
        self.assertEqual(control.text, 'Welcome, CITI')

        self.log.info('Step 5: Click on Currency Pair')
        demo._click_element_by_xpath(self.control_lookup['Main.CurrencyPair'].format(ccy_pair='EURGBP'))

        self.log.info('Check 3: Verify minimap for currency pair is shown')
        minimap_wname = '{url}app?user={user}&pair={ccy_pair}&minimap=true'.format(url=self.url,
                                                                                   user='CITI',
                                                                                   ccy_pair='EURGBP')
        switchToWindow(demo.browser, minimap_wname)
        control = demo.browser.find_element_by_xpath(self.control_lookup['MiniMap.Panel.CurrencyPair'])
        self.assertEqual(control.text, 'EURGBP')

        self.log.info('Step 6: Set the Spot Rate in the panel')
        spot_rate = '0.1357'
        demo._click_element_by_xpath(self.control_lookup['MiniMap.Panel.LockSpotRate'])
        control = demo.browser.find_element_by_xpath(self.control_lookup['MiniMap.Panel.SetSpotRate'])
        demo._set_text_box(control, spot_rate)
        self.assertEqual(control.get_attribute("value"), spot_rate)

        self.log.info('Step 7: Unlock the Spot Rate')
        demo._click_element_by_xpath(self.control_lookup['MiniMap.Panel.UnlockSpotRate'])

        self.log.info('Step 8: Set the Spot Rate in the floating bar')
        spot_rate = '0.2468'
        demo._click_element_by_xpath(self.control_lookup['MiniMap.Panel.LockSpotRate'])
        control = demo.browser.find_element_by_xpath(self.control_lookup['MiniMap.SpotBar.SetSpotRate'])
        demo._set_text_box(control, spot_rate)
        self.assertEqual(control.get_attribute("value"), spot_rate)

        self.log.info('Step 9: Click the Above button')
        demo._click_element_by_xpath(self.control_lookup['MiniMap.SpotBar.Above'])

        self.log.info('Step 10: Close the minimap')
        demo.browser.close()

        main_wname = '{url}app?user={user}'.format(url=self.url,
                                                   user='CITI')
        switchToWindow(demo.browser, main_wname)

        self.log.info('Step 11: Hover over user name to show drop down menu')
        control = demo.browser.find_element_by_xpath(self.control_lookup['Main.Preferences.DropDown'])
        hover = ActionChains(demo.browser).move_to_element(control)
        hover.perform()

        self.log.info('Step 12: Select the Logout menu item')
        demo._click_element_by_xpath(self.control_lookup['Main.Logout'])

        self.log.info('Step 13: Close browser')
        demo.browser.quit()

    def testUseCase5(self):
        """
        UC5: Select multiple trades -> Exercise Full
        """
        self.log.info('Running UC5: Select multiple trades -> Exercise Full')
        self.log.info('Step 1: Open {browser} and go to url:{url}'.format(
            browser=self.parameters.get_parameter('Browser'),
            url=self.url))
        demo = TestWebUser('ReceiverA', self.community, self.parameters)
        demo.browser.get(self.url)
        user = 'JPM'

        self.log.info('Step 2: Enter valid username')
        control = demo.browser.find_element_by_xpath(self.control_lookup['Login.Username'])
        demo._set_text_box(control, user)

        self.log.info('Step 3: Enter valid password')
        control = demo.browser.find_element_by_xpath(self.control_lookup['Login.Password'])
        demo._set_text_box(control, user)

        self.log.info('Step 4: Click the Sign In button')
        demo._click_element_by_xpath(self.control_lookup['Login.SignIn'])

        self.log.info('Check 1: Verify page loaded')
        # TODO: Detect main page has loaded

        self.log.info('Check 2: Verify name on page')
        control = demo.browser.find_element_by_xpath(self.control_lookup['Main.WelcomeUser'])
        self.assertEqual(control.text, 'Welcome, {}'.format(user))

        self.log.info('Step 5: Click on Currency Pair')
        ccy_pair = 'USDJPY'
        demo._click_element_by_xpath(self.control_lookup['Main.CurrencyPair'].format(ccy_pair=ccy_pair))

        self.log.info('Check 3: Verify minimap for currency pair is shown')
        minimap_wname = '{url}app?user={user}&pair={ccy_pair}&minimap=true'.format(url=self.url,
                                                                                   user=user,
                                                                                   ccy_pair=ccy_pair)
        switchToWindow(demo.browser, minimap_wname)
        control = demo.browser.find_element_by_xpath(self.control_lookup['MiniMap.Panel.CurrencyPair'])
        self.assertEqual(control.text, ccy_pair)

        self.log.info('Step 6: Filter by Pending')
        filter_by = 'Pending'
        control = demo.browser.find_element_by_xpath(self.control_lookup['MiniMap.Filter.Menu'])
        hover = ActionChains(demo.browser).move_to_element(control)
        hover.perform()
        demo._click_element_by_xpath(self.control_lookup['MiniMap.Filter.Select'].format(select=filter_by))

        self.log.info('Step 7: Set Status')
        status = 'Confirmed'
        control = demo.browser.find_element_by_xpath(self.control_lookup['MiniMap.Status.Menu'])
        hover = ActionChains(demo.browser).move_to_element(control)
        hover.perform()
        demo._click_element_by_xpath(self.control_lookup['MiniMap.Status.Select'].format(select=status))

        self.log.info('Step 8: Select multiple Trades')
        search_values = {'in-out': 'In'}
        xpath = '//div[contains(@class, "row")]/div[contains(@class, "in-out")]/div[contains(@class, "badge")]/' \
                'span[text() = "{0[in-out]}"]/../../../div[contains(@class, "cell control")]/' \
                'div[contains(@class, "input")]/input[@class="checkbox"]'.format(search_values)
        rows = demo.browser.find_elements_by_xpath(xpath)
        self.assertLess(1, len(rows))
        for row in rows[:2]:
            row.click()

        self.log.info('Step 9: Click the Exercise Full button')
        demo._click_element_by_xpath(self.control_lookup['MiniMap.Trades.ExerciseFull'])

        self.log.info('Step 10: Click the Action button')
        demo._click_element_by_xpath(self.control_lookup['MiniMap.Confirmation.Action'])

        self.log.info('Step 11: Close the minimap')
        demo.browser.close()

        main_wname = '{url}app?user={user}'.format(url=self.url,
                                                   user=user)
        switchToWindow(demo.browser, main_wname)

        self.log.info('Step 12: Hover over user name to show drop down menu')
        control = demo.browser.find_element_by_xpath(self.control_lookup['Main.Preferences.DropDown'])
        hover = ActionChains(demo.browser).move_to_element(control)
        hover.perform()

        self.log.info('Step 13: Select the Logout menu item')
        demo._click_element_by_xpath(self.control_lookup['Main.Logout'])

        self.log.info('Step 14: Close browser')
        demo.browser.quit()

    def testUseCase6(self):
        """
        UC6: Select Single Trade -> Exercise Partial
        """
        self.log.info('Running UC6: Select Single Trade -> Exercise Partial')
        self.log.info('Step 1: Open {browser} and go to url:{url}'.format(
            browser=self.parameters.get_parameter('Browser'),
            url=self.url))
        demo = TestWebUser('ReceiverA', self.community, self.parameters)
        demo.browser.get(self.url)

        self.log.info('Step 2: Enter valid username')
        control = demo.browser.find_element_by_xpath(self.control_lookup['Login.Username'])
        demo._set_text_box(control, 'CITI')

        self.log.info('Step 3: Enter valid password')
        control = demo.browser.find_element_by_xpath(self.control_lookup['Login.Password'])
        demo._set_text_box(control, 'CITI')

        self.log.info('Step 4: Click the Sign In button')
        demo._click_element_by_xpath(self.control_lookup['Login.SignIn'])

        self.log.info('Check 1: Verify page loaded')
        # TODO: Detect main page has loaded

        self.log.info('Check 2: Verify name on page')
        control = demo.browser.find_element_by_xpath(self.control_lookup['Main.WelcomeUser'])
        self.assertEqual(control.text, 'Welcome, CITI')

        self.log.info('Step 5: Click on Currency Pair')
        ccy_pair = 'USDJPY'
        demo._click_element_by_xpath(self.control_lookup['Main.CurrencyPair'].format(ccy_pair=ccy_pair))

        self.log.info('Check 3: Verify minimap for currency pair is shown')
        minimap_wname = '{url}app?user={user}&pair={ccy_pair}&minimap=true'.format(url=self.url,
                                                                                   user='CITI',
                                                                                   ccy_pair=ccy_pair)
        switchToWindow(demo.browser, minimap_wname)
        control = demo.browser.find_element_by_xpath(self.control_lookup['MiniMap.Panel.CurrencyPair'])
        self.assertEqual(control.text, ccy_pair)

        self.log.info('Step 6: Select single Trade')
        search_values = {'cpty':   'BARC',
                         'in-out': 'Out'}

        xpath = '//div[contains(@class, "row")]/div[contains(@class, "in-out")]/div[contains(@class, "badge")]/' \
                'span[text() = "{0[in-out]}"]/../../../div[contains(@class, "cpty") and text()="{0[cpty]}"]/../' \
                'div[contains(@class, "cell control")]/div[contains(@class, "input")]/input[@class="checkbox"]'.format(
            search_values)
        self.log.debug('Using xpath: {}'.format(xpath))
        demo._click_element_by_xpath(xpath)

        self.log.info('Step 7: Click the Exercise Partial button')
        demo._click_element_by_xpath(self.control_lookup['MiniMap.Trades.ExercisePartial'])

        self.log.info('Step 8: Enter the Partial Amount')
        amount = '0.3m'
        control = demo.browser.find_element_by_xpath(self.control_lookup['MiniMap.Confirmation.PartialAmount'])
        demo._set_text_box(control, amount)

        self.log.info('Step 9: Click the Action button')
        demo._click_element_by_xpath(self.control_lookup['MiniMap.Confirmation.Action'])

        self.log.info('Step 10: Close the minimap')
        demo.browser.close()

        main_wname = '{url}app?user={user}'.format(url=self.url,
                                                   user='CITI')
        switchToWindow(demo.browser, main_wname)

        self.log.info('Step 11: Hover over user name to show drop down menu')
        control = demo.browser.find_element_by_xpath(self.control_lookup['Main.Preferences.DropDown'])
        hover = ActionChains(demo.browser).move_to_element(control)
        hover.perform()

        self.log.info('Step 12: Select the Logout menu item')
        demo._click_element_by_xpath(self.control_lookup['Main.Logout'])

        self.log.info('Step 13: Close browser')
        demo.browser.quit()

    def testUseCase7(self):
        """
        UC7: Select Single Trade -> Expire
        """
        self.log.info('Running UC7: Select Single Trade -> Expire')
        self.log.info('Step 1: Open {browser} and go to url:{url}'.format(
            browser=self.parameters.get_parameter('Browser'),
            url=self.url))
        demo = TestWebUser('ReceiverA', self.community, self.parameters)
        demo.browser.get(self.url)

        self.log.info('Step 2: Enter valid username')
        control = demo.browser.find_element_by_xpath(self.control_lookup['Login.Username'])
        demo._set_text_box(control, 'CITI')

        self.log.info('Step 3: Enter valid password')
        control = demo.browser.find_element_by_xpath(self.control_lookup['Login.Password'])
        demo._set_text_box(control, 'CITI')

        self.log.info('Step 4: Click the Sign In button')
        demo._click_element_by_xpath(self.control_lookup['Login.SignIn'])

        self.log.info('Check 1: Verify page loaded')
        # TODO: Detect main page has loaded

        self.log.info('Check 2: Verify name on page')
        control = demo.browser.find_element_by_xpath(self.control_lookup['Main.WelcomeUser'])
        self.assertEqual(control.text, 'Welcome, CITI')

        self.log.info('Step 5: Click on Currency Pair')
        ccy_pair = 'USDJPY'
        demo._click_element_by_xpath(self.control_lookup['Main.CurrencyPair'].format(ccy_pair=ccy_pair))

        self.log.info('Check 3: Verify minimap for currency pair is shown')
        minimap_wname = '{url}app?user={user}&pair={ccy_pair}&minimap=true'.format(url=self.url,
                                                                                   user='CITI',
                                                                                   ccy_pair=ccy_pair)
        switchToWindow(demo.browser, minimap_wname)
        control = demo.browser.find_element_by_xpath(self.control_lookup['MiniMap.Panel.CurrencyPair'])
        self.assertEqual(control.text, ccy_pair)

        self.log.info('Step 6: Select single Trade')
        search_values = {'cpty':   'BARC',
                         'in-out': 'Out'}

        xpath = '//div[contains(@class, "row")]/div[contains(@class, "in-out")]/div[contains(@class, "badge")]/' \
                'span[text() = "{0[in-out]}"]/../../../div[contains(@class, "cpty") and text()="{0[cpty]}"]/../' \
                'div[contains(@class, "cell control")]/div[contains(@class, "input")]/input[@class="checkbox"]'.format(
            search_values)
        self.log.debug('Using xpath: {}'.format(xpath))
        demo._click_element_by_xpath(xpath)

        self.log.info('Step 7: Click the Expire button')
        demo._click_element_by_xpath(self.control_lookup['MiniMap.Trades.Expire'])

        self.log.info('Step 8: Click the Action button')
        demo._click_element_by_xpath(self.control_lookup['MiniMap.Confirmation.Action'])

        self.log.info('Step 9: Close the minimap')
        demo.browser.close()

        main_wname = '{url}app?user={user}'.format(url=self.url,
                                                   user='CITI')
        switchToWindow(demo.browser, main_wname)

        self.log.info('Step 10: Hover over user name to show drop down menu')
        control = demo.browser.find_element_by_xpath(self.control_lookup['Main.Preferences.DropDown'])
        hover = ActionChains(demo.browser).move_to_element(control)
        hover.perform()

        self.log.info('Step 11: Select the Logout menu item')
        demo._click_element_by_xpath(self.control_lookup['Main.Logout'])

        self.log.info('Step 12: Close browser')
        demo.browser.quit()

    def testUseCase8(self):
        """
        UC8: Select Single Trade -> Exercise Full -> Cancel
        """
        self.log.info('Running UC8: Select Single Trade -> Exercise Full -> Cancel')
        self.log.info('Step 1: Open {browser} and go to url:{url}'.format(
            browser=self.parameters.get_parameter('Browser'),
            url=self.url))
        demo = TestWebUser('ReceiverA', self.community, self.parameters)
        demo.browser.get(self.url)

        self.log.info('Step 2: Enter valid username')
        control = demo.browser.find_element_by_xpath(self.control_lookup['Login.Username'])
        demo._set_text_box(control, 'CITI')

        self.log.info('Step 3: Enter valid password')
        control = demo.browser.find_element_by_xpath(self.control_lookup['Login.Password'])
        demo._set_text_box(control, 'CITI')

        self.log.info('Step 4: Click the Sign In button')
        demo._click_element_by_xpath(self.control_lookup['Login.SignIn'])

        self.log.info('Check 1: Verify page loaded')
        # TODO: Detect main page has loaded

        self.log.info('Check 2: Verify name on page')
        control = demo.browser.find_element_by_xpath(self.control_lookup['Main.WelcomeUser'])
        self.assertEqual(control.text, 'Welcome, CITI')

        self.log.info('Step 5: Click on Currency Pair')
        ccy_pair = 'USDJPY'
        demo._click_element_by_xpath(self.control_lookup['Main.CurrencyPair'].format(ccy_pair=ccy_pair))

        self.log.info('Check 3: Verify minimap for currency pair is shown')
        minimap_wname = '{url}app?user={user}&pair={ccy_pair}&minimap=true'.format(url=self.url,
                                                                                   user='CITI',
                                                                                   ccy_pair=ccy_pair)
        switchToWindow(demo.browser, minimap_wname)
        control = demo.browser.find_element_by_xpath(self.control_lookup['MiniMap.Panel.CurrencyPair'])
        self.assertEqual(control.text, ccy_pair)

        self.log.info('Step 6: Select single Trade')
        search_values = {'cpty':   'BARC',
                         'in-out': 'Out'}

        xpath = '//div[contains(@class, "row")]/div[contains(@class, "in-out")]/div[contains(@class, "badge")]/' \
                'span[text() = "{0[in-out]}"]/../../../div[contains(@class, "cpty") and text()="{0[cpty]}"]/../' \
                'div[contains(@class, "cell control")]/div[contains(@class, "input")]/input[@class="checkbox"]'.format(
            search_values)
        self.log.debug('Using xpath: {}'.format(xpath))
        demo._click_element_by_xpath(xpath)

        self.log.info('Step 7: Click the Exercise Full button')
        demo._click_element_by_xpath(self.control_lookup['MiniMap.Trades.ExerciseFull'])

        self.log.info('Step 8: Click the Cancel button')
        demo._click_element_by_xpath(self.control_lookup['MiniMap.Confirmation.Cancel'])

        self.log.info('Step 9: Close the minimap')
        demo.browser.close()

        main_wname = '{url}app?user={user}'.format(url=self.url,
                                                   user='CITI')
        switchToWindow(demo.browser, main_wname)

        self.log.info('Step 10: Hover over user name to show drop down menu')
        control = demo.browser.find_element_by_xpath(self.control_lookup['Main.Preferences.DropDown'])
        hover = ActionChains(demo.browser).move_to_element(control)
        hover.perform()

        self.log.info('Step 11: Select the Logout menu item')
        demo._click_element_by_xpath(self.control_lookup['Main.Logout'])

        self.log.info('Step 12: Close browser')
        demo.browser.quit()

    def testUseCase9(self):
        """
        UC9: Select Single Trade -> Clear Selected
        """
        self.log.info('Running UC9: Select Single Trade -> Clear Selected')
        self.log.info('Step 1: Open {browser} and go to url:{url}'.format(
            browser=self.parameters.get_parameter('Browser'),
            url=self.url))
        demo = TestWebUser('ReceiverA', self.community, self.parameters)
        demo.browser.get(self.url)

        self.log.info('Step 2: Enter valid username')
        control = demo.browser.find_element_by_xpath(self.control_lookup['Login.Username'])
        demo._set_text_box(control, 'CITI')

        self.log.info('Step 3: Enter valid password')
        control = demo.browser.find_element_by_xpath(self.control_lookup['Login.Password'])
        demo._set_text_box(control, 'CITI')

        self.log.info('Step 4: Click the Sign In button')
        demo._click_element_by_xpath(self.control_lookup['Login.SignIn'])

        self.log.info('Check 1: Verify page loaded')
        # TODO: Detect main page has loaded

        self.log.info('Check 2: Verify name on page')
        control = demo.browser.find_element_by_xpath(self.control_lookup['Main.WelcomeUser'])
        self.assertEqual(control.text, 'Welcome, CITI')

        self.log.info('Step 5: Click on Currency Pair')
        ccy_pair = 'USDJPY'
        demo._click_element_by_xpath(self.control_lookup['Main.CurrencyPair'].format(ccy_pair=ccy_pair))

        self.log.info('Check 3: Verify minimap for currency pair is shown')
        minimap_wname = '{url}app?user={user}&pair={ccy_pair}&minimap=true'.format(url=self.url,
                                                                                   user='CITI',
                                                                                   ccy_pair=ccy_pair)
        switchToWindow(demo.browser, minimap_wname)
        control = demo.browser.find_element_by_xpath(self.control_lookup['MiniMap.Panel.CurrencyPair'])
        self.assertEqual(control.text, ccy_pair)

        self.log.info('Step 6: Select single Trade')
        # Note: This will only click the first element it finds.
        # TODO: Support clicking all elements which match criteria
        search_values = {'cpty':   'JPM',
                         'in-out': 'In'}

        # TODO: Intelligent building of Search xpath
        xpath = '//div[contains(@class, "row")]/div[contains(@class, "in-out")]/div[contains(@class, "badge")]/' \
                'span[text() = "{0[in-out]}"]/../../../div[contains(@class, "cpty") and text()="{0[cpty]}"]/../' \
                'div[contains(@class, "cell control")]/div[contains(@class, "input")]/input[@class="checkbox"]'.format(
            search_values)
        self.log.debug('Using xpath: {}'.format(xpath))
        demo._click_element_by_xpath(xpath)

        self.log.info('Step 7: Click the Clear Selected button')
        demo._click_element_by_xpath(self.control_lookup['MiniMap.Trades.ClearSelected'])

        self.log.info('Step 8: Close the minimap')
        demo.browser.close()

        main_wname = '{url}app?user={user}'.format(url=self.url,
                                                   user='CITI')
        switchToWindow(demo.browser, main_wname)

        self.log.info('Step 9: Hover over user name to show drop down menu')
        control = demo.browser.find_element_by_xpath(self.control_lookup['Main.Preferences.DropDown'])
        hover = ActionChains(demo.browser).move_to_element(control)
        hover.perform()

        self.log.info('Step 10: Select the Logout menu item')
        demo._click_element_by_xpath(self.control_lookup['Main.Logout'])

        self.log.info('Step 11: Close browser')
        demo.browser.quit()

    def testUseCase10(self):
        """
        UC10: Get a single rows data values
        """
        self.log.info('Running UC10: Get a single rows data values')
        self.log.info('Step 1: Open {browser} and go to url:{url}'.format(
            browser=self.parameters.get_parameter('Browser'),
            url=self.url))
        demo = TestWebUser('ReceiverA', self.community, self.parameters)
        demo.browser.get(self.url)

        self.log.info('Step 2: Enter valid username')
        control = demo.browser.find_element_by_xpath(self.control_lookup['Login.Username'])
        demo._set_text_box(control, 'CITI')

        self.log.info('Step 3: Enter valid password')
        control = demo.browser.find_element_by_xpath(self.control_lookup['Login.Password'])
        demo._set_text_box(control, 'CITI')

        self.log.info('Step 4: Click the Sign In button')
        demo._click_element_by_xpath(self.control_lookup['Login.SignIn'])

        self.log.info('Check 1: Verify page loaded')
        # TODO: Detect main page has loaded

        self.log.info('Check 2: Verify name on page')
        control = demo.browser.find_element_by_xpath(self.control_lookup['Main.WelcomeUser'])
        self.assertEqual(control.text, 'Welcome, CITI')

        self.log.info('Step 5: Click on Currency Pair')
        ccy_pair = 'EURJPY'
        demo._click_element_by_xpath(self.control_lookup['Main.CurrencyPair'].format(ccy_pair=ccy_pair))

        self.log.info('Check 3: Verify minimap for currency pair is shown')
        minimap_wname = '{url}app?user={user}&pair={ccy_pair}&minimap=true'.format(url=self.url,
                                                                                   user='CITI',
                                                                                   ccy_pair=ccy_pair)
        switchToWindow(demo.browser, minimap_wname)
        control = demo.browser.find_element_by_xpath(self.control_lookup['MiniMap.Panel.CurrencyPair'])
        self.assertEqual(control.text, ccy_pair)

        self.log.info('Step 6: Filter by Pending')
        filter_by = 'Pending'
        control = demo.browser.find_element_by_xpath(self.control_lookup['MiniMap.Filter.Menu'])
        hover = ActionChains(demo.browser).move_to_element(control)
        hover.perform()
        demo._click_element_by_xpath(self.control_lookup['MiniMap.Filter.Select'].format(select=filter_by))

        self.log.info('Step 7: Select required trade ')
        ####
        # Find the row matching search criteria and click its checkbox
        #
        search_values = {'cpty':   'HSBC',
                         'p-c':    'CALL'}

        # TODO: Intelligent building of Search xpath
        xpath = '//div[contains(@class, "row")]/div[contains(@class, "p-c") and text()="{0[p-c]}"]/../' \
                'div[contains(@class, "cpty") and text()="{0[cpty]}"]/../div[contains(@class, "cell control")]/' \
                'div[@class="input-group-addon"]/input[@class="checkbox"]'.format(search_values)

        self.log.debug('Using xpath: {}'.format(xpath))
        demo._click_element_by_xpath(xpath)

        self.log.info('Step 8: Close the minimap')
        demo.browser.close()

        main_wname = '{url}app?user={user}'.format(url=self.url,
                                                   user='CITI')
        switchToWindow(demo.browser, main_wname)

        self.log.info('Step 9: Hover over user name to show drop down menu')
        control = demo.browser.find_element_by_xpath(self.control_lookup['Main.Preferences.DropDown'])
        hover = ActionChains(demo.browser).move_to_element(control)
        hover.perform()

        self.log.info('Step 10: Select the Logout menu item')
        demo._click_element_by_xpath(self.control_lookup['Main.Logout'])

        self.log.info('Step 11: Close browser')
        demo.browser.quit()

    def testUseCase11(self):
        """
        UC11: Blotter stuff
        """
        self.log.info('Running UC11: Blotter Stuff')
        self.log.info('Step 1: Open {browser} and go to url:{url}'.format(
            browser=self.parameters.get_parameter('Browser'),
            url=self.url))
        demo = TestWebUser('ReceiverA', self.community, self.parameters)
        demo.browser.get(self.url)

        self.log.info('Step 2: Enter valid username')
        control = demo.browser.find_element_by_xpath(self.control_lookup['Login.Username'])
        demo._set_text_box(control, 'CITI')

        self.log.info('Step 3: Enter valid password')
        control = demo.browser.find_element_by_xpath(self.control_lookup['Login.Password'])
        demo._set_text_box(control, 'CITI')

        self.log.info('Step 4: Click the Sign In button')
        demo._click_element_by_xpath(self.control_lookup['Login.SignIn'])

        self.log.info('Check 1: Verify page loaded')
        # TODO: Detect main page has loaded

        self.log.info('Check 2: Verify name on page')
        control = demo.browser.find_element_by_xpath(self.control_lookup['Main.WelcomeUser'])
        self.assertEqual(control.text, 'Welcome, CITI')

        self.log.info('Step 5: Expand the Blotter')
        demo._click_element_by_xpath(self.control_lookup['Blotter.Expand'])

        self.log.info('Step 6: Filter by Currency Pair')
        currency_pair = 'GBPUSD'
        control = demo.browser.find_element_by_xpath(self.control_lookup['Blotter.CurrencyPair.Menu'])
        hover = ActionChains(demo.browser).move_to_element(control)
        hover.perform()
        demo._click_element_by_xpath(self.control_lookup['Blotter.CurrencyPair.Select'].format(select=currency_pair))

        self.log.info('Step 7: Filter by Pending')
        filter_by = 'Pending'
        control = demo.browser.find_element_by_xpath(self.control_lookup['Blotter.Filter.Menu'])
        hover = ActionChains(demo.browser).move_to_element(control)
        hover.perform()
        demo._click_element_by_xpath(self.control_lookup['Blotter.Filter.Select'].format(select=filter_by))

        self.log.info('Step 8: Filter by Confirmed Status')
        status = 'Confirmed'
        control = demo.browser.find_element_by_xpath(self.control_lookup['Blotter.Status.Menu'])
        hover = ActionChains(demo.browser).move_to_element(control)
        hover.perform()
        demo._click_element_by_xpath(self.control_lookup['Blotter.Status.Select'].format(select=status))

        self.log.info('Step 9: Select trade')
        search_values = {'cpty':        'BARC',
                         'bought-sold': 'Bought'}

        # TODO: Intelligent building of Search xpath
        xpath = '//div[contains(@class, "row")]/div[contains(@class, "bought-sold") and text()="{0[bought-sold]}"]/..' \
                '/div[contains(@class, "cpty") and text()="{0[cpty]}"]/../div[contains(@class, "cell control")]' \
                '/div[@class="input-group-addon"]/input[@class="checkbox"]'.format(search_values)

        self.log.debug('Using xpath: {}'.format(xpath))
        demo._click_element_by_xpath(xpath)

        self.log.info('Step 10: Perform a full exercise')
        demo._click_element_by_xpath(self.control_lookup['MiniMap.Trades.ExerciseFull'])

        self.log.info('Step 11: Click the Action button')
        demo._click_element_by_xpath(self.control_lookup['Blotter.Confirmation.Action'])

        self.log.info('Step 12: Reset Status Filter')
        demo._click_element_by_xpath(self.control_lookup['Blotter.Status.Reset'])

        self.log.info('Step 13: Reset Filter')
        demo._click_element_by_xpath(self.control_lookup['Blotter.Filter.Reset'])

        self.log.info('Step 14: Reset Currency Pair Filter')
        demo._click_element_by_xpath(self.control_lookup['Blotter.CurrencyPair.Reset'])

        self.log.info('Step 15: Collapse the Blotter')
        demo._click_element_by_xpath(self.control_lookup['Blotter.Collapse'])

        self.log.info('Step 16: Hover over user name to show drop down menu')
        control = demo.browser.find_element_by_xpath(self.control_lookup['Main.Preferences.DropDown'])
        hover = ActionChains(demo.browser).move_to_element(control)
        hover.perform()

        self.log.info('Step 17: Select the Logout menu item')
        demo._click_element_by_xpath(self.control_lookup['Main.Logout'])

        self.log.info('Step 18: Close browser')
        demo.browser.quit()

    def testUseCase12(self):
        """
        UC12: Multiple Users
        """
        self.log.info('Running UC12: Multiple Users')
        self.log.info('Step 1: CITI -> Open {browser} and go to url:{url}'.format(
            browser=self.parameters.get_parameter('Browser'),
            url=self.url))
        demoCITI = TestWebUser('ReceiverA', self.community, self.parameters)
        demoCITI.browser.get(self.url)

        self.log.info('Step 2: CITI -> Enter valid username')
        control = demoCITI.browser.find_element_by_xpath(self.control_lookup['Login.Username'])
        demoCITI._set_text_box(control, 'CITI')

        self.log.info('Step 3: CITI -> Enter valid password')
        control = demoCITI.browser.find_element_by_xpath(self.control_lookup['Login.Password'])
        demoCITI._set_text_box(control, 'CITI')

        self.log.info('Step 4: CITI -> Click the Sign In button')
        demoCITI._click_element_by_xpath(self.control_lookup['Login.SignIn'])

        self.log.info('Check 1: CITI -> Verify page loaded')
        # TODO: Detect main page has loaded

        self.log.info('Check 2: CITI -> Verify name on page')
        control = demoCITI.browser.find_element_by_xpath(self.control_lookup['Main.WelcomeUser'])
        self.assertEqual(control.text, 'Welcome, CITI')

        self.log.info('Step 5: BARC -> Open {browser} and go to url:{url}'.format(
            browser=self.parameters.get_parameter('Browser'),
            url=self.url))
        demoBARC = TestWebUser('ReceiverA', self.community, self.parameters)
        demoBARC.browser.get(self.url)

        self.log.info('Step 6: BARC -> Enter valid username')
        control = demoBARC.browser.find_element_by_xpath(self.control_lookup['Login.Username'])
        demoBARC._set_text_box(control, 'BARC')

        self.log.info('Step 7: BARC -> Enter valid password')
        control = demoBARC.browser.find_element_by_xpath(self.control_lookup['Login.Password'])
        demoBARC._set_text_box(control, 'BARC')

        self.log.info('Step 8: BARC -> Click the Sign In button')
        demoBARC._click_element_by_xpath(self.control_lookup['Login.SignIn'])

        self.log.info('Check 3: BARC -> Verify page loaded')
        # TODO: Detect main page has loaded

        self.log.info('Check 4: BARC -> Verify name on page')
        control = demoBARC.browser.find_element_by_xpath(self.control_lookup['Main.WelcomeUser'])
        self.assertEqual(control.text, 'Welcome, BARC')

        self.log.info('Step 9: CITI -> Expand the Blotter')
        demoCITI._click_element_by_xpath(self.control_lookup['Blotter.Expand'])

        self.log.info('Step 10: CITI -> Filter by Currency Pair')
        currency_pair = 'EURGBP'
        control = demoCITI.browser.find_element_by_xpath(self.control_lookup['Blotter.CurrencyPair.Menu'])
        hover = ActionChains(demoCITI.browser).move_to_element(control)
        hover.perform()
        demoCITI._click_element_by_xpath(self.control_lookup['Blotter.CurrencyPair.Select'].format(
            select=currency_pair))

        self.log.info('Step 11: CITI -> Filter by Pending')
        filter_by = 'Pending'
        control = demoCITI.browser.find_element_by_xpath(self.control_lookup['Blotter.Filter.Menu'])
        hover = ActionChains(demoCITI.browser).move_to_element(control)
        hover.perform()
        demoCITI._click_element_by_xpath(self.control_lookup['Blotter.Filter.Select'].format(select=filter_by))

        self.log.info('Step 12: CITI -> Filter by Confirmed Status')
        status = 'Confirmed'
        control = demoCITI.browser.find_element_by_xpath(self.control_lookup['Blotter.Status.Menu'])
        hover = ActionChains(demoCITI.browser).move_to_element(control)
        hover.perform()
        demoCITI._click_element_by_xpath(self.control_lookup['Blotter.Status.Select'].format(select=status))

        self.log.info('Step 13: CITI -> Get trade info')
        search_values = {'cpty':        'BARC',
                         'bought-sold': 'Bought'}
        xpath = '//div[contains(@class, "row")]/div[contains(@class, "bought-sold") and text()="{0[bought-sold]}"]/..' \
                '/div[contains(@class, "cpty") and text()="{0[cpty]}"]/..' \
                '/div[contains(@class, "cell numeric n-base")]'.format(search_values)
        notional = demoCITI.browser.find_element_by_xpath(xpath).text
        xpath = '//div[contains(@class, "row")]/div[contains(@class, "bought-sold") and text()="{0[bought-sold]}"]/..' \
                '/div[contains(@class, "cpty") and text()="{0[cpty]}"]/..' \
                '/div[contains(@class, "cell numeric strike")]'.format(search_values)
        strike = demoCITI.browser.find_element_by_xpath(xpath).text

        print 'Notional = {} and Strike = {}'.format(notional, strike)

        # Get the Strike price and Notional for the required trade
        xpath = '//div[contains(@class, "row")]/div[contains(@class, "bought-sold") and text()="{0[bought-sold]}"]/..' \
                '/div[contains(@class, "cpty") and text()="{0[cpty]}"]/../div[contains(@class, "cell control")]' \
                '/div[@class="input-group-addon"]/input[@class="checkbox"]'.format(search_values)

        self.log.info('Step 14: CITI -> Select trade')
        # TODO: Intelligent building of Search xpath
        xpath = '//div[contains(@class, "row")]/div[contains(@class, "bought-sold") and text()="{0[bought-sold]}"]/..' \
                '/div[contains(@class, "cpty") and text()="{0[cpty]}"]/../div[contains(@class, "cell control")]' \
                '/div[@class="input-group-addon"]/input[@class="checkbox"]'.format(search_values)
        demoCITI._click_element_by_xpath(xpath)

        self.log.info('Step 15: CITI -> Perform a full exercise')
        demoCITI._click_element_by_xpath(self.control_lookup['MiniMap.Trades.ExerciseFull'])

        self.log.info('Step 16: CITI -> Click the Action button')
        demoCITI._click_element_by_xpath(self.control_lookup['Blotter.Confirmation.Action'])

        self.log.info('Step 17: BARC -> Expand the Blotter')
        demoBARC._click_element_by_xpath(self.control_lookup['Blotter.Expand'])

        self.log.info('Step 18: BARC -> Filter by Currency Pair')
        currency_pair = 'EURGBP'
        control = demoBARC.browser.find_element_by_xpath(self.control_lookup['Blotter.CurrencyPair.Menu'])
        hover = ActionChains(demoBARC.browser).move_to_element(control)
        hover.perform()
        demoBARC._click_element_by_xpath(self.control_lookup['Blotter.CurrencyPair.Select'].format(
            select=currency_pair))

        self.log.info('Step 19: BARC -> Filter by Exercised')
        filter_by = 'Exercised'
        control = demoBARC.browser.find_element_by_xpath(self.control_lookup['Blotter.Filter.Menu'])
        hover = ActionChains(demoBARC.browser).move_to_element(control)
        hover.perform()
        demoBARC._click_element_by_xpath(self.control_lookup['Blotter.Filter.Select'].format(select=filter_by))

        self.log.info('Step 20: BARC -> Filter by Confirmed Status')
        status = 'Confirmed'
        control = demoBARC.browser.find_element_by_xpath(self.control_lookup['Blotter.Status.Menu'])
        hover = ActionChains(demoBARC.browser).move_to_element(control)
        hover.perform()
        demoBARC._click_element_by_xpath(self.control_lookup['Blotter.Status.Select'].format(select=status))

        self.log.info('Check 5: BARC verifies trade')
        search_values = {'cpty':     'CITI',
                         'notional': notional,
                         'strike':   strike}
        xpath = '//div[contains(@class, "row")]' \
                '/div[contains(@class, "cell numeric strike") and text()="{0[strike]}"]/..' \
                '/div[contains(@class, "cpty") and text()="{0[cpty]}"]/..' \
                '/div[contains(@class, "cell numeric n-base") and text()="{0[notional]}"]'.format(search_values)
        trade = demoBARC.browser.find_element_by_xpath(xpath).text
        self.assertEqual(trade, search_values['notional'])

        self.log.info('Step 21: BARC -> Hover over user name to show drop down menu')
        control = demoBARC.browser.find_element_by_xpath(self.control_lookup['Main.Preferences.DropDown'])
        hover = ActionChains(demoBARC.browser).move_to_element(control)
        hover.perform()

        self.log.info('Step 22: BARC -> Select the Logout menu item')
        demoBARC._click_element_by_xpath(self.control_lookup['Main.Logout'])

        self.log.info('Step 23: BARC -> Close browser')
        demoBARC.browser.quit()

        self.log.info('Step 24: CITI -> Hover over user name to show drop down menu')
        control = demoCITI.browser.find_element_by_xpath(self.control_lookup['Main.Preferences.DropDown'])
        hover = ActionChains(demoCITI.browser).move_to_element(control)
        hover.perform()

        self.log.info('Step 25: CITI -> Select the Logout menu item')
        demoCITI._click_element_by_xpath(self.control_lookup['Main.Logout'])

        self.log.info('Step 26: CITI -> Close browser')
        demoCITI.browser.quit()


if __name__ == '__main__':
    unittest.main()


