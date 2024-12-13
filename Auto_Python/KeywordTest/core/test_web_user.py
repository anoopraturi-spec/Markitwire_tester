import test_user
import time
from selenium import webdriver
from selenium.webdriver.common.keys import Keys
from selenium.common.exceptions import WebDriverException
from logs import logged


class TestWebUser(test_user.TestUser):
    """ Base class to provide common functionality for selenium based web test users. """

    def __init__(self, user, community, parameters):
        super(TestWebUser, self).__init__(user, community)

        self.parameters = parameters
        self.base_path = self.parameters.get_parameter('BasePath')

        browser = self.parameters.get_parameter('Browser')

        if browser == 'Chrome':
            self.browser = webdriver.Chrome()
        elif browser == 'Firefox':
            self.browser = webdriver.Firefox()
        elif browser == 'Internet Explorer':
            self.browser = webdriver.Ie()

        self.browser.implicitly_wait(30)

        self.browser.maximize_window()

    @logged()
    def _set_text_box(self, text_box, value):
        """ Set the value of the text box identified by text_box to value. """

        self._clear_text_box(text_box)

        text_box.send_keys(value)

    def _set_text_box_by_xpath(self, xpath, value):
        """ Set the value of the text box identified by xpath to value """
        self._set_text_box(self.browser.find_element_by_xpath(xpath), value)

    @logged()
    def _clear_text_box(self, text_box):
        """ Clear the value of the text box identified by text_box. """

        text_box.send_keys(Keys.HOME)
        text_box.send_keys(Keys.SHIFT, Keys.END)
        text_box.send_keys(Keys.DELETE)

    @logged()
    def _click_element_by_xpath(self, xpath):
        """ Click the element identified by xpath. """

        self._click(self.browser.find_element_by_xpath(xpath))

    @logged()
    def _click_element_by_css_selector(self, css_selector):
        """ Click the element identified by css_selector. """

        self._click(self.browser.find_element_by_css_selector(css_selector))

    @logged()
    def _click_element_by_id(self, identifier):
        """ Click the element identified by identifier. """

        self._click(self.browser.find_element_by_id(identifier))

    @logged()
    def _click(self, element):
        """ Click the element. """

        self._retry_action(element, 'click')

    @logged()
    def _retry_action(self, element, action, *args):
        """ Perform action on element.  Pass *args to the action function.

            In exception conditions, keep retrying the action until either no exception occurs or the timeout expires.
        """

        start = time.time()

        exception = None
        while time.time() - start < 30:
            try:
                self._move_to_element(element)
                return getattr(element, action)(*args)
            except WebDriverException as e:
                self.log.info('Retrying due to exception {msg}'.format(msg=e.msg))
                time.sleep(0.5)
                exception = e

        self._save_screenshot()
        raise exception

    @logged()
    def _move_to_element(self, element):
        """ Scroll the web browser so that element is in view. """

        webdriver.ActionChains(self.browser).move_to_element(element)

    @logged()
    def _save_screenshot(self):
        """ Save a screenshot of the web browser. """

        filename = self.logger.instance.get_screenshot_filename()

        self.log.info('Saved screenshot at {filename}'.format(filename=filename))

        self.browser.save_screenshot(filename)

    @logged()
    def _get_text_of_control_by_xpath(self, xpath):
        """ Returns the value of the text property of the control identified by xpath """
        return self.browser.find_element_by_xpath(xpath).text

    @logged()
    def _get_browser_title(self):
        """ Returns the value of the title property of the current browser instance """
        return self.browser.title

    @logged()
    def _get_webelement_color(self, xpath):
        """
        Extract the color of the web element present in the UI
        """
        return self.browser.find_element_by_xpath(xpath).value_of_css_property('Color')

    @logged()
    def _perform_rt_mouse_click(self, select_trade):
        """
        Perform right click mouse operation
        """
        return webdriver.ActionChains(self.browser).context_click(select_trade).perform()