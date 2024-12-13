""" Compile all API stylesheets to ensure they are consistent/compilable """

from pyapi.util import *
from pyapi.swxml import Parse, EvalXPath

class TestCompileAllStylesheets(PyAPITestCase):

    users = {'sender': 'check_apicontrol' }

    # These fail on empty input documents
    exclude = ('csv2swdml-trade.xsl', 'csv2cancellationFee.xsl', 'csv2exercise.xsl', 'csv2privateData.xsl')

    def testCompile(self):
        # Get the stylesheets listed in APIControl
        rootPath = os.path.join(os.getenv("SW_UNIT_TEST_BLDROOT"), 'api', 'files')
        controlPath = os.path.join(rootPath, 'APIControl.xml')
        for xsl in EvalXPath(Parse(open(controlPath).read()), '/Control/Registrations/File/text()'):
            # Compile 'em
            if xsl not in self.exclude:
                f = os.path.join(rootPath, xsl)
                self.sender.TransformXML(f, f, '<foo/>')

if __name__ == "__main__":
    PyAPITestProgram()
