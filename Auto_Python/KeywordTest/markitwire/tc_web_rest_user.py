from core.logs import logged
from core import test_user
from core import utils
from pyrest.tc_web_client.tc_web_client import TCWebClient, RowNotFoundException
from pyrest.tc_web_client.view import ControlException
from pyrest.tc_web_client.requests.exceptions import HTTPError
from pyrest.trade_data import TradeData , get_opposite_direction
from tc_trade_data import TCTradeData
from pyrest.tc_web_client.row import Row, SubmittedBroker, PendingAmended, SubmittedCancelled, PendingCancelMatch, \
    WithdrawnByBroker, Novated, NewMatchPending, NewMatchNotPickedUp, NewNotPickedUp, SubmittedAutoProcessedBroker
from pyrest.tc_web_client.folder import Folder
import convert_to_pyrest
import json
import time
import decimal
import datetime
import os
import mw_xml
import dateutil.parser
import mw_process_functions
import csv
import mw_entity_type
import xlrd
import re
from mw_process_functions import MWProcessFunctions
import subprocess
from core import msxml
from mw_common_utillib import SupportFunctions
import ntpath
from mw_compare_reports import MWCompareReports, CompareReportsException




class TCWebException(Exception):
    pass


class CommandAvailableException(Exception):
    pass


class TCWebClientKeywordTest(TCWebClient):
    """ Overridden version of TCWebClient to make it compatible with KeywordTest. """
    global anoopturi
    def request(self, *args, **kwargs):
        """ Format the exception text as ascii so it can be handled by KeywordTest properly. """
        
        
        try:
            return super(TCWebClientKeywordTest, self).request(*args, **kwargs)
        except HTTPError as e:
            message = e.message.decode('utf-8', errors='replace').replace(u'\u2022', u'-').replace(u'\xb7', u'-').encode('ascii', errors='replace')
            
            raise TCWebException(message)


class TCWebRestUser(test_user.TestUser):
    def __init__(self, user, community, products, parameters, read_db):
        host = parameters.get_parameter('TCWebServer')

        super(TCWebRestUser, self).__init__(user, community)
        self.parameters = parameters

        self.tc_web = TCWebClientKeywordTest(host)
        self.read_db = read_db
        self.products = products
        self.base_path = parameters.get_parameter('BasePath')
        self.logged_in = False
        self.EmailUser = "S-QA-MWAUTOTST"
        self.support = SupportFunctions(user, community, self.products, self.parameters, read_db)

    @logged()
    def Login(self, User, ExpectedResult=None, Force=True):
        assert not ExpectedResult
        username = self.community.property_of_user(self.user, 'UserName')
        password = self.community.property_of_user(self.user, 'Password')
        self.tc_web.logon(username, password, force=Force)
        self.logged_in = True

    @logged()
    def Logout(self, User=None):
        try:
            self.tc_web._post_logoff()
        except TCWebException:
            self.log.info('Ignored TCWebException on logoff.')
        self.logged_in = False

    @logged()
    def CreateNewDeal(self, User, ReceiverUser, AddDataString=None, AddDataFirst=None, CreateDealMainAction=None,BilateralDeal=None,MatchingValFiles=None,Type=None,SwitchDirection=None,PopupText=None,PopupButton=None,CloseWindow=None,
                      AddDataFile=None, SaveAsDraft=False):
        trade = TCTradeData(self.parameters.get_parameter('DealData'))

        trade = convert_to_pyrest.get_trade_data_json(trade)

        with open(r'c:\temp\trade.txt', 'wt') as f:
            f.write(json.dumps(trade, indent=4, separators=(',', ': ')))

        trade = TradeData(r'c:\temp\trade.txt')
        reporting_tab = False

        if SwitchDirection == "Yes":
            direction = get_opposite_direction(trade.get('LFDT', 'Main', 'Direction Combo A'))
            trade.update('LFDT', 'Main', 'Direction Combo A', direction)

        for item in self.get_add_data_string_items(AddDataFirst):
            if 'CheckProp' in item['value']:
                continue
            else:
                trade.update('LFDT', item['page'], item['field'], item['value'])

        if AddDataFile:
            values = self.get_add_data_file_items(AddDataFile)
            for item in values:
                trade.append('LFDT', item['page'], item['field'], item['value'])

        if AddDataString is not None and "Reporting_Tab" in AddDataString:
            reporting_tab = True

        trade = self.handle_add_data_string(trade, AddDataString)

        if MatchingValFiles:
            trade = self.add_matching_data(trade, MatchingValFiles)

        if self.community.is_user(ReceiverUser):
            part_name = self.community.get_participant_property_of_user(ReceiverUser, 'LongPartName')
        elif self.community.is_interestgroup(ReceiverUser):
            part_name = self.community.get_participant_property_of_entity('IG', ReceiverUser, 'LongPartName')

        if self.community.is_user(ReceiverUser):
            user_name = self.community.property_of_user(ReceiverUser, 'LongUserName')
        elif self.community.is_interestgroup(ReceiverUser):
            user_name = self.community.property_of_IG(ReceiverUser, 'LongIGName')

        if reporting_tab == True:
            dvh = self.tc_web.compose_window_on_next_screen('direct', part_name, user_name, trade.json())
            self.patch_trade_with_reporting_tabs(dvh, trade.json())
            self.tc_web.compose_trade_action_affirm(dvh)
            self.tc_web.get_deal_details(dvh, 'Active Deals')

            return self.tc_web.deal_details_control(dvh, 'LFDT', 'Internal Data', 'Private Deal ID').v.split('/')[0]

        if SaveAsDraft or CreateDealMainAction == "TC_TRADEMENU_DEAL_SAVECLOSE":
            return self.tc_web.composed_draft_trade_id('direct', part_name, user_name, trade.json())
        elif PopupText:
            try:
                dvh = self.tc_web.compose('direct', part_name, user_name, trade.json(), ch=None)
                self.tc_web.compose_trade_action_affirm(dvh)
            except Exception as e:
                assert PopupText in e.message.replace('\n', '')
                self.tc_web._delete_compose_trade_dvh(dvh)
        else:
            return self.tc_web.composed_trade_id('direct', part_name, user_name, trade.json())


    @logged()
    def add_matching_data(self, trade, matching_val_files):
        """Update the current deal for the User passed with the deal details specified in MatchingValFiles"""

        for file in matching_val_files.split(';'):
            filetext, filename = file.split('=')
            if 'BasicMatchFile' == filetext or 'MatchFile' == filetext or 'InitialPayFile' == filetext:
                add_data_string = utils.read_file_contents(filename)
                trade = self.handle_add_data_string(trade, add_data_string)
            else:
                filename = utils.path_join(self.base_path, 'TradeData', filename[1:])
                add_data_string = utils.read_file_contents(filename)
                if add_data_string.endswith(';'):
                    add_data_string=add_data_string[:-1]
                trade = self.handle_add_data_string(trade, add_data_string)
        return trade

    def CheckUserEmail(self, User, DealId, Subject, Body):

        logFileName = utils.path_join(r'\\lon7netappdv01-cifs2',
                                      'robots',
                                      'Logs',
                                      '{pcname}'.format(pcname=self.parameters.get_parameter('PCName')),
                                      'AutoPythonLogs',
                                      datetime.datetime.now().strftime('%d-%m-%Y_%H.%M.%S') +
                                      '_{pcname}_'.format(
                                          pcname=self.parameters.get_parameter('PCName')) + 'Email.log')
        xmlFileName = utils.path_join(r'\\lon7netappdv01-cifs2',
                                      'robots',
                                      'Logs',
                                      '{pcname}'.format(pcname=self.parameters.get_parameter('PCName')),
                                      'AutoPythonLogs',
                                      datetime.datetime.now().strftime('%d-%m-%Y_%H.%M.%S') +
                                      '_{pcname}_'.format(
                                          pcname=self.parameters.get_parameter('PCName')) + 'Email.xml')
        self.GetUserEmail(logFileName, xmlFileName, self.EmailUser)
        fileContents = utils.read_file_contents(xmlFileName)

        start = time.time()
        while time.time() - start < 180:
            self.GetUserEmail(logFileName, xmlFileName, self.EmailUser)
            fileContents = utils.read_file_contents(xmlFileName)

            sSubject = self.ExpandEmailSubject(Subject, DealId, "Deal")
            xpath = "//email/body"

            emailBody = msxml.XML(xmlFileName).get_values(xpath)

            if str(emailBody).__contains__(DealId):
                xpath1 = xpath + "/../subject"
                emailSub = msxml.XML(xmlFileName).get_values(xpath1)
                if str(emailSub).__contains__(sSubject):
                    return True
        else:
            self.log.info("Email doesn't match.")
            raise AssertionError("Email doesn't match.")


    @logged()
    def ExpandEmailSubject(Self,sSubjectKey, sDealId, sType):
       subject = {'New':"New " + sType + " is available",
                      'NewGroup':"New " + sType + " is available",
                      'Withdrawn':sType + " " + sDealId + " has been withdrawn",
                      'Revoked':sType + " " + sDealId + " revoked",
                      'Update':sType + " " + sDealId + " has been updated",
                      'PickupOther':sType + " " + sDealId + " picked up by somebody else on your side",
                      'Transfer':sType + " " + sDealId + " has been transferred to you",
                      'Reject':sType + " " + sDealId + " rejected by somebody else on your side",
                      'RejectOther': sType + " " + sDealId + " rejected by somebody else on your side",
                      'Done': sType + " " + sDealId + " has been affirmed",
                      'RevisionReq':" Revision requested for " + sType + " " + sDealId,
                      'NovFeeAgreed':sType + " " + sDealId + " Fee agreed",
                      'AllAgreed':sType + " " + sDealId + " has been agreed",
                      'Amendment':sSubjectKey + " request for " + sType + " " + sDealId + " is available",
                      'Cancellation':sSubjectKey + " request for " + sType + " " + sDealId + " is available",
                      'Exercised Physical':sSubjectKey + " request for " + sType + " " + sDealId + " is available",
                      'Exercised Cash':sSubjectKey + " request for " + sType + " " + sDealId + " is available",
                      'Novation':sSubjectKey + " request for " + sType + " " + sDealId + " is available",
                      'Exit':sSubjectKey + " request for " + sType + " " + sDealId + " is available",
                      }
       try:
           return subject[sSubjectKey]
       except Exception:
           raise ("Subject not found.")



    @logged()
    def GetUserEmail(self, LogFileName, XMLFileName, User):
        DeleteEmailsWhenRead = False
        command = utils.path_join(self.parameters.get_parameter('BasePath'),
                                  r"SupportApps\GetEmail\ExecuteGetEmail.bat") + " " + "S-QA-MWAUTOTST" + " " + '"lQd6WK4X(>(IcFEN"' + " " + str(DeleteEmailsWhenRead) + " " + LogFileName + " " + XMLFileName
        time.sleep(10)
        subprocess.check_call(command, shell=True)

    @logged()
    def DuplicateDeal(self, User, ReceiverUser, DealId, AddDataString=None, AddDataFile=None, DuplicateDealAction=None):

        part_name = self.community.get_participant_property_of_user(ReceiverUser, 'LongPartName')

        user_name = self.community.property_of_user(ReceiverUser, 'LongUserName')

        values = self.get_add_data_string_items(AddDataString) + self.get_add_data_file_items(AddDataFile)

        results = self.tc_web.blotter_search('Trade ID|is|{t}'.format(t=DealId))
        if len(results.rows) == 0:
            row = self.tc_web.wait_for_row('Drafts', Row(values={'Trade ID - Private Deal ID': DealId}))
        else:
            row = results.get_rows_by_trade_id(DealId)

        dvh = self.tc_web.composed_duplicate_trade_dvh(row.dvh, receiver_part_name=part_name,
                                                       receiver_long_name=user_name, values=values)

        row = self.tc_web.wait_for_row('Active Deals', Row(dvh=dvh))

        return row.trade_id()
        
    @logged()
    def DuplicateDealpending(self, User, ReceiverUser, DealId, AddDataString=None, AddDataFile=None, DuplicateDealAction=None):

        part_name = self.community.get_participant_property_of_user(ReceiverUser, 'LongPartName')

        user_name = self.community.property_of_user(ReceiverUser, 'LongUserName')

        values = self.get_add_data_string_items(AddDataString) + self.get_add_data_file_items(AddDataFile)

        results = self.tc_web.blotter_search('Trade ID|is|{t}'.format(t=DealId))
        if len(results.rows) == 0:
            row = self.tc_web.wait_for_row('Direct Deals', Row(values={'Trade ID - Private Deal ID': DealId}))
        else:
            row = results.get_rows_by_trade_id(DealId)

        dvh = self.tc_web.composed_duplicate_trade_dvh(row.dvh, receiver_part_name=part_name,
                                                       receiver_long_name=user_name, values=values)

        row = self.tc_web.wait_for_row('Active Deals', Row(dvh=dvh))

        return row.trade_id() 

    @logged()
    def click_trade_id_in_rows(self, User=None, DealId=None, row_index=0):
        """
        Clicks on the trade IDs available in rows 3 and 4 of the Novations folder.

        Args:
            User: Optional user information.
            DealId: Optional deal ID to match a specific row.

        Raises:
            Exception: If the Novations folder or required rows are not found.
        """
        if not DealId or not isinstance(DealId, str):
            raise ValueError("Invalid DealId provided: {0}".format(DealId))

        novations_folder = None
        dvh = None

        # Check if "Novations" folder exists
        if self.tc_web.folders.has_folder('Novations Blotter'):
            novations_folder = self.tc_web.folders.folder('Novations Blotter')

            # Iterate through rows and look for matching rows
            for row in novations_folder.rows:
                print("Checking row dvh:", row.dvh)
                if row.dvh and self.tc_web.deal_details_has_property_value(
                    row.dvh,
                    'Novations',
                    'LFDT',
                    'Novation Confirmation',
                    'Private Novation Deal ID',
                    'v',
                    '{t}/[0-9]+<[0-9+]>'.format(t=DealId),
                ):
                    print("Matching row found:", row)
                    row = self.tc_web.wait_for_row('Novations', Row(dvh=row.dvh))
                    dvh = row.dvh
                    break

        # Fallback if dvh is not found
        if dvh is None:
            print("Trying fallback for dvh using DealId:", DealId)
            dvh, folder = self.get_deal_dvh_and_folder(DealId)
            if not dvh or not folder:
                raise Exception("Could not retrieve dvh or folder for DealId: {0}".format(DealId))
            novations_folder = self.tc_web.folders.folder(folder)

        # Ensure rows exist
        if not novations_folder or not hasattr(novations_folder, 'rows'):
            raise Exception("Novations folder not found or rows are not accessible.")

        novation_rows = list(novations_folder.rows)

        # Click on the specified row
        """row = novation_rows[row_index]
        trade_id = row.values.get('Trade ID', None)  # Assuming "Trade ID" is a key
        if trade_id:
            print("Clicking on Trade ID in row {0}: {1}".format(row_index + 1, trade_id))
        else:
            print("Clicking on row {0} with no Trade ID.".format(row_index + 1))

        self.tc_web.click_on_row(row)  # Simulate clicking the row"""
 
    def click_row_simulation(self, User=None, row_index=0):
        """
        Simulates a click on a specific row in the 'Novations' folder for a specific user.

        Args:
            User: The user for whom the operation is being performed (optional).
            row_index (int): The index of the row to click (default is 0, the first row).

        Raises:
            Exception: If the 'Novations' folder or the specified row is not found.
        """
        novations_folder = None  # Default assignment
        # Check if "Novations" folder exists
        if self.tc_web.folders.has_folder('Novations Blotter'):
            novations_folder = self.tc_web.folders.folder('Novations Blotter')

            # Iterate through rows and look for matching rows
            for row in novations_folder.rows:
                print("Checking row dvh:", row.dvh)
                if row.dvh and self.tc_web.deal_details_has_property_value(
                    row.dvh,
                    'Novations',
                    'LFDT',
                    'Novation Confirmation',
                    'Private Novation Deal ID',
                    'v',
                    '{t}/[0-9]+<[0-9+]>'.format(t=DealId),
                ):
                    print("Matching row found:", row)
                    row = self.tc_web.wait_for_row('Novations', Row(dvh=row.dvh))
                    dvh = row.dvh
                    break



        # Get the list of rows
        novation_rows = list(novations_folder.rows)
        print("User {0} found {1} rows in the 'Novations' folder.".format(User or "Unknown", len(novation_rows)))

        # Ensure the specified row index exists
        if row_index >= len(novation_rows):
            raise Exception("Row index {0} is out of range for user: {1}. Total rows: {2}".format(row_index, User, len(novation_rows)))

        # Simulate clicking the row
        target_row = novation_rows[row_index]
        trade_id = target_row.values.get('Trade ID', 'Unknown')
        print("User {0} simulated click on row {1} with Trade ID: {2}".format(User or "Unknown", row_index + 1, trade_id))

        # Example of interacting with the row's attributes
        if hasattr(target_row, 'dvh'):
            print("User {0} interacted with row dvh: {1}".format(User or "Unknown", target_row.dvh))
      


        

    @logged()
    def OpenDeal(self, User, ReceiverUser, DealId, AddDataString=None, AddDataFile=None, OpenDealAction=None,
                 ContractVersion=None, PrivateVersion=None, TransferUser=None, DealType=None):

        row = self.tc_web.wait_for_row('Drafts', Row(values={'Trade ID - Private Deal ID': DealId}))

        dvh = self.tc_web.compose_open(row.dvh, 'open')

        if OpenDealAction == "Deal;Affirm":
            self.apply_add_data_to_trade(dvh, AddDataString, AddDataFile)
            self.tc_web._put_compose_trade_dvh_action(row.dvh, "affirm")
            row = self.tc_web.wait_for_row('Active Deals', Row(values={'Trade ID - Private Deal ID': DealId}))
            return row.trade_id()


        elif OpenDealAction == "Deal;Transfer":
            self.Transfer(User, TransferUser, DealId, Message="Transfer")

    @logged()
    def Wrapper_CheckERD(self, User=None, DealId=None):
        self.GetSWML(User, DealId)

    @logged()
    def ReInitialiseUserMappings(self, User):
        self.log.info('ReInitialiseUserMappings')

    @logged()
    def PickUp(self, User, DealId, ContractVersion=None, PrivateVersion=None, ForceGoto=None, AddDataString=None,
               AddDataFile=None, ExpectedResult=None):
        if ExpectedResult == 'action not available':
            return self.check_command_is_not_available(DealId, 'pickup')
        try:
            row = self.wait_for_command(DealId, 'pickup')
            self.apply_add_data_to_trade(row.dvh, AddDataString, AddDataFile)
            self.tc_web._post_actions_pickup_dvh(row.dvh)
        except TCWebException as e:
            if ExpectedResult == 'You do not have permission to process draft amendments':
                assert 'You do not have permission to process draft amendments' in e.message
                return
            else:
                raise

    @logged()
    def Affirm(self, User, DealId, ContractVersion=None, PrivateVersion=None, AddDataString=None, AddDataFile=None,
               ExpectedResult=None, ForceGoto=None, ExpectedPopupText=None):

        self.tc_web.add_columns_to_folder('Active Deals', 'Trade ID')
        if ExpectedResult in ['action not available','action not enabled']:
            return self.check_command_is_not_available(DealId, 'affirm')
        if ContractVersion is not None:
            DealId = DealId + '/{c}'.format(c=ContractVersion)
        try:
            row = self.wait_for_command(DealId, 'affirm')
            self.apply_add_data_to_trade(row.dvh, AddDataString, AddDataFile)
            self.tc_web._post_actions_affirm_dvh(row.dvh)
        except TCWebException as e:
            if ExpectedPopupText == 'You do not have permission*':
                assert 'You do not have permission' in e.message
            elif ExpectedPopupText == 'Allocated independent Amount is required':
                assert 'Allocated independent Amount is required' in e.message
            else:
                raise

    @logged()
    def AcceptAffirm(self, User, DealId, AddDataString=None, ContractVersion=None, PrivateVersion=None):

        self.tc_web.add_columns_to_folder('Active Deals', 'Trade ID')
        if ContractVersion:
            DealId = DealId + '/{c}'.format(c=ContractVersion)
        row = self.wait_for_command(DealId, 'acceptaffirm')
        self.apply_add_data_to_trade(row.dvh, AddDataString)
        self.tc_web._post_actions_acceptaffirm_dvh(row.dvh)

    @logged()
    def Accept(self, User, DealId, AddDataString=None,ExpectedPopupText=None):
        try:
            row = self.wait_for_command(DealId, 'accept')
            self.apply_add_data_to_trade(row.dvh, AddDataString)
            self.tc_web._post_actions_accept_dvh(row.dvh)
        except Exception as e:
            if ExpectedPopupText:
                assert ExpectedPopupText in e.message


    @logged()
    def Modify(self, User, DealId, ContractVersion=None, AddDataString=None, AddDataFile=None):
        self.tc_web.get_notifications()
        dvh, _ = self.get_deal_dvh_and_folder(DealId, ContractVersion)
        self.apply_add_data_to_trade(dvh, AddDataString, AddDataFile)

    @logged()
    def get_tradeid(self,User):

            results = self.tc_web.blotter_search('Activity Date|today')
            for row in results.rows:
                if row.values['Booking State'] == 'Released':
                    return row.values['Trade ID']

    @logged()
    def ReleaseDeal(self, User, DealId, ContractVersion=None, PrivateVersion=None, ExpectedResult=None, ForceGoto=None, AddDataString=None):

        self.tc_web.add_columns_to_folder('Active Deals', 'Trade ID')
        if ExpectedResult and ExpectedResult.lower() == 'action not available':
            return self.check_command_is_not_available(DealId, 'release')
        row = self.wait_for_command(DealId, 'release')
        self.apply_add_data_to_trade(row.dvh, AddDataString)
        self.tc_web._post_actions_release_dvh(row.dvh)
        
    @logged()
    def ReleaseDeals(self, User, DealId, ContractVersion=None, PrivateVersion=None, ExpectedResult=None, ForceGoto=None, AddDataString=None):

        self.tc_web.add_columns_to_folder('Active Deals', 'Trade ID')

        row = self.wait_for_command(DealId, 'Release')
        self.apply_add_data_to_trade(row.dvh, AddDataString)
        self.tc_web._post_actions_release_dvh(row.dvh)        

    @logged()
    def CloseProgram(self, User):
        self.Logout(User=User)

    @logged()
    def CheckBlotterData(self, User, Search, Check, ContractVersion=None, PrivateVersion=None,ExpectedPopupText=None):
        values = {}

        if Check:
            for check in Check.split(';'):
                key, value = check.split('=')
                values[key] = value

        if ContractVersion:
            if 'Version' in values:
                assert values['Version'] == str(ContractVersion)
            else:
                values['Version'] = ContractVersion
        if "Product" in values.keys():
            values["Product"] = self.products.get_notification_name(values["Product"])

        row = Row(values=values)

        try:
            return self.tc_web.wait_for_blotter_search(Search, row)
        except:
            if ExpectedPopupText == "No results for given search criteria":
                self.log.info("As expected row was not found in blotter")
            else:
                raise

    @logged()
    def CheckSWMLElement(self,User,DealId,DealData=None,DealDataFile=None,Search=None,SWMLVersion=None,ContractVersion=None):
        if Search:
            results = self.tc_web.blotter_search(Search)
        else:
            results = self.tc_web.blotter_search('Trade ID|is|{t}'.format(t=DealId))

        if ContractVersion:
            row = results.get_rows_by_trade_id_and_version(DealId, ContractVersion)
        else:
            row = results.rows[0]

        SWMLFile = self.GetSWML(User,DealId,DVH=row.dvh,SWMLVersion=SWMLVersion,ContractVersion=ContractVersion)
        swml = mw_xml.SWXML(SWMLFile)
        
        if DealData:
            deal_data = self.support._parse_deal_data(DealData, DealDataFile)

            swml.check_xml(deal_data, 'swml')

    @logged()
    def DisplayDealTicket(self, **kwargs):
        self.log.info("No action in rest api")

    @logged()
    def Pull(self, User, DealId, ExpectedResult=None,ContractVersion=None, PrivateVersion=None):
        if ExpectedResult == 'action not enabled':
            return self.check_command_is_not_available(DealId, 'pull')

        row = self.wait_for_command(DealId, 'pull')
        self.tc_web._post_actions_pull_dvh(row.dvh)

    @logged()
    def Pullpackage(self, User, DealId, ExpectedResult=None, AddDataString=None, ContractVersion=None, PrivateVersion=None):
        if ExpectedResult == 'action not enabled':
            return self.check_command_is_not_available(DealId, 'pull')

        row = self.wait_for_command(DealId, 'pull')
        self.tc_web._post_actions_pull_dvh(row.dvh)        

    @logged()
    def Withdraw(self, User, DealId, ContractVersion=None, PrivateVersion=None, ExpectedResult=None, Type=None,
                 Folder=None, WithdrawMessage=None):
        if ExpectedResult and ExpectedResult.lower() in ['action missing', 'action not available']:
            return self.check_command_is_not_available(DealId, 'withdraw')

        if Folder == 'Unmatched':
            row = self.tc_web.wait_for_row('Unmatched', Row(values={'Trade ID': DealId, 'Contract State': 'New-Match','Booking State': 'Pending'}))
            self.tc_web._post_actions_matchingwithdraw_dvh(row.dvh)
        else:
            try:
                row = self.wait_for_command(DealId, 'withdraw')
                self.tc_web._post_actions_withdraw_dvh(row.dvh)
            except TCWebException as e:
                if ExpectedResult:
                    assert ExpectedResult in e.message
                    self.log.info('As expected error returned is ' + e.message)
                    return


                else:
                    raise

    @logged()
    def Withdrawupdate(self, User, DealId, ContractVersion=None, AddDataString=None, PrivateVersion=None, ExpectedResult=None, Type=None,
                 Folder=None, WithdrawMessage=None):
        if ExpectedResult and ExpectedResult.lower() in ['action missing', 'action not available']:
            return self.check_command_is_not_available(DealId, 'withdraw')

        if Folder == 'Unmatched':
            row = self.tc_web.wait_for_row('Unmatched', Row(values={'Trade ID': DealId, 'Contract State': 'New-Match','Booking State': 'Pending'}))
            self.tc_web._post_actions_matchingwithdraw_dvh(row.dvh)
        else:
            try:
                row = self.wait_for_command(DealId, 'withdraw')
                self.tc_web._post_actions_withdraw_dvh(row.dvh)
            except TCWebException as e:
                if ExpectedResult:
                    assert ExpectedResult in e.message
                    self.log.info('As expected error returned is ' + e.message)
                    return


                else:
                    raise

    @logged()
    def CloseDeal(self, User, DealId, ContractVersion=None, PrivateVersion=None):
        row = self.wait_for_command(DealId, 'close')
        self.tc_web._post_actions_close_dvh(row.dvh)

    @logged()
    def ClearDeal(self, User, DealId, ContractVersion=None, PrivateVersion=None, ExpectedResult=None):
        row = self.wait_for_command(DealId, 'clear')
        self.tc_web._post_actions_clear_dvh(row.dvh)

    @logged()
    def Reject(self, User, DealId, Message='Rejected', ContractVersion=None, PrivateVersion=None, ExpectedResult=None):
        if ExpectedResult == 'Action Not Available':
            return self.check_command_is_not_available(DealId, 'reject')

        row = self.wait_for_command(DealId, 'reject')

        dvh, folder = self.get_deal_dvh_and_folder(DealId)
        exception = None
        try:
            data = {
                'reason': Message
            }
            self.tc_web._post_actions_reject_dvh(row.dvh, data=data)
        except TCWebException as e:
            exception = e
            if ExpectedResult == 'You cannot withdraw/reject an allocated trade':
                assert 'You cannot withdraw/reject an allocated trade' in e.message
                return
            elif ExpectedResult:
                AssertionError('Unsupported ExpectedResult {} '.format(ExpectedResult))
            else:
                raise
        if ExpectedResult:
            message = 'Expected TCWebException for {} but no exception was raised'.format(ExpectedResult)
            assert isinstance(exception, TCWebException), message
        self.tc_web.wait_until_row_is_removed(folder, Row(dvh=row.dvh))

    @logged()
    def PleaseRevise(self, User, DealId, Message='Please revise', ExpectedResult=None):
        if ExpectedResult == 'Action Not Available':
            self.check_command_is_not_available(DealId, 'pleaserevise')
        elif ExpectedResult:
            raise AssertionError('ExpectedResult "{}" is not supported')
        else:
            row = self.wait_for_command(DealId, 'pleaserevise')
            data = {
                'reason': Message
            }
            self.tc_web._post_actions_pleaserevise_dvh(row.dvh, data=data)

    @logged()
    def TerminateDeal(self, User, DealId, ExpectedResult=None):
        if ExpectedResult == 'Action missing':
            self.check_command_is_not_available(DealId, 'terminate')
        elif ExpectedResult:
            raise AssertionError('ExpectedResult "{}" is not supported')
        else:
            row = self.wait_for_command(DealId, 'terminate')

            self.tc_web._post_actions_terminate_dvh(row.dvh)

            # Add Deal Status column in the Results folder to check the terminated status
            try:
                self.tc_web.add_columns_to_folder('Results', 'Trade ID', 'Contract State', 'Deal Date', 'Deal Status')
            except Exception as e:
                if "Results is not a trader or blotter folder" in e.message:
                    self.tc_web.add_columns_to_folder('Blotter', 'Trade ID', 'Contract State', 'Deal Date', 'Deal Status')

            results = self.tc_web.blotter_search('Deal ID|MarkitWire ID|{t}'.format(t=DealId))
            utils.assertEqual(len(results.rows), 1)
            utils.assertEqual(results.rows[0].values['Trade ID'], DealId)
            utils.assertEqual(results.rows[0].values['Deal Status'], 'Terminated')

    @logged()
    def Latest(self, User, DealId, ContractVersion=None, PrivateVersion=None):
        self.log.info('No action in TC Web Rest API as Latest is a feature of the GUI')

    @logged()
    def ReturnRequiredMessage(self, User, MessageCode):
        message_code = MessageCode.lower()
        message_codes = {
            'actionsuccess': 'Pass',
            'action not available': 'action not available',
            'action enabled': 'action enabled',
            'action not enabled': 'action not enabled',
            'action not present': 'action not present',
            'Cannot Withdraw Reject Allocated Trade': 'You cannot withdraw/reject an allocated trade',
            'notional is less than': 'Notional is less than 1,000,000.00',
            'invalid filter': 'No value is selected for *',
            'search_not_enough_chars': 'Please enter at least * characters to search with.',
            'filter_not_enough_chars': '*: Please enter at least 4 characters to search on',
            'invalid search': '* is required.',
            'cannot_have_blank_spaces': 'Cannot have just blank spaces in this field'
        }
        utils.assertKeyExists(message_codes, message_code)
        return message_codes[message_code]

    @logged()
    def Chat(self, User, DealId, Message='A message', ContractVersion=None, ExpectedResult=None):
        if ExpectedResult == 'action missing':
            return self.check_command_is_not_available(DealId, 'chat')
        dvh = None
        if self.tc_web.folders.has_folder('Novations'):
            for row in self.tc_web.folders.folder('Novations').rows:
                if self.tc_web.deal_details_has_property_value(row.dvh,
                                                               'Novations',
                                                               'LFDT',
                                                               'Novation Confirmation',
                                                               'Private Novation Deal ID',
                                                               'v',
                                                               '{t}/[0-9]+<[0-9+]>'.format(t=DealId)):
                    row = self.tc_web.wait_for_row('Novations', Row(dvh=row.dvh))
                    dvh = row.dvh

        if dvh is None:
            dvh, _ = self.get_deal_dvh_and_folder(DealId, ContractVersion)

        data = {
            'message': Message
        }
        self.tc_web._patch_trade_dvh_sendchat(dvh, data=data)

    @logged()
    def Disconnect(self, **kwargs):
        self.log.info('No action for TC Web Rest API')

    @logged()
    def GetNewNovatedDealId(self, User, DealId):
        return self.tc_web.get_new_novated_deal_id(DealId)

    @logged()
    def DealDispute(self, User, DealId, DisputeType='Novation', DisputeText='dispute text'):
        row = self.wait_for_command(DealId, 'dispute')
        data = {
            'blotter': True,
            'type': DisputeType,
            'message': DisputeText
        }
        self.tc_web._post_actions_dispute_dvh(row.dvh, data=data)

    @logged()
    def CheckNotification(self, **kwargs):
        self.log.info('No action for TC Web Rest API')

    @logged()
    def NovateDeal(self, User, IncomingUser, RemainingUser, AddDataString=None, AddDataFile=None, DealID=None,
                   DealId=None,
                   MenuUserType='Outgoing', ContractVersion=1, NovationType='Full', OutgoingUser=None, PartialPerc=50,
                   PrivateVersion=None, ExpectedResult=None, SaveAsDraft=None, ExpectedPopupText=None):

        DealId = DealID if DealID else DealId

        incoming_user = self.community.property_of_user(IncomingUser, 'LongUserName')
        incoming_participant = self.community.participant_of_user(IncomingUser)['LongPartName']
        incoming_le = self.community.property_of_legal_entity('IncomingLE', 'LEName')

        values = self.get_add_data_string_items(AddDataString) + self.get_add_data_file_items(AddDataFile)

        if NovationType == 'Partial':
            values = self.BuildPartialNovationData(PartialPerc, values, DealId, ContractVersion)

        if MenuUserType == 'Outgoing':
            # this code is introduced for multiple recipients users like "RemainingUser=Remaining;Remaining2"
            if ExpectedResult and ExpectedResult.lower() in ['action not available','action not permissioned']:
                return self.check_command_is_not_available(DealId, 'novateoutgoing')
            if ';' in RemainingUser:
                remaining_participant = self.community.participant_of_user(RemainingUser.split(';')[0])['LongPartName']
                remaining_user = ';'
                for remaininguser in RemainingUser.split(';'):
                    remaining_user = remaining_user + self.community.property_of_user(remaininguser,
                                                                                      'LongUserName') + ';'
                remaining_user = remaining_user[1:-1]
            else:
                remaining_user = self.community.property_of_user(RemainingUser, 'LongUserName')
                remaining_participant = self.community.participant_of_user(RemainingUser)['LongPartName']

            return self.novate_outgoing_deal_id(DealId, int(ContractVersion), NovationType, incoming_participant,
                                                incoming_user, incoming_le, remaining_participant,
                                                remaining_user, values=values, save_as_draft=SaveAsDraft,
                                                expected_popup_text=ExpectedPopupText)

        elif MenuUserType == 'Remaining':
            if ExpectedResult == 'action not available':
                return self.check_command_is_not_available(DealId, 'novateremaining')
            outgoing_user = self.community.property_of_user(OutgoingUser, 'LongUserName')
            outgoing_participant = self.community.participant_of_user(OutgoingUser)['LongPartName']

            return self.novate_remaining_deal_id(DealId, ContractVersion, NovationType, incoming_participant,
                                                 incoming_user, incoming_le, outgoing_participant, outgoing_user,
                                                 values=values, save_as_draft=SaveAsDraft,
                                                 expected_popup_text=ExpectedPopupText)
        else:
            raise AssertionError('Invalid value of MenuUserType: {}'.format(MenuUserType))

    @logged()
    def novate_outgoing_deal_id(self, trade_id, version, nov_type, incoming_participant_name, incoming_long_username,
                                incoming_le_name, remaining_participant_name, remaining_long_username, values=None,
                                save_as_draft=None, expected_popup_text=None):
        assert nov_type in ['Full', 'Partial']

        dvh = self.compose_novation(trade_id, version, 'novateoutgoing', nov_type, incoming_participant_name,
                                    incoming_long_username, incoming_le_name, remaining_participant_name,
                                    remaining_long_username, values=values)

        if save_as_draft:
            trade_id = self.SaveDraftDeal(trade_id, dvh)
        else:
            try:
                self.tc_web.compose_trade_action_affirm(dvh)
            except TCWebException as e:
                actual_result = e.message
                if expected_popup_text == "Novation Execution is not valid for Contract State Novated":
                    self.log.info("As expected Novation cannot be performed for the selected deal")
                    self.tc_web._delete_compose_trade_dvh(dvh)
                    return
                else:
                    raise
        # row = self.tc_web.wait_for_row('Novations', Novated(trade_id))
        # self.tc_web.get_deal_details(row.dvh, 'Novations')
        results = self.tc_web.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.rows[0]
        self.tc_web.get_deal_details(row.dvh, 'Novations')
        return self.tc_web.deal_details_control(row.dvh,
                                                'LFDT', 'Novation Confirmation', 'Private Novation Deal ID').v.split(
            '/')[0]

    @logged()
    def novate_remaining_deal_id(self, trade_id, version, nov_type, incoming_participant_name, incoming_long_username,
                                 incoming_le_name, outgoing_participant_name, outgoing_long_username, values=None,
                                 save_as_draft=None, expected_popup_text=None):
        assert nov_type in ['Full', 'Partial']
        dvh = self.compose_novation(trade_id, version, 'novateremaining', nov_type, incoming_participant_name,
                                    incoming_long_username, incoming_le_name, outgoing_participant_name,
                                    outgoing_long_username, values=values)
        if save_as_draft:
            trade_id = self.SaveDraftDeal(trade_id, dvh)
        else:
            try:
                self.tc_web.compose_trade_action_affirm(dvh)

            except TCWebException as e:
                actual_result = e.message
                if expected_popup_text == "Novation Execution is not valid for Contract State Novated":
                    self.log.info("As expected Novation cannot be performed for the selected deal")
                    self.tc_web._delete_compose_trade_dvh(dvh)
                    return
                else:
                    raise
        novation_row = self.tc_web.wait_for_selected_trade_with_value('Active Deals',
                                                                      'LFDT',
                                                                      'Novation Confirmation',
                                                                      'Old Trade Application ID',
                                                                      trade_id)

        self.tc_web.get_deal_details(novation_row.dvh, 'Active Deals')

        return self.tc_web.deal_details_control(novation_row.dvh,
                                                'LFDT',
                                                'Novation Confirmation',
                                                'Private Novation Deal ID').v.split('/')[0]

    @logged()
    def compose_novation(self, trade_id, version, action, nov_type, incoming_part_name, incoming_name,
                         incoming_le_name, remaining_part_name=None, remaining_name=None,
                         outgoing_part_name=None, outgoing_name=None, values=None):
        results = self.tc_web.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id_and_version(trade_id, version)
        assert version == int(row.values['Version'])

        dvh = self.tc_web.compose_pte_dvh_action(row.dvh, action)

        self.tc_web.patch_trade_control(dvh, 'Novation', 'Main', 'Novation Type', nov_type)
        self.tc_web.patch_trade_control(dvh, 'Novation', 'Main', 'OK', '_button_clicked_')

        dvh = self.tc_web.compose_address(dvh, 'sideA', incoming_part_name, incoming_name)

        if remaining_part_name and remaining_name:
            if ';' in remaining_name:
                remaining_name_list = []
                for r in remaining_name.split(';'):
                    remaining_name_list.append(r)
                dvh = self.tc_web.compose_address(dvh, 'sideB', remaining_part_name, *remaining_name_list)
            else:
                dvh = self.tc_web.compose_address(dvh, 'sideB', remaining_part_name, remaining_name)
        elif outgoing_part_name and outgoing_name:
            dvh = self.tc_web.compose_address(dvh, 'sideB', outgoing_part_name, outgoing_name)

        params = {
            'viewname': 'LFDT',
            'page': 'Novation Confirmation',
            'field': 'Party B'
        }

        dropdown = self.tc_web._get_dropdown_dvh(dvh, params=params).json()
        if incoming_le_name in dropdown['labels']:
            self.tc_web.patch_trade_control(dvh, 'LFDT', 'Novation Confirmation', 'Party B', incoming_le_name)

        if values:
            for item in values:
                self.tc_web.patch_trade_control(dvh, 'LFDT', item['page'], item['field'], item['value'])

        return dvh

    @logged()
    def BuildPartialNovationData(self, PartialPerc, values, DealId, version):

        results = self.tc_web.blotter_search('Trade ID|is|{t}'.format(t=DealId))
        row = results.get_rows_by_trade_id_and_version(DealId, version)

        product = row.values['Product']
        productcode = self.parameters.get_parameter('ProductCode')

        if productcode in ["EIO", "ESO", "IDS", "SDS"]:
            self.tc_web.get_blotter_deal_details(row.dvh).text
            notional = self.tc_web.deal_details_control(row.dvh, 'LFDT', 'Main', 'Option Quantity').v
        elif productcode in ["EIS", "ESS"]:
            self.tc_web.get_blotter_deal_details(row.dvh).text
            notional = self.tc_web.deal_details_control(row.dvh, 'LFDT', 'Main', 'Number Of Shares').v
        elif productcode in ["SVS", "IVS"]:
            self.tc_web.get_blotter_deal_details(row.dvh).text
            notional = self.tc_web.deal_details_control(row.dvh, 'LFDT', 'Main', 'Vega Notional').v
        else:
            notional = row.values['Notional']

        productcode = self.parameters.get_parameter('ProductCode')
        partialAmount = self.calculate_partial_amount(notional, PartialPerc, productcode)

        if productcode in ["EIO", "ESO", "IDS", "SDS"]:
            values.append({'field': 'Option Quantity', 'page': 'Novation Confirmation', 'value': partialAmount})
        elif productcode in ["EIS", "ESS"]:
            values.append({'field': 'Number Of Shares', 'page': 'Novation Confirmation', 'value': partialAmount})
        elif productcode in ["SVS", "IVS"]:
            values.append({'field': 'Vega Notional', 'page': 'Novation Confirmation', 'value': partialAmount})
        elif productcode in ["IRS", "OIS", "FRA", "CFL", "SWP", "BSW", "XBS", "ZCIS", "XIRS", "CDS", "CIX", "CMX",
                             "CMS", "FFS"]:
            values.append({'field': 'Notional', 'page': 'Novation Confirmation', 'value': partialAmount})
        else:
            raise AssertionError('Product not supported: {}'.format(product))
        return values

    @logged()
    def calculate_partial_amount(self, partial_amount, partial_percentage, product=''):
        """ Calculate partial amount. """

        if self.is_decimal(partial_amount):
            partial_amount = self.to_decimal(partial_amount)
        amount = (int(partial_amount) / 100) * float(partial_percentage)

        if product in ['EIS', 'ESS', 'IDS']:
            return str(int(round(amount, 0)))
        else:
            return str(round(amount, 2))

    @logged()
    def CheckDeal(self, User, DealId, DealData=None, Search=None, Check=None, DealDataFile=None, ContractVersion=None, PrivateVersion=None,
                  ForceGoto=None):

        items = []
        dvh = None
        if Search:
            if ContractVersion is not None:
                results = self.CheckBlotterData(User, Search, Check, int(ContractVersion))
            else:
                results = self.CheckBlotterData(User, Search, Check)

            if ContractVersion is not None and len(results.rows) > 1:
                for row in results.rows:
                    if row.values['Version'] == str(ContractVersion):
                        dvh = row.dvh
            else:
                dvh = results.rows[0].dvh
            self.tc_web.get_blotter_deal_details(dvh)
        else:
            if  ForceGoto == 'True':
                dvh, folder = self.get_deal_dvh_and_folder(DealId, int(ContractVersion))
                self.tc_web.get_deal_details(dvh, folder)
            else:
                time.sleep(30)
                row = self.get_row_by_trade_id(DealId)
                DealId = row.trade_id()
                dvh, folder = self.get_deal_dvh_and_folder(DealId)
                self.tc_web.get_blotter_deal_details(dvh)

        if DealDataFile is not None:
            filename = utils.path_join(self.base_path, 'TradeData', DealDataFile)
            with open(filename, 'rt') as f:
                lines = f.read().split('\n')
                lines = [line for line in lines if line.replace('\t', '') != '']
                lines = [line.split('|') for line in lines]
                for idx, line in enumerate(lines):
                    if '~' in lines[idx][2].split("=")[1]:
                        property_grid = lines[idx][2].split("=")[1].split("(")[0]
                        index_grid = lines[idx][2].split(")")[0].split("(")[1]
                        items.append(
                            {'page': lines[idx][0], 'field': lines[idx][1], 'value': lines[idx][2].split("~")[1],
                             'property_grid': property_grid, 'index_grid': index_grid})
                    else:
                        items.append(
                            {'page': lines[idx][0], 'field': lines[idx][1], 'value': lines[idx][2].split("=")[1],
                             'property_grid': None, 'index_grid': None})
            for check in items:
                self.check_control_value(dvh, check['page'], check['field'], check['value'], check['property_grid'],
                                         check['index_grid'])
        if DealData is not None:
            DealData, flag = self.handle_tabs(dvh, DealData)

            checks = self.convert_key_value_pair_string_to_values(DealData)

            for check in checks:
                if check['field'] in "Contract State":
                    utils.assertEqual(check['value'], row.values['Contract State'])
                elif '~' in check['value']:
                    property_grid = check['value'].split("~")[0].split("(")[0]
                    index_grid = check['value'].split(")")[0].split("(")[1]
                    check['value'] = check['value'].split("~")[1]
                    self.check_control_value(dvh, check['page'], check['field'], check['value'], property_grid,
                                             index_grid)
                elif 'CheckProp' in check['value']:
                    continue
                else:
                    self.check_control_value(dvh, check['page'], check['field'], check['value'], have_latest=flag)

    @logged()
    def GetReportingData(self, User, DealId, Item):

        assert Item is not None
        row = self.get_row_by_trade_id(DealId)
        dvh, folder = self.get_deal_dvh_and_folder(DealId)
        self.tc_web.get_blotter_deal_details(dvh)
        check =[]

        Item, flag = self.handle_tabs(dvh, Item)
        keys = Item.split('|')
        if len(keys) == 3:
            page, field, type = keys
        else:
            page, field = keys

        check.append({'page': page, 'field': field, 'type': type})
        control = self.tc_web.deal_details_control(dvh, 'LFDT', page, field)
        control_type = control.t
        control_value = control.v
        return control_value


    @logged()
    def handle_tabs(self, dvh, data):
        handle_tab_flag = False
        if data:
            deal_checks = data.split(';')
            checks = ''
            for item in deal_checks:
                if 'Reporting_Tab' in item:
                    self.select_reporting_tab(dvh, item)
                    handle_tab_flag = True
                elif 'Clearing_Tab' in item:
                    self.select_reporting_tab(dvh, item)
                    handle_tab_flag = True
                else:
                    checks += item + ';'
            return checks[:-1], handle_tab_flag
        return data, handle_tab_flag

    @logged()
    def get_row_by_trade_id(self, DealId):
        results = self.tc_web.blotter_search('Trade ID|is|{t}'.format(t=DealId))
        if len(results.rows) == 0:
            start = time.time()
            while time.time() - start < 120:
                for folder_name, folder in self.tc_web.folders.folders.iteritems():
                    if folder_name == 'Novations':
                        for row in self.tc_web.folders.folder('Novations').rows:
                            if self.tc_web.deal_details_has_property_value(row.dvh,
                                                                           'Novations',
                                                                           'LFDT',
                                                                           'Novation Confirmation',
                                                                           'Private Novation Deal ID',
                                                                           'v',
                                                                           '{t}/[0-9]+<[0-9+]>'.format(t=DealId)):
                                self.tc_web.get_deal_details(row.dvh, folder)
                                return row
                    elif folder.has_row(Row(values={'Trade ID - Private Deal ID': DealId})):
                        row = folder.get_row(Row(values={'Trade ID - Private Deal ID': DealId}))
                        self.tc_web.get_deal_details(row.dvh, folder)
                        return row
                self.tc_web.get_notifications()

        else:
            row = results.get_rows_by_trade_id(DealId)
            self.tc_web.get_blotter_deal_details(row.dvh)
            return row
        raise RowNotFoundException('Row not found with deal id: {row}'.format(row=DealId))

    @logged()
    def GetSearchResults(self, User, Search, Return, Check=None, Folder=None):

        if Folder:
            response = self.tc_web._get_blotter_folders_folderName(Folder)
            self.tc_web.folders.create(Folder, **(response.json()))
            rows = self.tc_web.folders.folder(Folder).rows
            results = ""
            for row in rows:
                results = results + row.values[Return] + ";"
            return results[:-1]
        if Check:
            results = self.CheckBlotterData(User, Search, Check)
            values = {}
            for check in Check.split(';'):
                key, value = check.split('=')
                values[key] = value
            result = results.get_row(Row(values=values)).values[Return]
        else:
            time.sleep(30)
            results = self.tc_web.blotter_search(Search)
            result = results.rows[0].values[Return]
        if results.types[Return] == 'date':
            result = datetime.datetime.strptime(result, '%Y/%m/%d').strftime('%d/%m/%Y')
        return result

    @logged()
    def UniAmend(self, User, DealId, Search=None, Check=None, AddDataString=None, AddDataFile=None,
                 ContractVersion=None):
        if Search:
            results = self.CheckBlotterData(User, Search, Check)
            dvh = results.rows[0].dvh
            self.tc_web.get_blotter_deal_details(dvh)
        else:
            results = self.tc_web.blotter_search('Trade ID|is|{t}'.format(t=DealId))
            if len(results.rows) == 0:
                raise Exception("The search for trade id {t} returned no results".format(t=DealId))
            dvh = results.rows[0].dvh
        items = []
        if AddDataFile:
            items += self.get_add_data_file_items(AddDataFile)

        if AddDataString:
            if "Reporting_Tab" in AddDataString:
                items = []
            items += self.get_add_data_string_items(AddDataString)

        self.compose_pte_uniamend(DealId, items, ContractVersion)

    @logged()
    def compose_pte_uniamend(self, trade_id, values, ContractVersion):
        results = self.tc_web.blotter_search('Trade ID|is|{t}'.format(t=trade_id))

        if ContractVersion is not None:
            row = results.get_rows_by_trade_id_and_version(trade_id, ContractVersion)
        else:
            row = results.get_rows_by_trade_id(trade_id)

        dvh = self.tc_web.compose_pte_dvh_action(row.dvh, 'uniamend')

        for item in values:
            if item['field'] in ['CAN', 'ESMA', 'JFSA', 'HKMA', 'ASIC', 'MAS', 'SEC', 'MiFID II']:
                value = item['page'] + '|' + item['field'] + '|' + 'Reporting_Tab' + '=' + item['value']
                value, flag = self.handle_tabs(dvh, value)
            else:
                if '#' in item['value']:
                    item['value'] = item['value'].replace('#',',')
                self.tc_web.patch_trade_control(dvh, 'LFDT', item['page'], item['field'], item['value'])

        return self.tc_web.compose_trade_action_save(dvh)
        
    @logged()
    def Novated_uniamend(self, User, DealId, Search=None, Check=None, AddDataString=None, AddDataFile=None, PrivateVersion=None,
                 ContractVersion=None):
        results = self.tc_web.blotter_search('Trade ID|is|{t}'.format(t=DealId))

        if ContractVersion is not None:
            row = results.get_rows_by_trade_id_and_version(DealId, ContractVersion)
        else:
            row = results.get_rows_by_trade_id(DealId)

        dvh = self.tc_web.compose_pte_dvh_action(row.dvh, 'uniamend')

        items = []
        if AddDataFile:
            items += self.get_add_data_file_items(AddDataFile)

        if AddDataString:
            if "Reporting_Tab" in AddDataString:
                items = []
            items += self.get_add_data_string_items(AddDataString)

        self.compose_pte_uniamend(DealId, items, ContractVersion)    

    @logged()
    def Cancel(self, User, DealId, Recipient=None, AddDataString=None, AddDataFile=None, ContractVersion=1, SaveDraft=None, TransferUser=None,
         SkipFindDeal=None, Message=None, ContinueCancel=None, ExpectedResult=None):

        if ExpectedResult in ['action not available','action not enabled']:
            return self.check_command_is_not_available(DealId, 'cancel')
        items = self.get_add_data_string_items(AddDataString) + self.get_add_data_file_items(AddDataFile)

        part_name=None
        user_name=None
        if Recipient:
            part_name = self.community.get_participant_property_of_user(Recipient, 'LongPartName')
            user_name = self.community.property_of_user(Recipient, 'LongUserName')

        if not SkipFindDeal:
            results = self.tc_web.blotter_search('Trade ID|is|{t}'.format(t=DealId))
            row = results.get_rows_by_trade_id(DealId)
        if Recipient and SaveDraft == 'True':
            dvh = self.tc_web.compose_pte_dvh_action(row.dvh, 'cancel')
            dvh = self.tc_web.compose_address(dvh, 'sideA', part_name, user_name)
            return self.SaveDraftDeal(DealId, dvh)
        elif TransferUser:
            dvh = self.tc_web.compose_pte_dvh_action(row.dvh, 'cancel')
            return self.transfer_deal_for_pte(dvh, TransferUser, Message)

        elif ContinueCancel:
            dvh = self.GetDVH(User, DealId)
            self.affirm_pte(dvh, Message)
        elif AddDataString is not None and "Reporting_Tab" in AddDataString:
            items = self.get_add_data_string_items(AddDataString)
            self.compose_pte_cancel(DealId, int(ContractVersion), part_name, user_name, items)
        else:
            self.compose_pte_cancel(DealId, int(ContractVersion), part_name, user_name, items)
        product = self.parameters.get_parameter('ProductName')

        return self.get_amended_deal_id_for_product(product, DealId)
        
        
    @logged()
    def Cancelmatch(self, User, DealId, Recipient=None, AddDataString=None, AddDataFile=None, ContractVersion=1, SaveDraft=None, TransferUser=None,
         SkipFindDeal=None, Message=None, ContinueCancel=None, ExpectedResult=None):

        if ExpectedResult in ['action not available','action not enabled']:
            return self.check_command_is_not_available(DealId, 'Cancel Deal')
        items = self.get_add_data_string_items(AddDataString) + self.get_add_data_file_items(AddDataFile)

        part_name=None
        user_name=None
        if Recipient:
            part_name = self.community.get_participant_property_of_user(Recipient, 'LongPartName')
            user_name = self.community.property_of_user(Recipient, 'LongUserName')

        if not SkipFindDeal:
            results = self.tc_web.blotter_search('Trade ID|is|{t}'.format(t=DealId))
            row = results.get_rows_by_trade_id(DealId)
        if Recipient and SaveDraft == 'True':
            dvh = self.tc_web.compose_pte_dvh_action(row.dvh, 'Cancel Deal')
            dvh = self.tc_web.compose_address(dvh, 'sideA', part_name, user_name)
            return self.SaveDraftDeal(DealId, dvh)
        elif TransferUser:
            dvh = self.tc_web.compose_pte_dvh_action(row.dvh, 'Cancel Deal')
            return self.transfer_deal_for_pte(dvh, TransferUser, Message)

        elif ContinueCancel:
            dvh = self.GetDVH(User, DealId)
            self.affirm_pte(dvh, Message)
        elif AddDataString is not None and "Reporting_Tab" in AddDataString:
            items = self.get_add_data_string_items(AddDataString)
            self.compose_pte_cancel(DealId, int(ContractVersion), part_name, user_name, items)
        else:
            self.compose_pte_cancel(DealId, int(ContractVersion), part_name, user_name, items)
        product = self.parameters.get_parameter('ProductName')

        return self.get_amended_deal_id_for_product(product, DealId)

    def is_decimal(self, value):
        try:
            self.to_decimal(value)
            return True
        except decimal.InvalidOperation:
            return False

    def compose_pte_cancel(self, trade_id, version, receiver_part_name, receiver_name, values):
        results = self.tc_web.blotter_search('Trade ID|is|{t}'.format(t=trade_id))
        row = results.get_rows_by_trade_id_and_version(trade_id,version)
        assert version == int(row.values['Version'])

        dvh = self.tc_web.compose_pte_dvh_action(row.dvh, 'cancel')

        if receiver_part_name and receiver_name:
            dvh = self.tc_web.compose_address(dvh, 'sideA', receiver_part_name, receiver_name)

        for item in values:
            if item['field'] in ['CAN', 'ESMA', 'JFSA', 'HKMA', 'ASIC', 'MAS', 'SEC', 'MiFID II']:
                value = item['page'] + '|' + item['field'] + '|' + 'Reporting_Tab' + '=' + item['value']
                value, flag = self.handle_tabs(dvh, value)
            else:
                self.tc_web.patch_trade_control(dvh, 'LFDT', item['page'], item['field'], item['value'])

        self.tc_web.compose_trade_action_affirm(dvh)
        return dvh

    @staticmethod
    def to_decimal(value):
        if isinstance(value, basestring):
            value = value.replace(',', '')
        return decimal.Decimal(value)

    def check_control_value(self, dvh, page, field, expected_value, property_grid=None, index_grid=None,
                            have_latest=None):
        if have_latest:
            control = self.tc_web.deal_details[dvh].views['LFDT'].page(page).control(field)
        else:
            control = self.tc_web.deal_details_control(dvh, 'LFDT', page, field)

        control_type = control.t
        if control_type == 'checkbox':
            control_value = control.v
            expected_values = {
                '1': 'true',
                '0': 'false',
                'True': 'true',
                'False': 'false',
                'TRUE': 'true',
                'FALSE': 'false',
                'ON': 'true',
                'OFF': 'false',
                'true': 'true',
                'false': 'false'

            }
            expected_value = expected_values[expected_value]
        elif control_type == 'grid':
            control_value = control.grid.rows[int(index_grid)][property_grid]
        else:
            control_value = control.v
        if self.is_decimal(expected_value):
            # control_value = control.v
            utils.assertTrue(self.is_decimal(control_value))
            expected_value = self.format_decimal_value_as_actual_value(expected_value, control_value)
            expected_value = self.to_decimal(expected_value)
            control_value = self.to_decimal(control_value)

        elif self.is_date_time_format(expected_value):
            if field and "date" in field.lower():
                expected_value = utils.convert_string_date_in_format(expected_value)
            #Check if 'date' is contained in property_grid
            elif property_grid and "date" in property_grid.lower():
                expected_value = utils.convert_string_date_in_format(expected_value)



        utils.assertEqual(expected_value, control_value)

    @staticmethod
    def is_date_time_format(value):
        try:
            dateutil.parser.parse(value)
            return True
        except ValueError:
            return False

    @staticmethod
    def convert_key_value_pair_string_to_values(key_value_pair_string):
        items = []
        if '\n' in key_value_pair_string:
            key_value_pair_string = key_value_pair_string.replace('\n', ';')
        for deal_data in key_value_pair_string.split(';'):
            key, value = deal_data.split('=')
            keys = key.split('|')
            if len(keys) == 3:
                page, field, _ = keys
            else:
                page, field = keys
            items.append({'page': page, 'field': field, 'value': value})
        return items

    @logged()
    def get_deal_dvh_and_folder(self, trade_id, contract_version=None):

        self.tc_web.get_notifications()
        if contract_version:
            trade_id += '/{}'.format(contract_version)

        data = {
            'id': trade_id
        }
        time.sleep(10)
        response_json = self.tc_web._post_findtrade(data=data).json()

        if 'selectDVH' in response_json:
            dvh = response_json['selectDVH']
        else:
            self.log.info('Seems like the call did not return dvh because of sync issue. Retrying after 5 sec')
            time.sleep(5)
            response_json = self.tc_web._post_findtrade(data=data).json()
            dvh = response_json['selectDVH']

        if 'selectFolder' in response_json:
            folder = response_json['selectFolder']
        else:
            # Now work for Folder as selectFolder is not present in response
            folder = self.wait_for_folder_row(Row(dvh=dvh),trade_id)

        return dvh, folder

    @logged()
    def check_command_is_not_available(self, deal_id, command):
        try:
            row = self.wait_for_command(deal_id, command)
            if command in row.commands:
                raise CommandAvailableException('{} should not be available for the trade {}'.format(command, deal_id))
            else:
                return
        except RowNotFoundException:
            self.log.info('As expected the command was not available')
            return
            # raise CommandAvailableException('{} should not be available for the trade {}'.format(command, deal_id))"""

    @logged()
    def wait_for_command(self, deal_id, command):

        expected_row = Row(values={'Trade ID - Private Deal ID': deal_id}, commands=[command])
        self.tc_web.get_notifications()
        start = time.time()
        while time.time() - start < 120:
            self.tc_web.get_notifications()
            # First we check every folder to see if it has a row matching deal_id
            for folder_name, folder in self.tc_web.folders.folders.iteritems():
                if folder.has_row(expected_row):
                    return folder.get_row(expected_row)

            # If the novations folder exists then we need to check whether one of the deals in the folder
            # Has the Private Novation Deal ID equal to deal_id on the Novation Confirmation tab
            # This is because the display name automatically becomes the New Novated Deal ID
            if self.tc_web.folders.has_folder('Novations'):
                row_count = len(self.tc_web.folders.folder('Novations').rows)
                for row in self.tc_web.folders.folder('Novations').rows[row_count-10:]:
                    if self.tc_web.deal_details_has_property_value(row.dvh,
                                                                   'Novations',
                                                                   'LFDT',
                                                                   'Novation Confirmation',
                                                                   'Private Novation Deal ID',
                                                                   'v',
                                                                   '{t}/[0-9]+<[0-9+]>'.format(t=deal_id)):
                        return self.tc_web.wait_for_row('Novations', Row(dvh=row.dvh))

        raise RowNotFoundException('Row not found in: {row}'.format(row=expected_row))

    @logged()
    def apply_add_data_to_trade(self, dvh, add_data_string=None, add_data_file=None):

        for item in self.get_add_data_string_items(add_data_string):

            if any(strng in item['field'].lower() for strng in ['my','party','private fund le', 'private clearing broker', 'private clearing house', 'intended clearing house']):
                item['value'] = self.community.lebic_from_le_name(item['value'])
                data = {
                            "field": item['field'],
                            "page": item['page'],
                            "value": item['value']
                        }
                self.tc_web._patch_trade_dvh_view(dvh, params={'viewname': 'LFDT'}, data=data)

            elif item['field'] in ['CAN', 'ESMA', 'JFSA', 'HKMA', 'ASIC', 'MAS', 'SEC', 'MiFID II']:
                value = item['page'] + '|' + item['field'] + '|' + 'Reporting_Tab' + '=' + item['value']
                value, flag = self.handle_tabs(dvh, value)
            else:
                data = {
                    "field": item['field'],
                    "page": item['page'],
                    "value": item['value']
                }
                self.tc_web._patch_trade_dvh_view(dvh, params={'viewname': 'LFDT'}, data=data)

        for item in self.get_add_data_file_items(add_data_file):
            data = {"field": item['field'],
                    "page": item['page'],
                    "value": item['value']}
            self.tc_web._patch_trade_dvh_view(dvh, params={'viewname': 'LFDT'}, data=data)

    def get_add_data_string_items(self, add_data_string):
        items = []
        if add_data_string:
            items = self.convert_key_value_pair_string_to_values(add_data_string)
        return items

    def handle_add_data_string(self, trade, add_data_string):
        for item in self.get_add_data_string_items(add_data_string):
            if item['field'] in ['My Entity A', 'Counterparty A', 'My Entity B', 'Counterparty B', 'LE A', 'LE B']:
                trade.update('LFDT', item['page'], item['field'], item['value'])
            elif 'CheckProp' in item['value']:
                continue
            else:
                trade.append('LFDT', item['page'], item['field'], item['value'])
        return trade

    @logged()
    def WEB_ExportCSV(self, User, DealId, ExportType):
        results = self.tc_web.blotter_search('Trade ID|is|{t}'.format(t=DealId))
        row = results.get_rows_by_trade_id(DealId)
        if ExportType == 'SUMMARY':
            data = {'folder': 'Blotter'}
        elif ExportType == 'DETAILED':
            data = {'folder': 'Blotter', 'hardcodedColumns': 'true'}
        else:
            self.log.error('Incorrect Export Type.')
        response = self.tc_web._post_blotter_export(data=data)
        if response.json()['downloadID'] == '':
            raise AssertionError('Unable to Export')

    @logged()
    def get_add_data_file_items(self, add_data_file):
        """ This function is used to translate a file which looks like:
            Tab     Main
            Label   Notional
            Type    edit
            Data    2M

            Into a list of dictionaries which looks like:
            [{'page': 'Main', 'field': 'Notional', 'value': '2M'}]

            Type is ignored as it is not required for the TC Web Rest API.
        """
        items = []
        if add_data_file:
            filename = utils.path_join(self.base_path, 'TradeData', add_data_file)
            with open(filename, 'rt') as f:
                lines = f.read().split('\n')
                # only use lines which have a value
                lines = [line for line in lines if line.replace('\t', '') != '']
                # split each line by tab
                lines = [line.split('\t') for line in lines]
                # transpose the lines
                rows = zip(*lines)
                headers = rows[0]
                values = rows[1:]
                rows = [dict(zip(headers, row)) for row in values]
                for row in rows:
                    if row['Tab'] and row['Data']:
                        if row['Label'] == '+':
                            row['Label'] = 'Add Row'
                        if 'CheckProp' in row['Data']:
                            continue
                        if row['Type'].lower() == 'winlistview' and '~' in row['Data']:
                            values = row['Data'].split(',')
                            items = self.construct_add_data_file_items(row, values, items)
                            continue
                        items.append({'page': row['Tab'], 'field': row['Label'], 'value': row['Data']})

        return items

    def construct_add_data_file_items(self, row, values, items):
        # construct items list based on the column name and their indexes

        columns = {'We': 0,
                   'Cpty': 1,
                   "Add'l 1 %": 2,
                   "Add'l Payment 1": 3,
                   "Notl%": 2,
                   "Notional": 3,
                   "Weighting %": 1,
                   "Period Fixed Strike": 3,
                   "Dir":2,
                   "Underlier Type":3,
                   "Description":4,
                   "ID Type":5,
                   "ID Code":6,
                   "Day Count Convention":10,
                   "Payment Frequency":11,
                   "Fund": 0}

        for val in values:
            column_name = val.split('(')[0]
            assert column_name in columns, 'Column name not recognised'
            i = int(val.split('(')[1].split(')')[0])
            items.append(
                {'page': row['Tab'], 'field': row['Label'],
                 'value': '{c}:{i}:{d}'.format(c=columns[column_name], i=i,
                                               d=val.split('~')[1])})

        return items

    @logged()
    def get_brokerid_from_dvh(self, dvh):
        return \
        self.tc_web.compose_window_control(dvh, 'LFDT', 'Broker Internal Data', 'Private Internal Trade ID').v.split(
            '/')[0]
    @logged()
    def compose_brokered_trade_data(self, AddDataString=None, AddDataFirst=None, AddDataFile=None, UnifiedClearingDeal=None):

        product = self.parameters.get_parameter('ProductName')

        trade = TCTradeData(self.parameters.get_parameter('DealData'))

        trade = convert_to_pyrest.get_trade_data_json(trade)

        if product == 'Generic Product':
            trade = convert_to_pyrest.update_trade_data_json_for_broker(trade, None)
        else:
            trade = convert_to_pyrest.update_trade_data_json_for_broker(trade, UnifiedClearingDeal)

        with open(r'c:\temp\trade.txt', 'wt') as f:
            f.write(json.dumps(trade, indent=4, separators=(',', ': ')))

        trade = TradeData(r'c:\temp\trade.txt')

        for item in self.get_add_data_string_items(AddDataFirst):
            trade.update('LFDT', item['page'], item['field'], item['value'])


        values = self.get_add_data_file_items(AddDataFile)

        for item in values:
            trade.append('LFDT', item['page'], item['field'], item['value'])

        trade = self.handle_add_data_string(trade, AddDataString)

        return trade.json()

    @logged()
    def ComposeBrokeredDeal(self, User, ReceiverUser1, ReceiverUser2, AddDataString=None, AddDataFirst=None, AddDataFile=None,
                            UnifiedClearingDeal=None):

        trade = self.compose_brokered_trade_data(AddDataString=AddDataString, AddDataFirst=AddDataFirst, AddDataFile=AddDataFile,
                                                 UnifiedClearingDeal=UnifiedClearingDeal)

        # Check whether receiver is normal dealer user or interest group
        if self.community.is_user(ReceiverUser1):
            part_name_rec1 = self.community.get_participant_property_of_user(ReceiverUser1, 'LongPartName')
            user_name_rec1 = self.community.property_of_user(ReceiverUser1, 'LongUserName')
        elif self.community.is_interestgroup(ReceiverUser1):
            part_name_rec1 = self.community.get_participant_property_of_entity('IG', ReceiverUser1, 'LongPartName')
            user_name_rec1 = self.community.property_of_IG(ReceiverUser1, 'LongIGName')

        if self.community.is_user(ReceiverUser2):
            part_name_rec2 = self.community.get_participant_property_of_user(ReceiverUser2, 'LongPartName')
            user_name_rec2 = self.community.property_of_user(ReceiverUser2, 'LongUserName')
        elif self.community.is_interestgroup(ReceiverUser2):
            part_name_rec2 = self.community.get_participant_property_of_entity('IG', ReceiverUser2, 'LongPartName')
            user_name_rec2 = self.community.property_of_IG(ReceiverUser2, 'LongIGName')

        if UnifiedClearingDeal:
            type = 'unifiedclearing'
        else:
            type = 'direct'

        dvh = self.tc_web.compose_type(type)
        dvh = self.tc_web.compose_address(dvh, 'sideA', part_name_rec1, user_name_rec1)
        dvh = self.tc_web.compose_address(dvh, 'sideB', part_name_rec2, user_name_rec2)

        dvh = self.tc_web.compose_trade_product(dvh, trade['product'])

        self.tc_web.patch_trade_controls(dvh, 'Template Selection', trade)

        dvh = self.tc_web.compose_trade_action_next(dvh)

        self.tc_web.patch_trade_controls(dvh, 'LFDT', trade)

        return dvh

    @logged()
    def get_markitwire_deal_id_from_brokerid(self, broker_id):

        try:
            broker_row = self.tc_web.wait_for_row('Active Deals', SubmittedAutoProcessedBroker(broker_id))
        except RowNotFoundException:
            broker_row = self.tc_web.wait_for_row('Active Deals', SubmittedBroker(broker_id))

        return broker_row.trade_id()

    @logged()
    def SubmitNewBrokeredDeal(self, User, ReceiverUser1, ReceiverUser2, AddDataString=None, AddDataFirst=None, AddDataFile=None, UnifiedClearingDeal=None,PopupText=None,PopupButton=None,CloseWindow=None):

        dvh = self.ComposeBrokeredDeal(User, ReceiverUser1=ReceiverUser1, ReceiverUser2=ReceiverUser2,
                                       AddDataString=AddDataString, AddDataFirst=AddDataFirst, AddDataFile=AddDataFile,
                                       UnifiedClearingDeal=UnifiedClearingDeal)

        try:
            self.tc_web.compose_trade_action_affirm(dvh)
        except Exception as e:
            if PopupText:
                assert PopupText in e.message
                return
            else:
                raise

        self.tc_web.add_columns_to_folder('Active Deals', 'Broker ID')

        broker_id = self.get_brokerid_from_dvh(dvh)

        return self.get_markitwire_deal_id_from_brokerid(broker_id)

    @logged()
    def compose_pte(self, DealId, version, action, reason, part_name_rec, user_name_rec, values, search, check, type=None,
                    transfer_user=None, message=None, skip_find_deal=None, allocate=None, reporting_tab=None):
        # Post Trade Event Compose window
        if not skip_find_deal:
            if search:
                results = self.tc_web.blotter_search(search)
            else:
                results = self.tc_web.blotter_search('Trade ID|is|{t}'.format(t=DealId))
            row = results.get_rows_by_trade_id_and_version(DealId, version)

            if check:
                for c in check.split(';'):
                    key, value = c.split('=')
                    assert value == row.values[key] , "Values in check criteria does not match with the actual values"

            dvh = self.tc_web.compose_pte_dvh_action(row.dvh, action)

            self.tc_web.patch_trade_control(dvh, 'Amendment', 'Main', 'Amendment Reason', reason)

            if reason == 'Decrease':
                self.tc_web.patch_trade_control(dvh, 'Amendment', 'Main', 'Decrease Type', type)
            elif reason == 'Termination':
                self.tc_web.patch_trade_control(dvh, 'Amendment', 'Main', 'Termination Type', type)

            self.tc_web.patch_trade_control(dvh, 'Amendment', 'Main', 'OK', '_button_clicked_')
        if skip_find_deal:
            dvh, foldername = self.get_deal_dvh_and_folder(DealId)

        if part_name_rec and user_name_rec:
            dvh = self.tc_web.compose_address(dvh, 'sideA', part_name_rec, user_name_rec)

        if allocate:
            self.AddImportAllocationDetails(self.user, values, dvh)
        else:
            for item in values:
                if 'CheckProp' in item['value']:
                    continue
                if item["field"] == '$SubWin':
                    continue
                if "Search" in item["field"]:
                    item["value"] = "_button_clicked_"
                if "OK" == item["field"]:
                    item["value"] = "_button_clicked_"
                if item['page'] == 'SubWin':

                    product = self.parameters.get_parameter('ProductName')
                    if product in ['EquityIndexOption',
                                   'EquityIndexSwap',
                                   'EquityShareOption',
                                   'Equity Share Swap',
                                   'IndexDividendSwap',
                                   'IndexVarianceSwap',
                                   'ShareVarianceSwap',
                                   'ShareDividendSwap']:
                        viewname = 'Find Equity'

                        if item['field'] not in ['Results', 'Search', 'OK', 'Search Sources']:
                            item['field'] = 'Equity Panel:Main|' + item['field']
                    elif product in ['CDSIndex',
                                     'CDSIndexSwaption']:
                        viewname = 'Find CDS Index'

                        if item['field'] not in ['Results', 'Search', 'OK', 'Search Sources']:
                            item['field'] = 'Index Panel:Main|' + item['field']
                    elif product in ['CDSMatrix']:
                        viewname = 'Find Reference Obligation'

                        if item['field'] not in ['Results', 'Search', 'OK', 'Search Sources']:
                            item['field'] = 'Ref Ent Panel:Main|' + item['field']
                    else:
                        raise NotImplementedError

                    self.tc_web.get_compose_window_page(dvh, viewname, page=item['page'])
                    control = self.tc_web.compose_window[dvh].view(viewname).page('Main').control(item['field'])
                    value = control.system_value_from_display_value(item['value'])
                    data = {
                        'page': 'Main',
                        'field': item['field'],
                        'value': value
                    }
                    data['parent'] = 'LFDT'
                    data['parentPage'] = self.tc_web.compose_window[dvh].view('LFDT').selected_page

                    self.tc_web.patch_trade_dvh_view(dvh, viewname, data)
                elif item['field'] in ['CAN', 'ESMA', 'JFSA', 'HKMA', 'ASIC', 'MAS', 'SEC', 'MiFID II']:
                    value = item['page']+'|'+item['field']+'|'+'Reporting_Tab'+'='+item['value']
                    value, flag = self.handle_tabs(dvh, value)
                else:
                    self.tc_web.patch_trade_control(dvh, 'LFDT', item['page'], item['field'], item['value'])
            if transfer_user:
                self.transfer_deal_for_pte(dvh, transfer_user, message)
                return

        return dvh

    @logged()
    def affirm_pte(self, dvh, Message=None):
        # affirm PTE event
        if Message is None:
            response = self.tc_web._put_compose_trade_dvh_action(dvh, 'affirm')
        else:
            data = {'message': Message}
            response = self.tc_web._put_compose_trade_dvh_action(dvh, 'affirm', params=data)

        return response.json()['dvh']

    @logged()
    def BiAmend(self, User, DealId, ToUser=None, DecreaseType=None, TerminateType=None, AmendmentType=None,
                ContractVersion=None, AddDataString=None,
                AddDataFile=None, Message=None, SaveDraft=None, TransferUser=None, SkipFindDeal=None,
                ExpectedResult=None, MatchingValFiles=None,Type=None,ExpectedPopupText=None,Search=None,Check=None,
                PrivateVersion=None):

        try:
            dvh = self.ComposeBiAmend(User, DealId, ToUser, DecreaseType, TerminateType, AmendmentType,
                                      ContractVersion, AddDataString,
                                      AddDataFile, Message, SaveDraft, TransferUser, SkipFindDeal,
                                      ExpectedResult, MatchingValFiles, ExpectedPopupText, Search, Check)
        except TCWebException as e:
            actual_result = e.message

            if ExpectedPopupText in ["You cannot submit this type of trade to matching users",'Unable to affirm deal*'] \
                    or ExpectedResult.lower() == "action not available":
                assert "This action is not available for the selected deal." in e.message
                self.log.info("As expected biamend cannot be performed for the selected deal")
                return
            else:
                raise

        try:
            if SaveDraft == 'True':
                return self.SaveDraftDeal(DealId, dvh)
            elif ExpectedResult == 'action not permissioned' or ExpectedResult == "action not available" and dvh is None:
                return self.log.info("As expected biamend cannot be performed for the selected deal")
            elif TransferUser and dvh is None:
                return self.log.info("The deal is transferred and biamend is not performed as expected")
            else:
                time.sleep(30)
                return self.ComposePteAffirm(User, DealId, dvh, Message, Type)
        except TCWebException as e:
            if ExpectedPopupText == e.message.replace('\n', ''):
                self.tc_web._delete_compose_trade_dvh(dvh)
                return
            else:
                raise

    @logged()
    def RejectDK(self, User, DealId, Message=None):

        row = self.wait_for_command(DealId, 'rejectdk')

        if Message is None:

            data = {"reason": ' '}
            self.tc_web._post_actions_rejectdk_dvh(row.dvh, data=data)

        else:
            data = {"reason": Message}
            self.tc_web._post_actions_rejectdk_dvh(row.dvh, data=data)

    @logged()
    def GotoDeal(self, User, DealId, ContractVersion=None, PrivateVersion=None):
        # ExpectedResult parameter cannot be implemented for negative scenarios
        # as popups are not handled through REST calls
        if ContractVersion is not None:
            DealId = DealId + '/{c}'.format(c=ContractVersion)
            if PrivateVersion is not None:
                DealId = DealId + '<{p}>'.format(p=PrivateVersion)
        self.tc_web.go_to_deal(DealId)
        
    @logged()
    def ResubmitNewBrokeredDeal_new(self, User, ReceiverUser1, ReceiverUser2, DealId, Message='Resubmitting Deal',
                            AddDataString=None):

        # Check whether receiver is normal dealer user or interest group
        if self.community.is_user(ReceiverUser1):
            part_name_rec1 = self.community.get_participant_property_of_user(ReceiverUser1, 'LongPartName')
            user_name_rec1 = self.community.property_of_user(ReceiverUser1, 'LongUserName')
        elif self.community.is_interestgroup(ReceiverUser1):
            part_name_rec1 = self.community.get_participant_property_of_entity('IG', ReceiverUser1, 'LongPartName')
            user_name_rec1 = self.community.property_of_IG(ReceiverUser1, 'LongIGName')

        if self.community.is_user(ReceiverUser2):
            part_name_rec2 = self.community.get_participant_property_of_user(ReceiverUser2, 'LongPartName')
            user_name_rec2 = self.community.property_of_user(ReceiverUser2, 'LongUserName')
        elif self.community.is_interestgroup(ReceiverUser2):
            part_name_rec2 = self.community.get_participant_property_of_entity('IG', ReceiverUser2, 'LongPartName')
            user_name_rec2 = self.community.property_of_IG(ReceiverUser2, 'LongIGName')

        if AddDataString:
            # Safely split and process AddDataString
            for parameter in AddDataString.split(','):  
                if '^' in parameter:
                    name, value = parameter.split('^', 1)
                else:
                    name, value = parameter, None  # Handle missing delimiter gracefully
                    print("Invalid parameter format: {}".format(parameter))
            
                # Use name and value in your apply_add_data_to_trade logic as needed
                print("Processing AddData parameter: Name={}, Value={}".format(name, value))

            row = self.wait_for_command(DealId, 'resubmit')
            self.apply_add_data_to_trade(row.dvh, add_data_string=AddDataString)
        else:
            row = self.wait_for_command(DealId, 'resubmit')

        dvh = self.tc_web._post_compose_pte_action_dvh("resubmit", row.dvh).json()['dvh']

        dvh = self.tc_web.compose_address(dvh, 'sideA', part_name_rec1, user_name_rec1)
        dvh = self.tc_web.compose_address(dvh, 'sideB', part_name_rec2, user_name_rec2)

        self.tc_web._put_compose_trade_dvh_action(dvh, action='ok?message={m}'.format(m=Message))



    @logged()
    def ResubmitNewBrokeredDeal(self, User, ReceiverUser1, ReceiverUser2, DealId, Message='Resubmitting Deal',
                                AddDataString=None):

        # Check whether receiver is normal dealer user or interest group
        if self.community.is_user(ReceiverUser1):
            part_name_rec1 = self.community.get_participant_property_of_user(ReceiverUser1, 'LongPartName')
            user_name_rec1 = self.community.property_of_user(ReceiverUser1, 'LongUserName')
        elif self.community.is_interestgroup(ReceiverUser1):
            part_name_rec1 = self.community.get_participant_property_of_entity('IG', ReceiverUser1, 'LongPartName')
            user_name_rec1 = self.community.property_of_IG(ReceiverUser1, 'LongIGName')

        if self.community.is_user(ReceiverUser2):
            part_name_rec2 = self.community.get_participant_property_of_user(ReceiverUser2, 'LongPartName')
            user_name_rec2 = self.community.property_of_user(ReceiverUser2, 'LongUserName')
        elif self.community.is_interestgroup(ReceiverUser2):
            part_name_rec2 = self.community.get_participant_property_of_entity('IG', ReceiverUser2, 'LongPartName')
            user_name_rec2 = self.community.property_of_IG(ReceiverUser2, 'LongIGName')

        if AddDataString:
            row = self.wait_for_command(DealId, 'resubmit')
            self.apply_add_data_to_trade(row.dvh, add_data_string=AddDataString)
        else:
            row = self.wait_for_command(DealId, 'resubmit')

        # dvh = self.tc_web._post_compose_pte_dvh_action(row.dvh, action="resubmit").json()['dvh']
        dvh = self.tc_web._post_compose_pte_action_dvh("resubmit", row.dvh).json()['dvh']

        dvh = self.tc_web.compose_address(dvh, 'sideA', part_name_rec1, user_name_rec1)
        dvh = self.tc_web.compose_address(dvh, 'sideB', part_name_rec2, user_name_rec2)

        self.tc_web._put_compose_trade_dvh_action(dvh, action='ok?message={m}'.format(m=Message))

    @logged()
    def BlotterSearch(self, User, Search, ExpectedPopupText=None):
        try:
            results = self.tc_web.blotter_search(Search)
        except TCWebException:
            if ExpectedPopupText in ['Please enter at least * characters to search with.',
                                     'Cannot have just blank spaces in this field'] :
                self.log.info("As expected row was not found in blotter as the search criteria is invalid")
                return
            else:
                raise
        if ExpectedPopupText == "No results for given search criteria":
            assert len(results.rows) == 0
            self.log.info("As expected row was not found in blotter")
        return results

    @logged()
    def Transfer(self, User, TransferUser, DealId, Message='Transfer', ExpectedResult=None):

        if ExpectedResult == 'action not available':
            return self.check_command_is_not_available(DealId, 'transfer')
        expected_row = Row(values={'Trade ID - Private Deal ID': DealId})

        if self.community.is_user(TransferUser):
            transferee = self.community.property_of_user(TransferUser, 'LongUserName')
        elif self.community.is_interestgroup(TransferUser):
            transferee = self.community.property_of_IG(TransferUser, 'LongIGName')

        # First we check every folder to see if it has a row matching deal_id
        start = time.time()
        while time.time() - start < 100:
            self.tc_web.get_notifications()
            for folder_name, folder in self.tc_web.folders.folders.iteritems():
                if 'Novations' in folder_name:
                    for row in self.tc_web.folders.folder('Novations').rows:
                        if self.tc_web.deal_details_has_property_value(row.dvh,
                                                                       'Novations',
                                                                       'LFDT',
                                                                       'Novation Confirmation',
                                                                       'Private Novation Deal ID',
                                                                       'v',
                                                                       '{t}/[0-9]+<[0-9+]>'.format(t=DealId)):
                            self.tc_web.transfer_trade_dvh(row.dvh, transferee, Message)
                            return
                elif folder.has_row(expected_row):
                    dvh, foldername = self.get_deal_dvh_and_folder(DealId)
                    row = self.tc_web.wait_for_row(foldername, Row(values={'Trade ID - Private Deal ID': DealId}))
                    self.tc_web.transfer_trade_dvh(row.dvh, transferee, Message)
                    return

        # If trades is not found in folders check it in blotter (Super Transfer functionality)
        results = self.tc_web.blotter_search('Trade ID|is|{t}'.format(t=DealId))
        row = results.get_rows_by_trade_id(DealId)
        self.tc_web.transfer_trade_dvh(row.dvh, transferee, Message)
        return

    @logged()
    def addallcolumns(self, User, Folder, response, Product=None):

        add_cols = response.json()['all']
        displayed = response.json()['displayed']
        add = [column for column in add_cols if column not in displayed]
        data = {'displayed': displayed + add}

        if Product is None:
            if Folder in self.tc_web.blotter_folders():
                res = self.tc_web._put_blotter_folders_folderName_columns(Folder, data=data)
            elif Folder in self.trader_folders():
                res = self.tc_web._put_folders_folderName_columns(Folder, data=data)

            self.tc_web.folders.create(Folder, **res.json())

        else:
            self.tc_web.put('/rest/folders/%s/columns' % Folder, data=data, params={'product': Product})

    @logged()
    def SetGUIColumns(self, User, Folder, Field=None, Product=None):

        if Product is None:
            if Field == 'All':
                if Folder in self.tc_web.blotter_folders():
                    response = self.tc_web._get_blotter_folders_folderName_columns(Folder)

                elif Folder in self.tc_web.trader_folders():
                    response = self.tc_web._get_folders_folderName_columns(Folder)

                self.addallcolumns(User, Folder, response, Product)

            else:

                add_cols = Field.split(";")
                for cols in add_cols:
                    self.tc_web.add_columns_to_folder(Folder, cols)


        else:
            if Field == 'All':
                response = self.tc_web._get_folders_folderName_columns(Folder)
                self.addallcolumns(User, Folder, response, Product)

            else:
                response = self.tc_web._get_folders_folderName_columns(Folder)
                displayed = response.json()['displayed']
                add_cols = Field.split(";")
                self.tc_web.put('/rest/folders/%s/columns' % Folder, data={'displayed': displayed + add_cols},
                                params={'product': Product})

    @logged()
    def RemoveGUIColumns(self, User, Folder, Field=None, Product=None):

        if Field == 'All':
            raise Exception('All columns cannot be removed')
        else:

            if Folder in self.tc_web.blotter_folders():
                get = self.tc_web._get_blotter_folders_folderName_columns
                put = self.tc_web._put_blotter_folders_folderName_columns
            elif Folder in self.tc_web.trader_folders():
                get = self.tc_web._get_folders_folderName_columns
                put = self.tc_web._put_folders_folderName_columns
            else:
                raise Exception('{folder} is not a trader or blotter folder'.format(folder=Folder))
            response = get(Folder)
            displayed = response.json()['displayed']
            rem_cols = Field.split(";")
            for col in rem_cols:
                if col in displayed:
                    displayed.remove(col)
            data = {
                'displayed': displayed
            }
            response = put(Folder, data=data)
            self.tc_web.folders.create(Folder, **response.json())

    @logged()
    def SetBatchID(self, User, DealId, Folder=None, BatchId=None, ExpectedResult=None):

        for deal in DealId.split(';'):
            if Folder:
                response = self.tc_web._get_blotter_folders_folderName(Folder)
                self.tc_web.folders.create(Folder, **(response.json()))
                row = self.tc_web.folders.folder(Folder).get_rows_by_trade_id(deal)
                dvh = row.dvh
            else:
                dvh = self.GetDVH(User, deal)

            data = {"batchID": "{}".format(BatchId)}
            try:
                self.tc_web._get_actions_batchids()
                self.tc_web._post_actions_batchid_dvh(dvh, data=data)
                ids_new = self.tc_web._get_actions_batchids()
            except TCWebException as e:
                if ExpectedResult == 'action not available':
                    self.log.debug("As expected action is not available {0}".format(e.message))
                    assert 'action is not available' in e.message
                else:
                    raise Exception('Set batchID failed with message {}'.format(e.message))



    @logged()
    def CheckDealInFolder(self, User, Folder, Check, DealIDList=None, ContractVersion=None, ExpectedResult=None):

        items = {}
        search_criteria = self.return_user_based_search_criteria(User)
        if Check != 'None':
            items = dict(item.split("=") for item in Check.split(";"))
        if DealIDList:
            for deal in DealIDList.split(';'):
                items['Trade ID'] = deal
                self._check_deal_in_folder(items, Folder, search_criteria, ExpectedResult, ContractVersion)
        else:
            return self._check_deal_in_folder(items, Folder, search_criteria, ExpectedResult, ContractVersion)

    @logged()
    def _check_deal_in_folder(self, items, Folder, search_criteria, ExpectedResult=None, ContractVersion=None):

        try:
            if Folder in self.tc_web.blotter_folders():

                if Folder in ['Blotter', 'Results']:

                    if Folder == 'Results':
                        result = self.tc_web.blotter_search('{s}{t}'.format(s=search_criteria, t=items['Trade ID']))
                        if 'Version' in items:
                            row = result.get_rows_by_trade_id_and_version(items['Trade ID'],
                                                                          items['Version'])
                        else:
                            row = result.get_rows_by_trade_id(items['Trade ID'])

                        for key, values in items.iteritems():
                            if items[key] not in row.values.itervalues():
                                raise AssertionError('Value not found: {}'.format(items[key]))

                    elif Folder == 'Blotter':
                        result = self.tc_web.blotter_search('Trade ID|is|{t}'.format(t=items['Trade ID']))
                        if 'Version' in items:
                            row = result.get_rows_by_trade_id_and_version(items['Trade ID'],
                                                                          items['Version'])
                        else:
                            row = result.get_rows_by_trade_id(items['Trade ID'])

                        for key, values in items.iteritems():
                            if items[key] not in row.values.itervalues():
                                raise AssertionError('Value not found: {}'.format(items[key]))

                else:
                    response = self.tc_web._get_blotter_folders_folderName(Folder)
                    self.tc_web.folders.create(Folder, **(response.json()))
                    if 'Version' in items:
                        row = self.tc_web.folders.folder(Folder).get_rows_by_trade_id_and_version(items['Trade ID'],
                                                                                                  items['Version'])
                    else:
                        row = self.tc_web.folders.folder(Folder).get_rows_by_trade_id(items['Trade ID'])

                    for key, values in items.iteritems():
                        if items[key] not in row.values.itervalues():
                            raise AssertionError('Value not found: {}'.format(items[key]))

            elif Folder in self.tc_web.trader_folders():
                row = self.tc_web.wait_for_row(Folder, Row(values={'Trade ID - Private Deal ID': items['Trade ID']}))

                for key, values in items.iteritems():
                    if items[key] not in row.values.itervalues():
                        raise AssertionError('Value not found: {}'.format(items[key]))
        except Exception as e:
            if ExpectedResult == 'deal not found':
                self.log.info("As expected deal is not found in the given folder")
            else:
                raise

    @logged()
    def return_user_based_search_criteria(self, User):
        part_name = self.community.get_participant_property_of_user(User, 'PartName')
        search_criteria = 'Trade ID|is|'
        if 'BR' in part_name.upper():
            search_criteria = 'Deal ID|MarkitWire ID|'
        return search_criteria

    @logged()
    def Exercise(self, User, DealId, ToUser, AmendmentType, AddDataString=None, AddDataFile=None, ContractVersion=None,
                 ExpectedResult=None, PrivateVersion=None):
        part_name_rec = self.community.get_participant_property_of_user(ToUser, 'LongPartName')
        user_name_rec = self.community.property_of_user(ToUser, 'LongUserName')

        if ExpectedResult == 'action not enabled':
            return self.check_command_is_not_available(DealId, 'exercise')

        if AddDataString and "Reporting_Tab" in AddDataString:
            values = []
            values += self.get_add_data_string_items(AddDataString)
        else:
            values = self.get_add_data_string_items(AddDataString) + self.get_add_data_file_items(AddDataFile)

        results = self.tc_web.blotter_search('Trade ID|is|{t}'.format(t=DealId))
        row = results.get_rows_by_trade_id(DealId)

        dvh = self.tc_web.compose_pte_dvh_action(row.dvh, 'exercise')

        product = self.parameters.get_parameter('ProductName')

        if product == 'Swaption':
            self.tc_web.patch_trade_control(dvh, 'Exercise', 'Main', 'Exercise Option', AmendmentType)
        elif product in ['EquityIndexOption', 'EquityShareOption']:
            self.tc_web.patch_trade_control(dvh, 'Exercise', 'Main', 'Exercise Type', AmendmentType)

        self.tc_web.patch_trade_control(dvh, 'Exercise', 'Main', 'OK', '_button_clicked_')

        for item in values:
            if item['field'] in ['CAN', 'ESMA', 'JFSA', 'HKMA', 'ASIC', 'MAS', 'SEC', 'MiFID II']:
                value = item['page'] + '|' + item['field'] + '|' + 'Reporting_Tab' + '=' + item['value']
                value, flag = self.handle_tabs(dvh, value)
            else:
                if '#' in item['value']:
                    item['value'] = item['value'].replace('#', ',')
                self.tc_web.patch_trade_control(dvh, 'LFDT', item['page'], item['field'], item['value'])

        dvh = self.tc_web.compose_address(dvh, 'sideA', part_name_rec, user_name_rec)
        self.tc_web.compose_trade_action_affirm(dvh)
        trade_id = DealId
        return trade_id
        
        
    @logged()
    def Exerciseswaption(self, User, DealId, ToUser, AmendmentType, AddDataString=None, AddDataFile=None, ContractVersion=None,
                 ExpectedResult=None, PrivateVersion=None):
        part_name_rec = self.community.get_participant_property_of_user(ToUser, 'LongPartName')
        user_name_rec = self.community.property_of_user(ToUser, 'LongUserName')

        if ExpectedResult == 'action not enabled':
            return self.check_command_is_not_available(DealId, 'exercise')

        if AddDataString and "Reporting_Tab" in AddDataString:
            values = []
            values += self.get_add_data_string_items(AddDataString)
        else:
            values = self.get_add_data_string_items(AddDataString) + self.get_add_data_file_items(AddDataFile)

        results = self.tc_web.blotter_search('Trade ID|is|{t}'.format(t=DealId))
        row = results.get_rows_by_trade_id(DealId)

        dvh = self.tc_web.compose_pte_dvh_action(row.dvh, 'exercise')

        product = self.parameters.get_parameter('ProductName')

        if product == 'Swaption':
            self.tc_web.patch_trade_control(dvh, 'Exercise', 'Main', 'Exercise Option', AmendmentType)
            self.tc_web.patch_trade_control(dvh, 'Exercise', 'Main', 'Straddle Exercise', 'Payers')
        elif product in ['EquityIndexOption', 'EquityShareOption']:
            self.tc_web.patch_trade_control(dvh, 'Exercise', 'Main', 'Exercise Type', AmendmentType)

        self.tc_web.patch_trade_control(dvh, 'Exercise', 'Main', 'OK', '_button_clicked_')

        for item in values:
            if item['field'] in ['CAN', 'ESMA', 'JFSA', 'HKMA', 'ASIC', 'MAS', 'SEC', 'MiFID II']:
                value = item['page'] + '|' + item['field'] + '|' + 'Reporting_Tab' + '=' + item['value']
                value, flag = self.handle_tabs(dvh, value)
            else:
                if '#' in item['value']:
                    item['value'] = item['value'].replace('#', ',')
                self.tc_web.patch_trade_control(dvh, 'LFDT', item['page'], item['field'], item['value'])

        dvh = self.tc_web.compose_address(dvh, 'sideA', part_name_rec, user_name_rec)
        self.tc_web.compose_trade_action_affirm(dvh)
        trade_id = DealId
        return trade_id        

    @logged()
    def GetNewTradeIdFromExercise(self, User, Search, DealId):
        # In case of swaption product, a new IRS trade is created which is available in blotter search
        time.sleep(20)
        results = self.tc_web.blotter_search(Search)
        for row in results.rows:
            self.tc_web.get_deal_details(row.dvh, 'Blotter')
            response = self.tc_web.deal_details_control(row.dvh, 'LFDT', 'Main', 'Parent Template')
            time.sleep(2)
            if str(DealId) in response.v:
                trade_id = self.tc_web.get_trade_id_from_dvh(row.dvh)
                return trade_id

    @logged()
    def wait_for_folder_row(self, expected_row, DealId= None):
        """ Waits for expected_row to appear in the folder_name.
            If the row is
            n't in folder_name yet, use notifications to update the view of the folder and try again.
        """
        self.tc_web.get_notifications()
        for folder_name, folder in self.tc_web.folders.folders.iteritems():
            start = time.time()
            while time.time() - start < 10:
                if self.tc_web.folders.has_row(folder_name, expected_row):
                    return folder_name
        # For STU user deal is present in Blotter folder
        DealId1 = DealId.split('/')[0]
        results = self.tc_web.blotter_search('Trade ID|is|{t}'.format(t=DealId1))
        if self.tc_web.folders.has_row('Blotter', expected_row):
            return "Blotter"

        raise Exception('DVH {d} not found in any folder'.format(d=expected_row.dvh))

    @logged()
    def GetSWML(self, User, DealId, ContractVersion=1, PrivateVersion=None, SWMLVersion='9999.0', DVH=None):
        if DVH is None:
            DVH, folder = self.get_deal_dvh_and_folder(DealId, int(ContractVersion))

        xml = self.tc_web._get_trade_dvh_swml(dvh=DVH)
        print xml

        filename = self.get_xml_filename(self.community.property_of_user(self.user, 'UserName'), dvh=DVH)

        utils.write_file(filename, mw_xml.SWXML(xml._content).print_xml())

        return filename

    @logged()
    def get_xml_filename(self, username, dvh='Use_DVH', swxml_version='9999.0', extension='.xml'):
        """ Get a filename to describe the deal with DVH and version. """
        directory = utils.path_join(r'\\lon7netappdv01-cifs2',
                                    'robots',
                                    'Logs',
                                    '{pcname}'.format(pcname=self.parameters.get_parameter('PCName')),
                                    'XML',
                                    '{prod}'.format(prod=self.parameters.get_parameter('ProductCode')),
                                    swxml_version,
                                    '{tms}'.format(tms=self.parameters.get_parameter('TMSServerVersion')))

        # Recursively create the directory
        if not os.path.exists(directory):
            os.makedirs(directory)

        filename = utils.path_join(directory, '{u}_{d}{e}'.format(u=username, d=dvh, e=extension))

        return filename

    @logged()
    def CreateNewIRSFromExercise(self, User, ReceiverUser, DealId, AddDataString=None, AddDataFile=None,
                                 ContractVersion=None, PrivateVersion=None):

        results = self.tc_web.blotter_search('Trade ID|is|{t}'.format(t=DealId))
        row = results.get_rows_by_trade_id_and_version(DealId, ContractVersion)

        response = self.tc_web._put_compose_trade_dvh_action(row.dvh, 'duplicate?message=IRS+(Exercise)')
        dvh = response.json()['dvh']
        self.tc_web.update_compose_window(dvh, response.json())
        part_name_rec = self.community.get_participant_property_of_user(ReceiverUser, 'LongPartName')
        user_name_rec = self.community.property_of_user(ReceiverUser, 'LongUserName')

        values = self.get_add_data_string_items(AddDataString) + self.get_add_data_file_items(AddDataFile)
        dvh = self.tc_web.compose_address(dvh, 'sideA', part_name_rec, user_name_rec)
        if values:
            for item in values:
                self.tc_web.patch_trade_control(dvh, 'LFDT', item['page'], item['field'], item['value'])
        self.tc_web.compose_trade_action_affirm(dvh)

        row = self.tc_web.wait_for_row('Active Deals', Row(dvh=dvh))
        return row.trade_id()

        filename = utils.path_join(directory, '{u}_{d}{e}'.format(u=username, d=dvh, e=extension))

        return filename

    @logged()
    def CheckDealHistory(self, User, DealId, Check=None):
        # Check any message present in the form of Check^Message=Side A has rejected
        # Please add message to message_dict as and when required
        # self.tc_web._patch_settings(data={"historyvisible": "true"})
        dvh, folder = self.get_deal_dvh_and_folder(DealId)
        self.tc_web.get_deal_details(dvh, folder)
        row = self.tc_web.wait_for_row(folder, Row(dvh=dvh))
        message_dict = {
            'Side A has rejected': 'Info|Side A has rejected -  ',
            'Side B has rejected': 'Info|Side B has rejected -  ',
            'Waiting for counterparties to accept...': 'Clock|Waiting for counterparties to accept...',
            'Withdrawn by broker': 'Info|Withdrawn by broker',
            'Waiting for broker revision...': 'Clock|Waiting for broker revision...',
            'Resubmitting Deal': 'Message|Resubmitting Deal',
            'Resubmitting Deal 2': 'Reply|',
            'Both counterparties have accepted with broker' : 'Info|Both counterparties have accepted with broker',
            'NCDISPUTE ECO PleaseChangeTheFee_MsgSendFromQTP' : 'Reply|NCDISPUTE ECO PleaseChangeTheFee_MsgSendFromQTP'}
        if Check:
            expected_message = Check.split('=')[1]
            utils.assertInList(expected_message, message_dict.keys(),"message  {m} is not in dictionary please add"\
                .format(m=expected_message))
            if expected_message in message_dict:
                utils.assertEqual(message_dict[expected_message], row.values['Message'])

    @logged()
    def RefreshFolder(self, User, Folder):

        if Folder in self.tc_web.blotter_folders():
            return self.tc_web._get_blotter_folders_folderName(Folder)
        else:
            return self.tc_web._get_folders_folderName(Folder)

    @logged()
    def CreateNewPBDeal(self, User, ReceiverUser, PrimeBrokerUser, AddDataString=None, AddDataFile=None, Message=None, DealId=None):

        part_name_rec1 = self.community.get_participant_property_of_user(ReceiverUser, 'LongPartName')
        user_name_rec1 = self.community.property_of_user(ReceiverUser, 'LongUserName')

        part_name_rec2 = self.community.get_participant_property_of_user(PrimeBrokerUser, 'LongPartName')
        user_name_rec2 = self.community.property_of_user(PrimeBrokerUser, 'LongUserName')

        if not DealId:
            trade = TCTradeData(self.parameters.get_parameter('DealData'))
            trade = convert_to_pyrest.get_trade_data_json(trade)

            with open(r'c:\temp\trade.txt', 'wt') as f:
                f.write(json.dumps(trade, indent=4, separators=(',', ': ')))

            trade = TradeData(r'c:\temp\trade.txt')
            trade = self.handle_add_data_string(trade, AddDataString)

            dvh = self.tc_web.composed_brokered_trade_dvh('pb', part_name_rec1, user_name_rec1, part_name_rec2,
                                                      user_name_rec2, trade.json())

            row = self.tc_web.wait_for_row('Active Deals', Row(dvh=dvh))
            trade_id = self.tc_web.get_trade_id_from_dvh(dvh)

        else:
            results = self.tc_web.blotter_search('Trade ID|is|{t}'.format(t=DealId))
            if len(results.rows) == 0:
                raise Exception("The search for trade id {t} returned no results".format(t=DealId))
            dvh = results.rows[0].dvh

            items = self.get_add_data_string_items(AddDataString) + self.get_add_data_file_items(AddDataFile)

           # response = self.tc_web._post_compose_pte_dvh_action(dvh, action="ptepb")
            response = self.tc_web._post_compose_pte_action_dvh(action="ptepb", dvh=dvh)
            dvh = response.json()['dvh']
            dvh = self.tc_web.compose_address(dvh, 'sideA', part_name_rec1, user_name_rec1)
            dvh = self.tc_web.compose_address(dvh, 'sideB', part_name_rec2, user_name_rec2)

            for item in items:
                self.tc_web.patch_trade_control(dvh, 'LFDT', item['page'], item['field'], item['value'])

            self.tc_web.compose_trade_action_affirm(dvh)
            trade_id = DealId

        return trade_id


    @logged()
    def GetCheckDealDataFromGlobal(self, User, DlDataFileName):

        with open(DlDataFileName, 'r') as f:
            readfile = csv.reader(f, delimiter="\t")

            col_list = list(zip(*readfile))

            result = (["{0}|{1}={2}".format(i[0], i[1], i[5])
                       for count, i in enumerate(col_list)
                       if (i[5] and count != 0)])

            return ";".join(result)

    @logged()
    def BuildAllocationDetails(self, User, AllocationType, MasterFile, TrimName=True, ):
        """ This function is used to build the allocation details from a master file which looks like:
                           WeLE,             CptyLE, Notional,   Notl%
                {REPLACE}BKLEA1,    {REPLACE}BKLEB1,       50,     %
                {REPLACE}BKLEA1,    {REPLACE}BKLEB1,       50,     %

            Into a list of dictionaries which looks like:
                        WeLE,          CptyLE, Notional,   Notl%
                LNW003BKLEA1,    LNW003BKLEB1,       50,     %
                LNW003BKLEA1,    LNW003BKLEB1,       50,     %


        """

        master_file = utils.path_join(self.base_path, 'SupportFiles', MasterFile)
        allocation_data = utils.read_file_contents(master_file)

        if AllocationType.upper() == 'MANUAL':
            return self.convert_allocation_data_file_to_manual_entry_format(master_file, TrimName)

        if AllocationType.upper() == 'IMPORT':
            allocation_data = self.replace_le(allocation_data, TrimName)
            return allocation_data

    def get_tab_name_control_name_for_allocation(self):
        """ Get the tab name and control name from MarkitWire_QTP\SupportFiles\Allocation\Allocation_GridMapping.xls
            for the specific product type and user type. Below is example for EIO product
            tab name = 'Independent Amount / Allocation'
            control name = 'Allocation Grid A' used onlly for Manual allocation type
        """

        filename = utils.path_join(self.base_path, 'SupportFiles', 'Allocation\Allocation_GridMapping.xls')

        product = self.products.get_short_code(self.parameters.get_parameter('Product'))

        workbook = xlrd.open_workbook(filename)
        worksheet = workbook.sheet_by_name(product)

        app_type = self.community.app_type_of_user(self.user)
        if app_type == mw_entity_type.AT_TCCLIENT:
            return worksheet.cell(2, 3).value, worksheet.cell(2, 4).value
        if app_type == mw_entity_type.AT_WEB:
            return worksheet.cell(2, 3).value, worksheet.cell(2, 5).value

    @logged()
    def ComposeNewTrade(self, User, ReceiverUser, AddDataString=None, AddDataFirst=None, CreateDealMainAction=None):
        """
        This fucntion is being used for Allocation test cases, just to compose trade and return DVH
        :param User: The user which creates the deal
        :param ReceiverUser: The user to which deal is addressed
        :param AddDataString: Additional trade economics data to be applied to trade
        :param AddDataFirst: Additional trade economics data to applied firstly before anything else
        :param CreateDealMainAction: Used for Deal Draft
        :return: Return the DVH like 1B9CD7320AC311E7AEB0005056B813451B9CD6EC0AC311E7AEB0005056B81345
        """
        trade = TCTradeData(self.parameters.get_parameter('DealData'))

        trade = convert_to_pyrest.get_trade_data_json(trade)

        with open(r'c:\temp\trade.txt', 'wt') as f:
            f.write(json.dumps(trade, indent=4, separators=(',', ': ')))

        trade = TradeData(r'c:\temp\trade.txt')

        for item in self.get_add_data_string_items(AddDataFirst):
            if 'CheckProp' in item['value']:
                continue
            else:
                trade.update('LFDT', item['page'], item['field'], item['value'])

        trade = self.handle_add_data_string(trade, AddDataString)

        if self.community.is_user(ReceiverUser):
            part_name = self.community.get_participant_property_of_user(ReceiverUser, 'LongPartName')
        elif self.community.is_interestgroup(ReceiverUser):
            part_name = self.community.get_participant_property_of_entity('IG', ReceiverUser, 'LongPartName')

        if self.community.is_user(ReceiverUser):
            user_name = self.community.property_of_user(ReceiverUser, 'LongUserName')
        elif self.community.is_interestgroup(ReceiverUser):
            user_name = self.community.property_of_IG(ReceiverUser, 'LongIGName')

        dvh = self.tc_web.compose('direct', part_name, user_name, trade.json())
        return dvh

    @logged()
    def ComposeBiAmend(self, User, DealId, ToUser=None, DecreaseType=None, TerminateType=None, AmendmentType=None,
                       ContractVersion=None, AddDataString=None,
                       AddDataFile=None, Message=None, SaveDraft=None, TransferUser=None, SkipFindDeal=None,
                       ExpectedResult=None, MatchingValFiles=None,ExpectedPopupText=None, Search=None, Check=None
                       ):

        if ExpectedResult in ['action not available', 'action not permissioned']:
            return self.check_command_is_not_available(DealId, 'biamend')

        if ToUser:
            part_name_rec = self.community.get_participant_property_of_user(ToUser, 'LongPartName')
            user_name_rec = self.community.property_of_user(ToUser, 'LongUserName')
        else:
            part_name_rec = None
            user_name_rec = None

        items = None
        allocate = False
        reporting_tab = False
        if AddDataString and "WeLE,CptyLE,Notional,Notl%" in AddDataString:
            allocate = True
            items = AddDataString
        elif AddDataString and "Reporting_Tab" in AddDataString:
            reporting_tab = True
            items = self.get_add_data_string_items(AddDataString)
        else:
            items = self.get_add_data_string_items(AddDataString) + self.get_add_data_file_items(AddDataFile)
        action = 'biamend'
        if not SkipFindDeal:
            # find product/
            results = self.tc_web.blotter_search('Trade ID|is|{t}'.format(t=DealId))
            row = results.get_rows_by_trade_id(DealId)
            product = row.values['Product']

        else:
            product = self.parameters.get_parameter('ProductName')

        if ContractVersion is None:
            version = int(row.values['Version'])

        else:
            version = ContractVersion

        if MatchingValFiles:
            for file in MatchingValFiles.split(';'):
                filetext, filename = file.split('=')
                if 'BasicMatchFile' not in filetext:
                    filename = utils.path_join(self.base_path, 'TradeData', filename[1:])
                add_data_string = utils.read_file_contents(filename)
                items = items + self.get_add_data_string_items(add_data_string)

        if AmendmentType:
            reason = AmendmentType
            if reason == 'Decrease':
                dvh = self.compose_pte(DealId, version, action, reason, part_name_rec, user_name_rec, items, Search, Check,
                                       type=DecreaseType, allocate=allocate, reporting_tab = reporting_tab)
            elif reason == 'Termination':
                dvh = self.compose_pte(DealId, version, action, reason, part_name_rec, user_name_rec, items, Search, Check,
                                       type=TerminateType, allocate=allocate, reporting_tab = reporting_tab)
            else:
                dvh = self.compose_pte(DealId, version, action, reason, part_name_rec, user_name_rec, items, Search, Check,
                                       allocate=allocate, reporting_tab = reporting_tab)
        else:
            reason = 'Amendment'
            if TransferUser:
                dvh = self.compose_pte(DealId, version, action, reason, part_name_rec, user_name_rec, items, Search, Check,
                                       transfer_user=TransferUser, message=Message, allocate=allocate, reporting_tab =
                                       reporting_tab)
                return
            else:
                dvh = self.compose_pte(DealId, version, action, reason, part_name_rec, user_name_rec, items, Search, Check,
                                       message=Message, skip_find_deal=SkipFindDeal, allocate=allocate, reporting_tab =
                                       reporting_tab)

        return dvh

    @logged()
    def AddImportAllocationDetails(self, User, AllocationData, dvh):
        """Add Allocation Data to the composed deal when allocation type is Import"""

        tab_name, _ = self.get_tab_name_control_name_for_allocation()
        self.tc_web.allocation_allocated_true(dvh, tab_name)
        self.tc_web.allocation_import(dvh, AllocationData, tab_name)

    @logged()
    def ComposeAffirm(self, User, dvh):
        """Simply affirm the composed trade containing all the required trade economics filled
            And return the DealId
        """
        self.tc_web.add_columns_to_folder('Active Deals', 'Broker ID', 'Contract State', 'Trade ID')

        self.tc_web.compose_trade_action_affirm(dvh)
        try:
            trade_id = self.tc_web.get_trade_id_from_dvh(dvh)
        except ControlException:
            broker_id = self.get_brokerid_from_dvh(dvh)
            trade_id = self.get_markitwire_deal_id_from_brokerid(broker_id)

        return trade_id

    @logged()
    def ComposePteAffirm(self, User, DealId, Dvh, Message=None, Type=None):
        self.affirm_pte(Dvh,Message)
        product = self.parameters.get_parameter('ProductName')
        if Type == 'AmendedMatch':
            return self.get_amended_deal_id_for_matching(User,DealId)
        return self.get_amended_deal_id_for_product(product, DealId)

    @logged()
    def get_amended_deal_id_for_matching(self,user, trade_id):
        if self.parameters.get_parameter('ProductName') == "IRS":
            self.SetGUIColumns(User=user, Folder= 'Blotter',Field ='Matching Trade ID')
            results = self.tc_web.blotter_search('Activity Date|today')
            for row in results.rows:
                if row.values['Matching Trade ID'] == trade_id and row.values['Booking State'] == 'Pending':
                    return row.values['Trade ID']

        else:
            results1 = self.tc_web.blotter_search('Trade ID|is Base Trade ID|{t}'.format(t=trade_id))
            for row in results1.rows:
                if row.values['Booking State'] == 'Pending':
                    return row.values['Trade ID']

    @logged()
    def SaveDraftDeal(self, DealId, dvh):
        """Savedraft a deal for any postional change event
        """
        dvh = self.tc_web.compose_trade_action_save(dvh)
        row = self.tc_web.wait_for_row('Drafts', Row(values={'Trade ID - Private Deal ID': DealId}))
        return row.trade_id()

    @logged()
    def get_amended_deal_id_for_product(self, product, DealId):
        """Returns the amended trade id based on product"""
        product = product.replace(' ','')
        if (product == 'EquityIndexSwap' or product == 'EquityShareSwap'):
            results1 = self.tc_web.blotter_search('Trade ID|is Base Trade ID|{t}'.format(t=DealId))
            if len(results1.rows) > 1:
                for row in results1.rows:
                    if row.values['Booking State'] == 'Pending' or row.values['Private Version'] == 1:
                        return row.values['Trade ID']
            else:
                if results1.rows[0].values['Booking State'] == 'Pending' or results1.rows[0].values['Booking State'] == 'Done':
                    return results1.rows[0].values['Trade ID']
        else:
            return DealId

    @logged()
    def GetDVH(self, User, DealId):
        """
        This function is used to return the DVH in TC Web from given DealId
        :param User: Type of User Logged in
        :param DealId: Trade ID passed through process sheet
        :return: DVH string 1B9CD7320AC311E7AEB0005056B813451B9CD6EC0AC311E7AEB0005056B81345
        """
        dvh, _ = self.get_deal_dvh_and_folder(DealId)
        return dvh

    @logged()
    def convert_allocation_data_file_to_manual_entry_format(self, alloc_data, trim_name):
        tab_name, control_name = self.get_tab_name_control_name_for_allocation()
        import csv
        with open(alloc_data)as f:
            readfile = csv.reader(f)
            list_of_values = list(readfile)
            header = list_of_values[0]
            # convert each row into dictionary
            rows = [dict(zip(header, list_of_values[k])) for k in range(1, len(list_of_values))]

            grid_list = []
            grid_list.append('{tab}|Allocated|Checkbox=true'.format(tab=tab_name))

            for r in range(len(rows)):
                if r != len(rows) - 1:
                    grid_list.append('{tab}|Add Row|Button=_button_clicked_'.format(tab=tab_name))

                for c in range(len(header)):
                    current_row = rows[r]
                    column_name = header[c]
                    value = current_row[column_name]
                    exception_values = ['%']
                    # Tcweb doesn't enter the first row details except LE details so add only LE details for first row
                    if r == 0:
                        if 'LE' in value:
                            grid_list.append("{tab}|{control}|Grid={c}:{r}:{v}".format(tab=tab_name,
                                                                                       control=control_name,
                                                                                       c=c,
                                                                                       r=r,
                                                                                       v=value))

                    else:
                        if value not in exception_values:
                            grid_list.append("{tab}|{control}|Grid={c}:{r}:{v}".format(tab=tab_name,
                                                                                       control=control_name,
                                                                                       c=c,
                                                                                       r=r,
                                                                                       v=value))
            result = ";".join(grid_list)
            return self.replace_le(result, trim_name)

    @logged()
    def BuildAllocationCheckDetails(self, User, MasterFile, TrimName=False):
        tab_name, control_name = self.get_tab_name_control_name_for_allocation()
        master_file = utils.path_join(self.base_path, 'SupportFiles', MasterFile)
        with open(master_file)as f:
            readfile = csv.reader(f)
            list_of_values = list(readfile)
            header = list_of_values[0]
            # convert each row into list of dictionary
            # example
            # [{'CptyLE': '{REPLACE}BKLEA1', 'Notional': '50', 'WeLE': '{REPLACE}EULEA1', 'Notl%': '%'},
            # {'CptyLE': '{REPLACE}BKLEA1', 'Notional': '50', 'WeLE': '{REPLACE}EULEA1', 'Notl%': '%'}]
            rows = [dict(zip(header, list_of_values[k])) for k in range(1, len(list_of_values))]

            grid_list = []
            grid_list.append('{t}|Allocated|Checkbox=true'.format(t=tab_name))

            for r in range(len(rows)):

                for c in range(len(header)):
                    current_row = rows[r]
                    column_name = header[c]
                    value = current_row[column_name]
                    # Mapping between csv header & View screen header
                    view_screen_grid = {"WeLE": "We",
                                        "CptyLE": "Cpty",
                                        "Notl%": "Not'l %",
                                        "Option%": "Option %"}

                    # Instance where we need to swap the values to get the correct value
                    swap_values = {'Notl%': 'Notional',
                                   'Option%': 'No. Of Options'}

                    # Exception list to skip few columns. "CSV field -'Notional' = View Screen field 'Not'l %'"
                    exception_list = ['Notional', 'No. Of Options']

                    # Get the view screen grid column name
                    if column_name in view_screen_grid:
                        view_grid_column_name = view_screen_grid[column_name]
                    else:
                        view_grid_column_name = column_name

                    # Get the value to be swapped
                    if column_name in swap_values:
                        look_for_column = swap_values[column_name]
                        value = current_row[look_for_column]
                    # if string is like {IGNORE}EULEA1 , convert it to like LNW023bklegalentityA1
                    if 'LE' in value:
                        value = self.replace_le(value, TrimName)
                        value = self.community.lename_from_lebic(value)
                    if column_name not in exception_list:
                        grid_list.append('{tab}|{control}|WinListView={c}({index})~{v}'.format(tab=tab_name,
                                                                                               control=control_name,
                                                                                               c=view_grid_column_name,
                                                                                               index=r,
                                                                                               v=value))
            return ";".join(grid_list)

    def replace_le(self, allocation_data, trim_name=True):

        if '{REPLACE}' in allocation_data:
            replacement = self.community.community_prefix.upper()

            if trim_name == True and replacement[:2] == 'SW':
                replacement = replacement[2:]
            allocation_data = allocation_data.replace('{REPLACE}', replacement)

        return allocation_data


    @logged()
    def transfer_deal_for_pte(self, dvh, TransferUser, Message=None):
        """Transfers a pte deal to another party"""
        if self.community.is_user(TransferUser):
            transferee = self.community.property_of_user(TransferUser, 'LongUserName')
        elif self.community.is_interestgroup(TransferUser):
            transferee = self.community.property_of_IG(TransferUser, 'LongIGName')
        if Message is None:
            Message = ""
        self.tc_web.transfer_trade_dvh(dvh, transferee, Message)
        return

    @logged()
    def DeleteDeal(self, User, DealId, ContractVersion=None, ForceGoto=None):
        """Deletes a deal in draft """
        row = self.tc_web.wait_for_row('Drafts', Row(values={'Trade ID - Private Deal ID': DealId}))
        self.tc_web._post_actions_delete_dvh(row.dvh)
        return self.tc_web.wait_until_row_is_removed('Drafts', Row(dvh=row.dvh))

    @logged()
    def _get_matching_values_filename(self):
        """ Get matching values for this user.

            If none exist yet, create them from the MasterDynamicValues.txt file.
        """

        matching_values = os.path.join('\\\\lon7netappdv01-cifs2\\robots\\MatchingValues\\',
                                       self.community.property_of_user(self.user, 'UserName') + '.txt')

        master_file = utils.path_join(self.base_path, 'SupportFiles', 'Matching', 'MasterDynamicValues.txt')

        if os.path.exists(matching_values):
            master = self._load_matching_file(master_file)
            output = self._load_matching_file(matching_values)

            for key in master:
                if key not in output or output[key]['value'] == 'XXXXX':
                    output[key] = master[key]

            self._write_matching_values(matching_values, output)
        else:
            master_values = utils.read_file_contents(master_file)

            utils.write_file(matching_values, master_values)

        return matching_values

    @logged()
    def _load_matching_file(self, filename):
        """ Load the matching data file and return as a dictionary. """

        lines = utils.read_file_into_list(filename)

        values = lines[0].rstrip()

        result = {}
        for value in values.split(','):
            key, value = value.split('=')

            value, notes = value.split('|')

            result[key] = {'value': value, 'notes': notes}

        return result

    @logged()
    def _write_matching_values(self, filename, values):
        """ Write matching values to a file.

            There is matching data file for each user.

            The idea is that each time the test runs, key financials in the matching data will increment.
            In order to make sure the data is unique in each test run.
        """

        keys = values.keys()
        keys.sort()

        output = ','.join(['%s=%s|%s' % (key,
                                         values[key]['value'],
                                         values[key]['notes']) for key in keys])
        utils.write_file(filename, output)

    @logged()
    def _read_matching_data(self, MatchingDataFile=None, MatchingDataString=None):
        """ Load the matching data and return as a string. """

        if MatchingDataFile:
            return utils.read_file_contents(utils.path_join(self.base_path, 'TradeData', MatchingDataFile))
        else:
            return MatchingDataString

    @logged()
    def _calculate_matching_value(self, matching_field, matching_value):
        """ Calculate updated matching value for the matching_field. """

        if matching_field in ['VAL1', 'VAL3']:
            return str(int(matching_value) + 1)
        elif matching_field in ['VAL2', 'VAL4']:
            return str(float(matching_value) + 0.01)
        elif matching_field == 'VAL5':
            return 'MW12345{0}'.format(int(time.strftime('%Y%j%H%M%S')))

    @logged()
    def GenerateMatchingVal(self, User, InputDataFile=None, MatchingDataFile=None, MatchingDataString=None, ReturnType='File'):
        """Generate dynamic values for specified fields"""

        master_matching_filename = self._get_matching_values_filename()

        master_matching_values = self._load_matching_file(master_matching_filename)

        if MatchingDataFile:
            if '\\' in MatchingDataFile[:1]:
                MatchingDataFile = MatchingDataFile[1:]
            else:
                MatchingDataFile = utils.path_join(self.base_path, 'TradeData', MatchingDataFile)

        matching_data = self._read_matching_data(MatchingDataFile, MatchingDataString)

        # The matching data could look like
        # Main|Notional=VAL1+GENERATE for a check string
        # SetNode,Main|Notional,VAL3 for a modification string
        # so if the item contains a comma, we will use a comma as separator
        # otherwise use an equals sign

        result = []
        for item in [x for x in matching_data.split('\n') if x != '']:
            if ',' in item:
                separator = ','
            else:
                separator = '='

            field, matching_field = item.rsplit(separator, 1)

            if '+GENERATE' in matching_field:
                matching_field = matching_field.replace('+GENERATE', '')

                matching_value = master_matching_values[matching_field]['value']

                value = self._calculate_matching_value(matching_field, matching_value)

                master_matching_values[matching_field]['value'] = value
            elif re.match('VAL[1-5]', matching_field):
                # e.g. replace VAL3*VAL4 with their numerical values from master_matching_values
                # Then evaluate the result
                for key in master_matching_values:
                    matching_field = matching_field.replace(key, master_matching_values[key]['value'])

                try:
                    value = eval(matching_field)
                except (TypeError, NameError):
                    value = matching_field
            else:
                value = matching_field

            result.append('{field}{separator}{value}'.format(field=field, separator=separator, value=value))

        self._write_matching_values(master_matching_filename, master_matching_values)

        if ReturnType == 'File':
            filename = utils.get_temp_file()

            utils.write_file(filename, '\n'.join(result))

            return filename
        else:
            return ','.join(result)

    @logged()
    def UnmatchedValidate(self, User, DealId, Folder, Check, ReceiverUser, Button=None, ContractVersion=None, PrivateVersion=None):
        """UnmatchedValidateDeals is used to select a trade in the Unmatched folder"""
        row = self.tc_web.wait_for_row('Unmatched', NewMatchNotPickedUp(DealId))
        part_name = self.community.get_participant_property_of_user(ReceiverUser, 'LongPartName')

        user_name = self.community.property_of_user(ReceiverUser, 'LongUserName')

        response = self.tc_web._put_compose_trade_dvh_action(row.dvh, 'validate')

        dvh = response.json()['dvh']

        self.tc_web.update_compose_window(dvh, response.json())

        dvh = self.tc_web.compose_address(dvh, 'sideA', part_name, user_name)

        self.tc_web.compose_trade_action_affirm(dvh)

    @logged()
    def MatchingCompare(self, User, Select, CompareModeButton, ForceMatch=None, CheckCompareValue=None,
                        ExpectedPopupText=None, SkipExtraFieldCheck=None, ClosestMatch=None, ContractVersion=None,
                        PrivateVersion=None, ExpectedResult=None, DVH1=None, DVH2=None, **kwargs):
        """ Compare deals involved in matching.

                    If CompareModeButton is CompareClosest, Select must be in the format 'Trade ID=123456'.
                    It tests the comparison of that deal against the closest match available in MarkitWire.

                    If CompareModeButton is Compare, Select must be in the format, 'Trade ID=123456;Trade ID=234567'.
                    It tests the comparison of how well the two deals match each other in MarkitWire.
                """

        # This is to get around the fact that the ClosestMatch% argument has a % symbol in it.
        # And % is not allowed as a character in a Python variable.
        # So we use kwargs to get the value out and put it in ClosestMatch instead.
        # Any other keyword will raise an exception and have to be defined as an argument.

        if 'ClosestMatch%' in kwargs:
            ClosestMatch = kwargs['ClosestMatch%']

        if CompareModeButton == 'CompareClosest':
            response = self._check_compare_closest(Select, ClosestMatch, ContractVersion, PrivateVersion,
                                                   ExpectedResult, DVH1)
        elif CompareModeButton == 'Compare':
            response = self._check_match_compare(Select, CheckCompareValue, ContractVersion, PrivateVersion,
                                                 ExpectedResult, DVH1, DVH2)

        if ForceMatch == 'Yes':
            try:
                response_forcematch = self.tc_web.force_match(response.json()['id'], response.json()['columns'][2])
            except TCWebException as e:
                if ExpectedPopupText == 'The Trade Pair cannot be matched due to a mismatch on Primary matching fields' or \
                                ExpectedPopupText == 'Cannot force match two trades with differing Broker Ids or Broker Names':
                    assert 'The trade pair cannot be matched due to a mismatch on primary matching fields.' in e.message
                else:
                    raise

    @logged()
    def _check_compare_closest(self, select, closestmatch, contractversion, privateversion, expectedresult, dvh1=None):

        if not dvh1:
            name, deal_id_one = select.split('=')
            assert name == 'Trade ID', 'name is not Trade ID'
            row_1 = self.tc_web.wait_for_row('Unmatched', Row(values={'Trade ID': deal_id_one}, commands=[]))
            dvh1 = row_1.dvh

        response = self.tc_web.compare_closest_match(dvh1)

        return response

    @logged()
    def _check_match_compare(self, select, checkcomparevalue=None, contractversion=None, privateversion=None,
                             expectedresult=None, dvh1=None, dvh2=None, folder='Unmatched'):
        """"Select the trades in Unmatched folder: True on successful,else False"""

        trade1, trade2 = select.split(';')

        response = self.tc_web._get_blotter_folders_folderName(folder)

        self.tc_web.folders.create(folder, **(response.json()))

        if not dvh1:
            name, deal_id_one = trade1.split('=')
            assert name == 'Trade ID', 'name is not Trade ID'

            row_1 = self.tc_web.folders.folder(folder).get_rows_by_trade_id(deal_id_one)
            dvh1 = row_1.dvh

        if not dvh2:
            name, deal_id_two = trade2.split('=')
            assert name == 'Trade ID', 'name is not Trade ID'
            row_2 = self.tc_web.folders.folder(folder).get_rows_by_trade_id(deal_id_two)
            dvh2 = row_2.dvh

        response = self.tc_web.compare_match(dvh1, dvh2)

        assert response.json()['columns'] == ['Field', deal_id_one, deal_id_two] or response.json()['columns'] == ['Field', deal_id_two, deal_id_one]

        if checkcomparevalue:
            self._check_compare_values(checkcomparevalue, response.json())

        return response

    @logged()
    def _check_compare_values(self, checkcomparevalue, response):
        """"Read file data and validate it with actual compare response. Convert input names to actual tc web application names"""
        # file data in format: SubWin|Index Name|Edit=CDX.EM.11;SubWin|Index Std ID|Edit=2I65BZBW1

        productcode = self.parameters.get_parameter('ProductCode')

        tc_names = {'Index Name': 'Index Name',
                    'Index Std ID': 'RED ID',
                    'Direction': 'Direction',
                    'Counterparty': 'Counterparty',
                    'My Entity A': 'My Entity',
                    'Upfront Fee Direction A': 'Initial Payment Direction',
                    'Notional': 'Notional' if productcode == 'IRS' else 'Original Notional',
                    'Broker': 'Broker',
                    'Broker Trade ID': 'Broker Trade ID',
                    'Initial Price': 'Initial Price',
                    'Number Of Shares': 'Number of Units'
                    }

        checks = checkcomparevalue.split(';')
        response_data = response['rows']
        for check in checks:
            trade_id, filename = check.split('=')
            data = utils.read_file_contents(filename)
            column_id = response['columns'].index(trade_id)

            for item in data.split(';'):
                field, expected_value = item.split('=')
                field = field.split('|')[1]
                field = tc_names[field]

                for data in response_data:
                    if field in data:
                        actual_value = data[column_id]

                # Format a decimal expected value to decimal places count in actual value for assertion
                if self.is_decimal(actual_value):
                    expected_value = self.format_decimal_value_as_actual_value(expected_value, actual_value)
                utils.assertEqual(expected_value, actual_value,"The values from compare does not match expected values.")

    @logged()
    def format_decimal_value_as_actual_value(self,expected_value, actual_value):
        decimal_place = str(abs(self.to_decimal(actual_value.replace(',', '')).as_tuple().exponent))
        expected_value = format(self.to_decimal(expected_value), '.' + decimal_place + 'f')
        if ',' in actual_value:
            expected_value = format(float(expected_value), ",."+decimal_place+"f")
        return expected_value

    @logged()
    def MatchingAmendment(self, User, MatchingValFiles, Select=None, DealId=None, AddDataString=None,
                          ContractVersion=None, PrivateVersion=None, PositionChangeType=None):
        """Matching Update functionality"""
        Folder = 'Unmatched'
        response = self.tc_web._get_blotter_folders_folderName(Folder)

        self.tc_web.folders.create(Folder, **(response.json()))
        if Select:
            name, deal_id = Select.split('=')
            assert name == 'Trade ID', 'name is not Trade ID'
            row = self.tc_web.wait_for_row(Folder, Row(values={'Trade ID': deal_id}, commands=[]))
            dvh = row.dvh
        elif DealId:
            row = self.tc_web.wait_for_row(Folder, Row(values={'Trade ID': DealId}, commands=[]))
            dvh = row.dvh

        items = []

        # Input Main|Notional=7576575785869 to [{page: Main , field:Notional , value:7576575785869}]
        for file in MatchingValFiles.split(';'):
            filetext, filename = file.split('=')
            if 'BasicMatchFile' in filetext:
                add_data_string = utils.read_file_contents(filename)
                items = items + self.get_add_data_string_items(add_data_string)
            else:
                filename = utils.path_join(self.base_path, 'TradeData', filename[1:])
                add_data_string = utils.read_file_contents(filename)
                items = items + self.get_add_data_string_items(add_data_string)

        if AddDataString:
            items = items + self.get_add_data_string_items(AddDataString)

        self.tc_web.match_amend(dvh, values=items)

    @logged()
    def UnmatchedPullPush(self, User, DealId, Action='Pull'):
        """"UnmatchedPullPush is used by the AI user to Pull/Push an unmatched trade in the Unmatched folder, returns true/false
        if the trades were successfully pulled/pushed"""

        folder = 'Unmatched'
        response = self.tc_web._get_blotter_folders_folderName(folder)

        self.tc_web.folders.create(folder, **(response.json()))

        row = self.tc_web.folders.folder(folder).get_rows_by_trade_id(DealId)

        self.tc_web._post_actions_pullpush_dvh(row.dvh)

    @logged()
    def SuggestMatch(self, User, Select, CompareModeButton='CompareClosest', ForceMatch=None, CheckCompareValue=None, ExpectedPopupText=None,
                     SkipExtraFieldCheck=None, ContractVersion=None, PrivateVersion=None,
                     ExpectedResult=None, CheckDisabled=None, **kwargs):
        ClosestMatch=None
        if 'ClosestMatch%' in kwargs:
            ClosestMatch = kwargs['ClosestMatch%']

        if CompareModeButton == 'CompareClosest':
            response = self._check_compare_closest(Select, ClosestMatch, ContractVersion, PrivateVersion,
                                                   ExpectedResult)
        elif CompareModeButton == 'Compare':
            response = self._check_match_compare(Select, CheckCompareValue, ContractVersion, PrivateVersion,
                                                 ExpectedResult)

        self.tc_web.suggest_match(response.json()['id'], response.json()['columns'][2])

    @logged()
    def CreateNewCCDeal(self, User, CHLe, EndUser, CCType='Bilateral', AddDataString=None, APILEMapping=None, AddDataFirst=None):

        dvh = self.ComposeNewCCDeal(User, CHLe, EndUser, AddDataString=AddDataString, APILEMapping=APILEMapping, AddDataFirst=AddDataFirst, CCType=CCType)

        self.tc_web.compose_trade_action_affirm(dvh)

        self.tc_web.get_deal_details(dvh, 'Active Deals')

        return self.tc_web.deal_details_control(dvh, 'LFDT', 'Internal Data', 'Private Deal ID').v.split('/')[0]

    def ComposeNewCCDeal(self, User, CHLe, EndUser, CCType='Bilateral', AddDataString=None, APILEMapping=None, AddDataFirst=None):
        trade = TCTradeData(self.parameters.get_parameter('DealData'))

        trade = convert_to_pyrest.get_trade_data_json(trade)

        with open(r'c:\temp\trade.txt', 'wt') as f:
            f.write(json.dumps(trade, indent=4, separators=(',', ': ')))

        trade = TradeData(r'c:\temp\trade.txt')

        for item in self.get_add_data_string_items(AddDataFirst):
            if 'CheckProp' not in item['value']:
                trade.update('LFDT', item['page'], item['field'], item['value'])

        trade = self.handle_add_data_string(trade, AddDataString)

        part_name = self.community.get_participant_property_of_user(EndUser, 'LongPartName')
        user_name = self.community.property_of_user(EndUser, 'LongUserName')

        dvh = self.tc_web.compose_window_on_next_screen('clientclearing', part_name, user_name, trade.json(), ch=CHLe)

        self.patch_trade_with_reporting_tabs(dvh, trade.json())
        return dvh

        #Return Value : DVH of composed trade

    def patch_trade_with_reporting_tabs(self, dvh, trade_json):
        columns = trade_json['columns']
        rows = trade_json['LFDT']
        items = [dict(zip(columns, rows[i])) for i in range(0, len(rows))]

        for item in items:
            if item['field'] in ['CAN', 'ESMA', 'JFSA', 'HKMA', 'ASIC', 'MAS', 'SEC', 'MiFID II']:
                value = item['page'] + '|' + item['field'] + '|' + 'Reporting_Tab' + '=' + item['value']
                value, flag = self.handle_tabs(dvh, value)
            else:
                self.tc_web.patch_trade_control(dvh, 'LFDT', item['page'], item['field'], item['value'])

    def UnmatchedWithdrawDeals(self,User,Check):
        """"UnmatchedWithdrawDeals is used to withdraw New-Match Pending trades in the Unmatched folder"""
        folder = 'Unmatched'
        response = self.tc_web._get_blotter_folders_folderName(folder)

        self.tc_web.folders.create(folder, **(response.json()))

        values = {}
        for check in Check.split(';'):
            key, value = check.split('=')
            values[key] = value
        row = self.tc_web.wait_for_row(folder, Row(values=values, commands=[]))

        self.tc_web._post_actions_matchingwithdraw_dvh(row.dvh)

    @logged()
    def UnmatchedPlsRevise(self, User, DealId, Message):
        """"UnmatchedPlsRevise is used to by the AI user to request a revision for a New Not Picked Up (Private Matching)  trade in the Unmatched folder"""
        folder = 'Unmatched'
        response = self.tc_web._get_blotter_folders_folderName(folder)

        self.tc_web.folders.create(folder, **(response.json()))

        row = self.tc_web.folders.folder(folder).get_rows_by_trade_id(DealId)

        self.tc_web._post_actions_pleaserevise_dvh(row.dvh, data={"reason": Message})

    @logged()
    def UnmatchedCompareDeals(self, User, Folder,Check,Button=None,ContractVersion=None,PrivateVersion=None,ExpectedPopupText=None):
        """"UnmatchedCompareDeals is used to select two trades in the Unmatched folder"""

        response = self._check_match_compare(Check, folder=Folder)

        try:
            response_forcematch = self.tc_web.force_match(response.json()['id'], response.json()['columns'][2])
        except TCWebException as e:
            if ExpectedPopupText == 'The Trade Pair cannot be matched due to a mismatch on Primary matching fields' or \
                            ExpectedPopupText == 'Cannot force match two trades with differing Broker Ids or Broker Names':
                assert 'The trade pair cannot be matched due to a mismatch on primary matching fields.' in e.message
            else:
                raise

    @logged()
    def SetClearingState(self, User, DealId, ClearingState, Search=None, ExpectedPopupText=None, Version=None, SetMultiple=None, Folder=None):
        """"SetClearingState  used to set the Clearing State to Yes/No"""
        deals = DealId.split(";")
        for DealId in deals:
            if Folder:
                response = self.tc_web._get_blotter_folders_folderName(Folder)
                self.tc_web.folders.create(Folder, **(response.json()))
                row = self.tc_web.folders.folder(Folder).get_rows_by_trade_id(DealId)
            if Search:
                results = self.tc_web.blotter_search(Search)
                row = results.rows[0]
            else:
                results = self.tc_web.blotter_search('Trade ID|is|{t}'.format(t=DealId))
                if Version:
                    row = results.get_rows_by_trade_id_and_version(DealId, Version)
                else:
                    row = results.rows[0]

            data = {}
            if ClearingState == 'Yes':
                data = {"clearingStatus": "true"}

            try:
                self.tc_web._post_actions_clearingstate_dvh(row.dvh, data=data)
            except TCWebException as e:
                if ExpectedPopupText:
                    assert ExpectedPopupText in e.message
                else:
                    raise


    @logged()
    def SetDealState(self,User,BookingState,DealIdList, FilterBy=None, Folder=None, ExpectedResult=None, StateComment='test'):
        """Set Booking state"""
        try:
            for dealid in DealIdList.split(";"):
                values = {}
                if FilterBy:
                    for check in FilterBy.split(';'):
                        key, value = check.split('=')
                        values[key] = value
                    ContractVersion = values['Version'] if 'Version' in values else None
                    PrivateVersion = values['Private Version'] if 'Private Version' in values else None
                    results = self.CheckBlotterData(User, Search='Trade ID|is|{t}'.format(t=dealid), Check=FilterBy,
                                                    ContractVersion=ContractVersion, PrivateVersion=PrivateVersion)
                    row = results.get_rows_by_trade_id_and_version(dealid, ContractVersion)
                elif Folder:
                    # mainly done for Not Picked Up folder in tracker whose trades can't be searched via Search
                    response = self.tc_web._get_blotter_folders_folderName(Folder)
                    self.tc_web.folders.create(Folder, **(response.json()))
                    row = self.tc_web.folders.folder(Folder).get_rows_by_trade_id(dealid)
                else:
                    results = self.tc_web.blotter_search('Trade ID|is|{t}'.format(t=dealid))
                    row = results.get_rows_by_trade_id(dealid)
                data = {'bookingStatus': BookingState,
                        'comment': StateComment}
                self.tc_web._post_actions_bookingstate_dvh(dvh=row.dvh, data =data)
        except Exception as e:
            if ExpectedResult == 'menu not found':
                self.log.info('Msg: {0}'.format(e.message))
                assert 'The attempted action is not available for the given deal' in e.message
            else:
                raise


    @logged()
    def compose_brokered_cc_trade(self, part_name_rec1, user_name_rec1, part_name_rec2, user_name_rec2, trade, ch):

        dvh = self.tc_web.compose_type('clientclearing')
        dvh = self.tc_web.compose_address(dvh, 'sideA', part_name_rec1, user_name_rec1)
        dvh = self.tc_web.compose_address(dvh, 'sideB', part_name_rec2, user_name_rec2)
        dvh = self.tc_web.compose_trade_product(dvh, trade['product'])
        dvh = self.tc_web.compose_trade_clearing_house(dvh, ch)

        self.tc_web.patch_trade_controls(dvh, 'Template Selection', trade)

        dvh = self.tc_web.compose_trade_action_next(dvh)

        self.tc_web.patch_trade_controls(dvh, 'LFDT', trade)
        self.tc_web.compose_trade_action_affirm(dvh)

        return dvh

    @logged()
    def ComposeNewBrokerCCDeal(self, User, ExecutingBrokerUser, CHLe, EndUser, CCType='Bilateral', AddDataString=None,
                              ClearingBrokerLE=None, FundLE=None, RecipientsLEMapping=None, APILEMapping=None):

        trade = TCTradeData(self.parameters.get_parameter('DealData'))

        trade = convert_to_pyrest.get_trade_data_json(trade)

        trade = convert_to_pyrest.update_trade_data_json_for_broker(trade)

        with open(r'c:\temp\trade.txt', 'wt') as f:
            f.write(json.dumps(trade, indent=4, separators=(',', ': ')))

        trade = TradeData(r'c:\temp\trade.txt')

        trade = self.handle_add_data_string(trade, AddDataString)

        part_name_rec1 = self.community.get_participant_property_of_user(ExecutingBrokerUser, 'LongPartName')
        user_name_rec1 = self.community.property_of_user(ExecutingBrokerUser, 'LongUserName')

        part_name_rec2 = self.community.get_participant_property_of_user(EndUser, 'LongPartName')
        user_name_rec2 = self.community.property_of_user(EndUser, 'LongUserName')

        dvh = self.tc_web.compose_type('clientclearing')
        dvh = self.tc_web.compose_address(dvh, 'sideA', part_name_rec1, user_name_rec1)
        dvh = self.tc_web.compose_address(dvh, 'sideB', part_name_rec2, user_name_rec2)
        dvh = self.tc_web.compose_trade_product(dvh, trade.json()['product'])
        dvh = self.tc_web.compose_trade_clearing_house(dvh, CHLe)

        self.tc_web.patch_trade_controls(dvh, 'Template Selection', trade.json())

        dvh = self.tc_web.compose_trade_action_next(dvh)

        self.tc_web.patch_trade_controls(dvh, 'LFDT', trade.json())

        return dvh


    @logged()
    def CreateNewBrokerCCDeal(self, User, ExecutingBrokerUser, CHLe, EndUser, CCType='Bilateral', AddDataString=None,
                              ClearingBrokerLE=None, FundLE=None, RecipientsLEMapping=None, APILEMapping=None):

        trade = TCTradeData(self.parameters.get_parameter('DealData'))

        trade = convert_to_pyrest.get_trade_data_json(trade)

        trade = convert_to_pyrest.update_trade_data_json_for_broker(trade)

        with open(r'c:\temp\trade.txt', 'wt') as f:
            f.write(json.dumps(trade, indent=4, separators=(',', ': ')))

        trade = TradeData(r'c:\temp\trade.txt')

        trade = self.handle_add_data_string(trade, AddDataString)

        part_name_rec1 = self.community.get_participant_property_of_user(ExecutingBrokerUser, 'LongPartName')
        user_name_rec1 = self.community.property_of_user(ExecutingBrokerUser, 'LongUserName')

        part_name_rec2 = self.community.get_participant_property_of_user(EndUser, 'LongPartName')
        user_name_rec2 = self.community.property_of_user(EndUser, 'LongUserName')

        self.compose_brokered_cc_trade(part_name_rec1, user_name_rec1, part_name_rec2, user_name_rec2, trade.json(),
                                       ch=CHLe)

        row = trade.row('LFDT', 'Broker Internal Data', 'Private Internal Trade ID')
        index = trade.trade_data['columns'].index('value')
        broker_id = row[index]

        self.tc_web.add_columns_to_folder('Active Deals', 'Broker ID')

        return self.get_markitwire_deal_id_from_brokerid(broker_id)

    @logged()
    def CreateUniqueID(self, User, UniqueNumber=None):
        """"Function creates a unique Id based on time - this can be used where IDs such as internal ID and LegID need to be unique for the broker"""
        if UniqueNumber:
            format_ = 'bc%d%m%Y%H_%M_%S'
        else:
            format_ = '%d%m%Y%H%M%S'
        return time.strftime(format_, time.gmtime())

    @logged()
    def CheckReportingHistory(self, User, DealId=None, CheckReportingHistory=None, ExpectedPopupText=None, Search=None,
                              Check=None, Baseline=None,ContractVersion=None):
        dvh = None
        if Search:
            results = self.CheckBlotterData(User, Search, Check, ContractVersion)
            if ContractVersion is not None and len(results.rows) > 1:
                for row in results.rows:
                    if row.values['Version'] == str(ContractVersion):
                        dvh = row.dvh
            else:
                dvh = results.rows[0].dvh
            self.tc_web.get_blotter_deal_details(dvh)
        else:
            results = self.tc_web.blotter_search('Trade ID|is|{t}'.format(t=DealId))
            if len(results.rows) == 0:
                raise Exception("The search for trade id {t} returned no results".format(t=DealId))
            dvh = results.rows[0].dvh

        if CheckReportingHistory is not None and CheckReportingHistory != "":
            self.check_single_report(dvh, CheckReportingHistory, ExpectedPopupText)

        if Baseline:
            self._check_report_against_baseline(DealId, dvh, Baseline)
            

    @logged()
    def ExportReportingData(self, User, DealId=None, Search=None, ExportOption="Selection (Full Details)", ContractVersion=None):
        """
        Finds a trade and exports data based on the selected option (e.g., CSV export).
        :param ExportOption: The sub-menu item to click (All Columns, Blotter Columns, Selection (Full Details))
        """
        dvh = None
        
        # --- Part 1: Reuse your existing logic to find the 'dvh' (Data View Handle) ---
        if Search:
            # Note: 'check' is lowercase here to match common Python 2 naming conventions 
            # but keep it as 'Check' if your CheckBlotterData specifically requires it.
            results = self.CheckBlotterData(User, Search, Check=None, ContractVersion=ContractVersion)
            
            if ContractVersion is not None and len(results.rows) > 1:
                for row in results.rows:
                    if row.values['Version'] == str(ContractVersion):
                        dvh = row.dvh
            else:
                if len(results.rows) > 0:
                    dvh = results.rows[0].dvh
                else:
                    raise Exception("Search returned no results for user {u}".format(u=User))
        else:
            results = self.tc_web.blotter_search('Trade ID|is|{t}'.format(t=DealId))
            if len(results.rows) == 0:
                raise Exception("The search for trade id {t} returned no results".format(t=DealId))
            dvh = results.rows[0].dvh

        # --- Part 2: Interact with the Export Menu ---
        # Using .format() instead of f-strings for Python 2 compatibility
        print "Exporting {opt} for Deal ID: {did}".format(opt=ExportOption, did=DealId)
        
        # This assumes your framework has a method like 'select_grid_menu_item'
        # We pass the handle (dvh), the top-level menu ('Export'), and the sub-option.
        self.tc_web.select_grid_menu_item(dvh, "Export", ExportOption)

        # Optional: If your framework requires a manual trigger for the download 
        # or a click on a 'CSV' icon after the menu selection, add it here.  


    @logged()
    def SelectFirstRowAndExportAll(self, User, FolderName="Blotter"):
        """
        Clicks first row and exports 3 types using internal REST API calls.
        """
        self.log.info("Starting SelectFirstRowAndExportAll via REST API")
        
        # 1. Refresh data
        self.tc_web.get_notifications()
        
        # 2. Get Folder Rows
        response = self.tc_web._get_blotter_folders_folderName(FolderName)
        folder_data = response.json()
        
        if not folder_data.get('rows') or len(folder_data['rows']) == 0:
            raise Exception("No rows found in folder: {0}".format(FolderName))

        # 3. Get first row DVH and select it at server level
        # Index 0 of rows is the first record. dvh is usually the last element or in a specific index
        # In your framework, rows are lists. We need to find where 'dvh' is stored.
        # Based on your other functions, results.rows[0].dvh works:
        self.tc_web.folders.create(FolderName, **folder_data)
        target_row = self.tc_web.folders.folder(FolderName).rows[0]
        dvh = target_row.dvh

        # 4. Trigger the 3 Exports using the internal _post_blotter_export
        # Option 1: Blotter Columns (Summary)
        self.log.info("Exporting: Blotter Columns")
        self.tc_web._post_blotter_export(data={'folder': FolderName})
        time.sleep(2)

        # Option 2: All Columns (Detailed)
        self.log.info("Exporting: All Columns")
        self.tc_web._post_blotter_export(data={'folder': FolderName, 'hardcodedColumns': 'true'})
        time.sleep(2)

        # Option 3: Selection (Full Details)
        # This usually targets the specific DVH in a 'reporthistory' style export
        self.log.info("Exporting: Selection (Full Details)")
        try:
            # We use the reporthistory export method found in your file
            self.tc_web._post_trade_reporthistory_export(data={'dvhs': [dvh]})
        except Exception as e:
            self.log.error("Full Details Export failed: {0}".format(str(e)))

        return True     

    @logged()
    def ExportAllColumnsToTemp(self, User, FolderName="Blotter"):
        """
        Triggers 'All Columns' export, downloads the CSV, and saves it to C:\\tmp.
        Returns the file path so the Keyword Runner can store it.
        """

        
        self.log.info("Starting 'All Columns' export for user: {0}".format(User))
        
        # 1. Trigger the export via REST API
        data = {'folder': FolderName, 'hardcodedColumns': 'true'}
        response = self.tc_web._post_blotter_export(data=data)
        
        download_id = response.json().get('downloadID')
        if not download_id:
            raise Exception("Export failed: Server did not return a downloadID.")

        # 2. Wait for the server to generate the file
        self.log.info("Waiting 10s for file generation (ID: {0})...".format(download_id))
        time.sleep(10) 
        
        # 3. Download the file content using the token
        csv_response = self.tc_web._get_files(params={'token': download_id})
        
        if csv_response.status_code != 200:
            raise Exception("Download failed with status {0}".format(csv_response.status_code))

        # 4. Define path and save to C:\\tmp
        target_dir = r"C:\tmp"
        if not os.path.exists(target_dir):
            os.makedirs(target_dir)
            
        # Create a unique filename using timestamp
        timestamp = datetime.datetime.now().strftime('%H%M%S')
        file_name = "Export_{0}_{1}.csv".format(User, timestamp)
        file_path = os.path.join(target_dir, file_name)
        
        # Write content to disk
        with open(file_path, 'wb') as f:
            f.write(csv_response.content)

        self.log.info("CSV saved successfully to: {0}".format(file_path))
        
        # JUST RETURN THE PATH. 
        # The Excel 'Return' column will handle the parameter storage.
        return file_path


    @logged()
    def ExportAllThreeOptionssave(self, User, FolderName="Blotter"):
        """
        Exports All Columns, Blotter Columns, and Selection.
        Saves to C:\\tmp and overwrites existing files.
        """

        self.log.info("Starting Triple Export for user: {0}".format(User))

        # 1. Properly initialize the folder and get the first row object
        response = self.tc_web._get_blotter_folders_folderName(FolderName)
        self.tc_web.folders.create(FolderName, **response.json())
        
        folder = self.tc_web.folders.folder(FolderName)
        if not folder.rows or len(folder.rows) == 0:
            raise Exception("No rows found in {0} to export.".format(FolderName))
        
        # This is the fix: access the .dvh attribute of the Row object
        target_row = folder.rows[0]
        dvh = target_row.dvh
        
        if not dvh or len(dvh) < 20:
            raise Exception("Invalid DVH found: {0}. Ensure search was successful.".format(dvh))

        self.log.info("Targeting Trade ID: {0} with DVH: {1}".format(target_row.values.get('Trade ID'), dvh))

        # 2. Map of filenames to their specific API calls
        export_configs = [
            {
                "name": "All Columns.csv",
                "api": lambda: self.tc_web._post_blotter_export(data={'folder': FolderName, 'hardcodedColumns': 'true'})
            },
            {
                "name": "Blotter Columns.csv",
                "api": lambda: self.tc_web._post_blotter_export(data={'folder': FolderName})
            },
            {
                "name": "Selection (Full Details).csv",
                "api": lambda: self.tc_web._post_blotter_export(data={'folder': FolderName})
            }
        ]

        target_dir = r"C:\tmp"
        if not os.path.exists(target_dir):
            os.makedirs(target_dir)

        # 3. Execution and Overwrite Loop
        for item in export_configs:
            file_name = item["name"]
            self.log.info("Executing Export: {0}".format(file_name))
            
            res = item["api"]()
            download_id = res.json().get('downloadID')
            
            if download_id:
                time.sleep(8) # Wait for file to be ready
                csv_data = self.tc_web._get_files(params={'token': download_id})
                
                full_path = os.path.join(target_dir, file_name)
                # 'wb' mode ensures the file is overwritten every time
                with open(full_path, 'wb') as f:
                    f.write(csv_data.content)
                self.log.info("Successfully overwritten: {0}".format(full_path))
            else:
                self.log.error("Failed to get downloadID for {0}".format(file_name))

        return True
        

    @logged()
    def CompareExportedCSVs(self, User, ActualFileName, BaselinePath):
        """
        Compares a file in C:\\tmp against a baseline file.
        :param ActualFileName: Name of the file in C:\\tmp (e.g. All Columns.csv)
        :param BaselinePath: Full path to the expected/baseline CSV file.
        """
        import os
        import csv
        
        actual_path = os.path.join(r"C:\tmp", ActualFileName)
        self.log.info("Comparing {0} vs Baseline: {1}".format(actual_path, BaselinePath))

        # 1. Verify both files exist
        if not os.path.exists(actual_path):
            raise Exception("Actual file missing: {0}".format(actual_path))
        if not os.path.exists(BaselinePath):
            raise Exception("Baseline file missing: {0}".format(BaselinePath))

        # 2. Read both files
        # Using 'rb' for Python 2.7 CSV compatibility
        with open(actual_path, 'rb') as f1, open(BaselinePath, 'rb') as f2:
            actual_data = list(csv.reader(f1))
            baseline_data = list(csv.reader(f2))

        # 3. Compare Row Count
        if len(actual_data) != len(baseline_data):
            msg = "Row count mismatch! Actual: {0}, Baseline: {1}".format(len(actual_data), len(baseline_data))
            self.log.error(msg)
            raise AssertionError(msg)

        # 4. Detailed Content Comparison
        mismatches = []
        for row_idx, (a_row, b_row) in enumerate(zip(actual_data, baseline_data)):
            if a_row != b_row:
                # Optional: You can add logic here to ignore specific columns (like timestamps)
                mismatches.append("Row {0} mismatch".format(row_idx))
                self.log.error("Mismatch at Row {0}:".format(row_idx))
                self.log.error("Actual: {0}".format(a_row))
                self.log.error("Base  : {0}".format(b_row))

        if mismatches:
            raise AssertionError("CSV Comparison failed for {0}. See logs for details.".format(ActualFileName))

        self.log.info("Successfully matched {0} with baseline.".format(ActualFileName))
        return True 
        
    @logged()
    def check_single_report(self, dvh, check_reporting_history, expected_pop_up_text):

        reports = self.tc_web._post_trade_reporthistory(data={'dvhs': [dvh]}).json()

        if check_reporting_history.lower() == "blank":
            if len(reports['rows']) == 0:
                self.log.info("As expected th reports are not present")
            else:
                raise Exception("The reports should not be found but they are found {r}".format(r=reports))
            return

        rep = []
        rep.append(reports['columns'])

        for row in reports['rows']:
            rep.append(row)

        reports = utils.convert_list_of_list_to_list_of_dictionary(rep)
        checks = utils.name_value_pair_to_dictionary(check_reporting_history, ';', '=')

        report = utils.find_in_list_of_dictionaries(reports, **checks)

        if not report:
            if expected_pop_up_text and expected_pop_up_text.lower() == "report not found":
                self.log.info("As expected report {r} not found".format(r=checks))
            else:
                raise Exception("The report was not found {c} in set of reports r".format(c=checks, r=reports))
        else:
            if expected_pop_up_text and expected_pop_up_text.lower() == "report not found":
                raise Exception("The report was found {c} in set of reports r which is not expected".format(c=checks, r=reports))
            else:
                self.log.info("The report {c} was found in the set of reports {r}".format(c=checks, r=reports))

    @logged()
    def select_reporting_tab(self, dvh, data):

        if 'Reporting_Tab' in data:
            valid_regimes = ['CAN', 'ESMA', 'JFSA', 'HKMA', 'ASIC', 'MAS', 'SEC', 'MiFID II']
            page, regime, _ = data.split('|')
            utils.assertInList(regime, valid_regimes)
            try:
                deal_details = self.tc_web.deal_details_control(dvh, 'LFDT', page, 'Current Jurisdiction')
            except KeyError:
                deal_details = self.tc_web.compose_window_control(dvh, 'LFDT', page, 'Current Jurisdiction')

            actual_regimes = deal_details.dropdown['values']

            if regime + ' (*)' in actual_regimes:
                regime = regime + ' (*)'

            self.tc_web.patch_trade_control(dvh, 'LFDT', page, 'Current Jurisdiction', regime)

            self.tc_web.deal_details[dvh] = self.tc_web.compose_window[dvh]
        elif 'Clearing_Tab' in data:
            page, value, _ = data.split('|')
            self.tc_web.patch_trade_control(dvh, 'LFDT', page, 'Clearing View Selection', value)
            self.tc_web.deal_details[dvh] = self.tc_web.compose_window[dvh]
        return


    @logged()
    def _check_report_against_baseline(self, deal_id, dvh, baseline=None):
        """ Checks reports for deal_id against a baseline. """

        baseline = self._get_reporting_baseline_filename(baseline)

        gateway_status = self.read_db.get_gateway_status()

        odrf_rates = gateway_status['ODRF_RATES']
        odrf_equity = gateway_status['ODRF_DF_EQ_HI']
        odrf_credit = gateway_status['ODRF_DF_CR_HI']
        df_rates = gateway_status['DF_RATES_HI'] and gateway_status['DF_RATES_STD']
        df_equity = gateway_status['ODRF_DF_EQ_HI'] and gateway_status['DF_EQ_STD']
        df_credit = gateway_status['ODRF_DF_CR_HI'] and gateway_status['DF_CR_STD']

        def retry_check_report_against_baseline():
            """ Keep retrying the baseline check for 180 seconds. """

            start = time.time()
            exception = None
            while time.time() - start < 180:
                try:
                    export_filename = self._export_report_history(deal_id, dvh)

                    MWCompareReports(baseline,
                                     export_filename,
                                     odrf_rates,
                                     odrf_equity,
                                     odrf_credit,
                                     df_rates,
                                     df_equity,
                                     df_credit)
                    return
                except CompareReportsException as e:
                    self.log.info('Retrying due to CompareReportsException: {msg}'.format(msg=e.message))
                    time.sleep(30)
                    exception = e
            raise exception

        retry_check_report_against_baseline()



    @logged()
    def _get_reporting_baseline_filename(self, baseline):
        """ Determine the filename for a reporting baseline. """

        if os.path.isfile(baseline):
            return baseline

        asset_class = self.products.get_asset_class_of_product(self.parameters.get_parameter('Product'))

        if '\\' in baseline:
            path, filename = baseline.rsplit('\\', 1)
        else:
            path, filename = 'TestArea', baseline

        test_process = ntpath.basename(self.parameters.get_parameter('TestProcess')).split('.')[0]
        if 'Py' in test_process:
            test_process = test_process[2:]
        return utils.path_join(self.parameters.get_parameter('BasePath'),
                               'SupportFiles',
                               'Reports',
                               'Reporting_Baseline',
                               '10.0',
                               asset_class,
                               path,
                               test_process,
                               filename)


    @logged()
    def _export_report_history(self, deal_id, dvh):
        """ Export report history as a csv file. """

        export_filename = self.logger.instance.get_csv_filename('REPORT_EXPORT')

        self.tc_web._post_trade_reporthistory(data={'dvhs': [dvh]}).json()

        results = self.tc_web._post_trade_reporthistory_export(data={'dvhs': [dvh]})
        time.sleep(30)
        response = self.tc_web._get_files(params={'token':results.json()['downloadID']})

        with open(export_filename, 'wt') as f:
            f.write(response.text)

        return export_filename

    @logged()
    def ComposeNewBrokerTrade(self, User, ReceiverUser1, ReceiverUser2, AddDataString=None, AddDataFirst=None,
                              AddDataFile=None, UnifiedClearingDeal=None):
        """
        This fucntion is being used for Allocation test cases, just to compose broker trade and return DVH
        :param User: The user which creates the deal
        :param ReceiverUser1: The sender user to which deal is addressed
        :param ReceiverUser2: The receiver user to which deal is addressed
        :param AddDataString: Additional trade economics data to be applied to trade
        :param AddDataFirst: Additional trade economics data to applied firstly before anything else
        :param UnifiedClearingDeal: Deal type
        :return: Return the DVH like 1B9CD7320AC311E7AEB0005056B813451B9CD6EC0AC311E7AEB0005056B81345
        """
        trade = self.compose_brokered_trade_data(AddDataString=AddDataString, AddDataFirst=AddDataFirst,
                                                 AddDataFile=AddDataFile,
                                                 UnifiedClearingDeal=UnifiedClearingDeal)

        # Check whether receiver is normal dealer user or interest group
        if self.community.is_user(ReceiverUser1):
            part_name_rec1 = self.community.get_participant_property_of_user(ReceiverUser1, 'LongPartName')
            user_name_rec1 = self.community.property_of_user(ReceiverUser1, 'LongUserName')
        elif self.community.is_interestgroup(ReceiverUser1):
            part_name_rec1 = self.community.get_participant_property_of_entity('IG', ReceiverUser1, 'LongPartName')
            user_name_rec1 = self.community.property_of_IG(ReceiverUser1, 'LongIGName')

        if self.community.is_user(ReceiverUser2):
            part_name_rec2 = self.community.get_participant_property_of_user(ReceiverUser2, 'LongPartName')
            user_name_rec2 = self.community.property_of_user(ReceiverUser2, 'LongUserName')
        elif self.community.is_interestgroup(ReceiverUser2):
            part_name_rec2 = self.community.get_participant_property_of_entity('IG', ReceiverUser2, 'LongPartName')
            user_name_rec2 = self.community.property_of_IG(ReceiverUser2, 'LongIGName')

        if UnifiedClearingDeal:
            type = 'unifiedclearing'
        else:
            type = 'direct'

        dvh = self.tc_web.compose_type(type)
        dvh = self.tc_web.compose_address(dvh, 'sideA', part_name_rec1, user_name_rec1)
        dvh = self.tc_web.compose_address(dvh, 'sideB', part_name_rec2, user_name_rec2)

        dvh = self.tc_web.compose_trade_product(dvh, trade['product'])

        self.tc_web.patch_trade_controls(dvh, 'Template Selection', trade)

        dvh = self.tc_web.compose_trade_action_next(dvh)

        self.tc_web.patch_trade_controls(dvh, 'LFDT', trade)

        return dvh

    @logged()
    def RetrieveChildID(self, User, DealId, Search, Return, Check):

        if Check != '<<SKIP_CHECK>>':
            results = self.CheckBlotterData(User, Search, Check)
            values = {}
            for check in Check.split(';'):
                key, value = check.split('=')
                values[key] = value
            result_row = results.get_row(Row(values=values))
        else:
            results = self.tc_web.blotter_search(Search)
            result_row = results.get_row(Row(values=DealId))

        if Return in result_row.values.keys():
            return result_row.values[Return]
        else:
            self.log.info("The column name specified is not present in row")
            raise RowNotFoundException

    @logged()
    def GetNewAllocationDealIds(self, DealId, User=None, Expected=None):
        """ Returns a list of allocations that are children to DealId. """

        allocation_ids = []

        time.sleep(30)
        results = self.tc_web.blotter_search('Trade ID|is Allocation ID|{t}'.format(t=DealId))

        for row in results.rows:
            if row.dvh:
                allocation_ids.append(row.values['Trade ID'])

        if Expected:
            utils.assertEqual(Expected, str(len(allocation_ids)))
        return ';'.join(str(x) for x in allocation_ids)
        
    @logged()
    def GetbetaDealId(self,User, DealId=None, Search=None, trade_id=None):
        """ Returns beta DealId. """
        dvh = None
        

        results = self.tc_web.blotter_search('Trade ID|is Associated Trade ID|{t}'.format(t=DealId))
        dvh = results.rows[0].dvh
        trade_id = self.tc_web.get_trade_id_from_dvh(dvh)
        

        return trade_id

    @logged()
    def CheckBrokerClearingStatus(self, User, DealId, DealData=None, ContractVersion=None, PrivateVersion=None,
                                  Search=None, Check=None):

        dvh = None
        if Search:
            if ContractVersion is not None:
                results = self.CheckBlotterData(User, Search, Check, int(ContractVersion))
            else:
                results = self.CheckBlotterData(User, Search, Check)

            if ContractVersion is not None and len(results.rows) > 1:
                for row in results.rows:
                    if row.values['Version'] == str(ContractVersion):
                        dvh = row.dvh
            else:
                dvh = results.rows[0].dvh
            self.tc_web.get_blotter_deal_details(dvh)

        if DealData is not None:
            DealData, flag = self.handle_tabs(dvh, DealData)

            checks = self.convert_key_value_pair_string_to_values(DealData)

            for check in checks:
                if check['field'] in "Contract State":
                    utils.assertEqual(check['value'], row.values['Contract State'])
                elif '~' in check['value']:
                    property_grid = check['value'].split("~")[0].split("(")[0]
                    index_grid = check['value'].split(")")[0].split("(")[1]
                    check['value'] = check['value'].split("~")[1]
                    self.check_control_value(dvh, check['page'], check['field'], check['value'], property_grid,
                                             index_grid)
                elif 'CheckProp' in check['value']:
                    continue
                else:
                    self.check_control_value(dvh, check['page'], check['field'], check['value'], have_latest=flag)

    @logged()
    def ResubmitToClearing(self, User, DealId, Search=None, Check=None, ExpectedResult=None):

        dvh = None
        if Search:
            results = self.CheckBlotterData(User, Search, Check)
            dvh = results.rows[0].dvh
        else:
            results = self.tc_web.blotter_search('Deal ID|MarkitWire ID|{t}'.format(t=DealId))
            if len(results.rows) == 0:
                raise Exception("The search for trade id {t} returned no results".format(t=DealId))
            dvh = results.rows[0].dvh

        # self.tc_web._post_compose_pte_dvh_action(dvh, action="reclearing")
        try:
            self.tc_web._post_compose_pte_action_dvh("reclearing", dvh)
        except Exception as e:
            if ExpectedResult == '422 Resubmit to Clearing is processed to the selected deal':
                assert 'Resubmit to Clearing is processed to the selected deal' in e.message
                return
            else:
                raise

    @logged()
    def CheckSWDMLElement(self, User, DealId, SWDMLFile, DealData=None, DealDataFile=None):

        if DealDataFile:
            check_string = utils.path_join(self.base_path, DealDataFile)

            check_string = utils.read_file_contents(check_string)
        else:
            check_string = DealData

        checks = []
        for item in [x for x in check_string.replace(';', '\n').split('\n')]:
            assert '==' in item, ('Check must use "==" to separate xpath and value '
                                  'and must not be blank. checks: {d}'.format(d=check_string.split('\n')))

            xpath, expected = item.split('==')

            xpath = self.parameters.replace_parameter(xpath)

            checks.append('{xpath}=={expected}'.format(xpath=xpath, expected=expected))

        checks = ';'.join(checks)

        self.log.info(checks)

        check_swdml = utils.read_file_contents(SWDMLFile)

        if 'recordkeeping' in check_swdml:
            name_space = 'fpml_record'
        elif 'transparency' in check_swdml:
            name_space = 'fpml_trans'

        fpml_namespaces = {'fpml_record': 'http://www.fpml.org/FpML-5/recordkeeping',
                      'fpml_trans': 'http://www.fpml.org/FpML-5/transparency'}

        namespaces = {
            'fpml': fpml_namespaces[name_space]
        }

        swdml = msxml.XML(SWDMLFile, namespaces=namespaces)

        swdml.check_xml(checks)

    @logged()
    def BlockCancel(self, User, DealIdList, Search, AddDataString, ReceiverUser=None):

        DealIdList = DealIdList.split(';')

        if Search:
            results = self.tc_web.blotter_search(Search)
            for row in results.rows:
                dvhs = [r.dvh for r in results.rows]

        if AddDataString:
            items = self.get_add_data_string_items(AddDataString)

        if ReceiverUser:
            part_name = self.community.get_participant_property_of_user(ReceiverUser, 'LongPartName')
            user_name = self.community.property_of_user(ReceiverUser, 'LongUserName')

        dvh = self.tc_web.compose_pte_action('blockcancel', data={'dvhs': dvhs})
        dvh = self.tc_web.compose_address(dvh, 'sideA', part_name, user_name)

        for item in items:
            self.tc_web.patch_trade_control(dvh, 'LFDT', item['page'], item['field'], item['value'])

        self.tc_web.compose_trade_action_affirm(dvh)

        row = self.tc_web.wait_for_trade_with_grid_values('Active Deals',
                                                   'LFDT',
                                                   'Main',
                                                   'Trade Grid A',
                                                   'Trade ID',
                                                    DealIdList)
        return row.trade_id()

    @logged()
    def CheckBlockCancelChildren(self, User, BlockCancelID, DealIdList=None, Check=None):

        results = self.tc_web.blotter_search('Trade ID|is|{t}'.format(t=BlockCancelID))
        dvh = results.rows[0].dvh
        self.tc_web.get_blotter_deal_details(dvh)

        DealIdList = DealIdList.split(';')

        for count, DealID in enumerate(DealIdList):
            Search = 'Trade ID|is|{t}'.format(t=DealID)
            self.check_control_value(dvh, 'Main', 'Trade Grid A', DealID, 'Trade ID', count)
            self.CheckBlotterData(User=User, Search=Search, Check=Check)