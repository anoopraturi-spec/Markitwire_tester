""" API test script for Bug 34426 """

import swig_pyapi
from pyapi.util import *
from pyapi.swxml import ReaddressDirectDeal, GetAttribute

# API users can now call SW_GetLongFromShortSWDMLEx which allows to specify the swdmlVersion

class TestBug34426(PyAPITestCase):

    community_id = 64
    users = {'session': 'bankAdapi1',
             'receiver': 'bankBdapi1'}

    def testGetLongFromShort(self):
        """Retrieving various version of long form from short form, using the old (GetLongFromShortSWDML) or new function (GetLongFromShortSWDMLEx)"""

        # Load a short form deal version 3-0 and readdress it
        sf30 = self.parseSampleTrade("{{sample_trades/valid/sf_swdml/3.0/Irs/GBP.xml.swdml.xml}}")
        sf30 = ReaddressDirectDeal(sf30, self.session, self.receiver)

        # Get long form from short using the old function: should work as usual and return same version as short form
        longForm30 = self.session.GetLongFromShortSWDML(sf30, self.receiver)
        self.assertEqual(GetAttribute(longForm30, 'SWDML', 'version'), '3-0')

        # New function should still allow to get same version if explicitly requested
        longForm30 = self.session.GetLongFromShortSWDMLEx(sf30, self.receiver, swig_pyapi.SWDML_3_0)
        self.assertEqual(GetAttribute(longForm30, 'SWDML', 'version'), '3-0')

        # Should also allow to get 4.2 off 3.0 short form
        longForm42 = self.session.GetLongFromShortSWDMLEx(sf30, self.receiver, swig_pyapi.SWML_4_2)
        self.assertEqual(GetAttribute(longForm42, 'FpML', 'version'), '4-2')

        # What happens when called with an empty string ?
        with AssertAPIError(swig_pyapi.SWERR_BadParameter) as cm:
            self.session.GetLongFromShortSWDMLEx(sf30, self.receiver, "")

        # Use of recommended should work/not raise (at the time of writing of this bug this is 3.0 for IRS)
        self.session.GetLongFromShortSWDMLEx(sf30, self.receiver, swig_pyapi.SWML_RECOMMENDED)

if __name__ == "__main__":
    PyAPITestProgram()
