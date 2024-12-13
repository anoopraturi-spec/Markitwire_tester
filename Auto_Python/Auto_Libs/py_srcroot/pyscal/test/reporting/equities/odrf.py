from pyscal.test.reporting.equities import *

import _pyscal

from pyscal.test import PyscalTestProgram, PyscalTestCase
from test_common import gen_curried_tests

import lxml.objectify

class TestCase(PyscalTestCase):

    __ALL_REGIMES = ['ODRF', 'DF', 'JFSA', 'EMIR', 'HKMA']
    #TODO enable when ready __ALL_REGIMES = ['ODRF', 'DF', 'JFSA', 'EMIR', 'HKMA', 'MAS', 'ASIC']

    def setUp(self):
        # Mask the LE for DF to make sure it doesn't affect the ODRF reporting
        fw.maskedLEs = [
            ['ONBBKLEB1', 'ONBBKLEA1', 'Equity Derivatives', 'DF'],
            ]
        super(TestCase, self).setUp()

    def tearDown(self):
        fw.maskedLEs = []

    def test_ODRF(self):

        entity = createAnAmericanIndexVarianceSwap(fw.factories)
        makeReportableForSide(entity, 'Originator')

        # As the trade isn't confirmed, there should be no ODRF reports
        # ... but there are, assumedly because the code relies on not
        # calling the trigger point until the trade is confirmed,
        # unlike DF which calls the trigger before it's done in order
        # to generate RT reports
        odrf_requests = GetODRFReportRequests(entity, 'Originator')
        self.assertEqual(len(odrf_requests), 1)
        request = odrf_requests[0]

        # Generate the report
        report = GenerateReport(request, entity)
        self.assert_(report)
        report = lxml.objectify.fromstring(report)

        self.assertEqual(getOnBehalfOfs(report), ['partyA', 'partyB'])

        self.assertEqual(len(report.party), 5)
        self.assertEqual(report.party[0].get('id'), 'MarkitSERV')
        self.assertEqual(report.party[1].get('id'), 'partyA')
        self.assertEqual(report.party[2].get('id'), 'partyB')

        self.assertEqual(report.party[0].partyId, '0000452A')
        self.assertEqual(report.party[1].partyId, 'LEI_FOR_ONBBKLEA1_ISSUER_FOR_ONBBKLEA1')
        self.assertEqual(report.party[2].partyId, 'LEI_FOR_ONBBKLEB1_ISSUER_FOR_ONBBKLEB1')

    def test_ODRF_Novation(self):

        # Do the novating
        # TODO: refactor the PDF code so that it can be called from here instead of
        # having to repeat all the steps manually in python
        entity = createAnAmericanIndexVarianceSwap(fw.factories)
        makeReportableForSide(entity, 'Originator', conf=False, overrides={'RTR': 'Do Not Report'})
        conf, new = novateEntity(entity)
        conf.entity.SetStateForMigration(_pyscal.ES_Unsaved)
        new.entity.SetStateForMigration(_pyscal.ES_Unsaved)

        fee = fw.factories.entityFactory.CreateNovationFeeEntity(
                pyscal.static_data.traderC.userName,
                pyscal.static_data.bkc.groupId,
                conf.entity,
                entity.entity,
                _pyscal.NIR_Transferor)
        fee = pyscal.Entity(fee, fw.factories)

        fee['DF Reporting Side'] = fee['Originator']
        fee['USI'] = 'foobarbaz'
        fee['USI Namespace'] = '101MARKSRV'
        fee['Price Forming Event'] = True

        conf['Assignment Fee Side'] = fee['Originator']
        fee['DF Report RTR'] = "Yes if RCP"

        # Expecting the conf trade to produce a novation fee RT report
        requests = GetDFReportRequests(conf, 'Originator')
        self.assertEqual(len(requests), 1)
        request = requests[0]
        self.assertEqual(request['regime'], 'DF')
        self.assertEqual(request['reportType'], 'RT')
        self.assertEqual(request['tradeFacet'], 'NovFee')
        self.assertEqual(request['transactionType'], 'NovationFee')

        report = GenerateReport(request, new)
        self.assert_(report)
        report = lxml.objectify.fromstring(report)

        # Expect the fee trade to involve the outgoing and incoming, which in our test
        # case is ONB BANK A and C
        self.assertEqual(report.party[0].partyId, '0000452A')
        self.assertEqual(report.party[1].partyId, 'LEI_FOR_ONBBKLEA1_ISSUER_FOR_ONBBKLEA1')
        self.assertEqual(report.party[2].partyId, 'LEI_FOR_ONBBKLEC1_ISSUER_FOR_ONBBKLEC1')

        # There should also be an RT report for the new trade
        new['DF Reporting Side'] = str(new.sideId)
        new['USI'] = 'foobarbaz'
        new['USI Namespace'] = '101MARKSRV'
        new['Price Forming Event'] = True
        new['DF Report RTR'] = "Yes if RCP"

        requests = GetDFReportRequests(new, 'Originator')
        self.assertEqual(len(requests), 1)
        request = requests[0]
        self.assertEqual(request['regime'], 'DF')
        self.assertEqual(request['reportType'], 'RT')
        self.assertEqual(request['tradeFacet'], '')
        self.assertEqual(request['transactionType'], 'NovationTrade')

    def _testMJMasking(self, jurisdictions, masked, mergeDFandODRF):
        """
        Generic masking test case

        jurisdictions: dictionary of all "within jurisdiction" settings, keyed on regime name
        masked: list of which regimes are masked.
        """
        def isNotFalse(b): return b != False
        def isTrue(b): return b == True
        def asString(b): return {False:'false',True:'true',None:None}.get(b)

        # We want our own masking
        fw.maskedLEs = []

        # HKMA/JFSA reporting isn't implemented for Equities so ignore
        jurisdictions['JFSA'] = False
        jurisdictions['HKMA'] = False
        # Ignore the maskOD setting as Equities ODRF are never masked
        if "ODRF" in masked:
            masked.remove("ODRF")

        entity = createAnAmericanIndexVarianceSwap(fw.factories)
        entity['DF Reporting Side'] = str(entity.sideId)
        entity['USI'] = 'foobarbaz'
        entity['USI Namespace'] = '101MARKSRV'
        #entity['Price Forming Event'] = True
        entity['DF Report RTR'] = "Yes if RCP"
        entity['DF Report CONF'] = "Yes if RCP"
        entity['DF Report PET'] = "Yes if RCP"
        entity['DF Report LIFECYCLE'] = "Do Not Report"
        entity['DF Within Jurisdiction'] = jurisdictions['DF']
        entity['JF Within Jurisdiction'] = asString(jurisdictions['JFSA'])
        entity['ES Within Jurisdiction'] = asString(jurisdictions['EMIR'])
        entity['HK Within Jurisdiction'] = asString(jurisdictions['HKMA'])
        #entity['MAS Within Jurisdiction'] = asString(jurisdictions['MAS'])
        #entity['AS Within Jurisdiction'] = asString(jurisdictions['ASIC'])
        #entity['JF Report PTC'] = "Yes if JFSA"
        #entity['JF Report CONF'] = "Yes if JFSA"
        #entity['JF UTI Namespace'] = '0000452A'
        entity['ES Report PTC'] = 'Yes if ESMA'
        entity['ES Report CONF'] = 'Yes if ESMA'
        entity['ES UTI Namespace'] = '0000452A'
        #entity['HK Report PTC'] = 'Yes if HKMA'
        #entity['HK Report CONF'] = 'Yes if HKMA'
        #entity['HK Intermediary Via'] = 'DTCCGTR'
        #entity['HK UTI Namespace'] = '0000452A'
        #entity['MAS Report PTC'] = "Yes if MAS"
        #entity['MAS Report CONF'] = "Yes if MAS"
        #entity['MAS UTI Namespace'] = '0000452A'
        #entity['AS Report PTC'] = "Yes if ASIC"
        #entity['AS Report CONF'] = "Yes if ASIC"
        #entity['AS UTI Namespace'] = '0000452A'
        entity['Process State'] = 'Done'
        entity['Private Booking State'] = 'Done'
        self.assertTrue(entity.isValid(), "\n".join(entity.errors()))

        # transform into list of (in_flag, mask_flag, regime)
        data = [(jurisdictions[r], r in masked, r) for r in TestCase.__ALL_REGIMES]

        # Setup masking entries where enabled.
        keys = [regime for (isIn, isMasked, regime) in data if isMasked]
        keys = [('CheckLEMasked', 'ONBBKLEB1', 'ONBBKLEA1', 'Equity Derivatives', regime) for regime in keys]
        overrides = dict([(key, 'Y') for key in keys])

        # For ODRF we don't have a "Within Jurisdiction" attribute
        # Instead reporting is controlled by server function, so inject required override
        odrfRet = 'T' if jurisdictions['ODRF'] else 'F'
        overrides[('GetLEReportingEligibility','ONBBKLEA1','Equity Index Variance Swap')] = odrfRet
        overrides[('GetLEReportingEligibility','ONBBKLEB1','Equity Index Variance Swap')] = odrfRet

        overrides[('GetGlobalAttribute','MergeDFODRFReports')] = 'T' if mergeDFandODRF else 'F'

        # Some useful maps
        regulators = {
                      'ODRF' : 'ODRF',
                      'DF' : 'CFTC',
                      'DF ODRF' : 'CFTC',
                      'JFSA' : 'JFSA',
                      'EMIR' : 'ESMA',
                      'HKMA' : 'HKMA',
                      'MAS' : 'MAS',
                      'ASIC' : 'ASIC',
                      }
        destinations = {
                        'ODRF' : 'DTCC GTR',
                        'DF' : 'DTCC SDR',
                        'DF ODRF' : 'DTCC SDR',
                        'JFSA' : 'JTR',
                        'EMIR' : 'DTCC ETR',
                        'HKMA' : 'DTCC HKTR',
                        'MAS' : 'DTCC SGTR',
                        'ASIC' : 'DTCC AUTR',
                        }

        # Regimes we expect to see reports for (NOTE reporting only reports when in Jurisdiction is explicitly True)
        # If DF/ODRF are merged and we have DF & ODRF then we expect to see "DF ODRF" for CONF instead of separate CONF's
        if mergeDFandODRF and jurisdictions['ODRF']:
            #TODO Check this
            # merge ODRF/DF but in ODRF and not DF - we don't get anything!
            expectedRegimes = [regime for (isIn, isMasked, regime) in data if isIn and regime != 'ODRF']
            if jurisdictions['DF']:
                expectedRegimes.append("DF ODRF")
        else:
            expectedRegimes = [regime for (isIn, isMasked, regime) in data if isIn]
        seenRegimes = []
        #print expectedRegimes
        cache = fw.serverFunctionCache
        with OverrideCache(cache, overrides):
            requests = GetReportRequests(entity, 'Originator')
            #print "\n".join([str(request) for request in requests]) + "\n\n"
            for request in requests:
                #print request
                # Check that the request looks as expected
                self.assertEqual(request['mevString'], str(entity.versionId))
                requestRegime = request['regime']
                seenRegimes.append(requestRegime)
                self.assertTrue(requestRegime in expectedRegimes, "Unknown regime " + requestRegime)

                # ODRF report requests have the product class as the regulator?!
                expectedRegulator = 'Equity' if requestRegime == "ODRF" else regulators[requestRegime]
                self.assertEqual(request['regulator'], expectedRegulator)
                self.assertEqual(request['reportTo'], destinations[requestRegime])
                self.assertEqual(request['fromBic'], 'ONBBKLEA1')
                self.assertEqual(request['toBic'], 'ONBBKLEB1')

                # Check the report
                report = GenerateReport(request, entity)
                self.assertTrue(report)
                #if request['reportType'] in ['PET','CONF']: print lxml.etree.tostring(lxml.etree.fromstring(report), pretty_print=True)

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
                        #print expectedRegimes
                        if requestRegime == 'EMIR':
                            expectedRegulators = ['ESMA']
                        else:
                            expectedRegulators = [regulators[regime] for regime in expectedRegimes if regime not in ['DF ODRF', 'ODRF', 'EMIR']]
                            # If we're merging DF/ODRF then we'll get a single CONF for DF and ODRF
                            # otherwise we'll get 2 CONF's one with CFTC and one with ODRF
                            if request['reportType'] == 'CONF':
                                if requestRegime == 'ODRF' or 'DF ODRF' in expectedRegimes:
                                    # Already should have CFTC
                                    expectedRegulators.append(regulators['ODRF'])
                                if requestRegime == 'ODRF' and 'DF ODRF' not in expectedRegimes and jurisdictions["DF"]:
                                        expectedRegulators.remove(regulators["DF"])

                        bodies = [rr.supervisorRegistration.supervisoryBody for rr in partyTradeInfo.reportingRegime]
                        self.assertItemsEqual( bodies, expectedRegulators)

                        # Check only reporting regime has role
                        for rr in partyTradeInfo.reportingRegime:
                            if requestRegime == 'DF ODRF':
                                if rr.supervisorRegistration.supervisoryBody in ['CFTC', 'ODRF']:
                                    self.assertEqual(rr.reportingRole, "ReportingParty")
                                else:
                                    self.assertFalse( hasattr(rr, "reportingRole") )
                            else:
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
                       maskOther=[False, True],
                       mergeDFandODRF=[False, True]
                       )
    def testMJMasking(self, inOD, maskOD, inDF, maskDF, other, inOther, maskOther, mergeDFandODRF):
        """
        Test all combinations of in jurisdiction for DF + ODRF
        plus one of JFSA or EMIR or HKMA (as those 3 should be distinct enough)
        and all combinations of masked or not for each regime.
        """
        jurisdictions = dict([(m, False) for m in TestCase.__ALL_REGIMES])
        jurisdictions.update({'ODRF' : inOD, 'DF' : inDF, other : inOther})
        masked = [r for (r, m) in [('ODRF', maskOD), ('DF', maskDF), (other, maskOther)] if m]
        self._testMJMasking(jurisdictions, masked, mergeDFandODRF)

    # Try combinations of DF/JF/ES - try some ESMA + non-ESMA swimlanes combinations
    @gen_curried_tests(
                       inDF=[False, True],
                       maskDF=[False, True],
                       inJF=[None, False, True],
                       maskJF=[False, True],
                       inES=[None, False, True],
                       maskES=[False, True],
                       mergeDFandODRF=[False, True]
                       )
    def testMJMaskingESMA(self, inDF, maskDF, inJF, maskJF, inES, maskES, mergeDFandODRF):
        """
        Test all combinations of jurisdiction + masking for DF + JF + ES
        """
        jurisdictions = dict([(m, False) for m in TestCase.__ALL_REGIMES])
        jurisdictions.update({'DF' : inDF, 'JFSA' : inJF, 'EMIR' : inES})
        masked = [r for (r, m) in [('DF', maskDF), ('JFSA', maskJF), ('EMIR', maskES)] if m]
        self._testMJMasking(jurisdictions, masked, mergeDFandODRF)

    @gen_curried_tests(
                       mergeDFandODRF=[False, True]
                       )
    def testMJMasking_InNone_MaskNone(self, mergeDFandODRF):
        """
        Test being in no regimes and masked in none
        """
        jurisdictions = dict([(m, False) for m in TestCase.__ALL_REGIMES])
        masked = []
        self._testMJMasking(jurisdictions, masked, mergeDFandODRF)

    @gen_curried_tests(
                       mergeDFandODRF=[False, True]
                       )
    def testMJMasking_InAll_MaskAll(self, mergeDFandODRF):
        """
        Test being in all regimes and masked in them all
        """
        jurisdictions = dict([(m, True) for m in TestCase.__ALL_REGIMES])
        masked = list(TestCase.__ALL_REGIMES)
        self._testMJMasking(jurisdictions, masked, mergeDFandODRF)

    @gen_curried_tests(
                       mergeDFandODRF=[False, True]
                       )
    def testMJMasking_InAll_MaskNone(self, mergeDFandODRF):
        """
        Test being in all regimes and masked in none
        """
        jurisdictions = dict([(m, True) for m in TestCase.__ALL_REGIMES])
        masked = []
        self._testMJMasking(jurisdictions, masked, mergeDFandODRF)

if __name__ == "__main__":
    PyscalTestProgram()
