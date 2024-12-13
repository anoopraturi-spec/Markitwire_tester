"""API test script for rates DTCC GTR reporting eligibility."""

from rates_gtr import *
from pyapi.mwxml.mwPrivateData import swPBClientDFReporting

cases = make_test_cases(
    fields=[  'EB',     'PB',    'EU',   'UniUSIEB', 'UniUSIEU', 'PBReported', 'PBEBReported', 'PBEUReported'],
    cases=[ ( 'A_REP',  'B_REP', 'C_REP', False,      False,      True,         True,           True  ),
            ( 'A_REP',  'B_REP', 'C_REP', True,       False,      True,         True,           True  ),
            ( 'A_REP',  'B_REP', 'C_REP', False,      True,       True,         True,           True  ),
            ( 'A_REP',  'B_REP', 'C_REP', True,       True,       True,         True,           True  ),
            ( 'A1',     'B_REP', 'C1',    False,      False,      False,        False,          False ),
            ( 'A1',     'B_REP', 'C1',    True,       False,      False,        False,          False ),
            ( 'A1',     'B_REP', 'C1',    False,      True,       False,        False,          False ),
            ( 'A1',     'B_REP', 'C1',    True,       True,       False,        False,          False ),
            ( 'A_REP',  'B1',    'C_REP', False,      False,      True,         False,          False ),
            ( 'A_REP',  'B1',    'C_REP', True,       False,      True,         False,          False ),
            ( 'A_REP',  'B1',    'C_REP', False,      True,       True,         False,          False ),
            ( 'A_REP',  'B1',    'C_REP', True,       True,       True,         False,          False ),
            ( 'A1',     'B1',    'C1',    False,      False,      False,        False,          False ),
            ( 'A_REP',  'B_REP', 'C1',    False,      False,      False,        True,           False ),
            ( 'A1',     'B_REP', 'C_REP', False,      False,      False,        False,          True  ),
            ( 'A_REP',  'B1',    'C1',    False,      False,      False,        False,          False ),
            ( 'A1',     'B1',    'C_REP', False,      False,      False,        False,          False ) ],
    fields_in_test_name=['UniUSIEB', 'UniUSIEU', 'EB', 'PB', 'EU'])


class TestRatesGTR_3(RatesReportingBase, PrimeBrokeredReportingBase):

    community_id = 126
    users_config = {
        'participant_attributes': {'GTRReportable': 'T'},
        'reporting_les': True,
    }
    users = { 'sender'    : 'bankAdapi1',
              'receiver'  : 'bankBdapi1',
              #'receiver2' : 'ONBBankBReporter2_3',
              #'clearer'   : 'ONBclearinghouseCReporter_3',
              'incoming'  : 'bankCdapi1' }

    # Use a single deal since the reporting logic is the same for PB accross products
    #path = '{{sample_trades/valid/swdml/4.2/FRA/o_FRA_CAD_VANILLA_PAY.xml.swdml.xml}}'
    path = '{{sample_trades/valid/swdml/4.2/SingleCurrencyInterestRateSwap/o_STUB_FLOAT_ONLY.xml.swdml.xml}}'

    checkEBPBPriorUSI = True
    checkPBEUPriorUSI = True

    def dealsinkUpdateBothUSI(self, who, dvh, **kwargs):
        eb, pb, eu = self.sender, self.receiver, self.incoming
        if who.reporting:
            upd = SinkUpdate(swPrivateData(swDFReporting(swUSI=self._generateUSI())))
            if who == pb:
                upd.swPrivateData.swPBClientDFReporting = swPBClientDFReporting(swUSI=self._generateUSI())
            dvh = who.DealUpdate(dvh, upd)
        return dvh

    def dealsinkUpdateClientUSI(self, who, dvh, **kwargs):
        eb, pb, eu = self.sender, self.receiver, self.incoming
        if who.reporting and who in (eu, pb):
            rep = swDFReporting(swUSINamespace='101ABCDEFG', swUSI=self._generateUSI()) \
                    if who == eu else swPBClientDFReporting(swUSINamespace='101ABCDEFG', swUSI=self._generateUSI())
            dvh = who.DealUpdate(dvh, SinkUpdate(swPrivateData(rep)))
        return dvh

    def dealsinkUpdateEBUSI(self, who, dvh, **kwargs):
        eb, pb, eu = self.sender, self.receiver, self.incoming
        if who.reporting and who in (eb, pb):
            dvh = who.DealUpdate(dvh, SinkUpdate(swPrivateData(swDFReporting(swUSI=self._generateUSI()))))
        return dvh

    def fnArgsPB(self, acceptAffirm, uniamendClientUSI = False, uniamendEBUSI = False,
                 addUSI=True, addESMAUTI=True, addHKMAUTI=True, addJFSAUTI=True, venues=[DF]):
        # We use hackPBSWDML to poke in the correct df info for the EU when affirming
        args = self.extArgs({'acceptAffirm':acceptAffirm, 'affirmWithSwdml': self.hackPBWDML}, addUSI=addUSI,
                            addESMAUTI=addESMAUTI, addHKMAUTI=addHKMAUTI, addJFSAUTI=addJFSAUTI, venues=venues)
        if uniamendClientUSI and uniamendEBUSI:
            hook = self.dealsinkUpdateBothUSI
        elif uniamendClientUSI and not uniamendEBUSI:
            hook = self.dealsinkUpdateClientUSI
        elif not uniamendClientUSI and uniamendEBUSI:
            hook = self.dealsinkUpdateEBUSI
        else:
            hook = None
        if hook:
            args['afterSubmit'] = args['afterPickup'] = hook
        return args

    @disabled('Pending clarification on expected behaviour')
    def testMWDEV33360(self):
        """Test that we (temporarily?) allow prime broker deals to have duplicate USIs"""
        eb, pb, eu = self.sender, self.receiver, self.incoming
        eb.bic, pb.bic, eu.bic = 'A_REP', 'B_REP', 'C_REP'
        self.setPBRCP(eb, pb, eu)
        args = self.fnArgsPB(False, False, False) # generates USIs

        # Enter a PB deal and collect the USIs
        with SetDFData(self, every='Yes if RCP'):
            dvhs = self.submitDirectToPB(eb, pb, eu, self.path, **args)

        swml = Parse(eb.DealGetSWML(swig_pyapi.SWML_4_2, dvhs['ebchild']['execBroker']))
        ebusi = getUSI(swml, 'DoddFrank')

        swml = Parse(eu.DealGetSWML(swig_pyapi.SWML_4_2, dvhs['euchild']['endUser']))
        euusi = getUSI(swml, 'DoddFrank')

        # Enter another PB deal (using same USIs) and assert that the USIs are indeed the same
        with SetDFData(self, every='Yes if RCP'):
            dvhs = self.submitDirectToPB(eb, pb, eu, self.path, **args)

        swml = Parse(eb.DealGetSWML(swig_pyapi.SWML_4_2, dvhs['ebchild']['execBroker']))
        self.assertEqual(ebusi, getUSI(swml, 'DoddFrank'))

        swml = Parse(eu.DealGetSWML(swig_pyapi.SWML_4_2, dvhs['euchild']['endUser']))
        self.assertEqual(euusi, getUSI(swml, 'DoddFrank'))

    def testContinueWithoutPB(self):
        """Test prime broker rejects and traders continue with bilateral/direct deal """
        eb, pb, eu = self.sender, self.receiver, self.incoming
        eb.bic, pb.bic, eu.bic = 'A_REP', 'B1', 'C1'
        self.setPBRCP(eb, pb, eu)

        with SetDFData(self, every='Yes if RCP'):
            dvhs = self.submitDirectToPB(eb, pb, eu, self.path, **self.extArgs({'continueWithNoPB':True}))
            parent, direct = dvhs['parent'], dvhs['direct']

            # For the PB parent, we expect RT NEW TRADE on EB submit then CANCEL NEW TRADE on withdraw.
            # The new direct deal does not have its RCP or USI copied from the PB parent and so doesn't report.
            for who in (eb, pb, eu):
                for rt in ('RT', 'PET', 'CONF', 'STATE'):
                    self.assertDFReportingState(who, parent['dealId'], ['NPB', 'CPB'] if who.reporting and rt == 'RT' else [], rt)
                    for rt in ('RT','PET','CONF'):
                        self.assertDFReportingState(who, direct['dealId'], [], rt)

    def testPBDraft(self):
        """Test prime brokerage drafts """
        eb, pb, eu = self.sender, self.receiver, self.incoming
        eb.bic, pb.bic, eu.bic = 'A_REP', 'B_REP', 'C_REP'
        self.setPBRCP(eb, pb, eu)
        with SetDFData(self, every='Yes if RCP'):
            dvhs = self.submitDirectToPB(eb, pb, eu, self.path, isDraft=True)
            parent = dvhs['parent']
            for who in (eb, pb, eu):
                for rt in ('RT','PET','CONF','STATE'):
                    self.assertDFReportingState(who, parent['dealId'], [], rt)

    def testAmendToPBDraft(self):
        """Test prime brokerage drafts """
        eb, pb, eu = self.sender, self.receiver, self.incoming
        eb.bic, pb.bic, eu.bic = 'A_REP', 'B_REP', 'C_REP'
        # Complete a deal amend to PB
        self.setRCP(eb, eu)
        with SetDFData(self, every='Yes if RCP'):
            deal = CompleteDirectDeal(eb, eu, self.path, **self.fnArgs())
            parentId = deal['dealId']
            eb.reportedOld, eu.reportedOld = eb.reporting, eu.reporting

        eb.bic, pb.bic, eu.bic = 'A_REP', 'B_REP', 'C_REP'
        self.setPBRCP(eb, pb, eu)
        with SetDFData(self, every='Yes if RCP', pfe=None):
            args = self.fnArgsPB(True)
            args.update({'isDraft': True})
            self.submitPreamble(eb, pb, eu)
            dvhs = CompleteAmendToPrimeBrokered(eb, eu, pb, deal['sender'], self.path, **args)
            self.submitPostamble(eb, pb, eu)

            for who in (eb, pb, eu):
                # In DF amend-to-PB the original deal should RT|PET|CONF NEW TRADE on submission
                reported = getattr(who, 'reportedOld', False)
                for rt in ('RT', 'PET', 'CONF'):
                    self.assertDFReportingState(who, parentId, ['NTR'] if reported else [], rt)
                self.assertDFReportingState(who, parentId, [], 'STATE')

    @gen_curried_tests(acceptAffirm=[False, True], isAmendment=[False, True], case=cases)
    def testPB(self, acceptAffirm, isAmendment, case):
        """Test prime brokerage scenarios for a single deal type and all LE combinations"""

        eb, pb, eu = self.sender, self.receiver, self.incoming
        eb.bic, pb.bic, eu.bic, uniamendClientUSI, uniamendEBUSI, pbReported, pbebReported, pbeuReported = case

        if isAmendment:
            # Complete a deal to amend to PB
            self.setRCP(eb, eu)
            with SetDFData(self, every='Yes if RCP', everyESMA='Yes if ESMA', everyHKMA='Yes if HKMA', everyJFSA='Yes if JFSA', reportableHKMA=True):
                deal = CompleteDirectDeal(eb, eu, self.path, **self.fnArgs())
                parentId = deal['dealId']
                eb.reportedOld, eu.reportedOld = eb.reporting, eu.reporting

            eb.bic, pb.bic, eu.bic, uniamendClientUSI, uniamendEBUSI, pbReported, pbebReported, pbeuReported = case
            self.setPBRCP(eb, pb, eu, reportableHKMA=True)
            with SetDFData(self, every='Yes if RCP', everyESMA='Yes if ESMA', everyHKMA='Yes if HKMA', everyJFSA='Yes if JFSA', pfe=None, reportableHKMA=True):
                args = self.fnArgsPB(acceptAffirm, uniamendClientUSI, uniamendEBUSI)
                self.submitPreamble(eb, pb, eu)
                dvhs = CompleteAmendToPrimeBrokered(eb, eu, pb, deal['sender'], self.path, **args)
                self.submitPostamble(eb, pb, eu)

                if self.checkEBPBPriorUSI and (eb.reportedOld or eu.reportedOld):
                    # Ensure PB->Client & EB->PB Prior USI is the same original USI
                    self.checkEBPBPriorUSI = False
                    swml = Parse(eb.DealGetSWML(swig_pyapi.SWML_4_2, deal['sender']))
                    usi = getUSI(swml, 'DoddFrank')
                    swml = Parse(eb.DealGetSWML(swig_pyapi.SWML_4_2, dvhs['ebchild']['execBroker']))
                    self.assertEqual(usi, getUSI(swml, 'PriorUSI'))
                    swml = Parse(eu.DealGetSWML(swig_pyapi.SWML_4_2, dvhs['euchild']['endUser']))
                    self.assertEqual(usi.swIssuer, getUSI(swml, 'PriorUSI').swIssuer)

                for who in (eb, pb, eu):
                    # In DF amend-to-PB the original deal should RT|PET|CONF NEW TRADE
                    # on submission, then STATE NEW EXIT when the amendment goes to done.
                    reported = getattr(who, 'reportedOld', False)
                    for rt in ('RT', 'PET', 'CONF'):
                        self.assertDFReportingState(who, parentId, ['NTR'] if reported else [], rt)
                    self.assertDFReportingState(who, parentId, ['NEX'] if reported else [], 'STATE')
                    self.assertESMAReportingState(who, parentId, ['NTR'] if who == eb and who.isVisible() else [], 'STATE:PTC')
                    self.assertESMAReportingState(who, parentId, ['NTR', 'NEX'] if who != pb and who.isVisible() else [], 'STATE:CONF')
                    self.assertHKMAReportingState(who, parentId, ['NTR'] if who == eb and who.isVisible() else [], 'STATE:PTC')
                    self.assertHKMAReportingState(who, parentId, ['NTR', 'NEX'] if who != pb and who.isVisible() else [], 'STATE:CONF')
                    self.assertJFSAReportingState(who, parentId, ['NTR'] if who == eb and who.isVisible() else [], 'STATE:PTC')
                    self.assertJFSAReportingState(who, parentId, ['NTR', 'NEX'] if who != pb and who.isVisible() else [], 'STATE:CONF')

        else:
            self.setPBRCP(eb, pb, eu, reportableHKMA=True)
            with SetDFData(self, every='Yes if RCP', everyESMA='Yes if ESMA', everyHKMA='Yes if HKMA', everyJFSA='Yes if JFSA', reportableHKMA=True):
                dvhs = self.submitDirectToPB(eb, pb, eu, self.path, **self.fnArgsPB(acceptAffirm, uniamendClientUSI, uniamendEBUSI))

                parentId = dvhs['parent']['dealId']

                if self.checkPBEUPriorUSI and eb.reporting:
                    # Ensure PB->Client Prior USI is the same as EB->PB USI
                    self.checkPBEUPriorUSI = False
                    swml = Parse(eb.DealGetSWML(swig_pyapi.SWML_4_2, dvhs['ebchild']['execBroker']))
                    ebusi = getUSI(swml, 'DoddFrank')
                    swml = Parse(eu.DealGetSWML(swig_pyapi.SWML_4_2, dvhs['euchild']['endUser']))
                    euusi = getUSI(swml, 'PriorUSI')
                    self.assertEqual(ebusi.swIssuer, euusi.swIssuer)

                for who in (eb, pb, eu):
                    # In DF direct-to-PB the original deal should RT NEW PRIMEBROKERED only.
                    # If the USI was uni-amended by the sender then we expect RT CANCEL PRIMEBROKERED
                    # to cancel it and another RT NEW PRIMEBROKERED for the new USI.
                    # If uniamended by the PB then we just expect another RT NEW PRIMEBROKERED as
                    # the uniamend is the first report they make (so we have nothing to cancel before it).
                    for rt in ('RT', 'PET', 'CONF', 'STATE'):
                        expected = []
                        if who.reporting and rt == 'RT':
                            expected = ['NPB']
                            if uniamendEBUSI:
                                expected = ['NPB', 'CPB', 'NPB'] if who == eb else ['NPB', 'NPB']
                        self.assertDFReportingState(who, parentId, expected, rt)
                    self.assertESMAReportingState(who, parentId, ['NTR'] if who == eb and who.isVisible() else [], 'STATE:PTC')
                    self.assertESMAReportingState(who, parentId, [], 'STATE:CONF')
                    self.assertHKMAReportingState(who, parentId, ['NTR'] if who == eb and who.isVisible() else [], 'STATE:PTC')
                    self.assertHKMAReportingState(who, parentId, [], 'STATE:CONF')
                    self.assertJFSAReportingState(who, parentId, ['NTR'] if who == eb and who.isVisible() else [], 'STATE:PTC')
                    self.assertJFSAReportingState(who, parentId, [], 'STATE:CONF')

            # ODRF: Check the EB-PB parent deal
            # For direct-to-PB the original deal should not be reported.
            # For amend-to-PB we should report Snapshot and Exit for the original EB-EU deal.
            reportOriginal = pbReported and isAmendment
            self.assertReportingState(eb, parentId, self.getLEReportSequence(eb, "SE", reportOriginal), GTR)
            who = eu if isAmendment else pb
            self.assertReportingState(who, parentId, self.getLEReportSequence(who, "SE", reportOriginal), GTR)

            # ODRF: Check the 2 back to back deals.
            ebLegId = dvhs['ebchild']['dealId']
            self.assertReportingState(pb, ebLegId, self.getLEReportSequence(pb, "S", pbebReported), GTR)
            self.assertReportingState(eb, ebLegId, self.getLEReportSequence(eb, "S", pbebReported), GTR)

            euLegId = dvhs['euchild']['dealId']
            self.assertReportingState(pb, euLegId, self.getLEReportSequence(pb, "S", pbeuReported), GTR)
            self.assertReportingState(eu, euLegId, self.getLEReportSequence(eu, "S", pbeuReported), GTR)

            # For DF, we expect PET|CONF NEW TRADE on each leg only.
            for who, dealId, suffix in ((eb, ebLegId, ''), (pb, ebLegId, ''), (eu, euLegId, 'PBEU'), (pb, euLegId, 'PBEU')):
                for rt in ('RT', 'STATE'):
                    self.assertDFReportingState(who, dealId, [], rt)

                reporting  = getattr(who, 'reporting%s' % suffix)
                expected = ['NTR'] if reporting and acceptAffirm else ['NTR','NTR'] if reporting else []
                if who == pb and dealId == euLegId and reporting and acceptAffirm:
                    expected += ['NTR'] # FIXME: We seem to get a report on release only in this case
                #print who, dealId, euLegId, reporting, acceptAffirm
                self.assertDFReportingState(who, dealId, expected, 'PET')
                expected = ['NTR'] if reporting else []
                if who == pb and dealId == euLegId and reporting and acceptAffirm:
                    expected += ['NTR'] # FIXME: We seem to get a report on release only in this case
                self.assertDFReportingState(who, dealId, expected, 'CONF')

                expected = ['NTR'] if who.isVisible() else []
                #FIXME: PB PTC reporting is not quite right
                if who == pb and who.isVisible() and dealId == ebLegId and not acceptAffirm:
                    expected += ['NTR']
                self.assertESMAReportingState(who, dealId, expected, 'STATE:PTC')
                self.assertESMAReportingState(who, dealId, ['NTR'] if who.isVisible() else [], 'STATE:CONF')
                self.assertHKMAReportingState(who, dealId, expected, 'STATE:PTC')
                self.assertHKMAReportingState(who, dealId, ['NTR'] if who.isVisible() else [], 'STATE:CONF')
                self.assertJFSAReportingState(who, dealId, expected, 'STATE:PTC')
                self.assertJFSAReportingState(who, dealId, ['NTR'] if who.isVisible() else [], 'STATE:CONF')


    swmlCases = make_test_cases(
        fields=[  'EB',     'PB',     'EU',      'JURISDICTION'  ],
        cases=[ ( 'A_REP',  'B_REP',  'C_REP',   'JFSA' ),
                ( 'A1',     'B_REP',  'C1',      'JFSA' ),
                ( 'A_REP',  'B1',     'C_REP',   'JFSA' ),
                ( 'A1',     'B1',     'C1',      'JFSA' ),
                ( 'A_REP',  'B_REP',  'C1',      'JFSA' ),
                ( 'A1',     'B_REP',  'C_REP',   'JFSA' ),
                ( 'A_REP',  'B1',     'C1',      'JFSA' ),
                ( 'A1',     'B1',     'C_REP',   'JFSA' ),
                ( 'A_JFRS', 'B_REP',  'C_REP',   'JFSA' ),
                ( 'A_JFRS', 'B_REP',  'C1',      'JFSA' ),
                ( 'A_JFRS', 'B_REP',  'C_JFRS',  'JFSA' ),
                ( 'A_JFRS', 'B_REP',  'C_JFEX',  'JFSA' ),
                ( 'A_JFRS', 'B1',     'C_REP',   'JFSA' ),
                ( 'A_JFRS', 'B1',     'C1',      'JFSA' ),
                ( 'A_JFRS', 'B1',     'C_JFRS',  'JFSA' ),
                ( 'A_JFRS', 'B1',     'C_JFEX',  'JFSA' ),
                ( 'A_JFRS', 'B_JFRS', 'C_REP',   'JFSA' ),
                ( 'A_JFRS', 'B_JFRS', 'C1',      'JFSA' ),
                ( 'A_JFRS', 'B_JFRS', 'C_JFRS',  'JFSA' ),
                ( 'A_JFRS', 'B_JFRS', 'C_JFEX',  'JFSA' ),
                ( 'A_JFRS', 'B_JFEX', 'C1',      'JFSA' ),
                ( 'A_JFRS', 'B_JFEX', 'C_JFRS',  'JFSA' ),
                ( 'A_JFRS', 'B_JFEX', 'C_JFEX',  'JFSA' ),
                ( 'A_JFEX', 'B_JFRS', 'C_REP',   'JFSA' ),
                ( 'A_JFEX', 'B_JFRS', 'C1',      'JFSA' ),
                ( 'A_JFEX', 'B_JFRS', 'C_JFRS',  'JFSA' ),
                ( 'A_JFEX', 'B_JFRS', 'C_JFEX',  'JFSA' ),
                ( 'A_JFEX', 'B_JFEX', 'C1',      'JFSA' ),
                ( 'A_JFEX', 'B_JFEX', 'C_JFRS',  'JFSA' ),
                ( 'A_JFEX', 'B_JFEX', 'C_JFEX',  'JFSA' ),
                ( 'A_JFUTI',  'B_JFRS', 'C_JFRS','JFSA' ),
                ( 'A_REP',  'B_REP',  'C_REP',   'ESMA' ),
                ( 'A1',     'B_REP',  'C1',      'ESMA' ),
                ( 'A_REP',  'B1',     'C_REP',   'ESMA' ),
                ( 'A1',     'B1',     'C1',      'ESMA' ),
                ( 'A_REP',  'B_REP',  'C1',      'ESMA' ),
                ( 'A1',     'B_REP',  'C_REP',   'ESMA' ),
                ( 'A_REP',  'B1',     'C1',      'ESMA' ),
                ( 'A1',     'B1',     'C_REP',   'ESMA' ),
                ( 'A_ESRS', 'B_REP',  'C_REP',   'ESMA' ),
                ( 'A_ESRS', 'B_REP',  'C1',      'ESMA' ),
                ( 'A_ESRS', 'B_REP',  'C_ESRS',  'ESMA' ),
                ( 'A_ESRS', 'B_REP',  'C_ESEX',  'ESMA' ),
                ( 'A_ESRS', 'B1',     'C_REP',   'ESMA' ),
                ( 'A_ESRS', 'B1',     'C1',      'ESMA' ),
                ( 'A_ESRS', 'B1',     'C_ESRS',  'ESMA' ),
                ( 'A_ESRS', 'B1',     'C_ESEX',  'ESMA' ),
                ( 'A_ESRS', 'B_ESRS', 'C_REP',   'ESMA' ),
                ( 'A_ESRS', 'B_ESRS', 'C1',      'ESMA' ),
                ( 'A_ESRS', 'B_ESRS', 'C_ESRS',  'ESMA' ),
                ( 'A_ESRS', 'B_ESRS', 'C_ESEX',  'ESMA' ),
                ( 'A_ESRS', 'B_ESEX', 'C1',      'ESMA' ),
                ( 'A_ESRS', 'B_ESEX', 'C_ESRS',  'ESMA' ),
                ( 'A_ESRS', 'B_ESEX', 'C_ESEX',  'ESMA' ),
                ( 'A_ESEX', 'B_ESRS', 'C_REP',   'ESMA' ),
                ( 'A_ESEX', 'B_ESRS', 'C1',      'ESMA' ),
                ( 'A_ESEX', 'B_ESRS', 'C_ESRS',  'ESMA' ),
                ( 'A_ESEX', 'B_ESRS', 'C_ESEX',  'ESMA' ),
                ( 'A_ESEX', 'B_ESEX', 'C1',      'ESMA' ),
                ( 'A_ESEX', 'B_ESEX', 'C_ESRS',  'ESMA' ),
                ( 'A_ESEX', 'B_ESEX', 'C_ESEX',  'ESMA' ),
                ( 'A_ESUTI',  'B_ESRS', 'C_ESRS','ESMA' ),
                ( 'A_HKRS', 'B_HKRS', 'C_HKRS',  'HKMA' ),
                ( 'A_HKRS', 'B_HKRS', 'C_HKEX',  'HKMA' ),
                ( 'A_HKRS', 'B_HKEX', 'C_HKRS',  'HKMA' ),
                ( 'A_HKRS', 'B_HKEX', 'C_HKEX',  'HKMA' ),
                ( 'A_HKEX', 'B_HKRS', 'C_REP',   'HKMA' ),
                ( 'A_HKEX', 'B_HKRS', 'C_HKRS',  'HKMA' ),
                ( 'A_HKEX', 'B_HKRS', 'C_HKEX',  'HKMA' ),
                ( 'A_HKEX', 'B_HKEX', 'C_HKRS',  'HKMA' ),
                ( 'A_HKEX', 'B_HKEX', 'C_HKEX',  'HKMA' ),
                ( 'A_HKUTI',  'B_HKRS', 'C_HKRS','HKMA' ) ])

    @gen_curried_tests(case=swmlCases)
    def testSWML(self, case):
        """ESMA/HKMA/JFSA sanity swml testing"""

        def checkSWML(who, dvh, **kwargs):

            swml = Parse(who.DealGetSWML(swig_pyapi.SWML_4_2, dvh))
            isPBEUChild = (GetValue(swml, "//fpml:party[@id='partyA']/fpml:partyId") == pb.bic and
                           GetValue(swml, "//fpml:party[@id='partyB']/fpml:partyId") == eu.bic)
            isVisible = who.isVisible() and \
                    not (self.sender.isESMAExempt() or self.receiver.isESMAExempt() or self.incoming.isESMAExempt()) and \
                    not (self.sender.isHKMAExempt() or self.receiver.isHKMAExempt() or self.incoming.isHKMAExempt()) and \
                    not (self.sender.isJFSAExempt() or self.receiver.isJFSAExempt() or self.incoming.isJFSAExempt())
            isPBParentTrade = GetValue(swml, '//swml:swHeader/swml:swTradeStatus') == 'PrimeBrokered'
            isEBPBVisible = who != eu and who.isVisible() and \
                    ((jurisdiction == 'ESMA' and not eb.isESMAExempt() and not pb.isESMAExempt()) or \
                     (jurisdiction == 'HKMA' and not eb.isHKMAExempt() and not pb.isHKMAExempt()) or \
                     (jurisdiction == 'JFSA' and not eb.isJFSAExempt() and not pb.isJFSAExempt()))
            isPBEUVisible = who != eb and who.isVisible() and \
                    ((jurisdiction == 'ESMA' and not eu.isESMAExempt() and not pb.isESMAExempt()) or \
                     (jurisdiction == 'HKMA' and not eu.isHKMAExempt() and not pb.isHKMAExempt()) or \
                     (jurisdiction == 'JFSA' and not eu.isJFSAExempt() and not pb.isJFSAExempt()))
            if (isPBParentTrade and (isEBPBVisible or isPBEUVisible)) or \
               (isPBEUChild and isPBEUVisible) or (not isPBEUChild and isEBPBVisible):
                self.assertEqual(GetValue(swml, xpathPPRI + "/swml:swObligatoryReporting"), "true")
                self.assertEqual(GetValue(swml, xpathPPRI + "/swml:swReportingSpecification[swml:swReportingPurpose='PTC']/swml:swReportingInstruction"), 'Yes if ' + jurisdiction)
                self.assertEqual(GetValue(swml, xpathPPRI + "/swml:swReportingSpecification[swml:swReportingPurpose='CONF']/swml:swReportingInstruction"), 'Yes if ' + jurisdiction)
                # check UTI is either autogenerated or bunged in New-PB
                if not isPBParentTrade:
                    tradeId = GetValue(swml, '//swml:swHeader/swml:tradeId')
                    addUTI = {'ESMA': (addClientESMAUTI, addEBESMAUTI),
                              'HKMA': (addClientHKMAUTI, addEBHKMAUTI),
                              'JFSA': (addClientJFSAUTI, addEBJFSAUTI)}
                    addClientUTI, addEBUTI  = addUTI[jurisdiction]

                    if (isPBEUChild and addClientUTI) or (not isPBEUChild and addEBUTI):
                        uti = getUSI(swml, jurisdiction)
                        gUTI = {'ESMA': ESMA_GLOBAL_UTI_NAMESPACE,
                                'HKMA': HKMA_GLOBAL_UTI_NAMESPACE,
                                'JFSA': JFSA_GLOBAL_UTI_NAMESPACE}
                        self.assertNotEqual(gUTI[jurisdiction], uti.swIssuer)
                        self.assertNotEqual(tradeId, uti.swTradeId)
            else:
                self.assertFalse(HasNode(swml, xpathPPRI + "/swml:swObligatoryReporting"))

            if isVisible and (eb.isVisible() or pb.isVisible()) and ((isPBParentTrade and who != eb) or who == eu):
                # check PriorUTI
                uti = getUSI(swml, 'PriorUTI', jurisdiction)
                tradeSWML = who.DealGetSWML(swig_pyapi.SWML_4_2, who.DealGetVersionHandle(int(tradeId), -1, -1, -1)) if not isPBParentTrade else swml
                baseUTI = getUSI(tradeSWML, 'PriorUTI', jurisdiction)
                self.assertEqual(baseUTI, uti)
                if eb.isESMAUTI() or eb.isHKMAUTI() or eb.isJFSAUTI():
                    xpath = 'tradeId' if isPBParentTrade else 'swGiveUpTradeId'
                    tradeId = GetValue(swml, '//swml:swHeader/swml:%s' % xpath)
                    swUTI = {'ESMA': ESMA_GLOBAL_UTI_NAMESPACE,
                             'HKMA': HKMA_GLOBAL_UTI_NAMESPACE,
                             'JFSA': JFSA_GLOBAL_UTI_NAMESPACE}
                    self.assertEqual(uti, swUniqueTransactionId(swUTI[jurisdiction], 'MARKITWIRE' + tradeId))

            return dvh

        eb, pb, eu = self.sender, self.receiver, self.incoming
        eb.bic, pb.bic, eu.bic, jurisdiction = case

        xpathPPRI = "//swml:swPrivateTradeEventReportingDetails/swml:swPartyReportingRegimeInformation[swml:swJurisdiction='" + jurisdiction + "']"

        addEBESMAUTI = jurisdiction == 'ESMA' and not eb.isESMAUTI() and eb.isVisible()
        addClientESMAUTI = jurisdiction == 'ESMA' and not eu.isESMAUTI() and eu.isVisible()
        addEBHKMAUTI = jurisdiction == 'HKMA' and not eb.isHKMAUTI() and eb.isVisible()
        addClientHKMAUTI = jurisdiction == 'HKMA' and not eu.isHKMAUTI() and eu.isVisible()
        addEBJFSAUTI = jurisdiction == 'JFSA' and not eb.isJFSAUTI() and eb.isVisible()
        addClientJFSAUTI = jurisdiction == 'JFSA' and not eu.isJFSAUTI() and eu.isVisible()
        venues = [{'ESMA': ESMA, 'HKMA': HKMA, 'JFSA': JFSA}[jurisdiction]]
        self.setPBRCP(eb, pb, eu, addESMAUTI=addClientESMAUTI, addHKMAUTI=addClientHKMAUTI, addJFSAUTI=addClientJFSAUTI,
                      venues=venues, regulatoryReportable=False, reportableHKMA=True if jurisdiction == "HKMA" else False)
        args = self.fnArgsPB(False, False, False,
                             addESMAUTI=addEBESMAUTI,
                             addHKMAUTI=addEBHKMAUTI,
                             addJFSAUTI=addEBJFSAUTI,
                             venues=venues) # generates usis
        args.update({'afterRelease': checkSWML})

        with SetDFData(self, every='Do Not Report',
                       everyESMA='Yes if ESMA' if jurisdiction == 'ESMA' else None,
                       everyHKMA='Yes if HKMA' if jurisdiction == 'HKMA' else None,
                       everyJFSA='Yes if JFSA' if jurisdiction == 'JFSA' else None,
                       reportableHKMA=True if jurisdiction == 'HKMA' else False):
            self.submitDirectToPB(eb, pb, eu, self.path, **args)

    @gen_curried_tests(acceptAffirm=[False, True])
    def testMWDEV35874(self, acceptAffirm):
        eb, pb, eu = self.sender, self.receiver, self.incoming
        eb.bic, pb.bic, eu.bic = 'A_JFUTI', 'B_JFUTI', 'C_JFUTI'

        # Complete a deal to amend to PB
        self.setRCP(eb, eu)
        with SetDFData(self, every='Do Not Report', everyJFSA='Yes if JFSA', everyESMA='Yes if ESMA', regulatoryReportable=False,reportableHKMA=True):
            deal = CompleteDirectDeal(eb, eu, self.path, **self.fnArgs(addUSI=True, venues=[DF, JFSA, ESMA]))
            parentId = deal['dealId']

        eb.bic, pb.bic, eu.bic = 'A_JFUTI', 'B_JFUTI', 'C_JFUTI'
        self.setPBRCP(eb, pb, eu, addUSI=False, addESMAUTI=False, addHKMAUTI=False,
                      addJFSAUTI=False, regulatoryReportable=False, venues=[JFSA, ESMA, HKMA])
        with SetDFData(self, every='Do Not Report', everyJFSA='Yes if JFSA',
                       everyESMA='Yes if ESMA', everyHKMA='Yes if HKMA', pfe=None, reportableHKMA=True):
            args = self.fnArgsPB(acceptAffirm, False, False, addUSI=False,
                                 addESMAUTI=False, addHKMAUTI=False, addJFSAUTI=False,
                                 venues=[DF, ESMA, HKMA, JFSA])
            self.submitPreamble(eb, pb, eu)
            dvhs = CompleteAmendToPrimeBrokered(eb, eu, pb, deal['sender'], self.path, **args)
            self.submitPostamble(eb, pb, eu)

            swml = Parse(eb.DealGetSWML(swig_pyapi.SWML_4_2, deal['sender']))
            usi = getUSI(swml, 'JFSA')
            swml = Parse(eb.DealGetSWML(swig_pyapi.SWML_4_2, dvhs['ebchild']['execBroker']))
            self.assertEqual(usi, getUSI(swml, 'PriorUTI', 'JFSA'))
            self.assertEqual(usi, getUSI(swml, 'PriorUTI', 'ESMA'))
            swml = Parse(eu.DealGetSWML(swig_pyapi.SWML_4_2, dvhs['euchild']['endUser']))
            self.assertEqual(usi.swIssuer, getUSI(swml, 'PriorUTI', 'JFSA').swIssuer)
            self.assertEqual(usi.swIssuer, getUSI(swml, 'PriorUTI', 'ESMA').swIssuer)

    def testMWDEV39536(self):
        """Test <swDestination> is copied across from its parent trade to its child trade (ESMA Only)"""
        """EB, PB, EU should copy their Destination TR values from their parent trade to child trades"""

        jurisdiction = 'ESMA'
        xpath = "//swml:swPrivateTradeEventReportingDetails/swml:swPartyReportingRegimeInformation[swml:swJurisdiction='" + jurisdiction + "']/descendant::swml:swReportTo/swml:swRoute/swml:swDestination"

        eb, pb, eu = self.sender, self.receiver, self.incoming
        eb.bic, pb.bic, eu.bic = 'A_REP', 'B_REP', 'C_REP'
        self.setPBRCP(eb, pb, eu)
        args = self.fnArgsPB(False, False, False) # generates USIs

        # Enter a PB deal and compare the "Destination TR" value
        with SetDFData(self, every='Do Not Report', everyESMA='Yes if ESMA'):
            dvhs = self.submitDirectToPB(eb, pb, eu, self.path, **args)

        # Collect the value of eb, pb, eu for parent trade
        swml = Parse(pb.DealGetSWML(swig_pyapi.SWML_4_2, dvhs['parent']['primeBroker']))
        pbDesTRPar = GetValue(swml, xpath)
        swml = Parse(eb.DealGetSWML(swig_pyapi.SWML_4_2, dvhs['parent']['execBroker']))
        ebDesTRPar = GetValue(swml, xpath)
        swml = Parse(eu.DealGetSWML(swig_pyapi.SWML_4_2, dvhs['parent']['endUser']))
        euDesTRPar = GetValue(swml, xpath)

        # For child trade between PB and EB
        swml = Parse(pb.DealGetSWML(swig_pyapi.SWML_4_2, dvhs['ebchild']['primeBroker']))
        pbDesTRCh = GetValue(swml, xpath)
        swml = Parse(eb.DealGetSWML(swig_pyapi.SWML_4_2, dvhs['ebchild']['execBroker']))
        ebDesTRCh = GetValue(swml, xpath)

        # Check if pb and eb have the same value of Destination SDRTR for ESMA between
        # parent and child
        self.assertEqual(pbDesTRPar, pbDesTRCh)
        self.assertEqual(ebDesTRPar, ebDesTRCh)

        # For child trade between PB and EU
        swml = Parse(pb.DealGetSWML(swig_pyapi.SWML_4_2, dvhs['euchild']['primeBroker']))
        pbDesTRCh = GetValue(swml, xpath)
        swml = Parse(eu.DealGetSWML(swig_pyapi.SWML_4_2, dvhs['euchild']['endUser']))
        euDesTRCh = GetValue(swml, xpath)

        # Check if pb and eu have the same value of Destination SDRTR for ESMA between
        # parent and child
        self.assertEqual(pbDesTRPar, pbDesTRCh)
        self.assertEqual(euDesTRPar, euDesTRCh)

if __name__ == "__main__":
    RunTestsIfEnabled()
