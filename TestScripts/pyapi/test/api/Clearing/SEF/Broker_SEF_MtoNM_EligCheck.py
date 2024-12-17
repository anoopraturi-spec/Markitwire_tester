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


def overrideSWBML(swbml, SEF, Anon, Auto,issuer):
    #Note: This will overwrite swdml the Clearing Broker      
    swbml = SetValue(swbml,'//swml:swbPartyClearingBroker[1]//swml:swbClearingBroker//swml:partyId', 'CLR001BKLED3')
    swbml = SetValue(swbml,'//swml:swbPartyClearingBroker[1]//swml:swbClearingBroker//swml:partyName', 'CLR001bklegalentityD3')
    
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
                    swbJurisdiction='DoddFrank', swbObligatoryReporting='false'))
            print 'usi is',usi
            #insert reporting xml into swbml
            swbml = ImportFragmentAfter(swbml, '//swml:swbStructuredTradeDetails', usi.toxml(), namespace='swml')
            #print 'swbml ', swbml
    elif Auto =='false':
        swbml = RemoveNode(swbml, 'swbAutoProcessing')
        if issuer != 'false':
            #set random usi and generated namespace into xml
            usi = swbTradeEventReportingDetails(swbReportingRegimeInformation(swbUniqueTransactionId(swbIssuer=issuer, swbTradeId=uuid4().hex.upper()),swbJurisdiction='DoddFrank', swbObligatoryReporting='false'))
            print 'usi is',usi
            #insert reporting xml into swbml
            swbml = ImportFragmentAfter(swbml, '//swml:swbStructuredTradeDetails', usi.toxml(), namespace='swml')
            #print 'swbml ', swbml
     #   print Print(swbml) 
    return swbml

class Test__Broker_SEF_MtoNM_EligCheck_IneligTrade(PyAPITestCase):

    users = {'broker':            'CLR001brokerAbr1_SEF',
             'receiverA':         'CLR001bankAdapi1_SEF',
             'receiverB':         'CLR001bankBdapi1_SEF'}

    #LCH used as CH in SWBML, AllowClearingBrokerClearingOnDealerToDealerTrade = TRUE          
    trades = ('{{M:\MarkitWire_QTP\TradeData\SWBML\Clearing\SEF\Broker_SEF_Anon_Auto_MtoNM_IneligTrade.xml.swbml.xml}}',)

    def testBroker_SEF_Anon_Auto_MtoNM_IneligTrade(self):
        """
        MWTestName = Broker_SEF_Anon_Auto_MtoNM_IneligTrade 
        """

        print "\ntestBroker_SEF_Anon_Auto_MtoNM_IneligTrade"
        for trade in self.trades:
            self.receiverA.defaultLE, self.receiverB.defaultLE = 'CLR001BKLEA3', 'CLR001BKLEB2'
            self.broker.defaultLE = 'CLR001BRLEA1'
            self.receiverA.namespace = generateNamespace(self.receiverA.defaultLE)
            self.receiverB.namespace = generateNamespace(self.receiverA.defaultLE)
            self.broker.namespace = generateNamespace(self.broker.defaultLE)
            self.receiverA.bic, self.receiverB.bic = self.receiverA.defaultLE, self.receiverB.defaultLE
            self.receiverA.pd = PrivateData(swTradingBookId='Book1').toxml()
            self.receiverB.pd = PrivateData(swTradingBookId='Book1').toxml()
            
            def override(swbml):             
                swbml = overrideSWBML(swbml,'true','true','true',self.broker.namespace)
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
            #print swmlSideA
            self.assertEqual(GetValue(swmlSideA, '//swTradeHeader/swAnonymousTrade'), 'true')
            self.assertEqual(GetValue(swmlSideA, '//fpml:party[@id="partyA"]/fpml:partyId'), 'CLR001BKLEA3')
            self.assertEqual(GetValue(swmlSideA, '//fpml:party[@id="partyA"]/fpml:partyName'), 'CLR001bklegalentityA3')
            self.assertEqual(GetValue(swmlSideA, '//fpml:party[@id="partyB"]/fpml:partyId'), 'LCHLGB22XXX')
            self.assertEqual(GetValue(swmlSideA, '//fpml:party[@id="partyB"]/fpml:partyName'), 'LCH.Clearnet Limited')
            self.assertEqual(GetValue(swmlSideA, '//fpml:party[@id="partyC"]/fpml:partyId'), 'NDLEXXXX')
            self.assertEqual(GetValue(swmlSideA, '//fpml:party[@id="partyC"]/fpml:partyName'), 'Non Disclosed Legal Entity')

            # Check contract state from SWML for Receiver B
            deal['receiverB'] = self.receiverB.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
            swmlSideB = self.receiverB.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['receiverB'])
            #print swml
            self.assertEqual(GetValue(swmlSideB, '//swml:swTradeStatus'), 'Clearing')
            # Check booking state from SWML for Receiver B
            self.assertEqual(GetValue(swmlSideB, '//swml:swPrivateBookingState'), 'Pending')
            # Check AutoSendForClearing from SWML for Receiver B
            self.assertEqual(GetValue(swmlSideB, '//swTradeHeader/swAutoSendForClearing'), 'true')
            print 'As expected SWML ReceiverB - Pending Clearing'
            #print swmlSideB
            self.assertEqual(GetValue(swmlSideB, '//swTradeHeader/swAnonymousTrade'), 'true')
            self.assertEqual(GetValue(swmlSideB, '//fpml:party[@id="partyA"]/fpml:partyId'), 'CLR001BKLED3')
            self.assertEqual(GetValue(swmlSideB, '//fpml:party[@id="partyA"]/fpml:partyName'), 'CLR001bklegalentityD3')
            self.assertEqual(GetValue(swmlSideB, '//fpml:party[@id="partyB"]/fpml:partyId'), 'CLR001BKLEB2')
            self.assertEqual(GetValue(swmlSideB, '//fpml:party[@id="partyB"]/fpml:partyName'), 'CLR001bklegalentityB2')
            self.assertEqual(GetValue(swmlSideB, '//fpml:party[@id="partyC"]/fpml:partyId'), 'NDLEXXXX')
            self.assertEqual(GetValue(swmlSideB, '//fpml:party[@id="partyC"]/fpml:partyName'), 'Non Disclosed Legal Entity')

    def testBroker_SEF_NoAnon_Auto_MtoNM_IneligTrade(self):
        """
        MWTestName = Broker_SEF_NoAnon_Auto_MtoNM_IneligTrade 
        """

        print "\ntestBroker_SEF_NoAnon_Auto_MtoNM_IneligTrade"
        for trade in self.trades:
            self.receiverA.defaultLE, self.receiverB.defaultLE = 'CLR001BKLEA3', 'CLR001BKLEB2'
            self.broker.defaultLE = 'CLR001BRLEA1'
            self.receiverA.namespace = generateNamespace(self.receiverA.defaultLE)
            self.receiverB.namespace = generateNamespace(self.receiverA.defaultLE)
            self.broker.namespace = generateNamespace(self.broker.defaultLE)
            self.receiverA.bic, self.receiverB.bic = self.receiverA.defaultLE, self.receiverB.defaultLE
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
            #print swmlSideA
            self.assertEqual(GetValue(swmlSideA, '//fpml:party[@id="partyA"]/fpml:partyId'), 'CLR001BKLEA3')
            self.assertEqual(GetValue(swmlSideA, '//fpml:party[@id="partyA"]/fpml:partyName'), 'CLR001bklegalentityA3')
            self.assertEqual(GetValue(swmlSideA, '//fpml:party[@id="partyB"]/fpml:partyId'), 'LCHLGB22XXX')
            self.assertEqual(GetValue(swmlSideA, '//fpml:party[@id="partyB"]/fpml:partyName'), 'LCH.Clearnet Limited')
            self.assertEqual(GetValue(swmlSideA, '//fpml:party[@id="partyC"]/fpml:partyId'), 'CLR001BKLEB2')
            self.assertEqual(GetValue(swmlSideA, '//fpml:party[@id="partyC"]/fpml:partyName'), 'CLR001bklegalentityB2')

            # Check contract state from SWML for Receiver B
            deal['receiverB'] = self.receiverB.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
            swmlSideB = self.receiverB.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['receiverB'])
            #print swml
            self.assertEqual(GetValue(swmlSideB, '//swml:swTradeStatus'), 'Clearing')
            # Check booking state from SWML for Receiver B
            self.assertEqual(GetValue(swmlSideB, '//swml:swPrivateBookingState'), 'Pending')
            # Check AutoSendForClearing from SWML for Receiver B
            self.assertEqual(GetValue(swmlSideB, '//swTradeHeader/swAutoSendForClearing'), 'true')
            print 'As expected SWML ReceiverB - Pending Clearing'
            #print swmlSideB
            self.assertEqual(GetValue(swmlSideB, '//fpml:party[@id="partyA"]/fpml:partyId'), 'CLR001BKLED3')
            self.assertEqual(GetValue(swmlSideB, '//fpml:party[@id="partyA"]/fpml:partyName'), 'CLR001bklegalentityD3')
            self.assertEqual(GetValue(swmlSideB, '//fpml:party[@id="partyB"]/fpml:partyId'), 'CLR001BKLEB2')
            self.assertEqual(GetValue(swmlSideB, '//fpml:party[@id="partyB"]/fpml:partyName'), 'CLR001bklegalentityB2')
            self.assertEqual(GetValue(swmlSideB, '//fpml:party[@id="partyC"]/fpml:partyId'), 'CLR001BKLEA3')
            self.assertEqual(GetValue(swmlSideB, '//fpml:party[@id="partyC"]/fpml:partyName'), 'CLR001bklegalentityA3')

    def testBroker_SEF_NoAnon_NoAuto_MtoNM_IneligTrade(self):
        """
        MWTestName = Broker_SEF_NoAnon_NoAuto_MtoNM_IneligTrade 
        """

        print "\ntestBroker_SEF_NoAnon_NoAuto_MtoNM_IneligTrade"
        for trade in self.trades:
            self.receiverA.defaultLE, self.receiverB.defaultLE = 'CLR001BKLEA3', 'CLR001BKLEB2'
            self.broker.defaultLE = 'CLR001BRLEA1'
            self.receiverA.namespace = generateNamespace(self.receiverA.defaultLE)
            self.receiverB.namespace = generateNamespace(self.receiverA.defaultLE)
            self.broker.namespace = generateNamespace(self.broker.defaultLE)
            self.receiverA.bic, self.receiverB.bic = self.receiverA.defaultLE, self.receiverB.defaultLE
            self.receiverA.pd = PrivateData(swTradingBookId='Book1').toxml()
            self.receiverB.pd = PrivateData(swTradingBookId='Book1').toxml()
            
            def override(swbml):             
                swbml = overrideSWBML(swbml,'true','false','false',self.broker.namespace)
                # print Print(swbml)
                return swbml            
      
            # Submit Brokered trade            
            try:
                deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, trade, submitOnly=True,override=override)
                 #print deal, trade
            except APIError, ex:
              #   print ex.return_code
                if ex.return_code == SWERR_NotEligibleForClearing:
                    print 'As exptected - Trade not eligible for clearing'
                    pass
                else:
                    print ex
                    print 'Check the return error message'

    def testBroker_NoSEF_NoAnon_NoAuto_MtoNM_IneligTrade(self):
        """
        MWTestName = Broker_NoSEF_NoAnon_NoAuto_MtoNM_IneligTrade 
        """

        print "\ntestBroker_NoSEF_NoAnon_NoAuto_MtoNM_IneligTrade"
        for trade in self.trades:
            self.receiverA.defaultLE, self.receiverB.defaultLE = 'CLR001BKLEA3', 'CLR001BKLEB2'
            self.broker.defaultLE = 'CLR001BRLEA1'
            self.receiverA.namespace = generateNamespace(self.receiverA.defaultLE)
            self.receiverB.namespace = generateNamespace(self.receiverA.defaultLE)
            self.broker.namespace = generateNamespace(self.broker.defaultLE)
            self.receiverA.bic, self.receiverB.bic = self.receiverA.defaultLE, self.receiverB.defaultLE
            self.receiverA.pd = PrivateData(swTradingBookId='Book1').toxml()
            self.receiverB.pd = PrivateData(swTradingBookId='Book1').toxml()
            
            def override(swbml):             
                swbml = overrideSWBML(swbml,'false','false','false','false')
              #   print Print(swbml)
                return swbml            
      
            # Submit Brokered trade            
            try:
                deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, trade, submitOnly=True,override=override)
                 #print deal, trade
            except APIError, ex:
              #   print ex.return_code
                if ex.return_code == SWERR_NotEligibleForClearing:
                    print 'As exptected - Trade not eligible for clearing'
                    pass
                else:
                    print ex
                    print 'Check the return error message'
                
class Test__Broker_SEF_MtoNM_EligCheck_EligTrade(PyAPITestCase):

    users = {'broker':            'CLR001brokerAbr1_SEF',
             'receiverA':         'CLR001bankAdapi1_SEF',
             'receiverB':         'CLR001bankBdapi1_SEF'}

    #LCH used as CH in SWBML, AllowClearingBrokerClearingOnDealerToDealerTrade = TRUE          
    trades = ('{{M:\MarkitWire_QTP\TradeData\SWBML\Clearing\SEF\Broker_SEF_Anon_Auto_MtoNM_EligTrade.xml.swbml.xml}}',)

    def testBroker_SEF_Anon_Auto_MtoNM_EligTrade(self):
        """
        MWTestName = Broker_SEF_Anon_Auto_MtoNM_eligTrade 
        """

        print "\ntestBroker_SEF_Anon_Auto_MtoNM_eligTrade"
        for trade in self.trades:
            self.receiverA.defaultLE, self.receiverB.defaultLE = 'CLR001BKLEA3', 'CLR001BKLEB2'
            self.broker.defaultLE = 'CLR001BRLEA1'
            self.receiverA.namespace = generateNamespace(self.receiverA.defaultLE)
            self.receiverB.namespace = generateNamespace(self.receiverA.defaultLE)
            self.broker.namespace = generateNamespace(self.broker.defaultLE)
            self.receiverA.bic, self.receiverB.bic = self.receiverA.defaultLE, self.receiverB.defaultLE
            self.receiverA.pd = PrivateData(swTradingBookId='Book1').toxml()
            self.receiverB.pd = PrivateData(swTradingBookId='Book1').toxml()
            
            def override(swbml):             
                swbml = overrideSWBML(swbml,'true','true','true',self.broker.namespace)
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
            #print swmlSideA
            self.assertEqual(GetValue(swmlSideA, '//swTradeHeader/swAnonymousTrade'), 'true')
            self.assertEqual(GetValue(swmlSideA, '//fpml:party[@id="partyA"]/fpml:partyId'), 'CLR001BKLEA3')
            self.assertEqual(GetValue(swmlSideA, '//fpml:party[@id="partyA"]/fpml:partyName'), 'CLR001bklegalentityA3')
            self.assertEqual(GetValue(swmlSideA, '//fpml:party[@id="partyB"]/fpml:partyId'), 'LCHLGB22XXX')
            self.assertEqual(GetValue(swmlSideA, '//fpml:party[@id="partyB"]/fpml:partyName'), 'LCH.Clearnet Limited')
            self.assertEqual(GetValue(swmlSideA, '//fpml:party[@id="partyC"]/fpml:partyId'), 'NDLEXXXX')
            self.assertEqual(GetValue(swmlSideA, '//fpml:party[@id="partyC"]/fpml:partyName'), 'Non Disclosed Legal Entity')

            # Check contract state from SWML for Receiver B
            deal['receiverB'] = self.receiverB.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
            swmlSideB = self.receiverB.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['receiverB'])
            #print swml
            self.assertEqual(GetValue(swmlSideB, '//swml:swTradeStatus'), 'Clearing')
            # Check booking state from SWML for Receiver B
            self.assertEqual(GetValue(swmlSideB, '//swml:swPrivateBookingState'), 'Pending')
            # Check AutoSendForClearing from SWML for Receiver B
            self.assertEqual(GetValue(swmlSideB, '//swTradeHeader/swAutoSendForClearing'), 'true')
            print 'As expected SWML ReceiverB - Pending Clearing'
            #print swmlSideB
            self.assertEqual(GetValue(swmlSideB, '//swTradeHeader/swAnonymousTrade'), 'true')
            self.assertEqual(GetValue(swmlSideB, '//fpml:party[@id="partyA"]/fpml:partyId'), 'CLR001BKLED3')
            self.assertEqual(GetValue(swmlSideB, '//fpml:party[@id="partyA"]/fpml:partyName'), 'CLR001bklegalentityD3')
            self.assertEqual(GetValue(swmlSideB, '//fpml:party[@id="partyB"]/fpml:partyId'), 'CLR001BKLEB2')
            self.assertEqual(GetValue(swmlSideB, '//fpml:party[@id="partyB"]/fpml:partyName'), 'CLR001bklegalentityB2')
            self.assertEqual(GetValue(swmlSideB, '//fpml:party[@id="partyC"]/fpml:partyId'), 'NDLEXXXX')
            self.assertEqual(GetValue(swmlSideB, '//fpml:party[@id="partyC"]/fpml:partyName'), 'Non Disclosed Legal Entity')

    def testBroker_SEF_NoAnon_Auto_MtoNM_EligTrade(self):
        """
        MWTestName = Broker_SEF_NoAnon_Auto_MtoNM_eligTrade 
        """

        print "\ntestBroker_SEF_NoAnon_Auto_MtoNM_eligTrade"
        for trade in self.trades:
            self.receiverA.defaultLE, self.receiverB.defaultLE = 'CLR001BKLEA3', 'CLR001BKLEB2'
            self.broker.defaultLE = 'CLR001BRLEA1'
            self.receiverA.namespace = generateNamespace(self.receiverA.defaultLE)
            self.receiverB.namespace = generateNamespace(self.receiverA.defaultLE)
            self.broker.namespace = generateNamespace(self.broker.defaultLE)
            self.receiverA.bic, self.receiverB.bic = self.receiverA.defaultLE, self.receiverB.defaultLE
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
            #print swmlSideA
            self.assertEqual(GetValue(swmlSideA, '//fpml:party[@id="partyA"]/fpml:partyId'), 'CLR001BKLEA3')
            self.assertEqual(GetValue(swmlSideA, '//fpml:party[@id="partyA"]/fpml:partyName'), 'CLR001bklegalentityA3')
            self.assertEqual(GetValue(swmlSideA, '//fpml:party[@id="partyB"]/fpml:partyId'), 'LCHLGB22XXX')
            self.assertEqual(GetValue(swmlSideA, '//fpml:party[@id="partyB"]/fpml:partyName'), 'LCH.Clearnet Limited')
            self.assertEqual(GetValue(swmlSideA, '//fpml:party[@id="partyC"]/fpml:partyId'), 'CLR001BKLEB2')
            self.assertEqual(GetValue(swmlSideA, '//fpml:party[@id="partyC"]/fpml:partyName'), 'CLR001bklegalentityB2')

            # Check contract state from SWML for Receiver B
            deal['receiverB'] = self.receiverB.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
            swmlSideB = self.receiverB.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['receiverB'])
            #print swml
            self.assertEqual(GetValue(swmlSideB, '//swml:swTradeStatus'), 'Clearing')
            # Check booking state from SWML for Receiver B
            self.assertEqual(GetValue(swmlSideB, '//swml:swPrivateBookingState'), 'Pending')
            # Check AutoSendForClearing from SWML for Receiver B
            self.assertEqual(GetValue(swmlSideB, '//swTradeHeader/swAutoSendForClearing'), 'true')
            print 'As expected SWML ReceiverB - Pending Clearing'
            #print swmlSideB
            self.assertEqual(GetValue(swmlSideB, '//fpml:party[@id="partyA"]/fpml:partyId'), 'CLR001BKLED3')
            self.assertEqual(GetValue(swmlSideB, '//fpml:party[@id="partyA"]/fpml:partyName'), 'CLR001bklegalentityD3')
            self.assertEqual(GetValue(swmlSideB, '//fpml:party[@id="partyB"]/fpml:partyId'), 'CLR001BKLEB2')
            self.assertEqual(GetValue(swmlSideB, '//fpml:party[@id="partyB"]/fpml:partyName'), 'CLR001bklegalentityB2')
            self.assertEqual(GetValue(swmlSideB, '//fpml:party[@id="partyC"]/fpml:partyId'), 'CLR001BKLEA3')
            self.assertEqual(GetValue(swmlSideB, '//fpml:party[@id="partyC"]/fpml:partyName'), 'CLR001bklegalentityA3')

    def testBroker_SEF_NoAnon_NoAuto_MtoNM_EligTrade(self):
        """
        MWTestName = Broker_SEF_NoAnon_NoAuto_MtoNM_eligTrade 
        """

        print "\ntestBroker_SEF_NoAnon_NoAuto_MtoNM_eligTrade"
        for trade in self.trades:
            self.receiverA.defaultLE, self.receiverB.defaultLE = 'CLR001BKLEA3', 'CLR001BKLEB2'
            self.broker.defaultLE = 'CLR001BRLEA1'
            self.receiverA.namespace = generateNamespace(self.receiverA.defaultLE)
            self.receiverB.namespace = generateNamespace(self.receiverA.defaultLE)
            self.broker.namespace = generateNamespace(self.broker.defaultLE)
            self.receiverA.bic, self.receiverB.bic = self.receiverA.defaultLE, self.receiverB.defaultLE
            self.receiverA.pd = PrivateData(swTradingBookId='Book1').toxml()
            self.receiverB.pd = PrivateData(swTradingBookId='Book1').toxml()
            
            def override(swbml):             
                swbml = overrideSWBML(swbml,'true','false','false',self.broker.namespace)
                # print Print(swbml)
                return swbml            
      
            #Submit Brokered trade            
            deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, trade, submitOnly=True,override=override)
            if type(deal) is list:
                deal = deal[0]
            print deal, trade

            #ReceiverSideA Pick Up
            deal['receiverA'] = self.receiverA.DealPickup(deal['receiverA'], self.receiverA.pd)
            deal['receiverA'] = self.receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})['dvh']
            #ReceiverSideB Pick Up
            deal['receiverB'] = self.receiverB.DealPickup(deal['receiverB'], self.receiverB.pd)
            deal['receiverB'] = self.receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})['dvh']
            #Take the trade to Release
            deal['receiverA'] = self.receiverA.DealAcceptAffirm(deal['receiverA'], "<PrivateData/>")    
            deal['receiverB'] = self.receiverB.DealAcceptAffirm(deal['receiverB'], PrivateData(swTradingBookId='Book1').toxml())          
            deal['receiverB'] = self.receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr':'Done'})['dvh']
            deal['receiverB'] = self.receiverB.DealRelease(deal['receiverB'], "<PrivateData/>")
            deal['receiverA'] = self.receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr':'Done'})['dvh']
            deal['receiverA'] = self.receiverA.DealRelease(deal['receiverA'], "<PrivateData/>")
            print "Deal released"
            
            # Check contract state from SWML for Receiver A
            deal['receiverA'] = self.receiverA.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
            swmlSideA = self.receiverA.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['receiverA'])
            #print swml
            self.assertEqual(GetValue(swmlSideA, '//swml:swTradeStatus'), 'New')
            # Check booking state from SWML for Receiver A
            self.assertEqual(GetValue(swmlSideA, '//swml:swPrivateBookingState'), 'Released')
            '''
            # Check AutoSendForClearing from SWML for Receiver A
            self.assertEqual(GetValue(swmlSideA, '//swTradeHeader/swAutoSendForClearing'), 'true')
            print 'As expected SWML ReceiverA - Pending Clearing'
            '''
            # Check contract state from SWML for Receiver B
            deal['receiverB'] = self.receiverB.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
            swmlSideB = self.receiverB.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['receiverB'])
            #print swml
            self.assertEqual(GetValue(swmlSideB, '//swml:swTradeStatus'), 'New')
            # Check booking state from SWML for Receiver B
            self.assertEqual(GetValue(swmlSideB, '//swml:swPrivateBookingState'), 'Released')           

    def testBroker_NoSEF_NoAnon_NoAuto_MtoNM_EligTrade(self):
        """
        MWTestName = Broker_NoSEF_NoAnon_NoAuto_MtoNM_eligTrade 
        """

        print "\ntestBroker_NoSEF_NoAnon_NoAuto_MtoNM_eligTrade"
        for trade in self.trades:
            self.receiverA.defaultLE, self.receiverB.defaultLE = 'CLR001BKLEA3', 'CLR001BKLEB2'
            self.broker.defaultLE = 'CLR001BRLEA1'
            self.receiverA.namespace = generateNamespace(self.receiverA.defaultLE)
            self.receiverB.namespace = generateNamespace(self.receiverA.defaultLE)
            self.broker.namespace = generateNamespace(self.broker.defaultLE)
            self.receiverA.bic, self.receiverB.bic = self.receiverA.defaultLE, self.receiverB.defaultLE
            self.receiverA.pd = PrivateData(swTradingBookId='Book1').toxml()
            self.receiverB.pd = PrivateData(swTradingBookId='Book1').toxml()
            
            def override(swbml):             
                swbml = overrideSWBML(swbml,'false','false','false','false')
              #   print Print(swbml)
                return swbml

            #Submit Brokered trade  
            deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, trade, submitOnly=True,override=override)
            if type(deal) is list:
                deal = deal[0]
            print deal, trade

            #ReceiverSideA Pick Up
            deal['receiverA'] = self.receiverA.DealPickup(deal['receiverA'], self.receiverA.pd)
            deal['receiverA'] = self.receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})['dvh']
            #ReceiverSideB Pick Up
            deal['receiverB'] = self.receiverB.DealPickup(deal['receiverB'], self.receiverB.pd)
            deal['receiverB'] = self.receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})['dvh']
            #Take the trade to Release
            deal['receiverA'] = self.receiverA.DealAcceptAffirm(deal['receiverA'], "<PrivateData/>")    
            deal['receiverB'] = self.receiverB.DealAcceptAffirm(deal['receiverB'], PrivateData(swTradingBookId='Book1').toxml())          
            deal['receiverB'] = self.receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr':'Done'})['dvh']
            deal['receiverB'] = self.receiverB.DealRelease(deal['receiverB'], "<PrivateData/>")
            deal['receiverA'] = self.receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr':'Done'})['dvh']
            deal['receiverA'] = self.receiverA.DealRelease(deal['receiverA'], "<PrivateData/>")
            print "Deal released"
            
            # Check contract state from SWML for Receiver A
            deal['receiverA'] = self.receiverA.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
            swmlSideA = self.receiverA.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['receiverA'])
            #print swml
            self.assertEqual(GetValue(swmlSideA, '//swml:swTradeStatus'), 'New')
            # Check booking state from SWML for Receiver A
            self.assertEqual(GetValue(swmlSideA, '//swml:swPrivateBookingState'), 'Released')
            '''
            # Check AutoSendForClearing from SWML for Receiver A
            self.assertEqual(GetValue(swmlSideA, '//swTradeHeader/swAutoSendForClearing'), 'true')
            print 'As expected SWML ReceiverA - Pending Clearing'
            '''
            # Check contract state from SWML for Receiver B
            deal['receiverB'] = self.receiverB.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
            swmlSideB = self.receiverB.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['receiverB'])
            #print swml
            self.assertEqual(GetValue(swmlSideB, '//swml:swTradeStatus'), 'New')
            # Check booking state from SWML for Receiver B
            self.assertEqual(GetValue(swmlSideB, '//swml:swPrivateBookingState'), 'Released')           
           
if __name__ == "__main__":
    main_test()