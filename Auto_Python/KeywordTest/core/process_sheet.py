import re
import utils
from logs import Logger
from process_step import ProcessStep


class ProcessSheet(object):
    """ Class to describe a process sheet in the test framework.

        Functions included to check whether we should execute each step and then execute them.
    """

    def __init__(self, process_sheet, parameters, process_functions):
        """ Initialise a ProcessSheet class. """

        self.log = Logger().get_logger()

        self.parameters = parameters
        self.process_sheet = process_sheet
        self.process_functions = process_functions

        lines = utils.read_file_into_list(process_sheet)

        self.steps = [ProcessStep(line, self.parameters) for line in lines]

    def execute(self):
        """ Execute every step in the process sheet.

            If the step is a comment then output the comment in the log.
        """
        self.log.info('Execute process sheet ' + self.process_sheet)

        for step in self.steps:
            if step.type == 'Action' and self.check_execute_step(step):
                self.execute_step(step)
            elif step.type == 'Comment':
                self.log.info('Comment: ' + str(step.result))

    def execute_step(self, step):
        """ Execute a step in the process sheet. """

        arguments = step.build_arguments(step.params)

        self.log.info('[{action}]: {arguments}'.format(action=step.action, arguments=arguments))

        if 'User' in arguments:
            user_object = self.get_user_object(arguments['User'])

            try:
                # Call the function with the name step.action (e.g. Login) from the user object
                result = getattr(user_object, step.action)(**arguments)
            except Exception as e:
                self.log.error('{e}'.format(e=e))
                self.end_user_sessions()
                raise
        else:
            # If it's not a call to a user function call the function from the framework
            result = getattr(self.process_functions, step.action)(**arguments)

            if step.action == 'ExternalCommunitySetup':
                self.community = result

        self.parameters.add_parameter(step.result, result)


    def get_user_object(self, user):
        """ Must be implemented in derived class. """

        raise NotImplementedError('get_user_object')

    def end_user_sessions(self):
        pass

    def check_execute_step(self, step):
        """ Check to see if we should execute this step.

            It does this by processing the ExecuteIfTrue/False statements in NonFuncSpec column from the process sheet.
        """
        pattern = re.compile('^ExecuteIf(True|False)=(\w+?)\((.*?)\)$')

        for non_func_spec in step.non_func_spec.split('++'):
            if pattern.match(non_func_spec):
                expected_result, function, params = pattern.match(non_func_spec).groups()

                kwargs = step.build_arguments(params)

                result = getattr(self.process_functions, function)(**kwargs)

                if utils.convert_check_value(expected_result) == utils.convert_check_value(result):
                    self.log.info('condition passed: {n} result: {r}'.format(n=non_func_spec, r=result))
                else:
                    self.log.info('condition failed: {n} result: {r}'.format(n=non_func_spec, r=result))

                    return False
        return True

