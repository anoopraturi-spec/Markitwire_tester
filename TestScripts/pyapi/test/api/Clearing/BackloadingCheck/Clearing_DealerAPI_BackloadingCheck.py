from pyapi.util import *
from pyapi.swxml import SetValue, GetValue, Parse, NodeDoesNotExist,Print,GetNode
from pyapi.deal import CompleteDirectDeal
from pyapi.mwxml.mwPrivateData import *
from swig_pyapi import FpML_4_2, SWX_Clearing
from lxml import objectify
from test_common import disabled

class Test__Clearing_DealerAPI_BackloadingCheck_True(PyAPITestCase):

    users = {'sender':         'CLR001bankAdapi1_backload',
             'receiver':         'CLR001bankBdapi1_backload',
             'ClearingHouseUser':    'lch_clear2'}

    #LCH used as CH in SWBML, AllowClearingBrokerClearingOnDealerToDealerTrade = TRUE          
    trades = ('{{M:\MarkitWire_QTP\TradeData\SWDML\Clearing\BackloadingCheck\True\IRS_True_Backloading.xml.swdml.xml}}',
             '{{M:\MarkitWire_QTP\TradeData\SWDML\Clearing\BackloadingCheck\True\BasisSwap_True_Backloading.xml.swdml.xml}}',
             '{{M:\MarkitWire_QTP\TradeData\SWDML\Clearing\BackloadingCheck\True\FRA_True_Backloading.xml.swdml.xml}}',
             '{{M:\MarkitWire_QTP\TradeData\SWDML\Clearing\BackloadingCheck\True\OIS_True_Backloading.xml.swdml.xml}}',)
     
    def testClearing_DealerAPI_BackloadingCheck_True(self):
        """
        MWTestName = Clearing_DealerAPI_BackloadingCheck_True
        """
        print "\ntestClearing_DealerAPI_BackloadingCheck_True"
        for trade in self.trades:
                  
            self.sender.defaultLE, self.receiver.defaultLE = 'CLR001BKLEA3', 'CLR001BKLEB3'
            self.sender.bic, self.receiver.bic = self.sender.defaultLE, self.receiver.defaultLE
            self.sender.pd = PrivateData(swTradingBookId='Book1').toxml()
            self.receiver.pd = PrivateData(swTradingBookId='Book1').toxml()

            #deal = CompleteDirectDeal(self.sender, self.receiver, '{{' + trade + '}}')[0]
            deal = CompleteDirectDeal(self.sender, self.receiver, trade)
            if type(deal) is list:
                deal = deal[0]
            print trade, '-->', deal['dealId']

            deal['sender'] = self.sender.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
            swmlSideA = self.sender.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
            # print swmlSideA
            self.assertEqual(GetValue(swmlSideA, '//swml:swTradeStatus'), 'Clearing')
            # Check booking state from SWML
            self.assertEqual(GetValue(swmlSideA, '//swml:swPrivateBookingState'), 'Pending')

            #Clearing House checks the ClearingXML for the backloading tag
            deal['ClearingHouseUser'] = self.ClearingHouseUser.waitFor({'dealId':deal['dealId'], 'newStateStr': 'SentForClearing'})['dvh']
            clearingXML = objectify.fromstring(self.ClearingHouseUser.DealGetXML(deal['ClearingHouseUser'], swig_pyapi.FpML_4_2, swig_pyapi.SWX_Clearing))
            # print(objectify.dump(clearingXML))
            self.assertEqual('backloading', clearingXML.swOriginatingEventDetails.swOriginatingEvent)
            #clearingXML = self.ClearingHouseUser.DealGetXML(deal['ClearingHouseUser'], FpML_4_2, SWX_Clearing)
            #self.assertEqual(GetValue(clearingXML, 'swOriginatingEventDetails/swOriginatingEvent'), 'CLR001bklegalentityB3')


class Test__Clearing_DealerAPI_BackloadingCheck_False(PyAPITestCase):

    users = {'sender':         'CLR001bankAdapi1_backload',
             'receiver':         'CLR001bankBdapi1_backload',
             'ClearingHouseUser':    'lch_clear2'}
    
    #LCH used as CH in SWBML, AllowClearingBrokerClearingOnDealerToDealerTrade = TRUE          
    trades = ('{{M:\MarkitWire_QTP\TradeData\SWDML\Clearing\BackloadingCheck\False\IRS_False_Backloading.xml.swdml.xml}}',
             '{{M:\MarkitWire_QTP\TradeData\SWDML\Clearing\BackloadingCheck\False\BasisSwap_False_Backloading.xml.swdml.xml}}',
             '{{M:\MarkitWire_QTP\TradeData\SWDML\Clearing\BackloadingCheck\False\FRA_False_Backloading.xml.swdml.xml}}',
             '{{M:\MarkitWire_QTP\TradeData\SWDML\Clearing\BackloadingCheck\False\OIS_False_Backloading.xml.swdml.xml}}',)
    @disabled('Musa to investigate') 
    def testClearing_DealerAPI_BackloadingCheck_False(self):
        """
        MWTestName = Clearing_DealerAPI_BackloadingCheck_False
        """
        print "\ntestClearing_DealerAPI_BackloadingCheck_False"
        for trade in self.trades:            
            self.sender.defaultLE, self.receiver.defaultLE = 'CLR001BKLEA3', 'CLR001BKLEB3'
            self.sender.bic, self.receiver.bic = self.sender.defaultLE, self.receiver.defaultLE
            self.sender.pd = PrivateData(swTradingBookId='Book1').toxml()
            self.receiver.pd = PrivateData(swTradingBookId='Book1').toxml()

            #deal = CompleteDirectDeal(self.sender, self.receiver, '{{' + trade + '}}')[0]
            deal = CompleteDirectDeal(self.sender, self.receiver, trade)
            if type(deal) is list:
                deal = deal[0]
            print trade, '-->', deal['dealId']

            deal['sender'] = self.sender.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
            swmlSideA = self.sender.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
            #print swmlSideA
            self.assertEqual(GetValue(swmlSideA, '//swml:swTradeStatus'), 'Clearing')
            # Check booking state from SWML
            self.assertEqual(GetValue(swmlSideA, '//swml:swPrivateBookingState'), 'Pending')

            #Clearing House checks the ClearingXML
            deal['ClearingHouseUser'] = self.ClearingHouseUser.waitFor({'dealId':deal['dealId'], 'newStateStr': 'SentForClearing'})['dvh']
            clearingXML = objectify.fromstring(self.ClearingHouseUser.DealGetXML(deal['ClearingHouseUser'], swig_pyapi.FpML_4_2, swig_pyapi.SWX_Clearing))
            # print(objectify.dump(clearingXML))
            self.assertEqual('backloading', clearingXML.swOriginatingEventDetails.swOriginatingEvent)
                       
            try:               
                value = ('backloading', clearingXML.swOriginatingEventDetails.swOriginatingEvent)
                print "Fail Clearing XML: swOriginatingEventDetails node for backloading should not exist"
            except AttributeError:
                print "As expected Clearing XML: swOriginatingEventDetails node for backloading does not exist"
                pass

class Test__Clearing_DealerAPI_BackloadingCheck_Blank(PyAPITestCase):

    users = {'sender':         'CLR001bankAdapi1_backload',
             'receiver':         'CLR001bankBdapi1_backload',
             'ClearingHouseUser':    'lch_clear2'}

    #LCH used as CH in SWBML, AllowClearingBrokerClearingOnDealerToDealerTrade = TRUE          
    trades = ('{{M:\MarkitWire_QTP\TradeData\SWDML\Clearing\BackloadingCheck\Blank\IRS_Blank_Backloading.xml.swdml.xml}}',
             '{{M:\MarkitWire_QTP\TradeData\SWDML\Clearing\BackloadingCheck\Blank\BasisSwap_Blank_Backloading.xml.swdml.xml}}',
             '{{M:\MarkitWire_QTP\TradeData\SWDML\Clearing\BackloadingCheck\Blank\FRA_Blank_Backloading.xml.swdml.xml}}',
             '{{M:\MarkitWire_QTP\TradeData\SWDML\Clearing\BackloadingCheck\Blank\OIS_Blank_Backloading.xml.swdml.xml}}',)
     
    def testClearing_DealerAPI_BackloadingCheck_Blank(self):
        """
        MWTestName = Clearing_DealerAPI_BackloadingCheck_Blank
        """
        print "\ntestClearing_DealerAPI_BackloadingCheck_Blank"
        for trade in self.trades:          
            self.sender.defaultLE, self.receiver.defaultLE = 'CLR001BKLEA3', 'CLR001BKLEB3'
            self.sender.bic, self.receiver.bic = self.sender.defaultLE, self.receiver.defaultLE
            self.sender.pd = PrivateData(swTradingBookId='Book1').toxml()
            self.receiver.pd = PrivateData(swTradingBookId='Book1').toxml()

            #deal = CompleteDirectDeal(self.sender, self.receiver, '{{' + trade + '}}')[0]
            deal = CompleteDirectDeal(self.sender, self.receiver, trade)
            if type(deal) is list:
                deal = deal[0]
            print trade, '-->', deal['dealId']

            deal['sender'] = self.sender.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
            swmlSideA = self.sender.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
            #print swmlSideA
            self.assertEqual(GetValue(swmlSideA, '//swml:swTradeStatus'), 'Clearing')
            # Check booking state from SWML
            self.assertEqual(GetValue(swmlSideA, '//swml:swPrivateBookingState'), 'Pending')

            #Clearing House checks the ClearingXML
            deal['ClearingHouseUser'] = self.ClearingHouseUser.waitFor({'dealId':deal['dealId'], 'newStateStr': 'SentForClearing'})['dvh']
            clearingXML = objectify.fromstring(self.ClearingHouseUser.DealGetXML(deal['ClearingHouseUser'], swig_pyapi.FpML_4_2, swig_pyapi.SWX_Clearing))
            #print(objectify.dump(clearingXML))

            try:               
                value = ('backloading', clearingXML.swOriginatingEventDetails.swOriginatingEvent)
                print "Fail Clearing XML: swOriginatingEventDetails node for backloading should not exist"
            except AttributeError:
                print "As expected Clearing XML: swOriginatingEventDetails node for backloading does not exist"
                pass


if __name__ == "__main__":
    main_test()
