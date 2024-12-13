import os
import re
import mw_community
import mw_xml
import mw_entity_type
import time
import datetime
from core import utils
from core.logs import logged
from core.process_functions import ProcessFunctions
from core import msxml
import inspect
import subprocess
import locale
import shutil
import csv
from collections import OrderedDict
from time import gmtime, strftime
import json
from mw_products import Products
import string
import time
from time import gmtime, strftime



class MWProcessFunctions(ProcessFunctions):
    """ A class containing the non-user specific process sheet function definitions for a MarkitWire test. """

	
	
    def __init__(self, community, products, parameters, read_db, permissions_db):
        super(MWProcessFunctions, self).__init__(parameters)

        self.community = community
        self.products = products
        self.read_db = read_db

        self.permissions_db = permissions_db

    @logged()
    def ExternalCommunitySetup(self, Filename):
        """ Load an external community and return the new community instance. """

        for user in self.community.user_mappings.get_user_aliases():
            if self.community.property_of_user(user, 'UserObject') is not None:
                raise Exception('ExternalCommunitySetup there is already a UserObject for {user}'.format(user=user))

        Filename = os.path.join(self.parameters.get_parameter('BasePath'), 'TestUserMappings', Filename)

        self.community = mw_community.MWCommunity(Filename, self.parameters)

        return self.community

    @logged()
    def CreateCommunity(self, Prefix, Filename=None):
        """
        Create a standard MW Community
        """
        self.community.create_standard_community(community_prefix=Prefix)

        if Filename:
            self.community.load_community_file(filename=Filename)

            self.CreateLegalEntities()

            self.CreateUsers()

    @logged()
    def ReInitialiseUserMappings(self, User):
        self.log.info('ReInitialiseUserMappings')

    @logged()
    def ReportComment(self, Message, Description= None):
        self.log.info(Message)
        if Description:
            self.log.info(Description)

    @logged()
    def CheckUserType(self, UserInfo):
        """ Checks that the user type of the user matches the expected type. """

        username, expected_user_type = UserInfo.split('=')

        expected_user_type = expected_user_type.upper()

        assertion_function = utils.assertEqual

        if expected_user_type[0] == '!':
            expected_user_type = expected_user_type.lstrip('!')
            assertion_function = utils.assertNotEqual

        expected_user_type = mw_entity_type.user_type_from_description(expected_user_type)

        actual_user_type = self.community.property_of_user(username, 'UserType')

        # If CheckUserType was called from inside check_execute_step we want to return the result and not raise an error
        # To work out if it was, we look up the stack to find the calling function
        in_check_execute_step = any(f == 'check_execute_step' for _, _, _, f, _, _ in inspect.stack())

        try:
            assertion_function(expected_user_type, actual_user_type)
        except utils.AutoAssertionError:
            if in_check_execute_step:
                return False
            raise
        return True

    @logged()
    def ExecutePermissionsFile(self, ConvertPermFile):
        """ Load the permission file ConvertPermFile and use mw_permissions module to set the permissions. """

        if not self.permissions_db:
            self.log.info('No database so skipping ExecutePermissionsFile - Could be a Production DB')
            return

        permission_file = utils.path_join(self.base_path, 'TestPermissions', ConvertPermFile)

        permissions = utils.read_file_into_list(permission_file)

        pattern = re.compile('^%(.*?)%\.(.*)$')

        product = self.products.get_permission_name(self.parameters.get_parameter('Product'))

        for i in range(0, len(permissions)):
            items = permissions[i].split(',')

            for j in range(0, len(items)):
                # If the string has a QTP Parameter in it
                #
                # e.g. %SenderLE%.GetLEBICFromLECommunityCode
                if pattern.match(items[j]):
                    user, function = pattern.match(items[j]).groups()

                    alias = self.community.user_mappings.alias_of_user(user)

                    utils.assertIsNotNone(alias, 'The user {u} has no alias in the user mappings file.'.format(u=user))

                    items[j] = getattr(self.community, function)(alias)

                    # Set the Namespace of the community member called sAlias
                    if items[0] == 'SetLEAttribute':
                        if items[2].upper() == 'USINAMESPACE':
                            self.community.set_property_of_legal_entity(user, 'Namespace', items[3])

                items[j] = re.sub('^%Product%$', product, items[j])

            permissions[i] = ','.join(items)

        self.permissions_db.execute_permissions_list(permissions)

    @logged()
    def GetDSUpdateXML(self, DSUpdates='', TCFieldStr=''):
        """ Get deal sink update XML. """

        return mw_xml.get_sink_update(self.parameters.get_parameter('BasePath'),
                                      tc_field_str=TCFieldStr,
                                      ds_updates=DSUpdates)

    @logged()
    def CheckProduct(self, ProductList):
        """ Check ProductList matches the product global parameter. """
        sClassPattern = re.compile('Class=[a-z]+',re.IGNORECASE)

        if sClassPattern.search(ProductList) is not None:
            ProductList = self.products.get_product_list_from_asset_class(ProductList)

        userproduct = self.parameters.get_parameter('ProductName')
        allProducts = ProductList.split(";")
        for product in allProducts:
            if self.products.get_short_code(product) == self.products.get_short_code(userproduct):
                self.log.info('Product exist in the list')
                return

        raise Exception('Check product Expected: {ProductList} Actual: {userproduct}'.format(ProductList=ProductList,userproduct=userproduct))
                                                                                                                                       

    @logged()
    def Sleep(self, Value):
        """ Waits for the specified Value.  Value can be a string constant.

            This resolves MarkitWire specific constants then calls the method from the base class.
        """
        constants = {'WAITFOR_TRANSFER': 35,
                     'PERM_SETTING_DELAY': 30,
                     'DF_WAITFOR_REPOREPORTS': 20,
                     'REPORTING_PERMISSION_SLEEP': 600}

        Value = constants.get(Value, Value)

        super(MWProcessFunctions, self).Sleep(Value)

    @logged()
    def SetCommunityPrefix(self, Prefix):
        """ This sets the community prefix to the specified value. """

        self.community.community_prefix = Prefix

    @logged()
    def CompareReportingXML(self, ReportingXMLFile, ExpectedResultFile):
        """ Compares the two XML files using CompareXML class. """

        if self.base_path not in ExpectedResultFile:
            ExpectedResultFile = utils.path_join(self.base_path, ExpectedResultFile)
        try:
            utils.assertFileExists(ExpectedResultFile)
        except Exception:
            test_name = self.parameters.get_parameter('TestName')
            test_name = test_name[:(len(test_name)-6)]
            dir_name = utils.get_dir_path_from_file_path(ExpectedResultFile)
            file_name = utils.get_file_name_from_file_path(ExpectedResultFile)
            start = dir_name.index(test_name)
            end = start + len(test_name)
            ExpectedResultFile = utils.path_join(dir_name[:end], file_name)
        compare_xml_flag = self.parameters.get_parameter('compare_reportingxml')
        compare_xml_flag_on_demand = self.parameters.get_parameter('InternalComment')
        if compare_xml_flag == 'FALSE'and compare_xml_flag_on_demand == 'False':
            self.log.info("No baseline comparion when flag set to false")
            return
        elif compare_xml_flag_on_demand == 'True' or compare_xml_flag == 'TRUE':
            exception_file = r'SupportFiles\XMLCompare\MSOXMLCompare_XPathExceptions.txt'

            super(MWProcessFunctions, self).CompareXML(ExpectedResultFile, ReportingXMLFile, exception_file)

    @logged()
    def GetCommunityPrefixFromUsername(self, Username):
        """ If Username contains the user type, return the text before the user_type. """

        user_types = ['bank', 'broker', 'enduser', 'singlesided',
                      'clearinghouse', 'london clearing house', 'dataprovider']

        for user_type in user_types:
            if user_type in Username:
                return Username.split(user_type)[0]

    @logged()
    def GetUserDetailsFromUserCommunityCode(self, Username, UserDetails):
        """ Return the property of the user. """

        if UserDetails in ['LongUserName', 'ShortUserName']:
            return self.community.property_of_user(Username, UserDetails)
        elif UserDetails in ['LongPartName', 'Book', 'ShortPartName']:
            return self.community.get_participant_property_of_user(Username, UserDetails)

    @logged()
    def GetPropertyOfInterestGroup(self, IGName, Property):
        """ Return the property of the interest group. """

        return self.community.property_of_interest_group(IGName, Property)

    @logged()
    def GetPropertyOfSubGroup(self, SGName, Property):
        """ Return the property of the Sub group. """

        return self.community.property_of_sub_group(SGName, Property)

    @logged()
    def GetLEDetailsFromLECommunityCode(self, LE, LEDetails):
        """ GetLEDetailsFromLECommunityCode. """

        if LEDetails == 'LEBIC':
            return self.community.GetLEBICFromLECommunityCode(self.community.user_mappings.alias[LE])
        elif LEDetails == 'LEName':
            return self.community.GetLENameFromLECommunityCode(self.community.user_mappings.alias[LE])

        return self.community.property_of_legal_entity(LE, LEDetails)

    @logged()
    def ReplaceParametersInFile(self, File):
        """ Replace the values in the file with those from ReplaceValues.

            Where ReplaceValues is a semi colon separated list with the old and new separated by equals.

            Additionally it replaces any test parameter values in the file.

            It then saves the result in a temporary file.
        """

        with open(utils.path_join(self.base_path, File)) as f:
            output = f.read()

        output = self.parameters.replace_parameter(output)

        f, extension = os.path.splitext(File)

        filename = utils.get_temp_file(extension)

        with open(filename, 'wt') as fo:
            fo.write(output)

        return filename

    @logged()
    def RunEquitiesTestStep(self):
        """ RunEquitiesTestStep. """

        return self.products.is_swap_matched(self.parameters.get_parameter('ProductCode'))

    @logged()
    def ResetReportingPermissions(self, LEName=None, Regime=None):
        """ ResetReportingPermissions. """

        if not LEName:
            user_mappings = self.community.user_mappings
            le_names = [x for x in user_mappings.get_user_aliases() if 'le' in user_mappings.alias_of_user(x)]
        else:
            le_names = LEName.split(';')

        # Get list of the LEBICs
        lebics = [self.community.property_of_legal_entity(x, 'LEBIC') for x in le_names]

        self._remove_le_country(lebics)
        self._remove_report_et_preference(lebics)
        self._remove_report_type_preference(lebics)
        self._remove_le_le_report_agree(lebics)
        self._remove_le_le_report_master_agree( lebics)
        self._remove_le_le_collateral(lebics)
        self._remove_report_product_preference(lebics)
        self._remove_reporting_permissions(lebics)

    @logged()
    def GetNthField(self, sFieldList, sField, Separator=';'):
        """
        Returns specified index of sFieldList split by separator
        """
        return sFieldList.split(Separator)[int(sField)-1]

    @logged()
    def IsReportingGatewayOn(self, **kwargs):
        """ Gets the reporting gateway status. """

        if self.parameters.parameter_exists('IsReportingGatewayOn'):
            return self.parameters.get_parameter('IsReportingGatewayOn')
        if not self.read_db:
            return True

        gateway_status = self.read_db.get_gateway_status()

        gateway_status_by_asset_class = {
            'RATES': gateway_status['DF_RATES_HI'] and gateway_status['DF_RATES_STD'],
            'EQUITY': gateway_status['DF_EQ_STD'],
            'CREDIT': gateway_status['DF_CR_STD']
        }

        asset_class = self.products.get_asset_class_of_product(self.parameters.get_parameter('Product'))

        gateway_on = gateway_status_by_asset_class[asset_class]

        self.parameters.add_parameter('IsReportingGatewayOn', gateway_on)

        return gateway_on

    @logged()
    def MSOGetXML(self, DealId,
                  ContractVersion,
                  Status=None,
                  ReportType=None,
                  Regime='DF',
                  TransactionMode=None,
                  ReportParty=None,
                  AddQueryString=None):
        """ Get the reporting XML from MSO. """
        if Status == 'Completed':
            Status = None

        if not ReportType:
            if Regime in ['DF', 'ODRF']:
                ReportType = 'CONF'
            else:
                ReportType = 'STATE:CONF'
        if not Status:
            gateway_status = self.read_db.get_gateway_status()

            if Regime == 'ODRF':
                gateway = 'ODRF_RATES'
            else:
                gateway = 'DF_RATES_HI'

            if gateway_status[gateway]:
                Status = 'Completed'
            else:
                Status = 'Generated'

        result = self.read_db.get_mso_xml(DealId, ContractVersion, ReportType, Regime, Status, AddQueryString,
                                                ReportParty, TransactionMode)
        if not result:
            utils.assertNotEqual(result, '', 'No XML returned by MSO')

        filename = self.logger.instance.get_xml_filename('MSO_XML')

        with open(filename, 'wt') as f:
            f.write(result)

        return filename

    @logged()
    def MSOCheckXML(self,
                    DealId,
                    Status,
                    ContractVersion,
                    Regime,
                    ReportType,
                    Xpath,
                    ExpectedResult=None,
                    ReportParty=None,
                    AddQueryString=None):
        """ Get value from MSO XML using Xpath and compare it against the expected result. """

        actual_result = self.read_db.get_mso_xml_value(DealId, ContractVersion, ReportType, Regime, Status, Xpath,
                                                             report_party=ReportParty, add_query_string=AddQueryString)

        if ExpectedResult and ExpectedResult == "<<XPATH_NOT_FOUND>>":
            utils.assertEqual(actual_result, None, 'Xpath present when it was not expected to be present')
        elif ExpectedResult:
            utils.assertEqual(ExpectedResult, actual_result, 'expected for value {v} in xpath{x} but actual value is {a}'.
                              format(v=ExpectedResult, x=Xpath, a= actual_result))
        else:
            utils.assertIsNotNone(actual_result, 'MSO XML not found for xpath {x} provided'.format(x=Xpath))
            return actual_result

    @logged()
    def MSOCheckForLatestStatus(self, DealId, Status, ContractVersion=None, ExpectedResult='True'):
        """ Check the latest status for the deal in MSO. """

        start = time.time()

        results = []

        while True and time.time() - start < 300:
            results = self.read_db.query_latest_mso_status(DealId, Status, ContractVersion)

            if len(results) > 0 or ExpectedResult == 'False':
                break
            self.log.info('Waiting for latest MSO status...')
            time.sleep(5)

        if ExpectedResult == 'False':
            utils.assertEqual(len(results), 0, 'MSO errors were not expected but were returned')
        else:
            utils.assertNotEqual(len(results), 0, 'MSO errors were expected but not returned')

            if Status == 'Error':
                self.read_db.check_for_mso_errors(results, ExpectedResult)
            else:
                if ContractVersion:
                    row = utils.find_in_list_of_dictionaries(results,
                                                             NAME=Status,
                                                             MAJOR_VERSION_NUMBER=int(ContractVersion))
                else:
                    row = utils.find_in_list_of_dictionaries(results, NAME=Status)

                utils.assertIsNotNone(row, 'Status not found in results: {results}'.format(results=results))

    @logged()
    def AdjustTradeDate(self, Amount, Format=None, Date=None):
        """ Return a formatted date adjusted by Amount of days.

            If no date is passed, return formatted today's date.
        """

        # Converts from VBScript style string formatters
        formats = {'yyyy-mm-dd': '%Y-%m-%d'}

        if Format in formats:
            Format = formats[Format]
        else:
            Format = '%d %m %Y'

        if not Date:
            date = datetime.datetime.now()
        else:
            date = datetime.datetime.strptime(Date, '%d/%m/%Y')

        date += datetime.timedelta(days=int(Amount))

        date = date.strftime(Format)

        return date

    @logged()
    def CheckXMLElements(self, ActualXML, ExpectedXMLList=None, XpathElementsFile=None):
        """ Check XML. """

        if XpathElementsFile:
            check_string = utils.path_join(self.base_path, XpathElementsFile)

            check_string = utils.read_file_contents(check_string)
        else:
            check_string = ExpectedXMLList

        checks = []
        for item in [x for x in check_string.replace(';', '\n').split('\n')]:
            assert '==' in item, ('Check must use "==" to separate xpath and value '
                                  'and must not be blank. checks: {d}'.format(d=check_string.split('\n')))

            xpath, expected = item.split('==')

            xpath = self.parameters.replace_parameter(xpath)

            checks.append('{xpath}=={expected}'.format(xpath=xpath, expected=expected))

        checks = ';'.join(checks)

        self.log.info(checks)

        xml = msxml.XML(ActualXML)

        xml.check_xml(checks)

    @logged()
    def GetContentsFromFile(self, FileName):
        """ Return the contents of a file as a string. """

        return utils.read_file_contents(FileName)

    @logged()
    def CheckNovationType(self, TestSuiteName):
        """ Checks the novation type for the test based on the test name. """

        test_name = self.parameters.get_parameter('TestSuite')

        actual_name = test_name.split('#')[0]

        if '3Way' in actual_name or '3' in actual_name:
            novation_way = '3Way'
        else:
            novation_way = '4Way'

        if 'Full' in actual_name:
            novation_type = 'Full'
        else:
            novation_type = 'Partial'

        actual_novation_type = '{w}#{t}'.format(w=novation_way, t=novation_type)

        expected_novation_type = TestSuiteName.split('=')[1]

        return expected_novation_type == actual_novation_type

    @logged()
    def GrantPermission(self, Username, Permission):
        """ Grant the specified permission to Username. """

        short_user_name = self.community.property_of_user(Username, 'ShortUserName')

        self.permissions_db.GrantPermissions(short_user_name, Permission)

    @logged()
    def RevokePermission(self, Username, Permission):
        """ Revoke the specified permission to Username. """

        short_user_name = self.community.property_of_user(Username, 'ShortUserName')

        self.permissions_db.RevokePermissions(short_user_name, Permission)

    @logged()
    def GetCommunityProperty(self, EntityType, EntityAlias, EntityProperty):
        """
        Returns the property of the alias from the types dictionary
        """
        return self.community.property_of_entity(EntityType, EntityAlias, EntityProperty)

    @logged()
    def CheckMaskedParty(self, DealId, ReportType, MaskedParty):
        """ Check if the party is masked. """

        utils.assertEqual(self.read_db.get_party_name_withheld(MaskedParty, DealId, ReportType),
                          'Name Withheld',
                          ('Expected the partyId for {p} in the {rt} Report '
                           'for {d} to be Name Withheld').format(rt=ReportType, d=DealId, p=MaskedParty))

    @logged()
    def GetUSINamespace(self, LegalEntityName, SetNamespace=False):
        """
        Returns the calculated usi namespace for the provided LE
        """
        le_code = self.community.user_mappings.alias_of_user(LegalEntityName)

        legal_entity = self.community.entities['LE_Name'][le_code]

        part_name = self.community.get_participant_property_of_legal_entity(le_code, 'PartName')
        namespace = self.community.create_unique_usi_namespace(part_name, legal_entity['LEIndex'])
        self.community.entities['LE_Name'][le_code]['Namespace'] = namespace
        if SetNamespace:
            if self.permissions_db:
                self.permissions_db.SetLEAttribute(legal_entity['LEBIC'], 'USINamespace', namespace)
        return namespace

    @logged()
    def GetXMLValue(self, XML, Xpath):
        """ Gets data from XML. """

        xml = msxml.XML(XML)
        return xml.get_value(Xpath)

    @logged()
    def _remove_le_country(self, le_names):
        """ Remove LE Country permissions. """

        permissions = self.read_db.get_remove_le_country(le_names)

        self.permissions_db.execute_permissions_list(permissions)

    @logged()
    def _remove_report_et_preference(self, le_short_names):
        """ Remove Reporting ET Preference permissions. """

        permissions = self.read_db.get_remove_report_et_preference(le_short_names)

        self.permissions_db.execute_permissions_list(permissions)

    @logged()
    def _remove_report_type_preference(self, le_short_names):
        """ Remove Report Type Preference permissions. """

        permissions = self.read_db.get_remove_report_type_preference(le_short_names)

        self.permissions_db.execute_permissions_list(permissions)

    @logged()
    def _remove_le_le_report_agree(self, le_names):
        """ Remove LE LE Report Agree permissions. """

        permissions = self.read_db.get_remove_le_le_report_agree(le_names)

        self.permissions_db.execute_permissions_list(permissions)

    @logged()
    def _remove_le_le_report_master_agree(self, le_names):
        """ Remove LE LE Report Master Agree permissions. """

        permissions = self.read_db.get_remove_le_le_report_master_agree(le_names)

        self.permissions_db.execute_permissions_list(permissions)

    @logged()
    def _remove_le_le_collateral(self, le_names):
        """ Remove LE LE Collateral permissions. """

        permissions = self.read_db.get_remove_le_le_collateral(le_names)

        self.permissions_db.execute_permissions_list(permissions)

    @logged()
    def _remove_report_product_preference(self, le_short_names):
        """ Remove Reporting Product Preference permissions. """

        permissions = self.read_db.get_remove_report_product_preference(le_short_names)

        self.permissions_db.execute_permissions_list(permissions)

    @logged()
    def _remove_reporting_permissions(self, lebics):
        """ Remove reporting permissions. """

        for lebic in lebics:
            if self.read_db.le_exists(lebic):
                self.permissions_db.RemoveLERepRegimePrefs(lebic, 'EMIR')

                for regime in ['DF', 'MAS', 'CAN', 'JFSA', 'EMIR', 'HKMA', 'ASIC']:
                    self.permissions_db.RemoveReportingClassification(lebic, regime, 'Interest Rate Products')

                for regime in ['DF', 'JFSA', 'EMIR']:
                    self.permissions_db.RemoveReportingClassification(lebic, regime, 'Credit Derivatives')
                    self.permissions_db.RemoveReportingClassification(lebic, regime, 'Equity Derivatives')

                self.permissions_db.RemoveReportingClassification(lebic, 'ASIC', 'Equity Derivatives')

                self.permissions_db.RemoveReportingLocations(lebic, 'CAN', 'Interest Rate Products')

                for le_identifier in ['DDRL', 'CICI', 'LEI', 'SWIFT BIC', 'HKMA']:
                    self.permissions_db.RemoveLEIdentifier(lebic, le_identifier)

                for le_attribute in ['Agent', 'AgentLEBIC', 'ExcludeFromReporting', 'DoNotGenUTINoRegime',
                                     'Branch Location', 'CBAgentWithinPrincipal', 'DSMatchID', 'GTRExcluded', 'GTRMasked',
                                     'ODRFEquitiesAcctID', 'ODRFEquitiesReportable']:
                    self.permissions_db.RemoveLEAttribute(lebic, le_attribute)

                self.permissions_db.RevokeClearingHouseMembership('LCHLGB22XXX', lebic)

    @logged()
    def CreateLegalEntities(self):
        """
        Iterates through LE's defined in community entities populating required info in order to create LE.
        """
        for le_ in self.community.entities['LE_Name'].iteritems():
            try:
                le_part_code = le_[1]['PartCommunityCode']
                le_part = self.community.entities['Participant'][le_part_code]['LongPartName']
                self.permissions_db.create_legal_entity(le_part, le_[1]['LEName'], le_[1]['LEShortName'], le_[1]['LEBIC'])
            except KeyError as e:
                self.log.error('Required Key not present in worksheet. {e}'.format(e=e.message))
                raise e

    @logged()
    def CreateUsers(self):
        """
        Iterates through User's defined in community entities populating required info in order to create User.
        """
        for user_ in self.community.entities['Users'].iteritems():
            try:
                user_part_code = user_[1]['PartCommunityCode']
                user_partname = self.community.entities['Participant'][user_part_code]['ShortPartName']
                self.permissions_db.create_user(user_partname, user_[1]['UserName'], user_[1]['LongUserName'])
            except KeyError as e:
                self.log.error('Required Key not present in worksheet. {e}'.format(e=e.message))
                raise e

    @logged()
    def GetUserTradeSources(self, UserName):
        """ Get list of Trade sources assigned to a user using SQL

        values are returned as string
        """

        return self.read_db.get_user_trade_sources(UserName)

    @logged()
    def GetParticipantBookLists(self, Participant):
        """ Get list of participant Book list using SQL.
        Values are returned as string separated with semicolon"""

        return self.read_db.get_participant_booklist(Participant)

    @logged()
    def GetParticipantProductLists(self, Participant):
        """ Get list of participant Product list using SQL.
        Values are returned as string separated with semicolon """

        return self.read_db.get_participant_productlist(Participant)

    @logged()
    def GetParticipantBooks(self, Participant):
        """ Get list of participant Books using SQL.
        Values are returned as string separated with semicolon"""

        return self.read_db.get_participant_books(Participant)

    @logged()
    def GetParticipantLegalEntity(self, Participant):
        """ Get list of participant le using SQL.
        Values are returned as string separated with semicolon"""

        return self.read_db.get_participant_LegalEntities(Participant)

    @logged()
    def GetParticipantProducts(self, Participant):
        """ Get list of participant products using SQL.
        Values are returned as string separated with semicolon"""

        return self.read_db.get_participant_products(Participant)

    @logged()
    def GetSyncBooksForUser(self, UserName):
        """ Get list of books for a user from Sync table in MW using SPROC"""

        return self.permissions_db.get_book_for_user_from_sync_table(UserName)

    @logged()
    def GetSyncProductForUser(self, UserName):
        """ Get list of products for a user from Sync table in MW using SPROC"""

        return self.permissions_db.get_product_for_user_from_sync_table(UserName)

    @logged()
    def GetSyncLegalEntityForUser(self, UserName):
        """ Get list of products for a user from Sync table in MW using SPROC"""

        return self.permissions_db.get_le_for_user_from_sync_table(UserName)

    @logged()
    def GetSyncFunctionalPermissionForUser(self, UserName):
        """ Get list of functional permission  for a user from Sync table in MW using SPROC"""

        return self.permissions_db.get_fp_for_user_from_sync_table(UserName)

    @logged()
    def GetUserAttributeValue(self, UserName, Attribute):
        """Get User Attribute value for the given attribute name"""

        return self.read_db.get_user_attribute_value(UserName, Attribute)

    @logged()
    def CheckDate(self,ExpectedDate,ActualDate):
        """Function to check if the date matches the Expected date"""

        actual_date = datetime.datetime.strptime(ActualDate.split('T')[0], '%Y-%m-%d')

        today_date = time.strftime('%Y-%m-%d')
        today_date = datetime.datetime.strptime(str(today_date), '%Y-%m-%d')

        utils.assertInList(ExpectedDate, ['TODAY','BEFORETODAY'])

        if ExpectedDate is 'TODAY':
            utils.assertEqual(today_date, actual_date)

        elif ExpectedDate is 'BEFORETODAY':
            utils.assertLess(actual_date, today_date)

    @logged()
    def WEB_ReturnRequiredErrorMessage(self, ErrorMessage):
        """ According to QTP this function only supports this message. """
        assert ErrorMessage == 'EU_WITHDRAW_REJECT_ALLOCATED_TRADE'
        return 'You cannot withdraw/reject an allocated trade'

    @logged()
    def ExecuteCode(self, **kwargs):
        raise NotImplementedError('The ExecuteCode keyword is not implemented in KeywordTest.\n'
                                  'It should be replaced in process sheets with a call to an appropriate function.')

    @logged()
    def RunCommand(self, Command):
        try:
            self.log.info(Command)
            subprocess.check_call(Command, shell=True)

        except Exception as e:
            self.log.error('{e}'.format(e=e.message))
            raise

    @logged()
    def ChangeLocale(self, Locale):
        locales_dict = {'Spanish' : ('es_ES', 'cp1252'),
                   'French' : ('fr_FR', 'cp1252'),
                   'English' : ('English_United States', '1252'),
                   'German' : ('de_DE', 'cp1252')}
        locale.setlocale(locale.LC_ALL, Locale)
        while Locale in locales_dict.iterkeys():
            if locale.getlocale() == locales_dict[Locale]:
                self.log.info("Locale setting has been modified to : " + Locale)
                return True
            else:
                self.log.info("Locale setting modification failed")
                return False


    @logged()
    def Set_Parameter(self, ParameterName, Value):
        self.parameters.add_parameter(ParameterName, Value)


    @logged()
    def GetPrettyIDFromTradeRecordFile(self, TradeRecordFile, Novation= None, Allocation= None):

        file_name = utils.get_file_name_from_file_path(TradeRecordFile)

        folder_name = file_name.replace('.csv', '')
        backup_file_name = '{0}.bkup'.format(file_name)

        relative_dir_name = utils.get_dir_path_from_file_path(TradeRecordFile)
        filepath = os.path.join(relative_dir_name, file_name)

        folder_path = os.path.join(relative_dir_name, folder_name)

        if os.path.exists(folder_path):
            utils.delete_files_from_folder(folder_path)
        else:
            os.makedirs(folder_path)
        time_stamp = strftime("%d_%m_%Y_%H_%M_%S", gmtime())

        new_bckup_file = time_stamp + '_' + backup_file_name
        if len(new_bckup_file) >= 90:
            new_bckup_file = new_bckup_file[0:50]+".xml.swdml.xml.csv.bkup"

        shutil.copy(filepath, os.path.join(folder_path, new_bckup_file))

        rows = utils.read_file_into_list(TradeRecordFile)

        utils.assertNotEqual(0, len(rows), "The tarde record file is empty {t}".format(t=TradeRecordFile))

        pretty_id = rows[0].split(',')[7].split('=')[1]

        nov_id = rows[0].split(',')[10].split('=')[1]

        alloc_id = rows[0].split(',')[11].split('=')[1]

        rows.pop(0) # remove the record which we read and then write back to the file
        utils.write_file(TradeRecordFile, '\n'.join(rows))

        if Novation:
            return nov_id
        elif Allocation:
            return alloc_id
        else:
            return pretty_id

    @logged()
    def LogToTradeRecord(self, TradeRecordFile, PartyA='NA', PartyB='NA', Broker='NA', TradeFile='NA', DealId='NA', ContractState='NA', BookingState='NA',NovationDealId='Unknown', AllocationId='Unknown'):

        timeStamp = strftime("%d-%m-%Y %H.%M.%S", gmtime())
        PartyA1=self.community.property_of_user(PartyA,'LongUserName')
        PartyB1=self.community.property_of_user(PartyB,'LongUserName')
        if Broker != 'NA':
            Broker=self.community.property_of_user(Broker,'LongUserName')
        if TradeFile !='NA':
            TradeFile=self.parameters.get_parameter('dealdata')

        final_data = OrderedDict()
        final_data['TIMESTAMP'] = timeStamp
        final_data['ENVNAME'] = self.parameters.get_parameter('platform')
        #final_data['SERVERVER'] = self.parameters.get_parameter('serverbuild')
        #final_data['CLIENTVER'] = self.parameters.get_parameter('guiclientversion')
        final_data['APICLIENTVER'] = self.parameters.get_parameter('apiclientversion')
        final_data['PARTYA'] = PartyA1
        final_data['PARTYB'] = PartyB1
        final_data['BROKER'] = Broker
        final_data['INPUTFILE'] = TradeFile
        final_data['PRETTYID'] = DealId
        final_data['CONTRACTSTATE'] = ContractState
        final_data['BOOKINGSTATE'] = BookingState
        final_data['NOVATIONDEALID'] = NovationDealId
        final_data['NEWALLOCID'] = AllocationId

        final_data_return = ['{0}={1}'.format(k, v) for k, v in final_data.items()]
        with open(TradeRecordFile, 'rU') as readfile:
            reader = csv.reader(readfile)
            result_dict = list(reader)
        with open(TradeRecordFile, 'wb') as f:
                f.truncate()
                write = csv.writer(f)
                if len(result_dict) == 0:
                    write.writerow(final_data_return)
                else:
                    write.writerow(final_data_return)
                    write.writerows(result_dict)
                f.close()
                
    @logged()
    def LogToTradeRecord1(self, TradeRecordFile, PartyA='NA', PartyB='NA', Broker='NA', Testname='NA', DealId='NA', ContractState='NA', retries=5, delay=2):
    
        timeStamp = strftime("%d-%m-%Y %H.%M.%S", gmtime())  # Get current timestamp
        PartyA1 = self.community.property_of_user(PartyA, 'LongUserName')
        PartyB1 = self.community.property_of_user(PartyB, 'LongUserName')
    
        # If Broker is provided, get its long username
        if Broker != 'NA':
            Broker = self.community.property_of_user(Broker, 'LongUserName')

        # Build final_data dictionary with relevant details
        final_data = OrderedDict([
            ('TIMESTAMP', timeStamp),
            ('ENVNAME', self.parameters.get_parameter('platform')),
            ('APICLIENTVER', self.parameters.get_parameter('apiclientversion')),
            ('PARTYA', PartyA1),
            ('PARTYB', PartyB1),
            ('TESTNAME', Testname),
            ('DEALID', DealId),
            ('CONTRACTSTATE', ContractState),
        ])

        # Create a list of key=value pairs
        final_data_return = ['{0}={1}'.format(k, v) for k, v in final_data.items()]

        # Retry mechanism to handle file access issues
        for attempt in range(retries):
            try:
                # Read the existing CSV file (if any) using 'rU' mode
                with open(TradeRecordFile, 'rU') as readfile:
                    reader = csv.reader(readfile)
                    result_dict = list(reader)

                # Open the file in 'wb' mode to truncate the content and write new data
                with open(TradeRecordFile, 'wb') as f:
                    writer = csv.writer(f)
                    # If the file is empty, write the new data
                    if not result_dict:
                        writer.writerow(final_data_return)
                    else:
                        # Write the new data and preserve existing rows
                        writer.writerow(final_data_return)
                        writer.writerows(result_dict)

                print("File updated successfully.")
                return  # Exit the function once the file operation is successful

            except IOError as e:
                print("Attempt {0} failed: {1}".format(attempt + 1, e))
                if attempt < retries - 1:
                    print("Retrying in {0} seconds...".format(delay))
                    time.sleep(delay)
                else:
                    print("Max retries reached. Could not write to file.")
                    raise  # Rethrow the exception after max retries
            except Exception as e:
                print("An unexpected error occurred: {0}".format(e))
                raise  # Re-raise any other unexpected exceptions

                
    @logged()
    def ModifyAddDataFile(self, File, ReplaceValues=None):

        contents = utils.read_file_contents(utils.path_join(self.base_path, File))
        dictionary = utils.name_value_pair_to_dictionary(ReplaceValues, ';', '=')

        for key, value in dictionary.items():
            if key in contents:
                contents = contents.replace(key, value)

        filename = utils.get_temp_file(".txt")
        utils.write_file(filename, contents)

        return filename

    @logged()
    def GetNotificationItem(self, Notification,ItemName,NotificationItemSeparator=None):
        """Get an item out of a notification string, where a notification string is in the format"""
        # replace quotes inside string and also trims the first and last character '{' '}'
        notification = Notification.replace("'","").replace("{","").replace("}","").split(NotificationItemSeparator)
        ItemName = ItemName.replace('"', '')

        for item in notification:
            key,value = item.split(': ')
            if ItemName == key:
                if ItemName == 'dealId':
                    # to remove L from 548649L
                    value = value[:-1]
                return value
        raise "Item not found in given notification"

    @logged()
    def Decorators(self, values):

        values = utils.name_value_pair_to_dictionary(values, ';', '=')

        values = {k.lower(): v for k,v in values.items()}

        allowed_values = {
            'regime': ['CFTC', 'Canada', 'JFSA', 'ASIC', 'MAS', 'HKMA Direct', 'HKMA GTR', 'ESMA', 'ODRF', 'SEC', 'MiFID'],
            'price_forming_determination': None,
            'jurisdiction_determination': None,
            'rcp_logic': None,
            'usi': None,
            'uti': None,
            'static_data': None,
            'field_validation': None,
            'legacy_trades': ['True','False'],
            'report_trigger_points': None,
            'reporting_xml':None,
            'masking':None,
            'multi_jurisdiction_reporting':None,
            'execution_venue': ['SEF', 'DCM', 'ETP', 'MTF', 'OTF', 'Off-Facility', 'QMTF'],
            'auto_processing':None,
            'cls':None,
            'clearing_house': ['CME', 'Eurex', 'HKEX', 'ICE', 'JSCC', 'LCH', 'VCON', 'test_Eurex'],
            'mandatory_clearing':None,
            'auto_send_for_clearing':None,
            'mdtt_validation':None,
            'contractual_definition':None,
            'summary_trade':None,
            'detail_trade':None,
            'actioning_parties':None,
            'workflow': ['Matching', 'Swap Matching', 'Client Clearing', 'Trade Division', 'Trade Division Clearing', 'Clearing', 'Package Trade', 'Publishing', 'Novation Consent', 'Novation', 'Prime Broker', 'Broker', 'Affirmation', 'Auto-Processing', 'Settlement Agency / Swap Agent', 'Biamend', 'Uniamend', 'Exercise', 'Swaption Exercise Physical', 'Swaption Exercise Cash', 'Error Correction', 'Partial Termination', 'Full Termination', 'Cancel - Booked in Error', 'Cancellation', 'Exit', 'Withdrawl', 'Reject', 'Push', 'Pull', 'Allocation', '1 step allocation', '2 step allocation', 'SEF', 'Increase', 'Decrease', 'Corporate Action', 'Knock-in', 'Knock-out', 'Position change', 'Transfer', 'Duplicate', 'Draft', 'Brokered Prime Broker', 'Block Cancel'],
            'user_type': ['Single Sided', 'Double Sided', 'Broker', 'End User', 'Dealer', 'Tracker'],
            'product': ['CapFloor', 'CDS', 'CDS Tranche', 'CDS Checkout', 'CDS Index', 'CDS Index Checkout', 'CDS Index Swaption', 'CDS Master', 'CDS Matrix', 'CDS on Loans', 'CDS on MBS', 'Cross Currency Basis Swap', 'Cross Currency IRS', 'Equity Accumulator', 'Equity Decumulator', 'Equity Dispersion Variance Swap', 'Equity Index Dividend Swap', 'Equity Index Option', 'Equity Index Swap', 'Equity Index Variance Option', 'Equity Index Variance Swap', 'Equity Index Volatility Swap', 'Equity Share Dividend Swap', 'Equity Share Option', 'Equity Share Swap', 'Equity Share Variance Option', 'Equity Share Variance Swap', 'Equity Share Volatility Swap', 'Fixed Fixed Swap', 'FRA', 'Generic Product', 'Offline Trade Credit', 'Offline Trade Credit Summary', 'Offline Trade Rates', 'OIS', 'Single Currency Basis Swap', 'Single Currency Interest Rate Swap', 'Swaption', 'Universal Equity Index Option', 'Universal Equity Share Option', 'ZC Inflation Swap', 'Repurchase'],
            'interface': ['TC_Web', 'Fat API', 'Thin API', 'TC_Client', 'Web Portal'],
            'currency': ['AUD', 'BRL', 'CAD', 'CHF', 'CLP', 'CNY', 'CZK', 'DKK', 'EUR', 'GBP', 'HKD', 'HUF', 'IDR', 'ILS', 'INR', 'ISK', 'JPY', 'KRW', 'MXN', 'MYR', 'NOK', 'NZD', 'PHP', 'PLN', 'RUB', 'SEK', 'SGD', 'THB', 'TRY', 'TWD', 'USD', 'ZAR'],
            'stubs':None,
            'imm_rolls':None,
            'amortizing':None,
            'mark_to_markit':None,
            'holiday_centre':None,
            'mca':None,
            'sf_to_lf':None,
            'specid':None,
            'keyword':None,
            'attribute':None,
            'fpml_verification':None,
            'action_types':None,
            'transaction_identifier':None,
            'complex_trade':None,
            'cfi':None,
            'isin':None,
            'mic':None,
            'order_details':None,
        }


        values['product'] = self.products.get_permission_name(self.parameters.get_parameter('Product'))

        utils.assertAllInList(values.keys(), allowed_values.keys())

        for key, value in values.items():
            if isinstance(allowed_values[key], list):
                values[key] = value.split('|')
                utils.assertAllInList(values[key], allowed_values[key])

        self.parameters.get_parameter("json_result")['testresult']['attributes'] = values

    @logged()
    def GetPrivateDataXML(self, PDUpdates):
        if PDUpdates:
            sfield = PDUpdates.split(':')
            if len(sfield)== 1:
                sfield_name = sfield[0].split('=')[0]
                sfield_value = 'Book1'
            else:
                sfield_name = sfield[0].split('=')[0]
                sfield_value = sfield[1].split('=')[1]
        else:
            sfield_name = 'swTradingBookId'
            sfield_value = 'Book1'
        private_data = mw_xml.get_private_data(self.base_path, a=sfield_name, b=sfield_value)

        return private_data

    @logged()
    def RemoveUSITagFromSWML(self, SWDML):
        if SWDML:
            swdml = SWDML
            swdml = mw_xml.SWXML(swdml)
            swdml.remove_node('//fpml:swUniqueTransactionId')
        return swdml.print_xml()


    @logged()
    def SubString(self, String, Start, Length):

    #It returns the new Sub String extracted from the Input String
        s = int(Start) -1
        l = int(Length)
        ssubstr = String[s:l]

        return ssubstr

    @logged()
    def CheckDSQueryResult(self, DSQueryResultXML, CheckTags, ExpectedResult=None):

        oDSQDom = msxml.XML(DSQueryResultXML)
        bFinished = False
        iTradeCounter = 1
        sValue = ''
        actual_tag = ''

        nodes = oDSQDom.get_nodes("//QueryRow/" + CheckTags + "[" + str(iTradeCounter) + "]")
        if len(nodes) != 0:
            while bFinished != True:
                try:
                    sValue = nodes[iTradeCounter].text
                    actual_tag = sValue
                    iTradeCounter = iTradeCounter + 1
                except:
                    sValue == "<<XPATH_NOT_FOUND>>"
                    bFinished = True
        else:
            sValue = "<<XPATH_NOT_FOUND>>"

        if iTradeCounter == 1 and sValue == "<<XPATH_NOT_FOUND>>" and ExpectedResult is None:
            self.log.error(
                "There is no value corresponding to tags provided in xml .{CheckTags}".format(CheckTags=CheckTags))
            return sValue
        elif ExpectedResult == "<<XPATH_NOT_FOUND>>" and sValue == "<<XPATH_NOT_FOUND>>":
            self.log.info("Result checking passed with value of : {sValue}".format(sValue=sValue))
            return sValue
        elif ExpectedResult == actual_tag:
            self.log.info("Result checking passed with value of : {actual_tag}".format(actual_tag=actual_tag))
            return actual_tag
        else:
            self.log.info("Result checking passed with value of : {sValue}".format(sValue=sValue))
            return sValue
