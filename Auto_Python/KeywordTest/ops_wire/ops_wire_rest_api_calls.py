from ops_wire.ops_wire_rest_api_base import OpsWireRestAPIBase


class OpsWireRestAPICalls(OpsWireRestAPIBase):
    def _post_static_daterangeoptions_groupid(self, group_id, **kwargs):
        """ date range dropdown options. """
        return self.post('/opswire-server/static/dateRangeOptions/{groupID}'.format(groupID=group_id), **kwargs)

    def _get_static_functionalobjectoptions_groupid(self, group_id, **kwargs):
        """ functional object dropdown options. """
        return self.get('/opswire-server/static/functionalObjectOptions/{groupID}'.format(groupID=group_id), **kwargs)

    def _post_password_change_groupid(self, group_id, **kwargs):
        """ change password of an user. """
        return self.post('/opswire-server/password/change/{groupID}'.format(groupID=group_id), **kwargs)

    def _get_common_checkexistingsession(self, **kwargs):
        """ check existing avaliable session. """
        return self.get('/opswire-server/common/checkExistingSession', **kwargs)

    def _get_common_dbservicename(self, **kwargs):
        """ read database connection service name. """
        return self.get('/opswire-server/common/dbservicename', **kwargs)

    def _post_common_logmessage(self, **kwargs):
        """ loginputdatafromrequest. """
        return self.post('/opswire-server/common/logMessage', **kwargs)

    def _get_common_sessiondata(self, **kwargs):
        """ read session data for ui. """
        return self.get('/opswire-server/common/sessionData', **kwargs)

    def _get_common_touchsession(self, **kwargs):
        """ touch-session for ui. """
        return self.get('/opswire-server/common/touchSession', **kwargs)

    def _get_export_cancelreportrequest_groupid(self, group_id, **kwargs):
        """ api to cancel report request made. """
        return self.get('/opswire-server/export/cancelReportRequest/{groupID}'.format(groupID=group_id), **kwargs)

    def _post_export_createdatarequest_groupid(self, group_id, **kwargs):
        """ generic api to create report request. """
        return self.post('/opswire-server/export/createDataRequest/{groupID}'.format(groupID=group_id), **kwargs)

    def _get_export_downloadreport_groupid(self, group_id, **kwargs):
        """ api to download requested report. """
        return self.get('/opswire-server/export/downloadReport/{groupID}'.format(groupID=group_id), **kwargs)

    def _post_export_reportparameters_groupid(self, group_id, **kwargs):
        """ generic api to fetch report request parameters. """
        return self.post('/opswire-server/export/reportParameters/{groupID}'.format(groupID=group_id), **kwargs)

    def _get_export_reportrequestvalues_groupid(self, group_id, **kwargs):
        """ api to get report request parameter values. """
        return self.get('/opswire-server/export/reportRequestValues/{groupID}'.format(groupID=group_id), **kwargs)

    def _post_export_viewreportstatus_groupid(self, group_id, **kwargs):
        """ view status of submitted export report request. """
        return self.post('/opswire-server/export/viewReportStatus/{groupID}'.format(groupID=group_id), **kwargs)

    def _post_filter_counterparties_mca_groupid(self, group_id, **kwargs):
        """ to fetch counterparties for mca filter. """
        return self.post('/opswire-server/filter/counterparties/mca/{groupID}'.format(groupID=group_id), **kwargs)

    def _post_filter_counterparties_tradingpermission_groupid(self, group_id, **kwargs):
        """ to fetch counterparties for trading permission filter. """
        return self.post('/opswire-server/filter/counterparties/tradingpermission/{groupID}'.format(groupID=group_id), **kwargs)

    def _post_filter_counterpartyles_mca_groupid(self, group_id, **kwargs):
        """ to fetch counterparty legal entities for mca filter. """
        return self.post('/opswire-server/filter/counterpartyLEs/mca/{groupID}'.format(groupID=group_id), **kwargs)

    def _post_filter_counterpartyles_tradingpermission_groupid(self, group_id, **kwargs):
        """ to fetch counterparty legal entities for trading permission filter. """
        return self.post('/opswire-server/filter/counterpartyLEs/tradingpermission/{groupID}'.format(groupID=group_id), **kwargs)

    def _post_filter_participantusers_groupid(self, group_id, **kwargs):
        """ to fetch users of selected participants. """
        return self.post('/opswire-server/filter/participantUsers/{groupID}'.format(groupID=group_id), **kwargs)

    def _post_history_participantbook_groupid(self, group_id, **kwargs):
        """ participant book history. """
        return self.post('/opswire-server/history/participantBook/{groupID}'.format(groupID=group_id), **kwargs)

    def _post_history_participantbooklist_groupid(self, group_id, **kwargs):
        """ participant booklist history. """
        return self.post('/opswire-server/history/participantBookList/{groupID}'.format(groupID=group_id), **kwargs)

    def _post_history_participantinterestgroup_groupid(self, group_id, **kwargs):
        """ participant interest group history. """
        return self.post('/opswire-server/history/participantInterestGroup/{groupID}'.format(groupID=group_id), **kwargs)

    def _post_history_participantlegalentity_groupid(self, group_id, **kwargs):
        """ participant legal entity history. """
        return self.post('/opswire-server/history/participantLegalEntity/{groupID}'.format(groupID=group_id), **kwargs)

    def _post_history_participantproduct_groupid(self, group_id, **kwargs):
        """ participant product history. """
        return self.post('/opswire-server/history/participantProduct/{groupID}'.format(groupID=group_id), **kwargs)

    def _post_history_participantproductlist_groupid(self, group_id, **kwargs):
        """ participant productlist history. """
        return self.post('/opswire-server/history/participantProductList/{groupID}'.format(groupID=group_id), **kwargs)

    def _post_history_participantprofile_groupid(self, group_id, **kwargs):
        """ participant profile changes history. """
        return self.post('/opswire-server/history/participantProfile/{groupID}'.format(groupID=group_id), **kwargs)

    def _post_history_participantsubgroup_groupid(self, group_id, **kwargs):
        """ participant subgroup history. """
        return self.post('/opswire-server/history/participantSubgroup/{groupID}'.format(groupID=group_id), **kwargs)

    def _post_history_participantuser_groupid(self, group_id, **kwargs):
        """ participant user history. """
        return self.post('/opswire-server/history/participantUser/{groupID}'.format(groupID=group_id), **kwargs)

    def _post_history_userbook_groupid(self, group_id, **kwargs):
        """ user book history. """
        return self.post('/opswire-server/history/userBook/{groupID}'.format(groupID=group_id), **kwargs)

    def _post_history_userinterestgroup_groupid(self, group_id, **kwargs):
        """ user interest group history. """
        return self.post('/opswire-server/history/userInterestGroup/{groupID}'.format(groupID=group_id), **kwargs)

    def _post_history_userlegalentity_groupid(self, group_id, **kwargs):
        """ user legal entity history. """
        return self.post('/opswire-server/history/userLegalEntity/{groupID}'.format(groupID=group_id), **kwargs)

    def _post_history_userproduct_groupid(self, group_id, **kwargs):
        """ user product history. """
        return self.post('/opswire-server/history/userProduct/{groupID}'.format(groupID=group_id), **kwargs)

    def _post_history_userprofile_groupid(self, group_id, **kwargs):
        """ user profile history. """
        return self.post('/opswire-server/history/userProfile/{groupID}'.format(groupID=group_id), **kwargs)

    def _post_history_usersubgroup_groupid(self, group_id, **kwargs):
        """ user subgroup history. """
        return self.post('/opswire-server/history/userSubGroup/{groupID}'.format(groupID=group_id), **kwargs)

    def _get_login_forgotpassword(self, **kwargs):
        """ forgot password. """
        return self.get('/opswire-server/login/forgotPassword', **kwargs)

    def _get_login_getsession(self, **kwargs):
        """ get session object. """
        return self.get('/opswire-server/login/getsession', **kwargs)

    def _get_login_passwordexclusionlist(self, **kwargs):
        """ api to get password exclusion list. """
        return self.get('/opswire-server/login/passwordExclusionList', **kwargs)

    def _get_login_pingserver(self, **kwargs):
        """ server ping. """
        return self.get('/opswire-server/login/pingServer', **kwargs)

    def _post_login_resetpassword(self, **kwargs):
        """ get password reset details. """
        return self.post('/opswire-server/login/resetPassword', **kwargs)

    def _post_login_signin(self, **kwargs):
        """ user login. """
        return self.post('/opswire-server/login/signin', **kwargs)

    def _get_login_validateresetlink(self, **kwargs):
        """ get password reset details. """
        return self.get('/opswire-server/login/validateResetLink', **kwargs)

    def _get_logout(self, **kwargs):
        """ user logout. """
        return self.get('/opswire-server/logout', **kwargs)

    def _post_mca_legalentitypairs_groupid(self, group_id, **kwargs):
        """ to fetch legal entity pairs for mca. """
        return self.post('/opswire-server/mca/legalentitypairs/{groupID}'.format(groupID=group_id), **kwargs)

    def _post_mca_mdt_groupid(self, group_id, **kwargs):
        """ to fetch masterdocumenttyperecords for mca. """
        return self.post('/opswire-server/mca/mdt/{groupID}'.format(groupID=group_id), **kwargs)

    def _post_users_subgroupassignmentchanges_groupid(self, group_id, **kwargs):
        """ allocate or deallocate users to subgroups. """
        return self.post('/opswire-server/users/SubgroupAssignmentChanges/{groupID}'.format(groupID=group_id), **kwargs)

    def _post_users_objectassignmentchanges_groupid(self, group_id, **kwargs):
        """ allocate or deallocate books/booklists or products/productlists etc to users. """
        return self.post('/opswire-server/users/objectAssignmentChanges/{groupID}'.format(groupID=group_id), **kwargs)

    def _post_users_objects_groupid(self, group_id, **kwargs):
        """ get allocated and unallocated books/book lists/product etc of multiple users . """
        return self.post('/opswire-server/users/objects/{groupID}'.format(groupID=group_id), **kwargs)

    def _get_participant_all(self, **kwargs):
        """ get all participants of dms. """
        return self.get('/opswire-server/participant/all', **kwargs)

    def _post_participant_book_activatedeactivatebook_groupid(self, group_id, **kwargs):
        """ activate/deactivate participant book. """
        return self.post('/opswire-server/participant/book/activateDeactivateBook/{groupID}'.format(groupID=group_id), **kwargs)

    def _post_participant_book_blockstatus_groupid(self, group_id, **kwargs):
        """ check book blocked status. """
        return self.post('/opswire-server/participant/book/blockStatus/{groupID}'.format(groupID=group_id), **kwargs)

    def _post_participant_book_clone_groupid(self, group_id, **kwargs):
        """ clone book. """
        return self.post('/opswire-server/participant/book/clone/{groupID}'.format(groupID=group_id), **kwargs)

    def _post_participant_booklist_blockstatus_groupid(self, group_id, **kwargs):
        """ check booklist blocked status. """
        return self.post('/opswire-server/participant/booklist/blockStatus/{groupID}'.format(groupID=group_id), **kwargs)

    def _get_participant_booklist_members_groupid(self, group_id, **kwargs):
        """ get members of a booklist. """
        return self.get('/opswire-server/participant/booklist/members/{groupID}'.format(groupID=group_id), **kwargs)

    def _post_participant_booklists_assignmentchanges_groupid(self, group_id, **kwargs):
        """ allocate or deallocate one or more books to a book list. """
        return self.post('/opswire-server/participant/booklists/AssignmentChanges/{groupID}'.format(groupID=group_id), **kwargs)

    def _post_participant_booklists_books_groupid(self, group_id, **kwargs):
        """ get allocated and unallocated books of a booklist. """
        return self.post('/opswire-server/participant/booklists/books/{groupID}'.format(groupID=group_id), **kwargs)

    def _post_participant_booklists_create_groupid(self, group_id, **kwargs):
        """ create a book list . """
        return self.post('/opswire-server/participant/booklists/create/{groupID}'.format(groupID=group_id), **kwargs)

    def _post_participant_booklists_delete_groupid(self, group_id, **kwargs):
        """ delete booklists. """
        return self.post('/opswire-server/participant/booklists/delete/{groupID}'.format(groupID=group_id), **kwargs)

    def _post_participant_booklists_update_groupid(self, group_id, **kwargs):
        """ update book list(s) . """
        return self.post('/opswire-server/participant/booklists/update/{groupID}'.format(groupID=group_id), **kwargs)

    def _post_participant_books_update_groupid(self, group_id, **kwargs):
        """ create / remove one or more participant books . """
        return self.post('/opswire-server/participant/books/update/{groupID}'.format(groupID=group_id), **kwargs)

    def _get_participant_books_groupid(self, group_id, **kwargs):
        """ get books and booklists of a participant. """
        return self.get('/opswire-server/participant/books/{groupID}'.format(groupID=group_id), **kwargs)

    def _get_participant_legalentity_members_groupid(self, group_id, **kwargs):
        """ get users of a legal entity. """
        return self.get('/opswire-server/participant/legalEntity/members/{groupID}'.format(groupID=group_id), **kwargs)

    def _get_participant_legalentity_groupid(self, group_id, **kwargs):
        """ get all legal entities of a participant. """
        return self.get('/opswire-server/participant/legalEntity/{groupID}'.format(groupID=group_id), **kwargs)

    def _get_participant_listsreferencingobject_groupid(self, group_id, **kwargs):
        """ get lists referencing an object. """
        return self.get('/opswire-server/participant/listsreferencingobject/{groupID}'.format(groupID=group_id), **kwargs)

    def _get_participant_minifiedall(self, **kwargs):
        """ get all participants of dms for activity monitoring. """
        return self.get('/opswire-server/participant/minifiedAll', **kwargs)

    def _post_participant_productassignmentchanges_groupid(self, group_id, **kwargs):
        """ allocate or deallocate one or more products from a participant. """
        return self.post('/opswire-server/participant/productAssignmentChanges/{groupID}'.format(groupID=group_id), **kwargs)

    def _get_participant_productlist_members_groupid(self, group_id, **kwargs):
        """ get members of a productlist. """
        return self.get('/opswire-server/participant/productlist/members/{groupID}'.format(groupID=group_id), **kwargs)

    def _post_participant_productlists_assignmentchanges_groupid(self, group_id, **kwargs):
        """ allocate or deallocate one or more products to a product list. """
        return self.post('/opswire-server/participant/productlists/AssignmentChanges/{groupID}'.format(groupID=group_id), **kwargs)

    def _post_participant_productlists_create_groupid(self, group_id, **kwargs):
        """ create product list(s) . """
        return self.post('/opswire-server/participant/productlists/create/{groupID}'.format(groupID=group_id), **kwargs)

    def _post_participant_productlists_delete_groupid(self, group_id, **kwargs):
        """ delete productlists. """
        return self.post('/opswire-server/participant/productlists/delete/{groupID}'.format(groupID=group_id), **kwargs)

    def _post_participant_productlists_products_groupid(self, group_id, **kwargs):
        """ get allocated and unallocated products of a productlist. """
        return self.post('/opswire-server/participant/productlists/products/{groupID}'.format(groupID=group_id), **kwargs)

    def _post_participant_productlists_update_groupid(self, group_id, **kwargs):
        """ update  product lists . """
        return self.post('/opswire-server/participant/productlists/update/{groupID}'.format(groupID=group_id), **kwargs)

    def _get_participant_products_groupid(self, group_id, **kwargs):
        """ get products and productlists of a participant. """
        return self.get('/opswire-server/participant/products/{groupID}'.format(groupID=group_id), **kwargs)

    def _post_participant_profile_groupid(self, group_id, **kwargs):
        """ get details of a participant. """
        return self.post('/opswire-server/participant/profile/{groupID}'.format(groupID=group_id), **kwargs)

    def _get_participant_subgroups_members_groupid(self, group_id, **kwargs):
        """ get members/users allocated to a participant-subgroup. """
        return self.get('/opswire-server/participant/subgroups/members/{groupID}'.format(groupID=group_id), **kwargs)

    def _get_participant_subgroups_groupid(self, group_id, **kwargs):
        """ get subgroups of a participant. """
        return self.get('/opswire-server/participant/subgroups/{groupID}'.format(groupID=group_id), **kwargs)

    def _post_participant_updateprofile_groupid(self, group_id, **kwargs):
        """ save details of a participant. """
        return self.post('/opswire-server/participant/updateprofile/{groupID}'.format(groupID=group_id), **kwargs)

    def _post_participant_users_blockbookstatus_groupid(self, group_id, **kwargs):
        """ check users block book indicator. """
        return self.post('/opswire-server/participant/users/blockBookStatus/{groupID}'.format(groupID=group_id), **kwargs)

    def _post_participant_users_changestatus_groupid(self, group_id, **kwargs):
        """ change status(activate/deactivate) of multiple users in a participant. """
        return self.post('/opswire-server/participant/users/changeStatus/{groupID}'.format(groupID=group_id), **kwargs)

    def _post_participant_users_getallocatedusers_groupid(self, group_id, **kwargs):
        """ get users allocated to books/book lists/product etc . """
        return self.post('/opswire-server/participant/users/getAllocatedUsers/{groupID}'.format(groupID=group_id), **kwargs)

    def _get_participant_users_groupid(self, group_id, **kwargs):
        """ get users of a participant. """
        return self.get('/opswire-server/participant/users/{groupID}'.format(groupID=group_id), **kwargs)

    def _post_participant_interestgroups_assignunassignusers_groupid(self, group_id, **kwargs):
        """ assign/unassign users to interest groups. """
        return self.post('/opswire-server/participant/interestgroups/assignUnassignUsers/{groupID}'.format(groupID=group_id), **kwargs)

    def _post_participant_interestgroups_create_groupid(self, group_id, **kwargs):
        """ create interestgroup. """
        return self.post('/opswire-server/participant/interestgroups/create/{groupID}'.format(groupID=group_id), **kwargs)

    def _get_participant_interestgroups_deactivate_groupid(self, group_id, **kwargs):
        """ deactivate interestgroup. """
        return self.get('/opswire-server/participant/interestgroups/deactivate/{groupID}'.format(groupID=group_id), **kwargs)

    def _post_participant_interestgroups_modify_groupid(self, group_id, **kwargs):
        """ modify interestgroup. """
        return self.post('/opswire-server/participant/interestgroups/modify/{groupID}'.format(groupID=group_id), **kwargs)

    def _get_participant_interestgroups_users_eligible_groupid(self, group_id, **kwargs):
        """ get eligible users of a interestgroup. """
        return self.get('/opswire-server/participant/interestgroups/users/eligible/{groupID}'.format(groupID=group_id), **kwargs)

    def _get_participant_interestgroups_users_groupid(self, group_id, **kwargs):
        """ get users of a interestgroup. """
        return self.get('/opswire-server/participant/interestgroups/users/{groupID}'.format(groupID=group_id), **kwargs)

    def _get_participant_interestgroups_groupid(self, group_id, **kwargs):
        """ get interestgroups of a participant. """
        return self.get('/opswire-server/participant/interestgroups/{groupID}'.format(groupID=group_id), **kwargs)

    def _post_salesforce_authaction_groupid(self, group_id, **kwargs):
        """ take an action on authorized pending record. """
        return self.post('/opswire-server/salesforce/authAction/{groupID}'.format(groupID=group_id), **kwargs)

    def _post_salesforce_authcomments_groupid(self, group_id, **kwargs):
        """ to fetch comments on an authorization record. """
        return self.post('/opswire-server/salesforce/authComments/{groupID}'.format(groupID=group_id), **kwargs)

    def _get_salesforce_authorizationfilters_groupid(self, group_id, **kwargs):
        """ fetch authorization filters. """
        return self.get('/opswire-server/salesforce/authorizationFilters/{groupID}'.format(groupID=group_id), **kwargs)

    def _get_salesforce_authorizationhistory_groupid(self, group_id, **kwargs):
        """ fetch authorization history. """
        return self.get('/opswire-server/salesforce/authorizationHistory/{groupID}'.format(groupID=group_id), **kwargs)

    def _post_salesforce_authorizationrecords_groupid(self, group_id, **kwargs):
        """ fetch authorization records based on filters. """
        return self.post('/opswire-server/salesforce/authorizationRecords/{groupID}'.format(groupID=group_id), **kwargs)

    def _post_salesforce_changesalesforce_groupid(self, group_id, **kwargs):
        """ change salesforce id on existing records in authorization request screen.. """
        return self.post('/opswire-server/salesforce/changeSalesforce/{groupID}'.format(groupID=group_id), **kwargs)

    def _post_salesforce_salesforcerequest_groupid(self, group_id, **kwargs):
        """ to create new salesforce id or to validate existence of one. """
        return self.post('/opswire-server/salesforce/salesforceRequest/{groupID}'.format(groupID=group_id), **kwargs)

    def _get_user_books_groupid(self, group_id, **kwargs):
        """ get books and booklists of an user. """
        return self.get('/opswire-server/user/books/{groupID}'.format(groupID=group_id), **kwargs)

    def _post_user_clone_groupid(self, group_id, **kwargs):
        """ clone user. """
        return self.post('/opswire-server/user/clone/{groupID}'.format(groupID=group_id), **kwargs)

    def _get_user_legalentity_groupid(self, group_id, **kwargs):
        """ get legal entities of an user. """
        return self.get('/opswire-server/user/legalEntity/{groupID}'.format(groupID=group_id), **kwargs)

    def _post_user_objects_clone_groupid(self, group_id, **kwargs):
        """ clone user objects. """
        return self.post('/opswire-server/user/objects/clone/{groupID}'.format(groupID=group_id), **kwargs)

    def _get_user_passwordreset_groupid(self, group_id, **kwargs):
        """ reset password of an user. """
        return self.get('/opswire-server/user/passwordreset/{groupID}'.format(groupID=group_id), **kwargs)

    def _get_user_permissions_groupid(self, group_id, **kwargs):
        """ get permissions of user. """
        return self.get('/opswire-server/user/permissions/{groupID}'.format(groupID=group_id), **kwargs)

    def _get_user_products_groupid(self, group_id, **kwargs):
        """ get products and productlists of an user. """
        return self.get('/opswire-server/user/products/{groupID}'.format(groupID=group_id), **kwargs)

    def _post_user_user_groupid(self, group_id, **kwargs):
        """ get details of an user. """
        return self.post('/opswire-server/user/user/{groupID}'.format(groupID=group_id), **kwargs)

    def _post_user_userupdate_groupid(self, group_id, **kwargs):
        """ update details of an user. """
        return self.post('/opswire-server/user/userupdate/{groupID}'.format(groupID=group_id), **kwargs)

    def _post_activity_adminuser_all_groupid(self, group_id, **kwargs):
        """ api to get participant user activities based on input dates. """
        return self.post('/opswire-server/activity/adminUser/all/{groupID}'.format(groupID=group_id), **kwargs)

    def _post_tradingpermission_legalentitypairs_groupid(self, group_id, **kwargs):
        """ to fetch legal entity pairs for trading permission. """
        return self.post('/opswire-server/tradingpermission/legalentitypairs/{groupID}'.format(groupID=group_id), **kwargs)

    def _get_tradingpermission_relationshiptypes_groupid(self, group_id, **kwargs):
        """ to fetch trading permission relationship types. """
        return self.get('/opswire-server/tradingpermission/relationshiptypes/{groupID}'.format(groupID=group_id), **kwargs)

    def _post_user_interestgroups_addremove_groupid(self, group_id, **kwargs):
        """ add/delete interest groups to user. """
        return self.post('/opswire-server/user/interestgroups/addRemove/{groupID}'.format(groupID=group_id), **kwargs)

    def _post_user_interestgroups_changeusersubscription_groupid(self, group_id, **kwargs):
        """ change user subscription. """
        return self.post('/opswire-server/user/interestgroups/changeUserSubscription/{groupID}'.
                         format(groupID=group_id), **kwargs)

    def _get_user_interestgroups_eligible_groupid(self, group_id, **kwargs):
        """ get eligible interestgroups of a user. """
        return self.get('/opswire-server/user/interestgroups/eligible/{groupID}'.format(groupID=group_id), **kwargs)

    def _get_user_interestgroups_groupid(self, group_id, **kwargs):
        """ get interestgroups of a user. """
        return self.get('/opswire-server/user/interestgroups/{groupID}'.format(groupID=group_id), **kwargs)

