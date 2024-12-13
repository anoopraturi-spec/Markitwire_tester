import re
import ConfigParser
from logs import Logger, logged
import utils


class BaseParameters(object):
    """ A class to store and retrieve global parameters. Starts with empty values
    """
    def __init__(self):
        self.log = Logger.get_logger()
        self.parameters = {}

    def add_parameter(self, key, value):
        """ Add a parameter and store the key as lower case so it's case insensitive. """

        self.parameters[key.lower()] = value

    def get_parameter(self, key):
        """ Get parameter using a lower case key so it's case insensitive. """

        return self.parameters[key.lower()]

    def parameter_exists(self, key):
        """ Return whether a parameter exists. """

        return key.lower() in self.parameters

    @logged()
    def replace_parameter(self, value):
        """ Replace parameters in the value string with their values from the global parameters.

            Example:
            If value = 'AAAA$param#DealID#BBBB'.
            And DealId has the value 123456.
            This function would return 'AAAA123456BBBB'.
        """

        # \$param#(.*?)#
        # \$param#   match the text '$param#'
        # (.*?)      match any value, brackets indicate it's in a regex group
        # #          matched the text '#'
        param_pattern = re.compile('\$param#(.*?)#', re.IGNORECASE)

        while param_pattern.search(value):
            param = param_pattern.search(value).group(1)

            # Construct a regex match for the parameter which ignores case
            replace_pattern = re.compile('\$param#' + param + '#', re.IGNORECASE)

            # Replace all occurrences of the parameter in the string
            if param.lower() not in self.parameters:
                raise utils.AutoAssertionError('{}'.format(param), None, msg='Parameter not found in dictionary')

            replace_value = str(self.parameters[param.lower()]).replace('\\', '\\\\')

            value = replace_pattern.sub(replace_value, value)

        return value

    @logged()
    def load_csv_into_parameters(self, csv_file, separator=','):
        """
        Loads the supplied csv file into the parameters class
        """
        csv_dict = utils.load_csv_as_dictionary(utils.path_join(self.get_parameter('BasePath'), csv_file),
                                                separator=separator)

        for key in csv_dict:
            self.add_parameter(key, csv_dict[key])


class Parameters(BaseParameters):
    """ A class to store global parameters used throughout the automated test. """

    def __init__(self, config_file=None):
        super(Parameters, self).__init__()
        self.load_config(config_file)
        self.load_csv_into_parameters(utils.path_join('SupportFiles',
                                                      'ErrorCodes',
                                                      'API_ErrorCodes.csv'))
        self.load_csv_into_parameters(utils.path_join('SupportFiles',
                                                      'ErrorCodes',
                                                      'XML_ErrorCodes.csv'))
        self.load_csv_into_parameters(utils.path_join('SupportFiles',
                                                      'GlobalConstants',
                                                      'Global_Constants.txt'),
                                      separator='+++')

    @logged()
    def load_config(self, config_file):
        """ Load config file and add to parameters. """

        config = ConfigParser.ConfigParser()

        if config_file is None:
            config_file = r'C:\MSTestConfig\MWQTPConf.ini'
        config.read(config_file)

        for section in config.sections():
            for item, value in config.items(section):
                self.add_parameter(item, value)



