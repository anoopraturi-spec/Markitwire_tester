import os
from os.path import isfile
from core.logs import logged
from core.process_functions import ProcessFunctions
from core.utils import path_join, DictCompare, name_value_pair_to_dictionary, assertAllInList

from fx_party import get_data_from_party, set_data_for_party
from fx_community import FXCommunity


class FXProcessFunctions(ProcessFunctions):
    """
    Class containing methods callable from a process sheet but are app type independent
    """
    def __init__(self, community, products, parameters):
        """
        Initialisation method
        """
        super(FXProcessFunctions, self).__init__(parameters)

        self.community = community
        self.products = products
        self.parameters = parameters

    @logged()
    def ReportComment(self, Message):
        """
        Logs Message to the debug log as an Info statement.
        """
        self.log.info(Message)

    @logged()
    def SetParameter(self, Key, Value):
        """
        Sets the 'Key' parameter to 'Value'
        """
        self.parameters.add_parameter(Key, Value)

    @logged()
    def GetValueFromCommunity(self, Type, Name, Property):
        """
        Returns the property value for entity name from the test Community
        E.g. GetValueFromCommunity('Users', 'ReceiverA', 'mservid'
        """
        return self.community.get_property_from_community(Type, Name, Property)

    @logged()
    def SetPartyData(self, Party, Data, Value):
        """
        Sets the data attribute of a party to the specified value
        """
        set_data_for_party(party=self.parameters.get_parameter('__{}'.format(Party)), data=Data, value=Value)

    @logged()
    def GetPartyData(self, Party, Data):
        """
        Returns the data attribute of the specified party
        """
        return get_data_from_party(party=self.parameters.get_parameter('__{}'.format(Party)), data=Data)

    @logged()
    def ExternalCommunitySetup(self, Filename):
        """
        Load an external community and return the new community instance.
        """
        for user in self.community.user_mappings.get_user_aliases():
            if self.community.property_of_user(user, 'UserObject') is not None:
                raise Exception('ExternalCommunitySetup there is already a UserObject for {user}'.format(user=user))

        Filename = path_join(self.parameters.get_parameter('BasePath'), 'TestUserMappings', Filename)

        self.community = FXCommunity(Filename, self.parameters)

        return self.community

    @logged()
    def CompareMessagesFixToFix(self, FixMessage1=None, FixMessage2=None):
        """
        Calls method that creates a list of dictionaries for files in locations specified in parameters
        """
        self.log.info("Comparing files present under {infile} to the files stored under {outfile}".
                      format(infile=FixMessage1,outfile=FixMessage2))

        self.read_list_message_files(fix_message1=FixMessage1, fix_message2=FixMessage2)

        return True

    @logged()
    def read_fix_message(self, fix_message_file):
        """
        read the file contents and put it in a list and then to a dictionary
        """
        dict_ = {}

        with open(fix_message_file,"r") as fix_in:
            contents = fix_in.read()
            a_list = contents.split('\x01')
            for items in a_list:
                try:
                    key, value = items.split('=')
                    dict_[str(key)] = str(value)
                except ValueError:
                    pass
        return dict_

    @logged()
    def read_list_message_files(self, fix_message1, fix_message2):
        """
        Reads the messages from each of the files under FixMessage1
        and compare them against the contents of FixMessage2
        """
        list_in = self.get_file_list(fix_message1)
        list_out = self.get_file_list(fix_message2)


        #selects each file pair from both the lists
        for fix_in_message_file, fix_out_message_file in zip(list_in, list_out):
            #reads the fix message content and return it to a dictionary
            first_dict = self.read_fix_message(fix_in_message_file)
            second_dict = self.read_fix_message(fix_out_message_file)
            self.log.info("Comparing the contents of First Dictionary={fd} to Second Dictionary={sd}".
                          format(fd=first_dict, sd=second_dict))
            DictCompare(first_dict, second_dict)

        return True

    @logged()
    def get_file_list(self, folder_locations):
        """
        Fetches the list of files from a directory

        """
        return [path_join(folder_locations,f) for f in os.listdir(folder_locations)
                if isfile(path_join(folder_locations,f))]


    @logged()
    def Decorators(self, values):
        """
            The function used to set the decorator within the test
        """
        values = name_value_pair_to_dictionary(values, ';', '=')
        values = {k.lower(): v for k,v in values.items()}

        allowed_values = {
            'system_workflow': ['Notify service', 'Report service', 'Clear service'],
            'system_function': ['Accept_With_NOE', 'Accept_Without_NOE', 'Accept_Suppress_NOE', 'Reject_Without_Reason',
                                'Reject_Invalid_deal', 'Reject_Incorrect_rate', 'Reject_Incorrect_amount', 'Reject_Incorrect_Ccy_pair',
                                'Reject_Incorrect_counterparty', 'Reject_Incorrect_entity', 'Reject_Incorrect_branch',
                                'Reject_Incorrect_user', 'Reject_Incorrect_brokerage', 'Modify_Before_affirmation_action',
                                'Modify_After_accepting_affirmation', 'Modify_After_rejecting_affirmation', 'Unilateral_Modification',
                                'Bilateral_Modification', 'Cancel_Before_affirmation_action', 'Cancel_After_accepting_affirmation',
                                'Cancel_After_rejecting_affirmation', 'Cancel_After_modification_request'],
            'product': ['Swap', 'ND_Swap', 'Straddle', 'Strangle', 'Put_Spread', 'Call_Spread', 'Calendar_Spread',
                        'Butterfly', 'Risk_Reversal', 'Spot', 'Forward', 'NDF', 'Vanilla_Option', 'ND_Vanilla_Option',
                        'Barrier_Option', 'ND_Barrier_Option', 'Digital_Option'],
            'execution_venue': ['SEF', 'DCM', 'ETP', 'MTF', 'OTF', 'Off-Facility', 'QMTF', 'RM'],
            'affirmation_status': ['Pending', 'Accepted', 'Rejected', 'UnActioned'],
            'affirmation_type': ['Auto', 'Manual', 'System'],
            'noe_status': ['NotRequired', 'Sent', 'Suppressed', 'Accepted', 'Rejected'],
            'off_platform': ['Broker_Submission', 'Introducing_Broker'],
            'reports': ['Default_Search', 'Saved_Search', 'New_Search'],
            'submission': ['MQ', 'GUI', 'CSV']
        }

        assertAllInList(values.keys(), allowed_values.keys())

        for key, value in values.items():
            if isinstance(allowed_values[key], list):
                values[key] = value.split('|')
                assertAllInList(values[key], allowed_values[key])

        self.parameters.get_parameter("json_result")['testresult']['attributes'] = values


