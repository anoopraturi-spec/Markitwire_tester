"""Script used to generate CreateLE ,GrantLE, Grant2way permission , ChangeLEsubtype for testcommunities. Main aim of this script is to avoid creating  CSV file for CreateLE ,GrantLE, Grant2way permission , ChangeLEsubtype for each community
	2.Test Community and database should be configured in the main function (Can Extend for n number of community)
	3. The configuration has been done only for bank and Endusers . Please extend if you need it for Single side or other types
		3.1 Steps to Extend 
			3.2 Add yourparty type in the main function 
			3.3 Prepare a Template for your party type (please walkthru LE_main function code)
			3.4 prepare a UserList for your party type (please walkthru LE_main function code)
			3.5 Double check the above steps
			3.6 Exception has been added to all the fun so if there is an expectiion the script will continue for others steps
            
! NOTICE ! As this script perform multipl jobs in a single job , please look for the output logs for any errors.

	"""
    
from db_ops import *

def LE_main():
    sDBNameList=['TST0XMSV','TST0XMSV','TST0XMSV','TST0XMSV','TST0XMSV','GLD00MSV']#Add your n number of testRig
    for sDBName in sDBNameList:
        ###sCommunityList =['TST041','TST042','TST043','TST044','TST045']### Sanity VM list
        sCommunityList=[""] #Add your n number of community e.g ['TST066','TST067']
        global sLEBicCodeList
        change_db(sDBName)
        for sCommunity in sCommunityList:
            sLEBicCodeList=[] #Reset the gloabal LE list
            
            #'Set 1 for bank
            sbankTemplate={"partyCode":'bank','partyCommunitycode':'bk','partyLECommunitycode':'BK','LELongName_Affix':'_REP','LEShortNameAffix':'_R','LEBICAffix':'R','LESubType':'Default'}
            sUserList=[['dapi1','dapi2','dapi3','dapi4','dapi5'],['tk1','tk2','tk3','tk4','tk5'],['t11','t12','t13','t14','t15'],['ds1','ds2','ds3','ds4','ds5'],['rapi1','rapi2','rapi3','rapi4','rapi5'],['vw1','vw2','vw3','vw4','vw5'],['mapi1','mapi2','mapi3','mapi4','mapi5'],['m11','m12','m13','m14','m15']]
            CreateAndGrantLE(sbankTemplate,sUserList,sCommunity)

            #Set 2 for End User
            sEndUserTemplate={"partyCode":'enduser','partyCommunitycode':'eu','partyLECommunitycode':'EU','LELongName_Affix':'_REP','LEShortNameAffix':'_R','LEBICAffix':'R','LESubType':'Default'}
            sUserList=[['eua1','eua2','eua3','eua4','eua5'],['eut1','eut2','eut3','eut4','eut5'],['euv1','euv2','euv3','euv4','euv5'],['euaao1','euaao2','euaao3','euaao4','euaao5']]
            CreateAndGrantLE(sEndUserTemplate,sUserList,sCommunity)
            
            #************************************** Place holder **********************
            #Set 3 for XXXXX User
            #sXXXXTemplate={}
            #sUserList=[]
            #CreateAndGrantLE(sXXXXTemplate,sUserList,sCommunity)
            #*************************************** Place holder *********************
            
            try:	
                sTempList=[Grant2WayLEPermissions([iLE],[jLE]) for iLE in sLEBicCodeList for jLE in sLEBicCodeList]
            except Exception as e:
                print "Error: Exception %s" % e
            
def CreateAndGrantLE(sTemplate,sUserList,sCommunity):
     for sPartyList in ['A','B','C','D','E']:
        for sUserCount in ['1','2','3','4','5']:
            #E.g VM94bankC,VM94bklegalentityC5_REP,VM94BKLEC5_R,VM94BKLEC5R
            (sParty,sLELongName,sLEShort,sLEBIC)= (sCommunity+sTemplate['partyCode']+sPartyList, 
                                                   sCommunity+sTemplate['partyCommunitycode']+'legalentity'+sPartyList+sUserCount+sTemplate['LELongName_Affix'],
                                                   sCommunity+sTemplate['partyLECommunitycode']+'LE'+sPartyList+sUserCount+sTemplate['LEShortNameAffix'],
                                                   sCommunity+sTemplate['partyLECommunitycode']+'LE'+sPartyList+sUserCount+sTemplate['LEBICAffix'])
            if "SWROBOT" in sLEBIC:
                sLEBIC =  sLEBIC.replace("SW","")												   
            try:
                CreateLE ([sParty],[sLELongName],[sLEShort],[sLEBIC]) #Call CreateLE func
            except Exception as e:
                 print "Error: Exception %s" % e
            try:
                ChangeLESubType([sLELongName],[sTemplate['LESubType']]) #Call ChangeLESubType func
            except Exception as e:
                 print "Error: Exception %s" % e
                 
            sLEBicCodeList.append(sLEBIC) #Store the BIC code for 2 way LE mapping
            #Construct the existing LEBIC (e.G VM095BKLEA1) and append into the list for 2 way LE mapping
            sExistingLE=sCommunity+sTemplate['partyLECommunitycode']+'LE'+sPartyList+sUserCount 
            if "SWROBOT" in sExistingLE:
               sExistingLE =  sExistingLE.replace("SW","") 
            sLEBicCodeList.append(sExistingLE)
            
            try:	
               sTempList=[GrantLE([sLELongName],[sParty+sUser]) for sUserType in sUserList for sUser in sUserType] #Call GrantLE func
            except Exception as e:
               print "Error: Exception %s" % e
            


if __name__ == '__main__':
    LE_main()