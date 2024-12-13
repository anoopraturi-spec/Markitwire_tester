import unittest
import swig_pyapi
from test_common import TestProgramEx

class NoIniFile(unittest.TestCase):

    def testNoIniFile(self):
        self.assertEqual(swig_pyapi.SW_Initialise('No_such_ini_file', 0), swig_pyapi.SWERR_BadParameter)

if __name__ == "__main__":
    TestProgramEx()
