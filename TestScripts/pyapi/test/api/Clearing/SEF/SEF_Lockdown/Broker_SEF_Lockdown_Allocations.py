from os import getenv
from pyapi.util import *
from pyapi.swxml import *
from pyapi.deal import CompleteBrokeredDeal
from pyapi.mwxml.mwPrivateData import *
from swig_pyapi import *
from test_common import gen_curried_tests


class Test__BrokerSEF_Lockdown_Allocations(PyAPITestCase):
    users = {'broker':            'CLR001brokerAbr1_SEF',
             'receiverA':         'CLR001bankAdapi1_SEF',
             'receiverB':         'CLR001bankBdapi1_SEF'}
          
    tradeD2D = ('{{M:\MarkitWire_QTP\TradeData\SWBML\Clearing\SEF\Broker_SEF_D2D_NoAuto_Lockdown.xml.swbml.xml}}',)
    tradeD2C = ('{{M:\MarkitWire_QTP\TradeData\SWBML\Clearing\SEF\Broker_SEF_D2C_NoAuto_Lockdown.xml.swbml.xml}}',)
    tradeUC = ('{{M:\MarkitWire_QTP\TradeData\SWBML\Clearing\SEF\Broker_SEF_UC_NoAuto_Lockdown.xml.swbml.xml}}',)
    
    trades = tradeD2D + tradeUC + tradeD2C

    @gen_curried_tests(trade=trades)
    def testBrokerSEF_NoAuto_Lockdown_Allocations(self, trade):
        
        print "\ntestBrokerSEF_NoAuto_Lockdown_Allocations"
        #self.receiverA.defaultLE, self.receiverB.defaultLE = 'CLR001BKLEA2', 'CLR001BKLEB2'
        if trade in self.tradeD2C:
            self.receiverA.defaultLE, self.receiverB.defaultLE = 'CLR001BKLEA3', 'CLR001BKLEB2'
        else:
            self.receiverA.defaultLE, self.receiverB.defaultLE = 'CLR001BKLEA2', 'CLR001BKLEB2'
        self.broker.defaultLE = 'CLR001BRLEA1'
        #self.receiverA.namespace = generateNamespace(self.receiverA.defaultLE)
        #self.receiverB.namespace = generateNamespace(self.receiverA.defaultLE)
        #self.broker.namespace = generateNamespace(self.broker.defaultLE)
        self.receiverA.bic, self.receiverB.bic = self.receiverA.defaultLE, self.receiverB.defaultLE
        self.receiverA.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiverB.pd = PrivateData(swTradingBookId='Book1').toxml()

        # Submit Brokered trade
        deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, trade, submitOnly=True)                
        if type(deal) is list:
            deal = deal[0]
        print deal, trade

        #ReceiverSideA Pick Up
        deal['receiverA'] = self.receiverA.DealPickup(deal['receiverA'], self.receiverA.pd)
        deal['receiverA'] = self.receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})['dvh']
        #ReceiverSideB Pick Up
        deal['receiverB'] = self.receiverB.DealPickup(deal['receiverB'], self.receiverB.pd)
        deal['receiverB'] = self.receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})['dvh']
        #ReceiverSideA Accepts
        deal['receiverA'] = self.receiverA.DealAccept(deal['receiverA'], self.receiverA.pd)
        deal['receiverA'] = self.receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr': 'Accepted'})['dvh']
        #ReceiverSideB Accepts
        deal['receiverB'] = self.receiverB.DealAccept(deal['receiverB'], self.receiverA.pd)
        deal['receiverB'] = self.receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr': 'Accepted'})['dvh']
        # get SWDML of side A
        SWDML_receiverA = self.receiverA.DealGetSWDML('4.2',deal['receiverA'])
        # Add the allocations to SWDML with Clearing broker different from the parent trade
        SWDML_receiverA = MakeAllocationTradeXml(SWDML_receiverA,[{'cb':'CLR001BKLEC5'} for i in xrange(2)])
        #Affirm the deal with Allocations added by Side A
        deal['receiverA'] = self.receiverA.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
        deal['receiverA'] = self.receiverA.DealAffirm(deal['receiverA'], SWDML_receiverA , self.receiverA.pd,'')
        deal['receiverA'] = self.receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr': 'Affirm'})['dvh']

        # now affirm the deal by Side B after updating the Clearing broker in the allocations
        deal['receiverB'] = self.receiverB.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
        SWDML_receiverB = self.receiverB.DealGetSWDML('4.2',deal['receiverB'])
        SWDML_receiverB = MakeAllocationTradeXml(SWDML_receiverB,[{'cb':'CLR001BKLED5'} for i in xrange(2)])
        
        deal['receiverB'] = self.receiverB.DealAffirm(deal['receiverB'], SWDML_receiverB , self.receiverB.pd,'')
        deal['receiverA'] = self.receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr': 'Done'})['dvh']
        print 'Deal Affirmed by both the parties'

        #Release the trade from both Parties
        deal['receiverA'] = self.receiverA.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
        deal['receiverA'] = self.receiverA.DealRelease(deal['receiverA'], "<PrivateData/>")
        deal['receiverA'] = self.receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr':'Released'})['dvh']
        deal['receiverB'] = self.receiverB.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
        deal['receiverB'] = self.receiverB.DealRelease(deal['receiverB'], "<PrivateData/>")
        deal['receiverB'] = self.receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr':'Released'})['dvh']
        print 'Deal Released by both parties'

        # Wait for Allocated - released notifications
        self.receiverA.waitFor({'dealId':deal['dealId'], 'contractState': 'Allocated', 'newStateStr':'Released'})
        # Wait for the 2 children to move to Pending Clearing State
        criteria = { 'contractState': 'New-Allocation', 'newStateStr': 'Released', 'swAllocatedParentTradeId': deal['dealId'] }
        AlloChildDVHsSideA = [self.receiverA.waitFor(criteria)['dvh'] for i in xrange(2)]
        AlloChildDVHsSideB = [self.receiverB.waitFor(criteria)['dvh'] for i in xrange(2)]

        for AlloChildDVH in AlloChildDVHsSideA:
            swmlSideAChild = self.receiverA.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, AlloChildDVH)
            #Check the Clearing broker
            self.assertEqual(GetValue(swmlSideAChild, '//swClearingBroker/partyId'), 'CLR001BKLEC5')
            print 'As Expected the Clearing Broker on the Allocation Child Ids for Party A got changed'
            
        for AlloChildDVH in AlloChildDVHsSideB:
            swmlSideBChild = self.receiverB.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, AlloChildDVH)
            #Check the Clearing broker
            self.assertEqual(GetValue(swmlSideBChild, '//swClearingBroker/partyId'), 'CLR001BKLED5')
            print 'As Expected the Clearing Broker on the Allocation Child Ids for Party B got changed'
        

if __name__ == "__main__":
  main_test()
