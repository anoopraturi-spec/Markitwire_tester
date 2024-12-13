"""API test script for Dodd Frank Equities """

from pyapi.mwxml.mwcancellation import cancellation
from pyapi.mwxml.mwDealInfoQuery import *
from pyapi.swxml import Parse, GetValue, SetValue, GeneratePositionChangeXML, EvalXPath, GetAttribute, GetNode, SetAttribute
from pyapi.mwxml.mwExercise import GetEquityExerciseXml
from pyapi.mwxml.mwadditionalPayment import MakeAdditionalPayment
from pyapi.mwxml.mwExit import Exit
from pyapi.deal import CompleteSubmittedDeal, CompletePostTradeEvent
from pyapi.mwxml.mwswBusinessConductDetails import *
from pyapi.mwxml.mwswAllocations import *
from reporting_base import *
from equities_base import *

cases = make_test_cases(
    fields=[  'Sender',  'Receiver',  'isReported' ],
    cases=[ ( 'A_EQRP',  'B_EQRP',     True  ), # NB: Must be first case
            ( 'A_EQRP',  'B1',         False ),
            ( 'A1',      'B1',         False ),
            ( 'A1',      'B_EQRP',     False )])

opv_cases = ['', 'Electronic', 'NonElectronic']

position_change_deals = make_test_cases(
    fields=[ 'path', 'regime' ],
    cases=[
        ('{{sample_trades/valid/swdml/4.9/Equity_Index_Swap/EIS_2004_SnP500_USDSett.xml.swdml.xml}}', 'DF'),
        ('{{sample_trades/valid/swdml/4.9/Index_Variance_Swap/4.9_IVS_KRW_fxFeature.xml.swdml.xml}}', 'DF ODRF'),
        ('{{sample_trades/valid/swdml/4.9/Equity_Index_Option/4.9_EIO_Eligible_For_Reporting.xml.swdml.xml}}', 'DF ODRF'),
        ])

deals = make_test_cases(
    fields=[ 'path', 'regime' ],
    cases=position_change_deals+[
        ('{{sample_trades/valid/swdml/4.9/Index_Dividend_Swap/4.9_IDS_AmericasPrivate.xml.swdml.xml}}', 'DF'),
        ])

full_termination_deals = make_test_cases(
    fields=[ 'path', 'regime' ],
    cases=position_change_deals+[ ## add extra case for AEJ test
        ('{{sample_trades/valid/swdml/4.9/Equity_Index_Swap/4.9_EIS_CNY_AEJ2005_DF.xml.swdml.xml}}', 'DF')
        ])

class TestEquitiesDF_1(EquitiesReportingBase):

    community_id = 6
    users_config = {
        'permissions': ['SingleSidedDeal.Trade'],
        'mcas': ['Equity Index Swap', 'Equity Index Variance Swap',
                 'Equity Index Dividend Swap', 'Equity Index Option'],
        'equities_reporting_les': True,
    }
    users = {'sender':       'bankAdapi1',
             'receiver':     'bankBdapi1',
             'receiver1':    'bankBdapi2',
             'receiver_ss' : 'singlesidedAssu1'}

    def assertEQReportingState(self, who, dealId, sequence, reportType, regime='DF', leFilter=None, skipNots=False):
        """Ensure the DF reported state(s) of a deal matches the expected state(s) for EQ CONF """
        self.assertDFReportingState(who, dealId, sequence, reportType, leFilter, skipNotifications=skipNots, venue=Venue('DF' if reportType != 'CONF' and reportType != 'STATE' else regime, 'CFTC', 'DTCC SDR'))

    # wip
    def assertEQReportingStateEx(self, who, dealId, sequence, reportType, regime='DF', leFilter=None, pteDealId=None):
        """Ensure the DF reported state(s) of a deal matches the expected state(s) for EQ Reports """
        # PTE may have different application Id to base trade
        v=Venue('DF' if reportType != 'CONF' and reportType != 'STATE' else regime, 'CFTC', 'DTCC SDR')
        if pteDealId is None or dealId == pteDealId:
            self.assertDFReportingState(who, dealId, sequence, reportType, leFilter, venue=v)
        else:
            # get the base trade and pte report types
            def NewTradeReport(r): return r in ['NTR']
            def PteReport(r): return not NewTradeReport(r)
            self.assertDFReportingState(who, dealId, filter(NewTradeReport, sequence), reportType, leFilter, venue=v)
            self.assertDFReportingState(who, pteDealId, filter(PteReport, sequence), reportType, leFilter, venue=v)

    def GetReportMapping(self):
        return { 'CNT': 'Confirm New Trade', 'CNA': 'Confirm New Amendment', 'SNE': 'Snapshot New Exit' }

    @gen_curried_tests(deal=deals, partyAIsRCP=[True,False])
    def testRCPDetermination(self, deal, partyAIsRCP):
        """Test RCP Determination """

        def setDirection(swdml, partyAIsRCP):
            swdml = RemoveNode(swdml, '//swml:swReportingCounterpartyReference')
            productType = GetValue(swdml, '//swml:swProductType')
            p1, p2 = ("partyB", "partyA") if partyAIsRCP else ("partyA","partyB")
            cases = {'Equity Index Swap': (('//swml:interestLeg/swml:payerPartyReference', p1),
                                           ('//swml:interestLeg/swml:receiverPartyReference', p2),
                                           ('//swml:returnLeg/swml:payerPartyReference', p2),
                                           ('//swml:returnLeg/swml:receiverPartyReference', p1)),
                     'Equity Index Option': (('//swml:equityOptionTransactionSupplement/swml:buyerPartyReference', p1),
                                             ('//swml:equityOptionTransactionSupplement/swml:sellerPartyReference', p2),
                                             ('//swml:equityOptionTransactionSupplement/swml:equityPremium/swml:payerPartyReference', p1),
                                             ('//swml:equityOptionTransactionSupplement/swml:equityPremium/swml:receiverPartyReference', p2)),
                     'Index Variance Swap': (('//swml:equitySwapTransactionSupplement/swml:buyerPartyReference', p1),
                                             ('//swml:equitySwapTransactionSupplement/swml:sellerPartyReference', p2),
                                             ('//swml:equitySwapTransactionSupplement/swml:varianceLeg/swml:payerPartyReference', p1),
                                             ('//swml:equitySwapTransactionSupplement/swml:varianceLeg/swml:receiverPartyReference', p2)),
                     'Index Dividend Swap': (('//swml:dividendSwapTransactionSupplement/swml:dividendLeg/swml:payerPartyReference', p2),
                                             ('//swml:dividendSwapTransactionSupplement/swml:dividendLeg/swml:receiverPartyReference', p1),
                                             ('//swml:dividendSwapTransactionSupplement/swml:fixedLeg/swml:payerPartyReference', p1),
                                             ('//swml:dividendSwapTransactionSupplement/swml:fixedLeg/swml:receiverPartyReference', p2))}
            try:
                for pth, pty in cases[productType]:
                    SetAttribute(swdml, pth, 'href',pty)
            except KeyError:
                pass # ignore
            return swdml

        path, regime = deal
        self.sender.bic, self.receiver.bic = 'A_EQRP', 'B_EQRP'
        self.setRCP(self.sender, self.receiver)
        with SetDFData(self, rt='Yes if RCP', pet='Yes if RCP', conf='Yes if RCP'):
            deal = CompleteDirectDeal(self.sender, self.receiver, path, **self.extArgs({'override': lambda swdml: setDirection(swdml, partyAIsRCP)}))
            # In DF, we send RT|PET|CONF NEW TRADE for the new deal.
            who = self.sender if partyAIsRCP else self.receiver
            for rt in ('RT', 'PET', 'CONF'):
                self.assertEQReportingState(who, deal['dealId'], ['NTR'] if who.reporting else [], rt, regime)
            # no STATE
            self.assertEQReportingState(who, deal['dealId'], [], 'STATE')
            # no ODRF message (if trade is DF reportable) - the CONF should be multi-jurisdition for applicable products
            self.assertBilateralLEReportingState(self.sender, self.receiver, deal['dealId'], [] if regime == 'DF' or who.reporting else ['CNT'], True, Venue('ODRF', 'Equity', 'DTCC GTR'))

    def fnArgsAmount(self):
        """ hack economics so equity swap's number of units matches that in variance trade,
            and we can pass 10 into GeneratePositionChange regardless of trade type
            (dividend swaps don't support position change) """
        def overrideEconomics(swdml):
            productType = GetValue(swdml, 'swProductType')
            if productType == 'Equity Index Swap':
                swdml = SetValue(swdml, '//swml:openUnits', 10)
                swdml = SetValue(swdml, '//swml:notionalAmount/swml:amount', 890)
            elif productType == 'Equity Index Option':
                swdml = SetValue(swdml, '//swml:numberOfOptions', 10)
                swdml = SetValue(swdml, '//swml:paymentAmount/swml:amount', 120)
            return swdml
        return self.extArgs({'submitOnly':False, 'override': overrideEconomics})

    @gen_curried_tests(deal=position_change_deals, opv=opv_cases, nonRCPVoluntary=[True, False])
    def testPartialTerm(self, deal, opv, nonRCPVoluntary):
        """ Test partial termination generates correct messages """
        path, regime = deal

        self.sender.bic, self.receiver.bic = 'A_EQRP', 'B_EQRP'
        self.setRCP(self.sender, self.receiver)
        with SetDFData(self, rt='Yes if RCP', pet='Yes if RCP', conf='Yes if RCP', opv=opv):
            # A submits as RCP then withdraws
            if nonRCPVoluntary == True:
                self.receiver.pd.swDFReporting.swReportCONF = 'Yes if DF'
                self.receiver.pd.swDFReporting.swRegulatoryReportable = True
            deal = CompleteDirectDeal(self.sender, self.receiver, path, **self.fnArgsAmount())
            swdml = self.sender.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])

        posChange = GeneratePositionChangeXML(swdml, amendmentType='Termination', terminationType='Partial', numberOfUnits='2', newNumberOfUnits='8')
        with SetDFData(self, rt='Yes if RCP', pet='Do Not Report', conf='Do Not Report', lifecycle='Yes if RCP', opv=opv):
            if nonRCPVoluntary == True:
                self.receiver.pd.swDFReporting.swReportLIFECYCLE = 'Yes if DF'
                self.receiver.pd.swDFReporting.swRegulatoryReportable = True
            pteDeal = CompletePositionChange(self.sender, self.receiver, deal['sender'], posChange)
            prefix = self.community_prefix
            if deal['dealId'] == pteDeal['dealId']:
                # We expect RT NEW TRADE on the submit
                # We expect RT NEW TERMINATION on the partial term
                self.assertEQReportingState(self.sender, deal['dealId'], ['NTR','NTE'], 'RT')
                # We expect CONF report on the original submit and partial term
                # If non RCP has voluntarily reported, another CONF for original submit and partial term with
                # the InitiatorLE set to their LE
                if nonRCPVoluntary == True:
                    self.assertEQReportingState(self.sender, deal['dealId'], ['NTR', 'NTE'], 'CONF', regime, leFilter=prefix+'BKB_EQRP')
                else:
                    self.assertEQReportingState(self.sender, deal['dealId'], ['NTR', 'NTE'], 'CONF', regime)
                # We expect PET from the original submit/partial term (additional one if OPV not blank), but on the partial term amendment...
                # No PET if OPV blank, otherwise early PET and then cancel
                self.assertEQReportingState(self.sender, deal['dealId'], ['NTR','NTR','NTE','NTE'] if opv != '' else ['NTR','NTE'], 'PET')
                # no STATE
                self.assertEQReportingState(self.sender, deal['dealId'], [], 'STATE')
            else:
                # wait for the base deal to have been amended
                self.sender.waitFor({'dealId':deal['dealId'], 'contractState':'Amended', 'newStateStr':'Released'})['dvh']
                # verify the pte references the parent
                swml = self.sender.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, pteDeal['sender'])
                baseDealId = int(swxml.GetValue(swml, '//swml:swWorkFlowDetails//swml:swBaseTradeId'))
                self.assertEqual(baseDealId, deal['dealId'])
                # We expect RT NEW TRADE on the submit
                # We expect RT NEW TERMINATION on the partial term
                self.assertEQReportingState(self.sender, deal['dealId'], ['NTR','NTE'], 'RT', skipNots=True)
                # We expect CONF report on the original submit and partial term
                # If non RCP has voluntarily reported, another CONF for original submit and partial term with
                if nonRCPVoluntary == True:
                    self.assertEQReportingState(self.sender, deal['dealId'], ['NTR', 'NTE'], 'CONF', regime, leFilter=prefix+'BKB_EQRP', skipNots=True)
                else:
                    self.assertEQReportingState(self.sender, deal['dealId'], ['NTR', 'NTE'], 'CONF', regime, skipNots=True)
                # We expect PET from the original submit/partial term (additional one if OPV not blank), but on the partial term amendment...
                self.assertEQReportingState(self.sender, deal['dealId'], ['NTR','NTR','NTE','NTE'] if opv != '' else ['NTR','NTE'], 'PET', skipNots=True)
                # no STATE
                self.assertEQReportingState(self.sender, deal['dealId'], [], 'STATE, skipNots=True')
                self.assertEQReportingState(self.sender, pteDeal['dealId'], [], 'STATE', skipNots=True)

    @gen_curried_tests(deal=position_change_deals, opv=opv_cases)
    def testPartialTermWithdraw(self, deal, opv):
        """ Test withdraw of partial termination generates a cancel if the withdrawing party is the RCP """
        path, regime = deal

        self.sender.bic, self.receiver.bic = 'A_EQRP', 'B_EQRP'
        self.setRCP(self.sender, self.receiver)
        with SetDFData(self, rt='Yes if RCP', pet='Yes if RCP', conf='Yes if RCP', opv=opv):
            # A submits as RCP then withdraws
            deal = CompleteDirectDeal(self.sender, self.receiver, path, **self.fnArgsAmount())
        swdml = self.sender.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
        posChange = GeneratePositionChangeXML(swdml, amendmentType='Termination', terminationType='Partial', numberOfUnits='1', newNumberOfUnits='9')
        with SetDFData(self, rt='Yes if RCP', pet='Do Not Report', conf='Do Not Report', lifecycle='Yes if RCP', opv=opv):
            pteDeal1Sender = self.sender.SubmitPositionChange(deal['sender'], posChange, self.sender.pd, self.receiver, '')
            swml = self.sender.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, pteDeal1Sender)
            pte1DealId = int(swxml.GetValue(swml, '//swml:swHeader//swml:tradeId'))
            dealInfoQuery = Parse(self.sender.QueryDeals(DealInfoQuery(tradeId=pte1DealId,EndTradeId=pte1DealId)))
            latestDVH = GetValue(dealInfoQuery, '/DealStateInfo/Deal/DealVersionHandle')
            pteDeal1Sender = self.sender.DealWithdraw(latestDVH)
            if deal['dealId'] == pte1DealId:
                # We expect RT NEW TRADE on the submit
                # We expect RT NEW TERMINATION on the partial term followed by RT CANCEL TERMINATION on withdraw
                self.assertEQReportingState(self.sender, deal['dealId'], ['NTR','NTE','CTE'], 'RT')
                # We expect CONF report on the original submit but not partial term
                self.assertEQReportingState(self.sender, deal['dealId'], ['NTR'], 'CONF', regime)
                # We expect PET from the original submit (additional one if OPV not blank), but on the partial term ...
                # No PET if OPV blank, otherwise early PET and then cancel
                self.assertEQReportingState(self.sender, deal['dealId'], ['NTR','NTR','NTE','CTE'] if opv != '' else ['NTR'], 'PET')
                # no STATE
                self.assertEQReportingState(self.sender, deal['dealId'], [], 'STATE')
            else:
                # We expect RT NEW TRADE on the submit
                # We expect RT NEW TERMINATION on the partial term followed by RT CANCEL TERMINATION on withdraw
                self.assertEQReportingState(self.sender, deal['dealId'], ['NTR'], 'RT')
                self.assertEQReportingState(self.sender, pte1DealId, ['NTE','CTE'], 'RT')
                # We expect CONF report on the original submit but not partial term
                self.assertEQReportingState(self.sender, deal['dealId'], ['NTR'], 'CONF', regime, skipNots=True)
                self.assertEQReportingState(self.sender, pte1DealId, [], 'CONF', regime, skipNots=True)
                # We expect PET from the original submit (additional one if OPV not blank), but on the partial term ...
                # No PET if OPV blank, otherwise early PET and then cancel
                self.assertEQReportingState(self.sender, deal['dealId'], ['NTR','NTR'] if opv != '' else ['NTR'], 'PET', skipNots=True)
                self.assertEQReportingState(self.sender, pte1DealId, ['NTE','CTE'] if opv != '' else [], 'PET')
                # no STATE
                self.assertEQReportingState(self.sender, deal['dealId'], [], 'STATE', skipNots=True)
                self.assertEQReportingState(self.sender, pte1DealId, [], 'STATE', skipNots=True)

    @gen_curried_tests(deal=position_change_deals, opv=opv_cases)
    def testPartialTermAmendment(self, deal, opv):
        """ Test withdraw of partial term amendment generates correct message requests """
        path, regime = deal

        self.sender.bic, self.receiver.bic = 'A_EQRP', 'B_EQRP'
        self.setRCP(self.sender, self.receiver)
        with SetDFData(self, rt='Yes if RCP', pet='Yes if RCP', conf='Yes if RCP', opv=opv):
            # A submits as RCP then withdraws
            deal = CompleteDirectDeal(self.sender, self.receiver, path, **self.fnArgsAmount())
        swdml = self.sender.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
        posChange = GeneratePositionChangeXML(swdml, amendmentType='Termination', terminationType='Partial', numberOfUnits='2', newNumberOfUnits='8')
        with SetDFData(self, rt='Yes if RCP', pet='Do Not Report', conf='Do Not Report', lifecycle='Yes if RCP', opv=opv):
            pteDeal1 = CompletePositionChange(self.sender, self.receiver, deal['sender'], posChange)
            # wait for the base deal to have been amended
            dvh = self.sender.waitFor({'dealId':deal['dealId'], 'contractState':'Amended', 'newStateStr':'Released'})['dvh']
            swml = Parse(self.sender.DealGetSWML(swig_pyapi.SWML_4_9, dvh))
            pcHistoryCount = EvalXPath(swml, 'count(//swml:swEquitySwapDetails/swml:swPositionChangeHistory)')
            pcEntry = None if pcHistoryCount == 0 else 1
            posChange = GeneratePositionChangeXML(swdml, amendmentType='TerminationAmendment', terminationType='Partial', numberOfUnits='3', newNumberOfUnits='7', posChangeEntry=pcEntry)
            pteDeal2 = CompletePositionChange(self.sender, self.receiver, deal['sender'], posChange)
            if deal['dealId'] == pteDeal1['dealId']:
                # new PTE child flow turned off
                # We expect RT NEW TRADE on the submit
                # We expect RT NEW TERMINATION on the partial term followed RT NEW TERMINATION on the partial term amendment
                self.assertEQReportingState(self.sender, deal['dealId'], ['NTR','NTE','NTE'], 'RT')
                # We expect CONF report on the original submit and partial term, but not on the partial term amendment
                self.assertEQReportingState(self.sender, deal['dealId'], ['NTR', 'NTE'], 'CONF', regime)
                # We expect PET from the original submit/partial term (additional one if OPV not blank), but on the partial term amendment...
                # Extra PETs if OPV non-blank
                self.assertEQReportingState(self.sender, deal['dealId'], ['NTR','NTR','NTE','NTE'] if opv != '' else ['NTR','NTE'], 'PET')
                # We expect STATE New Trade on RCP affirm and Done (One at Pending is always DF never MJ)
                if regime == 'DF':
                    self.assertEQReportingState(self.sender, deal['dealId'], ['NTR','NTR'], 'STATE')
                else:
                    self.assertEQReportingState(self.sender, deal['dealId'], ['NTR'], 'STATE')
                    self.assertEQReportingState(self.sender, deal['dealId'], ['NTR'], 'STATE', regime)
            else:
                # new PTE child flow turned on
                # wait for the base deal to have been amended
                self.sender.waitFor({'dealId':deal['dealId'], 'contractState':'Amended', 'newStateStr':'Released'})['dvh']
                # We expect RT NEW TRADE on the submit
                # We expect RT NEW TERMINATION on the partial term followed RT NEW TERMINATION on the partial term amendment
                self.assertEQReportingState(self.sender, deal['dealId'], ['NTR','NTE','NTE'], 'RT', skipNots=True)
                # We expect CONF report on the original submit and partial term, but not on the partial term amendment
                self.assertEQReportingState(self.sender, deal['dealId'], ['NTR','NTE'], 'CONF', regime, skipNots=True)
                self.assertEQReportingState(self.sender, pteDeal1['dealId'], [], 'CONF', regime)
                self.assertEQReportingState(self.sender, pteDeal2['dealId'], [], 'CONF', regime)
                # We expect PET from the original submit/partial term (additional one if OPV not blank), but on the partial term amendment...
                # Extra PETs if OPV non-blank
                self.assertEQReportingState(self.sender, deal['dealId'], ['NTR','NTR','NTE','NTE'] if opv != '' else ['NTR','NTE'], 'PET', skipNots=True)
                self.assertEQReportingState(self.sender, pteDeal1['dealId'], [], 'PET')
                self.assertEQReportingState(self.sender, pteDeal2['dealId'], [], 'PET', regime)
                # We expect STATE New Trade on RCP affirm and Done (One at Pending is always DF never MJ)
                if regime == 'DF':
                    self.assertEQReportingState(self.sender, deal['dealId'], ['NTR','NTR'], 'STATE', skipNots=True)
                else:
                    self.assertEQReportingState(self.sender, deal['dealId'], ['NTR'], 'STATE')
                    self.assertEQReportingState(self.sender, deal['dealId'], ['NTR'], 'STATE', regime)

    @gen_curried_tests(deal=position_change_deals, opv=opv_cases)
    def testPartialTermAmendmentWithdraw(self, deal, opv):
        """ Test withdraw of partial term amendment generates a cancel if the withdrawing party is the RCP """
        path, regime = deal

        self.sender.bic, self.receiver.bic = 'A_EQRP', 'B_EQRP'
        self.setRCP(self.sender, self.receiver)
        with SetDFData(self, rt='Yes if RCP', pet='Yes if RCP', conf='Yes if RCP', opv=opv):
            # A submits as RCP then withdraws
            deal = CompleteDirectDeal(self.sender, self.receiver, path, **self.fnArgsAmount())
        swdml = self.sender.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
        posChange = GeneratePositionChangeXML(swdml, amendmentType='Termination', terminationType='Partial', numberOfUnits='2', newNumberOfUnits='8')
        with SetDFData(self, rt='Yes if RCP', pet='Do Not Report', conf='Do Not Report', lifecycle='Yes if RCP', opv=opv):
            pteDeal1 = CompletePositionChange(self.sender, self.receiver, deal['sender'], posChange)
            # wait for the base deal to have been amended
            dvh = self.sender.waitFor({'dealId':deal['dealId'], 'contractState':'Amended', 'newStateStr':'Released'})['dvh']
            swml = Parse(self.sender.DealGetSWML(swig_pyapi.SWML_4_9, dvh))
            pcHistoryCount = EvalXPath(swml, 'count(//swml:swEquitySwapDetails/swml:swPositionChangeHistory)')
            pcEntry = None if pcHistoryCount == 0 else 1
            posChange = GeneratePositionChangeXML(swdml, amendmentType='TerminationAmendment', terminationType='Partial', numberOfUnits='3', newNumberOfUnits='7', posChangeEntry=pcEntry)
            pteDeal2Sender = self.sender.SubmitPositionChange(deal['sender'], posChange, self.sender.pd, self.receiver, '')
            swml = self.sender.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, pteDeal2Sender)
            pte2DealId = int(swxml.GetValue(swml, '//swml:swHeader//swml:tradeId'))
            dealInfoQuery = Parse(self.sender.QueryDeals(DealInfoQuery(tradeId=pte2DealId,EndTradeId=pte2DealId)))
            latestDVH = GetValue(dealInfoQuery, '/DealStateInfo/Deal/DealVersionHandle')
            deal['sender'] = self.sender.DealWithdraw(latestDVH)
            if deal['dealId'] == pteDeal1['dealId']:
                # We expect RT NEW TRADE on the submit
                # We expect RT NEW TERMINATION on the partial term followed RT NEW TERMINATION on the partial term amendment
                # followed by RT CANCEL TERMINATION on withdraw
                self.assertEQReportingState(self.sender, deal['dealId'], ['NTR','NTE','NTE','CTE'], 'RT')
                # We expect CONF report on the original submit and partial term, but not on the partial term amendment
                self.assertEQReportingState(self.sender, deal['dealId'], ['NTR', 'NTE'], 'CONF', regime)
                # We expect PET from the original submit/partial term (additional one if OPV not blank), but on the partial term amendment...
                # No PET if OPV blank, otherwise early PET and then cancel
                self.assertEQReportingState(self.sender, deal['dealId'], ['NTR','NTR','NTE','NTE'] if opv != '' else ['NTR','NTE'], 'PET')
                # position change amendments are now STATE
                self.assertEQReportingState(self.sender, deal['dealId'], ['NTR','CTR'], 'STATE')
            else:
                # We expect RT NEW TRADE on the submit
                # We expect RT NEW TERMINATION on the partial term followed RT NEW TERMINATION on the partial term amendment
                # followed by RT CANCEL TERMINATION on withdraw
                self.assertEQReportingState(self.sender, deal['dealId'], ['NTR','NTE'], 'RT', skipNots=True)
                self.assertEQReportingState(self.sender, pteDeal1['dealId'], [], 'RT')
                self.assertEQReportingState(self.sender, pte2DealId, ['NTE','CTE'], 'RT')
                # We expect CONF report on the original submit and partial term, but not on the partial term amendment
                self.assertEQReportingState(self.sender, deal['dealId'], ['NTR','NTE'], 'CONF', regime, skipNots=True)
                self.assertEQReportingState(self.sender, pteDeal1['dealId'], [], 'CONF', regime)
                self.assertEQReportingState(self.sender, pte2DealId, [], 'CONF', regime)
                # We expect PET from the original submit/partial term (additional one if OPV not blank), but on the partial term amendment...
                self.assertEQReportingState(self.sender, deal['dealId'], ['NTR','NTR','NTE','NTE'] if opv != '' else ['NTR','NTE'], 'PET', skipNots=True)
                self.assertEQReportingState(self.sender, pteDeal1['dealId'], [], 'PET')
                self.assertEQReportingState(self.sender, pte2DealId, [], 'PET', regime)
                # position change amendments are now STATE
                self.assertEQReportingState(self.sender, pte2DealId, ['NTR','CTR'], 'STATE')


    @gen_curried_tests(deal=full_termination_deals, opv=opv_cases)
    def testFullTermination(self, deal, opv):
        """ Test full termination generates No STATE EXIT, only RT and CONF New Terminations """
        path, regime = deal

        self.sender.bic, self.receiver.bic = 'A_EQRP', 'B_EQRP'
        self.setRCP(self.sender, self.receiver)
        xpath_bulk_id= '//swml:swEventId[@id="DoddFrank_EventID"]/swml:swBulkProcessingEventId'
        self.sender.reportingESMA, self.sender.reportingJFSA = False, False
        self.receiver.reportingESMA, self.receiver.reportingJFSA = False, False
        with SetDFData(self, rt='Yes if RCP', pet='Yes if RCP', conf='Yes if RCP', opv=opv):
            self.sender.pd.swDFReporting.swGTRBulkEventProcessingID = 23
            deal = CompleteDirectDeal(self.sender, self.receiver, path, **self.fnArgsAmount())
        del self.sender.pd.swDFReporting.swGTRBulkEventProcessingID
        swml = self.sender.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
        sender_bulk_id = GetValue(swml, xpath_bulk_id)
        swdml = self.sender.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
        posChange = GeneratePositionChangeXML(swdml, amendmentType='Termination', terminationType='Full', numberOfUnits='10', newNumberOfUnits='0')
        # use self.sender.pd because Reporting Preferences get set back to Admin defaults on a 'cancellation' - which would mean no reports
        with SetDFData(self, rt='Yes if RCP', pet='Do Not Report', conf='Do Not Report', lifecycle='Yes if RCP', opv=opv):
            pteDeal = CompletePositionChange(self.sender, self.receiver, deal['sender'], posChange)
            swml = self.sender.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, pteDeal['sender'])
            self.assertFalse(HasNode(swml, xpath_bulk_id))
            if deal['dealId'] == pteDeal['dealId']:
                # We expect RT/CONF NEW TRADE on the submit
                # We expect RT/CONF NEW TERMINATION on the full term
                self.assertEQReportingState(self.sender, deal['dealId'], ['NTR', 'NTE'], 'RT')
                self.assertEQReportingState(self.sender, deal['dealId'], ['NTR', 'NTE'], 'CONF', regime)
                # We expect PET from the original submit (additional one if OPV not blank), but no PET on the termination ...
                self.assertEQReportingState(self.sender, deal['dealId'], ['NTR','NTR'] if opv != '' else ['NTR'], 'PET')
                # No STATE Exit
                self.assertEQReportingState(self.sender, deal['dealId'], [], 'STATE')
                # no ODRF message - the CONF should be multi-jurisdition for applicable products
                self.assertBilateralLEReportingState(self.sender, self.receiver, deal['dealId'], [], True, Venue('ODRF', 'Equity', 'DTCC GTR'))
            else:
                # wait for the base deal to have been cancelled
                self.sender.waitFor({'dealId':deal['dealId'], 'contractState':'Cancelled', 'newStateStr':'Released'})['dvh']
                # We expect RT/CONF NEW TRADE on the submit
                # We expect RT/CONF NEW TERMINATION on the full term
                self.assertEQReportingState(self.sender, deal['dealId'], ['NTR', 'NTE'], 'RT', skipNots=True)
                self.assertEQReportingState(self.sender, deal['dealId'], ['NTR','NTE'], 'CONF', regime, skipNots=True)
                self.assertEQReportingState(self.sender, pteDeal['dealId'], [], 'CONF', regime)
                # We expect PET from the original submit (additional one if OPV not blank), but no PET on the termination ...
                self.assertEQReportingState(self.sender, deal['dealId'], ['NTR','NTR'] if opv != '' else ['NTR'], 'PET', skipNots=True)
                self.assertEQReportingState(self.sender, pteDeal['dealId'], [], 'PET')
                # No STATE Exit
                self.assertEQReportingState(self.sender, deal['dealId'], [], 'STATE')
                self.assertEQReportingState(self.sender, pteDeal['dealId'], [], 'STATE')
                # no ODRF message - the CONF should be multi-jurisdition for applicable products
                self.assertBilateralLEReportingState(self.sender, self.receiver, deal['dealId'], [], True, Venue('ODRF', 'Equity', 'DTCC GTR'))

    @gen_curried_tests(deal=full_termination_deals, opv=opv_cases)
    def testFullTerminationWithdraw(self, deal, opv):
        """ Test withdraw of full termination generates a cancel if the withdrawing party is the RCP """
        path, regime = deal

        self.sender.bic, self.receiver.bic = 'A_EQRP', 'B_EQRP'
        self.setRCP(self.sender, self.receiver)
        self.sender.reportingESMA, self.sender.reportingJFSA = False, False
        self.receiver.reportingESMA, self.receiver.reportingJFSA = False, False
        with SetDFData(self, rt='Yes if RCP', pet='Yes if RCP', conf='Yes if RCP', opv=opv):
            # A submits as RCP then withdraws
            deal = CompleteDirectDeal(self.sender, self.receiver, path, **self.fnArgsAmount())
        swdml = self.sender.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
        posChange = GeneratePositionChangeXML(swdml, amendmentType='Termination', terminationType='Full', numberOfUnits='10', newNumberOfUnits='0')
        # use self.sender.pd because Reporting Preferences get set back to Admin defaults on a 'cancellation' - which would mean no reports
        with SetDFData(self, rt='Yes if RCP', pet='Do Not Report', conf='Do Not Report', lifecycle='Yes if RCP', opv=opv):
            pteDeal1Sender = self.sender.SubmitPositionChange(deal['sender'], posChange, self.sender.pd, self.receiver, '')
            swml = self.sender.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, pteDeal1Sender)
            pte1DealId = int(swxml.GetValue(swml, '//swml:swHeader//swml:tradeId'))
            dealInfoQuery = Parse(self.sender.QueryDeals(DealInfoQuery(tradeId=pte1DealId,EndTradeId=pte1DealId)))
            latestDVH = GetValue(dealInfoQuery, '/DealStateInfo/Deal/DealVersionHandle')
            pteDeal1Sender = self.sender.DealWithdraw(latestDVH)
            if deal['dealId'] == pte1DealId:
                # We expect RT NEW TRADE on the submit
                # We expect RT NEW TERMINATION on the full term followed by RT CANCEL TERMINATION on withdraw
                self.assertEQReportingState(self.sender, deal['dealId'], ['NTR','NTE','CTE'], 'RT')
                # We expect CONF report on the original submit but not termination
                self.assertEQReportingState(self.sender, deal['dealId'], ['NTR'], 'CONF', regime)
                # We expect PET from the original submit (additional one if OPV not blank), but no PET on the termination ...
                self.assertEQReportingState(self.sender, deal['dealId'], ['NTR','NTR'] if opv != '' else ['NTR'], 'PET')
                # no STATE
                self.assertEQReportingState(self.sender, deal['dealId'], [], 'STATE')
                # no ODRF message - the CONF should be multi-jurisdition for applicable products
                self.assertBilateralLEReportingState(self.sender, self.receiver, deal['dealId'], [], True, Venue('ODRF', 'Equity', 'DTCC GTR'))
            else:
                # We expect RT NEW TRADE on the submit
                # We expect RT NEW TERMINATION on the full term followed by RT CANCEL TERMINATION on withdraw
                self.assertEQReportingState(self.sender, deal['dealId'], ['NTR'], 'RT', skipNots=True)
                self.assertEQReportingState(self.sender, pte1DealId, ['NTE','CTE'], 'RT')
                # We expect CONF report on the original submit but not termination
                self.assertEQReportingState(self.sender, deal['dealId'], ['NTR'], 'CONF', regime)
                self.assertEQReportingState(self.sender, pte1DealId, [], 'CONF', regime)
                # We expect PET from the original submit (additional one if OPV not blank), but no PET on the termination ...
                self.assertEQReportingState(self.sender, deal['dealId'], ['NTR','NTR'] if opv != '' else ['NTR'], 'PET')
                self.assertEQReportingState(self.sender, pte1DealId, [], 'PET')
                # no STATE
                self.assertEQReportingState(self.sender, deal['dealId'], [], 'STATE')
                self.assertEQReportingState(self.sender, pte1DealId, [], 'STATE')
                # no ODRF message - the CONF should be multi-jurisdition for applicable products
                self.assertBilateralLEReportingState(self.sender, self.receiver, deal['dealId'], [], True, Venue('ODRF', 'Equity', 'DTCC GTR'))

    @gen_curried_tests(deal=full_termination_deals, opv=opv_cases)
    def testFullTermAmendment(self, deal, opv):
        """ Test full termination amendment generates correct message requests """
        path, regime = deal

        self.sender.bic, self.receiver.bic = 'A_EQRP', 'B_EQRP'
        self.setRCP(self.sender, self.receiver)
        self.sender.reportingESMA, self.sender.reportingJFSA = False, False
        self.receiver.reportingESMA, self.receiver.reportingJFSA = False, False
        with SetDFData(self, rt='Yes if RCP', pet='Yes if RCP', conf='Yes if RCP', opv=opv):
            # A submits as RCP then withdraws
            deal = CompleteDirectDeal(self.sender, self.receiver, path, **self.fnArgsAmount())
        swdml = self.sender.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
        posChange = GeneratePositionChangeXML(swdml, amendmentType='Termination', terminationType='Full', numberOfUnits='10', newNumberOfUnits='0')
        # use self.sender.pd because Reporting Preferences get set back to Admin defaults on a 'cancellation' - which would mean no reports
        with SetDFData(self, rt='Yes if RCP', pet='Do Not Report', conf='Do Not Report', lifecycle='Yes if RCP', opv=opv):
            pteDeal1 = CompletePositionChange(self.sender, self.receiver, deal['sender'], posChange)
            # wait for the base deal to have been cancelled
            dvh = self.sender.waitFor({'dealId':deal['dealId'], 'contractState':'Cancelled', 'newStateStr':'Released'})['dvh']
            swml = Parse(self.sender.DealGetSWML(swig_pyapi.SWML_4_9, dvh))
            pcHistoryCount = EvalXPath(swml, 'count(//swml:swEquitySwapDetails/swml:swPositionChangeHistory)')
            pcEntry = None if pcHistoryCount == 0 else 1
            posChange = GeneratePositionChangeXML(swdml, amendmentType='TerminationAmendment', terminationType='Full', numberOfUnits='10', newNumberOfUnits='0', posChangeEntry=pcEntry)
            pteDeal2 = CompletePositionChange(self.sender, self.receiver, deal['sender'], posChange)
            # wait for the base deal to have been cancelled
            self.sender.waitFor({'dealId':deal['dealId'], 'contractState':'Cancelled', 'newStateStr':'Released'})
            # We expect RT NEW TRADE on the submit
            # We expect RT NEW TERMINATION on the full term followed RT NEW TERMINATION on the full term amendment
            skipNotifications = True if deal['dealId'] != pteDeal1['dealId'] else False
            self.assertEQReportingState(self.sender, deal['dealId'], ['NTR','NTE','NTE'], 'RT', skipNots=skipNotifications)
            # We expect CONF report on the original submit, on the full term but not the full term amendment
            self.assertEQReportingState(self.sender, deal['dealId'], ['NTR', 'NTE'], 'CONF', regime, skipNots=skipNotifications)
            # We expect PET from the original submit (additional one if OPV not blank), but not on the full term or full term amendment...
            self.assertEQReportingState(self.sender, deal['dealId'], ['NTR','NTR'] if opv != '' else ['NTR'], 'PET', skipNots=skipNotifications)
            # We expect STATE New Trade on RCP affirm and Done (One at Pending is always DF never MJ)
            if regime == 'DF':
                self.assertEQReportingState(self.sender, deal['dealId'], ['NTR','NTR'], 'STATE', skipNots=skipNotifications)
            else:
                self.assertEQReportingState(self.sender, deal['dealId'], ['NTR'], 'STATE', skipNots=skipNotifications)
                self.assertEQReportingState(self.sender, deal['dealId'], ['NTR'], 'STATE', regime, skipNots=skipNotifications)
            # no ODRF message - the CONF should be multi-jurisdition for applicable products
            self.assertBilateralLEReportingState(self.sender, self.receiver, deal['dealId'], [], True, Venue('ODRF', 'Equity', 'DTCC GTR'))

    # Note the this test also covers the fix to MWDEV-32464
    @gen_curried_tests(deal=full_termination_deals, opv=opv_cases)
    def testFullTermAmendmentWithdraw(self, deal, opv):
        """ Test withdraw of full termination amendment generates a cancel if the withdrawing party is the RCP """
        path, regime = deal

        self.sender.bic, self.receiver.bic = 'A_EQRP', 'B_EQRP'
        self.setRCP(self.sender, self.receiver)
        self.sender.reportingESMA, self.sender.reportingJFSA = False, False
        self.receiver.reportingESMA, self.receiver.reportingJFSA = False, False
        with SetDFData(self, rt='Yes if RCP', pet='Yes if RCP', conf='Yes if RCP', opv=opv):
            # A submits as RCP then withdraws
            deal = CompleteDirectDeal(self.sender, self.receiver, path, **self.fnArgsAmount())
        swdml = self.sender.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
        posChange = GeneratePositionChangeXML(swdml, amendmentType='Termination', terminationType='Full', numberOfUnits='10', newNumberOfUnits='0')
        # use self.sender.pd because Reporting Preferences get set back to Admin defaults on a 'cancellation' - which would mean no reports
        with SetDFData(self, rt='Yes if RCP', pet='Do Not Report', conf='Do Not Report', lifecycle='Yes if RCP', opv=opv):
            pteDeal1 = CompletePositionChange(self.sender, self.receiver, deal['sender'], posChange)
            # wait for the base deal to have been cancelled
            dvh = self.sender.waitFor({'dealId':deal['dealId'], 'contractState':'Cancelled', 'newStateStr':'Released'})['dvh']
            swml = Parse(self.sender.DealGetSWML(swig_pyapi.SWML_4_9, dvh))
            pcHistoryCount = EvalXPath(swml, 'count(//swml:swEquitySwapDetails/swml:swPositionChangeHistory)')
            pcEntry = None if pcHistoryCount == 0 else 1
            posChange = GeneratePositionChangeXML(swdml, amendmentType='TerminationAmendment', terminationType='Full', numberOfUnits='10', newNumberOfUnits='0', posChangeEntry=pcEntry)
            pteDeal2Sender = self.sender.SubmitPositionChange(deal['sender'], posChange, self.sender.pd, self.receiver, '')
            swml = self.sender.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, pteDeal2Sender)
            pte2DealId = int(swxml.GetValue(swml, '//swml:swHeader//swml:tradeId'))
            dealInfoQuery = Parse(self.sender.QueryDeals(DealInfoQuery(tradeId=pte2DealId,EndTradeId=pte2DealId)))
            latestDVH = GetValue(dealInfoQuery, '/DealStateInfo/Deal/DealVersionHandle')
            deal['sender'] = self.sender.DealWithdraw(latestDVH)
            if deal['dealId'] == pteDeal1['dealId']:
                # We expect RT NEW TRADE on the submit
                # We expect RT NEW TERMINATION on the full term followed RT NEW TERMINATION on the full term amendment
                # followed by RT CANCEL TERMINATION on withdraw
                self.assertEQReportingState(self.sender, deal['dealId'], ['NTR','NTE','NTE','CTE'], 'RT')
                # We expect CONF report on the original submit, on the full term but not the full term amendment
                self.assertEQReportingState(self.sender, deal['dealId'], ['NTR', 'NTE'], 'CONF', regime)
                # We expect PET from the original submit (additional one if OPV not blank), but not on the full term or full term amendment...
                self.assertEQReportingState(self.sender, deal['dealId'], ['NTR','NTR'] if opv != '' else ['NTR'], 'PET')
                # We expect STATE New Trade then STATE cancel on the withdraw
                self.assertEQReportingState(self.sender, deal['dealId'], ['NTR', 'CTR'], 'STATE')
                # no ODRF message - the CONF should be multi-jurisdition for applicable products
                self.assertBilateralLEReportingState(self.sender, self.receiver, deal['dealId'], [], True, Venue('ODRF', 'Equity', 'DTCC GTR'))
            else:
                # We expect RT NEW TRADE on the submit
                # We expect RT NEW TERMINATION on the full term followed RT NEW TERMINATION on the full term amendment
                # followed by RT CANCEL TERMINATION on withdraw
                self.assertEQReportingState(self.sender, deal['dealId'], ['NTR','NTE'], 'RT', skipNots=True)
                self.assertEQReportingState(self.sender, pteDeal1['dealId'], [], 'RT')
                self.assertEQReportingState(self.sender, pte2DealId, ['NTE','CTE'], 'RT')
                # We expect CONF report on the original submit, on the full term but not the full term amendment
                self.assertEQReportingState(self.sender, deal['dealId'], ['NTR','NTE'], 'CONF', regime, skipNots=True)
                self.assertEQReportingState(self.sender, pteDeal1['dealId'], [], 'CONF', regime)
                self.assertEQReportingState(self.sender, pte2DealId, [], 'CONF', regime)
                # We expect PET from the original submit (additional one if OPV not blank), but not on the full term or full term amendment...
                self.assertEQReportingState(self.sender, deal['dealId'], ['NTR','NTR'] if opv != '' else ['NTR'], 'PET')
                self.assertEQReportingState(self.sender, pteDeal1['dealId'], [], 'PET')
                self.assertEQReportingState(self.sender, pte2DealId, [], 'PET')
                # We expect STATE New Trade then STATE cancel on the withdraw
                self.assertEQReportingState(self.sender, deal['dealId'], [], 'STATE')
                self.assertEQReportingState(self.sender, pteDeal1['dealId'], [], 'STATE')
                self.assertEQReportingState(self.sender, pte2DealId, ['NTR', 'CTR'], 'STATE')
                # no ODRF message - the CONF should be multi-jurisdition for applicable products
                self.assertBilateralLEReportingState(self.sender, self.receiver, deal['dealId'], [], True, Venue('ODRF', 'Equity', 'DTCC GTR'))

    # MWDEV-32593
    def testSingleSided(self):
        """Test single sided deal and setting of OPC """

        self.receiver.bic, self.receiver_ss.bic = 'B_EQRP', 'A_EQRP'
        self.setRCP(self.receiver, self.receiver_ss)
        with SetDFData(self, rt='Yes if RCP', pet='Yes if RCP', conf='Yes if RCP'):
            kwargs = self.extArgs({'override': SetManualConf})
            # Submit with OPV/OPC unset: We expect RT NEW TRADE only
            path, regime = deals[1]
            deal = CompleteDirectDeal(self.receiver, self.receiver_ss, path, **kwargs)
            # Uni-amend to set OPC - we expect another RT NEW TRADE and a CONF NEW TRADE
            deal['sender'] = self.receiver.DealUpdate(deal['sender'], SinkUpdate(swPrivateData(swOffPlatformConfirmationType='Electronic')))
            # Uni-amend to set OPV - we expect another RT|CONF NEW TRADE and a PET NEW TRADE
            deal['sender'] = self.receiver.DealUpdate(deal['sender'], SinkUpdate(swPrivateData(swOffPlatformVerificationType='Electronic')))
            for rt, expected in (('RT', ['NTR','NTR','NTR']), ('PET', ['NTR']), ('CONF', ['NTR', 'NTR']), ('STATE', [])):
                self.assertEQReportingState(self.receiver, deal['dealId'], expected, rt)

    def addOtherPartyPaymentFn(self, swdml):
        return ImportFragmentAfter(swdml, './/fpml:equitySwapTransactionSupplement',
                                    '<otherPartyPayment><payerPartyReference href="partyA"/><receiverPartyReference href="partyB"/><paymentAmount><currency>KRW</currency><amount>1234</amount></paymentAmount><paymentDate><unadjustedDate>2012-11-28</unadjustedDate><dateAdjustments><businessDayConvention>MODFOLLOWING</businessDayConvention><businessCenters><businessCenter>KRSE</businessCenter><businessCenter>EUTA</businessCenter></businessCenters></dateAdjustments></paymentDate><paymentType>NovationExecutionFee</paymentType></otherPartyPayment>', namespace='swml')

    def makeNETTradeFn(self, swdml, otherPartyPayment):
        if otherPartyPayment:
            swdml = self.addOtherPartyPaymentFn(swdml)
        swdml = ImportFragmentAfter(swdml, './/swml:swTradeHeader/swml:swManualConfirmationRequired',
                                    '<swNovationExecution>true</swNovationExecution>', namespace='swml')
        return SetValue(swdml, 'swManualConfirmationRequired', 'false')

    # MWDEV-32673
    @gen_curried_tests(otherPartyPayment=[True, False])
    def testSingleSidedNET(self, otherPartyPayment):
        """Test single sided deal and setting of Manual Confirmation to Novation Execution """

        self.receiver.bic, self.receiver_ss.bic = 'B_EQRP', 'A_EQRP'
        self.setRCP(self.receiver, self.receiver_ss)
        with SetDFData(self, rt='Yes if RCP'):
            for user in (self.receiver, self.receiver_ss):
                if hasattr(user.pd, 'swESMAReporting'):
                    del user.pd.swESMAReporting
                if hasattr(user.pd, 'swJFSAReporting'):
                    del user.pd.swJFSAReporting
            kwargs = self.extArgs({'override': lambda swdml: self.makeNETTradeFn(swdml, otherPartyPayment)})
            path, regime = deals[1]
            deal = CompleteDirectDeal(self.receiver, self.receiver_ss, path, **kwargs)
            swml = Parse(self.receiver.DealGetSWML(swig_pyapi.SWML_4_9, deal['sender']))
            self.assertEqual(GetValue(swml, '//swml:swTradeHeader/swml:swManualConfirmationRequired'), 'false')
            self.assertEqual(GetValue(swml, '//swml:swTradeHeader/swml:swNovationExecution'), 'true')
            # transform to swdml
            swdml = self.receiver.GetSWDMLfromSWML(swml)
            # check other party payment
            if otherPartyPayment == True:
                self.assertEqual(GetValue(swdml, '//swml:otherPartyPayment/swml:paymentAmount/swml:amount'), '1234')
                self.assertEqual(GetValue(swdml, '//swml:otherPartyPayment/swml:paymentAmount/swml:currency'), 'KRW')
            else:
                self.assertFalse(HasNode(swml, '//swml:otherPartyPayment'))
            # biamend the same swdml to ensure it submits (MWDEV-34140)
            deal = CompleteAmendment(self.receiver, self.receiver_ss, deal['sender'], swdml)
            # biamend, revert back to non-NET trade, and assert that otherPartyPayment is no longer present
            deal = CompleteAmendment(self.receiver, self.receiver_ss, deal['sender'], path)
            swml = Parse(self.receiver.DealGetSWML(swig_pyapi.SWML_4_9, deal['sender']))
            self.assertFalse(HasNode(swml, '//swml:otherPartyPayment'))

    def testNoOtherPartyPayment(self):
        """Test trying to add an Other Party Payment fails for non NET trade """

        self.sender.bic, self.receiver.bic = 'A_EQRP', 'B_EQRP'
        self.setRCP(self.sender, self.receiver)
        with SetDFData(self, rt='Yes if RCP'):
            kwargs = self.extArgs({'override': lambda swdml: self.addOtherPartyPaymentFn(swdml)})
            path, regime = deals[1]
            with AssertAPIError(swig_pyapi.SWERR_InvalidDeal):
                deal = CompleteDirectDeal(self.sender, self.receiver, path, **kwargs)

    @gen_curried_tests(deal=deals, case=midMarketPriceCases)
    def testBusinessConduct(self, deal, case):
        """ Test new business conduct capability (Mid Market Price)"""
        typ, ccy, price = case

        self.sender.bic, self.receiver.bic = 'A1', 'B1'
        self.setRCP(self.sender, self.receiver)
        path, regime = deal
        with SetCapability(self.sender, swig_pyapi.SW_CAP_INCLUDE_BUSINESS_CONDUCT_DETAILS_SWML):
            with SetDFData(self, every='Yes if RCP', opv='Electronic'):
                # A submits as RCP with OPV set
                delPrice = lambda swdml: self.addMMPrice(swdml, swBusinessConductDetails(swMidMarketPrice()))
                addPrice = lambda swdml: self.addMMPrice(swdml, self.makeMidMarketPrice(price, typ, ccy))
                noPrice = lambda swdml : swdml
                deal = CompleteDirectDeal(self.sender, self.receiver, path, **self.extArgs({'override': noPrice if typ is None else addPrice}))
                swdml = self.sender.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
                self.verifyMMPrice(swdml, price, typ, ccy)
                version = GetAttribute(swdml, '//swml:SWDML | //swml:SWBML', 'version')
                prodType = GetValue(swdml, '//swml:swProductType | //swml:swbProductType')
                if prodType == 'Equity Index Swap':
                    return
                ## now do a check that changing Price to Level, get's rid of the currency
                ## and vice versa
                if typ in ['Price','Level']:
                    newPrice = ('777.909090', 'Level', None) if typ == 'Price' else ('999.707070', 'Price', "USD")
                    changePrice = lambda swdml: self.addMMPrice(swdml, self.makeMidMarketPrice(*newPrice))
                    deal = CompleteAmendment(self.sender, self.receiver, deal['sender'], path, **self.extArgs({'override':changePrice}, makeId=False))
                    swdml = self.sender.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
                    self.verifyMMPrice(swdml, *newPrice)
                # now delete the MidMarketPrice
                if typ != 'Percentage':
                    deal = CompleteAmendment(self.sender, self.receiver, deal['sender'], path, **self.extArgs({'override':delPrice}, makeId=False))
                    swdml = self.sender.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
                    ## should now have disappeared
                    self.assertFalse(HasNode(swdml, '//swml:swBusinessConductDetails/swml:swMidMarketPrice'))

            ##cancellation
            if typ in ['Price', 'Level']: ## on these values we flip them to check adding/removing currency works
                # now change the value again, on cancellation
                newPrice = ('777.909090', 'Price', 'GBP') if typ == 'Level' else ('123.456000', 'Level', None)
                newmmp = self.makeMidMarketPrice(*newPrice)
                cXml = cancellation(swCancellationType='BookedInError',
                                    swModificationTradeDate='2012-01-24', swModificationEffectiveDate='2012-01-24',
                                    swBusinessConductDetails=newmmp)
                # Then cancelled
                with SetDFData(self, every='Yes if RCP', pfe=True):
                    deal = CompleteCancellation(self.sender, self.receiver, deal['sender'], cXml.toxml(), **self.extArgs({'submitOnly': True}))
                    swdml = self.sender.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
                    self.verifyMMPrice(swdml, *newPrice)
            elif typ in ['Percentage']: ## here we delete the price
                cXml = cancellation(swBusinessConductDetails(), swCancellationType='BookedInError',
                                    swModificationTradeDate='2012-01-24', swModificationEffectiveDate='2012-01-24')
                # Then cancelled
                with SetDFData(self, every='Yes if RCP', pfe=True):
                    deal = CompleteCancellation(self.sender, self.receiver, deal['sender'], cXml.toxml(), **self.extArgs({'submitOnly': True}))
                    swdml = self.sender.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
                    ## should now have disappeared
                    self.assertFalse(HasNode(swdml, '//swml:swBusinessConductDetails/swml:swMidMarketPrice'))
            elif typ in ['BasisPoints']:
                # partial termination
                numUnit = 2
                newNOUnits= 8 # openUnits - numUnit
                if prodType == 'Equity Index Swap':
                    openUnits = int(GetValue(swdml, '//swml:openUnits'))
                    newNOUnits= openUnits - numUnit
                elif prodType == 'Equity Index Option':
                    openUnits = int(GetValue(swdml, '//fpml:numberOfOptions'))
                    newNOUnits= openUnits - numUnit
                elif prodType == 'Index Dividend Swap':
                    return

                posChange = GeneratePositionChangeXML(swdml, amendmentType='Termination', terminationType='Partial', numberOfUnits=str(numUnit), newNumberOfUnits=str(newNOUnits))
                newPrice = ('444.125634', 'BasisPoints', None)
                newmmp = self.makeMidMarketPrice(*newPrice)
                posChange = ImportFragmentAfter(posChange, 'equity', newmmp, namespace='')
                with SetDFData(self, rt='Yes if RCP', pet='Do Not Report', conf='Do Not Report', lifecycle='Yes if RCP', opv=True):
                    pteDeal = CompletePositionChange(self.sender, self.receiver, deal['sender'], posChange)
                    swdml = self.sender.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, pteDeal['sender'])
                    self.verifyMMPrice(swdml, *newPrice)

    @gen_curried_tests(deal=deals)
    def testMWDEV37795(self, deal):
        """ Test amendment fails with GTR doesn't support changing the ID during a post trade event, please cancel and rebook """
        self.sender.bic, self.receiver.bic = 'A1', 'B1'
        self.setRCP(self.sender, self.receiver)
        path, regime = deal
        with SetDFData(self, regulatoryReportable=False):
            self.sender.pd.swDFReporting.swReportRT = 'Yes if RCP'
            self.sender.pd.swDFReporting.swReportPET = 'Yes'
            self.sender.pd.swDFReporting.swReportCONF = 'Yes'
            setattr(self.sender.pd, 'swPriceFormingEvent', True)
            deal = CompleteDirectDeal(self.sender, self.receiver, path, **self.fnArgs(makeId=False, addUSI=False))

        self.sender.bic, self.receiver.bic = 'A_EQRP', 'B_EQRP'
        self.setRCP(self.sender, self.receiver)
        with SetDFData(self, rt='Yes if RCP'):
# test was relying on GTR USI/UTI populated with the JFSA USI, this is expected to work now.
            CompleteAmendment(self.sender, self.receiver, deal['sender'], path, **self.fnArgs(makeId=True, addUSI=True))


if __name__ == "__main__":
    RunTestsIfEnabled()
