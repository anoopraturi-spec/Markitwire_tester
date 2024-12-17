from os import getenv
from uuid import *
from pyapi.util import *
from pyapi.swxml import SetValue, GetValue, Parse, NodeDoesNotExist, Print, RemoveNode, GetNode
from pyapi.deal import CompleteBrokeredDeal
from pyapi.mwxml.mwPrivateData import *
from test_reporting_base import * # enabling reporting functions 
from swig_pyapi import *
from lxml import objectify

class Test__Broker_CH_AttributeFalse_MtoM_Allocation(PyAPITestCase):

    users = {'broker':            'CLR001brokerAbr1',
             'receiverA':         'CLR001bankAdapi1',
             'receiverB':         'CLR001bankBdapi1'}

    #LCH used as CH in SWBML, AllowClearingBrokerClearingOnDealerToDealerTrade = TRUE          
    trades = ('{{M:\MarkitWire_QTP\TradeData\SWBML\Clearing\SEF\Allocation\Broker_SEF_MtoM_EUREX_Allocation.xml.swbml.xml}}',)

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
                
    def testBroker_MtoM_AttributeFalse_D2D_Allocation(self):
        """
        MWTestName = Broker_MtoM_AttributeTrue_D2D   
        """
        partyInfo = {}
        partyInfo['A'] ={}
        partyInfo['B'] ={}
        
        print "\ntestBroker_MtoM_AttributeTrue_D2D"
        for trade in self.trades:
            self.receiverA.defaultLE, self.receiverB.defaultLE = 'CLR001BKLEA3', 'CLR001BKLEB3'
            self.broker.defaultLE = 'CLR001BRLEA1'
            self.receiverA.bic, self.receiverB.bic = self.receiverA.defaultLE, self.receiverB.defaultLE
            self.receiverA.pd = PrivateData(swTradingBookId='Book1').toxml()
            self.receiverB.pd = PrivateData(swTradingBookId='Book1').toxml()
            
            #Submit Brokered trade  
            deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, trade, submitOnly=True)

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
            #print "may1"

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

            # Wait for Allocated - released notifications
            self.receiverA.waitFor({'dealId':deal['dealId'], 'contractState': 'Allocated', 'newStateStr':'Released'})
            # Wait for the 2 children to be released
            criteria = { 'contractState': 'New-Allocation', 'newStateStr': 'Released', 'swAllocatedParentTradeId': deal['dealId'] }
            AlloChildDVHs = [self.receiverA.waitFor(criteria)['dvh'] for i in xrange(2)]
           # print '--',trade,'->','brokerId:',deal['brokerId'],'dealId:',deal['dealId'],'childIds:',AlloChildDVHs

            for AlloChildDVH in AlloChildDVHs: 
                swmlSideAChild = self.receiverA.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, AlloChildDVH)
                # print swmlSideAChild
                try:               
                    value = GetValue(swmlSideAChild, '//swTradeHeader/swAutoSendForClearing')
                except NodeDoesNotExist:
                    print "As expected ReceiverSideA SWML: swAutoSendForClearing node does not exist"
                    pass

                try:               
                    value = GetValue(swmlSideAChild, '//swTradeHeader/swClientClearing')
                except NodeDoesNotExist:
                    print "As expected ReceiverSideA SWML: swClientClearing node does not exist"
                    pass     


class Test__Broker_CH_AttributeFalse_MtoNM_Allocation(PyAPITestCase):

    users = {'broker':            'CLR001brokerAbr1',
             'receiverA':         'CLR001bankAdapi1',
             'receiverB':         'CLR001bankBdapi1',
             'ClearingHouseUser':        'eurex_automation'}

    #LCH used as CH in SWBML, AllowClearingBrokerClearingOnDealerToDealerTrade = TRUE          
    trades = ('{{M:\MarkitWire_QTP\TradeData\SWBML\Clearing\SEF\Allocation\Broker_SEF_MtoNM_EUREX_Allocation.xml.swbml.xml}}',)

    def testBroker_MtoNM_AttributeFalse_D2C_Allocation(self):
        """
        MWTestName = Broker_MtoNM_AttributeFalse_D2C  
        """
        print "\ntestBroker_MtoNM_AttributeFalse_D2C"
        for trade in self.trades:
            self.receiverA.defaultLE, self.receiverB.defaultLE, self.receiverB.clearingBrokerLE = 'CLR001BKLEA3', 'CLR001BKLEB2', 'CLR001BKLED3'
            self.broker.defaultLE = 'CLR001BRLEA1'
            self.receiverA.bic, self.receiverB.bic = self.receiverA.defaultLE, self.receiverB.defaultLE
            self.receiverA.pd = PrivateData(swTradingBookId='Book1').toxml()
            self.receiverB.pd = PrivateData(swTradingBookId='Book1').toxml()

            deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, trade, submitOnly=True)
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
        
            # Wait for Allocated - released notifications
            self.receiverA.waitFor({'dealId':deal['dealId'], 'contractState': 'Allocated', 'newStateStr':'Released'})
            # Wait for the 2 children to be released
            criteria = { 'contractState': 'New-Allocation', 'newStateStr': 'Released', 'swAllocatedParentTradeId': deal['dealId'] }
            SideAAlloChildDVHs = [self.receiverA.waitFor(criteria)['dvh'] for i in xrange(2)]
           # print '--',trade,'->','brokerId:',deal['brokerId'],'dealId:',deal['dealId'],'childIds:',SideAAlloChildDVHs

            for SideAAlloChildDVH in SideAAlloChildDVHs: 
                swmlSideAChild = self.receiverA.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, SideAAlloChildDVH)
                self.assertEqual(GetValue(swmlSideAChild, '//swTradeHeader/swClientClearing'), 'true')
                self.assertEqual(GetValue(swmlSideAChild, '//swTradeHeader/swAutoSendForClearing'), 'true')     
                
            SideBAlloChildDVHs = [self.receiverB.waitFor(criteria)['dvh'] for i in xrange(2)]
          #  print '--',trade,'->','brokerId:',deal['brokerId'],'dealId:',deal['dealId'],'childIds:',SideBAlloChildDVHs
            for SideBAlloChildDVH in SideBAlloChildDVHs: 
                swmlSideBChild = self.receiverB.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, SideBAlloChildDVH)
                self.assertEqual(GetValue(swmlSideBChild, '//swTradeHeader/swClientClearing'), 'true')
                self.assertEqual(GetValue(swmlSideBChild, '//swTradeHeader/swAutoSendForClearing'), 'true')    

            
if __name__ == "__main__":
    main_test()