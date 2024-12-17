from os import getenv
from pyapi.util import *
from pyapi.swxml import SetValue, GetValue, Parse, NodeDoesNotExist, Print, RemoveNode
from pyapi.deal import CompleteBrokeredDeal
from pyapi.mwxml.mwPrivateData import *
from swig_pyapi import *
from test_common import gen_curried_tests


class Test__BrokerSEF_GT_Check(PyAPITestCase):
    users = {'broker':            'CLR001brokerAbr1_SEF',
             'receiverA':         'CLR001bankAdapi1_SEF',
             'receiverB':         'CLR001bankBdapi1_SEF'}
          

    tradeNoAutoProcessed = ('{{M:\MarkitWire_QTP\TradeData\SWBML\Clearing\SEF\Broker_SEF_NoAuto_GT.xml.swbml.xml}}','{{M:\MarkitWire_QTP\TradeData\SWBML\Clearing\SEF\Broker_NonSEF_NoAuto_GT.xml.swbml.xml}}')
    tradeAutoProcessed = ('{{M:\MarkitWire_QTP\TradeData\SWBML\Clearing\SEF\Broker_SEF_Auto_GT.xml.swbml.xml}}',)
        
    @gen_curried_tests(trade=tradeNoAutoProcessed)
    def testBrokerSEF_NoAuto_GTCheck(self, trade):
        """
        MWTestName = testBrokerSEF_NoAuto_GTCheck
        """

        print "\ntestBrokerSEF_NoAuto_GTCheck"
        self.receiverA.defaultLE, self.receiverB.defaultLE = 'CLR001BKLEA3', 'CLR001BKLEB3'
        self.broker.defaultLE = 'CLR001BRLEA1'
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
        # Take the deal to release from both parties
        deal['receiverA'] = self.receiverA.DealAcceptAffirm(deal['receiverA'], "<PrivateData/>")    
        deal['receiverB'] = self.receiverB.DealAcceptAffirm(deal['receiverB'], PrivateData(swTradingBookId='Book1').toxml())          
        deal['receiverB'] = self.receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr':'Done'})['dvh']
        deal['receiverB'] = self.receiverB.DealRelease(deal['receiverB'], "<PrivateData/>")
        deal['receiverA'] = self.receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr':'Done'})['dvh']
        deal['receiverA'] = self.receiverA.DealRelease(deal['receiverA'], "<PrivateData/>")
        
        print "Deal Released"

        

    @gen_curried_tests(trade=tradeAutoProcessed)
    def testBrokerSEF_Auto_GTCheck(self, trade):
        """
        MWTestName = testBrokerSEF_Auto_GTCheck
        """

        print "\ntestBrokerSEF_Auto_GTCheck"
        self.receiverA.defaultLE, self.receiverB.defaultLE = 'CLR001BKLEA3', 'CLR001BKLEB3'
        self.broker.defaultLE = 'CLR001BRLEA1'
        self.receiverA.bic, self.receiverB.bic = self.receiverA.defaultLE, self.receiverB.defaultLE
        self.receiverA.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiverB.pd = PrivateData(swTradingBookId='Book1').toxml()
        # Submit Brokered trade
        deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, trade, submitOnly=True)                
        if type(deal) is list:
            deal = deal[0]
        print deal, trade
        deal['receiverA'] = self.receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr':'Done'})['dvh']
        deal['receiverB'] = self.receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr':'Done'})['dvh']
        print "Deal Released"

        

if __name__ == "__main__":
  main_test()
