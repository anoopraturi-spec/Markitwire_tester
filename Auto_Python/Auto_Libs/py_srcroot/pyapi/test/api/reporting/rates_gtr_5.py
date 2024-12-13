"""API test script for broker reporting workflows """

from rates_gtr import *
from rates_gtr_1 import cases
from pyapi.swxml import Parse, GetValue, RemoveNode, ImportFragmentAfter
from pyapi.deal import CompleteBrokeredDeal, CompleteTrilateralBrokeredDeal, CompleteSubmittedDeal
from pyapi.mwxml.mwswbTradeEventReportingDetails import *
from pyapi.swxml import *
import datetime

jfcases = make_test_cases(
    fields=[  'Sender', 'Receiver', 'isReported' ],
    cases=[ ( 'A1',     'B1',        False ),
            ( 'A1',     'B_ESRS',    False ),
            ( 'A_ESRS', 'B1',        False ),
            ( 'A_ESRS', 'B_ESRS',    False ),
            ( 'A_HKRS', 'B_HKRS',    False ),
            ( 'A1',     'B_JFRS',    False ),
            ( 'A_JFRS', 'B1',        False ),
            ( 'A_JFRS', 'B_JFRS',    False ) ])

usiCopyCases = make_test_cases(
        fields=[  'Sender',  'Receiver' ],
        cases=[ ( 'A_RCP',   'B1' ),
                ( 'A_HKDIR', 'B_HKDIR') ])

class TestDFReporting_5(RatesReportingBase):

    community_id = 131
    users_config = {
        'additional_trade_sources': ['SwitchFix'],
        'participant_attributes': {'GTRReportable': 'T'},
        'reporting_les': True,
        'revoke_les': [('broker', 'BRA_REP'), ('broker_a_rcp', 'brlegalentityA1')]
    }
    users = { 'broker'       : 'brokerAbr1',
              'brokerB'      : 'brokerBbr1',
              'broker_a_rcp' : 'brokerAbr2',
              'receiverA'    : 'bankAdapi1',
              'receiverB'    : 'bankBdapi1',
              'receiverPB'   : 'bankCdapi1' }
# Replace receiverA/receiverB above with the below to complete a broker to 2 single sided user.
# Note that DealProcess() doesn't handle this case yet so hangs, but the dealer SS sides do
# go to released.
#              'receiverA' : 'ONBBankASSReporter',
#              'receiverB' : 'ONBBankBSSReporter' } #TODO Clone this user if used

    path = '{{sample_trades/valid/swbml/4.2/SingleCurrencyInterestRateSwap/o_IRS_DKK_VANILLA_PAY_SWBML_42.xml.swbml.xml}}'

    def addDFSWBL(self, swbml, dfbml):
        return ImportFragmentAfter(Parse(swbml), '//swml:swbStructuredTradeDetails', dfbml, namespace='swml')

    def ReplaceDFInfo(self, who, swdml, info, regulatoryReportable):
        swdml = RemoveNode(Parse(swdml), '//swml:swTradeEventReportingDetails')
        if who != self.receiverPB:
            swdml = ImportFragmentAfter(swdml, '//swml:swLongFormTrade', info, namespace='swml')

        for who in (self.receiverA, self.receiverB):
            if getattr(who, 'reporting', False) and hasattr(who.pd, 'swDFReporting'):
                who.pd.swDFReporting.swRegulatoryReportable = regulatoryReportable

        return swdml

    def usiPD(self, who, dvh, func):
        pd = deepcopy(who.oldpd)
        if func == who.DealAccept or func == who.DealAcceptAffirm:
            pd.swDFReporting = swDFReporting(swUSI=self._generateUSI(), swUSINamespace='101MKSERV2')
        return pd

    def fnArgs(self, makeId=True, addUSI=True, addESMAUTI=True, addHKMAUTI=True, addJFSAUTI=True,
               venues=[DF], acceptAffirm=False, order=[], regulatoryReportable=True):
        """ Replace the DF reporting info in the completed deal with the correct values we wish to test """
        regimeInfo = self.regimeInfo(makeId, addUSI, addESMAUTI, addHKMAUTI, addJFSAUTI, venues)
        return {'affirmWithSwdml': lambda who, dvh, swdml: self.ReplaceDFInfo(who, swdml, regimeInfo, regulatoryReportable),
                'swdmlVersion': swig_pyapi.SWDML_4_2,
                'acceptAffirm': acceptAffirm,
                'order': order}

    def assertNoReports(self, who, dealId):
        self.assertEqual(self.getReportHistory(who, dealId, GTR, "CONF"), [])
        self.assertNoDFReports(who, dealId)

    def testBrokeredBlockUSI(self):
        """ Test submitting a brokered deal with a Block USI sets it for both parties """
        self.receiverA.bic, self.receiverB.bic = 'A_REP', 'B_REP'
        self.setRCP(self.receiverA, self.receiverB)

        blockId = swbDFReporting(swbBlockUSI=self._generateUSI(), swbBlockUSINamespace='101ABCDEFG')
        brXml = swbTradeEventReportingDetails(swbPrivateData(swbExecutionDateTime=datetime.datetime.utcnow().strftime('%Y-%m-%dT%H:%M:%S'), swbDFReporting=blockId))
        args = {'override': lambda swbml: self.addDFSWBL(swbml, brXml)}
        deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, self.path, **args)
        swbml = self.broker.BrokeredDealGetXML(deal['brokerId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION)
        executionDateTime = GetValue(swbml, '//swml:swbExecutionDateTime')

        for who, role in [(self.receiverA, 'receiverA'), (self.receiverB, 'receiverB')]:
            swml = Parse(who.DealGetSWML(swig_pyapi.SWML_4_2, deal[role]))
            self.assertEqual(GetValue(swml, '//swml:swExecutionDateTime'), executionDateTime + 'Z')
            self.assertEqual(GetValue(swml, '//swml:swRelatedTradeId/swml:swIssuer'), '101ABCDEFG')
            self.assertEqual(GetValue(swml, '//swml:swRelatedTradeId/swml:swTradeId'), blockId.swbBlockUSI)
            self.assertEqual(GetValue(swml, '//swml:swRelatedTradeId/swml:swRelationshipType'), 'BlockUSI')


    @gen_curried_tests(case=cases)
    def testBrokered(self, case):
        """ Test submitting a brokered deal for all dealer LE combinations """
        self.receiverA.bic, self.receiverB.bic, isReported = case
        self.setRCP(self.receiverA, self.receiverB)
        with SetDFData(self, every='Yes if RCP', everyJFSA='Yes if JFSA', voluntary=True, brokered=True):
            deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, self.path, **self.fnArgs())
            # For ODRF we expect a snapshot for the new deal
            self.assertBilateralLEReportingState(self.receiverA, self.receiverB, deal['dealId'], "S", isReported, GTR)

            # For DF The dealers either accept the reporting defaults from static,
            # or override them when the deal is affirmed back. We do the latter, so
            # the reports expected here are the same as the direct deal cases.
            for who in (self.receiverA, self.receiverB):
                self.assertDFReportingState(who, deal['dealId'], ['NTR'] if who.reporting else [], 'RT')
                for rt in ('PET', 'CONF'):
                    expected = ['NTR'] if (who.reporting or who.voluntary) else []
                    self.assertDFReportingState(who, deal['dealId'], expected, rt)
                self.assertDFReportingState(who, deal['dealId'], [], 'STATE')

            # TODO: Enable
            #self.assertJFSAReportingState(self.receiverA, deal['dealId'], ['NTR', 'NTR'] if self.receiverA.isVisible() else [], 'STATE')
            #self.assertJFSAReportingState(self.receiverB, deal['dealId'], ['NTR'] if self.receiverB.isVisible() else [], 'STATE')

            # Broker should not be able to see any reports he did not make
            self.assertNoReports(self.broker, deal['dealId'])

    @gen_curried_tests(case=jfcases)
    def testESHKJFBrokered(self, case):
        """ Test submitting a brokered deal for all dealer LE combinations """
        self.receiverA.bic, self.receiverB.bic, isReported = case
        self.setRCP(self.receiverA, self.receiverB)
        with SetDFData(self, every='Do Not Report', everyESMA='Yes if ESMA', everyHKMA='Yes if HKMA', everyJFSA='Yes if JFSA', brokered=True, regulatoryReportable=False, reportableHKMA=True):
            deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, self.path,
                                        **self.fnArgs(makeId=False, acceptAffirm=True,
                                                      addESMAUTI=False, addHKMAUTI=False, addJFSAUTI=False,
                                                      venues=[JFSA, ESMA, HKMA], regulatoryReportable=False))
            # For ODRF we expect a snapshot for the new deal
            self.assertBilateralLEReportingState(self.receiverA, self.receiverB, deal['dealId'], "S", isReported, GTR)

            for who in (self.receiverA, self.receiverB):
                self.assertESMAReportingState(who, deal['dealId'], [] if who.isVisible() else [], 'STATE:PTC')
                self.assertESMAReportingState(who, deal['dealId'], ['NTR'] if who.isVisible() else [], 'STATE:CONF')
                self.assertHKMAReportingState(who, deal['dealId'], [] if who.isVisible() else [], 'STATE:PTC')
                self.assertHKMAReportingState(who, deal['dealId'], ['NTR'] if who.isVisible() else [], 'STATE:CONF')
                self.assertJFSAReportingState(who, deal['dealId'], [] if who.isVisible() else [], 'STATE:PTC')
                self.assertJFSAReportingState(who, deal['dealId'], ['NTR'] if who.isVisible() else [], 'STATE:CONF')

            # Broker should not be able to see any reports he did not make
            self.assertNoReports(self.broker, deal['dealId'])

    @gen_curried_tests(case=jfcases)
    def testBrokerAddsUTI(self, case):
        """ Test submitting a brokered deal with a UTI in SWBML """
        self.receiverA.bic, self.receiverB.bic, isReported = case
        self.setRCP(self.receiverA, self.receiverB)

        utins = '101ABCDEFG'
        uti = self._generateUSI()
        brXml = swbTradeEventReportingDetails(
            swbReportingRegimeInformation= [swbReportingRegimeInformation(swbUniqueTransactionId(swbIssuer=utins, swbTradeId=uti),
                                                                          swbJurisdiction='ESMA'),
                                            swbReportingRegimeInformation(swbUniqueTransactionId(swbIssuer=utins, swbTradeId=uti),
                                                                          swbJurisdiction='HKMA'),
                                            swbReportingRegimeInformation(swbUniqueTransactionId(swbIssuer=utins, swbTradeId=uti),
                                                                          swbJurisdiction='JFSA')],
            swbPrivateData=swbPrivateData(swbExecutionDateTime=datetime.datetime.utcnow().strftime('%Y-%m-%dT%H:%M:%S')))

        with SetDFData(self, every='Do Not Report', everyESMA='Yes if ESMA', everyHKMA='Yes if HKMA', everyJFSA='Yes if JFSA', brokered=True, reportableHKMA=True):
            deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, self.path,
                                        **self.extArgs({'override': lambda swbml: self.addDFSWBL(swbml, brXml), 'acceptAffirm': True},
                                                       makeId=False, addESMAUTI=False, addHKMAUTI=False, addJFSAUTI=False, venues=[JFSA, ESMA, HKMA]))

            regInfo = "//swml:swbTradeEventReportingDetails/swml:swbReportingRegimeInformation[swml:swbJurisdiction='%s']"
            swbml = self.broker.BrokeredDealGetXML(deal['brokerId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION)
            executionDateTime = GetValue(swbml, '//swml:swbExecutionDateTime')
            self.assertEqual(GetValue(swbml, regInfo % 'ESMA' + '/swml:swbUniqueTransactionId/swml:swbTradeId'), uti)
            self.assertEqual(GetValue(swbml, regInfo % 'ESMA' + '/swml:swbUniqueTransactionId/swml:swbIssuer'), utins)
            self.assertEqual(GetValue(swbml, regInfo % 'HKMA' + '/swml:swbUniqueTransactionId/swml:swbTradeId'), uti)
            self.assertEqual(GetValue(swbml, regInfo % 'HKMA' + '/swml:swbUniqueTransactionId/swml:swbIssuer'), utins)
            self.assertEqual(GetValue(swbml, regInfo % 'JFSA' + '/swml:swbUniqueTransactionId/swml:swbTradeId'), uti)
            self.assertEqual(GetValue(swbml, regInfo % 'JFSA' + '/swml:swbUniqueTransactionId/swml:swbIssuer'), utins)

            # For ODRF we expect a snapshot for the new deal
            self.assertBilateralLEReportingState(self.receiverA, self.receiverB, deal['dealId'], "S", isReported, GTR)

            regInfo = "//swml:swTradeEventReportingDetails/swml:swReportingRegimeInformation[swml:swJurisdiction='%s']"
            for who, role in [(self.receiverA, 'receiverA'), (self.receiverB, 'receiverB')]:
                swml = Parse(who.DealGetSWML(swig_pyapi.SWML_4_2, deal[role]))

                self.assertEqual(GetValue(swml, '//swml:swExecutionDateTime'), executionDateTime + 'Z')
                if who.isVisible():
                    self.assertEqual(GetValue(swml, regInfo % 'ESMA' + '/swml:swUniqueTransactionId/swml:swTradeId'), uti)
                    self.assertEqual(GetValue(swml, regInfo % 'ESMA' + '/swml:swUniqueTransactionId/swml:swIssuer'), utins)
                    self.assertEqual(GetValue(swml, regInfo % 'HKMA' + '/swml:swUniqueTransactionId/swml:swTradeId'), uti)
                    self.assertEqual(GetValue(swml, regInfo % 'HKMA' + '/swml:swUniqueTransactionId/swml:swIssuer'), utins)
                    self.assertEqual(GetValue(swml, regInfo % 'JFSA' + '/swml:swUniqueTransactionId/swml:swTradeId'), uti)
                    self.assertEqual(GetValue(swml, regInfo % 'JFSA' + '/swml:swUniqueTransactionId/swml:swIssuer'), utins)

                self.assertESMAReportingState(who, deal['dealId'], [] if who.isVisible() else [], 'STATE:PTC')
                self.assertESMAReportingState(who, deal['dealId'], ['NTR'] if who.isVisible() else [], 'STATE:CONF')
                self.assertHKMAReportingState(who, deal['dealId'], [] if who.isVisible() else [], 'STATE:PTC')
                self.assertHKMAReportingState(who, deal['dealId'], ['NTR'] if who.isVisible() else [], 'STATE:CONF')
                self.assertJFSAReportingState(who, deal['dealId'], [] if who.isVisible() else [], 'STATE:PTC')
                self.assertJFSAReportingState(who, deal['dealId'], ['NTR'] if who.isVisible() else [], 'STATE:CONF')

            # Broker should not be able to see any reports he did not make
            self.assertNoReports(self.broker, deal['dealId'])

    def testBrokerAddsRefUTI(self):
        """ Test submitting a brokered deal with a Block UTI and Prior UTI """
        self.receiverA.bic, self.receiverB.bic = 'A_REP', 'B_REP'
        self.setRCP(self.receiverA, self.receiverB)

        blockutins = '101AAAAAAA'
        blockuti = self._generateUSI()
        priorutins = '101BBBBBBB'
        prioruti = self._generateUSI()
        relatedId = [swbRelatedTradeId(blockutins, blockuti, 'BlockUTI'), swbRelatedTradeId(priorutins, prioruti, 'PriorUTI')]

        brPriv = swbPrivatePartyTradeEventReportingDetails(
            swbPartyReportingRegimeInformation=[swbPartyReportingRegimeInformation(swbJurisdiction='JFSA',
                                                                                   swbRelatedTradeId=relatedId),
                                                swbPartyReportingRegimeInformation(swbJurisdiction='ESMA',
                                                                                   swbRelatedTradeId=relatedId),
                                                swbPartyReportingRegimeInformation(swbJurisdiction='HKMA',
                                                                                   swbRelatedTradeId=relatedId)])
        args = {'override': lambda swbml: self.addDFSWBL(swbml, brPriv)}

        with SetDFData(self, every='Do Not Report', everyESMA='Yes if ESMA', everyHKMA='Yes if HKMA', everyJFSA='Yes if JFSA', brokered=True, reportableHKMA=True):
            deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, self.path, **args)

            regInfo = "//swml:swbPartyReportingRegimeInformation[swml:swbJurisdiction='%s']"
            swbml = self.broker.BrokeredDealGetXML(deal['brokerId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION)
            for reg in ('ESMA', 'HKMA', 'JFSA'):
                self.assertEqual(GetValue(swbml, regInfo % reg + '/swml:swbRelatedTradeId[swml:swbRelationshipType="BlockUTI"]/swml:swbTradeId'), blockuti)
                self.assertEqual(GetValue(swbml, regInfo % reg + '/swml:swbRelatedTradeId[swml:swbRelationshipType="BlockUTI"]/swml:swbIssuer'), blockutins)
                self.assertEqual(GetValue(swbml, regInfo % reg + '/swml:swbRelatedTradeId[swml:swbRelationshipType="PriorUTI"]/swml:swbTradeId'), prioruti)
                self.assertEqual(GetValue(swbml, regInfo % reg + '/swml:swbRelatedTradeId[swml:swbRelationshipType="PriorUTI"]/swml:swbIssuer'), priorutins)

            regInfo = "//swml:swPartyReportingRegimeInformation[swml:swJurisdiction='%s']"
            for who, role in [(self.receiverA, 'receiverA'), (self.receiverB, 'receiverB')]:
                swml = Parse(who.DealGetSWML(swig_pyapi.SWML_4_2, deal[role]))
                for reg in ('ESMA', 'HKMA', 'JFSA'):
                    self.assertEqual(GetValue(swml, regInfo % reg + '/swml:swRelatedTradeId[swml:swRelationshipType="BlockUTI"]/swml:swTradeId'), blockuti)
                    self.assertEqual(GetValue(swml, regInfo % reg + '/swml:swRelatedTradeId[swml:swRelationshipType="BlockUTI"]/swml:swIssuer'), blockutins)
                    self.assertEqual(GetValue(swml, regInfo % reg + '/swml:swRelatedTradeId[swml:swRelationshipType="PriorUTI"]/swml:swTradeId'), prioruti)
                    self.assertEqual(GetValue(swml, regInfo % reg + '/swml:swRelatedTradeId[swml:swRelationshipType="PriorUTI"]/swml:swIssuer'), priorutins)

    @gen_curried_tests(case=cases)
    def testBrokeredNoUsi(self, case):
        """ Test submitting a brokered deal for all dealer LE combinations with no USI  """
        self.receiverA.bic, self.receiverB.bic, isReported = case
        self.setRCP(self.receiverA, self.receiverB)
        with SetDFData(self, every='Yes if RCP', voluntary=True, brokered=True):
            #TODO FIXME:
            for u in (self.receiverA, self.receiverB):
                u.pd.swJFSAReporting.swObligatoryReporting = 'false'
            if self.receiverA.reporting or self.receiverB.reporting:
                with AssertAPIError(swig_pyapi.SWERR_InvalidDeal):
                    deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, self.path, **self.fnArgs(makeId=False, addUSI=False))
            else:
                deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, self.path, **self.fnArgs(makeId=False, addUSI=False))
                self.assertNoReports(self.broker, deal['dealId'])

    @gen_curried_tests(flip=[False, True], acceptAffirm=[False, True], addUSI=[False, True])
    def testBrokeredAddUSIAtAccept(self, flip, acceptAffirm, addUSI):
        """ MWDEV-32637 Test submitting a brokered deal adding or changing the USI during Accept/AcceptAffirm """

        # Broker submits to dealers, A is configured in static to be RCP,
        # A provides or changes the USI on accept.
        self.receiverA.bic, self.receiverB.bic = 'A_RCP', 'B1'
        self.setRCP(self.receiverA, self.receiverB)
        with SetDFData(self, every='Yes if RCP', voluntary=True, brokered=True):
            self.receiverA.oldpd = self.receiverA.pd
            self.receiverA.pd = lambda who, dvh, func: self.usiPD(who, dvh, func)
            self.DFINFO.swReportingRegimeInformation.swReportingCounterpartyReference['href'] = 'partyB' if flip else 'partyA'
            a, b = (self.receiverB, self.receiverA) if flip else (self.receiverA, self.receiverB)
            deal = CompleteBrokeredDeal(self.broker, a, b, self.path, **self.fnArgs(addUSI=addUSI, acceptAffirm=acceptAffirm))

            # For DF we override the static preferences and expect the same reports
            # as the regular direct case.
            for who in (self.receiverA, self.receiverB):
                c = 2 if acceptAffirm else 1
                self.assertDFReportingState(who, deal['dealId'], ['NTR']*c if who.reporting else [], 'RT')
                for rt in ('PET', 'CONF'):
                    expected = ['NTR'] if (who.reporting or who.voluntary) else []
                    self.assertDFReportingState(who, deal['dealId'], expected, rt)
                self.assertDFReportingState(who, deal['dealId'], [], 'STATE')

    def testBrokeredCannotAddUSIAtAccept(self):
        # MWDEV-32734: Broker submits to dealers, A is configured in static to be RCP, B uniamends USI
        self.receiverA.bic, self.receiverB.bic = 'A_RCP', 'B1'
        self.setRCP(self.receiverA, self.receiverB)
        with SetDFData(self, every='Yes if RCP', voluntary=True, brokered=True):
            self.receiverB.oldpd = self.receiverB.pd
            self.receiverB.pd = lambda who, dvh, func: self.usiPD(who, dvh, func)
            # As B is not the RCP they cannot uni-amend the USI
            with AssertAPIError(swig_pyapi.SWERR_InvalidDeal):
                deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, self.path, **self.fnArgs(makeId=False, addUSI=False))

    def makePreAccepted(self, swbml):
        """ Make a brokered deal pre-accepted """
        return SetValue(Parse(swbml), 'swbTradeSource', 'SwitchFix')

    def testBrokeredPreAccepted(self):
        """ Test submitting a pre-accepted brokered deal reports correctly """
        self.receiverA.bic, self.receiverB.bic = 'A_RCP', 'B1'
        self.setRCP(self.receiverA, self.receiverB)
        with SetDFData(self, every='Yes if RCP', voluntary=True, brokered=True):
            args = self.extArgs({'override':self.makePreAccepted, 'preAccepted':True, 'affirmWithSwdml':False})
            deal = CompleteBrokeredDeal(self.broker_a_rcp, self.receiverA, self.receiverB, self.path, **args)

            # For DF, we expect the same results as if the users had enabled reporting as above.
            for who in (self.receiverA, self.receiverB):
                self.assertDFReportingState(who, deal['dealId'], ['NTR','NTR'] if who.reporting else [], 'RT')
                for rt in ('PET', 'CONF'):
                    expected = ['NTR'] if who.bic.endswith('RCP') else []
                    self.assertDFReportingState(who, deal['dealId'], expected, rt)
                self.assertDFReportingState(who, deal['dealId'], [], 'STATE')

            # Broker should not be able to see any reports he did not make
            self.assertNoReports(self.broker_a_rcp, deal['dealId'])

    def makeSEFTrade(self, swbml):
        """ Make a brokered deal a SEF Trade """
        swbml = SetValue(Parse(swbml), 'swbTradeSource', 'SEF - Pre-accepted')
        return SetValue(swbml, "//fpml:party[@id='broker']/fpml:partyId", 'BrokerCodeSEF')

    def _getSEFArgs(self, swbLargeSizeTrade = 'No'):
        """ Make a brokered deal a SEF Trade"""
        self.USI = self._generateUSI()
        brBML = swbTradeEventReportingDetails(swbReportingRegimeInformation(swbUniqueTransactionId('101ABCDEFG', self.USI),
                                              swbJurisdiction='DoddFrank', swbObligatoryReporting=True))
        brPriv = swbPrivatePartyTradeEventReportingDetails(
                     swbPartyTradeInformation(swbExecutionVenueType='SEF', swbVerificationMethod='Electronic'),
                         swbPartyReportingRegimeInformation(swbReportingSpecification(swbReportingPurpose='RT', swbReportingInstruction='Yes'),
                                                            swbReportingSpecification(swbReportingPurpose='PET', swbReportingInstruction='Yes'),
                                                            swbReportingSpecification(swbReportingPurpose='CONF', swbReportingInstruction='Yes'),
                                                            swbJurisdiction='DoddFrank',
                                                            swbLargeSizeTrade = swbLargeSizeTrade),
                     swbPriceFormingEvent=True)
        return {'preAccepted':True, 'affirmWithSwdml':False,
                'override': lambda swbml: self.makeSEFTrade(self.addDFSWBL(self.addDFSWBL(swbml, brPriv), brBML))}

    def _getBrokerArgs(self, swbLargeSizeTrade = 'No'):

        brPriv = swbPrivatePartyTradeEventReportingDetails(swbPartyTradeInformation(),
                                                           swbPartyReportingRegimeInformation(
                                                               swbJurisdiction='DoddFrank',
                                                               swbLargeSizeTrade = swbLargeSizeTrade))
        return { 'override': lambda swbml: self.addDFSWBL(swbml, brPriv) }

    def testMWDEV36138(self):
        """ Test submitting a SEF deal for various dealer LE combinations """
        self.receiverA.bic, self.receiverB.bic =  ('A1', 'B1')
        self.setRCP(self.receiverA, self.receiverB)
        with SetDFData(self, every='Yes if RCP', voluntary=True, brokered=True):
            for who in self.receiverA, self.receiverB:
                del who.pd
            deal = CompleteBrokeredDeal(self.broker_a_rcp, self.receiverA, self.receiverB, self.path, **self._getSEFArgs())

            for who, role in [(self.receiverA, 'receiverA'), (self.receiverB, 'receiverB')]:
                swml = Parse(who.DealGetSWML(swig_pyapi.SWML_4_2, deal[role]))
                self.assertEqual(GetValue(swml,  '//swml:swExecutionVenueType'), 'SEF')

            amendArgs = self.extArgs({'override': SetEC}, makeId=False)
            amendedDeal = CompleteAmendment(self.receiverA, self.receiverB,  deal['receiverA'], '', **amendArgs)
            #Before bug fix, the Execution Venue becomes OffFacility for ReceiverA (Sender)
            #The check below asserts that it should stay SEF after the Error Correction

            #receiverA is the sender in the amendment
            swml1 = Parse(self.receiverA.DealGetSWML(swig_pyapi.SWML_4_2, amendedDeal['sender']))
            self.assertEqual(GetValue(swml1,  '//swml:swExecutionVenueType'), 'SEF')

            #receiverB is the sender in the amendment
            swml2 = Parse(self.receiverB.DealGetSWML(swig_pyapi.SWML_4_2, amendedDeal['receiver']))
            self.assertEqual(GetValue(swml2,  '//swml:swExecutionVenueType'), 'SEF')


    @gen_curried_tests(case=cases)
    def testSEFTrades(self, case):
        """ Test submitting a SEF deal for various dealer LE combinations """
        self.receiverA.bic, self.receiverB.bic, isReported = case
        self.setRCP(self.receiverA, self.receiverB)
        with SetDFData(self, every='Yes if RCP', voluntary=True, brokered=True):
            del self.receiverA.pd.swExecutionVenueType
            del self.receiverB.pd.swExecutionVenueType
            deal = CompleteBrokeredDeal(self.broker_a_rcp, self.receiverA, self.receiverB, self.path, **self._getSEFArgs())

            # For ODRF we expect a snapshot for the new deal
            self.assertBilateralLEReportingState(self.receiverA, self.receiverB, deal['dealId'], "S", isReported, GTR)

            # Submitting SEF should receive ReportInfo notifications for the messages below - RT/PET, then RT/PET/CONF
            self.assertDFReportingState(self.broker_a_rcp, deal['dealId'], ['NTR', 'NTR'], 'RT', leFilter=self.community_prefix+"BRA_SEF", skipNotifications=True)
            self.assertDFReportingState(self.broker_a_rcp, deal['dealId'], ['NTR', 'NTR'], 'PET', leFilter=self.community_prefix+"BRA_SEF", skipNotifications=True)
            self.assertDFReportingState(self.broker_a_rcp, deal['dealId'], ['NTR', 'NTR'], 'CONF', leFilter=self.community_prefix+"BRA_SEF", skipNotifications=True)
            self.assertDFReportingState(self.broker_a_rcp, deal['dealId'], [], 'STATE', leFilter=self.community_prefix+"BRA_SEF", skipNotifications=True)
            # FIXME: checking notification consistency in assertDFReportingState() does not work for broker notifications atm.
            # See MWDEV-34896
            for n in range(0,5):
                ntf = self.broker_a_rcp.waitFor({'dealId': deal['dealId'], 'brokerId': deal['brokerId'], 'newState': swig_pyapi.SWDS_ReportInfo})

            # The dealers have not made any reports except voluntarys
            for who in (self.receiverA, self.receiverB):
                for rt in ('RT', 'STATE'):
                    self.assertDFReportingState(who, deal['dealId'], [], rt)
                #due to MWDEV-39652, dealers can no longer convert a SEF trade to non-SEF.
                #therefore two reports are expected. This needs to be confirmed. FIXME MWDEV-39652
                for rt in ('PET', 'CONF'):
                    self.assertDFReportingState(who, deal['dealId'], ['NTR', 'NTR'] if who.voluntary else [], rt)

    @gen_curried_tests(changeUTI=[False, True])
    def testMWDEV39246_SEF(self, changeUTI):
        """ test copy over of USI into UTI on broker submission """
        self.receiverA.bic, self.receiverB.bic = 'A_RCP', 'B1'
        self.setRCP(self.receiverA, self.receiverB)

        usins = '103BBBBBBB'
        usi = self._generateUSI()
        swbRegInfo = [swbReportingRegimeInformation(swbUniqueTransactionId(swbIssuer=usins, swbTradeId=usi), swbJurisdiction='DoddFrank')]

        if changeUTI:
            utins = '101AAAAAAA'
            uti = self._generateUSI()
            swbRegInfo.append(swbReportingRegimeInformation(swbUniqueTransactionId(swbIssuer=utins, swbTradeId=uti), swbJurisdiction='HKMA'))
        else:
            utins = usins
            uti = usi

        if len(swbRegInfo) > 0:
            brXml = swbTradeEventReportingDetails(swbReportingRegimeInformation = swbRegInfo,
                        swbPrivateData=swbPrivateData(swbExecutionDateTime=datetime.datetime.utcnow().strftime('%Y-%m-%dT%H:%M:%S')))
            brPriv = swbPrivatePartyTradeEventReportingDetails(
                     swbPartyTradeInformation(swbExecutionVenueType='SEF', swbVerificationMethod='Electronic'))
            override = lambda swbml: self.makeSEFTrade(self.addDFSWBL(self.addDFSWBL(swbml, brPriv), brXml))
        else:
            override = None

        with SetDFData(self, every='Yes if RCP', everyHKMA='Yes if HKMA', voluntary=True, brokered=True, reportableHKMA=True):
            del self.receiverA.pd.swExecutionVenueType
            del self.receiverB.pd.swExecutionVenueType
            deal = CompleteBrokeredDeal(self.broker_a_rcp, self.receiverA, self.receiverB, self.path,
                                        **self.extArgs({'submitOnly': True, 'override': override, 'acceptAffirm': True},
                                        makeId=False, venues=[DF, HKMA]))

            genUSI = 'MARKITWIRE000000000000000' + str(deal['dealId'])
            if usi is None: usi = genUSI
            if uti is None: uti = genUSI

            self.receiverA.pd.swHKMAReporting.swObligatoryReporting = True # so that SWML has HKMA info
            dvhA = self.receiverA.DealPickup(deal['receiverA'], self.receiverA.pd)
            swml = Parse(self.receiverA.DealGetSWML(swig_pyapi.SWML_4_2, dvhA))
            self.assertEqual(getUSI(swml, 'DoddFrank'), swUniqueTransactionId(usins, usi))
            self.assertEqual(getUSI(swml, 'HKMA'), swUniqueTransactionId(utins, uti))

    def testMWDEV33430(self):
        """ Test SEF Broker trades get full reporting details and Non-SEF Brokers get limited details """
        # Broker submits to dealers, A is configured in static to be RCP
        self.receiverA.bic, self.receiverB.bic = 'AZ_RCP', 'B1'
        self.setRCP(self.receiverA, self.receiverB)
        with SetDFData(self, every='Yes if RCP', brokered=True):
            # SEF - Check one of the full details fields is present
            del self.receiverA.pd.swExecutionVenueType
            del self.receiverB.pd.swExecutionVenueType
            deal = CompleteBrokeredDeal(self.broker_a_rcp, self.receiverA, self.receiverB, self.path, **self._getSEFArgs())
            swml = Parse(self.broker_a_rcp.DealSinkGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['dealId'], -1, -1))
            self.assertIsNotNone(GetValue(swml, '//swml:swNonStandardTerms', default=None))

            # Non-SEF - Check one of the full details fields is absent
            deal = CompleteBrokeredDeal(self.broker_a_rcp, self.receiverA, self.receiverB, self.path, **self.extArgs({'submitOnly': True}))
            swml = Parse(self.broker_a_rcp.DealSinkGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['dealId'], -1, -1))
            self.assertIsNone(GetValue(swml, '//swml:swNonStandardTerms', default=None))

    @gen_curried_tests(sef=[False, True], v=['Yes', 'No', 'TRCalculate'])
    def testMWDEV34235(self, sef, v):
        """ Test Broker trade with swbLargeSizeTrade, for SEF and non-SEF """
        # Broker submits to dealers, A is configured in static to be RCP
        self.receiverA.bic, self.receiverB.bic = 'A_RCP', 'B1'
        self.setRCP(self.receiverA, self.receiverB)
        with SetDFData(self, every='Yes if RCP', brokered=True):
            del self.receiverA.pd.swExecutionVenueType
            del self.receiverB.pd.swExecutionVenueType
            # SEF - Check one of the full details fields is present
            with AssertAPIErrorIf(sef and v == "TRCalculate", swig_pyapi.SWERR_InvalidDeal):
                args = self._getSEFArgs(swbLargeSizeTrade=v) if sef else self._getBrokerArgs(swbLargeSizeTrade=v)
                deal = CompleteBrokeredDeal(self.broker_a_rcp, self.receiverA, self.receiverB, self.path, **args)
                swml1 = Parse(self.broker_a_rcp.DealSinkGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['dealId'], -1, -1))
                val1 = GetValue(swml1, '//swPartyReportingRegimeInformation/swml:swLargeSizeTrade', default=None)
                swml2 = Parse(self.receiverA.DealSinkGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['dealId'], -1, -1))
                val2 = GetValue(swml2, '//swml:swLargeSizeTrade', default=None)
                swml3 = Parse(self.receiverB.DealSinkGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['dealId'], -1, -1))
                val3 = GetValue(swml3, '//swml:swLargeSizeTrade', default=None)
                #TRCalculate is never returned
                if v == 'TRCalculate':
                    v= None
                self.assertEqual(v, val1)
                self.assertEqual(v, val2)
                self.assertEqual(v, val3)
                #swdml2 = Parse(self.receiverA.DealGetSWDML(swig_pyapi.SWDML_4_2, deal['receiverA']))
                #vald2 = GetValue(swdml2, '//swml:swLargeSizeTrade', default=None)
                #swdml3 = Parse(self.receiverB.DealGetSWDML(swig_pyapi.SWDML_4_2, deal['receiverB']))
                #vald3 = GetValue(swdml3, '//swml:swLargeSizeTrade', default=None)

    def _submitAndWithdraw_A_RCP(self):
        """ Submit and withdraw a deal to A where A is the RCP """
        self.receiverA.bic, self.receiverB.bic = 'A_RCP', 'B1'
        self.setRCP(self.receiverA, self.receiverB)
        with SetDFData(self, every='Yes if RCP', voluntary=True, brokered=True):
            # Broker submits, A affirms back
            deal = CompleteBrokeredDeal(self.broker_a_rcp, self.receiverA, self.receiverB, self.path, submitOnly=True)
            deal['receiverA'] = self.receiverA.DealPickup(deal['receiverA'], self.receiverA.pd)
            deal['receiverA'] = self.receiverA.DealAcceptAffirm(deal['receiverA'], self.receiverA.pd)
            # Broker withdraws
            self.broker_a_rcp.waitFor({'brokerId':deal['brokerId'], 'newStateStr':'Active'})
            self.broker_a_rcp.DealWithdraw(deal['brokerId'])
            self.receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr':'Pending'})
            return deal

    def testBrokeredResubmit(self):
        """ Test that reports are sent on broker resubmit """
        deal = self._submitAndWithdraw_A_RCP()
        with SetDFData(self, every='Yes if RCP', brokered=True):
            # Broker resubmits, A affirms back
            deal = CompleteBrokeredDeal(self.broker_a_rcp, self.receiverA, self.receiverB, self.path,
                                        submitOnly=True, resubmit=True, brokerId=deal['brokerId'])
            deal['receiverA'] = self.receiverA.DealAcceptAffirm(deal['receiverA'], self.receiverA.pd)
            # Broker withdraws
            self.broker_a_rcp.waitFor({'brokerId':deal['brokerId'], 'newStateStr':'Active'})
            self.broker_a_rcp.DealWithdraw(deal['brokerId'])
            # Broker Terminates, A Acknowledges
            self.broker_a_rcp.DealTerminate(deal['brokerId'])
            deal['receiverA'] = self.receiverA.waitFor({'dealId': deal['dealId'], 'newStateStr':'Withdrawn'})['dvh']
            self.receiverA.DealAcknowledge(deal['receiverA'])

            self.assertDFReportingState(self.receiverA, deal['dealId'], ['NTR','NTR','CTR'], 'RT')
            self.assertDFReportingState(self.receiverB, deal['dealId'], [], 'RT')

            # Broker should not be able to see any reports he did not make
            self.assertNoReports(self.broker_a_rcp, deal['dealId'])

    def testBrokeredTerminate(self):
        """ Test that reports are sent on broker terminate """
        deal = self._submitAndWithdraw_A_RCP()
        with SetDFData(self, every='Yes if RCP', brokered=True):
            # Broker Terminates, A Acknowledges
            self.broker_a_rcp.DealTerminate(deal['brokerId'])
            deal['receiverA'] = self.receiverA.waitFor({'dealId': deal['dealId'], 'newStateStr':'Withdrawn'})['dvh']
            self.receiverA.DealAcknowledge(deal['receiverA'])

            self.assertDFReportingState(self.receiverA, deal['dealId'], ['NTR','CTR'], 'RT')
            self.assertDFReportingState(self.receiverB, deal['dealId'], [], 'RT')

            # Broker should not be able to see any reports he did not make
            self.assertNoReports(self.broker_a_rcp, deal['dealId'])

    def testBrokeredReject(self):
        """ test report messages are cancelled upon rejecting action """
        self.receiverA.bic, self.receiverB.bic = 'A_RCP', 'B1'
        self.setRCP(self.receiverA, self.receiverB)
        with SetDFData(self, every='Yes if RCP', voluntary=True, opv='Electronic', brokered=True):
            # Broker submits with A as the RCP, A picks up and accept/affirms, B rejects, A rejects
            deal = CompleteBrokeredDeal(self.broker_a_rcp, self.receiverA, self.receiverB, self.path, submitOnly=True)
            deal['receiverA'] = self.receiverA.DealPickup(deal['receiverA'], self.receiverA.pd)
            deal['receiverA'] = self.receiverA.DealAcceptAffirm(deal['receiverA'], self.receiverA.pd)
            deal['receiverB'] = self.receiverB.DealRejectDK(deal['receiverB'], 'Rejection')
            deal['receiverA'] = self.receiverA.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Pending'})['dvh']
            deal['receiverA'] = self.receiverA.DealRejectDK(deal['receiverA'], 'Rejection')
            self.broker_a_rcp.DealTerminate(deal['brokerId'])

            # We expect A to have RT|PET NEW TRADE, then RT|PET|CANCEL TRADE on reject.
            self.assertDFReportingState(self.receiverA, deal['dealId'], ['NTR', 'CTR'], 'RT')
            self.assertDFReportingState(self.receiverA, deal['dealId'], ['NTR', 'CTR'], 'PET')

            # Broker should not be able to see any reports he did not make
            self.assertNoReports(self.broker_a_rcp, deal['dealId'])

    @gen_curried_tests(withdrawPrePickup=[True,False])
    def testEarlyBrokered(self, withdrawPrePickup):
        """ Test that early reporting works for brokered deals """
        # B_ERLY is an early reporter, is configured to be the RCP for deals with A1,
        # and is marked as a swaps dealer in order to get the resulting deal to be DF eligible.
        # They also have unverified PET enabled; The only way to get an early PET report.
        self.receiverA.bic, self.receiverB.bic = 'A1', 'B_ERLY'
        self.setRCP(self.receiverA, self.receiverB)

        with SetDFData(self, every='Yes if RCP', brokered=True):
            # Broker submits, B is RCP and an early reporter
            deal = CompleteBrokeredDeal(self.broker_a_rcp, self.receiverA, self.receiverB, self.path, submitOnly=True)
            if not withdrawPrePickup:
                deal['receiverB'] = self.receiverB.DealPickup(deal['receiverB'], self.receiverB.pd)
            # Broker withdraws, B acks the withdraw only if they picked up
            self.broker_a_rcp.DealWithdraw(deal['brokerId'])
            self.broker_a_rcp.DealTerminate(deal['brokerId'])
            deal['receiverB'] = self.receiverB.waitFor({'dealId': deal['dealId'], 'newStateStr':'Withdrawn'})['dvh']
            # Receiver can't ack a NPU deal
            with AssertAPIErrorIf(withdrawPrePickup, swig_pyapi.SWERR_ActionUnavailable):
                deal['receiverB'] = self.receiverB.DealAcknowledge(deal['receiverB'])

            # We expect early RT|PET NEW TRADE on the broker submission, then
            # RT|PET|CANCEL TRADE when the broker terminates.
            # FIXME: No notifications received
            for who in (self.receiverA, self.receiverB):
                for rt in ('RT', 'PET'):
                    self.assertDFReportingState(who, deal['dealId'], ['NTR','CTR'] if who.reporting else [], rt, skipNotifications=True)

            # Broker should not be able to see any reports he did not make
            self.assertNoReports(self.broker_a_rcp, deal['dealId'])

    def testBrokeredAllocations(self):
        """ test report messages for broker allocations work flow """
        self.receiverA.bic, self.receiverB.bic = 'A_RCP', 'B1'
        self.setRCP(self.receiverA, self.receiverB)
        with SetDFData(self, every='Yes if RCP', voluntary=True, brokered=True):
            # Broker submits with allocation splits specified in swbml
            allocations = [{}, {}]
            extArgs = self.extArgs({'allocations':allocations})
            deal = CompleteBrokeredDeal(self.broker_a_rcp, self.receiverA, self.receiverB, self.path,  **extArgs)
            swbml = self.broker_a_rcp.BrokeredDealGetXML(deal['brokerId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION)
            # The broker doesn't actually set any reporting info on the allocations
            # RCP sets Reporting info in private data on Affirm action
            # Allocation child trade reporting details should be copied from parent

            # Wait for the child deal to be created before checking the reporting status,
            # to ensure the async allocation has completed.
            n = self.receiverA.waitFor({'contractState': 'New-Allocation',
                                        'newStateStr': 'Released',
                                        'swAllocatedParentTradeId': deal['dealId']})

            # Check parent trade reports
            self.assertDFReportingState(self.receiverA, deal['dealId'], ['NTR'], 'RT')
            self.assertDFReportingState(self.receiverB, deal['dealId'], [], 'RT')

            # FIXME: Check parent swml reporting details

            for who in (self.receiverA, self.receiverB):
                # For DF the allocation children are not reported, as defaults (DNR) are always used.
                for rt in ('RT', 'PET', 'CONF', 'STATE'):
                    self.assertDFReportingState(who, n['dealId'], [], rt)

                # Broker should not be able to see any reports he did not make
                self.assertNoReports(self.broker_a_rcp, n['dealId'])

            # FIXME: Get reporting info from child and compare

    @gen_curried_tests(resubmit=[True, False])
    def testBrokeredDealRequestRevision(self, resubmit):
        """ test report messages for broker trades where revision requested by dealer """
        self.receiverA.bic, self.receiverB.bic = 'A_RCP', 'B1'
        self.setRCP(self.receiverA, self.receiverB)
        with SetDFData(self, every='Yes if RCP', voluntary=True, brokered=True):
            # Broker submits, A picks up and requests revision
            deal = CompleteBrokeredDeal(self.broker_a_rcp, self.receiverA, self.receiverB, self.path, submitOnly=True)
            deal['receiverA'] = self.receiverA.DealPickup(deal['receiverA'], self.receiverA.pd)
            deal['receiverA'] = self.receiverA.DealRequestRevision(deal['receiverA'], 'revision requested')
            self.broker_a_rcp.waitFor({'brokerId':deal['brokerId'], 'newStateStr':'Active'})
            if resubmit:
                # Broker resubmits, A then B Accept/Affirm
                order = [self.receiverA.DealAcceptAffirm, self.receiverB.DealAcceptAffirm]
                deal = CompleteBrokeredDeal(self.broker_a_rcp, self.receiverA, self.receiverB, self.path,
                                            acceptAffirm=True, resubmit=True, brokerId=deal['brokerId'], order=order)
                self.assertDFReportingState(self.receiverA, deal['dealId'], ['NTR', 'NTR'], 'RT')
                self.assertDFReportingState(self.receiverB, deal['dealId'], [], 'RT')
            else:
                # Broker terminates, A acknowledges
                self.broker_a_rcp.DealTerminate(deal['brokerId'])
                deal['receiverA'] = self.receiverA.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Cancelled'})['dvh']
                self.receiverA.DealAcknowledge(deal['receiverA'])

                # Deal never affirmed therefore no reports
                self.assertDFReportingState(self.receiverA, deal['dealId'], [], 'RT')
                self.assertDFReportingState(self.receiverB, deal['dealId'], [], 'RT')

            # Broker should not be able to see any reports he did not make
            self.assertNoReports(self.broker_a_rcp, deal['dealId'])

    def testMWDEV35732(self):
        # Broker submits to dealers, A is configured in static to be RCP and JFSA,
        # A provides or changes the USI on accept.
        self.receiverA.bic, self.receiverB.bic = 'A_RCP', 'B_JFRS'
        self.setRCP(self.receiverA, self.receiverB)
        with SetDFData(self, every='Yes if RCP', voluntary=True, brokered=True):
            self.receiverA.oldpd = self.receiverA.pd
            self.receiverA.pd = lambda who, dvh, func: self.usiPD(who, dvh, func)
            a, b = self.receiverA, self.receiverB
            order = [a.DealPickup, b.DealPickup, a.DealAcceptAffirm, b.DealAcceptAffirm]
            deal = CompleteBrokeredDeal(self.broker, a, b, self.path, **self.fnArgs(addUSI=False, acceptAffirm=True, order=order))

    def testMWDEV36811(self):
        # Broker submits to dealers, A is configured in static to be RCP and JFSA,
        # A provides or changes the USI on accept.
        self.receiverA.bic, self.receiverB.bic = 'A1', 'B1'
        self.setRCP(self.receiverA, self.receiverB)
        with SetDFData(self, every='Yes if RCP', voluntary=True, brokered=True):
            self.receiverA.oldpd = self.receiverA.pd
            self.receiverA.pd = lambda who, dvh, func: self.usiPD(who, dvh, func)
            a, b = self.receiverA, self.receiverB
            order = [a.DealPickup, b.DealPickup, a.DealAcceptAffirm, b.DealAcceptAffirm]
            uti = swbUniqueTransactionId('101ABCDEFG', self._generateUSI())
            brBML = swbTradeEventReportingDetails(swbReportingRegimeInformation(swbUniqueTransactionId('101ABCDEFG', self._generateUSI()),
                                              swbJurisdiction='DoddFrank', swbObligatoryReporting=True))
            args = {'override': lambda swbml: self.addDFSWBL(swbml, brBML)  }
            with AssertAPIError(swig_pyapi.SWERR_InvalidDeal,
                                specifics="requires overriding USI Namespace but this is not enabled"):
                deal = CompleteBrokeredDeal(self.broker, a, b, self.path, **args)

            deal = CompleteBrokeredDeal(self.brokerB, a, b, self.path, **args)

#    def testTrilateralBrokered(self):
#        """ Test submitting a trilateral brokered deal for all dealer LE combinations """
# NB this sampel is just py_srcroot/pyapi/test/api/clearing/trades/bug44320_pb.swbml.xml.swbml with the clearing house removed
#        path = '{{py_srcroot/pyapi/test/api/reporting/trilateral_brokerage.swbml.xml.swbml}}'
#
#        self.receiverA.bic, self.receiverB.bic, self.receiverPB.bic = 'A_REP', 'B1', 'C1'
#        self.setRCP(self.receiverA, self.receiverB)
#        with SetDFData(self, every='Yes if RCP', voluntary=True, brokered=True):
#            deal = CompleteTrilateralBrokeredDeal(self.broker, self.receiverA, self.receiverB, self.receiverPB, path, **self.fnArgs())

if __name__ == "__main__":
    RunTestsIfEnabled()
