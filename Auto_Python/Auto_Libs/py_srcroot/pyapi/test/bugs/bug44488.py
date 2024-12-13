"""API test script for Bug 44488"""
from swig_pyapi import *
from pyapi.util import *
from pyapi.swxml import Parse
from pyapi.mwxml.mwMCAMappings import *
import itertools


# FIXME: Move these tests to py_srcroot/pyapi/test/api/params/mca_static_data.py
class TestBug44488(PyAPITestCase):
    """"GetStaticData test"""

    # Get all static extracts for each of the following users
    users = {'cmeuser': 'bug44488_cme',
             'vconcme': 'bug44488_cme_vcon'}

    # Some extracts require parameters
    parameters = { 'VCON User PARAMETER':  'VCONUser',
                   'Account Mappings XML': '<Mapping><ProductGroup>Credit Derivatives</ProductGroup><MappingType>LE</MappingType></Mapping>',
                   'BIC LEIs': '000001',
                   'MCAs' : MCAMappings('XCMEUS4FXXX','VCONLE1','N/A','Equity Index Option').toxml()}

    def testFetchNonExistentExtract(self):
        """Tests asking for completely non-existent extract"""
        for username, session in sessions:
            self.assertAPIError(session.GetStaticData, ('MadeUpExtractThatPlainDoesNotExist', '0'), swig_pyapi.SWERR_BadParameter)

    def testFetchNotPermissionedExtract(self):
        """Tests asking for extract that exists for other participants only"""
        extracts_per_session = {}
        for username, session in sessions:
            extracts_per_session[session] = frozenset(session.GetStaticData(swig_pyapi.SW_SD_CATEGORY_AVAILABLE_EXTRACTS,'0').split(','))

        all_extracts = frozenset(itertools.chain.from_iterable(extracts_per_session.values()))

        for username, session in sessions:
            for extract in all_extracts - extracts_per_session[session]:
                param = TestBug44488.parameters.get(extract, '0')
                self.assertAPIError(session.GetStaticData, (extract, param), swig_pyapi.SWERR_BadParameter)

    def testBadXMLInputs(self):
        """Tests available extracts for a user"""
        bad_params = { 'Account Mappings XML':
                       ('NotEvenXML',
                        '<Mapping><MissingCloseTag>Credit<MappingType>LE</MappingType></Mapping>',
                        '<Mapping><OpeningTag>Credit<MismatchingClosingTag><MappingType>LE</MappingType></Mapping>',
                        '<Mapping><ParameterMissing>Credit Derivatives</ParameterMissing><MappingType>LE</MappingType></Mapping>') }

        for username, session in sessions:
            available = frozenset(session.GetStaticData(swig_pyapi.SW_SD_CATEGORY_AVAILABLE_EXTRACTS,'0').split(','))

            for extract, params in bad_params.iteritems():
                if extract in available:
                    for param in params:
                        self.assertAPIError(session.GetStaticData, (extract, param), swig_pyapi.SWERR_BadParameter)

    def testFetchStaticDataExtracts(self):
        """Tests available extracts for a user"""
        for username, session in sessions:
            available = session.GetStaticData(swig_pyapi.SW_SD_CATEGORY_AVAILABLE_EXTRACTS,'0').split(',')

            for extract in available:
                param = TestBug44488.parameters.get(extract, '0')
                # mca_static_data.py exists for the MCA case
                if extract != swig_pyapi.SW_SD_CATEGORY_MCA and extract != swig_pyapi.SW_SD_CATEGORY_PARTICIPANT_INFO_DATA:
                    # Ensure that the XML parses
                    Parse(session.GetStaticData(extract, param))
                    # FIXME: XSD Checking

    def testLEIBICSExtract(self):
        """Tests BIC LEIs error cases for a user"""
        for username, session in sessions:
            available = session.GetStaticData(swig_pyapi.SW_SD_CATEGORY_AVAILABLE_EXTRACTS,'0').split(',')
            extract = "BIC LEIs"
            if extract in available:
                self.assertAPIError(session.GetStaticData, (extract, ''), swig_pyapi.SWERR_BadParameter)
                xml = session.GetStaticData(extract, 'ZZZZ') # invalid BIC should still return xml
                Parse(xml) # Check it parses

if __name__ == "__main__":
    PyAPITestProgram()
