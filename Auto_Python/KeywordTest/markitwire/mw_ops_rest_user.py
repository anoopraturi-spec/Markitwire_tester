from core import test_web_api_user
from core.logs import logged
from core import utils
import hashlib
import time


class OpsRestUser(test_web_api_user.TestWebApiUser):
    """ A class for a user to connect and test an Ops Wire user. """

    def __init__(self, user, community, products, parameters):

        self.host = parameters.get_parameter('OpsServer')

        super(OpsRestUser, self).__init__(user, community, parameters, self.host)

        self.products = products
        self.participant_group_id = None
        self.session_token = None
        self.su_id = None
        self.user_token = None
        self.group_id = None
        self.internal_group_id=None

    @logged()
    def Login(self, User):
        """ Login to Ops Wire Web GUI and get the participant profile like session, group id etc """

        username = self.community.property_of_user(User, 'UserName')
        password = self.community.property_of_user(User, 'Password')

        password = hashlib.sha1(password).hexdigest()
        password = password.upper()

        self.log.info('Submitting username and password')

        data = {'userName': username,
                'osdClientBrowser': 'X',
                'osdClientBrowserVersion': 'X',
                'userAuthData': password
                }

        response = self._post('/opswire-server/login/signin', data=data)

        self.cookies = response.cookies

        session_details = response.json()['data']['data']['sessionDetails']

        self.participant_group_id = session_details['participantGroupID']
        self.session_token = session_details['sessionToken']
        self.su_id = session_details['suID']
        self.user_token = session_details['userToken']

        profile = self._participant_profile()

        group_id = profile.json()['data']['data']['groupID']

        participant_name = profile.json()['data']['data']['name']

        #check if the user logged in as internal or extenal by participant name and set group id accordingly
        if participant_name == 'OPSWIRE - DMS Internal':
            self.internal_group_id = group_id
        else:
            self.group_id = group_id

    @logged()
    def Logout(self, User=None):
        """ Logout from Ops Wire Web GUI  """
        self._logout()

    @logged()
    def OpsUpdateParticipantBooks(self, Add=None, ExpectedStatusCode=None, User=None):
        """ Update(Add) the books belonging to the participant of the logged in user"""

        if Add:
            add = Add.split(';')
        else:
            add = []

        self._participant_books_update(add, expected_status_code=ExpectedStatusCode)

    @logged()
    def OpsCreateParticipantBookList(self, BookList1, BookList2, ExpectedStatusCode=None, User=None):
        """ Create BookList for a participant"""

        book_list1 = utils.name_value_pair_to_dictionary(BookList1, ';', '=')
        book_list2 = utils.name_value_pair_to_dictionary(BookList2, ';', '=')

        book_list1['osId'] = ''
        book_list2['osId'] = ''

        self._participant_booklists_create([book_list1, book_list2], expected_status_code=ExpectedStatusCode)

    @logged()
    def OpsCreateParticipantProductList(self, ProductList1, ProductList2, ExpectedStatusCode=None, User=None):
        """ Create ProductList for a participant"""

        product_list1 = utils.name_value_pair_to_dictionary(ProductList1, ';', '=')
        product_list2 = utils.name_value_pair_to_dictionary(ProductList2, ';', '=')

        product_list1['osId'] = ''
        product_list2['osId'] = ''

        self._participant_productlists_create([product_list1, product_list2], expected_status_code=ExpectedStatusCode)

    @logged()
    def OpsUpdateParticipantSubgroup(self, SubGroupName, AssignUsers=None, UnassignUsers=None,
                                     ExpectedStatusCode=None, User=None):
        """ Assign/Unassign users in a subgroup for a participant """

        if AssignUsers:
            user_ids = self._get_user_ids_of_users(AssignUsers)
            alloc_ids = self._get_subgroup_id(SubGroupName)
        elif UnassignUsers:
            user_ids = self._get_user_ids_of_users(UnassignUsers)
            alloc_ids = []
        else:
            raise Exception('Must provide users to assign or unassign.')

        self._users_subgroup_assignment_changes(user_ids=user_ids, alloc_ids=alloc_ids,
                                                expected_status_code=ExpectedStatusCode)

    @logged()
    def OpsUpdateParticipantInterestGroups(self, InterestGroupName, AssignUsers=None, UnassignUsers=None,
                                           ExpectedStatusCode=None, User=None):
        """ Assign/Unassign users in a interest group for a participant """

        ig_id = self._get_interest_group_id(InterestGroupName)

        eligible_users = self._participant_interest_groups_users_eligible(ig_id)
        assign_users_ids = self._get_user_ids_by_user_name(eligible_users, AssignUsers)

        list_of_users = self._participant_interestgroups_users(ig_id)
        unassign_users_ids = self._get_user_ids_by_user_name(list_of_users, UnassignUsers)

        self._participant_interestgroups_assign_unassign_users(ig_id=ig_id, assign_users_ids=assign_users_ids,
                                                               unassign_users_ids=unassign_users_ids,
                                                               expected_status_code=ExpectedStatusCode)

    @logged()
    def OpsUpdateInterestGroupName(self, InterestGroupName, NewInterestGroupName,
                                   ExpectedStatusCode=None, User=None):
        """ Modify interest group name for a participant """

        ig_id = self._get_interest_group_id(InterestGroupName)

        self._participant_interestgroups_modify(ig_id, NewInterestGroupName, expected_status_code=ExpectedStatusCode)

    @logged()
    def OpsUpdateParticipantBookList(self, BookList, Assign=None, UnAssign=None, ExpectedStatusCode=None, User=None):
        """ Updates the Booklists of Participant - Assign or Un assign books"""

        if Assign:
            add_members = Assign.split(';')
        else:
            add_members = []
        if UnAssign:
            remove_members = UnAssign.split(';')
        else:
            remove_members = []
        self._participant_booklist_assignment_changes(BookList, add_members, remove_members,
                                                      expected_status_code=ExpectedStatusCode)

    @logged()
    def OpsUpdateParticipantProductList(self, ProductList, Assign=None, UnAssign=None,
                                        ExpectedStatusCode=None, User=None):
        """Update the Product Lists of Participant - Assign or UnAssign Products"""

        if Assign:
            add_members = Assign.split(';')
        else:
            add_members = []
        if UnAssign:
            remove_members = UnAssign.split(';')
        else:
            remove_members = []
        self._participant_productlist_assignment_changes(ProductList, add_members, remove_members,
                                                         expected_status_code=ExpectedStatusCode)

    @logged()
    def OpsDeactivateInterestGroup(self, InterestGroupName, User=None):
        """ Deactivate interest group  """

        ig_id = self._get_interest_group_id(InterestGroupName)
        self._participant_interestgroups_deactivate(ig_id)

    @logged()
    def OpsParticipantCloneBook(self, SourceBook, NewBookNames, User=None):
        """Clone new book using SourceBook"""

        self._participant_book_clone(SourceBook, NewBookNames.split(';'))

    # USER Functions
    @logged()
    def OpsUpdateUserDetails(self, Username, Changes, User=None):
        """ Edit details of user """

        changes = utils.name_value_pair_to_dictionary(Changes, ';', '=')

        self._user_userupdate(Username, **changes)

    @logged()
    def OpsUpdateUserBooks(self, Username, AssignBooks=None, UnassignBooks=None, AssignBookList=None,
                           UnassignBookList=None, ExpectedStatusCode=None, User=None):
        """ Assign/Un assign books/booklist for a user """

        user_id = [self._get_user_id_of_user(Username)]

        books = self._user_books(user_id)

        alloc_ids = self._get_object_ids_by_object_names(books['unallocatedBooks'], AssignBooks)

        dealloc_ids = self._get_object_ids_by_object_names(books['allocatedBooks'], UnassignBooks)

        alloc_list_ids = self._get_object_ids_by_list_names(books['unallocatedBooklists'], AssignBookList)

        dealloc_list_ids = self._get_object_ids_by_list_names(books['allocatedBooklists'], UnassignBookList)

        self._users_object_assignment_changes('Book', user_id, alloc_ids=alloc_ids, dealloc_ids=dealloc_ids,
                                              alloc_list_ids=alloc_list_ids, dealloc_list_ids=dealloc_list_ids,
                                              expected_status_code=ExpectedStatusCode)

    @logged()
    def OpsUpdateUserLegalEntity(self, Username, AssignLEs=None, UnassignLEs=None, ExpectedStatusCode=None, User=None):
        """ Assign/Un assign LE for a user """

        user_id = [self._get_user_id_of_user(Username)]

        legal_entity = self._user_legal_entity(user_id)

        alloc_ids = self._get_object_ids_by_object_names(legal_entity['unallocatedLegalEntity'], AssignLEs)

        dealloc_ids = self._get_object_ids_by_object_names(legal_entity['allocatedLegalEntity'], UnassignLEs)

        self._users_object_assignment_changes('Permitted LE', user_id, alloc_ids=alloc_ids, dealloc_ids=dealloc_ids,
                                              expected_status_code=ExpectedStatusCode)

    @logged()
    def OpsUpdateUserProducts(self, Username, AssignProducts=None, UnassignProducts=None, ExpectedStatusCode=None,
                              AssignProductList=None, UnassignProductList=None, User=None):
        """ Assign/Un assign Products for a user """

        user_id = [self._get_user_id_of_user(Username)]

        products = self._user_products(user_id)

        alloc_ids = self._get_direct_type_object_ids_by_object_name(products['unallocatedProducts'], AssignProducts)

        dealloc_ids = self._get_direct_type_object_ids_by_object_name(products['allocatedProducts'], UnassignProducts)

        alloc_list_ids = self._get_object_ids_by_list_names(products['unallocatedProductlists'], AssignProductList)

        dealloc_list_ids = self._get_object_ids_by_list_names(products['allocatedProductlists'], UnassignProductList)

        self._users_object_assignment_changes('Product', user_id, alloc_ids=alloc_ids, dealloc_ids=dealloc_ids,
                                              alloc_list_ids=alloc_list_ids, dealloc_list_ids=dealloc_list_ids,
                                              expected_status_code=ExpectedStatusCode)

    @logged()
    def OpsMultiUserActions(self, UserNames, ObjectType, Category, AllocateItems=None, UnallocateItems=None,
                            AllocateListItems=None, UnallocateListItems=None, User=None):
        """Multi User Actions to perform Books, BookList, Product, ProductList, LE's"""

        user_ids = self._get_participant_userids_of_users(UserNames)

        username_userid_pair = zip(UserNames.split(';'), user_ids)

        username_userids = [{'userName': u[0], 'userID': u[1]} for u in username_userid_pair]

        data = self._users_objects(username_userids, Category, ObjectType).json()['data']['data']

        alloc_ids = self._get_ids_by_name(data['unAllocatedObjects'], AllocateItems)

        dealloc_ids = self._get_ids_by_name(data['allocatedObjects'], UnallocateItems)

        alloc_list_ids = self._get_ids_by_name(data['unAllocatedObjectLists'], AllocateListItems)

        dealloc_list_ids = self._get_ids_by_name(data['allocatedObjectLists'], UnallocateListItems)

        self._users_object_assignment_changes(ObjectType, user_ids, alloc_ids=alloc_ids, dealloc_ids=dealloc_ids,
                                              alloc_list_ids=alloc_list_ids, dealloc_list_ids=dealloc_list_ids)

    @logged()
    def OpsUpdateUserInterestGroups(self, Username, AssignIGs=None, UnassignIGs=None, ExpectedStatusCode=None,
                                    User=None):
        """ Assign/Un assign IG for a user """

        user_id = self._get_user_id_of_user(Username)

        eligible_interest_groups = self._user_interest_groups_eligible(user_id)
        alloc_object_id = self._get_group_ids_by_group_name(eligible_interest_groups['interestgroups'], AssignIGs)

        interest_groups = self._user_interest_groups(user_id)
        dealloc_object_id = self._get_ids_by_group_name(interest_groups['interestgroups'], UnassignIGs)

        self._users_interest_groups_add_remove(user_id, alloc_object_id=alloc_object_id,
                                               dealloc_object_id=dealloc_object_id,
                                               expected_status_code=ExpectedStatusCode)

    @logged()
    def OpsUserInterestGroupSubscription(self, Username, InterestGroupName, ChangeUserSubscription,
                                         ExpectedStatusCode=None, User=None):
        """Change IG subscription"""

        user_id = self._get_user_id_of_user(Username)

        interest_groups = self._user_interest_groups(user_id)['interestgroups']

        ig_id = self._get_ids_by_group_name(interest_groups, InterestGroupName)[0]

        self._user_interestgroups_change_user_subscription(ig_id, ChangeUserSubscription,
                                                           expected_status_code=ExpectedStatusCode)

    @logged()
    def OpsCloneUser(self, Username, CloneUserDetails1, SalesForceId=None, SalesForceType='NEW', User=None):
        """Clone user as per the details in CloneUserDetails1

        Note : Function will support only one user (CloneUserDetails1) to be cloned """

        user_id = self._get_user_id_of_user(Username)

        CloneUserDetails1 = utils.name_value_pair_to_dictionary(CloneUserDetails1, ';', '=')

        self._user_clone(user_id, CloneUserDetails1, SalesForceId, SalesForceType)

    @logged()
    def OpsCloneUserObjects(self, ObjectType, SourceUser, DestinationUser, ExpectedStatusCode=None,
                            User=None):
        """Copy access Books/products"""

        source_user_id = self._get_user_id_of_user(SourceUser)

        destination_user_id = [self._get_user_id_of_user(x) for x in DestinationUser.split(';')]

        self._user_objects_clone(ObjectType, source_user_id, destination_user_id,
                                 expected_status_code=ExpectedStatusCode)

    @logged()
    def OpsGenerateSalesForceID(self, User):
        """Generate random number which is to be used as sales force id number"""

        return'{0}'.format(int(time.strftime('%j%H%M%S')))

    @logged()
    def OpsSetParticipant(self, Participant, User=None):
        """choose the specified participant from main DMS home and initialise group id

         Applicable only when the user is logged in as internal user"""

        list_ = self._participant_all().json()['data']['data']['participants']

        group_id = self._get_values_by_names(list_, Participant, 'name', 'groupID')[0]

        self.group_id = group_id

    @logged()
    def OpsFourEyeWorkflowActions(self, FilterCriteria, SelectRecord, Action, Comments='Auto Test', User=None):
        """Perform all 4 eye workflow actions.

         Apply filter criteria & select the record and perform the given 4eye workflow action i.e Approve/reject etc """

        records = self._get_four_eye_authorization_records(FilterCriteria).json()['data']['data']['authRecords']

        record = self._four_eye_select_record(records, SelectRecord)

        wf_action_id = self._get_values_by_names(record['action'], Action, 'workflowActName', 'workflowActID')[0]

        self._salesforce_authAction(record['workflowType'], [record['id']], wf_action_id, Comments)

    # GET FUNCTIONS #
    @logged()
    def OpsGetParticipantBooks(self, BookType, User=None):
        """Get list of Books/BookList for a participant """

        if BookType == 'books':
            item = 'objectName'
        elif BookType == 'bookLists':
            item = 'listName'
        else:
            raise Exception('{BookType}Invalid Book Type'.format(booktype=BookType))

        result = self._participant_books().json()['data']['data'][BookType]

        result = [x[item] for x in result]

        return ";".join([i for i in result])

    @logged()
    def OpsGetParticipantSubGroupMembers(self, SubGroupName, User=None):
        """Get sub group members for a subgroup"""

        members_list = self._get_subgroup_members(SubGroupName).json()['data']['data']['users']

        subgroup_members = [member['userName'] for member in members_list]

        return ";".join([member for member in subgroup_members])

    @logged()
    def OpsGetParticipantInterestGroupUsers(self, InterestGroupName, User=None):
        """Get users for IG"""

        ig_id = self._get_interest_group_id(InterestGroupName)

        list_of_users = self._participant_interestgroups_users(ig_id)

        return ";".join([user['userName'] for user in list_of_users])

    @logged()
    def OpsGetParticipantInterestGroups(self, User=None):
        """Get list of all ig's names for a participant"""

        igs = self._participant_interestgroups()

        return ";".join([ig['name'] for ig in igs])

    @logged()
    def OpsGetParticipantInterestGroupProperty(self, InterestGroupName, Property, User=None):
        """Get participant Interest group Property for given IG"""

        igs = self._participant_interestgroups()

        return self._get_items_from_list_of_dictionaries(igs, 'name', Property, InterestGroupName)[0]

    @logged()
    def OpsGetParticipantProducts(self, DataType, User=None):
        """Get list of products/ProductList for a participant """

        if DataType in ['allocatedProducts', 'unallocatedProducts']:
            item = 'objectName'
        elif DataType == 'productLists':
            item = 'listName'
        else:
            raise Exception('{datatype}Invalid DataType Type'.format(datatype=DataType))

        result = self._participant_products().json()['data']['data'][DataType]

        result = [x[item] for x in result]

        return ";".join([i for i in result])

    @logged()
    def OpsGetParticipantLegalEntity(self, User=None):
        """Get list of LE for a participant """

        result = self._participant_legalEntity().json()['data']['data']['participants']

        result = [x['name'] for x in result]

        return ";".join([i for i in result])

    @logged()
    def OpsGetUserDetails(self, Username, GetField, User=None):
        """Get user details for the given field email, phone etc"""

        data = self._user_user(Username).json()['data']['data']

        if GetField in ['message', 'requestSrc', 'allowAction']:
            return data['action'][GetField]

        return data[GetField]

    @logged()
    def OpsGetAllUserNames(self, User=None):
        """ Get All User names for a participant"""

        users = self._participant_users().json()['data']['data']['users']
        return ";".join([u['userName'] for u in users])

    @logged()
    def OpsGetUserBooks(self, Username, AllocationType, User=None):
        """Get allocated or unallocated books/booklist for a user """

        user_id = self._get_user_id_of_user(Username)

        actual_books = self._user_books(user_id)[AllocationType]

        if AllocationType in ['allocatedBooks', 'unallocatedBooks']:
            books_items = [book['objectName'] for book in actual_books]
        elif AllocationType in ['allocatedBooklists', 'unallocatedBooklists']:
            books_items = [book['listName'] for book in actual_books]
        else:
            raise Exception('{allocationType}Invalid Allocation Type'.format(allocationType=AllocationType))

        return ";".join(books_items)

    @logged()
    def OpsGetUserLegalEntities(self, Username, AllocationType, User=None):
        """Get allocated or unallocated LE's for a user """

        user_id = self._get_user_id_of_user(Username)

        legal_entities = self._user_legal_entity(user_id)[AllocationType]

        return ";".join([legal_entity['objectName'] for legal_entity in legal_entities])

    @logged()
    def OpsGetUserProducts(self, Username, AllocationType, User=None):
        """Get allocated or unallocated products/product list for a user """

        user_id = self._get_user_id_of_user(Username)

        actual_products = self._user_products(user_id)[AllocationType]

        if AllocationType in ['allocatedProducts', 'unallocatedProducts']:
            product_items = [product['objectName'] for product in actual_products if product['listName'] == 'Direct']
        elif AllocationType in ['allocatedProductlists', 'unallocatedProductlists']:
            product_items = [product['listName'] for product in actual_products]
        else:
            raise Exception('{allocationType}Invalid Allocation Type'.format(allocationType=AllocationType))

        return ";".join(product_items)

    @logged()
    def OpsGetUserInterestGroups(self, Username, AllocationType, User=None):
        """Get allocated or unallocated IG for a user """

        user_id = self._get_user_id_of_user(Username)

        if AllocationType == 'Assigned':
            interest_groups = self._user_interest_groups(user_id)['interestgroups']

        if AllocationType == 'Unassigned':
            interest_groups = self._user_interest_groups_eligible(user_id)['interestgroups']

        return ";".join([item['groupName'] for item in interest_groups])

    @logged()
    def OpsGetUserInterestGroupSubscription(self, Username, InterestGroupName, User=None):
        """Get Interest Group subscription for a user i.e T/F"""

        user_id = self._get_user_id_of_user(Username)

        interest_groups = self._user_interest_groups(user_id)['interestgroups']

        return self._get_items_from_list_of_dictionaries(
            interest_groups, 'groupName', 'subscribeIndicator', InterestGroupName)[0]

    @logged()
    def OpsGetAllBooksInBookList(self, BookList, User=None):
        """ Gets all the books assigned in the specified booklist"""

        books = self._get_participant_booklists_books(BookList)

        return ';'.join([item['name'] for item in books])

    @logged()
    def OpsGetAllProductsInProductList(self, ProductList, User=None):
        """ Gets all the products assigned in the specified productlist"""

        books = self._get_participant_productlists_products(ProductList)

        return ';'.join([item['name'] for item in books])

    @logged()
    def OpsGetTradingPermissions(self, PartyLEs, RelationTypePartyA, RelationTypePartyB,
                                 Counterparty, SelectLE=None, SelectBIC=None, User=None):
        """Get the trading permission(as pairs) for the  list of partyLE's and counterpartyLE's
        Output Example: 'TST154bklegalentityA1:TST154bklegalentityB1' ; 'TST154BKLEA1:TST154BKLEB1'"""

        le_ids = self._get_le_ids_for_le_names(PartyLEs)

        permission_type_record = self._get_permission_type_record(RelationTypePartyA, RelationTypePartyB)

        cparty_gro_id = self._get_trading_permission_counter_party_id(permission_type_record, Counterparty, le_ids)

        if SelectLE is None and SelectBIC is None:
            cparty_le_ids = []
        else:
            cparty_le_ids = self._get_trading_permission_counterparty_le_ids(cparty_gro_id, le_ids, SelectLE, SelectBIC)

        le_pairs = self._tradingpermission_legalentitypairs(permission_type_record['relationTypePartyAName'],
                                                            permission_type_record['relationTypePartyBName'],
                                                            le_ids,
                                                            cparty_gro_id,
                                                            cparty_le_ids).json()['data']['data']['legalEntityPairs']
        result = []
        for item in le_pairs:
            row = ("{{'LEBIC': '{lebic}',"
                   "'CptyLEBIC': '{cpty_lebic}',"
                   "'LEName': '{le_name}',"
                   "'CptyLEName': '{cpty_le_name}'}}").format(lebic=item['partyLegalEntityBIC'],
                                                              cpty_lebic=item['counterpartyLegalEntityBIC'],
                                                              le_name=item['partyLegalEntityName'],
                                                              cpty_le_name=item['counterpartyLegalEntityName'])

            result.append(row)

        return ";".join([i for i in result])

    @logged()
    def OpsGetMasterConfirmationsLEPairs(self, PartyLEs, Counterparty, SelectLEs=None, SelectBICs=None,  User=None):
        """Get LE Pairs for master confirmation
        Output Example: 'TST154bklegalentityA1:TST154bklegalentityB1' ; 'TST154BKLEA1:TST154BKLEB1'"""

        le_ids = self._get_le_ids_for_le_names(PartyLEs)

        cparty_gro_id = self._get_mca_counter_party_id(le_ids, Counterparty)

        if SelectLEs is None and SelectBICs is None:
            cparty_le_ids = []
        else:
            cparty_le_ids = self._get_mca_counterparty_le_ids(le_ids, cparty_gro_id, SelectLEs, SelectBICs)

        le_pairs = self._mca_legalentitypairs(le_ids, cparty_gro_id,
                                              cparty_le_ids).json()['data']['data']['legalEntityPairs']

        result = []
        for item in le_pairs:
            row = ("{{'LEBIC': '{lebic}',"
                   "'CptyLEBIC': '{cpty_lebic}',"
                   "'LEName': '{le_name}',"
                   "'CptyLEName': '{cpty_le_name}'}}").format(lebic=item['partyLegalEntityBIC'],
                                                              cpty_lebic=item['counterpartyLegalEntityBIC'],
                                                              le_name=item['partyLegalEntityName'],
                                                              cpty_le_name=item['counterpartyLegalEntityName'])

            result.append(row)

        return ";".join([i for i in result])

    @logged()
    def OpsGetMasterConfirmations(self, PartyLE, Counterparty, CounterPartyLE, User=None):
        """Get master confirmation for the given party and counterparty"""

        le_id = self._get_le_ids_for_le_names(PartyLE)

        cparty_gro_id = self._get_mca_counter_party_id(le_id, Counterparty)

        cparty_le_id = self._get_mca_counterparty_le_ids(le_id, cparty_gro_id, CounterPartyLE)[0]

        mca_list = self._mca_mdt(le_id[0], cparty_le_id).json()['data']['data']['mcaList']

        result = []
        for item in mca_list:
            row = ("{""{"
                   "'PRODUCTNAME': '{productName}',"
                   "'MASTERDOCTYPE': '{mdtName}',"
                   "'CONTRACTUAL DEFINITION': '{ccdName}',"
                   "'DETAIL TYPE': '{mddtName}',"
                   "'DETAILS': '{gmcdName}',"
                   "'CONFIRMATION DATE':'{ss}'"
                   "}""}").format(productName=item['productName'],
                                  mdtName=item['mdtName'],
                                  ccdName=item['ccdName'],
                                  mddtName=item['mddtName'],
                                  gmcdName=item['gmcdName'],
                                  ss=item['confDate'])

            result.append(row)

        return ";".join([i for i in result])

    # Helper Functions
    @logged()
    def _get_participant_booklists_books(self, book_list):
        """ Rest call to get the books for the specified booklist"""
        data = {'listNames': [book_list]}

        response = self._post('/opswire-server/participant/booklists/books/{g_id}'.format(g_id=self.group_id),
                              data=data)
        return response.json()['data']['data']['allocatedBooks']

    @logged()
    def _get_participant_productlists_products(self, product_list):
        """ Rest call to get the products for the specified productlist"""
        data = {'listNames': [product_list]}

        response = self._post('/opswire-server/participant/productlists/products/{g_id}'.format(g_id=self.group_id),
                              data=data)
        return response.json()['data']['data']['allocatedProducts']

    @logged()
    def _participant_booklist_assignment_changes(self, book_list, add_members, remove_members, expected_status_code):
        """ Call to update the participant booklist"""

        data = {'listName': [book_list],
                'objectTypeName': '',
                'addMembers': add_members,
                'removeMembers': remove_members
                }

        return self._post('/opswire-server/participant/booklists/AssignmentChanges/{g_id}'.format(g_id=self.group_id),
                          data=data, expected_status_code=expected_status_code)

    @logged()
    def _participant_productlist_assignment_changes(self, product_list, add_members,
                                                    remove_members, expected_status_code):
        """Rest call to update the Participant Product list"""

        data = {'listName': [product_list],
                'objectTypeName': '',
                'addMembers': add_members,
                'removeMembers': remove_members
                }

        return self._post('/opswire-server/participant/productlists/AssignmentChanges/{g_id}'.format(g_id=self.group_id),
            data=data, expected_status_code=expected_status_code)

    @logged()
    def _logout(self):
        """ Call Logout rest API"""

        return self._get('/opswire-server/logout')

    @logged()
    def _participant_profile(self):
        """ Construct request payload and call Participant Profile rest API call"""

        data = {
            'name': '',
            'shortName': '',
            'bic': '',
            'subTypeShortName': '',
            'activatedInd': '',
            'enabledInd': '',
            'typeShortName': 'Part'
        }

        return self._post('/opswire-server/participant/profile/{group_id}'.
                          format(group_id=self.participant_group_id), data=data)

    @logged()
    def _participant_all(self):
        """Rest api call to get all MW participants. This call is applicable only for internal users

        All MW participant will be loaded so the processing time will be slightly higher than other rest API call"""

        return self._get('/opswire-server/participant/all')

    @logged()
    def _participant_usernames(self):
        """ Call participant usernames rest API """
        return self._get('/opswire-server/participant/usernames/{group_id}'.format(group_id=self.group_id))

    @logged()
    def _participant_users(self):
        """ Call participant users rest API call"""
        return self._get('/opswire-server/participant/users/{group_id}'.format(group_id=self.group_id))

    @logged()
    def _participant_subgroups(self):
        """ Call participant subgroups rest API"""
        return self._get('/opswire-server/participant/subgroups/{group_id}'.format(group_id=self.group_id))

    @logged()
    def _participant_books(self):
        """ Call books rest API"""
        return self._get('/opswire-server/participant/books/{group_id}'.format(group_id=self.group_id))

    @logged()
    def _participant_products(self):
        """ Call products rest API"""
        return self._get('/opswire-server/participant/products/{group_id}'.format(group_id=self.group_id))

    @logged()
    def _participant_legalEntity(self):
        """ Call legalEntity rest API"""
        return self._get('/opswire-server/participant/legalEntity/{group_id}'.format(group_id=self.group_id))

    @logged()
    def _participant_books_update(self, add, expected_status_code):
        """ Construct request payload and call books update rest API"""
        data = {
            'addBooks': add,
            'removeBooks': []
        }

        return self._post('/opswire-server/participant/books/update/{group_id}'.format(group_id=self.group_id),
                          data=data, expected_status_code=expected_status_code)

    @logged()
    def _get_participant_userids_of_users(self, usernames):
        """ get each user ids of user names in a participant"""

        users = self._participant_users().json()['data']['data']['users']

        return [self._get_values_by_names(users, u, 'userName', 'userId')[0]
                for u in usernames.split(';')]

    @logged()
    def _participant_booklists_create(self, book_lists, expected_status_code):
        """ Construct request payload and call book list update rest API"""

        data = {
            'lists': book_lists
        }

        return self._post('/opswire-server/participant/booklists/create/{group_id}'.format(group_id=self.group_id),
                          data=data, expected_status_code=expected_status_code)

    @logged()
    def _participant_productlists_create(self, product_lists, expected_status_code):
        """construct request payload and call product list rest API"""

        data = {'lists': product_lists}
        return self._post('/opswire-server/participant/productlists/create/{group_id}'.
                          format(group_id=self.group_id), data=data, expected_status_code=expected_status_code)

    @logged()
    def _participant_interestgroups_users(self, ig_id):
        """ Get allocated IG for a given user. """

        params = {'interestGroupID': ig_id}

        response = self._get('/opswire-server/participant/interestgroups/users/{group_id}'.
                             format(group_id=self.group_id), params=params)

        return response.json()['data']['data']['users']

    @logged()
    def _participant_interest_groups_users_eligible(self, ig_id):
        """Get eligible users for a IG"""

        params = {'interestGroupID': ig_id}

        response = self._get('/opswire-server/participant/interestgroups/users/eligible/{group_id}'.
                             format(group_id=self.group_id), params=params)

        return response.json()['data']['data']['users']

    @logged()
    def _participant_interestgroups_assign_unassign_users(self, ig_id, assign_users_ids,
                                                          unassign_users_ids, expected_status_code):
        """Call participant ig Assign & Unassign rest api """

        data = {
            'interestGroupId': ig_id,
            'assignUsers': assign_users_ids,
            'unAssignUsers': unassign_users_ids
        }

        return self._post('/opswire-server/participant/interestgroups/assignUnassignUsers/{group_id}'.
                          format(group_id=self.group_id), data=data, expected_status_code=expected_status_code)

    @logged()
    def _participant_interestgroups_modify(self, ig_id, name, expected_status_code):
        """call modify IG name rest api """

        data = {
            'interestGroupName': name,
            'interestGroupID': ig_id
        }
        return self._post('/opswire-server/participant/interestgroups/modify/{group_id}'.format(group_id=self.group_id),
                          data=data, expected_status_code=expected_status_code)

    @logged()
    def _participant_interestgroups(self):
        """call modify IG name rest api """

        response = self._get('/opswire-server/participant/interestgroups/{group_id}'.format(group_id=self.group_id))
        return response.json()['data']['data']['interestGroups']

    @logged()
    def _participant_interestgroups_deactivate(self, ig_id):
        """Call deactivate IG rest API"""

        params = {'interestGroupID': ig_id}
        return self._get('/opswire-server/participant/interestgroups/deactivate/{group_id}'.
                         format(group_id=self.group_id), params=params)

    @logged()
    def _participant_book_clone(self, source_book, new_book_names):
        """Call participant clone book rest API"""

        params = {'sourceBookName': source_book}
        data = {'bookNames': new_book_names}

        return self._post('/opswire-server/participant/book/clone/{group_id}'.
                          format(group_id=self.group_id), params=params, data=data)

    @logged()
    def _user_user(self, username):
        """ Construct request payload and call user user rest API"""
        data = {
            'fullName': '',
            'userName': username,
            'activatedInd': '',
            'enabledInd': '',
            'email': ''
        }

        return self._post('/opswire-server/user/user/{group_id}'.format(group_id=self.group_id), data=data)

    @logged()
    def _user_userupdate(self, username, **kwargs):
        """ Call the user_userupdate rest API call.

            First get the current settings from the user.

            Then apply the changes given in **kwargs.
        """
        current_data = self._user_user(username).json()['data']['data']

        # A template for the data to be updated
        data = {
            'userName': None,
            'userId': None,
            'dmsWriteAccessInd': None,
            'activatedInd': None,
            'enabledInd': None,
            'internalInd': None,
            'email': None,
            'phone': None,
            'userType': None,
            'hideTraderName': None,
            'opswireAccType': None,
            'subGroup': None
        }

        # it will either take the value from kwargs
        # or take the value from the current settings for the user
        for key in data:
            if key in kwargs:
                data[key] = kwargs[key]
            else:
                data[key] = current_data[key]

        return self._post('/opswire-server/user/userupdate/{group_id}'.format(group_id=self.group_id), data=data)

    @logged()
    def _user_books(self, user_id):
        """ Get allocated/unallocated books list for a given user. """

        params = {'userID': user_id}
        response = self._get('/opswire-server/user/books/{group_id}'.format(group_id=self.group_id), params=params)
        return response.json()['data']['data']

    @logged()
    def _user_objects_clone(self, object_type, source_userid, destination_userid, expected_status_code):
        """Call clone books/products i.e copyaccess Rest API """

        data = {
            'objectType': object_type,
            'sourceUserID': source_userid,
            'destinationUserIDs': destination_userid
        }

        return self._post('/opswire-server/user/objects/clone/{group_id}'.format(group_id=self.group_id), data=data,
                          expected_status_code=expected_status_code)

    @logged()
    def _user_interestgroups_change_user_subscription(self, ig_id, indicator, expected_status_code):
        """call IG subscription rest API"""

        data = {
            'intGroupId': ig_id,
            'subChangeIndicatior': indicator
        }
        self._post('/opswire-server/user/interestgroups/changeUserSubscription/{group_id}'.
                   format(group_id=self.group_id), data=data, expected_status_code=expected_status_code)

    @logged()
    def _user_legal_entity(self, user_id):
        """ Get allocated/unallocated Le list for a given user. """

        params = {'userID': user_id}
        response = self._get('/opswire-server/user/legalEntity/{group_id}'.format(group_id=self.group_id),
                             params=params)
        return response.json()['data']['data']

    @logged()
    def _user_products(self, user_id):
        """ Get allocated/unallocated products for a given user. """

        params = {'userID': user_id}
        response = self._get('/opswire-server/user/products/{group_id}'.format(group_id=self.group_id),
                             params=params)
        return response.json()['data']['data']

    @logged()
    def _user_interest_groups(self, user_id):
        """ Get allocated IG for a given user. """

        params = {'userID': user_id}
        response = self._get('/opswire-server/user/interestgroups/{group_id}'.format(group_id=self.group_id),
                             params=params)
        return response.json()['data']['data']

    @logged()
    def _user_interest_groups_eligible(self, user_id):
        """ Get eligible IG for a given user. """

        params = {'userID': user_id}
        response = self._get('/opswire-server/user/interestgroups/eligible/{group_id}'.format(group_id=self.group_id),
                             params=params)
        return response.json()['data']['data']

    @logged()
    def _users_subgroup_assignment_changes(self, user_ids, alloc_ids, expected_status_code):
        """Construct request payload and call SubgroupAssignmentChanges"""
        data = {
            'allocIDs': alloc_ids,
            'allocListIDs': [],
            'deallocIDs': [],
            'deallocListIDs': [],
            'userIDs': user_ids
        }
        return self._post('/opswire-server/users/SubgroupAssignmentChanges/{group_id}'.format(group_id=self.group_id),
                          data=data, expected_status_code=expected_status_code)

    @logged()
    def _user_clone(self, user_id, clone_users, salesforce_id, sales_force_id_type):
        """Call clone user rest API"""

        params = {'userID': user_id}

        data = {'users': [clone_users],
                'salesforceID': salesforce_id
                }

        if salesforce_id:
            self._salesforce_salesforceRequest(salesforce_id, sales_force_id_type)

        return self._post('/opswire-server/user/clone/{group_id}'.
                            format(group_id=self.group_id), data=data, params=params)

    @logged()
    def _get_user_id_of_user(self, username):
        """ Get user ID for a given user. """

        return self._user_user(username).json()['data']['data']['userId']

    @logged()
    def _get_user_ids_of_users(self, username):
        """Get user id for a list of username"""

        if username:
            return [self._get_user_id_of_user(user) for user in username.split(";")]
        else:
            return []


    @logged()
    def _users_object_assignment_changes(self, object_type, user_id, alloc_ids=None, dealloc_ids=None,
                                         alloc_list_ids=None, dealloc_list_ids=None, expected_status_code=None):
        """ Call assignment API for the given data. """
        if not alloc_ids:
            alloc_ids = []

        if not dealloc_ids:
            dealloc_ids = []

        if not alloc_list_ids:
            alloc_list_ids = []

        if not dealloc_list_ids:
            dealloc_list_ids = []

        data = {
            'allocIDs': alloc_ids,
            'allocListIDs': alloc_list_ids,
            'deallocIDs': dealloc_ids,
            'deallocListIDs': dealloc_list_ids,
            'objectType': object_type,
            'userIDs': user_id
        }

        return self._post('/opswire-server/users/objectAssignmentChanges/{group_id}'.format(group_id=self.group_id),
                          data=data, expected_status_code=expected_status_code)

    @logged()
    def _users_interest_groups_add_remove(self, user_id, alloc_object_id=None, dealloc_object_id=None,
                                          expected_status_code=None):
        """construct request payload and call rest api  - addremove interestgroup"""

        if not alloc_object_id:
            alloc_object_id = []
        if not dealloc_object_id:
            dealloc_object_id = []

        data = {
            'allocObjectId': alloc_object_id,
            'deallocObjectId': dealloc_object_id,
            'userID': user_id
        }

        return self._post('/opswire-server/user/interestgroups/addRemove/{group_id}'.format(group_id=self.group_id),
                          data=data, expected_status_code=expected_status_code)

    @logged()
    def _users_objects(self, users_list, category, obejct_type_name):
        """ Call to users objects"""

        data = {'users': users_list,
                'category': category,
                'objectTypeName': obejct_type_name
                }

        return self._post('/opswire-server/users/objects/{g_id}'.format(g_id=self.group_id), data=data)

    @logged()
    def _salesforce_salesforceRequest(self, salesforce_id, request_type):
        """call sales force id rest API"""

        data = {'action': request_type,
                'salesforceID': salesforce_id }

        return self._post('/opswire-server/salesforce/salesforceRequest/{group_id}'.
                          format(group_id=self.group_id), data=data)


    @logged()
    def _salesforce_authAction(self, workflow_type, auth_id, wf_action_id, comments):
        """Rest API call to perform 4eye workflow action"""

        data = {
            'workflowType': workflow_type,
            'authComments': comments,
            'authIdList': auth_id,
            'wfActionId': wf_action_id
        }

        return self._post('/opswire-server/salesforce/authAction/{groupid}'.format(groupid=self.group_id),  data=data)

    @logged()
    def _salesforce_authorizationRecords(self, workflow_type, auth_object, auth_type):
        """ Rest api call to get all authorization records for the given criteria"""

        data = {
            'authObject': auth_object,
            'authType': auth_type,
            'authorizationID': "",
            'fromDate': time.strftime("%d-%b-%Y"),
            'toDate': time.strftime("%d-%b-%Y"),
            'workflowType': workflow_type
        }

        return self._post('/opswire-server/salesforce/authorizationRecords/{groupid}'.format(groupid=self.group_id),
                          data=data)

    @logged()
    def _salesforce_authorizationFilters(self):
        """ Rest api call to return the list of filters"""

        return self._get('/opswire-server/salesforce/authorizationFilters/{group_id}'.
                         format(group_id=self.group_id))

    @logged()
    def _tradingpermission_legalentitypairs(self,
                                            party_relationship_name,
                                            cparty_relationship_name,
                                            party_le_ids, cparty_id, cparty_le_ids):
        """REST API call to get list of LE pairs"""

        data = {
            'partyRelationshipTypeName': party_relationship_name,
            'counterpartyRelationshipTypeName': cparty_relationship_name,
            'partyGroupID': self.group_id,
            'partyLegalEntityIds': party_le_ids,
            'counterpartyGroupID': cparty_id,
            'counterpartyLegalEntityIds': cparty_le_ids

        }

        response = self._post('/opswire-server/tradingpermission/legalentitypairs/{group_id}'.
                             format(group_id=self.group_id), data=data)
        return response

    @logged()
    def _tradingpermission_relationshiptypes(self):
        """ REST API call to get list of trading permission relation ship types
         example : Bank-Bank, Bank-EndUser etc"""

        params = {}
        response = self._get('/opswire-server/tradingpermission/relationshiptypes/{group_id}'.
                             format(group_id=self.group_id), params=params)
        return response

    @logged()
    def _filter_counterpartyLEs_tradingpermission(self, cparty_id, le_ids, search_type, search_text):
        """REST API call to filter list of counterparty LE's using the search text"""

        data = {
            'counterpartyGroupId': cparty_id,
            'partyLegalEntityIds': le_ids,
            'searchText': search_text,
            'searchType': search_type,
            'excludeFCM': ''
        }

        response = self._post('/opswire-server/filter/counterpartyLEs/tradingpermission/{group_id}'.
                             format(group_id=self.group_id), data=data)
        return response

    @logged()
    def _filter_counter_parties(self, search_text, relationship_name, le_ids):
        """REST API call to filter list of counterparties using the search text"""

        data = {
            'relationshipTypeName': relationship_name,
            'partyGroupId': self.group_id,
            'partyLegalEntityId': le_ids,
            'searchText': search_text
        }
        response = self._post('/opswire-server/filter/counterparties/tradingpermission/{group_id}'.
                              format(group_id=self.group_id), data=data)

        return response

    @logged()
    def _mca_mdt(self, le_id, cparty_id):
        """REST API to get list of MCA"""

        data = {
            'productName': '',
            'partyGroupID': self.group_id,
            'partyLegalEntityId': le_id,
            'counterpartyLegalEntityId': cparty_id,
            'masterDocTypeName': ''
        }

        response = self._post('/opswire-server/mca/mdt/{group_id}'.
                              format(group_id=self.group_id), data=data)
        return response


    @logged()
    def _mca_legalentitypairs(self, le_ids, cparty_gro_id, cparty_le_ids):
        """REST API to get list of MCA LE pairs"""

        data = {
            'partyGroupID': self.group_id,
            'partyLegalEntityIds': le_ids,
            'counterpartyGroupID': cparty_gro_id,
            'counterpartyLegalEntityIds': cparty_le_ids,
            'allLegalEntityIndicator': ''
        }

        response = self._post('/opswire-server/mca/legalentitypairs/{group_id}'.
                              format(group_id=self.group_id), data=data)
        return response

    @logged()
    def _filter_counterpartyLEs_mca(self, cparty_gro_id, party_le_ids, search_text, search_type):
        """REST API to get counter party LE  list"""

        data = {
            'counterpartyGroupId': cparty_gro_id,
            'partyLegalEntityIds': party_le_ids,
            'searchText': search_text,
            'searchType': search_type,
            'excludeFCM': 'true'
        }

        response = self._post('/opswire-server/filter/counterpartyLEs/mca/{group_id}'.
                              format(group_id=self.group_id), data=data)
        return response

    @logged()
    def _filter_counter_parties_mca(self, le_ids, search_text):
        """REST API to get counter party list"""

        data = {
            'partyGroupId': self.group_id,
            'partyLegalEntityId': le_ids,
            'searchText': search_text
        }
        response = self._post('/opswire-server/filter/counterparties/mca/{group_id}'.
                              format(group_id=self.group_id), data=data)
        return response

    @logged()
    def _get_trading_permission_counterparty_le_ids(self, cparty_gro_id, le_ids, select_le, select_bic):
        """Get the list of counter party le ids where cparty le was granted permission with the given party le's"""

        if select_le:
            search_type = 'name'
            select_items = select_le
        elif select_bic:
            search_type = 'bic'
            select_items = select_bic
        else:
            raise Exception('selectLE and selectBIC are conditional optional, both cannot be empty')

        search_text = select_items.split(';')[0][:3]
        cpty_les = self._filter_counterpartyLEs_tradingpermission(cparty_gro_id, le_ids, search_type,
                                                                  search_text).json()['data']['data']['counterpartyLEs']

        return self._get_values_by_names(cpty_les, select_items, search_type, 'id')

    @logged()
    def _get_trading_permission_counter_party_id(self, record, counter_party, le_ids):
        """Get the list of counter participant ids where cparty was granted permission with the given party le's"""

        cparty_relationship_name = record['relationTypePartyBName']

        counter_parties = self._filter_counter_parties(counter_party[:3],
                                                cparty_relationship_name,
                                                le_ids).json()['data']['data']['counterparties']

        utils.assertIsNotNone(counter_parties, "No Counterparty Match found for criteria - '{cpty}'".
                              format(cpty=counter_party[:3]))

        return self._get_ids_by_name(counter_parties, counter_party)[0]

    @logged()
    def _get_permission_type_record(self, partyA_type, partyB_type):
        """ Get the matching permission type record for the given party A& B type
         example : partyA_type - Bank, partyB_type-EndUser """

        records = self._tradingpermission_relationshiptypes().json()['data']['data']['relationshipTypes']

        select_record_criteria = {'relationTypePartyAName': partyA_type,
                                  'relationTypePartyBName': partyB_type}

        record = utils.find_in_list_of_dictionaries(records, **select_record_criteria)

        utils.assertIsNotNone(record, "Couldn't find record: {select_record_criteria} in list of records {records}".
                              format(select_record_criteria=select_record_criteria, records=records))

        return record

    @logged()
    def _get_direct_type_object_ids_by_object_name(self, _list, names):
        """ Get products/Books ids for each products/Books where products/books are associated only to 'Direct' types
        and not with other product/Book type """

        direct_objects = []

        if names:

            for x in names.split(';'):
                criteria = {'listName': 'Direct', 'objectName': x}

                dictionary = utils.find_in_list_of_dictionaries(_list, **criteria)

                utils.assertIsNotNone(dictionary)
                direct_objects.append(dictionary)

            return self._get_object_ids_by_object_names(direct_objects, names)

        else:
            return []

    @logged()
    def _get_object_ids_by_object_names(self, list_, names):
        """ Get a list of objectIDs for each item where objectName is in the list of names. """

        return self._get_items_from_list_of_dictionaries(list_, 'objectName', 'objectID', names)

    @logged()
    def _get_object_ids_by_list_names(self, list_, names):
        """ Get a list of objectIDs for each item where listname is in the list of names. """

        return self._get_items_from_list_of_dictionaries(list_, 'listName', 'objectID', names)

    @logged()
    def _get_ids_by_group_name(self, list_, names):
        """Get a list of ids for each item where groupName is in the list of names."""

        return self._get_items_from_list_of_dictionaries(list_, 'groupName', 'id', names)

    def _get_group_ids_by_group_name(self, list_, names):
        """Get a list of group ids for each item where groupName is in the list of names."""

        return self._get_items_from_list_of_dictionaries(list_, 'groupName', 'groupID', names)

    @logged()
    def _get_user_ids_by_user_name(self, list_, names):
        """Get a list of user ids for each item where username is in the list of names"""

        return self._get_items_from_list_of_dictionaries(list_, 'userName', 'id', names)

    @logged()
    def _get_ids_by_name(self, list_, names):
        """ Get a list of ids for each item where name is in the list of names. """

        return self._get_items_from_list_of_dictionaries(list_, 'name', 'id', names)

    @logged()
    def _get_values_by_names(self, list_, names, search_item, get_item):
        """ Generic function  to get a list of values for each item where name is in the list of names. """

        return self._get_items_from_list_of_dictionaries(list_, search_item, get_item, names)

    @logged()
    def _get_subgroup_id(self, subgroup_name):
        """get sub group id for a give subgroup name """

        response = self._get('/opswire-server/participant/subgroups/{group_id}'.format(group_id=self.group_id))

        list_of_subgroups = response.json()['data']['data']['subgroups']

        return self._get_items_from_list_of_dictionaries(list_of_subgroups, 'name', 'groupID', subgroup_name)

    @logged()
    def _get_subgroup_members(self, subgroup_name):
        """Get list of sub group members for the given subgroupid """

        subgroup_id = self._get_subgroup_id(subgroup_name)

        params = {'subGroupID': subgroup_id}
        return self._get('/opswire-server/participant/subgroups/members/{group_id}'.format(group_id=self.group_id),
                         params)

    @logged()
    def _get_interest_group_id(self, ig_name):
        """Get IG id for IG_name"""

        response = self._get('/opswire-server/participant/interestgroups/{group_id}'.format(group_id=self.group_id))
        igs = response.json()['data']['data']['interestGroups']
        ig = utils.find_in_list_of_dictionaries(igs, **{'name': ig_name})

        return ig['id']

    @logged()
    def _get_le_ids_for_le_names(self, les):
        """Get the list of le ids for the le names"""

        list_ = self._participant_legalEntity().json()['data']['data']['participants']
        return self._get_values_by_names(list_, les, 'name', 'groupID')

    @logged()
    def _get_items_from_list_of_dictionaries(self, list_, search_name, return_name, search_items=None):
        """Get a list of items for each searchcombination in search items from list of dictionary

        example:
        list_ =
            [
            {"groupName":"come1","id":"a","sub":"T", "subscript":"Subscribed"},
            {"groupName":"come2","id":"b","sub":"T","subscript":"Subscribed"},
            {"groupName":"come3","id":"c","sub":"T","subscript":"Subscribed"},
            ]
        search_name = 'groupName'
        return_name = 'id'
        search_items = 'come1;come3'

        return ['a','c']
        """

        result = []

        if search_items:
            for item in search_items.split(';'):
                row = utils.find_in_list_of_dictionaries(list_, **{search_name: item})
                utils.assertIsNotNone(row)
                result.append(row[return_name])

        return result

    @logged()
    def _four_eye_select_record(self, records, select_record):
        """ select the specified record according to 'select record criteria' """

        select_record_criteria = utils.name_value_pair_to_dictionary(select_record, ';', '=')

        record = utils.find_in_list_of_dictionaries(records, **select_record_criteria)

        utils.assertIsNotNone(record, "Couldn't find record: {select_record_criteria} in list of records {records}".
                              format(select_record_criteria=select_record_criteria, records=records))

        return record

    @logged()
    def _get_four_eye_authorization_records(self, filter_criteria):
        """ Apply filter criteria and get the list of authorized records"""

        filters = utils.name_value_pair_to_dictionary(filter_criteria, ';', '=')

        wokflow_type = self._get_four_eye_workflow_type_number(filters)

        auth_type_id = self._get_four_eye_authentication_type_id(filters)

        auth_object_shortname = self._get_four_eye_authentication_object_short_name(filters)

        return self._salesforce_authorizationRecords(wokflow_type, auth_object_shortname, auth_type_id)

    @logged()
    def _get_four_eye_workflow_type_number(self, filters):
        """  Get the workflow type number for the given workflow

        example - workflowtype - '4-eye' is assigned with number 2 """

        utils.assertKeyExists(filters, 'workflowType', "workflowType is mandatory in filter criteria")

        authorization_filters = self._salesforce_authorizationFilters()

        list_ = authorization_filters.json()['data']['data']['workflowTypes']

        return self._get_values_by_names(list_, filters['workflowType'], 'name', 'number')[0]

    @logged()
    def _get_four_eye_authentication_object_short_name(self, filters):
        """ Get authentication shortname using authentication name"""

        authorization_filters = self._salesforce_authorizationFilters()

        if 'authObjects' in filters:
            list_ = authorization_filters.json()['data']['data']['authObjects']
            return self._get_values_by_names(list_, filters['authObjects'], 'name', 'shortName')[0]
        else:
            return ''

    @logged()
    def _get_four_eye_authentication_type_id(self, filters):
        """ Get authentication type id using authentication name"""

        authorization_filters = self._salesforce_authorizationFilters()

        if 'authTypes' in filters:
            list_ = authorization_filters.json()['data']['data']['authTypes']
            return self._get_values_by_names(list_, filters['authTypes'], 'name', 'id')[0]
        else:
            return ''

    @logged()
    def _get_mca_counter_party_id(self, le_ids, cparty):
        """get the list of mca counter party id """

        cparties = self._filter_counter_parties_mca(le_ids, cparty[:3]).json()['data']['data']['counterparties']
        return self._get_ids_by_name(cparties, cparty)[0]

    @logged()
    def _get_mca_counterparty_le_ids(self, party_le_ids, cparty_gro_id, select_les, select_bics=None):
        """get the list of mca counter party le id """

        if select_les:
            search_type = 'name'
            select_items = select_les
        elif select_bics:
            search_type = 'bic'
            select_items = select_bics
        else:
            raise Exception('selectLE and selectBIC are conditional optional, both cannot be empty')

        search_text = select_items.split(';')[0][:3]

        cpty_les = self._filter_counterpartyLEs_mca(cparty_gro_id, party_le_ids, search_text,
                                                                  search_type).json()['data']['data']['counterpartyLEs']

        return self._get_values_by_names(cpty_les, select_items, search_type, 'id')

    # Overridden Rest API calls with error checking for Ops Wire

    def _get(self, url, params=None, expected_status_code=None):
        """ Overridden version to check Ops Wire error message. """

        headers = {
            'sessionData': self.session_token,
            'Content-Type': 'application/json'
        }

        response = super(OpsRestUser, self)._get(url, params, expected_status_code, headers)

        self._check_ops_rest_error(response)

        return response

    def _post(self, url, data=None, params=None, expected_status_code=None, headers=None):
        """ Overridden version to check Ops Wire error message. """

        headers = {
            'sessionData': self.session_token,
            'Content-Type': 'application/json',
            'referer': self.host
        }

        response = super(OpsRestUser, self)._post(url, data, params, expected_status_code, headers)

        if not expected_status_code:
            self._check_ops_rest_error(response)

        return response

    def _check_ops_rest_error(self, response):
        """ response status was not true, raise an exception """
        if not response.json()['data']['success']:
            raise Exception('Ops Wire Rest Error: {s}: {r}'.format(s=response.json()['status'],
                                                                   r=response.json()['data']['responseMessage']))
