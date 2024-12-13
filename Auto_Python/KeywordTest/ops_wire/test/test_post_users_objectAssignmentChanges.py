import unittest
from requests import HTTPError

from ops_wire.ops_wire_rest_api import OpsWireRestAPI


class TestPostUsersObjectAssignmentChanges(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.host_url = 'https://opswire-qa.mserv.local'

        cls.community_prefix = 'TST154'

        cls.username = cls.community_prefix + 'bankAowrwadmin1'


    def setUp(self):
        self.ops = OpsWireRestAPI(self.host_url)

        self.ops.sign_in(self.username, self.username)

        self.ops.set_group_id()

        self.dapi_user = self.community_prefix + 'bankAdapi1'

        self.user_ids = [self.ops.get_user_id_of_user(self.dapi_user)]

    def _assignment_changes_item_to_user(self, data):

        response = self.ops._post_users_objectassignmentchanges_groupid(self.ops.group_id,
                                                                        data=data, headers=self.ops.headers)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['data']['responseMessage'], u'User object assignment changes are done successfully')
        self.assertTrue(response.json()['data']['success'])

    def _deallocate_objects(self, key, objects, object_key, item_key):
        """de-allocate all objects from Assigned object list"""

        object_ids = [o['id'] for o in objects[object_key]]
        data = self.ops.get_object_assignment_changes_data(key, self.user_ids, **{item_key: object_ids})
        self._assignment_changes_item_to_user(data)

    def _allocate_objects(self, key, objects, object_key, item_key):
        """allocate all objects from UnAssigned object list"""

        object_ids = [o['id'] for o in objects[object_key]]
        data = self.ops.get_object_assignment_changes_data(key, self.user_ids, **{item_key: object_ids})
        self._assignment_changes_item_to_user(data)

    def _test_allocate_object_to_user(self, object_type, category, allocate_name, deallocate_name, alloc_id_key,
                                      dealloc_id_key):
        #pre-condition
        objects = self.ops.users_objects(object_type, [self.dapi_user], self.user_ids, category)
        self._deallocate_objects(object_type, objects, allocate_name, dealloc_id_key)

        #get first element from unassigned list
        objects = self.ops.users_objects(object_type, [self.dapi_user], self.user_ids, category)
        allocate_ids = objects[deallocate_name][0]['id']

        # assign element
        data = self.ops.get_object_assignment_changes_data(object_type, self.user_ids, **{alloc_id_key:[allocate_ids]})
        self._assignment_changes_item_to_user(data)

        #Verify the Elements has been allocated successfully
        objects = self.ops.users_objects(object_type, [self.dapi_user], self.user_ids, category)
        self.assertEqual(len(objects[allocate_name]), 1)
        self.assertEqual(objects[allocate_name][0]['id'], allocate_ids)

    def _test_deallocate_object_from_user(self, object_type, category, allocate_name, deallocate_name, alloc_id_key,
                                          dealloc_id_key):
        #pre-condition
        objects = self.ops.users_objects(object_type, [self.dapi_user], self.user_ids, category)
        self._allocate_objects(object_type, objects, allocate_name, alloc_id_key)

        #get first element from assigned list
        objects = self.ops.users_objects(object_type, [self.dapi_user], self.user_ids, category)
        deallocate_ids = objects[deallocate_name][0]['id']

        # Unassign element
        data = self.ops.get_object_assignment_changes_data(object_type, self.user_ids, **{dealloc_id_key:[deallocate_ids]})
        self._assignment_changes_item_to_user(data)

        #Verify the Elements has been unallocated successfully
        objects = self.ops.users_objects(object_type, [self.dapi_user], self.user_ids, category)
        self.assertEqual(len(objects[allocate_name]), 1)
        self.assertEqual(objects[allocate_name][0]['id'], deallocate_ids)

    def test_deallocate_book_from_user(self):
        self._test_deallocate_object_from_user('Book', 'Object', 'unAllocatedObjects', 'allocatedObjects', 'alloc_ids',
                                               'dealloc_ids')

    def test_deallocate_book_list_from_user(self):
        self._test_deallocate_object_from_user('Book', 'List','unAllocatedObjectLists', 'allocatedObjectLists',
                                               'alloc_list_ids', 'dealloc_list_ids')

    def test_deallocate_le_from_user(self):
        self._test_deallocate_object_from_user('Permitted LE', 'Object', 'unAllocatedObjects', 'allocatedObjects',
                                               'alloc_ids', 'dealloc_ids')

    def test_deallocate_product_from_user(self):
        self._test_deallocate_object_from_user('Product', 'Object', 'unAllocatedObjects', 'allocatedObjects',
                                               'alloc_ids', 'dealloc_ids')

    def test_deallocate_product_list_from_user(self):
        self._test_deallocate_object_from_user('Product', 'List', 'unAllocatedObjectLists', 'allocatedObjectLists',
                                               'alloc_list_ids', 'dealloc_list_ids')

    def test_allocate_book_to_user(self):
        self._test_allocate_object_to_user('Book', 'Object', 'allocatedObjects', 'unAllocatedObjects', 'alloc_ids',
                                           'dealloc_ids')

    def test_allocate_book_list_to_user(self):
        self._test_allocate_object_to_user('Book', 'List', 'allocatedObjectLists', 'unAllocatedObjectLists',
                                           'alloc_list_ids', 'dealloc_list_ids')

    def test_allocate_le_from_user(self):
        self._test_allocate_object_to_user('Permitted LE', 'Object', 'allocatedObjects', 'unAllocatedObjects',
                                           'alloc_ids', 'dealloc_ids')

    def test_allocate_product_from_user(self):
        self._test_allocate_object_to_user('Product', 'Object', 'allocatedObjects', 'unAllocatedObjects',
                                           'alloc_ids', 'dealloc_ids')

    def test_allocate_product_list_from_user(self):
        self._test_allocate_object_to_user('Product', 'List', 'allocatedObjectLists', 'unAllocatedObjectLists',
                                           'alloc_list_ids', 'dealloc_list_ids')
