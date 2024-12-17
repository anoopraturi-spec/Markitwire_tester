from os import getenv
from pyapi.util import *
from pyapi.swxml import SetValue, GetValue, Parse, NodeDoesNotExist, Print, RemoveNode
from pyapi.deal import CompleteDirectDeal
from pyapi.mwxml.mwPrivateData import *
from swig_pyapi import *
from test_common import gen_curried_tests


class Test__DirectD2CSEF_C2C(PyAPITestCase):
    users = {'sender':         'CLR001enduserAeut1',
             'receiver':         'CLR001enduserBeut1'}
          
    
    tradeD2C = ('{{M:\MarkitWire_QTP\TradeData\SWDML\Clearing\C2C\D2C_SWDML_SEF.xml.swdml.xml}}',)
    tradeD2D = ('{{M:\MarkitWire_QTP\TradeData\SWDML\Clearing\C2C\D2D_SWDML_SEF.xml.swdml.xml}}',)
        

    @gen_curried_tests(trade=tradeD2C)
    def testDirectD2CSEF_Auto_C2C(self, trade):
        """
        MWTestName = testDirectD2CSEF_Auto_C2C
        """
        print "\ntestDirectD2CSEF_Auto_C2C"
        self.sender.defaultLE, self.receiver.defaultLE = 'CLR001EULEA3', 'CLR001EULEB2'
        self.sender.bic, self.receiver.bic = self.sender.defaultLE, self.receiver.defaultLE
        self.sender.pd = PrivateData(swTradingBookId='Book1',swExecutionVenueType='SEF',swPrivateFundId='CLR001EULEA3').toxml()
        self.receiver.pd = PrivateData(swTradingBookId='Book1',swClearingBrokerId='CLR001BKLED3',swExecutionVenueType='SEF',swPrivateFundId='CLR001EULEB3').toxml()
        #self.receiver.pd = PrivateData(swTradingBookId='Book1').toxml()
        # Submit the D2C trade
        deal = CompleteDirectDeal(self.sender, self.receiver, trade)              
        if type(deal) is list:
            deal = deal[0]
        print deal, trade
        
        self.assertEqual('Clearing', self.sender.waitFor({'dealId': deal['dealId'], 'newStateStr': 'SentForClearing'})['contractState'])
        
        # Check contract state from SWML for Sender
        deal['sender'] = self.sender.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
        swmlSender = self.sender.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
        #print swml
        self.assertEqual(GetValue(swmlSender, '//swml:swTradeStatus'), 'Clearing')
        # Check booking state from SWML for Receiver A
        self.assertEqual(GetValue(swmlSender, '//swml:swPrivateBookingState'), 'Pending')
        
        print "As Expected the trade goes to Pending Clearing State for Sender"
        
        # Check contract state from SWML for Receiver 
        deal['receiver'] = self.receiver.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
        swmlReceiver = self.receiver.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['receiver'])
        #print swml
        self.assertEqual(GetValue(swmlReceiver, '//swml:swTradeStatus'), 'Clearing')
        # Check booking state from SWML for Receiver B
        self.assertEqual(GetValue(swmlReceiver, '//swml:swPrivateBookingState'), 'Pending')
        
        print "As Expected the trade goes to Pending Clearing State for Receiver "


    @gen_curried_tests(trade=tradeD2C)
    def testDirectD2C_Auto_C2C_nonSEF(self, trade):
        """
        MWTestName = testDirectD2C_Auto_C2C_nonSEF
        """
        print "\ntestDirectD2C_Auto_C2C_nonSEF"
        self.sender.defaultLE, self.receiver.defaultLE = 'CLR001EULEA3', 'CLR001EULEB2'
        self.sender.bic, self.receiver.bic = self.sender.defaultLE, self.receiver.defaultLE
        self.sender.pd = PrivateData(swTradingBookId='Book1',swExecutionVenueType='OffFacility',swPrivateFundId='CLR001EULEA3').toxml()
        self.receiver.pd = PrivateData(swTradingBookId='Book1',swClearingBrokerId='CLR001BKLED3',swExecutionVenueType='OffFacility',swPrivateFundId='CLR001EULEB3').toxml()
        #self.receiver.pd = PrivateData(swTradingBookId='Book1').toxml()
        # Submit the D2C trade
        deal = CompleteDirectDeal(self.sender, self.receiver, trade)              
        if type(deal) is list:
            deal = deal[0]
        print deal, trade
        
        self.assertEqual('Clearing', self.sender.waitFor({'dealId': deal['dealId'], 'newStateStr': 'SentForClearing'})['contractState'])
        
        # Check contract state from SWML for Sender
        deal['sender'] = self.sender.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
        swmlSender = self.sender.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
        #print swml
        self.assertEqual(GetValue(swmlSender, '//swml:swTradeStatus'), 'Clearing')
        # Check booking state from SWML for Receiver A
        self.assertEqual(GetValue(swmlSender, '//swml:swPrivateBookingState'), 'Pending')
        
        print "As Expected the trade goes to Pending Clearing State for Sender"
        
        # Check contract state from SWML for Receiver 
        deal['receiver'] = self.receiver.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
        swmlReceiver = self.receiver.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['receiver'])
        #print swml
        self.assertEqual(GetValue(swmlReceiver, '//swml:swTradeStatus'), 'Clearing')
        # Check booking state from SWML for Receiver B
        self.assertEqual(GetValue(swmlReceiver, '//swml:swPrivateBookingState'), 'Pending')
        
        print "As Expected the trade goes to Pending Clearing State for Receiver "


    @gen_curried_tests(trade=tradeD2D)
    def testDirectD2DSEF_Auto_C2C_Negative(self, trade):
        """
        MWTestName = testDirectD2DSEF_Auto_C2C_Negative
        """
        print "\ntestDirectD2DSEF_Auto_C2C_Negative"
        self.sender.defaultLE, self.receiver.defaultLE = 'CLR001EULEA3', 'CLR001EULEB3'
        self.sender.bic, self.receiver.bic = self.sender.defaultLE, self.receiver.defaultLE
        self.sender.pd = PrivateData(swTradingBookId='Book1',swExecutionVenueType='SEF').toxml()
        self.receiver.pd = PrivateData(swTradingBookId='Book1',swExecutionVenueType='SEF').toxml()
        
        # Try to Submit the D2D SEF trade
        try:
            deal = CompleteDirectDeal(self.sender, self.receiver, trade)
        except APIError, ex:
            if ex.return_code == SWERR_InvalidDeal:
                print "As expected we are unable to submit Direct D2D SEF trades "
            else:
                print ex
                print "Please check the error"

    @gen_curried_tests(trade=tradeD2D)
    def testDirectD2D_Auto_C2C_Negative_NonSEF(self, trade):
        """
        MWTestName = testDirectD2D_Auto_C2C_Negative_NonSEF
        """
        print "\ntestDirectD2D_Auto_C2C_Negative_NonSEF"
        self.sender.defaultLE, self.receiver.defaultLE = 'CLR001EULEA3', 'CLR001EULEB3'
        self.sender.bic, self.receiver.bic = self.sender.defaultLE, self.receiver.defaultLE
        self.sender.pd = PrivateData(swTradingBookId='Book1',swExecutionVenueType='OffFacility').toxml()
        self.receiver.pd = PrivateData(swTradingBookId='Book1',swExecutionVenueType='OffFacility').toxml()
        
        # Try to Submit the D2D SEF trade
        try:
            deal = CompleteDirectDeal(self.sender, self.receiver, trade)
        except APIError, ex:
            if ex.return_code == SWERR_InvalidDeal:
                print "As expected we are unable to submit Direct D2D SEF trades "
            else:
                print ex
                print "Please check the error"
                    
                   
if __name__ == "__main__":
  main_test()
