"""Functions implementing DB operations
(Python port of db_ops20.sbl from Ian)

! NOTICE ! Don't trust these functions as safe for providing input data
           from users - probably cx_Oracle's cursor.execute should escape
           arguments properly, but I'm not sure about it
           """

try:
    from uuid import uuid4

    import cx_Oracle
    mod_loaded = True
except ImportError:
    print 'Error detected while trying to import modules'
    mod_loaded = False

DEFAULT_DATABASE_NAME='dev_d'

database = None

def change_db(dbname):
    try:
        global database
        if database:
            database.close()
        database = cx_Oracle.connect('SWROBOT/SWROBOT@'+dbname)
    except Exception as e:
        print 'An error occurred: %s\n' % e
        exit()	

# change_db(DEFAULT_DATABASE_NAME)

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
    print 'Creating community %s' % prefix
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
    cursor.execute(sql, **kwargs)

def CreateSimpleCommunity(prefix, gst, usertypes):
    print 'Creating simple community %s %s %s' % (prefix, gst, usertypes)
    sql = ("declare "
           "result_out NUMBER;"
           "begin "
           "SWREF_OWNER.swcommunity.ins("
               "gst_in => :gst,"
               "gst_prefix_in => :prefix,"
               "gst_name_in => '',"
               "gst_suffix_in => '',"
               "gst_shortname_in => '',"
               "num_gst_in => 1,"
               "num_le_in => 1,"
               "num_books_in => 1,"
               "%(usertypes)s, "
               "result_out => result_out); "
           "end;") % {'usertypes': ', '.join('num_%s_in => 1' % t for t in usertypes)}
    cursor = database.cursor()
    try:
        cursor.execute(sql, {'gst': gst, 'prefix': prefix})
    except cx_Oracle.DatabaseError, e:
        if e.args[0].code == 20002:
            print 'Simple community %s %s %s already exists' % (prefix, gst, usertypes)
            pass
        else:
            raise e

def DeleteCommunity(participant_name):
    print 'Executing Delete community %s' % participant_name
    cursor = database.cursor()
    cursor.callproc('SWAPP_Owner.swcommunity.del', [participant_name])
    cursor.callproc('SWREF_Owner.swcommunity.del', [participant_name])


def MakeUserAI(username):
    print "Executing MakeUserAI  %s book %s" % (username)
    cursor = database.cursor()
    id = cursor.callproc('swsu.get_pky_by_username', [username, ' '*256])[1]
    print 'MakeUserAI %s (id=%s)' % (username, id)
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
    cursor.execute('commit')
    cursor.close()

def AddBookToPartcpt(partcptname, bookname):
    print "Executing AddBookToPartcpt  %s book %s" % (partcptname, bookname)
    cursor = database.cursor()
    id = cursor.callproc('swgro.get_pky_by_name', [partcptname, ' '*256])[1]
    print 'AddBookToPartcpt %s (id=%s)' % (partcptname, id)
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
    cursor.execute('commit')
    cursor.close()


def ExecuteStoredProc(procname, *args, **kwargs):
    try:
        cursor = database.cursor()
        cursor.callproc(procname, *args, **kwargs)
        cursor.close()
        database.commit()
    except Exception, e:
        print 'Exception: {0}'.format(e)

class SQLBlocks:
    """Class that keeps list of DB statements along with kwargs for them.
    Divides them into parts with 100 queries each, and allows executing
    and commiting each part separately.

    Example usage (equivalent to cursor.execute('begin foo(:arg1, :arg2); end',
                                                arg1='a', arg2='b')):
    parts = SQLBlocks()
    parts.append("begin foo(%s, %s); end" % map(parts.getPlaceholder ['arg1', 'arg2']),
                 arg1='a', arg2='b')
    parts.execute()

    Typical usage will just contain more .append(...) calls"""

    def __init__(self):
        self._parts = [[]]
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

        if len(self._parts[-1]) > 100:
            self._parts.append([])
            self._kwargs.append({})

    def execute(self):
        """Execute placements added by append()"""
        print 'executing...'
        print self._parts
        print self._kwargs
        
        for i, (part, kwargs) in enumerate(zip(self._parts, self._kwargs)):
            if not part:
                # last one may be empty
                continue
        #print 'Executing block %s/%s...' % (i+1, len(self._parts))
            sql = ' '.join(['begin'] + part + ['end;'])
            print sql
            cursor = database.cursor()
            try:
                cursor.execute(sql, **kwargs)
                cursor.execute('commit')
            except cx_Oracle.DatabaseError, e:
                if 'ORA-20001: Invalid value for BIC' in e.args[0].message.split('\n')[0]:
                    print 'Permission not set because the legal entity with the provided BIC does not exist'
                    pass
                else:
                    print e.args[0].message.split('\n')[0]
            cursor.close()


def ExpandCallProc(procname, args1, args2):
    parts = SQLBlocks()
    for a1 in args1:
        for a2 in args2:
            parts.append('%s(%s);' % (procname, ', '.join(map(lambda a: parts.getPlaceholder(a), ['a1', 'a2']))),
                         a1=a1, a2=a2)
    parts.execute()

def ExpandCallProc1(procname, args1):
    parts = SQLBlocks()
    for a1 in args1:
        parts.append('%s(%s);' % (procname, ', '.join(map(lambda a: parts.getPlaceholder(a), ['a1']))),
                        a1=a1)
    parts.execute()

def ExpandCallProc3(procname, args1, args2, args3):
    parts = SQLBlocks()
    for a1 in args1:
        for a2 in args2:
            for a3 in args3:
                parts.append('%s(%s);' % (procname, ', '.join(map(lambda a: parts.getPlaceholder(a), ['a1', 'a2', 'a3']))),
                        a1=a1, a2=a2, a3=a3)
    parts.execute()
    
def ExpandCallProc7(procname, args1, args2, args3, args4, args5, args6, args7):
    parts = SQLBlocks()
    for a1 in args1:
        for a2 in args2:
            for a3 in args3:
                for a4 in args4:
                    for a5 in args5:
                        for a6 in args6:
                            for a7 in args7:
                                parts.append('%s(%s);' % (procname, ', '.join(map(lambda a: parts.getPlaceholder(a), ['a1', 'a2', 'a3', 'a4', 'a5', 'a6', 'a7']))),
                                         a1=a1, a2=a2, a3=a3, a4=a4, a5=a5, a6=a6, a7=a7)
    parts.execute()

def ExpandCallProc8(procname, args1, args2, args3, args4, args5, args6, args7, args8):
    parts = SQLBlocks()
    for a1 in args1:
        for a2 in args2:
            for a3 in args3:
                for a4 in args4:
                    for a5 in args5:
                        for a6 in args6:
                            for a7 in args7:
                                for a8 in args8:
                                    parts.append('%s(%s);' % (procname, ', '.join(map(lambda a: parts.getPlaceholder(a), ['a1', 'a2', 'a3', 'a4', 'a5', 'a6', 'a7', 'a8']))),
                                         a1=a1, a2=a2, a3=a3, a4=a4, a5=a5, a6=a6, a7=a7, a8=a8)
    parts.execute()

    
def exp14():
    for a1 in args1:
        for a2 in args2:
            for a3 in args3:
                for a4 in args4:
                    for a5 in args5:
                        for a6 in args6:
                            for a7 in args7:
                                for a8 in args8:
                                    for a9 in args9:
                                        for a10 in args10:
                                            for a11 in args11:
                                                for a12 in args12:
                                                    for a13 in args13:
                                                        for a14 in args14:
                                                            print 'appending'
                                                            parts.append('%s(%s);' % (procname, ', '.join(map(lambda a: parts.getPlaceholder(a),
                                                                                                              ['a1', 'a2', 'a3', 'a4', 'a5', 'a6', 'a7', 'a8', 'a9', 'a10', 'a11', 'a12', 'a13', 'a14']
                                                                                                              )
                                                                                                          )
                                                                                      ),
                                                                a1=a1, a2=a2, a3=a3, a4=a4, a5=a5, a6=a6, a7=a7, a8=a8, a9=a9, a10=a10, a11=a11, a12=a12, a13=a13, a14=a14)
    print parts
    parts.execute()
    
def Grant2WayLEPermissions(granteebics, grantorbics):
    print "Executing Grant2WayLE between %s and %s" % (granteebics, grantorbics)
    ExpandCallProc("SWREF_OWNER.SWggp_ops.grant_2wayle_permission", granteebics+grantorbics, grantorbics+granteebics)

def GrantPermissions(userorgroups, permissions):
    print "Executing GrantPermissions %s to %s" % (permissions, userorgroups)
    ExpandCallProc("SWREF_OWNER.swrobot.grant_fpt_to_user", userorgroups, permissions)

def GrantPermissionsLists(userorgroups, permissions_lists):
    print "Executing GrantPermissionsLists %s to %s" % (permissions_lists, userorgroups)
    ExpandCallProc("SWREF_OWNER.swrobot.grant_fpt_list_to_user", userorgroups, permissions_lists)
    
def RevokePermissionsLists(userorgroups, permissions_lists):
    print "Executing RevokePermissionsLists %s to %s" % (permissions_lists, userorgroups)
    ExpandCallProc("SWREF_OWNER.swrobot.revoke_fpt_list_from_user", userorgroups, permissions_lists)
    
def GrantProductsToUser(userorgroups, products):
    print "Executing GrantProductsToUser %s to %s" % (products, userorgroups)
    ExpandCallProc("swref_owner.swrobot.grant_product_to_user", userorgroups, products)

def GrantBooks(userorgroups, books):
    print "Executing GrantBooks %s to %s" % (books, userorgroups)
    ExpandCallProc("SWREF_OWNER.SWrobot.grant_book_to_user", userorgroups, books)

def RevokeBooks(userorgroups, books):
    print "Executing RevokeBooks %s to %s" % (books, userorgroups)
    ExpandCallProc("SWREF_OWNER.SWrobot.revoke_book_from_user", userorgroups, books)

def AddUsersDefaultBooks(userorgroups, books):
    print "Executing AddUsersDefaultBooks %s to %s" % (books, userorgroups)
    ExpandCallProc("SWREF_OWNER.swsdb_ops.insert_su_by_name_def_books", userorgroups, books)

def EnableGroups(groups):
    print "Executing EnableGroups %s" % (groups,)
    c = database.cursor()
    for g in groups:
        c.execute('begin SWREF_OWNER.SWgro_ops.enable_group(group_name_in => :name); end;', name=g)
    c.execute('commit')
    c.close()

def ActivateUsers(users):
    print "Executing ActivateUsers %s" % (users,)
    c = database.cursor()
    for u in users:
        c.execute('begin SWREF_OWNER.SWsu_ops.activate_user(su_username_in => :name); end;', name=u)
    c.execute('commit')
    c.close()

def SetUserAttribute(userName, attrName, attrValue):
    print "Executing SetUserAttribute user %s attribute %s to %s" % (userName, attrName, attrValue)
    c = database.cursor()
    id = c.callproc('SWREF_OWNER.swsu.get_pky_by_username', [userName, ' '*256])[1]
    c.callproc('SWREF_owner.swsgav_ops.set_user_attr', [id, attrName, attrValue, 'F', ' '*256])
    c.execute('commit')

def GetUserAttribute(userName, attrName):
    c = database.cursor()
    id = c.callproc('SWREF_OWNER.swsu.get_pky_by_username', [userName, ' '*256])[1]
    print c.callfunc('SWREF_OWNER.swsgav_ops.user_attr_value', cx_Oracle.FIXED_CHAR, [id, attrName, True])

def GrantIG(igName, userName):
    print "Executing GrantIG %s for %s" % (igName, userName)
    ExpandCallProc("SWREF_OWNER.SWig_ops.grant_ig", igName, userName)

def RevokeIG(igName, userName):
    print "Executing RevokeIG %s for %s" % (igName, userName)
    ExpandCallProc("SWREF_OWNER.SWig_ops.revoke_ig", igName, userName)

def SubscribeIG(igName, userName):
    print "Executing SubscribeIG %s for %s" % (igName, userName)
    ExpandCallProc("SWREF_OWNER.SWig_ops.subscribe_user_ig", igName, userName)
    
def UnSubscribeIG(igName, userName):
    print "Executing UnSubscribeIG %s for %s" % (igName, userName)
    ExpandCallProc("SWREF_OWNER.SWig_ops.unsubscribe_user_ig", igName, userName)

def CreateIG(participantName, igName, igShortName):
    print "Executing CreateIG %s %s for %s" % (igName, igShortName, participantName)
    c = database.cursor()
    try:
        c.callproc('SWREF_OWNER.SWig_ops.create_interest_group', [participantName, igName, igShortName])
        c.execute('commit')
    except cx_Oracle.DatabaseError, e:
        if e.args[0].code == 20001:
            print e.args[0].message.split('\n')[0]
        else:
            raise e

def SetPartAttribute(partName, attrName, attrValue):
    print "Executing SetPartAttribute %s to %s for %s" % (attrName, attrValue, partName)
    ExpandCallProc3("swref_owner.swrobot.set_attr", partName, attrName, attrValue)

#SBS Stuff
def SetLEAttribute(leName, attrName, attrValue):
    print "Executing SetLEAttribute %s to %s for %s" % (attrName, attrValue, leName)
    ExpandCallProc3("swref_owner.swrobot.set_le_attribute", leName, attrName, attrValue)     
    
def RemoveLEAttribute(leName, attrName):
    print "Executing RemoveLEAttribute %s for %s" % (attrName, leName)
    ExpandCallProc("swref_owner.swrobot.remove_le_attribute", leName, attrName)
    
def RevokePermissions(userorgroups, permissions):
    print "Executing RevokePermissions %s from %s" % (permissions, userorgroups)
    ExpandCallProc("SWREF_OWNER.swrobot.revoke_fpt_from_user", userorgroups, permissions)
    # ExpandCallProc("SWREF_OWNERswsgav_ops.revoke_permission", permission, userorgroups)

def GrantTradeSourceToUser(users, tradesources):
    print "Executing GrantTradeSourceToUser %s to %s" % (tradesources, users)
    ExpandCallProc("SWREF_OWNER.swrobot.grant_ts_to_user", users, tradesources)
    # ExpandCallProc("swgts_ops.grant_tradesource", users, tradesources)

def RevokeTradeSourceFromUser(users, tradesources):
    print "Executing RevokeTradeSourceFromUser %s from %s" % (tradesources, users)
    ExpandCallProc("SWREF_OWNER.swrobot.revoke_ts_from_user", users, tradesources)
    # ExpandCallProc("swgts_ops.revoke_tradesource", users, tradesources)
    
def GrantTradeSourceToPart(parts, tradesources):
    print "Executing GrantTradeSourceToPart %s to %s" % (tradesources, parts)
    ExpandCallProc("SWREF_OWNER.swrobot.grant_ts_to_part", parts, tradesources)
    # ExpandCallProc("swgts_ops.grant_tradesource", parts, tradesources)

def RevokeTradeSourceFromPart(parts, tradesources):
    print "Executing RevokeTradeSourceFromPart %s from %s" % (tradesources, parts)
    ExpandCallProc("SWREF_OWNER.swrobot.revoke_ts_from_part", parts, tradesources)
    # ExpandCallProc("swgts_ops.revoke_tradesource", parts, tradesources)
    
def GrantProductToPart(part, products):
    print "Executing GrantProductToPart %s to %s" % (products, part)
    ExpandCallProc("SWREF_OWNER.swrobot.grant_product_to_part", part, products)
    # ExpandCallProc("swnet_ops.grant_product", part, products)
 
def RevokeProductFromUser(user, products):
    print "Executing RevokeProductFromUser %s from %s" % (products, user)
    ExpandCallProc("SWREF_OWNER.swrobot.revoke_product_from_user",user, products)
    # ExpandCallProc("swnet_ops.revoke_product", user, products)
    
def RevokeProductFromPart(part, products):
    print "Executing RevokeProductFromPart %s from %s" % (products, part)
    ExpandCallProc("SWREF_OWNER.swrobot.revoke_product_from_part", part, products)
    # ExpandCallProc("swnet_ops.revoke_product", part, products)
    
def GrantBrokercode(userorgroups, brokercode):
    print "Executing GrantBrokercode %s to %s" % (brokercode, userorgroups)
    ExpandCallProc("SWREF_OWNER.swgbr_ops.grant_brokercode", userorgroups, brokercode)
    
def RevokeBrokercode(userorgroups, brokercode):
    print "Executing RevokeBrokerCode %s from %s" % (brokercode, userorgroups)
    ExpandCallProc("SWREF_OWNER.swgbr_ops.revoke_brokercode", userorgroups, brokercode)
    
def SetIGTradeInputType(ig, tit):
    print "Executing SetIGTradeInputType %s to %s" % (tit, ig)
    ExpandCallProc("SWREF_OWNER.SWig_ops.set_ig_trade_input_type", ig, tit)
    
def SetUsersTradeInputType(users, tit):
    print "Executing SetUsersTradeInputType %s to %s" % (tit, users)
    ExpandCallProc("SWREF_OWNER.swrobot.set_su_trade_input_type", users, tit)
    # ExpandCallProc("SWREF_OWNER.SWsu_ops.set_su_trade_input_type", users, tit)
   
def GrantDataSource(part, datasrc):
    print "Executing GrantDataSource %s to %s" % (datasrc, part)
    ExpandCallProc("SWREF_OWNER.swrobot.grant_res_to_part", part, datasrc)
    # ExpandCallProc("swsrp_ops.grant_permission", part, datasrc, bool2TF(makeDefault), bool2TF(makePreferred)
    
#def SetDefaultClearingHouse(frombics, tobics, clearinghouse, product):
#    print "Executing SetDefaultClearingHouse %s for %s and %s for %s" % (clearinghouse, frombics, tobics, product)
#    ExpandCallProc("SWREF_OWNER.SWggdv_ops.set_default_clearing_house", frombics, tobics, product, clearinghouse)
    
def GrantClearingHouseProduct(CHbic, products):
    print "Executing GrantClearingHouseProduct on %s for %s" % (CHbic, products)
    # CallProc("SWREFOWNER.swrobot.add_ch_product_support", CHbic, products)

def GrantClearingHouseMembership(CHbic, bic):
    print "Executing GrantClearingHouseMembership to %s for %s" % (CHbic, bic)
    ExpandCallProc("SWREF_OWNER.swrobot.add_ch_membership", bic, CHbic)
    
def SetDefaultClearingHouse(frombic, tobic, product, CHbic):
    print "Executing SetDefaultClearingHouse for %s between %s and %s to %s" % (product, frombic, tobic, CHbic)
    #ExpandCallProc5("SWREF_OWNER.swrobot.add_product_clearing_house", frombic, tobic, product, CHbic, "T")
    c = database.cursor()
    default = "T"
    
    sql = ('begin '
           'SWREF_OWNER.swrobot.add_product_clearing_house(from_gro_bic_in => :frombic, to_gro_bic_in => :tobic, net_name_in => :product, ch_gro_bic_in => :CHbic, default_ind_in => :default);'
           'end;')

    kwargs = {'frombic': frombic[0],
              'tobic': tobic[0],
              'product': product[0],
              'CHbic': CHbic[0],
              'default': default[0]}
    
    c.execute(sql, kwargs)
    c.execute('commit')
    c.close()

def RevokeClearingHouseMembership(CHbic, bic):
    print "Executing RevokeClearingHouseMembership to %s for %s" % (CHbic, bic)
    ExpandCallProc("SWREF_OWNER.swrobot.remove_ch_membership", bic, CHbic)

def RevokeDefaultClearingHouse(frombic, tobic, product, CHbic):
    print "Executing RevokeDefaultClearingHouse for %s between %s and %s to %s" % (product, frombic, tobic, CHbic)
    c = database.cursor()
    default = "T"
    
    sql = ('begin '
           'SWREF_OWNER.swrobot.remove_product_clearing_house(from_gro_bic_in => :frombic, to_gro_bic_in => :tobic, net_name_in => :product, ch_gro_bic_in => :CHbic);'
           'end;')

    kwargs = {'frombic': frombic[0],
              'tobic': tobic[0],
              'product': product[0],
              'CHbic': CHbic[0]}
    c.execute(sql, kwargs)
    c.execute('commit')
    c.close()

def SetMasterConfirmationDate(GrantorBIC, GranteeBIC, MDTName, NETName, MasterConfirmDate, DetailsType='', DetailsText='', has_corp_action='F', calculation_agent='', jca_type='', passive_cutoff='', passive_party='', sole_agent='', ccd_name=''):
    print "Executing SetMasterConfirmationDate %s between %s and %s" % (MDTName, GrantorBIC, GranteeBIC)
    try:
        ExecuteStoredProc("SWREF_OWNER.swrobot.set_master_confirmation_date", (GrantorBIC, GranteeBIC, MDTName, NETName, MasterConfirmDate, DetailsType, DetailsText, has_corp_action, calculation_agent, jca_type, passive_cutoff, passive_party, sole_agent, ccd_name))
        ExecuteStoredProc("SWREF_OWNER.swrobot.set_master_confirmation_date", (GranteeBIC, GrantorBIC, MDTName, NETName, MasterConfirmDate, DetailsType, DetailsText, has_corp_action, calculation_agent, jca_type, passive_cutoff, passive_party, sole_agent, ccd_name))
    except Exception, e:
        print 'Exception: {}'.format(e)
                      
def SetMasterConfirmationDateOld(GrantorBIC, GranteeBIC, MDTName, NETName, MasterConfirmDate, DetailsType=None, DetailsText=None, has_corp_action=None):
    print "Executing SetMasterConfirmationDate %s between %s and %s" % (MDTName, GrantorBIC, GranteeBIC)
    ExpandCallProc8("SWREF_OWNER.swrobot.set_master_confirmation_date", GrantorBIC, GranteeBIC, MDTName, NETName, MasterConfirmDate, DetailsType, DetailsText, has_corp_action)


def ClearMasterConfirmationDates(partName):
    print "Executing ClearMasterConfirmationDates for %s" % (partName)
    ExpandCallProc1("SWREF_OWNER.swrobot.clear_master_conf_dates", partName)
    
def SetUserAttr(userName, AttributeName, value):
    print "Executing SetUserAttr %s to %s for %s" % (AttributeName, value, userName)
    ExpandCallProc3("SWREF_OWNER.swrobot.set_user_attr", userName, AttributeName, value)
    # ExpandCallProc("swrobot.set_user_attr", userName, AttributeName, value)
    
def ChangeLESubType(LEName, gst):
    print "Executing ChangeLESubType to %s for %s" % (gst, LEName)
    ExpandCallProc("SWgstg_ops.change_group_sub_type_groups", LEName, gst)
    
def GrantLE(LEName, users):
    print "Executing GrantLE for %s to %s" % (LEName, users)
    ExpandCallProc("SWREF_OWNER.SWgro_ops.grant_LE", LEName, users)
    
def RevokeLE(LEName, users):
    print "Executing RevokeLE for %s to %s" % (LEName, users)
    ExpandCallProc("SWREF_OWNER.SWgro_ops.revoke_LE", LEName, users)
    
def GrantLEToIGByProd(LEName, ProdName, IGName):
    print "Executing GrantLEToIGByProd for %s to %s by %s" % (LEName, IGName, ProdName)
    cursor = database.cursor()
    # id = cursor.callproc('SWREF_OWNER.SWggp_ops.grant_int_authorisation', [partcptname, ' '*256])[1]
    #sql = ('begin '
    #       'SWggp_ops.grant_int_authorisation(grantor_le_shortname_in => :leshortname, '
    #                                           'net_name_in => :dbproductname, '
    #                                           'grantee_int_shortname_in => :igshortname);'
    #       'end;')
    # id_out = cursor.var(cx_Oracle.STRING)
    #kwargs = {'leshortname': LEName,
    #          'dbproductname': ProdName,
    #          'igshortname': IGName}

    sql = ('begin '
           'SWggp_ops.grant_int_authorisation(grantor_le_shortname_in => :leshortname, net_name_in => :dbproductname, grantee_int_shortname_in => :igshortname);'
           'end;')
    
    # id_out = cursor.var(cx_Oracle.STRING)
    kwargs = {'leshortname': LEName[0],
              'dbproductname': ProdName[0],
              'igshortname': IGName[0]}
    
    cursor.execute(sql, kwargs)
    cursor.execute('commit')
    cursor.close()
    
#    ExpandCallProc3("SWREF_OWNER.SWggp_ops.grant_int_authorisation", LEName, ProdName, IGName)
    # p1prefix := "grantor_le_shortname_in", p2prefix := "net_name_in", p3prefix := "grantee_int_shortname_in"
    
def CreateLE(participant, lename, leshortname, bic):
    print "Executing CreateLE %s for %s with %s shortname and %s bic" % (lename, participant, leshortname, bic)
    c = database.cursor()
    #c.execute('begin SWREF_OWNER.SWgro_ops.create_legal_entity(participant_name_in => :participant, le_name_in => :lename, le_short_name_in => :leshortname, bic_in => :bic);end;')
    sql = ('begin '
           'SWREF_OWNER.SWgro_ops.create_legal_entity(participant_name_in => :participant, le_name_in => :lename, le_short_name_in => :leshortname, bic_in => :bic);'
           'end;')
    kwargs = {'participant': participant[0],
              'lename': lename[0],
              'leshortname': leshortname[0],
              'bic': bic[0]}
    c.execute(sql, kwargs)
    c.execute('commit')
    c.close()

# Regulatory Reporting Section
def SetReportingClassification(
        bic,
        regimename,
        productname,
        classification,
        effectivedate,
        clearingexempt,
        affiliateind,
        foreignbranch,
        guaranteedind,
        substcompliance,
        clearingcategory):
    cmds = "bic",bic
    cmds += "regimename",regimename
    cmds += "productname",productname
    cmds += "classification",classification
    cmds += "effectivedate",effectivedate
    cmds += "clearingexempt",clearingexempt
    cmds += "affiliateind",affiliateind
    cmds += "foreignbranch",foreignbranch
    cmds += "guaranteedind",guaranteedind
    cmds += "substcompliance",substcompliance
    cmds += "clearingcategory",clearingcategory
    print "Executing SetReportingClassification with",cmds
    c = database.cursor()
    sql = ('begin '
               'SWREF_OWNER.SWROBOT.set_reporting_classification('
                   'gro_bic_in => :bic'
                   ',rgr_name_in => :regimename'
                   ',pg_name_in => :productname'
                   ',rrc_code_in => :classification'
                   ',effective_date_in => :effectivedate'
                   ',clearing_exempt_ind_in => :clearingexempt'
                   ',affiliate_ind_in => :affiliateind'
                   ',foreign_branch_ind_in => :foreignbranch'
                   ',guaranteed_ind_in => :guaranteedind'
                   ',subst_compliance_ind_in => :substcompliance'
                   ',clearing_category_ind_in => :clearingcategory);'
           'end;')
    kwargs = {'bic': bic[0],
              'regimename': regimename[0],
              'productname': productname[0],
              'classification': classification[0],
              'effectivedate': effectivedate[0],
              'clearingexempt': clearingexempt[0],
              'affiliateind': affiliateind[0],
              'foreignbranch': foreignbranch[0],
              'guaranteedind': guaranteedind[0],
              'substcompliance': substcompliance[0],
              'clearingcategory': clearingcategory[0]
              }
    c.execute(sql, kwargs)
    c.execute('commit')
    c.close()
	
def SetLEAdditionalRepoInfo(
        bic,
        regimename,
        productname,
        counterprtyorigin,
        rolerepparty,
        authorisedletype,
        authorisedlevalue):
    cmds = "bic",bic
    cmds += "regimename",regimename
    cmds += "productname",productname
    cmds += "counterprtyorigin",counterprtyorigin
    cmds += "rolerepparty",rolerepparty
    cmds += "authorisedletype",authorisedletype
    cmds += "authorisedlevalue",authorisedlevalue
    print "Executing SetLEAdditionalRepoInfo with",cmds
    c = database.cursor()
    sql = ('begin '
               'Swref_owner.swrobot.set_le_addl_repo_info('
                   'bic_in => :bic'
					',rgr_name_in => :regimename'
					',pg_name_in => :productname'
					',cpty_origin_in => :counterprtyorigin'
					',rparty_role_in => :rolerepparty'
					',auth_letype_in => :authorisedletype'
					',auth_levalue_in => :authorisedlevalue);'
           'end;')
    kwargs = {'bic': bic[0],
              'regimename': regimename[0],
              'productname': productname[0],
              'counterprtyorigin': counterprtyorigin[0],
              'rolerepparty': rolerepparty[0],
              'authorisedletype': authorisedletype[0],
              'authorisedlevalue': authorisedlevalue[0],
              }
    c.execute(sql, kwargs)
    c.execute('commit')
    c.close()	

def RemoveReportingClassification(bic, regimename, productname):
    cmds = "bic",bic
    cmds += "regimename",regimename
    cmds += "productname",productname
    print "Executing RemoveReportingClassification with",cmds
    c = database.cursor()
    sql = ('begin '
               'SWREF_OWNER.SWROBOT.remove_rpt_classification('
                   'gro_bic_in => :bic'
                   ',rgr_name_in => :regimename'
                   ',pg_name_in => :productname);'
           'end;')
    kwargs = {'bic': bic[0],
              'regimename': regimename[0],
              'productname': productname[0]
              }
    c.execute(sql, kwargs)
    c.execute('commit')
    c.close()

def SetLEIdentifier(bic, leiissuer, leidentifier,leitype):
    cmds = "bic",bic
    cmds += "leiissuer",leiissuer
    cmds += "leidentifier",leidentifier
    cmds += "leitype",leitype
    print "Executing SetLEIdentifierAndType with",cmds
    c = database.cursor()
    sql = ('begin '
               'SWREF_OWNER.SWROBOT.set_le_identifier('
                   'gro_bic_in => :bic'
                   ',lei_issuer_in => :leiissuer'
                   ',le_identifier_in => :leidentifier'
                   ',lei_type_name_in => :leitype);'
           'end;')
    kwargs = {'bic': bic[0],
              'leiissuer': leiissuer[0],
              'leidentifier': leidentifier[0],
              'leitype': leitype[0]
              }
    c.execute(sql, kwargs)
    c.execute('commit')
    c.close()

def RemoveLEIdentifier(bic, leiissuer):
    cmds = "bic",bic
    cmds += "leiissuer",leiissuer
    print "Executing RemoveLEIdentifier with",cmds
    c = database.cursor()
    sql = ('begin '
               'SWREF_OWNER.SWROBOT.remove_le_identifier('
                   'gro_bic_in => :bic'
                   ',lei_issuer_in => :leiissuer);'
           'end;')
    kwargs = {'bic': bic[0],
              'leiissuer': leiissuer[0]
              }
    c.execute(sql, kwargs)
    c.execute('commit')
    c.close()

def SetLECountry(bic, countrycode):
    cmds = "bic",bic
    cmds += "countrycode",countrycode
    print "Executing SetLECountry with",cmds
    c = database.cursor()
    sql = ('begin '
               'SWREF_OWNER.SWROBOT.set_le_country('
                   'gro_bic_in => :bic'
                   ',cou_code_in => :countrycode);'
           'end;')
    kwargs = {'bic': bic[0],
              'countrycode': countrycode[0]
              }
    c.execute(sql, kwargs)
    c.execute('commit')
    c.close()

def RemoveLECountry(bic, countrycode):
    cmds = "bic",bic
    cmds += "countrycode",countrycode
    print "Executing RemoveLECountry with",cmds
    c = database.cursor()
    sql = ('begin '
               'SWREF_OWNER.SWROBOT.remove_le_country('
                   'gro_bic_in => :bic'
                   ',cou_code_in => :countrycode);'
           'end;')
    kwargs = {'bic': bic[0],
              'countrycode': countrycode[0]
              }
    c.execute(sql, kwargs)
    c.execute('commit')
    c.close()

def SetReportProductPreference(bic, regimename, productgroup, generateUSI, maskLEI, determineJuris, reportingExclude, mandClearing, reportingRequired,omitcpty,defaultdestination):
    cmds = "bic",bic
    cmds += "regimename",regimename
    cmds += "productgroup",productgroup
    cmds += "generateUSI",generateUSI
    cmds += "maskLEI",maskLEI
    cmds += "determineJuris",determineJuris
    cmds += "reportingExclude",reportingExclude
    cmds += "mandClearing",mandClearing
    cmds += "reportingRequired",reportingRequired
    cmds += "omitcpty",omitcpty
    cmds += "defaultdestination",defaultdestination
    print "Executing SetReportProductPreference with",cmds
    c = database.cursor()
    sql = ('begin '
               'SWREF_OWNER.SWROBOT.set_report_pg_preference('
                   'gro_bic_in => :bic'
                   ',rgr_name_in => :regimename'
                   ',pg_name_in => :productgroup'
                   ',generate_usi_ind_in => :generateUSI'
                   ',mask_lei_ind_in => :maskLEI'
                   ',determine_juris_ind_in => :determineJuris'
                   ',reporting_excl_ind_in => :reportingExclude'
                   ',mandatory_clearing_ind_in => :mandClearing'
                   ',required_to_report_ind_in => :reportingRequired'
                   ',omit_cpty_usfin_ind_in => :omitcpty'
                   ',default_destination_in => :defaultdestination);'
           'end;')
    kwargs = {'bic': bic[0],
              'regimename': regimename[0],
              'productgroup': productgroup[0],
              'generateUSI': generateUSI[0],
              'maskLEI': maskLEI[0],
              'determineJuris': determineJuris[0],
              'reportingExclude': reportingExclude[0],
              'mandClearing': mandClearing[0],
              'reportingRequired': reportingRequired[0],
              'omitcpty': omitcpty[0],
              'defaultdestination': defaultdestination[0]
              }
    c.execute(sql, kwargs)
    c.execute('commit')
    c.close()

def RemoveReportProductPreference(bic, regimename, productgroup):
    cmds = "bic",bic
    cmds += "regimename",regimename
    cmds += "productgroup",productgroup
    print "Executing RemoveReportProductPreference with",cmds
    c = database.cursor()
    sql = ('begin '
               'SWREF_OWNER.SWROBOT.remove_report_pg_preference('
                   'gro_bic_in => :bic'
                   ',rgr_name_in => :regimename'
                   ',pg_name_in => :productgroup);'
           'end;')
    kwargs = {'bic': bic[0],
              'regimename': regimename[0],
              'productgroup': productgroup[0]
              }
    c.execute(sql, kwargs)
    c.execute('commit')
    c.close()

def SetReportTypePreference(bic, regimename, productgroup, reportType, templateType, tradeType, agreementType, earlyBrkSubmit, earlyCptySubmit, submitUnverified):
    cmds = "bic",bic
    cmds += "regimename",regimename
    cmds += "productgroup",productgroup
    cmds += "reportType",reportType
    cmds += "templateType",templateType
    cmds += "tradeType",tradeType
    cmds += "agreementType",agreementType
    cmds += "earlyBrkSubmit",earlyBrkSubmit
    cmds += "earlyCptySubmit",earlyCptySubmit
    cmds += "submitUnverified",submitUnverified
    print "Executing SetReportTypePreference with",cmds
    c = database.cursor()
    sql = ('begin '
               'SWREF_OWNER.SWROBOT.set_report_type_preference('
                   'gro_bic_in => :bic'
                   ',rgr_name_in => :regimename'
                   ',pg_name_in => :productgroup'
                   ',report_type_in => :reportType'
                   ',template_type_in => :templateType'
                   ',trade_type_in => :tradeType'
                   ',agreement_type_in => :agreementType'
                   ',early_brk_submit_ind_in => :earlyBrkSubmit'
                   ',early_cpty_submit_ind_in => :earlyCptySubmit'
                   ',submit_unverified_ind_in => :submitUnverified);'
           'end;')
    kwargs = {'bic': bic[0],
              'regimename': regimename[0],
              'productgroup': productgroup[0],
              'reportType': reportType[0],
              'templateType': templateType[0],
              'tradeType': tradeType[0],
              'agreementType': agreementType[0],
              'earlyBrkSubmit': earlyBrkSubmit[0],
              'earlyCptySubmit': earlyCptySubmit[0],
              'submitUnverified': submitUnverified[0]
              }
    c.execute(sql, kwargs)
    c.execute('commit')
    c.close()

def RemoveReportTypePreference(bic, regimename, productgroup, reportType, templateType, tradeType):
    cmds = "bic",bic
    cmds += "regimename",regimename
    cmds += "productgroup",productgroup
    cmds += "reportType",reportType
    cmds += "templateType",templateType
    cmds += "tradeType",tradeType
    print "Executing RemoveReportTypePreference with",cmds
    c = database.cursor()
    sql = ('begin '
               'SWREF_OWNER.SWROBOT.remove_report_type_preference('
                   'gro_bic_in => :bic'
                   ',rgr_name_in => :regimename'
                   ',pg_name_in => :productgroup'
                   ',report_type_in => :reportType'
                   ',template_type_in => :templateType'
                   ',trade_type_in => :tradeType);'
           'end;')
    kwargs = {'bic': bic[0],
              'regimename': regimename[0],
              'productgroup': productgroup[0],
              'reportType': reportType[0],
              'templateType': templateType[0],
              'tradeType': tradeType[0]
              }
    c.execute(sql, kwargs)
    c.execute('commit')
    c.close()

def SetReportETPreference(bic, productgroup, entityType, p43juris, p45juris):
    cmds = "bic",bic
    cmds += "productgroup",productgroup
    cmds += "entityType",entityType
    cmds += "p43juris",p43juris
    cmds += "p45juris",p45juris
    print "Executing SetReportETPreference with",cmds
    c = database.cursor()
    sql = ('begin '
               'SWREF_OWNER.SWROBOT.set_report_et_preference('
                   'gro_bic_in => :bic'
                   ',pg_name_in => :productgroup'
                   ',entity_type_in => :entityType'
                   ',p43_in_juris_in => :p43juris'
                   ',p45_in_juris_in => :p45juris);'
           'end;')
    kwargs = {'bic': bic[0],
              'productgroup': productgroup[0],
              'entityType': entityType[0],
              'p43juris': p43juris[0],
              'p45juris': p45juris[0]
              }
    c.execute(sql, kwargs)
    c.execute('commit')
    c.close()

def RemoveReportETPreference(bic, productgroup, entityType):
    cmds = "bic",bic
    cmds += "productgroup",productgroup
    cmds += "entityType",entityType
    print "Executing RemoveReportETPreference with",cmds
    c = database.cursor()
    sql = ('begin '
               'SWREF_OWNER.SWROBOT.remove_report_et_preference('
                   'gro_bic_in => :bic'
                   ',pg_name_in => :productgroup'
                   ',entity_type_in => :entityType);'
           'end;')
    kwargs = {'bic': bic[0],
              'productgroup': productgroup[0],
              'entityType': entityType[0]
              }
    c.execute(sql, kwargs)
    c.execute('commit')
    c.close()

def SetLELEReportAgree(bicA, bicB, regimename, productgroup, rcpoverride, rcptiebreak, masklei, ssprcp, sspfulldeleg, seedssp):
    cmds = "bicA",bicA
    cmds += "bicB",bicB
    cmds += "regimename",regimename
    cmds += "productgroup",productgroup
    cmds += "rcpoverride",rcpoverride
    cmds += "rcptiebreak",rcptiebreak
    cmds += "masklei",masklei
    cmds += "ssprcp",ssprcp
    cmds += "sspfulldeleg",sspfulldeleg
    cmds += "seedssp",seedssp   
    print "Executing SetLELEReportAgree with",cmds
    c = database.cursor()
    sql = ('begin '
           'SWREF_OWNER.SWROBOT.set_le_le_report_agree('
           'gro_a_bic_in => :bicA'
           ',gro_b_bic_in => :bicB'
           ',rgr_name_in => :regimename'
           ',pg_name_in => :productgroup'
           ',rcp_override_in => :rcpoverride'
           ',rcp_tie_break_in => :rcptiebreak'
           ',mask_le_ind_in => :masklei'
           ',ssp_rcp_ind_in => :ssprcp'
           ',ssp_full_deleg_ind_in => :sspfulldeleg'
           ',seed_for_ssp_ind_in => :seedssp);'           
           'end;')
    kwargs = {'bicA': bicA[0],
              'bicB': bicB[0],
              'regimename': regimename[0],
              'productgroup': productgroup[0],              
              'rcpoverride': rcpoverride[0],
              'rcptiebreak': rcptiebreak[0],
              'masklei': masklei[0],
              'ssprcp': ssprcp[0],
              'sspfulldeleg': sspfulldeleg[0],
              'seedssp': seedssp[0]             
              }
    c.execute(sql, kwargs)
    c.execute('commit')
    c.close()

def RemoveLELEReportAgree(bicA, bicB, regimename, productgroup):
    cmds = "bicA",bicA
    cmds += "bicB",bicB
    cmds += "regimename",regimename
    cmds += "productgroup",productgroup
    print "Executing RemoveLELEReportAgree with",cmds
    c = database.cursor()
    sql = ('begin '
               'SWREF_OWNER.SWROBOT.remove_le_le_report_agree('
                   'gro_a_bic_in => :bicA'
                   ',gro_b_bic_in => :bicB'
                   ',rgr_name_in => :regimename'
                   ',pg_name_in => :productgroup);'
           'end;')
    kwargs = {'bicA': bicA[0],
              'bicB': bicB[0],
              'regimename': regimename[0],
              'productgroup': productgroup[0]
              }
    c.execute(sql, kwargs)
    c.execute('commit')
    c.close()

def SetLELEReportAddRule(bicA, bicB, regimename, regulatorname, rulename, value):
    cmds = "bicA",bicA
    cmds += "bicB",bicB
    cmds += "regimename",regimename
    cmds += "regulatorname",regulatorname
    cmds += "rulename",rulename
    cmds += "value",value
    print "Executing SetLELEReportAddRule with",cmds
    c = database.cursor()
    sql = ('begin '
               'SWREF_OWNER.SWROBOT.set_le_le_report_add_rule('
                   'gro_a_bic_in => :bicA'
                   ',gro_b_bic_in => :bicB'
                   ',rgr_name_in => :regimename'
                   ',reg_name_in => :regulatorname'
                   ',rule_name_in => :rulename'
                   ',value_in => :value);'
           'end;')
    kwargs = {'bicA': bicA[0],
              'bicB': bicB[0],
              'regimename': regimename[0],
              'regulatorname': regulatorname[0],
              'rulename': rulename[0],
              'value': value[0]
              }
    c.execute(sql, kwargs)
    c.execute('commit')
    c.close()

def RemoveLELEReportAddRule(bicA, bicB, regimename, regulatorname, rulename):
    cmds = "bicA",bicA
    cmds += "bicB",bicB
    cmds += "regimename",regimename
    cmds += "regulatorname",regulatorname
    cmds += "rulename",rulename
    print "Executing RemoveLELEReportAddRule with",cmds
    c = database.cursor()
    sql = ('begin '
               'SWREF_OWNER.SWROBOT.remove_le_le_report_add_rule('
                   'gro_a_bic_in => :bicA'
                   ',gro_b_bic_in => :bicB'
                   ',rgr_name_in => :regimename'
                   ',reg_name_in => :regulatorname'
                   ',rule_name_in => :rulename);'
           'end;')
    kwargs = {'bicA': bicA[0],
              'bicB': bicB[0],
              'regimename': regimename[0],
              'regulatorname': regulatorname[0],
              'rulename': rulename[0]
              }
    c.execute(sql, kwargs)
    c.execute('commit')
    c.close()

def SetLELECollateral(bicA, bicB, productgroup, collateral, collatportid, masteragmttype, masteragmvers, masteragmdate):
    cmds = "bicA",bicA
    cmds += "bicB",bicB
    cmds += "productgroup",productgroup
    cmds += "collateral",collateral
    cmds += "collatportid",collatportid
    cmds += "masteragmttype",masteragmttype
    cmds += "masteragmvers", masteragmvers
    cmds += "masteragmdate",masteragmdate
    print "Executing SetLELECollateral with",cmds
    c = database.cursor()
    sql = ('begin '
             'SWREF_OWNER.SWROBOT.set_le_le_collateral('
             'gro_a_bic_in => :bicA'
             ',gro_b_bic_in => :bicB'
             ',pg_name_in => :productgroup'
             ',collateralisation_code_in  => :collateral'
             ',collateral_pf_id_in => :collatportid'
             ',master_agmt_type_in => :masteragmttype'
             ',master_agmt_version_in => :masteragmvers'
             ',master_agmt_date_in => :masteragmdate);'
             'end;')
    kwargs = {'bicA': bicA[0],
              'bicB': bicB[0],
              'productgroup': productgroup[0],
              'collateral': collateral[0],
              'collatportid': collatportid[0],
              'masteragmttype': masteragmttype[0],
              'masteragmvers': masteragmvers[0],
              'masteragmdate': masteragmdate[0]
              }
    c.execute(sql, kwargs)
    c.execute('commit')
    c.close()

def RemoveLELECollateral(bicA, bicB, productgroup, collateral):
    cmds = "bicA",bicA
    cmds += "bicB",bicB
    cmds += "productgroup",productgroup
    cmds += "collateral",collateral
    print "Executing RemoveLELECollateral with",cmds
    c = database.cursor()
    sql = ('begin '
               'SWREF_OWNER.SWROBOT.remove_le_le_collateral('
                   'gro_a_bic_in => :bicA'
                   ',gro_b_bic_in => :bicB'
                   ',pg_name_in => :productgroup'
                   ',collateralisation_code_in  => :collateral);'
           'end;')
    kwargs = {'bicA': bicA[0],
              'bicB': bicB[0],
              'productgroup': productgroup[0],
              'collateral': collateral[0],
              }
    c.execute(sql, kwargs)
    c.execute('commit')
    c.close()

def SetLERepRegimePrefs(bic, regime, corp_sector, eea_member, address1, address2, address3, address4, address5, address6):
    cmds = "bic",bic
    cmds += "regime",regime
    cmds += "corp_sector",corp_sector
    cmds += "eea_member",eea_member
    cmds += "address1",address1
    cmds += "address2",address2
    cmds += "address3",address3
    cmds += "address4",address4
    cmds += "address5",address5
    cmds += "address6",address6
    print "Executing SetLERepRegimePrefs with",cmds
    c = database.cursor()
    sql = ('begin '
          'SWREF_OWNER.SWROBOT.set_report_regime_preferences('
           'gro_bic_in => :bic'
           ',rgr_name_in => :regime'
           ',corporate_sector_in => :corp_sector'
           ',eea_member_ind_in => :eea_member'
           ',domicile_addr_line1_in => :address1'
           ',domicile_addr_line2_in => :address2'
           ',domicile_city_in => :address3'
           ',domicile_state_in => :address4'
           ',domicile_postal_code_in => :address5'
           ',domicile_cou_code_in => :address6);'
           'end;')
    
    kwargs = {'bic': bic[0],
              'regime': regime[0],
              'corp_sector': corp_sector[0],
              'eea_member': eea_member[0],
              'address1': address1[0],
              'address2': address2[0],
              'address3': address3[0],
              'address4': address4[0],
              'address5': address5[0],
              'address6': address6[0],
              }
    
    c.execute(sql, kwargs)
    c.execute('commit')
    c.close()

def RemoveLERepRegimePrefs(bic,regime):
    cmds = "bic",bic
    cmds += "regime",regime
    print "Executing RemoveLERepRegimePrefs with",cmds
    c = database.cursor()
    sql = ('begin '
               'SWREF_OWNER.SWROBOT.remove_rpt_regime_preferences('
                   'gro_bic_in => :bic'
                   ',rgr_name_in => :regime);'
           'end;')
    kwargs = {'bic': bic[0],
              'regime': regime[0]
              }
    c.execute(sql, kwargs)
    c.execute('commit')
    c.close()

def GrantBrokerCodeToLE(participant, code, le):
    print "Doing GrantBrokerCodeToLE for %s (%s, %s)" % (participant, code, le)
    #permission granted to T&H rigs to enable this to run - grant insert on group_brokers_load to swrobot;
    sql = """
    DECLARE
        group_id swref_owner.groups.id%%type;
        log_obj_inout swref_owner.swlog.log_obj_type ;
      BEGIN
        INSERT INTO swref_owner.group_brokers_load(code, broker_bic, rec_num) VALUES ('%s', '%s',1);

        swref_owner.swgro.get_pky_by_short_name('%s', group_id);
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
      END;""" % (code[0], le[0], participant[0])
    print 'SQL IS' ,sql
    c = database.cursor()
    c.execute(sql)
    c.execute('commit')

def AddProductClearingHouse(from_bic, to_bic, net_name, ch_bic, default):
    cmds = "from_bic",from_bic
    cmds += "to_bic",to_bic
    cmds += "net_name",net_name
    cmds += "ch_bic",ch_bic
    cmds += "default",default
    print "Executing AddProductClearingHouse with",cmds
    c = database.cursor()
    sql = ('begin '
               'SWREF_OWNER.SWROBOT.add_product_clearing_house('
                   'from_gro_bic_in => :from_bic'
                   ',to_gro_bic_in => :to_bic'
                   ',net_name_in => :net_name'
                   ',ch_gro_bic_in => :ch_bic'
                   ',default_ind_in  => :default);'
           'end;')
    kwargs = {'from_bic': from_bic[0],
              'to_bic': to_bic[0],
              'net_name': net_name[0],
              'ch_bic': ch_bic[0],
              'default': default[0],
              }
    c.execute(sql, kwargs)
    c.execute('commit')
    c.close()

def AddCHMembership(bic, bic_ch):
    cmds = "bic",bic
    cmds += "bic_ch",bic_ch
    print "Executing AddCHMembership with",cmds
    c = database.cursor()
    sql = ('begin '
               'SWREF_OWNER.SWROBOT.add_ch_membership('
                   'gro_bic_a_in => :bic'
                   ',gro_bic_b_in  => :bic_ch);'
           'end;')
    kwargs = {'bic': bic[0],
              'bic_ch': bic_ch[0],
              }
    c.execute(sql, kwargs)
    c.execute('commit')
    c.close()

def AddCHProductSupport(bic_ch, product):
    cmds = "bic_ch",bic_ch
    cmds += "product",product
    print "Executing AddCHProductSupport with",cmds
    c = database.cursor()
    sql = ('begin '
               'SWREF_OWNER.SWROBOT.add_ch_product_support('
                   'gro_bic_in => :bic_ch'
                   ',net_name_in  => :product);'
           'end;')
    kwargs = {'bic_ch': bic_ch[0],
              'product': product[0],
              }
    c.execute(sql, kwargs)
    c.execute('commit')
    c.close()
    
def AddClearingBrokerMapping(bic_le,bic_cb, bic_ch,default):
    cmds = "bic_le",bic_le
    cmds += "bic_cb",bic_cb
    cmds += "bic_ch",bic_ch
    cmds += "default",default
    print "Executing AddClearingBrokerMapping with",cmds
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
    print "Executing RemoveClearingBrokerMapping with",cmds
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

def SetReportingLocations(bic,regime,productgroup,location):
    #Add Canada Locations to the Canada reporting static
    cmds = "bic",bic
    cmds += "regime",regime
    cmds += "productgroup",productgroup
    cmds += "location",location
    print "Executing SetReportingLocations with",cmds
    c = database.cursor()
    sql = ('begin '
               'SWREF_OWNER.SWROBOT.set_report_pg_location('
                   'gro_bic_in => :bic'
                   ',rgr_name_in  => :regime'
                   ',pg_name_in => :productgroup'
                   ',rl_name_in  => :location);'
           'end;')
    kwargs = {'bic': bic[0],
              'regime': regime[0],
              'productgroup': productgroup[0],
              'location': location[0],
              }
    c.execute(sql, kwargs)
    c.execute('commit')
    c.close()

def RemoveReportingLocations(bic,regime,productgroup,location):
    #Remove all Canada Locations taken from the list held in the locations parameter
    #Placeholder to add more locations in 2015 once the rules for those locations have been finalised.
    #The 3 locations in place now are Quebec, Ontario and Manitoba
    cmds = "bic",bic
    cmds += "regime",regime
    cmds += "productgroup",productgroup

    c = database.cursor()
    for l in location:
        locs = "location",l
        print "Executing RemoveReportingLocations with",cmds,locs
        sql = ('begin '
               'SWREF_OWNER.SWROBOT.remove_report_pg_location('
                    'gro_bic_in => :bic'
                    ',rgr_name_in  => :regime'
                    ',pg_name_in => :productgroup'
                    ',rl_name_in => :l);'
                'end;')
        kwargs = {'bic': bic[0],
                  'regime': regime[0],
                  'productgroup': productgroup[0],
                  'l': l,
                  }
        c.execute(sql, kwargs)
        c.execute('commit')
    c.close()

def AddBookListToParticipant(participant_name, booklist_name):
    print "Executing AddBookListToParticipant %s from %s" % (participant_name, booklist_name)
    ExpandCallProc("SWREF_OWNER.SWrobot.add_book_list_to_part", participant_name, booklist_name)

def RemoveBookListFromParticipant(participant_name, booklist_name):

    cmds = "participant_name",participant_name
    cmds += "booklist_name",booklist_name

    print "Executing RemoveBookListFromParticipant with",cmds
    c = database.cursor()
    sql = ('begin '
               'SWREF_OWNER.SWROBOT.delete_object_sets('
                   'part_gro_short_name => :participant_name'
                   ',ot_name_in  => :Booktype'
                   ',list_name_in => :booklist_name);'
           'end;')
    kwargs = {'participant_name': participant_name[0],
              'booklist_name': booklist_name[0],
              'Booktype': 'Book'
              }
    c.execute(sql, kwargs)
    c.execute('commit')
    c.close()

def AddBookToBookList(participant_name, book_name, booklist_name):
    print "Executing AddBookToBookList %s booklist %s added with %s" % (participant_name, book_name, booklist_name)
    ExpandCallProc3('SWREF_OWNER.SWrobot.add_book_to_book_list', participant_name, book_name, booklist_name)

def RemoveBookFromBookList(participant_name, book_name, booklist_name):
    print "Executing RemoveBookFromBookList %s booklist %s added with %s"% (participant_name, book_name, booklist_name)
    ExpandCallProc3('SWREF_OWNER.SWrobot.del_book_from_book_list', participant_name, book_name, booklist_name)

def GrantBookListToUser(username, booklist_name):
    print "Executing GrantBookListToUser %s from %s" % (username, booklist_name)
    ExpandCallProc('SWREF_OWNER.SWrobot.grant_book_list_to_user', username, booklist_name)

def RevokeBookListFromUser(username, booklist_name):
    print "Executing RevokeBookListFromUser %s from %s" % (username, booklist_name)
    ExpandCallProc('SWREF_OWNER.SWrobot.revoke_book_list_from_user', username, booklist_name)

def AddProductListToParticipant(participant_name, product_list_name):
    print "Executing AddProductListToParticipant %s from %s" % (participant_name, product_list_name)
    ExpandCallProc('SWREF_OWNER.SWrobot.add_product_list_to_part', participant_name, product_list_name)

def RemoveProductListFromParticipant(participant_short_name, product_list_name):

    cmds = "participant_name",participant_short_name
    cmds += "product_list_name",product_list_name

    print "Executing RemoveProductListFromParticipant with",cmds
    c = database.cursor()
    sql = ('begin '
               'SWREF_OWNER.SWROBOT.delete_object_sets('
                   'part_gro_short_name => :participant_short_name'
                   ',ot_name_in  => :ProductType'
                   ',list_name_in => :product_list_name);'
           'end;')
    kwargs = {'participant_short_name': participant_short_name[0],
              'product_list_name': product_list_name[0],
              'ProductType': 'Product'
              }
    c.execute(sql, kwargs)
    c.execute('commit')
    c.close()

def GrantProductListToUser(username, productlist_name):
    print "Executing GrantProductListToUser %s from %s" % (username, productlist_name)
    ExpandCallProc('SWREF_OWNER.SWrobot.grant_product_list_to_user', username, productlist_name)

def RevokeProductListFromUser(username, productlist_name):
    print "Executing RevokeProductListFromUser %s from %s" % (username, productlist_name)
    ExpandCallProc('SWREF_OWNER.SWrobot.revoke_product_list_from_user', username, productlist_name)

def DeleteBookFromParticipant(participant_short_name, book_name):
    print "Executing DeleteBookFromParticipant %s from %s" % (participant_short_name, book_name)
    ExpandCallProc('SWREF_OWNER.SWrobot.delete_book_from_participant', participant_short_name, book_name)

def AddProductIntoProductList(participant, product_list, product):
    print "Executing AddProductIntoProductList %s %s %s" % (participant, product_list, product)
    ExpandCallProc3('SWREF_OWNER.SWrobot.add_prod_to_prodlist', participant, product_list, product)

def RemoveProductFromProductList(participant, product_list, product):
    print "Executing RemoveProductFromProductList %s %s %s" % (participant, product_list, product)
    ExpandCallProc3('SWREF_OWNER.SWrobot.remove_prod_from_prodlist', participant, product_list, product)

