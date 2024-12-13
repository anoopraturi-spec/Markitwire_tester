"""Test for API handling of API issues"""

import os
import sys
import unittest
from pyscal.test import PyscalTestProgram, PyscalTestCase

from optparse import OptionParser

from pyscal.tools import rtapi

allRegions = ['Europe', 'Japan', 'AEJ', 'Americas']
allDocsSubTypes = ['Private', '2004 ISDA', '2006 ISDA', '2007 ISDA']

def formPath(filename):
    return os.path.join(os.getenv('SW_UNIT_TEST_SRCROOT'), filename)

def getTradeFilename(region, docsSubType):

    if region == 'Europe':
        if docsSubType is None:
            return formPath('sample_trades/valid/swdml/4.2/Equity_Share_Option/4.2_ESO_EUR_ExchangeLookAlikeWithDC1.xml.swdml.xml')
        if docsSubType == '2007 ISDA':
            return formPath('sample_trades/valid/swdml/4.6/Equity_Index_Option/4.6_EIO_GBP_MEIA_Close.xml.swdml.xml')
    if region == 'Americas':
        if docsSubType is None:
            assert False, "Sample trade deleted in p4c174358."
            return formPath('py_srcroot/pyscal/test/products/equities/sample_trades/4.2_ESO_USD_CashSettled_WildMCA.xml.swdml.xml')
        if docsSubType == '2004 Interdealer':
            return formPath('sample_trades/valid/swdml/4.2/Equity_Share_Option/4.2_ESO_USD_2004Interdealer.xml.swdml.xml')
    if region == 'AEJ':
        if docsSubType == '2006 ISDA':
            return formPath('sample_trades/valid/swdml/4.6/Equity_Index_Option/4.6_EIO_AEJ_XCCY_PercentInput.xml.swdml.xml')
    if region == 'Japan':
        if docsSubType == '2005 ISDA':
            return formPath('sample_trades/valid/swdml/4.2/Equity_Share_Option/4.2_ESO_TKY_WithDC.xml.swdml.xml')
    raise Exception, 'No file for %s %s' % (region, docsSubType)

# Need an options object for calling rtapi
# TODO restore this when we can make it play nicely with the PyscalTestprogram cmd line
# Not urgent as these tests have been disabled for years
"""
parser = OptionParser(description=__doc__)
(options, args) = parser.parse_args()
options.check = False
options.update_swml = False
options.verbose = False
options.dump_attributes = False
options.dump_swml = False
options.update_swml = False
options.print_selection_description = False
options.deduce_mca = False
options.today = None
"""

# Switching this test off until we figure out what's going
# on with generic MCAs, which seem to have been disabled altogether
@unittest.skip('WARNING: Test temporarily disabled')
class TestIssues(PyscalTestCase):

    """Scenarios:

    1. Wildcard - the docs sub type is not specified in the trade xml (i.e. the tag is empty)

    2. Docs sub type specified in trade xml

    For each scenario there are 3 sub-scenarios:

    a. No MCAs in place
    b. Single MCA in place
    c. Multiple MCAs in place

    and further:

    2bi. The specified MCA matches the one in place
    2bii. The specified MCA doesn't match the one in place

    2ci. The specified MCA is one of the ones in place
    2cii. The specified MCA is not one of the ones in place

    Furthermore there is an exception for the case of european ISDA 2004/2007
    MCAs in that if 2004 is specified and 2007 is in place, 2004 is automatically
    re-interpreted as meaning 2007. This is an anomaly however.

    Tests also need to cover the four different regions (AEJ, Americas, Japan and
    Europe) because although in theory the logic is identical the current code
    treats some regions slightly differently, because for example it assumes that
    Europe/Japan can't have multiple MCAs.

                 In place MCAs
                 -------------
    TradeXML     None   One+    One-    Multiple+   Multiple-
    --------     ----   ----    ----    ---------   ---------
    Wildcard     Ea     S       -       Eb          -
    Specified    Ec     S       Ed      S           Ee

    Key:
        -/+: + indicates matching MCA
        Ex : Error condition, see below
        S  : Success

    Errors
    ------
    Ea (Options): "The supplied master confirmation type does not exist between the two parties."
    Ea (Swaps):   "Something was wrong with the SWDML submitted [No docs sub type is configured for LE pair...

    Eb (Options): "Unexpected value encountered for DocsSubType. More than one master confirmation type exists between the given parties. Clients need to explicitly specify the master confirmation type for thistrade."
    Eb (Swaps):   "A generic MCA 'XXX' was submitted. This is not valid when there is more than one MCA/Docs Sub Type pair available for the selected legal entities"

    Ec (Options): "Invalid DocsSubType. Submitted value: XXX. The supplied master confirmation type does not exist between the two parties."
    Ec (Swaps):   "No docs sub type is configured for LE pair 'XXX, XXX' for docs type 'XXX'"

    Ed (Options): "Invalid DocsSubType. Submitted value: XXX. System value: XXX
    Ed (Swaps):   "Submitted docs sub type 'XXX' does not match expected docs sub type 'XXX'"

    Ee (Options): "Invalid DocsSubType. Submitted value: XXX. System value: XXX"
    Ee (Swaps):   "Submitted docs sub type 'XXX' does not match expected docs sub type 'XXX'"

    """

    def expectErrorWithFilename(self, tradeFilename, error):

        try:
            rtapi.process_file(options, tradeFilename)
            self.assert_(False, 'Expected an error containing: "%s"' % error)
        except Exception, e:
            if str(e).find(error) < 0:
                self.assert_(False, "Expected error \"%s\" not found in error \"%s\"" % (error, str(e)))

    def expectError(self, region, specifiedDST, error):

        tradeFilename = getTradeFilename(region, specifiedDST)
        self.expectErrorWithFilename(tradeFilename, error)

    def test_1a_EquityOption(self):

        rtapi.fw.inPlaceMcas = ''

        for region in ['Europe', 'Americas']:
            self.expectError(region, None, 'The supplied master confirmation type does not exist between the two parties.')

    def test_1a_EquitySwap(self):

        rtapi.fw.inPlaceMcas = ''
        assert False, "Sample trade deleted in p4c174358."
        tradeFilename = formPath('py_srcroot/pyscal/test/products/equities/sample_trades/003a1.4.9.xml.swdml.xml')
        self.expectErrorWithFilename(tradeFilename, 'Something was wrong with the SWDML submitted [No docs sub type is configured for LE pair')

    def test_1b_EquityOption(self):

        for docsSubType in ['2005 ISDA', ]:
            mcaDate = '2005-01-01'
            rtapi.fw.inPlaceMcas = ';'.join([mcaDate, docsSubType])

            for region in ['Europe', 'Americas']:
                tradeFilename = getTradeFilename(region, None)

                entity = rtapi.process_file(options, tradeFilename)

                self.assertEqual(entity['Docs Sub Type'], docsSubType)
                self.assertEqual(str(entity['Master Confirmation Date']), mcaDate)

    def test_1b_EquitySwap(self):
        # Bug 30878

        rtapi.fw.inPlaceMcas = '2004-01-01;2004 Interdealer'
        assert False, "Sample trade deleted in p4c174358."
        tradeFilename = formPath('py_srcroot/pyscal/test/products/equities/sample_trades/003a1.4.9.xml.swdml.xml')
        entity = rtapi.process_file(options, tradeFilename)
        self.assertEqual(entity['Docs Sub Type'], '2004 Interdealer')
        self.assertEqual(str(entity['Master Confirmation Date']), '2004-01-01')

    def test_1c_EquityOption(self):

        error = 'Unexpected value encountered for DocsSubType. More than one master confirmation type exists between the given parties. Clients need to explicitly specify the master confirmation type for this trade.'

        for docsSubTypes in [
                ('2005-01-01;2005 ISDA', '2005-01-01;2006 ISDA'),
                ('2005-01-01;2004 ISDA', '2005-01-01;Private', '2005-01-01;2007 ISDA'),
                ]:

            rtapi.fw.inPlaceMcas = ';'.join(docsSubTypes)

            for region in ['Europe', 'Americas']:
                tradeFilename = getTradeFilename(region, None)

                # Fudge to accommodate existing behaviour, for europe/japan multiple
                # MCAs are ignored
                if region in ['Europe', 'Japan']:
                    print 'WARNING: Ignoring multiple MCAs for region %s' % region
                    rtapi.process_file(options, tradeFilename)
                    continue

                self.expectError(region, None, error)

    def test_1c_EquitySwap(self):

        rtapi.fw.inPlaceMcas = '2004-01-01;2004 Interdealer;2005-01-01;2006 ISDA'
        assert False, "Sample trade deleted in p4c174358."
        tradeFilename = formPath('py_srcroot/pyscal/test/products/equities/sample_trades/003a1.4.9.xml.swdml.xml')
        self.expectErrorWithFilename(tradeFilename, 'A generic MCA \'Americas Master\' was submitted. This is not valid when there is more than one MCA/Docs Sub Type pair available for the selected legal entities')

    def test_2a_EquityOption(self):

        rtapi.fw.inPlaceMcas = ''

        for region, docsSubType in (
                ('Europe', '2007 ISDA'),
                ('Japan', '2005 ISDA'),
                ('AEJ', '2006 ISDA'),
                ('Americas', '2004 Interdealer'),
                ):

            self.expectError(region, docsSubType, 'Invalid DocsSubType. Submitted value: %s. The supplied master confirmation type does not exist between the two parties.' % docsSubType)

    def test_2a_EquitySwap(self):

        rtapi.fw.inPlaceMcas = ''
        tradeFilename = formPath('sample_trades/valid/swdml/4.9/Equity_Share_Swap/1859273_SWDML.xml.swdml.xml')
        self.expectErrorWithFilename(tradeFilename, 'No docs sub type is configured for LE pair \'BIC1,METRO123\' for docs type \'European Master\'')

    def test_2bi_EquityOption(self):

        mcaDate = '2005-01-01'

        for docsSubType in ['2007 ISDA', ]:
            for region in ['Europe',]:
                rtapi.fw.inPlaceMcas = ';'.join([mcaDate, docsSubType])
                tradeFilename = getTradeFilename(region, docsSubType)
                entity = rtapi.process_file(options, tradeFilename)
                self.assertEqual(entity['Docs Sub Type'], docsSubType)
                self.assertEqual(str(entity['Master Confirmation Date']), mcaDate)

    def test_2bi_EquitySwap(self):
        # Bug 31122

        rtapi.fw.inPlaceMcas = '2000-01-01;2007 ISDA'
        tradeFilename = formPath('sample_trades/valid/swdml/4.9/Equity_Share_Swap/1859273_SWDML.xml.swdml.xml')
        entity = rtapi.process_file(options, tradeFilename)
        self.assertEqual(entity['Docs Sub Type'], '2007 ISDA')
        self.assertEqual(str(entity['Master Confirmation Date']), '2000-01-01')

    def test_2bii_EquityOption(self):

        for region in ['Europe', ]:
            for docsSubTypesInPlace, specifiedDocsSubType in [
                    ('2005-01-01;2004 Interdealer', '2007 ISDA')
                    ]:

                rtapi.fw.inPlaceMcas = docsSubTypesInPlace
                self.expectError(region, specifiedDocsSubType, 'Invalid DocsSubType. Submitted value: %s. System value: %s' % (specifiedDocsSubType, docsSubTypesInPlace.split(';')[1]))

    def test_2bii_EquitySwap(self):

        rtapi.fw.inPlaceMcas = '2000-01-01;2006 ISDA'
        tradeFilename = formPath('sample_trades/valid/swdml/4.9/Equity_Share_Swap/1859273_SWDML.xml.swdml.xml')
        self.expectErrorWithFilename(tradeFilename, "Submitted docs sub type '2007 ISDA' does not match expected docs sub type '2006 ISDA'")

    def test_2ci_EquityOption(self):

        for region in ['Europe', ]:
            for region, specifiedDocsSubType, expectedMCDate, docsSubTypes in [
                    ('Europe', '2007 ISDA', '2005-01-01', ('2005-01-01;2007 ISDA', '2006-01-01;2004 Interdealer')),
                    ('Europe', '2007 ISDA', '2005-01-01', ('2006-01-01;2004 Interdealer', '2005-01-01;2007 ISDA')),
                    ('Americas', '2004 Interdealer', '2005-01-01', ('2005-01-01;2004 Interdealer', '2004-01-01;2008 ISDA')),
                    ('Americas', '2004 Interdealer', '2005-01-01', ('2008-01-01;2008 ISDA', '2005-01-01;2004 Interdealer')),
                    ]:

                rtapi.fw.inPlaceMcas = ';'.join(docsSubTypes)
                tradeFilename = getTradeFilename(region, specifiedDocsSubType)
                entity = rtapi.process_file(options, tradeFilename)
                self.assertEqual(entity['Docs Sub Type'], specifiedDocsSubType)
                self.assertEqual(str(entity['Master Confirmation Date']), expectedMCDate)

    def test_2ci_EquitySwap(self):

        rtapi.fw.inPlaceMcas = '2000-01-01;2006 ISDA;2000-01-01;2007 ISDA'
        tradeFilename = formPath('sample_trades/valid/swdml/4.9/Equity_Share_Swap/1859273_SWDML.xml.swdml.xml')
        entity = rtapi.process_file(options, tradeFilename)
        self.assertEqual(entity['Docs Sub Type'], '2007 ISDA')
        self.assertEqual(str(entity['Master Confirmation Date']), '2000-01-01')

    def testSpecifiedMultipleMCAs_NoMatch(self):
        # 2cii

        for region in ['Europe', ]:
            for docsSubTypes, specifiedDocsSubType in [
                    (('2005-01-01;2004 Interdealer', '2005-01-01;2006 ISDA'), '2007 ISDA')
                    ]:

                rtapi.fw.inPlaceMcas = ';'.join(docsSubTypes)
                self.expectError(region, specifiedDocsSubType, 'Invalid DocsSubType. Submitted value: %s. System value: %s' % (specifiedDocsSubType, docsSubTypes[0].split(';')[1]))

    def test_2cii_EquitySwap(self):

        rtapi.fw.inPlaceMcas = '2000-01-01;2006 ISDA;2005-01-01;2004 Interdealer'
        tradeFilename = formPath('sample_trades/valid/swdml/4.9/Equity_Share_Swap/1859273_SWDML.xml.swdml.xml')
        self.expectErrorWithFilename(tradeFilename, 'Submitted docs sub type \'2007 ISDA\' does not match expected docs sub type \'2006 ISDA\'')

if __name__ == "__main__":
    PyscalTestProgram()
