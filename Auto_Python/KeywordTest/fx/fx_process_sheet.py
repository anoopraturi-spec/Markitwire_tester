from core.logs import Logger, logged
from core.process_sheet import ProcessSheet

from fx_mq_user import FXMQInterface
from fx_wsapi_user import FXWSAPIUser
from fx_webui_user import FXWSGUIUser
from fx_xml_message import MessageRecord



class FXProcessSheet(ProcessSheet):
    """
    Implementation of the ProcessSheet class for FX Tests
    """
    def __init__(self, process_sheet, community, products, parameters, process_functions, read_db=None):
        """
        Initialisation method
        """
        self.log = Logger().get_logger()
        super(FXProcessSheet, self).__init__(process_sheet, parameters, process_functions)
        self.community = community
        self.products = products
        self.message_record = MessageRecord()
        self.read_db = read_db


    @logged()
    def get_user_object(self, user):
        """
        Returns the user object from the community for the specified user
        """
        user_object = self.community.get_property_of_user(user, 'UserObject')

        if user_object:
            return user_object

        app_type = self.community.get_app_type_of_user(user)
        if app_type == 'FX_MQ':
            user_object = FXMQInterface(user, self.community, self.products, self.parameters, self.message_record)
        elif app_type == 'FX_WSAPI':
            user_object = FXWSAPIUser(user, self.community, self.products, self.parameters, self.message_record, self.read_db)
        elif app_type == 'FX_WSGUI':
            user_object = FXWSGUIUser(user, self.community, self.parameters)
        elif app_type == 'FX_STD_MQ':
            user_object = FXMQInterface(user, self.community, self.products, self.parameters, self.message_record)

        else:
            pass

        self.community.set_property_of_user(user, 'UserObject', user_object)

        return user_object

    @logged()
    def end_user_sessions(self):
        """
        Called in the event of an exception being raised to logout all users
        """
        self.log.debug('*'*60)
        self.log.debug('*'*60)
        self.log.debug('*'*60)
        # TODO: Logout WSAPI sessions if test fails
        for user in self.community.user_mappings.get_user_aliases():
            if self.community.property_of_user(user, 'UserObject'):
                instance = self.community.property_of_user(user, 'UserObject')
                if hasattr(instance, 'Logout'):
                    self.log.info('Logout {user}'.format(user=user))
                    instance.Logout(user)

    @logged()
    def execute_step(self, step):

        arguments = step.build_arguments(step.params)

        if 'User' in arguments:
            test_step = "{u} - {s} - arguments: {ar}".format(u=arguments['User'], s=step.action, ar=arguments)
        else:
            test_step = "{s} {ar}".format(s=step.action, ar=arguments)

        self.parameters.get_parameter("json_result")['testresult']['test_steps'].append(test_step)

        super(FXProcessSheet, self).execute_step(step)