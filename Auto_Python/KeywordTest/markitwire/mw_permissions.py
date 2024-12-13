from core.logs import logged
from core.oracle import OracleConnection
import core.utils
import cx_Oracle
import re


class MWPermissions(OracleConnection):
    @logged()
    def __init__(self, database, username='SWROBOT', password='SWROBOT'):
        super(MWPermissions, self).__init__(database, username, password)

    @logged()
    def execute_permissions_list(self, permissions):
        """ Executes a list containing permissions.

            Each permission is represented as a string e.g.
            [
                'GrantPermissions,TST001bankAdapi1,Trade.Novate',
                'GrantPermissions,TST001bankAdapi1,Trade.PartialNovate'
            ]
         """
        for permission in permissions:
            if permission[:1] == "'":
                continue

            row = permission.split(',')

            function = row[0]

            if function == '':
                continue

            arguments = row[1:]

            getattr(self, function)(*arguments)

    @logged()
    def _get_pky_by_username(self, username=None):
        return self.cur.callproc('swsu.get_pky_by_username', [username, ' ' * 256])[1]

    @logged()
    def _get_pky_by_name(self, participant=None):
        return self.cur.callproc('swgro.get_pky_by_name', [participant, ' ' * 256])[1]

    @logged()
    def _get_su_for_su_id(self, su_id):
        return self.cur.callproc('SWulh_ops.get_su_for_su_id', [su_id] + [' ' * 256] * 8)[7]

    # Participant Section

    @logged()
    def SetPartAttribute(self, participant, attribute, value):
        self.execute_stored_procedure('swref_owner.swrobot.set_attr', (participant, attribute, value))

    @logged()
    def SetParticipantAttribute(self, username, attribute, value):
        su_id = self._get_pky_by_username(username)
        su_gro_id = self._get_su_for_su_id(su_id)
        self.execute_stored_procedure('SWAPP_owner.swsgav_ops.set_any_attr', (attribute, su_gro_id, value, su_id))

    @logged()
    def GrantProductToPart(self, participant, product):
        self.execute_stored_procedure('SWREF_OWNER.swrobot.grant_product_to_part', (participant, product))

    @logged()
    def RevokeProductFromPart(self, participant, product):
        self.execute_stored_procedure('SWREF_OWNER.swrobot.revoke_product_from_part', (participant, product))

    @logged()
    def GrantDataSource(self, participant, data_source):
        self.execute_stored_procedure('SWREF_OWNER.swrobot.grant_res_to_part', (participant, data_source))

    @logged()
    def RevokeDataSource(self, participant, data_source):
        self.execute_stored_procedure('swref_owner.swrobot.revoke_res_from_part', (participant, data_source))

    @logged()
    def GrantTradeSourceToPart(self, participant, trade_source):
        self.execute_stored_procedure('swref_owner.swrobot.grant_ts_to_part', (participant, trade_source))

    @logged()
    def RevokeTradeSourceFromPart(self, participant, trade_source):
        self.execute_stored_procedure('SWREF_OWNER.swrobot.revoke_ts_from_part', (participant, trade_source))

    # User Section

    @logged()
    def GrantProductsToUser(self, username, product):
        self.execute_stored_procedure('swref_owner.swrobot.grant_product_to_user', (username, product))

    @logged()
    def RevokeProductFromUser(self, username, product):
        self.execute_stored_procedure('swref_owner.swrobot.revoke_product_from_user', (username, product))

    @logged()
    def GrantTradeSourceToUser(self, username, trade_source):
        self.execute_stored_procedure('swref_owner.swrobot.grant_ts_to_user', (username, trade_source))

    @logged()
    def RevokeTradeSourceFromUser(self, username, trade_source):
        self.execute_stored_procedure('SWREF_OWNER.swrobot.revoke_ts_from_user', (username, trade_source))

    @logged()
    def GrantPermissions(self, username, permission):
        self.execute_stored_procedure('SWREF_OWNER.swrobot.grant_fpt_to_user', (username, permission))

    @logged()
    def RevokePermissions(self, username, permission):
        self.execute_stored_procedure('SWREF_OWNER.swrobot.revoke_fpt_from_user', (username, permission))

    @logged()
    def GrantPermissionsLists(self, username, permissions_list):
        self.execute_stored_procedure('SWREF_OWNER.swrobot.grant_fpt_list_to_user', (username, permissions_list))

    @logged()
    def RevokePermissionsLists(self, username, permissions_list):
        self.execute_stored_procedure('SWREF_OWNER.swrobot.revoke_fpt_list_from_user', (username, permissions_list))

    @logged()
    def ActivateUsers(self, username):
        self.execute_pl_sql('begin SWREF_OWNER.SWsu_ops.activate_user(su_username_in => :name); end;',
                           {'name': str(username)})

    @logged()
    def UserExists(self, username):
        return bool(self._get_pky_by_username(username))

    @logged()
    def SetUserAttribute(self, username, attribute, value):
        su_id = self._get_pky_by_username(username)
        self.execute_stored_procedure('SWREF_owner.swsgav_ops.set_user_attr', (su_id, attribute, value, 'T', ' ' * 256))

    @logged()
    def SetUserAttr(self, username, attribute, value):
        self.SetUserAttribute(username, attribute, value)

    @logged()
    def MakeUserAI(self, username):
        sql = ("""begin
                      swsu.set_trade_input_type();
                      swsu.upd(su_id_in => :su_id_in,
                         su_trade_input_type_in => :su_trade_input_type_in,
                         su_rowcount_out => :su_rowcount_out);
                  end;""")
        id_ = self._get_pky_by_username(username)
        rowcount = self._get_number_var()
        kwargs = {'su_id_in': id_,
                  'su_trade_input_type_in': 'AI',
                  'su_rowcount_out': rowcount}
        self.execute_pl_sql(sql, kwargs)

    @logged()
    def MakeUserPI(self, username):
        sql = ("""begin
                      swsu.set_trade_input_type();
                      swsu.upd(su_id_in => :su_id_in,
                         su_trade_input_type_in => :su_trade_input_type_in,
                         su_rowcount_out => :su_rowcount_out);
                  end;""")
        id_ = self._get_pky_by_username(username)
        rowcount = self._get_number_var()
        kwargs = {'su_id_in': id_,
                  'su_trade_input_type_in': 'PI',
                  'su_rowcount_out': rowcount}
        self.execute_pl_sql(sql, kwargs)

    @logged()
    def SetUsersTradeInputType(self, username, trade_input_type):
        self.execute_stored_procedure('SWREF_OWNER.swrobot.set_su_trade_input_type', (username, trade_input_type))

    # Legal Entity Section

    @logged()
    def Grant2WayLEPermissions(self, grantee_bic, grantor_bic):
        self.execute_stored_procedure('SWggp_ops.grant_2wayle_permission', (grantee_bic, grantor_bic))
        self.execute_stored_procedure('SWggp_ops.grant_2wayle_permission', (grantor_bic, grantee_bic))

    @logged()
    def Revoke2WayLEPermissions(self, grantee_bic, grantor_bic):
        self.execute_stored_procedure('SWggp_ops.delete_2wayle_permission', (grantee_bic, grantor_bic))
        self.execute_stored_procedure('SWggp_ops.delete_2wayle_permission', (grantor_bic, grantee_bic))

    @logged()
    def ChangeLESubType(self, le, sub_type):
        self.execute_stored_procedure('SWgstg_ops.change_group_sub_type_groups', (le, sub_type))

    @logged()
    def SetMasterConfirmationDate(self, grantor_bic, grantee_bic, mca, product, mca_date, mddt='',
                                  detail_name='', has_corp_action='F', calc_agent='', jca='',
                                  passive_cut_off='', passive_party_bic='', sole_agent_bic='', contractual_defs=''):
        if 'Equity Share Swap' in product:
            has_corp_action = 'T'
        self.execute_stored_procedure('SWREF_OWNER.swrobot.set_master_confirmation_date', (grantor_bic,
                                                                                           grantee_bic,
                                                                                           mca,
                                                                                           product,
                                                                                           mca_date,
                                                                                           mddt,
                                                                                           detail_name,
                                                                                           has_corp_action,
                                                                                           calc_agent,
                                                                                           jca,
                                                                                           passive_cut_off,
                                                                                           passive_party_bic,
                                                                                           sole_agent_bic,
                                                                                           contractual_defs))

    @logged()
    def ClearMasterConfirmationDates(self, participant):
        pass # Throws itegrity error
        #self.execute_stored_procedure('SWREF_OWNER.swrobot.clear_master_conf_dates', (participant,))

    @logged()
    def SetLEAttribute(self, le_name, attribute, value):
        self.execute_stored_procedure('SWREF_owner.swrobot.set_le_attribute', (le_name, attribute, value))

    @logged()
    def RemoveLEAttribute(self, le_name, attribute):
        self.execute_stored_procedure('SWREF_owner.swrobot.remove_le_attribute', (le_name, attribute))

    @logged()
    def GrantLE(self, le_name, username):
        self.execute_stored_procedure('SWREF_OWNER.SWgro_ops.grant_LE', (le_name, username))

    @logged()
    def RevokeLE(self, le_name, username):
        self.execute_stored_procedure('SWREF_OWNER.SWgro_ops.revoke_LE', (le_name, username))

    # Interest Group Section

    @logged()
    def CreateIG(self, participant, ig, ig_short_name):
        try:
            self.execute_stored_procedure('SWREF_OWNER.SWig_ops.create_interest_group', (participant, ig,
                                                                                         ig_short_name))
        except cx_Oracle.DatabaseError as e:
            if e.args[0].code in [20001]:
                self.log.warning('IG{0}already exists'.format(ig))
            else:
                raise

    @logged()
    def GrantIG(self, ig, username):
        self.execute_stored_procedure('SWREF_OWNER.SWig_ops.grant_ig', (ig, username))

    @logged()
    def RevokeIG(self, username, ig):
        self.execute_stored_procedure('SWAPP_OWNER.SWIG_OPS.revoke_ig', (ig, username))

    @logged()
    def SubscribeIG(self, ig, username):
        self.execute_stored_procedure('SWREF_OWNER.SWig_ops.subscribe_user_ig', (ig, username))

    @logged()
    def UnsubscribeIG(self, username, ig):
        self.execute_stored_procedure('SWAPP_OWNER.SWIG_OPS.unsubscribe_user_ig', (ig, username))

    @logged()
    def EnableGroups(self, group):
        self.execute_pl_sql('begin SWREF_OWNER.SWgro_ops.enable_group(group_name_in => :name); end;', {'name': str(group)})

    @logged()
    def GrantLEToIGByProd(self, le, product, ig):
        sql = ("""begin
                      SWggp_ops.grant_int_authorisation(
                          grantor_le_shortname_in => :leshortname,
                          net_name_in => :dbproductname,
                          grantee_int_shortname_in => :igshortname);
                  end;""")
        kwargs = {'leshortname': le,
                  'dbproductname': product,
                  'igshortname': ig}
        self.execute_pl_sql(sql, kwargs)

    @logged()
    def SetIGTradeInputType(self, ig, trade_input_type):
        self.execute_stored_procedure('SWREF_OWNER.SWig_ops.set_ig_trade_input_type', (ig, trade_input_type))

    # Book Section
    @logged()
    def AddBookToPartcpt(self, participant, book):
        id_ = self._get_pky_by_name(participant)
        sql = ("""begin
                      swgb.ins(gb_book_id_in => :bookname,
                          gb_gro_id_in => :id,
                          gb_in_use_ind_in => swboolean.c_bln_true,
                          gb_id_out => :out_id);
                  end;""")
        id_out = self._get_string_var()
        kwargs = {'bookname': book,
                  'id': id_,
                  'out_id': id_out}
        try:
            self.log.debug(self.cur.execute(sql, kwargs))
        except cx_Oracle.IntegrityError as e:
            if re.match('^ORA-00001: unique constraint \(\.\) violated', e.message.message):
                self.log.warning('Could not create book as it already exists.')
            else:
                raise

    @logged()
    def GrantBooks(self, username, book_name):
        self.execute_stored_procedure('swref_owner.swrobot.grant_book_to_user', (username, book_name))

    @logged()
    def AddUsersDefaultBooks(self, username, book_name):
        self.execute_stored_procedure('swref_owner.swsdb_ops.insert_su_by_name_def_books', (username, book_name))

    @logged()
    def RevokeBooks(self, username, book_name):
        self.execute_stored_procedure('SWREF_OWNER.SWrobot.revoke_book_from_user', (username, book_name))

    # Broker Code Section
    @logged()
    def GrantBrokerCodeToLE(self, participant, broker_code, le_name):
        sql = """
                DECLARE
                    group_id swref_owner.groups.id%type;
                    log_obj_inout swref_owner.swlog.log_obj_type ;
                BEGIN
                    INSERT INTO swref_owner.group_brokers_load(code, broker_bic, rec_num) VALUES ('{0}', '{1}',1);
                    swref_owner.swgro.get_pky_by_short_name('{2}', group_id);
                    swref_owner.swgbr_ops.bulk_validation(log_obj_out => log_obj_inout,
                        confirm_in => TRUE,
                        action_in => swref_owner.swieu.c_action_upload,
                        gro_id_in => group_id);
                    FOR i IN 1 .. NVL(log_obj_inout.COUNT, 0) LOOP
                        DBMS_OUTPUT.PUT_LINE(i || ' - ' || log_obj_inout(i).message);
                    END LOOP;

                    IF log_obj_inout.COUNT = 0 THEN
                        swref_owner.swgbr_ops.bulk_apply(mode_in => swref_owner.swieu.c_mode_merge,
                            action_in => swref_owner.swieu.c_action_upload,
                            gro_id_in => group_id);
                    ELSE
                        ROLLBACK;
                    END IF;
                END;""".format(broker_code, le_name, participant)
        self.execute_pl_sql(sql, {})

    @logged()
    def GrantBrokercode(self, username, broker_code):
        self.execute_stored_procedure('SWREF_OWNER.swgbr_ops.grant_brokercode', (username, broker_code))

    @logged()
    def RevokeBrokercode(self, username, broker_code):
        self.execute_stored_procedure('SWREF_OWNER.swgbr_ops.revoke_brokercode', (username, broker_code))

    # Reporting Configuration Section
    @logged()
    def SetReportingClassification(self, bic_le, regime, product, classification, effective_date='', clearing_exempt='',
                                   affiliate_ind='', foreign_branch='', guaranteed_ind='', subst_compliance='',
                                   clearing_category=''):
        """ Sets the data in the Reporting Classifications tab within Reporting Configuration. """
        sql = ("""begin
                      SWREF_OWNER.SWROBOT.set_reporting_classification(
                          gro_bic_in => :bic,
                          rgr_name_in => :regimename,
                          pg_name_in => :productname,
                          rrc_code_in => :classification,
                          effective_date_in => :effectivedate,
                          clearing_exempt_ind_in => :clearingexempt,
                          affiliate_ind_in => :affiliateind,
                          foreign_branch_ind_in => :foreignbranch,
                          guaranteed_ind_in => :guaranteedind,
                          subst_compliance_ind_in => :substcompliance,
                          clearing_category_ind_in => :clearingcategory);
                  end;""")
        kwargs = {'bic':              bic_le,
                  'regimename':       regime,
                  'productname':      product,
                  'classification':   classification,
                  'effectivedate':    effective_date,
                  'clearingexempt':   clearing_exempt,
                  'affiliateind':     affiliate_ind,
                  'foreignbranch':    foreign_branch,
                  'guaranteedind':    guaranteed_ind,
                  'substcompliance':  subst_compliance,
                  'clearingcategory': clearing_category}
        self.execute_pl_sql(sql, kwargs)

    @logged()
    def RemoveReportingClassification(self, bic_le, regime, product):
        """ Removes the data in the Reporting Classifications tab within Reporting Configuration. """
        sql = ("""begin
                      SWREF_OWNER.SWROBOT.remove_rpt_classification(
                          gro_bic_in => :bic,
                          rgr_name_in => :regimename,
                          pg_name_in => :productname);
                  end;""")
        kwargs = {'bic': bic_le,
                  'regimename': regime,
                  'productname': product}
        self.execute_pl_sql(sql, kwargs)

    @logged()
    def SetLEIdentifier(self, bic_le, lei_issuer, le_identifier, lei_type=''):
        """ Sets the data in the LE Identifiers tab within Reporting Configuration. """
        sql = ("""begin
                      SWREF_OWNER.SWROBOT.set_le_identifier(
                          gro_bic_in => :bic,
                          lei_issuer_in => :leiissuer,
                          le_identifier_in => :leidentifier,
                          lei_type_name_in => :leitype);
                  end;""")
        kwargs = {'bic': bic_le,
                  'leiissuer': lei_issuer,
                  'leidentifier': le_identifier,
                  'leitype': lei_type}
        self.execute_pl_sql(sql, kwargs)
		
    @logged()
    def SetLEAdditionalRepoInfo(self, bic_le, regime, product, counterprtyorigin, rolerepparty, authorisedletype,
                                authorisedlevalue):
        sql = ("""begin
                SWREF_OWNER.SWROBOT.set_le_addl_repo_info(
                    bic_in => :bic,
                    rgr_name_in => :regimename,
                    pg_name_in => :productname,
                    cpty_origin_in => :counterprtyorigin,
                    rparty_role_in => :rolerepparty,
                    auth_letype_in => :authorisedletype,
                    auth_levalue_in => :authorisedlevalue);
            end;""")
        kwargs = {'bic': bic_le,
                  'regimename': regime,
                  'productname': product,
                  'counterprtyorigin': counterprtyorigin,
                  'rolerepparty': rolerepparty,
                  'authorisedletype': authorisedletype,
                  'authorisedlevalue': authorisedlevalue}
        self.execute_pl_sql(sql, kwargs)

    @logged()
    def RemoveLEIdentifier(self, bic_le, lei_issuer):
        """ Removes the data in the LE Identifiers tab within Reporting Configuration. """
        sql = ("""begin
                      SWREF_OWNER.SWROBOT.remove_le_identifier(
                          gro_bic_in => :bic,
                          lei_issuer_in => :leiissuer);
                  end;""")
        kwargs = {'bic': bic_le,
                  'leiissuer': lei_issuer}
        self.execute_pl_sql(sql, kwargs)

    @logged()
    def SetLECountry(self, bic_le, country_code):
        """ Sets the data in the Countries tab within Reporting Configuration. """
        sql = ("""begin
                      SWREF_OWNER.SWROBOT.set_le_country(
                          gro_bic_in => :bic,
                          cou_code_in => :countrycode);
                  end;""")
        kwargs = {'bic': bic_le,
                  'countrycode': country_code}
        self.execute_pl_sql(sql, kwargs)

    @logged()
    def RemoveLECountry(self, bic_le, country_code):
        """ Removes the data in the Countries tab within Reporting Configuration. """
        sql = ("""begin
                      SWREF_OWNER.SWROBOT.remove_le_country(
                          gro_bic_in => :bic,
                          cou_code_in => :countrycode);
                  end;""")
        kwargs = {'bic': bic_le,
                  'countrycode': country_code}
        self.execute_pl_sql(sql, kwargs)

    @logged()
    def SetLERepRegimePrefs(self, bic_le, regime, corp_sector, eea_member, federal_entity, address1, address2, address3, address4,
                            address5, address6, prevent_rep_with_ccp, err_lei):
        """ Sets the data in the Regime tab for a LE pair within Reporting Configuration. """
        sql = ("""begin
                      SWREF_OWNER.SWROBOT.set_report_regime_preferences(
                          gro_bic_in => :bic,
                          rgr_name_in => :regime,
                          corporate_sector_in => :corp_sector,
                          eea_member_ind_in => :eea_member,
                          federal_entity_ind_in => :federal_entity,
                          domicile_addr_line1_in => :address1,
                          domicile_addr_line2_in => :address2,
                          domicile_city_in => :address3,
                          domicile_state_in => :address4,
                          domicile_postal_code_in => :address5,
                          domicile_cou_code_in => :address6,
                          prevent_rep_with_ccp_in => :prevent_rep_with_ccp,
						  err_lei_in => :err_lei
                          );
                  end;""")
        kwargs = {'bic': bic_le,
                  'regime': regime,
                  'corp_sector': corp_sector,
                  'eea_member': eea_member,
                  'federal_entity': federal_entity,                  
                  'address1': address1,
                  'address2': address2,
                  'address3': address3,
                  'address4': address4,
                  'address5': address5,
                  'address6': address6,
                  'prevent_rep_with_ccp': prevent_rep_with_ccp,
				  'err_lei': err_lei
                  }
        self.execute_pl_sql(sql, kwargs)

    @logged()
    def RemoveLERepRegimePrefs(self, bic_le, regime):
        """ Removes the data in the Regime tab for a LE pair within Reporting Configuration. """
        sql = ("""begin
                      SWREF_OWNER.SWROBOT.remove_rpt_regime_preferences(
                          gro_bic_in => :bic,
                          rgr_name_in => :regime);
                  end;""")
        kwargs = {'bic': bic_le,
                  'regime': regime}
        self.execute_pl_sql(sql, kwargs)

    # Reporting Preferences Section

    @logged()
    def SetReportProductPreference(self, bic_le, regime, product_group, generate_usi, mask_lei, determine_jurisdiction,
                                   reporting_exclude, mandatory_clearing='', reporting_required='', omit_cpty='',
                                   default_destination=''):
        """ Sets the data in the Product Group Preferences tab within Reporting Preferences. """
        sql = ("""begin
                      SWREF_OWNER.SWROBOT.set_report_pg_preference(
                          gro_bic_in => :bic,
                          rgr_name_in => :regimename,
                          pg_name_in => :productgroup,
                          generate_usi_ind_in => :generateUSI,
                          mask_lei_ind_in => :maskLEI,
                          determine_juris_ind_in => :determineJuris,
                          reporting_excl_ind_in => :reportingExclude,
                          mandatory_clearing_ind_in => :mandClearing,
                          required_to_report_ind_in => :reportingRequired,
                          omit_cpty_usfin_ind_in => :omitcpty,
                          default_destination_in => :defaultdestination);
                  end;""")
        kwargs = {'bic': bic_le,
                  'regimename': regime,
                  'productgroup': product_group,
                  'generateUSI': generate_usi,
                  'maskLEI': mask_lei,
                  'determineJuris': determine_jurisdiction,
                  'reportingExclude': reporting_exclude,
                  'mandClearing': mandatory_clearing,
                  'reportingRequired': reporting_required,
                  'omitcpty': omit_cpty,
                  'defaultdestination': default_destination}
        self.execute_pl_sql(sql, kwargs)

    @logged()
    def RemoveReportProductPreference(self, bic_le, regime, product_group):
        """ Removes the data in the Product Group Preferences tab within Reporting Preferences. """
        sql = ("""begin
                      SWREF_OWNER.swgpp_ops.clear_temp_tabs;
                      SWREF_OWNER.SWROBOT.remove_report_pg_preference(
                          gro_bic_in => :bic,
                          rgr_name_in => :regimename,
                          pg_name_in => :productgroup);
                  end;""")
        kwargs = {'bic': bic_le,
                  'regimename': regime,
                  'productgroup': product_group}
        self.execute_pl_sql(sql, kwargs)

    @logged()
    def SetReportTypePreference(self, bic_le, regime, product_group, report_type, template_type, trade_type,
                                agreement_type, early_broker_submit='', early_cpty_submit='', submit_unverified=''):
        """ Sets the data in the Report Type Preferences tab within Reporting Preferences. """
        sql = ("""begin
                      SWREF_OWNER.SWROBOT.set_report_type_preference(
                          gro_bic_in => :bic,
                          rgr_name_in => :regimename,
                          pg_name_in => :productgroup,
                          report_type_in => :reportType,
                          template_type_in => :templateType,
                          trade_type_in => :tradeType,
                          agreement_type_in => :agreementType,
                          early_brk_submit_ind_in => :earlyBrkSubmit,
                          early_cpty_submit_ind_in => :earlyCptySubmit,
                          submit_unverified_ind_in => :submitUnverified);
                  end;""")
        kwargs = {'bic': bic_le,
                  'regimename': regime,
                  'productgroup': product_group,
                  'reportType': report_type,
                  'templateType': template_type,
                  'tradeType': trade_type,
                  'agreementType': agreement_type,
                  'earlyBrkSubmit': early_broker_submit,
                  'earlyCptySubmit': early_cpty_submit,
                  'submitUnverified': submit_unverified}
        self.execute_pl_sql(sql, kwargs)

    @logged()
    def RemoveReportTypePreference(self, bic_le, regime, product_group, report_type, template_type='', trade_type=''):
        """ Removes the data in the Report Type Preferences tab within Reporting Preferences. """
        sql = ("""begin
                      SWREF_OWNER.SWROBOT.remove_report_type_preference(
                          gro_bic_in => :bic,
                          rgr_name_in => :regimename,
                          pg_name_in => :productgroup,
                          report_type_in => :reportType,
                          template_type_in => :templateType,
                          trade_type_in => :tradeType);
                  end;""")
        kwargs = {'bic': bic_le,
                  'regimename': regime,
                  'productgroup': product_group,
                  'reportType': report_type,
                  'templateType': template_type,
                  'tradeType': trade_type}
        self.execute_pl_sql(sql, kwargs)

    @logged()
    def SetReportETPreference(self, bic_le, product_group, entity_type, p43_jurisdiction, p45_jurisdiction):
        """ Sets the data in the Entity Type Preferences tab within Reporting Preferences. """
        sql = ("""begin
                      SWREF_OWNER.SWROBOT.set_report_et_preference(
                          gro_bic_in => :bic,
                          pg_name_in => :productgroup,
                          entity_type_in => :entityType,
                          p43_in_juris_in => :p43juris,
                          p45_in_juris_in => :p45juris);
                  end;""")
        kwargs = {'bic': bic_le,
                  'productgroup': product_group,
                  'entityType': entity_type,
                  'p43juris': p43_jurisdiction,
                  'p45juris': p45_jurisdiction}
        self.execute_pl_sql(sql, kwargs)

    @logged()
    def RemoveReportETPreference(self, bic_le, product_group, entity_type):
        """ Removes the data in the Entity Type Preferences tab within Reporting Preferences. """
        sql = ("""begin
                      SWREF_OWNER.SWROBOT.remove_report_et_preference(
                          gro_bic_in => :bic,
                          pg_name_in => :productgroup,
                          entity_type_in => :entityType);
                  end;""")
        kwargs = {'bic': bic_le,
                  'productgroup': product_group,
                  'entityType': entity_type}
        self.execute_pl_sql(sql, kwargs)

    # LE-LE Reporting Agreements Section
    @logged()
    def SetLELEReportAgree(self, bic_a, bic_b, regime, product_group, rcp_override, rcp_tie_break,cpty_mask_idf,
                           mask_lei, ssp_rcp, ssp_full_delegation='', seed_ssp=''):
        """ Sets the data in the Regime/Asset Class tab for a LE pair within LE-LE Reporting Agreements. """
        sql = ("""begin
                      SWREF_OWNER.SWROBOT.set_le_le_report_agree(
                          gro_a_bic_in => :bicA,
                          gro_b_bic_in => :bicB,
                          rgr_name_in => :regimename,
                          pg_name_in => :productgroup,
                          rcp_override_in => :rcpoverride,
                          rcp_tie_break_in => :rcptiebreak,
						  cpty_mask_idf_in => :cptymaskidf,
                          mask_le_ind_in => :masklei,
                          ssp_rcp_ind_in => :ssprcp,
                          ssp_full_deleg_ind_in => :sspfulldeleg,
                          seed_for_ssp_ind_in => :seedssp);
                  end;""")
        kwargs = {'bicA': bic_a,
                  'bicB': bic_b,
                  'regimename': regime,
                  'productgroup': product_group,
                  'rcpoverride': rcp_override,
                  'rcptiebreak': rcp_tie_break,
				  'cptymaskidf': cpty_mask_idf,
                  'masklei': mask_lei,
                  'ssprcp': ssp_rcp,
                  'sspfulldeleg': ssp_full_delegation,
                  'seedssp': seed_ssp}
        self.execute_pl_sql(sql, kwargs)

    @logged()
    def RemoveLELEReportAgree(self, bic_a, bic_b, regime, product_group):
        """ Removes the data in the Regime/Asset Class tab for a LE pair within LE-LE Reporting Agreements. """
        sql = ("""begin
                      SWREF_OWNER.SWROBOT.remove_le_le_report_agree(
                          gro_a_bic_in => :bicA,
                          gro_b_bic_in => :bicB,
                          rgr_name_in => :regimename,
                          pg_name_in => :productgroup);
                  end;""")
        kwargs = {'bicA': bic_a,
                  'bicB': bic_b,
                  'regimename': regime,
                  'productgroup': product_group}
        self.execute_pl_sql(sql, kwargs)

    @logged()
    def SetLELECollateral(self, bic_a, bic_b, product_group, collateral, collateral_im_code='',collateral_vm_code='',trade_type='', master_agmt_type='',
                          master_agmt_version='', master_agmt_date=''):
        """ Sets the data in the Asset Class tab for a LE pair within LE-LE Reporting Agreements. """
        sql = ("""begin
                      SWREF_OWNER.SWROBOT.set_le_le_collateral(
                          gro_a_bic_in => :bicA,
                          gro_b_bic_in => :bicB,
                          pg_name_in => :productgroup,
                          collateralisation_code_in  => :collateral,
                          collateral_im_code_in => :collateral_im_code,
                          collateral_vm_code_in => :collateral_vm_code,
                          trade_type_in => :trade_type,
                          master_agmt_type_in => :master_agmt_type,
                          master_agmt_version_in => :master_agmt_version,
                          master_agmt_date_in => :master_agmt_date);
                  end;""")
        kwargs = {'bicA': bic_a,
                  'bicB': bic_b,
                  'productgroup': product_group,
                  'collateral': collateral,
                  'collateral_im_code': collateral_im_code,
                  'collateral_vm_code': collateral_vm_code,
                  'trade_type': trade_type,
                  'master_agmt_type': master_agmt_type,
                  'master_agmt_version': master_agmt_version,
                  'master_agmt_date': master_agmt_date}
        self.execute_pl_sql(sql, kwargs)

    @logged()
    def RemoveLELECollateral(self, bic_a, bic_b, product_group, collateral=''):
        """ Removes the data in the Asset Class tab for a LE pair within LE-LE Reporting Agreements. """
        sql = ("""begin
                      SWREF_OWNER.swggpp_ops.clear_temp_tabs;
                      SWREF_OWNER.SWROBOT.remove_le_le_collateral(
                          gro_a_bic_in => :bicA,
                          gro_b_bic_in => :bicB,
                          pg_name_in => :productgroup,
                          collateralisation_code_in  => :collateral);
                  end;""")
        kwargs = {'bicA': bic_a,
                  'bicB': bic_b,
                  'productgroup': product_group,
                  'collateral': collateral}
        self.execute_pl_sql(sql, kwargs)

    # LE-LE Reporting Agreements Section
    @logged()
    def SetLELEReportAddRule(self, bic_a, bic_b, regime, regulator, rule, value):
        """ Sets the data in the Single Regime tab for a LE pair within LE-LE Additional Reporting Rules. """
        sql = ("""begin
                      SWREF_OWNER.SWROBOT.set_le_le_report_add_rule(
                          gro_a_bic_in => :bicA,
                          gro_b_bic_in => :bicB,
                          rgr_name_in => :regimename,
                          reg_name_in => :regulatorname,
                          rule_name_in => :rulename,
                          value_in => :value);
                  end;""")
        kwargs = {'bicA': bic_a,
                  'bicB': bic_b,
                  'regimename': regime,
                  'regulatorname': regulator,
                  'rulename': rule,
                  'value': value}
        self.execute_pl_sql(sql, kwargs)

    @logged()
    def RemoveLELEReportAddRule(self, bic_a, bic_b, regime, regulator, rule):
        """ Removes the data in the Single Regime tab for a LE pair within LE-LE Additional Reporting Rules. """
        sql = ("""begin
                      SWREF_OWNER.SWROBOT.remove_le_le_report_add_rule(
                          gro_a_bic_in => :bicA,
                          gro_b_bic_in => :bicB,
                          rgr_name_in => :regimename,
                          reg_name_in => :regulatorname,
                          rule_name_in => :rulename);
                  end;""")
        kwargs = {'bicA': bic_a,
                  'bicB': bic_b,
                  'regimename': regime,
                  'regulatorname': regulator,
                  'rulename': rule}
        self.execute_pl_sql(sql, kwargs)

    @logged()
    def SetReportingLocations(self, bic, regime, product, location):
        sql = ("""begin
                      SWREF_OWNER.SWROBOT.set_report_pg_location(
                          gro_bic_in => :bic,
                          rgr_name_in  => :regimeName,
                          pg_name_in => :product,
                          rl_name_in  => :location);
                  end;""")
        kwargs = {'bic': bic,
                  'regimeName': regime,
                  'product': product,
                  'location': location}
        self.execute_pl_sql(sql, kwargs)

    @logged()
    def RemoveReportingLocations(self, bic, regime, product, location=None):
        if not location:
            location = ['Quebec', 'Ontario', 'Manitoba']
        for loc in location:
            sql = ("""begin
                          SWREF_OWNER.SWROBOT.remove_report_pg_location(
                              gro_bic_in => :bic,
                              rgr_name_in  => :regime,
                              pg_name_in => :product,
                              rl_name_in => :loc);
                      end;""")
            kwargs = {'bic': bic,
                      'regime': regime,
                      'product': product,
                      'loc': loc}
            self.execute_pl_sql(sql, kwargs)

    # Clearing Section
    @logged()
    def AddCHProductSupport(self, bic_ch, product):
        """ Add product support to clearing house. """
        sql = ("""begin
                      SWREF_OWNER.SWROBOT.add_ch_product_support(
                          gro_bic_in => :bic_ch,
                          net_name_in  => :product);
                  end;""")
        kwargs = {'bic_ch': bic_ch,
                  'product': product}
        self.execute_pl_sql(sql, kwargs)

    @logged()
    def GrantClearingHouseMembership(self, bic_ch, bic_le):
        """ Sets the data in the Clearing Houses tab within Maintain Clearing House Membership. """
        self.execute_stored_procedure('SWREF_OWNER.swrobot.add_ch_membership', (bic_le, bic_ch))

    @logged()
    def AddCHMembership(self, bic_le, bic_ch):
        """ Duplicate of GrantClearingHouseMembership(). """
        self.GrantClearingHouseMembership(bic_le, bic_ch)

    @logged()
    def RevokeClearingHouseMembership(self, bic_ch, bic_le):
        """ Removes the data in the Clearing Houses tab within Maintain Clearing House Membership. """
        self.execute_stored_procedure('SWREF_OWNER.swrobot.remove_ch_membership', (bic_le, bic_ch))

    @logged()
    def SetDefaultClearingHouse(self, from_bic, to_bic, product, bic_ch, default='T'):
        """ Sets the data in the Clearing Houses tab within Default/Permitted Clearing Houses (Clearing Houses). """
        sql = ("""begin
                      SWREF_OWNER.swrobot.add_product_clearing_house(
                          from_gro_bic_in => :frombic,
                          to_gro_bic_in => :tobic,
                          net_name_in => :product,
                          ch_gro_bic_in => :CHbic,
                          default_ind_in => :default);
                  end;""")
        kwargs = {'frombic': from_bic,
                  'tobic': to_bic,
                  'product': product,
                  'CHbic': bic_ch,
                  'default': default}
        self.execute_pl_sql(sql, kwargs)

    @logged()
    def AddProductClearingHouse(self, from_bic, to_bic, net_name, bic_ch, default='T'):
        """ Duplicate of SetDefaultClearingHouse. """
        self.SetDefaultClearingHouse(from_bic, to_bic, net_name, bic_ch, default)

    @logged()
    def RevokeDefaultClearingHouse(self, from_bic, to_bic, product, bic_ch):
        """ Removes the data in the Clearing Houses tab within Default/Permitted Clearing Houses (Clearing Houses). """
        sql = ("""begin
                      SWREF_OWNER.swrobot.remove_product_clearing_house(
                          from_gro_bic_in => :frombic,
                          to_gro_bic_in => :tobic,
                          net_name_in => :product,
                          ch_gro_bic_in => :CHbic);
                  end;""")
        kwargs = {'frombic': from_bic,
                  'tobic': to_bic,
                  'product': product,
                  'CHbic': bic_ch}
        self.execute_pl_sql(sql, kwargs)

    @logged()
    def AddClearingBrokerMapping(self, bic_le, bic_cb, bic_ch, default='T'):
        """ Sets the data in the Clearing Broker Mapping tab within Clearing Broker Mapping. """
        sql = ("""begin
                      SWREF_OWNER.SWROBOT.add_clearing_broker_mapping(
                          le_bic_in => :bic_le,
                          cb_bic_in  => :bic_cb,
                          ch_bic_in  => :bic_ch,
                          default_ind_in  => :default);
                  end;""")
        kwargs = {'bic_le': bic_le,
                  'bic_cb': bic_cb,
                  'bic_ch': bic_ch,
                  'default': default}
        self.execute_pl_sql(sql, kwargs)

    @logged()
    def RemoveClearingBrokerMapping(self, bic_le, bic_cb, bic_ch):
        """ Removes the data in the Clearing Broker Mapping tab within Clearing Broker Mapping. """
        sql = ("""begin
                      SWREF_OWNER.SWROBOT.del_clearing_broker_mapping(
                          le_bic_in => :bic_le,
                          cb_bic_in  => :bic_cb,
                          ch_bic_in  => :bic_ch);
                  end;""")
        kwargs = {'bic_le': bic_le,
                  'bic_cb': bic_cb,
                  'bic_ch': bic_ch}
        self.execute_pl_sql(sql, kwargs)

    @logged()
    def AddBookListToParticipant(self, participant_name, booklist_name):
        self.execute_stored_procedure('SWREF_OWNER.SWrobot.add_book_list_to_part', (participant_name, booklist_name))

    @logged()
    def RemoveBookListFromParticipant(self, participant_name, booklist_name):
        try:
            self.execute_stored_procedure('SWREF_OWNER.SWrobot.delete_object_sets', (participant_name, 'Book',
                                                                                     booklist_name))
        except cx_Oracle.DatabaseError as e:
            if e.args[0].code in [20005]:
                self.log.warning('BookList{0}not exists'.format(booklist_name))
            else:
                raise

    @logged()
    def AddBookToBookList(self, participant_name, book_name, booklist_name):
        self.execute_stored_procedure('SWREF_OWNER.SWrobot.add_book_to_book_list', (participant_name,
                                                                                    book_name, booklist_name))

    @logged()
    def RemoveBookFromBookList(self, participant_name, book_name, booklist_name):
        self.execute_stored_procedure('SWREF_OWNER.SWrobot.del_book_from_book_list', (participant_name,
                                                                                    book_name, booklist_name))

    @logged()
    def GrantBookListToUser(self, username, booklist_name):
        self.execute_stored_procedure('SWREF_OWNER.SWrobot.grant_book_list_to_user', (username, booklist_name))

    @logged()
    def RevokeBookListFromUser(self, username, booklist_name):
        self.execute_stored_procedure('SWREF_OWNER.SWrobot.revoke_book_list_from_user', (username, booklist_name))

    @logged()
    def AddProductListToParticipant(self, participant_name, product_list_name):
        self.execute_stored_procedure('SWREF_OWNER.SWrobot.add_product_list_to_part', (participant_name,
                                                                                       product_list_name))

    @logged()
    def RemoveProductListFromParticipant(self, participant_short_name, product_list_name):
        try:
            self.execute_stored_procedure('SWREF_OWNER.SWrobot.delete_object_sets', (participant_short_name, 'Product',
                                                                                    product_list_name))
        except cx_Oracle.DatabaseError as e:
            if e.args[0].code in [20005]:
                self.log.warning('ProductList{0}not exists'.format(product_list_name))
            else:
                raise

    @logged()
    def GrantProductListToUser(self, username, productlist_name):
        self.execute_stored_procedure('SWREF_OWNER.SWrobot.grant_product_list_to_user', (username, productlist_name))

    @logged()
    def RevokeProductListFromUser(self, username, productlist_name):
        self.execute_stored_procedure('SWREF_OWNER.SWrobot.revoke_product_list_from_user', (username, productlist_name))

    @logged()
    def DeleteBookFromParticipant(self, participant_short_name, book_name):
        self.execute_stored_procedure('SWREF_OWNER.SWrobot.delete_book_from_participant', (participant_short_name,
                                                                                           book_name))

    @logged()
    def AddProductIntoProductList(self, participant, product_list, product):
        try:
            self.execute_stored_procedure('SWREF_OWNER.SWrobot.add_prod_to_prodlist', (participant, product_list, product))
        except cx_Oracle.DatabaseError as e:
            if e.args[0].code in [1]:
                self.log.warning('Product{0}already exists'.format(product))
            else:
                raise

    @logged()
    def RemoveProductFromProductList(self, participant, product_list, product):
        self.execute_stored_procedure('SWREF_OWNER.SWrobot.remove_prod_from_prodlist', (participant,
                                                                                        product_list, product))

    @logged()
    def DeleteUser(self, usershort_name):

        """ Use this SPROC only for deleting new cloned user.
        This SPROC is used only for Opswire Cloned user testing """

        self.execute_stored_procedure('SWREF_OWNER.SWrobot.delete_participant_users', (usershort_name,))

    def create_community(self, community_prefix):
        """
        Constructs and executes the sql required to create a complete default community
        """
        kwargs = {}
        part_sql = ''
        for part_type, part_count in (("bank", 5),
                                      ("broker", 5),
                                      ("enduser", 5),
                                      ("dataprovider", 5),
                                      ("singlesided", 5),
                                      ("clearinghouse", 3)):
            part_sql += ''.join(self.create_participant_sql(part_type,
                                                            community_prefix,
                                                            part_count,
                                                            kwargs))

        sql = ("""
            declare
            result_out NUMBER;
            begin
            {part_sql}
            end;""".format(part_sql=part_sql))

        try:
            self.execute_pl_sql(sql, kwargs)
        except cx_Oracle.DatabaseError, e:
            if e.args[0].code == 20002:
                self.log.debug('Community {prefix} already exists'.format(prefix=community_prefix))
            else:
                raise e

    @logged()
    def create_legal_entity(self, participant_name, le_longname, le_shortname, le_bic):
        """
        Constructs and executes the sql required to create a legal entity
        """
        sql = self.create_legal_entity_sql(participant=participant_name,
                                           le_name=le_longname,
                                           le_shortname=le_shortname,
                                           le_bic=le_bic)

        try:
            self.execute_pl_sql(sql)
        except cx_Oracle.DatabaseError, e:
            if e.args[0].code in [00001, 20001]:
                self.log.debug('LE {bic} already exists. {e}'.format(bic=le_bic, e=e.message))
            else:
                raise e

    @logged()
    def create_user(self, participant_name, username, user_longname):
        """
        Constructs and executes the sql required to create a user
        """
        if self.user_exists(username):
            self.log.debug('User {un} already exists.'.format(un=username))
            return

        sql = self.create_user_sql(participant_name, username, user_longname)
        try:
            self.execute_pl_sql(sql)
        except cx_Oracle.DatabaseError as e:
            if e.args[0].code == 00001:
                self.log.debug('User {un} already exists'.format(un=username))
            else:
                raise e

    @logged()
    def ActivateInterestGroup(self, IG):
        """Activate IG"""

        self.execute_stored_procedure('SWREF_OWNER.SWrobot.activate_ig', (IG,))

    @logged()
    def CreateSubGroup(self, participant, subgroup):
        """CreateSubGroup"""

        self.execute_stored_procedure('SWREF_OWNER.SWCOMMUNITY.create_subgroup', (participant, subgroup))
        self.execute_stored_procedure('SWREF_OWNER.SWROBOT.activate_ig', (subgroup,))

    @logged()
    def AddUserToSubGroup(self, participant, user, subgroup):
        """AddUserToSubGroup"""
        self.execute_stored_procedure('SWREF_OWNER.SWROBOT.add_user_to_subgroup', (participant, user, subgroup))

    @logged()
    def RemoveUserFromSubGroup(self, participant, user, subgroup):
        """RemoveUserFromSubGroup"""
        self.execute_stored_procedure('SWREF_OWNER.SWROBOT.remove_user_from_subgroup', (participant, user, subgroup))

    @logged()
    def SetTradeRequestToLive(self, partyAleBIC, partyBleBIC):
        self.execute_stored_procedure('SWREF_OWNER.SWCOMMUNITY.create_trading_request', (partyAleBIC, partyBleBIC))

    @logged()
    def create_participant_sql(self, part_type, community_prefix, part_count, kwargs):
        """
        returns sql required to construct a default configured participant
        """
        uuid = core.utils.get_guid().replace('-', '_')
        for k, a in {'gst': part_type,
                     'prefix': community_prefix,
                     'partcount': part_count}.iteritems():
            kwargs[k + uuid] = a
        return ("""
            SWREF_OWNER.swcommunity.ins(
                gst_in => :gst{UUID},
                gst_prefix_in => :prefix{UUID},
                gst_name_in => '',
                gst_suffix_in => '',
                gst_shortname_in => '',
                num_gst_in => :partcount{UUID},
                num_le_in => 5,
                num_int_in => 5,
                num_dealsink_in => 5,
                num_dealerapi_in => 5,
                num_reroapi_in => 5,
                num_tracker_in => 5,
                num_trader1_in => 5,
                num_trader2_in => 5,
                num_viewer_in => 5,
                num_brokerapi_in => 5,
                num_brokergui_in => 5,
                num_eu_trader_in => 5,
                num_eu_viewer_in => 5,
                num_eu_administrator_in => 5,
                num_eu_admin_auth_only_in => 5,
                num_ss_user_in => 1,
                num_ss_viewer_in => 1,
                num_clearinghouse_users_in => 2,
                num_books_in => 5,
                num_brokercodes_in => 5,
                result_out => result_out);
        """).format(UUID=uuid)

    @logged()
    def create_legal_entity_sql(self, participant, le_name, le_shortname, le_bic):
        """
        returns sql required to construct a legal entity
        """
        return ("""
            begin
               swref_owner.swgro_ops.create_legal_entity('%(participant)s',
                                                         '%(le_name)s',
                                                         '%(le_shortname)s',
                                                         '%(le_bic)s');
               commit;
            end;""") % {'participant': participant,
                        'le_name': le_name,
                        'le_shortname': le_shortname,
                        'le_bic': le_bic}

    @logged()
    def user_exists(self, username):
        """
        Executes the sproc to determine if a user already exists
        """
        return bool(self._get_pky_by_username(username=username))

    @logged()
    def get_book_for_user_from_sync_table(self, user):
        """ Get list of books for a user from 'markit wire sync table'
        This function is placed in this library because this below sproc requires swrobot login"""

        cursor = self._get_cursor_variable()

        self.execute_stored_procedure('swref_owner.SWROBOT.check_sync_book_for_users', (user, cursor))
        result = []

        for c in cursor.getvalue():
            username, book = c
            core.utils.assertEqual(username, user, 'username mismatch {username}!={user}'.
                                   format(username=username, user=user))
            result.append(book)

        return ";".join(result)

    @logged()
    def get_product_for_user_from_sync_table(self, user):
        """ Get list of products for a user from 'markit wire sync table'  """

        cursor = self._get_cursor_variable()
        self.execute_stored_procedure('swref_owner.SWROBOT.check_sync_prod_for_users', (user, cursor))
        result = []
        for c in cursor.getvalue():
            username, product = c
            core.utils.assertEqual(username, user, 'username mismatch {username}!={user}'.
                                   format(username=username, user=user))
            result.append(product)

        return ";".join(result)

    @logged()
    def get_le_for_user_from_sync_table(self, user):
        """ Get list of le for a user from 'markit wire sync table'  """

        cursor = self._get_cursor_variable()
        self.execute_stored_procedure('swref_owner.SWROBOT.check_sync_le_for_users', (user, cursor))
        result = []
        for c in cursor.getvalue():
            username, le = c
            core.utils.assertEqual(username, user, 'username mismatch {username}!={user}'.
                                   format(username=username, user=user))
            result.append(le)

        return ";".join(result)

    @logged()
    def get_fp_for_user_from_sync_table(self, user):
        """ Get list of functional permission for a user from 'markit wire sync table'  """

        cursor = self._get_cursor_variable()
        self.execute_stored_procedure('swref_owner.SWROBOT.check_sync_fp_for_users', (user, cursor))
        result = []
        for c in cursor.getvalue():
            username, fp = c
            core.utils.assertEqual(username, user, 'username mismatch {username}!={user}'.
                                   format(username=username, user=user))
            result.append(fp)

        return ";".join(result)

    @logged()
    def create_user_sql(self, participant, username, userlongname):
        """
        returns sql required to construct a user
        """
        return ("""
            declare
                c_fpl_trader_1            CONSTANT swref_owner.object_sets.NAME%TYPE := 'Trader1';
                c_fpl_sat_name            CONSTANT swref_owner.system_attribute_types.NAME%TYPE := 'CommunityFPLName';
                c_default_password_expiry_date CONSTANT DATE := to_date('31/12/9999' ,'DD/MM/YYYY');

            TYPE fpl_tab_type IS TABLE OF swref_owner.object_sets.id%TYPE INDEX BY swref_owner.object_sets.NAME%TYPE;
                pv_fpl_tab fpl_tab_type;

            v_username swref_owner.system_users.username%type;
            v_fullname swref_owner.system_users.full_name%type;
            v_gro_name swref_owner.groups.name%type;
            v_gro_id swref_owner.groups.id%type;
            v_su_id swref_owner.system_users.id%type;

            --------------------------------------------------------------------------------
            PROCEDURE get_common_ids IS
                PROCEDURE fpl_add(sav_fpl_name_in IN swref_owner.object_sets.NAME%TYPE) IS
                    v_fpl_rec swref_owner.object_sets%ROWTYPE;
                BEGIN
                    swref_owner.swos.get_one_row_for_uk1(os_gro_id_in => NULL
                        ,os_name_in   => 'ROBOT' ||
                            swref_owner.swsav_ops.get_global_name_attr_value(sat_name_in => c_fpl_sat_name
                                                                             ,sav_name_in => sav_fpl_name_in)
                        ,os_ot_id_in  => swref_owner.swot_ops.get_functional_permissions_id
                        ,os_rec_out   => v_fpl_rec);

                    pv_fpl_tab(sav_fpl_name_in) := v_fpl_rec.id;
                END fpl_add;

            BEGIN
                fpl_add(sav_fpl_name_in => c_fpl_trader_1);
            END get_common_ids;
            --------------------------------------------------------------------------------
            PROCEDURE create_permission_su_ple
            (
                part_gro_id_in IN swref_owner.groups.id%TYPE
                ,username_in    IN swref_owner.system_users.username%TYPE
            ) IS
                CURSOR c_le IS
                    SELECT gro.id,rownum
                    FROM swref_owner.groups            gro
                        ,swref_owner.group_type_groups gtg
                        ,swref_owner.group_types       gt
                    WHERE gro.gro_id = part_gro_id_in
                        AND gro.id = gtg.gro_id
                        AND gt.id = gtg.gt_id
                        AND gt.short_name = swgt_ops.c_sn_le;

                v_su_rec     swref_owner.system_users%ROWTYPE;
                v_so_removed BOOLEAN;
                v_success    swboolean.boolean_chr_type;
                v_mt_rec     swref_owner.swmt_ops.mt_rec_type;
                v_message    swtype.sw_long_string;
            BEGIN
                swref_owner.swsu.get_one_row_for_uk1(su_username_in => username_in
                                                     ,su_rec_out     => v_su_rec);

                IF v_su_rec.id IS NOT NULL
                THEN
                    swref_owner.swso_sos_ops.clear_temp_tabs;

                    FOR r_le IN c_le
                    LOOP
                        swref_owner.swso_ops.ins_soi(soi_rec_num_in   => r_le.rownum
                            ,soi_su_id_in     => v_su_rec.id
                            ,soi_object_id_in => r_le.id
                            ,soi_so_id_in     => NULL);
                    END LOOP;

                    swref_owner.swso_sos_ops.bulk_apply(content_level_in => swref_owner.swso_sos_ops.get_so_only_content
                        ,action_in        => swref_owner.swieu.get_action_upload
                        ,mode_in          => swref_owner.swieu.get_mode_merge
                        ,ot_id_in         => swref_owner.swot_ops.get_legal_entities_id
                        ,so_removed_out   => v_so_removed
                        ,success_ind_out  => v_success
                        ,mt_rec_out       => v_mt_rec);
                    --
                    IF v_success != swboolean.c_bln_true
                    THEN
                        --
                        swref_owner.swmt_ops.get_message_text(mt_number_in           => v_mt_rec.mt_number
                            ,substitution_values_in => v_mt_rec.subst_vals
                            ,message_text_out       => v_message);
                        raise_application_error(-20001
                                                ,v_message);
                        --
                    END IF;
                    swref_owner.swso_sos_ops.clear_temp_tabs;
                END IF;
            END create_permission_su_ple;
            --------------------------------------------------------------------------------
            PROCEDURE create_permission_sngp
            (
                part_gro_id_in IN swref_owner.groups.id%TYPE
                ,su_id_in       IN swref_owner.system_users.id%TYPE
            ) IS
                CURSOR c_ngp(classification_in swref_owner.named_entity_types.classification%TYPE) IS
                    SELECT ngp.id,net.id net_id,rownum
                    FROM swref_owner.net_gro_permissions ngp
                        ,swref_owner.named_entity_types  net
                    WHERE ngp.gro_id = part_gro_id_in
                        AND net.id = ngp.net_id;

                v_so_removed BOOLEAN;
                v_sngp_id    swref_owner.su_net_gro_permissions.id%TYPE;
                v_success    swboolean.boolean_chr_type;
                v_mt_rec     swref_owner.swmt_ops.mt_rec_type;
                v_message    swtype.sw_long_string;
            BEGIN
                -- process BLK
                FOR r_ngp IN c_ngp('BLK')
                LOOP
                    swref_owner.swsngp.ins(sngp_ngp_id_in => r_ngp.id
                        ,sngp_su_id_in  => su_id_in
                        ,sngp_id_out    => v_sngp_id);
                END LOOP;

                -- process PRO
                swref_owner.swso_sos_ops.clear_temp_tabs;

                FOR r_ngp IN c_ngp('PRO')
                LOOP
                    swref_owner.swso_ops.ins_soi(soi_rec_num_in   => r_ngp.rownum
                        ,soi_su_id_in     => su_id_in
                        ,soi_object_id_in => r_ngp.net_id
                        ,soi_so_id_in     => NULL);
                END LOOP;

                swref_owner.swso_sos_ops.bulk_apply(content_level_in => swref_owner.swso_sos_ops.get_so_only_content
                    ,action_in        => swref_owner.swieu.get_action_upload
                    ,mode_in          => swref_owner.swieu.get_mode_merge
                    ,ot_id_in         => swref_owner.swot_ops.get_products_id
                    ,so_removed_out   => v_so_removed
                    ,success_ind_out  => v_success
                    ,mt_rec_out       => v_mt_rec);
                --
                IF v_success != swboolean.c_bln_true
                THEN
                    --
                    swref_owner.swmt_ops.get_message_text(mt_number_in           => v_mt_rec.mt_number
                        ,substitution_values_in => v_mt_rec.subst_vals
                        ,message_text_out       => v_message);
                    raise_application_error(-20001,v_message);
                    --
                END IF;
                swref_owner.swso_sos_ops.clear_temp_tabs;
            END create_permission_sngp;
            --------------------------------------------------------------------------------
            PROCEDURE create_permission_ig
            (
                gro_id_in  IN swref_owner.groups.id%TYPE
                ,su_id_in   IN swref_owner.system_users.id%TYPE
                ,ugm_id_out OUT swref_owner.user_group_members.id%TYPE
            ) IS
                v_ugm_id_out swref_owner.user_group_members.id%TYPE;
            BEGIN
                swref_owner.swugm.ins(ugm_gro_id_in => gro_id_in
                    ,ugm_su_id_in  => su_id_in
                    ,ugm_id_out    => v_ugm_id_out);
                ugm_id_out := v_ugm_id_out;
            END create_permission_ig;
            --------------------------------------------------------------------------------
            PROCEDURE create_subscription_ig(ugm_id_in IN swref_owner.user_group_members.id%TYPE) IS
                ugmh_id_out swref_owner.user_group_member_history.id%TYPE;
            BEGIN
                swref_owner.swugmh.ins(ugmh_joined_date_time_in => SYSDATE
                    ,ugmh_left_date_time_in   => NULL
                    ,ugmh_ugm_id_in           => ugm_id_in
                    ,ugmh_id_out              => ugmh_id_out);
            END create_subscription_ig;

            --------------------------------------------------------------------------------
            PROCEDURE create_a_user
            (
                 username_in                 IN swref_owner.system_users.username%TYPE
                 ,full_name_in                IN swref_owner.system_users.full_name%TYPE
                 ,fpl_id_in                   IN swref_owner.object_sets.id%TYPE
                 ,num_brokercodes_in          IN NUMBER
                 ,num_books_in                IN NUMBER
                 ,create_default_books_ind_in IN swtype.sw_boolean_type DEFAULT swboolean.c_bln_true
                 ,part_gro_id_in              IN swref_owner.groups.id%TYPE
                 ,ts_name_in                  IN swref_owner.trade_sources.NAME%TYPE
                 ,default_ss_ind_in           IN swtype.sw_boolean_type DEFAULT swboolean.c_bln_false
                 ,hide_name_ind_in            IN swtype.sw_boolean_type DEFAULT swboolean.c_bln_false
                 ,su_id_out                   OUT swref_owner.system_users.id%TYPE
            ) IS
                CURSOR c_int IS
                    SELECT gro.id
                        FROM swref_owner.groups            gro
                            ,swref_owner.group_type_groups gtg
                            ,swref_owner.group_types       gt
                    WHERE gro.gro_id = part_gro_id_in
                        AND gro.id = gtg.gro_id
                        AND gt.id = gtg.gt_id
                        AND gt.short_name = swref_owner.swgt_ops.c_sn_int_group;

                v_spg_id     swref_owner.su_participant_groups.id%TYPE;
                v_ugm_id     swref_owner.user_group_members.id%TYPE;
                v_so_removed BOOLEAN;
                v_sad_rec    swref_owner.su_auth_data%ROWTYPE;
            BEGIN
                swref_owner.swsu.ins(su_username_in                => username_in
                    ,su_full_name_in               => full_name_in
                    ,su_activated_ind_in           => swboolean.c_bln_true
                    ,su_enabled_ind_in             => swboolean.c_bln_true
                    ,su_description_in             => 'Auto-created by SWcommunity - ' ||
                                                to_char(SYSDATE,'DD-MON-YYYY HH24:MI:SS')
                    ,su_auth_data_exp_date_time_in => c_default_password_expiry_date
                    ,su_locked_until_date_time_in  => to_date('01/01/2000','DD/MM/YYYY')
                    ,su_auth_failed_count_in       => 0
                    ,su_trade_input_type_in        => 'PI'
                    ,su_default_ss_user_ind_in     => default_ss_ind_in
                    ,su_hide_name_ind_in           => hide_name_ind_in
                    ,su_id_out                     => su_id_out);

                --su password
                v_sad_rec.su_id                    := su_id_out;
                v_sad_rec.authentication_data_type := 430;
                v_sad_rec.authentication_data      := swref_owner.swsec.pbkdf2_hash(string_in        => swref_owner.swsec.hash(string_in => username_in)
                                                             ,iterations_inout => v_sad_rec.iterations
                                                             ,salt_inout       => v_sad_rec.salt);
                swref_owner.swsad.ins(sad_rec_in => v_sad_rec, id_out => v_sad_rec.id);

                swref_owner.swspg.ins(spg_gro_id_in => part_gro_id_in
                    ,spg_su_id_in  => su_id_out
                    ,spg_id_out    => v_spg_id);
                swref_owner.swugm.ins(ugm_gro_id_in => part_gro_id_in
                    ,ugm_su_id_in  => su_id_out
                    ,ugm_id_out    => v_ugm_id);
                swref_owner.swso_sos_ops.single_su_os_action(su_id_in       => su_id_out
                    ,os_id_in       => fpl_id_in
                    ,ot_id_in       => swref_owner.swot_ops.get_functional_permissions_id
                    ,so_removed_out => v_so_removed);

                FOR sw_l IN 1 .. num_brokercodes_in
                LOOP
                    swref_owner.swgbr_ops.grant_brokercode(grantee_name_in => username_in
                        ,gbr_code_in     => 'BrokerCode' || sw_l);
                END LOOP;

                FOR sw_l IN 1 .. num_books_in
                LOOP
                    swref_owner.swrobot.grant_book_to_user(username_in => username_in
                        ,book_id_in  => 'Book' || sw_l);

                    IF sw_l = 1
                        AND create_default_books_ind_in = swboolean.c_bln_true
                    THEN
                        swref_owner.swsdb_ops.insert_su_by_name_def_books(sdb_su_username_in => username_in
                            ,sdb_book_name_in   => 'Book' || sw_l);
                    END IF;
                END LOOP;

                create_permission_su_ple(username_in    => username_in
                    ,part_gro_id_in => part_gro_id_in);
                create_permission_sngp(su_id_in       => su_id_out
                    ,part_gro_id_in => part_gro_id_in);
                swref_owner.swrobot.grant_ts_to_user(username_in => username_in
                    ,ts_name_in  => ts_name_in);

                BEGIN
                    FOR r_int IN c_int
                    LOOP
                        create_permission_ig(gro_id_in  => r_int.id
                            ,su_id_in   => su_id_out
                            ,ugm_id_out => v_ugm_id);
                        create_subscription_ig(ugm_id_in => v_ugm_id);
                    END LOOP;
                END;
            END create_a_user;
            --------------------------------------------------------------------------------

        BEGIN
            get_common_ids;

            select id into v_gro_id from swref_owner.groups where short_name='{participant}';
            v_username := '{username}';
            v_fullname := '{userlongname}';

            create_a_user(username_in        => v_username
                ,full_name_in       => v_fullname
                ,fpl_id_in          => pv_fpl_tab(c_fpl_trader_1)
                ,num_brokercodes_in => 0
                ,num_books_in       => 0
                ,part_gro_id_in     => v_gro_id
                ,ts_name_in         => 'Voice'
                ,su_id_out          => v_su_id);
            commit;
        END;
        """).format(participant=participant, username=username, userlongname=userlongname)

    @logged()
    def add_netting_instructions(self, xml):
        """
        Enqueue netting instructions
        """
        clob_var = self.cur.var(cx_Oracle.CLOB)
        clob_var.setvalue(0, str(xml))

        self.log.debug(xml)
        sql = ("""declare
                    msg CLOB :=        :msg;
                    message_id_out     RAW(16);
                    queue_name_out     VARCHAR2(100);

                begin
                    swaq_ops.enqueue_post_cl_action_q_in(post_cl_action_in  => msg
                                                        ,message_id_out     => message_id_out
                                                        ,queue_name_out     => queue_name_out);

                    dbms_output.put_line('message_id_out: ' || message_id_out);
                    dbms_output.put_line('queue_name_out: ' || queue_name_out);
                end;""")
        kwargs = {'msg': clob_var}
        self.execute_pl_sql(sql, kwargs)

    @logged()
    def check_netting_queue_error(self, clearingdealid, errortext ):
        """
        Check netting queue for errors
        """
        self.log.debug(clearingdealid)
        sql = """select t.user_data.text_body.large_value
                From interop_link_owner.aq$lch_nett_q_out_table t
                where 1=1
                and t.user_data.text_body.large_value like '%{clearingdealid}%'
                """.format(clearingdealid=clearingdealid)

        self.execute_query(sql)
        resultxml= self.get_single_value_from_db(sql)
        xml=str(resultxml)
        self.log.debug(xml)
        result = errortext in xml
        return result


