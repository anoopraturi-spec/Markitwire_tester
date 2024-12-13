import re
import xlrd
import utils
from logs import Logger, logged



class Community(object):
    """ A class which holds information of all of the users and entities used in a test. """

    def __init__(self, filename, parameters):
        self.log = Logger().get_logger()

        self.parameters = parameters

        self.entities = {}
        self.load_community_file(filename)

        self.user_mappings = UserMappings(self.parameters.get_parameter('UserMapping'))

        self.parameters.add_parameter('ExternalCommunitySetup', True)

        self.changed_pwd_file = utils.path_join(r'\\lnp6fas001dv01-cifs2\robots\ChangedPassword\Default',
                                                self.parameters.get_parameter('Platform'),
                                                'ChangedPassword.csv')

    @logged()
    def load_community_file(self, filename):
        """
        Populates self.entities from community file
        """
        with xlrd.open_workbook(filename) as workbook:
            self.entities = {}
            for sheet in workbook.sheets():
                self.entities[sheet.name] = self.load_community(sheet)

    @logged()
    def load_community(self, sheet):
        """ Load community from the specified sheet. """
        community = {}

        keys = [sheet.cell(0, col_index).value for col_index in xrange(sheet.ncols)]

        remove_trailing_zero_pattern = re.compile('\.0$')

        for row_index in xrange(1, sheet.nrows):
            if str(sheet.cell(row_index, 0).value) == '':
                break

            row = {}
            for col_index in xrange(sheet.ncols):
                key = keys[col_index]

                if key == '':
                    break

                if key in row:
                    raise Exception(key + ' already exists in row dictionary')

                """ to handle unicode characters """
                try:
                    value = str(sheet.cell(row_index, col_index).value)
                except UnicodeEncodeError:
                    value = "" + sheet.cell(row_index, col_index).value
                    # value = (sheet.cell(row_index, col_index).value).encode('utf8', 'replace')

                row[key] = remove_trailing_zero_pattern.sub('', value)

            if 'CommunityCode' in row:
                community[row['CommunityCode']] = row

        return community

    def property_of_entity(self, entity, user, name):
        """ Get the property of the entity in the community. """
        alias = self.user_mappings.alias_of_user(user)

        if alias not in self.entities[entity]:
            return None

        if name not in self.entities[entity][alias]:
            return None

        return self.entities[entity][alias][name]

    @logged()
    def set_property_of_entity(self, entity, user, name, value):
        """ Set the property of the entity in the community. """
        alias = self.user_mappings.alias_of_user(user)

        self.entities[entity][alias][name] = value

    def property_of_user(self, user, name):
        return self.property_of_entity('Users', user, name)

    def property_of_IG(self, user, name):
        return self.property_of_entity('IG', user, name)

    @logged()
    def set_property_of_user(self, user, name, value):
        self.set_property_of_entity('Users', user, name, value)

    @logged()
    def set_changed_password_in_file(self, filename, username, new_password):
        """Adds the updated password to the changed password file"""

        updated = False
        contents = utils.read_file_into_list(filename)
        for item in contents[1:]:
            u_name, password = item.split(',')
            if u_name == username:
                contents[contents.index(item)] = '{u},{p}'.format(u=u_name, p=new_password)
                updated = True
                break

        if not updated:
            contents.append(username, new_password)

        utils.write_file(filename, '\n'.join(contents))

    @logged()
    def update_community_with_changed_password(self, filename, user, username):
        """ updates the community with changed password from changed password file """

        utils.assertFileExists(filename)
        contents = utils.read_file_into_list(filename)
        for item in contents[1:]:
            u_name, password = item.split(',')
            if u_name == username:
                self.set_property_of_user(user, 'Password', password)
                return


class UserMappings(object):
    """ A class which holds information mapping process sheet entity names to community entity names.

        e.g.
        [
            'Sender': 'p1u1',
            'Receiver': 'p2u1',
        ]
    """

    def __init__(self, filename):
        self.alias = {}

        lines = utils.read_file_into_list(filename)

        for line in lines:
            if line and line[:1] != '[':
                key, value = line.split('\t', 1)

                if key != '':
                    self.alias[key] = value.rstrip()

    def alias_of_user(self, user):
        """ Get the alias of the specified user.

            e.g. the alias of Sender could be p1u1
        """
        if user not in self.alias:
            return None

        return self.alias[user]

    def alias_exists(self, user):
        """ Return if the user exists in the user mappings. """
        return user in self.alias

    def get_user_aliases(self):
        """ Return dictionary with all of the user aliases. """
        return self.alias

    def mapping_exists(self, alias):
        """ Return if the alias has a mapping. """
        return alias in self.alias.values()