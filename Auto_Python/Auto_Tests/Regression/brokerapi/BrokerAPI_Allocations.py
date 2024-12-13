# A pyapi implementation of QTP Process Sheet: c:\Perforce\testing\MarkitWire_QTP\TestProcesses\Broker_Allocation_Process.xls

from pyapi.util import *
from pyapi.swxml import (EvalXPath, GetValue, Parse, SampleTradeInfo, GenerateNewBrokeredDealId)
from pyapi.deal import CompleteBrokeredDeal
from pyapi.mwxml.mwPrivateData import *
from pyapi.mwxml.mwswbAllocations import *
from auto_testbase import *
from auto_tradedata import *

class Test__BrokerAPI_Allocations(AutoTestBase):
    """ These tests correspond to ALM tests root\QTPTests\00 RegressionTestsByStream\Rates\BAPI\BAPI_Rates
    """
    auto_community_id = 'SRT'
    users = {'broker':         'brokerAbr1_bapialloc',
             'receiverA':      'bankAdapi1_bapialloc',
             'receiverA2':     'bankAdapi2_bapialloc',
             'ds_receiverA':   'bankAds1_bapialloc',
             'receiverB':      'bankBdapi1_bapialloc',
             'ds_receiverB':   'bankBds1_bapialloc',
             'receiverB2':     'bankBdapi2_bapialloc'}
    les = {'receiverALE':      'BKLEA1',
           'receiverBLE':      'BKLEB1',}

    permissionFiles = [os.path.join(MARKITWIRE_QTP_PATH, 'TestPermissions', 'Regression', 'pyapi', 'BrokerAPI_Allocations_PartSetup.txt'),]
    permissionDelay = 30

    rates_trades = getattr(TradeFiles, 'irs_swbml')

    @gen_curried_tests(trade=rates_trades)
    def testBrokerAPI_Allocations_2Splits(self, trade):
        """
        MWTestName = 
        MWTestProcess = 
        """
        self.log.info(self)
        inf = SampleTradeInfo(PyAPITestCase.readSrcFile(trade[2:-2])).populate()

        def MakeAllocation(amount):
            # Create a product specific allocation of the given amount including IA
            # (because we include IA, we have to manually create the allocations here)
            partyHRef = lambda party: {'href': inf.getPartyRef(party)}
            notional = allocatedNotional(inf.currency, amount)
            ia = independentAmount(paymentDetail(paymentAmount('USD', '100000')),
                                   payerPartyReference=partyHRef('A'),
                                   receiverPartyReference=partyHRef('B'))
            alloc = swbAllocation(notional, ia, swbBrokerTradeId=GenerateNewBrokeredDealId())
            if inf.allocationsRequireStreamRefs:
                alloc.payerPartyReference, alloc.receiverPartyReference = partyHRef('A'), partyHRef('B')
                alloc.swbStreamReference = {'href': inf.hash + inf.streams[0]}
            else:
                alloc.buyerPartyReference, alloc.sellerPartyReference = partyHRef('A'), partyHRef('B')
            return alloc

        inf.amount = int(float(inf.amount))
        amt1 = inf.amount / 2
        amt2 = inf.amount - amt1
        allocs = swbAllocations(swbAllocation=[MakeAllocation(amt1), MakeAllocation(amt2)])

        self.receiverA.defaultLE, self.receiverB.defaultLE = self.les['receiverALE'], self.les['receiverBLE']
        self.broker.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiverA.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiverB.pd = PrivateData(swTradingBookId='Book1').toxml()
        deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, trade, allocations=allocs, affirmWithSwdml=True)
        for who, role  in ((self.receiverA, 'receiverA'), (self.receiverB, 'receiverB')):
            swml = Parse(who.DealGetSWML(inf.version.replace('-', '.'), deal[role]))
            # Notionals
            self.assertEqual(GetValue(swml, '//swml:swAllocation[1]/fpml:allocatedNotional/fpml:amount'), str(amt1))
            self.assertEqual(GetValue(swml, '//swml:swAllocation[2]/fpml:allocatedNotional/fpml:amount'), str(amt2))
            # Independent amounts
            swAllocations = EvalXPath(swml, '//swml:swAllocations')[0]
            self.assertEqual(GetValue(swAllocations, './/swml:swAllocation[1]/fpml:independentAmount//fpml:amount'), '100000')
            self.assertEqual(GetValue(swAllocations, './/swml:swAllocation[2]/fpml:independentAmount//fpml:amount'), '100000')

            if inf.version in ('3-0', '3-1'):
                payment = EvalXPath(swml, '//fpml:additionalPayment')[0]
                self.assertEqual(GetValue(payment, 'paymentType'), 'Independent Amount')
            else:
                payment = EvalXPath(swml, '//fpml:collateral//fpml:independentAmount')[0]

            self.assertEqual(GetValue(payment, 'amount'), '200000')

        # Wait for Allocated - released notifications
        self.receiverA.waitFor({'dealId':deal['dealId'], 'contractState': 'Allocated', 'newStateStr':'Released'})
        # Wait for the 2 children to be released
        criteria = { 'contractState': 'New-Allocation', 'newStateStr': 'Released', 'swAllocatedParentTradeId': deal['dealId'] }
        nfs = [self.receiverA.waitFor(criteria)['dealId'] for i in xrange(2)]
        self.log.info('%s --> brokerId: %s dealId: %s childIds: %s' % (trade, deal['brokerId'], deal['dealId'], nfs))

    @gen_curried_tests(trade=rates_trades)
    def testBrokerAPI_Allocations_WithdrawResubmit(self, trade):
        """
        MWTestName = BAPIAlloc_API2API_Accept
        MWTestProcess = Exported\Migration\BAPIAlloc_API2API_Accept.txt

        MWTestName = BAPIAlloc_API2API_Withdraw
        MWTestProcess = Exported\Migration\BAPIAlloc_API2API_Withdraw.txt

        MWTestName = BAPIAlloc_API2API_PostAccept
        MWTestProcess = Exported\Migration\BAlloc_API2API_PostAccept.txt
        """
        self.log.info('TEST DETAILS: %s' % (self))
        inf = SampleTradeInfo(PyAPITestCase.readSrcFile(trade[2:-2])).populate()

        # FIXME: Ability to switch parties MWDEV-
        def MakeAllocation(amount):
            # Create a product specific allocation of the given amount including IA
            # (because we include IA, we have to manually create the allocations here)
            partyHRef = lambda party: {'href': inf.getPartyRef(party)}
            notional = allocatedNotional(inf.currency, amount)
            ia = independentAmount(paymentDetail(paymentAmount('USD', '100000')),
                                   payerPartyReference=partyHRef('A'),
                                   receiverPartyReference=partyHRef('B'))
            alloc = swbAllocation(notional, ia, swbBrokerTradeId=GenerateNewBrokeredDealId())
            if inf.allocationsRequireStreamRefs:
                alloc.payerPartyReference, alloc.receiverPartyReference = partyHRef('A'), partyHRef('B')
                alloc.swbStreamReference = {'href': inf.hash + inf.streams[0]}
            else:
                alloc.buyerPartyReference, alloc.sellerPartyReference = partyHRef('A'), partyHRef('B')
            return alloc

        inf.amount = int(float(inf.amount))
        amt1 = inf.amount / 2
        amt2 = inf.amount - amt1
        allocs = swbAllocations(swbAllocation=[MakeAllocation(amt1), MakeAllocation(amt2)])

        self.receiverA.defaultLE, self.receiverB.defaultLE = self.les['receiverALE'], self.les['receiverBLE']
        self.broker.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiverA.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiverB.pd = PrivateData(swTradingBookId='Book1').toxml()

        deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, trade, submitOnly=True, allocations=allocs, affirmWithSwdml=True)

        deal['receiverA'] = self.receiverA.DealPickup(deal['receiverA'], self.receiverA.pd)
        self.receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})
        self.ds_receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})
        self.broker.waitFor({'brokerId': deal['brokerId'], 'newStateStr': 'Active'})

        deal['receiverA'] = self.receiverA.DealAccept(deal['receiverA'], self.receiverA.pd)
        self.receiverA.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Accepted'})
        self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Accepted'})

        deal['broker'] = self.broker.DealWithdraw(deal['brokerId'])
        self.broker.waitFor({'brokerId': deal['brokerId'], 'newStateStr': 'Active'})

        self.log.debug('*** CompleteBrokeredDeal - Resubmit ***')
        deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, trade,
                                        resubmit=True, submitOnly=True, allocations=allocs, affirmWithSwdml=True, brokerId=deal['brokerId'])
        self.log.debug('*** CompleteBrokeredDeal - Resubmit Completed ***')
        self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'newStateStr': 'ResubmitPickedUp'})
        deal['receiverA'] = self.receiverA.waitFor({'dealId': deal['dealId'], 'newStateStr': 'ResubmitPickedUp'})['dvh']

        #deal['receiverA'] = self.receiverA.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
        deal['receiverA'] = self.receiverA.DealAcceptAffirm(deal['receiverA'], self.receiverA.pd)
        self.receiverA.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Accepted'})
        self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Accepted'})
        self.broker.waitFor({'brokerId': deal['brokerId'], 'newStateStr': 'Active'})

        deal['receiverB'] = self.receiverB.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
        deal['receiverB'] = self.receiverB.DealPickup(deal['receiverB'], self.receiverB.pd)
        self.receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})
        self.ds_receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})
        self.broker.waitFor({'brokerId': deal['brokerId'], 'newStateStr': 'Active'})

        deal['receiverB'] = self.receiverB.DealAcceptAffirm(deal['receiverB'], self.receiverB.pd)
        self.receiverB.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Accepted'})
        self.ds_receiverB.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Accepted'})
        self.broker.waitFor({'brokerId': deal['brokerId'], 'newStateStr': 'Active'})
        self.broker.waitFor({'brokerId': deal['brokerId'], 'newStateStr': 'Accepted'})
        self.receiverB.waitFor({'dealId': deal['dealId'], 'newStateStr': 'AcceptedWithThirdParty'})
        deal['receiverB'] = self.receiverB.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Done'})['dvh']
        self.ds_receiverB.waitFor({'dealId': deal['dealId'], 'newStateStr': 'AcceptedWithThirdParty'})
        self.ds_receiverB.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Done'})
        self.receiverA.waitFor({'dealId': deal['dealId'], 'newStateStr': 'AcceptedWithThirdParty'})
        deal['receiverA'] = self.receiverA.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Done'})['dvh']
        self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'newStateStr': 'AcceptedWithThirdParty'})
        self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Done'})

        deal['receiverB'] = self.receiverB.DealRelease(deal['receiverB'], self.receiverB.pd)
        self.receiverB.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
        self.ds_receiverB.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})

        deal['receiverA'] = self.receiverA.DealRelease(deal['receiverA'], self.receiverA.pd)
        self.receiverA.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
        self.ds_receiverA.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})

        for who, role  in ((self.receiverA, 'receiverA'), (self.receiverB, 'receiverB')):
            swml = Parse(who.DealGetSWML(inf.version.replace('-', '.'), deal[role]))
            # Notionals
            self.assertEqual(GetValue(swml, '//swml:swAllocation[1]/fpml:allocatedNotional/fpml:amount'), str(amt1))
            self.assertEqual(GetValue(swml, '//swml:swAllocation[2]/fpml:allocatedNotional/fpml:amount'), str(amt2))
            # Independent amounts
            swAllocations = EvalXPath(swml, '//swml:swAllocations')[0]
            self.assertEqual(GetValue(swAllocations, './/swml:swAllocation[1]/fpml:independentAmount//fpml:amount'), '100000')
            self.assertEqual(GetValue(swAllocations, './/swml:swAllocation[2]/fpml:independentAmount//fpml:amount'), '100000')

            if inf.version in ('3-0', '3-1'):
                payment = EvalXPath(swml, '//fpml:additionalPayment')[0]
                self.assertEqual(GetValue(payment, 'paymentType'), 'Independent Amount')
            else:
                payment = EvalXPath(swml, '//fpml:collateral//fpml:independentAmount')[0]

            self.assertEqual(GetValue(payment, 'amount'), '200000')

        # Wait for Allocated - released notifications
        self.receiverA.waitFor({'dealId':deal['dealId'], 'contractState': 'Allocated', 'newStateStr':'Released'})
        # Wait for the 2 children to be released
        criteria = { 'contractState': 'New-Allocation', 'newStateStr': 'Released', 'swAllocatedParentTradeId': deal['dealId'] }
        nfs = [self.receiverA.waitFor(criteria)['dealId'] for i in xrange(2)]
        self.log.info('%s --> brokerId: %s dealId: %s childIds: %s' % (trade, deal['brokerId'], deal['dealId'], nfs))

    @gen_curried_tests(trade=rates_trades)
    def testBrokerAPI_Allocations_ResubmitDiffUsers(self, trade):
        """
        MWTestName = BrokerAlloc_Revise_ResubmitDiffUser
        MWTestProcess = Exported\Migration\BAlloc_Revise_ResubmitDiffUser.txt
        """
        self.log.info(self)
        inf = SampleTradeInfo(PyAPITestCase.readSrcFile(trade[2:-2])).populate()

        # FIXME: Ability to switch parties MWDEV-
        def MakeAllocation(amount):
            # Create a product specific allocation of the given amount including IA
            # (because we include IA, we have to manually create the allocations here)
            partyHRef = lambda party: {'href': inf.getPartyRef(party)}
            notional = allocatedNotional(inf.currency, amount)
            ia = independentAmount(paymentDetail(paymentAmount('USD', '100000')),
                                   payerPartyReference=partyHRef('A'),
                                   receiverPartyReference=partyHRef('B'))
            alloc = swbAllocation(notional, ia, swbBrokerTradeId=GenerateNewBrokeredDealId())
            if inf.allocationsRequireStreamRefs:
                alloc.payerPartyReference, alloc.receiverPartyReference = partyHRef('A'), partyHRef('B')
                alloc.swbStreamReference = {'href': inf.hash + inf.streams[0]}
            else:
                alloc.buyerPartyReference, alloc.sellerPartyReference = partyHRef('A'), partyHRef('B')
            return alloc

        inf.amount = int(float(inf.amount))
        amt1 = inf.amount / 2
        amt2 = inf.amount - amt1
        allocs = swbAllocations(swbAllocation=[MakeAllocation(amt1), MakeAllocation(amt2)])

        self.receiverA.defaultLE, self.receiverB.defaultLE = self.les['receiverALE'], self.les['receiverBLE']
        self.broker.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiverA.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiverB.pd = PrivateData(swTradingBookId='Book1').toxml()

        deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, trade, submitOnly=True, allocations=allocs, affirmWithSwdml=True)

        deal['receiverA'] = self.receiverA.DealPickup(deal['receiverA'], self.receiverA.pd)
        self.receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})
        self.ds_receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})
        self.broker.waitFor({'brokerId': deal['brokerId'], 'newStateStr': 'Active'})

        deal['receiverB'] = self.receiverB.DealPickup(deal['receiverB'], self.receiverB.pd)
        self.receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})
        self.ds_receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})
        self.broker.waitFor({'brokerId': deal['brokerId'], 'newStateStr': 'Active'})

        deal['receiverA'] = self.receiverA.DealRequestRevision(deal['receiverA'], 'Please change')
        self.broker.waitFor({'brokerId': deal['brokerId'], 'newStateStr': 'Withdrawn'})
        self.receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr': 'Pending'})

        order = [self.receiverA2.DealAcceptAffirm, self.receiverB2.DealAcceptAffirm]
        deal = CompleteBrokeredDeal(self.broker, self.receiverA2, self.receiverB2, trade, acceptAffirm=True,
                                         allocations=allocs, affirmWithSwdml=True, resubmit=True, brokerId=deal['brokerId'], order=order)
        self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Accepted'})
        self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'newStateStr': 'AcceptedWithThirdParty'})
        self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Done'})
        self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Released'})
        self.ds_receiverB.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Accepted'})
        self.ds_receiverB.waitFor({'dealId': deal['dealId'], 'newStateStr': 'AcceptedWithThirdParty'})
        self.ds_receiverB.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Done'})
        self.ds_receiverB.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Released'})

        for who, role  in ((self.receiverA, 'receiverA'), (self.receiverB, 'receiverB')):
            swml = Parse(who.DealGetSWML(inf.version.replace('-', '.'), deal[role]))
            # Notionals
            self.assertEqual(GetValue(swml, '//swml:swAllocation[1]/fpml:allocatedNotional/fpml:amount'), str(amt1))
            self.assertEqual(GetValue(swml, '//swml:swAllocation[2]/fpml:allocatedNotional/fpml:amount'), str(amt2))
            # Independent amounts
            swAllocations = EvalXPath(swml, '//swml:swAllocations')[0]
            self.assertEqual(GetValue(swAllocations, './/swml:swAllocation[1]/fpml:independentAmount//fpml:amount'), '100000')
            self.assertEqual(GetValue(swAllocations, './/swml:swAllocation[2]/fpml:independentAmount//fpml:amount'), '100000')

            if inf.version in ('3-0', '3-1'):
                payment = EvalXPath(swml, '//fpml:additionalPayment')[0]
                self.assertEqual(GetValue(payment, 'paymentType'), 'Independent Amount')
            else:
                payment = EvalXPath(swml, '//fpml:collateral//fpml:independentAmount')[0]

            self.assertEqual(GetValue(payment, 'amount'), '200000')

        # Wait for Allocated - released notifications
        self.receiverA2.waitFor({'dealId':deal['dealId'], 'contractState': 'Allocated', 'newStateStr':'Released'})
        # Wait for the 2 children to be released
        criteria = { 'contractState': 'New-Allocation', 'newStateStr': 'Released', 'swAllocatedParentTradeId': deal['dealId'] }
        nfs = [self.receiverA2.waitFor(criteria)['dealId'] for i in xrange(2)]
        self.log.info('%s --> brokerId: %s dealId: %s childIds: %s' % (trade, deal['brokerId'], deal['dealId'], nfs))

    @gen_curried_tests(trade=rates_trades)
    def testBrokerAPI_Allocations_WithdrawTerminate(self, trade):
        """
        MWTestName = BAPIAlloc_Terminate3
        MWTestProcess = Exported\Migration\BAPIAlloc_Terminate3.txt
        """
        self.log.info(self)
        inf = SampleTradeInfo(PyAPITestCase.readSrcFile(trade[2:-2])).populate()

        def MakeAllocation(amount):
            # Create a product specific allocation of the given amount including IA
            # (because we include IA, we have to manually create the allocations here)
            partyHRef = lambda party: {'href': inf.getPartyRef(party)}
            notional = allocatedNotional(inf.currency, amount)
            ia = independentAmount(paymentDetail(paymentAmount('USD', '100000')),
                                   payerPartyReference=partyHRef('A'),
                                   receiverPartyReference=partyHRef('B'))
            alloc = swbAllocation(notional, ia, swbBrokerTradeId=GenerateNewBrokeredDealId())
            if inf.allocationsRequireStreamRefs:
                alloc.payerPartyReference, alloc.receiverPartyReference = partyHRef('A'), partyHRef('B')
                alloc.swbStreamReference = {'href': inf.hash + inf.streams[0]}
            else:
                alloc.buyerPartyReference, alloc.sellerPartyReference = partyHRef('A'), partyHRef('B')
            return alloc

        inf.amount = int(float(inf.amount))
        amt1 = inf.amount / 2
        amt2 = inf.amount - amt1
        allocs = swbAllocations(swbAllocation=[MakeAllocation(amt1), MakeAllocation(amt2)])

        self.receiverA.defaultLE, self.receiverB.defaultLE = self.les['receiverALE'], self.les['receiverBLE']
        self.broker.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiverA.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiverB.pd = PrivateData(swTradingBookId='Book1').toxml()
        deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, trade, submitOnly=True, allocations=allocs, affirmWithSwdml=True)

        deal['receiverA'] = self.receiverA.DealPickup(deal['receiverA'], self.receiverA.pd)
        self.receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})
        self.ds_receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})
        self.broker.waitFor({'brokerId': deal['brokerId'], 'newStateStr': 'Active'})

        deal['broker'] = self.broker.DealWithdraw(deal['brokerId'])
        self.receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr': 'Pending'})

        deal['broker'] = self.broker.DealTerminate(deal['brokerId'])
        self.receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr': 'Withdrawn'})
        deal['receiverA'] = self.receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr': 'Cancelled'})['dvh']
        self.receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr': 'Withdrawn'})

        deal['receiverA'] = self.receiverA.DealAcknowledge(deal['receiverA'])
        self.receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr': 'CancelAcknowledged'})
        self.log.info('%s --> brokerId: %s dealId: %s' % (trade, deal['brokerId'], deal['dealId']))

    @gen_curried_tests(trade=rates_trades)
    def testBrokerAPI_Allocations_TransferReject(self, trade):
        """
        MWTestName = BrokerAlloc_APickUpTransferRejects_BRejects
        MWTestProcess = Exported\Migration\BAlloc_APckUpTranRjcts_BRjct.txt
        """
        self.log.info(self)
        inf = SampleTradeInfo(PyAPITestCase.readSrcFile(trade[2:-2])).populate()

        def MakeAllocation(amount):
            # Create a product specific allocation of the given amount including IA
            # (because we include IA, we have to manually create the allocations here)
            partyHRef = lambda party: {'href': inf.getPartyRef(party)}
            notional = allocatedNotional(inf.currency, amount)
            ia = independentAmount(paymentDetail(paymentAmount('USD', '100000')),
                                   payerPartyReference=partyHRef('A'),
                                   receiverPartyReference=partyHRef('B'))
            alloc = swbAllocation(notional, ia, swbBrokerTradeId=GenerateNewBrokeredDealId())
            if inf.allocationsRequireStreamRefs:
                alloc.payerPartyReference, alloc.receiverPartyReference = partyHRef('A'), partyHRef('B')
                alloc.swbStreamReference = {'href': inf.hash + inf.streams[0]}
            else:
                alloc.buyerPartyReference, alloc.sellerPartyReference = partyHRef('A'), partyHRef('B')
            return alloc

        inf.amount = int(float(inf.amount))
        amt1 = inf.amount / 2
        amt2 = inf.amount - amt1
        allocs = swbAllocations(swbAllocation=[MakeAllocation(amt1), MakeAllocation(amt2)])

        self.receiverA.defaultLE, self.receiverB.defaultLE = self.les['receiverALE'], self.les['receiverBLE']
        self.receiverA2.defaultLE = self.receiverA.defaultLE
        self.broker.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiverA.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiverA2.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiverB.pd = PrivateData(swTradingBookId='Book1').toxml()
        deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, trade, submitOnly=True, allocations=allocs, affirmWithSwdml=True)

        deal['receiverA'] = self.receiverA.DealTransfer(deal['receiverA'], self.receiverA.pd, self.receiverA2, 'Please Finish')

        deal['receiverB'] = self.receiverB.DealPickup(deal['receiverB'], self.receiverB.pd)
        self.receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})
        self.ds_receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})
        self.broker.waitFor({'brokerId': deal['brokerId'], 'newStateStr': 'Active'})

        deal['receiverA2'] = self.receiverA2.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
        deal['receiverA2'] = self.receiverA2.DealPickup(deal['receiverA2'], self.receiverA2.pd)
        self.receiverA2.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})
        self.ds_receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})
        self.broker.waitFor({'brokerId': deal['brokerId'], 'newStateStr': 'Active'})

        deal['receiverA2'] = self.receiverA2.DealRejectDK(deal['receiverA2'], 'I reject')
        self.receiverA2.waitFor({'dealId':deal['dealId'], 'newStateStr': 'Rejected'})

        deal['receiverB'] = self.receiverB.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
        deal['receiverB'] = self.receiverB.DealRejectDK(deal['receiverB'], 'I reject')
        self.receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr': 'Rejected'})

        deal['broker'] = self.broker.DealTerminate(deal['brokerId'])
        self.log.info('%s --> brokerId: %s dealId: %s' % (trade, deal['brokerId'], deal['dealId']))

    @gen_curried_tests(trade=rates_trades)
    def testBrokerAPI_Allocations_MWDEV31915(self, trade):
        """
        https://msjira.markitserv.com/browse/MWDEV-31915
        """
        self.log.info(self)
        inf = SampleTradeInfo(PyAPITestCase.readSrcFile(trade[2:-2])).populate()

        def MakeAllocation(amount):
            # Create a product specific allocation of the given amount including IA
            # (because we include IA, we have to manually create the allocations here)
            partyHRef = lambda party: {'href': inf.getPartyRef(party)}
            notional = allocatedNotional(inf.currency, amount)
            ia = independentAmount(paymentDetail(paymentAmount('USD', '100000')),
                                   payerPartyReference=partyHRef('B'),
                                   receiverPartyReference=partyHRef('A'))
            alloc = swbAllocation(notional, ia, swbBrokerTradeId=GenerateNewBrokeredDealId())
            if inf.allocationsRequireStreamRefs:
                alloc.payerPartyReference, alloc.receiverPartyReference = partyHRef('B'), partyHRef('A')
                alloc.swbStreamReference = {'href': inf.hash + inf.streams[0]}
            else:
                alloc.buyerPartyReference, alloc.sellerPartyReference = partyHRef('B'), partyHRef('A')
            return alloc

        inf.amount = int(float(inf.amount))
        amt1 = inf.amount / 2
        amt2 = inf.amount - amt1
        allocs = swbAllocations(swbAllocation=[MakeAllocation(amt1), MakeAllocation(amt2)])
        self.receiverA.defaultLE, self.receiverB.defaultLE = self.les['receiverALE'], self.les['receiverBLE']
        self.broker.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiverA.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiverB.pd = PrivateData(swTradingBookId='Book1').toxml()

        deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, trade, submitOnly=True, allocations=allocs)

        deal['receiverA'] = self.receiverA.DealPickup(deal['receiverA'], self.receiverA.pd)
        self.receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})
        self.ds_receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})
        self.broker.waitFor({'brokerId': deal['brokerId'], 'newStateStr': 'Active'})

        deal['receiverB'] = self.receiverB.DealPickup(deal['receiverB'], self.receiverB.pd)
        self.receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})
        self.ds_receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})
        self.broker.waitFor({'brokerId': deal['brokerId'], 'newStateStr': 'Active'})

        deal['receiverA'] = self.receiverA.DealRequestRevision(deal['receiverA'], 'Please change')
        self.broker.waitFor({'brokerId': deal['brokerId'], 'newStateStr': 'Withdrawn'})
        self.receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr': 'Pending'})

        order = [self.receiverA.DealAcceptAffirm, self.receiverB.DealAcceptAffirm]
        deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, trade, acceptAffirm=True,
                                         allocations=allocs, resubmit=True, brokerId=deal['brokerId'], order=order)
        self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Accepted'})
        self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'newStateStr': 'AcceptedWithThirdParty'})
        self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Done'})
        self.ds_receiverA.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Released'})
        self.ds_receiverB.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Accepted'})
        self.ds_receiverB.waitFor({'dealId': deal['dealId'], 'newStateStr': 'AcceptedWithThirdParty'})
        self.ds_receiverB.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Done'})
        self.ds_receiverB.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Released'})

        for who, role  in ((self.receiverA, 'receiverA'), (self.receiverB, 'receiverB')):
            swml = Parse(who.DealGetSWML(inf.version.replace('-', '.'), deal[role]))
            # Notionals
            self.assertEqual(GetValue(swml, '//swml:swAllocation[1]/fpml:allocatedNotional/fpml:amount'), str(amt1))
            self.assertEqual(GetValue(swml, '//swml:swAllocation[2]/fpml:allocatedNotional/fpml:amount'), str(amt2))
            # Independent amounts
            swAllocations = EvalXPath(swml, '//swml:swAllocations')[0]
            self.assertEqual(GetValue(swAllocations, './/swml:swAllocation[1]/fpml:independentAmount//fpml:amount'), '100000')
            self.assertEqual(GetValue(swAllocations, './/swml:swAllocation[2]/fpml:independentAmount//fpml:amount'), '100000')

            if inf.version in ('3-0', '3-1'):
                payment = EvalXPath(swml, '//fpml:additionalPayment')[0]
                self.assertEqual(GetValue(payment, 'paymentType'), 'Independent Amount')
            else:
                payment = EvalXPath(swml, '//fpml:collateral//fpml:independentAmount')[0]

            self.assertEqual(GetValue(payment, 'amount'), '200000')

        # Wait for Allocated - released notifications
        self.receiverA.waitFor({'dealId':deal['dealId'], 'contractState': 'Allocated', 'newStateStr':'Released'})
        # Wait for the 2 children to be released
        criteria = { 'contractState': 'New-Allocation', 'newStateStr': 'Released', 'swAllocatedParentTradeId': deal['dealId'] }
        nfs = [self.receiverA.waitFor(criteria)['dealId'] for i in xrange(2)]
        self.log.info('%s --> brokerId: %s dealId: %s childIds: %s' % (trade, deal['brokerId'], deal['dealId'], nfs))
            
if __name__ == "__main__":
    run_autotest()

