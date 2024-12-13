import os
from os.path import isfile
from core.logs import logged
from core.process_functions import ProcessFunctions
from core.utils import path_join, DictCompare

from egus_party import get_data_from_party, set_data_for_party
from egus_community import EGUSCommunity


class EGUSProcessFunctions(ProcessFunctions):
    """
    Class containing methods callable from a process sheet but are app type independent
    """
    def __init__(self, community, parameters):
        """
        Initialisation method
        """
        super(EGUSProcessFunctions, self).__init__(parameters)

        self.community = community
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
    def get_file_list(self, folder_locations):
        """
        Fetches the list of files from a directory

        """
        return [path_join(folder_locations,f) for f in os.listdir(folder_locations)
                if isfile(path_join(folder_locations,f))]


