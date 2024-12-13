"""
Refactored code from db_ops.py for use within the AutoPython framework
"""

import os
import cx_Oracle
import csv
import re
from auto_logger import AutoLogger, fnInfo
from auto_db import DBConnection
from auto_testbase import assertIsNotNone, delayFor


class DBPermissions(DBConnection):
    def __init__(self, username='SWROBOT', password='SWROBOT', useConnection=None):
        super(DBPermissions, self).__init__(username=username, password=password, useConnection=useConnection)


class PermissionFns(object):
    @fnInfo()
    def __init__(self, parent):
        self.log = AutoLogger().getAutoLogger()
        self.parent = parent
        self.communityFns = getattr(self.parent, 'communityFns', None)
        self.permissionDefaultDelay = 10
        self.permissionFilePath = os.path.join(os.getenv('AUTOPYTHON_TEST_BASEPATH'), 'TestPermissions')
        self.permissionSetScript = os.path.join(self.permissionFilePath, 'Script', 'qtp_permissions.py')
        self.permissionErrors = []
        self.dbConnection = None

    @fnInfo()
    def setupPermissions(self, fileNames, delay):
        assertIsNotNone(os.getenv('SW_UNIT_TEST_DB'))
        if not isinstance(delay, int):
            delay = self.permissionDefaultDelay
        for filename in fileNames:
            filename = os.path.join(self.permissionFilePath, filename)
            self.log.debug('On DB[{0}] running Permission File: {1}'.format(os.getenv('SW_UNIT_TEST_DB'), filename))
            self.executePermissionFile(filename)
        delayFor(int(delay))

    @fnInfo()
    def executePermissionFile(self, filename):
        """
        reads contents of permission filename and executes them
        """
        with DBPermissions() as self.dbConnection:
            with open(filename, 'rb') as f:
                reader = csv.reader(f)
                for row in reader:
                    if not row:
                        continue

                    if row[0].startswith("'"):
                        self.log.debug(row)
                        continue
                    row = self.updatePermissionInfo(row)
                    funcName = row[0]
                    funcArgs = row[1:]
                    try:
                        getattr(self, funcName)(*funcArgs)
                    except AttributeError as e:
                        failMsg = '{0} generated exception {1}'.format(funcName, e)
                        self.log.error(failMsg)
                        self.permissionErrors.append(failMsg)
        self.dbConnection = None

    @fnInfo()
    def updatePermissionInfo(self, line):
        """
        updates community info in a permission command
        """
        moddedList = list()
        for field in line:
            if re.search(r'[%].*[%].*[.]', field):
                field = field.replace('%', '')
                alias = field.split('.')[0]
                funcName = field.split('.')[1]
                try:
                    alias = self.communityFns.GetCommunityCodeFromAlias(alias)
                    field = getattr(self.communityFns, funcName)(alias)
                except AttributeError as e:
                    failMsg = '{0} generated exception {1}'.format(funcName, e)
                    self.log.error(failMsg)
                    self.permissionErrors.append(failMsg)

            moddedList.append(field)
        return moddedList

    @fnInfo()
    def executeStoredProc(self, procName, *args, **kwargs):
        try:
            with DBPermissions(useConnection=self.dbConnection) as db:
                out = db.cursor.callproc(procName, *args, **kwargs)
                return out
        except Exception, e:
            msg = 'PermissionFns.executeStoredProc() reported error: {0}'.format(e.message)
            self.log.error(msg)
            self.permissionErrors.append(msg)

    @fnInfo()
    def executeSQL(self, sql, args, commit=True):
        try:
            with DBPermissions() as db:
                self.log.debug(db.cursor.execute(sql, args))
                if commit:
                    db.cursor.execute('commit')
        except Exception, e:
            msg = 'PermissionFns.executeSQL() reported error: {0}'.format(e.message)
            self.log.error(msg)
            self.permissionErrors.append(msg)

    @fnInfo()
    def _getDBVariable(self, args):
        try:
            with DBPermissions() as db:
                return db.cursor.var(args)
        except Exception, e:
            msg = 'PermissionFns._getDBVariable() reported error: {0}'.format(e.message)
            self.log.error(msg)
            self.permissionErrors.append(msg)

    @fnInfo()
    def _getPkyByUsername(self, userName=None):
        with DBPermissions() as db:
            return db.cursor.callproc('swsu.get_pky_by_username', [userName, ' ' * 256])[1]

    @fnInfo()
    def _getPkyByName(self, partName=None):
        with DBPermissions() as db:
            return db.cursor.callproc('swgro.get_pky_by_name', [partName, ' ' * 256])[1]

    @fnInfo()
    def _getSuForSuId(self, suId):
        with DBPermissions() as db:
            return db.cursor.callproc('SWulh_ops.get_su_for_su_id', [suId] + [' ' * 256] * 8)[7]

    # Participant Section
    @fnInfo()
    def ActivateParticipant(self, partName):
        """
        #TODO: Fix function
        """
        v = self._getDBVariable(cx_Oracle.NUMBER)
        gro_id = self.executeStoredProc('SWREF_OWNER.swgro.get_pky_by_name', (partName, ' ' * 256))[1]
        self.executeStoredProc('swref_owner.swgro.set_activated_ind', ())
        self.executeStoredProc('swref_owner.swgro.upd', (gro_id), {'gro_activated_ind_in': 'T', 'gro_rowcount_out': v})

    @fnInfo()
    def SetPartAttribute(self, partName, attrName, attrValue):
        self.executeStoredProc('swref_owner.swrobot.set_attr', (partName, attrName, attrValue))

    @fnInfo()
    def SetParticipantAttribute(self, userName, attrName, attrValue):
        su_id = self._getPkyByUsername(userName)
        su_gro_id = self._getSuForSuId(su_id)
        self.executeStoredProc('SWAPP_owner.swsgav_ops.set_any_attr', (attrName, su_gro_id, attrValue, su_id))

    @fnInfo()
    def GrantProductToPart(self, partName, product):
        self.executeStoredProc('SWREF_OWNER.swrobot.grant_product_to_part', (partName, product))

    @fnInfo()
    def RevokeProductFromPart(self, partName, product):
        self.executeStoredProc('SWREF_OWNER.swrobot.revoke_product_from_part', (partName, product))

    @fnInfo()
    def GrantDataSource(self, partName, dataSource):
        self.executeStoredProc('SWREF_OWNER.swrobot.grant_res_to_part', (partName, dataSource))

    @fnInfo()
    def RevokeDataSource(self, partName, dataSource):
        self.executeStoredProc('swref_owner.swrobot.revoke_res_from_part', (partName, dataSource))

    @fnInfo()
    def GrantTradeSourceToPart(self, partName, tradeSource):
        self.executeStoredProc('swref_owner.swrobot.grant_ts_to_part', (partName, tradeSource))

    @fnInfo()
    def RevokeTradeSourceFromPart(self, partName, tradeSource):
        self.executeStoredProc('SWREF_OWNER.swrobot.revoke_ts_from_part', (partName, tradeSource))

    # User Section
    @fnInfo()
    def GrantProductsToUser(self, userName, product):
        self.executeStoredProc('swref_owner.swrobot.grant_product_to_user', (userName, product))

    @fnInfo()
    def RevokeProductFromUser(self, userName, product):
        self.executeStoredProc('swref_owner.swrobot.revoke_product_from_user', (userName, product))

    @fnInfo()
    def GrantTradeSourceToUser(self, userName, tradeSource):
        self.executeStoredProc('swref_owner.swrobot.grant_ts_to_user', (userName, tradeSource))

    @fnInfo()
    def RevokeTradeSourceFromUser(self, userName, tradeSource):
        self.executeStoredProc('SWREF_OWNER.swrobot.revoke_ts_from_user', (userName, tradeSource))

    @fnInfo()
    def GrantPermissions(self, userName, permission):
        self.executeStoredProc('SWREF_OWNER.swrobot.grant_fpt_to_user', (userName, permission))

    @fnInfo()
    def RevokePermissions(self, userName, permission):
        self.executeStoredProc('SWREF_OWNER.swrobot.revoke_fpt_from_user', (userName, permission))

    @fnInfo()
    def GrantPermissionsLists(self, userName, permissionsList):
        self.executeStoredProc('SWREF_OWNER.swrobot.grant_fpt_list_to_user', (userName, permissionsList))

    @fnInfo()
    def RevokePermissionsLists(self, userName, permissionsList):
        self.executeStoredProc('SWREF_OWNER.swrobot.revoke_fpt_list_from_user', (userName, permissionsList))

    @fnInfo()
    def ActivateUsers(self, userName):
        self.executeSQL('begin SWREF_OWNER.SWsu_ops.activate_user(su_username_in => :name); end;',
                        {'name': str(userName)})

    @fnInfo()
    def UserExists(self, userName):
        return bool(self._getPkyByUsername(userName))

    @fnInfo()
    def SetUserAttribute(self, userName, attrName, attrValue):
        su_id = self._getPkyByUsername(userName)
        self.executeStoredProc('SWREF_owner.swsgav_ops.set_user_attr', (su_id, attrName, attrValue, 'T', ' ' * 256))

    @fnInfo()
    def SetUserAttr(self, userName, attrName, attrValue):
        self.SetUserAttribute(userName, attrName, attrValue)

    @fnInfo()
    def MakeUserAI(self, userName):
        sql = ("""begin
                      swsu.set_trade_input_type();
                      swsu.upd(su_id_in => :su_id_in,
                         su_trade_input_type_in => :su_trade_input_type_in,
                         su_rowcount_out => :su_rowcount_out);
                  end;""")
        id_ = self._getPkyByUsername(userName)
        rowcount = self._getDBVariable(cx_Oracle.NUMBER)
        kwargs = {'su_id_in': id_,
                  'su_trade_input_type_in': 'AI',
                  'su_rowcount_out': rowcount}
        self.executeSQL(sql, kwargs)

    @fnInfo()
    def MakeUserPI(self, userName):
        sql = ("""begin
                      swsu.set_trade_input_type();
                      swsu.upd(su_id_in => :su_id_in,
                         su_trade_input_type_in => :su_trade_input_type_in,
                         su_rowcount_out => :su_rowcount_out);
                  end;""")
        id_ = self._getPkyByUsername(userName)
        rowcount = self._getDBVariable(cx_Oracle.NUMBER)
        kwargs = {'su_id_in': id_,
                  'su_trade_input_type_in': 'PI',
                  'su_rowcount_out': rowcount}
        self.executeSQL(sql, kwargs)

    @fnInfo()
    def SetUsersTradeInputType(self, userName, tradeInputType):
        self.executeStoredProc('SWREF_OWNER.swrobot.set_su_trade_input_type', (userName, tradeInputType))

    # Legal Entity Section
    @fnInfo()
    def Grant2WayLEPermissions(self, granteeBic, grantorBic):
        self.executeStoredProc('SWggp_ops.grant_2wayle_permission', (granteeBic, grantorBic))
        self.executeStoredProc('SWggp_ops.grant_2wayle_permission', (grantorBic, granteeBic))

    @fnInfo()
    def Revoke2WayLEPermissions(self, granteeBic, grantorBic):
        self.executeStoredProc('SWggp_ops.delete_2wayle_permission', (granteeBic, grantorBic))
        self.executeStoredProc('SWggp_ops.delete_2wayle_permission', (grantorBic, granteeBic))

    @fnInfo()
    def ChangeLESubType(self, leName, subType):
        self.executeStoredProc('SWgstg_ops.change_group_sub_type_groups', (leName, subType))

    @fnInfo()
    def SetMasterConfirmationDate(self, grantorBic, granteeBic, mcaName, product, mcaDate, mddtName='',
                                  detailName='', hasCorpActionInd='F', calcAgent='', jcaType='',
                                  passiveCutOff='', passivePartyBIC='', soleAgentBIC='', contractualDefs=''):
        if 'Equity Share Swap' in product:
            hasCorpActionInd = 'T'
        self.executeStoredProc('SWREF_OWNER.swrobot.set_master_confirmation_date', (grantorBic, granteeBic,
                                                                                    mcaName, product, mcaDate,
                                                                                    mddtName, detailName,
                                                                                    hasCorpActionInd, calcAgent,
                                                                                    jcaType, passiveCutOff,
                                                                                    passivePartyBIC, soleAgentBIC,
                                                                                    contractualDefs))

    @fnInfo()
    def ClearMasterConfirmationDates(self, partName):
        # TODO: # Check in sqlDev about this proc as to why its not working
        self.executeStoredProc('SWREF_OWNER.swrobot.clear_master_conf_dates', (partName))

    @fnInfo()
    def SetLEAttribute(self, leName, attrName, attrValue):
        self.executeStoredProc('SWREF_owner.swrobot.set_le_attribute', (leName, attrName, attrValue))

    @fnInfo()
    def GrantLE(self, leName, userName):
        self.executeStoredProc('SWREF_OWNER.SWgro_ops.grant_LE', (leName, userName))

    @fnInfo()
    def RevokeLE(self, leName, userName):
        self.executeStoredProc('SWREF_OWNER.SWgro_ops.revoke_LE', (leName, userName))

    # Interest Group Section
    @fnInfo()
    def CreateIG(self, partName, igName, igShortName):
        self.executeStoredProc('SWREF_OWNER.SWig_ops.create_interest_group', (partName, igName, igShortName))

    @fnInfo()
    def GrantIG(self, igName, userName):
        self.executeStoredProc('SWREF_OWNER.SWig_ops.grant_ig', (igName, userName))

    @fnInfo()
    def RevokeIG(self, userName, igName):
        self.executeStoredProc('SWAPP_OWNER.SWIG_OPS.revoke_ig', (igName, userName))

    @fnInfo()
    def SubscribeIG(self, igName, userName):
        self.executeStoredProc('SWREF_OWNER.SWig_ops.subscribe_user_ig', (igName, userName))

    @fnInfo()
    def UnsubscribeIG(self, userName, igName):
        self.executeStoredProc('SWAPP_OWNER.SWIG_OPS.unsubscribe_user_ig', (igName, userName))

    @fnInfo()
    def EnableGroups(self, group):
        self.executeSQL('begin SWREF_OWNER.SWgro_ops.enable_group(group_name_in => :name); end;', {'name': str(group)})

    @fnInfo()
    def GrantLEToIGByProd(self, leName, product, igName):
        sql = ("""begin
                      SWggp_ops.grant_int_authorisation(
                          grantor_le_shortname_in => :leshortname,
                          net_name_in => :dbproductname,
                          grantee_int_shortname_in => :igshortname);
                  end;""")
        kwargs = {'leshortname': leName,
                  'dbproductname': product,
                  'igshortname': igName}
        self.executeSQL(sql, kwargs)

    @fnInfo()
    def SetIGTradeInputType(self, igName, tradeInputType):
        self.executeStoredProc('SWREF_OWNER.SWig_ops.set_ig_trade_input_type', (igName, tradeInputType))

    # Book Section
    @fnInfo()
    def AddBookToPartcpt(self, partName, bookName):
        with DBPermissions() as db:
            id_ = self._getPkyByName(partName)
            sql = ("""begin
                          swgb.ins(gb_book_id_in => :bookname,
                              gb_gro_id_in => :id,
                              gb_in_use_ind_in => swboolean.c_bln_true,
                              gb_id_out => :out_id);
                      end;""")
            id_out = db.cursor.var(cx_Oracle.STRING)
            kwargs = {'bookname': bookName,
                      'id': id_,
                      'out_id': id_out}
            self.log.debug(db.cursor.execute(sql, kwargs))

    @fnInfo()
    def GrantBooks(self, userName, bookName):
        self.executeStoredProc('swref_owner.swrobot.grant_book_to_user', (userName, bookName))

    @fnInfo()
    def AddUsersDefaultBooks(self, userName, bookName):
        self.executeStoredProc('swref_owner.swsdb_ops.insert_su_by_name_def_books', (userName, bookName))

    @fnInfo()
    def RevokeBooks(self, userName, bookName):
        self.executeStoredProc('SWREF_OWNER.SWrobot.revoke_book_from_user', (userName, bookName))

    # Broker Code Section
    @fnInfo()
    def GrantBrokerCodeToLE(self, partName, brokerCode, leName):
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
                END;""".format(brokerCode, leName, partName)
        self.executeSQL(sql, {})

    @fnInfo()
    def GrantBrokercode(self, userName, brokerCode):
        self.executeStoredProc('SWREF_OWNER.swgbr_ops.grant_brokercode', (userName, brokerCode))

    @fnInfo()
    def RevokeBrokercode(self, userName, brokerCode):
        self.executeStoredProc('SWREF_OWNER.swgbr_ops.revoke_brokercode', (userName, brokerCode))

    # Reporting Configuration Section
    @fnInfo()
    def SetReportingClassification(self, leBIC, regimeName, productName, classification, effectiveDate, clearingExempt,
                                   affiliateInd, foreignBranch, guaranteedInd, substCompliance, clearingCategory):
        """
        Sets the data in the Reporting Classifications tab within Reporting Configuration
        """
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
        kwargs = {'bic':              leBIC,
                  'regimename':       regimeName,
                  'productname':      productName,
                  'classification':   classification,
                  'effectivedate':    effectiveDate,
                  'clearingexempt':   clearingExempt,
                  'affiliateind':     affiliateInd,
                  'foreignbranch':    foreignBranch,
                  'guaranteedind':    guaranteedInd,
                  'substcompliance':  substCompliance,
                  'clearingcategory': clearingCategory}
        self.executeSQL(sql, kwargs)

    @fnInfo()
    def RemoveReportingClassification(self, leBIC, regimeName, productName):
        """
        Removes the data in the Reporting Classifications tab within Reporting Configuration
        """
        sql = ("""begin
                      SWREF_OWNER.SWROBOT.remove_rpt_classification(
                          gro_bic_in => :bic,
                          rgr_name_in => :regimename,
                          pg_name_in => :productname);
                  end;""")
        kwargs = {'bic': leBIC,
                  'regimename': regimeName,
                  'productname': productName}
        self.executeSQL(sql, kwargs)

    @fnInfo()
    def SetLEIdentifier(self, leBIC, leiIssuer, leIdentifier, leiType=''):
        """
        Sets the data in the LE Identifiers tab within Reporting Configuration
        """
        sql = ("""begin
                      SWREF_OWNER.SWROBOT.set_le_identifier(
                          gro_bic_in => :bic,
                          lei_issuer_in => :leiissuer,
                          le_identifier_in => :leidentifier,
                          lei_type_name_in => :leitype);
                  end;""")
        kwargs = {'bic': leBIC,
                  'leiissuer': leiIssuer,
                  'leidentifier': leIdentifier,
                  'leitype': leiType}
        self.executeSQL(sql, kwargs)

    @fnInfo()
    def RemoveLEIdentifier(self, leBIC, leiIssuer):
        """
        Removes the data in the LE Identifiers tab within Reporting Configuration
        """
        sql = ("""begin
                      SWREF_OWNER.SWROBOT.remove_le_identifier(
                          gro_bic_in => :bic,
                          lei_issuer_in => :leiissuer);
                  end;""")
        kwargs = {'bic': leBIC,
                  'leiissuer': leiIssuer}
        self.executeSQL(sql, kwargs)

    @fnInfo()
    def SetLECountry(self, leBIC, countryCode):
        """
        Sets the data in the Countries tab within Reporting Configuration
        """
        sql = ("""begin
                      SWREF_OWNER.SWROBOT.set_le_country(
                          gro_bic_in => :bic,
                          cou_code_in => :countrycode);
                  end;""")
        kwargs = {'bic': leBIC,
                  'countrycode': countryCode}
        self.executeSQL(sql, kwargs)

    @fnInfo()
    def RemoveLECountry(self, leBIC, countryCode):
        """
        Removes the data in the Countries tab within Reporting Configuration
        """
        sql = ("""begin
                      SWREF_OWNER.SWROBOT.remove_le_country(
                          gro_bic_in => :bic,
                          cou_code_in => :countrycode);
                  end;""")
        kwargs = {'bic': leBIC,
                  'countrycode': countryCode}
        self.executeSQL(sql, kwargs)

    @fnInfo()
    def SetLERepRegimePrefs(self, leBIC, regime, corpSector, eeaMember, address1, address2, address3, address4,
                            address5, address6):
        """
        Sets the data in the Regime tab for a LE pair within Reporting Configuration
        """
        sql = ("""begin
                      SWREF_OWNER.SWROBOT.set_report_regime_preferences(
                          gro_bic_in => :bic,
                          rgr_name_in => :regime,
                          corporate_sector_in => :corp_sector,
                          eea_member_ind_in => :eea_member,
                          domicile_addr_line1_in => :address1,
                          domicile_addr_line2_in => :address2,
                          domicile_city_in => :address3,
                          domicile_state_in => :address4,
                          domicile_postal_code_in => :address5,
                          domicile_cou_code_in => :address6);
                  end;""")
        kwargs = {'bic': leBIC,
                  'regime': regime,
                  'corp_sector': corpSector,
                  'eea_member': eeaMember,
                  'address1': address1,
                  'address2': address2,
                  'address3': address3,
                  'address4': address4,
                  'address5': address5,
                  'address6': address6}
        self.executeSQL(sql, kwargs)

    @fnInfo()
    def RemoveLERepRegimePrefs(self, leBIC, regime):
        """
        Removes the data in the Regime tab for a LE pair within Reporting Configuration
        """
        sql = ("""begin
                      SWREF_OWNER.SWROBOT.remove_rpt_regime_preferences(
                          gro_bic_in => :bic,
                          rgr_name_in => :regime);
                  end;""")
        kwargs = {'bic': leBIC,
                  'regime': regime}
        self.executeSQL(sql, kwargs)

    # Reporting Preferences Section
    @fnInfo()
    def SetReportProductPreference(self, leBIC, regimeName, productGroup, generateUSI, maskLEI, determineJurisdiction,
                                   reportingExclude, mandatoryClearing, reportingRequired, omitCpty,
                                   defaultDestination):
        """
        Sets the data in the Product Group Preferences tab within Reporting Preferences
        """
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
        kwargs = {'bic': leBIC,
                  'regimename': regimeName,
                  'productgroup': productGroup,
                  'generateUSI': generateUSI,
                  'maskLEI': maskLEI,
                  'determineJuris': determineJurisdiction,
                  'reportingExclude': reportingExclude,
                  'mandClearing': mandatoryClearing,
                  'reportingRequired': reportingRequired,
                  'omitcpty': omitCpty,
                  'defaultdestination': defaultDestination}
        self.executeSQL(sql, kwargs)

    @fnInfo()
    def RemoveReportProductPreference(self, leBIC, regimeName, productGroup):
        """
        Removes the data in the Product Group Preferences tab within Reporting Preferences
        """
        sql = ("""begin
                      SWREF_OWNER.SWROBOT.remove_report_pg_preference(
                          gro_bic_in => :bic,
                          rgr_name_in => :regimename,
                          pg_name_in => :productgroup);
                  end;""")
        kwargs = {'bic': leBIC,
                  'regimename': regimeName,
                  'productgroup': productGroup}
        self.executeSQL(sql, kwargs)

    @fnInfo()
    def SetReportTypePreference(self, leBIC, regimeName, productGroup, reportType, templateType, tradeType,
                                agreementType, earlyBrokerSubmit, earlyCptySubmit, submitUnverified):
        """
        Sets the data in the Report Type Preferences tab within Reporting Preferences
        """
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
        kwargs = {'bic': leBIC,
                  'regimename': regimeName,
                  'productgroup': productGroup,
                  'reportType': reportType,
                  'templateType': templateType,
                  'tradeType': tradeType,
                  'agreementType': agreementType,
                  'earlyBrkSubmit': earlyBrokerSubmit,
                  'earlyCptySubmit': earlyCptySubmit,
                  'submitUnverified': submitUnverified}
        self.executeSQL(sql, kwargs)

    @fnInfo()
    def RemoveReportTypePreference(self, leBIC, regimeName, productGroup, reportType, templateType, tradeType):
        """
        Removes the data in the Report Type Preferences tab within Reporting Preferences
        """
        sql = ("""begin
                      SWREF_OWNER.SWROBOT.remove_report_type_preference(
                          gro_bic_in => :bic,
                          rgr_name_in => :regimename,
                          pg_name_in => :productgroup,
                          report_type_in => :reportType,
                          template_type_in => :templateType,
                          trade_type_in => :tradeType);
                  end;""")
        kwargs = {'bic': leBIC,
                  'regimename': regimeName,
                  'productgroup': productGroup,
                  'reportType': reportType,
                  'templateType': templateType,
                  'tradeType': tradeType}
        self.executeSQL(sql, kwargs)

    @fnInfo()
    def SetReportETPreference(self, leBIC, productGroup, entityType, p43Jurisdiction, p45Jurisdiction):
        """
        Sets the data in the Entity Type Preferences tab within Reporting Preferences
        """
        sql = ("""begin
                      SWREF_OWNER.SWROBOT.set_report_et_preference(
                          gro_bic_in => :bic,
                          pg_name_in => :productgroup,
                          entity_type_in => :entityType,
                          p43_in_juris_in => :p43juris,
                          p45_in_juris_in => :p45juris);
                  end;""")
        kwargs = {'bic': leBIC,
                  'productgroup': productGroup,
                  'entityType': entityType,
                  'p43juris': p43Jurisdiction,
                  'p45juris': p45Jurisdiction}
        self.executeSQL(sql, kwargs)

    @fnInfo()
    def RemoveReportETPreference(self, leBIC, productGroup, entityType):
        """
        Removes the data in the Entity Type Preferences tab within Reporting Preferences
        """
        sql = ("""begin
                      SWREF_OWNER.SWROBOT.remove_report_et_preference(
                          gro_bic_in => :bic,
                          pg_name_in => :productgroup,
                          entity_type_in => :entityType);
                  end;""")
        kwargs = {'bic': leBIC,
                  'productgroup': productGroup,
                  'entityType': entityType}
        self.executeSQL(sql, kwargs)

    # LE-LE Reporting Agreements Section
    @fnInfo()
    def SetLELEReportAgree(self, bicA, bicB, regimeName, productGroup, rcpOverride, rcpTieBreak, maskLei, sspRcp,
                           sspFullDelegation, seedSsp, collatPortId, masterAgmtType, masterAgmVers, masterAgmDate):
        """
        Sets the data in the Regime/Asset Class tab for a LE pair within LE-LE Reporting Agreements
        """
        sql = ("""begin
                      SWREF_OWNER.SWROBOT.set_le_le_report_agree(
                          gro_a_bic_in => :bicA,
                          gro_b_bic_in => :bicB,
                          rgr_name_in => :regimename,
                          pg_name_in => :productgroup,
                          rcp_override_in => :rcpoverride,
                          rcp_tie_break_in => :rcptiebreak,
                          mask_le_ind_in => :masklei,
                          ssp_rcp_ind_in => :ssprcp,
                          ssp_full_deleg_ind_in => :sspfulldeleg,
                          seed_for_ssp_ind_in => :seedssp,
                          collateral_pf_id_in => :collatportid,
                          master_agmt_type_in => :masteragmttype,
                          master_agmt_version_in => :masteragmvers,
                          master_agmt_date_in => :masteragmdate);
                  end;""")
        kwargs = {'bicA': bicA,
                  'bicB': bicB,
                  'regimename': regimeName,
                  'productgroup': productGroup,
                  'rcpoverride': rcpOverride,
                  'rcptiebreak': rcpTieBreak,
                  'masklei': maskLei,
                  'ssprcp': sspRcp,
                  'sspfulldeleg': sspFullDelegation,
                  'seedssp': seedSsp,
                  'collatportid': collatPortId,
                  'masteragmttype': masterAgmtType,
                  'masteragmvers': masterAgmVers,
                  'masteragmdate': masterAgmDate}
        self.executeSQL(sql, kwargs)

    @fnInfo()
    def RemoveLELEReportAgree(self, bicA, bicB, regimeName, productGroup):
        """
        Removes the data in the Regime/Asset Class tab for a LE pair within LE-LE Reporting Agreements
        """
        sql = ("""begin
                      SWREF_OWNER.SWROBOT.remove_le_le_report_agree(
                          gro_a_bic_in => :bicA,
                          gro_b_bic_in => :bicB,
                          rgr_name_in => :regimename,
                          pg_name_in => :productgroup);
                  end;""")
        kwargs = {'bicA': bicA,
                  'bicB': bicB,
                  'regimename': regimeName,
                  'productgroup': productGroup}
        self.executeSQL(sql, kwargs)

    @fnInfo()
    def SetLELECollateral(self, bicA, bicB, productGroup, collateral):
        """
        Sets the data in the Asset Class tab for a LE pair within LE-LE Reporting Agreements
        """
        sql = ("""begin
                      SWREF_OWNER.SWROBOT.set_le_le_collateral(
                          gro_a_bic_in => :bicA,
                          gro_b_bic_in => :bicB,
                          pg_name_in => :productgroup,
                          collateralisation_code_in  => :collateral);
                  end;""")
        kwargs = {'bicA': bicA,
                  'bicB': bicB,
                  'productgroup': productGroup,
                  'collateral': collateral}
        self.executeSQL(sql, kwargs)

    @fnInfo()
    def RemoveLELECollateral(self, bicA, bicB, productGroup, collateral):
        """
        Removes the data in the Asset Class tab for a LE pair within LE-LE Reporting Agreements
        """
        sql = ("""begin
                      SWREF_OWNER.SWROBOT.remove_le_le_collateral(
                          gro_a_bic_in => :bicA,
                          gro_b_bic_in => :bicB,
                          pg_name_in => :productgroup,
                          collateralisation_code_in  => :collateral);
                  end;""")
        kwargs = {'bicA': bicA,
                  'bicB': bicB,
                  'productgroup': productGroup,
                  'collateral': collateral}
        self.executeSQL(sql, kwargs)

    # LE-LE Reporting Agreements Section
    @fnInfo()
    def SetLELEReportAddRule(self, bicA, bicB, regimeName, regulatorName, ruleName, value):
        """
        Sets the data in the Single Regime tab for a LE pair within LE-LE Additional Reporting Rules
        """
        sql = ("""begin
                      SWREF_OWNER.SWROBOT.set_le_le_report_add_rule(
                          gro_a_bic_in => :bicA,
                          gro_b_bic_in => :bicB,
                          rgr_name_in => :regimename,
                          reg_name_in => :regulatorname,
                          rule_name_in => :rulename,
                          value_in => :value);
                  end;""")
        kwargs = {'bicA': bicA,
                  'bicB': bicB,
                  'regimename': regimeName,
                  'regulatorname': regulatorName,
                  'rulename': ruleName,
                  'value': value}
        self.executeSQL(sql, kwargs)

    @fnInfo()
    def RemoveLELEReportAddRule(self, bicA, bicB, regimeName, regulatorName, ruleName):
        """
        Removes the data in the Single Regime tab for a LE pair within LE-LE Additional Reporting Rules
        """
        sql = ("""begin
                      SWREF_OWNER.SWROBOT.remove_le_le_report_add_rule(
                          gro_a_bic_in => :bicA,
                          gro_b_bic_in => :bicB,
                          rgr_name_in => :regimename,
                          reg_name_in => :regulatorname,
                          rule_name_in => :rulename);
                  end;""")
        kwargs = {'bicA': bicA,
                  'bicB': bicB,
                  'regimename': regimeName,
                  'regulatorname': regulatorName,
                  'rulename': ruleName}
        self.executeSQL(sql, kwargs)

    # Canada Additional Section
    def SetReportingLocations(self, bic, regimeName, product, location):
        """
        """
        sql = ("""begin
                      SWREF_OWNER.SWROBOT.set_report_pg_location(
                          gro_bic_in => :bic,
                          rgr_name_in  => :regimeName,
                          pg_name_in => :product,
                          rl_name_in  => :location);
                  end;""")
        kwargs = {'bic': bic,
                  'regimeName': regimeName,
                  'product': product,
                  'location': location}
        self.executeSQL(sql, kwargs)

    def RemoveReportingLocations(self, bic, regimeName, product, location=None):
        if not location:
            location = ['Quebec', 'Ontario', 'Manitoba']
        for loc in location:
            sql = ("""begin
                          SWREF_OWNER.SWROBOT.remove_report_pg_location(
                              gro_bic_in => :bic,
                              rgr_name_in  => :regimeName,
                              pg_name_in => :product,
                              rl_name_in => :loc);
                      end;""")
            kwargs = {'bic': bic,
                      'regime': regimeName,
                      'product': product,
                      'loc': loc}
            self.executeSQL(sql, kwargs)

    # Clearing Section
    @fnInfo()
    def AddCHProductSupport(self, chBIC, product):
        """
        """
        sql = ("""begin
                      SWREF_OWNER.SWROBOT.add_ch_product_support(
                          gro_bic_in => :bic_ch,
                          net_name_in  => :product);
                  end;""")
        kwargs = {'bic_ch': chBIC,
                  'product': product}
        self.executeSQL(sql, kwargs)

    @fnInfo()
    def GrantClearingHouseProduct(self, chBIC, product):
        """
        Deprecated
        """
        self.AddCHProductSupport(chBIC, product)

    @fnInfo()
    def GrantClearingHouseMembership(self, chBIC, leBIC):
        """
        Sets the data in the Clearing Houses tab within Maintain Clearing House Membership
        """
        self.executeStoredProc('SWREF_OWNER.swrobot.add_ch_membership', (leBIC, chBIC))

    @fnInfo()
    def AddCHMembership(self, leBIC, chBIC):
        """
        Duplicate of GrantClearingHouseMembership()
        """
        self.GrantClearingHouseMembership(leBIC, chBIC)

    @fnInfo()
    def RevokeClearingHouseMembership(self, chBIC, leBIC):
        """
        Removes the data in the Clearing Houses tab within Maintain Clearing House Membership
        """
        self.executeStoredProc('SWREF_OWNER.swrobot.remove_ch_membership', (leBIC, chBIC))

    @fnInfo()
    def SetDefaultClearingHouse(self, fromBIC, toBIC, product, chBIC, default='T'):
        """
        Sets the data in the Clearing Houses tab within Default/Permitted Clearing Houses (Clearing Houses)
        """
        sql = ("""begin
                      SWREF_OWNER.swrobot.add_product_clearing_house(
                          from_gro_bic_in => :frombic,
                          to_gro_bic_in => :tobic,
                          net_name_in => :product,
                          ch_gro_bic_in => :CHbic,
                          default_ind_in => :default);
                  end;""")
        kwargs = {'frombic': fromBIC,
                  'tobic': toBIC,
                  'product': product,
                  'CHbic': chBIC,
                  'default': default}
        self.executeSQL(sql, kwargs)

    @fnInfo()
    def AddProductClearingHouse(self, fromBIC, toBIC, netName, chBIC, default='T'):
        """
        Duplicate of SetDefaultClearingHouse
        """
        self.SetDefaultClearingHouse(fromBIC, toBIC, netName, chBIC, default)

    @fnInfo()
    def RevokeDefaultClearingHouse(self, fromBIC, toBIC, product, chBIC):
        """
        Removes the data in the Clearing Houses tab within Default/Permitted Clearing Houses (Clearing Houses)
        """
        sql = ("""begin
                      SWREF_OWNER.swrobot.remove_product_clearing_house(
                          from_gro_bic_in => :frombic,
                          to_gro_bic_in => :tobic,
                          net_name_in => :product,
                          ch_gro_bic_in => :CHbic);
                  end;""")
        kwargs = {'frombic': fromBIC,
                  'tobic': toBIC,
                  'product': product,
                  'CHbic': chBIC}
        self.executeSQL(sql, kwargs)

    @fnInfo()
    def AddClearingBrokerMapping(self, leBIC, cbBIC, chBIC, default='T'):
        """
        Sets the data in the Clearing Broker Mapping tab within Clearing Broker Mapping
        """
        sql = ("""begin
                      SWREF_OWNER.SWROBOT.add_clearing_broker_mapping(
                          le_bic_in => :bic_le,
                          cb_bic_in  => :bic_cb,
                          ch_bic_in  => :bic_ch,
                          default_ind_in  => :default);
                  end;""")
        kwargs = {'bic_le': leBIC,
                  'bic_cb': cbBIC,
                  'bic_ch': chBIC,
                  'default': default}
        self.executeSQL(sql, kwargs)

    @fnInfo()
    def RemoveClearingBrokerMapping(self, leBIC, cbBIC, chBIC):
        """
        Removes the data in the Clearing Broker Mapping tab within Clearing Broker Mapping
        """
        sql = ("""begin
                      SWREF_OWNER.SWROBOT.del_clearing_broker_mapping(
                          le_bic_in => :bic_le,
                          cb_bic_in  => :bic_cb,
                          ch_bic_in  => :bic_ch);
                  end;""")
        kwargs = {'bic_le': leBIC,
                  'bic_cb': cbBIC,
                  'bic_ch': chBIC}
        self.executeSQL(sql, kwargs)
