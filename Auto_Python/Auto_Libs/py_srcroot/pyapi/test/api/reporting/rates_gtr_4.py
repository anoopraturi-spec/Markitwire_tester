"""API test script for rates DTCC GTR reporting eligibility."""

from rates_gtr import *
from pyapi.mwxml.mwswAllocations import *
from pyapi.swxml import *
from test_common import disabled



cases = make_test_cases(
    fields=[  'Sender', 'Snd/child', 'Receiver', 'Rec/child', 'Reported', 'ChildReported'],
    cases=[ ( 'A_REP',  'A_REP',     'B_REP',    'B_REP',      True,       True  ),
            ( 'A_REP',  'A_REP',     'B_REP',    'B1',         True,       False ),
            ( 'A_REP',  'A_REP',     'B1',       'B_REP',      False,      True  ),
            ( 'A_REP',  'A_REP',     'B1',       'B1',         False,      False ),
            ( 'A_REP',  'A1',        'B_REP',    'B_REP',      True,       False ),
            ( 'A_REP',  'A1',        'B_REP',    'B1',         True,       False ),
            ( 'A_REP',  'A1',        'B1',       'B_REP',      False,      False ),
            ( 'A_REP',  'A1',        'B1',       'B1',         False,      False ),
            ( 'A1',     'A_REP',     'B_REP',    'B_REP',      False,      True  ),
            ( 'A1',     'A_REP',     'B_REP',    'B1',         False,      False ),
            ( 'A1',     'A_REP',     'B1',       'B_REP',      False,      True  ),
            ( 'A1',     'A_REP',     'B1',       'B1',         False,      False ),
            ( 'A1',     'A1',        'B_REP',    'B_REP',      False,      False ),
            ( 'A1',     'A1',        'B_REP',    'B1',         False,      False ),
            ( 'A1',     'A1',        'B1',       'B_REP',      False,      False ),
            ( 'A1',     'A1',        'B1',       'B1',         False,      False ),
            ( 'A_JFRS', 'A_JFRS',    'B_JFRS',   'B_JFRS',     False,      False ),
            ( 'A_ESRS', 'A_ESRS',    'B_ESRS',   'B_ESRS',     False,      False ),
            ( 'A_HKRS', 'A_HKRS',    'B_HKRS',   'B_HKRS',     False,      False ) ])

class TestRatesGTR_4(RatesReportingBase):

    community_id = 127
    users_config = {
        'participant_attributes': {'GTRReportable': 'T'},
        'permissions': ['SingleSidedDeal.Trade'],
        'reporting_les': True,
    }
    users = { 'sender'    : 'bankAdapi1',
              'receiver'  : 'bankBdapi1',
              'receiver2' : 'bankBdapi2',
              'incoming'  : 'bankCdapi1',
              'clearer'   : 'clearinghouseAch1',
              'receiver_ss': 'singlesidedAssu1'}

    # Use a single deal for allocations since the reporting logic
    # is the same for all allocation trades regardless of product.
    path = '{{sample_trades/valid/swdml/4.2/SingleCurrencyInterestRateSwap/o_USD_VANILLA_REC.xml.swdml.xml}}'

    def getAllocations(self, receiverChildLE, senderChildLE):
        block_rcp = 'partyA' if self.sender.reporting else 'partyB'
        block_usi = self._generateUSI()
        return [{'payerLE': receiverChildLE, 'receiverLE': senderChildLE,
                 'reporting':  swAllocationReportingDetails(swUniqueTransactionId('101ABCDEFG', block_usi),
                                                            swObligatoryReporting=True,
                                                            swReportingCounterpartyReference={'href':block_rcp})}]

    def waitForChild(self, deal):
        return self.sender.waitFor({'productType':'IRS', 'contractState': 'New-Allocation',
                                    'newStateStr': 'Released', 'swAllocatedParentTradeId': deal['dealId']})

    def assertChildDFReports(self, dealId, dvh, sender, senderChildLE, receiver, receiverChildLE):
        for who, childLE in ((sender, senderChildLE), (receiver, receiverChildLE)):
            if who.singleSided :
                continue
            # For DF the allocation children are not reported, as defaults (DNR) are always used.
            for rt in ('RT', 'PET', 'CONF', 'STATE'):
                self.assertDFReportingState(who, dealId, [], rt, (who.bic, childLE))

    def assertChildESMAReports(self, dealId, dvh, sender, senderChildLE, receiver, receiverChildLE):
        for who, childLE in ((sender, senderChildLE), (receiver, receiverChildLE)):
            if who.singleSided :
                continue
            # For ESMA the allocation children are CONF reported if reporting preferences say so
            self.assertESMAReportingState(who, dealId, [], 'STATE:PTC', childLE)
            self.assertESMAReportingState(who, dealId, ['NTR'] if who.isESMAObligated() else [], 'STATE:CONF', childLE)

    def assertChildHKMAReports(self, dealId, dvh, sender, senderChildLE, receiver, receiverChildLE):
        for who, childLE in ((sender, senderChildLE), (receiver, receiverChildLE)):
            if who.singleSided :
                continue
            # For HKMA the allocation children are CONF reported if reporting preferences say so
            self.assertHKMAReportingState(who, dealId, [], 'STATE:PTC', childLE)
            self.assertHKMAReportingState(who, dealId, ['NTR'] if who.isHKMAObligated() else [], 'STATE:CONF', childLE)

    def assertChildJFSAReports(self, dealId, dvh, sender, senderChildLE, receiver, receiverChildLE):
        for who, childLE in ((sender, senderChildLE), (receiver, receiverChildLE)):
            if who.singleSided :
                continue
            # For JFSA the allocation children are CONF reported if reporting preferences say so
            self.assertJFSAReportingState(who, dealId, [], 'STATE:PTC', childLE)
            self.assertJFSAReportingState(who, dealId, ['NTR'] if who.isJFSAObligated() else [], 'STATE:CONF', childLE)

    @gen_curried_tests(case=cases, numAmendments=[0, 1, 2])
    def testAllocation(self, case, numAmendments):
        """Test allocation scenarios for a single deal type and all LE combinations"""
        self.sender.bic, senderChildLE, self.receiver.bic, receiverChildLE, isReported, childReported = case
        prefix = self.community_prefix
        senderChildLE, receiverChildLE = prefix + 'BK' + senderChildLE, prefix + 'BK' + receiverChildLE
        self.setRCP(self.sender, self.receiver)
        # 3 cases: 0=Direct to Allocated, 1=Direct->Amend to Allocated, 2=Direct->Amend->Amend to Allocated
        # Note that in DF, the reporting agreements are taken from the block parent and so the child is
        # always reported as the parent (in contrast to ODRF where the childs LE<->LE setup determines this).
        allocations = self.getAllocations(receiverChildLE, senderChildLE)
        with SetDFData(self, every='Yes if RCP', everyESMA='Yes if ESMA', everyHKMA='Yes if HKMA', everyJFSA='Yes if JFSA', reportableHKMA=True):
            if numAmendments > 0:
                deal = CompleteDirectDeal(self.sender, self.receiver, self.path, **self.fnArgs())
                if numAmendments > 1:
                    # Perform an initial amendment to the economics before amending to allocated.
                    deal = CompleteAmendment(self.sender, self.receiver, deal['sender'], self.path, **self.fnArgs(makeId=False))
                extArgs = self.extArgs({'allocations':allocations}, makeId=False)
                deal = CompleteAmendment(self.sender, self.receiver, deal['sender'], self.path, **extArgs)
            else:
                extArgs = self.extArgs({'allocations':allocations})
                deal = CompleteDirectDeal(self.sender, self.receiver, self.path, **extArgs)

            # Wait for the child deal to be created before checking the reporting status,
            # to ensure the async allocation has completed.
            n = self.waitForChild(deal)
            # Check the parent.
            # For ODRF, If sent initially as allocated, it should not be reported.
            # If it was amended into an allocation,  it must have been exited if it was reported.
            parentReported = isReported and numAmendments > 0
            expected = "SSE" if numAmendments > 1 else "SE"
            self.assertBilateralLEReportingState(self.sender, self.receiver, deal['dealId'], expected, parentReported, GTR)
            for who in (self.sender, self.receiver):
                # For DF, the parent trade is RT|PET|CONF NEW TRADE reported.
                # If amended prior to the amend-to-allocated, that amend is RT|STATE NEW TRADE reported.
                # If amended-to-allocated, that amendment is not RT reported.
                #rt_expected = ['NTR','NAM'] if numAmendments > 1 else ['NTR']
                #self.assertDFReportingState(who, deal['dealId'], rt_expected if who.reporting else [], 'RT')
                #self.assertDFReportingState(who, deal['dealId'], ['NTR'] if who.reporting else [], 'PET')
                #self.assertDFReportingState(who, deal['dealId'], ['NTR'] if who.reporting else [], 'CONF')
                ## For DF, each of any prior amendment and the amend-to-allocated give 2 STATE NEW AMEND.
                #state_expected = ['NAM','NAM'] * numAmendments if who.reporting and who == self.sender else ['NAM'] * numAmendments if who.reporting else []
                #self.assertDFReportingState(who, deal['dealId'], state_expected, 'STATE')

                ## For ESMA, the block trade is PTC|CONF NEW TRADE reported.
                expectedESMA = ['NTR'] * (1 + numAmendments)
                self.assertESMAReportingState(who, deal['dealId'], expectedESMA if who == self.sender and who.isVisible() else [], 'STATE:PTC')
                #self.assertESMAReportingState(who, deal['dealId'], expectedESMA if who.isVisible() else [], 'STATE:CONF')

                # For HKMA, the block trade is not reported.

                # For JFSA, the block trade is not reported so we expect a Cancel on amend to allocated.
                expectedJFSA = ['NTR'] * numAmendments
                if numAmendments > 0:
                    expectedJFSA += ['CTR']
                self.assertJFSAReportingState(who, deal['dealId'], expectedJFSA if who == self.sender and who.isVisible() else [], 'STATE:PTC')
                self.assertJFSAReportingState(who, deal['dealId'], expectedJFSA if who.isVisible() else [], 'STATE:CONF')

            # Check the child
            self.sender.bic, self.receiver.bic = senderChildLE, receiverChildLE
            self.assertBilateralLEReportingState(self.sender, self.receiver, n['dealId'], "S", childReported, GTR)
            self.sender.bic, _, self.receiver.bic, _, _, _ = case
            self.setRCP(self.sender, self.receiver)
            args = (n['dealId'], n['dvh'], self.sender, senderChildLE, self.receiver, receiverChildLE)
            self.assertChildDFReports(*args)
            self.assertChildESMAReports(*args)
            self.assertChildHKMAReports(*args)
            self.assertChildJFSAReports(*args)

            # First time around, check that the allocation children get the correct USI
            if case == cases[0]:
                for ver in (swig_pyapi.SWML_3_1, swig_pyapi.SWML_4_2):
                    swdml = Parse(self.sender.DealGetSWDML(ver, n['dvh']))
                    for k,v in (('swIssuer', allocations[0]['reporting'].swUniqueTransactionId.swIssuer),
                                ('swTradeId', allocations[0]['reporting'].swUniqueTransactionId.swTradeId)):
                        self.assertEqual(GetValue(swdml, '//swml:swUniqueTransactionId/fpml:'+k), v)


    sscases = make_test_cases(
        fields=[  'Sender', 'Snd/child', 'Receiver', 'Rec/child', 'Reported', 'ChildReported'],
        cases=[ ( 'A_REP',  'A_REP',     'A_REP',    'A_REP',      True,       True  ), ])
                # ( 'A_REP',  'A_REP',     'B_REP',    'B1',         True,       False ),
                # ( 'A_REP',  'A_REP',     'B1',       'B_REP',      False,      True  ),
                # ( 'A_REP',  'A_REP',     'B1',       'B1',         False,      False ),
                # ( 'A_REP',  'A1',        'B_REP',    'B_REP',      True,       False ),
                # ( 'A_REP',  'A1',        'B_REP',    'B1',         True,       False ),
                # ( 'A_REP',  'A1',        'B1',       'B_REP',      False,      False ),
                # ( 'A_REP',  'A1',        'B1',       'B1',         False,      False ),
                # ( 'A1',     'A_REP',     'B_REP',    'B_REP',      False,      True  ),
                # ( 'A1',     'A_REP',     'B_REP',    'B1',         False,      False ),
                # ( 'A1',     'A_REP',     'B1',       'B_REP',      False,      True  ),
                # ( 'A1',     'A_REP',     'B1',       'B1',         False,      False ),
                # ( 'A1',     'A1',        'B_REP',    'B_REP',      False,      False ),
                # ( 'A1',     'A1',        'B_REP',    'B1',         False,      False ),
                # ( 'A1',     'A1',        'B1',       'B_REP',      False,      False ),
                # ( 'A1',     'A1',        'B1',       'B1',         False,      False ),
                # ( 'A_JFRS', 'A_JFRS',    'B_JFRS',   'B_JFRS',     False,      False ),
#    ])

    # stripped down test case for MWDEV-35960
    @gen_curried_tests(case=sscases, numAmendments=[1])
    def testAllocationSingleSided(self, case, numAmendments):
        self.sender.bic, senderChildLE, self.receiver_ss.bic, receiverChildLE, isReported, childReported = case
        prefix = self.community_prefix
        senderChildLE, receiverChildLE = prefix + 'BK' + senderChildLE, prefix + 'SS' + receiverChildLE + '_SSP'
        self.setRCP(self.sender, self.receiver_ss)
        # 3 cases: 0=Direct to Allocated, 1=Direct->Amend to Allocated, 2=Direct->Amend->Amend to Allocated
        # Note that in DF, the reporting agreements are taken from the block parent and so the child is
        # always reported as the parent (in contrast to ODRF where the childs LE<->LE setup determines this).
        allocations = self.getAllocations(receiverChildLE, senderChildLE)
        with SetDFData(self, every='Yes if RCP', everyESMA='Yes if ESMA', everyHKMA='Yes if HKMA', everyJFSA='Yes if JFSA', reportableHKMA=True):
            self.sender.pd.swOffPlatformVerificationType='Electronic'
            self.sender.pd.swOffPlatformConfirmationType='Electronic'
            if numAmendments > 0:
                deal = CompleteDirectDeal(self.sender, self.receiver_ss, self.path, **self.extArgs({'override': SetManualConf}))
                if numAmendments > 1:
                    # Perform an initial amendment to the economics before amending to allocated.
                    deal = CompleteAmendment(self.sender, self.receiver_ss, deal['sender'], self.path, **self.extArgs({'override': SetManualConf},makeId=False))
                extArgs = self.extArgs({'allocations':allocations,'override': SetManualConf}, makeId=False)
                deal = CompleteAmendment(self.sender, self.receiver_ss, deal['sender'], self.path, **extArgs)
            else:
                extArgs = self.extArgs({'allocations':allocations, 'override': SetManualConf})
                deal = CompleteDirectDeal(self.sender, self.receiver_ss, self.path, **extArgs)

            # Wait for the child deal to be created before checking the reporting status,
            # to ensure the async allocation has completed.
            n = self.waitForChild(deal)
            # Check the parent.
            # For ODRF, If sent initially as allocated, it should not be reported.
            # If it was amended into an allocation,  it must have been exited if it was reported.
            parentReported = isReported and numAmendments > 0
            expected = "SSE" if numAmendments > 1 else "SE"
            #self.assertBilateralLEReportingState(self.sender, self.receiver_ss, deal['dealId'], expected, parentReported, GTR)
            for who in (self.sender, ): #self.receiver_ss):
                # For DF, the parent trade is reported as RT|PET|CONF NEW TRADE reported.
                # If amended prior to the amend-to-allocated, that amend is RT|STATE NEW TRADE reported.
                # If amended-to-allocated, that amendment is not RT reported.
                rt_expected = ['NTR','NAM'] if numAmendments > 1 else ['NTR']
                self.assertDFReportingState(who, deal['dealId'], rt_expected if who.reporting else [], 'RT')
                self.assertDFReportingState(who, deal['dealId'], ['NTR'] if who.reporting else [], 'PET')
                self.assertDFReportingState(who, deal['dealId'], ['NTR'] if who.reporting else [], 'CONF')
                # For DF, each of any prior amendment and the amend-to-allocated give 2 STATE NEW AMEND.
                state_expected = ['NAM','NAM'] * numAmendments if who.reporting and who == self.sender else ['NAM'] * numAmendments if who.reporting else []
                # FIXME
                #self.assertDFReportingState(who, deal['dealId'], state_expected, 'STATE')

                # For ESMA, the block trade is PTC|CONF NEW TRADE reported.
                expectedESMA = ['NTR'] * (1 + numAmendments)
                self.assertESMAReportingState(who, deal['dealId'], expectedESMA if who == self.sender and who.isVisible() else [], 'STATE:PTC')
                self.assertESMAReportingState(who, deal['dealId'], expectedESMA if who.isVisible() else [], 'STATE:CONF')

                # For HKMA, the block trade is NOT reported.
                expectedHKMA = ['NTR'] * (numAmendments)
                self.assertHKMAReportingState(who, deal['dealId'], expectedHKMA if who == self.sender and who.isVisible() else [], 'STATE:PTC')
                self.assertHKMAReportingState(who, deal['dealId'], expectedHKMA if who.isVisible() else [], 'STATE:CONF')

                # For JFSA, the block trade is not reported so we expect a Cancel on amend to allocated.
                expectedJFSA = ['NTR'] * numAmendments
                if numAmendments > 0:
                    expectedJFSA += ['CTR']
                self.assertJFSAReportingState(who, deal['dealId'], expectedJFSA if who == self.sender and who.isVisible() else [], 'STATE:PTC')
                self.assertJFSAReportingState(who, deal['dealId'], expectedJFSA if who.isVisible() else [], 'STATE:CONF')

            # Check the child
            self.sender.bic, self.receiver_ss.bic = senderChildLE, receiverChildLE
            ## FIXME
            #self.assertBilateralLEReportingState(self.sender, self.receiver_ss, n['dealId'], "S", childReported, GTR)
            self.sender.bic, _, self.receiver_ss.bic, _, _, _ = case
            self.setRCP(self.sender, self.receiver_ss)
            args = (n['dealId'], n['dvh'], self.sender, senderChildLE, self.receiver_ss, receiverChildLE)
            self.assertChildDFReports(*args)
            self.assertChildESMAReports(*args)
            self.assertChildHKMAReports(*args)
            self.assertChildJFSAReports(*args)

            # First time around, check that the allocation children get the correct USI
            if case == self.sscases[0]:
                for ver in (swig_pyapi.SWML_3_1, swig_pyapi.SWML_4_2):
                    swdml = Parse(self.sender.DealGetSWDML(ver, n['dvh']))
                    for k,v in (('swIssuer', allocations[0]['reporting'].swUniqueTransactionId.swIssuer),
                                ('swTradeId', allocations[0]['reporting'].swUniqueTransactionId.swTradeId)):
                        self.assertEqual(GetValue(swdml, '//swml:swUniqueTransactionId/fpml:'+k), v)

    def testAllocationToNonDF(self):
        """Test allocation deal where the recipient is does not provide DF info in SWDML"""

        self.sender.bic, senderChildLE, self.receiver.bic, receiverChildLE, = 'A_REP', 'A_REP',   'B1', 'B1'
        prefix = self.community_prefix
        senderChildLE, receiverChildLE = prefix + 'BK' + senderChildLE, prefix + 'BK' + receiverChildLE
        self.setRCP(self.sender, self.receiver)

            # Force the recipient to affirm with no DF info
        with SetCapability(self.receiver, swig_pyapi.SW_CAP_INCLUDE_REPORTING_INFO_SWML, 0):
            with SetDFData(self, every='Yes if RCP'):
                # A submits as the RCP, B affirms without providing any DF info.
                extArgs = self.extArgs({'allocations':self.getAllocations(receiverChildLE, senderChildLE), 'affirmWithSwdml':True})
                deal = CompleteDirectDeal(self.sender, self.receiver, self.path, **extArgs)

                # Wait for the child deal to be created before checking the reporting status,
                # to ensure the async allocation has completed.
                n = self.waitForChild(deal)
                self.assertChildDFReports(n['dealId'], n['dvh'], self.sender, senderChildLE, self.receiver, receiverChildLE)

    def testMWDEV39536(self):
        """Test <swDestination> is recalculated in its child trade due to different LE (ESMA only)"""
        """Re-calculation should be triggered in child trades"""

        jurisdiction = 'ESMA'
        xpath = "//swml:swPrivateTradeEventReportingDetails/swml:swPartyReportingRegimeInformation[swml:swJurisdiction='" + jurisdiction + "']/descendant::swml:swReportTo/swml:swRoute/swml:swDestination"

        self.sender.bic, senderChildLE, self.receiver.bic, receiverChildLE, = 'A_REP', 'A_REP',   'B_REP', 'B_REP'
        prefix = self.community_prefix
        senderChildLE, receiverChildLE = prefix + 'BK' + senderChildLE, prefix + 'BK' + receiverChildLE
        self.setRCP(self.sender, self.receiver)

        with SetDFData(self, every='Do Not Report', everyESMA='Yes if ESMA'):
            extArgs = self.extArgs({'allocations':self.getAllocations(receiverChildLE, senderChildLE)})
            deal = CompleteDirectDeal(self.sender, self.receiver, self.path, **extArgs)

            # Should have a default value for "Destination TR" for both parties
            swml = Parse(self.sender.DealGetSWML(swig_pyapi.SWML_4_2, deal['sender']))
            self.assertTrue(HasNode(swml, xpath))
            desTRAPar = GetValue(swml, xpath)
            swml = Parse(self.receiver.DealGetSWML(swig_pyapi.SWML_4_2, deal['receiver']))
            self.assertTrue(HasNode(swml, xpath))
            desTRBPar = GetValue(swml, xpath)

            # Wait for the child deal to be created before checking the reporting status,
            # to ensure the async allocation has completed.
            child = self.waitForChild(deal)

            # By default (Re-calculation) should be empty for "Destination TR"
            swml = Parse(self.sender.DealGetSWML(swig_pyapi.SWML_4_2, child['dvh']))
            self.assertFalse(HasNode(swml, xpath))

if __name__ == "__main__":
    RunTestsIfEnabled()

