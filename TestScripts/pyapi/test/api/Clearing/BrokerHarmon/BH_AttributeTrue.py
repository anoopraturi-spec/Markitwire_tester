from pyapi.util import *
from pyapi.swxml import SetValue, GetValue, Parse, NodeDoesNotExist,Print,GetNode
from pyapi.deal import CompleteBrokeredDeal
from pyapi.mwxml.mwPrivateData import *


class Test__Broker_CH_AttributeTrue(PyAPITestCase):

    users = {'broker':            'CLR001brokerAbr1',
             'receiverA':         'CLR001bankAdapi1',
             'receiverB':         'CLR001bankBdapi1'}

    #LCH used as CH in SWBML, AllowClearingBrokerClearingOnDealerToDealerTrade = TRUE          
    trades = ('{{M:\MarkitWire_QTP\TradeData\SWBML\ClientClearing\BrokerHarmonisation\Broker_NoCCFlags_LCH.xml.swbml.xml}}',
            '{{M:\MarkitWire_QTP\TradeData\SWBML\ClientClearing\BrokerHarmonisation\Broker_NoCCFlags_LCH_CBforPartyA.xml.swbml.xml}}',)
    

    def __checkXML(self, xml, partyInfo):
        """
        Test various elements within passed in xml
        """
        for party in ['A', 'B']:
           # print "Debug1"
            for elem in ['Id', 'Name']:
                self.assertEqual(GetValue(xml, '//fpml:party[@id="party%s"]/fpml:party%s' % (party, elem)), partyInfo[party][elem])
               # print "Debug2"
              
        for path in ['//swTradeHeader/swAutoSendForClearing', '//swTradeHeader/swClientClearing']:
          #  print "test1"
            with self.assertRaises(NodeDoesNotExist):
            #    print "Debug3"
                node=GetNode(xml, path)
                print Print(node)
                #Code exits because of exception, doesn't hit this bit of code. Ask Stephen, doesn't loop through twice
             #   print "Debug4"  
              #  print "XML does not contain path:",path
      
        
                
    def testBroker_MtoM_AttributeTrue_D2D(self):
        """
        MWTestName = Broker_MtoM_AttributeTrue_D2D   
        """
        partyInfo = {}
        partyInfo['A'] ={}
        partyInfo['B'] ={}
        
        print "\ntestBroker_MtoM_AttributeTrue_D2D"
        for trade in self.trades:
            self.receiverA.defaultLE, self.receiverB.defaultLE = 'CLR001BKLEA3', 'CLR001BKLEB3'
            self.receiverA.bic, self.receiverB.bic = self.receiverA.defaultLE, self.receiverB.defaultLE
            self.receiverA.pd = PrivateData(swTradingBookId='Book1').toxml()
            self.receiverB.pd = PrivateData(swTradingBookId='Book1').toxml()
            # Submit Brokered trade
            deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, trade, submitOnly=True)
            if type(deal) is list:
                deal = deal[0]
            #ReceiverSideA Pick Up
            deal['receiverA'] = self.receiverA.DealPickup(deal['receiverA'], self.receiverA.pd)
            deal['receiverA'] = self.receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})['dvh']
            deal['receiverA'] = self.receiverA.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
            #ReceiverSideA checks SWML
            swmlSideA = self.receiverA.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['receiverA'])
            #print swml           
            print deal, trade          
            
            #ReceiverSideA checks SWML
            partyInfo['A']['Id'] = 'CLR001BKLEA3'
            partyInfo['A']['Name'] = 'CLR001bklegalentityA3'
            partyInfo['B']['Id'] = 'CLR001BKLEB3'
            partyInfo['B']['Name'] = 'CLR001bklegalentityB3'            
            swmlSideA = self.receiverA.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['receiverA'])
            self.__checkXML(swmlSideA, partyInfo)
            print "may1"

            try:               
                value = GetValue(swmlSideA, '//swTradeHeader/swAutoSendForClearing')
            except NodeDoesNotExist:
                print "As expected ReceiverSideA SWML: swAutoSendForClearing node does not exist"
                pass

            try:               
                value = GetValue(swmlSideA, '//swTradeHeader/swClientClearing')
            except NodeDoesNotExist:
                print "As expected ReceiverSideA SWML: swClientClearing node does not exist"
                pass
        
            #ReceiverSideA checks SWDML
            swdmlSideA = self.receiverA.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['receiverA'])
            #print swdmlSideA
            self.__checkXML(swdmlSideA, partyInfo)      
    
            #ReceiverSideB Pick Up
            deal['receiverB'] = self.receiverB.DealPickup(deal['receiverB'], self.receiverB.pd)
            deal['receiverB'] = self.receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})['dvh']
            deal['receiverB'] = self.receiverB.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
            #ReceiverSideB checks SWML
            swmlSideB = self.receiverB.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['receiverB'])
            self.__checkXML(swmlSideB, partyInfo)    

            #ReceiverSideB checks SWDML
            swdmlSideB = self.receiverB.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['receiverB'])
            #print swdmlSideB
            swdmlSideB = self.receiverB.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['receiverB'])
            self.__checkXML(swdmlSideB, partyInfo)
            
            #Take the trade to Release 
            deal['receiverA'] = self.receiverA.DealAcceptAffirm(deal['receiverA'], "<PrivateData/>")
            deal['receiverB'] = self.receiverB.DealAcceptAffirm(deal['receiverB'], "<PrivateData/>")
            deal['receiverB'] = self.receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr':'Done'})['dvh']
            deal['receiverB'] = self.receiverB.DealRelease(deal['receiverB'], "<PrivateData/>")
            deal['receiverA'] = self.receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr':'Done'})['dvh']
            deal['receiverA'] = self.receiverA.DealRelease(deal['receiverA'], "<PrivateData/>")

            print "Deal released"
            
  
    def testBroker_NMtoNM_AttributeTrue_D2D(self):
        """
        MWTestName = Broker_NMtoNM_AttributeTrue_D2D  
        """

        print "\ntestBroker_NMtoNM_AttributeTrue_D2D"
        for trade in self.trades:
            self.receiverA.defaultLE, self.receiverB.defaultLE = 'CLR001BKLEA2', 'CLR001BKLEB2'
            self.receiverA.bic, self.receiverB.bic = self.receiverA.defaultLE, self.receiverB.defaultLE
            self.receiverA.pd = PrivateData(swTradingBookId='Book1').toxml()
            self.receiverB.pd = PrivateData(swTradingBookId='Book1').toxml()
            # Submit Brokered trade
            deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, trade, submitOnly=True)
            if type(deal) is list:
                deal = deal[0]
            #ReceiverSideA Pick Up
            deal['receiverA'] = self.receiverA.DealPickup(deal['receiverA'], self.receiverA.pd)
            deal['receiverA'] = self.receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})['dvh']
            deal['receiverA'] = self.receiverA.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
            #ReceiverSideA checks SWML
            swmlSideA = self.receiverA.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['receiverA'])
            #print swml           
            print deal, trade            
            try:               
                value = GetValue(swmlSideA, '//swTradeHeader/swAutoSendForClearing')
            except NodeDoesNotExist:
                print "As expected ReceiverSideA SWML: swAutoSendForClearing node does not exist"
                pass

            try:               
                value = GetValue(swmlSideA, '//swTradeHeader/swClientClearing')
            except NodeDoesNotExist:
                print "As expected ReceiverSideA SWML: swClientClearing node does not exist"
                pass
            
            self.assertEqual(GetValue(swmlSideA, '//fpml:party[@id="partyA"]/fpml:partyId'), 'CLR001BKLEA2')
            self.assertEqual(GetValue(swmlSideA, '//fpml:party[@id="partyA"]/fpml:partyName'), 'CLR001bklegalentityA2')
            self.assertEqual(GetValue(swmlSideA, '//fpml:party[@id="partyB"]/fpml:partyId'), 'CLR001BKLEB2')
            self.assertEqual(GetValue(swmlSideA, '//fpml:party[@id="partyB"]/fpml:partyName'), 'CLR001bklegalentityB2')

            #ReceiverSideA checks SWDML
            swdmlSideA = self.receiverA.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['receiverA'])
            #print swdmlSideA

            try:               
                value = GetValue(swdmlSideA, '//swTradeHeader/swAutoSendForClearing')
            except NodeDoesNotExist:
                print "As expected ReceiverSideA SWDML: swAutoSendForClearing node does not exist"
                pass

            try:               
                value = GetValue(swdmlSideA, '//swTradeHeader/swClientClearing')
            except NodeDoesNotExist:
                print "As expected ReceiverSideA SWDML: swClientClearing node does not exist"
                pass

            self.assertEqual(GetValue(swdmlSideA, '//fpml:party[@id="partyA"]/fpml:partyId'), 'CLR001BKLEA2')
            self.assertEqual(GetValue(swdmlSideA, '//fpml:party[@id="partyA"]/fpml:partyName'), 'CLR001bklegalentityA2')
            self.assertEqual(GetValue(swdmlSideA, '//fpml:party[@id="partyB"]/fpml:partyId'), 'CLR001BKLEB2')
            self.assertEqual(GetValue(swdmlSideA, '//fpml:party[@id="partyB"]/fpml:partyName'), 'CLR001bklegalentityB2')

            #ReceiverSideB Pick Up
            deal['receiverB'] = self.receiverB.DealPickup(deal['receiverB'], self.receiverB.pd)
            deal['receiverB'] = self.receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})['dvh']
            deal['receiverB'] = self.receiverB.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
            #ReceiverSideB checks SWML
            swmlSideB = self.receiverB.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['receiverB'])
            #print swml           
            print deal, trade            
            try:               
                value = GetValue(swmlSideB, '//swTradeHeader/swAutoSendForClearing')
            except NodeDoesNotExist:
                print "As expected ReceiverSideB SWML: swAutoSendForClearing node does not exist"
                pass

            try:               
                value = GetValue(swmlSideB, '//swTradeHeader/swClientClearing')
            except NodeDoesNotExist:
                print "As expected ReceiverSideB SWML: swClientClearing node does not exist"
                pass

            self.assertEqual(GetValue(swmlSideB, '//fpml:party[@id="partyA"]/fpml:partyId'), 'CLR001BKLEA2')
            self.assertEqual(GetValue(swmlSideB, '//fpml:party[@id="partyA"]/fpml:partyName'), 'CLR001bklegalentityA2')
            self.assertEqual(GetValue(swmlSideB, '//fpml:party[@id="partyB"]/fpml:partyId'), 'CLR001BKLEB2')
            self.assertEqual(GetValue(swmlSideB, '//fpml:party[@id="partyB"]/fpml:partyName'), 'CLR001bklegalentityB2')

            #ReceiverSideB checks SWDML
            swdmlSideB = self.receiverB.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['receiverB'])
            #print swdmlSideB

            try:               
                value = GetValue(swdmlSideB, '//swTradeHeader/swAutoSendForClearing')
            except NodeDoesNotExist:
                print "As expected ReceiverSideB SWDML: swAutoSendForClearing node does not exist"
                pass

            try:               
                value = GetValue(swdmlSideB, '//swTradeHeader/swClientClearing')
            except NodeDoesNotExist:
                print "As expected ReceiverSideB SWDML: swClientClearing node does not exist"
                pass

            self.assertEqual(GetValue(swdmlSideB, '//fpml:party[@id="partyA"]/fpml:partyId'), 'CLR001BKLEA2')
            self.assertEqual(GetValue(swdmlSideB, '//fpml:party[@id="partyA"]/fpml:partyName'), 'CLR001bklegalentityA2')
            self.assertEqual(GetValue(swdmlSideB, '//fpml:party[@id="partyB"]/fpml:partyId'), 'CLR001BKLEB2')
            self.assertEqual(GetValue(swdmlSideB, '//fpml:party[@id="partyB"]/fpml:partyName'), 'CLR001bklegalentityB2')

    def testBroker_NMtoM_AttributeTrue_D2D(self):
        """
        MWTestName = Broker_NMtoM_AttributeTrue_D2D  
        """

        print "\ntestBroker_NMtoM_AttributeTrue_D2D"
        for trade in self.trades:
            self.receiverA.defaultLE, self.receiverB.defaultLE = 'CLR001BKLEA2', 'CLR001BKLEB3'
            self.receiverA.bic, self.receiverB.bic = self.receiverA.defaultLE, self.receiverB.defaultLE
            self.receiverA.pd = PrivateData(swTradingBookId='Book1').toxml()
            self.receiverB.pd = PrivateData(swTradingBookId='Book1').toxml()
            # Submit Brokered trade
            deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, trade, submitOnly=True)
            if type(deal) is list:
                deal = deal[0]
            #ReceiverSideA Pick Up
            deal['receiverA'] = self.receiverA.DealPickup(deal['receiverA'], self.receiverA.pd)
            deal['receiverA'] = self.receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})['dvh']
            deal['receiverA'] = self.receiverA.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
            #ReceiverSideA checks SWML
            swmlSideA = self.receiverA.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['receiverA'])
            #print swml           
            print deal, trade            
            try:               
                value = GetValue(swmlSideA, '//swTradeHeader/swAutoSendForClearing')
            except NodeDoesNotExist:
                print "As expected ReceiverSideA SWML: swAutoSendForClearing node does not exist"
                pass

            try:               
                value = GetValue(swmlSideA, '//swTradeHeader/swClientClearing')
            except NodeDoesNotExist:
                print "As expected ReceiverSideA SWML: swClientClearing node does not exist"
                pass

            self.assertEqual(GetValue(swmlSideA, '//fpml:party[@id="partyA"]/fpml:partyId'), 'CLR001BKLEA2')
            self.assertEqual(GetValue(swmlSideA, '//fpml:party[@id="partyA"]/fpml:partyName'), 'CLR001bklegalentityA2')
            self.assertEqual(GetValue(swmlSideA, '//fpml:party[@id="partyB"]/fpml:partyId'), 'CLR001BKLEB3')
            self.assertEqual(GetValue(swmlSideA, '//fpml:party[@id="partyB"]/fpml:partyName'), 'CLR001bklegalentityB3')

            #ReceiverSideA checks SWDML
            swdmlSideA = self.receiverA.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['receiverA'])
            #print swdmlSideA

            try:               
                value = GetValue(swdmlSideA, '//swTradeHeader/swAutoSendForClearing')
            except NodeDoesNotExist:
                print "As expected ReceiverSideA SWDML: swAutoSendForClearing node does not exist"
                pass

            try:               
                value = GetValue(swdmlSideA, '//swTradeHeader/swClientClearing')
            except NodeDoesNotExist:
                print "As expected ReceiverSideA SWDML: swClientClearing node does not exist"
                pass

            self.assertEqual(GetValue(swdmlSideA, '//fpml:party[@id="partyA"]/fpml:partyId'), 'CLR001BKLEA2')
            self.assertEqual(GetValue(swdmlSideA, '//fpml:party[@id="partyA"]/fpml:partyName'), 'CLR001bklegalentityA2')
            self.assertEqual(GetValue(swdmlSideA, '//fpml:party[@id="partyB"]/fpml:partyId'), 'CLR001BKLEB3')
            self.assertEqual(GetValue(swdmlSideA, '//fpml:party[@id="partyB"]/fpml:partyName'), 'CLR001bklegalentityB3')
            
            #ReceiverSideB Pick Up
            deal['receiverB'] = self.receiverB.DealPickup(deal['receiverB'], self.receiverB.pd)
            deal['receiverB'] = self.receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})['dvh']
            deal['receiverB'] = self.receiverB.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
            #ReceiverSideB checks SWML
            swmlSideB = self.receiverB.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['receiverB'])
            #print swml           
            print deal, trade            
            try:               
                value = GetValue(swmlSideB, '//swTradeHeader/swAutoSendForClearing')
            except NodeDoesNotExist:
                print "As expected ReceiverSideB SWML: swAutoSendForClearing node does not exist"
                pass

            try:               
                value = GetValue(swmlSideB, '//swTradeHeader/swClientClearing')
            except NodeDoesNotExist:
                print "As expected ReceiverSideB SWML: swClientClearing node does not exist"
                pass

            self.assertEqual(GetValue(swmlSideB, '//fpml:party[@id="partyA"]/fpml:partyId'), 'CLR001BKLEA2')
            self.assertEqual(GetValue(swmlSideB, '//fpml:party[@id="partyA"]/fpml:partyName'), 'CLR001bklegalentityA2')
            self.assertEqual(GetValue(swmlSideB, '//fpml:party[@id="partyB"]/fpml:partyId'), 'CLR001BKLEB3')
            self.assertEqual(GetValue(swmlSideB, '//fpml:party[@id="partyB"]/fpml:partyName'), 'CLR001bklegalentityB3')

            #ReceiverSideB checks SWDML
            swdmlSideB = self.receiverB.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['receiverB'])
            #print swdmlSideB

            try:               
                value = GetValue(swdmlSideB, '//swTradeHeader/swAutoSendForClearing')
            except NodeDoesNotExist:
                print "As expected ReceiverSideB SWDML: swAutoSendForClearing node does not exist"
                pass

            try:               
                value = GetValue(swdmlSideB, '//swTradeHeader/swClientClearing')
            except NodeDoesNotExist:
                print "As expected ReceiverSideB SWDML: swClientClearing node does not exist"
                pass

            self.assertEqual(GetValue(swdmlSideB, '//fpml:party[@id="partyA"]/fpml:partyId'), 'CLR001BKLEA2')
            self.assertEqual(GetValue(swdmlSideB, '//fpml:party[@id="partyA"]/fpml:partyName'), 'CLR001bklegalentityA2')
            self.assertEqual(GetValue(swdmlSideB, '//fpml:party[@id="partyB"]/fpml:partyId'), 'CLR001BKLEB3')
            self.assertEqual(GetValue(swdmlSideB, '//fpml:party[@id="partyB"]/fpml:partyName'), 'CLR001bklegalentityB3')

    def testBroker_MtoNM_AttributeTrue_D2D(self):
        """
        MWTestName = Broker_MtoNM_AttributeTrue_D2D  
        """

        print "\ntestBroker_MtoNM_AttributeTrue_D2D"
        for trade in self.trades:
            self.receiverA.defaultLE, self.receiverB.defaultLE = 'CLR001BKLEA3', 'CLR001BKLEB2'
            self.receiverA.bic, self.receiverB.bic = self.receiverA.defaultLE, self.receiverB.defaultLE
            self.receiverA.pd = PrivateData(swTradingBookId='Book1').toxml()
            self.receiverB.pd = PrivateData(swTradingBookId='Book1').toxml()
            # Submit Brokered trade
            deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, trade, submitOnly=True)
            if type(deal) is list:
                deal = deal[0]
            #ReceiverSideA Pick Up
            deal['receiverA'] = self.receiverA.DealPickup(deal['receiverA'], self.receiverA.pd)
            deal['receiverA'] = self.receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})['dvh']
            deal['receiverA'] = self.receiverA.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
            #ReceiverSideA checks SWML
            swmlSideA = self.receiverA.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['receiverA'])
            #print swml           
            print deal, trade            
            try:               
                value = GetValue(swmlSideA, '//swTradeHeader/swAutoSendForClearing')
            except NodeDoesNotExist:
                print "As expected ReceiverSideA SWML: swAutoSendForClearing node does not exist"
                pass

            try:               
                value = GetValue(swmlSideA, '//swTradeHeader/swClientClearing')
            except NodeDoesNotExist:
                print "As expected ReceiverSideA SWML: swClientClearing node does not exist"
                pass
            
            self.assertEqual(GetValue(swmlSideA, '//fpml:party[@id="partyA"]/fpml:partyId'), 'CLR001BKLEA3')
            self.assertEqual(GetValue(swmlSideA, '//fpml:party[@id="partyA"]/fpml:partyName'), 'CLR001bklegalentityA3')
            self.assertEqual(GetValue(swmlSideA, '//fpml:party[@id="partyB"]/fpml:partyId'), 'CLR001BKLEB2')
            self.assertEqual(GetValue(swmlSideA, '//fpml:party[@id="partyB"]/fpml:partyName'), 'CLR001bklegalentityB2')

            #ReceiverSideA checks SWDML
            swdmlSideA = self.receiverA.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['receiverA'])
            #print swdmlSideA

            try:               
                value = GetValue(swdmlSideA, '//swTradeHeader/swAutoSendForClearing')
            except NodeDoesNotExist:
                print "As expected ReceiverSideA SWDML: swAutoSendForClearing node does not exist"
                pass

            try:               
                value = GetValue(swdmlSideA, '//swTradeHeader/swClientClearing')
            except NodeDoesNotExist:
                print "As expected ReceiverSideA SWDML: swClientClearing node does not exist"
                pass
            
            self.assertEqual(GetValue(swdmlSideA, '//fpml:party[@id="partyA"]/fpml:partyId'), 'CLR001BKLEA3')
            self.assertEqual(GetValue(swdmlSideA, '//fpml:party[@id="partyA"]/fpml:partyName'), 'CLR001bklegalentityA3')
            self.assertEqual(GetValue(swdmlSideA, '//fpml:party[@id="partyB"]/fpml:partyId'), 'CLR001BKLEB2')
            self.assertEqual(GetValue(swdmlSideA, '//fpml:party[@id="partyB"]/fpml:partyName'), 'CLR001bklegalentityB2')

            #ReceiverSideB Pick Up
            deal['receiverB'] = self.receiverB.DealPickup(deal['receiverB'], self.receiverB.pd)
            deal['receiverB'] = self.receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})['dvh']
            deal['receiverB'] = self.receiverB.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
            #ReceiverSideB checks SWML
            swmlSideB = self.receiverB.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['receiverB'])
            #print swml           
            print deal, trade            
            try:               
                value = GetValue(swmlSideB, '//swTradeHeader/swAutoSendForClearing')
            except NodeDoesNotExist:
                print "As expected ReceiverSideB SWML: swAutoSendForClearing node does not exist"
                pass

            try:               
                value = GetValue(swmlSideB, '//swTradeHeader/swClientClearing')
            except NodeDoesNotExist:
                print "As expected ReceiverSideB SWML: swClientClearing node does not exist"
                pass

            self.assertEqual(GetValue(swmlSideB, '//fpml:party[@id="partyA"]/fpml:partyId'), 'CLR001BKLEA3')
            self.assertEqual(GetValue(swmlSideB, '//fpml:party[@id="partyA"]/fpml:partyName'), 'CLR001bklegalentityA3')
            self.assertEqual(GetValue(swmlSideB, '//fpml:party[@id="partyB"]/fpml:partyId'), 'CLR001BKLEB2')
            self.assertEqual(GetValue(swmlSideB, '//fpml:party[@id="partyB"]/fpml:partyName'), 'CLR001bklegalentityB2')

            #ReceiverSideB checks SWDML
            swdmlSideB = self.receiverB.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['receiverB'])
            #print swdmlSideB

            try:               
                value = GetValue(swdmlSideB, '//swTradeHeader/swAutoSendForClearing')
            except NodeDoesNotExist:
                print "As expected ReceiverSideB SWDML: swAutoSendForClearing node does not exist"
                pass

            try:               
                value = GetValue(swdmlSideB, '//swTradeHeader/swClientClearing')
            except NodeDoesNotExist:
                print "As expected ReceiverSideB SWDML: swClientClearing node does not exist"
                pass

            self.assertEqual(GetValue(swdmlSideB, '//fpml:party[@id="partyA"]/fpml:partyId'), 'CLR001BKLEA3')
            self.assertEqual(GetValue(swdmlSideB, '//fpml:party[@id="partyA"]/fpml:partyName'), 'CLR001bklegalentityA3')
            self.assertEqual(GetValue(swdmlSideB, '//fpml:party[@id="partyB"]/fpml:partyId'), 'CLR001BKLEB2')
            self.assertEqual(GetValue(swdmlSideB, '//fpml:party[@id="partyB"]/fpml:partyName'), 'CLR001bklegalentityB2')
    
            
if __name__ == "__main__":
    main_test()