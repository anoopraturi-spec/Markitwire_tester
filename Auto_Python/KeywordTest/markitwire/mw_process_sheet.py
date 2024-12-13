import mw_entity_type
from mw_api_user import ApiUser
from mw_ss_user import SingleSidedUser
from tc_web_rest_user import TCWebRestUser
from tc_web_rest_end_user import TCWebRestEndUser
from mw_ops_web_user import OpsWebUser
from mw_ops_rest_user import OpsRestUser
from core.logs import logged
from core.process_sheet import ProcessSheet



class MWProcessSheet(ProcessSheet):
    """ MarkitWire process sheet class. """

    def __init__(self, process_sheet, community, products, parameters, process_functions, read_db, permission_db):
        super(MWProcessSheet, self).__init__(process_sheet, parameters, process_functions)
        self.community = community
        self.products = products
        self.read_db = read_db
        self.permission_db = permission_db

    @logged()
    def get_user_object(self, user):
        """ Gets the user object in the community for the specified user. """

        user_object = self.community.property_of_user(user, 'UserObject')

        if user_object:
            return user_object

        app_type = self.community.app_type_of_user(user)

        user_object = self.get_user_object_instance(user, app_type)

        self.community.set_property_of_user(user, 'UserObject', user_object)

        return user_object

    def get_user_object_instance(self, user, app_type):
        if app_type == mw_entity_type.AT_PYCOM:
            return ApiUser(user, self.community, self.products, self.parameters, self.read_db, self.permission_db)
        elif app_type == mw_entity_type.AT_NONE:
            return SingleSidedUser(user, self.community)
        elif app_type == mw_entity_type.AT_OPS_WIRE:
            return OpsWebUser(user, self.community, self.products, self.parameters)
        elif app_type == mw_entity_type.AT_TCCLIENT:
            return TCWebRestUser(user, self.community, self.products, self.parameters, self.read_db)
        elif app_type == mw_entity_type.AT_WEB:
            return TCWebRestEndUser(user, self.community, self.products, self.parameters, self.read_db)
        elif app_type == mw_entity_type.AT_OPS_WEB_API:
            return OpsRestUser(user, self.community, self.products, self.parameters)
        else:
            raise Exception('Unsupported application type {app_type} '
                            'for user {user}'.format(app_type=mw_entity_type.app_type_description(app_type),
                                                     user=user))

    @logged()
    def end_user_sessions(self):
        """ End all of the active user sessions. """
        for user in self.community.user_mappings.get_user_aliases():
            if self.community.property_of_user(user, 'UserObject'):
                instance = self.community.property_of_user(user, 'UserObject')
                if hasattr(instance, 'session') and hasattr(instance.session, 'lh') and instance.session.lh.value:
                    self.log.info('Logout {user}'.format(user=user))
                    instance.session.Logout()
                    instance.session.Disconnect()
                elif hasattr(instance, 'selenium') and hasattr(instance.selenium, 'stop'):
                    instance.selenium.stop()
                elif isinstance(instance, (OpsRestUser, TCWebRestUser, TCWebRestEndUser)):
                    instance.Logout()


    def execute_step(self, step):

        arguments = step.build_arguments(step.params)

        if 'User' in arguments:
            test_step = "{u} - {s} - arguments: {ar}".format(u=arguments['User'], s=step.action, ar=arguments)
        else:
            test_step = "{s} {ar}".format(s=step.action, ar=arguments)

        self.parameters.get_parameter("json_result")['testresult']['test_steps'].append(test_step)

        if step.action == 'SetUserAppType':
            user_object = self.get_user_object_instance(arguments['User'], arguments['AppType'])
            self.community.set_property_of_user(arguments['User'], 'UserObject', user_object)
        else:
            super(MWProcessSheet, self).execute_step(step)


