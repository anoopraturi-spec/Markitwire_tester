"""Script creating Testing participants and users
By default it creates:
 5 banks
 5 brokers
 5 endusers
 5 dataproviders
 5 singlesided
 2 clearinghouses

 5 legal entities
 
 5 dealsink users
 5 dealerapi users
 5 reroapi
 5 tracker
 5 trader1 users
 5 trader2 users
 5 viewers
 5 brokerapi users
 5 brokergui users
 5 eutraders
 5 euviewers
 5 euadministrators
 5 eu admin auth only
 1 ss user
 1 ss viewer
 2 clearing house users
 
 5 books
 5 broker codes

After creation it will permission the following:
 - Grant 2Way Permission between all legal entities
 - Grant 'Book1' to all users

The script purposely does not set any product or functional permissions
This is so users are forced to create a complete QTP permission file in order to run any tests.
"""

from db_ops_new import CreateCommunity, change_db, Grant2WayLEPermissions, TryGrant2WayLEPermissions, GrantBooks, DeleteCommunity
#import os
import time
import sys

def PermissionGrant2WayLEForCommunity(communityPrefix,communityConfig):
    print time.ctime(), 'Permissioning community with prefix: ', communityPrefix
    
    
    #Build up list of Legal entities in default community
    bics = []
    for j in xrange(5):
        ### [communityPrefix][x]bank[y]:
        for k in xrange(1, 6):
            ### [communityPrefix][x]BKLE[y][i]
            bics.append(communityPrefix + "BKLE" + chr(65+j) + str(k))
            bics.append(communityPrefix + "EULE" + chr(65+j) + str(k))
            bics.append(communityPrefix + "SSLE" + chr(65+j) + str(k))
        bics.append(communityPrefix + "BRLE" + chr(65+j) + '1')
    #for j in xrange(2):
        #for k in xrange(1, 6):
            # Only 2 clearing house participants
            #bics.append(communityPrefix + "CHLE" + chr(65+j) + str(k))
    print time.ctime(), 'Setting 2Way permissions for: ', bics
    if communityConfig == "":
        Grant2WayLEPermissions(bics, bics)
    else:
        # if custom LE's then try setting 2way permission to each one individually ignoring errors when they dont exist 
        TryGrant2WayLEPermissions(bics, bics)

def PermissionGrantBooksForCommunity(communityPrefix):
    print time.ctime(), 'Permissioning Books for community with prefix: ', communityPrefix
    
    #Users
    users = []
    for j in xrange(5):
        ### [communityPrefix][x]bank[y]:
        for k in xrange(1, 6):
            users.append(communityPrefix + "bank" + chr(65+j) + "t1" + str(k))
            users.append(communityPrefix + "bank" + chr(65+j) + "t2" + str(k))
            users.append(communityPrefix + "bank" + chr(65+j) + "dapi" + str(k))
            users.append(communityPrefix + "bank" + chr(65+j) + "ds" + str(k))
            users.append(communityPrefix + "bank" + chr(65+j) + "rapi" + str(k))
            users.append(communityPrefix + "bank" + chr(65+j) + "tk" + str(k))
            users.append(communityPrefix + "bank" + chr(65+j) + "vw" + str(k))
            users.append(communityPrefix + "enduser" + chr(65+j) + "eua" + str(k))
            users.append(communityPrefix + "enduser" + chr(65+j) + "euaao" + str(k))
            users.append(communityPrefix + "enduser" + chr(65+j) + "eut" + str(k))
            users.append(communityPrefix + "enduser" + chr(65+j) + "euv" + str(k))
            users.append(communityPrefix + "broker" + chr(65+j) + "br" + str(k))
            users.append(communityPrefix + "broker" + chr(65+j) + "brg" + str(k))
        # SingleSided participants only have 1 user of each type
        users.append(communityPrefix + "singlesided" + chr(65+j) + "ssu1")
        users.append(communityPrefix + "singlesided" + chr(65+j) + "ssv1")
    for j in xrange(2):
        for k in xrange(1, 2):
            # ClearingHouse participants only have 2 ch users
            users.append(communityPrefix + "clearinghouse" + chr(65+j) + "ch" + str(k))
        for k in xrange(1, 6):
            users.append(communityPrefix + "clearinghouse" + chr(65+j) + "ds" + str(k))
        
    print time.ctime(), 'Granting Book1 to: ', users
    GrantBooks(users, ["Book1"])
    
    
def main():
    # print command line arguments
    #for arg in sys.argv[1:]:
    #    print arg   
        
    # setting defaults
    action = "CREATE"
    communityConfig = ""
    
    debug = 0
    
    if debug:
        database = "TST01MSV"
        communityPrefix = "TMP45"
        action = "SETPERMISSIONS"
        communityConfig = "production_community.ini"
    else:
        if (len(sys.argv) > 1):
            database = sys.argv[1]
            if (len(sys.argv) > 2):
                communityPrefix = sys.argv[2]
                if (len(sys.argv) > 3):
                    action = sys.argv[3]
                    if (len(sys.argv) > 4):
                        communityConfig = sys.argv[4]    
            
            else:
                print "usage: pyCommunity.py DBNAME CommunityPrefix Action(CREATE,DELETE,DELETEDEALS) ConfigFile"
                print "example usage: pyCommunity.py TST01MSV TST001 CREATE small_community.ini"   
                return
        else:
            print "usage: pyCommunity.py DBNAME CommunityPrefix Action(CREATE,DELETE,DELETEDEALS) ConfigFile"
            print "example usage: pyCommunity.py TST01MSV TST001 CREATE small_community.ini"
            return
            
    print time.ctime(), 'Using database: ', database
    change_db(database)
    
    if action == "CREATE": 
        CreateCommunity(communityPrefix, communityConfig)
        PermissionGrant2WayLEForCommunity(communityPrefix,communityConfig)
        #NOT NEEDED PermissionGrantBooksForCommunity(communityPrefix)
    elif action == "DELETE": DeleteCommunity(communityPrefix)
    elif action == "DELETEDEALS": DeleteCommunity(communityPrefix)
    elif action == "SETPERMISSIONS": 
        PermissionGrant2WayLEForCommunity(communityPrefix,communityConfig)
        PermissionGrantBooksForCommunity(communityPrefix)
    else: print "unknown action " + action

    print "Finished"
    
    
if __name__ == "__main__":
    main()

