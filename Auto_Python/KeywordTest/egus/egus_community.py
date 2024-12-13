
import re

from core.community import Community
from core.logs import Logger, logged
from core.utils import path_join, AutoAssertionError


class EGUSCommunity(Community):
    """
    Community class specific to EGUS tests
    """
    def __init__(self, filename=None, parameters=None):
        """
        Initialisation method
        """
        self.log = Logger().get_logger()
        if not filename:
            filename = self.get_community_filename(parameters)
        super(EGUSCommunity, self).__init__(filename, parameters)

    
    # TODO code to get property of Institude
    @logged()
    def get_property_of_institude(self, participant, property_):
        """
        Returns the specified property of a participant
        """
        return self.property_of_entity('Institudes', participant, property_)

    @logged()
    def get_property_of_participant(self, participant, property_):
        """
        Returns the specified property of a participant
        """
        return self.property_of_entity('Participants', participant, property_)

    @logged()
    def get_property_of_user(self, user, property_):
        """
        Returns the specified property of a user
        """
        return self.property_of_entity('Users', user, property_)

    @logged()
    def set_property_of_user(self, user, property_, value):
        """
        Sets the specified property of a user
        """
        self.set_property_of_entity('Users', user, property_, value)

    @logged()
    def get_app_type_of_user(self, user):
        """
        Returns the application type for the specified user
        """
        return self.get_property_of_user(user, "AppType")

    @logged()
    def replace_community_parameter(self, value):
        """
        Replaces $Community#Users|ReceiverA with actual data value from community
        """
        # TODO: Move to core and write unit tests
        community_pattern = re.compile('\$community#(.*?)#', re.IGNORECASE)

        while community_pattern.search(value):
            param = community_pattern.search(value).group(1)
            entity_type_, name_, property_ = param.split('|')
            param = param.replace('|', '\|')

            replace_pattern = re.compile('\$community#' + param + '#', re.IGNORECASE)

            replace_value = self.property_of_entity(entity_type_, name_, property_)

            value = replace_pattern.sub(replace_value, value)

        return value

    @logged()
    def get_property_from_community(self, entity_type, entity_name, property_):
        """
        Returns the value of property for entity_name within test community
        """
        if entity_type.lower() == 'participants':
            return self.get_property_of_participant(entity_name, property_)

        if entity_type.lower() == 'institutes':
            return self.get_property_of_institutes(entity_name, property_)

        if entity_type.lower() == 'users':
            return self.get_property_of_user(entity_name, property_)

        raise AutoAssertionError(entity_type, None, msg='Unsupported entity type.')

    @logged()
    def get_community_filename(self, parameters):
        """
        Returns the default community filename for each EGUS service
        """
        filename = 'EGUSWEB_Community.xls'        
        return path_join(parameters.get_parameter('BasePath'),
                             'TestUserMappings',
                             'EGUS',
                             filename)
    