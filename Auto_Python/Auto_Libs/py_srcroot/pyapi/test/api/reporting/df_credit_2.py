"""API test script for Credit DF"""

from reporting_base import *
from credit_base import *
from pyapi.swxml import *
from pyapi.deal import (CompleteMatchDeal, CompleteSubmittedMatchDeal, CompleteBrokeredDeal,
    CompleteSubmittedDeal)
from pyapi.mwxml.mwswTradeEventReportingDetails import *

class TestDFCredit2(CreditReportingBase):

    community_id = 4
    users_config = {
        'mcas': ['CDS Index'],
        'credit_reporting_les': True,
        'ai_users': ['sender_ai', 'receiver_ai']
    }
    users = { 'sender_ai':   'bankAdapi1',
              'sender':      'bankAdapi2',
              'receiver_ai': 'bankBdapi1',
              'receiver':    'bankBdapi2',
              'broker':      'brokerAbr1'
              }

    CDS_INDEX =  '{{sample_trades/valid/swdml/4.9/CDS_Index/CDSIndexTranche_iTraxx_Asia_ex-Japan_Series_Number_2_Version_1.xml.swdml.xml}}'
    BROKERED_CDS_INDEX =  '{{sample_trades/valid/swbml/4.6/CDS_Index/Bug38092_SWBML4-6_CDSIndex_ExMode.xml.swbml.xml}}'
    CDS_MATRIX = '{{sample_trades/valid/swdml/4.9/CDS_Matrix/CDSMatrix_StandardJapanCorporate_5Y_WithCalcAgentCenter.xml.swdml.xml}}'
    CDS_MASTER = '{{sample_trades/valid/swdml/4.9/CDS_Master/CDSMaster_StandardNorthAmericanCorporate_WithAddTerm.xml.swdml.xml}}'
    CDS_INDEX_ALLOC =  '{{sample_trades/valid/swdml/4.9/CDS_Index/SWDML_4_9_CDSIndex_Alloc_USD_iTraxx_Asia_IA.xml.swdml.xml}}'

    sample_trades = [CDS_INDEX]#, CDS_MATRIX, CDS_MASTER]

    def assertDFReportingStateAll(self, who, deal_id, expected, warn_only=False):
        for k in expected:
            self.assertDFReportingState(who, deal_id, expected[k], k)

    def _setDFInfo(self, rcp_on, unreverseRCP=False):
        """ set the rcp party on or off in the static DF object """
        def override(swdml):
            xpath_rri = '//swml:SWDML/swml:swTradeEventReportingDetails/swml:swReportingRegimeInformation[swml:swJurisdiction="DoddFrank"]/swml:'
            if rcp_on:
                swdml = SetValue(swdml, xpath_rri+'swObligatoryReporting', 'true')
                swdml = SetAttribute(swdml, xpath_rri+'swReportingCounterpartyReference', 'href', 'partyA')
            else:
                swdml = SetValue(swdml, xpath_rri+'swObligatoryReporting', 'false')
                swdml = RemoveNode(swdml, xpath_rri+'swReportingCounterpartyReference')
            if unreverseRCP:
                # RCP is already correctly set above, so undo reversing done by swxml.ReverseDeal
                swdml = ReverseDeal(swdml, tags=[('swReportingCounterpartyReference', None)])
            return swdml
        return override

    def _setRCP(self, sender_rcp):
        """ set the RCP state up and set OPV if required """
        if (sender_rcp):
            self.setRCP(self.sender_ai, self.receiver_ai)
        else:
            self.setRCP(self.receiver_ai, self.sender_ai)

    def _doTestMatchingReport(self, sender_rcp, set_opv, first_survived_first_exp, first_survived_second_exp, second_survived_first_exp, second_survived_second_exp):
        """ run a matching trade with the request RCP/OPV. Check the reporting status against the expected """
        # make sure we're receiving notifications from matches
        self.receiver_ai.SetCapability(swig_pyapi.SW_CAP_MATCHINFO_NOTIFICATIONS, 1)
        # two sets of results required depending on which survived
        # LE ending with REP is configured for reporting
        self.sender_ai.bic, self.receiver_ai.bic = 'A_CREP', 'B_CREP'
        # sets the reporting counterparty
        self._setRCP(sender_rcp)
        # sets up the users with private data with the requested setting and resets it once out of scope
        with SetDFData(self, every='Yes if RCP', opv='Electronic' if set_opv else None):
            def flakyFixAttempt(who, dvh, swdml, **kwargs):
                if who != self.sender_ai: return dvh
                dealId, _, _, _ = self.sender_ai.DealGetIDVersionsAndSide(dvh)
                # much more likely for deal_a to be survivor if we wait for notification (p4c175783)
                self.receiver_ai.waitFor({'dealId': dealId, 'newState': swig_pyapi.SWDS_MatchInfo})
                self.receiver_ai.SetCapability(swig_pyapi.SW_CAP_MATCHINFO_NOTIFICATIONS, 0)
                return dvh

            # Get the surviving deal
            kwargs = self.extArgs({'submitOnly': True})
            kwargs['overrideA'] = self._setDFInfo(sender_rcp)
            kwargs['overrideB'] = self._setDFInfo(not sender_rcp, unreverseRCP=True)
            kwargs['afterSubmit'] = flakyFixAttempt
            deal_a, deal_b = CompleteMatchDeal(self.sender_ai, self.receiver_ai, self.CDS_INDEX, **kwargs)
            deal = CompleteSubmittedMatchDeal(self.sender_ai, self.receiver_ai, deal_a, deal_b)

        # check the reporting status matches whats expected
        if deal['sentBy'] == self.sender_ai:
            exp_a, exp_b = first_survived_first_exp, first_survived_second_exp
        else:
            exp_a, exp_b = second_survived_first_exp, second_survived_second_exp
        self.assertDFReportingStateAll(self.sender_ai, deal_a['dealId'], exp_a)
        self.assertDFReportingStateAll(self.receiver_ai, deal_b['dealId'], exp_b)


    def testCreditMatchReportsRecvRCPWithOPV(self):
        """ MWDEV-30609 - test reporting from match trade with receiver as RCP, OPV = Electronic """
        self._doTestMatchingReport(False, True, # receiver is RCP, OPV set
            # first message was survivor
            {'CONF':[], 'RT':[], 'PET':[]}, # first message (sender_ai) expected reports after match (survivor)
            {'CONF':[], 'RT':['NTR'], 'PET':['NTR']}, # second message (recevier_ai) expected reports after match (withdrawn-match)
            # second message was survivor
            {'CONF':[], 'RT':[], 'PET':[]}, # first message (sender_ai) expected reports after match (withdrawn-match)
            {'CONF':[], 'RT':['NTR','NTR'], 'PET':['NTR','NTR']}) # second message (recevier_ai) expected reports after match (survivor)


    def testCreditMatchReportsRecvRCPWithoutOPV(self):
        """ test reporting from match trade with receiver as RCP, OPV is blank """
        self._doTestMatchingReport(False, False, # receiver is RCP, OPV not set
            # first message was survivor
            {'CONF':[], 'RT':[], 'PET':[]}, # first message (sender_ai) expected reports after match (survivor)
            {'CONF':[], 'RT':['NTR'], 'PET':[]}, # second message (recevier_ai) expected reports after match (withdrawn-match)
            # second message was survivor
            {'CONF':[], 'RT':[], 'PET':[]}, # first message (sender_ai) expected reports after match (withdrawn-match)
            {'CONF':[], 'RT':['NTR','NTR'], 'PET':['NTR']}) # second message (recevier_ai) expected reports after match (survivor)

    def testCreditMatchReportsSendRCPWithOPV(self):
        """ test reporting from match trade with sender as RCP, OPV = Electronic """
        self._doTestMatchingReport(True, True, # sender is RCP, OPV set
            # first message was survivor
            {'CONF':[], 'RT':['NTR','NTR'], 'PET':['NTR','NTR']}, # first message (sender_ai) expected reports after match (survivor)
            {'CONF':[], 'RT':[], 'PET':[]}, # second message (recevier_ai) expected reports after match (withdrawn-match)
            # second message was survivor
            {'CONF':[], 'RT':['NTR'], 'PET':['NTR']}, # first message (sender_ai) expected reports after match (withdrawn-match)
            {'CONF':[], 'RT':['NTR'], 'PET':['NTR']}) # second message (recevier_ai) expected reports after match (survivor)

    def testCreditMatchReportsSendRCPWithoutOPV(self):
        """ MWDEV-30313 - test reporting from match trade with sender as RCP, OPV is blank """
        self._doTestMatchingReport(True, False, # sender is RCP, OPV blank
            # first message was survivor
            {'CONF':[], 'RT':['NTR','NTR'], 'PET':['NTR']}, # first message (sender_ai) expected reports after match (survivor)
            {'CONF':[], 'RT':[], 'PET':[]}, # second message (recevier_ai) expected reports after match (withdrawn-match)
            # second message was survivor
            {'CONF':[], 'RT':['NTR'], 'PET':[]}, # first message (sender_ai) expected reports after match (withdrawn-match)
            {'CONF':[], 'RT':[], 'PET':['NTR']}) # second message (recevier_ai) expected reports after match (survivor)

    @gen_curried_tests(trade=sample_trades)
    def testStandardWorkflowWithdraw_RCP_A(self, trade):
        """ Test withdraw generates a cancel if the withdrawing party is the RCP """
        sender, receiver = self.sender, self.receiver
        assertAll = self.assertDFReportingStateAll
        sender.bic, receiver.bic = 'A_CREP', 'B_CREP'
        self.setRCP(sender, receiver)

        with SetDFData(self, every='Yes if RCP', opv='Electronic'):
            # Party A submits and withdraws
            deal = CompleteDirectDeal(self.sender, self.receiver, trade, **self.extArgs({'submitOnly': True}))
            deal['sender'] = self.sender.DealWithdraw(deal['sender'])
            # Submit should generate 'New Trade' RT PET reports by correct side
            # Withdraw should generate 'Cancel Trade' RT reports by correct side
            assertAll(self.sender, deal['dealId'], {'RT':['NTR','CTR'], 'PET':['NTR','CTR'], 'CONF':[]})
            assertAll(self.receiver, deal['dealId'], {'RT':[], 'PET':[], 'CONF':[]})

            # Party A submits and Party B withdraws
            deal = CompleteDirectDeal(self.sender, self.receiver, trade, **self.extArgs({'submitOnly': True}))
            deal['receiver'] = self.receiver.DealPickup(deal['receiver'], self.receiver.pd)
            deal['receiver'] = self.receiver.DealWithdraw(deal['receiver'])
            # Cancel report should be generated only after RCP party acknowledges the deal. Is that true???
            deal['sender'] = sender.waitFor({'dealId':deal['dealId'], 'newStateStr':'Withdrawn'})['dvh']
            deal['sender'] = sender.DealAcknowledge(deal['sender'])
            assertAll(sender, deal['dealId'], {'RT':['NTR','CTR'], 'PET':['NTR','CTR'], 'CONF':[]})
            assertAll(receiver, deal['dealId'], {'RT':[], 'PET':[], 'CONF':[]})

    @gen_curried_tests(trade=sample_trades)
    def testStandardWorkflowWithdraw_RCP_B(self, trade):
        """ Test withdraw generates no reports if the withdrawing party is not the RCP """
        self.sender.bic, self.receiver.bic = 'A_CREP', 'B_CREP'
        self.setRCP(self.receiver, self.sender)

        with SetDFData(self, every='Yes if RCP'):
            # Party A submits and withdraws
            # OffPlatformVerification set to 'Blank' by default
            deal = CompleteDirectDeal(self.sender, self.receiver, trade, **self.extArgs({'submitOnly': True}))
            deal['sender'] = self.sender.DealWithdraw(deal['sender'])
            # No reports should be generated if sender is not ReportingCounterParty
            self.assertDFReportingStateAll(self.sender, deal['dealId'], {'RT':[], 'PET':[], 'CONF':[]})
            self.assertDFReportingStateAll(self.receiver, deal['dealId'], {'RT':[], 'PET':[], 'CONF':[]})

        with SetDFData(self, every='Yes if RCP', opv='Electronic'):
            # Party A submits and Party B withdraws
            deal = CompleteDirectDeal(self.sender, self.receiver, trade, **self.extArgs({'submitOnly': True}))
            deal['receiver'] = self.receiver.DealPickup(deal['receiver'], self.receiver.pd)
            deal['receiver'] = self.receiver.DealWithdraw(deal['receiver'])
            deal['sender'] = self.sender.waitFor({'dealId':deal['dealId'], 'newStateStr':'Withdrawn'})['dvh']
            deal['sender'] = self.sender.DealAcknowledge(deal['sender'])
            # No reports should be generated if sender is not ReportingCounterParty
            self.assertDFReportingStateAll(self.sender, deal['dealId'], {'RT':[], 'PET':[], 'CONF':[]})
            self.assertDFReportingStateAll(self.receiver, deal['dealId'], {'RT':[], 'PET':[], 'CONF':[]})

    @gen_curried_tests(trade=sample_trades)
    def testMatchingWorkflowWithdraw_RCP_A(self, trade):
        """ Test withdraw generates a cancel if the withdrawing party is the RCP """
        sender, receiver = self.sender_ai, self.receiver_ai
        sender.bic, receiver.bic = 'A_CREP', 'B_CREP'
        self.setRCP(sender, receiver)

        with SetDFData(self, every='Yes if RCP', opv='Electronic'):
            # Party A submits and deletes a matching trade
            deal = CompleteDirectDeal(sender, receiver, trade, **self.extArgs({'submitOnly': True}))
            deal['sender'] = sender.MatchDelete(deal['sender'])
            # Submit should generate 'New Trade' RT and PET reports by correct side
            # MatchDelete should generate 'Cancel Trade' RT and PET reports by correct side
            assertAll = self.assertDFReportingStateAll
            assertAll(sender, deal['dealId'], {'RT':['NTR', 'CTR'], 'PET':['NTR', 'CTR'], 'CONF':[]})
            assertAll(receiver, deal['dealId'], {'RT':[], 'PET':[], 'CONF':[]})

    @gen_curried_tests(trade=sample_trades)
    def testMatchingWorkflow_RCPSubmitsWithoutUSI(self, trade):
        """ Test scenario when RCP submits a matching deal without USI name and value provided  """
        self.sender_ai.bic, self.receiver_ai.bic = 'A_CREP', 'B_CREP'
        self.setRCP(self.sender_ai, self.receiver_ai)

        with SetDFData(self, every='Do Not Report'):
            with AssertAPIError(swig_pyapi.SWERR_InvalidDeal, specifics="USI is required"):
                CompleteDirectDeal(self.sender_ai, self.receiver_ai, trade, **self.extArgs({'submitOnly': True}, addUSI=False))

    @gen_curried_tests(trade=sample_trades)
    def testMatchingWorkflowWithdraw_RCP_B(self, trade):
        """ Test withdraw generates no reports if the withdrawing party is not the RCP """
        self.sender_ai.bic, self.receiver_ai.bic = 'A_CREP', 'B_CREP'
        self.setRCP(self.receiver_ai, self.sender_ai)

        with SetDFData(self, every='Yes if RCP', opv='Electronic'):
            # Party A submits and deletes a matching trade
            deal = CompleteDirectDeal(self.sender_ai, self.receiver_ai, trade, **self.extArgs({'submitOnly': True}))
            deal['sender'] = self.sender_ai.MatchDelete(deal['sender'])
            # Submit/Delete should generate no reports
            for who in (self.sender_ai, self.receiver_ai):
                for rt in ('RT', 'PET', 'CONF'):
                    self.assertDFReportingState(who, deal['dealId'], [], rt)

    @gen_curried_tests(trade=sample_trades)
    def testMatchingWorkflowUpdate_RCP_A(self, trade):
        """ Test withdraw generates a cancel if the withdrawing party is the RCP """
        sender, receiver = self.sender_ai, self.receiver_ai
        sender.bic, receiver.bic = 'A_CREP', 'B_CREP'
        self.setRCP(sender, receiver)

        with SetDFData(self, every='Yes if RCP', opv='Electronic'):
            # Party A submits and deletes a matching trade
            deal = CompleteDirectDeal(sender, receiver, trade, **self.extArgs({'submitOnly': True}))
            swdml = Parse(sender.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['sender']))
            swdml = self._mungeNotional(swdml, self._generateNotional())
            deal['sender'] = sender.MatchUpdate(deal['sender'], swdml, PrivateData(), '')

            # Submit should generate 'New Trade' RT and PET reports
            # Two New Trade Reports are expected
            assertAll = self.assertDFReportingStateAll
            assertAll(sender, deal['dealId'], {'RT':['NTR','NTR'], 'PET':['NTR','NTR'], 'CONF':[]})
            assertAll(receiver, deal['dealId'], {'RT':[], 'PET':[], 'CONF':[]})

    def _testUnverifiedPET(self, sender_rcp, expected_send_final, expected_recv_final):
        """ check the report status after sender only has affirmed, then after receiver has affirmed, then after both have released """
        # LE ending with CREP is configured for credit reporting
        self.sender.bic, self.receiver.bic = 'A_CREP', 'B_CREP'
        # sets the reporting counterparty
        if (sender_rcp):
            self.setRCP(self.sender, self.receiver)
        else:
            self.setRCP(self.receiver, self.sender)
        # Note has to be collateralised for block trades
        with SetDFData(self, every='Yes if RCP', opv='Electronic', collateralized='Fully'):
            deal = CompleteDirectDeal(self.sender, self.receiver, self.CDS_INDEX, **self.fnArgs())
            self.assertDFReportingStateAll(self.sender, deal['dealId'], expected_send_final)
            self.assertDFReportingStateAll(self.receiver, deal['dealId'], expected_recv_final)

    def testUnverifiedPET(self):
        """ test PET sends if UnverifiedPET is configured on the LE (Reporting Preferences) """
        """ this expects ONBBKLEA_CREP to be set to unverified PET, and ONBBKLEB_CREP not to be set """
        # sender is rcp, normal trade
        self._testUnverifiedPET(True,
            {'CONF':[], 'RT':['NTR'], 'PET':['NTR','NTR']}, # sender side after release
            {'CONF':[], 'RT':[], 'PET':[]}) # receiver side after release

    @gen_curried_tests(trade=sample_trades)
    def testFullMatchingWorkflowUpdate_RCP_A_OPV_Electronic(self, trade):
        """ send two mismatched messages. update the first so it matches the second """
        sender, receiver = self.sender_ai, self.receiver_ai
        sender.bic, receiver.bic = 'A_CREP', 'B_CREP'
        self.setRCP(sender, receiver)

        with SetDFData(self, every='Yes if RCP', opv='Electronic'):
            commonNotional = self._generateNotional()
            unmatchedNotional = str(float(self._generateNotional()) + 100)
            # Party A submits and deletes a matching trade
            # Submit should generate 'New Trade' RT and PET reports
            ext = {'submitOnly': True}
            ext['override'] = lambda swdml: self._mungeNotional(swdml, unmatchedNotional)
            matchingDeal1 = CompleteDirectDeal(sender, receiver, trade, **self.extArgs(ext))

            ext['override'] = lambda swdml: self._mungeFn(swdml, commonNotional)
            matchingDeal2 = CompleteDirectDeal(receiver, sender, trade, **self.extArgs(ext))

            swdml = Parse(sender.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, matchingDeal1['sender']))
            swdml = self._mungeNotional(swdml, commonNotional)
            matchingDeal1['sender'] = sender.MatchUpdate(matchingDeal1['sender'], swdml, PrivateData(), '')
            dealIds = set([matchingDeal1['dealId'], matchingDeal2['dealId']])
            survivingDealId = sender.waitFor({'dealId': dealIds, 'newStateStr':'Released'})['dealId']

            assertAll = self.assertDFReportingStateAll
            if survivingDealId == matchingDeal2['dealId']:
                # first has initial+update, second has final
                assertAll(sender, matchingDeal1['dealId'], {'RT':['NTR','NTR'], 'PET':['NTR','NTR'], 'CONF':[]})
                assertAll(sender, matchingDeal2['dealId'], {'RT':['NTR'], 'PET':['NTR'], 'CONF':[]})
            else:
                # first has initial+update+done
                assertAll(sender, matchingDeal1['dealId'], {'RT': ['NTR']*3, 'PET':['NTR']*3, 'CONF':[]})
                assertAll(sender, matchingDeal2['dealId'], {'RT':[], 'PET':[], 'CONF':[]})
            assertAll(receiver, matchingDeal1['dealId'], {'RT':[], 'PET':[], 'CONF':[]})
            assertAll(receiver, matchingDeal2['dealId'], {'RT':[], 'PET':[], 'CONF':[]})

    def _doTestCMatchingChangeUSI(self, is_bi_change):
        """ Send a matching deal with RCP=We. Do a bi or uni USI update. Complete the match. Check the reporting status"""
        notional = self._generateNotional()
        self.sender_ai.bic, self.receiver_ai.bic = 'A_CREP', 'B1'

        # send the first side of the match
        self.setRCP(self.sender_ai, self.receiver_ai)
        with SetDFData(self, every='Yes if RCP', opv='Electronic'):
            kwargs = self.extArgs({'override': lambda swdml: self._mungeNotional(swdml, notional)})
            deal = CompleteDirectDeal(self.sender_ai, self.receiver_ai, self.CDS_INDEX, **kwargs)
            send_deal_id = deal['dealId']
            if is_bi_change:
                # send a bilateral USI update
                swdml = self.sender_ai.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
                df_base = "//swml:swTradeEventReportingDetails/swml:swReportingRegimeInformation/"
                swdml = SetValue(swdml, df_base+"swml:swUniqueTransactionId/swml:swIssuer", '103ABCDEFG')
                deal['sender'] = self.sender_ai.MatchUpdate(deal['sender'], swdml, PrivateData(), '')
            else:
                # send a unilateral USI update
                update = SinkUpdate(swPrivateData(swDFReporting(swUSINamespace='103ABCDEFG')))
                deal['sender'] = self.sender_ai.DealUpdate(deal['sender'], update)

            rt = self.assertDFReportingState(self.sender_ai, deal['dealId'], ['NTR','CTR','NTR'], 'RT')
            pet = self.assertDFReportingState(self.sender_ai, deal['dealId'], ['NTR','CTR','NTR'], 'PET')
            self.assertDFReportingState(self.sender_ai, deal['dealId'], [], 'CONF')

            self.assertEquals([i['IDContext'] for i in rt], ['101ABCDEFG'] * 2 + ['103ABCDEFG'])
            self.assertEquals([i['IDContext'] for i in pet], ['101ABCDEFG'] * 2 + ['103ABCDEFG'])


        # send the second side of the match
        self.sender_ai.bic, self.receiver_ai.bic = 'A_CREP', 'B1'
        self.setRCP(self.sender_ai, self.receiver_ai)
        with SetDFData(self, every='Yes if RCP', opv='Electronic'):
            kwargs = self.extArgs({'override': lambda swdml: self._mungeFn(swdml, notional)})
            deal = CompleteDirectDeal(self.receiver_ai, self.sender_ai, self.CDS_INDEX, **kwargs)
            recv_deal_id = deal['dealId']

        # wait for the match
        n = self.sender_ai.waitFor({'dealId':set({send_deal_id, recv_deal_id}), 'newStateStr':'Done'})
        survivor_deal_id = n['dealId']
        m = self.receiver_ai.waitFor({'dealId':survivor_deal_id, 'newStateStr':'Done'})

        # check the reporting state again
        seq = ['NTR','CTR','NTR','NTR'] if survivor_deal_id == send_deal_id else ['NTR']
        rt = self.assertDFReportingState(self.sender_ai, survivor_deal_id, seq, 'RT', cache=False)
        pet = self.assertDFReportingState(self.sender_ai, survivor_deal_id, seq, 'PET', cache=False)
        self.assertDFReportingState(self.sender_ai, survivor_deal_id, [], 'CONF', cache=False)

        if survivor_deal_id == send_deal_id:
            self.assertEquals([i['IDContext'] for i in rt], ['101ABCDEFG'] * 2 + ['103ABCDEFG'] * 2)
            self.assertEquals([i['IDContext'] for i in pet], ['101ABCDEFG'] * 2 + ['103ABCDEFG'] * 2)
        else:
            self.assertEquals([i['IDContext'] for i in rt], ['101ABCDEFG'])
            self.assertEquals([i['IDContext'] for i in pet], ['101ABCDEFG'])

    def testCMatchingChangeUniUSI(self):
        """ Send a matching deal with RCP=We. Do a unilateral USI update. Complete the match. Check the reporting status """
        self._doTestCMatchingChangeUSI(False)

    def testCMatchingChangeBiUSI(self):
        """ Send a matching deal with RCP=We. Do a bilateral USI update. Complete the match. Check the reporting status """
        self._doTestCMatchingChangeUSI(True)

    def testCStandardChangeUniUSI(self):
        """ RCP submits, pulls, uniamends the USI then deal is taken to done """
        self.sender.bic, self.receiver.bic = 'A_CREP', 'B_CREP'
        self.setRCP(self.sender, self.receiver)

        with SetDFData(self, every='Yes if RCP', opv='Electronic', collateralized='Fully'):
            deal = CompleteDirectDeal(self.sender, self.receiver, self.CDS_INDEX, **self.extArgs({'submitOnly': True}))
            deal['sender'] = self.sender.DealPull(deal['sender'])
            update = SinkUpdate(swPrivateData(swDFReporting(swUSINamespace='103ABCDEFG')))
            deal['sender'] = self.sender.DealUpdate(deal['sender'], update)
            deal['sender'] = self.sender.DealAffirm(deal['sender'], '', PrivateData(), '')
            deal = CompleteSubmittedDeal(self.sender, self.receiver, deal['sender'])

            rt = self.assertDFReportingState(self.sender, deal['dealId'], ['NTR','CTR','NTR','NTR'], 'RT')
            pet = self.assertDFReportingState(self.sender, deal['dealId'], ['NTR','CTR','NTR','NTR','NTR'], 'PET')
            self.assertDFReportingState(self.sender, deal['dealId'], [], 'CONF')

            self.assertEquals([i['IDContext'] for i in rt], ['101ABCDEFG'] * 2 + ['103ABCDEFG'] * 2)
            self.assertEquals([i['IDContext'] for i in pet], ['101ABCDEFG'] * 2 + ['103ABCDEFG'] * 3)

    def affirmWithDF(self, who, dvh, swdml):
        if who != self.sender:
            return swdml
        self.dfinfo = deepcopy(self.DFINFO)
        self.dfinfo.swReportingRegimeInformation.swUniqueTransactionId.swTradeId = self.usi
        swdml = RemoveNode(swdml, '//swml:swTradeEventReportingDetails')
        return ImportFragmentAfter(swdml, '//swml:swLongFormTrade', self.dfinfo, namespace='swml')

    @disabled("See MWDEV-38424")
    def testBrokeredUnverified(self):
        """ send a brokered trade where RCP has unverified PET=true """
        # broker submits to dealers, sender is configured in static with unverified pet
        self.sender.bic, self.receiver.bic = 'A_URCP', 'B_CREP'
        self.setRCP(self.sender, self.receiver)
        self.usi = self._generateUSI()
        self.DFINFO.swReportingRegimeInformation.swUniqueTransactionId.swTradeId = self.usi
        with SetDFData(self, every='Yes if RCP', brokered=True):
            args = {'affirmWithSwdml':self.affirmWithDF}
            deal = CompleteBrokeredDeal(self.broker, self.sender, self.receiver, self.BROKERED_CDS_INDEX, **args)
            for rt in ('RT', 'PET', 'CONF'):
                self.assertDFReportingState(self.sender, deal['dealId'], [] if rt == 'CONF' else ['NTR'], rt)

    @gen_curried_tests(case=midMarketPriceCases)
    def testBusinessConduct(self, case):
        """ Test new business conduct capability (Mid Market Price)"""
        typ, ccy, price = case

        self.sender.bic, self.receiver.bic = 'A_CREP', 'B_CREP'
        self.setRCP(self.sender, self.receiver)

        with SetCapability(self.sender, swig_pyapi.SW_CAP_INCLUDE_BUSINESS_CONDUCT_DETAILS_SWML):
            with SetDFData(self, every='Yes if RCP', opv='Electronic'):
                addPrice = lambda swdml: self.addMMPrice(swdml, self.makeMidMarketPrice(price, typ, ccy))
                noPrice = lambda swdml : swdml
                deal = CompleteDirectDeal(self.sender, self.receiver, self.CDS_INDEX, **self.extArgs({'override': noPrice if typ is None else addPrice}))
                swdml = self.sender.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
                self.verifyMMPrice(swdml, price, typ, ccy)

if __name__ == "__main__":
    RunTestsIfEnabled()
