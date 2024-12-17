from os import getenv
from uuid import *
from mwtest_libs.mw_gennamespace import *  #new function to generate namespaces
from pyapi.util import *
from pyapi.swxml import SetValue, GetValue, Parse, NodeDoesNotExist, Print, RemoveNode
from pyapi.deal import CompleteBrokeredDeal
from pyapi.mwxml.mwPrivateData import *
from pyapi.mwxml.mwswbTradeEventReportingDetails import *  # enabling reporting swbml  
from test_reporting_base import * # enabling reporting functions 
from swig_pyapi import *
from lxml import objectify

def overrideSWBML(swbml, SEF, Anon, Auto,issuer):    
    #Remove SEF tag if parameter is set to false
    if SEF == 'false':
       # swbml = RemoveNode(swbml, 'swbExecutionVenueType')
        swbml = RemoveNode(swbml,'swbPrivatePartyTradeEventReportingDetails')
    #Set swbAnonymousTrade
    swbml = SetValue(swbml,'//swml:swbAnonymousTrade', Anon)
    # print Print(swbml)
    #Set swbAutoProcessing to true or remove tag if it is false
    if Auto == 'true':
        swbml = SetValue(swbml,'//swml:swbAutoProcessing', Auto)
         #set random usi and generated namespace into xml
        if issuer != 'false':
            usi = swbTradeEventReportingDetails(swbReportingRegimeInformation(swbUniqueTransactionId(swbIssuer=issuer, swbTradeId=uuid4().hex.upper()),
                    swbJurisdiction='DoddFrank', swbObligatoryReporting='true'))
           # print 'usi is',usi
            #insert reporting xml into swbml
            swbml = ImportFragmentAfter(swbml, '//swml:swbStructuredTradeDetails', usi.toxml(), namespace='swml')
            #print Print(swbml)
    elif Auto =='false':
        swbml = RemoveNode(swbml, 'swbAutoProcessing')
        if issuer != 'false':
            #set random usi and generated namespace into xml
            usi = swbTradeEventReportingDetails(swbReportingRegimeInformation(swbUniqueTransactionId(swbIssuer=issuer, swbTradeId=uuid4().hex.upper()),swbJurisdiction='DoddFrank', swbObligatoryReporting='true'))
            #print 'usi is',usi
            #insert reporting xml into swbml
            swbml = ImportFragmentAfter(swbml, '//swml:swbStructuredTradeDetails', usi.toxml(), namespace='swml')
            #print 'swbml ', swbml
            #print Print(swbml) 
    return swbml

class Test__BrokerAPI_SEF_ClearingXML_LE1_Check(PyAPITestCase):
   
    users = {'broker':            'CLR001brokerAbr1_SEF',
             'receiverA':         'CLR001bankAdapi1_SEF',
             'receiverB':         'CLR001bankBdapi1_SEF',
             'ClearingHouseUser':        'CME_AUTOMATION'}

    #CME used as CH in SWBML, AllowClearingBrokerClearingOnDealerToDealerTrade = TRUE          
    trades = ('{{M:\MarkitWire_QTP\TradeData\SWBML\Clearing\SEF\CME\Broker_SEF_Anon_Auto_MtoM_IneligTrade_CME.xml.swbml.xml}}',)

    def testBrokerAPI_SEF_ClearingXML_LE1_Check(self):
        """
        MWTestName = BrokerAPI_SEF_ClearingXML_LE1_Check 
        """
        print "\ntestBrokerAPI_SEF_ClearingXML_LE1_Check"
        for trade in self.trades:
            self.receiverA.defaultLE, self.receiverB.defaultLE = 'CLR001BKLEA3', 'CLR001BKLEB3'
            self.broker.defaultLE = 'CLR001BRLEA1'
            self.receiverA.bic, self.receiverB.bic = self.receiverA.defaultLE, self.receiverB.defaultLE
            self.receiverA.namespace = generateNamespace(self.receiverA.defaultLE)
            self.receiverB.namespace = generateNamespace(self.receiverA.defaultLE)
            self.broker.namespace = generateNamespace(self.broker.defaultLE)
            self.receiverA.pd = PrivateData(swTradingBookId='Book1').toxml()
            self.receiverB.pd = PrivateData(swTradingBookId='Book1').toxml()
            
            def override(swbml):             
                swbml = overrideSWBML(swbml,'true','false','true',self.broker.namespace)
               # print Print(swbml)
                return swbml            
            
            # Submit Brokered trade
            deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, trade, submitOnly=True,override=override)                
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
            print 'As expected SWML ReceiverA - Pending Clearing'
            self.assertEqual(GetValue(swmlSideA, '//fpml:party[@id="partyA"]/fpml:partyId'), 'CLR001BKLEA3')
            self.assertEqual(GetValue(swmlSideA, '//fpml:party[@id="partyA"]/fpml:partyName'), 'CLR001bklegalentityA3')
            self.assertEqual(GetValue(swmlSideA, '//fpml:party[@id="partyB"]/fpml:partyId'), 'XCMEUS4FXXX')
            self.assertEqual(GetValue(swmlSideA, '//fpml:party[@id="partyB"]/fpml:partyName'), 'CMEClearingHouseLegalEntity1')
            self.assertEqual(GetValue(swmlSideA, '//fpml:party[@id="partyC"]/fpml:partyId'), 'CLR001BKLEB3')
            self.assertEqual(GetValue(swmlSideA, '//fpml:party[@id="partyC"]/fpml:partyName'), 'CLR001bklegalentityB3')         
            #Check the LE1 in the Clearing XML
            deal['ClearingHouseUser'] = self.ClearingHouseUser.waitFor({'dealId':deal['dealId'], 'newStateStr': 'SentForClearing'})['dvh']
            clearingXML = self.ClearingHouseUser.DealGetXML(deal['ClearingHouseUser'], FpML_4_2, SWX_Clearing)
            print clearingXML

            clearingXML = objectify.fromstring(self.ClearingHouseUser.DealGetXML(deal['ClearingHouseUser'], swig_pyapi.FpML_4_6, swig_pyapi.SWX_Clearing))
            #print(objectify.dump(clearingXML))
            self.assertEqual('0000Z377', clearingXML.swTradeEventReportingDetails.swPartyTradeInformation[0].swRelatedParty.swPartyId)
            self.assertEqual('0000Z377', clearingXML.swTradeEventReportingDetails.swPartyTradeInformation[1].swRelatedParty.swPartyId)            
                           
if __name__ == "__main__":
    main_test()