__author__ = 'Stephen.Swannell'

import unittest

import core.parameters
import core.process_functions
import core.utils

from fx.fx_community import FXCommunity


class FXCommunityTest(unittest.TestCase):
    def setUp(self):
        self.parameters = core.parameters.Parameters()
        self.base_path = self.parameters.get_parameter('BasePath')

        user_mapping = core.utils.path_join(self.base_path, 'TestUserMappings', 'FX', 'FXUserMap.txt')

        self.parameters.add_parameter('UserMapping', user_mapping)
        self.parameters.add_parameter('FXService', 'BrokerAffirmation')

        self.community = FXCommunity(parameters=self.parameters)

    def test_get_property_of_legal_entity(self):
        self.assertEqual(self.community.get_property_of_legal_entity('ReceiverALE', 'mservid'), 'mUEGA7WQSTIGB42')

    def test_get_property_of_branch(self):
        self.assertEqual(self.community.get_property_of_branch('ReceiverABranch', 'mservid'), 'mUBGA7WTMZAGB4F')

    def test_get_property_of_participant(self):
        self.assertEqual(self.community.get_property_of_participant('ReceiverAPart', 'mservid'), 'mUPHA3WDMSIHAE5')

    def test_set_property_of_user(self):
        self.assertNotEqual(self.community.get_property_of_user('ReceiverA', 'Email'), 'DoNotReply@Markit.com')
        self.community.set_property_of_user('ReceiverA', 'Email', 'DoNotReply@Markit.com')
        self.assertEqual(self.community.get_property_of_user('ReceiverA', 'Email'), 'DoNotReply@Markit.com')

    def test_get_app_type_of_user(self):
        self.assertEqual(self.community.get_app_type_of_user('ReceiverA'), 'FX_WSAPI')

    def test_replace_community_parameter(self):
        communityParameter = '$Community#Users|ReceiverA|mservid#'
        self.assertEqual(self.community.replace_community_parameter(communityParameter), 'mUUZDMDOSYAZIY2')

    def test_participants_get_property_from_community_(self):
        result = self.community.get_property_from_community('Participants', 'ReceiverAPart', 'LongPartName')
        self.assertEqual(result, 'FXAUTObankA')

    def test_legalentities_get_property_from_community_(self):
        result = self.community.get_property_from_community('LegalEntities', 'ReceiverALE', 'LEName')
        self.assertEqual(result, 'FXAUTObklegalentityA1')

    def test_branches_get_property_from_community_(self):
        result = self.community.get_property_from_community('Branches', 'ReceiverABranch', 'BranchName')
        self.assertEqual(result, 'FXAUTObkbranchA1')

    def test_users_get_property_from_community_(self):
        result = self.community.get_property_from_community('Users', 'ReceiverA', 'UserName')
        self.assertEqual(result, 'FXAUTObankAuser2')

    def test_invalid_get_property_from_community_(self):
        with self.assertRaisesRegexp(core.utils.AutoAssertionError, 'Assertion failed'):
            self.community.get_property_from_community('Invalid', 'ReceiverA', 'UserName')


if __name__ == '__main__':
    unittest.main()