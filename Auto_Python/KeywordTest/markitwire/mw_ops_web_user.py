import time
from core import test_web_user
from core.logs import logged
from core import utils


class OpsWebUser(test_web_user.TestWebUser):
    """ A class used to test an OpsWire user via selenium.

        selenium core functions provided by test_web_user.TestWebUser base class.
    """

    def __init__(self, user, community, products, parameters):
        super(OpsWebUser, self).__init__(user, community, parameters)

        self.products = products

    @logged()
    def Login(self, User=None):
        """ Login to the OpsWire user. """

        url = 'http://opswire-test.mserv.local/#/login'

        self.log.info('Connect to {url}'.format(url=url))

        self.browser.get(url)

        #username = self.community.property_of_user(self.user, 'UserName')

        #self._set_text_box(self.browser.find_element_by_id('MW-LoginDlg-Username'), username)

        #password = self.community.property_of_user(self.user, 'Password')

        #self._set_text_box(self.browser.find_element_by_id('MW-LoginDlg-Password'), password)
        self._click_element_by_xpath('//button[text()="Sign in"]')

    @logged()
    def OpsCheckUsersTable(self, Filter, Check, User=None):
        """ Check the Users table in OpsWire. """

        self._click_home()

        self._clear_filters()

        for f in Filter.split(';'):
            name, value = f.split('=')

            self._set_filter(name, value)

        rows = self._get_users_table_cells()

        for row in rows:
            for c in Check.split(';'):
                name, value = c.split('=')

                try:
                    utils.check_value('Check user table {name} column'.format(name=name), value, row[name].text)
                except:
                    self._save_screenshot()
                    raise

    @logged()
    def OpsEditUser(self, Username, Changes, User=None):
        """ Edit the User in OpsWire. """

        self._open_user(Username)

        self._click_user_edit()

        for c in Changes.split(';'):
            name, value = c.split('=')

            self._edit_user_attribute(name, value)

        self._click_user_save()

        # Wait for changes to take effect
        time.sleep(5)

    @logged()
    def _open_user(self, username):
        """ Open the User in OpsWire for editing. """

        self._clear_filters()

        self._set_filter('Name', username)

        rows = self._get_users_table_cells()

        utils.check_value('Check one row was returned', 1, len(rows))

        utils.check_value('Check the correct user is displayed', username, rows[0]['Name'].text)

        self._click(rows[0]['Name'])

    @logged()
    def _set_filter(self, name, value):
        """ Set a filter in the Users table in OpsWire. """

        grid = self.browser.find_element_by_xpath('//div[@class="gridHolder"]')

        header = grid.find_element_by_xpath('.//div[@class="ngHeaderContainer"]')

        filter_text_box = header.find_element_by_xpath('.//input[../../div/div[text()="{name}"]]'.format(name=name))

        self._set_text_box(filter_text_box, value)

    @logged()
    def _clear_filters(self):
        """ Clear the filters for the Users table in OpsWire. """

        header = self.browser.find_element_by_xpath('//div[@class="ngHeaderContainer"]')

        filters = header.find_elements_by_xpath('.//input')

        for f in filters:
            self._clear_text_box(f)

    @logged()
    def _get_users_table_cells(self):
        """ Get the data in Users table in OpsWire. """

        header = self.browser.find_element_by_xpath('//div[@class="ngHeaderContainer"]')

        headers = [c.text for c in header.find_elements_by_xpath('.//div[starts-with(@class, "ngHeaderText")]')]

        grid = self.browser.find_element_by_xpath('//div[@class="gridHolder"]')

        rows = grid.find_elements_by_xpath('//div[@ng-style="rowStyle(row)"]')

        result = []
        for r in rows:
            columns = r.find_elements_by_xpath('.//div[@ng-class="col.colIndex()"]/*[@class="ng-binding"]')
            row = {}
            for i in range(0, len(columns)):
                row[headers[i]] = columns[i]

            result.append(row)

        return result

    @logged()
    def _click_home(self):
        """ Click the home button in OpsWire. """

        self._click_element_by_xpath('//div[@class="user-System-Menu"]/p/a[contains(text(), "Home")]')

    @logged()
    def _click_user_edit(self):
        """ Click the edit button in OpsWire. """

        self._click_user_action('edit')

    @logged()
    def _click_user_save(self):
        """ Click the save button in OpsWire. """

        self._click_user_action('save')

    @logged()
    def _click_user_cancel(self):
        """ Click the cancel button in the user edit screen in OpsWire. """

        self._click_user_action('cancel')

    @logged()
    def _click_user_action(self, action):
        """ Click the specified action button in the user edit screen in OpsWire. """

        xpath = '//div[@id="userDetailsTable"]/ul/li/a[@ng-click="{action}Action()"]'.format(action=action)

        self._click_element_by_xpath(xpath)

    @logged()
    def _edit_user_attribute(self, attribute, value):
        """ Edit the attribute of the user in OpsWire. """

        attributes = {'User Name': 'userName',
                      'Full Name': 'userFullName',
                      'Email': 'userEmail',
                      'Phone': 'userPhone'}

        text_box = self.browser.find_element_by_name('userDetailsForm').find_element_by_name(attributes[attribute])

        self._set_text_box(text_box, value)



