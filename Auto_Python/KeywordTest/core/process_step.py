import utils
from logs import Logger


class ProcessStep(object):
    """ A class to describe a step in a process sheet. """

    def __init__(self, line, parameters):
        self.log = Logger().get_logger()

        line = line.rstrip()

        self.type = utils.get_field(line, '\t', 0)
        self.result = utils.get_field(line, '\t', 1)
        self.action = utils.get_field(line, '\t', 2)
        self.params = utils.get_field(line, '\t', 3)
        self.non_func_spec = utils.get_field(line, '\t', 4)

        self.parameters = parameters

    def build_arguments(self, params):
        """ Build the arguments dictionary for the process step and replace any global parameters used.

            Pass params which is a string containing the parameters e.g. User^Receiver,DealId^$param#DealId#.

            Returns a string in which the parameters are replaced e.g. User^Receiver,DealId^2347234.
        """
        if not params:
            return {}

        arguments = {}
        for parameter in params.split(','):
            name, value = parameter.split('^', 1)

            arguments[name] = self.parameters.replace_parameter(value)

        return arguments