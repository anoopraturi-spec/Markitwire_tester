"""API test script for matching reporting workflows """

from rates_gtr import *
from rates_gtr_1 import cases
from pyapi.deal import CompleteMatchDeal, CompleteSubmittedMatchDeal
from pyapi.swxml import Parse, SetValue, RemoveNode, AddOutsideNovationXML, SaveXml

class TestDFReporting_6(RatesReportingBase):

    community_id = 25
    users_config = {
        'participant_attributes': {'GTRReportable': 'T'},
        'permissions': ['Trade.OutsideNovate'],
        'reporting_les': True,
        'ai_users': ['sender_ai', 'receiver_ai']
    }
    users = { 'sender':      'bankAdapi1',
              'sender_ai':   'bankAdapi2',
              'receiver_ai': 'bankBdapi1',
              'outside_novation_user': 'bankCdapi1'}

    path = '{{sample_trades/valid/swdml/4.2/SingleCurrencyInterestRateSwap/o_STUB_FLOAT_ONLY.xml.swdml.xml}}'

    def overrideOutsideNovationIf(self, condition):
        def override(swdml):
            if condition:
                return AddOutsideNovationXML(swdml, self.outside_novation_user.getALegalEntity())
            else:
                return swdml
        return override

    @gen_curried_tests(case=cases, isOutsideNovation=[True, False])
    def testPrivateMatching(self, case, isOutsideNovation):
        """ Test that a private matching deals produce the expected reports for all LE combinations"""
        path = self.path
        override = self.overrideOutsideNovationIf(isOutsideNovation)

        self.sender.bic, self.receiver_ai.bic, isReported = case
        self.setRCP(self.sender, self.receiver_ai)

        with SetDFData(self, every='Yes if RCP', voluntary=True, pfe=None if isOutsideNovation else True, everyESMA='Yes if ESMA', everyHKMA='Yes if HKMA', everyJFSA='Yes if JFSA', reportableHKMA=True):
            kwargs = self.extArgs({'submitOnly': True, 'override': override})
            deal, ai_deal = CompleteMatchDeal(self.sender, self.receiver_ai, path, **kwargs)
            deal = CompleteSubmittedMatchDeal(self.sender, self.receiver_ai, deal, ai_deal)

            # In ODRF, we send a Snapshot for the remaining PI  deal.
            self.assertBilateralLEReportingState(self.sender, self.receiver_ai, deal['dealId'], "S", isReported, GTR)

            # prior to removal of GTR USI/UTI, the case as described below would voluntarily report PET|CONF with GTR USI/USI set to the generated JFSA UTI...
            no_surviving_usi = ('MASK' in self.sender.bic and not self.receiver_ai.isVisible()) or (not self.sender.isVisible() and 'MASK' in self.receiver_ai.bic)

            # For DF, we expect RT|PET|CONF NEW TRADE for the surviving PI trade. If B is
            # a voluntary reporter, there will be no initial RT but they will PET|CONF
            # report the deal. If A is the reporting party, they will RT on submit as well
            # as done, so we expect 2 RT's in that case.
            # Note that Outside Novations do not send RT.
            for who in (self.sender, self.receiver_ai):
                expected = ['NTR','NTR'] if who.reporting and who == self.sender else ['NTR'] if who.reporting else []
                self.assertDFReportingState(who, deal['dealId'], [] if isOutsideNovation else expected, 'RT')
                expected = ['NTR'] if (who.reporting or who.voluntary) and not no_surviving_usi else []
                for rt in ('PET', 'CONF'):
                    self.assertDFReportingState(who, deal['dealId'], expected, rt)
                self.assertDFReportingState(who, deal['dealId'], [], 'STATE')
                self.assertESMAReportingState(who, deal['dealId'], ['NTR'] if who.isVisible() and who == self.sender else [], 'STATE:PTC')
                self.assertESMAReportingState(who, deal['dealId'], ['NTR'] if who.isVisible() else [], 'STATE:CONF')
                self.assertHKMAReportingState(who, deal['dealId'], ['NTR'] if who.isVisible() and who == self.sender else [], 'STATE:PTC')
                self.assertHKMAReportingState(who, deal['dealId'], ['NTR'] if who.isVisible() else [], 'STATE:CONF')
                self.assertJFSAReportingState(who, deal['dealId'], ['NTR'] if who.isVisible() and who == self.sender else [], 'STATE:PTC')
                self.assertJFSAReportingState(who, deal['dealId'], ['NTR'] if who.isVisible() else [], 'STATE:CONF')

            # We expect RT NEW TRADE for the match trade if the AI is RCP. According to the spec
            # the RT for this deal is never cancelled. Note that RT is not voluntarily reported.
            # Note that Outside Novations do not send RT.
            expected = ['NTR'] if self.receiver_ai.reporting else []
            self.assertDFReportingState(self.receiver_ai, ai_deal['dealId'], [] if isOutsideNovation else expected, 'RT')
            for rt in ('PET', 'CONF'):
                self.assertDFReportingState(self.receiver_ai, ai_deal['dealId'], [], rt)
            self.assertESMAReportingState(self.receiver_ai, ai_deal['dealId'], ['NTR'] if self.receiver_ai.isVisible() else [], 'STATE:PTC')
            self.assertHKMAReportingState(self.receiver_ai, ai_deal['dealId'], ['NTR'] if self.receiver_ai.isVisible() else [], 'STATE:PTC')
            self.assertJFSAReportingState(self.receiver_ai, ai_deal['dealId'], ['NTR'] if self.receiver_ai.isVisible() else [], 'STATE:PTC')

    def _matchUpdateWithdrawImpl(self, fn, expected, swdmlFn=None):
        """ Test that withdrawing/updating a private matching deal results in the expected reports """

        self.sender.bic, self.receiver_ai.bic = 'A1', 'B_REP'
        self.setRCP(self.receiver_ai, self.sender)

        with SetDFData(self, every='Yes if RCP', voluntary=True):
            # AI submits a matching deal as RCP
            kwargs = self.extArgs({'submitOnly': True})
            kwargs['submitOneSideOnly'] = True
            deal = CompleteMatchDeal(self.receiver_ai, self.sender, self.path, **kwargs)
            if fn == self.receiver_ai.MatchDelete:
                # Then withdraws it
                fn(deal['sender'])
            else:
                # Or amends it
                swdml = Parse(self.receiver_ai.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['sender']))
                swdml = self._mungeNotional(swdml, self.notional)
                if swdmlFn is not None:
                    swdml = swdmlFn(swdml)
                fn(deal['sender'], swdml, self.receiver_ai.pd, '')

            for rt in ('RT', 'PET', 'CONF'):
                self.assertDFReportingState(self.receiver_ai, deal['dealId'], expected if rt == 'RT' else [], rt)

    def testPrivateMatchingWithdraw(self):
        """ Test that withdrawing a private matching deal cancels its RT report """
        # For DF, we expect RT NEW TRADE|RT CANCEL TRADE from the submit and withdraw respectively.
        self.notional = self._generateNotional()
        self._matchUpdateWithdrawImpl(self.receiver_ai.MatchDelete, ['NTR', 'CTR'])

    def testPrivateMatchingUpdateNoop(self):
        """ Test that updating a private matching deals notional updates but does not cancel its RT report """
        # For DF, we expect RT NEW TRADE|RT NEW TRADE - no cancel as the USI/event id hasn't changed.
        self.notional = self._generateNotional()
        self._matchUpdateWithdrawImpl(self.receiver_ai.MatchUpdate, ['NTR', 'NTR'])

    def testPrivateMatchingUpdateUSI(self):
        """ Test that updating a private matching deal cancels its RT report """
        # For DF, we expect RT NEW TRADE|CANCEL TRADE|NEW TRADE as the USI has changed.
        self.notional = self._generateNotional()
        def updateUSI(swdml):
            return SetValues(swdml, '//swml:swUniqueTransactionId/swml:swTradeId', self._generateUSI())
        self._matchUpdateWithdrawImpl(self.receiver_ai.MatchUpdate, ['NTR', 'CTR', 'NTR'], updateUSI)

    @gen_curried_tests(case=cases, isOutsideNovation=[True, False])
    def testMatching(self, case, isOutsideNovation):
        """ Test match/match rates cases"""
        path = self.path
        override = self.overrideOutsideNovationIf(isOutsideNovation)

        self.sender_ai.bic, self.receiver_ai.bic, _ = case
        self.setRCP(self.sender_ai, self.receiver_ai)

        with SetDFData(self, every='Yes if RCP', pfe=None if isOutsideNovation else True):
            # The surviving deal is reported as for the PI trade in private matching
            deal = CompleteMatchDeal(self.sender_ai, self.receiver_ai, path, isOutsideNovation=isOutsideNovation,
                                     **self.extArgs({'override': override}))

            for who in (self.sender_ai, self.receiver_ai):
                survivors_deal = deal['sentBy'] == who
                expected = ['NTR','NTR'] if who.reporting and survivors_deal else ['NTR'] if who.reporting else []
                # Outside Novations are not considered price forming and so do not report RT
                self.assertDFReportingState(who, deal['dealId'], [] if isOutsideNovation else expected, 'RT')
                for rt in ('PET', 'CONF'):
                    self.assertDFReportingState(who, deal['dealId'], ['NTR'] if who.reporting else [], rt)

        if not isOutsideNovation:
            # MWDEV-31570 - Matching should not send early reports
            self.sender_ai.bic, self.receiver_ai.bic = 'A1', 'B_ERLY'
            self.setRCP(self.sender_ai, self.receiver_ai)
            with SetDFData(self, every='Yes if RCP'):
                # Sender submits a matching deal with receiver as the RCP
                kwargs = self.extArgs({'override': override})
                kwargs['submitOneSideOnly'] = True
                deal = CompleteMatchDeal(self.sender_ai, self.receiver_ai, path, **kwargs)
                # No early report is generated for match deals
                for rt in ('RT', 'PET', 'CONF'):
                    self.assertDFReportingState(self.sender_ai, deal['dealId'], [], rt)

    @gen_curried_tests(a_WJ=[True, False], b_WJ=[True, False], a_UTI_Param=[None, False, True], b_UTI_Param=[None, False, True])
    def testUTIMatching(self, a_WJ, b_WJ, a_UTI_Param, b_UTI_Param):
        """ Test match/match rates matching on UTI"""
        if not a_WJ and not b_WJ:
            return

        self.sender_ai.bic, self.receiver_ai.bic = 'A_HKDIR', 'B_HKDIR'
        self.setRCP(self.sender_ai, self.receiver_ai)

        a_UTI = b_UTI = None
        if a_UTI_Param == True:
            a_UTI = self._generateUSI()
            a_UTINS = '101ABCDEFG'
        if b_UTI_Param == True:
            b_UTI = self._generateUSI()
            b_UTINS = '101ABCDEFG'

        def get_override(utiParam, uti):
            if utiParam is None:
                return lambda swdml: self.removeUTIFn(swdml, 'HKMA')
            elif utiParam == False: # using False/True makes life easier for curried names
                return lambda swdml: self.blankUTIFn(swdml, 'HKMA')
            else:
                return lambda swdml: self.changeUSIFn(None, None, swdml, uti=uti, venues=[HKMA])

        with SetDFData(self, everyHKMA='Do Not Report', reportableHKMA=True, regulatoryReportable=False):
            # only HKMA is required
            self.DFINFO.swReportingRegimeInformation.swObligatoryReporting = False
            self.ESINFO.swReportingRegimeInformation.swObligatoryReporting = False
            self.JFINFO.swReportingRegimeInformation.swObligatoryReporting = False

            self.sender_ai.pd.swESMAReporting.swObligatoryReporting = False
            self.receiver_ai.pd.swESMAReporting.swObligatoryReporting = False
            self.sender_ai.pd.swJFSAReporting.swObligatoryReporting = False
            self.receiver_ai.pd.swJFSAReporting.swObligatoryReporting = False

            self.sender_ai.pd.swHKMAReporting.swObligatoryReporting = a_WJ
            self.receiver_ai.pd.swHKMAReporting.swObligatoryReporting = b_WJ
            deal_a, deal_b = CompleteMatchDeal(self.sender_ai, self.receiver_ai, self.path,
                overrideA=get_override(a_UTI_Param, a_UTI), overrideB=get_override(b_UTI_Param, b_UTI),
                **self.extArgs({'submitOnly': True}, makeId=False, venues=[HKMA]))

            if a_UTI_Param is None:
                a_UTI = 'MARKITWIRE' + str(deal_a['dealId'])
                a_UTINS = HKMA_GLOBAL_UTI_NAMESPACE
            elif a_UTI_Param == False:
                a_UTI = a_UTINS = ''

            if b_UTI_Param is None:
                b_UTI = 'MARKITWIRE' + str(deal_b['dealId'])
                b_UTINS = HKMA_GLOBAL_UTI_NAMESPACE
            elif b_UTI_Param == False:
                b_UTI = b_UTINS = ''

            deal = CompleteSubmittedMatchDeal(self.sender_ai, self.receiver_ai, deal_a, deal_b)

            if deal['dealId'] == deal_a['dealId']:
                surviving_UTI, surviving_UTINS, surviving_WJ = a_UTI, a_UTINS, a_WJ
                withdrawn_UTI, withdrawn_UTINS, withdrawn_WJ = b_UTI, b_UTINS, b_WJ
                dvh = deal['sender']
            else:
                surviving_UTI, surviving_UTINS, surviving_WJ = b_UTI, b_UTINS, b_WJ
                withdrawn_UTI, withdrawn_UTINS, withdrawn_WJ = a_UTI, a_UTINS, a_WJ
                dvh = deal['receiver']

            if surviving_UTI == '' or (not surviving_WJ and withdrawn_WJ):
                surviving_UTI = withdrawn_UTI
                surviving_UTINS = withdrawn_UTINS

            # get a side WJ so that HKMA info is in SWML
            if a_WJ:
                any_WJ = self.sender_ai
                dvh = deal['sender']
            else:
                any_WJ = self.receiver_ai
                dvh = deal['receiver']
            swml = Parse(any_WJ.DealGetSWML(swig_pyapi.SWML_4_2, dvh))
            if surviving_UTI != '':
                self.assertEqual(getUSI(swml, 'HKMA'), swUniqueTransactionId(surviving_UTINS, surviving_UTI))
            else:
                regInfo = "//swml:swPrivateTradeEventReportingDetails/swml:swPartyReportingRegimeInformation[swml:swJurisdiction='HKMA']/swml:swUniqueTransactionId/swml:swTradeId"
                self.assertFalse(HasNode(swml, regInfo))

    def blankUTIFn(self, swdml, jurisdiction):
        swdml = SetValue(swdml, '//swml:SWDML/swml:swTradeEventReportingDetails/swml:swReportingRegimeInformation[swml:swJurisdiction="%s"]/swml:swUniqueTransactionId/swml:swIssuer' % jurisdiction, '')
        swdml = SetValue(swdml, '//swml:SWDML/swml:swTradeEventReportingDetails/swml:swReportingRegimeInformation[swml:swJurisdiction="%s"]/swml:swUniqueTransactionId/swml:swTradeId' % jurisdiction, '')
        return swdml

    def removeUTIFn(self, swdml, jurisdiction):
        return RemoveNode(swdml, '//swml:SWDML/swml:swTradeEventReportingDetails/swml:swReportingRegimeInformation[swml:swJurisdiction="%s"]/swml:swUniqueTransactionId' % jurisdiction)

    def testMWDEV35878(self):
        self.sender_ai.bic, self.receiver_ai.bic = 'A1', 'B_JFRS'
        self.setRCP(self.sender_ai, self.receiver_ai)

        with SetDFData(self, every='Do Not Report', everyJFSA='Yes if JFSA', regulatoryReportable=False, pfe=False):
            deal_a, deal_b = CompleteMatchDeal(self.sender_ai, self.receiver_ai, self.path,
                overrideA=lambda swdml: self.blankUTIFn(swdml, 'JFSA'), overrideB=lambda swdml: self.removeUTIFn(swdml, 'JFSA'),
                **self.extArgs({'submitOnly': True}, addUSI=False, venues=[JFSA]))
            deal = CompleteSubmittedMatchDeal(self.sender_ai, self.receiver_ai, deal_a, deal_b)

            swml = Parse(self.receiver_ai.DealGetSWML(swig_pyapi.SWML_4_2, deal['receiver']))
            self.assertEqual(getUSI(swml, 'JFSA'), swUniqueTransactionId(JFSA_GLOBAL_UTI_NAMESPACE, 'MARKITWIRE%d' % deal_b['dealId']))

if __name__ == "__main__":
    RunTestsIfEnabled()
