from ops_wire_rest_api_calls import OpsWireRestAPICalls
import hashlib

class OpsWireRestAPI(OpsWireRestAPICalls):

    def __init__(self, host):
        super(OpsWireRestAPI, self).__init__(host)
        self.participant_group_id = None
        self.session_token = None
        self.su_id = None
        self.user_token = None
        self.group_id = None
        self.internal_group_id = None
        self.headers = {'Content-Type': 'application/json', 'referer': self.host}

    def sign_in(self, username, password):
        """ sign in to opswire """
        password = hashlib.sha1(password).hexdigest()

        password = password.upper()

        data = {'userName': username,
                'osdClientBrowser': 'X',
                'osdClientBrowserVersion': 'X',
                'userAuthData': password
                }


        response = self._post_login_signin(data=data, headers=self.headers)

        self.set_user_session(response)

    def set_user_session(self, response):
        """ Set user session details for the logged in opsuser """
        self.cookies = response.cookies

        session_details = response.json()['data']['data']['sessionDetails']

        self.participant_group_id = session_details['participantGroupID']
        self.session_token = session_details['sessionToken']
        self.su_id = session_details['suID']
        self.user_token = session_details['userToken']
        self.headers = {'sessionData': self.session_token, 'Content-Type': 'application/json',
                        'referer': self.host}

    def set_group_id(self):
        """ Set group id for the logged in opsuser """
        response = self.participant_profile()

        id_value = response.json()['data']['data']['groupID']

        participant_name = response.json()['data']['data']['name']

        #check if the user logged in as internal or extenal by participant name and set group id accordingly
        if participant_name == 'OPSWIRE - DMS Internal':
            self.internal_group_id = id_value
        else:
            self.group_id = id_value

    def users_object_assignment_changes(self, object_type, user_id, alloc_ids=None, dealloc_ids=None,
                                        alloc_list_ids=None, dealloc_list_ids=None):
        """ REST API - Call assignment API for the given data. """

        data = self.get_object_assignment_changes_data(object_type, user_id, alloc_ids, dealloc_ids, alloc_list_ids,
                                                       dealloc_list_ids)

        return self._post_users_objectassignmentchanges_groupid(self.group_id, data=data, headers=self.headers)

    def users_objects(self, object_type, usernames, user_ids, category):
        """ REST API - Call user objects API for the given data. """

        assert category in ['Object', 'List']

        username_userid_pair = zip(usernames, user_ids)

        username_userids = [{'userName': u[0], 'userID': u[1]} for u in username_userid_pair]

        data = {
          'objectTypeName': object_type,
          'users': username_userids,
          'category': category
        }

        response = self._post_users_objects_groupid(self.group_id, data=data, headers=self.headers)
        return response.json()['data']['data']

    def user_books(self, user_id):
        """ REST API - Get allocated/unallocated books list for a given user. """

        params = {'userID': user_id}

        response = self._get_user_books_groupid(self.group_id, params=params, headers=self.headers)
        return response.json()['data']['data']

    def user_legal_entity(self, user_id):
        """ REST API - Get le's for a given user. """

        params = {'userID': user_id}
        return self._get_user_legalentity_groupid(self.group_id, params=params,
                                                   headers=self.headers).json()['data']['data']

    def user_interest_groups_eligible(self, user_id):
        """ REST API - Get eligible IG for a given user. """

        params = {'userID': user_id}
        return  self._get_user_interestgroups_eligible_groupid(group_id=self.group_id, params=params,
                                                                  headers=self.headers).json()['data']['data']

    def user_products(self, user_id):
        """ REST API - Get allocated/unallocated products for a given user. """

        params = {'userID': user_id}
        return self._get_user_products_groupid(self.group_id, params=params,
                                               headers=self.headers).json()['data']['data']

    def user_interest_groups(self, user_id):
        """ REST API -Get allocated IG for a given user. """

        params = {'userID': user_id}
        return self._get_user_interestgroups_groupid(group_id=self.group_id, params=params,
                                                     headers=self.headers).json()['data']['data']

    def user_user(self, username):
        """ REST API - Construct request payload and call user user rest API"""

        data = {
            'fullName': '',
            'userName': username,
            'activatedInd': '',
            'enabledInd': '',
            'email': ''
        }

        return self._post_user_user_groupid(self.group_id, data=data, headers=self.headers)

    def participant_profile(self):
        """ REST API - Construct request payload and call Participant Profile rest API call"""

        data = {
            'name': '',
            'shortName': '',
            'bic': '',
            'subTypeShortName': '',
            'activatedInd': '',
            'enabledInd': '',
            'typeShortName': 'Part'
        }

        return self._post_participant_profile_groupid(self.participant_group_id, data=data, headers=self.headers)

    def users_interest_groups_add_remove(self, user_id, alloc_object_id=None, dealloc_object_id=None):

        """REST API - construct request payload and call rest api  - addremove interestgroup"""

        if not alloc_object_id:
            alloc_object_id = []
        if not dealloc_object_id:
            dealloc_object_id = []

        data = {
            'allocObjectId': alloc_object_id,
            'deallocObjectId': dealloc_object_id,
            'userID': user_id
        }
        return self._post_user_interestgroups_addremove_groupid(group_id=self.group_id, data=data, headers=self.headers)

    def user_userupdate(self, username, **kwargs):
        """ REST API - Call the user_userupdate rest API call.

            First get the current settings from the user.

            Then apply the changes given in **kwargs.
        """
        current_data = self.user_user(username).json()['data']['data']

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

        return self._post_user_userupdate_groupid(group_id=self.group_id, data=data, headers=self.headers)

    def users_subgroup_assignment_changes(self, user_ids, alloc_ids):
        """REST API - Construct request payload and call SubgroupAssignmentChanges"""

        data = {
            'allocIDs': alloc_ids,
            'allocListIDs': [],
            'deallocIDs': [],
            'deallocListIDs': [],
            'userIDs': user_ids
        }

        return self._post_users_subgroupassignmentchanges_groupid(group_id=self.group_id, data=data,
                                                                  headers=self.headers)

    def participant_books_update(self, add):
        """ REST API - Construct request payload and call books update rest API"""

        data = {
            'addBooks': add,
            'removeBooks': []
        }

        return self._post_participant_books_update_groupid(group_id=self.group_id, data=data, headers=self.headers)

    def participant_interestgroups_deactivate(self, ig_id):
        """REST API - Call deactivate IG rest API"""

        params = {'interestGroupID': ig_id}
        return self._get_participant_interestgroups_deactivate_groupid(group_id=self.group_id, params=params,
                                                                       headers=self.headers)

    def user_clone(self, user_id, clone_users, salesforce_id=None):
        """REST API - Call clone user rest API"""

        params = {'userID': user_id}

        data = {'users': [clone_users],
                'salesforceID': salesforce_id
                }

        return self._post_user_clone_groupid(group_id=self.group_id, data=data, params=params,
                                             headers=self.headers)

    def salesforce_salesforceRequest(self, salesforce_id, request_type):
        """REST API - call sales force id rest API"""

        data = {'action': request_type,
                'salesforceID': salesforce_id}

        return self._post_salesforce_salesforcerequest_groupid(group_id=self.group_id, data=data,
                                                               headers=self.headers)

    def salesforce_authAction(self, workflow_type, auth_id, wf_action_id, comments):
        """REST API call to perform 4eye workflow action"""

        data = {
            'workflowType': workflow_type,
            'authComments': comments,
            'authIdList': auth_id,
            'wfActionId': wf_action_id
        }

        return self._post_salesforce_authaction_groupid(group_id=self.group_id, data=data, headers=self.headers)

    def salesforce_authorizationRecords(self, workflow_type, auth_object, auth_type, from_date, to_date):
        """ REST API - call to get all authorization records for the given criteria"""

        data = {
            'authObject': auth_object,
            'authType': auth_type,
            'authorizationID': "",
            'fromDate': from_date,
            'toDate': to_date,
            'workflowType': workflow_type
        }

        return self._post_salesforce_authorizationrecords_groupid(group_id=self.group_id, data=data,
                                                                  headers=self.headers)

    def salesforce_authorizationFilters(self):
        """ REST API - call to return the list of filters"""

        return self._get_salesforce_authorizationfilters_groupid(group_id=self.group_id, headers=self.headers)

    def participant_all(self):
        """REST API - call to get all MW participants. This call is applicable only for internal users

        All MW participant will be loaded so the processing time will be slightly higher than other rest API call"""
        return self._get_participant_all(headers=self.headers)

    def user_objects_clone(self, object_type, source_userid, destination_userid, expected_status_code=200):
        """REST API  - Call clone books/products i.e copyaccess Rest API """

        data = {
            'objectType': object_type,
            'sourceUserID': source_userid,
            'destinationUserIDs': destination_userid
        }

        return self._post_user_objects_clone_groupid(group_id=self.group_id, data=data,
                                                     headers=self.headers)

    def participant_booklists_create(self, book_lists, expected_status_code=200):
        """ REST API  - Construct request payload and call book list update rest API"""

        data = {'lists': book_lists }
        return self._post_participant_booklists_create_groupid(group_id=self.group_id, data=data,
                                                               headers=self.headers)

    def participant_booklist_assignment_changes(self, book_list, add_members, remove_members, expected_status_code=200):
        """ REST API - Call to update the participant booklist"""

        data = {'listName': [book_list],
                'objectTypeName': '',
                'addMembers': add_members,
                'removeMembers': remove_members
                }
        return self._post_participant_booklists_assignmentchanges_groupid(group_id=self.group_id, data=data,
                                                                          headers=self.headers)

    def participant_productlists_create(self, product_lists):
        """REST API  - construct request payload and call product list rest API"""

        data = {'lists': product_lists}
        return self._post_participant_productlists_create_groupid(group_id=self.group_id, data=data,
                                                                  headers=self.headers)

    def participant_productlist_assignment_changes(self, product_list, add_members, remove_members):
        """REST API - call to update the Participant Product list"""

        data = {'listName': [product_list],
                'objectTypeName': '',
                'addMembers': add_members,
                'removeMembers': remove_members
                }

        return self._post_participant_productlists_assignmentchanges_groupid(group_id=self.group_id, data=data,
                                                                             headers=self.headers)

    def participant_interest_groups(self):
        """REST API  - call participant IG name api """

        return self._get_participant_interestgroups_groupid(group_id=self.group_id, headers=self.headers)

    def participant_interest_groups_users_eligible(self, ig_id):
        """REST API - Get eligible users for a IG"""

        params = {'interestGroupID': ig_id}
        return self._get_participant_interestgroups_users_eligible_groupid(group_id=self.group_id, params=params,
                                                                           headers=self.headers)

    def participant_interestgroups_users(self, ig_id):
        """REST API - Get allocated IG for a given user. """

        params = {'interestGroupID': ig_id}
        return self._get_participant_interestgroups_users_groupid(group_id=self.group_id, params=params,
                                                                  headers=self.headers)

    def participant_interestgroups_assign_unassign_users(self, ig_id, assign_users_ids, unassign_users_ids,
                                                         expected_status_code=200):
        """ REST API - Call participant ig Assign & Unassign rest api """

        data = {
            'interestGroupId': ig_id,
            'assignUsers': assign_users_ids,
            'unAssignUsers': unassign_users_ids
        }

        return self._post_participant_interestgroups_assignunassignusers_groupid(group_id=self.group_id, data=data,
                                                                                 headers=self.headers)

    def participant_productlists_products(self, product_list):
        """ REST API - call to get the products for the specified productlist"""

        data = {'listNames': [product_list]}
        return self._post_participant_productlists_products_groupid(group_id=self.group_id, data=data, headers=self.headers)

    def participant_booklists_books(self, book_list):
        """ REST API - Call to get the books for the specified booklist"""

        data = {'listNames': [book_list]}
        return self._post_participant_booklists_books_groupid(group_id=self.group_id, data=data,
                                                              headers=self.headers)

    def participant_subgroups(self):
        """ REST API - participant subgroups """

        return self._get_participant_subgroups_groupid(group_id=self.group_id, headers=self.headers)

    def participant_subgroup_members(self, subgroup_name):
        """ REST API  - Get list of sub group members for the given subgroupid """

        subgroup_id = self.get_subgroup_id(subgroup_name)
        params = {'subGroupID': subgroup_id}

        return self._get_participant_subgroups_members_groupid(group_id=self.group_id, params=params,
                                                               headers=self.headers)

    def participant_interestgroups_modify(self, ig_id, name, expected_status_code=200):
        """REST API - call modify IG name rest api """

        data = {
            'interestGroupName': name,
            'interestGroupID': ig_id
        }

        return self._post_participant_interestgroups_modify_groupid(group_id=self.group_id, data=data,
                                                                    headers=self.headers)

    def participant_interestgroups(self):
        """ REST API - call modify IG name rest api """

        return self._get_participant_interestgroups_groupid(group_id=self.group_id, headers=self.headers)

    def participant_book_clone(self, source_book, new_book_names):
        """ REST API - Call participant clone book rest API"""

        params = {'sourceBookName': source_book}
        data = {'bookNames': new_book_names}

        return self._post_participant_book_clone_groupid(group_id=self.group_id, data=data, params=params,
                                                         headers=self.headers)

    def participant_legalEntity(self):
        """ REST API - Call legalEntity rest API"""

        return self._get_participant_legalentity_groupid(group_id=self.group_id, headers=self.headers)

    def user_interestgroups_change_user_subscription(self, ig_id, indicator, expected_status_code=200):
        """REST API - call IG subscription rest API"""

        data = {
            'intGroupId': ig_id,
            'subChangeIndicatior': indicator
        }

        return self._post_user_interestgroups_changeusersubscription_groupid(group_id=self.group_id,
                                                                             data=data, headers=self.headers)

    def participant_books(self):
        """ REST API - Call books rest API"""

        return self._get_participant_books_groupid(group_id=self.group_id, headers=self.headers)

    def participant_users(self):
        """ REST API - Call participant users rest API call"""

        return self._get_participant_users_groupid(group_id=self.group_id, headers=self.headers)

    def participant_products(self):
        """ REST API - Call products rest API"""

        return self._get_participant_products_groupid(group_id=self.group_id, headers=self.headers)

    def tradingpermission_relationshiptypes(self):
        """ REST API call to get list of trading permission relation ship types
         example : Bank-Bank, Bank-EndUser etc"""

        return self._get_tradingpermission_relationshiptypes_groupid(group_id=self.group_id, params={},
                                                                     headers=self.headers)

    def filter_counter_parties(self, search_text, relationship_name, le_ids):
        """REST API - call to filter list of counterparties using the search text"""

        data = {
            'relationshipTypeName': relationship_name,
            'partyGroupId': self.group_id,
            'partyLegalEntityId': le_ids,
            'searchText': search_text
        }

        return self._post_filter_counterparties_tradingpermission_groupid(group_id=self.group_id, data=data,
                                                                          headers=self.headers)

    def filter_counterpartyLEs_tradingpermission(self, cparty_id, le_ids, search_type, search_text):
        """REST API -  call to filter list of counterparty LE's using the search text"""

        data = {
            'counterpartyGroupId': cparty_id,
            'partyLegalEntityIds': le_ids,
            'searchText': search_text,
            'searchType': search_type,
            'excludeFCM': ''
        }

        response = self._post_filter_counterpartyles_tradingpermission_groupid(group_id=self.group_id,
                                                                               headers=self.headers, data=data)
        return response

    def tradingpermission_legalentitypairs(self, party_relationship_name, cparty_relationship_name,
                                           party_le_ids, cparty_id, cparty_le_ids):
        """ REST API - call to get list of LE pairs"""

        data = {
            'partyRelationshipTypeName': party_relationship_name,
            'counterpartyRelationshipTypeName': cparty_relationship_name,
            'partyGroupID': self.group_id,
            'partyLegalEntityIds': party_le_ids,
            'counterpartyGroupID': cparty_id,
            'counterpartyLegalEntityIds': cparty_le_ids

        }

        return self._post_tradingpermission_legalentitypairs_groupid(group_id=self.group_id, data=data,
                                                                     headers=self.headers)

    def filter_counter_parties_mca(self, le_ids, search_text):
        """ REST API - to get counter party list"""

        data = {
            'partyGroupId': self.group_id,
            'partyLegalEntityId': le_ids,
            'searchText': search_text
        }

        return self._post_filter_counterparties_mca_groupid(group_id=self.group_id, data=data, headers=self.headers)

    def mca_legalentitypairs(self, le_ids, cparty_gro_id, cparty_le_ids):
        """REST API to get list of MCA LE pairs"""

        data = {
            'partyGroupID': self.group_id,
            'partyLegalEntityIds': le_ids,
            'counterpartyGroupID': cparty_gro_id,
            'counterpartyLegalEntityIds': cparty_le_ids,
            'allLegalEntityIndicator': ''
        }

        return self._post_mca_legalentitypairs_groupid(group_id=self.group_id, data=data,
                                                       headers=self.headers)

    def filter_counterpartyLEs_mca(self, cparty_gro_id, party_le_ids, search_text, search_type):
        """REST API to get counter party LE  list"""

        data = {
            'counterpartyGroupId': cparty_gro_id,
            'partyLegalEntityIds': party_le_ids,
            'searchText': search_text,
            'searchType': search_type,
            'excludeFCM': 'true'
        }

        return self._post_filter_counterpartyles_mca_groupid(group_id=self.group_id, data=data, headers=self.headers)

    def mca_mdt(self, le_id, cparty_id):
        """REST API to get list of MCA"""

        data = {
            'productName': '',
            'partyGroupID': self.group_id,
            'partyLegalEntityId': le_id,
            'counterpartyLegalEntityId': cparty_id,
            'masterDocTypeName': ''
        }
        return  self._post_mca_mdt_groupid(group_id=self.group_id, data=data, headers=self.headers)

    # Supporting GET functions
    def get_subgroup_id(self, subgroup_name):
        """ Get sub group id for a give subgroup name """

        response = self.participant_subgroups()

        list_of_subgroups = response.json()['data']['data']['subgroups']
        return self._get_items_from_list_of_dictionaries(list_of_subgroups, 'name', 'groupID', subgroup_name)

    def get_interest_group_id(self, ig_name):
        """Get IG id for IG_name"""

        response = self.participant_interest_groups()
        igs = response.json()['data']['data']['interestGroups']
        ig = self._find_in_list_of_dictionaries(igs, **{'name': ig_name})

        return ig['id']

    def get_object_assignment_changes_data(self, object_type, user_ids, alloc_ids=None, dealloc_ids=None,
                                           alloc_list_ids=None, dealloc_list_ids=None):
        if not alloc_ids:
            alloc_ids = []

        if not dealloc_ids:
            dealloc_ids = []

        if not alloc_list_ids:
            alloc_list_ids = []

        if not dealloc_list_ids:
            dealloc_list_ids = []

        return {
            'objectType': object_type,
            'userIDs': user_ids,
            'allocIDs': alloc_ids,
            'allocListIDs': alloc_list_ids,
            'deallocIDs': dealloc_ids,
            'deallocListIDs': dealloc_list_ids
        }

    def get_user_id_of_user(self, username):
        """ Get user ID for a given user. """

        return self.user_user(username).json()['data']['data']['userId']

    def get_le_ids_for_le_names(self, les):
        """Get the list of le ids for the le names"""

        list_ = self.participant_legalEntity().json()['data']['data']['participants']
        return self.get_values_by_names(list_, les, 'name', 'groupID')

    def get_book_id(self, book):
        """ Get Book id for the given book name """
        list_ = self._get_participant_books_groupid(self.group_id, headers=self.headers).json()['data']['data']['books']
        return self.get_object_ids_by_object_names(list_, book)[0]

    def get_product_id(self, product):
        """Get Product id for the given product"""
        list_ = self._get_participant_products_groupid(self.group_id,
                                                       headers=self.headers).json()['data']['data']['allocatedProducts']
        return self.get_ids_by_object_names(list_, product)[0]

    def get_product_list_id(self, product_list):
        """Get Product list id for the given product list"""
        list_ = self._get_participant_products_groupid(self.group_id,
                                                       headers=self.headers).json()['data']['data']['productLists']
        return self.get_values_by_names(list_, product_list, 'listName', 'id')[0]

    def get_permission_type_record(self, partyA_type, partyB_type):
        """ Get the matching permission type record for the given party A& B type
         example : partyA_type - Bank, partyB_type-EndUser """

        records = self.tradingpermission_relationshiptypes().json()['data']['data']['relationshipTypes']

        select_record_criteria = {'relationTypePartyAName': partyA_type,
                                  'relationTypePartyBName': partyB_type}
        record = self._find_in_list_of_dictionaries(records, **select_record_criteria)
        return record

    def get_trading_permission_counter_party_id(self, record, counter_party, le_ids):
        """Get the list of counter participant ids where cparty was granted permission with the given party le's"""

        cparty_relationship_name = record['relationTypePartyBName']

        counter_parties = self.filter_counter_parties(counter_party[:3], cparty_relationship_name, le_ids
                                                      ).json()['data']['data']['counterparties']

        assert (counter_parties is not None)

        return self.get_ids_by_name(counter_parties, counter_party)[0]

    def get_trading_permission_counterparty_le_ids(self, cparty_gro_id, le_ids, select_le, select_bic):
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
        cpty_les = self.filter_counterpartyLEs_tradingpermission(cparty_gro_id, le_ids, search_type,
                                                                  search_text).json()['data']['data']['counterpartyLEs']

        return self.get_values_by_names(cpty_les, select_items, search_type, 'id')

    def get_mca_counter_party_id(self, le_ids, cparty):
        """get the list of mca counter party id """

        cparties = self.filter_counter_parties_mca(le_ids, cparty[:3]).json()['data']['data']['counterparties']
        return self.get_ids_by_name(cparties, cparty)[0]

    def get_mca_counterparty_le_ids(self, party_le_ids, cparty_gro_id, select_les, select_bics=None):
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

        cpty_les = self.filter_counterpartyLEs_mca(cparty_gro_id, party_le_ids, search_text,
                                                   search_type).json()['data']['data']['counterpartyLEs']

        return self.get_values_by_names(cpty_les, select_items, search_type, 'id')

    def get_four_eye_authentication_type_id(self, filters):
        """ Get authentication type id using authentication name"""

        authorization_filters = self.salesforce_authorizationFilters()

        if 'authTypes' in filters:
            list_ = authorization_filters.json()['data']['data']['authTypes']
            return self.get_values_by_names(list_, filters['authTypes'], 'name', 'id')[0]
        else:
            return ''

    def get_four_eye_authentication_object_short_name(self, filters):
        """ Get authentication shortname using authentication name"""

        authorization_filters = self.salesforce_authorizationFilters()

        if 'authObjects' in filters:
            list_ = authorization_filters.json()['data']['data']['authObjects']
            return self.get_values_by_names(list_, filters['authObjects'], 'name', 'shortName')[0]
        else:
            return ''

    def get_four_eye_workflow_type_number(self, filters):
        """  Get the workflow type number for the given workflow

        example - workflowtype - '4-eye' is assigned with number 2 """

        authorization_filters = self.salesforce_authorizationFilters()

        list_ = authorization_filters.json()['data']['data']['workflowTypes']

        return self.get_values_by_names(list_, filters['workflowType'], 'name', 'number')[0]

    #Support functions to get values from Json string
    def get_object_ids_by_object_names(self, list_, names):
        """ Get a list of objectIDs for each item where objectName is in the list of names. """

        return self._get_items_from_list_of_dictionaries(list_, 'objectName', 'objectID', names)

    def get_group_ids_by_names(self, list_, names):
        """ Get a list of groupIDs for each item where objectName is in the list of names. """

        return self._get_items_from_list_of_dictionaries(list_, 'name', 'groupID', names)

    def get_ids_by_object_names(self, list_, names):
        """ Get a list of id for each item where objectName is in the list of names. """

        return self._get_items_from_list_of_dictionaries(list_, 'objectName', 'id', names)

    def get_object_ids_by_list_names(self, list_, names):
        """ Get a list of objectIDs for each item where listname is in the list of names. """

        return self._get_items_from_list_of_dictionaries(list_, 'listName', 'objectID', names)

    def get_ids_by_name(self, list_, names):
        """ Get a list of ids for each item where name is in the list of names. """

        return self._get_items_from_list_of_dictionaries(list_, 'name', 'id', names)

    def get_group_ids_by_group_name(self, list_, names):
        """Get a list of group ids for each item where groupName is in the list of names."""

        return self._get_items_from_list_of_dictionaries(list_, 'groupName', 'groupID', names)

    def get_ids_by_group_name(self, list_, names):
        """Get a list of ids for each item where groupName is in the list of names."""

        return self._get_items_from_list_of_dictionaries(list_, 'groupName', 'id', names)

    def get_user_ids_by_user_name(self, list_, names):
        """Get a list of user ids for each item where username is in the list of names"""

        return self._get_items_from_list_of_dictionaries(list_, 'userName', 'id', names)

    def get_participant_userids_of_users(self, usernames):
        """ get each user ids of user names in a participant"""

        users = self.participant_users().json()['data']['data']['users']

        return [self.get_values_by_names(users, u, 'userName', 'userId')[0]
                for u in usernames.split(';')]

    def get_values_by_names(self, list_, names, search_item, get_item):
        """ Generic function  to get a list of values for each item where name is in the list of names. """

        return self._get_items_from_list_of_dictionaries(list_, search_item, get_item, names)

    def get_direct_type_object_ids_by_object_name(self, _list, names):
        """ Get products/Books ids for each products/Books where products/books are associated only to 'Direct' types
        and not with other product/Book type """

        direct_objects = []

        if names:

            for x in names.split(';'):
                criteria = {'listName': 'Direct', 'objectName': x}

                dictionary = self._find_in_list_of_dictionaries(_list, **criteria)

                assert dictionary is not None
                direct_objects.append(dictionary)

            return self.get_object_ids_by_object_names(direct_objects, names)

        else:
            return []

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
                row = self._find_in_list_of_dictionaries(list_, **{search_name: item})
                assert row is not None, "Expected  '{o}:{i}' is not found in searchlist-{s}".format(o=search_name,
                                                                                                    i=item,
                                                                                                    s=list_)
                result.append(row[return_name])

        return result

    def _find_in_list_of_dictionaries(self, list_, **kwargs):
        """ Find the matching dictionary for the given items in kwargs in list_. """
        for i in range(0, len(list_)):
            if self._all_items_in_dictionary(list_[i], **kwargs):
                return list_[i]
        return None

    def _all_items_in_dictionary(self, dictionary, **kwargs):
        """ Loop all key value pairs and check it matches with the given dictionary. """
        for key, value in kwargs.iteritems():
            if key not in dictionary:
                return False
            if dictionary[key] != value:
                return False
        return True

class AssertRaisesException(object):
    """Context manager class to handle HTTP error exception"""

    def __init__(self, exception_type, msg):
        self.exception_type = exception_type
        self.expected_exception = msg

    def __enter__(self):
        pass

    def __exit__(self, exc_type, exc_val, exc_tb):
        if exc_type is not None:
            msg = 'Expected type: {e} Actual Type: {a}'.format(e=self.exception_type, a=type(exc_val))
            assert isinstance(exc_val, self.exception_type), msg
            error_msg = 'Expected : {e} \n Actual : {a}'.format(e=self.expected_exception, a=exc_val.message)
            assert self.expected_exception == exc_val.message, error_msg
            return True

class OpsAPIClient(OpsWireRestAPI):

    def __init__(self, host_url, username, password):
        super(OpsAPIClient, self).__init__(host_url)
        self.sign_in(username, password)
        self.set_group_id()






