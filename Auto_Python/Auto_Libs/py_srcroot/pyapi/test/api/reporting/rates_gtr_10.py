from rates_gtr import *
from pyapi.swxml import GetAttribute

# shared for credit and equity testing
def doTestESMAFields(self, path):

    def checkESMASwml(who, dvh, pd):
        swml = Parse(who.DealGetSWML(swig_pyapi.SWML_4_2, dvh))

        prefix = '//swml:swPrivateTradeEventReportingDetails/swml:'

        scheme = 'http://www.fpml.org/coding-scheme/external/cftc/interim-compliant-identifier'
        if pd.swBeneficiaryIdPrefix == 'AVOX':
            scheme = 'http://www.fpml.org/coding-scheme/external/party-id/AVID'

        href = GetAttribute(swml, prefix + 'swPartyTradeInformation/swml:swRelatedParty[swml:swRole="Beneficiary"]/swml:swPartyReference', 'href')
        self.assertEqual(GetAttribute(swml, '//swml:swAdditionalParty[@id="%s"]/swml:swPartyId' % href, 'partyIdScheme'), scheme)
        self.assertEqual(GetValue(swml, '//swml:swAdditionalParty[@id="%s"]/swml:swPartyId' % href), pd.swBeneficiaryIdValue)

        href = GetAttribute(swml, prefix + 'swPartyTradeInformation/swml:swRelatedBusinessUnit[swml:swRole="Branch"]/swml:swBusinessUnitReference', 'href')
        self.assertEqual(GetValue(swml, '//swml:swBusinessUnit[@id="%s"]/swml:swBusinessUnitId' % href), 'Branch')
        self.assertEqual(GetValue(swml, '//swml:swBusinessUnit[@id="%s"]/swml:swCountry' % href), pd.swBranchLocation)

        if pd.swOriginatingEvent != '':
            self.assertEqual(GetValue(swml, prefix + 'swOriginatingEvent'), 'PortfolioCompression')
        else:
            self.assertFalse(HasNode(swml, prefix + 'swOriginatingEvent'))

        self.assertEqual(GetValue(swml, prefix + 'swPartyTradeInformation/swml:swCommercialActivity'), pd.swCommercialActivity)
        self.assertEqual(GetValue(swml, prefix + 'swPartyTradeInformation/swml:swTradingCapacity'), pd.swTradingCapacity)

    def makePD(pd, prefix, id, location, event, activity, capacity):
        return pd(swBeneficiaryIdPrefix=prefix, swBeneficiaryIdValue=id,
                  swBranchLocation=location, swOriginatingEvent=event,
                  swCommercialActivity=activity, swTradingCapacity=capacity)

    steps = [('CICI', '1234567890', 'ATA', 'PortfolioCompression', 'true',  'Agent'),
             ('AVOX', '1111111111', 'BEN', '',                     'false', 'Principal')]

    self.sender.pd = makePD(PrivateData, *steps[0])
    deal = CompleteDirectDeal(self.sender, self.receiver, rates_deals[0], **self.extArgs({'submitOnly': True}))
    checkESMASwml(self.sender, deal['sender'], self.sender.pd)

    for pd in [makePD(swPrivateData, *steps[1]), makePD(swPrivateData, *steps[0])]:
        deal['sender'] = self.sender.DealUpdate(deal['sender'], SinkUpdate(pd))
        checkESMASwml(self.sender, deal['sender'], pd)

class TestRatesGTR_10(RatesReportingBase):

    community_id = 130
    users_config = {
        'participant_attributes': {'GTRReportable': 'T'},
        'permissions': ['Clear'],
        'reporting_les': True,
    }
    users = { 'sender'      : 'bankAdapi1',
              'receiver'    : 'bankBdapi1',
              'receiver2'   : 'bankBdapi2',
              'incoming'    : 'bankCdapi1' }
#              'clearer'     : 'clearinghouseAch1'

    swmlCases = make_test_cases(
        fields=[  'Out',    'Rem',     'Inc',   'NewRem',  ],
        cases= [( 'A_REP',  'B_REP',   'C_REP', 'B1',      ),
                ( 'A_REP',  'B_REP',   'C1',    'B1',      ),
                ( 'A_REP',  'B1',      'C_REP', 'B_REP',   ),
                ( 'A_REP',  'B1',      'C1',    'B_REP',   ),
                ( 'A1',     'B_REP',   'C_REP', 'B1',      ),
                ( 'A1',     'B_REP',   'C1',    'B1',      ),
                ( 'A1',     'B1',      'C_REP', 'B_REP',   ),
                ( 'A1',     'B1',      'C1',    'B_REP',   ),
                # ES-only
                ( 'A1',     'B_ESUTI', 'C1',    'B_ESRS',  ),
                ( 'A1',     'B_ESRS',  'C1',    'B_ESUTI', ),
                # HK-only
                ( 'A1',     'B_REP',   'C1',    'B_HKRS',  ),
                ( 'A1',     'B_HKRS',  'C1',    'B_REP',  ),
                #( 'A1',     'B_HKUTI', 'C1',    'B_HKRS',  ),
                #( 'A1',     'B_HKRS',  'C1',    'B_HKUTI',  ),
                # JF-only
                ( 'A1',     'B_JFUTI', 'C1',    'B_JFRS',  ),
                ( 'A1',     'B_JFRS',  'C1',    'B_JFUTI', )])

    @gen_curried_tests(case=swmlCases, isPartial=[True, False], is4way=[True, False])
    def testSWML(self, case, isPartial, is4way):

        def checkSWML(who, dvh, initialSwml, **kwargs):
            # FIXME: this is as per spec although I think the spec is wrong
            if who.isVisible():
                swml = Parse(who.DealGetSWML(swig_pyapi.SWML_4_2, dvh))
                contractState = GetValue(swml, "//swml:swTradeStatus")
                if contractState == "Novated":
                    for venue in [ESMA, HKMA, JFSA]:
                        regimeInfo = "//swml:swPrivateTradeEventReportingDetails/swml:swPartyReportingRegimeInformation[swml:swJurisdiction='%s']" % venue.regulator
                        if not venue in venues:
                            # FIXME: This check was never run before - it would have caused a TypeError. See rates_gtr_11.py testSWML() which fails this check.
                            self.assertFalse(HasNode(swml, regimeInfo))
                        else:
                            self.assertEqual(GetValue(swml, regimeInfo + '/swml:swObligatoryReporting'), 'true')
                            for pref in ('PTC', 'CONF'):
                                prefInfo = regimeInfo + "/swml:swReportingSpecification[swml:swReportingPurpose='%s']/swml:swReportingInstruction"
                                self.assertEqual(GetValue(swml, prefInfo % pref), 'Yes if ' + venue.regulator)

                elif contractState == "New-Novated" and who in (self.receiver, self.receiver2):
                    for venue in [ESMA, HKMA, JFSA]:
                        if venue in venues:
                            self.assertEqual(getUSI(swml, 'PriorUTI', venue.regulator), getUSI(initialSwml, venue.regulator))

            return dvh

        self.sender.bic, self.receiver.bic, self.incoming.bic, self.receiver2.bic = case
        self.setNovRCP(self.sender, self.receiver)

        # Complete the full/partial novation between the LEs
        self.esOnly = 'B_E' in self.receiver.bic
        self.hkOnly = 'B_H' in self.receiver.bic
        self.jfOnly = 'B_J' in self.receiver.bic
        venues = [ESMA] if self.esOnly else [JFSA] if self.jfOnly else [HKMA] if self.hkOnly else [ESMA, HKMA, JFSA, DF]
        everyESMA = 'Yes if ESMA' if ESMA in venues else None
        everyHKMA = 'Yes if HKMA' if HKMA in venues else None
        everyJFSA = 'Yes if JFSA' if JFSA in venues else None
        regReportable = False if self.esOnly or self.hkOnly or self.jfOnly else None

        outgoing, remaining = self.sender, self.receiver2 if is4way else self.receiver
        with SetDFData(self, every='Do Not Report', regulatoryReportable=regReportable,
                       everyESMA=everyESMA, everyHKMA=everyHKMA, everyJFSA=everyJFSA,reportableHKMA=True):
            deal = CompleteDirectDeal(outgoing, self.receiver, nov_deals[0], **self.fnArgs(venues=venues))
            initialSwml = self.receiver.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['receiver'])

        self.setIncomingRCP(self.sender, self.receiver, self.incoming, remaining if is4way else None, venues=venues)

        with SetDFData(self, every='Do Not Report', regulatoryReportable=regReportable,
                       everyESMA=everyESMA, everyHKMA=everyHKMA, everyJFSA=everyJFSA,reportableHKMA=True):
            self.hackNovPD(outgoing, self.incoming, self.receiver, regulatoryReportable=regReportable,reportableHKMA=True)
            fnArgsNov = self.fnArgsNov(outgoing, venues=venues)
            fnArgsNov.update({'beforeRelease': lambda who, dvh, **kwargs: checkSWML(who, dvh, initialSwml, **kwargs)})
            rec2, rec2_bic = (self.receiver2, self.receiver2.bic) if is4way else (None, None)
            CompleteNovationDeal(outgoing, self.incoming, self.receiver, (deal['sender'], nov_deals[0]),
                                 rec2, rec2_bic, partial=isPartial, **fnArgsNov)

    def testESMAFields(self):
        """ Check submission of new cross-jurisdiction fields for ESMA support """
        doTestESMAFields(self, rates_deals[0])

if __name__ == "__main__":
    RunTestsIfEnabled()

