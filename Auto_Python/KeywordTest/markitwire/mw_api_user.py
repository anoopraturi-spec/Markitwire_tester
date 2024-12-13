import os.path
import os.path
import stat
import time
import mw_api_session
import mw_xml
import mw_notifications
import mw_entity_type
import mw_permissions
import pyapi.session
import shutil
import re
import swig_pyapi
import ntpath
from core.compare_xml import CompareXML
from mw_compare_reports import MWCompareReports, CompareReportsException
from lxml import etree
from core import msxml, utils, test_user
from core.logs import logged
import uuid
from pyrest.tc_web_client.tc_web_client import TCWebClient
import core.utils
import time
import datetime
from core import process_functions
from mw_common_utillib import SupportFunctions
from mw_xml import get_unadjusted_date,get_business_day_convention, get_business_center

class ApiUser(test_user.TestUser):
    @logged()
    def __init__(self, user, community, products, parameters, read_db, permission_db):
        super(ApiUser, self).__init__(user, community)

        self.products = products
        self.parameters = parameters
        self.base_path = self.parameters.get_parameter('BasePath')
        self.read_db = read_db
        self.permission_db = permission_db

        if self.parameters.get_parameter('APIStyle') == 'Thin API':
            server = parameters.get_parameter('ThinApiServer')
            port = parameters.get_parameter('ThinApiServerPort')
        else:
            server = self.parameters.get_parameter('TMSServer')
            port = self.parameters.get_parameter('TMSServerPort')

        self.default_connection_string = '{server}:{port}'.format(server=server, port=port)

        self.tunnel_connection_string = self.parameters.get_parameter('TMSTunnelServer')

        self.connection_string = self.default_connection_string

        cert_ini = self.parameters.get_parameter('TMSTunnelCertIniFile')
        cert_ini = utils.path_join(self.base_path, cert_ini)

        # Clear the readonly flag on the file
        os.chmod(r'C:\PyCOM\bin\pyapi.ini', stat.S_IWRITE)

        shutil.copyfile(cert_ini, r'C:\PyCOM\bin\pyapi.ini')

        self.session = mw_api_session.APIKeywordSession(verbose=True, iniFile=r'C:\PyCOM\bin\pyapi.ini')
        self.support = SupportFunctions(user, community, self.products, self.parameters, read_db)

    # Process Sheet Functions

    @logged()
    def Connect(self, User=None):
        """ Call the Connect API function. """

        self.session.Connect(self.connection_string, 240, None)

       # self._check_api_version()

    @logged()
    def Login(self, User=None, Connect=True):
        """ Login to the API user. """
        if hasattr(self, 'session') and hasattr(self.session, 'lh') and self.session.lh.value:
            raise Exception('User {user} is already logged in and cannot be logged in again'.format(user=User))

        if Connect:
            self.Connect(User)

        username = self.community.property_of_user(self.user, 'UserName')
        password = self.community.property_of_user(self.user, 'Password')

        try:
            self.session.Login(username, password)
        except pyapi.session.APIError as e:
            # The MarkitWire API is unable to force login a user if a user is already logged in
            # So if the error SWERR_LoginLimitReached occurs, use tc web to force login and logout the user
            # then log back in with the MarkitWire API
            if e.return_code_str == 'SWERR_LoginLimitReached':
                tc_web_host = self.parameters.get_parameter('TCWebServer')
                tc_web = TCWebClient(tc_web_host)
                tc_web.logon(username, password, True)
                tc_web._post_logoff()
                self.session.Login(username, password)
            else:
                raise

        self.SetCapability('ReportInfoNotifications', 1)

    @logged()
    def Logout(self, User=None):
        """ Logout of the API user. """
        self.session.Logout()

    @logged()
    def Disconnect(self, User=None):
        """ Disconnect from the API user. """
        self.session.Disconnect()

    @logged()
    def CreateNewDeal(self,
                      ReceiverUser,
                      AddDataString=None,
                      AddDataFile=None,
                      PrivateDataFile=None,
                      ExpectedResult=None,
                      User=None,
                      MatchingValFiles=None,
                      ReportingXML=None,
                      Type='New',
                      MessageText='Create new deal in KeywordTest',
                      SaveAsDraft=None,
                      SkipReaddress=False,
                      PrivateDataXML=None,
					  APILEMapping=None):
        """ Create a new deal addressed to the ReceiverUser.

            Modifications to the deal can be provided in AddDataString.
            Data used to make the file unique for matching tests can be provided in MatchingValFiles.
        """
        private_data = mw_xml.get_private_data(self.base_path, PrivateDataFile, PrivateDataXML)
        private_data = msxml.XML(private_data)

        recipient_xml = self._get_recipient_xml(ReceiverUser)

        swdml = mw_xml.SWXML(self.parameters.get_parameter('DealData'))

        if AddDataString or AddDataFile:
            self._apply_add_data_to_xml(swdml, AddDataString, AddDataFile)

        if not SkipReaddress:
            self._readdress_swxml(swdml, AddDataString)

        self._readdress_for_ceqc(User, swdml)

        self._readdress_clearing_house(swdml, APILEMapping)

        self._apply_multiple_add_data_files_to_xml(private_data, MatchingValFiles)

        self._apply_multiple_add_data_files_to_xml(swdml, MatchingValFiles)

        self._apply_multiple_add_data_files_to_xml(private_data, ReportingXML)

        self._apply_multiple_add_data_files_to_xml(swdml, ReportingXML)

        if Type == 'NewMatch':
            api_call = 'SubmitNewMatchDeal'
        elif Type == 'NewDirectDealex':
            api_call = 'SubmitNewDirectDealEx'
        else:
            api_call = 'SubmitNewDirectDeal'
        if SaveAsDraft:
            api_call = 'SubmitDraftNewDeal'

        self.log.info(swdml.print_xml())

        dvh = self._call_api_function(api_call,
                                      ExpectedResult,
                                      args=[swdml.print_xml(),
                                            private_data.print_xml(),
                                            recipient_xml,
                                            MessageText])
        if dvh:
            return self._get_deal_id_from_dvh(dvh)

    @logged()
    def SubmitNewDirectDealEx(self,
                              User,
                              ReceiverUser,
                              AddDataString=None,
                              AddDataFile=None,
                              MatchingValFiles=None,
                              TestNotification=None,
                              PrivateDataFile=None,
                              PrivateDataXML=None,
                              ExpectedResult=None):
        """"Submits a new deal from the caller to the counterparty given in recipientXML, where the system determines whether it is an affirmation or a matching deal."""

        return self.CreateNewDeal(
            ReceiverUser=ReceiverUser,
            AddDataString=AddDataString,
            AddDataFile=AddDataFile,
            PrivateDataFile=PrivateDataFile,
            ExpectedResult=ExpectedResult,
            User=User,
            MatchingValFiles=MatchingValFiles,
            Type='NewDirectDealex',
            MessageText='Create new deal in KeywordTest',
            SkipReaddress=False)


    @logged()
    def PickUp(self,
               DealId,
               AddDataString=None,
               ContractVersion=-1,
               PrivateVersion=-1,
               ExpectedResult=None,
               User=None,
               PrivateDataFile=None,
               DVH=None,
               TestNotification=None,
               privateDataXML=None):
        """ Pickup the deal identified by DealId, ContractVersion and PrivateVersion or DVH.

            Handling for AddDataString is not used even though it was specified as an argument in QTP.
            Therefore currently it will raise NotImplementedError.
        """
        if AddDataString:
            raise NotImplementedError

        if DVH is None:
            DVH = self._deal_get_version_handle(DealId, ContractVersion, PrivateVersion)

        pre_pickup_deal_state = self._call_api_function('DealGetDealState', args=[DVH])

        private_data = mw_xml.get_private_data(self.base_path, PrivateDataFile, privateDataXML)

        return self._call_api_function('DealPickup',
                                       ExpectedResult,
                                       test_notification=TestNotification,
                                       pre_pickup_deal_state=pre_pickup_deal_state,
                                       args=[DVH, private_data])

    @logged()
    def ReleaseDeal(self,
                    DealId,
                    DVH=None,
                    ExpectedResult=None,
                    ContractVersion=-1,
                    PrivateVersion=-1,
                    User=None,
                    PrivateDataFile=None):
        """ Release the deal identified by DealId, ContractVersion and PrivateVersion or DVH. """

        user_type = self.community.property_of_user(self.user, 'UserType')

        if user_type in [mw_entity_type.UT_EUTRADER,
                         mw_entity_type.UT_EUADMIN,
                         mw_entity_type.UT_EUADMINAUTHONLY,
                         mw_entity_type.UT_EUVIEWER]:
            self.log.warning("No action for {user} {usertype}".format(user=self.user,
                                                                      usertype=mw_entity_type.user_description_from_type(
                                                                          user_type)))
            return None

        if DVH is None:
            DVH = self._deal_get_version_handle(DealId, ContractVersion, PrivateVersion)

        private_data = mw_xml.get_private_data(self.base_path, PrivateDataFile)

        return self._call_api_function('DealRelease', ExpectedResult, args=[DVH, private_data])

    @logged()
    def Affirm(self,
               User,
               DealId,
               DVH=None,
               SWDML=None,
               AddDataString=None,
               AddDataFile=None,
               ExpectedResult=None,
               ContractVersion=-1,
               PrivateVersion=-1,
               PrivateDataFile=None,
               ReportingXML=None,
               TestNotification=None,
               PrivateDataXML=None):
        """ Affirm the deal identified by DealId, ContractVersion and PrivateVersion or DVH.

            Affirming the deal with no changes is achieved by specifying SWDML='<<BLANK>>'.
            Otherwise it will get the latest SWDML and affirm it with that, as the QTP framework did.
        """

        if DVH is None:
            DVH = self._deal_get_version_handle(DealId, ContractVersion, PrivateVersion)

        if SWDML == '<<BLANK>>':
            swdml = ''

        else:
            if SWDML is None:
                swdml = self.GetSWDML(DealId=DealId, ContractVersion=ContractVersion, PrivateVersion=PrivateVersion)
                if utils.read_file_contents(swdml).startswith('<Position'):
                    swdml = mw_xml.PositionChangeXML(swdml)
                else:
                    swdml = mw_xml.SWXML(swdml)
            else:
                swdml = SWDML
                if swdml.startswith('<Position'):
                    swdml = mw_xml.PositionChangeXML(swdml)
                elif os.path.exists(swdml):
                    utils.read_file_contents(swdml).startswith('<Position')
                    swdml = mw_xml.PositionChangeXML(swdml)
                else:
                    swdml = mw_xml.SWXML(swdml)

            swdml = self._apply_add_data_to_xml(swdml, AddDataString, AddDataFile)

            if AddDataString and 'legalentity' in AddDataString:
                self._readdress_swxml(swdml, AddDataString)

            self._apply_multiple_add_data_files_to_xml(swdml, ReportingXML)


            swdml = swdml.print_xml()

        private_data = mw_xml.get_private_data(self.base_path, PrivateDataFile, PrivateDataXML)

        private_data = msxml.XML(private_data)

        self._apply_multiple_add_data_files_to_xml(private_data, ReportingXML)

        private_data = private_data.print_xml()

        return self._call_api_function('DealAffirm', ExpectedResult, test_notification=TestNotification,args=[DVH, swdml, private_data, 'Affirmed by KeywordTest'])

    @logged()
    def NovateDeal(self,
                   IncomingUser,
                   RemainingUser,
                   DealId=None,
                   DealID=None,
                   ContractVersion=-1,
                   PrivateVersion=-1,
                   AddDataString=None,
                   AddDataFile=None,
                   NovSWDMLFile=None,
                   ExpectedResult=None,
                   ExpectedResultGetSWDML=None,
                   SWDMLVersion='9999.0',
                   MenuUserType=None,
                   PartialPerc=100,
                   NovationFee='False',
                   FeeAmount='5000.0',
                   NovationType=None,
                   User=None,
                   DVH=None,
                   PrivateDataFile=None):
        """ Novate the deal identified by DealId, ContractVersion and PrivateVersion or DVH. """

        if DealID:
            DealId = DealID

        if not DVH:
            DVH = self._deal_get_version_handle(DealId, ContractVersion, PrivateVersion)

        four_way = False

        if AddDataString and 'NewRemainingLE' in AddDataString:
            four_way = True

        if NovSWDMLFile:
            swdml = utils.path_join(self.base_path, 'TradeData', NovSWDMLFile)
        else:
            swdml = self.GetSWDML(DealId=DealId,
                                  ContractVersion=ContractVersion,
                                  PrivateVersion=PrivateVersion,
                                  ExpectedResult=ExpectedResultGetSWDML)

        swdml = mw_xml.SWXML(swdml)

        swdml = self._get_novation_deal_xml(swdml,
                                            PartialPerc,
                                            MenuUserType,
                                            four_way,
                                            AddDataString,
                                            NovationFee,
                                            FeeAmount)

        self._apply_add_data_to_xml(swdml, AddDataString, AddDataFile)

        swdml = swdml.print_xml()

        self.log.info(swdml)

        recipient_xml = self._get_novation_recipient_xml(MenuUserType,
                                                         User,
                                                         IncomingUser,
                                                         RemainingUser,
                                                         four_way)

        private_data = mw_xml.get_private_data(self.base_path, PrivateDataFile)


        dvh = self._call_api_function('SubmitNovation',
                                      ExpectedResult,
                                      args=[DVH, swdml, private_data, recipient_xml, 'Submitting novation'])

        if ExpectedResult in ['-579:Something was wrong with the deal submitted']:
            return
        swml = self.GetSWML(DVH=dvh)

        novation_deal_id = mw_xml.SWXML(swml).get_value('//fpml:novation/fpml:eventId')

        self.log.info('Novation id = {id}'.format(id=novation_deal_id))

        return novation_deal_id

    @logged()
    def CloseProgram(self, User=None):
        """ Call Logout and Disconnect for user. """

        if hasattr(self.session, 'lh') and self.session.lh.value:
            self.Logout(User=User)
            self.Disconnect(User=User)

    @logged()
    def Reject(self,
               DealId,
               ExpectedResult=None,
               Message='Reject deal',
               User=None,
               ContractVersion=-1,
               PrivateVersion=-1,
               DVH=None):
        """ Reject the deal identified by DealId, ContractVersion and PrivateVersion or DVH. """

        if not DVH:
            DVH = self._deal_get_version_handle(DealId, ContractVersion, PrivateVersion)

        return self._call_api_function('DealReject', ExpectedResult, args=[DVH, Message])

    @logged()
    def Pull(self,
             DealId,
             ExpectedResult=None,
             User=None,
             ContractVersion=-1,
             PrivateVersion=-1,
             DVH=None):
        """ Pull the deal identified by DealId, ContractVersion and PrivateVersion or DVH. """

        if not DVH:
            DVH = self._deal_get_version_handle(DealId, ContractVersion, PrivateVersion)

        return self._call_api_function('DealPull', ExpectedResult, args=[DVH])

    @logged()
    def Transfer(self,
                 DealId,
                 TransferUser,
                 Message='Transfer deal',
                 ExpectedResult=None,
                 User=None,
                 ContractVersion=-1,
                 PrivateVersion=-1,
                 DVH=None):
        """ Transfer the deal identified by DealId, ContractVersion and PrivateVersion or DVH.

            Address the deal to the TransferUser.
        """

        if not DVH:
            DVH = self._deal_get_version_handle(DealId, ContractVersion, PrivateVersion)

        pre_transfer_deal_state = self._call_api_function('DealGetDealState', args=[DVH])

        private_data = mw_xml.get_private_data(self.base_path)

        transfer_user_xml = mw_xml.get_transfer_recipient_xml(self.community.property_of_user(TransferUser,
                                                                                              'LongUserName'))

        return self._call_api_function('DealTransfer',
                                       ExpectedResult,
                                       pre_transfer_deal_state=pre_transfer_deal_state,
                                       args=[DVH, private_data, transfer_user_xml, Message])

    @logged()
    def UniAmend(self,
                 DealId,
                 AddDataString=None,
                 ContractVersion=-1,
                 PrivateVersion=-1,
                 DSUpdateXML=None,
                 ExpectedResult=None,
                 User=None,
                 DVH=None):
        """ Uniamend the deal identified by DealId, ContractVersion and PrivateVersion or DVH.

            Modifications to the deal update XML should be provided in AddDataString.
            Alternatively the XML for the deal update can be supplied in DSUpdateXML.
        """

        if not DVH:
            DVH = self._deal_get_version_handle(DealId, ContractVersion, PrivateVersion)

        if DSUpdateXML is None:
            if AddDataString is None:
                raise Exception('Parameters DSUpdateXML and AddDataString are empty')
            else:
                DSUpdateXML = mw_xml.get_sink_update(self.base_path, AddDataString)

        return self._call_api_function('DealUpdate', ExpectedResult, args=[DVH, DSUpdateXML])

    @logged()
    def Withdraw(self,
                 DealId,
                 ExpectedResult=None,
                 ContractVersion=-1,
                 PrivateVersion=-1,
                 Type=None,
                 User=None,
                 DVH=None,
                 Folder=None):
        """ Withdraw the deal identified by DealId, ContractVersion and PrivateVersion or DVH. """

        if ExpectedResult is None:
            ExpectedResult = '0:'

        user_type = self.community.property_of_user(User, 'UserType')

        api_call = 'DealWithdraw'

        trade_identifier = ''

        if user_type in [mw_entity_type.UT_DEALERAPI, mw_entity_type.UT_MATCHERAPI]:
            if not DVH:
                DVH = self._deal_get_version_handle(DealId, ContractVersion, PrivateVersion)

            trade_identifier = DVH

            if Type == 'NewMatch':
                api_call = 'MatchDelete'

        elif user_type == mw_entity_type.UT_BROKERAPI:
            trade_identifier = DealId

        return self._call_api_function(api_call, ExpectedResult, args=[trade_identifier])

    @logged()
    def CheckDeal(self, DealId, DealData=None, DealDataFile=None, User=None, Check=None):
        """ Check the SWML of the most up to date version of the deal identified by DealID.

            Checks are supplied in DealData which should specify the checks as:
            - Xpath / Value pairs separated by double equals
              e.g. '//tradeId==123456'
            - Items separated by semi-colon
              e.g. '//tradeId==123456;//party[@id='partyA']/partyId==TST001BKLEB1'
        """

        xml = self.GetSWML(DealId=DealId)

        swml = mw_xml.SWXML(xml)

        if DealData is not None:
            result = ''
            for check in DealData.split(';'):
                xpath, value = check.rsplit('==', 1)

                result += '{xpath}=={value};'.format(xpath=swml.add_namespace_to_xpath(xpath, 'fpml'), value=value)

            result = result[:-1]

            self.log.info('Converted check from {check1} to {check2}'.format(check1=DealData, check2=result))

            swml.check_xml(result)

        if DealDataFile is not None:
            result = ''
            data_check = utils.read_file_contents(utils.path_join(self.base_path, 'TradeData', DealDataFile))
            data_check = data_check.replace(";","")

            self.log.info('AddDataFile: {data}'.format(data=data_check))

            for check in data_check.split('\n'):
                xpath, value = check.rsplit('=', 1)

                result += '{xpath}=={value};'.format(xpath=swml.add_namespace_to_xpath(xpath, 'fpml'), value=value)

            result = result[:-1]

            self.log.info('Converted check from {check1} to {check2}'.format(check1=DealData, check2=result))

            swml.check_xml(result)

    @logged()
    def ReturnRequiredMessage(self, MessageCode, User=None):
        """ Return the API error message described by MessageCode in a process sheet. """

        messages = {'actionsuccess': self.parameters.get_parameter('APICODE0'),
                    'action not enabled': self.parameters.get_parameter('APICODE-719'),
                    'action not present': self.parameters.get_parameter('APICODE-719'),
                    'dvh not latest': self.parameters.get_parameter('APICODE-662'),
                    'permission_error': self.parameters.get_parameter('APICODE-570'),
                    'permission_error_accessnobook': self.parameters.get_parameter('APICODE-570'),
                    'permission_error_nobook': self.parameters.get_parameter('APICODE-570'),
                    'somethingwrong_allocnotlperc': self.parameters.get_parameter('APICODE-579'),
                    'swml_version_incorrect': self.parameters.get_parameter('APICODE-102'),
                    'xml_version_notsupported': self.parameters.get_parameter('APICODE-665'),
                    'unknown_sideid': self.parameters.get_parameter('APICODE-120'),
                    'somethingwrong': self.parameters.get_parameter('APICODE-579'),
                    'error80': self.parameters.get_parameter('APICODE-80')}

        if MessageCode.lower() in messages:
            return messages[MessageCode.lower()]
        else:
            return MessageCode

    @logged()
    def CheckBlotterData(self,
                         Search,
                         Check,
                         ExpectedResult=None,
                         ExpectedPopupText=None,
                         ContractVersion=-1,
                         PrivateVersion=-1,
                         User=None,
                         DVH=None):
        """ Check data for the deal identified by Search. They are written so as to be compatible with GUI tests.

            Search must only contain a Trade ID check and nothing else.
            e.g. Trade ID|is|123456

            Checks are supplied in Check which should specify the checks as:
            - Xpath / Value pairs separated by double equals
              e.g. '//tradeId==123456'
            - Items separated by semi-colon
              e.g. '//tradeId==123456;//party[@id='partyA']/partyId==TST001BKLEB1'
        """

        if not utils.get_field(Search, '|', 0) == 'Trade ID':
            raise Exception('API CheckBlotterData should use a Trade ID search term')

        deal_id = utils.get_field(Search, '|', 2)

        if not DVH:
            DVH = self._deal_get_version_handle(deal_id, ContractVersion, PrivateVersion)

        checks = mw_xml.convert_blotter_name_to_deal_info_xpath(Check)

        deal_info_checks = ''
        swml_checks = ''
        for check in checks.split(';'):
            if 'DealStateInfo' in check:
                deal_info_checks = utils.merge_string(deal_info_checks, check, ';')
            else:
                swml_checks = utils.merge_string(swml_checks, check, ';')

        if deal_info_checks != '':
            xml = self._deal_get_info(DVH)

            msxml.XML(xml).check_xml(deal_info_checks)

        if swml_checks != '':
            xml = self.GetSWML(DVH=DVH)

            mw_xml.SWXML(xml).check_xml(swml_checks)

    @logged()
    def Cancel(self,
               Recipient,
               DealId,
               AddDataString=None,
               ContractVersion=-1,
               PrivateVersion=-1,
               ExpectedResult=None,
               Message='Cancel deal',
               User=None,
               DVH=None,
               BookedInError=None,
               CancellationXMLFile=None):
        """ Cancel the deal identified by DealId, ContractVersion and PrivateVersion or DVH. """

        if not DVH:
            DVH = self._deal_get_version_handle(DealId, ContractVersion, PrivateVersion)

        if AddDataString:
            raise NotImplementedError

        private_data = mw_xml.get_private_data(self.base_path)

        if CancellationXMLFile:
            cancellation_file = utils.path_join(self.base_path, 'TradeData', CancellationXMLFile)
            cancellation_xml = utils.read_file_contents(cancellation_file)
        else:
            cancellation_xml = mw_xml.get_cancellation_xml(
                product_short_code = self.parameters.get_parameter('ProductCode'),
                booked_in_error=BookedInError)

        recipient_xml = self._get_recipient_xml(Recipient)

        dvh =  self._call_api_function('SubmitCancellation',
                                       ExpectedResult,
                                       args=[DVH,
                                             cancellation_xml,
                                             private_data,
                                             recipient_xml,
                                             Message])

        
        #Check if the Product is EIS or ESS
		
        if self.parameters.get_parameter('Product')=='EqShSwap' or self.parameters.get_parameter('Product')=='EqInSwap':
	 
			deal_id = self._get_deal_id_from_dvh(dvh)
			self.log.info('New deal id is {deal_id}'.format(deal_id=deal_id))
			return deal_id

        else:
            return dvh

    @logged()
    def GetBrokerIDFromDealID(self, DealId, User=None):
        """ Returns the broker ID of the deal identified by DealId. """
        return self.session.GetBrokerIDfromSwapsWireID(long(DealId))

    @logged()
    def BiAmend(self,
                ToUser,
                DealId,
                AddDataString=None,
                AddDataFile=None,
                IgnoreReaddress=None,
                AmendmentType='Amendment',
                Message='BiAmend deal',
                ContractVersion=-1,
                PrivateVersion=-1,
                NovationInfoRemove='False',
                SWDML=None,
                ExpectedResult=None,
                MatchingValFiles=None,
                User=None,
                DVH=None,
                PrivateDataXML=None,
                PositionChangeXML=None,
                ReportingXML=None,
                IndepAmXML=None):
        """ BiAmend the deal identified by DealId, ContractVersion and PrivateVersion or DVH.

            Address the amendment to ToUser.
            Provide modifications to the deal in AddDataString and AddDataFile.
        """
        return self._submit_post_trade_event(deal_id=DealId,
                                             to_user=ToUser,
                                             contract_version=ContractVersion,
                                             private_version=PrivateVersion,
                                             swdml=SWDML,
                                             add_data_string=AddDataString,
                                             add_data_file=AddDataFile,
                                             ignore_readdress=IgnoreReaddress,
                                             amendment_type=AmendmentType,
                                             matching_data=MatchingValFiles,
                                             message=Message,
                                             remove_novation=NovationInfoRemove,
                                             expected_result=ExpectedResult,
                                             dvh=DVH,
                                             private_data_xml=PrivateDataXML,
                                             position_change_xml=PositionChangeXML,
                                             reporting_xml=ReportingXML,
                                             indep_am_xml=IndepAmXML)
                                             
    @logged()
    def BiAmendt(self,
                ToUser,
                DealId,
                AddDataString=None,
                AddDataFile=None,
                IgnoreReaddress=None,
                AmendmentType='None',
                Message='None',
                ContractVersion=-1,
                PrivateVersion=-1,
                NovationInfoRemove='False',
                SWDML=None,
                ExpectedResult=None,
                MatchingValFiles=None,
                User=None,
                DVH=None,
                PrivateDataXML=None,
                PositionChangeXML=None,
                ReportingXML=None,
                IndepAmXML=None):
        """ BiAmend the deal identified by DealId, ContractVersion and PrivateVersion or DVH.

            Address the amendment to ToUser.
            Provide modifications to the deal in AddDataString and AddDataFile.
        """
        return self._submit_post_trade_event(deal_id=DealId,
                                             to_user=ToUser,
                                             contract_version=ContractVersion,
                                             private_version=PrivateVersion,
                                             swdml=SWDML,
                                             add_data_string=AddDataString,
                                             add_data_file=AddDataFile,
                                             ignore_readdress=IgnoreReaddress,
                                             amendment_type=AmendmentType,
                                             matching_data=MatchingValFiles,
                                             message=Message,
                                             remove_novation=NovationInfoRemove,
                                             expected_result=ExpectedResult,
                                             dvh=DVH,
                                             private_data_xml=PrivateDataXML,
                                             position_change_xml=PositionChangeXML,
                                             reporting_xml=ReportingXML,
                                             indep_am_xml=IndepAmXML)                                             

    @logged()
    def KnockOut(self,
                User,
                ToUser,
                DealId,
                KnockOutXML,
                AddDataString=None,
                AddDataFile=None,
                AmendmentType='KnockOut',
                Message='KnockOut deal',
                ContractVersion=-1,
                PrivateVersion=-1):
        """ BiAmend the deal identified by DealId, ContractVersion and PrivateVersion or DVH.

            Address the amendment to ToUser.
            Provide modifications to the deal in AddDataString and AddDataFile.
        """
        return self._submit_post_trade_event(deal_id=DealId,
                                             to_user=ToUser,
                                             knock_out_xml=KnockOutXML,
                                             contract_version=ContractVersion,
                                             private_version=PrivateVersion,
                                             add_data_string=AddDataString,
                                             add_data_file=AddDataFile,
                                             amendment_type=AmendmentType)


    @logged()
    def UpdateClearing(self,
                       User,
                       DealId,
                       UpdateClearingAction,
                       AddClearingtext,
                       ClearSenderLE=None,
                       ClearReceiverLE=None,
                       DVH=None,
                       ContractVersion=-1,
                       PrivateVersion=-1,
                       PackageChildIds=None):
        """ Update Clearing status of the deal as per the updateclearingaction specified """
        for deal_id in DealId.split(';'):
            if DVH is None:
                DVH = self._deal_get_version_handle(deal_id, ContractVersion, PrivateVersion)

            if UpdateClearingAction in ('AcceptClear', 'AcceptClear_DF', 'AcceptClear_UTI',
                                        'RejectClear', 'AcceptClear_ProductID', 'AcceptClear_USI'):
                input_xml = self._compose_ccscml(UpdateClearingAction, deal_id,
                                                 AddClearingtext, ClearSenderLE, ClearReceiverLE)
                return self._call_api_function('DealUpdate', args=[DVH, input_xml])

                deal_list_xml = '<?xml version="1.0"?><deals><dvh>{DVH}</dvh></deals>'.format(DVH=DVH)
                return_value_xml = self._call_api_function('DealAllowDeClearingEx',
                                                           args=[deal_list_xml])
                return_value_xml = msxml.XML(return_value_xml)
                result_value = return_value_xml.get_values('//result/returnText')
                return utils.assertEqual(result_value[0], 'SWERR_Success',
                                         msg='Not able to declear successfully')

            elif UpdateClearingAction == 'AcceptClear_Package' or 'AcceptClear_Package':
                input_xml = self._compose_ccscml(UpdateClearingAction, deal_id,
                                                 AddClearingtext, ClearSenderLE, ClearReceiverLE, package_childIds=PackageChildIds)
                return self._call_api_function('DealUpdate', args=[DVH, input_xml])

    @logged()
    def SubmitNettingTermination(self,
                                 User,
                                 ClearingDealId,
                                 PartyLE,
                                 ClearingHouseLE,
                                 NettingBatchID):

        """ Submit netting instructions for Terminations to the database """
        return self._compose_netting_termination(ClearingDealId, PartyLE, ClearingHouseLE,NettingBatchID)

    @logged()
    def SubmitNettingNewPosition(self, User):

        """ Submit netting instructions for New Position to the database """

        nettingxml = mw_xml.SWXML(self.parameters.get_parameter('DealData'))
        self.log.debug(nettingxml)
        self.permission_db.add_netting_instructions(nettingxml.print_xml())

    @logged()
    def CheckNettingQueueError(self,
                               User,
                               ClearingDealId,
                               ErrorText):

        """ Submit netting instructions for Terminations to the database """
        return self._check_netting_queue_Error(ClearingDealId, ErrorText)

    @logged()
    def SubmitUniversalNettingInstruction(self,
                                          User,
                                          ClearingHouseLE,
                                          UserLE,
                                          NettingAction,
                                          ClearingHouseTradeId = None,
                                          MarkitWireTradeId = None,
                                          AddDataString = None,
                                          TerminationInstruction = None):
        """Call the Function SubmitNettingInstruction from rapid and perform
           either Netting New position or Netting Termination"""

        nettinginstruction = self._compose_universal_netting_xml(ClearingHouseLE, UserLE, NettingAction,
                                                                 ClearingHouseTradeId,
                                                                 MarkitWireTradeId,
                                                                 TerminationInstruction)

        if AddDataString:
            self._apply_add_data_to_xml(nettinginstruction, AddDataString)

        nettinginstruction.remove_attribute('//fpml:NettingInstruction', 'version')
        self.log.debug(nettinginstruction.print_xml())
        return self._call_api_function('SubmitNettingInstruction', args=[nettinginstruction.print_xml()])

    @logged()
    def Exercise(self,
                 DealId,
                 ToUser,
                 AmendmentType=None,
                 Message='Exercise deal',
                 ContractVersion=-1,
                 PrivateVersion=-1,
                 SWDML=None,
                 User=None,
                 DVH=None,
                 ExerciseNumberOfOptions=None):
        """ Exercise the deal identified by DealId, ContractVersion and PrivateVersion or DVH. """
        return self._submit_post_trade_event(deal_id=DealId,
                                             to_user=ToUser,
                                             amendment_type=AmendmentType,
                                             message=Message,
                                             contract_version=ContractVersion,
                                             private_version=PrivateVersion,
                                             swdml=SWDML,
                                             dvh=DVH,
                                             exercise_number_of_options=ExerciseNumberOfOptions)

    @logged()
    def GetMySide(self, DealId, ContractVersion=-1, User=None):
        """ DealGetMySide of the deal identified by DealId and ContractVersion. """
        my_side = self._call_api_function('DealGetMySide', args=[long(DealId), int(ContractVersion)])

        self.log.info('My side: {s}'.format(s=my_side))

        return my_side

    @logged()
    def GetSWDML(self, User=None, DealId=None, DVH=None, ContractVersion=-1, PrivateVersion=-1, Side=-1, side=-1,
                 ExpectedResult=None, SWDMLVersion='9999.0'):
        """ Get the SWDML of the deal identified by DealId, ContractVersion, PrivateVersion and Side or the DVH. """
        if side != -1:
            Side = side

        return self._get_swxml(api_call='DealGetSWDML',
                               deal_id=DealId,
                               dvh=DVH,
                               expected_result=ExpectedResult,
                               contract_version=ContractVersion,
                               private_version=PrivateVersion,
                               side=Side,
                               swml_version=SWDMLVersion)

    @logged()
    def GetSWML(self, User=None, DealId=None, DVH=None, ContractVersion=-1, SWMLVersion='9999.0', ExpectedResult=None, PrivateVersion=-1, ExpectedSWMLVersion = None):
        """ Get the SWDML of the deal identified by DealId and ContractVersion or the DVH. """

        return self._get_swxml(api_call='DealGetSWML', deal_id=DealId, dvh=DVH, contract_version=ContractVersion,
                               swml_version=SWMLVersion, expected_result=ExpectedResult, private_version=PrivateVersion, expected_swml_version=ExpectedSWMLVersion)


    @logged()
    def CheckNotification(self,
                          Check,
                          ExpectedResult=None,
                          SkipDVH='False',
                          NotificationExpectedResult=None,
                          CheckMatchInfoXML=None,
                          Skipdvh='False',
                          User=None,
                          ReturnField=None):
        """ Check the notification identified using Check.

            CheckMatchInfoXML is a file containing Xpath / Value pairs used to check the contents of
            the matching info XML supplied in the notification.
        """

        if self.parameters.get_parameter('TestNotifications') != '1':
            self.log.info('Test notifications is disabled so exiting CheckNotification')
            return

        if not ExpectedResult:
            ExpectedResult = self.parameters.get_parameter('APICODE0')

        if Skipdvh and not SkipDVH:
            SkipDVH = Skipdvh

        if NotificationExpectedResult:
            ExpectedResult = NotificationExpectedResult

        if CheckMatchInfoXML:
            if '\\' in CheckMatchInfoXML[:1]:
                CheckMatchInfoXML = CheckMatchInfoXML[1:]
            CheckMatchInfoXML = utils.path_join(self.base_path, 'TradeData', CheckMatchInfoXML)
            CheckMatchInfoXML = self.support._parse_deal_data(deal_data_file=CheckMatchInfoXML)

        notification_ = self._check_notification(Check, ExpectedResult, SkipDVH, match_info_checks=CheckMatchInfoXML)
        if notification_ and ReturnField and ReturnField in notification_:
            return notification_[ReturnField]
        return notification_


    @logged()
    def CloseDeal(self, DealId, User=None, ContractVersion=-1, PrivateVersion=-1, DVH=None, ExpectedResult=None):
        """
        Performs DealAcknowledge for a rejected or withdrawn trade
        """
        user_type = self.community.property_of_user(User, 'UserType')

        if user_type != mw_entity_type.UT_DEALERAPI:
            self.log.info('No action for user of type {t}'.format(t=user_type))
            return

        if DVH is None:
            DVH = self._deal_get_version_handle(DealId, ContractVersion, PrivateVersion)

        return self._call_api_function('DealAcknowledge',
                                       ExpectedResult,
                                       args=[DVH])

    @logged()
    def BuildAllocationDetails(self, MasterFile, AllocationType, DealId, User=None):
        """ Build allocation XML for the deal identified by DealID.

            Only Import allocation is allowed for an API user.
            MasterFile contains instructions for how to allocate the trade to legal entities.
        """

        if AllocationType.upper() != 'IMPORT':
            raise Exception('allocation_type not supported: {a}'.format(a=AllocationType))

        master_file = utils.path_join(self.base_path, 'SupportFiles', MasterFile)

        allocation_data = utils.read_file_contents(master_file)

        allocation_data = self._replace_le(allocation_data)

        if DealId == '':
            swdml = self.parameters.get_parameter('DealData')
        else:
            swdml = self.GetSWDML(DealId=DealId)

            swdml = mw_xml.SWXML(swdml)

            swdml.remove_novation()

        return self._get_allocation_xml(allocation_data, swdml)

    @logged()
    def GetNewNovatedDealId(self, DealId, User=None):
        """ Get the new novated deal ID of the deal identified by DealId.

            To do this get the SWDML of the trade and extra the novated deal ID from it.
        """

        swdml = self.GetSWDML(DealId=DealId)

        new_novated_deal_id = mw_xml.SWXML(swdml).get_value(
            '//fpml:trade/fpml:tradeHeader/fpml:partyTradeIdentifier[1]/fpml:tradeId')

        self.log.info('New novated deal id = ' + new_novated_deal_id)

        return new_novated_deal_id

    @logged()
    def ReInitialiseUserMappings(self, User=None):
        self.log.info("ReInitialiseUserMappings is not required - it's handled by ExternalCommunitySetup now")

    @logged()
    def GenerateMatchingVal(self,
                            User=None,
                            MatchingDataFile=None,
                            MatchingDataString=None,
                            InputDataFile=None,
                            ReturnType='File'):
        """ Generate matching data based upon the MatchingDataFile or MatchingDataString. """

        master_matching_filename = self._get_matching_values_filename()

        master_matching_values = self._load_matching_file(master_matching_filename)

        if MatchingDataFile:
            if '\\' in MatchingDataFile[:1]:
                MatchingDataFile = MatchingDataFile[1:]
            else:
                MatchingDataFile = utils.path_join(self.base_path, 'TradeData', MatchingDataFile)

        matching_data = self._read_matching_data(MatchingDataFile, MatchingDataString)

        # The matching data could look like
        # //swEquitySwapTermination/swSharePrice/amount=VAL4 for a check string
        # SetNode,//underlyer/singleUnderlyer/openUnits,VAL3 for a modification string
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
                except (TypeError,NameError):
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
    def SetCapability(self, Capability, Enable, User=None):
        """ SetCapability for the user. """
        self.session.SetCapability(Capability, int(Enable))

    @logged()
    def Wrapper_CheckERD(self, User=None, DealId=None):
        self.GetSWML(User, DealId)

    @logged()
    def Wrapper_GetERDBaseline(self, User=None, DealId=None):
        self.GetSWML(User, DealId)

    @logged()
    def CheckXMLElement(self, XML=None, DealId=None, DealData=None, DealDataFile=None, Delimiter=None, User=None):
        """ Check XML provided against the checks in DealData and DealDataFile. """
        deal_data = self.support._parse_deal_data(DealData, DealDataFile)

        xml = msxml.XML(XML)

        xml.check_xml(deal_data)

    @logged()
    def CheckSWMLElement(self, DealId, DealData=None, DealDataFile=None, ContractVersion=-1, User=None,
                         SWMLVersion='9999.0', SWMLFile='GetSWML'):
        """ Load SWML of DealId and check it against the checks in DealData and DealDataFile. """
        if SWMLFile == 'GetSWML':
            swml = self.GetSWML(DealId=DealId, ContractVersion=ContractVersion, SWMLVersion=SWMLVersion)
            swml = mw_xml.SWXML(swml)
        else:
            utils.assertFileExists(SWMLFile)
            swml = mw_xml.SWXML(SWMLFile)

        deal_data = self.support._parse_deal_data(DealData, DealDataFile)

        if SWMLFile == 'GetSWML':
            swml.check_xml(deal_data, 'swml')
        else:
            swml.check_xml(deal_data)

    @logged()
    def GetDealDataFromGlobal(self, User, DlCheckData, SWDML=None):

        """" Finds the deal data for the fields passed and constructs the string in the formate field==value,this can then be used to call the CheckDeal function being Tab|Field|Type=Value;Tab|Field|Type=Value;"""

        if SWDML is not None:
            swdml = mw_xml.SWXML(SWDML)

        checkstring = DlCheckData[:-1]

        result = ""

        for check in checkstring.split(";"):
            value = swdml.get_value(swdml.add_namespace_to_xpath(check, 'fpml'))
            result = result+check+"=="+value+";"

        result = result[:-1]

        return result

    @logged()
    def CheckSWDMLElement(self, DealId, DealData=None, DealDataFile=None, User=None, Delimiter=None,
                          SWDMLVersion='9999.0'):
        """ Load SWDML of DealId and check it against the checks in DealData and DealDataFile. """

        swdml = self.GetSWDML(DealId=DealId, SWDMLVersion=SWDMLVersion)

        swdml = mw_xml.SWXML(swdml)

        deal_data = self.support._parse_deal_data(DealData, DealDataFile)

        swdml.check_xml(deal_data)

    @logged()
    def MatchingAmendment(self,
                          DealId,
                          MatchingValFiles=None,
                          ContractVersion=-1,
                          PrivateVersion=-1,
                          Side=-1,
                          PositionChangeType=None,
                          AddDataString=None,
                          User=None,
                          DVH=None,
                          SWDML=None):
        """ Call MatchUpdate to updated a deal and modify the XML using the passed parameters. """
        if not DVH:
            DVH = self._deal_get_version_handle(DealId, ContractVersion, PrivateVersion)

        private_data = mw_xml.get_private_data(self.base_path)

        private_data = msxml.XML(private_data)

        self._apply_multiple_add_data_files_to_xml(private_data, MatchingValFiles)

        swdml = self.GetSWDML(DealId=DealId, ContractVersion=ContractVersion, PrivateVersion=PrivateVersion, Side=Side)
        swdml = mw_xml.SWXML(swdml)

        if SWDML:
            swdml = mw_xml.SWXML(SWDML)
        if PositionChangeType:
            match_xml = self._get_match_position_change_xml(swdml, PositionChangeType.strip(' '), dvh= DVH)

            match_xml = mw_xml.PositionChangeXML(match_xml)
        else:
            self._readdress_for_ceqc(User, swdml)

            self._apply_multiple_add_data_files_to_xml(swdml, MatchingValFiles)

            if AddDataString:
                self._readdress_swxml(swdml, AddDataString)
                swdml = self._apply_add_data_to_xml(swdml, AddDataString)

            match_xml = swdml

        self._apply_multiple_add_data_files_to_xml(match_xml, MatchingValFiles)

        match_xml = match_xml.print_xml()

        self.log.info('MatchUpdate with data: {match_xml}'.format(match_xml=match_xml))

        return self._call_api_function('MatchUpdate', '', args=[DVH,
                                                                match_xml,
                                                                private_data.print_xml(),
                                                                'Match update'])

    @logged()
    def MatchingCompare(self, Select, CompareModeButton, CheckCompareValue=None, ClosestMatch=None, User=None,
                        ContractVersion=None, PrivateVersion=None, ExpectedResult=None, DVH1=None, DVH2=None,
                        SkipExtraFieldCheck=None, **kwargs):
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
        for key in kwargs.keys():
            if key != 'ClosestMatch%':
                raise Exception('Unexpected keyword: {key} {value}'.format(key=key, value=kwargs[key]))

        if 'ClosestMatch%' in kwargs:
            ClosestMatch = kwargs['ClosestMatch%']

        if CompareModeButton == 'CompareClosest':
            self._check_compare_closest(Select, ClosestMatch, ContractVersion, PrivateVersion, ExpectedResult, DVH1)
        elif CompareModeButton == 'Compare':
            self._check_match_compare(Select, CheckCompareValue, ContractVersion, PrivateVersion,
                                      ExpectedResult, DVH1, DVH2)

    @logged()
    def UnmatchedDelete(self,
                        DealId,
                        User=None,
                        ContractVersion=-1,
                        PrivateVersion=-1,
                        DVH=None):
        """ Call MatchDelete against the deal identified by the passed arguments. """

        if not DVH:
            DVH = self._deal_get_version_handle(DealId, ContractVersion, PrivateVersion)

        return self._call_api_function('MatchDelete', '', args=[DVH])

    @logged()
    def UnmatchedPullPush(self,
                          DealId,
                          Action,
                          User=None,
                          ContractVersion=-1,
                          PrivateVersion=-1,
                          DVH=None):
        """ Call MatchPull or MatchPush against the deal identified by the passed arguments. """

        if not DVH:
            DVH = self._deal_get_version_handle(DealId, ContractVersion, PrivateVersion)

        if Action.lower() == 'pull':
            api_call = 'MatchPull'
        elif Action.lower() == 'push':
            api_call = 'MatchPush'
        else:
            raise Exception('Unsupported action: (action}'.format(action=Action))

        return self._call_api_function(api_call, '', args=[DVH])

    @logged()
    def SuggestMatch(self, Select, User=None, CompareModeButton=None):
        """ Call DealSuggestMatch against the deal identified by the Select argument. """

        trade1, trade2 = Select.split(';')

        name, deal_id_one = trade1.split('=')

        assert name == 'Trade ID', 'name is not Trade ID'

        dvh_one = self._deal_get_version_handle(deal_id_one)

        name, deal_id_two = trade2.split('=')

        assert name == 'Trade ID', 'name is not Trade ID'

        dvh_two = self._deal_get_version_handle(deal_id_two)

        self._call_api_function('DealSuggestMatch', '', args=[dvh_one, dvh_two])

    @logged()
    def CreateNewNovationConsentDeal(
            self,
            TransfereeUser,
            RemainingpartyUser,
            PrivateDataFile=None,
            ExpectedResult=None,
            ReportingXML=None,
            User=None):
        """ Create a new novation consent deal. """

        swdml = mw_xml.SWXML(self.parameters.get_parameter('DealData'))

        self._readdress_for_ceqc(User, swdml)

        recipient_xml = '<?xml version="1.0"?>\n<Recipients>\n'

        recipient_1_xml = self._get_recipient_xml(User, 'partyA', False)
        recipient_2_xml = self._get_recipient_xml(TransfereeUser, 'partyB', False)
        recipient_3_xml = self._get_recipient_xml(RemainingpartyUser, 'partyC', False)
        recipient_4_xml = ''

        if swdml.has_node('//fpml:party[@id="partyD"]/fpml:partyId'):
            recipient_4_xml = self._get_recipient_xml('OtherRemainingParty', 'partyD', False)

        recipient_xml += recipient_1_xml + recipient_2_xml + recipient_3_xml + recipient_4_xml + '</Recipients>'

        private_data = mw_xml.get_private_data(self.base_path,
                                               PrivateDataFile,
                                               swOutgoingReAffirmsNovation='True',
                                               swDSMatchComment='OR3 Submits WF fields',
                                               swDSMatchSuperId='OR2 Submits WF fields',
                                               swDSMatchDeskId='OR2 Submits WF fields',
                                               swDSMatchDesignatedPartyId='OR2SUbmitsWFfield',
                                               swDSMatchBrokerName='OR2 Submits WF fields')

        self._apply_multiple_add_data_files_to_xml(swdml, ReportingXML)

        private_data = msxml.XML(private_data)

        self._apply_multiple_add_data_files_to_xml(private_data, ReportingXML)

        dvh = self._call_api_function('SubmitNewBackloadAndNovateDeal', ExpectedResult, args=[swdml.print_xml(),
                                                                                              private_data.print_xml(),
                                                                                              recipient_xml,
                                                                                              'CeqC deal'])
        return self._get_deal_id_from_dvh(dvh)

    @logged()
    def LoadNewDataFile(self, ExternalDataFile=None, DealId=None, ModifyXMLFile=None, User=None, DataString=None):
        """ Load the specifed trade data file and use that as the trade data in the test. """

        if ExternalDataFile:
            self.parameters.add_parameter('DealData', ExternalDataFile)
        elif DealId:
            swdml = self.GetSWDML(DealId=DealId)

            self.parameters.add_parameter('DealData', swdml)

        if ModifyXMLFile:
            swdml = mw_xml.SWXML(self.parameters.get_parameter('DealData'))

            self._apply_add_data_file_to_xml(swdml, ModifyXMLFile)

            self.parameters.add_parameter('DealData', swdml.print_xml())

        if DataString:
            self.parameters.add_parameter('DealData', DataString)

    @logged()
    def DealDispute(self, DealId, DisputeFile=None, DisputeType='Novation', ExpectedResult=None, User=None):
        """ Call DealDisputer on DealId. """

        dvh = self._deal_get_version_handle(DealId)

        if DisputeFile:
            dispute_file = utils.path_join(self.base_path, 'TradeData', DisputeFile)

            dispute_xml = utils.read_file_contents(dispute_file)
        elif DisputeType == 'Novation':
            dispute_xml = '<Dispute><Type>Novation</Type><Message>Novation Dispute from QTP </Message></Dispute>'
        elif DisputeType == 'Fee':
            dispute_xml = '<Dispute><Type>Fee</Type><Message>Fee Dispute from QTP </Message></Dispute>'
        else:
            raise Exception('DisputeFile or DisputeType must be provided')

        dvh = self._call_api_function('DealDispute', ExpectedResult, args=[dvh, dispute_xml])

    @logged()
    def ModifyXMLElements(self, XML, ModifyXMLElementsList, SkipNodeNotFound=False, User=None):
        """ Modify XML with the values specified in ModifyXMLElementsList. """

        swdml = mw_xml.SWXML(XML)
        if (os.path.isfile(utils.path_join(self.base_path, 'TradeData', ModifyXMLElementsList))):
            self._apply_add_data_file_to_xml(swdml, ModifyXMLElementsList)
        else:
            self._apply_add_data_to_xml(ModifyXMLElementsList)
        return swdml.print_xml()

    @logged()
    def GetNewAllocationDealIds(self, DealId, Expected=None, User=None):
        """ Use notifications to build a list of allocations that are children to DealId. """

        check = 'contractState=New-Allocation;newState=35;swAllocatedParentTradeId={deal}'.format(deal=DealId)

        if Expected is None:
            Expected = self.ReturnNumberOfAllocationSplits(DealId)

        allocation_ids = []
        while True:
            notification = self._check_notification(check, suppress_errors=True)

            if not notification:
                break

            if notification['dealId'] not in allocation_ids:
                self.log.info('Found allocation {deal_id}'.format(deal_id=notification['dealId']))

                allocation_ids.append(notification['dealId'])

        assert len(allocation_ids) == int(Expected), 'Expected there to by {n} allocation splits'.format(n=Expected)

        return ';'.join(str(x) for x in allocation_ids)

    @logged()
    def SetUserUseTunnel(self, User=None):
        """ Set the connection string so when it logs in it connects using a tunnelled connection. """

        if self.parameters.get_parameter('APIStyle') == 'Thin API':
            self.log.info('Thin API does not support tunnelling so using standard condition')
            self.connection_string = self.default_connection_string
        else:
            self.log.info('Using tunnel for {user} user'.format(user=User))
            self.connection_string = self.tunnel_connection_string

    @logged()
    def SetUserNoTunnel(self, User=None):
        """ Set the connection string so when it logs in it connects using a standard connection. """

        self.log.info('Not using tunnel for {user} user'.format(user=User))

        self.connection_string = self.default_connection_string

    @logged()
    def DisplayDealTicket(self, DealId=None, User=None):
        self.log.info('No action for API user {u}'.format(u=User))

    @logged()
    def SubmitNewBrokeredDeal(self,
                              ReceiverUser1,
                              ReceiverUser2,
                              TradeSource='Voice',
                              RecipientsLEMapping=None,
                              ClearingBrokerLE=None,
                              AddDataString=None,
                              AddDataFile=None,
                              User=None,
                              TestNotification=None,
                              APILEMapping=None,
                              ExpectedResult=None):
        """ Submit a new brokered deal. """

        broker_deal_id = '{u}'.format(u=uuid.uuid1())

        swbml = mw_xml.SWXML(self.parameters.get_parameter('DealData'))

        utils.assertEqual(swbml.swxml_type(), 'SWBML')
        try:
            swbml.set_value('//fpml:party[@id="broker"]/fpml:partyId', self.community.broker_code_of_user(User))
        except msxml.NodeDoesNotExist :
            self.log.info("As expected do not set the broker code")

        swbml.set_values('//swml:swbBrokerTradeId', broker_deal_id)
        swbml.set_values('//swml:tradeId', broker_deal_id)

        if swbml.has_node('//swml:swbTradeSource'):
            swbml.set_value('//swml:swbTradeSource', TradeSource)

        if RecipientsLEMapping:
            if self.community.user_mappings.alias_exists('BR'):
                le_name = self.community.property_of_legal_entity('BR', 'LEName')

                swbml.set_value('//fpml:party[@id="broker"]/fpml:partyName', le_name)

            recipients = self._get_broker_recipients_xml_from_le_mapping(RecipientsLEMapping)

            self._readdress_clearing_broker(swbml, ClearingBrokerLE)
        else:
            swb_recipient_count = len(swbml.get_nodes('//swml:swbRecipient'))

            for i in range(1, swb_recipient_count + 1):
                swbml.set_attribute('//swml:swbRecipient[{i}]'.format(i=i), 'id', '_{i}'.format(i=i))

            recipients = self._get_broker_recipients_xml_from_receiver_users(ReceiverUser1, ReceiverUser2)

            self._readdress_clearing_broker(swbml, ClearingBrokerLE)

            self._readdress_swxml(swbml,AddDataString)

        self._apply_add_data_to_xml(swbml, AddDataString, AddDataFile)

        self._readdress_clearing_house(swbml, APILEMapping)

        if ExpectedResult is not None:
            return self._call_api_function('SubmitNewBrokeredDealEx', ExpectedResult, args=[recipients,swbml.print_xml()], test_notification=TestNotification)

        else:
            self._call_api_function('SubmitNewBrokeredDealEx', ExpectedResult, args=[recipients, swbml.print_xml()], test_notification=TestNotification)
            deal_info = self._brokered_deal_get_info(broker_deal_id)

            deal_info = msxml.XML(deal_info)

            swapswire_trade_id = deal_info.get_value('//SwapsWireTradeId')

            self.log.info('SwapsWireTradeId = {s}'.format(s=swapswire_trade_id))

            return swapswire_trade_id
            
    @logged()
    def SubmitNewBrokeredDeal_OIS(self,
                              ReceiverUser1,
                              ReceiverUser2,
                              TradeSource='Voice',
                              RecipientsLEMapping=None,
                              ClearingBrokerLE=None,
                              AddDataString=None,
                              AddDataFile=None,
                              User=None,
                              TestNotification=None,
                              APILEMapping=None,
                              ExpectedResult=None):
        """ Submit a new brokered deal. """

        broker_deal_id = '{u}'.format(u=uuid.uuid1())

        swbml = mw_xml.SWXML(self.parameters.get_parameter('DealData'))

        utils.assertEqual(swbml.swxml_type(), 'SWBML')
        try:
            swbml.set_value('//fpml:party[@id="broker"]/fpml:partyId', self.community.broker_code_of_user(User))
        except msxml.NodeDoesNotExist :
            self.log.info("As expected do not set the broker code")

        swbml.set_values('//swml:swbBrokerTradeId', broker_deal_id)
        swbml.set_values('//swml:tradeId', broker_deal_id)

        if swbml.has_node('//swml:swbTradeSource'):
            swbml.set_value('//swml:swbTradeSource', TradeSource)

        if RecipientsLEMapping:
            if self.community.user_mappings.alias_exists('BR'):
                le_name = self.community.property_of_legal_entity('BR', 'LEName')

                swbml.set_value('//fpml:party[@id="broker"]/fpml:partyName', le_name)

            recipients = self._get_broker_recipients_xml_from_le_mapping(RecipientsLEMapping)

            self._readdress_clearing_broker(swbml, ClearingBrokerLE)
        else:
            swb_recipient_count = len(swbml.get_nodes('//swml:swbRecipient'))

            for i in range(1, swb_recipient_count + 1):
                swbml.set_attribute('//swml:swbRecipient[{i}]'.format(i=i), 'id', '_{i}'.format(i=i))

            recipients = self._get_broker_recipients_xml_from_receiver_users(ReceiverUser1, ReceiverUser2)

            self._readdress_clearing_broker(swbml, ClearingBrokerLE)

            self._readdress_swxml(swbml,AddDataString)

        self._apply_add_data_to_xml(swbml, AddDataString, AddDataFile)

        self._readdress_clearing_house(swbml, APILEMapping)

        if ExpectedResult is not None:
            return self._call_api_function_ois('SubmitNewBrokeredDealEx', ExpectedResult, args=[recipients,swbml.print_xml()])

        else:
            self._call_api_function_ois('SubmitNewBrokeredDealEx', ExpectedResult, args=[recipients, swbml.print_xml()])
            deal_info = self._brokered_deal_get_info(broker_deal_id)

            deal_info = msxml.XML(deal_info)

            swapswire_trade_id = deal_info.get_value('//SwapsWireTradeId')

            self.log.info('SwapsWireTradeId = {s}'.format(s=swapswire_trade_id))

            return swapswire_trade_id            

    @logged()
    def ResubmitNewBrokeredDeal(self,
                                User,
                                DealId,
                                ReceiverUser1,
                                ReceiverUser2,
                                ResubmitXML,
                                AddDataString=None,
                                TradeSource='Voice',
                                ExpectedResult=None):
        """
        Resubmit a broker deal via the API
        """
        broker_deal_id = DealId
        if ResubmitXML == 'gPF_odRuntimeParams.Item("ResubmitXML")':
            if self.parameters.parameter_exists('ResubmitXML'):
                ResubmitXML = self.parameters.get_parameter('ResubmitXML')
            else:
                ResubmitXML = self.parameters.get_parameter('DealData')

        swbml = mw_xml.SWXML(ResubmitXML)
        utils.assertEqual(swbml.swxml_type(), 'SWBML')

        swbml.set_value('//fpml:party[@id="broker"]/fpml:partyId', self.community.broker_code_of_user(User))
        swbml.set_values('//swml:swbBrokerTradeId', broker_deal_id)
        swbml.set_values('//swml:tradeId', broker_deal_id)

        if swbml.has_node('//swml:swbTradeSource'):
            swbml.set_value('//swml:swbTradeSource', TradeSource)

        swb_recipient_count = len(swbml.get_nodes('//swml:swbRecipient'))

        for i in range(1, swb_recipient_count + 1):
            swbml.set_attribute('//swml:swbRecipient[{i}]'.format(i=i), 'id', '_{i}'.format(i=i))

        recipients = self._get_broker_recipients_xml_from_receiver_users(ReceiverUser1, ReceiverUser2)

        self._readdress_swxml(swbml, add_data_string=AddDataString)

        self._apply_add_data_to_xml(swbml, AddDataString)

        dvh = self._call_api_function('ReSubmitNewBrokeredDealEx', expected_result=ExpectedResult,
                                      args=[recipients, swbml.print_xml()])

        return dvh

    @logged()
    def ReturnNumberOfAllocationSplits(self, DealId, User=None):
        """ Calculate allocation splits based on number of allocation nodes in the deal's SWML. """

        swxml = mw_xml.SWXML(self.parameters.get_parameter('DealData'))

        if swxml.swxml_type() == 'SWBML':
            return len(swxml.get_nodes('//swml:swbAllocation'))
        elif swxml.swxml_type() == 'SWDML':
            return len(swxml.get_nodes('//swml:swAllocation'))
        else:
            raise Exception('Unsupported swxml type: {s}'.format(s=swxml.swxml_type()))

    @logged()
    def Accept(self, DealId, DVH=None, ExpectedResult=None, User=None):
        """ Accept the deal. """

        if DVH is None:
            DVH = self._deal_get_version_handle(DealId)

        private_data = mw_xml.get_private_data(self.base_path)

        return self._call_api_function('DealAccept', ExpectedResult, args=[DVH, private_data])

    @logged()
    def GetNewAllocationDealIdForLE(self, DealId, LEName, User=None):
        """ Get deal ids which belong to LEName. """

        result = []
        for deal_id in DealId.split(';'):
            swml = self.GetSWML(DealId=deal_id)
            swml = mw_xml.SWXML(swml)

            for actual_le_name in swml.get_values('//fpml:party/fpml:partyName'):
                if LEName == actual_le_name and deal_id not in result:
                    result.append(deal_id)

        return ';'.join(result)

    @logged()
    def SubmitPBAmendment(self,
                          User,
                          ReceiverUser,
                          PrimeBrokerUser,
                          DealId,
                          RecipientsXML=None,
                          MessageText='SubmitPBAmendment',
                          PrimeBrokerLE='PrimeBrokerLE',
                          SWDML=None
                          ):
        """ Submit a new SubmitPBAmendment deal. """

        old_dvh = self._deal_get_version_handle(DealId)

        if not SWDML:
            SWDML = self.GetSWDML(DealId=DealId)
        swdml = mw_xml.SWXML(SWDML)

        swdml.add_pb_amendment_to_swdml()

        self._add_party_for_le(swdml, 'partyC', PrimeBrokerLE)

        if RecipientsXML is None:
            RecipientsXML = '<?xml version="1.0"?>\n<Recipients>\n{r1}{r2}{r3}</Recipients>'.format(
                r1=self._get_recipient_xml(User, 'partyA', False),
                r2=self._get_recipient_xml(ReceiverUser, 'partyB', False),
                r3=self._get_recipient_xml(PrimeBrokerUser, 'partyC', False))

        private_data_xml = mw_xml.get_private_data(self.base_path)

        return self._call_api_function('SubmitPrimeBrokerAmendment', args=[old_dvh,
                                                                           swdml.print_xml(),
                                                                           private_data_xml,
                                                                           RecipientsXML,
                                                                           MessageText])

    @logged()
    def TerminateDeal(self, DealId, ExpectedResult=None, User=None):
        """ Terminate the deal. """

        return self._call_api_function('DealTerminate', ExpectedResult, args=[DealId])

    @logged()
    def AcceptAffirm(self, DealId, DVH=None, PrivateDataFile=None, User=None, TestNotification=None):
        """ AcceptAffirm the deal. """

        if DVH is None:
            DVH = self._deal_get_version_handle(DealId)

        private_data = mw_xml.get_private_data(self.base_path, PrivateDataFile)

        return self._call_api_function('DealAcceptAffirm', args=[DVH, private_data], test_notification=TestNotification)

    @logged()
    def CreateNewPBDeal(self, User, ReceiverUser, PrimeBrokerUser, RecipientsXML=None, AddDataString=None,
                        AddDataFile=None,
                        Message='PB DEAL',
                        ExpectedResult=None):

        """ Create new prime broker deal and return deal id """

        swdml = mw_xml.SWXML(self.parameters.get_parameter('DealData'))

        utils.assertEqual(swdml.swxml_type(), 'SWDML')

        self._readdress_pb_xml(swdml, AddDataString)

        self._apply_add_data_to_xml(swdml, AddDataString, AddDataFile)

        if RecipientsXML is None:
            RecipientsXML = self._get_pb_recipients_xml(User, ReceiverUser, PrimeBrokerUser)

        private_data_xml = mw_xml.get_private_data(self.base_path)

        dvh = self._call_api_function('SubmitNewPrimeBrokerDeal', args=[swdml.print_xml(),
                                                                        private_data_xml,
                                                                        RecipientsXML,
                                                                        Message])

        return self._get_deal_id_from_dvh(dvh)

    @logged()
    def RetrieveChildID(self, User, DealId, Check, Search=None, Return=None):
        """Get PB child id using deal sink query"""

        le = utils.name_value_pair_to_dictionary(Check, ';', '=')
        utils.assertKeyExists(le, 'Counterparty L/E', "please provide Counterparty L/E in Check parameter")
        cpty_le = le['Counterparty L/E']

        ds_query_xml = """<SinkQuery><ContractState>New-PrimeBrokered</ContractState><ExtendedInfo>1</ExtendedInfo>
                          <activityType>All</activityType><swPrivateData></swPrivateData></SinkQuery>"""

        ds_result_xml = self._call_api_function('QueryDeals', args=[ds_query_xml])

        #Select Trade ID WHERE PrimebokerID=DealID And 'Counterparty L/E=cpty_le
        xpath = """//tradeId[../swTemplatedField[@id='Prime Broker ID'][text()='{pbdealid}'] and
                ../swTemplatedField[@id='Counterparty L/E'][text()='{le}']]""".format(le=cpty_le, pbdealid=DealId)

        dsxml = msxml.XML(ds_result_xml)

        return dsxml.get_value(xpath)

    @logged()
    def Latest(self, DealId=None, User=None):
        self.log.info('No action for API user {u}'.format(u=User))

    @logged()
    def GetStaticData(self, dataCategory, dataType, User=None):
        """ Call the GetStaticData api function. """

        return self._call_api_function('GetStaticData', args=[dataCategory, dataType])

    @logged()
    def GetParticipantInfo(self, Query, Users=None, Books=None, BICs=None, User=None,
                           Version='CURRENT', ExpectedError=None, **kwargs):
        """ call get static data api function and return result as xml. """

        input_xml = self._construct_participant_info_query_xml(Query, Users, Books, BICs, Version, **kwargs)

        result = self.GetStaticData(dataCategory='PARTICIPANTINFO', dataType=input_xml)

        output_xml = self.logger.instance.get_xml_filename('GetStaticData')
        with open(output_xml, 'wt') as f:
            f.write(result)

        result = msxml.XML(result)

        if self._latest_sdapi_query(Query):
            actual_errors = result.get_values('//sdapi_errorDescription')
        else:
            actual_errors = result.get_values('//Error')

        if ExpectedError:
            text = ('The expected error was not found in the result.\n'
                    'Submitted Query:\n{q}\n'
                    'Result:\n{r}\n'
                    'The following errors were expected but not in the result:\n{e}'.format(q=input_xml,
                                                                                            r=result.print_xml(),
                                                                                            e=ExpectedError))

            utils.assertInList(ExpectedError, actual_errors, text)

        # Remove the expected errors from the list of errors
        unexpected_errors = [x for x in actual_errors if x != ExpectedError]

        text = ('Unexpected errors were found in the result.\n'
                'Submitted Query:\n{q}\n'
                'Result:\n{r}\n'
                'The following errors were not expected:\n{e}'.format(q=input_xml,
                                                                      r=result.print_xml(),
                                                                      e='\n'.join(unexpected_errors)))

        utils.assertEqual(0, len(unexpected_errors), text)

        return output_xml

    @logged()
    def RevokePermission(self, User, Permission):
        """ Revoke the specified permission. """

        with mw_permissions.MWPermissions(self.parameters.get_parameter('Database')) as db:
            short_user_name = self.community.property_of_user(User, 'ShortUserName')

            db.RevokePermissions(short_user_name, Permission)

    @logged()
    def GetSearchResults(self, Search=None, Return=None, User=None):
        self.log.info('No action for API user {u}'.format(u=User))

    @logged()
    def CheckStaticDataXML(self, XML, Item, Values, CheckAllValues='False', User=None):
        """Check each value returned by the xpath are available in Values list
        Xpath are retrieved from the xpath mapping file using Item parameter

        e.g Item=User_Books
        Values =Book1;Book2

        """
        xpath = self._get_static_data_xpath(Item)

        xml = msxml.XML(XML)

        if not xml.has_node(xpath):
            utils.assertEqual("<<XPATH_NOT_FOUND>>", Values)
        else:
            xml.check_xml_values(xpath, Values, CheckAllValues)

    @logged()
    def GetStaticDataXMLValue(self, XML, Item, User=None):
        """Get static data XML value for the given Item.
        Item i.e xpath retrieved from the mapping file"""

        xpath = self._get_static_data_xpath(Item)

        xml = msxml.XML(XML)

        values = xml.get_values(xpath)

        return ";".join([value for value in values])

    @logged()
    def GetStaticDataTradeRequests(self, XML, LEName, CptyName, CptyLENames=None, User=None):
        """Get static data XML value for each Trade request
        Item i.e xpath retrieved from the mapping file"""

        xml = msxml.XML(XML)

        xpaths = []

        if CptyLENames:
            for cpty_le_name in CptyLENames.split(';'):
                xpath = ("//sdapi_participantInfoData/sdapi_tradeRequests/sdapi_tradeRequest["
                        "sdapi_legalEntity/sdapi_legalEntityName='{le_name}' and "
                        "sdapi_counterPartylegalEntity/sdapi_legalEntityName='{cpty_le_name}' and "
                        "sdapi_counterPartyParticipantName='{CptyName}']".format(le_name=LEName,
                                                                                cpty_le_name=cpty_le_name,
                                                                                CptyName=CptyName))

                xpaths.append(xpath)
        else:
            xpath = ("//sdapi_participantInfoData/sdapi_tradeRequests/sdapi_tradeRequest["
                     "sdapi_legalEntity/sdapi_legalEntityName='{le_name}' and"
                     "sdapi_counterPartyParticipantName='{CptyName}']".format(le_name=LEName,
                                                                              CptyName=CptyName))

            xpaths.append(xpath)

        result = []
        for xpath in xpaths:
            nodes = xml.get_nodes(xpath)

            for node in nodes:
                node_xml = msxml.XML(etree.tostring(node))

                lebic = node_xml.get_value('//sdapi_legalEntity/sdapi_BIC')
                le_name = node_xml.get_value('//sdapi_legalEntity/sdapi_legalEntityName')
                cpty_lebic = node_xml.get_value('//sdapi_counterPartylegalEntity/sdapi_BIC')
                cpty_le_name = node_xml.get_value('//sdapi_counterPartylegalEntity/sdapi_legalEntityName')

                row = ("{{'LEBIC': '{lebic}',"
                       "'CptyLEBIC': '{cpty_lebic}',"
                       "'LEName': '{le_name}',"
                       "'CptyLEName': '{cpty_le_name}'}}").format(lebic=lebic, cpty_lebic=cpty_lebic, le_name=le_name,
                                                                  cpty_le_name=cpty_le_name)

                result.append(row)

        return ";".join([x for x in result])

    @logged()
    def RejectDK(self,
                 DealId,
                 ContractVersion=-1,
                 PrivateVersion=-1,
                 ExpectedResult=None,
                 Message='Reject deal',
                 User=None,
                 DVH=None):
        """ Reject a brokered deal identified by DealId, ContractVersion and PrivateVersion or DVH. """

        if not DVH:
            DVH = self._deal_get_version_handle(DealId, ContractVersion, PrivateVersion)

        return self._call_api_function('DealRejectDK',
                                       ExpectedResult,
                                       args=[DVH,
                                             Message])

    @logged()
    def Chat(self, User, DealId, Message, ContractVersion=-1, PrivateVersion=-1, ExpectedResult=None, DVH=None):
        """ Check Chat Messages"""

        if not DVH:
            DVH = self._deal_get_version_handle(DealId, ContractVersion, PrivateVersion)

        return self._call_api_function('DealSendChatMessage', ExpectedResult,  args=[DVH, Message])

    @logged()
    def PleaseRevise(self,
                     DealId,
                     ContractVersion=-1,
                     PrivateVersion=-1,
                     ExpectedResult=None,
                     Message='Requesting a revision to deal',
                     User=None,
                     DVH=None):
        """
        Requesting a revision to a brokered deal identified by DealId, ContractVersion and PrivateVersion or DVH.
        """

        if not DVH:
            DVH = self._deal_get_version_handle(DealId, ContractVersion, PrivateVersion)

        return self._call_api_function('DealRequestRevision',
                                       ExpectedResult,
                                       args=[DVH,
                                             Message])

    @logged()
    def GetTradeInputFileName(self, User=None):
        """
        Returns the Trade Input Filename
        """
        return os.path.basename(self.parameters.get_parameter('DealData'))

    @logged()
    def GetTradeInputFilePath(self, User=None):
        """
        Returns the Trade Input File path
        """
        return os.path.dirname(self.parameters.get_parameter('DealData'))

    @logged()
    def CheckReportingHistory(self, User, DealId, CheckReportingHistory=None, ExpectedPopupText=None, Baseline=None, Check=None,
                              Export=None, CheckReportUsingSQL=None, Search=None, ContractVersion=None, ReportNotifications=None, ExpectError='False'):
        """ Check reports on regulatory reporting. """

        if CheckReportUsingSQL:
            raise NotImplementedError('The CheckReportUsingSQL argument is not supported in KeywordTest.\n'
                                      'The test should be updated to use a different type of report check.')

        if ReportNotifications:
            raise NotImplementedError('The ReportNotifications argument is not supported in KeywordTest.\n'
                                      'The test should use single report checks in the CheckReportingHistory argument '
                                      'which will also check notifications.')

        if self.parameters.get_parameter('Reporting') != 'True':
            self.log.info('Skipping as Reporting not enabled for test run.')
            return

        self._check_single_report(DealId, CheckReportingHistory, ExpectedPopupText)

        self._check_report_against_baseline(DealId, Baseline)

        errors = self.read_db.query_mso_report_error(DealId, 'Error')
        self.read_db.check_for_mso_errors(errors, ExpectError)

        warnings = self.read_db.query_mso_report_error(DealId, 'Warning')
        self.read_db.log_mso_warning(warnings, DealId)

        cautions = self.read_db.query_mso_report_error(DealId, 'Caution')
        self.read_db.log_mso_caution(cautions, DealId)

    @logged()
    def GetSWMLValue(self, DealId, Xpath, SWML=None, User=None):
        """ Gets data from SWML. """

        if not SWML:
            SWML = self.GetSWML(DealId=DealId)

        swml = mw_xml.SWXML(SWML)

        Xpath = swml.add_namespace_to_xpath(Xpath, 'fpml')
        return swml.get_value(Xpath)

    @logged()
    def GetReportingData(self, DealId, Item, SWDML=None, Search=None, User=None):
        raise NotImplementedError('Please use GetSWMLValue in the process sheet instead of GetReportingData.')

    @logged()
    def GetUserDetailsFromUserCommunityCode(self, User, UserDetails):
        """Returns the user details from the user community"""

        user = self.community.user_mappings.alias[User]

        if UserDetails == 'LongPartName':
            return self.community.GetLongPartNameFromUserCommunityCode(user)

        return self.community.entities['Users'][user][UserDetails]

    @logged()
    def GetMatchResult(self, DealIdA, DealIdB, User=None):
        """
        Attempt to find the New-Match released notification for each deal id
        If one found then implies the other is the withdrawn
        """
        survivor = None
        withdrawn = None
        for dealid in [DealIdA, DealIdB]:
            # Check for Released notification
            check = {'dealId': long(dealid),
                     'contractState': 'New-Match',
                     'newState': swig_pyapi.SWDS_DealUpdated,
                     'newStateStr': 'Released'}
            try:
                self.session.waitFor(check)
                survivor = dealid
            except mw_api_session.PyAPIError as e:
                if 'Internal pyapi error: SW_Poll loop exceeded timeout' in e.text:
                    withdrawn = dealid
                else:
                    raise

        utils.assertIsNotNone(survivor, msg='Failed to find surviving trade of Match')
        utils.assertIsNotNone(withdrawn, msg='Failed to find withdrawn trade of Match')
        return '{s};{w}'.format(s=survivor, w=withdrawn)

    @logged()
    def GetDVH(self, DealId=None, ContractVersion=-1, PrivateVersion=-1, dealId=None, User=None):
        """ Return the DVH for a deal. """

        if dealId:
            DealId = dealId

        return self._deal_get_version_handle(DealId, ContractVersion, PrivateVersion)

    @logged()
    def GetClearingXML(self, DealId, ContractVersion=-1, User=None):
        """ Gets The clearing XML for a deal id"""

        dvh = self._deal_get_version_handle(DealId, ContractVersion)

        filename = self._get_xml_filename(self.community.property_of_user(self.user, 'UserName'), dvh)

        xml_version = self._get_clearing_xml_version(self.parameters.get_parameter('Product'))
        api_call = 'DealGetXML'
        cxml = self._call_api_function(api_call=api_call, args=[dvh, xml_version, swig_pyapi.SWX_Clearing])

        utils.write_file(filename, cxml)

        self.log.info('Saved trade data in ' + filename)

        return filename

    @logged()
    def DealSetReportingStatus(self, DealId, FromLE, ToLE, SetReportingXML, ContractVersion=-1, PrivateVersion=-1,
                               User=None):
        """Set reporting for a deal using DealSetReportingStatus API"""

        DVH = self._deal_get_version_handle(DealId, ContractVersion, PrivateVersion)

        SetReportingXML = utils.path_join(self.base_path, 'TradeData', SetReportingXML)

        xml = msxml.XML(SetReportingXML)

        xml.set_values('//dvh', DVH)

        xml.set_values('//bicFrom', self.community.property_of_legal_entity(FromLE, 'LEBIC'))

        xml.set_values('//bicTo', self.community.property_of_legal_entity(ToLE, 'LEBIC'))

        return self._call_api_function('DealSetReportingStatus',
                                       args=[xml.print_xml(),
                                             0])

    @logged()
    def CheckClearingXMLElement(self, DealId, DealData=None, DealDataFile=None, ContractVersion=-1, User=None):
        """ It checks the ClearingXML elements"""

        cxml_version = self._get_clearing_xml_version(self.parameters.get_parameter('Product'))

        cxml = self.GetClearingXML(DealId=DealId, ContractVersion=ContractVersion, User=User)

        deal_data = self.support._parse_deal_data(DealData, DealDataFile)

        fpml_namespaces = {'4.2': 'http://www.fpml.org/2005/FpML-4-2',
                           '4.6': 'http://www.fpml.org/2009/FpML-4-6',
                           '4.9': 'http://www.fpml.org/2010/FpML-4-9'}

        namespaces = {'fpml': fpml_namespaces[cxml_version],
                      'cxml': 'http://www.markitserv.com/2009/ClearingXML-1-0'}

        xml = msxml.XML(cxml, namespaces=namespaces)

        xml.check_xml(deal_data)

    @logged()
    def GetClearingXMLElement(self, DealId, Xpath, ContractVersion=-1, User=None):
        """ It gets the ClearingXML elements"""

        cxml = self.GetClearingXML(DealId=DealId, ContractVersion=ContractVersion, User=User)

        namespaces = {'cxml': 'http://www.markitserv.com/2009/ClearingXML-1-0'}

        xml = msxml.XML(cxml, namespaces=namespaces)

        return xml.get_value(Xpath)

    @logged()
    def ValidateSWML(self, SWMLFile, ExpectedResult=None, User=None):
        """ Validates the swml"""

        self.ValidateSWXML(SWMLFile, ExpectedResult)

    @logged()
    def ValidateSWDML(self, SWDMLFile, ExpectedResult=None, User=None):
        """ Validates the swdml"""

        self.ValidateSWXML(SWDMLFile, ExpectedResult)

    @logged()
    def ValidateSWBML(self, SWBMLFile, ExpectedResult=None, User=None):
        """ Validates the swbml"""

        self.ValidateSWXML(SWBMLFile, ExpectedResult)

    @logged()
    def ValidateSWXML(self, swxml_file, expected_result=None, User=None):
        """ Validated the swxml"""
        sw_xml = mw_xml.SWXML(swxml_file)
        version = sw_xml.get_swxml_version()
        if version[:1] == '3':
            self.log.info('Can not validate swxml of version 3, skipping swxml validation')
            return
        else:
            self._validate_xml_against_schema(swxml_file, expected_result)

    def CreateUniqueID(self, User=None, UniqueNumber=None):
        """
        Function creates a unique Id based on time - this can be used where IDs such as internal ID and LegID need to be unique for the broker
        """
        if UniqueNumber:
            format_ = 'BC%d%m%Y%H_%M_%S'
        else:
            format_ = '%d%m%Y%H%M%S'
        return time.strftime(format_, time.gmtime())

    @logged()
    def GetNettingGridXml(self, User, DealId, Version, ContractVersion=-1, PrivateVersion=-1):

        dvh = self._deal_get_version_handle(DealId, ContractVersion, PrivateVersion)
        filename = self._get_xml_filename(self.community.property_of_user(self.user, 'UserName'), dvh)
        api_call = 'DealGetXML'
        ngxml = self._call_api_function(api_call=api_call, args=[dvh, Version, swig_pyapi.SWX_SWML])
        ngxml = re.sub('\s+',' ',ngxml)
        utils.write_file(filename, ngxml)

        return filename

    @logged()
    def QueryDeals(self, User, Query, ExpectedResult=None, IsErrorFatal=None):
        """ QueryDeals"""
        return self._call_api_function('QueryDeals', ExpectedResult, args=[Query])


    # Helper Functions

    @logged()
    def _validate_xml_against_schema(self, swxml, expected_result=None):
        """ Perform XML validation on supplied XML using Xalan batch file"""

        #p4_branch = self.parameters.get_parameter('PerforceBranch')

        p4_xsd_files_path = r'X:\Perforce\api\files'

        if not os.path.exists(p4_xsd_files_path):
            raise Exception("Perforce xsd path {p} doesn't exists".format(p=p4_xsd_files_path))

        sw_xml = mw_xml.SWXML(swxml)

        xsd = sw_xml.get_xsd_file()

        xsd_file = utils.path_join(p4_xsd_files_path, xsd)

        try:
            sw_xml.validate_against_schema(xsd_file)
            if expected_result:
                raise Exception("XML validation expected to fail but it passed")
            else:
                self.log.info("XML Validation passed")
        except:
            if expected_result:
                self.log.info("As Expected the XML Validation Failed")
            else:
                raise

    @logged()
    def _get_clearing_xml_version(self, product):
        """ Return the CXML version based on the product"""
        xml_versions = {'IRS': '4.2',
                        'FRA': '4.2',
                        'OIS': '4.2',
                        'Basis Swap': '4.2',
                        'CDS Index': '4.6',
                        'CDS Matrix': '4.6',
                        'EIO': '4.9',
                        'EqInOp': '4.9'
                        }
        return xml_versions[product]

    @logged()
    def _get_deal_id_from_dvh(self, dvh):
        """ Return the tradeId of the deal identified by dvh. """

        deal_info = self._deal_get_info(dvh)

        return msxml.XML(deal_info).get_value("//DealStateInfo/Deal[1]/tradeId")

    @logged()
    def _submit_post_trade_event(self,
                                 deal_id,
                                 to_user,
                                 contract_version=-1,
                                 private_version=-1,
                                 swdml=None,
                                 add_data_string=None,
                                 add_data_file=None,
                                 ignore_readdress=None,
                                 amendment_type=None,
                                 matching_data=None,
                                 message='Submit post trade event',
                                 remove_novation=None,
                                 expected_result=None,
                                 dvh=None,
                                 private_data_xml=None,
                                 position_change_xml=None,
                                 knock_out_xml=None,
                                 reporting_xml=None,
                                 indep_am_xml=None,
                                 exercise_number_of_options=None):
        """ Submit a post trade event. """
        if not dvh:
            dvh = self._deal_get_version_handle(deal_id, contract_version, private_version)

        if not private_data_xml:
            private_data = mw_xml.get_private_data(self.base_path)
            private_data = msxml.XML(private_data)
            if reporting_xml:
                self._apply_multiple_add_data_files_to_xml(private_data, reporting_xml)
            private_data_xml = private_data.print_xml()

        recipient_xml = self._get_recipient_xml(to_user)

        xml = self._populate_swdml(dvh, swdml, add_data_string, remove_novation=remove_novation)
        if reporting_xml:
            self._apply_multiple_add_data_files_to_xml(xml, reporting_xml)
        xml = self._get_post_trade_xml(dvh, amendment_type, xml, add_data_string, add_data_file, matching_data, position_change_xml, knock_out_xml,
                                       indep_am_xml, exercise_number_of_options)

        dvh = self._call_api_function('SubmitPostTradeEvent', expected_result, args=[dvh,
                                                                                     xml,
                                                                                     private_data_xml,
                                                                                     recipient_xml,
                                                                                     message])

        if self.products.is_swap_matched(self.parameters.get_parameter('ProductCode')):
            deal_id = self._get_deal_id_from_dvh(dvh)

            self.log.info('New deal id is {deal_id}'.format(deal_id=deal_id))

            return deal_id
        else:
            return dvh


    @logged()
    def _populate_swdml(self, dvh, swdml=None, add_data_string=None, ignore_readdress='', remove_novation=None):
        """ Load SWDML based on the provided arguments.

            If swdml is not None, assume it is a file, then load it and readdress it.

            If swdml is None, then load the SWDML of the deal identified by DVH.
            Then remove the novation tags from the deal.
        """
        if swdml:
            swdml = mw_xml.SWXML(swdml)

            if not self.parameters.get_parameter('ExternalCommunitySetup') and ignore_readdress.upper() != 'TRUE':
                self._readdress_swxml(swdml, add_data_string)
        else:
            swdml = self.GetSWDML(DVH=dvh)

            swdml = mw_xml.SWXML(swdml)

            if remove_novation and remove_novation.upper() == 'TRUE':
                swdml.remove_novation()

        return swdml

    @logged()
    def _get_xml_filename(self, username, dvh='Use_DVH', swxml_version='9999.0', extension='.xml'):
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
    def _get_swxml(self, api_call, deal_id=None, dvh=None, swml_version='9999.0', expected_result=None,
                   contract_version=-1, private_version=-1, side=-1, expected_swml_version=None):
        """ Get either SWML or SWDML for the deal identified by deal_id or dvh. """

        if dvh is None:
            dvh = self._deal_get_version_handle(deal_id, contract_version, private_version, side)

        filename = self._get_xml_filename(self.community.property_of_user(self.user, 'UserName'), dvh)
        filename = filename.replace("?", "questionSymb").replace("|", "pipeSymb")

        xml = self._call_api_function(api_call, expected_result, args=[swml_version, dvh])

        if expected_swml_version:
            self.CheckSWXMLVersion(xml, expected_swml_version)

        if xml == '':
            raise Exception('XML was blank')
        elif xml==None:
            return
        else:
            utils.write_file(filename, mw_xml.SWXML(xml).print_xml())

            self.log.info('Saved trade data in ' + filename)

        return filename


    @logged()
    def CheckSWXMLVersion(self, xml, expected_swml_version):
        expected_swml_version=expected_swml_version.replace('.', '-')
        actual_swml_version = mw_xml.SWXML(xml).get_swxml_version()
        if expected_swml_version == actual_swml_version:
            self.log.info(
                'Detected Version [' + actual_swml_version + '] does match expected Version [' + expected_swml_version + ']')
        else:
            raise Exception(
                'Detected Version [' + actual_swml_version + '] does not match expected Version [' + expected_swml_version + ']')

    @logged()
    def _get_recipient_xml(self, recipients, recipient_id='_1', include_xml_tag=True):
        """ Get recipient xml for the user(s)/interest groups. """
        _recipients = recipients.split(';')

        short_name = ''
        if self.community.is_user(_recipients[0]):
            short_name = self.community.get_participant_property_of_user(_recipients[0], 'ShortPartName')
        elif self.community.is_interestgroup(_recipients[0]):
            short_name = self.community.get_participant_property_of_entity('IG', _recipients[0], 'ShortPartName')

        groupId_tags = ''
        userId_tags = ''
        for _recipient in _recipients:
            if self.community.is_interestgroup(_recipient):
                groupId_tags += '<GroupId>{ig_name}</GroupId>'.format(ig_name=self.community.property_of_entity(
                    'IG', _recipient, 'LongIGName'))

            if self.community.is_user(_recipient):
                userId_tags += '<UserId>{long_username}</UserId>'.format(long_username=self.community.property_of_user(
                    _recipient, 'LongUserName'))

        if include_xml_tag:
            xml_tag = '<?xml version="1.0"?>'
        else:
            xml_tag = ''
        return """{xml_tag}
            <Recipient id="{recipient_id}">
                <ParticipantId>{short_partname}</ParticipantId>
                {group_ids}
                {user_ids}
            </Recipient>""".format(xml_tag=xml_tag,
                                   recipient_id=recipient_id,
                                   short_partname=short_name,
                                   group_ids=groupId_tags,
                                   user_ids=userId_tags)

    @logged()
    def _readdress_swxml(self, swxml, add_data_string=None, ignore_add_data=False):
        """ Readdress the SWxML. """
        parties = self._get_default_le_community_codes()

        if 'Party' not in parties and not add_data_string:
            self.log.info('No modifications have been made')
            return swxml

        party_info = self._get_all_party_info_from_xml(swxml)

        self._update_all_party_info(swxml, party_info, add_data_string, ignore_add_data)

        for i in range(0, len(party_info)):
            swxml.replace_party(party_info[i]['partyAttributeId'], party_info[i]['partyId'], party_info[i]['partyName'])

        self._update_xml_for_outside_novation(swxml)

    @logged()
    def _get_default_le_community_codes(self):
        """ Get the user mappings names for Party and Cpty.

            Used while readdressing a deal.
        """
        if all(x in self.community.user_mappings.alias for x in ['We', 'Cpty']):
            return {'Party': 'We', 'Cpty': 'Cpty'}
        elif all(x in self.community.user_mappings.alias for x in ['SenderLE', 'ReceiverLE']):
            return {'Party': 'SenderLE', 'Cpty': 'ReceiverLE'}
        else:
            return {}

    @logged()
    def _get_all_party_info_from_xml(self, xml):
        """ Get a list of dictionaries representing every party in the XML. """
        party_info = []
        for i in range(1, len(xml.get_nodes('//fpml:party/fpml:partyId')) + 1):
            party = {'partyAttributeId': xml.get_value('//fpml:party[{i}]/@id'.format(i=i)),
                     'partyId': xml.get_value('//fpml:party[{i}]/fpml:partyId'.format(i=i)),
                     'partyName': xml.get_value('//fpml:party[{i}]/fpml:partyName'.format(i=i))}

            party_info.append(party)

        return party_info

    @logged()
    def _update_all_party_info(self, swxml, party_info, add_data_string, ignore_add_data):
        """ Update all of the parties in the XML. """
        originator, non_originator = self._get_originator_references(swxml)

        parties = self._get_default_le_community_codes()

        replace_prefix_only = self._replace_only_community_prefix(swxml, add_data_string)

        if parties:
            for i in range(0, len(party_info)):
                if party_info[i]['partyAttributeId'] == originator:
                    self._update_party_info(party_info, parties['Party'], originator, replace_prefix_only, False)
                elif party_info[i]['partyAttributeId'] == non_originator:
                    self._update_party_info(party_info, parties['Cpty'], non_originator, replace_prefix_only, False)
                elif replace_prefix_only:
                    self._update_party_info(party_info, '', party_info[i]['partyAttributeId'], True, False)

        if not ignore_add_data and replace_prefix_only:
            self._update_party_info_from_add_data_string(party_info, originator, non_originator, add_data_string)

    @logged()
    def _update_party_info_from_add_data_string(self, party_info, originator, non_originator, add_data_string):
        """ Update the parties in the XML using an add_data_string. """
        if add_data_string is not None and '$$' not in add_data_string:
            for a in add_data_string.split(';'):
                name, value = a.rsplit('=', 1)
                if name in ('SenderLE', 'Main|My Entity A'):
                    self._update_party_info(party_info, value, originator, False, True)
                elif name in('ReceiverLE', 'Main|Counterparty A'):
                    self._update_party_info(party_info, value, non_originator, False, True)
                elif 'party' in name:
                    self._update_party_info(party_info, value, name, False, True)

    @logged()
    def _update_party_info(self, party_info, party, party_attribute, replace_prefix_only, use_le_code):
        """ Update the party info data. """
        # if party_attribute == 'broker':
        #     return party_info
        #Above code is commented to support brokerSide tag in swbml
        if 'broker' in party_attribute.lower():
            return party_info

        for i in range(0, len(party_info)):
            if party_info[i]['partyAttributeId'] == party_attribute:
                if replace_prefix_only:
                    le_name_prefix, lebic_prefix = self._get_community_prefix_for_les()
                    if party_info[i]['partyName'][-4:] == '_REP':
                        party_id_length = 7
                        party_name_length = 19
                    else:
                        party_id_length = 6
                        party_name_length = 15

                    party_info[i]['partyId'] = lebic_prefix + party_info[i]['partyId'][-party_id_length:]
                    party_info[i]['partyName'] = le_name_prefix + party_info[i]['partyName'][-party_name_length:]
                elif use_le_code:
                    party_info[i]['partyId'] = self.community.lebic_from_le_name(party)
                    party_info[i]['partyName'] = party
                else:
                    party_info[i]['partyId'] = self.community.property_of_legal_entity(party, 'LEBIC')
                    party_info[i]['partyName'] = self.community.property_of_legal_entity(party, 'LEName')

    @logged()
    def _get_originator_references(self, xml):
        """ Get originator references from the XML.

            Returned as a tuple of (originator, non-originator).
        """
        if not xml.has_node('//swml:swOriginatorPartyReference'):
            return 'partyA', 'partyB'
        if xml.get_attribute('//swml:swOriginatorPartyReference', 'href').replace('#', '') == 'partyA':
            return 'partyA', 'partyB'
        else:
            return 'partyB', 'partyA'

    @logged()
    def _replace_only_community_prefix(self, xml, add_data_string):
        """ Decide whether only the community prefix needs replacing. """

        party_count = len(xml.get_nodes('//fpml:party/fpml:partyId'))

        broker = xml.get_value("//fpml:party[@id='broker']/fpml:partyId", default='')

        if '_pid_' in xml.get_value('//fpml:party[@id="partyA"]/fpml:partyId').lower():
            return False
        elif '_pid_' in xml.get_value('//fpml:party[@id="partyB"]/fpml:partyId').lower():
            return False
        elif party_count == 2 and not add_data_string:
            return False
        elif party_count == 3 and broker != '' and (not add_data_string or 'SenderLE' not in add_data_string):
            return False
        else:
            return True

    @logged()
    def _get_community_prefix_for_les(self):
        """ Get the prefix for LEName and LEBIC in party info XML. """

        if hasattr(self.community, 'community_prefix'):
            le_name_prefix = self.community.community_prefix
            lebic_prefix = le_name_prefix

            if len(lebic_prefix) > 6 and lebic_prefix != 'GSAM001':
                lebic_prefix = le_name_prefix[-(len(le_name_prefix) - 2):]

            return le_name_prefix, lebic_prefix
        else:
            return '', ''

    @logged()
    def _update_xml_for_outside_novation(self, xml):
        """ Readdress outside novation nodes of the XML. """

        if xml.has_node('//swml:swOutsideNovation'):
            le_name_prefix, lebic_prefix = self._get_community_prefix_for_les()

            party_id_xpath = '//swml:swOutsideNovation/swml:swTransferor/swml:partyId'
            party_name_xpath = '//swml:swOutsideNovation/swml:swTransferor/swml:partyName'

            party_id = '{prefix}{party}'.format(prefix=lebic_prefix, party=xml.get_value(party_id_xpath)[-6:])
            party_name = '{prefix}{party}'.format(prefix=le_name_prefix, party=xml.get_value(party_name_xpath)[-15:])

            xml.set_value(party_id_xpath, party_id)
            xml.set_value(party_name_xpath, party_name)

            start_date = xml.get_value('//fpml:swapStream[@id="floatingLeg"]/fpml:calculationPeriodDates'
                                       '/fpml:effectiveDate/fpml:unadjustedDate')

            end_date = xml.get_value('//fpml:swapStream[@id="floatingLeg"]/fpml:calculationPeriodDates'
                                     '/fpml:terminationDate/fpml:unadjustedDate')

            xml.set_value('//swml:swOutsideNovation/swml:novationTradeDate', start_date)
            xml.set_value('//swml:swOutsideNovation/swml:novationDate', end_date)

    @logged()
    def _readdress_for_ceqc(self, user, swdml):
        """ Readdress the deal for CeqC. """

        if swdml.has_node('//fpml:novation/fpml:transferor') and swdml.has_node('//fpml:novation/fpml:transferee'):
            if user == 'Transferor':
                swdml.set_attribute('//fpml:transferor', 'href', 'partyA')
                swdml.set_attribute('//fpml:transferee', 'href', 'partyB')

                self._replace_party_for_le(swdml, 'partyA', 'TransferorLE')
                self._replace_party_for_le(swdml, 'partyB', 'TransfereeLE')
            elif user == 'Transferee':
                swdml.set_attribute('//fpml:transferor', 'href', 'partyB')
                swdml.set_attribute('//fpml:transferee', 'href', 'partyA')

                self._replace_party_for_le(swdml, 'partyA', 'TransfereeLE')
                self._replace_party_for_le(swdml, 'partyB', 'TransferorLE')

        if swdml.has_node('//fpml:novation/fpml:remainingParty'):
            swdml.set_attribute('//fpml:remainingParty', 'href', 'partyC')

            self._replace_party_for_le(swdml, 'partyC', 'RemainingPartyLE')

        if swdml.has_node('//fpml:novation/fpml:otherRemainingParty'):
            swdml.set_attribute('//fpml:otherRemainingParty', 'href', 'partyD')

            self._replace_party_for_le(swdml, 'partyD', 'OtherRemainingPartyLE')

    @logged()
    def _replace_party_for_le(self, xml, party, le):
        """ Replace party in the XML with the provided le.

            party would be 'partyA' or 'partyB' etc.

            le is the user mappings name of the LE, e.g. SenderLE.
        """

        lebic = self.community.property_of_legal_entity(le, 'LEBIC')

        le_name = self.community.property_of_legal_entity(le, 'LEName')

        xml.replace_party(party, lebic, le_name)

    @logged()
    def _add_party_for_le(self, swdml, party, le):
        """ Add party in the XML based on the provided le.

            party would be 'partyA' or 'partyB' etc.

            le is the user mappings name of the LE, e.g. SenderLE.
        """
        lebic = self.community.property_of_legal_entity(le, 'LEBIC')

        le_name = self.community.property_of_legal_entity(le, 'LEName')

        swdml.add_party(party, lebic, le_name)

    @logged()
    def _deal_get_info(self, dvh):
        """ Get the deal info XML for the deal identified by DVH. """
        return self.session.DealGetXML(dvh, '1.0', 'dealinfo')

    @logged()
    def _call_api_function(self, api_call, expected_result=None, pre_pickup_deal_state=None,
                           pre_transfer_deal_state=None, args=None, test_notification=None):
        """ Call a pyapi function on the session object of the user. """
        if expected_result is None:
            expected_result = self.parameters.get_parameter('APICODE0')

        try:
            result = getattr(self.session, api_call)(*args)
            if expected_result != self.parameters.get_parameter('APICODE0'):
                raise pyapi.session.APIError(fn_name=api_call,
                                             arglist=args,
                                             return_code=0,
                                             return_values=result,
                                             specifics='Action Succeeded')

            if mw_notifications.notification_support(api_call):
                self._notification_action(api_call, result, pre_pickup_deal_state, pre_transfer_deal_state,
                                          test_notification=test_notification)

        except pyapi.session.APIError as e:
            actual_result = str(e.return_code) + ':' + e.specifics

            expected_result = '^' + utils.escape_regex_characters(expected_result)

            # If the actual error message matches the expected error message
            # '^' indicating match the start of the string
            if re.match(expected_result, actual_result):
                self.log.info('As expected the API returned the error ' + actual_result)

                result = None
            else:
                raise

        return result
        
    @logged()
    def _call_api_function_ois(self, api_call, expected_result=None, pre_pickup_deal_state=None,
                           pre_transfer_deal_state=None, args=None, test_notification=None):
        """ Call a pyapi function on the session object of the user. """
        if expected_result is None:
            expected_result = self.parameters.get_parameter('APICODE0')

        try:
            result = getattr(self.session, api_call)(*args)
            if expected_result != self.parameters.get_parameter('APICODE0'):
                raise pyapi.session.APIError(fn_name=api_call,
                                             arglist=args,
                                             return_code=0,
                                             return_values=result,
                                             specifics='Action Succeeded')



        except pyapi.session.APIError as e:
            actual_result = str(e.return_code) + ':' + e.specifics

            expected_result = '^' + utils.escape_regex_characters(expected_result)

            # If the actual error message matches the expected error message
            # '^' indicating match the start of the string
            if re.match(expected_result, actual_result):
                self.log.info('As expected the API returned the error ' + actual_result)

                result = None
            else:
                raise

        return result        

    @logged()
    def _notification_action(self, function, dvh, pre_pickup_deal_state, pre_transfer_deal_state,
                             test_notification=None):
        """ Automatically check the notification for the provided api function. """

        deal_info = msxml.XML(self._deal_get_info(dvh))

        swml = self.GetSWML(DVH=dvh)

        swml = mw_xml.SWXML(swml)

        params = self._get_notification_parameters(function, swml, deal_info)

        if test_notification == 'False':
            check = ''
        elif test_notification:
            check = 'dealId=' + params['DealId'] + ';' + test_notification
        else:
            check = self._generate_notification_check(self.community.property_of_user(self.user, "UserType"),
                                                      function,
                                                      params,
                                                      pre_pickup_deal_state,
                                                      pre_transfer_deal_state)

        if check != '':
            self._check_notification(check, skip_dvh='True')

    @logged()
    def _generate_notification_check(self, user_type, function, deal_params,
                                     pre_pickup_deal_state, pre_transfer_deal_state):
        """ Generate a notification check for the api function. """
        dvh = self._deal_get_version_handle(deal_params['DealId'])



        if function == 'DealAffirm':
            dealstate = self._call_api_function('DealGetDealState', args=[dvh])
            if(dealstate == swig_pyapi.SWDS_PendingDirectDealWithCpty):
                checks = { 'DealAffirm': 'newStateStr=Sent'}
                return ''


        if(pre_transfer_deal_state in [swig_pyapi.SWDS_Terminated,
                                        swig_pyapi.SWDS_PendingDirectDealWithMe,
                                        swig_pyapi.SWDS_PendingBrokeredDeal,
                                        swig_pyapi.SWDS_UnsentDeal]
            and function == 'DealTransfer'):
            return ''

        if pre_pickup_deal_state == swig_pyapi.SWDS_IncomingTransfer and function == 'DealPickup':
            return ''

        if function == 'DealAcknowledge':
            dealstate = self._call_api_function('DealGetDealState', args=[dvh])
            if (dealstate == swig_pyapi.SWDS_Terminated):
                return ''

        if function in ['SubmitNovation', 'SubmitPostTradeEvent', 'SubmitCancellation']:
            id_check = "dealId=" + deal_params['NewNovationID']
        else:
            id_check = "dealId=" + deal_params['DealId']

        if user_type in [mw_entity_type.UT_BROKERAPI, mw_entity_type.UT_BROKERGUI]:
            broker_id = self.GetBrokerIDFromDealID(deal_params['DealId'])

            if function == 'DealWithdraw':
                id_check = "brokerId=" + str(broker_id)
            if 'SubmitNewBrokeredDealEx' in function:
                id_check = utils.merge_string(id_check, 'brokerId=' + str(broker_id), ';')

        checks = {'SubmitNewDirectDeal': 'newStateStr=Sent;privateVer=1',
                  'SubmitNewPrimeBrokerDeal': 'newStateStr=Sent;privateVer=1',
                  'SubmitPostTradeEvent': 'newStateStr=Sent;privateVer=1',
                  'DealRelease': 'newStateStr=Released',
                  'SubmitCancellation': 'newStateStr=Sent;privateVer=1;contractState=Cancelled',
                  'ReSubmitNewBrokeredDealEx': 'newStateStr=Active',
                  'DealWithdraw': 'newStateStr=Withdrawn',
                  'DealTransfer': 'newStateStr=Transferred',
                  'DealAcknowledge': 'newStateStr=CancelAcknowledged',
                  'SubmitNewBrokeredDealEx': 'newStateStr=Active;majorVer=1;privateVer=0;productType={p}'.format(
                      p=deal_params['ProductName']),
                  'DealAccept': mw_notifications.deal_accept_notification(deal_params),
                  'DealAcceptAffirm': mw_notifications.deal_accept_affirm_notification(deal_params),
                  'DealAffirm': mw_notifications.deal_affirm_notification(user_type, deal_params),
                  'DealPickup': mw_notifications.deal_pickup_notification(pre_pickup_deal_state),
                  'SubmitNovation': mw_notifications.submit_novation_notification('', deal_params)}

        return utils.merge_string(id_check, checks[function], ';')

    @logged()
    def _update_notification_product_type(self, checks, use_broker_product=False):
        """ Update the productType in the notification check depending on if it's a broker deal. """

        if 'productType' in checks:
            if use_broker_product:
                checks['productType'] = self.products.get_broker_notification_name(checks['productType'])
            else:
                checks['productType'] = self.products.get_notification_name(checks['productType'])
        return checks

    @logged()
    def _prepare_notification_check(self, check, skip_dvh='False'):
        """ Prepare the notification check to be used to check a notification

            Update the names in the notification check in case old names were used in the test.

            Update the types of each value in the notification check to match those expected by the API.

            Update the product name in the check.
        """

        checks = {}

        for c in check.split(';'):
            checks[utils.get_field(c, '=', 0)] = utils.get_field(c, '=', 1)

        if self.community.property_of_user(self.user, "UserType") == mw_entity_type.UT_BROKERAPI:
            use_broker_product = True
            skip_dvh = 'True'
        else:
            use_broker_product = False

        checks = mw_notifications.update_notification_check_names(checks)

        checks = mw_notifications.update_notification_check_types(checks)

        checks = self._update_notification_product_type(checks, use_broker_product)

        RT_NOTIFICATION_KEYS = ['lh', 'bid', 'swid', 'cv', 'iv', 'pv', 'pdvh', 'ns', 'nss', 'cs', 'prd']

        utils.remove_keys_from_dictionary(checks, RT_NOTIFICATION_KEYS)

        if skip_dvh == 'True':
            utils.remove_keys_from_dictionary(checks, 'dvh')
        else:
            if 'majorVer' in checks and 'privateVer' in checks:
                checks['dvh'] = self._deal_get_version_handle(checks['dealId'], checks['majorVer'],
                                                              checks['privateVer'])
            else:
                self.log.debug("Can't check dvh if majorVer and privateVer are not provided")

        return checks

    @logged()
    def GetNotification(self,User,Check,ExpectedResult=None,SkipDVH='False',CheckMatchInfoXML=None):
        """"Get the notification string following a successful CheckNotification"""
        notification = self.CheckNotification(Check=Check,
                          ExpectedResult=ExpectedResult,
                          SkipDVH=SkipDVH,
                          CheckMatchInfoXML=CheckMatchInfoXML,
                          User=User)
        return notification

    @logged()
    def _deal_get_version_handle(self, deal_id, major_version=-1, private_version=-1, side=-1):
        """ Get the DVH for the deal identified by deal_id, major_version, private_version and side. """

        self.log.info(self.session.DealGetAllVersionHandles(int(deal_id), -1, -1))
        dvh = self.session.DealGetVersionHandle(int(deal_id), int(major_version), int(private_version), int(side))

        utils.is_dvh(dvh)

        return dvh

    @logged()
    def _check_notification(self, check, expected_result=None, skip_dvh='False', suppress_errors=False, maxtime=100,
                            timeout=100, match_info_checks=False):
        """ Check the notification identified by the check argument. """

        self.session.GetMyUserInfo()

        checks = self._prepare_notification_check(check, skip_dvh)

        self.log.info('Notifications checks = {c}'.format(c=checks))

        try:
            result = self.session.waitFor(checks, maxtime=maxtime, timeout=timeout, match_info_checks=match_info_checks)

            return result
        except mw_api_session.PyAPIError as e:
            if expected_result == '0:notification not found':
                self.log.info('As expected the notification was not found')
            elif suppress_errors:
                self.log.info("Ignored api_session.PyAPIError")
            else:
                raise

    @logged()
    def _get_notification_parameters(self, function, swml, deal_info):
        """ Get parameters used to check notifications from SWML and the DealInfo XML. """

        params = {'DealId': deal_info.get_value("//DealStateInfo/Deal[1]/tradeId"),
                  'ProductName': deal_info.get_value("//DealStateInfo/Deal[1]/productName"),
                  'PrivateVersion': deal_info.get_value("//DealStateInfo/Deal[1]/swPrivateDataVersionId"),
                  'ContractVersion': deal_info.get_value("//DealStateInfo/Deal[1]/swTradeVersionId"),
                  'BrokeredDeal': deal_info.get_value("//DealStateInfo/Deal[1]/BrokeredDeal"),
                  'PreviousPrivateVersion': deal_info.get_value("//DealStateInfo/Deal[2]/swPrivateDataVersionId",
                                                                default=''),
                  'PreviousPrivateVersion2': deal_info.get_value("//DealStateInfo/Deal[3]/swPrivateDataVersionId",
                                                                 default=''),
                  'NewNovationID': swml.get_value(
                      "//fpml:trade/fpml:tradeHeader/fpml:partyTradeIdentifier[1]/fpml:tradeId"),
                  'PrivateProcessState': swml.get_value("//swml:swPrivateData/swml:swPrivateProcessState"),
                  'PrivateBookingState': swml.get_value("//swml:swPrivateData/swml:swPrivateBookingState"),
                  'ContractState': swml.get_value("//swml:swTradeStatus")}

        messages = swml.get_values("//swml:swNegotiation/swml:swDialog/swml:swTraderMessage/swml:swMessageStatus")

        if len(messages) > 0:
            params['Action'] = messages[-1]
        else:
            params['Action'] = 'No Action'

        if len(messages) > 1:
            params['LastAction'] = messages[-2]
        else:
            params['LastAction'] = 'No Last Action'

        if 'Novation' in params['ProductName'] and 'Submit' not in function and 'Update' not in function:
            if function != 'DealAffirm':
                params['NewNovationID'] = self.GetNewNovatedDealId(DealId=params['DealId'])

            params['NovationID'] = params['DealId']

            params['DealId'] = params['NewNovationID']

        return params

    @logged()
    def _deal_get_deal_state(self, dvh):
        """ Get the deal state XML for the deal identified by dvh. """

        deal_state = self._call_api_function('DealGetXML', args=[dvh,
                                                                 swig_pyapi.SW_DEAL_STATE_INFO_1_0,
                                                                 swig_pyapi.SWX_DealStateInfo])

        self.log.info('DealGetDealState result: {r}'.format(r=deal_state))

        return deal_state


    @logged()
    def _get_novation_recipient_xml(self, menu_user_type, user, incoming_user, remaining_user, four_way):
        """ Create novation recipient XML for the provided users. """
        if menu_user_type is None or menu_user_type.lower() == 'outgoing':
            user_a = user
            user_b = remaining_user
            user_c = incoming_user

            if four_way:
                user_d = remaining_user

        elif menu_user_type.lower() == 'remaining':
            user_a = remaining_user
            user_b = user
            user_c = incoming_user

            if four_way:
                user_d = user
        else:
            raise Exception('Invalid menu_user_type: ' + menu_user_type)

        result = '<?xml version="1.0"?>\n<Recipients>\n'

        recipient_1_xml = self._get_recipient_xml(user_a, 'partyA', False)
        recipient_2_xml = self._get_recipient_xml(user_b, 'partyB', False)
        recipient_3_xml = self._get_recipient_xml(user_c, 'partyC', False)
        recipient_4_xml = ''

        if four_way:
            recipient_4_xml = self._get_recipient_xml(user_d, 'partyD', False)

        result += recipient_1_xml + recipient_2_xml + recipient_3_xml + recipient_4_xml + '</Recipients>'

        return result

    @logged()
    def _get_novation_deal_xml(
            self,
            swdml,
            partial_perc,
            menu_user_type,
            four_way,
            add_data_string=None,
            novation_fee=None,
            fee_amount='5000.0'):
        """ Get novation XML. """

        product = self.parameters.get_parameter('ProductCode')
        reporting = utils.convert_str_to_bool(self.parameters.get_parameter('Reporting'))

        novation_xml = mw_xml.get_novation_xml(swdml,
                                               product,
                                               partial_perc,
                                               menu_user_type,
                                               four_way,
                                               add_data_string,
                                               novation_fee,
                                               fee_amount,
                                               reporting)

        swdml.remove_novation()

        if self.parameters.get_parameter('ProductCode') in ['EIO', 'ESO', 'EIS', 'ESS', 'IVS', 'IDS', 'SVS']:
            xpath = '//fpml:swBackLoadingFlag'
        else:
            xpath = '//fpml:swStructuredTradeDetails'

        if swdml.has_node('//swAllocations'):
            xpath = '//fpml:swAllocations'

        swdml.import_fragment_before(xpath, novation_xml)

        # Allow Novation LE details to be specified in add_data_string
        le_details = [['OutgoingLE', 'partyA', self._replace_party_for_le],
                      ['RemainingLE', 'partyB', self._replace_party_for_le],
                      ['IncomingLE', 'partyC', self._add_party_for_le]]

        if add_data_string:
            add_data_string_items = utils.name_value_pair_to_dictionary(add_data_string, ';', '=')
        else:
            add_data_string_items = {}

        for le_alias, party_id, fn in le_details:
            if le_alias in add_data_string_items:
                le_alias = add_data_string_items[le_alias]
            utils.assertTrue(self.community.user_mappings.alias_exists(le_alias),
                             'No user mapping alias exists for: {}'.format(le_alias))
            fn(swdml, party_id, le_alias)

        if four_way:
            le_alias = 'RemainingLE2'
            if le_alias in add_data_string_items:
                le_alias = add_data_string_items[le_alias]
            self._add_party_for_le(swdml, 'partyD', le_alias)

        return swdml

    @logged()
    def _replace_le(self, allocation_data, trim_name='True'):
        """ Get parameters used to check notifications from SWML and the DealInfo XML. """

        replacement = self.community.community_prefix.upper()

        if trim_name == 'True' and replacement[:2] == 'SW':
            replacement = replacement[2:]

        if '{REPLACE}' in allocation_data:
            allocation_data = allocation_data.replace('{REPLACE}', replacement)
        else:
            for i in range(1, 3):
                for j in range(1, 5):
                    allocation_le_name = 'ALLOC_LE_%d_%d' % (i, j)

                    if self.community.user_mappings.alias_exists(allocation_le_name):
                        allocation_lebic = self.community.property_of_legal_entity(allocation_le_name, 'LEBIC')

                        allocation_data = allocation_data.replace(allocation_le_name, allocation_lebic)
                    else:
                        self.log.warning('No alias for ' + allocation_le_name + ' in user mappings')

        return allocation_data

    @logged()
    def _get_allocation_xml(self, allocation_data, swdml):
        """ Get the allocation XML using the provided allocation_data.

            Where allocation_data is in the format:

            WeLE,CptyLE,Notional,Notl%,Add Payment 1,Add Pay1%,Add Payment 2,Add Pay2%
            {REPLACE}BKLEA1,{REPLACE}EULEA1,50.00,%,50.00,%,50.00,%
            {REPLACE}BKLEA1,{REPLACE}EULEA1,50.00,%,50.00,%,50.00,%
        """

        product = self.parameters.get_parameter('ProductCode')

        party_info = swdml.get_party_payer(product)

        currency = swdml.get_trade_currency()

        party_hash = swdml.get_swxml_party_hash()

        payer = party_info['OriginalPayer']
        receiver = party_info['OriginalReceiver']

        allocations = allocation_data.split('\n')

        xpath = '//fpml:swTradeEventReportingDetails/fpml:swReportingRegimeInformation/fpml:swReportingCounterpartyReference'

        if swdml.has_node(xpath):
            reporting_party = swdml.get_attribute(xpath, 'href')
        else:
            reporting_party = ''

        allocation_xml = '<swAllocations>\n'

        count_party = 0

        for a in range(1, len(allocations)):
            percentage = utils.get_field(allocations[a], ',', 2)

            if percentage == '':
                break

            amount = mw_xml.calculate_partial_amount(swdml, percentage, product)

            for i in range(0, 2):
                lebic = utils.get_field(allocations[a], ',', i)
                le_name = self.community.lename_from_lebic(lebic)

                if lebic not in [party_info['PayerLE'], party_info['ReceiverLE']]:
                    party_id = 'party' + chr(ord('C') + count_party)
                    count_party += 1

                    if lebic[:-1] == party_info['PayerLE'][:-1]:
                        payer = party_hash + party_id
                    else:
                        receiver = party_hash + party_id

                    swdml.add_party(party_id, lebic, le_name)

            allocation_xml += mw_xml.construct_allocation_xml(payer, receiver, currency, amount,
                                                              party_hash, reporting_party)

        allocation_xml += '</swAllocations>'

        swdml.xml_replace('<swStructuredTradeDetails>', allocation_xml + '<swStructuredTradeDetails>')

        ALLOCATION_TEMP_FILE = r'C:\Temp\Allocation.csv'

        utils.write_file(ALLOCATION_TEMP_FILE, swdml.print_xml())

        return ALLOCATION_TEMP_FILE

    @logged()
    def _api_le_mapping(self, xml, mapping):
        """ Replace parties in the XML based on mapping. """
        for item in mapping.split(';'):
            party = utils.get_field(item, '=', 0)

            le = utils.get_field(item, '=', 1)

            self._replace_party_for_le(xml, party, le)

    @logged()
    def _apply_add_data_string_to_xml(self, xml, separator, add_data_string):
        """ Apply the add_data_string values to the XML. """

        SWML_READDRESSFIELDS = ['SenderLE', 'ReceiverLE', 'PrimeBrokerLE', 'NewRemainingLE', 'IncomingLE', 'OutgoingLE',
                                'RemainingLE', 'Main|My Entity A', 'Main|Counterparty A']

        for add_data_item in add_data_string.split(separator):
            add_data_item = add_data_item.strip(' ')

            if add_data_item != '':
                # Split on the last equals character, in case the xpath contains an attribute
                field, value = add_data_item.rsplit('=', 1)

                if field in ['partyA', 'partyB', 'partyC', 'partyD', 'partyE']:
                    self._replace_party_for_le(xml, field, value)

                elif field not in SWML_READDRESSFIELDS:
                    if 'swml:' in field:
                        xml.set_value(field, value)
                    else:
                        field = xml.add_namespace_to_xpath(field, 'fpml')

                        xml.set_value(field, value)

    @logged()
    def _apply_add_data_to_xml(self, xml, add_data_string=None, add_data_file=None):
        """ Apply both add_data_file and add_data_string values to the XML. """

        if add_data_file:
            add_data_file = utils.path_join(self.base_path, 'TradeData', add_data_file)

            lines = utils.read_file_contents(add_data_file)

            self._apply_add_data_string_to_xml(xml, '\n', lines)
        if add_data_string:
            if '$$' in add_data_string:
                xml_file = add_data_string[2:]
                if not os.path.exists(xml_file):
                    xml_file = utils.path_join(self.base_path, 'TradeData', xml_file[1:])
                xml = utils.read_file_contents(xml_file)
                xml = mw_xml.SWXML(xml)
                self._readdress_swxml(xml)
            else:
                self._apply_add_data_string_to_xml(xml, ';', add_data_string)

        return xml

    @logged()
    def _get_post_trade_xml(self, dvh, post_trade_event, swdml, add_data_string=None,
                            add_data_file=None, matching_data=None, position_change_xml=None, knock_out_xml=None,
                            indep_am_xml=None, exercise_number_of_options=None):
        """ Get the post trade XML for the post_trade_event. """

        product = self.parameters.get_parameter('ProductCode')

        if post_trade_event.lower() in ['amendment', 'corporate action', 'error correction']:
            self._apply_add_data_to_xml(swdml, add_data_string, add_data_file)

            if matching_data:
                self._apply_multiple_add_data_files_to_xml(swdml, matching_data)

            return swdml.print_xml()

        if post_trade_event.lower() in ['amendment', 'termination']:
            self._apply_add_data_to_xml(swdml, add_data_string, add_data_file)

            if matching_data:
                self._apply_multiple_add_data_files_to_xml(swdml, matching_data)

            return swdml.print_xml()
        if post_trade_event.lower() in ['amendment', 'extension']:
            self._apply_add_data_to_xml(swdml, add_data_string, add_data_file)

            if matching_data:
                self._apply_multiple_add_data_files_to_xml(swdml, matching_data)

            return swdml.print_xml()            

        if post_trade_event.lower() in ['amendment', 're-rate']:
            self._apply_add_data_to_xml(swdml, add_data_string, add_data_file)

            if matching_data:
                self._apply_multiple_add_data_files_to_xml(swdml, matching_data)

            return swdml.print_xml()            

        elif post_trade_event.lower() == 'exit':
            return self._get_exit_xml(dvh)

        elif post_trade_event.lower() == 'cash exercise':
            return mw_xml.get_cash_exercise_xml()

        elif post_trade_event.lower() in ['partial decrease',
                                          'partial decrease amendment',
                                          'increase',
                                          'increase amendment',
                                          'decrease',
                                          'full decrease',
                                          'full decrease amendment',
                                          'full termination',
                                          'full termination amendment',
                                          'partial termination',
                                          'partial termination amendment',
                                          'termination',
                                          'extension',
                                          'Re-rate']:

            position_change_type = mw_xml.get_position_change_type(post_trade_event)

            if position_change_xml:
                position_change_xml = utils.path_join(self.parameters.get_parameter('BasePath'), position_change_xml)
                position_change_xml = mw_xml.SWXML(position_change_xml)

                payer = swdml.get_value("//fpml:party[@id='partyA']/fpml:partyId")
                receiver = swdml.get_value("//fpml:party[@id='partyB']/fpml:partyId")

                position_change_xml.set_value("//fpml:PositionChange/fpml:equity/fpml:equitySwap/fpml:positionChangeFee/fpml:payerPartyReference", payer)
                position_change_xml.set_value("//fpml:PositionChange/fpml:equity/fpml:equitySwap/fpml:positionChangeFee/fpml:receiverPartyReference", receiver)

                position_change_xml.remove_attribute('//fpml:PositionChange', 'version')

                position_change_xml = '<?xml version="1.0" encoding="UTF-8" ?>\n\t{x}'.format(x=position_change_xml.print_xml())

            else:
                position_change_xml = self._get_position_change_xml(swdml, position_change_type, indep_am_xml=indep_am_xml)

            if matching_data:
                position_change_xml = mw_xml.PositionChangeXML(position_change_xml)

                self._apply_multiple_add_data_files_to_xml(position_change_xml, matching_data)

                position_change_xml = position_change_xml.print_xml()

            return position_change_xml

        elif post_trade_event.lower() == 'physical exercise':
            return mw_xml.get_physical_exercise_xml()

        elif post_trade_event.lower() == 'onestep physical exercise':
            return mw_xml.get_physical_exercise_xml(OneStep=True)

        elif post_trade_event.lower() == 'full exercise':
            return mw_xml.get_full_exercise_xml(swdml, product)

        elif post_trade_event.lower() == 'partial exercise':
            return mw_xml.get_partial_exercise_xml(swdml, product, exercise_number_of_options)

        elif post_trade_event.lower() == 'knockout':
            return self._get_knock_out_xml(knock_out_xml, swdml)

        else:
            raise Exception('Unsupported Post Trade Event - ' + post_trade_event)

    @logged()
    def _get_knock_out_xml(self, knock_out_xml, swdml):
        knock_out_xml = utils.path_join(self.parameters.get_parameter('BasePath'),'TradeData', knock_out_xml)
        knock_out_xml = mw_xml.SWXML(knock_out_xml)

        payer_partyid = swdml.get_value("//fpml:party[@id='partyA']/fpml:partyId")
        payer_name = swdml.get_value("//fpml:party[@id='partyA']/fpml:partyName")

        receiver_partyid = swdml.get_value("//fpml:party[@id='partyB']/fpml:partyId")
        receiver_name = swdml.get_value("//fpml:party[@id='partyB']/fpml:partyName")

        knock_out_xml.set_value("//fpml:swEquityEvents/fpml:swAccumulatorKnockOut/fpml:swEventPayment/fpml:swPayerPartyId/fpml:partyId", payer_partyid)
        knock_out_xml.set_value("//fpml:swEquityEvents/fpml:swAccumulatorKnockOut/fpml:swEventPayment/fpml:swPayerPartyId/fpml:partyName", payer_name)

        knock_out_xml.set_value("//fpml:swEquityEvents/fpml:swAccumulatorKnockOut/fpml:swEventPayment/fpml:swReceiverPartyId/fpml:partyId", receiver_partyid)
        knock_out_xml.set_value("//fpml:swEquityEvents/fpml:swAccumulatorKnockOut/fpml:swEventPayment/fpml:swReceiverPartyId/fpml:partyName", receiver_name)

        knock_out_xml.remove_attribute('//fpml:swEventNotification', 'version')

        knock_out_xml = '<?xml version="1.0" encoding="UTF-8" ?>\n\t{x}'.format(x=knock_out_xml.print_xml())
        return knock_out_xml


    @logged()
    def RetrieveMatchingAllegeID(self, User, DealId):
        """get the proxy trade id for matching trade"""
        swml = self.GetSWML(User,DealId)

        xpath = "//swStructuredTradeDetails/swWorkFlowDetails/swTradeLinks/swLinkedId"

        swml = mw_xml.SWXML(swml)

        Xpath = swml.add_namespace_to_xpath(xpath, 'fpml')

        return swml.get_value(Xpath)
        
    @logged()
    def RetrieveExitMatchingAllegeID(self, User, DealId):
        """get the proxy trade id for matching trade"""
        swml = self.GetSWML(User,DealId)

        xpath = "//swStructuredTradeDetails/swWorkFlowDetails/swTradeLinks/swBaseTradeId"

        swml = mw_xml.SWXML(swml)

        Xpath = swml.add_namespace_to_xpath(xpath, 'fpml')

        return swml.get_value(Xpath)        

    @logged()
    def GetMatchPosChangeFile(self, User, PositionChangeType, DVH=None, DealId=None, SWDMLVersion=9999.0, MatchingValFiles=None):
        if not DVH:
            DVH = self.GetDVH(DealId=DealId)

        swml = self.GetSWML(DVH=DVH)

        swdml = mw_xml.SWXML(swml)

        xml = self._get_match_position_change_xml(swdml, position_change_type = PositionChangeType.strip(' '),dvh = DVH)

        product = self.parameters.get_parameter('ProductCode')
        if MatchingValFiles and product in ['ESS' , 'EIS']:
            xml = mw_xml.PositionChangeXML(xml)

            self._apply_multiple_add_data_files_to_xml(xml, MatchingValFiles)

        filename = self._get_xml_filename(self.community.property_of_user(self.user, 'UserName'), dvh = DVH)
        utils.write_file(filename, xml.print_xml())

        self.log.info('Saved trade data in ' + filename)
        return filename


    @logged()
    def _get_position_change_xml(self,
                                 swdml,
                                 position_change_type,
                                 number_of_options=0.0,
                                 new_number_of_options=0.0,
                                 indep_am_xml=None):
        """ Get the position change XML for the SWDML. """

        product = self.parameters.get_parameter('ProductCode')

        if product == 'GenericProduct':
            mw_xml.set_generic_product_position_change(swdml, product, position_change_type)

            return swdml.print_xml()

        if product == 'Repurchase':
            mw_xml.set_generic_product_position_change(swdml, product, position_change_type)

            return swdml.print_xml()            

        amount = float(swdml.get_deal_amount(product))

        payer = swdml.get_value("//fpml:party[@id='partyA']/fpml:partyId")

        receiver = swdml.get_value("//fpml:party[@id='partyB']/fpml:partyId")

        number_of_options, new_number_of_options = mw_xml.calculate_number_of_options(position_change_type,
                                                                                      number_of_options,
                                                                                      new_number_of_options,
                                                                                      amount)
        currency = swdml.get_trade_currency()

        trade_date = time.strftime("%Y-%m-%d")
        

        position_change_xml = """<?xml version="1.0" encoding="UTF-8" ?>
        <PositionChange xmlns="http://www.fpml.org/2010/FpML-4-9"
                        xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
                        xsi:schemaLocation="http://www.fpml.org/2010/FpML-4-9 PositionChange-eqd-4-9.xsd">
        <tradeDate>{trade_date}</tradeDate>
        <positionChangeType>{pct}</positionChangeType>""".format(trade_date=trade_date,
                                                                 pct=position_change_type)
                                                                 

        if product in ['EIS', 'ESS']:
            position_change_xml += mw_xml.get_equity_swap_position_change(position_change_type,
                                                                          trade_date,
                                                                          number_of_options,
                                                                          new_number_of_options,
                                                                          currency,
                                                                          payer,
                                                                          receiver)
        elif product in ['IDS', 'SDS']:
            position_change_xml += mw_xml.get_dividend_swap_position_change(trade_date,
                                                                            number_of_options,
                                                                            new_number_of_options,
                                                                            payer,
                                                                            receiver)
        elif product in ['IVS', 'DVS', 'SVS']:
            position_change_xml += mw_xml.get_variance_swap_position_change(trade_date,
                                                                            number_of_options,
                                                                            new_number_of_options,
                                                                            payer,
                                                                            receiver)
        else:
            position_change_xml += mw_xml.get_equity_option_position_change(trade_date,
                                                                            number_of_options,
                                                                            new_number_of_options,
                                                                            currency,
                                                                            payer,
                                                                            receiver)
        if indep_am_xml:
            position_change_xml += indep_am_xml

        return position_change_xml + '</PositionChange>'

    @logged()
    def _get_exit_xml(self, dvh):
        """ Get Exit XML for the deal identified by dvh. """

        product = self.parameters.get_parameter('Product')

        exit_reason = 'Exiting trade'
        mod_trade_date = time.strftime("%Y-%m-%d")
        mod_effective_date = time.strftime("%Y-%m-%d")

        if product == 'CIX':
            swdml = self.GetSWDML(DVH=dvh)
            swdml = mw_xml.SWXML(swdml)
            mod_effective_date = swdml.get_value(
                '//fpml:creditDefaultSwap/fpml:generalTerms/fpml:effectiveDate/fpml:unadjustedDate')

        return """<?xml version="1.0"?>
                  <Exit>
                    <swModificationTradeDate>{trade_date}</swModificationTradeDate>
                    <swModificationEffectiveDate>{effective_date}</swModificationEffectiveDate>
                    <swExitReason>{reason}</swExitReason>
                  </Exit>""".format(trade_date=mod_trade_date, effective_date=mod_effective_date, reason=exit_reason)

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
    def _read_matching_data(self, MatchingDataFile=None, MatchingDataString=None):
        """ Load the matching data and return as a string. """

        if MatchingDataFile:
            return utils.read_file_contents(utils.path_join(self.base_path, 'TradeData', MatchingDataFile))
        else:
            return MatchingDataString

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
    def _calculate_matching_value(self, matching_field, matching_value):
        """ Calculate updated matching value for the matching_field. """

        if matching_field in ['VAL1', 'VAL3']:
            return str(int(matching_value) + 1)
        elif matching_field in ['VAL2', 'VAL4']:
            return str(float(matching_value) + 0.01)
        elif matching_field == 'VAL5':
            return 'MW12345{0}'.format(int(time.strftime('%Y%j%H%M%S')))

    @logged()
    def SubmitDealMatcher(self, User, ReceiverUser, CSVFilePath, xmlType="LongSWDML", xmlVersion="4.2", csvFamily="Backload", Type="NewMatch", LineNumber=None, ExpectedResult=None):
        """"Submit deal matcher CSV file trades by calling CSVtoXML and SubmitNewMatchDirectDeal API functions"""

        if '\\' in CSVFilePath[:1]:
            deal_data_file = CSVFilePath[1:]
        CSVFilePath = utils.path_join(self.base_path, '', CSVFilePath)
        lines = core.utils.read_file_into_list(CSVFilePath)
        headerRow = lines[0]

        for line_index in range(1, len(lines)):
            dataRow = lines[line_index]
            try:
                swdml = self.CSVtoXML(xmlType, xmlVersion, csvFamily, headerRow, dataRow)
            except pyapi.session.APIError as e:
                if "579" in ExpectedResult and "579" in str(e.return_code):
                    self.log.info("As Expected the XML Validation Failed due to invalid floating rate index")
                    continue
                else:
                    raise

            private_data = mw_xml.get_private_data(self.base_path)

            private_data = msxml.XML(private_data)

            recipient_xml = self._get_recipient_xml(ReceiverUser)

            MessageText = 'Create new deal in KeywordTest'

            swdml = mw_xml.SWXML(swdml)
            party_info = []
            for i in range(1, len(swdml.get_nodes('//fpml:party/fpml:partyId')) + 1):
                party = {'partyAttributeId': swdml.get_value('//fpml:party[{i}]/@id'.format(i=i)),
                         'partyId': swdml.get_value('//fpml:party[{i}]/fpml:partyId'.format(i=i)),
                         }

                party_info.append(party)

            originator, non_originator = self._get_originator_references(swdml)

            self._update_party_info(party_info, 'We', originator, False, False)
            self._update_party_info(party_info, 'Cpty', non_originator, False, False)
            for i in range(0, len(party_info)):
                swdml.set_value("//fpml:party[@id='"+ party_info[i]['partyAttributeId']+"']/fpml:partyId", party_info[i]['partyId'])

            #Generate random value for USI using epoch time and current value in SWDML
            value = swdml.get_value("//fpml:swUniqueTransactionId/fpml:swTradeId")
            swdml.set_value("//fpml:swUniqueTransactionId/fpml:swTradeId",value[:-7]+str(time.time())[5:].replace('.',''))

            self._call_api_function('SubmitNewMatchDeal',
                                          args=[swdml.print_xml(),
                                                private_data.print_xml(),
                                                recipient_xml, MessageText])

    @logged()
    def CSVtoXML(self, xmlType, xmlVersion, csvFamily, headerRow, dataRow ):
        return self._call_api_function('CSVToXML', args=[xmlType, xmlVersion, csvFamily, headerRow, dataRow] )


    @logged()
    def _check_compare_closest(self,
                               select,
                               expected_match_percent=None,
                               contract_version=None,
                               private_version=None,
                               expected_result=None,
                               dvh=None):
        """ Check the result of a call to DealCompareClosestMatch.

            select is a used for selecting the trades to compare e.g. Trade ID=123456
        """
        if not dvh:
            if not contract_version:
                contract_version = -1
            if not private_version:
                private_version = -1
            trade, = select.split(';')

            name, deal_id = trade.split('=')

            assert name == 'Trade ID', 'name is not Trade ID'

            dvh = self._deal_get_version_handle(deal_id, contract_version, private_version)

        match_xml = self._call_api_function('DealCompareClosestMatch', expected_result, args=[dvh])

        # If match_xml is not none then it's valid
        # Otherwise it must have dealt with the error in expected_result
        if match_xml:
            match_xml = msxml.XML(match_xml)

            percentage_match = match_xml.get_value('//PercentageMatch')

            if expected_match_percent == '0' and percentage_match != '0':
                raise Exception('Expected match percentage to be 0.  Actual: {actual}'.format(actual=percentage_match))
            if expected_match_percent == '<<ANY>>' or percentage_match not in ['0', '100']:
                self.log.info(('ClosestMatch% passed expected: '
                               '{expected} actual: {actual}').format(expected=expected_match_percent,
                                                                     actual=percentage_match))
            else:
                raise Exception(('Expected match percentage between 0 and 100.'
                                 ' Actual: {a}').format(a=percentage_match))

            trade_nodes = match_xml.get_nodes('//Trade')

            utils.assertTrue(len(trade_nodes) >= 2, 'Expected at least 2 trade_nodes: {t}'.format(t=trade_nodes))

    @logged()
    def _check_match_compare(self, select, checks, contract_version=None, private_version=None,
                             expected_result=None, dvh_one=None, dvh_two=None):
        """ Check the result of a call to DealCompare.

        :param select: A statement for selecting the trades to compare
                       e.g.
                       "Trade ID=123456;Trade ID=654321"
                       It should contain two deal IDs.
        :param checks: description of the checks
                       e.g.
                       "123456=c:\temp\ABCDEF.tmp;234567=c:\temp\BCDEFG.tmp"
                       Where the number is the trade ID
                       And the file is the matching file generated by GeneratingMatchingVal
        :return:
        """

        contract_version1 = -1
        contract_version2 = -1

        if contract_version:
            contract_version1, contract_version2 = contract_version.split(';')

        private_version1 = -1
        private_version2 = -1

        if private_version:
            private_version1, private_version2 = private_version.split(';')

        trade1, trade2 = select.split(';')

        if not dvh_one:
            name, deal_id_one = trade1.split('=')

            assert name == 'Trade ID', 'name is not Trade ID'

            dvh_one = self._deal_get_version_handle(deal_id_one, contract_version1, private_version1)

        if not dvh_two:
            name, deal_id_two = trade2.split('=')

            assert name == 'Trade ID', 'name is not Trade ID'

            dvh_two = self._deal_get_version_handle(deal_id_two, contract_version2, private_version2)

        match_xml = self._call_api_function('DealCompare', expected_result, args=[dvh_one, dvh_two])

        # If match_xml is not none then it's valid
        # Otherwise it must have dealt with the error in expected_result
        if match_xml:
            match_xml = msxml.XML(match_xml)

            if checks:
                self._check_match_compare_xml(match_xml, checks)

    @logged()
    def _check_match_compare_xml(self, match_xml, checks):
        """ Checks values in the matching comparison XML result. """

        product = self.parameters.get_parameter('Product')

        quantity_types = {'EIS': 'Initial Units',
                          'ESS': 'Initial Shares'}

        quantity_type = quantity_types.get(product, None)

        # Converts an xpath in the matching file to an xpath int he DealCompare result
        match_xml_id = {'//protectionTerms/calculationAmount/amount': 'Calculation Amount',
                        '//underlyer/singleUnderlyer/openUnits': quantity_type,
                        '//swExtendedTradeDetails/swEquitySwapDetails/initialUnits': quantity_type,
                        '//rateOfReturn/initialPrice/netPrice/amount': 'Initial Price',
                        '//notional/notionalAmount/amount': 'Equity Notional'}

        for check in checks.split(';'):
            deal_id, matching_file = check.split('=')

            matching_data = utils.read_file_contents(matching_file)

            new_checks = []
            for line in matching_data.split('\n'):
                line = self.support._convert_set_to_check(line)

                xpath, expected = line.split('==')

                xpath = ('//Trade[tradeId="{trade_id}"]'
                         '/swTemplatedField[@id="{id}"]=={expected}').format(trade_id=deal_id,
                                                                             id=match_xml_id[xpath],
                                                                             expected=expected)
                new_checks.append(xpath)

            match_xml.check_xml(';'.join(new_checks))

    @logged()
    def _apply_multiple_add_data_files_to_xml(self, xml, add_data_files):
        """ Applies multiple add data files to the XML.

            XML modifications in this style are provided in matching tests.
        """

        if add_data_files:
            for add_data_file in add_data_files.split(';'):
                file_type, filename = add_data_file.split('=')

                # If the xml is PrivateData but the filename is not
                if xml.has_node('//PrivateData') and file_type not in ['PrivateDataFile', 'PrivateDataFileComplete']:
                    continue

                self._apply_add_data_file_to_xml(xml, filename)

    @logged()
    def _apply_add_data_file_to_xml(self, xml, add_data_file):
        """ Apply a single add_data_file to the XML. """

        if '\\' in add_data_file[:1]:
            add_data_file = add_data_file[1:]

        add_data_file = utils.path_join(self.base_path, 'TradeData', add_data_file)

        add_data_string = utils.read_file_contents(add_data_file)

        add_data_string = add_data_string.split('\n')

        self.log.info('add_data_string: {data}'.format(data=add_data_string))

        utils.assertNoneinList(['', ';'],
                               add_data_string,
                               'The file {f} contains blank lines or semi colons'.format(f=add_data_file))

        for a in add_data_string:
            try:
                a = self.support._replace_lebic_from_le_name(a)
                if a.split(',')[0] not in ['CreateNode', 'SetNode', 'RemoveNode', 'InsertFragmentUnder',
                                           'ImportFragmentAfter', 'SetAttribute', 'InsertFragmentBefore']:
                    # Split on the last equals character, in case the xpath contains an attribute
                    field, value = a.rsplit('=', 1)

                    if field in ['partyA', 'partyB', 'partyC', 'partyD', 'partyE']:
                        self._replace_party_for_le(xml, field, value)

                    elif field not in ['SenderLE', 'ReceiverLE', 'PrimeBrokerLE', 'NewRemainingLE', 'IncomingLE',
                                       'OutgoingLE', 'RemainingLE', 'Main|My Entity A', 'Main|Counterparty A']:
                        field = xml.add_namespace_to_xpath(field, 'fpml')

                        xml.set_value(field, value)
                else:
                    xml.modify(a)
            except msxml.NodeDoesNotExist as e:
                self.log.error('Node not set because it does not exist: {e}'.format(e=e.message))

    @logged()
    def _get_match_position_change_xml(self, swdml, position_change_type, dvh):
        """ Get matching position change XML. """

        new_number_of_options = int(swdml.get_value('//fpml:swEquitySwapDetails/fpml:initialUnits'))

        if position_change_type.lower() == 'increase':
            return self._get_position_change_xml(swdml, 'Increase', 1, new_number_of_options + 1)
        elif position_change_type.lower() == 'increase amendment':
            return self._get_position_change_xml(swdml, 'IncreaseAmendment', 2, new_number_of_options + 2)
        elif position_change_type.lower() == 'full termination':
            return self._get_position_change_xml(swdml, 'FullTermination', 0, new_number_of_options)
        elif position_change_type.lower() == 'termination':
            return self._get_position_change_xml(swdml, 'Termination', 0, new_number_of_options)
        elif position_change_type.lower() == 'extension':
            return self._get_position_change_xml(swdml, 'Extension', 0, new_number_of_options)    
        elif position_change_type.lower() == 're-rate':
            return self._get_position_change_xml(swdml, 'Re-rate', 0, new_number_of_options)            
        elif position_change_type.lower() == 'partial termination':
            return self._get_position_change_xml(swdml, 'PartialTermination', 1, new_number_of_options - 1)
        elif position_change_type.lower() == "full termination amendment":
            XPath = "//swExtendedTradeDetails/swEquitySwapDetails/initialUnits"
            XPath = swdml.add_namespace_to_xpath(XPath, 'fpml')

            NewNumberOfOptions = swdml.get_value(XPath)
            NumberOfOptions = "0"
            return self._get_position_change_xml(swdml=swdml, position_change_type='FullTerminationAmendment',number_of_options= NumberOfOptions, new_number_of_options= NewNumberOfOptions)
        elif position_change_type.lower() == "amendment":
            swdml = self.GetSWDML(DVH = dvh)
            swdml = mw_xml.SWXML(swdml)
            return swdml.print_xml()
        else:
            raise NotImplementedError

    @logged()
    def _get_broker_recipients_xml_from_receiver_users(self, receiver_user_1, receiver_user_2):
        """ Work out the broker recipients by receiver users. """

        recipient_1_xml = self._get_recipient_xml(receiver_user_1, recipient_id='_1', include_xml_tag=False)

        recipient_2_xml = self._get_recipient_xml(receiver_user_2, recipient_id='_2', include_xml_tag=False)

        return '<Recipients>{r1}{r2}</Recipients>'.format(r1=recipient_1_xml, r2=recipient_2_xml)

    @logged()
    def _readdress_clearing_broker(self, swbml, clearing_broker_le):
        """ Readdress values of clearing broker. """

        if clearing_broker_le and swbml.has_node('//swml:swbClearingBroker'):
            lebic = self.community.property_of_legal_entity(clearing_broker_le, 'LEBIC')
            le_name = self.community.property_of_legal_entity(clearing_broker_le, 'LEName')
            swbml.set_value('//swml:swbClearingBroker/swml:partyId', lebic)
            swbml.set_value('//swml:swbClearingBroker/swml:partyName', le_name)
            #count the total allocation tags in SWBML
            allo_tag_count= len(swbml.get_nodes('//swml:swbAllocation'))
            if swbml.has_node('//swml:swbAllocation') and allo_tag_count >1:
                for i in range(1, 3):
                    le = 'ALLOC_LE_{i}_3'.format(i=i)
                    lebic = self.community.property_of_legal_entity(le, 'LEBIC')
                    le_name = self.community.property_of_legal_entity(le, 'LEName')

                    parent_node = '//swml:swbAllocation[{i}]/swml:swbClearingBroker/'.format(i=i)
                    swbml.set_value(parent_node + 'swml:partyId', lebic)
                    swbml.set_value(parent_node + 'swml:partyName', le_name)

    @logged()
    def _get_broker_recipients_xml_from_le_mapping(self, le_mapping):
        """ Work out the broker recipients by le mapping value.

            Where mapping looks like 'partyA=Sender;partyB=Receiver'
        """
        le1, le2 = le_mapping.split(';')

        participant1, user1 = le1.split('=')

        participant2, user2 = le2.split('=')

        utils.assertEqual(participant1, 'partyA')

        utils.assertEqual(participant2, 'partyB')

        participant_id_1 = self.community.get_participant_property_of_user(user1, 'ShortPartName')

        user_id_1 = self.community.property_of_user(user1, 'LongUserName')

        participant_id_2 = self.community.get_participant_property_of_user(user2, 'ShortPartName')

        user_id_2 = self.community.property_of_user(user2, 'LongUserName')

        return """<Recipients>
                    <Recipient id="one">
                      <ParticipantId>{p1}</ParticipantId>
                      <UserId>{u1}</UserId>
                    </Recipient>
                    <Recipient id="two">
                      <ParticipantId>{p2}</ParticipantId>
                      <UserId>{u2}</UserId>
                    </Recipient>
                  </Recipients>""".format(p1=participant_id_1, u1=user_id_1, p2=participant_id_2, u2=user_id_2)

    @logged()
    def _readdress_clearing_house(self, swxml, api_le_mapping=None):
        """ Readdress clearing house. """

        if swxml.has_node('//swml:swClearingHouse'):
            lebic = self.community.property_of_legal_entity('CH', 'LEBIC')
            le_name = self.community.property_of_legal_entity('CH', 'LEName')
            swxml.set_value("//swml:swClearingHouse/swml:partyId", lebic)
            swxml.set_value("//swml:swClearingHouse/swml:partyName", le_name)
        if api_le_mapping:
            add_data_parties = utils.name_value_pair_to_dictionary(api_le_mapping, ';', '=')
            for party_id, alias_ in add_data_parties.iteritems():
                self._replace_party_for_le(swxml, party_id, alias_)
            
    @logged()
    def _brokered_deal_get_info(self, broker_deal_id):
        """ Return brokered deal info. """

        return self._call_api_function('BrokeredDealGetInfo', args=[broker_deal_id])

    @logged()
    def _construct_participant_info_query_xml(self, query, users, books, bics, version, **kwargs):
        """ Construct particiapnt info query XML. """

        if self._latest_sdapi_query(query):
            xml = self._construct_new_participant_info_query_xml(query, users, books, bics, version, **kwargs)
        else:
            xml = self._construct_old_participant_info_query_xml(query, users, books, **kwargs)

        return xml

    @logged()
    def _construct_old_participant_info_query_xml(self, query, users, books, **kwargs):

        xml = """<?xml version="1.0"?>
                    <ParticipantInfoQuery>"""

        if users:
            xml += '<Users>\n'

            for user in users.split(';'):
                xml += '<User>{user}</User>\n'.format(user=user)

            xml += '</Users>\n'

        if books:
            xml += '<Books>\n'

            for book in books.split(';'):
                xml += '<Book>{book}</Book>\n'.format(book=book)

            xml += '</Books>\n'

        for key in kwargs:
            xml += '<{key}>{value}</{key}>\n'.format(key=key, value=kwargs[key])

        xml += """  <Query>{query}</Query>
                 </ParticipantInfoQuery>""".format(query=query)

        return xml

    @logged()
    def _construct_new_participant_info_query_xml(self, query, users, books, bics, version, **kwargs):
        """ Construct particiapnt info query XML. """

        xml = """<?xml version="1.0"?>
                    <sdapi_participantInfoQuery>
                    <sdapi_version>{version}</sdapi_version>
                    """.format(version=version)

        if users:
            xml += '<sdapi_users>\n'

            for user in users.split(';'):
                xml += """<sdapi_user>
                        <sdapi_userName>{user}</sdapi_userName>
                       </sdapi_user>""".format(user=user)

            xml += '</sdapi_users>\n'

        if books:
            xml += '<sdapi_books>\n'

            for book in books.split(';'):
                xml += """<sdapi_book>
                        <sdapi_bookName>{book}</sdapi_bookName>
                        </sdapi_book>""".format(book=book)

            xml += '</sdapi_books>\n'

        if bics:

            xml += '<sdapi_legalEntities>\n'

            for bic in bics.split(';'):
                xml += """<sdapi_legalEntity>
                        <sdapi_BIC>{bic}</sdapi_BIC>
                        </sdapi_legalEntity>
                        </sdapi_legalEntities>""".format(bic=bic)


        for key in kwargs:
            xml += '<{key}>{value}</{key}>\n'.format(key=key, value=kwargs[key])

        xml += """  <sdapi_queryType>{query}</sdapi_queryType>
                 </sdapi_participantInfoQuery>""".format(query=query)

        return xml

    @logged()
    def _compose_ccscml(self,
                        update_clearing_action,
                        deal_id,
                        add_clearing_text,
                        clear_sender_le,
                        clear_receiver_le,
                        contract_version='-1',
                        package_childIds=None):

        scml = {}
        stimestamp = time.strftime("%d/%m/%Y", time.gmtime())
        scml['StatusUpdate'] = """<SCML version="1.0">
                                <StatusUpdate>
                                <ClearingServicePartyATradeReference>{d}_{cv}_0</ClearingServicePartyATradeReference>
                                <ClearingServicePartyBTradeReference>{d}_{cv}_0</ClearingServicePartyBTradeReference>
                                <ClearingServicePartyAStatusUpdate>{clearing_text}</ClearingServicePartyAStatusUpdate>
                                <ClearingServicePartyBStatusUpdate>{clearing_text}</ClearingServicePartyBStatusUpdate>
                                </StatusUpdate>
                                <MatchingService>SWIRE</MatchingService>
                                <MatchingServiceTradeReference>{d}-{cv}</MatchingServiceTradeReference>
                                </SCML>""".format(d=deal_id, cv=contract_version,
                                                  clearing_text=add_clearing_text)

        scml['AcceptClear'] = """<SCML version="1.0">
                                <Accept>
                                <ClearingServicePartyATradeReference>{d}_{cv}_0</ClearingServicePartyATradeReference>
                                <ClearingServicePartyBTradeReference>{d}_{cv}_0</ClearingServicePartyBTradeReference>
                                <AcceptText>{clearing_text}</AcceptText>
                                </Accept>
                                <MatchingService>SWIRE</MatchingService>
                                <MatchingServiceTradeReference>{d}-{cv}</MatchingServiceTradeReference>
                                </SCML>""".format(d=deal_id, cv=contract_version,
                                                  clearing_text=add_clearing_text)
        scml['RejectClear'] = """<SCML version="1.0">
                                <Reject>
                                <RejectReason>
                                <ReasonCode>42</ReasonCode>
                                <ReasonText>{clearing_text}</ReasonText>
                                </RejectReason>
                                </Reject>
                                <MatchingService>SWIRE</MatchingService>
                                <MatchingServiceTradeReference>{d}-{cv}</MatchingServiceTradeReference>
                                </SCML>""".format(d=deal_id, cv=contract_version,
                                                  clearing_text=add_clearing_text)
        scml['AcceptDeClear'] = """<SCML version="1.0">
                                <AcceptDeclear/>
                                <MatchingService>SWIRE</MatchingService>
                                <MatchingServiceTradeReference>{d}-{cv}</MatchingServiceTradeReference>
                                </SCML>""".format(d=deal_id, cv=contract_version)
        scml['RejectDeClear'] = """<SCML version="1.0">
                                RejectDeclear>
                                <RejectReason>
                                <ReasonCode>42</ReasonCode>
                                <ReasonText>{clearing_text}</ReasonText>
                                </RejectReason>
                                </RejectDeclear>
                                <MatchingService>SWIRE</MatchingService>
                                <MatchingServiceTradeReference>{d}-{cv}</MatchingServiceTradeReference>
                                </SCML>""".format(d=deal_id, cv=contract_version,
                                                  clearing_text=add_clearing_text)
        scml['AcceptDeReClear'] = """<SCML version="1.0">
                                   <AcceptDereclear>
                                   <ClearingServicePartyATradeReference>{d}_{cv}_0</ClearingServicePartyATradeReference>
                                   <ClearingServicePartyBTradeReference>{d}_{cv}_0</ClearingServicePartyBTradeReference>
                                   <AcceptText>{clearing_text}</AcceptText>
                                   </AcceptDereclear>
                                   <MatchingService>SWIRE</MatchingService>
                                   <MatchingServiceTradeReference>{d}-{cv}</MatchingServiceTradeReference>
                                   </SCML>""".format(d=deal_id, cv=contract_version,
                                                     clearing_text=add_clearing_text)
        scml['RejectDeReClear'] = """<SCML version="1.0">
                                    <RejectDereclear>
                                    <RejectReason>
                                    <ReasonCode>42</ReasonCode>
                                    <ReasonText>{clearing_text}</ReasonText>
                                    </RejectReason>
                                    </RejectDereclear>
                                    <MatchingService>SWIRE</MatchingService>
                                    <MatchingServiceTradeReference>{d}-{cv}</MatchingServiceTradeReference>
                                    </SCML>""".format(d=deal_id, cv=contract_version,
                                                      clearing_text=add_clearing_text)
        if update_clearing_action == 'AcceptClear_DF':
            sender_lename = self.community.property_of_legal_entity(clear_sender_le, 'LEName')
            sender_lebic = self.community.lebic_from_le_name(sender_lename)
            receiver_lename = self.community.property_of_legal_entity(clear_receiver_le, 'LEName')
            receiver_lebic = self.community.lebic_from_le_name(receiver_lename)
            scml['AcceptClear_DF'] = """<SCML version="1.0">
                                        <Accept>
                                        <ClearingServicePartyATradeReference>{deal_id}-{cv}</ClearingServicePartyATradeReference>
                                        <ClearingServicePartyBTradeReference>{deal_id}-{cv}</ClearingServicePartyBTradeReference>
                                        <RegulatoryReportingUpdate>
                                        <ClearingServicePartyUpdate>
                                        <LegalEntityID>{sender_lebic}</LegalEntityID>
                                        <ClearedTradeUSI>
                                        <Issuer issuerIdScheme="http://www.fpml.org/coding-scheme/external/cftc/issuer-identifier">101TESTDEA </Issuer>
                                        <TradeID tradeIdScheme="http://www.fpml.org/coding-scheme/external/unique-transaction-identifier">{sender_lebic}{deal_id}{stimestamp}Sender</TradeID>
                                        </ClearedTradeUSI>
                                        <ClearedTradeTimestamp>{stimestamp}</ClearedTradeTimestamp>
                                        </ClearingServicePartyUpdate>
                                        <ClearingServicePartyUpdate>
                                        <LegalEntityID>{receiver_lebic}</LegalEntityID>
                                        <ClearedTradeUSI>
                                        <Issuer issuerIdScheme="http://www.fpml.org/coding-scheme/external/cftc/issuer-identifier">101TESTDEA</Issuer>
                                        <TradeID tradeIdScheme="http://www.fpml.org/coding-scheme/external/unique-transaction-identifier">{receiver_lebic}{deal_id}{stimestamp}Receiver</TradeID>
                                        </ClearedTradeUSI>
                                        <ClearedTradeTimestamp>{stimestamp}</ClearedTradeTimestamp>
                                        </ClearingServicePartyUpdate>
                                            </RegulatoryReportingUpdate>
                                            <AcceptText>LCH_21889197_CLEARED</AcceptText>
                                        </Accept>
                                        <MatchingService>SWIRE</MatchingService>
                                        <MatchingServiceTradeReference>{deal_id}-{cv}</MatchingServiceTradeReference>
                                        </SCML>""".format(deal_id=deal_id, cv=contract_version,
                                                          sender_lebic=sender_lebic,
                                                          receiver_lebic=receiver_lebic, stimestamp=stimestamp)
        elif update_clearing_action == 'AcceptClear_UTI':
            sender_lename = self.community.property_of_legal_entity(clear_sender_le, 'LEName')
            sender_lebic = self.community.lebic_from_le_name(sender_lename)
            receiver_lename = self.community.property_of_legal_entity(clear_receiver_le, 'LEName')
            receiver_lebic = self.community.lebic_from_le_name(receiver_lename)
            scml['AcceptClear_UTI'] = """<SCML version="1.0">
                                        <Accept>
                                        <ClearingServiceLETradeReference>
                                        <LegalEntityID>{sender_lebic}</LegalEntityID>
                                        <TradeReference>T42013072200007T360000007023258E</TradeReference>
                                        </ClearingServiceLETradeReference>
                                        <ClearingServiceLETradeReference>
                                        <LegalEntityID>{receiver_lebic}</LegalEntityID>
                                        <TradeReference>T42013072200007T320000007023257E</TradeReference>
                                        </ClearingServiceLETradeReference>
                                        <ClearingServiceLEStatusUpdate>
                                        <LegalEntityID>{sender_lebic}</LegalEntityID>
                                        <StatusMessage>AFFIRMED</StatusMessage>
                                        </ClearingServiceLEStatusUpdate>
                                        <ClearingServiceLEStatusUpdate>
                                        <LegalEntityID>{receiver_lebic}</LegalEntityID>
                                        <StatusMessage>AFFIRMED</StatusMessage>
                                        </ClearingServiceLEStatusUpdate>
                                        <RegulatoryReportingUpdate>
                                        <ClearingServicePartyUpdate>
                                        <LegalEntityID>{sender_lebic}</LegalEntityID>
                                        <ClearedTradeUSI>
                                        <Issuer issuerIdScheme="http://www.fpml.org/coding-scheme/external/cftc/issuer-identifier">1010000236</Issuer>
                                        <TradeID tradeIdScheme="http://www.fpml.org/coding-scheme/external/unique-transaction-identifier">ClearedUSI{deal_id}A1</TradeID>
                                        </ClearedTradeUSI>
                                        <ClearedTradeUTI>
                                        <Issuer issuerIdScheme="http://www.fpml.org/coding-scheme/external/issuer-identifier">ClearedUTIBankA</Issuer>
                                        <TradeID tradeIdScheme="http://www.fpml.org/coding-scheme/external/unique-transaction-identifier">ClearedUTI{deal_id}A1</TradeID>
                                        </ClearedTradeUTI>
                                        <ClearedTradeTimestamp>{stimestamp}</ClearedTradeTimestamp>
                                        </ClearingServicePartyUpdate>
                                        <ClearingServicePartyUpdate>
                                        <LegalEntityID>{receiver_lebic}</LegalEntityID>
                                        <ClearedTradeUSI>
                                        <Issuer issuerIdScheme="http://www.fpml.org/coding-scheme/external/cftc/issuer-identifier">104BAA101B</Issuer>
                                        <TradeID tradeIdScheme="http://www.fpml.org/coding-scheme/external/unique-transaction-identifier">ClearedUSI{deal_id}B1</TradeID>
                                        </ClearedTradeUSI>
                                        <ClearedTradeUTI>
                                        <Issuer issuerIdScheme="http://www.fpml.org/coding-scheme/external/issuer-identifier">ClearedUTIBankB</Issuer>
                                        <TradeID tradeIdScheme="http://www.fpml.org/coding-scheme/external/unique-transaction-identifier">ClearedUTI{deal_id}B1</TradeID>
                                        </ClearedTradeUTI>
                                        <ClearedTradeTimestamp>{stimestamp}</ClearedTradeTimestamp>
                                        </ClearingServicePartyUpdate>
                                        </RegulatoryReportingUpdate>
                                        <AcceptText>Trade approved</AcceptText>
                                        </Accept>
                                        <MatchingService>SWIRE</MatchingService>
                                        <MatchingServiceTradeReference>{deal_id}-{cv}</MatchingServiceTradeReference>
                                        </SCML>""".format(deal_id=deal_id, cv=contract_version,
                                                          sender_lebic=sender_lebic,
                                                          receiver_lebic=receiver_lebic, stimestamp=stimestamp)
        elif update_clearing_action == 'AcceptClear_USI':
            sender_lename = self.community.property_of_legal_entity(clear_sender_le, 'LEName')
            sender_lebic = self.community.lebic_from_le_name(sender_lename)
            receiver_lename = self.community.property_of_legal_entity(clear_receiver_le, 'LEName')
            receiver_lebic = self.community.lebic_from_le_name(receiver_lename)
            scml['AcceptClear_USI'] = """<SCML version="1.0">
                                        <Accept>
                                        <ClearingServiceLETradeReference>
                                        <LegalEntityID>{sender_lebic}</LegalEntityID>
                                        <TradeReference>T42013072200007T360000007023258E</TradeReference>
                                        </ClearingServiceLETradeReference>
                                        <ClearingServiceLETradeReference>
                                        <LegalEntityID>{receiver_lebic}</LegalEntityID>
                                        <TradeReference>T42013072200007T320000007023257E</TradeReference>
                                        </ClearingServiceLETradeReference>
                                        <ClearingServiceLEStatusUpdate>
                                        <LegalEntityID>{sender_lebic}</LegalEntityID>
                                        <StatusMessage>AFFIRMED</StatusMessage>
                                        </ClearingServiceLEStatusUpdate>
                                        <ClearingServiceLEStatusUpdate>
                                        <LegalEntityID>{receiver_lebic}</LegalEntityID>
                                        <StatusMessage>AFFIRMED</StatusMessage>
                                        </ClearingServiceLEStatusUpdate>
                                        <RegulatoryReportingUpdate>
                                        <ClearingServicePartyUpdate>
                                        <LegalEntityID>{sender_lebic}</LegalEntityID>
                                        <ClearedTradeUSI>
                                        <Issuer issuerIdScheme="http://www.fpml.org/coding-scheme/external/cftc/issuer-identifier">1010000236</Issuer>
                                        <TradeID tradeIdScheme="http://www.fpml.org/coding-scheme/external/unique-transaction-identifier">ClearedUSIBankA1</TradeID>
                                        </ClearedTradeUSI>
                                        </ClearingServicePartyUpdate>
                                        <ClearingServicePartyUpdate>
                                        <LegalEntityID>{receiver_lebic}</LegalEntityID>
                                        <ClearedTradeUSI>
                                        <Issuer issuerIdScheme="http://www.fpml.org/coding-scheme/external/cftc/issuer-identifier">1010000236</Issuer>
                                        <TradeID tradeIdScheme="http://www.fpml.org/coding-scheme/external/unique-transaction-identifier">ClearedUSIBankB1</TradeID>
                                        </ClearedTradeUSI>
                                        </ClearingServicePartyUpdate>
                                        </RegulatoryReportingUpdate>
                                        <AcceptText>Trade approved</AcceptText>
                                        </Accept>
                                        <MatchingService>SWIRE</MatchingService>
                                        <MatchingServiceTradeReference>{deal_id}-{cv}</MatchingServiceTradeReference>
                                        </SCML>""".format(deal_id=deal_id, cv=contract_version,
                                                          sender_lebic=sender_lebic,
                                                          receiver_lebic=receiver_lebic, stimestamp=stimestamp)
        elif update_clearing_action == 'AcceptClear_ProductID':
            sender_lename = self.community.property_of_legal_entity(clear_sender_le, 'LEName')
            sender_lebic = self.community.lebic_from_le_name(sender_lename)
            receiver_lename = self.community.property_of_legal_entity(clear_receiver_le, 'LEName')
            receiver_lebic = self.community.lebic_from_le_name(receiver_lename)
            scml['AcceptClear_ProductID'] = """<SCML version="1.0">
                                            <Accept>
                                            <ClearingServicePartyATradeReference>{deal_id}-{cv}</ClearingServicePartyATradeReference>
                                            <ClearingServicePartyBTradeReference>{deal_id}-{cv}</ClearingServicePartyBTradeReference>
                                            <ClearingPartiesUpdate>
                                            <PartyUpdate>
                                            <LegalEntityID>{sender_lebic}</LegalEntityID>
                                            <ClearingHouseProductID>IRS-{deal_id}</ClearingHouseProductID>
                                            </PartyUpdate>
                                            <PartyUpdate>
                                            <LegalEntityID>{receiver_lebic}</LegalEntityID>
                                            <ClearingHouseProductID>IRS-{deal_id}</ClearingHouseProductID>
                                            </PartyUpdate>
                                            </ClearingPartiesUpdate>
                                            <AcceptText>Accepted with Product ID</AcceptText>
                                            </Accept>
                                            <MatchingService>SWIRE</MatchingService>
                                            <MatchingServiceTradeReference>{deal_id}-{cv}</MatchingServiceTradeReference>
                                            </SCML>""".format(deal_id=deal_id, cv=contract_version,
                                                              sender_lebic=sender_lebic, receiver_lebic=receiver_lebic)
        elif update_clearing_action == 'AcceptClear_Package':
            sender_lename = self.community.property_of_legal_entity(clear_sender_le, 'LEName')
            sender_lebic = self.community.lebic_from_le_name(sender_lename)
            receiver_lename = self.community.property_of_legal_entity(clear_receiver_le, 'LEName')
            receiver_lebic = self.community.lebic_from_le_name(receiver_lename)
            dealid1,dealid2 = package_childIds.split(';')
            scml['AcceptClear_Package'] = """<SCML version="1.0">
                                            <Accept>
                                            <ClearingServiceLETradeReference>
                                            <LegalEntityID>{sender_lebic}</LegalEntityID>
                                            <TradeReference>{dealid1}</TradeReference>
                                            </ClearingServiceLETradeReference>
                                            <ClearingServiceLETradeReference>
                                            <LegalEntityID>{receiver_lebic}</LegalEntityID>
                                            <TradeReference>{dealid1}</TradeReference>
                                            </ClearingServiceLETradeReference>
                                            <ClearingServiceLEStatusUpdate>
                                            <LegalEntityID>{sender_lebic}</LegalEntityID>
                                            <StatusMessage>Cleared and registered </StatusMessage>
                                            </ClearingServiceLEStatusUpdate>
                                            <ClearingServiceLEStatusUpdate>
                                            <LegalEntityID>{receiver_lebic}</LegalEntityID>
                                            <StatusMessage>Cleared and registered </StatusMessage>
                                            </ClearingServiceLEStatusUpdate>
                                            <AcceptText>{clearing_text}</AcceptText>
                                            <MatchingServiceTradeReference>{dealid1}-{cv}</MatchingServiceTradeReference>
                                            </Accept>
                                            <Accept>
                                            <ClearingServiceLETradeReference>
                                            <LegalEntityID>{sender_lebic}</LegalEntityID>
                                            <TradeReference>{dealid2}</TradeReference>
                                            </ClearingServiceLETradeReference>
                                            <ClearingServiceLETradeReference>
                                            <LegalEntityID>{receiver_lebic}</LegalEntityID>
                                            <TradeReference>{dealid2}</TradeReference>
                                            </ClearingServiceLETradeReference>
                                            <ClearingServiceLEStatusUpdate>
                                            <LegalEntityID>{sender_lebic}</LegalEntityID>
                                            <StatusMessage>Cleared and registered </StatusMessage>
                                            </ClearingServiceLEStatusUpdate>
                                            <ClearingServiceLEStatusUpdate>
                                            <LegalEntityID>{receiver_lebic}</LegalEntityID>
                                            <StatusMessage>Cleared and registered </StatusMessage>
                                            </ClearingServiceLEStatusUpdate>
                                            <AcceptText>{clearing_text}</AcceptText>
                                            <MatchingServiceTradeReference>{dealid2}-{cv}</MatchingServiceTradeReference>
                                            </Accept>
                                            <MatchingService>SWIRE</MatchingService>
                                             <MatchingServiceTradeReference>{deal_id}-{cv}</MatchingServiceTradeReference>
                                            </SCML>""".format(deal_id=deal_id, cv=contract_version,sender_lebic=sender_lebic,
                                                              receiver_lebic=receiver_lebic,clearing_text=add_clearing_text,dealid1=dealid1,dealid2=dealid2)
        elif update_clearing_action == 'RejectClear_Package':
            dealid1,dealid2 = package_childIds.split(';')
            scml['RejectClear_Package'] = """<SCML version ="1.0">
                                            <Reject>
                                            <RejectReason>
                                            <ReasonCode>04</ReasonCode>
                                            <ReasonText>{clearing_text}</ReasonText>
                                            </RejectReason>
                                            <MatchingServiceTradeReference>{dealid1}-{cv}</MatchingServiceTradeReference>
                                            </Reject>
                                            <Reject>
                                            <RejectReason>
                                            <ReasonCode>08</ReasonCode>
                                            <ReasonText>{clearing_text}</ReasonText>
                                            </RejectReason>
                                            <MatchingServiceTradeReference>{dealid2}-{cv}</MatchingServiceTradeReference>
                                            </Reject>
                                            <MatchingService>SWIRE</MatchingService>
                                            <MatchingServiceTradeReference>{deal_id}-{cv}</MatchingServiceTradeReference>
                                            </SCML>""".format(deal_id=deal_id, cv=contract_version,clearing_text=add_clearing_text,dealid1=dealid1,dealid2=dealid2)


        return scml[update_clearing_action]

    @logged()
    def _check_api_version(self):
        """
        Checks the actual api version and the expected api version match
        """
        actual_version = self._call_api_function('GetLibraryVersionEx',
                                                 args=[])

        expected_version = self.parameters.get_parameter('APIClientVersion')
        utils.assertEqual(actual_version, expected_version)

    @logged()
    def _check_single_report(self, deal_id, checks, expected_result):
        """ Checks a single report after first checking we have been notified about the report. """

        if checks:
            self._check_report_notification(deal_id, checks, expected_result)

            status = utils.nvp_get_value(checks, 'Status', ';', '=')
            if status in ['Warning', 'Caution']:
                # For Credit status in Notification is Warning but status in report history is Completed
                checks_ = utils.name_value_pair_to_dictionary(checks, ';', '=')
                checks_['Status'] = 'Completed'
                checks = utils.dictionary_to_name_value_pair(checks_, ';', '=')
            self._find_matching_report(deal_id, checks, expected_result)

    @logged()
    def _check_report_notification(self, deal_id, checks, expected_result):
        """ Check the report info notification for the specified checks. """

        if checks.lower() == 'blank' and expected_result is None:
            self.log.info('Not checking report notification as checks are blank.')
            return

        check_dictionary = {}
        for check in checks.split(';'):
            if checks.lower() != 'blank':
                key, value = check.split('=')

                check_dictionary[self._report_column_name(key)] = value

        check_dictionary['dealId'] = deal_id
        check_dictionary['newState'] = swig_pyapi.SWDS_ReportInfo

        notification_checks = ';'.join(['{k}={v}'.format(k=k, v=v) for k, v in check_dictionary.iteritems()])

        if expected_result == 'report not found':
            expected_notification_result = self.parameters.get_parameter('APICODE-0_NOTI')
        else:
            expected_notification_result = None

        _timeout = self.session.timeout
        if 'Status' in check_dictionary and check_dictionary['Status'] in ['Repository Received',
                                                                           'Completed',
                                                                           'Warning']:
            self.session.timeout = 400  # 6 minutes + a bit extra
        else:
            self.session.timeout = 100
        self._check_notification(notification_checks, expected_result=expected_notification_result,
                                 maxtime=self.session.timeout, timeout=self.session.timeout)
        self.session.timeout = _timeout

    @logged()
    def _deal_get_reporting_status(self, deal_id, regime, regulator, venue):
        """ Call DealGetReportingStatus and return the result. """

        xml = """<?xml version ="1.0"?>
                 <ReportingStatusQuery>
                   <deals>
                     <tradeId>{deal_id}</tradeId>
                   </deals>
                   <reportRegime>{regime}</reportRegime>
                   <regulator>{regulator}</regulator>
                   <reportVenue>{venue}</reportVenue>
                 </ReportingStatusQuery>""".format(deal_id=deal_id,
                                                   regime=regime,
                                                   regulator=regulator,
                                                   venue=venue)

        return self._call_api_function('DealGetReportingStatus', args=[xml, 0])

    @logged()
    def _get_report_history(self, deal_id):
        """ Get reporting status for the deal_id. """

        headers = self.session.report_csv_columns

        reports = []

        reports += self._deal_get_reporting_status(deal_id, 'DF', 'CFTC', 'DTCC SDR').split('\n')
        reports += self._deal_get_reporting_status(deal_id, 'JFSA', 'JFSA', 'JTR').split('\n')
        reports += self._deal_get_reporting_status(deal_id, 'EMIR', 'ESMA', 'DTCC ETR').split('\n')
        reports += self._deal_get_reporting_status(deal_id, 'HKMA', 'HKMA', 'DTCC HKTR').split('\n')
        reports += self._deal_get_reporting_status(deal_id, 'HKMA', 'HKMA', 'HKTR DIRECT').split('\n')
        reports += self._deal_get_reporting_status(deal_id, 'ASIC', 'ASIC', 'DTCC AUTR').split('\n')
        reports += self._deal_get_reporting_status(deal_id, 'MAS', 'MAS', 'DTCC SGTR').split('\n')
        reports += self._deal_get_reporting_status(deal_id, 'CAN', 'CAN', 'DTCC CTR').split('\n')

        if self.products.is_rates_product(self.parameters.get_parameter('Product')):
            regulator = 'Rates'
        elif self.products.is_equity_product(self.parameters.get_parameter('Product')):
            regulator = 'Equity'
        elif self.products.is_credit_product(self.parameters.get_parameter('Product')):
            regulator = 'Credit'
        elif self.parameters.get_parameter('Product') == 'Generic Product':
            regulator = None
        else:
            raise utils.AutoAssertionError(self.parameters.get_parameter('Product'), '', 'Unknown product')

        if regulator:
            reports += self._deal_get_reporting_status(deal_id, 'ODRF', regulator, 'DTCC GTR').split('\n')

        if self.products.is_equity_product(self.parameters.get_parameter('Product')):
            reports += self._deal_get_reporting_status(deal_id, 'DF ODRF', 'CFTC', 'DTCC SDR').split('\n')

        # Remove blank rows from the report
        reports = filter(None, reports)

        # Convert the result to a list of dictionaries
        result = []
        for report in reports:
            columns = report.split(',')
            result.append({headers[i]: columns[i] for i in range(0, len(headers))})

        return result

    @logged()
    def _export_report_history(self, deal_id):
        """ Export report history as a csv file. """

        export_filename = self.logger.instance.get_csv_filename('REPORT_EXPORT')

        results = self._get_report_history(deal_id)
        headers = self.session.report_csv_columns

        with open(export_filename, 'wt') as f:
            f.write(','.join(headers) + '\n')

            for result in results:
                row = ','.join([result[header] for header in headers])
                f.write(row + '\n')

        return export_filename

    @logged()
    def _report_column_name(self, process_sheet_name):
        """ Get the report CSV column name for a process sheet name of a report column. """

        names = {'MW Trade ID': 'TradeID',
                 'MW Version': 'MajorVersion',
                 'MW Minor': 'MinorVersion',
                 'Regime': 'Regime',
                 'Regulator': 'Regulator',
                 'Reporting Venue': 'Venue',
                 'Report Type': 'Type',
                 'Asset Class': 'AssetClass',
                 'Report Message Type': 'MsgType',
                 'Transaction Type': 'TransactionType',
                 'Transaction Mode': 'TransactionMode',
                 'Report ID Context': 'IDContext',
                 'Report ID': 'ID',
                 'Report Event ID': 'EventID',
                 'Report Facet': 'Facet',
                 'Reporter ID': 'ReporterLE',
                 'Report Initiator ID': 'InitiatorLE',
                 'Our ID': 'OurLEID',
                 'Counterparty ID': 'CptyLEID',
                 'Report Status': 'Status',
                 'Verification Type': 'Verification',
                 'Error Reason': 'Error',
                 'Report Initiated Timestamp': 'InitiatedAt',
                 'Response Received Timestamp': 'ResponseReceivedAt',
                 'DVH': 'DVH'}

        if process_sheet_name in names:
            return names[process_sheet_name]

        return process_sheet_name

    @logged()
    def _find_matching_report(self, deal_id, checks, expected_result):
        """ Check whether the report specified in checks is present in the reports list of dictionaries. """

        check_dictionary = {}
        if checks.lower() != 'blank':
            for check in checks.split(';'):
                key, value = check.split('=')

                check_dictionary[self._report_column_name(key)] = value

        if checks.lower()== 'blank' or expected_result == 'report not found':
            expected_result = False
        else:
            expected_result = True

        start = time.time()
        actual_result = None
        while time.time() - start < 400:
            reports = self._get_report_history(deal_id)

            if utils.find_in_list_of_dictionaries(reports, **check_dictionary):
                actual_result = True
            else:
                actual_result = False

            if expected_result == actual_result:
                break

            self.log.info('Retrying as expected result not found')
            time.sleep(30)

        utils.assertEqual(expected_result, actual_result)

    @logged()
    def _check_report_against_baseline(self, deal_id, baseline=None):
        """ Checks reports for deal_id against a baseline. """

        if baseline:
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
                        export_filename = self._export_report_history(deal_id)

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
        file_path = utils.path_join(self.parameters.get_parameter('BasePath'),
                               'SupportFiles',
                               'Reports',
                               'Reporting_Baseline',
                               '10.0',
                               asset_class,
                               path,
                               test_process,
                               filename)
        try:
            utils.assertFileExists(file_path)
        except Exception:
            file_path = utils.path_join(self.parameters.get_parameter('BasePath'),
                               'SupportFiles',
                               'Reports',
                               'Reporting_Baseline',
                               '10.0',
                               asset_class,
                               path,
                               filename)
        return file_path

    @logged()
    def _get_static_data_xpath(self, Item):
        """xpath mapping for each static data elements"""

        filename = utils.path_join(self.parameters.get_parameter('basepath'), 'TradeData',
                                   'TradeChecks', 'StaticData', 'StaticDataXpathMapping.csv')
        xpath_mapping = utils.load_csv_as_dictionary(filename)
        utils.assertKeyExists(xpath_mapping, Item)
        xpath = self.parameters.replace_parameter(xpath_mapping[Item])

        return xpath

    @logged()
    def _latest_sdapi_query(self, query_name):
        """Check the query name is latest"""

        return query_name in ['GetProductsForUsers', 'GetBooksForUsers', 'GetPermissionsForUsers',
                              'GetTradingRequestsForBIC']

    @logged()
    def _get_pb_recipients_xml(self, user, receiveruser, primebrokeruser):
        """ Construct pb_ receipents xml """

        return '<?xml version="1.0"?><Recipients>\n{r1}{r2}{r3}</Recipients>'.format(
            r1=self._get_recipient_xml(user, 'partyA', False),
            r2=self._get_recipient_xml(receiveruser, 'partyB', False),
            r3=self._get_recipient_xml(primebrokeruser, 'partyC', False))

    @logged()
    def _readdress_pb_xml(self, swdml, add_data_string):
        """ readdress prime broker xml """

        add_data_parties = {}

        if add_data_string:
            add_data_parties = utils.name_value_pair_to_dictionary(add_data_string, ';', '=')

        for party_id, alias_ in [['partyA', 'SenderLE'],
                                 ['partyA', 'We'],
                                 ['partyB', 'ReceiverLE'],
                                 ['partyB', 'Cpty'],
                                 ['partyC', 'PrimeBrokerLE'],
                                 ['partyC', 'PB']]:
            if self.community.user_mappings.alias_exists(alias_):
                if alias_ in add_data_parties:
                    lebic = self.community.lebic_from_le_name(add_data_parties[alias_])
                    lename = add_data_parties[alias_]
                else:
                    lebic = self.community.property_of_legal_entity(alias_, 'LEBIC')
                    lename = self.community.property_of_legal_entity(alias_, 'LEName')

                swdml.replace_party(party_id, lebic, lename)

    @logged()
    def _compose_universal_netting_xml(self, ch_le, party_le, nettingaction,
                                                                 ClearingHouseTradeId,
                                                                 MarkitWireTradeId,
                                                                 TerminationInstruction):


        party_lebic = self.community.property_of_legal_entity(party_le, 'LEBIC')
        ch_lebic = self.community.property_of_legal_entity(ch_le,'LEBIC')

        if nettingaction == 'newposition':
            nettingxml = mw_xml.SWXML(self.parameters.get_parameter('DealData'))

            nettingxml.set_value('//fpml:party[@id="partyB"]/fpml:partyId', party_lebic)
            nettingxml.set_value('//fpml:party[@id="partyA"]/fpml:partyId', ch_lebic)
            nettingxml.set_value('//fpml:swHeader/fpml:swClearingHouse/fpml:partyId', ch_lebic)
            nettingxml.set_value('//fpml:swExtendedTradeDetails/fpml:swTradeHeader/fpml:swClearingHouse/fpml:partyId', ch_lebic)

        if nettingaction == 'termination':

            nettingxml = utils.path_join(self.base_path, 'TradeData', TerminationInstruction)
            nettingxml = mw_xml.SWXML(nettingxml)

            nettingxml.set_value('//fpml:swHeader/fpml:swClearingHouse/fpml:partyId', ch_lebic)
            nettingxml.set_value('//fpml:swTermination/fpml:swLegalEntity/fpml:partyId', party_lebic)
            nettingxml.set_value('//fpml:swTermination/fpml:swClearingHouseTradeId', ClearingHouseTradeId)
            nettingxml.set_value('//fpml:swTermination/fpml:swMarkitWireTradeId', MarkitWireTradeId)

        self.log.debug(nettingxml)
        return nettingxml

    @logged()
    def _compose_netting_termination(self,
                                     clearing_trade_id,
                                     party_le,
                                     ch_le,
                                     batch_id):
        """ Create netting instructions for terminations. """
        party_lebic = self.community.property_of_legal_entity(party_le, 'LEBIC')
        ch_lebic = self.community.property_of_legal_entity(ch_le,'LEBIC')
        trade_idx = 0

        for clearing_trade_id_ in clearing_trade_id.split(';'):
            trade_idx  +=1
            nettingxml= """<NettingInstruction xsi:schemaLocation="http://www.fpml.org/2005/FpML-4-2 NettingInstruction-4-2.xsd" xmlns="http://www.fpml.org/2005/FpML-4-2" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">
                        <swHeader>
                        <correlationId>1f44e44{batch_id}</correlationId>
                        <swNettingBatchId>{batch_id}</swNettingBatchId>
                        <swSize>2</swSize>
                        <swOriginatingEvent swOriginatingEventScheme="https://www.markitwire.com/spec/2013/coding-scheme/originating-event">Netting</swOriginatingEvent>
                        <swSentBy>LCH</swSentBy>
                        <swClearingHouse>
                        <partyId>{ch_lebic}</partyId>
                        </swClearingHouse>
                        <swGTRBulkEventProcessingID>{batch_id}</swGTRBulkEventProcessingID>
                        </swHeader>
                        <swTermination>
                        <swSequenceNumber>{trade_idx}</swSequenceNumber>
                        <swLegalEntity>
                        <partyId>{party_lebic}</partyId>
                        </swLegalEntity>
                        <swClearingHouseTradeId>{clearing_trade_id}</swClearingHouseTradeId>
                        <swEffectiveDate>2015-04-09</swEffectiveDate>
                        <swTradeDate>2015-04-09</swTradeDate>
                        </swTermination>
                        </NettingInstruction>""".format(batch_id=batch_id, ch_lebic=ch_lebic,
                                                        party_lebic=party_lebic,
                                                        clearing_trade_id=clearing_trade_id_,
                                                        trade_idx=trade_idx)

            self.log.debug(nettingxml)
            self.permission_db.add_netting_instructions(nettingxml)

    @logged()
    def _check_netting_queue_Error(self, clearingdealId, errortext):

        """ Check netting queue for error messages. """
        self.permission_db.check_netting_queue_error(clearingdealId, errortext)

    @logged()
    def GateCheckDispute(self,
               DealId,
               RecipientXMLFile,
               User=None,
               DVH=None,
               ContractVersion=-1,
               PrivateVersion=-1,
               MessageText='Dispute deal',
               ExpectedResult=None,
               TestNotification=None):
        """ GateCheckDispute the deal identified by DealId, ContractVersion and PrivateVersion or DVH.  """

        if DVH is None:
            DVH = self._deal_get_version_handle(DealId, ContractVersion, PrivateVersion)

        if RecipientXMLFile:
            recipient_file = utils.path_join(self.base_path, 'TradeData', RecipientXMLFile)
            recipient_xml = utils.read_file_contents(recipient_file)

        return self._call_api_function('GateCheckDispute',
                                       ExpectedResult,
                                       test_notification=TestNotification,
                                       args=[DVH, recipient_xml,MessageText])

    @logged()
    def CompareSWML(self, SWMLFile, ExpectedResultFile, User=None):
        """ Compares the two SWML files using CompareXML class. """

        exception_file = utils.path_join(self.base_path, 'SupportFiles\XMLCompare\SWMLCompare_XPathExceptions.txt')

        CompareXML(ExpectedResultFile, SWMLFile, exception_file)

    @logged()
    def CreateNewCCDeal(self, User, CHLe, EndUser, CCType='Bilateral', AddDataString=None, AddDataFirst=None, APILEMapping=None):

        return self.CreateNewDeal(EndUser, AddDataString=AddDataString, APILEMapping=APILEMapping)

    @logged()
    def CCModifyPrivateXML(self, User, DealId, ClearingBrokerLE=None, FundLE=None):
        private_data = mw_xml.get_private_data(self.base_path, PrivateDataFile=None)
        private_data = msxml.XML(private_data)

        private_data_node = '//' + 'PrivateData'

        if ClearingBrokerLE:

            key='swClearingBrokerId'
            private_data.add_node(private_data_node, key)
            private_data.set_value(private_data_node + '/' + key, self.community.GetLEBICFromLECommunityCode(self.community.user_mappings.alias[ClearingBrokerLE]))

        if FundLE:
            key='swPrivateFundId'
            private_data.add_node(private_data_node, key)
            private_data.set_value(private_data_node + '/' + key, self.community.GetLEBICFromLECommunityCode(self.community.user_mappings.alias['FUNDLE']))

        return private_data.print_xml()

    @logged()
    def CreateNewBrokerCCDeal(self, User, ExecutingBrokerUser, CHLe, EndUser, CCType='Bilateral', AddDataString=None, ClearingBrokerLE=None, FundLE=None, APILEMapping=None,RecipientsLEMapping=None):

        return self.SubmitNewBrokeredDeal(ExecutingBrokerUser, EndUser, ClearingBrokerLE=ClearingBrokerLE, AddDataString=AddDataString, User=User, APILEMapping=APILEMapping,
                                          RecipientsLEMapping=RecipientsLEMapping)

    @logged()
    def GetBrokerClearingStatus(self, User, DealId, BrokerClearingStatusQuery, ExpectedResult=None, UpdateQuery='True'):

        if UpdateQuery == 'True':
            BrokerClearingStatusQuery = self.ModifyBrokerClearingStatusQuery(BrokerClearingStatusQuery, UpdateQuery)
        BrokerClearingStatusQuery=msxml.XML(BrokerClearingStatusQuery)
        querynode = '//' + 'BrokerClearingStatusQuery'
        BrokerClearingStatusQuery.add_node(querynode, 'tradeId')
        BrokerClearingStatusQuery.set_value(querynode + '/' + 'tradeId' , DealId)

        return self._call_api_function('GetBrokerClearingStatus', ExpectedResult, args=[BrokerClearingStatusQuery.print_xml()])

    @logged()
    def ModifyBrokerClearingStatusQuery(self, BrokerClearingStatusQuery, UpdateQuery):

        BrokerQuery = msxml.XML(BrokerClearingStatusQuery)
        querynode = '//'+ 'BrokerClearingStatusQuery'
        today = datetime.datetime.now()
        starttime = today.strftime('%Y-%m-%dT') + "00:00:00Z"
        endtime = today.strftime('%Y-%m-%dT') + "23:59:59Z"
        BrokerQuery.set_value(querynode + '/' + 'StartTimestamp', starttime)
        BrokerQuery.set_value(querynode + '/' + 'EndTimestamp', endtime)

        return BrokerQuery.print_xml()

    @logged()
    def CheckBrokerClearingStatusQuery(self, User, DealId, BrokerClearingStatusXML, ClearingStatus):
        
        trade_id_check = '<MarkitWireTradeId>' + DealId + '</MarkitWireTradeId>'
        clearingstate_check = '<ClearingState>' + ClearingStatus + '</ClearingState>'
        assert trade_id_check in BrokerClearingStatusXML and clearingstate_check in BrokerClearingStatusXML, "Incorrect clearing status"

    @logged()
    def add_allocation_details_to_swdml(self, swdml):
        # Allocation split 1
        querynode = '//swAllocation[0]'
        querynode = swdml.add_namespace_to_xpath(querynode, 'fpml')

        swdml.add_node(querynode, 'fpml:swClearingBroker')
        swdml.set_value(querynode + '/' + 'fpml:swClearingBroker', '')
        querynode = '//swClearingBroker'
        querynode = swdml.add_namespace_to_xpath(querynode, 'fpml')
        swdml.add_node(querynode, 'fpml:partyId')
        swdml.set_value(querynode + '/' + 'fpml:partyId',
                        self.community.GetLEBICFromLECommunityCode(self.community.user_mappings.alias['ALLOC_LE_1_3']))
        swdml.add_node(querynode, 'fpml:partyName')
        swdml.set_value(querynode + '/' + 'fpml:partyName',
                        self.community.GetLENameFromLECommunityCode(self.community.user_mappings.alias['ALLOC_LE_1_3']))
        # Allocation split 2
        querynode = '//swAllocation[1]'
        querynode = swdml.add_namespace_to_xpath(querynode, 'fpml')

        swdml.add_node(querynode, 'fpml:swClearingBroker')
        swdml.set_value(querynode + '/' + 'fpml:swClearingBroker', '')
        querynode = '//swClearingBroker'
        querynode = swdml.add_namespace_to_xpath(querynode, 'fpml')
        swdml.add_node(querynode, 'fpml:partyId')
        swdml.set_value(querynode + '/' + 'fpml:partyId',
                        self.community.GetLEBICFromLECommunityCode(self.community.user_mappings.alias['ALLOC_LE_2_3']))
        swdml.add_node(querynode, 'fpml:partyName')
        swdml.set_value(querynode + '/' + 'fpml:partyName',
                        self.community.GetLENameFromLECommunityCode(self.community.user_mappings.alias['ALLOC_LE_2_3']))
        return swdml

    def add_cb_details_to_swdml(self, swdml):

        querynode = '//swTradeHeader'
        querynode = swdml.add_namespace_to_xpath(querynode, 'fpml')

        swdml.add_node(querynode, 'fpml:swClearingBroker')
        swdml.set_value(querynode + '/' + 'fpml:swClearingBroker', '')
        querynode = '//swClearingBroker'
        querynode = swdml.add_namespace_to_xpath(querynode, 'fpml')
        swdml.add_node(querynode, 'fpml:partyId')
        swdml.set_value(querynode + '/' + 'fpml:partyId',
                        self.community.GetLEBICFromLECommunityCode(self.community.user_mappings.alias['CB']))
        swdml.add_node(querynode, 'fpml:partyName')
        swdml.set_value(querynode + '/' + 'fpml:partyName',
                        self.community.GetLENameFromLECommunityCode(self.community.user_mappings.alias['CB']))
        return swdml

    @logged()
    def AddClearingBrokerSWDML(self, User, DealId, Allocation='No', SWDMLversion=9999.0, ContractVersion=-1,
                           PrivateVersion=-1):

        swdml = mw_xml.SWXML(self.parameters.get_parameter('DealData'))

        if Allocation == "Yes":
            swdml = self.add_allocation_details_to_swdml(swdml)

        else:
            swdml = self.add_cb_details_to_swdml(swdml)

        return swdml.print_xml()

    @logged()
    def AddNewRemainingPartyXML(self, User, DealId):

        swdml = self.GetSWDML(DealId=DealId)

        swdml = mw_xml.SWXML(swdml)
        sRemainingPartyId = swdml.get_attribute("//remainingParty", "href")

        if swdml.has_node('//fpml:novation/fpml:remainingParty'):
            swdml.set_attribute('//fpml:remainingParty', 'href', sRemainingPartyId)
            self._replace_party_for_le(swdml, sRemainingPartyId[1:], 'RemainingLE')

        le_alias = 'RemainingLE2'
        self._add_party_for_le(swdml, 'partyD', le_alias)
        swdml = swdml.print_xml()
        return swdml

    @logged()
    def _get_outgoing_party_references(self, sRemainingRef, xml):
        """ Get outgoing references from the XML.

        """
        swdml_prefix = self._get_swdml_prefix(xml)

        if sRemainingRef == swdml_prefix+'partyA':
            return swdml_prefix+"partyB"
        if sRemainingRef == swdml_prefix+'partyD':
            return xml.get_attribute("//swml:transferor", "href")
        else:
            return swdml_prefix+'partyA'

    @logged()
    def _get_novation_incoming_party_ref(self, sRemainingRef, xml):
        """ Get incoming references from the XML.

        """
        swdml_prefix = self._get_swdml_prefix(xml)

        if sRemainingRef == swdml_prefix+'partyA':
            return swdml_prefix+"partyC"
        if sRemainingRef == swdml_prefix+'partyD':
            return xml.get_attribute("//swml:transferee", "href")
        else:
            return swdml_prefix+'partyC'

    @logged()
    def get_novation_fee_xml(self, swdml, payer_party_ref, receiver_party_ref):

        product = self.parameters.get_parameter('ProductCode')
        reporting = utils.convert_str_to_bool(self.parameters.get_parameter('Reporting'))

        unadjusted_date = get_unadjusted_date(swdml, product)
        business_day_convention = get_business_day_convention(swdml, product)
        fee_currency = swdml.get_trade_currency()

        if fee_currency == '':
            fee_currency = 'USD'

        if business_day_convention == 'NONE':
            business_day_convention = 'MODFOLLOWING'

        business_center = get_business_center(swdml, product)

        if business_center:
            business_center = '<businessCenters><businessCenter>{bc}</businessCenter></businessCenters>'.format(
                bc=business_center)

        noavtion_fee_xml = """<payment>
                           <payerPartyReference href="{payer_party_ref}"/>
                           <receiverPartyReference href="{receiver_party_ref}"/>
                           <paymentAmount>
                             <currency>{currency}</currency>
                             <amount>{amount}</amount>
                           </paymentAmount>
                           <paymentDate>
                             <unadjustedDate>{date}</unadjustedDate>
                             <dateAdjustments>
                               <businessDayConvention>{convention}</businessDayConvention>
                               {center}
                             </dateAdjustments>
                           </paymentDate>
                           <paymentType>Novation</paymentType>
                         </payment>""".format(payer_party_ref=payer_party_ref, receiver_party_ref=receiver_party_ref,
                                              currency=fee_currency, amount='1000000',
                                              date=unadjusted_date, convention=business_day_convention,
                                              center=business_center)
        noavtion_fee_xml += '</novation>'
        return noavtion_fee_xml

    @logged()
    def apply_5way_partyinfo(self, xml, sparty_xml, badd_nofee_ref, sreceiver_partyref, sreceiver_partyrefold):

        swdml_prefix = self._get_swdml_prefix(xml)
        if sparty_xml:
            if swdml_prefix == '#':
                xml.xml_replace("</trade>", sparty_xml+"</trade>")
            else:
                xml.xml_replace("</FpML>", sparty_xml + "</FpML>")
            if badd_nofee_ref == False:
                xml.xml_replace("<receiverPartyReference href="+sreceiver_partyref+"/>",
                                                       "<receiverPartyReference href="+sreceiver_partyrefold+"/>")
        return xml


    @logged()
    def AddNovationFee(self, User, SWDML, FiveWay=None, AddDataString=None, AddDataFile=None):

        sPartyEXML =''
        bAddFee =False
        sReceiverPartyRefOld = ''
        swdml = mw_xml.SWXML(SWDML)
        sRemainingRef = swdml.get_attribute("//swml:remainingParty", "href")

        swdml_prefix = self._get_swdml_prefix(swdml)
        sPayer = self._get_outgoing_party_references(sRemainingRef, swdml)
        sReceiverPartyRef = self._get_novation_incoming_party_ref(sRemainingRef, swdml)

        if FiveWay:
            sReceiverPartyRefOld = sReceiverPartyRef
            sReceiverPartyRef = 'partyE'
            sIncomingLE2BIC = self.community.property_of_legal_entity('IncomingLE2', 'LEBIC')
            sIncomingLEName = self.community.property_of_legal_entity('IncomingLE2', 'LEName')
            sPartyEXML = swdml.get_party_xml(sReceiverPartyRef, sIncomingLE2BIC, sIncomingLEName)
            sReceiverPartyRef = swdml_prefix+'partyE'

        if not swdml.has_node('//fpml:novation/fpml:payment'):
            payer_party_ref = sPayer
            receiver_party_ref = sReceiverPartyRef
            novation_fee_xml = self.get_novation_fee_xml(swdml, payer_party_ref, receiver_party_ref)

            swdml.xml_replace('</novation>', novation_fee_xml)
            bAddFee = True

        if AddDataString or AddDataFile:
            self._apply_add_data_to_xml(swdml, AddDataString, AddDataFile)


        swdml = self.apply_5way_partyinfo(swdml, sPartyEXML, bAddFee, sReceiverPartyRef, sReceiverPartyRefOld)

        return swdml.print_xml()

    @logged()
    def GetDSQueryXML(self, User, **kwargs):
        """ Returns DS Query XML based on passed in parameters"""

        sDSQuery = "<SinkQuery></SinkQuery>"

        oDSQDom = msxml.XML(sDSQuery)

        sDSElements = ['ActivityStartDate', 'ActivityEndDate', 'NonDeliverable', 'ClientClearing',
                       'ExpiryOptionStartDate',
                       'ExpiryOptionEndDate', 'ContractState', 'AllVersions', 'tradeId', 'EndTradeId', 'ExtendedInfo',
                       'activityType', 'ResultBatchSize', 'USI', 'USINamespace', 'PriorUSI', 'PriorUSINamespace',
                       'NetUSI',
                       'NetUSINamespace', 'BlockUSI', 'BlockUSINamespace', 'swObligationToClear',
                       'AssociatedTradeRelationship']

        sDSPrivateElements = ['swPrivateProcessState', 'swPrivateBookingState', 'swPrivateTradeId',
                              'swPrivateDealSinkConfirmation',
                              'swBatchId', 'swPrivatePendingPTI']

        for key, value in kwargs.items():
            if key in sDSElements:
                oDSQDom.add_parent_node_and_value("", "//SinkQuery", key, value)
            elif key in sDSPrivateElements:
                oDSQDom.add_parent_node_and_value("", "//swPrivateData", key, value)
            else:
                self.log.error('The key provided by worksheet is incorrect. {key}'.format(key=key))

        return oDSQDom.print_xml()

    @logged()
    def _get_swdml_prefix(self, xml):

        sVersion = xml.get_attribute("//SWDML", "version")

        if sVersion == '3-0':
            return '#'
        else:
            return ''

    @logged()
    def GetSWDMLfromSWML(self, User, DealId, InputSWML):

        input_swml = utils.read_file_contents(InputSWML)

        dvh = self._deal_get_version_handle(DealId)

        swdml = self._call_api_function('GetSWDMLfromSWML', args=[input_swml])

        filename = self._get_xml_filename(self.community.property_of_user(self.user, 'UserName'), dvh)
        filename = filename.replace("?", "questionSymb").replace("|", "pipeSymb")

        utils.write_file(filename, swdml)
        self.log.info('Saved trade data in ' + filename)

        return filename
        
    @logged()
    def GetSWDMLfromSWMLN(self, User, InputSWML):

        Input_SWML = mw_xml.get_private_data(self.base_path, InputSWML)
        Input_SWML = msxml.XML(Input_SWML)

        swdml = self._call_api_function('GetSWDMLfromSWML', args=[Input_SWML.print_xml()])





        return swdml        