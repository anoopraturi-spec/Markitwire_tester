"""Functions implementing DB operations
(Python port of db_ops20.sbl from Ian)

! NOTICE ! Don't trust these functions as safe for providing input data
           from users - probably cx_Oracle's cursor.execute should escape
           arguments properly, but I'm not sure about it
           """

try:
    from uuid import uuid4
    import ConfigParser
    import cx_Oracle
    import os
    mod_loaded = True
except ImportError:
    print 'Error detected while trying to import modules'
    mod_loaded = False

DEFAULT_COMMUNITY_CONFIG="default_community.ini"
communityDict={}

database = None

def change_db(dbname):
    try:
        global database
        if database:
            database.close()
        database = cx_Oracle.connect('SWROBOT/SWROBOT@'+dbname)
    except Exception as e:
        print 'An error occurred: %s\n' % e

class MyParser(ConfigParser.ConfigParser):
    def as_dict(self):
        d = dict(self._sections)
        for k in d:
            d[k] = dict(self._defaults, **d[k])
            d[k].pop('__name__', None)
        return d 
    
def GetConfigDict(filename):
    p = MyParser()
    # read defaults first
    if os.path.isfile(DEFAULT_COMMUNITY_CONFIG): 
        print DEFAULT_COMMUNITY_CONFIG +" file exists"
    else: 
        print "Warning " + DEFAULT_COMMUNITY_CONFIG +" file does not exists"
    p.read(DEFAULT_COMMUNITY_CONFIG)
    print "Loading Config file: " + filename
    p.read(filename)
    return p.as_dict()

def GetPartConfig():
    l = []
    for k,v in communityDict["participant"].items():
        l.append(k + " => " + v)
    s = ",".join(l)
    return s    

def GetCommunityConfig():
    l = [(k, int(v)) for k, v in communityDict["community"].iteritems()]
    #NOT REALLY NEEDED
    #remove participants with 0 from the list
    #for i,(t) in enumerate(l):
    #    if t[1] == 0:
    #        del l[i]
    #NOT REALLY NEEDED
    print "Using Community Config: " + str(l) 
    return l    

def ParticipantSQL(gst, prefix, partcount, kwargs_out):
    uuid = str(uuid4()).replace('-','_')
    for k, a in {'gst': gst,
                 'prefix': prefix,
                 'partcount': partcount}.iteritems():
        kwargs_out[k+uuid] = a
    return ("SWREF_OWNER.swcommunity.ins(" + GetPartConfig() + ");").replace('UUID', uuid)

def CreateCommunity(prefix, COMMUNITY_CONFIG):
    print 'Creating community %s' % prefix
    kwargs = {}
    global communityDict
    if os.path.isfile(COMMUNITY_CONFIG): print COMMUNITY_CONFIG +" file exists"
    communityDict = GetConfigDict(COMMUNITY_CONFIG)
    sql = ("declare "
           "result_out NUMBER;"
           "begin " + \
           ''.join(ParticipantSQL(gst, prefix, partcount, kwargs) for (gst, partcount) in GetCommunityConfig() ) + \
           ' end;')
    cursor = database.cursor()
    print "SQL code used: "
    print sql
    try:
        cursor.execute(sql, **kwargs)
    except Exception as e:
        print 'An error occurred: %s\n' % e

def DeleteCommunity(prefix):
    print 'Delete community %s' % prefix
    parttypes = ("bank","broker","enduser","dataprovider","singlesided","clearinghouse")
    for parttype in parttypes:
        for num in range(26):
            participantName = prefix + parttype + chr(65+num)
            DeleteParticipant(participantName)

def DeleteParticipant(participant_name):
    print 'Delete participant %s' % participant_name
    cursor = database.cursor()
    try:
        cursor.callproc('SWAPP_Owner.swcommunity.del', [participant_name])
        cursor.callproc('SWREF_Owner.swcommunity.del', [participant_name])
    except Exception as e:
        print 'An error occurred: %s\n' % e

def MakeUserAI(username):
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

        for i, (part, kwargs) in enumerate(zip(self._parts, self._kwargs)):
            if not part:
                # last one may be empty
                continue
        #print 'Executing block %s/%s...' % (i+1, len(self._parts))
            sql = ' '.join(['begin'] + part + ['end;'])
            sql2 = sql
            cursor = database.cursor()
            for key, value in kwargs.iteritems():
                sql2 = sql2.replace(key, value)
            print sql2
            try:
                cursor.execute(sql, **kwargs)
                cursor.execute('commit')
            except cx_Oracle.DatabaseError, e:
                print e.args[0].message.split('\n')[0]
            cursor.close()

def ExpandCallProcSingleExe(procname, args1, args2):
    cursor = database.cursor()
    sql = ""
    sql = ('begin ' + procname + '(:garLe1, :gerLe1); end;')
    for a1 in args1:
        for a2 in args2:
            kwargs = {'garLe1': a1, 'gerLe1': a2}
            try:
                cursor.execute(sql, kwargs)
            except cx_Oracle.DatabaseError, e:
                if e.args[0].code == 20001:
                    pass
                    #print "expected: " + e.args[0].message
                elif e.args[0].code == 20002:
                    pass
                    #print "expected: " + e.args[0].message
                else:
                    print e.args[0].message.split('\n')[0]
    cursor.execute('commit')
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

def Grant2WayLEPermissions(granteebics, grantorbics):
    print "Doing Grant2WayLE between %s and %s" % (granteebics, grantorbics)
    ExpandCallProc("SWREF_OWNER.SWggp_ops.grant_2wayle_permission", granteebics+grantorbics, grantorbics+granteebics)

def TryGrant2WayLEPermissions(granteebics, grantorbics):
    print "Doing Grant2WayLE between %s and %s" % (granteebics, grantorbics)
    ExpandCallProcSingleExe("SWREF_OWNER.SWggp_ops.grant_2wayle_permission", granteebics+grantorbics, grantorbics+granteebics)

def GrantPermissions(userorgroups, permissions):
    print "Doing GrantPermissions %s to %s" % (permissions, userorgroups)
    ExpandCallProc("SWREF_OWNER.swrobot.grant_fpt_to_user", userorgroups, permissions)

def GrantPermissionsLists(userorgroups, permissions_lists):
    print "Doing GrantPermissionsLists %s to %s" % (permissions_lists, userorgroups)
    ExpandCallProc("SWREF_OWNER.swrobot.grant_fpt_list_to_user", userorgroups, permissions_lists)

def GrantProductsToUser(userorgroups, products):
    print "Doing GrantProductsToUser %s to %s" % (products, userorgroups)
    ExpandCallProc("swref_owner.swrobot.grant_product_to_user", userorgroups, products)

def GrantBooks(userorgroups, books):
    print "Doing GrantBooks %s to %s" % (books, userorgroups)
    ExpandCallProc("SWREF_OWNER.SWrobot.grant_book_to_user", userorgroups, books)

def AddUsersDefaultBooks(userorgroups, books):
    print "Doing AddUsersDefaultBooks %s to %s" % (books, userorgroups)
    ExpandCallProc("SWREF_OWNER.swsdb_ops.insert_su_by_name_def_books", userorgroups, books)

def EnableGroups(groups):
    print "Doing EnableGroups %s" % (groups,)
    c = database.cursor()
    for g in groups:
        c.execute('begin SWREF_OWNER.SWgro_ops.enable_group(group_name_in => :name); end;', name=g)
    c.execute('commit')
    c.close()

def ActivateUsers(users):
    print "Doing ActivateUsers %s" % (users,)
    c = database.cursor()
    for u in users:
        c.execute('begin SWREF_OWNER.SWsu_ops.activate_user(su_username_in => :name); end;', name=u)
    c.execute('commit')
    c.close()

def SetUserAttribute(userName, attrName, attrValue):
    c = database.cursor()
    id = c.callproc('SWREF_OWNER.swsu.get_pky_by_username', [userName, ' '*256])[1]
    c.callproc('SWREF_owner.swsgav_ops.set_user_attr', [id, attrName, attrValue, 'F', ' '*256])
    c.execute('commit')

def GetUserAttribute(userName, attrName):
    c = database.cursor()
    id = c.callproc('SWREF_OWNER.swsu.get_pky_by_username', [userName, ' '*256])[1]
    print c.callfunc('SWREF_OWNER.swsgav_ops.user_attr_value', cx_Oracle.FIXED_CHAR, [id, attrName, True])

def GrantIG(igName, userName):
    c = database.cursor()
    c.callproc('SWREF_OWNER.SWig_ops.grant_ig', [igName, userName])
    c.execute('commit')

def SubscribeIG(igName, userName):
    c = database.cursor()
    c.callproc('SWREF_OWNER.SWig_ops.subscribe_user_ig', [igName, userName])
    c.execute('commit')

def CreateIG(participantName, igName, igShortName):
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
    print "Doing SetPartAttribute %s to %s for %s" % (attrName, attrValue, partName)
    ExpandCallProc3("swref_owner.swrobot.set_attr", partName, attrName, attrValue)
    
#SBS Stuff
def RevokePermissions(userorgroups, permissions):
    print "Doing RevokePermissions %s from %s" % (permissions, userorgroups)
    ExpandCallProc("SWREF_OWNER.swrobot.revoke_fpt_from_user", userorgroups, permissions)
    # ExpandCallProc("SWREF_OWNERswsgav_ops.revoke_permission", permission, userorgroups)

def GrantTradeSourceToUser(users, tradesources):
    print "Doing GrantTradeSourceToUser %s to %s" % (tradesources, users)
    ExpandCallProc("SWREF_OWNER.swrobot.grant_ts_to_user", users, tradesources)
    # ExpandCallProc("swgts_ops.grant_tradesource", users, tradesources)

def RevokeTradeSourceFromUser(users, tradesources):
    print "Doing RevokeTradeSourceFromUser %s from %s" % (tradesources, users)
    ExpandCallProc("SWREF_OWNER.swrobot.revoke_ts_from_user", users, tradesources)
    # ExpandCallProc("swgts_ops.revoke_tradesource", users, tradesources)
    
def GrantTradeSourceToPart(parts, tradesources):
    print "Doing GrantTradeSourceToPart %s to %s" % (tradesources, parts)
    ExpandCallProc("SWREF_OWNER.swrobot.grant_ts_to_part", parts, tradesources)
    # ExpandCallProc("swgts_ops.grant_tradesource", parts, tradesources)

def RevokeTradeSourceFromPart(parts, tradesources):
    print "Doing RevokeTradeSourceFromPart %s from %s" % (tradesources, parts)
    ExpandCallProc("SWREF_OWNER.swrobot.revoke_ts_from_part", parts, tradesources)
    # ExpandCallProc("swgts_ops.revoke_tradesource", parts, tradesources)
    
def GrantProductToPart(part, products):
    print "Doing GrantProductToPart %s to %s" % (products, part)
    ExpandCallProc("SWREF_OWNER.swrobot.grant_product_to_part", part, products)
    # ExpandCallProc("swnet_ops.grant_product", part, products)
 
def RevokeProductFromUser(user, products):
    print "Doing RevokeProductFromUser %s from %s" % (products, user)
    ExpandCallProc("SWREF_OWNER.swrobot.revoke_product_from_user",user, products)
    # ExpandCallProc("swnet_ops.revoke_product", user, products)
    
def RevokeProductFromPart(part, products):
    print "Doing RevokeProductFromPart %s from %s" % (products, part)
    ExpandCallProc("SWREF_OWNER.swrobot.revoke_product_from_part", part, products)
    # ExpandCallProc("swnet_ops.revoke_product", part, products)
    
def GrantBrokercode(userorgroups, brokercode):
    print "Doing GrantBrokercode %s to %s" % (brokercode, userorgroups)
    ExpandCallProc("SWREF_OWNER.swgbr_ops.grant_brokercode", userorgroups, brokercode)
    
def RevokeBrokercode(userorgroups, brokercode):
    print "Doing RevokeBrokerCode %s from %s" % (brokercode, userorgroups)
    ExpandCallProc("SWREF_OWNER.swgbr_ops.revoke_brokercode", userorgroups, brokercode)
    
def SetUsersTradeInputType(users, tit):
    print "Doing SetUsersTradeInputType %s to %s" % (tit, users)
    ExpandCallProc("SWREF_OWNER.swrobot.set_su_trade_input_type", users, tit)
    # ExpandCallProc("SWREF_OWNER.SWsu_ops.set_su_trade_input_type", users, tit)
   
def GrantDataSource(part, datasrc):
    print "Doing GrantDataSource %s to %s" % (datasrc, part)
    ExpandCallProc("SWREF_OWNER.swrobot.grant_res_to_part", part, datasrc)
    # ExpandCallProc("swsrp_ops.grant_permission", part, datasrc, bool2TF(makeDefault), bool2TF(makePreferred)
    
def SetDefaultClearingHouse(frombics, tobics, clearinghouse, product):
    print "Doing SetDefaultClearingHouse %s for %s and %s for %s" % (clearinghouse, frombics, tobics, product)
    ExpandCallProc("SWREF_OWNER.SWggdv_ops.set_default_clearing_house", frombics, tobics, product, clearinghouse)
    
def GrantClearingHouseProduct(CHbic, products):
    print "Doing GrantClearingHouseProduct on %s for %s" % (CHbic, products)
    # CallProc("SWREFOWNER.swrobot.add_ch_product_support", CHbic, products)

def GrantClearingHouseMembership(CHbic, bic):
    print "Doing GrantClearingHouseMembership to %s for %s" % (CHbic, bic)
    # CallProc("SWREF_OWNER.swrobot.add_ch_membership", bic, CHbic)
    
def SetDefaultClearingHouse72(frombic, tobic, product, CHbic):
    print "Doing SetDefaultClearingHouse72 with %s between %s and %s on %s" % (CHbic, frombic, tobic, product)
    # CallProc("SWREF_OWNER.swrobot.add_product_clearing_house", frombic, tobic, product, CHbic, "T")
    
def SetMasterConfirmationDate(GrantorBIC, GranteeBIC, MDTName, NETName, MasterConfirmDate, DetailsType=None, DetailsText=None):
    print "Doing SetMasterConfirmationDate %s between %s and %s" % (MDTName, GrantorBIC, GranteeBIC)
    ExpandCallProc7("SWREF_OWNER.swrobot.set_master_confirmation_date", GrantorBIC, GranteeBIC, MDTName, NETName, MasterConfirmDate, DetailsType, DetailsText)

def ClearMasterConfirmationDates(partName):
    print "Doing ClearMasterConfirmationDates for %s" % (partName)
    ExpandCallProc1("SWREF_OWNER.swrobot.clear_master_conf_dates", partName)
    
def SetUserAttr(userName, AttributeName, value):
    print "Doing SetUserAttr %s to %s for %s" % (AttributeName, value, userName)
    ExpandCallProc3("SWREF_OWNER.swrobot.set_user_attr", userName, AttributeName, value)
    # ExpandCallProc("swrobot.set_user_attr", userName, AttributeName, value)
    
def ChangeLESubType(LEName, gst):
    print "Doing ChangeLESubType to %s for %s" % (gst, LEName)
    ExpandCallProc("SWgstg_ops.change_group_sub_type_groups", LEName, gst)
    
def GrantLEToIGByProd(LEName, ProdName, IGName):
    print "Doing GrantLEToIGByProd for %s to %s by %s" % (LEName, IGName, ProdName)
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
           'SWggp_ops.grant_int_authorisation(grantor_le_shortname_in => :leshortname, net_name_in => :dbproductname, grantee_int_shortname_in => igshortname);'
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
