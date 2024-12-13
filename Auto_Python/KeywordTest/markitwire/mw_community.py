import os
import datetime
import socket
import mw_entity_type
import re
from cx_Oracle import DatabaseError
from core import utils
from core.logs import logged
from core.community import Community


class MWCommunity(Community):
    """ A class containing a MarkitWire test community. """

    def __init__(self, filename, parameters, permissions_db=None, read_db=None):
        super(MWCommunity, self).__init__(filename, parameters)

        self.permissions_db = permissions_db
        self.read_db = read_db

        self.replace_index_in_community()

        self.add_legal_entities_to_global_parameters()

        self.parameters.add_parameter('ExternalCommunitySetup', True)

    @logged()
    def replace_index_in_community(self):
        """ Replaces the [INDEX] flag specified in the external community file"""

        index = self.get_index_of_community()

        for key_ in self.entities:
            self.add_index_to_community(self.entities[key_], index)


    @logged()
    def get_index_of_community(self):
        """ Gets the index based on the host the test is running"""
        filename = utils.path_join(self.parameters.get_parameter('BasePath'), 'TestCommunity', 'COMMUNITY_INDEX.txt')
        indexes = utils.load_csv_as_dictionary(filename)
        host = socket.gethostname()
        if host in indexes:
            return indexes[host]
        return '118'

    @logged()
    def add_index_to_community(self, community, index):
        """ Replaces the [INDEX] keyword specified in the external community file"""
        for key in community:
            for k in community[key]:
               community[key][k] = community[key][k].replace('[INDEX]', index)

    @logged()
    def add_legal_entities_to_global_parameters(self):
        """ Adds legal entities names to the global parameters.

            For example it might add SenderLE parameter with a value of TST001brlegalentityA1.

            It is used when resolving user mapping legal entity names to community legal entity names.
        """
        for key in self.user_mappings.get_user_aliases():
            if 'le' in self.user_mappings.alias_of_user(key):
                self.parameters.add_parameter(key, self.property_of_legal_entity(key, 'LEName'))

    @logged()
    def set_property_of_legal_entity(self, legal_entity, name, value):
        self.set_property_of_entity('LE_Name', legal_entity, name, value)

    @logged()
    def property_of_legal_entity(self, user, name):
        return self.property_of_entity('LE_Name', user, name)

    @logged()
    def property_of_interest_group(self, interest_group, name):
        return self.property_of_entity('IG', interest_group, name)

    @logged()
    def property_of_sub_group(self, sub_group, name):
        return self.property_of_entity('SubGroups', sub_group, name)

    @logged()
    def property_of_participant(self, user, name):
        return self.property_of_entity('Participant', user, name)

    @logged()
    def participant_of_user(self, user):
        alias = self.user_mappings.alias_of_user(user)

        part_community_code = self.entities['Users'][alias]['PartCommunityCode']

        return self.entities['Participant'][part_community_code]

    @logged()
    def lebic_from_le_name(self, le_name):
        """ For example, calling this for TST001brlegalentityA1 would return TST001BRLEA1. """

        for le in self.entities['LE_Name']:
            if self.entities['LE_Name'][le]['LEName'] == le_name:
                return self.entities['LE_Name'][le]['LEBIC']

    @logged()
    def lename_from_lebic(self, lebic):
        """ For example, calling this for TST001BRLEA1 would return TST001brlegalentityA1. """

        for le in self.entities['LE_Name']:
            if self.entities['LE_Name'][le]['LEBIC'] == lebic:
                return self.entities['LE_Name'][le]['LEName']

    @logged()
    def GetLongPartNameFromPartCommunityCode(self, alias):
        return self.entities['Participant'][alias]['LongPartName']

    @logged()
    def GetPartCommunityCodeFromUserCommunityCode(self, alias):
        return self.entities['Users'][alias]['PartCommunityCode']

    @logged()
    def GetLongPartNameFromUserCommunityCode(self, alias):
        community_code = self.GetPartCommunityCodeFromUserCommunityCode(alias)

        return self.GetLongPartNameFromPartCommunityCode(community_code)

    @logged()
    def GetShortPartNameFromUserCommunityCode(self, alias):
        community_code = self.GetPartCommunityCodeFromUserCommunityCode(alias)

        return self.GetShortPartNameFromPartCommunityCode(community_code)

    @logged()
    def GetShortUserNameFromUserCommunityCode(self, alias):
        return self.entities['Users'][alias]['ShortUserName']

    @logged()
    def GetLEBICFromLECommunityCode(self, alias):
        return self.entities['LE_Name'][alias]['LEBIC']

    @logged()
    def GetLENameFromLECommunityCode(self, alias):
        return self.entities['LE_Name'][alias]['LEName']

    @logged()
    def GetShortPartNameFromPartCommunityCode(self, alias):
        return self.entities['Participant'][alias]['ShortPartName']

    @logged()
    def GetLEShortNameFromLECommunityCode(self, alias):
        return self.entities['LE_Name'][alias]['LEShortName']

    @logged()
    def GetIGLongNameFromIGCommunityCode(self, alias):
        return self.entities['IG'][alias]['LongIGName']

    @logged()
    def GetIGNameFromIGCommunityCode(self, alias):
        return self.entities['IG'][alias]['IGName']

    @logged()
    def GetLongSGNameNameFromSGCommunityCode(self, alias):
        return self.entities['SubGroups'][alias]['LongSGName']

    @logged()
    def username(self, user):
        return self.property_of_user(user, 'UserName')

    @logged()
    def password(self, user):
        return self.property_of_user(user, 'Password')

    @logged()
    def app_type_of_user(self, user):
        return self.property_of_user(user, "AppType")

    @logged()
    def user_type_of_user(self, user):
        return self.property_of_user(user, "UserType")

    @logged()
    def get_user(self, user):
        alias = self.user_mappings.alias_of_user(user)

        return self.entities['Users'][alias]

    @logged()
    def get_participant_property_of_legal_entity(self, alias, name):
        part_community_code = self.entities['LE_Name'][alias]['PartCommunityCode']

        return self.entities['Participant'][part_community_code][name]

    @logged()
    def get_participant_property_of_user(self, user, name):
        alias = self.user_mappings.alias_of_user(user)

        part_community_code = self.entities['Users'][alias]['PartCommunityCode']

        return self.entities['Participant'][part_community_code][name]

    @logged()
    def broker_code_of_user(self, user):
        for bc in self.entities['BrokerCode']:
            part_community_code = self.entities['BrokerCode'][bc]['PartCommunityCode']

            broker_party_name = self.entities['Participant'][part_community_code]['PartName']

            user_part_name = self.get_participant_property_of_user(user, 'PartName')

            if broker_party_name == user_part_name:
                return self.entities['BrokerCode'][bc]['BrokerCode']

    @logged()
    def is_user(self, user):
        alias = self.user_mappings.alias_of_user(user)
        try:
            if self.entities['Users'][alias]:
                return True
            return False
        except KeyError, e:
            return False

    @logged()
    def is_interestgroup(self, interest_group):
        alias = self.user_mappings.alias_of_user(interest_group)
        try:
            if self.entities['IG'][alias]:
                return True
            return False
        except KeyError, e:
            return False

    @logged()
    def get_participant_property_of_entity(self, entity, user, name):
        alias = self.user_mappings.alias_of_user(user)

        part_community_code = self.entities[entity][alias]['PartCommunityCode']

        return self.entities['Participant'][part_community_code][name]

    @logged()
    def create_standard_community(self, community_prefix=None):
        """
        Create a standard community using community_prefix
        """
        utils.assertIsNotNone(community_prefix, msg='community_prefix must be specified')

        self.log.debug('Creating standard community with prefix {0}'.format(community_prefix))

        self.permissions_db.create_community(community_prefix=community_prefix)

    @logged()
    def create_unique_usi_namespace(self, participant_name, index):
        """ Generate a unique USI namespace value for reporting tests. """

        platform = self.parameters.get_parameter('Platform')

        if 'T&H' in platform:
            prefix = '10' + platform[-1:]

            if prefix == "100":
                prefix = "110"

            if 'BR' in participant_name:
                community_prefix = participant_name[-2:] + str(index)
            else:
                community_prefix = (participant_name[-3:])[:1] + participant_name[-1:] + str(index)

            community_prefix = community_prefix.replace('I', 'R')

            community_prefix = community_prefix.replace('O', 'B')

            month = '%02d' % datetime.datetime.now().month

            year = str(datetime.datetime.now().year)[-2:]

            return prefix + community_prefix + month + year
        else:
            return ''

class DefaultMWCommunity(MWCommunity):
    """ A class containing the MarkitWire default community.

        The default community is a set of users specific to the machine which is running the test.
    """

    def __init__(self, parameters, permissions_db=None, read_db=None, prefix=None):
        filename = utils.path_join(parameters.get_parameter('BasePath'),
                                   'TestUserMappings',
                                   'ExternalCommunity',
                                   'DefaultCommunity.xls')

        super(DefaultMWCommunity, self).__init__(filename, parameters)

        if prefix is None:
            self.community_prefix = self.get_community_prefix()
        else:
            self.community_prefix = prefix

        self.permissions_db = permissions_db
        self.read_db = read_db

        self.parameters.add_parameter('CommunityPrefix', self.community_prefix)

        self.add_prefix_to_communities()

        self.add_legal_entities_to_global_parameters()

        self.parameters.add_parameter('ExternalCommunitySetup', False)

        if not self.is_dev_db():
            self.set_community_permissions()

    @logged()
    def is_dev_db(self):
        """Checks if the database is the development db's"""
        dev_db = ['dev_t', 'dev']

        if self.parameters.get_parameter('Database') in dev_db:
            return True
        else:
            return False

    @logged()
    def set_community_permissions(self):
        """ This sets permissions required in a default community. """
        if self.permissions_db:
            for participant in self.entities['Participant'].values():
                if participant['PartType'] in ['bank', 'enduser', 'broker']:
                    self.permissions_db.SetPartAttribute(participant['LongPartName'], 'DisplayDealDetails', 'T')

            for le in self.entities['LE_Name']:
                if (self.user_mappings.mapping_exists(le) and
                        self.entities['LE_Name'][le]['LEBIC'] != 'LCH.Clearnet Limited'):
                    legal_entity = self.entities['LE_Name'][le]

                    part_name = self.get_participant_property_of_legal_entity(le, 'PartName')

                    namespace = self.create_unique_usi_namespace(part_name, legal_entity['LEIndex'])

                    self.entities['LE_Name'][le]['Namespace'] = namespace

                    if self.read_db.le_exists(legal_entity['LEBIC']):
                        self.permissions_db.SetLEAttribute(legal_entity['LEBIC'], 'PostClearingNettingOptOut', 'T')
                        self.permissions_db.SetLEAttribute(legal_entity['LEBIC'], 'PostClearingTradeDivisionOptOut', 'T')
      #                  self.permissions_db.SetLEAttribute(legal_entity['LEBIC'], 'USINamespace', namespace)

            for user_code in self.entities['Users']:
                user = self.entities['Users'][user_code]
                if user['UserType'] == mw_entity_type.UT_BROKERAPI and self.user_mappings.mapping_exists(user_code):
                    self.permissions_db.SetPartAttribute(user['ShortUserName'], 'DisplayDealDetails', 'T')

                    self.permissions_db.GrantPermissions(user['ShortUserName'], 'DoneNotification.Receive')
                    self.permissions_db.GrantPermissions(user['ShortUserName'], 'ReceiveNotifications')
                    self.permissions_db.GrantPermissions(user['ShortUserName'], 'UseDealsinkAPI')
                    self.permissions_db.GrantPermissions(user['ShortUserName'], 'BrokerTracker')

    @logged()
    def get_community_prefix(self):
        """ Return the community prefix from the TESTCOMMUNITY.txt file. """

        filename = os.path.join(self.parameters.get_parameter('BasePath'), 'TestCommunity', 'TESTCOMMUNITY.txt')

        for line in utils.read_file_into_list(filename):
            hostname, community = line.rstrip().split('\t')

            if hostname.lower() == socket.gethostname().lower():
                return community

        raise Exception(socket.gethostname() + ' not found in ' + filename)

    @logged()
    def add_prefix_to_communities(self):
        """ Replace the [PREFIX] keyword at the start of default community names. """

        self.add_prefix_to_community(self.entities['Users'])
        self.add_prefix_to_community(self.entities['LE_Name'])
        self.add_prefix_to_community(self.entities['Participant'])
        self.add_prefix_to_community(self.entities['IG'])
        self.add_prefix_to_community(self.entities['BrokerCode'])
        if 'SubGroups' in self.entities:
            self.add_prefix_to_community(self.entities['SubGroups'])

    @logged()
    def add_prefix_to_community(self, community):
        """ Replace the [PREFIX] keyword at the start of default community names. """

        for key in community:
            for k in community[key]:
                if k == 'LEBIC' and self.community_prefix[:2] == "SW":
                    community[key][k] = community[key][k].replace('[PREFIX]', self.community_prefix[2:])
                else:
                    community[key][k] = community[key][k].replace('[PREFIX]', self.community_prefix)



