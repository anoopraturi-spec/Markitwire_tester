from pyapi.util import *
from pyapi.swxml import SetValue, GetValue, Parse, NodeDoesNotExist
from pyapi.deal import CompleteBrokeredDeal
from pyapi.mwxml.mwPrivateData import *
from lxml import objectify
from swig_pyapi import FpML_4_2, SWX_Clearing


class Test__Broker_CH_AttributeFalse_MtoM(PyAPITestCase):

    users = {'broker':            'CLR001brokerAbr1',
             'receiverA':         'CLR001bankAdapi1',
             'receiverB':         'CLR001bankBdapi1',
             'ClearingHouseUser':        'eurex_automation'}

    #LCH used as CH in SWBML, AllowClearingBrokerClearingOnDealerToDealerTrade = TRUE          
    trades = ('{{M:\MarkitWire_QTP\TradeData\SWBML\ClientClearing\BrokerHarmonisation\Broker_NoCCFlags_EUREX.xml.swbml.xml}}',)
        

    def testBroker_MtoM_AttributeFalse_D2C(self):
        """
        MWTestName = Broker_MtoM_AttributeFalse_D2C   
        """
                
        print "\ntestBroker_MtoM_AttributeFalse_D2C"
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
            print deal, trade
            #ReceiverSideA checks SWML
            swmlSideA = self.receiverA.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['receiverA'])
           # print swmlSideA            
           # self.assertEqual(GetValue(swmlSideA, '//swTradeHeader/swClientClearing'), 'true')
           # self.assertEqual(GetValue(swmlSideA, '//swTradeHeader/swAutoSendForClearing'), 'true')        
            self.assertEqual(GetValue(swmlSideA, '//fpml:party[@id="partyA"]/fpml:partyId'), 'CLR001BKLEA3')
            self.assertEqual(GetValue(swmlSideA, '//fpml:party[@id="partyA"]/fpml:partyName'), 'CLR001bklegalentityA3')
            self.assertEqual(GetValue(swmlSideA, '//fpml:party[@id="partyB"]/fpml:partyId'), 'CLR001BKLEB3')
            self.assertEqual(GetValue(swmlSideA, '//fpml:party[@id="partyB"]/fpml:partyName'), 'CLR001bklegalentityB3')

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
          #  self.assertEqual(GetValue(swdmlSideA, '//swTradeHeader/swClientClearing'), 'true')
          #  self.assertEqual(GetValue(swdmlSideA, '//swTradeHeader/swAutoSendForClearing'), 'true')
            self.assertEqual(GetValue(swdmlSideA, '//fpml:party[@id="partyA"]/fpml:partyId'), 'CLR001BKLEA3')
            self.assertEqual(GetValue(swdmlSideA, '//fpml:party[@id="partyA"]/fpml:partyName'), 'CLR001bklegalentityA3')
            self.assertEqual(GetValue(swdmlSideA, '//fpml:party[@id="partyB"]/fpml:partyId'), 'CLR001BKLEB3')
            self.assertEqual(GetValue(swdmlSideA, '//fpml:party[@id="partyB"]/fpml:partyName'), 'CLR001bklegalentityB3')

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
          
            #ReceiverSideB Pick Up
            deal['receiverB'] = self.receiverB.DealPickup(deal['receiverB'], self.receiverB.pd)
            deal['receiverB'] = self.receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})['dvh']
            deal['receiverB'] = self.receiverB.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
            #ReceiverSideB checks SWML
            swmlSideB = self.receiverB.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['receiverB'])
          #  self.assertEqual(GetValue(swmlSideB, '//swTradeHeader/swClientClearing'), 'true')
          #  self.assertEqual(GetValue(swmlSideB, '//swTradeHeader/swAutoSendForClearing'), 'true')
            self.assertEqual(GetValue(swmlSideB, '//fpml:party[@id="partyA"]/fpml:partyId'), 'CLR001BKLEA3')
            self.assertEqual(GetValue(swmlSideB, '//fpml:party[@id="partyA"]/fpml:partyName'), 'CLR001bklegalentityA3')
            self.assertEqual(GetValue(swmlSideB, '//fpml:party[@id="partyB"]/fpml:partyId'), 'CLR001BKLEB3')
            self.assertEqual(GetValue(swmlSideB, '//fpml:party[@id="partyB"]/fpml:partyName'), 'CLR001bklegalentityB3')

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

            #ReceiverSideB checks SWDML
            swdmlSideB = self.receiverB.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['receiverB'])
            #self.assertEqual(GetValue(swdmlSideB, '//swTradeHeader/swClientClearing'), 'true')
            #self.assertEqual(GetValue(swdmlSideB, '//swTradeHeader/swAutoSendForClearing'), 'true')
            self.assertEqual(GetValue(swdmlSideB, '//fpml:party[@id="partyA"]/fpml:partyId'), 'CLR001BKLEA3')
            self.assertEqual(GetValue(swdmlSideB, '//fpml:party[@id="partyA"]/fpml:partyName'), 'CLR001bklegalentityA3')
            self.assertEqual(GetValue(swdmlSideB, '//fpml:party[@id="partyB"]/fpml:partyId'), 'CLR001BKLEB3')
            self.assertEqual(GetValue(swdmlSideB, '//fpml:party[@id="partyB"]/fpml:partyName'), 'CLR001bklegalentityB3')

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

            #Take the trade to Release 
            deal['receiverA'] = self.receiverA.DealAcceptAffirm(deal['receiverA'], "<PrivateData/>")
            deal['receiverB'] = self.receiverB.DealAcceptAffirm(deal['receiverB'], "<PrivateData/>")
            deal['receiverB'] = self.receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr':'Done'})['dvh']
            deal['receiverB'] = self.receiverB.DealRelease(deal['receiverB'], "<PrivateData/>")
            deal['receiverA'] = self.receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr':'Done'})['dvh']
            deal['receiverA'] = self.receiverA.DealRelease(deal['receiverA'], "<PrivateData/>")
            print "Deal released"

class Test__Broker_CH_AttributeFalse_NMtoNM(PyAPITestCase):

    users = {'broker':            'CLR001brokerAbr1',
             'receiverA':         'CLR001bankAdapi1',
             'receiverB':         'CLR001bankBdapi1',
             'ClearingHouseUser':        'eurex_automation'}

    #LCH used as CH in SWBML, AllowClearingBrokerClearingOnDealerToDealerTrade = TRUE          
    trades = ('{{M:\MarkitWire_QTP\TradeData\SWBML\ClientClearing\BrokerHarmonisation\Broker_NoCCFlags_EUREX_CBforPartyBoth.xml.swbml.xml}}',)
        
    #@disabled('MWDEV-36909')
    def testBroker_NMtoNM_AttributeFalse_D2C(self):
        """
        MWTestName = Broker_NMtoNM_AttributeFalse_D2C  
        """
        print "\ntestBroker_NMtoNM_AttributeFalse_D2C"
        for trade in self.trades:
            self.receiverA.defaultLE, self.receiverB.defaultLE, self.receiverA.clearingBrokerLE, self.receiverB.clearingBrokerLE = 'CLR001BKLEA2', 'CLR001BKLEB2', 'CLR001BKLEC3', 'CLR001BKLED3'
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
            print deal, trade
            #ReceiverSideA checks SWML
            swmlSideA = self.receiverA.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['receiverA'])
             #print swmlSideA
            self.assertEqual(GetValue(swmlSideA, '//swTradeHeader/swClientClearing'), 'true')
            self.assertEqual(GetValue(swmlSideA, '//swTradeHeader/swAutoSendForClearing'), 'true')        
            self.assertEqual(GetValue(swmlSideA, '//fpml:party[@id="partyA"]/fpml:partyId'), 'CLR001BKLEA2')
            self.assertEqual(GetValue(swmlSideA, '//fpml:party[@id="partyA"]/fpml:partyName'), 'CLR001bklegalentityA2')
            self.assertEqual(GetValue(swmlSideA, '//fpml:party[@id="partyB"]/fpml:partyId'), 'CLR001BKLEB2')
            self.assertEqual(GetValue(swmlSideA, '//fpml:party[@id="partyB"]/fpml:partyName'), 'CLR001bklegalentityB2')

            #ReceiverSideA checks SWDML
            swdmlSideA = self.receiverA.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['receiverA'])
            #print swdmlSideA
            self.assertEqual(GetValue(swdmlSideA, '//swTradeHeader/swClientClearing'), 'true')
            self.assertEqual(GetValue(swdmlSideA, '//swTradeHeader/swAutoSendForClearing'), 'true')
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
            self.assertEqual(GetValue(swmlSideB, '//swTradeHeader/swClientClearing'), 'true')
            self.assertEqual(GetValue(swmlSideB, '//swTradeHeader/swAutoSendForClearing'), 'true')
            self.assertEqual(GetValue(swmlSideB, '//fpml:party[@id="partyA"]/fpml:partyId'), 'CLR001BKLEA2')
            self.assertEqual(GetValue(swmlSideB, '//fpml:party[@id="partyA"]/fpml:partyName'), 'CLR001bklegalentityA2')
            self.assertEqual(GetValue(swmlSideB, '//fpml:party[@id="partyB"]/fpml:partyId'), 'CLR001BKLEB2')
            self.assertEqual(GetValue(swmlSideB, '//fpml:party[@id="partyB"]/fpml:partyName'), 'CLR001bklegalentityB2')
            #ReceiverSideB checks SWDML
            swdmlSideB = self.receiverB.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['receiverB'])
            self.assertEqual(GetValue(swdmlSideB, '//swTradeHeader/swClientClearing'), 'true')
            self.assertEqual(GetValue(swdmlSideB, '//swTradeHeader/swAutoSendForClearing'), 'true')
            self.assertEqual(GetValue(swdmlSideB, '//fpml:party[@id="partyA"]/fpml:partyId'), 'CLR001BKLEA2')
            self.assertEqual(GetValue(swdmlSideB, '//fpml:party[@id="partyA"]/fpml:partyName'), 'CLR001bklegalentityA2')
            self.assertEqual(GetValue(swdmlSideB, '//fpml:party[@id="partyB"]/fpml:partyId'), 'CLR001BKLEB2')
            self.assertEqual(GetValue(swdmlSideB, '//fpml:party[@id="partyB"]/fpml:partyName'), 'CLR001bklegalentityB2')        

            #Take the trade to Release 
            deal['receiverA'] = self.receiverA.DealAcceptAffirm(deal['receiverA'], PrivateData(swTradingBookId='Book1').toxml())
            deal['receiverB'] = self.receiverB.DealAcceptAffirm(deal['receiverB'], PrivateData(swTradingBookId='Book1').toxml())  
            deal['receiverB'] = self.receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr':'Done'})['dvh']
            deal['receiverB'] = self.receiverB.DealRelease(deal['receiverB'], "<PrivateData/>")
            deal['receiverA'] = self.receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr':'Done'})['dvh']
            deal['receiverA'] = self.receiverA.DealRelease(deal['receiverA'], "<PrivateData/>")
            print "Deal released"

            #Clearing House checks the ClearingXML
            deal['ClearingHouseUser'] = self.ClearingHouseUser.waitFor({'dealId':deal['dealId'], 'newStateStr': 'SentForClearing'})['dvh']
          
            clearingXML = objectify.fromstring(self.ClearingHouseUser.DealGetXML(deal['ClearingHouseUser'], swig_pyapi.FpML_4_2, swig_pyapi.SWX_Clearing))
            self.assertEqual('CLR001BKLEC3', clearingXML.swPartyClearingBroker[0].swClearingBroker.partyId)
            self.assertEqual('CLR001bklegalentityC3', clearingXML.swPartyClearingBroker[0].swClearingBroker.partyName)
            self.assertEqual('CLR001BKLED3', clearingXML.swPartyClearingBroker[1].swClearingBroker.partyId)
            self.assertEqual('CLR001bklegalentityD3', clearingXML.swPartyClearingBroker[1].swClearingBroker.partyName)         
            self.assertEqual('CLR001BKLEA2', clearingXML.swExecutingBroker.partyId)
            self.assertEqual('CLR001bklegalentityA2', clearingXML.swExecutingBroker.partyName)
            self.assertEqual('CLR001BKLEC3', clearingXML.swExecutingBroker.swClearingBrokerId)            
            self.assertEqual('CLR001BKLEB2', clearingXML.swClient.partyId)
            self.assertEqual('CLR001bklegalentityB2', clearingXML.swClient.partyName)
            self.assertEqual('CLR001BKLED3', clearingXML.swClient.swClearingBrokerId)
            
            clearingXML = self.ClearingHouseUser.DealGetXML(deal['ClearingHouseUser'], FpML_4_2, SWX_Clearing)
            #print clearingXML
            self.assertEqual(GetValue(clearingXML, '//fpml:party[@id="partyA"]/fpml:partyId'), 'CLR001BKLEA2')
            self.assertEqual(GetValue(clearingXML, '//fpml:party[@id="partyA"]/fpml:partyName'), 'CLR001bklegalentityA2')
            self.assertEqual(GetValue(clearingXML, '//fpml:party[@id="partyB"]/fpml:partyId'), 'CLR001BKLEB2')
            self.assertEqual(GetValue(clearingXML, '//fpml:party[@id="partyB"]/fpml:partyName'), 'CLR001bklegalentityB2')

class Test__Broker_CH_AttributeFalse_NMtoM(PyAPITestCase):

    users = {'broker':            'CLR001brokerAbr1',
             'receiverA':         'CLR001bankAdapi1',
             'receiverB':         'CLR001bankBdapi1',
             'ClearingHouseUser':        'eurex_automation'}

    #LCH used as CH in SWBML, AllowClearingBrokerClearingOnDealerToDealerTrade = TRUE          
    trades = ('{{M:\MarkitWire_QTP\TradeData\SWBML\ClientClearing\BrokerHarmonisation\Broker_NoCCFlags_EUREX_CBforPartyA.xml.swbml.xml}}',)
             
    def testBroker_NMtoM_AttributeFalse_D2C(self):
        """
        MWTestName = Broker_NMtoM_AttributeFalse_D2C  
        """
        print "\ntestBroker_NMtoM_AttributeFalse_D2C"
        for trade in self.trades:
            self.receiverA.defaultLE, self.receiverB.defaultLE, self.receiverA.clearingBrokerLE = 'CLR001BKLEA2', 'CLR001BKLEB3', 'CLR001BKLEC3'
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
            print deal, trade
            #ReceiverSideA checks SWML
            swmlSideA = self.receiverA.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['receiverA'])
             #print swmlSideA
            self.assertEqual(GetValue(swmlSideA, '//swTradeHeader/swClientClearing'), 'true')
            self.assertEqual(GetValue(swmlSideA, '//swTradeHeader/swAutoSendForClearing'), 'true')        
            self.assertEqual(GetValue(swmlSideA, '//fpml:party[@id="partyA"]/fpml:partyId'), 'CLR001BKLEA2')
            self.assertEqual(GetValue(swmlSideA, '//fpml:party[@id="partyA"]/fpml:partyName'), 'CLR001bklegalentityA2')
            self.assertEqual(GetValue(swmlSideA, '//fpml:party[@id="partyB"]/fpml:partyId'), 'CLR001BKLEB3')
            self.assertEqual(GetValue(swmlSideA, '//fpml:party[@id="partyB"]/fpml:partyName'), 'CLR001bklegalentityB3')

            #ReceiverSideA checks SWDML
            swdmlSideA = self.receiverA.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['receiverA'])
            #print swdmlSideA
            self.assertEqual(GetValue(swdmlSideA, '//swTradeHeader/swClientClearing'), 'true')
            self.assertEqual(GetValue(swdmlSideA, '//swTradeHeader/swAutoSendForClearing'), 'true')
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
            self.assertEqual(GetValue(swmlSideB, '//swTradeHeader/swClientClearing'), 'true')
            self.assertEqual(GetValue(swmlSideB, '//swTradeHeader/swAutoSendForClearing'), 'true')
            self.assertEqual(GetValue(swmlSideB, '//fpml:party[@id="partyA"]/fpml:partyId'), 'CLR001BKLEA2')
            self.assertEqual(GetValue(swmlSideB, '//fpml:party[@id="partyA"]/fpml:partyName'), 'CLR001bklegalentityA2')
            self.assertEqual(GetValue(swmlSideB, '//fpml:party[@id="partyB"]/fpml:partyId'), 'CLR001BKLEB3')
            self.assertEqual(GetValue(swmlSideB, '//fpml:party[@id="partyB"]/fpml:partyName'), 'CLR001bklegalentityB3')
            #ReceiverSideB checks SWDML
            swdmlSideB = self.receiverB.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['receiverB'])
            self.assertEqual(GetValue(swdmlSideB, '//swTradeHeader/swClientClearing'), 'true')
            self.assertEqual(GetValue(swdmlSideB, '//swTradeHeader/swAutoSendForClearing'), 'true')
            self.assertEqual(GetValue(swdmlSideB, '//fpml:party[@id="partyA"]/fpml:partyId'), 'CLR001BKLEA2')
            self.assertEqual(GetValue(swdmlSideB, '//fpml:party[@id="partyA"]/fpml:partyName'), 'CLR001bklegalentityA2')
            self.assertEqual(GetValue(swdmlSideB, '//fpml:party[@id="partyB"]/fpml:partyId'), 'CLR001BKLEB3')
            self.assertEqual(GetValue(swdmlSideB, '//fpml:party[@id="partyB"]/fpml:partyName'), 'CLR001bklegalentityB3')         

            #Take the trade to Release
            deal['receiverA'] = self.receiverA.DealAcceptAffirm(deal['receiverA'], PrivateData(swTradingBookId='Book1').toxml())  
            deal['receiverB'] = self.receiverB.DealAcceptAffirm(deal['receiverB'], "<PrivateData/>")            
            deal['receiverB'] = self.receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr':'Done'})['dvh']
            deal['receiverB'] = self.receiverB.DealRelease(deal['receiverB'], "<PrivateData/>")
            deal['receiverA'] = self.receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr':'Done'})['dvh']
            deal['receiverA'] = self.receiverA.DealRelease(deal['receiverA'], "<PrivateData/>")
            print "Deal released"
        
            #Clearing House checks the ClearingXML
            deal['ClearingHouseUser'] = self.ClearingHouseUser.waitFor({'dealId':deal['dealId'], 'newStateStr': 'SentForClearing'})['dvh']
          
            clearingXML = objectify.fromstring(self.ClearingHouseUser.DealGetXML(deal['ClearingHouseUser'], swig_pyapi.FpML_4_2, swig_pyapi.SWX_Clearing))
            self.assertEqual('CLR001BKLEC3', clearingXML.swPartyClearingBroker[0].swClearingBroker.partyId)
            self.assertEqual('CLR001bklegalentityC3', clearingXML.swPartyClearingBroker[0].swClearingBroker.partyName)                 
            self.assertEqual('CLR001BKLEB3', clearingXML.swExecutingBroker.partyId)
            self.assertEqual('CLR001bklegalentityB3', clearingXML.swExecutingBroker.partyName)       
            self.assertEqual('CLR001BKLEA2', clearingXML.swClient.partyId)
            self.assertEqual('CLR001bklegalentityA2', clearingXML.swClient.partyName)
            self.assertEqual('CLR001BKLEC3', clearingXML.swClient.swClearingBrokerId)
           
            clearingXML = self.ClearingHouseUser.DealGetXML(deal['ClearingHouseUser'], FpML_4_2, SWX_Clearing)
            #print clearingXML
            self.assertEqual(GetValue(clearingXML, '//fpml:party[@id="partyA"]/fpml:partyId'), 'CLR001BKLEA2')
            self.assertEqual(GetValue(clearingXML, '//fpml:party[@id="partyA"]/fpml:partyName'), 'CLR001bklegalentityA2')
            self.assertEqual(GetValue(clearingXML, '//fpml:party[@id="partyB"]/fpml:partyId'), 'CLR001BKLEB3')
            self.assertEqual(GetValue(clearingXML, '//fpml:party[@id="partyB"]/fpml:partyName'), 'CLR001bklegalentityB3')
                              
class Test__Broker_CH_AttributeFalse_MtoNM(PyAPITestCase):

    users = {'broker':            'CLR001brokerAbr1',
             'receiverA':         'CLR001bankAdapi1',
             'receiverB':         'CLR001bankBdapi1',
             'ClearingHouseUser':        'eurex_automation'}

    #LCH used as CH in SWBML, AllowClearingBrokerClearingOnDealerToDealerTrade = TRUE          
    trades = ('{{M:\MarkitWire_QTP\TradeData\SWBML\ClientClearing\BrokerHarmonisation\Broker_NoCCFlags_EUREX_CBforPartyB.xml.swbml.xml}}',)


    def testBroker_MtoNM_AttributeFalse_D2C(self):
        """
        MWTestName = Broker_MtoNM_AttributeFalse_D2C  
        """
        print "\ntestBroker_MtoNM_AttributeFalse_D2C"
        for trade in self.trades:
            self.receiverA.defaultLE, self.receiverB.defaultLE, self.receiverB.clearingBrokerLE = 'CLR001BKLEA3', 'CLR001BKLEB2', 'CLR001BKLED3'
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
            print deal, trade
            #ReceiverSideA checks SWML
            swmlSideA = self.receiverA.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['receiverA'])
             #print swmlSideA
            self.assertEqual(GetValue(swmlSideA, '//swTradeHeader/swClientClearing'), 'true')
            self.assertEqual(GetValue(swmlSideA, '//swTradeHeader/swAutoSendForClearing'), 'true')        
            self.assertEqual(GetValue(swmlSideA, '//fpml:party[@id="partyA"]/fpml:partyId'), 'CLR001BKLEA3')
            self.assertEqual(GetValue(swmlSideA, '//fpml:party[@id="partyA"]/fpml:partyName'), 'CLR001bklegalentityA3')
            self.assertEqual(GetValue(swmlSideA, '//fpml:party[@id="partyB"]/fpml:partyId'), 'CLR001BKLEB2')
            self.assertEqual(GetValue(swmlSideA, '//fpml:party[@id="partyB"]/fpml:partyName'), 'CLR001bklegalentityB2')

            #ReceiverSideA checks SWDML
            swdmlSideA = self.receiverA.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['receiverA'])
            #print swdmlSideA
            self.assertEqual(GetValue(swdmlSideA, '//swTradeHeader/swClientClearing'), 'true')
            self.assertEqual(GetValue(swdmlSideA, '//swTradeHeader/swAutoSendForClearing'), 'true')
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
            self.assertEqual(GetValue(swmlSideB, '//swTradeHeader/swClientClearing'), 'true')
            self.assertEqual(GetValue(swmlSideB, '//swTradeHeader/swAutoSendForClearing'), 'true')
            self.assertEqual(GetValue(swmlSideB, '//fpml:party[@id="partyA"]/fpml:partyId'), 'CLR001BKLEA3')
            self.assertEqual(GetValue(swmlSideB, '//fpml:party[@id="partyA"]/fpml:partyName'), 'CLR001bklegalentityA3')
            self.assertEqual(GetValue(swmlSideB, '//fpml:party[@id="partyB"]/fpml:partyId'), 'CLR001BKLEB2')
            self.assertEqual(GetValue(swmlSideB, '//fpml:party[@id="partyB"]/fpml:partyName'), 'CLR001bklegalentityB2')
            #ReceiverSideB checks SWDML
            swdmlSideB = self.receiverB.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['receiverB'])
            self.assertEqual(GetValue(swdmlSideB, '//swTradeHeader/swClientClearing'), 'true')
            self.assertEqual(GetValue(swdmlSideB, '//swTradeHeader/swAutoSendForClearing'), 'true')
            self.assertEqual(GetValue(swdmlSideB, '//fpml:party[@id="partyA"]/fpml:partyId'), 'CLR001BKLEA3')
            self.assertEqual(GetValue(swdmlSideB, '//fpml:party[@id="partyA"]/fpml:partyName'), 'CLR001bklegalentityA3')
            self.assertEqual(GetValue(swdmlSideB, '//fpml:party[@id="partyB"]/fpml:partyId'), 'CLR001BKLEB2')
            self.assertEqual(GetValue(swdmlSideB, '//fpml:party[@id="partyB"]/fpml:partyName'), 'CLR001bklegalentityB2')

            #Take the trade to Release
            deal['receiverA'] = self.receiverA.DealAcceptAffirm(deal['receiverA'], "<PrivateData/>")  
            deal['receiverB'] = self.receiverB.DealAcceptAffirm(deal['receiverB'], PrivateData(swTradingBookId='Book1').toxml())  
            deal['receiverB'] = self.receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr':'Done'})['dvh']
            deal['receiverB'] = self.receiverB.DealRelease(deal['receiverB'], "<PrivateData/>")
            deal['receiverA'] = self.receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr':'Done'})['dvh']
            deal['receiverA'] = self.receiverA.DealRelease(deal['receiverA'], "<PrivateData/>")
            print "Deal released"
        
            #Clearing House checks the ClearingXML
            deal['ClearingHouseUser'] = self.ClearingHouseUser.waitFor({'dealId':deal['dealId'], 'newStateStr': 'SentForClearing'})['dvh']
            
            clearingXML = objectify.fromstring(self.ClearingHouseUser.DealGetXML(deal['ClearingHouseUser'], swig_pyapi.FpML_4_2, swig_pyapi.SWX_Clearing))
            self.assertEqual('CLR001BKLED3', clearingXML.swPartyClearingBroker[0].swClearingBroker.partyId)
            self.assertEqual('CLR001bklegalentityD3', clearingXML.swPartyClearingBroker[0].swClearingBroker.partyName)                 
            self.assertEqual('CLR001BKLEA3', clearingXML.swExecutingBroker.partyId)
            self.assertEqual('CLR001bklegalentityA3', clearingXML.swExecutingBroker.partyName)       
            self.assertEqual('CLR001BKLEB2', clearingXML.swClient.partyId)
            self.assertEqual('CLR001bklegalentityB2', clearingXML.swClient.partyName)
            self.assertEqual('CLR001BKLED3', clearingXML.swClient.swClearingBrokerId)
           
            clearingXML = self.ClearingHouseUser.DealGetXML(deal['ClearingHouseUser'], FpML_4_2, SWX_Clearing)
            #print clearingXML
            self.assertEqual(GetValue(clearingXML, '//fpml:party[@id="partyA"]/fpml:partyId'), 'CLR001BKLEA3')
            self.assertEqual(GetValue(clearingXML, '//fpml:party[@id="partyA"]/fpml:partyName'), 'CLR001bklegalentityA3')
            self.assertEqual(GetValue(clearingXML, '//fpml:party[@id="partyB"]/fpml:partyId'), 'CLR001BKLEB2')
            self.assertEqual(GetValue(clearingXML, '//fpml:party[@id="partyB"]/fpml:partyName'), 'CLR001bklegalentityB2')
        
if __name__ == "__main__":
    main_test()