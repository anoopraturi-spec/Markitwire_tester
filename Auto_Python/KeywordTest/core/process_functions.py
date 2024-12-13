from logs import Logger, logged
import time
import utils
import compare_xml
from core import msxml


class ProcessFunctions(object):
    """ A class containing generic process functions which can be called from a process sheet. """

    def __init__(self, parameters):
        self.parameters = parameters
        self.logger = Logger()
        self.log = Logger().get_logger()
        self.base_path = self.parameters.get_parameter('BasePath')

    @logged()
    def EIH_ValueMapping(self, Value, Expected, ReturnMatch='True', ReturnNoMatch='False'):
        """ A function which returns returns whether the Value and Expected arguments match.

            If they match, return ReturnMatch, otherwise return ReturnNoMatch.
        """
        if str(Value) == str(Expected):
            return ReturnMatch
        else:
            return ReturnNoMatch

    @logged()
    def TestFunction(self, **kwargs):
        """ A test function which is only provided to support unit testing. """

        pass

    @logged()
    def TestFunctionShouldNotRun(self, **kwargs):
        """ A test function which is only provided to support unit testing. """

        raise Exception('This exception was raised because TestFunctionShouldNotRun should not have been run')

    @logged()
    def Sleep(self, Value):
        """ Waits for the specified Value. """

        time.sleep(int(Value))

    @logged()
    def SetParameter(self, Key, Value):
        """ Sets the test parameter to the required value. """

        self.parameters.add_parameter(Key, Value)

    @logged()
    def CopyParameter(self, Key1, Key2):
        """ Copies the test parameter from Key1 to Key2. """

        self.parameters.add_parameter(Key2, self.parameters.get_parameter(Key1))

    @logged()
    def LoadFileContents(self, Filename):
        with open(utils.path_join(self.base_path, Filename), 'rt') as f:
            return f.read()

    @logged()
    def ReturnValue(self, Value):
        """Helper function for unit tests, returns value """

        return Value

    @logged()
    def ReturnTrue(self, User=None):
        """Helper function for unit tests, returns true """

        return 'True'

    @logged()
    def ReturnFalse(self, User=None):
        """Helper function for unit tests, returns false """

        return 'False'

    @logged()
    def ReturnMatches(self, x, y):
        """Helper function for unit tests, returns true or false dependent on match  """

        if str(x) == str(y):
            return 'True'
        else:
            return 'False'

    @logged()
    def CompareXML(self, ExpectedResultFile, XMLFile, ExceptionFile=None):
        """ Compares the two XML files using CompareXML class. """
        if self.base_path not in ExpectedResultFile:
            ExpectedResultFile = utils.path_join(self.base_path, ExpectedResultFile)

        XMLFile = utils.path_join(self.base_path, XMLFile)

        if ExceptionFile:
            ExceptionFile = utils.path_join(self.base_path, ExceptionFile)

        compare_xml.CompareXML(ExpectedResultFile, XMLFile, ExceptionFile)

    @logged()
    def CheckAllInList(self, Expected=None, Actual=None):
        """Check each value in Expected parameter are available in Actual parameter

        e.g Expected=123;ABC
        Actual =123;ZA1B;CDF;ABC
        """
        expected, actual = Expected.split(';'), Actual.split(';')

        utils.assertAllInList(expected, actual)

    @logged()
    def CheckNoneInList(self, Expected=None, Actual=None):
        """Check each value in Expected parameter are not available in Actual parameter

        e.g Expected=123;ABC
        Actual =ZA1B;CDF;555
        """
        expected, actual = Expected.split(';'), Actual.split(';')

        utils.assertNoneinList(expected, actual)
    
    @logged()
    def GetNthField(self, sFieldList, sField):
        """ Return nth field from sFieldList which is separated by semi-colon. """
        
        return sFieldList.split(';')[int(sField) - 1]

    @logged()
    def CheckUnorderedList(self, Expected=None, Actual=None):
        """ Check the items in the unordered lists match.

            Duplicates are not omitted from the comparison.

            Extra or missing elements will result in failure.
        """
        expected = Expected.split(';')
        expected.sort()
        actual = Actual.split(';')
        actual.sort()

        utils.assertEqual(expected, actual)

    @logged()
    def CheckEqual(self, Actual, Expected):
        """
        Compares actual to expected and raises an exception if different.
        """
        utils.assertEqual(Actual, Expected)