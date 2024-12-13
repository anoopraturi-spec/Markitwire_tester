"""API test script for Dodd Frank Equities """

from pyapi.mwxml.mwcancellation import cancellation
from pyapi.mwxml.mwDealInfoQuery import *
from pyapi.swxml import Parse, GetValue, SetValue, GeneratePositionChangeXML, EvalXPath, GetAttribute, GetNode
from pyapi.mwxml.mwExercise import GetEquityExerciseXml, IndependentAmount, PaymentAmount
from pyapi.mwxml.mwExit import Exit
from pyapi.deal import CompleteSubmittedDeal, CompletePostTradeEvent

from pyapi.mwxml.mwswAllocations import *
from reporting_base import *
from equities_base import *

cases = make_test_cases(
    fields=[  'Sender',  'Receiver',  'isReported' ],
    cases=[ ( 'A_EQRP',  'B_EQRP',     True  ), # NB: Must be first case
            ( 'A_EQRP',  'B1',         False ),
            ( 'A1',      'B1',         False ),
            ( 'A1',      'B_EQRP',     False )])

alloc_cases = make_test_cases(
      fields=[  'Sender', 'Snd/child', 'Receiver', 'Rec/child', 'Reported', 'ChildReported'],
      cases=[ ( 'A_EQRP',  'A_EQRP',     'B_EQRP',    'B_EQRP',      True,       True  ),
              ( 'A1',      'A1',         'B1',        'B1',          False,      False ) ])

exercise_cases = make_test_cases(
    fields=[  'exerciseType',     'numOpts',  'remOpts' ],
    cases=[ ( 'FullExercise',      12,         0 ) ,
            ( 'PartialExercise',   10,         2 )])

position_change_cases = make_test_cases(
    fields=[ 'amendmentType', 'terminationType', 'numberOfUnits', 'newNumberOfUnits' ],
    cases=[ ('Termination',   'Full',            '383838',        '0'),
            ('Increase',      ' '   ,            '10000',         '393838')])

opv_cases = ['', 'Electronic', 'NonElectronic']

deals = make_test_cases(
    fields=[ 'path', 'regime' ],
    cases=[
        ('{{sample_trades/valid/swdml/4.9/Equity_Index_Swap/EIS_2004_SnP500_USDSett.xml.swdml.xml}}', 'DF'),
        ('{{sample_trades/valid/swdml/4.9/Index_Variance_Swap/4.9_IVS_KRW_fxFeature.xml.swdml.xml}}', 'DF ODRF'),
        ('{{sample_trades/valid/swdml/4.9/Index_Dividend_Swap/4.9_IDS_AmericasPrivate.xml.swdml.xml}}', 'DF'),
        ('{{sample_trades/valid/swdml/4.9/Equity_Index_Option/4.9_EIO_Eligible_For_Reporting.xml.swdml.xml}}', 'DF ODRF'),
        ])

sbc_cases = make_test_cases(
    fields=[ 'tradeType', 'regulator', 'succeed' ],
    cases=[ ('Index', 'NarrowBased',   False),
            ('Index', 'BroadBased',    True),
            ('Index', 'InvalidValue',  False),
            ('Index', '',              False),
            ('Share', 'NarrowBased',   True),
            ('Share', 'BroadBased',    False),
            ('Share', 'InvalidValue',  False),
            ('Share', '',              False) ])

class TestEquitiesDF_3(EquitiesReportingBase):

    community_id = 9
    users_config = {
        'attributes': {'IndependentAmount': 'T'},
        'permissions': ['Trade.AffirmAllocations'],
        'mcas': ['Equity Index Swap', 'Equity Index Variance Swap',
                 'Equity Index Dividend Swap', 'Equity Index Option', 'Equity Share Swap'],
        'equities_reporting_les': True,
    }
    users = {'sender':     'bankAdapi1',
             'receiver':   'bankBdapi1',
             'receiver1':  'bankBdapi2'}

    def GetReportMapping(self):
        # Note the 2 trailing spaces are since Transaction Type and
        # Transaction Mode are empty for Rates/Credit ODRF.
        return { 'S' : 'Snapshot  ', 'E' : 'Exit  ', 'T' : 'Termination  ', 't' : 'Trade' }

    @gen_curried_tests(exercise_case=exercise_cases)
    def testExercise(self, exercise_case):
        exerciseType, numOpts, remOpts = exercise_case

        path = "{{sample_trades/valid/swdml/4.9/Equity_Index_Option/4.9_EIO_American.xml.swdml.xml}}"
        self.sender.bic, self.receiver.bic, isReported = cases[0]
        self.setRCP(self.sender, self.receiver)
        with SetDFData(self, rt='Yes if RCP', pet='Yes if RCP', conf='Yes if RCP', voluntary=True):
            deal = CompleteDirectDeal(self.sender, self.receiver, path, **self.fnArgs())
        with SetDFData(self, rt='Yes if RCP', pet='Do Not Report' ,conf='Do Not Report', lifecycle='Yes if RCP', pfe=False):
            optExXml = GetEquityExerciseXml(exerciseType, numOpts, remOpts, '2012-12-21')
            #Add IA test for exercise MWDEV-29008
            optExXml.Equity.equityOptionExercise.independentAmount = IndependentAmount(payerPartyReference=self.sender.bic,
                                                                                       receiverPartyReference=self.receiver.bic,
                                                                                       paymentAmount=PaymentAmount(currency='GBP', amount='1024'))
            deal = CompletePostTradeEvent(self.sender, self.receiver,deal['sender'], optExXml)
            self.assertEQReportingState(self.sender, deal['dealId'], ['NTR'], 'RT')
            self.assertEQReportingState(self.sender, deal['dealId'], ['NTR', 'NEC'], 'CONF', 'DF ODRF')
            self.assertEQReportingState(self.sender, deal['dealId'], ['NTR', 'NEC'], 'PET')
            self.assertEQReportingState(self.sender, deal['dealId'], [], 'STATE')
            # no ODRF message - the STATE should be multi-jurisdition for applicable products
            self.assertBilateralLEReportingState(self.sender, self.receiver, deal['dealId'], [], True, Venue('ODRF', 'Equity', 'DTCC GTR'))

            swml = Parse(self.sender.DealGetSWML(swig_pyapi.SWML_4_9, deal['sender']))
            self.assertEqual(GetValue(swml,  '//swml:independentAmount/swml:paymentDetail/swml:paymentAmount/swml:currency'), 'GBP')
            self.assertEqual(GetValue(swml,  '//swml:independentAmount/swml:paymentDetail/swml:paymentAmount/swml:amount'), '1024')

    @gen_curried_tests(exercise_case=exercise_cases, opv=opv_cases)
    def testExerciseWithdraw(self, exercise_case, opv):
        exerciseType, numOpts, remOpts = exercise_case

        path = "{{sample_trades/valid/swdml/4.9/Equity_Index_Option/4.9_EIO_American.xml.swdml.xml}}"
        self.sender.bic, self.receiver.bic, isReported = cases[0]
        self.setRCP(self.sender, self.receiver)

        with SetDFData(self, rt='Yes if RCP', pet='Yes if RCP', conf='Yes if RCP', voluntary=True):
            deal = CompleteDirectDeal(self.sender, self.receiver, path, **self.fnArgs())
        with SetDFData(self, rt='Yes if RCP', pet='Do Not Report' ,conf='Do Not Report', lifecycle='Yes if RCP', pfe=False, opv=opv):
            optExXml = GetEquityExerciseXml(exerciseType, numOpts, remOpts, '2012-12-21')
            deal['sender'] = self.sender.SubmitPostTradeEvent(deal['sender'], optExXml, self.sender.pd, self.receiver, "")
            deal['sender'] = self.sender.DealWithdraw(deal['sender'])
            self.assertEQReportingState(self.sender, deal['dealId'], ['NTR'], 'RT')
            self.assertEQReportingState(self.sender, deal['dealId'], ['NTR'], 'CONF', 'DF ODRF')
            self.assertEQReportingState(self.sender, deal['dealId'], ['NTR'] if opv == '' else ['NTR', 'NEC', 'CEC'], 'PET')
            self.assertEQReportingState(self.sender, deal['dealId'], [], 'STATE')
            # no ODRF message - the STATE should be multi-jurisdition for applicable products
            self.assertBilateralLEReportingState(self.sender, self.receiver, deal['dealId'], [], True, Venue('ODRF', 'Equity', 'DTCC GTR'))


    @gen_curried_tests(case=cases)
    def testDirect(self, case):
        """Test a direct deal for all LE combinations """
        # As above, product agnostic so do this for one deal only
        path = '{{sample_trades/valid/swdml/4.9/Equity_Index_Swap/EIS_2004_NADSAQ_2mTenor_6mFreq.xml.swdml.xml}}'
        self.sender.bic, self.receiver.bic, isReported = case
        self.setRCP(self.sender, self.receiver)
        with SetDFData(self, rt='Yes if RCP', pet='Yes if RCP', conf='Yes if RCP', voluntary=True):
            deal = CompleteDirectDeal(self.sender, self.receiver, path, **self.fnArgs())
            # In DF, we send RT|PET|CONF NEW TRADE for the new deal.
            # When voluntary reporting, only PET and CONF are sent.
            for who in (self.sender, self.receiver):
                self.assertDFReportingState(who, deal['dealId'], ['NTR'] if who.reporting else [], 'RT')
                for rt in ('PET', 'CONF'):
                    expected = ['NTR'] if who.reporting or who.voluntary else []
                    self.assertDFReportingState(who, deal['dealId'], expected, rt)
                self.assertDFReportingState(who, deal['dealId'], [], 'STATE')

    @gen_curried_tests(case=cases)
    def testCancel(self, case):
        """Test a direct deal which is then cancelled for all LE combinations"""
        path = '{{sample_trades/valid/swdml/4.9/Equity_Index_Swap/EIS_2004_NADSAQ_2mTenor_6mFreq.xml.swdml.xml}}'
        self.sender.bic, self.receiver.bic, isReported = case
        self.setRCP(self.sender, self.receiver)

        self.sender.reportingESMA, self.sender.reportingJFSA = False, False
        self.receiver.reportingESMA, self.receiver.reportingJFSA = False, False
        with SetDFData(self, rt='Yes if RCP', pet='Yes if RCP', conf='Yes if RCP', voluntary=True):
            deal = CompleteDirectDeal(self.sender, self.receiver, path, **self.fnArgs())
        # FIXME: Neither party can set PFE to true or false here
        with SetDFData(self, rt='Yes if RCP', lifecycle='Yes if RCP', voluntary=True):
            pteDeal = CompleteCancellation(self.sender, self.receiver, deal['sender'], '', **self.fnArgs())

        # In DF, the original deal (major 1) sends RT|PET|CONF NEW TRADE.
        # The cancel sends STATE GLOBAL CANCEL on done, and cancels previous RTs
        if deal['dealId'] == pteDeal['dealId']:
            for who in (self.sender, self.receiver):
                self.assertDFReportingState(who, deal['dealId'], ['NTR','CTR'] if who.reporting else [], 'RT')
                for rt in ('PET','CONF'):
                    self.assertDFReportingState(who, deal['dealId'], ['NTR'] if who.reporting or who.voluntary else [], rt)
                self.assertDFReportingState(who, deal['dealId'], ['NGC'] if who.reporting or who.voluntary else [], 'STATE')
        else:
            # wait for the base deal to have been cancelled
            self.sender.waitFor({'dealId':deal['dealId'], 'contractState':'Cancelled', 'newStateStr':'Released'})['dvh']
            for who in (self.sender, self.receiver):
                self.assertDFReportingState(who, deal['dealId'], ['NTR','CTR'] if who.reporting else [], 'RT')
                for rt in ('PET','CONF'):
                    self.assertDFReportingState(who, deal['dealId'], ['NTR'] if who.reporting or who.voluntary else [], rt)
                    self.assertDFReportingState(who, pteDeal['dealId'], [], rt)
                self.assertDFReportingState(who, deal['dealId'], ['NGC'] if who.reporting or who.voluntary else [], 'STATE', skipNotifications=True)
                self.assertDFReportingState(who, pteDeal['dealId'], [], 'STATE')

    @gen_curried_tests(case=cases)
    def testPostCancelUniAmends(self, case):
        """Test a deal for post cancel uniamends to reporting fields"""
        path = '{{sample_trades/valid/swdml/4.9/Equity_Index_Swap/EIS_2004_NADSAQ_2mTenor_6mFreq.xml.swdml.xml}}'
        self.sender.bic, self.receiver.bic, isReported = case
        self.setRCP(self.sender, self.receiver)

        self.sender.reportingESMA, self.sender.reportingJFSA = False, False
        self.receiver.reportingESMA, self.receiver.reportingJFSA = False, False
        with SetDFData(self, rt='Yes if RCP', pet='Yes if RCP', conf='Yes if RCP', voluntary=True):
            deal = CompleteDirectDeal(self.sender, self.receiver, path, **self.fnArgs())
        with SetDFData(self, rt='Yes if RCP', lifecycle='Yes if RCP', voluntary=True):
            pteDeal = CompleteCancellation(self.sender, self.receiver, deal['sender'], '', **self.fnArgs())
        baseDVH = self.sender.waitFor({'dealId':deal['dealId'], 'contractState':'Cancelled', 'newStateStr':'Released'})['dvh']
        # A unilateral update that changes a reporting field OTHER THAN PTE (lifecycle) CURRENTLY
        # evokes a new STATE Cancel report; however, DTCC caugh on it: see MWDEV-33648
        updXml = SinkUpdate(swPrivateData(swDFReporting(swReportRT='Do Not Report')))
        deal['sender'] = self.sender.DealUpdate(baseDVH, updXml)
        # In DF, the original deal (major 1) sends RT|PET|CONF NEW TRADE.
        # The cancel sends STATE GLOBAL CANCEL on done.
        # Currently the uniamend post Cancel send an extra STATE Global Cancel
        for who in (self.sender, self.receiver):
            self.assertDFReportingState(who, deal['dealId'], ['NTR','CTR'] if who.reporting else [], 'RT')
            for rt in ('PET','CONF'):
                self.assertDFReportingState(who, deal['dealId'], ['NTR'] if who.reporting else [], rt)
        self.assertDFReportingState(self.sender, deal['dealId'], ['NGC', 'NGC'] if self.sender.reporting else [], 'STATE', skipNotifications=True)


    def getAllocations(self, receiverChildLE, senderChildLE):
        block_rcp = 'partyA' if self.sender.reporting else 'partyB'
        block_usi = self._generateUSI()
        return [{'allocatedUnits': '383838', 'payerLE': senderChildLE, 'receiverLE': receiverChildLE,
                 'reporting':  swAllocationReportingDetails(swUniqueTransactionId('101ABCDEFG', block_usi),
                                                            swObligatoryReporting=True,
                                                            swReportingCounterpartyReference={'href':block_rcp})} for i in xrange(2)]

    def waitForChild(self, deal):
        return self.sender.waitFor({'productType':'Equity Index Swap', 'contractState': 'New-Allocation',
                                    'newStateStr': 'Released', 'swAllocatedParentTradeId': deal['dealId']})

    def assertChildDFReports(self, dealId, dvh, senderChildLE, receiverChildLE):
        for who, childLE in ((self.sender, senderChildLE), (self.receiver, receiverChildLE)):
            # For DF the allocation children are not reported, as defaults (DNR) are always used.
            for rt in ('RT', 'PET', 'CONF', 'STATE'):
                self.assertDFReportingState(who, dealId, [], rt, (who.bic, childLE))

    @gen_curried_tests(case=alloc_cases,change=position_change_cases)
    def testAllocation(self, case,change):
        """Test amendment (e.g., full termination) post allocation"""
        path = '{{sample_trades/valid/swdml/4.9/Equity_Index_Swap/EIS_2004_NADSAQ_2mTenor_6mFreq.xml.swdml.xml}}'
        self.sender.bic, senderChildLE, self.receiver.bic, receiverChildLE, isReported,childReported = case
        amendmentType, terminationType, numberOfUnits, newNumberOfUnits = change

        prefix = self.community_prefix
        senderChildLE, receiverChildLE = prefix + 'BK' + senderChildLE, prefix + 'BK' + receiverChildLE
        self.setRCP(self.sender, self.receiver)

        # Create an allocated deal, two splits (one only errs...)
        allocations = self.getAllocations(receiverChildLE, senderChildLE)
        with SetDFData(self, rt='Yes if RCP', pet='Yes if RCP', conf='Yes if RCP', voluntary=True):
            extArgs = self.extArgs({'allocations':allocations})
            deal = CompleteDirectDeal(self.sender, self.receiver, path, **extArgs)

        n = self.waitForChild(deal)

        # Check the child
        self.sender.bic, self.receiver.bic = senderChildLE, receiverChildLE
        self.assertBilateralLEReportingState(self.sender, self.receiver, n['dealId'], [], childReported, Venue('ODRF', 'Equity', 'DTCC GTR'))
        self.sender.bic, _, self.receiver.bic, _, _, _ = case
        self.setRCP(self.sender, self.receiver)
        self.assertChildDFReports(n['dealId'], n['dvh'], senderChildLE, receiverChildLE)

        # Amend child and check can set pfe -- see MWDEV-34066
        swdml = Parse(self.sender.DealGetSWDML(swig_pyapi.SWML_4_9, n['dvh']))
        posChange= GeneratePositionChangeXML(swdml, amendmentType=amendmentType, terminationType=terminationType, numberOfUnits=numberOfUnits, newNumberOfUnits=newNumberOfUnits)
        DF = Venue('DF', 'CFTC', 'DTCC SDR')
        with SetDFData(self, rt='Yes if RCP', pet='Do Not Report', conf='Do Not Report', lifecycle='Yes if RCP', pfe=True):
            if getattr(self.sender.pd.swESMAReporting, 'swObligatoryReporting'):
                del self.sender.pd.swESMAReporting.swObligatoryReporting
            if getattr(self.receiver.pd.swESMAReporting, 'swObligatoryReporting'):
                del self.receiver.pd.swESMAReporting.swObligatoryReporting
            if getattr(self.sender.pd.swJFSAReporting, 'swObligatoryReporting'):
                del self.sender.pd.swJFSAReporting.swObligatoryReporting
            if getattr(self.receiver.pd.swJFSAReporting, 'swObligatoryReporting'):
                del self.receiver.pd.swJFSAReporting.swObligatoryReporting
            pteDeal = CompletePositionChange(self.sender, self.receiver, n['dvh'], posChange)
            contractState = 'Amended' if amendmentType == 'Increase' else 'Cancelled'
            # wait for the base deal to have been cancelled
            self.sender.waitFor({'dealId':n['dealId'], 'contractState':contractState, 'newStateStr':'Released'})['dvh']
            rtExpected = 'NIN' if amendmentType == 'Increase' else 'NTE'
            # childReported doesn't seem to affect whether the child is reported for DF
            # so major 1 of child is never reported, which means pos change should be a NTR
            # if major 1 was reported, pos change would be NIN or NTR
            # expected = 'NTR' if childReported == False else 'NIN' if amendmentType == 'Increase' else 'NTE'
            expected = 'NTR'
            for who in self.sender, self.receiver:
                if deal['dealId'] == pteDeal['dealId']:
                    # We expect RT NEW 'rtExpected' on the position change
                    self.assertDFReportingState(who, deal['dealId'], [rtExpected] if who.reporting else [], 'RT', venue=DF, cache=False)
                    # We expect CONF report on the position change
                    self.assertDFReportingState(who, deal['dealId'], [expected] if who.reporting else [], 'CONF', venue=DF, cache=False)
                    # No STATE
                    self.assertEQReportingState(who, deal['dealId'], [], 'STATE')
                else:
                    # We expect RT NEW 'rtExpected' on the position change
                    self.assertDFReportingState(who, n['dealId'], [rtExpected] if who.reporting else [], 'RT', venue=DF, cache=False)
                    # We expect CONF report on the position change
                    self.assertDFReportingState(who, n['dealId'], [expected] if who.reporting else [], 'CONF', venue=DF, cache=False)
                    # No STATE
                    self.assertEQReportingState(who, n['dealId'], [], 'STATE')
                    self.assertEQReportingState(who, deal['dealId'], [], 'STATE')
                    self.assertEQReportingState(who, pteDeal['dealId'], [], 'STATE')

            # no ODRF message
            self.assertBilateralLEReportingState(self.sender, self.receiver, deal['dealId'], [], True, Venue('ODRF', 'Equity', 'DTCC GTR'))

        # Check that the allocation children get the correct USI
        if case == alloc_cases[0]:
            swdml = Parse(self.sender.DealGetSWDML(swig_pyapi.SWML_4_9, n['dvh']))
            for k,v in (('swIssuer', allocations[0]['reporting'].swUniqueTransactionId.swIssuer),
                        ('swTradeId', allocations[0]['reporting'].swUniqueTransactionId.swTradeId)):
                self.assertEqual(GetValue(swdml, '//swml:swUniqueTransactionId/fpml:'+k), v)


    @gen_curried_tests(case=cases)
    def testExitDF(self, case):
        """Test a direct deal which is then exited for all deal types and LE combinations"""
        path = '{{sample_trades/valid/swdml/4.9/Equity_Index_Swap/EIS_2004_NADSAQ_2mTenor_6mFreq.xml.swdml.xml}}'
        self.sender.bic, self.receiver.bic, isReported = case
        self.setRCP(self.sender, self.receiver)

        with SetDFData(self, rt='Yes if RCP', pet='Yes if RCP', conf='Yes if RCP', voluntary=True):
            deal = CompleteDirectDeal(self.sender, self.receiver, path, **self.fnArgs())
        with SetDFData(self, rt='Yes if RCP', lifecycle='Yes if RCP', pfe=False, voluntary=True):
            pteDeal = CompleteExit(self.sender, self.receiver, deal['sender'], 'noreason', **self.fnArgs())
            if deal['dealId'] == pteDeal['dealId']:
                # In DF, the original deal (major 1) sends RT|PET|CONF NEW TRADE.
                # The exit sends a STATE NEW EXIT - only once the deal goes to done.
                for who in (self.sender, self.receiver):
                    self.assertDFReportingState(who, deal['dealId'], ['NTR'] if who.reporting else [], 'RT')
                    for rt in ('PET','CONF'):
                        self.assertDFReportingState(who, deal['dealId'], ['NTR'] if who.reporting or who.voluntary else [], rt)
                    self.assertDFReportingState(who, deal['dealId'], ['NEX'] if who.reporting or who.voluntary else [], 'STATE')
            else:
                # wait for the base deal to have been amended
                self.sender.waitFor({'dealId':deal['dealId'], 'contractState':'Exit', 'newStateStr':'Released'})['dvh']
                # In DF, the original deal (major 1) sends RT|PET|CONF NEW TRADE.
                # The exit sends a STATE NEW EXIT - only once the deal goes to done.
                for who in (self.sender, self.receiver):
                    self.assertDFReportingState(who, deal['dealId'], ['NTR'] if who.reporting else [], 'RT')
                    for rt in ('PET','CONF'):
                        self.assertDFReportingState(who, deal['dealId'], ['NTR'] if who.reporting or who.voluntary else [], rt)
                    self.assertDFReportingState(who, deal['dealId'], ['NEX'] if who.reporting or who.voluntary else [], 'STATE', skipNotifications=True)
                    self.assertDFReportingState(who, pteDeal['dealId'], [], 'STATE')

    @gen_curried_tests(case=cases, amendCase=cases)
    def testAmend(self, case, amendCase):
        """Test amendment for all LE combinations"""
        path = '{{sample_trades/valid/swdml/4.9/Equity_Index_Swap/EIS_2004_NADSAQ_2mTenor_6mFreq.xml.swdml.xml}}'

        self.sender.bic, self.receiver.bic, isReported = case
        self.sender.baseBIC = self.sender.bic
        self.receiver.baseBIC = self.receiver.bic
        self.setRCP(self.sender, self.receiver)
        # Bilateral amendment.
        # Amendment of LE's/Amendment of economics (when case == amendCase)
        self.sender.bic, self.receiver.bic, _ = case
        self.setRCP(self.sender, self.receiver)
        with SetDFData(self, rt='Yes if RCP', pet='Yes if RCP', conf='Yes if RCP'):
            deal = CompleteDirectDeal(self.sender, self.receiver, path, **self.fnArgs())

            for who in (self.sender, self.receiver):
                exp = lambda: ['NTR'] if who.reporting else []
                who.df_expected = {'RT': exp(), 'PET': exp(), 'CONF': exp(), 'STATE': []}
                who.df_expectedPTE = {'RT': [], 'PET': [], 'CONF': [], 'STATE': []}
        self.sender.bic, self.receiver.bic, amendIsReported = amendCase
        self.setRCP(self.sender, self.receiver)

        with SetDFData(self, rt='Yes if RCP', lifecycle='Yes if RCP'):
            prefix = self.community_prefix
            def adjustIndependentAmt(swdml):
                return SetValue(swdml, "//fpml:collateral/fpml:independentAmount/fpml:paymentDetail/fpml:paymentAmount/fpml:amount", 666777.00)
            pteDeal = CompleteAmendment(self.sender, self.receiver, deal['sender'], path, **self.extArgs({'override': adjustIndependentAmt}, makeId=False))

            # If the original deal was not reported, we send RT NEW AMEND, PET/CONF NEW TRADE
            # If the original deal was reported, we send RT NEW AMEND, PET/CONF NEW AMEND
            # on submission
            # wait for the base deal to have been amended
            self.sender.waitFor({'dealId':deal['dealId'], 'contractState':'Amended', 'newStateStr':'Released'})['dvh']
            skipNots = True if deal['dealId'] != pteDeal['dealId'] else False
            for who in (self.sender, self.receiver):
                if who.reporting:
                    who.df_expected['RT'].extend(['NAM'])
                    if 'A1' in self.sender.baseBIC and 'B1' in self.receiver.baseBIC:
                        who.df_expected['PET'].extend(['NTR'])
                        who.df_expected['CONF'].extend(['NTR'])
                    else:
                        who.df_expected['PET'].extend(['NAM'])
                        who.df_expected['CONF'].extend(['NAM'])

            # In DF, we expect the inital deal to be RT|PET|CONF NEW TRADE reported if eligible.
            # If amended, we expect RT|STATE NEW AMEND at pending.
            for idx, who in enumerate((self.sender, self.receiver)):
                for rt in ('RT','PET','CONF', 'STATE'):
                    self.assertDFReportingState(who, deal['dealId'], who.df_expected[rt], rt, (who.get_bic(case[idx]), who.get_bic(amendCase[idx])), skipNotifications=skipNots)

    @gen_curried_tests(case=cases)
    def testAmendIncrease(self, case):
        """Test amendment (Increase) for all LE combinations and EventID update for positionChange API call. """
        path = '{{sample_trades/valid/swdml/4.9/Equity_Index_Swap/EIS_2004_NADSAQ_2mTenor_6mFreq.xml.swdml.xml}}'

        self.sender.bic, self.receiver.bic, _ = case
        self.setRCP(self.sender, self.receiver)
        xpathEid= '//swml:swEventId[@id="DoddFrank_EventID"]/swml:swEventIdentifier'
        xpathERef = '//swml:swEventIdentifierReference'
        # Note that LE's cannot be changed during a partial termination
        with SetDFData(self, rt='Yes if RCP', pet='Yes if RCP', conf='Yes if RCP', voluntary=True):
            deal = CompleteDirectDeal(self.sender, self.receiver, path, **self.fnArgs())
        deal_swdml = self.sender.DealGetSWDML('4.9', deal['sender'])
        swml = Parse(self.sender.DealGetSWML(swig_pyapi.SWML_4_9, deal['sender']))
        self.assertFalse(HasNode(swml, xpathEid))
        self.assertFalse(HasNode(swml, xpathERef))
        ## these adjusted units match those already in the swml
        pc= GeneratePositionChangeXML(deal_swdml, amendmentType='Increase', numberOfUnits='10000', newNumberOfUnits='777676')
        with SetDFData(self, rt='Yes if RCP', pet='Do Not Report', conf='Do Not Report', lifecycle='Yes if RCP', voluntary=True):
            pteDeal = CompletePositionChange(self.sender, self.receiver, deal['sender'], pc)
            # wait for the base deal to have been amended
            self.sender.waitFor({'dealId':deal['dealId'], 'contractState':'Amended', 'newStateStr':'Released'})['dvh']
            swml = Parse(self.sender.DealGetSWML(swig_pyapi.SWML_4_9, pteDeal['sender']))
            self.assertEqual(GetValue(swml, xpathEid), 'MWMV2')
            self.assertEqual(GetAttribute(swml, xpathERef, 'href'), 'DoddFrank_EventID')
            skipNots = True if deal['dealId'] != pteDeal['dealId'] else False
            for who in (self.sender, self.receiver):
                # In DF, the original deal sends RT|PET|CONF NEW TRADE for the RCP, while
                self.assertDFReportingState(who, deal['dealId'], ['NTR','NIN'] if who.reporting else [], 'RT', skipNotifications=skipNots)
                self.assertDFReportingState(who, deal['dealId'], ['NTR','NIN'] if who.reporting or who.voluntary else [], 'PET', skipNotifications=skipNots)
                self.assertDFReportingState(who, deal['dealId'], ['NTR','NIN'] if who.reporting  or who.voluntary else [], 'CONF', skipNotifications=skipNots)
                self.assertDFReportingState(who, deal['dealId'], [], 'STATE')

    def testErrorCorrectPartialTerminationChangingUSI(self):
        """Test changing USI is disallowed after Partial Termination. MWDEV-34367/34348"""
        path = '{{sample_trades/valid/swdml/4.9/Equity_Index_Swap/EIS_2004_NADSAQ_2mTenor_6mFreq.xml.swdml.xml}}'
        self.sender.bic, self.receiver.bic = 'A_EQRP', 'B_EQRP'
        self.setRCP(self.sender, self.receiver)

        with SetDFData(self,  rt='Yes if RCP', pet='Yes if RCP', conf='Yes if RCP'):
            deal = CompleteDirectDeal(self.sender, self.receiver, path, **self.fnArgs())
        usi = self.usi
        swdml = self.sender.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
        posChange = GeneratePositionChangeXML(swdml, amendmentType='Termination', terminationType='Partial', numberOfUnits='10000', newNumberOfUnits='757676')
        with SetDFData(self, rt='Yes if RCP', pet='Do Not Report', conf='Do Not Report', lifecycle='Yes if RCP'):
            pteDeal = CompletePositionChange(self.sender, self.receiver, deal['sender'], posChange)
            # wait for the base deal to have been amended
            baseDVH = self.sender.waitFor({'dealId':deal['dealId'], 'contractState':'Amended', 'newStateStr':'Released'})['dvh']
            with AssertAPIError(swig_pyapi.SWERR_InvalidDeal):
                CompleteAmendment(self.sender, self.receiver, baseDVH, path, **self.fnArgs(makeId=True))

    def assertEQReportingState(self, who, dealId, sequence, reportType, regime='DF', leFilter=None, skipNots=False):
        """Ensure the DF reported state(s) of a deal matches the expected state(s) for EQ CONF """
        self.assertDFReportingState(who, dealId, sequence, reportType, leFilter, skipNotifications=skipNots, venue=Venue('DF' if reportType != 'CONF' and reportType != 'STATE' else regime, 'CFTC', 'DTCC SDR'))

    def GetReportMapping(self):
        return { 'CNT': 'Confirm New Trade', 'CNA': 'Confirm New Amendment', 'SNE': 'Snapshot New Exit' }

    @gen_curried_tests(deal=deals, opv=opv_cases)
    def testNewDealWithdraw(self, deal, opv):
        """ Test withdraw generates a cancel if the withdrawing party is the RCP """
        path, regime = deal

        self.sender.bic, self.receiver.bic = 'A_EQRP', 'B_EQRP'
        self.setRCP(self.sender, self.receiver)
        with SetDFData(self, rt='Yes if RCP', pet='Yes if RCP', conf='Yes if RCP', opv=opv):
            # A submits as RCP then withdraws
            deal = CompleteDirectDeal(self.sender, self.receiver, path, **self.extArgs({'submitOnly': True}))
            deal['sender'] = self.sender.DealWithdraw(deal['sender'])
            # We expect RT NEW TRADE on the submit followed by RT CANCEL TRADE on withdraw
            self.assertEQReportingState(self.sender, deal['dealId'], ['NTR','CTR'], 'RT')
            # No CONF reports are made since we never got to affirmation
            self.assertEQReportingState(self.sender, deal['dealId'], [], 'CONF', regime)
            # No PET if OPV blank, otherwise early PET and then cancel
            self.assertEQReportingState(self.sender, deal['dealId'], ['NTR','CTR'] if opv != '' else [], 'PET')
            # no STATE
            self.assertEQReportingState(self.sender, deal['dealId'], [], 'STATE')
            # no ODRF message - the CONF should be multi-jurisdition for applicable products
            self.assertBilateralLEReportingState(self.sender, self.receiver, deal['dealId'], [], True, Venue('ODRF', 'Equity', 'DTCC GTR'))

    @gen_curried_tests(deal=deals, opv=opv_cases)
    def testAmendmentWithdraw(self, deal, opv):
        """ Test withdraw of amendment generates a cancel if the withdrawing party is the RCP """

        path, regime = deal
        self.sender.bic, self.receiver.bic = 'A_EQRP', 'B_EQRP'
        self.setRCP(self.sender, self.receiver)
        with SetDFData(self, rt='Yes if RCP', pet='Yes if RCP', conf='Yes if RCP', opv=opv):
            # A submits as RCP then withdraws
            deal = CompleteDirectDeal(self.sender, self.receiver, path, **self.fnArgs())
        swdml = self.sender.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
        with SetDFData(self, rt='Yes if RCP', pet='Do Not Report', conf='Do Not Report', lifecycle='Yes if RCP', opv=opv):
            deal['sender'] = self.sender.SubmitAmendment(deal['sender'], swdml, self.sender.pd, self.receiver, '')
            swml = self.sender.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
            pteDealId = int(GetValue(swml, '//swml:swHeader//swml:tradeId'))
            deal['sender'] = self.sender.DealWithdraw(deal['sender'])
            if deal['dealId'] == pteDealId:
                # We expect RT NEW TRADE on the submit
                # We expect RT NEW AMEND on the amendment followed by RT CANCEL AMEND on withdraw
                self.assertEQReportingState(self.sender, deal['dealId'], ['NTR','NAM','CAM'], 'RT')
                # We expect CONF report on the original submit but not amendment
                self.assertEQReportingState(self.sender, deal['dealId'], ['NTR'], 'CONF', regime)
                # We expect PET from the original submit (additional one if OPV not blank), but on the amendment ...
                # No PET if OPV blank, otherwise early PET and then cancel
                self.assertEQReportingState(self.sender, deal['dealId'], ['NTR','NTR','NAM','CAM'] if opv != '' else ['NTR'], 'PET')
                # no STATE
                self.assertEQReportingState(self.sender, deal['dealId'], [], 'STATE')
                # no ODRF message - the CONF should be multi-jurisdition for applicable products
                self.assertBilateralLEReportingState(self.sender, self.receiver, deal['dealId'], [], True, Venue('ODRF', 'Equity', 'DTCC GTR'))
            else:
                # We expect RT NEW TRADE on the submit
                # We expect RT NEW AMEND on the amendment followed by RT CANCEL AMEND on withdraw
                self.assertEQReportingState(self.sender, deal['dealId'], ['NTR'], 'RT')
                self.assertEQReportingState(self.sender, pteDealId, ['NAM','CAM'], 'RT')
                # We expect CONF report on the original submit but not amendment
                self.assertEQReportingState(self.sender, deal['dealId'], ['NTR'], 'CONF', regime)
                self.assertEQReportingState(self.sender, pteDealId, [], 'CONF', regime)
                # We expect PET from the original submit (additional one if OPV not blank), but on the amendment ...
                # No PET if OPV blank, otherwise early PET and then cancel
                self.assertEQReportingState(self.sender, deal['dealId'], ['NTR','NTR',] if opv != '' else ['NTR'], 'PET')
                self.assertEQReportingState(self.sender, pteDealId, ['NAM','CAM'] if opv != '' else [], 'PET')
                # no STATE
                self.assertEQReportingState(self.sender, deal['dealId'], [], 'STATE')
                self.assertEQReportingState(self.sender, pteDealId, [], 'STATE')
                # no ODRF message - the CONF should be multi-jurisdition for applicable products
                self.assertBilateralLEReportingState(self.sender, self.receiver, deal['dealId'], [], True, Venue('ODRF', 'Equity', 'DTCC GTR'))

    @gen_curried_tests(opv=opv_cases)
    def testIncreaseWithdraw(self, opv):
        """ Test withdraw of increase generates a cancel if the withdrawing party is the RCP """

        self.sender.bic, self.receiver.bic = 'A_EQRP', 'B_EQRP'
        self.setRCP(self.sender, self.receiver)
        with SetDFData(self,  rt='Yes if RCP', pet='Yes if RCP', conf='Yes if RCP', opv=opv):
            # A submits as RCP then withdraws
            path, regime = deals[0]
            deal = CompleteDirectDeal(self.sender, self.receiver, path, **self.fnArgs())
        swdml = self.sender.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
        ## these adjusted units match those already in the swml
        posChange = GeneratePositionChangeXML(swdml, amendmentType='Increase', numberOfUnits='1', newNumberOfUnits='9899')
        with SetDFData(self, rt='Yes if RCP', pet='Do Not Report', conf='Do Not Report', lifecycle='Yes if RCP', opv=opv):
            deal['sender'] = self.sender.SubmitPositionChange(deal['sender'], posChange, self.sender.pd, self.receiver, '')
            swml = self.sender.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
            pteDealId = int(GetValue(swml, '//swml:swHeader//swml:tradeId'))
            dealInfoQuery = Parse(self.sender.QueryDeals(DealInfoQuery(tradeId=pteDealId,EndTradeId=pteDealId)))
            latestDVH = GetValue(dealInfoQuery, '/DealStateInfo/Deal/DealVersionHandle')
            deal['sender'] = self.sender.DealWithdraw(latestDVH)
            if deal['dealId'] == pteDealId:
                # We expect RT NEW TRADE on the submit
                # We expect RT NEW INCREASE on the increase followed by RT CANCEL INCREASE on withdraw
                self.assertEQReportingState(self.sender, deal['dealId'], ['NTR','NIN','CIN'], 'RT')
                # We expect CONF report on the original submit but not increase
                self.assertEQReportingState(self.sender, deal['dealId'], ['NTR'], 'CONF')
                # We expect PET from the original submit (additional one if OPV not blank), but on the increase ...
                # No PET if OPV blank, otherwise early PET and then cancel
                self.assertEQReportingState(self.sender, deal['dealId'], ['NTR','NTR','NIN','CIN'] if opv != '' else ['NTR'], 'PET')
                # no STATE
                self.assertEQReportingState(self.sender, deal['dealId'], [], 'STATE')
            else:
                # We expect RT NEW TRADE on the submit
                # We expect RT NEW INCREASE on the increase followed by RT CANCEL INCREASE on withdraw
                self.assertEQReportingState(self.sender, deal['dealId'], ['NTR'], 'RT')
                self.assertEQReportingState(self.sender, pteDealId, ['NIN','CIN'], 'RT')
                # We expect CONF report on the original submit but not increase
                self.assertEQReportingState(self.sender, deal['dealId'], ['NTR'], 'CONF')
                self.assertEQReportingState(self.sender, pteDealId, [], 'CONF')
                # We expect PET from the original submit (additional one if OPV not blank), but on the increase ...
                # No PET if OPV blank, otherwise early PET and then cancel
                self.assertEQReportingState(self.sender, deal['dealId'], ['NTR','NTR'] if opv != '' else ['NTR'], 'PET')
                self.assertEQReportingState(self.sender, pteDealId, ['NIN','CIN'] if opv != '' else [], 'PET')
                # no STATE
                self.assertEQReportingState(self.sender, deal['dealId'], [], 'STATE')
                self.assertEQReportingState(self.sender, pteDealId, [], 'STATE')

    @gen_curried_tests(opv=opv_cases)
    def testIncreaseAmendmentWithdraw(self, opv):
        """ Test withdraw of increase amendment generates a cancel if the withdrawing party is the RCP """

        self.sender.bic, self.receiver.bic = 'A_EQRP', 'B_EQRP'
        self.setRCP(self.sender, self.receiver)
        with SetDFData(self, rt='Yes if RCP', pet='Yes if RCP', conf='Yes if RCP', opv=opv):
            # A submits as RCP then withdraws
            path, regime = deals[0]
            deal = CompleteDirectDeal(self.sender, self.receiver, path, **self.fnArgs())
        swdml = self.sender.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
        ## these adjusted units match those already in the swml
        posChange = GeneratePositionChangeXML(swdml, amendmentType='Increase', numberOfUnits='2', newNumberOfUnits='9900')
        with SetDFData(self, rt='Yes if RCP', pet='Do Not Report', conf='Do Not Report', lifecycle='Yes if RCP', opv=opv):
            pteDeal1 = CompletePositionChange(self.sender, self.receiver, deal['sender'], posChange)
            # wait for base deal to be updated (if equity swap matching on, PTE child is created)
            dvh = self.sender.waitFor({'dealId':deal['dealId'], 'contractState':'Amended', 'newStateStr':'Released'})['dvh']
            swml = Parse(self.sender.DealGetSWML(swig_pyapi.SWML_4_9, dvh))
            pcHistoryCount = EvalXPath(swml, 'count(//swml:swEquitySwapDetails/swml:swPositionChangeHistory)')
            pcEntry = None if pcHistoryCount == 0 else 1
            posChange = GeneratePositionChangeXML(swdml, amendmentType='IncreaseAmendment', numberOfUnits='3', newNumberOfUnits='9901', posChangeEntry=pcEntry)
            deal['sender'] = self.sender.SubmitPositionChange(deal['sender'], posChange, self.sender.pd, self.receiver, '')
            swml = self.sender.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
            pte2DealId = int(GetValue(swml, '//swml:swHeader//swml:tradeId'))
            dealInfoQuery = Parse(self.sender.QueryDeals(DealInfoQuery(tradeId=pte2DealId,EndTradeId=pte2DealId)))
            latestDVH = GetValue(dealInfoQuery, '/DealStateInfo/Deal/DealVersionHandle')
            deal['sender'] = self.sender.DealWithdraw(latestDVH)
            if deal['dealId'] == pteDeal1['dealId']:
                # We expect RT NEW TRADE on the submit
                # We expect RT NEW INCREASE on the increase followed RT NEW INCREASE on the increase amendment
                # followed by RT CANCEL INCREASE on withdraw
                self.assertEQReportingState(self.sender, deal['dealId'], ['NTR','NIN','NIN','CIN'], 'RT')
                # We expect CONF report on the original submit and increase but not increase amendment
                self.assertEQReportingState(self.sender, deal['dealId'], ['NTR', 'NIN'], 'CONF')
                # We expect PET from the original submit/increase (additional one if OPV not blank), but on the increase amendment...
                # No PET if OPV blank, otherwise early PET and then cancel
                self.assertEQReportingState(self.sender, deal['dealId'], ['NTR','NTR','NIN','NIN'] if opv != '' else ['NTR','NIN'], 'PET')
                # position change amendments are now STATE
                self.assertEQReportingState(self.sender, deal['dealId'], ['NTR', 'CTR'], 'STATE')
            else:
                # We expect RT NEW TRADE on the submit
                # We expect RT NEW INCREASE on the increase followed RT NEW INCREASE on the increase amendment
                # followed by RT CANCEL INCREASE on withdraw
                self.assertEQReportingState(self.sender, deal['dealId'], ['NTR','NIN'], 'RT', skipNots=True)
                self.assertEQReportingState(self.sender, pte2DealId, ['NIN','CIN'], 'RT')
                # We expect CONF report on the original submit and increase but not increase amendment
                self.assertEQReportingState(self.sender, deal['dealId'], ['NTR','NIN'], 'CONF', skipNots=True)
                self.assertEQReportingState(self.sender, pteDeal1['dealId'], [], 'CONF')
                self.assertEQReportingState(self.sender, pte2DealId, [], 'CONF')
                # We expect PET from the original submit/increase (additional one if OPV not blank), but on the increase amendment...
                # No PET if OPV blank, otherwise early PET and then cancel
                self.assertEQReportingState(self.sender, deal['dealId'], ['NTR','NTR','NIN','NIN'] if opv != '' else ['NTR','NIN'], 'PET', skipNots=True)
                self.assertEQReportingState(self.sender, pteDeal1['dealId'], [], 'PET')
                self.assertEQReportingState(self.sender, pte2DealId, [], 'PET')
                # position change amendments are now STATE
                self.assertEQReportingState(self.sender, deal['dealId'], [], 'STATE')
                self.assertEQReportingState(self.sender, pteDeal1['dealId'], [], 'STATE')
                self.assertEQReportingState(self.sender, pte2DealId, ['NTR', 'CTR'], 'STATE')

    @gen_curried_tests(deal=deals, opv=opv_cases)
    def testExit(self, deal, opv):
        """ Test exit - ensure combined DF ODRF Exit message for applicable products """
        path, regime = deal

        self.sender.bic, self.receiver.bic = 'A_EQRP', 'B_EQRP'
        self.setRCP(self.sender, self.receiver)
        with SetDFData(self, rt='Yes if RCP', opv=opv):
            # A submits as RCP then withdraws
            self.sender.pd.swDFReporting.swReportPET = 'Yes if RCP'
            self.sender.pd.swDFReporting.swReportCONF = 'Yes if RCP'
            self.sender.pd.swDFReporting.swReportLIFECYCLE = 'Do Not Report'
            self.sender.pd.swPriceFormingEvent = True
            deal = CompleteDirectDeal(self.sender, self.receiver, path, **self.fnArgs())
            self.sender.pd.swDFReporting.swReportPET = 'Do Not Report'
            self.sender.pd.swDFReporting.swReportCONF = 'Do Not Report'
            self.sender.pd.swDFReporting.swReportLIFECYCLE = 'Yes if RCP'
            self.sender.pd.swPriceFormingEvent = False
            pteDeal = CompleteExit(self.sender, self.receiver, deal['sender'], 'noreason', **self.fnArgs())
            if deal['dealId'] == pteDeal['dealId']:
                # We expect RT|PET|CONF NEW TRADE on the submit
                # We expect no further RT messages, but a STATE for the Exit
                for rt, expected in (('RT', ['NTR']), ('PET', ['NTR','NTR'] if opv != '' else ['NTR']), ('CONF', ['NTR']), ('STATE', ['NEX'])):
                    self.assertEQReportingState(self.sender, deal['dealId'], expected, rt, regime)
                # no ODRF message - the STATE should be multi-jurisdition for applicable products
                self.assertBilateralLEReportingState(self.sender, self.receiver, deal['dealId'], [], True, Venue('ODRF', 'Equity', 'DTCC GTR'))
            else:
                # wait for base deal to be updated
                self.sender.waitFor({'dealId':deal['dealId'], 'contractState':'Exit', 'newStateStr':'Released'})['dvh']
                # We expect RT|PET|CONF NEW TRADE on the submit
                # We expect no further RT messages, but a STATE for the Exit
                for rt, expected in (('RT', ['NTR']), ('PET', ['NTR','NTR'] if opv != '' else ['NTR']), ('CONF', ['NTR']), ('STATE', ['NEX'])):
                    self.assertEQReportingState(self.sender, deal['dealId'], expected, rt, regime, skipNots=True)
                for rt, expected in (('RT', []), ('PET', []), ('CONF', []), ('STATE', [])):
                    self.assertEQReportingState(self.sender, pteDeal['dealId'], expected, rt, regime)
                # no ODRF message - the STATE should be multi-jurisdition for applicable products
                self.assertBilateralLEReportingState(self.sender, self.receiver, deal['dealId'], [], True, Venue('ODRF', 'Equity', 'DTCC GTR'))

    @gen_curried_tests(deal=deals, opv=opv_cases)
    def testExitWithdraw(self, deal, opv):
        """ Test withdraw of exit - no RT messages for Exit or withdraw """
        path, regime = deal

        self.sender.bic, self.receiver.bic = 'A_EQRP', 'B_EQRP'
        self.setRCP(self.sender, self.receiver)
        with SetDFData(self, rt='Yes if RCP', opv=opv):
            # A submits as RCP then withdraws
            self.sender.pd.swDFReporting.swReportPET = 'Yes if RCP'
            self.sender.pd.swDFReporting.swReportCONF = 'Yes if RCP'
            self.sender.pd.swDFReporting.swReportLIFECYCLE = 'Do Not Report'
            self.sender.pd.swPriceFormingEvent = True
            deal = CompleteDirectDeal(self.sender, self.receiver, path, **self.fnArgs())
            swdml = self.sender.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
            self.sender.pd.swDFReporting.swReportPET = 'Do Not Report'
            self.sender.pd.swDFReporting.swReportCONF = 'Do Not Report'
            self.sender.pd.swDFReporting.swReportLIFECYCLE = 'Yes if RCP'
            self.sender.pd.swPriceFormingEvent = False
            deal['sender'] = self.sender.SubmitPostTradeEvent(deal['sender'], Exit(swExitReason='Stage Left'), self.sender.pd, self.receiver, "")
            deal['sender'] = self.sender.DealWithdraw(deal['sender'])
            # We expect RT NEW TRADE on the submit
            # We expect no further RT messages, either on the Exit or the withdraw
            self.assertEQReportingState(self.sender, deal['dealId'], ['NTR'], 'RT')
            # We expect CONF report on the original submit but not exit
            self.assertEQReportingState(self.sender, deal['dealId'], ['NTR'], 'CONF', regime)
            # We expect PET from the original submit (additional one if OPV not blank), but nothing on the exit
            self.assertEQReportingState(self.sender, deal['dealId'], ['NTR','NTR'] if opv != '' else ['NTR'], 'PET')
            # no STATE as we withdrew the Exit
            self.assertEQReportingState(self.sender, deal['dealId'], [], 'STATE')

    @gen_curried_tests(deal=deals, opv=opv_cases)
    def testCancelWithdraw(self, deal, opv):
        """ Test withdraw of cancel - no RT messages for Cancel or withdraw """
        path, regime = deal

        self.sender.bic, self.receiver.bic = 'A_EQRP', 'B_EQRP'
        self.setRCP(self.sender, self.receiver)
        self.sender.reportingESMA, self.sender.reportingJFSA = False, False
        self.receiver.reportingESMA, self.receiver.reportingJFSA = False, False
        with SetDFData(self, rt='Yes if RCP', opv=opv):
            # A submits as RCP then withdraws
            self.sender.pd.swDFReporting.swReportPET = 'Yes if RCP'
            self.sender.pd.swDFReporting.swReportCONF = 'Yes if RCP'
            self.sender.pd.swDFReporting.swReportLIFECYCLE = 'Do Not Report'
            self.sender.pd.swPriceFormingEvent = True
            deal = CompleteDirectDeal(self.sender, self.receiver, path, **self.fnArgs())
            swdml = self.sender.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
            self.sender.pd.swDFReporting.swReportPET = 'Do Not Report'
            self.sender.pd.swDFReporting.swReportCONF = 'Do Not Report'
            self.sender.pd.swDFReporting.swReportLIFECYCLE = 'Yes if RCP'
            self.sender.pd.swPriceFormingEvent = False
            deal['sender'] = self.sender.SubmitPostTradeEvent(deal['sender'], cancellation(), self.sender.pd, self.receiver, "")
            deal['sender'] = self.sender.DealWithdraw(deal['sender'])
            # We expect RT NEW TRADE on the submit
            # We expect no further RT messages, either on the Cancel or the withdraw
            self.assertEQReportingState(self.sender, deal['dealId'], ['NTR'], 'RT')
            # We expect CONF report on the original submit but not cancel
            self.assertEQReportingState(self.sender, deal['dealId'], ['NTR'], 'CONF', regime)
            # We expect PET from the original submit (additional one if OPV not blank), but nothing on the cancel
            self.assertEQReportingState(self.sender, deal['dealId'], ['NTR','NTR'] if opv != '' else ['NTR'], 'PET')
            # no STATE as we withdrew the Cancel
            self.assertEQReportingState(self.sender, deal['dealId'], [], 'STATE')

    def testEventIdGeneration(self):
        """Test Event Id is generated correctly for both sides when not provided on an amendment"""
        self.sender.bic, self.receiver.bic = 'A_EQRP', 'B_EQRP'
        self.setRCP(self.sender, self.receiver)

        xpathEid= '//swml:swEventId[@id="DoddFrank_EventID"]/swml:swEventIdentifier'
        xpathERef = '//swml:swEventIdentifierReference'
        with SetDFData(self, rt='Yes if RCP'):
            path, regime = deals[0]
            deal = CompleteDirectDeal(self.sender, self.receiver, path, **self.fnArgs())
            swml = Parse(self.sender.DealGetSWML(swig_pyapi.SWML_4_9, deal['sender']))
            self.assertFalse(HasNode(swml, xpathEid))
            self.assertFalse(HasNode(swml, xpathERef))

            # https://msjira.markitserv.com/browse/MWDEV-38180
            # make sure we test on the base trade so we verify the event id has been written back
            pteDeal = CompleteAmendment(self.sender, self.receiver, deal['sender'], path)
            # wait for base deal to be updated
            senderDVH = self.sender.waitFor({'dealId':deal['dealId'], 'contractState':'Amended', 'newStateStr':'Released'})['dvh']
            receiverDVH = self.receiver.waitFor({'dealId':deal['dealId'], 'contractState':'Amended', 'newStateStr':'Released'})['dvh']
            sendersSwml = Parse(self.sender.DealGetSWML(swig_pyapi.SWML_4_9, senderDVH))
            receiversSwml = Parse(self.receiver.DealGetSWML(swig_pyapi.SWML_4_9, receiverDVH))
            self.assertEqual(GetValue(sendersSwml, xpathEid), 'MWMV2')
            self.assertEqual(GetValue(receiversSwml, xpathEid), 'MWMV2')
            self.assertEqual(GetAttribute(sendersSwml, xpathERef, 'href'), 'DoddFrank_EventID')
            self.assertEqual(GetAttribute(receiversSwml, xpathERef, 'href'), 'DoddFrank_EventID')
            # get and validate the swdml
            swdml = Parse(self.sender.DealGetSWDML(swig_pyapi.SWDML_4_9, deal['sender']))

            # test uniamend cancels old Event ID
            senderDVH = self.sender.DealUpdate(senderDVH, SinkUpdate(swPrivateData(swDFReporting(swEventIdentifier='NEWEVENTID'))))
            self.assertDFReportingState(self.sender, deal['dealId'], ['NTR','NAM','CAM','NAM'], 'RT', skipNotifications=True)
            sendersSwml = Parse(self.sender.DealGetSWML(swig_pyapi.SWML_4_9, senderDVH))
            self.assertEqual(GetValue(sendersSwml, xpathEid), 'NEWEVENTID')

    def omitUSIFn(self, who, dvh, swdml):
        """ omit the USI tags reporting counterparty on affirm """
        if who.reporting:
            swdml = RemoveNode(swdml, '//swml:SWDML/swml:swTradeEventReportingDetails/swml:swReportingRegimeInformation[swml:swJurisdiction="DoddFrank"]/swml:swUniqueTransactionId')
        return swdml

    @gen_curried_tests(deal=deals)
    def testNegotiateUSIRCPOmit(self, deal):
        """ Test reports are sent correctly when RCP affirms with USI tags omitted """
        path, regime = deal

        self.sender.bic, self.receiver.bic = 'A_EQRP', 'B_EQRP'
        self.setRCP(self.sender, self.receiver)

        with SetDFData(self, rt='Yes if RCP', pet='Yes if RCP', conf='Yes if RCP'):
            # B submits with A as RCP
            self.DFINFO.swReportingRegimeInformation.swReportingCounterpartyReference={'href': 'partyB'}
            amendArgs = self.extArgs({'affirmWithSwdml':self.omitUSIFn, 'swdmlVersion':swig_pyapi.SWML_4_9})
            deal = CompleteDirectDeal(self.receiver, self.sender, path, **amendArgs)
            # We expect RT|PET NEW TRADE the initial USI values, no cancel as RCP agrees
            self.assertEQReportingState(self.sender, deal['dealId'], ['NTR'], 'RT')
            self.assertEQReportingState(self.sender, deal['dealId'], ['NTR'], 'PET')
            # We expect CONF NEW TRADE at done
            self.assertEQReportingState(self.sender, deal['dealId'], ['NTR'], 'CONF', regime)

    def blankUSIFn(self, who, dvh, swdml):
        """ blank the USI tags reporting counterparty on affirm """
        if who.reporting:
            swdml = SetValue(swdml, '//swml:SWDML/swml:swTradeEventReportingDetails/swml:swReportingRegimeInformation[swml:swJurisdiction="DoddFrank"]/swml:swUniqueTransactionId/swml:swIssuer', '')
            swdml = SetValue(swdml, '//swml:SWDML/swml:swTradeEventReportingDetails/swml:swReportingRegimeInformation[swml:swJurisdiction="DoddFrank"]/swml:swUniqueTransactionId/swml:swTradeId', '')
        return swdml

    @gen_curried_tests(deal=deals)
    def testNegotiateUSIRCPBlank(self, deal):
        """ Test RCP cannot blank USI fields """
        path, regime = deal

        self.sender.bic, self.receiver.bic = 'A_EQRP', 'B_EQRP'
        self.setRCP(self.sender, self.receiver)

        with SetDFData(self, every='Yes if RCP'):
            # B submits with A as RCP
            self.DFINFO.swReportingRegimeInformation.swReportingCounterpartyReference={'href': 'partyB'}
            amendArgs = self.extArgs({'affirmWithSwdml':self.blankUSIFn, 'swdmlVersion':swig_pyapi.SWML_4_9})
            # blank USI fields means intent to blank, so we fail because they are mandatory for RCP
            with AssertAPIError(swig_pyapi.SWERR_InvalidDeal):
                CompleteDirectDeal(self.receiver, self.sender, path, **amendArgs)

    @gen_curried_tests(deal=deals, changeContext=[False, True])
    def testNegotiateUSIPull(self, deal, changeContext):
        """ Test reports are sent/cancelled correctly when the USI/USI Namespace change after pull """
        path, regime = deal

        self.sender.bic, self.receiver.bic = 'A_EQRP', 'B_EQRP'
        self.setRCP(self.sender, self.receiver)

        with SetDFData(self, rt='Yes if RCP', pet='Yes if RCP', conf='Yes if RCP', opv='Electronic'):
            # A submits as RCP with OPV set
            deal = CompleteDirectDeal(self.sender, self.receiver, path, **self.extArgs({'swdmlVersion':swig_pyapi.SWML_4_9, 'submitOnly':True}))
            # A pulls
            deal['sender'] = self.sender.DealPull(deal['sender'])
            # Either the USI or USI context is changed and A Affirms again
            swdml = self.sender.DealGetSWDML(swig_pyapi.SWML_4_9, deal['sender'])
            swdml = self.changeUSIFn(self.sender, deal['sender'], swdml, changeContext)
            deal['sender'] = self.sender.DealAffirm(deal['sender'], swdml, self.sender.pd, '')
            # Deal is taken to released
            deal = CompleteSubmittedDeal(self.sender, self.receiver, deal['sender'])
            # We expect RT|PET NEW TRADE and RT|PET CANCEL TRADE for the initial USI values,
            # then another RT|PET NEW TRADE for the new USI values on submit, and PET NEW TRADE
            self.assertEQReportingState(self.sender, deal['dealId'], ['NTR','CTR','NTR'], 'RT')
            self.assertEQReportingState(self.sender, deal['dealId'], ['NTR','CTR','NTR','NTR'], 'PET')
            # We expect CONF NEW TRADE at done
            self.assertEQReportingState(self.sender, deal['dealId'], ['NTR'], 'CONF', regime)

    def updateUniUsi(self, who, dvh, **kwargs):
        if who.reporting:
            dvh = who.DealUpdate(dvh, SinkUpdate(swPrivateData(swDFReporting(swUSI=self._generateUSI()))))
        return dvh

    def updateNonRCPUniUsi(self, who, dvh, **kwargs):
        return who.DealUpdate(dvh, SinkUpdate(swPrivateData(swDFReporting(swUSI=self._generateUSI()))))

    @gen_curried_tests(deal=deals)
    def testUnilateralUSI(self, deal):
        """ Test reports are sent/cancelled correctly when the USI/USI Namespace change via unilateral USI """
        path, regime = deal

        self.sender.bic, self.receiver.bic = 'A_EQRP', 'B_EQRP'
        self.setRCP(self.sender, self.receiver)

        with SetDFData(self, rt='Yes if RCP', pet='Yes if RCP', conf='Yes if RCP'):
            # A submits as RCP
            # A uniamends changing the unilateral USI submission
            # Deal is taken to released
            deal = CompleteDirectDeal(self.sender, self.receiver, path, **self.extArgs({'afterSubmit': self.updateUniUsi}))

            # We expect: (behaviour altered for MWDEV-32088)
            # RT|NEW TRADE for the initial RCP submission
            # RT|CANCEL TRADE for the change of USI (on the old USI for the uniamend)
            # RT|NEW TRADE for new USI values
            self.assertEQReportingState(self.sender, deal['dealId'], ['NTR','CTR','NTR'], 'RT')
            # We expect PET & CONF NEW TRADE at done for the RCP on the final affirm
            self.assertEQReportingState(self.sender, deal['dealId'], ['NTR'], 'PET')
            self.assertEQReportingState(self.sender, deal['dealId'], ['NTR'], 'CONF', regime)
            # We expect no reports from non-RCP
            self.assertEQReportingState(self.receiver, deal['dealId'], [], 'RT')
            self.assertEQReportingState(self.receiver, deal['dealId'], [], 'PET')
            self.assertEQReportingState(self.receiver, deal['dealId'], [], 'CONF', regime)
            # Uni USI cannot be updated post Done
            with AssertAPIError(swig_pyapi.SWERR_InvalidDeal):
                self.updateUniUsi(self.sender, deal['sender'])

    def testNonRCPNoUSIUpdate(self):
        """ MWDEV-32734 Non-RCP cant uni-update the USI """
        self.sender.bic, self.receiver.bic = 'A_EQRP', 'B_EQRP'
        self.setRCP(self.sender, self.receiver)

        with SetDFData(self, rt='Yes if RCP', pet='Yes if RCP', conf='Yes if RCP'):
            with AssertAPIError(swig_pyapi.SWERR_InvalidDeal):
                args = self.extArgs({'beforeAffirm': self.updateNonRCPUniUsi})
                CompleteDirectDeal(self.sender, self.receiver, deals[0][0], **args)

    # MWDEV-32678
    @gen_curried_tests(deal=deals)
    def testUnilateralUSIReverse(self, deal):
        """ Test reports are sent correctly when the USI/USI Namespace change via unilateral USI when non-RCP submits """
        path, regime = deal

        self.sender.bic, self.receiver.bic = 'A1', 'B_EQRP'
        self.setRCP(self.sender, self.receiver)

        with SetDFData(self, rt='Yes if RCP', pet='Yes if RCP', conf='Yes if RCP'):
            # A submits as Non-RCP
            # B Picks Up then uniamends changing the unilateral USI
            # Deal is taken to released
            deal = CompleteDirectDeal(self.sender, self.receiver, path, **self.extArgs({'swdmlVersion':swig_pyapi.SWML_4_9, 'afterPickup': self.updateUniUsi, 'affirmWithSwdml':self.omitUSIFn}))

            # We expect: (behaviour altered for MWDEV-32088 and MWDEV-32678)
            # Nothing for the initial Non-RCP submission
            # Nothing for the RCP pickup
            # RT|NEW TRADE with new USI values on RCP Uniamend and on Affirm
            self.assertEQReportingState(self.receiver, deal['dealId'], ['NTR','NTR'], 'RT')
            # We expect PET & CONF NEW TRADE at done for the RCP on the final affirm
            self.assertEQReportingState(self.receiver, deal['dealId'], ['NTR'], 'PET')
            self.assertEQReportingState(self.receiver, deal['dealId'], ['NTR'], 'CONF')
            # We expect no reports from non-RCP
            self.assertEQReportingState(self.sender, deal['dealId'], [], 'RT')
            self.assertEQReportingState(self.sender, deal['dealId'], [], 'PET')
            self.assertEQReportingState(self.sender, deal['dealId'], [], 'CONF')

    def mungeFn(self, who, dvh, swdml):
        """ Change the ecomonics on affirm by changing the settlement date offset """
        productType = GetValue(swdml, 'swProductType')
        settlementDatePath = {'Equity Index Swap': '//swml:returnLeg//swml:paymentDates/swml:paymentDateFinal/',
                              'Index Variance Swap': '//swml:equityAmount/swml:cashSettlementPaymentDate/',
                              'Index Dividend Swap': '//swml:dividendPeriod/swml:paymentDate/',
                              'Equity Index Option': '//swml:equityExercise/swml:settlementDate/'}

        return SetValue(swdml, settlementDatePath[productType] + 'swml:relativeDate/swml:periodMultiplier', 5)

    @gen_curried_tests(deal=deals)
    def testUnilateralUSIPostAffirmWithChanges(self, deal):
        """ Test reports are sent correctly when the USI/USI Namespace change via unilateral USI after the RCP affirms with changes when non-RCP submits """
        path, regime = deal

        self.sender.bic, self.receiver.bic = 'A1', 'B_EQRP'
        self.setRCP(self.sender, self.receiver)

        with SetDFData(self, rt='Yes if RCP', pet='Yes if RCP', conf='Yes if RCP'):
            # A submits as Non-RCP
            # B Picks Up then uniamends changing the unilateral USI
            # B Affirms with changes
            # B Uniamends USI again
            # Deal is taken to released
            deal = CompleteDirectDeal(self.sender, self.receiver, path, **self.extArgs({'swdmlVersion':swig_pyapi.SWML_4_9, 'afterPickup': self.updateUniUsi, 'affirmWithSwdml': lambda who, dvh, swdml: self.omitUSIFn(who, dvh, self.mungeFn(who, dvh, swdml)),'afterAffirm': self.updateUniUsi}))

            # We expect: (behaviour altered for MWDEV-32088 and MWDEV-32678)
            # Nothing for the initial Non-RCP submission
            # Nothing for the RCP pickup
            # RT|NEW TRADE with new USI values on RCP Uniamend & affirm
            # RT|CANCEL+NEW TRADE with new USI values uniamend post RCP affirm
            self.assertEQReportingState(self.receiver, deal['dealId'], ['NTR','NTR','CTR','NTR'], 'RT')
            # We expect PET & CONF NEW TRADE at done for the RCP on the final affirm
            self.assertEQReportingState(self.receiver, deal['dealId'], ['NTR'], 'PET')
            self.assertEQReportingState(self.receiver, deal['dealId'], ['NTR'], 'CONF')
            # We expect no reports from non-RCP
            self.assertEQReportingState(self.sender, deal['dealId'], [], 'RT')
            self.assertEQReportingState(self.sender, deal['dealId'], [], 'PET')
            self.assertEQReportingState(self.sender, deal['dealId'], [], 'CONF')

    def changeRCPFn(self, who, dvh, swdml):
        """ Change the reporting counterparty on affirm """
        if who == self.receiver:
            swdml = Parse(swdml)
            party = GetNode(swdml, '//swml:swReportingCounterpartyReference')
            party.set('href', {
                'partyB' : 'partyA',
                '#partyB' : '#partyA',
                'partyA' : 'partyB',
                '#partyA' : '#partyB'
                }[party.get('href')])
        return swdml

    # MWDEV-32178
    @gen_curried_tests(deal=deals)
    def testUnilateralUSIFlipRCP(self, deal):
        """ Test reports are sent/cancelled correctly when the USI/USI Namespace change via unilateral USI when arguing RCP """
        path, regime = deal

        self.sender.bic, self.receiver.bic = 'A_EQRP', 'B_EQRP'
        self.setRCP(self.sender, self.receiver)

        with SetDFData(self, rt='Yes if RCP', pet='Yes if RCP', conf='Yes if RCP'):
            # Enable reports for B when RCP
            self.receiver.pd.swPriceFormingEvent = True
            for rt in ('RT', 'PET', 'CONF'):
                setattr(self.receiver.pd.swDFReporting, 'swReport'+rt, 'Yes if RCP')

            def dealsinkUpdateUSI(who, dvh, swdml, **kwargs):
                if who == self.receiver:
                    uniUSI = SinkUpdate(swPrivateData(swDFReporting(swUSI=self._generateUSI(), swRegulatoryReportable=True)))
                    return self.receiver1.DealUpdate(dvh, uniUSI)
                return dvh

            amendArgs = self.extArgs({'affirmWithSwdml':self.changeRCPFn, 'afterAffirm':dealsinkUpdateUSI, 'swdmlVersion':swig_pyapi.SWML_4_9})

            # A submits as RCP, B picks up, Affirms making themselves RCP
            # B's dealsink then uniamends changing the USI
            deal = CompleteDirectDeal(self.sender, self.receiver, path, **amendArgs)

            # We expect: (behaviour altered for MWDEV-32088)
            # RT|NEW TRADE for the initial RCP submission (sender)
            # RT|CANCEL TRADE for the initial RCP when the RCP is swapped (sender)
            # RT|NEW TRADE for new RCP on the initial USI values (receiver)
            # RT|CANCEL TRADE on the initial USI when USI is changed (receiver)
            # RT|NEW TRADE for the new USI values (receiver)
            # PET|NEW TRADE with the new USI values on submit (receiver)
            self.assertEQReportingState(self.sender, deal['dealId'], ['NTR','CTR'], 'RT')
            # We expect no PET or CONF for the original RCP
            self.assertEQReportingState(self.sender, deal['dealId'], [], 'PET')
            self.assertEQReportingState(self.sender, deal['dealId'], [], 'CONF', regime)
            self.assertEQReportingState(self.receiver, deal['dealId'], ['NTR','CTR','NTR','NTR'], 'RT')
            # We expect PET & CONF NEW TRADE at done for the RCP on the final affirm
            self.assertEQReportingState(self.receiver, deal['dealId'], ['NTR','CTR'], 'PET')
            self.assertEQReportingState(self.receiver, deal['dealId'], ['NTR','CTR'] if regime == 'DF' else ['NTR'], 'CONF', regime)

    @gen_curried_tests(deal=deals)
    def testExitNoUSIModify(self, deal):
        """Test that you can't update the USI on an Exit """
        path, regime = deal

        self.sender.bic, self.receiver.bic = 'A_EQRP', 'B_EQRP'
        self.setRCP(self.sender, self.receiver)

        with SetDFData(self, rt='Yes if RCP', pfe=False):
            deal = CompleteDirectDeal(self.sender, self.receiver, path, **self.fnArgs())
            self.sender.pd = PrivateData(swDFReporting(swUSINamespace='103ABCDEFG', swUSI=self._generateUSI()))
            with AssertAPIError(swig_pyapi.SWERR_InvalidDeal):
                CompleteExit(self.sender, self.receiver, deal['sender'], 'USI Test', **self.fnArgs())

    @gen_curried_tests(deal=deals, changeEconomics=[True, False])
    def testAmendmentErrorCorrection(self, deal, changeEconomics):
        """ Test error correction of the USI """
        path, regime = deal

        self.sender.bic, self.receiver.bic = 'A_EQRP', 'B_EQRP'
        self.setRCP(self.sender, self.receiver)
        self.sender.reportingESMA, self.sender.reportingJFSA = False, False
        self.receiver.reportingESMA, self.receiver.reportingJFSA = False, False
        with SetDFData(self, rt='Yes if RCP', pet='Yes if RCP', conf='Yes if RCP'):
            # A submits direct deal
            deal = CompleteDirectDeal(self.sender, self.receiver, path, **self.fnArgs())
        swdml = self.sender.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
        # always change the USI - USI change alone is an error correction
        swdml = self.changeUSIFn(self.sender, deal['sender'], swdml, True)
        with SetDFData(self, rt='Yes if RCP', pet='Do Not Report', conf='Do Not Report', lifecycle='Yes if RCP'):
            # if changeEconomics then also change economic data - this should fail as can't change USI and other economics
            # FIXME
            # for some reason, under MWDEV-15509, Option Settlement Date
            # was 'Forced', which means it gets set even though read-only ... so exclude EIO from this test as it does not assert
            if changeEconomics and GetValue(swdml, 'swProductType') != 'Equity Index Option':
                swdml = self.mungeFn(self.sender, deal['sender'], swdml)
                with AssertAPIError(swig_pyapi.SWERR_InvalidDeal):
                    CompleteAmendment(self.sender, self.receiver, deal['sender'], swdml)
            elif not changeEconomics:
                pteDeal = CompleteAmendment(self.sender, self.receiver, deal['sender'], swdml)
                if deal['dealId'] == pteDeal['dealId']:
                    swml = self.sender.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, pteDeal['sender'])
                    # swml should have amendment type as ErrorCorrection
                    self.assertEqual(GetValue(swml, '//swml:swAmendmentType'), 'ErrorCorrection')
                    # We expect RT/PET/CONF NEW TRADE on the submit
                    # We expect RT/PET/CONF NEW Cancel on the Error Correction
                    # We expect RT/PET/CONF NEW TRADE on the Error Correction (with new USI)
                    self.assertEQReportingState(self.sender, deal['dealId'], ['NTR','CTR','NTR'], 'RT')
                    self.assertEQReportingState(self.sender, deal['dealId'], ['NTR','CTR','NTR'], 'PET')
                    self.assertEQReportingState(self.sender, deal['dealId'], ['NTR','CTR','NTR'], 'CONF', regime)
                    # no STATE
                    self.assertEQReportingState(self.sender, deal['dealId'], [], 'STATE')
                    # no ODRF message - the CONF should be multi-jurisdition for applicable products
                    self.assertBilateralLEReportingState(self.sender, self.receiver, deal['dealId'], [], True, Venue('ODRF', 'Equity', 'DTCC GTR'))
                else:
                    # wait for base deal to be updated
                    baseDVH = self.sender.waitFor({'dealId':deal['dealId'], 'contractState':'Amended', 'newStateStr':'Released'})['dvh']
                    swml = self.sender.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, baseDVH)
                    # swml should have amendment type as ErrorCorrection
                    self.assertEqual(GetValue(swml, '//swml:swAmendmentType'), 'ErrorCorrection')
                    # We expect RT/PET/CONF NEW TRADE on the submit
                    # We expect RT/PET/CONF NEW Cancel on the Error Correction
                    # We expect RT/PET/CONF NEW TRADE on the Error Correction (with new USI)
                    self.assertEQReportingState(self.sender, deal['dealId'], ['NTR','CTR','NTR'], 'RT', skipNots=True)
                    # self.assertEQReportingState(self.sender, pteDeal['dealId'], ['NTR'], 'RT')
                    self.assertEQReportingState(self.sender, deal['dealId'], ['NTR','CTR','NTR'], 'PET', skipNots=True)
                    self.assertEQReportingState(self.sender, pteDeal['dealId'], [], 'PET')
                    self.assertEQReportingState(self.sender, deal['dealId'], ['NTR','CTR','NTR'], 'CONF', regime, skipNots=True)
                    self.assertEQReportingState(self.sender, pteDeal['dealId'], [], 'CONF', regime)
                    # no STATE
                    self.assertEQReportingState(self.sender, deal['dealId'], [], 'STATE')
                    # no ODRF message - the CONF should be multi-jurisdition for applicable products
                    self.assertBilateralLEReportingState(self.sender, self.receiver, deal['dealId'], [], True, Venue('ODRF', 'Equity', 'DTCC GTR'))

    def testErrorCorrectAmendmentChangingUSI(self):
        # MWDEV-34367
        path = '{{sample_trades/valid/swdml/4.9/Equity_Index_Swap/EIS_2004_NADSAQ_2mTenor_6mFreq.xml.swdml.xml}}'
        self.sender.bic, self.receiver.bic = 'A_EQRP', 'B_EQRP'
        self.setRCP(self.sender, self.receiver)

        with SetDFData(self,  rt='Yes if RCP', pet='Yes if RCP', conf='Yes if RCP'):
            deal = CompleteDirectDeal(self.sender, self.receiver, path, **self.fnArgs())
        usi = self.usi
        with SetDFData(self, rt='Yes if RCP', lifecycle='Yes if RCP'):
            self.usi = usi
            # Perform a bi-amend with same USI
            pteDeal = CompleteAmendment(self.sender, self.receiver, deal['sender'], path, **self.fnArgs(makeId=False))
            # wait for the base deal to have been amended
            baseDVH = self.sender.waitFor({'dealId':deal['dealId'], 'contractState':'Amended', 'newStateStr':'Released'})['dvh']
            with AssertAPIError(swig_pyapi.SWERR_InvalidDeal):
                CompleteAmendment(self.sender, self.receiver, baseDVH, path, **self.fnArgs(makeId=True))

    def noORDRFArgs(self, makeId=True):
        """ Change trade date to before ODRF reporting start date to take it out of ODRF """
        def takeOutOfODRF(swdml):
            swdml = SetValue(swdml, '//swml:tradeHeader/swml:tradeDate', '2011-01-03')
            return SetValue(swdml, '//swml:equityPremium/swml:paymentDate/swml:unadjustedDate', '2011-01-05')
        return self.extArgs({'submitOnly':False, 'override': takeOutOfODRF}, makeId=makeId)

    @gen_curried_tests(opv=opv_cases, nonRCPVoluntary=[True, False])
    def testAmendODRFtoDFODRF(self, opv, nonRCPVoluntary):
        """ ODRF only to DF ODRF: Test ODRF message is Exited when Amendment takes it into DF ODRF """
        path, regime = deals[3]

        self.sender.bic, self.receiver.bic = 'A_EQRP', 'B_EQRP'
        self.setRCP(self.sender, self.receiver)
        with SetDFData(self, rt='Do Not Report', pet='Do Not Report', conf='Do Not Report'):
            # A submits direct deal as ODRF only
            deal = CompleteDirectDeal(self.sender, self.receiver, path, **self.fnArgs())
        # Report the amendment, so deal goes out of ODRF and become DF ODRF
        with SetDFData(self, rt='Do Not Report', pet='Do Not Report', conf='Do Not Report', lifecycle='Yes if RCP', opv=opv):
            if nonRCPVoluntary == True:
                self.receiver.pd.swDFReporting.swReportLIFECYCLE = 'Yes if DF'
                self.receiver.pd.swDFReporting.swRegulatoryReportable = True
            deal = CompleteAmendment(self.sender, self.receiver, deal['sender'], path)
            # We expect ODRF    CONF NEW TRADE on the submit
            # We expect ODRF    Snapshot NEW EXIT on the amendment
            # We expect DF      PET NEW TRADE on the amendment, or NEW TRADE at Pending followed by NEW Amend at Done if OPV non blank
            # We expect DF ODRF CONF NEW TRADE on the amendment
            self.assertEQReportingState(self.sender, deal['dealId'], ['NTR'] if opv == '' else ['NTR', 'NAM'], 'PET')
            self.assertBilateralLEReportingState(self.sender, self.receiver, deal['dealId'], ['CNT','SNE'], True, Venue('ODRF', 'Equity', 'DTCC GTR'))
            self.assertEQReportingState(self.sender, deal['dealId'], ['NTR'], 'CONF', regime)

    def testErrorCorrectODRFtoDFODRF(self):
        """ ODRF only to DF ODRF: Test DF ODRF CONF is correctly merged when EC takes trade from ODRF to DF ODRF """
        path, regime = deals[3]

        self.sender.bic, self.receiver.bic = 'A_EQRP', 'B_EQRP'
        self.setRCP(self.sender, self.receiver)
        with SetDFData(self, rt='Do Not Report', pet='Do Not Report', conf='Do Not Report'):
            # A submits direct deal as ODRF only
            deal = CompleteDirectDeal(self.sender, self.receiver, path, **self.fnArgs())
        # Report the error correction, so deal goes out of ODRF and become DF ODRF
        with SetDFData(self, rt='Do Not Report', pet='Do Not Report', conf='Do Not Report', lifecycle='Yes if RCP'):
            deal = CompleteAmendment(self.sender, self.receiver, deal['sender'], path, **self.fnArgs(makeId=True))
            # We expect ODRF    CONF NEW TRADE on the submit
            # We expect ODRF    Snapshot NEW EXIT on the error correction
            # We expect DF      PET NEW TRADE on the error correction
            # We expect DF ODRF CONF NEW TRADE on the error correction
            self.assertEQReportingState(self.sender, deal['dealId'], ['NTR'], 'PET')
            self.assertBilateralLEReportingState(self.sender, self.receiver, deal['dealId'], ['CNT','SNE'], True, Venue('ODRF', 'Equity', 'DTCC GTR'))
            self.assertEQReportingState(self.sender, deal['dealId'], ['NTR'], 'CONF', regime)

    def testAmendDFtoDFODRF(self):
        """ DF only to DF ODRF: Test DF message is Exited when Amendment takes it into DF ODRF """
        path, regime = deals[3]

        self.sender.bic, self.receiver.bic = 'A_EQRP', 'B_EQRP'
        self.setRCP(self.sender, self.receiver)
        with SetDFData(self, rt='Do Not Report', pet='Yes if RCP', conf='Yes if RCP'):
            # A submits direct deal as DF only
            deal = CompleteDirectDeal(self.sender, self.receiver, path, **self.noORDRFArgs())
        swdml = self.sender.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
        with SetDFData(self, rt='Do Not Report', pet='Do Not Report', conf='Do Not Report', lifecycle='Yes if RCP'):
            # amendment uses un-munged trade so it goes into ODRF
            deal = CompleteAmendment(self.sender, self.receiver, deal['sender'], path)
            # We expect DF      PET NEW TRADE on the submit
            # We expect DF      CONF NEW TRADE on the submit
            # We expect DF      STATE NEW EXIT on the amendment
            # We expect DF      PET  NEW AMEND on the amendment
            # We expect DF ODRF CONF NEW TRADE on the amendment
            self.assertEQReportingState(self.sender, deal['dealId'], ['NTR','NAM'], 'PET')
            self.assertEQReportingState(self.sender, deal['dealId'], ['NTR'], 'CONF')
            self.assertEQReportingState(self.sender, deal['dealId'], ['NEX'], 'STATE')
            self.assertEQReportingState(self.sender, deal['dealId'], ['NTR'], 'CONF', regime)
            # no ODRF
            self.assertBilateralLEReportingState(self.sender, self.receiver, deal['dealId'], [], True, Venue('ODRF', 'Equity', 'DTCC GTR'))

    def testAmendDFODRFtoODRF(self):
        """ DF ODRF to ODRF: Test DF ODRF message is Exited when Amendment takes it out of DF into ODRF """
        path, regime = deals[3]

        self.sender.bic, self.receiver.bic = 'A_EQRP', 'B_EQRP'
        self.setRCP(self.sender, self.receiver)
        with SetDFData(self, rt='Do Not Report', pet='Do Not Report', conf='Yes if RCP'):
            # A submits direct deal as DF ODRF
            deal = CompleteDirectDeal(self.sender, self.receiver, path, **self.fnArgs())
        # do not report the amendment, so deals goes out of DF ODRF and becomes ODRF only
        with SetDFData(self, rt='Do Not Report', pet='Do Not Report', conf='Do Not Report', lifecycle='Do Not Report'):
            deal = CompleteAmendment(self.sender, self.receiver, deal['sender'], path)
            # We expect DF ODRF CONF NEW TRADE on the submit
            # We expect DF ODRF STATE NEW EXIT on the amendment
            # We expect ODRF    CONF NEW TRADE on the amendment
            self.assertEQReportingState(self.sender, deal['dealId'], ['NTR'], 'CONF', regime)
            self.assertEQReportingState(self.sender, deal['dealId'], ['NEX'], 'STATE', regime)
            self.assertBilateralLEReportingState(self.sender, self.receiver, deal['dealId'], ['CNT'], True, Venue('ODRF', 'Equity', 'DTCC GTR'))

    def testAmendDFODRFtoDF(self):
        """ DF ODRF to DF only: Test DF ODRF message is Exited when Amendment takes it out of ODRF into DF """
        path, regime = deals[3]

        self.sender.bic, self.receiver.bic = 'A_EQRP', 'B_EQRP'
        self.setRCP(self.sender, self.receiver)
        with SetDFData(self, rt='Do Not Report', pet='Do Not Report', conf='Yes if RCP'):
            # A submits direct deal as DF ODRF
            deal = CompleteDirectDeal(self.sender, self.receiver, path, **self.fnArgs())
        with SetDFData(self, rt='Do Not Report', pet='Do Not Report', conf='Do Not Report', lifecycle='Yes if RCP'):
            # amend so deal goes out of ODRF
            deal = CompleteAmendment(self.sender, self.receiver, deal['sender'], path, **self.noORDRFArgs(makeId=False))
            # We expect DF ODRF CONF NEW TRADE on the submit
            # We expect DF ODRF STATE NEW EXIT on the amendment
            # We expect DF      CONF NEW TRADE on the amendment
            self.assertEQReportingState(self.sender, deal['dealId'], ['NTR'], 'CONF', regime)
            self.assertEQReportingState(self.sender, deal['dealId'], ['NEX'], 'STATE', regime)
            self.assertEQReportingState(self.sender, deal['dealId'], ['NTR'], 'CONF')
            # no ODRF
            self.assertBilateralLEReportingState(self.sender, self.receiver, deal['dealId'], [], True, Venue('ODRF', 'Equity', 'DTCC GTR'))

    def testAmendDFtoODRF(self):
        """ DF only to ODRF only: Test DF message is Exited when Amendment takes it into ODRF """
        path, regime = deals[3]

        self.sender.bic, self.receiver.bic = 'A_EQRP', 'B_EQRP'
        self.setRCP(self.sender, self.receiver)
        with SetDFData(self, rt='Do Not Report', pet='Do Not Report', conf='Yes if RCP'):
            # A submits direct deal as DF only
            deal = CompleteDirectDeal(self.sender, self.receiver, path, **self.noORDRFArgs())
        swdml = self.sender.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
        with SetDFData(self, rt='Do Not Report', pet='Do Not Report', conf='Do Not Report', lifecycle='Do Not Report'):
            # amendment uses un-munged trade so it goes into ODRF, lifesycle is No Not Report so it goes out of DF
            deal = CompleteAmendment(self.sender, self.receiver, deal['sender'], path)
            # We expect DF      CONF NEW TRADE on the submit
            # We expect DF      STATE NEW EXIT on the amendment
            # We expect ODRF    CONF NEW TRADE on the amendment
            self.assertEQReportingState(self.sender, deal['dealId'], ['NTR'], 'CONF')
            self.assertEQReportingState(self.sender, deal['dealId'], ['NEX'], 'STATE')
            self.assertBilateralLEReportingState(self.sender, self.receiver, deal['dealId'], ['CNT'], True, Venue('ODRF', 'Equity', 'DTCC GTR'))

    def testAmendODRFtoDF(self):
        """ ODRF only to DF only: Test ODRF message is Exited when Amendment takes it into DF """
        path, regime = deals[3]

        self.sender.bic, self.receiver.bic = 'A_EQRP', 'B_EQRP'
        self.setRCP(self.sender, self.receiver)
        with SetDFData(self, rt='Do Not Report', pet='Do Not Report', conf='Do Not Report'):
            # A submits direct deal as ODRF only
            deal = CompleteDirectDeal(self.sender, self.receiver, path, **self.fnArgs())
        # Report the amendment, so deal goes into DF, but take out of ODRF
        with SetDFData(self, rt='Do Not Report', pet='Do Not Report', conf='Do Not Report', lifecycle='Yes if RCP'):
            deal = CompleteAmendment(self.sender, self.receiver, deal['sender'], path, **self.noORDRFArgs(makeId=False))
            # We expect ODRF CONF NEW TRADE on the submit
            # We expect ODRF Snapshot NEW EXIT on the amendment
            # We expect DF   CONF NEW TRADE on the amendment
            self.assertBilateralLEReportingState(self.sender, self.receiver, deal['dealId'], ['CNT', 'SNE'], True, Venue('ODRF', 'Equity', 'DTCC GTR'))
            self.assertEQReportingState(self.sender, deal['dealId'], ['NTR'], 'CONF')

    def testAmendNothingtoDF(self):
        """ Nothing to DF only: Test DF message is New when Amendment takes it from no reporting into DF """
        path, regime = deals[3]

        self.sender.bic, self.receiver.bic = 'A_EQRP', 'B_EQRP'
        self.setRCP(self.sender, self.receiver)
        with SetDFData(self, rt='Do Not Report', pet='Do Not Report', conf='Do Not Report'):
            # A submits direct deal
            deal = CompleteDirectDeal(self.sender, self.receiver, path, **self.noORDRFArgs())
        # Report the amendment, so deal goes into DF
        with SetDFData(self, rt='Do Not Report', pet='Do Not Report', conf='Do Not Report', lifecycle='Yes if RCP'):
            deal = CompleteAmendment(self.sender, self.receiver, deal['sender'], path, **self.noORDRFArgs(makeId=False))
            # We expect nothing the submit
            # We expect DF   PET NEW TRADE on the amendment
            # We expect DF   CONF NEW TRADE on the amendment
            self.assertEQReportingState(self.sender, deal['dealId'], [], 'RT')
            self.assertEQReportingState(self.sender, deal['dealId'], ['NTR'], 'PET')
            self.assertEQReportingState(self.sender, deal['dealId'], ['NTR'], 'CONF')
            # no ODRF
            self.assertBilateralLEReportingState(self.sender, self.receiver, deal['dealId'], [], True, Venue('ODRF', 'Equity', 'DTCC GTR'))

    def testAmendNothingtoDFODRF(self):
        """ Nothing to DF ODRF only: Test DF ODRF message is New when Amendment takes it from no reporting into DF ODRF """
        path, regime = deals[3]

        self.sender.bic, self.receiver.bic = 'A_EQRP', 'B_EQRP'
        self.setRCP(self.sender, self.receiver)
        with SetDFData(self, rt='Do Not Report', pet='Do Not Report', conf='Do Not Report'):
            # A submits direct deal
            deal = CompleteDirectDeal(self.sender, self.receiver, path, **self.noORDRFArgs())
        # Report the amendment, so deal goes into DF ODRF
        with SetDFData(self, rt='Do Not Report', pet='Do Not Report', conf='Do Not Report', lifecycle='Yes if RCP'):
            deal = CompleteAmendment(self.sender, self.receiver, deal['sender'], path)
            # We expect nothing the submit
            # We expect DF      PET NEW TRADE on the amendment
            # We expect DF ODRF CONF NEW TRADE on the amendment
            self.assertEQReportingState(self.sender, deal['dealId'], [], 'RT')
            self.assertEQReportingState(self.sender, deal['dealId'], ['NTR'], 'PET')
            self.assertEQReportingState(self.sender, deal['dealId'], ['NTR'], 'CONF', regime)
            # no ODRF
            self.assertBilateralLEReportingState(self.sender, self.receiver, deal['dealId'], [], True, Venue('ODRF', 'Equity', 'DTCC GTR'))

    @gen_curried_tests(deal=deals)
    def testPostDoneUniAmend(self, deal):
        """ Test uniamend results in correct reports post-Done """
        path, regime = deal

        self.sender.bic, self.receiver.bic = 'A_EQRP', 'B_EQRP'
        self.setRCP(self.sender, self.receiver)
        with SetDFData(self, rt='Yes if RCP', pet='Yes if RCP', conf='Yes if RCP'):
            # A submits as RCP then withdraws
            deal = CompleteDirectDeal(self.sender, self.receiver, path, **self.fnArgs())

            updXml = SinkUpdate(swPrivateData(swDFReporting(swReportRT='Do Not Report')))
            deal['sender'] = self.sender.DealUpdate(deal['sender'], updXml)

            # We expect RT/PET/CONF on the submit
            # We expect RT Cancel on the uni-amend
            # We expect PET/CONF on the uni-amend, CONF multi-jurisdiction as appropriate
            self.assertEQReportingState(self.sender, deal['dealId'], ['NTR', 'CTR'], 'RT')
            self.assertEQReportingState(self.sender, deal['dealId'], ['NTR', 'NTR'], 'PET')
            self.assertEQReportingState(self.sender, deal['dealId'], ['NTR', 'NTR'], 'CONF', regime)

    @gen_curried_tests(deal=deals)
    def testPostExitUniAmend(self, deal):
        """ Test uniamend results in correct reports post-Exit """
        path, regime = deal

        self.sender.bic, self.receiver.bic = 'A_EQRP', 'B_EQRP'
        self.setRCP(self.sender, self.receiver)
        with SetDFData(self, rt='Yes if RCP', pet='Yes if RCP', conf='Yes if RCP'):
            # A submits as RCP then exits
            deal = CompleteDirectDeal(self.sender, self.receiver, path, **self.fnArgs())
        with SetDFData(self, rt='Yes if RCP', lifecycle='Do Not Report', pfe=False):
            pteDeal = CompleteExit(self.sender, self.receiver, deal['sender'], 'noreason', **self.fnArgs())

            # wait for base deal to be updated
            baseDVH = self.sender.waitFor({'dealId':deal['dealId'], 'contractState':'Exit', 'newStateStr':'Released'})['dvh']

            # uni-amend with PTE set to Yes If RCP
            updXml = SinkUpdate(swPrivateData(swDFReporting(swReportLIFECYCLE='Yes if RCP')))
            deal['sender'] = self.sender.DealUpdate(baseDVH, updXml)

        # We expect RT/PET/CONF on the submit
        self.assertEQReportingState(self.sender, deal['dealId'], ['NTR'], 'RT')
        self.assertEQReportingState(self.sender, deal['dealId'], ['NTR'], 'PET')
        self.assertEQReportingState(self.sender, deal['dealId'], ['NTR'], 'CONF', regime)
        if regime == 'DF ODRF':
            # we expect STATE Exit on Exit as regime has changed (DF ODRF -> ODRF),
            # we expect STATE Exit on the uni-amend, as regime has changed again (ODRF -> DF ODRF)
            self.assertEQReportingState(self.sender, deal['dealId'], ['NEX', 'NEX'], 'STATE', regime)
        else:
            # we expect STATE Exit on uni amend as Exit has Do Not Report
            self.assertEQReportingState(self.sender, deal['dealId'], ['NEX'], 'STATE', regime)

    @gen_curried_tests(case=sbc_cases)
    def testswSupervisoryBodyCategory(self, case):
        """MWDEV-33258 Validate swSupervisoryBodyCategory combinations for share/index deals """
        tradeType, regulator, succeeds = case

        path = '{{sample_trades/valid/swdml/4.9/Equity_%s_Swap/mwdev33258_Equity%sSwap.xml.swdml.xml}}' % (tradeType, tradeType)
        self.sender.bic, self.receiver.bic = 'A1', 'B1'
        self.setRCP(self.sender, self.receiver)
        with SetDFData(self, every='Yes if RCP'):
            self.DFINFO.swReportingRegimeInformation.swSupervisoryBodyCategory = regulator
            with AssertAPIErrorIf(not succeeds, swig_pyapi.SWERR_InvalidDeal):
                deal = CompleteDirectDeal(self.sender, self.receiver, path, **self.extArgs({'submitOnly': True}))
                self.sender.DealWithdraw(deal['sender'])


if __name__ == "__main__":
    RunTestsIfEnabled()
