"""API test script for ESMA Equities """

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
from equities_base import *

cases = make_test_cases(
    fields=[  'Sender',  'Receiver' ],
    cases=[ ( 'A_EQRP',  'B_EQRP' ),
            ( 'A_EQRP',  'B1' ),
            ( 'A1',      'B1' ),
            ( 'A1',      'B_EQRP' )])

alloc_cases = make_test_cases(
      fields=[  'Sender', 'Snd/child', 'Receiver', 'Rec/child', 'Reported', 'ChildReported'],
      cases=[ ( 'A_EQRP',  'A_EQES',     'B_EQRP',    'B_EQES',      True,       True  ),
              ( 'A_EQRP',  'A1',         'B_EQRP',    'B1',          True,       False ),
              ( 'A1',      'A_EQES',     'B1',        'B_EQES',      False,      True ),
              ( 'A1',      'A1',         'B1',        'B1',          False,      False ) ])

exercise_cases = make_test_cases(
    fields=[  'exerciseType',     'numOpts',  'remOpts' ],
    cases=[ ( 'FullExercise',      12,         0 ) ,
            ( 'PartialExercise',   10,         2 )])

opv_cases = ['', 'Electronic', 'NonElectronic']

deals = make_test_cases(
    fields=[ 'path', 'regime' ],
    cases=[
#        ('{{sample_trades/valid/swdml/4.9/Equity_Index_Swap/EIS_2004_SnP500_USDSett.xml.swdml.xml}}', 'ESMA'),
#        ('{{sample_trades/valid/swdml/4.9/Equity_Share_Swap/4.9_ESW_EUR.xml.swdml.xml}}', 'ESMA'),
        ('{{sample_trades/valid/swdml/4.9/Index_Variance_Swap/4.9_IVS_KRW_fxFeature.xml.swdml.xml}}', 'ESMA'),
        ('{{sample_trades/valid/swdml/4.9/Share_Variance_Swap/4.9_SVS_EUR.xml.swdml.xml}}', 'ESMA'),
        ('{{sample_trades/valid/swdml/4.9/Equity_Index_Option/4.9_EIO_Eligible_For_Reporting.xml.swdml.xml}}', 'ESMA'),
        ('{{sample_trades/valid/swdml/4.9/Equity_Share_Option/4.9_ESO_EUR_2007Master.xml.swdml.xml}}', 'ESMA'),
        ('{{sample_trades/valid/swdml/4.9/Index_Dividend_Swap/4.9_IDS_AmericasPrivate.xml.swdml.xml}}', 'ESMA'),
        ('{{sample_trades/valid/swdml/4.9/Share_Dividend_Swap/1_ShareDivSwap001_Europe.xml.swdml.xml}}', 'ESMA')
        ])

class TestEquitiesES_1(EquitiesReportingBase):

    community_id = 136
    users_config = {
        'permissions': ['SingleSidedDeal.Trade'],
        'mcas': ['Equity Index Swap', 'Equity Share Swap',
                 'Equity Index Variance Swap', 'Equity Share Variance Swap',
                 'Equity Index Variance Option', 'Equity Share Variance Option',
                 'Equity Index Dividend Swap', 'Equity Share Dividend Swap',
                 'Equity Index Option', 'Equity Share Option'],
        'equities_reporting_les': True,
    }
    users = {'sender':       'bankAdapi1',
             'receiver':     'bankBdapi1',
             'receiver_ss' : 'singlesidedAssu1'}

    swdmlVersion = swig_pyapi.SWDML_4_9

    @gen_curried_tests(deal=deals)
    def testRemoveJurisdictionPTE(self, deal):
        """Remove regime jurisdiction. We should see an Exit"""

        path, regime = deal
        self.sender.bic, self.receiver.bic = 'A_EQRP', 'B1'
        self.setRCP(self.sender, self.receiver)

        with SetDFData(self, everyESMA='Yes if ESMA'):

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

            # only sender is reporting, so we get a NTR PTC on initial deal, NTR PTC on amendment, then Exit
            # only one CONF as amendment went out of jurisdiction before it went to Done
            self.assertESMAReportingState(self.sender, deal['dealId'], ['NTR', 'NTR', 'NEX'], 'STATE:PTC')
            self.assertESMAReportingState(self.sender, deal['dealId'], ['NTR' ], 'STATE:CONF')

    @gen_curried_tests(deal=deals, case=cases, amendCase=cases)
    def testAmendESMAHObligation(self, deal, case, amendCase):
        path, regime = deal

        self.sender.bic, self.receiver.bic = case
        self.setRCP(self.sender, self.receiver)

        prefix = self.community_prefix
        self.sender.les = (prefix+'BK'+case[0], prefix+'BK'+amendCase[0])
        self.receiver.les = (prefix+'BK'+case[1], prefix+'BK'+amendCase[1])

        with SetDFData(self, everyESMA='Yes if ESMA'):

            # only ESMA is required
            self.DFINFO.swReportingRegimeInformation.swObligatoryReporting = False
            del self.sender.pd.swDFReporting.swRegulatoryReportable
            del self.receiver.pd.swDFReporting.swRegulatoryReportable

            deal = CompleteDirectDeal(self.sender, self.receiver, path, **self.fnArgs())

        sender_visible = self.sender.isVisible()
        receiver_visible = self.receiver.isVisible()

        self.sender.bic, self.receiver.bic = amendCase
        self.setRCP(self.sender, self.receiver)
        with SetDFData(self, everyESMA='Yes if ESMA'):

            # only ESMA is required
            self.DFINFO.swReportingRegimeInformation.swObligatoryReporting = False
            del self.sender.pd.swDFReporting.swRegulatoryReportable
            del self.receiver.pd.swDFReporting.swRegulatoryReportable

            deal = CompleteAmendment(self.sender, self.receiver, deal['sender'], path, **self.fnArgs(makeId=False))

        for who, vis in ((self.sender, sender_visible), (self.receiver, receiver_visible)):

            if vis:
                if who == self.sender:
                    ptcExpect = [ 'NTR' ]
                else:
                    ptcExpect = []

                confExpect = [ 'NTR' ]

            else:
                ptcExpect, confExpect = ([], [])

            # visibility is different after the amend
            if who.isVisible():
                if who == self.sender:
                    ptcExpect += [ 'NTR' ]
                confExpect += [ 'NTR' ]
            elif confExpect:
                confExpect += [ 'NEX' ]

            self.assertESMAReportingState(who, deal['dealId'], ptcExpect, 'STATE:PTC', leFilter = who.les)
            self.assertESMAReportingState(who, deal['dealId'], confExpect, 'STATE:CONF', leFilter = who.les)

    @gen_curried_tests(deal=deals, case=cases, cancel=(True,False))
    def testCancelAndExit(self, deal, case, cancel):
        """Test a direct deal which is then cancelled for all LE combinations"""
        path, regime = deal

        self.sender.bic, self.receiver.bic = case
        self.setRCP(self.sender, self.receiver)

        with SetDFData(self, everyESMA='Yes if ESMA', pfe=False):

            # only ESMA is required
            self.DFINFO.swReportingRegimeInformation.swObligatoryReporting = False
            del self.sender.pd.swDFReporting.swRegulatoryReportable
            del self.receiver.pd.swDFReporting.swRegulatoryReportable

            deal = CompleteDirectDeal(self.sender, self.receiver, path, **self.fnArgs())
            if cancel:
                deal = CompleteCancellation(self.sender, self.receiver, deal['sender'], '', **self.fnArgs())
            else:
                deal = CompleteExit(self.sender, self.receiver, deal['sender'], 'noreason', **self.fnArgs())

        for who in (self.sender, self.receiver):
            expectedPTC = ['NTR']
            # equities Cancel behaves like rates cancel "booked in error"
            expectedCONF = ['NTR', 'NGC'] if cancel else ['NTR', 'NEX']
            self.assertESMAReportingState(who, deal['dealId'], expectedPTC if who.isVisible() and who == self.sender else [], 'STATE:PTC')
            self.assertESMAReportingState(who, deal['dealId'], expectedCONF if who.isVisible() else [], 'STATE:CONF')


    @gen_curried_tests(deal=deals)
    def testSingleSided(self, deal):
        """Test single sided deal """
        path, regime = deal

        self.receiver.bic, self.receiver_ss.bic = 'B_EQRP', 'A_EQRP'
        self.setRCP(self.receiver, self.receiver_ss)

        with SetDFData(self, everyESMA='Yes if ESMA'):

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

            self.assertESMAReportingState(self.receiver, deal['dealId'], ['NTR'], 'STATE:PTC')
            self.assertESMAReportingState(self.receiver, deal['dealId'], ['NTR', 'NTR'], 'STATE:CONF')
            # https://msjira.markitserv.com/browse/MWDEV-39489
            # todo: change create communities script so SSP has report on behalf of set up.
#            self.assertESMAReportingState(self.receiver, deal['dealId'], ['NTR'], 'STATE:PTC', leFilter=self.receiver_ss.bic)
#            self.assertESMAReportingState(self.receiver, deal['dealId'], ['NTR', 'NTR'], 'STATE:CONF', leFilter=self.receiver_ss.bic)


    def getAllocations(self, receiverChildLE, senderChildLE):
        block_rcp = 'partyA' if self.sender.reporting else 'partyB'
        block_usi = self._generateUSI()
        return [{'allocatedUnits': '12', 'payerLE': senderChildLE, 'receiverLE': receiverChildLE,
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
            self.assertESMAReportingState(who, dealId, [], 'STATE:PTC', childLE)
            self.assertESMAReportingState(who, dealId, ['NTR'] if self.isESMAObligated(childLE) else [], 'STATE:CONF', childLE)

    @gen_curried_tests(case=alloc_cases, numAmendments=[0, 1, 2])
    def testAllocation(self, case, numAmendments):
        """Test allocation scenarios for ESMA"""
        path = '{{sample_trades/valid/swdml/4.9/Equity_Index_Option/4.9_EIO_Eligible_For_Reporting.xml.swdml.xml}}'

        self.sender.bic, senderChildLE, self.receiver.bic, receiverChildLE, isReported, childReported = case

        prefix = self.community_prefix
        senderChildLE, receiverChildLE = prefix + 'BK' + senderChildLE, prefix + 'BK' + receiverChildLE
        self.setRCP(self.sender, self.receiver)

        # Create an allocated deal, two splits (one only errs...)
        allocations = self.getAllocations(receiverChildLE, senderChildLE)

        # 3 cases: 0=Direct to Allocated, 1=Direct->Amend to Allocated, 2=Direct->Amend->Amend to Allocated
        with SetDFData(self, everyESMA='Yes if ESMA'):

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
                extArgs = self.extArgs({'allocations':allocations})
                deal = CompleteDirectDeal(self.sender, self.receiver, path, **extArgs)

            # Wait for the child deal to be created before checking the reporting status,
            # to ensure the async allocation has completed.
            n = self.waitForChild(deal)
            # Check the parent.
            for who in (self.sender, self.receiver):
                ## For ESMA, the block trade is PTC|CONF NEW TRADE reported.
                expectedPTC = ['NTR'] * (1 + numAmendments)
                expectedCONF = ['NTR'] * (1 + numAmendments)
                self.assertESMAReportingState(who, deal['dealId'], expectedPTC if who == self.sender and who.isVisible() else [], 'STATE:PTC')
                self.assertESMAReportingState(who, deal['dealId'], expectedCONF if who.isVisible() else [], 'STATE:CONF')

            # Check the child
            #self.sender.bic, self.receiver.bic = case
            #self.setRCP(self.sender, self.receiver)
            args = (n['dealId'], n['dvh'], self.sender, senderChildLE, self.receiver, receiverChildLE )
            self.assertChildESMAReports(*args)

    @gen_curried_tests(case=cases, exercise_case=exercise_cases)
    def testExercise(self, case, exercise_case):
        exerciseType, numOpts, remOpts = exercise_case

        path = "{{sample_trades/valid/swdml/4.9/Equity_Index_Option/4.9_EIO_American.xml.swdml.xml}}"
        self.sender.bic, self.receiver.bic = case
        self.setRCP(self.sender, self.receiver)
        with SetDFData(self, everyESMA='Yes if ESMA'):

            # only ESMA is required
            self.DFINFO.swReportingRegimeInformation.swObligatoryReporting = False
            del self.sender.pd.swDFReporting.swRegulatoryReportable
            del self.receiver.pd.swDFReporting.swRegulatoryReportable

            deal = CompleteDirectDeal(self.sender, self.receiver, path, **self.fnArgs())

            # perform the full or partial exercise
            self.sender.pd.swPriceFormingEvent = False
            self.receiver.pd.swPriceFormingEvent = False

            optExXml = GetEquityExerciseXml(exerciseType, numOpts, remOpts, '2012-12-21')
            deal = CompletePostTradeEvent(self.sender, self.receiver,deal['sender'], optExXml)

#            expectedPTC = ['NTR','NTR'] if exerciseType == 'PartialExercise' else ['NTR','NEX']
#            expectedCONF = ['NTR','NTR'] if exerciseType == 'PartialExercise' else ['NTR','NEX']
            for who in (self.sender, self.receiver):
                self.assertESMAReportingState(who, deal['dealId'], ['NTR','NTR'] if who == self.sender and who.isVisible() else [], 'STATE:PTC')
                self.assertESMAReportingState(who, deal['dealId'], ['NTR','NTR'] if who.isVisible() else [], 'STATE:CONF')

    def testBreakout(self):
        """ Test submision of dividend breakout deal creates the expected reports """

        path = '{{sample_trades/valid/swdml/4.9/Index_Dividend_Swap/7_IDS4_Japan_Breakout_PARENT.xml.swdml.xml}}'

        self.sender.bic, self.receiver.bic = 'A_EQES', 'B_EQES'
        self.setRCP(self.sender, self.receiver)

        with SetDFData(self, everyESMA='Yes if ESMA'):

            # only ESMA is required
            self.DFINFO.swReportingRegimeInformation.swObligatoryReporting = False
            del self.sender.pd.swDFReporting.swRegulatoryReportable
            del self.receiver.pd.swDFReporting.swRegulatoryReportable

            deal = CompleteDirectDeal(self.sender, self.receiver, path, **self.fnArgs())

            # wait for the break-out parent to be cancelled
            self.sender.waitFor({'dealId':deal['dealId'], 'contractState':'Cancelled', 'newStateStr':'Released'})['dvh']

            # Check the parent.
            for who in (self.sender, self.receiver):
                ## For ESMA, the block trade is PTC|CONF NEW TRADE reported.
                expectedPTC = ['NTR']
                expectedCONF = ['NTR', 'NEX']
                self.assertESMAReportingState(who, deal['dealId'], expectedPTC if who == self.sender and who.isVisible() else [], 'STATE:PTC')
                self.assertESMAReportingState(who, deal['dealId'], expectedCONF if who.isVisible() else [], 'STATE:CONF')

if __name__ == "__main__":
    RunTestsIfEnabled()
