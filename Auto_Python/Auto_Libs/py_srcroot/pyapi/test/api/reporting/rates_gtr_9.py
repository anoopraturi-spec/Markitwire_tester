from rates_gtr import *

class TestRatesGTR_9(RatesReportingBase):

    community_id = 129
    users_config = {
        'reporting_les': True,
    #    'permissions': ['ViewNonPickedUpTrades', 'PreSendTransfer.AmendCancel', 'Clear'],
    }
    users = { 'sender'        : 'bankAdapi1',
              'receiver'      : 'bankBdapi1' }

    path = '{{sample_trades/valid/swdml/4.2/SingleCurrencyInterestRateSwap/o_STUB_FLOAT_ONLY.xml.swdml.xml}}'

    jfsaCases = make_test_cases(
        fields=[  'Sender', 'Receiver' ],
        cases=[ ( 'A_REP',  'B_REP' ), # NB: Must be first case
                ( 'A_REP',  'B1' ),
                ( 'A_REP',  'B_MASK' ),
                ( 'A1',     'B1' ),
                ( 'A_MASK', 'B_MASK' ),
                ( 'A1',     'B_REP' ),
                ( 'A1',     'B_MASK' ),
                ( 'A_MASK', 'B_REP' ),
                ( 'A_MASK', 'B1' ),
                ( 'A_REP',  'B_JFRS' ),
                ( 'A_JFRS', 'B_JFRS' ),
                ( 'A_JFEX', 'B_JFRS' ),
                ( 'A_JFUTI',  'B_JFRS' ),
                ( 'A1',     'B_JFUTI' ) ])

    jfsaAmendCases = make_test_cases(
        fields=[  'Sender', 'Receiver' ],
        cases=[ ( 'A_JFEX',  'B_REP' ),
                ( 'A_REP',   'B_JFEX' ) ])

    @gen_curried_tests(case=jfsaCases, amendCase=jfsaAmendCases)
    def testJFSASWML(self, case, amendCase):
        """JFSA sanity swml testing"""
        self.doTestSWML(case, amendCase, 'JFSA')


    esmaCases = make_test_cases(
        fields=[  'Sender', 'Receiver' ],
        cases=[ ( 'A_REP',  'B_REP' ), # NB: Must be first case
                ( 'A_REP',  'B1' ),
                ( 'A_REP',  'B_MASK' ),
                ( 'A1',     'B1' ),
                ( 'A_MASK', 'B_MASK' ),
                ( 'A1',     'B_REP' ),
                ( 'A1',     'B_MASK' ),
                ( 'A_MASK', 'B_REP' ),
                ( 'A_MASK', 'B1' ),
                ( 'A_REP',  'B_ESRS' ),
                ( 'A_ESRS', 'B_ESRS' ),
                ( 'A_ESEX', 'B_ESRS' ),
                ( 'A_ESUTI',  'B_ESRS' ),
                ( 'A1',     'B_ESUTI' ) ])

    esmaAmendCases = make_test_cases(
        fields=[  'Sender', 'Receiver' ],
        cases=[ ( 'A_ESEX',  'B_REP' ),
                ( 'A_REP',   'B_ESEX' ) ])

    @gen_curried_tests(case=esmaCases, amendCase=esmaAmendCases)
    def testESMASWML(self, case, amendCase):
        """ESMA sanity swml testing"""
        self.doTestSWML(case, amendCase, 'ESMA')


    hkmaCases = make_test_cases(
        fields=[  'Sender', 'Receiver' ],
        cases=[ ( 'A_REP',  'B_REP' ), # NB: Must be first case
                ( 'A_REP',  'B1' ),
                ( 'A_REP',  'B_MASK' ),
                ( 'A1',     'B1' ),
                ( 'A_MASK', 'B_MASK' ),
                ( 'A1',     'B_REP' ),
                ( 'A1',     'B_MASK' ),
                ( 'A_MASK', 'B_REP' ),
                ( 'A_MASK', 'B1' ),
                ( 'A_HKRS', 'B_HKRS' ),
                ( 'A_HKEX', 'B_HKRS' ),
                ( 'A_HKUTI','B_HKRS' ),
                ( 'A_HKRS', 'B_HKUTI' ) ])

    hkmaAmendCases = make_test_cases(
        fields=[  'Sender', 'Receiver' ],
        cases=[ ( 'A_HKEX',  'B_HKRS' ),
                ( 'A_HKRS',   'B_HKEX' ) ])

    @gen_curried_tests(case=hkmaCases, amendCase=hkmaAmendCases)
    def testHKMASWML(self, case, amendCase):
        """HKMA sanity swml testing"""
        self.doTestSWML(case, amendCase, 'HKMA')


    def doTestSWML(self, case, amendCase, jurisdiction):

        xpathPPRI = "//swml:swPrivateTradeEventReportingDetails/swml:swPartyReportingRegimeInformation[swml:swJurisdiction='" + jurisdiction + "']"
        xpathPref = xpathPPRI + "/swml:swReportingSpecification[swml:swReportingPurpose='%s']/swml:swReportingInstruction"
        xpathUTIBase = "//swml:swReportingRegimeInformation[swml:swJurisdiction='" + jurisdiction + "']/swml:swUniqueTransactionId/swml:%s"

        def checkSWML(who, dvh, **kwargs):
            swml = Parse(who.DealGetSWML(swig_pyapi.SWML_4_2, dvh))
            isVisible = who.isVisible() and not \
                    (self.sender.isESMAExempt() or self.receiver.isESMAExempt()) and not \
                    (self.sender.isHKMAExempt() or self.receiver.isHKMAExempt()) and not \
                    (self.sender.isJFSAExempt() or self.receiver.isJFSAExempt())
            if isVisible:
                self.assertEqual(GetValue(swml, xpathPPRI + '/swml:swObligatoryReporting') , "true")
                self.assertEqual(GetValue(swml, xpathPref % 'PTC'), 'Yes if ' + jurisdiction)
                self.assertEqual(GetValue(swml, xpathPref % 'CONF'), 'Yes if ' + jurisdiction)
            else:
                self.assertFalse(HasNode(swml, xpathPPRI))

            return dvh

        def afterPickup(who, dvh, **kwargs):
            swml = Parse(who.DealGetSWML(swig_pyapi.SWML_4_2, dvh))
            if jurisdiction == 'JFSA' and not addJFSAUTI:
                self.assertEqual(JFSA_GLOBAL_UTI_NAMESPACE, GetValue(swml, xpathUTIBase % 'swIssuer'))
                self.assertEqual('MARKITWIRE' + GetValue(swml, '//swml:swHeader/swml:tradeId'), GetValue(swml, xpathUTIBase % 'swTradeId'))
            if jurisdiction == 'ESMA' and not addESMAUTI:
                self.assertEqual(ESMA_GLOBAL_UTI_NAMESPACE, GetValue(swml, xpathUTIBase % 'swIssuer'))
                self.assertEqual(GetValue(swml, '//swml:swHeader/swml:tradeId'), GetValue(swml, xpathUTIBase % 'swTradeId'))
            if jurisdiction == 'HKMA' and not addHKMAUTI:
                self.assertEqual(HKMA_GLOBAL_UTI_NAMESPACE, GetValue(swml, xpathUTIBase % 'swIssuer'))
                self.assertEqual('MARKITWIRE' + GetValue(swml, '//swml:swHeader/swml:tradeId'), GetValue(swml, xpathUTIBase % 'swTradeId'))
            return dvh

        venues = [{'ESMA': ESMA, 'HKMA': HKMA, 'JFSA': JFSA}[jurisdiction]]
        self.sender.bic, self.receiver.bic = case
        self.setRCP(self.sender, self.receiver)
        with SetDFData(self, every="Do Not Report", regulatoryReportable=False,
                       everyESMA='Yes if ESMA' if jurisdiction == 'ESMA' else None,
                       everyHKMA='Yes if HKMA' if jurisdiction == 'HKMA' else None,
                       everyJFSA='Yes if JFSA' if jurisdiction == 'JFSA' else None,
                       reportableHKMA=True if jurisdiction == 'HKMA' else False):
            addESMAUTI = not self.sender.isESMAUTI() and not self.receiver.isESMAUTI()
            addHKMAUTI = not self.sender.isHKMAUTI() and not self.receiver.isHKMAUTI()
            addJFSAUTI = not self.sender.isJFSAUTI() and not self.receiver.isJFSAUTI()
            # due to new USI/UTI rules, we have to make sure that both UTIs are identical
            if addESMAUTI or addHKMAUTI or addJFSAUTI:
                addESMAUTI = True
                addHKMAUTI = True
                addJFSAUTI = True

            extArgs = self.extArgs({'afterPickup': afterPickup, 'afterRelease': checkSWML, 'submitOnly': False},
                                   addESMAUTI=addESMAUTI, addHKMAUTI=addHKMAUTI, addJFSAUTI=addJFSAUTI,
                                   venues=venues)
            deal = CompleteDirectDeal(self.sender, self.receiver, self.path, **extArgs)

        self.sender.bic, self.receiver.bic = amendCase
        self.setRCP(self.sender, self.receiver)
        with SetDFData(self, every="Do Not Report", regulatoryReportable=False,
                       everyESMA='Yes if ESMA' if jurisdiction == 'ESMA' else None,
                       everyHKMA='Yes if HKMA' if jurisdiction == 'HKMA' else None,
                       everyJFSA='Yes if JFSA' if jurisdiction == 'JFSA' else 'Do Not Report',
                       reportableHKMA=True if jurisdiction == 'HKMA' else False):
            extArgs = self.extArgs({'afterRelease': checkSWML, 'submitOnly': False}, makeId=False,
                                   addESMAUTI=False, addHKMAUTI=False, addJFSAUTI=False,
                                   venues=venues)
            CompleteAmendment(self.sender, self.receiver, deal['sender'], self.path, **extArgs)


if __name__ == "__main__":
    RunTestsIfEnabled()

