import unittest
import core.community
import core.parameters
import core.process_functions
import core.utils


class CommunityTest(unittest.TestCase):
    def setUp(self):
        self.parameters = core.parameters.Parameters()
        self.base_path = self.parameters.get_parameter('BasePath')

        user_mapping = core.utils.path_join(self.base_path,
                                            'TestUserMappings',
                                            'UnitTest',
                                            'KeywordTest',
                                            'KeywordTestUsers.txt')

        self.parameters.add_parameter('UserMapping', user_mapping)

    def test_alias_exists(self):
        filename = core.utils.path_join(self.base_path, 
                                        'TestUserMappings',
                                        'UnitTest',
                                        'KeywordTest',
                                        'KeywordTestCommunity.xls')

        community = core.community.Community(filename, self.parameters)

        self.assertTrue(community.user_mappings.alias_exists('Sender'))

        self.assertFalse(community.user_mappings.alias_exists('SenderZZZ'))

    def test_community(self):
        filename = core.utils.path_join(self.base_path, 
                                        'TestUserMappings',
                                        'UnitTest',
                                        'KeywordTest',
                                        'KeywordTestCommunity.xls')

        community = core.community.Community(filename, self.parameters)

        self.assertEqual(community.property_of_entity('Users', 'DuffUser', 'UserType'), None)

        self.assertEqual(community.property_of_entity('Users', 'Sender', 'UserType'), '3001')

        self.assertEqual(community.property_of_entity('Users', 'Sender', 'DuffProperty'), None)

        community.set_property_of_entity('Users', 'Sender', 'UserType', '3002')

        self.assertEqual(community.property_of_entity('Users', 'Sender', 'UserType'), '3002')

    def test_duplicate_key(self):
        filename = core.utils.path_join(self.base_path, 
                                        'TestUserMappings',
                                        'UnitTest',
                                        'KeywordTest',
                                        'KeywordTestCommunityDuplicate.xls')

        with self.assertRaisesRegexp(Exception, 'PartType already exists in row dictionary'):
            core.community.Community(filename, self.parameters)

if __name__ == '__main__':
    unittest.main()