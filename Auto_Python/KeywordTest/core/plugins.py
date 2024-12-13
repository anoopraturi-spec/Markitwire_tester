import traceback
from nose.plugins.base import Plugin
from nose.util import tolist
from platform_unification.reports.reports_generation import ReportGeneration


def attr(*args, **kwargs):
    """Decorator that adds attributes to classes or functions
    for use with the Attribute (-a) plugin.
    """
    def wrap_ob(ob):
        for name in args:
            setattr(ob, name, True)
        for name, value in kwargs.iteritems():
            setattr(ob, name, value)
        return ob
    return wrap_ob


def get_method_attr(method, cls, attr_name, default = False):
    """Look up an attribute on a method/ function.
    If the attribute isn't found there, looking it up in the
    method's class, if any.
    """
    Missing = object()
    value = getattr(method, attr_name, Missing)
    if value is Missing and cls is not None:
        value = getattr(cls, attr_name, Missing)
    if value is Missing:
        return default
    return value


class ContextHelper:
    """Object that can act as context dictionary for eval and looks up
    names as attributes on a method/ function and its class.
    """
    def __init__(self, method, cls):
        self.method = method
        self.cls = cls

    def __getitem__(self, name):
        return get_method_attr(self.method, self.cls, name)


class AttributeCoverageReport(Plugin):
    """ Collect attribute coverage for a test and generate report at end.
    """
    name = 'attribute-coverage-report'

    def __init__(self):
        """ Plugin initialisation
        """
        Plugin.__init__(self)
        self.attr_cov_file = None
        self.attr_coverage = dict()
        self.report_type = None
        self.report_file = None
        self.filter_tests = None
        self.attribs = []
        self.supported_reports = ['ComponentCoverage',
                                  'TestCoverage',
                                  'ComponentFunctionCoverage',
                                  'TraceabilityMatrix',
                                  'FunctionalityMatrix']

    def options(self, parser, env):
        """ Register command line options
        """
        Plugin.options(self, parser, env)
        parser.add_option('--report-type',
                          dest='report_type',
                          action='store',
                          choices=self.supported_reports,
                          help='Report Type for which the html is to be generated')

        parser.add_option('--report-file',
                          dest='report_file',
                          action='store',
                          help='Specific location for the output report')

        parser.add_option('--filter-tests',
                          dest='filter_tests',
                          action='append',
                          help='Test attribute filtering')

    def configure(self, options, config):
        """ Configure the plugin and system, based on selected options.
        """
        Plugin.configure(self, options, config)
        self.attribs = []

        # attribute requirements are a comma separated list of
        # 'key=value' pairs
        if options.filter_tests:
            std_attr = tolist(options.filter_tests)
            for attr in std_attr:
                # all attributes within an attribute group must match
                attr_group = []
                for attrib in attr.strip().split(","):
                    # don't die on trailing comma
                    if not attrib:
                        continue
                    items = attrib.split("=", 1)
                    if len(items) > 1:
                        # "name=value"
                        # -> 'str(obj.name) == value' must be True
                        key, value = items
                    else:
                        key = items[0]
                        if key[0] == "!":
                            # "!name"
                            # 'bool(obj.name)' must be False
                            key = key[1:]
                            value = False
                        else:
                            # "name"
                            # -> 'bool(obj.name)' must be True
                            value = True
                    attr_group.append((key, value))
                self.attribs.append(attr_group)
        if self.attribs:
            self.enabled = True

        self.report_type = options.report_type
        self.report_file = options.report_file

    def validateAttrib(self, method, cls = None):
        """Verify whether a method has the required attributes
        The method is considered a match if it matches all attributes
        for any attribute group.
        """
        # TODO: is there a need for case-sensitive value comparison?
        any = False
        for group in self.attribs:
            match = True
            for key, value in group:
                attr = get_method_attr(method, cls, key)
                if callable(value):
                    if not value(key, method, cls):
                        match = False
                        break
                elif value is True:
                    # value must exist and be True
                    if not bool(attr):
                        match = False
                        break
                elif value is False:
                    # value must not exist or be False
                    if bool(attr):
                        match = False
                        break
                elif type(attr) in (list, tuple):
                    # value must be found in the list attribute
                    if not str(value).lower() in [str(x).lower()
                                                  for x in attr]:
                        match = False
                        break
                else:
                    # value must match, convert to string and compare
                    if (value != attr and str(value).lower() != str(attr).lower()):
                        match = False
                        break
            any = any or match
        if any:
            # not True because we don't want to FORCE the selection of the
            # item, only say that it is acceptable
            return None
        return False

    def get_all_attributes(self, method, cls=None):
        """ Record all the attributes and their values for a test method
        """
        if self.enabled:
            class_desc = cls.__module__ if cls else ''
            sep = '.' if class_desc else ''
            if str(method).startswith('<unbound method '):
                test_name = str(method)[16:-1]
            else:
                test_name = str(method)
            test_name = '{c}{s}{t}'.format(t=test_name, s=sep, c=class_desc)
            test_attrs = dict()
            # Only get attributes for actual tests
            include_ = getattr(method, '__test__', False)
            if include_:
                for attr_ in dir(method):
                    if attr_.startswith('__') and attr_.endswith('__'):
                        continue
                    elif attr_.startswith('im_'):
                        continue
                    elif attr_.startswith('func_'):
                        continue
                    test_attrs[attr_] = getattr(method, attr_)

                self.attr_coverage[test_name] = test_attrs

    def wantFunction(self, function):
        """ Given a test function make a call to get all its attributes
        """
        want = self.validateAttrib(function)
        if want is not False:
            self.get_all_attributes(function)
        return want

    def wantMethod(self, method):
        """ Given a test method make a call to get all its attributes
        """
        try:
            cls = method.im_class
        except AttributeError:
            return False
        want = self.validateAttrib(method, cls)
        if want is not False:
            self.get_all_attributes(method, cls)
        return want

    def addSuccess(self, test):
        self.attr_coverage[str(test)] = dict()
        self.attr_coverage[str(test)]['result'] = 'Pass'
        self.attr_coverage[str(test)]['reason'] = ''

    def addError(self, test, err):
        self.attr_coverage[str(test)] = dict()
        self.attr_coverage[str(test)]['result'] = 'Error'
        self.attr_coverage[str(test)]['reason'] = self.formatErr(err)

    def addFailure(self, test, err):
        self.attr_coverage[str(test)] = dict()
        self.attr_coverage[str(test)]['result'] = 'Fail'
        self.attr_coverage[str(test)]['reason'] = self.formatErr(err)

    def formatErr(self, err):
        exc_type, value, tb = err
        return ''.join(traceback.format_exception(exc_type, value, tb))

    def report(self, stream):
        """ Generate the attribute coverage report
        The report is a pickled format so requires unpickling to use.
        """
        if self.report_type:
            ReportGeneration().filter_dictionary_attributes_for_report_type(src_dict=self.attr_coverage,
                                                                            report_file=self.report_file,
                                                                            report_type=self.report_type)

    def describeTest(self, test):
        """ Do not use docstring to generate test name even if it exists.
        """
        return str(test)

