from os import getenv
from pyapi.util import *
from pyapi.swxml import SetValue, GetValue, Parse, NodeDoesNotExist, Print, RemoveNode
from pyapi.deal import CompleteBrokeredDeal
from pyapi.mwxml.mwPrivateData import *
from swig_pyapi import *
from test_common import gen_curried_tests


class Test__Broker_C2C_InternalTrade(PyAPITestCase):
    users = {'broker':            'CLR001brokerAbr1_SEF',
             'receiverA':         'CLR001enduserAeut1',
             'receiverB':         'CLR001enduserBeut1',
             'receiverC':   'CLR001enduserAeut2'}
          
    
    tradeAutoProcessed = ('{{M:\MarkitWire_QTP\TradeData\SWBML\Clearing\SEF\Internal_API_C2C\Broker_SEF_IRS_D2C_Auto_C2C.xml.swbml.xml}}',
    '{{M:\MarkitWire_QTP\TradeData\SWBML\Clearing\SEF\Internal_API_C2C\Broker_SEF_IRS_UC_Auto_C2C.xml.swbml.xml}}',
    '{{M:\MarkitWire_QTP\TradeData\SWBML\Clearing\SEF\Internal_API_C2C\Broker_SEF_FRA_D2C_Auto_C2C.xml.swbml.xml}}',
    '{{M:\MarkitWire_QTP\TradeData\SWBML\Clearing\SEF\Internal_API_C2C\Broker_SEF_FRA_UC_Auto_C2C.xml.swbml.xml}}', )
    tradeNoAutoProcessed = ('{{M:\MarkitWire_QTP\TradeData\SWBML\Clearing\SEF\Internal_API_C2C\Broker_NonSEF_IRS_D2C_NoAuto_C2C.xml.swbml.xml}}',
    '{{M:\MarkitWire_QTP\TradeData\SWBML\Clearing\SEF\Internal_API_C2C\Broker_NonSEF_IRS_UC_NoAuto_C2C.xml.swbml.xml}}',)
    tradeNegative = ('{{M:\MarkitWire_QTP\TradeData\SWBML\Clearing\SEF\Internal_API_C2C\Broker_NonSEF_IRS_UC_Auto_C2C_Negative.xml.swbml.xml}}',
    '{{M:\MarkitWire_QTP\TradeData\SWBML\Clearing\SEF\Internal_API_C2C\Broker_NonSEF_IRS_D2C_Auto_C2C_Negative.xml.swbml.xml}}',
    '{{M:\MarkitWire_QTP\TradeData\SWBML\Clearing\SEF\Internal_API_C2C\Broker_NonSEF_IRS_D2C_NoAuto_C2C_Negative.xml.swbml.xml}}',
    '{{M:\MarkitWire_QTP\TradeData\SWBML\Clearing\SEF\Internal_API_C2C\Broker_NonSEF_IRS_UC_NoAuto_C2C_Negative.xml.swbml.xml}}',
    '{{M:\MarkitWire_QTP\TradeData\SWBML\Clearing\SEF\Internal_API_C2C\Broker_NonSEF_FRA_UC_Auto_C2C_Negative.xml.swbml.xml}}',
    '{{M:\MarkitWire_QTP\TradeData\SWBML\Clearing\SEF\Internal_API_C2C\Broker_NonSEF_FRA_D2C_Auto_C2C_Negative.xml.swbml.xml}}',
    '{{M:\MarkitWire_QTP\TradeData\SWBML\Clearing\SEF\Internal_API_C2C\Broker_NonSEF_FRA_D2C_NoAuto_C2C_Negative.xml.swbml.xml}}',
    '{{M:\MarkitWire_QTP\TradeData\SWBML\Clearing\SEF\Internal_API_C2C\Broker_NonSEF_FRA_UC_NoAuto_C2C_Negative.xml.swbml.xml}}', )
    
    
    
    @gen_curried_tests(trade=tradeAutoProcessed)
    def testBrokerInternalAuto_C2C(self, trade):
        """
        MWTestName = testBrokerInternalAuto_C2C
        """
        print "\ntestBrokerInternalAuto_C2C"
        self.receiverA.defaultLE, self.receiverC.defaultLE = 'CLR001EULEA3', 'CLR001EULEA2'
        self.broker.defaultLE = 'CLR001BRLEA1'
        self.receiverA.bic, self.receiverC.bic = self.receiverA.defaultLE, self.receiverC.defaultLE
        self.receiverA.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiverC.pd = PrivateData(swTradingBookId='Book1',swClearingBrokerId='CLR001BKLEC3').toxml()
        # Submit Brokered trade
        deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverC, trade, submitOnly=True)                
        if type(deal) is list:
            deal = deal[0]
        print deal, trade
        
        self.assertEqual('Clearing', self.receiverA.waitFor({'dealId': deal['dealId'], 'newStateStr': 'SentForClearing'})['contractState'])
        
        # Check contract state from SWML for Receiver Side A
        deal['receiverA'] = self.receiverA.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
        swmlSideA = self.receiverA.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['receiverA'])
        #print swml
        self.assertEqual(GetValue(swmlSideA, '//swml:swTradeStatus'), 'Clearing')
        # Check booking state from SWML for Receiver Side A
        self.assertEqual(GetValue(swmlSideA, '//swml:swPrivateBookingState'), 'Pending')
        # Check AutoSendForClearing from SWML for Receiver Side A
        self.assertEqual(GetValue(swmlSideA, '//swTradeHeader/swAutoSendForClearing'), 'true')
        print "As Expected the trade goes to Pending Clearing State for Receiver A"
        
        # Check contract state from SWML for Receiver Side B
        deal['receiverB'] = self.receiverC.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
        swmlSideB = self.receiverC.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['receiverB'])
        #print swml
        self.assertEqual(GetValue(swmlSideB, '//swml:swTradeStatus'), 'Clearing')
        # Check booking state from SWML for Receiver Side B
        self.assertEqual(GetValue(swmlSideB, '//swml:swPrivateBookingState'), 'Pending')
        # Check AutoSendForClearing from SWML for Receiver Side B
        self.assertEqual(GetValue(swmlSideB, '//swTradeHeader/swAutoSendForClearing'), 'true')
        print "As Expected the trade goes to Pending Clearing State for Receiver B"
    
    
    @gen_curried_tests(trade=tradeNoAutoProcessed)
    def testBrokerInternalNoAuto_C2C(self, trade):
        """
        MWTestName = testBrokerSEF_NoAuto_C2C
        """

        print "\ntestBrokerInternalNoAuto_C2C"
        self.receiverA.defaultLE, self.receiverC.defaultLE = 'CLR001EULEA3', 'CLR001EULEA2'
        self.broker.defaultLE = 'CLR001BRLEA1'
        self.receiverA.bic, self.receiverC.bic = self.receiverA.defaultLE, self.receiverC.defaultLE
        self.receiverA.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiverC.pd = PrivateData(swTradingBookId='Book1',swClearingBrokerId='CLR001BKLEC3').toxml()
        # Submit Brokered trade
        deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverC, trade, submitOnly=True)                
        if type(deal) is list:
            deal = deal[0]
        print deal, trade
        
        #ReceiverSideA Pick Up
        deal['receiverA'] = self.receiverA.DealPickup(deal['receiverA'], self.receiverA.pd)
        deal['receiverA'] = self.receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})['dvh']
        #ReceiverSideB Pick Up
        deal['receiverB'] = self.receiverC.DealPickup(deal['receiverB'], "<PrivateData/>")
        deal['receiverB'] = self.receiverC.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})['dvh']
        # Take the deal to release from both parties
        deal['receiverA'] = self.receiverA.DealAcceptAffirm(deal['receiverA'], "<PrivateData/>")
        deal['receiverB'] = self.receiverC.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
        deal['receiverB'] = self.receiverC.DealAcceptAffirm(deal['receiverB'], self.receiverC.pd)          
        deal['receiverB'] = self.receiverC.waitFor({'dealId':deal['dealId'], 'newStateStr':'Done'})['dvh']
        # for EU the Deal realease step is auto
        print "Deal Released"

        self.assertEqual('Clearing', self.receiverA.waitFor({'dealId': deal['dealId'], 'newStateStr': 'SentForClearing'})['contractState'])
        
        # Check contract state from SWML for Receiver Side A
        deal['receiverA'] = self.receiverA.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
        swmlSideA = self.receiverA.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['receiverA'])
        #print swmlSideA
        self.assertEqual(GetValue(swmlSideA, '//swml:swTradeStatus'), 'Clearing')
        # Check booking state from SWML for Receiver Side A
        self.assertEqual(GetValue(swmlSideA, '//swml:swPrivateBookingState'), 'Pending')
        # Check AutoSendForClearing from SWML for Receiver Side A
        self.assertEqual(GetValue(swmlSideA, '//swTradeHeader/swAutoSendForClearing'), 'true')
        print "As Expected the trade goes to Pending Clearing State for Receiver A"
        
        # Check contract state from SWML for Receiver Side B
        deal['receiverB'] = self.receiverC.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
        swmlSideB = self.receiverC.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['receiverB'])
        #print swml
        self.assertEqual(GetValue(swmlSideB, '//swml:swTradeStatus'), 'Clearing')
        # Check booking state from SWML for Receiver Side B
        self.assertEqual(GetValue(swmlSideB, '//swml:swPrivateBookingState'), 'Pending')
        # Check AutoSendForClearing from SWML for Receiver Side B
        self.assertEqual(GetValue(swmlSideB, '//swTradeHeader/swAutoSendForClearing'), 'true')
        print "As Expected the trade goes to Pending Clearing State for Receiver B"
    

    
    @gen_curried_tests(trade=tradeNegative)
    def testBroker_Negative_C2C(self, trade):
        """
        MWTestName = testBroker_Negative_C2C
        """
        print "\ntestBrokerNegative_C2C"
        self.receiverA.defaultLE, self.receiverB.defaultLE = 'CLR001EULEA3', 'CLR001EULEB2'
        self.broker.defaultLE = 'CLR001BRLEA1'
        self.receiverA.bic, self.receiverB.bic = self.receiverA.defaultLE, self.receiverB.defaultLE
        self.receiverA.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiverB.pd = PrivateData(swTradingBookId='Book1',swClearingBrokerId='CLR001BKLED3').toxml()
        # Submit Brokered trade
        try:
            deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, trade, submitOnly=True)
            
        except APIError, ex:
            if ex.return_code == SWERR_InvalidDeal:
                print "As expected the deal is not submitted successfully "
                
            else:
                print ex
                print "check the error message"
            
    
        
if __name__ == "__main__":
  main_test()
