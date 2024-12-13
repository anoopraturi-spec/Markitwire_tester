from logs import Logger


class TestUser(object):
    """ Base test class for a test user.

        This class is intended to provide a common location to setup logging and community for a test framework user.
    """

    def __init__(self, user, community):
        self.logger = Logger()
        self.log = self.logger.get_logger()
        self.user = user
        self.community = community

    def __repr__(self):
        """ This is used to override the name of a class in the logs.

            Example:
            The class would appear in the log file as '<ApiUser Outgoing TST001bankAdapi1 at 0x40f2bd0>'
        """
        name = self.__class__.__name__

        if hasattr(self, 'user') and hasattr(self, 'community'):
            username = self.community.property_of_user(self.user, 'UserName')

            return '<{name} {alias} {username} at {address}>'.format(name=name,
                                                                     alias=self.user,
                                                                     username=username,
                                                                     address=hex(id(self)))
        else:
            return '<{name} at {address}>'.format(name=name, address=hex(id(self)))