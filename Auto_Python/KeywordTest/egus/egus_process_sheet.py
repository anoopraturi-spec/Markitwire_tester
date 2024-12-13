from core.logs import Logger, logged
from core.process_sheet import ProcessSheet

from egus_webui_user import EGUSWEBUser
#from egus_xml_message import MessageRecord



class EGUSProcessSheet(ProcessSheet):
    """
    Implementation of the ProcessSheet class for EGUS Tests
    """
    def __init__(self, process_sheet, community, parameters, process_functions):
        """
        Initialisation method
        """
        self.log = Logger().get_logger()
        super(EGUSProcessSheet, self).__init__(process_sheet, parameters, process_functions)
        self.community = community


    @logged()
    def get_user_object(self, user, action):
        """
        Returns the user object from the community for the specified user
        """
        user_object = self.community.get_property_of_user(user, 'UserObject')

        if user_object and action != 'Login':
            return user_object

        app_type = self.community.get_app_type_of_user(user)

        user_object = EGUSWEBUser(user, self.community, self.parameters)

        self.community.set_property_of_user(user, 'UserObject', user_object)

        return user_object

    @logged()
    def end_user_sessions(self):
        """
        Called in the event of an exception being raised to logout all users
        """
        # TODO: Logout WSAPI sessions if test fails
        for user in self.community.user_mappings.get_user_aliases():
            if self.community.property_of_user(user, 'UserObject'):
                instance = self.community.property_of_user(user, 'UserObject')
                if hasattr(instance, 'Logout'):
                    self.log.info('Logout {user}'.format(user=user))
                    instance.Logout(user)

    def execute_step(self, step):
        """ Execute a step in the process sheet. """

        arguments = step.build_arguments(step.params)

        self.log.info('[{action}]: {arguments}'.format(action=step.action, arguments=arguments))

        if 'User' in arguments:
            user_object = self.get_user_object(arguments['User'],step.action)

            try:
                # Call the function with the name step.action (e.g. Login) from the user object
                result = getattr(user_object, step.action)(**arguments)
            except Exception as e:
                self.log.error('{e}'.format(e=e.message))
                self.end_user_sessions()
                raise
        else:
            # If it's not a call to a user function call the function from the framework
            result = getattr(self.process_functions, step.action)(**arguments)

            if step.action == 'ExternalCommunitySetup':
                self.community = result

        self.parameters.add_parameter(step.result, result)