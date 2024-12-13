from markitwire import mw_entity_type
from core.logs import logged
from core.process_sheet import ProcessSheet
from core.utils import AutoAssertionError


class MWTestSetProcessSheet(ProcessSheet):
    """ A version of the class used to work out what users were used for test coverage reporting. """

    def __init__(self, process_sheet, community, products, parameters, process_functions):
        super(MWTestSetProcessSheet, self).__init__(process_sheet, parameters, process_functions)
        self.community = community
        self.products = products
        self.used_users = []

    def add_used_user(self, user):
        if user not in self.used_users:
            self.used_users.append(user)

    def get_used_users(self):
        self.used_users.sort()
        return self.used_users

    @logged()
    def add_user_user_app_type(self, user):
        """ Overridden version of the method which works out what app_type was used and adds it to list of users. """

        if user == 'AllUsers':
            return

        app_type = self.community.app_type_of_user(user)

        if app_type == mw_entity_type.AT_PYCOM:
            self.add_used_user('API')
        elif app_type == mw_entity_type.AT_NONE:
            self.add_used_user('SS')
        elif app_type == mw_entity_type.AT_OPS_WIRE:
            self.add_used_user('OPS')
        elif app_type == mw_entity_type.AT_TCCLIENT:
            self.add_used_user('GUI')
        elif app_type == mw_entity_type.AT_TC_WEB_API:
            self.add_used_user('WEB')
        elif app_type == mw_entity_type.AT_WEB:
            self.add_used_user('EU')
        elif app_type == mw_entity_type.AT_MTM_NEW:
            self.add_used_user('MTM')
        else:
            print 'Unknown app_type {app_type} of user {user}'.format(app_type=app_type, user=user)

    def execute_step(self, step):
        """ Overridden version of the method which works out the app type of the user if it has a 'User' argument. """

        try:
            arguments = step.build_arguments(step.params)
        except AutoAssertionError:
            arguments = {}

        if 'User' in arguments:
            # These functions are called with a User parameter in process sheets
            # Even though they shouldn't as they don't use the parameter
            # Therefore ignore the functions
            if step.action in ['GetTradeInputFileName',
                               'GetTradeInputFilePath',
                               'AdjustTradeDate',
                               'GetCommunityPrefixFromUsername']:
                return

            self.add_user_user_app_type(arguments['User'])
        elif step.action == 'ExternalCommunitySetup':
            try:
                self.community = self.process_functions.ExternalCommunitySetup(**arguments)
            except IOError:
                self.log.warning('ExternalCommunity setup failed because it could not find the file')

    def check_execute_step(self, step):
        """ Overridden version of the method which ignores the ExecuteIfTrue statements. """
        return True
