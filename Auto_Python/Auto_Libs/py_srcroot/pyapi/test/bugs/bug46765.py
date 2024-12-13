#!/usr/bin/env python
# -*- coding: utf-8

# If this test fails with the following error:

# E
# ======================================================================
# ERROR: testCharacters (__main__.TestBug46765)
# Sending esoteric characters in Additional Field 1 and checking if results are as expected.
# ----------------------------------------------------------------------
# Traceback (most recent call last):
#   File ".../.../py_srcroot/pyapi/test/bugs/bug46765.py", line 61, in testCharacters
#     self.submitAndCheck(description, characterexpected)
#   File ".../.../py_srcroot/pyapi/test/bugs/bug46765.py", line 22, in submitAndCheck
#     swml = self.sender.DealGetSWML(SWML_RECOMMENDED, dvh)
#   File ".../.../py_srcroot/pyapi/session.py", line 210, in <lambda>
#     function = lambda self, *args: self.checkedCall(func, self.lh, *args)
#   File ".../.../py_srcroot/pyapi/util.py", line 130, in checkedCall
#     return APISession.checkedCall(self, function, *args)
#   File ".../.../py_srcroot/pyapi/session.py", line 395, in checkedCall
#     raise APIError(name, args, return_code, return_values, self.GetLastErrorSpecificsEx())
# APIError: SWERR_InternalError on call to SW_DealGetSWML('1901', '9999.0',
# '322166AABC1611E0AA8D0017A477FC0C32216B28BC1611E0AA8D0017A477FC0C'):"Internal Server Error.  Please contact
# your local support desk and quote MarkitWire incident ID C8FDC13F. (swml_lib2/swml2_generator.cpp:743:
# exception: unexpected exception generating SWML.)"
#
# ----------------------------------------------------------------------
# Ran 1 test in 28.069s
#
# FAILED (errors=1)
#
# Then it is likely that xalan has been upgraded and not modified to fix bug 46765.
#
# The fix can be found in .../.../xalan/c/src/xalanc/XMLSupport/FormatterToXML.cpp in accumDefaultEscape.

# Comment out the code that reads:
#
# else if( XalanUnicode::charNEL == ch )
# {
#     if(m_isXML1_1)
#     {
#         writeNumberedEntityReference(ch);
#     }
#     else
#     {
#         throwInvalidCharacterException(ch, getMemoryManager());
#     }
# }
#
# The error is caused because an ellipsis character (...) has exactly the same code as charNEL (NEwLine
# character) of 0x85 (133 ascii, 205 octal). CharNEL is treated as a newline character by the xerces
# parser. Unfortunately, this character can (and does) appear in fields like "Additional Field 1". See the bug
# for more information.
#
# When commented out, the ellipsis character will be output as an escaped sequence ("&#133;")
#

import re
import unittest
from pyapi.util import *
from swig_pyapi import *
from pyapi.swxml import ReaddressDirectDeal, GetValue, PrivateData
from test_common import *

class TestBug46765(PyAPITestCase):

    community_id = 100
    users = {'sender': 'bankAdapi1',
             'receiver': 'enduserAeut1'}

    characters = {
        'exlamation mark': ('!', '!'),
        'digit zero': ('0', '0'),
        'colon': (':', ':'),
        'upper case letter A': ('A', 'A'),
        'upper case letter A char unicode': (u'\u0041', 'A'),
        'upper case letter A char hex': ('\x41', 'A'),
        'upper case letter A char oct': ('\101', 'A'),
        'upper case letter A char escaped sequence': ('&#65;', '&amp;#65;'),
        'ampersand': ('&', '&amp;'),
        'left square bracket': ('[', '['),
        'lower case letter a': ('a', 'a'),
        'pound sign (GBP)': (u'\u00A3', '\xC2\xA3'),
        'inverted exclamation mark': ('\xA1', '\xA1'),
        'yen sign': ('\xA5', '\xA5'),
        'inverted question mark': ('\xBF', '\xBF'),
        'ellipsis': ('\x85', '&#133;'),
        'euro symbol': ('\x80', '&#128;'),
        'small ligature oe': ('\x99', '&#153;'),
        }

    @gen_curried_tests(case=characters.keys())
    @unittest.skipIf(session_backend != 'swig', 'python to Java bridge cannot handle latin-1 (expects UTF-8')
    def testCharacters(self, case):
        """Sending esoteric characters in MessageText and checking if results are as expected."""
        char, expected = self.characters[case]

        # Can't use CompleteDirectDeal as we want to send a chat message with special chars.
        swdml = self.readSrcFile('sample_trades/valid/swdml/4.2/SingleCurrencyInterestRateSwap/42_IRS_DKK.xml.swdml.xml')
        swdml = ReaddressDirectDeal(swdml, self.sender, self.receiver)
        dvh = self.sender.SubmitNewDirectDeal(swdml, PrivateData(), self.receiver, char)
        swml = self.sender.DealGetSWML(SWML_RECOMMENDED, dvh)
        self.sender.DealWithdraw(dvh)

        actual = re.search('<swMessageText>(.*)</swMessageText>', swml).group(1)
        self.assertEqual(actual, expected)

if __name__ == "__main__":
    PyAPITestProgram()

