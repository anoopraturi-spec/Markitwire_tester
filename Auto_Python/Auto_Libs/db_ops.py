"""Functions implementing DB operations
(Python port of db_ops20.sbl from Ian)

! NOTICE ! Don't trust these functions as safe for providing input data
           from users - probably cx_Oracle's cursor.execute should escape
           arguments properly, but I'm not sure about it
           """

import logging
from uuid import uuid4

import cx_Oracle, sys

DEFAULT_DATABASE_NAME='dev_d'

database = None

log = logging.getLogger('db_ops')

def change_db(dbname, username='SWROBOT', password=None):
    if password is None: password = username
    global database
    if database:
        database.close()
    database = cx_Oracle.connect('%s/%s@'%(username,password)+dbname)

change_db(DEFAULT_DATABASE_NAME)

def ParticipantSQL(gst, prefix, partcount, kwargs_out):
    uuid = str(uuid4()).replace('-','_')
    for k, a in {'gst': gst,
                 'prefix': prefix,
                 'partcount': partcount}.iteritems():
        kwargs_out[k+uuid] = a
    return ("SWREF_OWNER.swcommunity.ins("
                "gst_in => :gstUUID,"
                "gst_prefix_in => :prefixUUID,"
                "gst_name_in => '',"
                "gst_suffix_in => '',"
                "gst_shortname_in => '',"
                "num_gst_in => :partcountUUID,"
                "num_le_in => 5,"
                "num_int_in => 5,"
                "num_dealsink_in => 5,"
                "num_dealerapi_in => 5,"
                "num_reroapi_in => 5,"
                "num_tracker_in => 5,"
                "num_trader1_in => 5,"
                "num_trader2_in => 5,"
                "num_viewer_in => 5,"
                "num_brokerapi_in => 5,"
                "num_brokergui_in => 5,"
                "num_eu_trader_in => 5,"
                "num_eu_viewer_in => 5,"
                "num_eu_administrator_in => 5,"
                "num_eu_admin_auth_only_in => 5,"
                "num_ss_user_in => 1,"
                "num_ss_viewer_in => 1,"
                "num_clearinghouse_users_in => 2,"
                "num_books_in => 5,"
                "num_brokercodes_in => 5,"
                "result_out => result_out);").replace('UUID', uuid)

def CreateCommunity(prefix):
    log.debug('Creating community %s', prefix)
    kwargs = {}
    sql = ("declare "
           "result_out NUMBER;"
           "begin " + \
           ''.join(ParticipantSQL(gst, prefix, partcount, kwargs) for (gst, partcount) in (
                 ("bank", 5),
                 ("broker", 5),
                 ("enduser", 5),
                 ("dataprovider", 5),
                 ("singlesided", 5), #26
                 # See bug 8401 - clearing houses are sort of global and not part of communities
                 ("clearinghouse", 2))) + \
           ' end;')
    cursor = database.cursor()
    print '^^'*20
    print sql
    cursor.execute(sql, **kwargs)

def CreateSimpleCommunity(prefix, gst, usertypes, num_gst=1, num_le=1, num_books=1, num_igs=1):
    log.debug('Creating simple community num_gst=%s %s %s %s', num_gst, prefix, gst, usertypes)
    sql = ("declare "
           "result_out NUMBER;"
           "begin "
           "SWREF_OWNER.swcommunity.ins("
               "gst_in => :gst,"
               "gst_prefix_in => :prefix,"
               "gst_name_in => '',"
               "gst_suffix_in => '',"
               "gst_shortname_in => '',"
               "num_gst_in => %(num_gst)d,"
               "num_le_in => %(num_le)d,"
               "num_int_in => %(num_igs)d,"
               "num_books_in => %(num_books)d,"
               "num_brokercodes_in => 2,"
               "%(usertypes)s, "
               "result_out => result_out); "
           "end;") % {'usertypes': ', '.join('num_%s_in => %d' % (t, n) for t, n in usertypes.iteritems()),
                      'num_gst': num_gst, 'num_le': num_le, 'num_books': num_books, 'num_igs': num_igs}
    cursor = database.cursor()
    try:
        cursor.execute(sql, {'gst': gst, 'prefix': prefix})
    except cx_Oracle.DatabaseError, e:
        if e.args[0].code == 20002:
            log.debug('Simple community %s %s %s already exists', prefix, gst, usertypes)
        else:
            raise e


def DeleteCommunity(participant_name):
    log.debug('Delete community %s', participant_name)
    cursor = database.cursor()
    cursor.callproc('SWAPP_Owner.swcommunity.del', [participant_name])
    cursor.callproc('SWREF_Owner.swcommunity.del', [participant_name])


def MakeUserAI(username):
    cursor = database.cursor()
    id = cursor.callproc('swsu.get_pky_by_username', [username, ' '*256])[1]
    log.debug('MakeUserAI %s (id=%s)', username, id)
    sql = ('begin '
           'swsu.set_trade_input_type();'
           'swsu.upd(su_id_in => :su_id_in,'
                    'su_trade_input_type_in => :su_trade_input_type_in,'
                    'su_rowcount_out => :su_rowcount_out);'
           'end;')
    rowcount = cursor.var(cx_Oracle.NUMBER)
    kwargs = {'su_id_in': id, 'su_trade_input_type_in': 'AI',
              'su_rowcount_out': rowcount}
    cursor.execute(sql, kwargs)
    assert int(rowcount.getvalue()) == 1

    cursor.close()

def AddBookToPartcpt(partcptname, bookname):
    cursor = database.cursor()
    id = cursor.callproc('swgro.get_pky_by_name', [partcptname, ' '*256])[1]
    log.debug('AddBookToPartcpt %s (id=%s)', partcptname, id)
    sql = ('begin '
           'swgb.ins(gb_book_id_in => :bookname,'
                    'gb_gro_id_in => :id,'
                    'gb_in_use_ind_in => swboolean.c_bln_true,'
                    'gb_id_out => :out_id);'
           'end;')
    id_out = cursor.var(cx_Oracle.STRING)
    kwargs = {'bookname': bookname,
              'id': id,
              'out_id': id_out}
    cursor.execute(sql, kwargs)

    cursor.close()

class SQLBlocks(object):
    """Class that keeps list of DB statements along with kwargs for them.
    Divides them into parts with 100 queries each, and allows executing
    each part separately.

    Example usage (equivalent to cursor.execute('begin foo(:arg1, :arg2); end',
                                                arg1='a', arg2='b')):
    parts = SQLBlocks()
    parts.append("begin foo(%s, %s); end" % map(parts.getPlaceholder ['arg1', 'arg2']),
                 arg1='a', arg2='b')
    parts.execute()

    Typical usage will just contain more .append(...) calls"""

    def __init__(self, **kwargs):
        self._parts = [[]]
        self._global_kwargs = kwargs
        self._kwargs = [{}]

    def _getPlaceholderName(self, name):
        return ('SWSQLBlocks_statement%s_%s' % (len(self._parts[-1]), name))

    def getPlaceholder(self, name):
        """Get placeholder that can be put into SQL statement

        @param name: The name of argument - must be equal to kwarg key
                     passed to append"""

        return ':' + self._getPlaceholderName(name)

    def append(self, statement, **kwargs):
        """Add statement to execute.

        @keyword kwargs: must contain keys for each getPlaceholder()'s
                         return value put into statement"""

        for k, v in kwargs.iteritems():
            self._kwargs[-1][self._getPlaceholderName(k)] = v
        self._parts[-1].append(statement)

        if len(self._parts[-1]) > 500:
            self._parts.append([])
            self._kwargs.append({})

    def execute(self):
        """Execute placements added by append()"""

        for i, (part, kwargs) in enumerate(zip(self._parts, self._kwargs)):
            if not part:
                # last one may be empty
                continue
            log.debug('Executing block %s/%s...', i+1, len(self._parts))
            sql = ' '.join(['begin'] + part + ['end;'])
            cursor = database.cursor()
            kwargs.update(self._global_kwargs)
            cursor.execute(sql, **kwargs)

            cursor.close()

def ExpandCallProc(procname, args1, args2, *args, **kwargs):
    parts = SQLBlocks(**{'b%d' % i: a for i, a in enumerate(args)})
    for a1 in args1:
        for a2 in args2:
            if a1 == a2 and not kwargs.get('do_equal'): continue
            parts.append('%s(%s);' % (procname, ', '.join(
                            [parts.getPlaceholder(a) for a in ['a1', 'a2']] +\
                            [':b%d' % i for i, _ in enumerate(args)])),
                         a1=a1, a2=a2)
    parts.execute()

def Grant2WayLEPermissions(granteebics, grantorbics):
    log.debug("Doing Grant2WayLE between %s and %s", granteebics, grantorbics)
    ExpandCallProc("SWggp_ops.grant_2wayle_permission", granteebics+grantorbics, grantorbics+granteebics,
                   do_equal=True)

def GrantPermissions(userorgroups, permissions):
    log.debug("Doing GrantPermissions %s to %s", permissions, userorgroups)
    ExpandCallProc("SWREF_OWNER.swrobot.grant_fpt_to_user", userorgroups, permissions)

def GrantPermissionsLists(userorgroups, permissions_lists):
    log.debug("Doing GrantPermissionsLists %s to %s", permissions_lists, userorgroups)
    ExpandCallProc("SWREF_OWNER.swrobot.grant_fpt_list_to_user", userorgroups, permissions_lists)

def RevokePermissionsLists(userorgroups, permissions_lists):
    log.debug("Doing RevokePermissionsLists %s from %s", permissions_lists, userorgroups)
    ExpandCallProc("SWREF_OWNER.swrobot.revoke_fpt_list_from_user", userorgroups, permissions_lists)

def GrantProductsToUser(userorgroups, products):
    log.debug("Doing GrantProductsToUser %s to %s", products, userorgroups)
    ExpandCallProc("swref_owner.swrobot.grant_product_to_user", userorgroups, products)

def GrantResToPart(participants, res_names):
    log.debug("Doing GrantResToPart %s to %s", res_names, participants)
    ExpandCallProc("swref_owner.swrobot.grant_res_to_part", participants, res_names)

def GrantTSToPart(participants, ts_names):
    log.debug("Doing GrantTSToPart %s to %s", ts_names, participants)
    ExpandCallProc("swref_owner.swrobot.grant_ts_to_part", participants, ts_names)

def GrantTSToUser(users, ts_names):
    log.debug("Doing GrantTSToUser %s to %s", ts_names, users)
    ExpandCallProc("swref_owner.swrobot.grant_ts_to_user", users, ts_names)

def RevokeLEFromUser(username, lename):
    log.debug("Doing RevokeLEFromUser %s for %s", username, lename)
    c = database.cursor()
    c.callproc('swref_owner.swrobot.revoke_ple_from_user', [username, lename])


def GrantPLEToUser(username, plename):
    log.debug("Doing GrantPLEToUser %s for %s", username, plename)
    c = database.cursor()
    c.callproc('swref_owner.swrobot.grant_ple_to_user', [username, plename])


def RevokeIGFromUser(username, igname):
    log.debug("Doing RevokeIGFromUser %s for %s", username, igname)
    c = database.cursor()
    c.callproc('SWAPP_OWNER.SWIG_OPS.revoke_ig', [igname, username]);

def UnsubscribeIGFromUser(username, igname):
    log.debug("Doing UnsubscribeIGFromUser %s for %s", username, igname)
    c = database.cursor()
    c.callproc('SWAPP_OWNER.SWIG_OPS.unsubscribe_user_ig', [igname, username]);

def GrantBooks(userorgroups, books):
    log.debug("Doing GrantBooks %s to %s", books, userorgroups)
    ExpandCallProc("SWREF_OWNER.SWrobot.grant_book_to_user", userorgroups, books)

def AddUsersDefaultBooks(userorgroups, books):
    log.debug("Doing AddUsersDefaultBooks %s to %s", books, userorgroups)
    ExpandCallProc("SWREF_OWNER.swsdb_ops.insert_su_by_name_def_books", userorgroups, books)

def EnableGroups(groups):
    log.debug("Doing EnableGroups %s", groups,)
    c = database.cursor()
    for g in groups:
        c.execute('begin SWREF_OWNER.SWgro_ops.enable_group(group_name_in => :name); end;', name=g)

    c.close()

def ActivateUsers(users):
    log.debug("Doing ActivateUsers %s", users)
    c = database.cursor()
    for u in users:
        c.execute('begin SWREF_OWNER.SWsu_ops.activate_user(su_username_in => :name); end;', name=u)

    c.close()

def SetUserAttribute(userName, attrName, attrValue):
    c = database.cursor()
    su_id = c.callproc('SWREF_OWNER.swsu.get_pky_by_username', [userName, ' '*256])[1]
    log.debug(c.callproc('SWREF_owner.swsgav_ops.set_user_attr', [su_id, attrName, attrValue, 'T', ' '*256]))


def SetUserDescription(userName, description):
    c = database.cursor()
    su_id = c.callproc('SWREF_OWNER.swsu.get_pky_by_username', [userName, ' '*256])[1]
    c.callproc('SWREF_OWNER.swsu.set_description')
    v = c.var(cx_Oracle.NUMBER);
    c.callproc('SWREF_OWNER.swsu.upd', [su_id], {'su_description_in': description, 'su_rowcount_out': v})

    assert int(v.getvalue()) == 1, v.getvalue()


def SetParticipantAttribute(userName, attrName, attrValue):
    c = database.cursor()
    su_id = c.callproc('SWREF_OWNER.swsu.get_pky_by_username', [userName, ' '*256])[1]
    su_gro_id = c.callproc('SWulh_ops.get_su_for_su_id', [su_id] + [' '*256]*8)[7]
    log.debug(c.callproc('SWAPP_owner.swsgav_ops.set_any_attr', [attrName, su_gro_id, attrValue, su_id]))


def SetLEAttribute(LEName, attrName, attrValue):
    c = database.cursor()
    log.debug(c.callproc('SWREF_owner.swrobot.set_le_attribute', [LEName, attrName, attrValue]))


def SetLEReportingClassification(LEName, regime, productGroup, code, clearingCategory, addArgs=[]):
    c = database.cursor()
    log.debug(c.callproc('SWREF_OWNER.swrobot.set_reporting_classification',
              [LEName, regime, productGroup, code]+addArgs,
              {'clearing_category_ind_in': clearingCategory}))


def SetLERepProductGroupPrefs(LEName, regime, description, productGroup, requiredToReport,
                              excludeFromReporting, destination,
                              generateUSI='F', mandatoryClearing='F',
                              determineJurisdiction='', omitCptyUsfinInd='F'):
    c = database.cursor()
    log.debug(c.callproc('SWREF_OWNER.swrobot.set_report_pg_preference',
              [LEName, regime, productGroup, generateUSI, 'F', determineJurisdiction,
               excludeFromReporting, mandatoryClearing,
               requiredToReport, omitCptyUsfinInd, destination]))


def SetLERepTypePrefs(LEName, regime, productGroup, reportType, tradeType, templateType, agreementType,
                      broker='', cpty='', unverified=''):
    c = database.cursor()
    log.debug(c.callproc('SWREF_OWNER.swrobot.set_report_type_preference',
              [LEName, regime, productGroup, reportType, templateType, tradeType, agreementType,
               broker, cpty, unverified]))


def SetLERepETPrefs(LEName, productGroup, entityType, p43, p45):
    c = database.cursor()
    log.debug(c.callproc('SWREF_OWNER.swrobot.set_report_et_preference',
              [LEName, productGroup, entityType, p43, p45]))


def SetLECountry(LEName, country):
    c = database.cursor()
    log.debug(c.callproc('SWREF_OWNER.swrobot.set_le_country', [LEName, country]))

def SetLEIdentifier(LEName, issuer, identifier, issuer_type):
    c = database.cursor()
    log.debug(c.callproc('SWREF_OWNER.swrobot.set_le_identifier', [LEName, issuer, identifier, issuer_type]))

def SetLELEReportAgree(LE_1, LE_2, regime, productGroup, SSP_rcp):
    c = database.cursor()
    log.debug(c.callproc('SWREF_OWNER.swrobot.set_le_le_report_agree',
              [LE_1, LE_2, regime, productGroup, '', '', '', SSP_rcp, 'F', 'F', '', '', '' ,'']))

def SetLERepRegimePrefs(LEName, regime, corp_sector, eea_member, address, addArgs=[]):
    c = database.cursor()
    log.debug(c.callproc('SWREF_OWNER.swrobot.set_report_regime_preferences',
              [LEName, regime, corp_sector, eea_member]+address+addArgs))


def GetUserAttribute(userName, attrName):
    c = database.cursor()
    su_id = c.callproc('SWREF_OWNER.swsu.get_pky_by_username', [userName, ' '*256])[1]
    return c.callfunc('SWREF_OWNER.swsgav_ops.user_attr_value', cx_Oracle.FIXED_CHAR, [su_id, attrName, True]).strip()

def UserExists(userName):
    c = database.cursor()
    su_id = c.callproc('SWREF_OWNER.swsu.get_pky_by_username', [userName, ' '*256])[1]
    return bool(su_id)

def GrantIG(igName, userName):
    c = database.cursor()
    c.callproc('SWREF_OWNER.SWig_ops.grant_ig', [igName, userName])


def SubscribeIG(igName, userName):
    c = database.cursor()
    c.callproc('SWREF_OWNER.SWig_ops.subscribe_user_ig', [igName, userName])


def CreateIG(participantName, igName, igShortName):
    c = database.cursor()
    try:
        c.callproc('SWREF_OWNER.SWig_ops.create_interest_group', [participantName, igName, igShortName])

    except cx_Oracle.DatabaseError, e:
        if e.args[0].code == 20001:
            log.debug(e.args[0].message.split('\n')[0])
        else:
            raise e

def AddProductClearingHouse(from_bic, to_bic, net_name, ch_bic, default):
    log.debug("Doing AddProductClearingHouse %s between %s and %s, default=%s", ch_bic, from_bic, to_bic, default)
    c = database.cursor()
    ExpandCallProc('SWREF_OWNER.SWrobot.add_product_clearing_house', from_bic, to_bic,
                   net_name, ch_bic, 'T' if default else 'F');

def AddCHMembership(bic, bic_ch):
    c = database.cursor()
    log.debug(c.callproc('SWREF_OWNER.SWrobot.add_ch_membership', [bic, bic_ch]))

def AddCHProductSupport(bic_ch, product):
    c = database.cursor()
    log.debug(c.callproc('SWREF_OWNER.SWrobot.add_ch_product_support', [bic_ch, product]))

def ActivateParticipant(participant):
    c = database.cursor()
    v = c.var(cx_Oracle.NUMBER);
    gro_id = c.callproc('SWREF_OWNER.swgro.get_pky_by_name', [participant, ' '*256])[1]
    c.callproc('swref_owner.swgro.set_activated_ind')
    c.callproc('swref_owner.swgro.upd', [gro_id], {'gro_activated_ind_in': 'T', 'gro_rowcount_out': v})

    assert int(v.getvalue()) == 1, v.getvalue()

def SetMasterConfirmationDate(grantor_bics, grantee_bics, mdt_name, net_name, mc_date, mddt_name, detail_name,
                              has_corp_action_ind='F'):
    log.debug("Doing SetMasterConfirmationDate %s", mdt_name)
    c = database.cursor()

    ExpandCallProc("SWREF_OWNER.SWrobot.set_master_confirmation_date",
        grantor_bics, grantee_bics, mdt_name, net_name, mc_date, mddt_name, detail_name,
        has_corp_action_ind)

def CreateLE(parent_name, bic, singlesided=False):
    log.debug('Creating LE %s for %s (singlesided=%s)...', bic, parent_name, singlesided)
    c = database.cursor()
    gro_id = c.callproc('SWREF_OWNER.swgro.get_pky_by_name', [parent_name, ' '*256])[1]
    sql = ("declare "
               "v_gt_id            VARCHAR2(32);"
               "v_gst_id           VARCHAR2(32);"
               "v_new_gro_id       VARCHAR2(32);"
               "v_activation_error BOOLEAN;"
               "mt_rec_tab         SWREF_OWNER.swmt_ops.mt_rec_tab_type;"
           "begin "
           "SWREF_OWNER.swgt.get_pky_for_uk2(gt_name_in => swgt_ops.c_n_le, gt_id_out => v_gt_id);"
           "SWREF_OWNER.swgst.get_pky_for_uk2(gst_name_in => %(gst_name)s, gst_id_out => v_gst_id);"
           "SWREF_OWNER.swgro_ops.create_group("
               "gro_name_in                   => '%(longname)s',"
               "gro_short_name_in             => '%(bic)s',"
               "gro_activated_ind_in          => swboolean.c_bln_true,"
               "gro_description_in            => 'Auto-created by db_ops.py - ' || "
                                                    "to_char(SYSDATE, 'DD-MON-YYYY HH24:MI:SS'),"
               "gro_bic_in                    => '%(bic)s',"
               "gro_gro_id_in                 => '%(parent)s',"
               "gt_id_in                      => v_gt_id,"
               "gst_id_in                     => v_gst_id,"
               "wi_reference_in               => 'COMMUNITY',"
               "gro_id_out                    => v_new_gro_id,"
               "activation_error_ind_out      => v_activation_error,"
               "mt_rec_tab_inout              => mt_rec_tab);"
           "end;") % {'bic': bic, 'longname': bic.replace('BKLE', 'bklegalentity'), 'parent': gro_id,
                      'gst_name': 'swgst_ops.c_n_single_sided_le' if singlesided else 'swgst_ops.c_n_default'}
    print '~'*40
    print sql
    c.execute(sql)


def AddSubscriberProducts(participant_name, le_bic, net_names):
    log.debug("Doing AddSubscriberProducts for %s (%s)", le_bic, net_names)
    products = "".join("""INSERT INTO subscriber_supp_products_load (le_bic, net_name, rec_num)
        VALUES ('%s', '%s', %s);""" % (le_bic, net_name, i+1) for i, net_name in enumerate(net_names))

    sql = """
    DECLARE
        group_id groups.id%%TYPE;
        log_obj_inout swlog.log_obj_type;
        v_success swboolean.boolean_chr_type;
        v_mt_rec swmt_ops.mt_rec_type;
      BEGIN
        %s
        swgro.get_pky_by_short_name('%s', group_id);
        swsspr_ops.bulk_validation(log_obj_inout => log_obj_inout,
                                   confirm_in => TRUE,
                                   action_in => swieu.c_action_upload,
                                   mode_in => swieu.c_mode_merge,
                                   part_gro_id_in => group_id);

        FOR i IN 1 .. NVL(log_obj_inout.COUNT, 0) LOOP
          DBMS_OUTPUT.PUT_LINE(i || ' - ' || log_obj_inout(i).message);
        END LOOP;

        IF log_obj_inout.COUNT = 0 THEN
          swsspr_ops.bulk_apply(mode_in => swieu.c_mode_merge,
                                action_in => swieu.c_action_upload,
                                part_gro_id_in => group_id,
                                success_out => v_success,
                                mt_rec_out => v_mt_rec
               );
          DBMS_OUTPUT.PUT_LINE(v_success);
        ELSE
          ROLLBACK;
        END IF;
      END;""" % (products, participant_name)
    c = database.cursor()
    c.execute(sql)


def AddGroupGroupSubscriberProduct(sub_bic, gro_bics, net_name):
    log.debug("Doing AddGroupGroupSubscriberProduct %s, %s", gro_bics, net_name)
    c = database.cursor()
    gro_ids = [c.callproc('SWREF_OWNER.swgro.get_pky_by_bic', [gro_bic, ' '*256])[1] for gro_bic in gro_bics]
    sub_id = c.callproc('SWREF_OWNER.swgro.get_pky_by_bic', [sub_bic, ' '*256])[1]
    net_id = c.callfunc('SWREF_OWNER.swnet_ops.get_pky_by_name_class', str, [net_name])
    ExpandCallProc("swggsp_ops.single_action", gro_ids, gro_ids, net_id, sub_id, 'Upload', 'M')

C_NGPC = """CURSOR c_ngpc(classification_in named_entity_types.classification%%TYPE,
                             part_gro_id_in VARCHAR2) IS
                    SELECT ngp.id,
                           net.id net_id,
                           rownum
                      FROM net_gro_permissions ngp,
                           named_entity_types  net
                      WHERE ngp.gro_id = part_gro_id_in
                        AND net.id = ngp.net_id;"""

SU_INS = """SWREF_OWNER.swsu.ins(
               su_username_in                => '%(username)s',
               su_full_name_in               => '%(full_name)s',
               su_activated_ind_in           => swboolean.c_bln_true,
               su_enabled_ind_in             => swboolean.c_bln_true,
               su_description_in             => 'Auto-created by db_ops.py - ' ||
                                                   to_char(SYSDATE, 'DD-MON-YYYY HH24:MI:SS'),
               su_authentication_data_in     => '%(username)s',
               su_auth_data_type_in          => 410,
               su_auth_data_exp_date_time_in => to_date('31/12/9999' ,'DD/MM/YYYY'),
               su_locked_until_date_time_in  => to_date('01/01/2000' ,'DD/MM/YYYY'),
               su_auth_failed_count_in       => 0,
               su_trade_input_type_in        => 'PI',
               su_default_ss_user_ind_in     => swboolean.c_bln_false,
               su_hide_name_ind_in           => swboolean.c_bln_false,
               su_id_out                     => su_id_out);
            SWREF_OWNER.swspg.ins(spg_gro_id_in => %(gro_id)s, spg_su_id_in => su_id_out, spg_id_out => v_spg_id);
            SWREF_OWNER.swugm.ins(ugm_gro_id_in => %(gro_id)s, ugm_su_id_in => su_id_out, ugm_id_out => v_ugm_id);

            FOR r_ngp IN c_ngpc('BLK', %(gro_id)s)
            LOOP
                swsngp.ins(sngp_ngp_id_in => r_ngp.id,
                           sngp_su_id_in  => su_id_out,
                           sngp_id_out    => v_ngp_id);
            END LOOP;

            swso_sos_ops.clear_temp_tabs;

            FOR r_ngp IN c_ngpc('PRO', %(gro_id)s)
            LOOP
               swso_ops.ins_soi(soi_rec_num_in   => r_ngp.rownum,
                                soi_su_id_in     => su_id_out,
                                soi_object_id_in => r_ngp.net_id,
                                soi_so_id_in     => NULL);
            END LOOP;

            swso_sos_ops.bulk_apply(content_level_in => swso_sos_ops.get_so_only_content,
                                    action_in        => swieu.get_action_upload,
                                    mode_in          => swieu.get_mode_merge,
                                    ot_id_in         => swot_ops.get_products_id,
                                    so_removed_out   => v_so_removed,
                                    success_ind_out  => v_success,
                                    mt_rec_out       => v_mt_rec);"""

def CreateSubscriber(prefix, letter='A'):
    log.debug("Doing CreateSubscriber %s", prefix)
    c = database.cursor()
    sql = ("""declare
               v_gt_id            VARCHAR2(32);
               v_gst_id           VARCHAR2(32);
               v_master_gro_id    VARCHAR2(32);
               v_gro_id           VARCHAR2(32);
               v_new_gro_id       VARCHAR2(32);
               v_cou_id           VARCHAR2(32);
               v_activation_error BOOLEAN;
               v_so_removed       BOOLEAN;
               v_success          swboolean.boolean_chr_type;
               mt_rec_tab         SWREF_OWNER.swmt_ops.mt_rec_tab_type;
               v_mt_rec           swmt_ops.mt_rec_type;
               su_id_out          VARCHAR2(32);
               v_ngp_id           VARCHAR2(32);
               v_spg_id           VARCHAR2(32);
               v_ugm_id           VARCHAR2(32);
               v_gip_id           VARCHAR2(32);
               CURSOR c_ngp IS
                    SELECT net.id
                       FROM named_entity_types net
                       WHERE net.classification IN ('PRO', 'BLK');
               """+C_NGPC+"""
            begin
            SWREF_OWNER.swgro.get_pky_by_short_name(gro_short_name_in => SWREF_OWNER.swgro_ops.c_n_master,
                                                   gro_id_out        => v_master_gro_id);
            SWREF_OWNER.swgt.get_pky_for_uk2(gt_name_in => swgt_ops.c_n_participant, gt_id_out => v_gt_id);
            SWREF_OWNER.swgst.get_pky_for_uk1(gst_short_name_in => swgst_ops.c_sn_subscriber, gst_id_out => v_gst_id);
            SWREF_OWNER.swgro_ops.create_group(
                gro_name_in                   => '%(prefix)ssubscriber%(letter)s',
                gro_short_name_in             => '%(prefix)sSC%(letter)s',
                gro_activated_ind_in          => swboolean.c_bln_true,
                gro_description_in            => 'Auto-created by db_ops.py - ' ||
                                                     to_char(SYSDATE, 'DD-MON-YYYY HH24:MI:SS'),
                gro_bic_in                    => NULL,
                gro_gro_id_in                 => v_master_gro_id,
                gt_id_in                      => v_gt_id,
                gst_id_in                     => v_gst_id,
                wi_reference_in               => 'COMMUNITY',
                gro_id_out                    => v_new_gro_id,
                activation_error_ind_out      => v_activation_error,
                mt_rec_tab_inout              => mt_rec_tab);
            SWREF_OWNER.swcou.get_pky_for_uk1(cou_code_in => 'GBR', cou_id_out => v_cou_id);
            SWREF_OWNER.swgip.ins(gip_ip_address_in       => '0.0.0.0-255.255.255.254',
                                  gip_ip_end_address_in   => 4294967295,
                                  gip_ip_start_address_in => 0,
                                  gip_start_date_in       => to_date('01/01/2004', 'DD/MM/YYYY'),
                                  gip_cou_id_in           => v_cou_id,
                                  gip_gro_id_in           => v_new_gro_id,
                                  gip_id_out              => v_gip_id);
            FOR r_ngp IN c_ngp
            LOOP
                swngp.ins(ngp_gro_id_in => v_new_gro_id,
                          ngp_net_id_in => r_ngp.id,
                          ngp_id_out    => v_ngp_id);
            END LOOP;
            """+SU_INS+"""
            end;""") % {'prefix': prefix, 'letter': letter, 'gro_id': 'v_new_gro_id',
                        'username': '%ssubscriber%ssc1' % (prefix, letter),
                        'full_name': '%ssubscriber%ssubscriber1' % (prefix, letter)}
    c.execute(sql)

    GrantTSToPart([prefix+'subscriberA'], ['Voice'])

    CreateLE(prefix+'subscriber%s'%letter, prefix+'SC%s1'%letter)
    AddSubscriberProducts(prefix+'SC%s'%letter, prefix+'SC%s1'%letter,
                          ['CDS Index', 'CDS Master', 'CDS Matrix'])

    GrantPermissionsLists([prefix+'subscriber%ssc1'%letter], ['DealerAPISysRole'])

def CreateUser(participant, username):
    log.debug("Doing CreateUser %s %s", participant, username)
    c = database.cursor()
    gro_id = c.callproc('SWREF_OWNER.swgro.get_pky_by_name', [participant, ' '*256])[1]
    print gro_id
    sql = ("""declare
                group_id           groups.id%%type;
                su_id_out          VARCHAR2(32);
                v_ngp_id           VARCHAR2(32);
                v_spg_id           VARCHAR2(32);
                v_ugm_id           VARCHAR2(32);
                v_so_removed       BOOLEAN;
                v_success          swboolean.boolean_chr_type;
                v_mt_rec           swmt_ops.mt_rec_type;
                """+C_NGPC+"""
             begin
                swgro.get_pky_by_name('%(participant)s', group_id);
                """+SU_INS+"""
             end;""") % {'participant': participant, 'gro_id': gro_id,
                        'username': username, 'full_name': username}

    print '**'*20
    print sql
    print '**'*20
    c.execute(sql)

def Grant2WayInteropPerm(participant1, participant2, product):
    log.debug("Doing Grant2WayInteropPerm between %s and %s, %s", participant1, participant2, product)
    sql = """
    DECLARE
        TYPE group_short_names_tab_type IS TABLE OF groups.short_name%%TYPE;
        group_short_names_tab group_short_names_tab_type := group_short_names_tab_type('%s', '%s');
        TYPE group_ids_tab_type IS TABLE OF groups.id%%TYPE INDEX BY BINARY_INTEGER;
        group_ids_tab group_ids_tab_type;
        v_net_name named_entity_types.name%%TYPE := '%s';
        v_sgat_id su_gro_attribute_types.id%%TYPE;
        log_obj_inout swlog.log_obj_type;
      BEGIN
        swsgat.get_pky_for_uk1(sgat_name_in => '2WayPartInteropNetPerms', sgat_id_out => v_sgat_id);
        FOR i IN 1 .. 2 LOOP
          swgro.get_pky_by_short_name(group_short_names_tab(i), group_ids_tab(i));
        END LOOP;
        FOR i IN 1 .. 2 LOOP
          INSERT INTO ggp_net_permissions_load (net_name, gro_short_name, rec_number)
          VALUES (v_net_name, group_short_names_tab(i), i);
        END LOOP;
        swgnn_ops.bulk_validation(log_obj_inout => log_obj_inout,
                                  confirm_in => TRUE,
                                  gro_id_in => group_ids_tab(1));
        FOR i IN 1 .. NVL(log_obj_inout.COUNT, 0) LOOP
          DBMS_OUTPUT.PUT_LINE(i || ' - ' || log_obj_inout(i).message);
        END LOOP;
        IF log_obj_inout.COUNT = 0 THEN
          swgnn_ops.bulk_apply(mode_in => swieu.c_mode_merge,
                               action_in => swieu.c_action_upload,
                               gro_id_in => group_ids_tab(1),
                               sgat_id_in => v_sgat_id);
        ELSE
          ROLLBACK;
        END IF;
      END;""" % (participant1, participant2, product)
    c = database.cursor()
    c.execute(sql)



def GrantBrokerCode(participant, code, le):
    log.debug("Doing GrantBrokerCode for %s (%s, %s)", participant, code, le)
    sql = """
    DECLARE
        group_id groups.id%%TYPE;
        log_obj_inout swlog.log_obj_type;
      BEGIN
        INSERT INTO group_brokers_load (code, broker_bic, rec_num)
        VALUES ('%s', '%s', 1);

        swgro.get_pky_by_short_name('%s', group_id);
        swgbr_ops.bulk_validation(log_obj_out => log_obj_inout,
                                  confirm_in => TRUE,
                                  action_in => swieu.c_action_upload,
                                  gro_id_in => group_id);

        FOR i IN 1 .. NVL(log_obj_inout.COUNT, 0) LOOP
          DBMS_OUTPUT.PUT_LINE(i || ' - ' || log_obj_inout(i).message);
        END LOOP;

        IF log_obj_inout.COUNT = 0 THEN
          swgbr_ops.bulk_apply(mode_in => swieu.c_mode_merge,
                               action_in => swieu.c_action_upload,
                               gro_id_in => group_id);
        ELSE
          ROLLBACK;
        END IF;
      END;""" % (code, le, participant)
    c = database.cursor()
    c.execute(sql)


def GrantBrokerToUser(brokers, users):
    log.debug("Doing GrantBrokerToUser %s to %s", brokers, users)
    ExpandCallProc("SWrobot.grant_broker_to_user", users, brokers)

def AddClearingBrokerMapping(bic_le,bic_cb, bic_ch,default):
    cmds = "bic_le",bic_le
    cmds += "bic_cb",bic_cb
    cmds += "bic_ch",bic_ch
    cmds += "default",default
    log.debug("Executing AddClearingBrokerMapping with %s" % (cmds))
    c = database.cursor()
    sql = ('begin '
               'SWREF_OWNER.SWROBOT.add_clearing_broker_mapping('
                   'le_bic_in => :bic_le'
                   ',cb_bic_in  => :bic_cb'
                   ',ch_bic_in  => :bic_ch'
                   ',default_ind_in  => :default);'
           'end;')
    kwargs = {'bic_le': bic_le[0],
              'bic_cb': bic_cb[0],
              'bic_ch': bic_ch[0],
              'default': default[0],
              }
    c.execute(sql, kwargs)
    c.execute('commit')
    c.close()

def RemoveClearingBrokerMapping(bic_le,bic_cb, bic_ch):
    cmds = "bic_le",bic_le
    cmds += "bic_cb",bic_cb
    cmds += "bic_ch",bic_ch
    log.debug("Executing RemoveClearingBrokerMapping with %s" % (cmds))
    c = database.cursor()
    sql = ('begin '
               'SWREF_OWNER.SWROBOT.del_clearing_broker_mapping('
                   'le_bic_in => :bic_le'
                   ',cb_bic_in  => :bic_cb'
                   ',ch_bic_in  => :bic_ch);'
            'end;')
    kwargs = {'bic_le': bic_le[0],
              'bic_cb': bic_cb[0],
              'bic_ch': bic_ch[0],
              }
    c.execute(sql, kwargs)
    c.execute('commit')
    c.close()

def ChangeLESubType(LEName, gst):
    log.debug("Executing ChangeLESubType to %s for %s" % (gst, LEName))
    ExpandCallProc("SWgstg_ops.change_group_sub_type_groups", LEName, gst)