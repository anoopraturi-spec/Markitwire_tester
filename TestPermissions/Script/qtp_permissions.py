"""Script settings permissions used for QTP tests"""

from optparse import OptionParser
import sys
import db_ops

import csv
import inspect
import os

def main():
    parser = OptionParser()
    parser.add_option('-d', '--database', dest='db', help='Database to use (default=TST04MSV)', default='TST04MSV')
    #parser.add_option('-f', '--permfile', dest='permfile', help='Full path to Permission setting file', action='store', type='string', default='C:\\perforce\\testing\\MarkitWire_QTP\\TestPermissions\\Testing\\AllPyapiFuncs.csv')
    parser.add_option('-f', '--permfile', dest='permfile', help='Full path to Permission setting file', action='store', type='string', default=r'N:\perforce\testing\MarkitWire_QTP\TestPermissions\Testing\UnitTest_PostConvertPermissions.csv')

    (options, args) = parser.parse_args()

    # Connect to required DB
    print "Using DB: " + options.db
    db_ops.change_db(options.db)
    
    # Need to check permfile exists
    if os.path.isfile(options.permfile): 
        print "Using Permission File: " + options.permfile
    else: 
        print "Error: " + options.permfile +" file does not exist"
    
    # Read in Permissions file
    f = open(options.permfile, 'rt')
    try:
        reader = csv.reader(f)
        for row in reader:
            try:
                if row: #if not blank line
                    function = row[0]
                    if function == "":
                        pass #line with just commas in
                        
                    elif function[0] == "'":
                        print "Comment: " + str(row)

                    # Depending on the function in the row call different functions in the db_ops library
    
                    # Participant Section
                    # def AddBookToPartcpt(partcptname, bookname):
                    elif function == "AddBookToPartcpt":
                        db_ops.AddBookToPartcpt([row[1]], [row[2]])
                    
                    # def SetPartAttribute(partName, attrName, attrValue):
                    elif function == "SetPartAttribute":
                        db_ops.SetPartAttribute([row[1]], [row[2]], [row[3]])
    
                    # Legal Entities Section
                    # def Grant2WayLEPermissions(granteebics, grantorbics):
                    elif function == "Grant2WayLEPermissions":
                        db_ops.Grant2WayLEPermissions([row[1]], [row[2]])

                    # def SetLEAttribute(leName, attrName, attrValue):
                    elif function == "SetLEAttribute":
                        db_ops.SetLEAttribute([row[1]], [row[2]], [row[3]])

                    # def RemoveLEAttribute(leName, attrName):
                    elif function == "RemoveLEAttribute":
                        db_ops.RemoveLEAttribute([row[1]], [row[2]])
                        
                    # Interest Group Section
                    # def CreateIG(participantName, igName, igShortName):
                    elif function == "CreateIG":
                        db_ops.CreateIG([row[1]], [row[2]], [row[3]])
                        
                    # def EnableGroups(groups):
                    elif function == "EnableGroups":
                        db_ops.EnableGroups([row[1]])
                        
                    # def GrantIG(igName, userName):
                    elif function == "GrantIG":
                        db_ops.GrantIG([row[1]], [row[2]])
                        
                    # def RevokeIG(igName, userName):
                    elif function == "RevokeIG":
                        db_ops.RevokeIG([row[1]], [row[2]])
                        
                    # def SubscribeIG(igName, userName):
                    elif function == "SubscribeIG":
                        db_ops.SubscribeIG([row[1]], [row[2]])
                        
                    # def UnSubscribeIG(igName, userName):
                    elif function == "UnSubscribeIG":
                        db_ops.UnSubscribeIG([row[1]], [row[2]])
    
                    #def SetIGTradeInputType(ig, tit):
                    elif function == "SetIGTradeInputType":
                        db_ops.SetIGTradeInputType([row[1]], [row[2]])
    
                    # Users
                    # def MakeUserAI(username):
                    elif function == "MakeUserAI":
                        db_ops.MakeUserAI([row[1]])
    
                    # def GrantPermissions(userorgroups, permissions):
                    elif function == "GrantPermissions":
                        db_ops.GrantPermissions([row[1]], [row[2]])
                        
                    # def GrantPermissionsLists(userorgroups, permissions_lists):
                    elif function == "GrantPermissionsLists":
                        db_ops.GrantPermissionsLists([row[1]], [row[2]])
  
                    # def RevokePermissionsLists(userorgroups, permissions_lists):
                    elif function == "RevokePermissionsLists":
                        db_ops.RevokePermissionsLists([row[1]], [row[2]]) 
                        
                    # def GrantProductsToUser(userorgroups, products):
                    elif function == "GrantProductsToUser":
                        db_ops.GrantProductsToUser([row[1]], [row[2]])
                        
                    # def GrantBooks(userorgroups, books):
                    elif function == "GrantBooks":
                        db_ops.GrantBooks([row[1]], [row[2]])
                        
                    # def RevokeBooks(userorgroups, books):
                    elif function == "RevokeBooks":
                        db_ops.RevokeBooks([row[1]], [row[2]])
                        
                    # def AddUsersDefaultBooks(userorgroups, books):
                    elif function == "AddUsersDefaultBooks":
                        db_ops.AddUsersDefaultBooks([row[1]], [row[2]])
    
                    # def ActivateUsers(users):
                    elif function == "ActivateUsers":
                        db_ops.ActivateUsers([row[1]])
                        
                    # def SetUserAttribute(userName, attrName, attrValue):
                    elif function == "SetUserAttribute":
                        db_ops.SetUserAttribute([row[1]], [row[2]], [row[3]])
                        
                    #def GetUserAttribute(userName, attrName):
                    elif function == "GetUserAttribute":
                        db_ops.GetUserAttribute([row[1]], [row[2]])
    
                    #def RevokePermissions(userorgroups, permissions):
                    elif function == "RevokePermissions":
                        db_ops.RevokePermissions([row[1]], [row[2]])
    
                    #def GrantTradeSourceToUser(users, tradesources):
                    elif function == "GrantTradeSourceToUser":
                        db_ops.GrantTradeSourceToUser([row[1]], [row[2]])
    
                    #def RevokeTradeSourceFromUser(users, tradesources):
                    elif function == "RevokeTradeSourceFromUser":
                        db_ops.RevokeTradeSourceFromUser([row[1]], [row[2]])
    
                    #def GrantTradeSourceToPart(parts, tradesources):
                    elif function == "GrantTradeSourceToPart":
                        db_ops.GrantTradeSourceToPart([row[1]], [row[2]])
    
                    #def RevokeTradeSourceFromPart(parts, tradesources):
                    elif function == "RevokeTradeSourceFromPart":
                        db_ops.RevokeTradeSourceFromPart([row[1]], [row[2]])
    
                    #def GrantProductToPart(part, products):
                    elif function == "GrantProductToPart":
                        db_ops.GrantProductToPart([row[1]], [row[2]])
    
                    #def RevokeProductFromUser(user, products):
                    elif function == "RevokeProductFromUser":
                        db_ops.RevokeProductFromUser([row[1]], [row[2]])
    
                    #def RevokeProductFromPart(part, products):
                    elif function == "RevokeProductFromPart":
                        db_ops.RevokeProductFromPart([row[1]], [row[2]])
    
                    #def GrantBrokercode(userorgroups, brokercode):
                    elif function == "GrantBrokercode":
                        db_ops.GrantBrokercode([row[1]], [row[2]])

                    #def GrantBrokerCodeToLE(Part, brokercode,bics):
                    elif function == "GrantBrokerCodeToLE":
                        db_ops.GrantBrokerCodeToLE([row[1]], [row[2]], [row[3]])

                    #def RevokeBrokercode(userorgroups, brokercode):
                    elif function == "RevokeBrokercode":
                        db_ops.RevokeBrokercode([row[1]], [row[2]])
                        
                    #def SetUsersTradeInputType(users, tit):
                    elif function == "SetUsersTradeInputType":
                        db_ops.SetUsersTradeInputType([row[1]], [row[2]])
    
                    #def GrantDataSource(part, datasrc, makeDefault=0, makePreferred=0):
                    elif function == "GrantDataSource":
                        db_ops.GrantDataSource([row[1]], [row[2]])

                    ##  Clearing Section

                    ##def SetDefaultClearingHouse(frombics, tobics, clearinghouse, product):
                    #elif function == "SetDefaultClearingHouse":
                    #    db_ops.SetDefaultClearingHouse([row[1]], [row[2]], [row[3]], [row[4]])
    
                    #def GrantClearingHouseProduct(CHbic, products):
                    elif function == "GrantClearingHouseProduct":
                        db_ops.GrantClearingHouseProduct([row[1]], [row[2]])
    
                    #def GrantClearingHouseMembership(CHbic, bic):
                    elif function == "GrantClearingHouseMembership":
                        db_ops.GrantClearingHouseMembership([row[1]], [row[2]])

                    #def SetDefaultClearingHouse(frombic, tobic, product, CHbic):
                    elif function == "SetDefaultClearingHouse":
                        db_ops.SetDefaultClearingHouse([row[1]], [row[2]], [row[3]], [row[4]])

                    #def RevokeClearingHouseMembership(CHbic, bic):
                    elif function == "RevokeClearingHouseMembership":
                        db_ops.RevokeClearingHouseMembership([row[1]], [row[2]])

                    #def RevokeDefaultClearingHouse(frombic, tobic, product, CHbic):
                    elif function == "RevokeDefaultClearingHouse":
                        db_ops.RevokeDefaultClearingHouse([row[1]], [row[2]], [row[3]], [row[4]])                        

                    #def AddProductClearingHouse(from_bic, to_bic, net_name, ch_bic, default):
                    elif function == "AddProductClearingHouse":
                        db_ops.AddProductClearingHouse([row[1]], [row[2]], [row[3]], [row[4]], [row[5]])

                    #def AddCHMembership(bic, bic_ch):
                    elif function == "AddCHMembership":
                        db_ops.AddCHMembership([row[1]], [row[2]])

                    #def AddCHProductSupport(bic_ch, product):
                    elif function == "AddCHProductSupport":
                        db_ops.AddCHProductSupport([row[1]], [row[2]])

                    #def AddClearingBrokerMapping(bic_le, bic_cb, bic_ch, default):
                    elif function == "AddClearingBrokerMapping":
                        db_ops.AddClearingBrokerMapping([row[1]], [row[2]], [row[3]], [row[4]])
                    #def RemoveClearingBrokerMapping(bic_le,bic_cb, bic_ch)
                    elif function== "RemoveClearingBrokerMapping":
                        db_ops.RemoveClearingBrokerMapping([row[1]], [row[2]], [row[3]])
                    ##  MCA section
                    #def SetMasterConfirmationDate(GrantorBIC, GranteeBIC, MDTName, NETName, MasterConfirmDate):
                    elif function == "SetMasterConfirmationDate":
                        bicA = row[1]
                        bicB = row[2]
                        mcaName = row[3]
                        product = row[4]
                        mcaDate = row[5]
                        DetailsType = ''
                        DetailsText = ''
                        has_corp_action = ''
                        calculation_agent = ''
                        jca_type = ''
                        passive_cutoff = ''
                        passive_party = ''
                        sole_agent = ''
                        ccd_name = ''
                        if len(row) > 6:
                            DetailsType = row[6]
                        if len(row) > 7:
                            DetailsText = row[7]
                        if len(row) > 8:
                            has_corp_action = row[8]
                        if len(row) > 9:
                            calculation_agent = row[9]
                        if len(row) > 10:
                            jca_type = row[10]
                        if len(row) > 11:
                            passive_cutoff = row[11]
                        if len(row) > 12:
                            passive_party = row[12]
                        if len(row) > 13:
                            sole_agent = row[13]
                        if len(row) > 14:
                            ccd_name = row[14]
                        #forcing corporate action settings when product is Equity Share Swap as this is now required
                        if product == "Equity Share Swap":
                            has_corp_action = "T"
                        db_ops.SetMasterConfirmationDate(bicA, bicB, mcaName, product, mcaDate, DetailsType, DetailsText, has_corp_action,
                            calculation_agent, jca_type, passive_cutoff, passive_party, sole_agent, ccd_name)
                        
                    #def ClearMasterConfirmationDates(partName):
                    elif function == "ClearMasterConfirmationDates":
                        db_ops.ClearMasterConfirmationDates([row[1]])
    
                    #def SetUserAttr(userName, AttributeName, value):
                    elif function == "SetUserAttr":
                        db_ops.SetUserAttr([row[1]], [row[2]], [row[3]])
                            
                    #def ChangeLESubType(LEName, gst):
                    elif function == "ChangeLESubType":
                        db_ops.ChangeLESubType([row[1]], [row[2]])
                        
                    #def GrantLE(LEName, users):
                    elif function == "GrantLE":
                        db_ops.GrantLE([row[1]], [row[2]])
                    
                    #def RevokeLE(LEName, users):
                    elif function == "RevokeLE":
                        db_ops.RevokeLE([row[1]], [row[2]])
                    
                    #def CreateLE(participant, lename, leshortname, bic): 
                    elif function == "CreateLE":
                        db_ops.CreateLE([row[1]], [row[2]], [row[3]], [row[4]])
                        
                    #def GrantLEToIGByProd(LEName, ProdName, IGName):
                    elif function == "GrantLEToIGByProd":
                        # p1prefix := "grantor_le_shortname_in", p2prefix := "net_name_in", p3prefix := "grantee_int_shortname_in"
                        # grantor_le_shortname_in => 'TST006EULEA2'
                        # net_name_in => 'FRA'
                        # grantee_int_shortname_in => 'TST006EUIGA1'
                        db_ops.GrantLEToIGByProd([row[1]], [row[2]], [row[3]])

                    # Regulatory Reporting Section
                    #def SetReportingClassification(bic,regimename,productname,classification,effectivedate,clearingexempt,affiliateind,foreignbranch,guaranteedind,substcompliance,clearingcategory):
                    elif function == "SetReportingClassification":
                        db_ops.SetReportingClassification([row[1]],[row[2]],[row[3]],[row[4]],[row[5]],[row[6]],[row[7]],[row[8]],[row[9]],[row[10]],[row[11]])

                    #def RemoveReportingClassification(bic, regimename, productname):
                    elif function == "RemoveReportingClassification":
                        db_ops.RemoveReportingClassification([row[1]], [row[2]], [row[3]])

                    #def SetLEIdentifier(bic, leiissuer, leidentifier,leitype {optional}):
                    elif function == "SetLEIdentifier":
                        leitype = ''
                        print "Row length" ,len(row)
                        if len(row) > 4:
                            leitype = row[4]
                        db_ops.SetLEIdentifier([row[1]], [row[2]], [row[3]], [leitype])


                    #def RemoveLEIdentifier(bic, leiissuer):
                    elif function == "RemoveLEIdentifier":
                        db_ops.RemoveLEIdentifier([row[1]], [row[2]])

                    #def SetLECountry(bic, countrycode):
                    elif function == "SetLECountry":
                        db_ops.SetLECountry([row[1]], [row[2]])

                    #def RemoveLECountry(bic, countrycode):
                    elif function == "RemoveLECountry":
                        db_ops.RemoveLECountry([row[1]], [row[2]])

                    #def SetReportProductPreference(bic, regimename, productgroup, generateUSI, maskLEI, determineJuris, reportingExclude, mandClearing, reportingRequired,omitcpty,defaultdestination):
                    elif function == "SetReportProductPreference":
                        db_ops.SetReportProductPreference([row[1]],[row[2]],[row[3]],[row[4]],[row[5]],[row[6]],[row[7]],[row[8]],[row[9]],[row[10]],[row[11]])

                    #def RemoveReportProductPreference(bic, regimename, productgroup):
                    elif function == "RemoveReportProductPreference":
                        db_ops.RemoveReportProductPreference([row[1]], [row[2]], [row[3]])

                    #def SetReportTypePreference(bic, regimename, productgroup, reportType, templateType, tradeType, agreementType, earlyBrkSubmit, earlyCptySubmit, submitUnverified):
                    elif function == "SetReportTypePreference":
                        earlyBrkSubmit = ''
                        earlyCptySubmit = ''
                        submitUnverified = ''
                        if len(row) > 8:
                            earlyBrkSubmit = row[8]
                        if len(row) > 9:
                            earlyCptySubmit = row[9]
                        if len(row) > 10:
                            submitUnverified = row[10]
                        db_ops.SetReportTypePreference([row[1]],[row[2]],[row[3]],[row[4]],[row[5]],[row[6]],[row[7]],[earlyBrkSubmit], [earlyCptySubmit], [submitUnverified])

                    #def RemoveReportTypePreference(bic, regimename, productgroup, reportType, templateType, tradeType):
                    elif function == "RemoveReportTypePreference":
                        db_ops.RemoveReportTypePreference([row[1]],[row[2]],[row[3]],[row[4]],[row[5]],[row[6]])

                    #def SetReportETPreference(bic, productgroup, entityType, p43juris, p45juris):
                    elif function == "SetReportETPreference":
                        db_ops.SetReportETPreference([row[1]],[row[2]],[row[3]],[row[4]],[row[5]])

                    #def RemoveReportETPreference(bic, productgroup, entityType):
                    elif function == "RemoveReportETPreference":
                        db_ops.RemoveReportETPreference([row[1]],[row[2]],[row[3]])

                    #def SetLELEReportAgree(bicA, bicB, regimename, productgroup, rcpoverride, rcptiebreak, masklei,ssprcp,sspfulldeleg,seedssp): 
                    elif function == "SetLELEReportAgree":
                        db_ops.SetLELEReportAgree([row[1]],[row[2]],[row[3]],[row[4]],[row[5]],[row[6]],[row[7]],[row[8]],[row[9]],[row[10]])

                    #def RemoveLELEReportAgree(bicA, bicB, regimename, productgroup):
                    elif function == "RemoveLELEReportAgree":
                        db_ops.RemoveLELEReportAgree([row[1]],[row[2]],[row[3]], [row[4]])

                    #def SetLELEReportAddRule(bicA, bicB, regimename, regulatorname, rulename, value):
                    elif function == "SetLELEReportAddRule":
                        db_ops.SetLELEReportAddRule([row[1]],[row[2]],[row[3]],[row[4]],[row[5]], [row[6]])

                    #def RemoveLELEReportAddRule(bicA, bicB, regimename, regulatorname, rulename):
                    elif function == "RemoveLELEReportAddRule":
                        db_ops.RemoveLELEReportAddRule([row[1]],[row[2]],[row[3]],[row[4]],[row[5]])

                    #def SetLELECollateral(bicA, bicB, productgroup, collateral,collatportid,masteragmttype,masteragmvers,masteragmdate):
                    elif function == "SetLELECollateral":
                        db_ops.SetLELECollateral([row[1]],[row[2]],[row[3]],[row[4]],[row[5]],[row[6]],[row[7]],[row[8]])	

                   #def RemoveLELECollateral(bicA, bicB, productgroup, collateral):
                    elif function == "RemoveLELECollateral":
                        db_ops.RemoveLELECollateral([row[1]],[row[2]],[row[3]],[row[4]])	

                   #def SetLERepRegimePrefs(bic, regime, corp_sector, eea_member, address1, address2, address3, address4, address5, address6):
                    elif function == "SetLERepRegimePrefs":
                        db_ops.SetLERepRegimePrefs([row[1]],[row[2]],[row[3]],[row[4]],[row[5]],[row[6]],[row[7]],[row[8]],[row[9]],[row[10]])

                   #def RemoveLERepRegimePrefs(bic, regime):
                    elif function == "RemoveLERepRegimePrefs":
                        db_ops.RemoveLERepRegimePrefs([row[1]],[row[2]])

                    #def SetReportingLocations(bic, regime, productgroup, location):
                    elif function == "SetReportingLocations":
                        db_ops.SetReportingLocations([row[1]],[row[2]],[row[3]],[row[4]])	

                   #def RemoveReportingLocations(bic, regime, productgroup):
                    elif function == "RemoveReportingLocations":
                        Location = ['Quebec','Ontario','Manitoba']
                        print "Add the other 10 locations once they have been developed sometime in 2015"
                        db_ops.RemoveReportingLocations([row[1]],[row[2]],[row[3]],Location)
						
					#def SetLEAdditionalRepoInfo(bic, regime, productname, counterprtyorigin, rolerepparty, authorisedletype, authorisedlevalue):
                    elif function == "SetLEAdditionalRepoInfo":
                        db_ops.SetLEAdditionalRepoInfo([row[1]],[row[2]],[row[3]],[row[4]],[row[5]],[row[6]],[row[7]])

                        #def AddBookListToParticipant(participant_name, booklist_name)):
                    elif function == "AddBookListToParticipant":
                        db_ops.AddBookListToParticipant([row[1]],[row[2]])

                        #def RemoveBookListFromParticipant(participant_name, booklist_name):
                    elif function == "RemoveBookListFromParticipant":
                        db_ops.RemoveBookListFromParticipant([row[1]], [row[2]])

                        #def AddBookToBookList(participant_name, book_name, booklist_name):
                    elif function == "AddBookToBookList":
                        db_ops.AddBookToBookList([row[1]], [row[2]], [row[3]])

                        #def RemoveBookFromBookList(participant_name, book_name, booklist_name):
                    elif function == "RemoveBookFromBookList":
                        db_ops.RemoveBookFromBookList([row[1]], [row[2]], [row[3]])

                        #def GrantBookListToUser(username, booklist_name):
                    elif function == "GrantBookListToUser":
                        db_ops.GrantBookListToUser([row[1]], [row[2]])

                        #def RevokeBookListFromUser(username, booklist_name):
                    elif function == "RevokeBookListFromUser":
                        db_ops.RevokeBookListFromUser([row[1]], [row[2]])

                        #def AddProductListToParticipant(participant_name, product_list_name):
                    elif function == "AddProductListToParticipant":
                        db_ops.AddProductListToParticipant([row[1]], [row[2]])

                        #def RemoveProductListFromParticipant(participant_short_name, product_list_name):
                    elif function == "RemoveProductListFromParticipant":
                        db_ops.RemoveProductListFromParticipant([row[1]], [row[2]])

                        #def GrantProductListToUser(username, productlist_name):
                    elif function == "GrantProductListToUser":
                        db_ops.GrantProductListToUser([row[1]], [row[2]])

                        #def RevokeProductListFromUser(username, productlist_name):
                    elif function == "RevokeProductListFromUser":
                        db_ops.RevokeProductListFromUser([row[1]], [row[2]])

                        #def DeleteBookFromParticipant(participant_short_name, book_name):
                    elif function == "DeleteBookFromParticipant":
                        db_ops.DeleteBookFromParticipant([row[1]], [row[2]])

                        #def AddProductIntoProductList(participant, product_list, product)):
                    elif function == "AddProductIntoProductList":
                        db_ops.AddProductIntoProductList([row[1]], [row[2]], [row[3]])

                        #def RemoveProductFromProductList(participant, product_list, product)):
                    elif function == "RemoveProductFromProductList":
                        db_ops.RemoveProductFromProductList([row[1]], [row[2]], [row[3]])

                    else:
                        print "Error: Unknown function name - " + function
                    
            except Exception as e:
                print "Error: Exception finding/calling permission function " + function + " - %s" % e
    except Exception as e:
        print "Error: Exception %s" % e
    finally:
        f.close()

def performDBCall(function, *args):
    result = globals()[function](*args)
    
def checkedCall(function, *args, **kwargs):
    try:
        # Participant Section
        # def AddBookToPartcpt(partcptname, bookname):
        if function == "AddBookToPartcpt":
            db_ops.AddBookToPartcpt([args[0]], [args[1]])

        # Legal Entities Section
        # def Grant2WayLEPermissions(granteebics, grantorbics):
        elif function == "Grant2WayLEPermissions":
            db_ops.Grant2WayLEPermissions([args[0]], [args[1]])

        # Interest Group Section
        # def CreateIG(participantName, igName, igShortName):
        elif function == "CreateIG":
            db_ops.CreateIG([args[0]], [args[1]], [args[2]])
            
        # def EnableGroups(groups):
        elif function == "EnableGroups":
            db_ops.EnableGroups([args[0]])
            
        # def GrantIG(igName, userName):
        elif function == "GrantIG":
            db_ops.GrantIG([args[0]], [args[1]])
            
        # def SubscribeIG(igName, userName):
        elif function == "SubscribeIG":
            db_ops.SubscribeIG([args[0]], [args[1]])

        # Users
        # def MakeUserAI(username):
        elif function == "MakeUserAI":
            db_ops.MakeUserAI([args[0]])

        # def GrantPermissions(userorgroups, permissions):
        elif function == "GrantPermissions":
            db_ops.GrantPermissions([args[0]], [args[1]])
            
        # def GrantPermissionsLists(userorgroups, permissions_lists):
        elif function == "GrantPermissionsLists":
            db_ops.GrantPermissionsLists([args[0]], [args[1]])
            
        # def GrantProductsToUser(userorgroups, products):
        elif function == "GrantProductsToUser":
            db_ops.GrantProductsToUser([args[0]], [args[1]])
            
        # def GrantBooks(userorgroups, books):
        elif function == "GrantBooks":
            db_ops.GrantBooks([args[0]], [args[1]])
            
        # def RevokeBooks(userorgroups, books):
        elif function == "RevokeBooks":
            db_ops.RevokeBooks([args[0]], [args[1]])
            
        # def AddUsersDefaultBooks(userorgroups, books):
        elif function == "AddUsersDefaultBooks":
            db_ops.AddUsersDefaultBooks([args[0]], [args[1]])

        # def ActivateUsers(users):
        elif function == "ActivateUsers":
            db_ops.ActivateUsers([args[0]])
            
        # def SetUserAttribute(userName, attrName, attrValue):
        elif function == "SetUserAttribute":
            db_ops.SetUserAttribute([args[0]], [args[1]], [args[2]])
            
        #def GetUserAttribute(userName, attrName):
        elif function == "GetUserAttribute":
            db_ops.GetUserAttribute([args[0]], [args[1]])
    
        else:
            print "Error: Unknown function name - " + function
    except:
        pass
    return 1

def test():
    users = []
    for sr in ['send', 'recv', 'rcv', 'ds']:
        for tp in ['', '_full_nov', '_full_nov_backload', '_pb', '_otc_summary']:
            for i in range(1, 17):
                u = 'onb_swdml_%s%s_%s' % (sr, tp, i)
                users.append(u)

    users.append('swbml_test')
    for sr in ['test_%s', 'recv_%sA', 'recv_%sB']:
        for i in range(1, 13):
            u = ('swbml_'+sr) % i
            users.append(u)

    for u in users:
        try:
            db_ops.GrantPermissions([u], ['UserExtractDeals', 'Trades.AmendUnilateralData'])
        except:
            pass
        else:
            print u, 'ok'


if __name__ == '__main__':
    main()

