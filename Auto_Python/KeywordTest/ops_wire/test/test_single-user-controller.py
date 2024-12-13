import unittest
import time
from ops_wire.ops_wire_rest_api import OpsAPIClient
from ops_wire.env_config import config

class SingleUserController(unittest.TestCase):

    def setUp(self):
        self.ops = OpsAPIClient(config.host_url, config.ow_rw_admin1_username, config.ow_rw_admin1_username)
        self.user_id = [self.ops.get_user_id_of_user(config.dapi_user1)]

    def test_post_user_user_groupid_user_name_fullname(self):

        response = self.ops.user_user(config.dapi_user1)

        self.assertEqual(response.json()['data']['data']['userName'], config.dapi_user1)
        self.assertEqual(response.json()['data']['data']['fullName'], config.dapi_user1_fullname)

    def test_get_user_products_allocated(self):
        product = 'Single Currency Interest Rate Swap'
        list_name = 'Direct'

        #Pre-condition
        id = self.ops.get_product_id(product)
        self.ops.users_object_assignment_changes('Product', self.user_id, alloc_ids=[id], dealloc_ids=[],
                                                 alloc_list_ids=[], dealloc_list_ids=[])

        list_ = self.ops.user_products(self.user_id)['allocatedProducts']

        #Check values
        row = self.ops._find_in_list_of_dictionaries(list_, **{'objectName': product})
        self.assertEqual(row['objectName'], product)
        self.assertEqual(row['listName'], list_name)

    def test_get_user_products_unallocated(self):
        product = 'OIS'
        listname = 'Direct'

        #Pre-condition
        id = self.ops.get_product_id(product)
        self.ops.users_object_assignment_changes('Product', self.user_id, alloc_ids=[], dealloc_ids=[id],
                                                 alloc_list_ids=[], dealloc_list_ids=[])

        list_ = self.ops.user_products(self.user_id)['unallocatedProducts']

        #Check Values
        row = self.ops._find_in_list_of_dictionaries(list_, **{'objectName': product})
        self.assertEqual(row['objectName'], product)
        self.assertEqual(row['listName'], listname)

    def test_get_user_allocated_productlist_association_type(self):
        productlist = 'ProductList1'
        product = 'CDS'

        # Pre-condition
        id = self.ops.get_product_list_id(productlist)
        self.ops.users_object_assignment_changes('Product', self.user_id, alloc_ids=[], dealloc_ids=[],
                                                 alloc_list_ids=[id], dealloc_list_ids=[])

        list_ = self.ops.user_products(self.user_id)

        # Check Values & association type
        row = self.ops._find_in_list_of_dictionaries(list_['allocatedProductlists'],
                                                     **{'listName': productlist})
        self.assertEqual(row['listName'], productlist)
        row = self.ops._find_in_list_of_dictionaries(list_['allocatedProducts'], **{'listName': productlist})
        self.assertEqual(row['objectName'], product)

    def test_get_user_un_allocated_productlist(self):
        productlist = 'ProductList2'
        product = 'CDS'

        # Pre-Condition
        id = self.ops.get_product_list_id(productlist)
        self.ops.users_object_assignment_changes('Product', self.user_id, alloc_ids=[], dealloc_ids=[],
                                                 alloc_list_ids=[], dealloc_list_ids=[id])

        list_ = self.ops.user_products(self.user_id)

        # Check Values
        row = self.ops._find_in_list_of_dictionaries(list_['unallocatedProductlists'],  **{'listName': productlist})
        self.assertEqual(row['listName'], productlist)

        # Check there is no association type in Allocated products
        row = self.ops._find_in_list_of_dictionaries(list_['allocatedProducts'], **{'listName': productlist})
        self.assertEqual(row, None)

    def test_get_allocated_le(self):
        legeal_entity = config.le1

        # Pre-Condition
        id= self.ops.get_le_ids_for_le_names(legeal_entity)[0]
        self.ops.users_object_assignment_changes('Permitted LE', self.user_id, alloc_ids=[id], dealloc_ids=[],
                                                 alloc_list_ids=[], dealloc_list_ids=[])

        list_ = self.ops.user_legal_entity(self.user_id)['allocatedLegalEntity']

        #Check Values
        row = self.ops._find_in_list_of_dictionaries(list_, **{'objectName': legeal_entity})
        self.assertEqual(row['objectName'], legeal_entity)

    def test_get_un_allocated_le(self):
        legeal_entity = config.le2

        #Pre-Condition
        id = self.ops.get_le_ids_for_le_names(legeal_entity)[0]
        self.ops.users_object_assignment_changes('Permitted LE', self.user_id, alloc_ids=[], dealloc_ids=[id],
                                                 alloc_list_ids=[], dealloc_list_ids=[])

        list_ = self.ops.user_legal_entity(self.user_id)['unallocatedLegalEntity']

        #Check Values
        row = self.ops._find_in_list_of_dictionaries(list_, **{'objectName': legeal_entity})
        self.assertEqual(row['objectName'], legeal_entity)

    def test_get_allocated_books(self):
        book = config.book1
        list_name = "Direct"

        #pre-condition
        id = self.ops.get_book_id(book)
        self.ops.users_object_assignment_changes('Book', self.user_id, alloc_ids=[id], dealloc_ids=[],
                                                 alloc_list_ids=[], dealloc_list_ids=[])

        list_ = self.ops.user_books(self.user_id)['allocatedBooks']

        #Check Values
        row = self.ops._find_in_list_of_dictionaries(list_, **{'objectName': book})
        self.assertEqual(row['objectName'], book)
        self.assertEqual(row['listName'], list_name)

    def test_get_un_allocated_books(self):
        book = config.book1
        list_name = "Direct"

        #pre-condition
        id = self.ops.get_book_id(book)
        self.ops.users_object_assignment_changes('Book', self.user_id, alloc_ids=[], dealloc_ids=[id],
                                                 alloc_list_ids=[], dealloc_list_ids=[])

        list_ = self.ops.user_books(self.user_id)['unallocatedBooks']

        #Check Values
        row = self.ops._find_in_list_of_dictionaries(list_, **{'objectName': book})
        self.assertEqual(row['objectName'], book)
        self.assertEqual(row['listName'], list_name)

    def test_user_update_details_email_phone(self):
        phone = str(int(time.strftime('%j%H%M%S')))
        email = "Autotest{0}@autotest.com".format(int(time.strftime('%j%H%M%S')))

        self.ops.user_userupdate(config.dapi_user1, **{'phone': phone, 'email': email})

        #Check Values
        list_ = self.ops.user_user(config.dapi_user1).json()['data']['data']
        self.assertEqual(list_['email'], email)
        self.assertEqual(list_['phone'], phone)

    def test_clone_user(self):
        """  This test should run in specific community"""

        community_prefix = 'DPC060'
        username = community_prefix + 'bankBowrwadmin1'
        source_user = community_prefix + 'bankBdapi1'

        self.ops_clone = OpsAPIClient(config.host_url, username, username)

        self.ops_clone.sign_in(username, username)
        self.ops_clone.set_group_id()


        random_id = str(int(time.strftime('%j%H%M%S')))
        clone_user = "{prefix}CloneTest{id}".format(prefix=community_prefix, id=random_id)
        source_user_id = self.ops_clone.get_user_id_of_user(source_user)


        clone_user_details = {'userName': clone_user, 'fullName': clone_user, 'email': 'ComponentTestClone@auto.com',
                              'phone': '09874512455','passwordReset': 'Yes'}
        self.ops_clone.user_clone(source_user_id, clone_user_details, random_id)

        #Check - User is available for the participant
        self.ops_clone.get_user_id_of_user(clone_user)

