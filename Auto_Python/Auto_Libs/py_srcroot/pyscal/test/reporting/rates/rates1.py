from pyscal.test.reporting import *
from pyscal.test.reporting.rates import createIRS

import _pyscal
import pyscal
import pyscal.factoryplus

import os
from pyscal.test import PyscalTestProgram, PyscalTestCase
from test_common import gen_curried_tests
import lxml.objectify
import lxml.etree

# Various server functions that we need to mock up
cache = fw.serverFunctionCache
# Enable P43/P45 for everyone/all product types
cache[('GetReportingEntityTypePreferences','*','*','*','*')] = 'true;true;true;true'
gle = ('GetReportingLevelForLE','*','*','*')
cache[gle] = 'MSP;false;;;'

# define summary_ which is like summary but with an extra field
# Not sure if this is a great way of doing this really
summary_ = lambda request: summary(request, fields=summary.func_defaults[0]+['regime',])

class TestCase(PyscalTestCase):

    __ALL_REGIMES = ['ODRF', 'DF', 'JFSA', 'EMIR', 'HKMA']
    #TODO enable when ready __ALL_REGIMES = ['ODRF', 'DF', 'JFSA', 'EMIR', 'HKMA', 'MAS', 'ASIC']

    def testJFSA(self):
        entity = createIRS()
        entity['USI'] = 'mock_usi_value'
        entity['USI Namespace'] = '101MARKSRV'
        entity['JF Within Jurisdiction'] = True
        entity['JF UTI Namespace'] = '0000452A'
        entity['USI To UTI Copy Enabled'] = True

        # first get a PTC
        entity['JF Report PTC'] = 'Yes if JFSA' # list of options in All Report Agreement Options
        self.assertTrue(entity.isValid())

        requests = GetJFReportRequests(entity, 'Originator')
        self.assertSequenceEqual([summary_(request) for request in requests], [
            ['JFSA', 'STATE:PTC', 'New', 'Trade', '', 'JFSA'],
            ])
        reports = [GenerateReport(request, entity) for request in requests]

        # now check that requests ok for CONF too
        entity['JF Report CONF'] = 'Yes if JFSA' # list of options in All Report Agreement Options
        entity['Process State'] = 'Done'
        entity['Private Booking State'] = 'Done'
        entity['DF Reporting Side'] = entity['Originator']
        entity['HK Intermediary Via'] = 'DTCCGTR'

        requests = GetJFReportRequests(entity, 'Originator')
        self.assertSequenceEqual([summary_(request) for request in requests], [
            ['JFSA', 'STATE:CONF', 'New', 'Trade', '', 'JFSA'],
            ])
        reports = [GenerateReport(request, entity) for request in requests]

    def _testClassification(self, lvl, classification, omit = False):
        irs = createIRS()
        gle_value = '{};false;;;'.format(lvl)
        overrides = { gle : gle_value }

        if omit:
            # simulating getting back reporting preferences where the omit cpy us fin indicator is set to true
            # two rows of results so gets set twice as it applies across an asset class but these results are returned
            # per report type
            # using format below just to make it clearer which value actually counts
            key = ('GetReportingPreferenceForLE', '*', '*', '*', '*', '*')
            value = """\
CONF;Yes;DTCC SDR via DTCC GTR;false;false;false;false;false;false;false;false;{};PET;Yes;DTCC SDR via DTCC GTR;false;false;false;false;false;false;false;false;{}""".format('true', 'true')
            overrides[key] = value

        with OverrideCache(cache, overrides):
            pyscal.test.reporting.makeReportableForSide(irs, 'Originator')
            self.assertTrue(irs.isValid())

            requests = GetDFReportRequests(irs, 'Originator')

            for request in requests:
                report = GenerateReport(request, irs)
                report = lxml.etree.fromstring(report)
                #print lxml.etree.tostring(report, pretty_print = True)
                classifications = report.xpath("//fpml:classification/text()", namespaces = fpml_namespace)
                orgtypes = report.xpath("//fpml:organizationType/text()", namespaces = fpml_namespace)
                self.assertEqual(len(classifications), 1 if omit else 2)
                self.assertEqual(classifications[0], classification)
                # Test OrganizationType Tag
                if len(orgtypes):
                    self.assertEqual(len(orgtypes), 1 if omit else 2)
                    self.assertEqual(orgtypes[0], lvl if lvl == 'SD' or lvl == 'MSP' else 'non-SD/MSP')

    def testFinClassification(self):

        self._testClassification('FIN', 'Financial')

    def testFinClassSDOrgType(self):

        self._testClassification('SD', 'Financial')

    def testFinClassMSPOrgType(self):

        self._testClassification('MSP', 'Financial')

    def testFinClassificationOmit(self):

        self._testClassification('FIN', 'Financial', omit = True)

    def testNonClassification(self):

        self._testClassification('NON', 'NonFinancial')

    def testNonClassificationOmit(self):

        self._testClassification('NON', 'NonFinancial', omit = True)

    def testBlankClassification(self):

        self._testClassification('', 'Financial')

    def testIRS_1(self):
        self._testIRS_1(True, True, 'Yes if RCP', 'Yes if RCP', 'Yes if RCP', 'Yes if RCP')

    def testIRS_2_interAffExcempt(self):
        self._testIRS_2(True, True, 'Yes if RCP', 'Yes if RCP', 'Yes if RCP', 'Yes if RCP', True, 'CFTC', 'CFTC', 'CFTC')

    def testIRS_2_noInterAffExempt(self):
        self._testIRS_2(True, True, 'Yes if RCP', 'Yes if RCP', 'Yes if RCP', 'Yes if RCP', False, 'CFTC', 'CFTC', 'CFTC')

    def _testIRS_1(self, isDone, priceFormingEvent, reportRTR, reportCONF, reportPET, reportLIFECYCLE):

        irs = createIRS()
        attrs = [
            # Attributes of an IRS to do with reporting
            ('DF Reporting Side', str(irs.sideId)),
            ('USI', 'foobarbaz'),
            ('USI Namespace', '101MARKSRV'),
            ('Price Forming Event', priceFormingEvent),
            ('DF Report RTR', reportRTR),
            ('DF Report CONF', reportCONF),
            ('DF Report PET', reportPET),
            ('DF Report LIFECYCLE', reportLIFECYCLE),
        ]
        for name, value in attrs:
            irs[name] = value
        if isDone:
            irs['Process State'] = 'Done'
        self.assertTrue(irs.isValid())

        requests = GetDFReportRequests(irs, 'Originator')

        for request in requests:

            # At this point we can check that the request looks as expected
            self.assertEqual(request['mevString'], str(irs.versionId))
            self.assertEqual(request['regime'], 'DF')
            self.assertEqual(request['regulator'], 'CFTC')
            self.assertEqual(request['reportTo'], 'DTCC SDR')
            self.assertEqual(request['fromBic'], 'ONBBKLEA1')
            self.assertEqual(request['toBic'], 'ONBBKLEB1')
            # TODO: assert the rest of the attributes as well

            # Generate the report
            report = GenerateReport(request, irs)
            self.assertTrue(report)

            # Check the report
            report = lxml.objectify.fromstring(report)

            if request['reportType'] == 'RT':

                self.assertEqual(len(report.party), 5)
                self.assertEqual(report.party[0].get('id'), 'MarkitSERV')
                self.assertEqual(report.party[1].get('id'), 'partyA')
                self.assertEqual(report.party[2].get('id'), 'partyB')

                self.assertEqual(report.party[0].partyId, '0000452A')
                self.assertEqual(report.party[1].partyId, 'LEI_FOR_ONBBKLEA1_ISSUER_FOR_ONBBKLEA1')
                self.assertEqual(report.party[2].partyId, 'LEI_FOR_ONBBKLEB1_ISSUER_FOR_ONBBKLEB1')

                self.assertEqual(report.trade.tradeHeader.partyTradeIdentifier.issuer, '101MARKSRV')
                self.assertEqual(report.trade.tradeHeader.tradeInformation.reportingRegime.reportingPurpose, 'RT')

                self.assertEqual(report.trade.swap.swapStream[1].calculationPeriodAmount.calculation.fixedRateSchedule.initialValue, 0.05)

    def _testIRS_2(self, isDone, priceFormingEvent, reportRTR, reportCONF, reportPET, reportLIFECYCLE, interAffExempt, mcJuris, endUserExemptA, endUserExemptB):

        irs = createIRS()
        attrs = [
            # Attributes of an IRS to do with reporting
            ('DF Reporting Side', str(irs.sideId)),
            ('USI', 'foobarbaz'),
            ('USI Namespace', '101MARKSRV'),
            ('Price Forming Event', priceFormingEvent),
            ('DF Report RTR', reportRTR),
            ('DF Report CONF', reportCONF),
            ('DF Report PET', reportPET),
            ('DF Report LIFECYCLE', reportLIFECYCLE),
            ('Inter Affiliate Exemption', interAffExempt),
            ('Mandatory Clearing', mcJuris),
            ('Clearing Exemption A', endUserExemptA),
            ('Clearing Exemption B', endUserExemptB),
        ]
        for name, value in attrs:
            irs[name] = value
        if isDone:
            irs['Process State'] = 'Done'
        self.assertTrue(irs.isValid())

        requests = GetDFReportRequests(irs, 'Originator')

        for request in requests:

            # At this point we can check that the request looks as expected
            self.assertEqual(request['mevString'], str(irs.versionId))
            self.assertEqual(request['regime'], 'DF')
            self.assertEqual(request['regulator'], 'CFTC')
            self.assertEqual(request['reportTo'], 'DTCC SDR')
            self.assertEqual(request['fromBic'], 'ONBBKLEA1')
            self.assertEqual(request['toBic'], 'ONBBKLEB1')
            # TODO: assert the rest of the attributes as well

            # Generate the report
            report = GenerateReport(request, irs)
            self.assertTrue(report)

            # Check the report
            report = lxml.objectify.fromstring(report)

            partyTradeInfo = report.trade.tradeHeader.partyTradeInformation
            #print lxml.etree.tostring(partyTradeInfo)
            if request['reportType'] == 'RT' and interAffExempt:
                self.assertEqual(len(partyTradeInfo), 2)
                self.assertEqual(partyTradeInfo[0].relatedParty.role, 'AffiliateExemption')
                self.assertEqual(partyTradeInfo[1].relatedParty.role, 'AffiliateExemption')

            if request['reportType'] == 'RT' and not interAffExempt:
                self.assertEqual(len(partyTradeInfo), 2)
                self.assertTrue(partyTradeInfo[0].endUserException)
                self.assertTrue(partyTradeInfo[1].endUserException)

    def testBackloadingFlagDF(self):
        """ test the default behaviour for Price Forming Flag when Backloading is set"""

        priceForming = 'Price Forming Event'
        P43Applies, gotBlockUSI = True, False
        states = [('New', False), ('Amended', True), ('Cancelled', True)]
        ## there is more functionality in 10.1 meaning this will need to be extended
        for (contractState, expectedResult) in states:
            irs = createIRS()
            irs.setAttributes({'Price Forming Event' : expectedResult,
                               'Contract State' : contractState,
                               'Backload Indicator' : True})
            self.assertEqual(irs.isEnabled(priceForming),
                             expectedResult,
                            '%s should %s be enabled when Backloading is True and Contract State is %s'%
                            (priceForming, "not" if expectedResult == False else "", contractState))
            ## should really be testing the attribute rather than the calc function -
            ## in order to do this, will need to overload some servercalls, GetReportingEntityTypePreferences
            self.assertEqual(irs.CalculatePriceFormingFlag(P43Applies, gotBlockUSI),
                             expectedResult,
                            '%s should be %s when Backloading is True and Contract State is %s'%
                            (priceForming, expectedResult, contractState))

    def _testMJMasking(self, jurisdictions, masked):
        """
        Generic masking test case

        jurisdictions: dictionary of all "within jurisdiction" settings, keyed on regime name
        masked: list of which regimes are masked.
        """
        def isNotFalse(b): return b != False
        def isTrue(b): return b == True
        def asString(b): return {False:'false',True:'true',None:None}.get(b)

        irs = createIRS()
        # Attributes of an IRS to do with reporting
        irs['DF Reporting Side'] = str(irs.sideId)
        irs['USI'] = 'foobarbaz'
        irs['USI Namespace'] = '101MARKSRV'
        #irs['Price Forming Event'] = True
        irs['DF Report RTR'] = "Yes if RCP"
        irs['DF Report CONF'] = "Yes if RCP"
        irs['DF Report PET'] = "Yes if RCP"
        irs['DF Report LIFECYCLE'] = "Do Not Report"
        irs['DF Within Jurisdiction'] = jurisdictions['DF']
        irs['JF Within Jurisdiction'] = asString(jurisdictions['JFSA'])
        irs['ES Within Jurisdiction'] = asString(jurisdictions['EMIR'])
        irs['HK Within Jurisdiction'] = asString(jurisdictions['HKMA'])
        #irs['MAS Within Jurisdiction'] = asString(jurisdictions['MAS'])
        #irs['AS Within Jurisdiction'] = asString(jurisdictions['ASIC'])
        irs['JF Report PTC'] = "Yes if JFSA"
        irs['JF Report CONF'] = "Yes if JFSA"
        irs['JF UTI Namespace'] = '0000452A'
        irs['ES Report PTC'] = 'Yes if ESMA'
        irs['ES Report CONF'] = 'Yes if ESMA'
        irs['ES UTI Namespace'] = '0000452A'
        irs['HK Report PTC'] = 'Yes if HKMA'
        irs['HK Report CONF'] = 'Yes if HKMA'
        irs['HK Intermediary Via'] = 'DTCCGTR'
        irs['HK UTI Namespace'] = '0000452A'
        #irs['MAS Report PTC'] = "Yes if MAS"
        #irs['MAS Report CONF'] = "Yes if MAS"
        #irs['MAS UTI Namespace'] = '0000452A'
        #irs['AS Report PTC'] = "Yes if ASIC"
        #irs['AS Report CONF'] = "Yes if ASIC"
        #irs['AS UTI Namespace'] = '0000452A'
        irs['USI To UTI Copy Enabled'] = True
        irs['Process State'] = 'Done'
        self.assertTrue(irs.isValid())

        # transform into list of (in_flag, mask_flag, regime)
        data = [(jurisdictions[r], r in masked, r) for r in TestCase.__ALL_REGIMES]

        # Setup masking entries where enabled.
        keys = [regime for (isIn, isMasked, regime) in data if isMasked]
        keys = [('CheckLEMasked', 'ONBBKLEB1', 'ONBBKLEA1', 'Interest Rate Products', regime) for regime in keys]
        overrides = dict([(key, 'Y') for key in keys])

        # For ODRF we don't have a "Within Jurisdiction" attribute
        # Instead reporting is controlled at the LE level by an LE attribute
        # Inject the appropriate Enabled;Masked;Excluded return value
        odrfRet = 'T;F;F' if jurisdictions['ODRF'] else 'F;F;F'
        overrides[('IsReportingEnabled', 'DTCC GTR', 'ONBBKLEA1')] = odrfRet
        overrides[('IsReportingEnabled', 'DTCC GTR', 'ONBBKLEB1')] = odrfRet

        # Some useful maps
        regulators = {
                      'ODRF' : 'ODRF',
                      'DF' : 'CFTC',
                      'JFSA' : 'JFSA',
                      'EMIR' : 'ESMA',
                      'HKMA' : 'HKMA',
                      'MAS' : 'MAS',
                      'ASIC' : 'ASIC',
                      }
        destinations = {
                        'ODRF' : 'DTCC GTR',
                        'DF' : 'DTCC SDR',
                        'JFSA' : 'JTR',
                        'EMIR' : 'DTCC ETR',
                        'HKMA' : 'DTCC HKTR',
                        'MAS' : 'DTCC SGTR',
                        'ASIC' : 'DTCC AUTR',
                        }

        # Regimes we expect to see reports for (NOTE reporting only reports when in Jurisdiction is explicitly True)
        expectedRegimes = [regime for (isIn, isMasked, regime) in data if isIn]
        seenRegimes = []
        #print expectedRegimes
        with OverrideCache(cache, overrides):
            requests = GetReportRequests(irs, 'Originator')
            #for request in requests: print str(request) + "\n"
            for request in requests:
                #print request
                # Check that the request looks as expected
                self.assertEqual(request['mevString'], str(irs.versionId))
                requestRegime = request['regime']
                seenRegimes.append(requestRegime)
                self.assertTrue(requestRegime in expectedRegimes, "Unknown regime " + requestRegime)

                # ODRF report requests have the product class as the regulator?!
                expectedRegulator = 'Rates' if requestRegime == "ODRF" else regulators[requestRegime]
                self.assertEqual(request['regulator'], expectedRegulator)
                self.assertEqual(request['reportTo'], destinations[requestRegime])
                self.assertEqual(request['fromBic'], 'ONBBKLEA1')
                self.assertEqual(request['toBic'], 'ONBBKLEB1')

                # Check the report
                report = GenerateReport(request, irs)
                self.assertTrue(report)
                #if request['reportType'] == 'PET': print lxml.etree.tostring(lxml.etree.fromstring(report), pretty_print=True)

                # Name is withheld if we're masked for all regimes we're in
                # However ESMA adds a wrinkle as it goes into a seperate swimlane.
                # So this is ESMA swimlane it only needs to masked in ESMA.
                # If it's non-ESMA swimlane, has to be masked in everything else.
                if requestRegime == "EMIR":
                    isWithheld = jurisdictions['EMIR'] and 'EMIR' in masked
                else:
                    isWithheld = any([isNotFalse(isIn) for (isIn, isMasked, regime) in data if regime != 'EMIR'])
                    isWithheld = isWithheld and all([isMasked for (isIn, isMasked, regime) in data if isTrue(isIn) and regime != 'EMIR'])

                report = lxml.objectify.fromstring(report)
                if requestRegime == "ODRF":
                    # Rates ODRF has strange SOAP type messages
                    tradeHeader = None
                else:
                    self.assertEqual(len(report.party), 5)
                    self.assertEqual(report.party[0].get('id'), 'MarkitSERV')
                    self.assertEqual(report.party[1].get('id'), 'partyA')
                    self.assertEqual(report.party[2].get('id'), 'partyB')

                    self.assertEqual(report.party[0].partyId, '0000452A')
                    self.assertEqual(report.party[1].partyId, 'LEI_FOR_ONBBKLEA1_ISSUER_FOR_ONBBKLEA1')
                    # Check name masking
                    party2 = 'Name Withheld' if isWithheld else 'LEI_FOR_ONBBKLEB1_ISSUER_FOR_ONBBKLEB1'
                    self.assertEqual(report.party[2].partyId, party2)
                    tradeHeader = report.trade.tradeHeader

                if tradeHeader is not None:
                    if hasattr(tradeHeader, "tradeInformation"):
                        self.assertEqual(request['reportType'], 'RT')
                        tradeInfo = tradeHeader.tradeInformation
                        # Check all regulators listed
                        bodies = [rr.supervisorRegistration.supervisoryBody for rr in tradeInfo.reportingRegime]
                        self.assertEqual( bodies, ["CFTC"] )

                    # Check non-disclosure role
                    if hasattr(tradeHeader, "partyTradeInformation"):
                        #
                        # Check the RCP party trade info
                        #
                        partyTradeInfo = tradeHeader.partyTradeInformation[1]

                        # Check all regulators listed
                        # Regulators we expect to see listed in the RCP partyTradeInfo
                        # (We don't expect to see ODRF for Rates)
                        if requestRegime == 'EMIR':
                            expectedRegulators = ['ESMA']
                        else:
                            expectedRegulators = [regulators[regime] for regime in expectedRegimes if regime not in ['ODRF', 'EMIR']]
                        bodies = [rr.supervisorRegistration.supervisoryBody for rr in partyTradeInfo.reportingRegime]
                        self.assertItemsEqual( bodies, expectedRegulators)

                        # Check only reporting regime has role
                        for rr in partyTradeInfo.reportingRegime:
                            if rr.supervisorRegistration.supervisoryBody == regulators[requestRegime]:
                                self.assertEqual(rr.reportingRole, "ReportingParty")
                            else:
                                self.assertFalse( hasattr(rr, "reportingRole") )

                        #
                        # Check Non-RCP party trade info
                        #
                        partyTradeInfo = tradeHeader.partyTradeInformation[2]

                        # Check all regimes we're masked for and within have Undisclosed Counterparty roles
                        # (Except never "EMIR" - we don't insert one for that as EU GTR doesn't like it)
                        # Also we always put undisclosed for ODRF if it's masked whether within it or not
                        if requestRegime == 'EMIR':
                            expectedUndisclosed = [regulators['ODRF']] if 'ODRF' in masked else []
                        else:
                            expectedUndisclosed = [regulators[regime] for (isIn, isMasked, regime) in data if (isIn or regime == 'ODRF') and isMasked and regime != 'EMIR']
                        undisclosed = []
                        if hasattr(partyTradeInfo, "reportingRegime"):
                            undisclosed = [rr.supervisorRegistration.supervisoryBody for rr in partyTradeInfo.reportingRegime if rr.reportingRole == "UndisclosedCounterparty"]
                        self.assertItemsEqual( undisclosed, expectedUndisclosed )

            # Sanity check that we saw reports for all the expected regimes.
            self.assertItemsEqual( set(seenRegimes), expectedRegimes )

    # Go through all combinations of in jurisdiction for DF + ODRF
    # and one of JFSA|EMIR|HKMA (as those 3 should be distinct enough)
    # and all combinations of masked or not for each regime.
    # NOTE - Gives good coverage of possibilities without the polynomial growth of *all* combinations
    # NOTE - For non ODRF/DF regimes, within jurisdiction can be true, false or null (as they're not really bools)
    @gen_curried_tests(
                       inOD=[False, True],
                       maskOD=[False, True],
                       inDF=[False, True],
                       maskDF=[False, True],
                       other=['JFSA', 'EMIR', 'HKMA'], #TODO Add 'MAS', 'ASIC' when ready,
                       inOther=[None, False, True],
                       maskOther=[False, True]
                       )
    def testMJMasking(self, inOD, maskOD, inDF, maskDF, other, inOther, maskOther):
        """
        Test all combinations of in jurisdiction for DF + ODRF
        plus one of JFSA or EMIR or HKMA (as those 3 should be distinct enough)
        and all combinations of masked or not for each regime.
        """
        jurisdictions = dict([(m, False) for m in TestCase.__ALL_REGIMES])
        jurisdictions.update({'ODRF' : inOD, 'DF' : inDF, other : inOther})
        masked = [r for (r, m) in [('ODRF', maskOD), ('DF', maskDF), (other, maskOther)] if m]
        self._testMJMasking(jurisdictions, masked)

    # Try combinations of DF/JF/ES - try some ESMA + non-ESMA swimlanes combinations
    @gen_curried_tests(
                       inDF=[False, True],
                       maskDF=[False, True],
                       inJF=[None, False, True],
                       maskJF=[False, True],
                       inES=[None, False, True],
                       maskES=[False, True]
                       )
    def testMJMaskingESMA(self, inDF, maskDF, inJF, maskJF, inES, maskES):
        """
        Test all combinations of jurisdiction + masking for DF + JF + ES
        """
        jurisdictions = dict([(m, False) for m in TestCase.__ALL_REGIMES])
        jurisdictions.update({'DF' : inDF, 'JFSA' : inJF, 'EMIR' : inES})
        masked = [r for (r, m) in [('DF', maskDF), ('JFSA', maskJF), ('EMIR', maskES)] if m]
        self._testMJMasking(jurisdictions, masked)

    def testMJMasking_InNone_MaskNone(self):
        """
        Test being in no regimes and masked in none
        """
        jurisdictions = dict([(m, False) for m in TestCase.__ALL_REGIMES])
        masked = []
        self._testMJMasking(jurisdictions, masked)

    def testMJMasking_InAll_MaskAll(self):
        """
        Test being in all regimes and masked in them all
        """
        jurisdictions = dict([(m, True) for m in TestCase.__ALL_REGIMES])
        masked = list(TestCase.__ALL_REGIMES)
        self._testMJMasking(jurisdictions, masked)

    def testMJMasking_InAll_MaskNone(self):
        """
        Test being in all regimes and masked in none
        """
        jurisdictions = dict([(m, True) for m in TestCase.__ALL_REGIMES])
        masked = []
        self._testMJMasking(jurisdictions, masked)

if __name__ == "__main__":
    PyscalTestProgram()

