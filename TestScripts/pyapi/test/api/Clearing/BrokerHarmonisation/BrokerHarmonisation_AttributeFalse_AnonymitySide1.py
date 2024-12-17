from pyapi.util import *
from pyapi.swxml import SetValue, GetValue, Parse, NodeDoesNotExist
from pyapi.deal import CompleteBrokeredDeal
from pyapi.mwxml.mwPrivateData import *


class Test__Broker_CH_AttributeFalse(PyAPITestCase):

    users = {'broker':            'CLR002brokerAbr1',
             'receiverA':         'CLR002bankAdapi1',
             'receiverB':         'CLR002bankBdapi1'}

    #LCH used as CH in SWBML, AllowClearingBrokerClearingOnDealerToDealerTrade = TRUE          
    trades = ('{{M:\MarkitWire_QTP\TradeData\SWBML\ClientClearing\BrokerHarmonisation\Broker_NoCCFlags_EUREX.xml.swbml.xml}}',)
   
    def testBroker_MtoM_AttributeFalse_D2C(self):
        """
        MWTestName = Broker_MtoM_AttributeFalse_D2C   
        """
        print "\ntestBroker_MtoM_AttributeFalse_D2C"
        for trade in self.trades:
            self.receiverA.defaultLE, self.receiverB.defaultLE = 'CLR002BKLEA3', 'CLR002BKLEB3'
            self.receiverA.pd = PrivateData(swTradingBookId='Book1').toxml()
            self.receiverB.pd = PrivateData(swTradingBookId='Book1').toxml()
            # Submit Brokered trade
            deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, trade, submitOnly=True)[0]
            #ReceiverSideA Pick Up
            deal['receiverA'] = self.receiverA.DealPickup(deal['receiverA'], self.receiverA.pd)
            deal['receiverA'] = self.receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})['dvh']
            deal['receiverA'] = self.receiverA.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
            print deal, trade
            #ReceiverSideA checks SWML
            swmlSideA = self.receiverA.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['receiverA'])
             #print swmlSideA          
         
            self.assertEqual(GetValue(swmlSideA, '//swTradeHeader/swClientClearing'), 'true')
            self.assertEqual(GetValue(swmlSideA, '//swTradeHeader/swAutoSendForClearing'), 'true')        
            
            #ReceiverSideA checks SWDML
            swdmlSideA = self.receiverA.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['receiverA'])
            #print swdmlSideA
            self.assertEqual(GetValue(swdmlSideA, '//swTradeHeader/swClientClearing'), 'true')
            self.assertEqual(GetValue(swdmlSideA, '//swTradeHeader/swAutoSendForClearing'), 'true')
            self.assertEqual(GetValue(swdmlSideA, '//fpml:party[@id="partyA"]/fpml:partyId'), 'CLR002BKLEA3')
          
            #ReceiverSideB Pick Up
            deal['receiverB'] = self.receiverB.DealPickup(deal['receiverB'], self.receiverB.pd)
            deal['receiverB'] = self.receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})['dvh']
            deal['receiverB'] = self.receiverB.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
            #ReceiverSideB checks SWML
            swmlSideB = self.receiverB.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['receiverB'])
            self.assertEqual(GetValue(swmlSideB, '//swTradeHeader/swClientClearing'), 'true')
            self.assertEqual(GetValue(swmlSideB, '//swTradeHeader/swAutoSendForClearing'), 'true') 
            #ReceiverSideB checks SWDML
            swdmlSideB = self.receiverB.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['receiverB'])
            self.assertEqual(GetValue(swdmlSideB, '//swTradeHeader/swClientClearing'), 'true')
            self.assertEqual(GetValue(swdmlSideB, '//swTradeHeader/swAutoSendForClearing'), 'true')             
            self.assertEqual(GetValue(swdmlSideB, '//fpml:party[@id="partyB"]/fpml:partyId'), 'CLR002BKLEB3')
            
    def testBroker_NMtoNM_AttributeFalse_D2C(self):
        """
        MWTestName = Broker_NMtoNM_AttributeFalse_D2C  
        """
        print "\ntestBroker_NMtoNM_AttributeFalse_D2C"
        for trade in self.trades:
            self.receiverA.defaultLE, self.receiverB.defaultLE = 'CLR002BKLEA2', 'CLR002BKLEB2'
            self.receiverA.pd = PrivateData(swTradingBookId='Book1').toxml()
            self.receiverB.pd = PrivateData(swTradingBookId='Book1').toxml()
            # Submit Brokered trade
            deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, trade, submitOnly=True)[0]
            #ReceiverSideA Pick Up
            deal['receiverA'] = self.receiverA.DealPickup(deal['receiverA'], self.receiverA.pd)
            deal['receiverA'] = self.receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})['dvh']
            deal['receiverA'] = self.receiverA.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
            print deal, trade
            #ReceiverSideA checks SWML
            swmlSideA = self.receiverA.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['receiverA'])
             #print swmlSideA          
         
            self.assertEqual(GetValue(swmlSideA, '//swTradeHeader/swClientClearing'), 'true')
            self.assertEqual(GetValue(swmlSideA, '//swTradeHeader/swAutoSendForClearing'), 'true')        
            
            #ReceiverSideA checks SWDML
            swdmlSideA = self.receiverA.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['receiverA'])
            #print swdmlSideA
            self.assertEqual(GetValue(swdmlSideA, '//swTradeHeader/swClientClearing'), 'true')
            self.assertEqual(GetValue(swdmlSideA, '//swTradeHeader/swAutoSendForClearing'), 'true')
            self.assertEqual(GetValue(swdmlSideA, '//fpml:party[@id="partyA"]/fpml:partyId'), 'CLR002BKLEA2')
          
            #ReceiverSideB Pick Up
            deal['receiverB'] = self.receiverB.DealPickup(deal['receiverB'], self.receiverB.pd)
            deal['receiverB'] = self.receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})['dvh']
            deal['receiverB'] = self.receiverB.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
            #ReceiverSideB checks SWML
            swmlSideB = self.receiverB.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['receiverB'])
            self.assertEqual(GetValue(swmlSideB, '//swTradeHeader/swClientClearing'), 'true')
            self.assertEqual(GetValue(swmlSideB, '//swTradeHeader/swAutoSendForClearing'), 'true') 
            #ReceiverSideB checks SWDML
            swdmlSideB = self.receiverB.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['receiverB'])
            self.assertEqual(GetValue(swdmlSideB, '//swTradeHeader/swClientClearing'), 'true')
            self.assertEqual(GetValue(swdmlSideB, '//swTradeHeader/swAutoSendForClearing'), 'true')             
            self.assertEqual(GetValue(swdmlSideB, '//fpml:party[@id="partyB"]/fpml:partyId'), 'CLR002BKLEB2')            
        
 
    def testBroker_NMtoM_AttributeFalse_D2C(self):
        """
        MWTestName = Broker_NMtoM_AttributeFalse_D2C  
        """
        print "\ntestBroker_NMtoM_AttributeFalse_D2C"
        for trade in self.trades:
            self.receiverA.defaultLE, self.receiverB.defaultLE = 'CLR002BKLEA2', 'CLR002BKLEB3'
            self.receiverA.pd = PrivateData(swTradingBookId='Book1').toxml()
            self.receiverB.pd = PrivateData(swTradingBookId='Book1').toxml()
            # Submit Brokered trade
            deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, trade, submitOnly=True)[0]
            #ReceiverSideA Pick Up
            deal['receiverA'] = self.receiverA.DealPickup(deal['receiverA'], self.receiverA.pd)
            deal['receiverA'] = self.receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})['dvh']
            deal['receiverA'] = self.receiverA.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
            print deal, trade
            #ReceiverSideA checks SWML
            swmlSideA = self.receiverA.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['receiverA'])
             #print swmlSideA          
         
            self.assertEqual(GetValue(swmlSideA, '//swTradeHeader/swClientClearing'), 'true')
            self.assertEqual(GetValue(swmlSideA, '//swTradeHeader/swAutoSendForClearing'), 'true')        
            
            #ReceiverSideA checks SWDML
            swdmlSideA = self.receiverA.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['receiverA'])
            #print swdmlSideA
            self.assertEqual(GetValue(swdmlSideA, '//swTradeHeader/swClientClearing'), 'true')
            self.assertEqual(GetValue(swdmlSideA, '//swTradeHeader/swAutoSendForClearing'), 'true')
            self.assertEqual(GetValue(swdmlSideA, '//fpml:party[@id="partyA"]/fpml:partyId'), 'CLR002BKLEA2')
          
            #ReceiverSideB Pick Up
            deal['receiverB'] = self.receiverB.DealPickup(deal['receiverB'], self.receiverB.pd)
            deal['receiverB'] = self.receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})['dvh']
            deal['receiverB'] = self.receiverB.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
            #ReceiverSideB checks SWML
            swmlSideB = self.receiverB.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['receiverB'])
            self.assertEqual(GetValue(swmlSideB, '//swTradeHeader/swClientClearing'), 'true')
            self.assertEqual(GetValue(swmlSideB, '//swTradeHeader/swAutoSendForClearing'), 'true') 
            #ReceiverSideB checks SWDML
            swdmlSideB = self.receiverB.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['receiverB'])
            self.assertEqual(GetValue(swdmlSideB, '//swTradeHeader/swClientClearing'), 'true')
            self.assertEqual(GetValue(swdmlSideB, '//swTradeHeader/swAutoSendForClearing'), 'true')             
            self.assertEqual(GetValue(swdmlSideB, '//fpml:party[@id="partyB"]/fpml:partyId'), 'CLR002BKLEB3')            

    def testBroker_MtoNM_AttributeFalse_D2C(self):
        """
        MWTestName = Broker_MtoNM_AttributeFalse_D2C  
        """
        print "\ntestBroker_MtoNM_AttributeFalse_D2C"
        for trade in self.trades:
            self.receiverA.defaultLE, self.receiverB.defaultLE = 'CLR002BKLEA3', 'CLR002BKLEB2'
            self.receiverA.pd = PrivateData(swTradingBookId='Book1').toxml()
            self.receiverB.pd = PrivateData(swTradingBookId='Book1').toxml()
            # Submit Brokered trade
            deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, trade, submitOnly=True)[0]
            #ReceiverSideA Pick Up
            deal['receiverA'] = self.receiverA.DealPickup(deal['receiverA'], self.receiverA.pd)
            deal['receiverA'] = self.receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})['dvh']
            deal['receiverA'] = self.receiverA.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
            print deal, trade
            #ReceiverSideA checks SWML
            swmlSideA = self.receiverA.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['receiverA'])
             #print swmlSideA          
         
            self.assertEqual(GetValue(swmlSideA, '//swTradeHeader/swClientClearing'), 'true')
            self.assertEqual(GetValue(swmlSideA, '//swTradeHeader/swAutoSendForClearing'), 'true')        
            
            #ReceiverSideA checks SWDML
            swdmlSideA = self.receiverA.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['receiverA'])
            #print swdmlSideA
            self.assertEqual(GetValue(swdmlSideA, '//swTradeHeader/swClientClearing'), 'true')
            self.assertEqual(GetValue(swdmlSideA, '//swTradeHeader/swAutoSendForClearing'), 'true')
            self.assertEqual(GetValue(swdmlSideA, '//fpml:party[@id="partyA"]/fpml:partyId'), 'CLR002BKLEA3')
          
            #ReceiverSideB Pick Up
            deal['receiverB'] = self.receiverB.DealPickup(deal['receiverB'], self.receiverB.pd)
            deal['receiverB'] = self.receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})['dvh']
            deal['receiverB'] = self.receiverB.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
            #ReceiverSideB checks SWML
            swmlSideB = self.receiverB.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['receiverB'])
            self.assertEqual(GetValue(swmlSideB, '//swTradeHeader/swClientClearing'), 'true')
            self.assertEqual(GetValue(swmlSideB, '//swTradeHeader/swAutoSendForClearing'), 'true') 
            #ReceiverSideB checks SWDML
            swdmlSideB = self.receiverB.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['receiverB'])
            self.assertEqual(GetValue(swdmlSideB, '//swTradeHeader/swClientClearing'), 'true')
            self.assertEqual(GetValue(swdmlSideB, '//swTradeHeader/swAutoSendForClearing'), 'true')             
            self.assertEqual(GetValue(swdmlSideB, '//fpml:party[@id="partyB"]/fpml:partyId'), 'CLR002BKLEB2')        
        
if __name__ == "__main__":
    main_test()