from os import getenv
from pyapi.util import *
from pyapi.swxml import SetValue, GetValue, Parse, NodeDoesNotExist, Print, RemoveNode
from pyapi.deal import CompleteBrokeredDeal
from pyapi.mwxml.mwPrivateData import *
from swig_pyapi import *
from test_common import gen_curried_tests


class Test__BrokerSEF_C2C(PyAPITestCase):
    users = {'broker':            'CLR001brokerAbr1_SEF',
             'receiverA':         'CLR001enduserCeut1',
             'receiverB':         'CLR001enduserDeut1'}
          
    
    tradeAutoProcessed = ('{{M:\MarkitWire_QTP\TradeData\SWBML\Clearing\SEF\C2C\Broker_SEF_D2C_Auto_C2C.xml.swbml.xml}}','{{M:\MarkitWire_QTP\TradeData\SWBML\Clearing\SEF\C2C\Broker_SEF_UC_Auto_C2C.xml.swbml.xml}}',)
    tradeNoAutoProcessed = ('{{M:\MarkitWire_QTP\TradeData\SWBML\Clearing\SEF\C2C\Broker_SEF_D2C_NoAuto_C2C.xml.swbml.xml}}','{{M:\MarkitWire_QTP\TradeData\SWBML\Clearing\SEF\C2C\Broker_SEF_UC_NoAuto_C2C.xml.swbml.xml}}',
                            '{{M:\MarkitWire_QTP\TradeData\SWBML\Clearing\SEF\C2C\Broker_NonSEF_D2C_NoAuto_C2C.xml.swbml.xml}}','{{M:\MarkitWire_QTP\TradeData\SWBML\Clearing\SEF\C2C\Broker_NonSEF_UC_NoAuto_C2C.xml.swbml.xml}}',
                           )
    tradeD2DNegative = ('{{M:\MarkitWire_QTP\TradeData\SWBML\Clearing\SEF\C2C\Broker_SEF_D2D_Auto_C2C.xml.swbml.xml}}','{{M:\MarkitWire_QTP\TradeData\SWBML\Clearing\SEF\C2C\Broker_SEF_D2D_NoAuto_C2C.xml.swbml.xml}}',
                        '{{M:\MarkitWire_QTP\TradeData\SWBML\Clearing\SEF\C2C\Broker_NonSEF_D2D_NoAuto_C2C.xml.swbml.xml}}',
                        )
    

    @gen_curried_tests(trade=tradeAutoProcessed)
    def testBrokerSEF_Auto_C2C(self, trade):
        """
        MWTestName = testBrokerSEF_Auto_C2C
        """
        print "\ntestBrokerSEF_Auto_C2C"
        self.receiverA.defaultLE, self.receiverB.defaultLE = 'CLR001EULEC2', 'CLR001EULED2'
        self.broker.defaultLE = 'CLR001BRLEA1'
        self.receiverA.bic, self.receiverB.bic = self.receiverA.defaultLE, self.receiverB.defaultLE
        self.receiverA.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiverB.pd = PrivateData(swTradingBookId='Book1').toxml()
        # Submit Brokered trade
        deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, trade, submitOnly=True)                
        if type(deal) is list:
            deal = deal[0]
        print deal, trade
        
        self.assertEqual('Clearing', self.receiverA.waitFor({'dealId': deal['dealId'], 'newStateStr': 'SentForClearing'})['contractState'])
        
        # Check contract state from SWML for Receiver A
        deal['receiverA'] = self.receiverA.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
        swmlSideA = self.receiverA.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['receiverA'])
        #print swml
        self.assertEqual(GetValue(swmlSideA, '//swml:swTradeStatus'), 'Clearing')
        # Check booking state from SWML for Receiver A
        self.assertEqual(GetValue(swmlSideA, '//swml:swPrivateBookingState'), 'Pending')
        # Check AutoSendForClearing from SWML for Receiver A
        self.assertEqual(GetValue(swmlSideA, '//swTradeHeader/swAutoSendForClearing'), 'true')
        print "As Expected the trade goes to Pending Clearing State for Receiver A"
        
        # Check contract state from SWML for Receiver B
        deal['receiverB'] = self.receiverB.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
        swmlSideB = self.receiverB.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['receiverB'])
        #print swml
        self.assertEqual(GetValue(swmlSideB, '//swml:swTradeStatus'), 'Clearing')
        # Check booking state from SWML for Receiver B
        self.assertEqual(GetValue(swmlSideB, '//swml:swPrivateBookingState'), 'Pending')
        # Check AutoSendForClearing from SWML for Receiver B
        self.assertEqual(GetValue(swmlSideB, '//swTradeHeader/swAutoSendForClearing'), 'true')
        print "As Expected the trade goes to Pending Clearing State for Receiver B"

    @gen_curried_tests(trade=tradeNoAutoProcessed)
    def testBrokerSEF_NoAuto_C2C(self, trade):
        """
        MWTestName = testBrokerSEF_NoAuto_C2C
        """

        print "\ntestBrokerSEF_NoAuto_C2C"
        self.receiverA.defaultLE, self.receiverB.defaultLE = 'CLR001EULEC2', 'CLR001EULED2'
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
        # for EU the Deal realease step is auto
        print "Deal Released"

        self.assertEqual('Clearing', self.receiverA.waitFor({'dealId': deal['dealId'], 'newStateStr': 'SentForClearing'})['contractState'])
        
        # Check contract state from SWML for Receiver A
        deal['receiverA'] = self.receiverA.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
        swmlSideA = self.receiverA.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['receiverA'])
        #print swml
        self.assertEqual(GetValue(swmlSideA, '//swml:swTradeStatus'), 'Clearing')
        # Check booking state from SWML for Receiver A
        self.assertEqual(GetValue(swmlSideA, '//swml:swPrivateBookingState'), 'Pending')
        # Check AutoSendForClearing from SWML for Receiver A
        self.assertEqual(GetValue(swmlSideA, '//swTradeHeader/swAutoSendForClearing'), 'true')
        print "As Expected the trade goes to Pending Clearing State for Receiver A"
        
        # Check contract state from SWML for Receiver B
        deal['receiverB'] = self.receiverB.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
        swmlSideB = self.receiverB.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['receiverB'])
        #print swml
        self.assertEqual(GetValue(swmlSideB, '//swml:swTradeStatus'), 'Clearing')
        # Check booking state from SWML for Receiver B
        self.assertEqual(GetValue(swmlSideB, '//swml:swPrivateBookingState'), 'Pending')
        # Check AutoSendForClearing from SWML for Receiver B
        self.assertEqual(GetValue(swmlSideB, '//swTradeHeader/swAutoSendForClearing'), 'true')
        print "As Expected the trade goes to Pending Clearing State for Receiver B"



    @gen_curried_tests(trade=tradeD2DNegative)
    def testBrokerSEF_D2D_Negative(self, trade):
        """
        MWTestName = testBrokerSEF_D2D_Negative
        """
        print "\ntestBrokerSEF_D2D_Negative"
        self.receiverA.defaultLE, self.receiverB.defaultLE = 'CLR001EULEC2', 'CLR001EULED2'
        self.broker.defaultLE = 'CLR001BRLEA1'
        self.receiverA.bic, self.receiverB.bic = self.receiverA.defaultLE, self.receiverB.defaultLE
        self.receiverA.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiverB.pd = PrivateData(swTradingBookId='Book1').toxml()
        # Submit Brokered trade
        try:
            deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, trade, submitOnly=True)
            
        except APIError, ex:
            if ex.return_code == SWERR_InvalidDeal:
                print "As expected the D2D deal is not submitted successfully "
            else:
                print ex
                print "check the error message"
            

           
if __name__ == "__main__":
  main_test()
