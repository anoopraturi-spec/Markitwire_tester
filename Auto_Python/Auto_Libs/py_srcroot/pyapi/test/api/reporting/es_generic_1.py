"""API test script for ESMA Generic """

from pyapi.mwxml.mwcancellation import cancellation
from pyapi.mwxml.mwDealInfoQuery import *
from pyapi.swxml import Parse, GetValue, SetValue, GeneratePositionChangeXML, GetAttribute, GetNode
from pyapi.mwxml.mwExercise import GetEquityExerciseXml
from pyapi.mwxml.mwadditionalPayment import MakeAdditionalPayment
from pyapi.mwxml.mwExit import Exit
from pyapi.deal import CompleteSubmittedDeal, CompletePostTradeEvent
from pyapi.mwxml.mwswBusinessConductDetails import *
from pyapi.mwxml.mwswAllocations import *
from reporting_base import *
from rates_gtr import *

cases = make_test_cases(
    fields=[  'Sender',  'Receiver' ],
    cases=[ ( 'A_REP',  'B_REP' ),
            ( 'A_REP',  'B1' ),
            ( 'A1',      'B1' ),
            ( 'A1',      'B_REP' )])

admin_cases = make_test_cases(
    fields=[  'Sender',  'Receiver' ],
    cases=[ ( 'A_ESRS',  'B_ESRS' ),
            ( 'A_ESRS',  'B1' ),
            ( 'A1',      'B1' ),
            ( 'A1',      'B_ESRS' )])

alloc_cases = make_test_cases(
      fields=[  'Sender', 'Snd/child', 'Receiver', 'Rec/child', 'Reported', 'ChildReported'],
      cases=[ ( 'A_REP',  'A_ESRS',     'B_REP',    'B_ESRS',      True,       True  ),
              ( 'A_REP',  'A1',         'B_REP',    'B1',          True,       False ),
              ( 'A1',      'A_ESRS',     'B1',        'B_ESRS',      False,      True ),
              ( 'A1',      'A1',         'B1',        'B1',          False,      False ) ])

deals = make_test_cases(
    fields=[ 'path', 'regime' ],
    cases=[
        ('{{sample_trades/valid/swdml/5.3/Generic_Product/SWDML_5_3_NewSimpleDF.xml.swdml.xml}}', 'ESMA')
        ])

exit_cases = make_test_cases(
    fields=[ 'function', 'xml', 'report_type' ],
    cases=[
            (CompleteExit, 'Exit stage left', 'NEX'),
            (CompleteCancellation, '', 'NEX'),
            (CompleteCancellation, cancellation(swCancellationType='BookedInError').toxml(), 'NGC')
        ])

class SetGTData(SetDFData):
    """ A class to set GT specific fields in the reporting data"""
    def __init__(self, test, pfe = True, sbc = 'BroadBased'):
        super(SetGTData, self).__init__(test, rt='Do Not Report', everyESMA='Yes if ESMA', voluntary='noConf', nonstandard=None, collateralized=None, pfe=pfe)
        self.test, self.sbc = test, sbc

    def __enter__(self):
        super(SetGTData, self).__enter__()
        self.test.DFINFO.swReportingRegimeInformation.swSupervisoryBodyCategory = self.sbc

    def __exit__(self, exc_type, exc_val, exc_tb):
        del self.test.DFINFO.swReportingRegimeInformation.swSupervisoryBodyCategory
        super(SetGTData, self).__exit__(exc_type, exc_val, exc_tb)

class SetGTDataAlloc(SetDFData):
    """ A class to set GT specific fields in the reporting data"""
    def __init__(self, test, pfe = True, sbc = 'BroadBased', pn = swPriceNotation(swAmount=88889.79,swUnit='BasisPoints')):
        super(SetGTDataAlloc, self).__init__(test, everyESMA='Yes if ESMA', voluntary='noConf', nonstandard=None, collateralized=None, pfe=pfe)
        self.test, self.sbc, self.pn = test, sbc, pn

    def __enter__(self):
        super(SetGTDataAlloc, self).__enter__()
        self.test.DFINFO.swReportingRegimeInformation.swSupervisoryBodyCategory = self.sbc
        self.test.DFINFO.swPriceNotation = self.pn

    def __exit__(self, exc_type, exc_val, exc_tb):
        del self.test.DFINFO.swReportingRegimeInformation.swSupervisoryBodyCategory
        del self.test.DFINFO.swPriceNotation
        super(SetGTDataAlloc, self).__exit__(exc_type, exc_val, exc_tb)

notionalPath = '//fpml:notional/fpml:amount'
amendTypePath = '//swml:swStructuredTradeDetails/swml:swExtendedTradeDetails/swml:swAmendmentType'

class TestGenericES_1(RatesReportingBase):

    community_id = 145
    users_config = {
        'attributes': {'IndependentAmount': 'T'},
        'permissions': ['SingleSidedDeal.Trade'],
        'reporting_les': True,
    }
    users = {'sender':       'bankAdapi1',
             'receiver':     'bankBdapi1',
             'receiver_ss' : 'singlesidedAssu1'}

    swdmlVersion = swig_pyapi.SWDML_5_3

    @gen_curried_tests(deal=deals, case=cases, affirmBackWithChanges=(False, True), withdraw=(False,True), amendmentType=('Increase', 'PartialTermination'))
    def testDirect(self, deal, case, affirmBackWithChanges, withdraw, amendmentType):
        """ Test submision of direct deal creates the expected reports """
        path, regime = deal

        self.sender.bic, self.receiver.bic = case
        self.setRCP(self.sender, self.receiver)

        with SetGTData(self):

            def affirmWithSwdml(who, dvh, swdml):
                if affirmBackWithChanges == True and who == self.receiver:
                    swdml = SetValue(swdml, notionalPath, 12345678)
                else:
                    swdml = ''
                return swdml

            # only ESMA is required
            self.DFINFO.swReportingRegimeInformation.swObligatoryReporting = False
            del self.sender.pd.swDFReporting.swRegulatoryReportable
            del self.receiver.pd.swDFReporting.swRegulatoryReportable

            # submit direct deal, withdraw first if necessary
            if withdraw:
                withdrawnDeal = CompleteDirectDeal(self.sender, self.receiver, path, submitOnly=True, **self.fnArgs())
                withdrawnDeal['sender'] = self.sender.DealWithdraw(withdrawnDeal['sender'])

            def overrideESUTI(swdml):
                swdml = SetValue(swdml, '//swml:swReportingRegimeInformation[swml:swJurisdiction="ESMA"]/swml:swUniqueTransactionId/swml:swIssuer', '102ABCDEFG')
                return swdml
            deal = CompleteDirectDeal(self.sender, self.receiver, path, affirmWithSwdml=affirmWithSwdml, **self.extArgs({'submitOnly':False, 'override': overrideESUTI}, makeId=True, addESMAUTI=True, venues=[DF, ESMA]))

            # increase or partial term
            swdml = self.sender.DealGetSWDML(swig_pyapi.SWDML_5_3, deal['sender'])
            change = 100 if amendmentType == 'Increase' else -100
            notional = float(GetValue(swdml, notionalPath)) + change

            amendFn = lambda swdml: swxml.CreateTradeXml(swdml, {notionalPath: notional, amendTypePath: amendmentType})
            CompleteAmendment(self.sender, self.receiver, deal['sender'], path, **self.extArgs({'override':amendFn}, makeId=False))

            for who in (self.sender, self.receiver):
                if withdraw and who == self.sender:
                    reportingPTC = True if who.isVisible() else False
                    reportingCONF = False
                    expected = ['NTR','CTR']
                    self.assertESMAReportingState(who, withdrawnDeal['dealId'], expected if reportingPTC else [], 'STATE:PTC')
                    self.assertESMAReportingState(who, withdrawnDeal['dealId'], expected if reportingCONF else [], 'STATE:CONF')
                    expectedPTC = ['NTR','NTR','NTR','NTR']
                else:
                    if who == self.sender:
                        expectedPTC = ['NTR','NTR','NTR','NTR']
                    elif affirmBackWithChanges:
                        expectedPTC = ['NTR','NTR','NTR']
                    else:
                        expectedPTC = ['NTR','NTR']

                reportingPTC = True if who.isVisible() and (who == self.sender or affirmBackWithChanges) else False

                self.assertESMAReportingState(who, deal['dealId'], expectedPTC if who.isVisible() else [], 'STATE:PTC')
                self.assertESMAReportingState(who, deal['dealId'], [], 'STATE:CONF')

    @gen_curried_tests(deal=deals)
    def testRemoveJurisdiction(self, deal):
        """Remove jurisdiction on first major."""

        path, regime = deal
        self.sender.bic, self.receiver.bic = 'A_REP', 'B1'
        self.setRCP(self.sender, self.receiver)

        with SetGTData(self):

            # only ESMA is required
            self.DFINFO.swReportingRegimeInformation.swObligatoryReporting = False
            del self.sender.pd.swDFReporting.swRegulatoryReportable
            del self.receiver.pd.swDFReporting.swRegulatoryReportable

            deal = CompleteDirectDeal(self.sender, self.receiver, path, **self.extArgs({'submitOnly': True}))

            deal['receiver'] = self.receiver.DealPickup(deal['receiver'], self.receiver.pd)
            swdml = self.receiver.DealGetSWDML(swig_pyapi.SWDML_5_3, deal['receiver'])
            swdml = SetValue(swdml, notionalPath, 12345678)

            deal['receiver'] = self.receiver.DealAffirm(deal['receiver'], swdml, self.receiver.pd, 'pyapi affirm')

            deal['sender'] = self.sender.waitFor({'dealId': deal['dealId'], 'newState': swig_pyapi.SWDS_AwaitingMyAction})['dvh']
            self.sender.pd.swDFReporting.swRegulatoryReportable = False
            self.sender.pd.swPriceFormingEvent =  False
            self.sender.pd.swESMAReporting.swObligatoryReporting = False

            deal['sender'] = self.sender.DealAffirm(deal['sender'], '', self.sender.pd, 'affirming without jur')

            self.assertESMAReportingState(self.sender, deal['dealId'], ['NTR', 'NEX' ], 'STATE:PTC')
            self.assertESMAReportingState(self.sender, deal['dealId'], [], 'STATE:CONF')

    @gen_curried_tests(deal=deals)
    def testRemoveJurisdictionPTE(self, deal):
        """Remove regime jurisdiction. We should see an Exit"""

        path, regime = deal
        self.sender.bic, self.receiver.bic = 'A_REP', 'B1'
        self.setRCP(self.sender, self.receiver)

        with SetGTData(self):

            # only ESMA is required
            self.DFINFO.swReportingRegimeInformation.swObligatoryReporting = False
            del self.sender.pd.swDFReporting.swRegulatoryReportable
            del self.receiver.pd.swDFReporting.swRegulatoryReportable

            # submit new deal within ESMA jurisdiction
            deal = CompleteDirectDeal(self.sender, self.receiver, path, **self.fnArgs())

            # major 2
            deal = CompleteAmendment(self.sender, self.receiver, deal['sender'], path, **self.extArgs({'submitOnly': True}, makeId=False))

            deal['receiver'] = self.receiver.DealPickup(deal['receiver'], self.receiver.pd)
            deal['sender'] = self.sender.waitFor({'dealId': deal['dealId'], 'contractState': 'Amended', 'newState': swig_pyapi.SWDS_AwaitingCptyAction, 'newStateStr': 'Pending'})['dvh']
            deal['sender'] = self.sender.DealPull(deal['sender'])

            # affirm with deal out of ESMA jurisdiction
            self.sender.pd.swDFReporting.swRegulatoryReportable = False
            self.sender.pd.swPriceFormingEvent =  False
            self.sender.pd.swESMAReporting.swObligatoryReporting = False

            # affirm needed to put on a notification for CompleteSubmittedDeal to work out what to do next
            deal['sender'] = self.sender.DealAffirm(deal['sender'], '', self.sender.pd, 'out of ESMA')
            deal = CompleteSubmittedDeal(self.sender, self.receiver, deal['sender'])

            # only sender is reporting, so we get a NTR PTC on initial deal, another NTR PTC at Done, a NTR PTC on amendment, then Exit
            # only one CONF as amendment went out of jurisdiction before it went to Done
            self.assertESMAReportingState(self.sender, deal['dealId'], ['NTR', 'NTR', 'NTR', 'NEX'], 'STATE:PTC')
            self.assertESMAReportingState(self.sender, deal['dealId'], [], 'STATE:CONF')

    @gen_curried_tests(deal=deals, case=cases, amendCase=cases)
    def testAmendESMAObligation(self, deal, case, amendCase):
        path, regime = deal

        self.sender.bic, self.receiver.bic = case
        self.setRCP(self.sender, self.receiver)

        prefix = self.community_prefix
        self.sender.les = (prefix+'BK'+case[0], prefix+'BK'+amendCase[0])
        self.receiver.les = (prefix+'BK'+case[1], prefix+'BK'+amendCase[1])

        with SetGTData(self):

            # only ESMA is required
            self.DFINFO.swReportingRegimeInformation.swObligatoryReporting = False
            del self.sender.pd.swDFReporting.swRegulatoryReportable
            del self.receiver.pd.swDFReporting.swRegulatoryReportable

            deal = CompleteDirectDeal(self.sender, self.receiver, path, **self.fnArgs())

        sender_visible = self.sender.isVisible()
        receiver_visible = self.receiver.isVisible()

        self.sender.bic, self.receiver.bic = amendCase
        self.setRCP(self.sender, self.receiver)
        with SetGTData(self):

            def affirmWithSwdml(who, dvh, swdml):
                if who == self.receiver:
                    swdml = ''
                return swdml

            # only ESMA is required
            self.DFINFO.swReportingRegimeInformation.swObligatoryReporting = False
            del self.sender.pd.swDFReporting.swRegulatoryReportable
            del self.receiver.pd.swDFReporting.swRegulatoryReportable

            deal = CompleteAmendment(self.sender, self.receiver, deal['sender'], path, affirmWithSwdml=affirmWithSwdml, **self.fnArgs(makeId=False))

        for who, vis in ((self.sender, sender_visible), (self.receiver, receiver_visible)):

            confExpect = []
            ptcExpect = []
            if vis:
                if who == self.sender:
                    ptcExpect = [ 'NTR', 'NTR' ]
                else:
                    ptcExpect = [ 'NTR' ]

            # visibility is different after the amend
            if who.isVisible():
                if who == self.sender:
                    ptcExpect += [ 'NTR', 'NTR' ]
                else:
                    ptcExpect += [ 'NTR' ]
            elif vis:
                ptcExpect += [ 'NEX' ]

            self.assertESMAReportingState(who, deal['dealId'], ptcExpect, 'STATE:PTC', leFilter = who.les)
            self.assertESMAReportingState(who, deal['dealId'], confExpect, 'STATE:CONF', leFilter = who.les)

    # booked in error gives global cancel
    @gen_curried_tests(deal=deals, case=cases, exit=exit_cases)
    def testCancelAndExit(self, deal, case, exit):
        """Test a direct deal which is then cancelled for all LE combinations"""
        path, regime = deal
        fn, xml, rt = exit

        self.sender.bic, self.receiver.bic = case
        self.setRCP(self.sender, self.receiver)

        with SetGTData(self, pfe=False):

            # only ESMA is required
            self.DFINFO.swReportingRegimeInformation.swObligatoryReporting = False
            del self.sender.pd.swDFReporting.swRegulatoryReportable
            del self.receiver.pd.swDFReporting.swRegulatoryReportable

            deal = CompleteDirectDeal(self.sender, self.receiver, path, **self.fnArgs())
            deal = fn(self.sender, self.receiver, deal['sender'], xml, **self.fnArgs())

        for who in (self.sender, self.receiver):
            expectedPTC = ['NTR'] if who.isVisible() and who == self.sender else []
            if who.isVisible():
                expectedPTC += ['NTR', rt]

            self.assertESMAReportingState(who, deal['dealId'], expectedPTC, 'STATE:PTC')
            self.assertESMAReportingState(who, deal['dealId'], [], 'STATE:CONF')


    @gen_curried_tests(deal=deals)
    def testSingleSided(self, deal):
        """Test single sided deal """
        path, regime = deal

        self.receiver.bic, self.receiver_ss.bic = 'B_REP', 'A_REP'
        self.setRCP(self.receiver, self.receiver_ss)

        with SetGTData(self):

            # only ESMA is required
            self.DFINFO.swReportingRegimeInformation.swObligatoryReporting = False
            del self.receiver.pd.swDFReporting.swRegulatoryReportable
            del self.receiver_ss.pd.swDFReporting.swRegulatoryReportable

            # Submit with OPV/OPC unset
            deal = CompleteDirectDeal(self.receiver, self.receiver_ss, path, **self.extArgs({'override': SetManualConf}))
            # Uni-amend to set OPC
            deal['sender'] = self.receiver.DealUpdate(deal['sender'], SinkUpdate(swPrivateData(swOffPlatformConfirmationType='Electronic')))
            # Uni-amend to set OPV
            deal['sender'] = self.receiver.DealUpdate(deal['sender'], SinkUpdate(swPrivateData(swOffPlatformVerificationType='Electronic')))

            self.assertESMAReportingState(self.receiver, deal['dealId'], ['NTR','NTR','NTR','NTR','NTR','NTR'], 'STATE:PTC')
            self.assertESMAReportingState(self.receiver, deal['dealId'], [], 'STATE:CONF')


    def getAllocations(self, receiverChildLE, senderChildLE):
        block_rcp = 'partyA' if self.sender.reporting else 'partyB'
        block_usi = self._generateUSI()
        return [{'payerLE': senderChildLE, 'receiverLE': receiverChildLE,
                 'reporting':  swAllocationReportingDetails(swUniqueTransactionId('101ABCDEFG', block_usi),
                                                            swObligatoryReporting=True,
                                                            swReportingCounterpartyReference={'href':block_rcp})} for i in xrange(2)]

    def waitForChild(self, deal):
        return self.sender.waitFor({'contractState': 'New-Allocation',
                                    'newStateStr': 'Released', 'swAllocatedParentTradeId': deal['dealId']})

    def assertChildESMAReports(self, dealId, dvh, sender, senderChildLE, receiver, receiverChildLE):
        for who, childLE in ((sender, senderChildLE), (receiver, receiverChildLE)):
            if who.singleSided :
                continue
            # For ESMA the allocation children are CONF reported if reporting preferences say so
            self.assertESMAReportingState(who, dealId, ['NTR'] if self.isESMAObligated(childLE) else [], 'STATE:PTC', childLE)
            self.assertESMAReportingState(who, dealId, [], 'STATE:CONF', childLE)

    @gen_curried_tests(case=alloc_cases, numAmendments=[0, 1, 2])
    def testAllocation(self, case, numAmendments):
        """Test allocation scenarios for ESMA"""
        path = '{{sample_trades/valid/swdml/5.3/Generic_Product/SWDML_5_3_NewSimpleDF_noIA.xml.swdml.xml}}'

        self.sender.bic, senderChildLE, self.receiver.bic, receiverChildLE, isReported, childReported = case

        prefix = self.community_prefix
        senderChildLE, receiverChildLE = prefix + 'BK' + senderChildLE, prefix + 'BK' + receiverChildLE
        self.setRCP(self.sender, self.receiver)

        # Create an allocated deal, two splits (one only errs...)
        allocations = self.getAllocations(senderChildLE, receiverChildLE)

        # 3 cases: 0=Direct to Allocated, 1=Direct->Amend to Allocated, 2=Direct->Amend->Amend to Allocated
        with SetGTDataAlloc(self):

            # only ESMA is required
            self.DFINFO.swReportingRegimeInformation.swObligatoryReporting = False
            del self.sender.pd.swDFReporting.swRegulatoryReportable
            del self.receiver.pd.swDFReporting.swRegulatoryReportable

            if numAmendments > 0:
                deal = CompleteDirectDeal(self.sender, self.receiver, path, **self.fnArgs())
                if numAmendments > 1:
                    # Perform an initial amendment to the economics before amending to allocated.
                    deal = CompleteAmendment(self.sender, self.receiver, deal['sender'], path, **self.fnArgs(makeId=False))
                extArgs = self.extArgs({'allocations':allocations}, makeId=False)
                deal = CompleteAmendment(self.sender, self.receiver, deal['sender'], path, **extArgs)
            else:
                # on the first split, give ESMA a different UTI - this will mean the propagate flag should get set to false
                # and the other non-DF regimes will also get the different USI
                # do nothing on the second split, meaning the propagate flag will be true and all UTIs will be the same as the USI
                def overrideAllocESUTI(swdml):
                    allocReportingDetails = swAllocationReportingDetails(swUniqueTransactionId('102ABCDEFG', 123456),
                                                                         swJurisdiction='ESMA')
                    swdml = ImportFragmentAfter(swdml, '//swml:swAllocation[1]/swml:swAllocationReportingDetails[1]', allocReportingDetails, namespace='swml')
                    return swdml
                extArgs = self.extArgs({'allocations':allocations, 'overrideAllocs': overrideAllocESUTI})
                deal = CompleteDirectDeal(self.sender, self.receiver, path, **extArgs)

            # Wait for the child deal to be created before checking the reporting status,
            # to ensure the async allocation has completed.
            n = self.waitForChild(deal)

            # Check the parent.
            for who in (self.sender, self.receiver):
                ## For ESMA, the block trade is PTC|CONF NEW TRADE reported.
                expectedPTC = []
                expectedCONF = []
                if who.isVisible():
                    expectedPTC = ['NTR'] * (1 + numAmendments)
                    if who == self.sender:
                        expectedPTC += ['NTR'] * (1 + numAmendments)
                self.assertESMAReportingState(who, deal['dealId'], expectedPTC, 'STATE:PTC')
                self.assertESMAReportingState(who, deal['dealId'], expectedCONF, 'STATE:CONF')

            # check USI/UTI on 0=Direct to Allocated case, for alloc cases where childReported
            childReported = case[5]
            if numAmendments == 0 and childReported:
                # split 1 should have UTI different from USI (and copy flag false)
                # split 2 should have UTI the same as the USI (and copy flag true)
                swdml = self.sender.DealGetSWDML(swig_pyapi.SWDML_5_3, deal['sender'])
                split1Usi = GetValue(swdml, '//swml:swAllocation[1]/swml:swAllocationReportingDetails[1]/swml:swUniqueTransactionId/swml:swIssuer')
                split1Uti = GetValue(swdml, '//swml:swAllocation[1]/swml:swAllocationReportingDetails[swml:swJurisdiction="ESMA"]/swml:swUniqueTransactionId/swml:swIssuer')
                split2Usi = GetValue(swdml, '//swml:swAllocation[2]/swml:swAllocationReportingDetails[1]/swml:swUniqueTransactionId/swml:swIssuer')
                split2Uti = GetValue(swdml, '//swml:swAllocation[2]/swml:swAllocationReportingDetails[swml:swJurisdiction="ESMA"]/swml:swUniqueTransactionId/swml:swIssuer')
                self.assertNotEqual(split1Usi, split1Uti)
                self.assertEqual(split2Usi, split2Uti)

            # Check the child
            args = (n['dealId'], n['dvh'], self.sender, senderChildLE, self.receiver, receiverChildLE )
            self.assertChildESMAReports(*args)

    @gen_curried_tests(case=cases, deal=deals, changeUSI=(False, True))
    def testAmendErrorCorrectUSI(self, case, deal, changeUSI):
        """Test amendment (ErrorCorrection) where USI is changed twice """
        path, regime = deal

        # Error correct a new deal to change the USI, with and without
        # the receiver affirming the error correction with a different USI.
        self.sender.bic, self.receiver.bic = case
        self.setRCP(self.sender, self.receiver)
        with SetGTData(self):

            # only ESMA is required
            self.DFINFO.swReportingRegimeInformation.swObligatoryReporting = False
            del self.sender.pd.swDFReporting.swRegulatoryReportable
            del self.receiver.pd.swDFReporting.swRegulatoryReportable

            deal = CompleteDirectDeal(self.sender, self.receiver, path, **self.fnArgs())

            def changeUSIUTIFn(who, swdml, dvh):
                return self.changeUSIFn(who, swdml, dvh, venues=[ESMA])

            amendArgs = {'override': SetEC} if not changeUSI else {'override': SetEC, 'affirmWithSwdml': changeUSIUTIFn}
            amendArgs = self.extArgs(amendArgs, makeId=True) # Note a new USI and UTI are used
            deal = CompleteAmendment(self.sender, self.receiver, deal['sender'], path, **amendArgs)

            # MWDEV-32480 - Error correct the error correction again with yet another USI and UTI
            amendArgs = {'override': SetEC} if not changeUSI else {'override': SetEC, 'affirmWithSwdml': changeUSIUTIFn}
            amendArgs = self.extArgs(amendArgs, makeId=True) # Note a new USI and UTI are used
            deal = CompleteAmendment(self.sender, self.receiver, deal['sender'], path, **amendArgs)

            for who in (self.sender, self.receiver):
                new_ptc = ['NTR', 'NTR'] if who == self.sender else ['NTR']
                amend_ptc = ['NTR', 'NTR'] if who == self.sender else ['NTR']
                usi_ptc = ['CTR', 'NTR', 'CTR'] if changeUSI else [] # CANCEL/NEW for the USI/UTI negotiation
                expected_ptc = new_ptc + usi_ptc + amend_ptc + usi_ptc + amend_ptc

                self.assertESMAReportingState(who, deal['dealId'], expected_ptc if who.isVisible() else [], 'STATE:PTC')
                self.assertESMAReportingState(who, deal['dealId'], [], 'STATE:CONF')

    @gen_curried_tests(case=admin_cases, deal=deals)
    def testAdminGivesReports(self, case, deal):
        """Test the admin setup for the LEs gives the correct reports"""

        path, regime = deal
        prefix = self.community_prefix
        self.sender.bic, self.receiver.bic = case

        deal = CompleteDirectDeal(self.sender, self.receiver, path)

        for who in (self.sender, self.receiver):
            expectedPTC = []
            if who.isVisible() and who == self.sender:
                expectedPTC = ['NTR', 'NTR']
            elif who.isVisible():
                expectedPTC = ['NTR']
            self.assertESMAReportingState(who, deal['dealId'], expectedPTC, 'STATE:PTC')
            self.assertESMAReportingState(who, deal['dealId'], [], 'STATE:CONF')

if __name__ == "__main__":
    RunTestsIfEnabled()
