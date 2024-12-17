from os import getenv
from uuid import *
from pyapi.util import *
from pyapi.swxml import SetValue, GetValue, Parse, NodeDoesNotExist, Print, RemoveNode, GetNode
from pyapi.deal import CompleteBrokeredDeal
from pyapi.mwxml.mwPrivateData import *
from swig_pyapi import *

class Test__Broker_CH_AttributeTrue_MtoM_Allocation(PyAPITestCase):

    users = {'broker':            'CLR001brokerAbr1',
             'receiverA':         'CLR001bankAdapi1',
             'receiverB':         'CLR001bankBdapi1'}

    #LCH used as CH in SWBML, AllowClearingBrokerClearingOnDealerToDealerTrade = TRUE          
    trades = ('{{M:\MarkitWire_QTP\TradeData\SWBML\Clearing\SEF\Allocation\Broker_SEF_MtoM_LCH_Allocation.xml.swbml.xml}}',)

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
                
    def testBroker_MtoM_AttributeTrue_D2D_Allocation(self):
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
                print swmlSideAChild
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
    
            
if __name__ == "__main__":
    main_test()