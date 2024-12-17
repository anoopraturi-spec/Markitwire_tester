from os import getenv
from pyapi.util import *
from pyapi.swxml import SetValue, GetValue, Parse, NodeDoesNotExist, Print, RemoveNode
from pyapi.deal import CompleteBrokeredDeal
from pyapi.mwxml.mwPrivateData import *
from swig_pyapi import *
from test_common import gen_curried_tests


class Test__BrokerSEF_Lockdown(PyAPITestCase):
    users = {'broker':            'CLR001brokerAbr1_SEF',
             'receiverA':         'CLR001bankAdapi1_SEF',
             'receiverB':         'CLR001bankBdapi1_SEF'}
          
    tradeD2D = ('{{M:\MarkitWire_QTP\TradeData\SWBML\Clearing\SEF\Broker_SEF_D2D_NoAuto_Lockdown.xml.swbml.xml}}','{{M:\MarkitWire_QTP\TradeData\SWBML\Clearing\SEF\Broker_SEF_D2D_NoAuto_LockdownWithAlloc.xml.swbml.xml}}',)
    tradeD2C = ('{{M:\MarkitWire_QTP\TradeData\SWBML\Clearing\SEF\Broker_SEF_D2C_NoAuto_Lockdown.xml.swbml.xml}}','{{M:\MarkitWire_QTP\TradeData\SWBML\Clearing\SEF\Broker_SEF_D2C_NoAuto_Lockdown_WithAlloc.xml.swbml.xml}}',)
    tradeUC = ('{{M:\MarkitWire_QTP\TradeData\SWBML\Clearing\SEF\Broker_SEF_UC_NoAuto_Lockdown.xml.swbml.xml}}','{{M:\MarkitWire_QTP\TradeData\SWBML\Clearing\SEF\Broker_SEF_UC_NoAuto_Lockdown_WithAlloc.xml.swbml.xml}}',)
    trades = tradeD2D + tradeUC
    
    @gen_curried_tests(trade=trades)
    def testBrokerSEFD2D_NoAuto_Lockdown(self, trade):
        """
        MWTestName = BrokerSEFD2D_NoAuto_Lockdown
        """
        print "\ntestBrokerSEFD2D_NoAuto_Lockdown"
        self.receiverA.defaultLE, self.receiverB.defaultLE = 'CLR001BKLEA2', 'CLR001BKLEB2'
        self.broker.defaultLE = 'CLR001BRLEA1'
        #self.receiverA.namespace = generateNamespace(self.receiverA.defaultLE)
        #self.receiverB.namespace = generateNamespace(self.receiverA.defaultLE)
        #self.broker.namespace = generateNamespace(self.broker.defaultLE)
        self.receiverA.bic, self.receiverB.bic = self.receiverA.defaultLE, self.receiverB.defaultLE
        self.receiverA.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiverB.pd = PrivateData(swTradingBookId='Book1').toxml()

        # Submit Brokered trade
        deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, trade, submitOnly=True)                
        if type(deal) is list:
            deal = deal[0]
        print deal, trade

        #ReceiverSideA Pick Up
        deal['receiverA'] = self.receiverA.DealPickup(deal['receiverA'], self.receiverA.pd)
        deal['receiverA'] = self.receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})['dvh']
        #ReceiverSideB Pick Up
        deal['receiverB'] = self.receiverB.DealPickup(deal['receiverB'], self.receiverB.pd)
        deal['receiverB'] = self.receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})['dvh']
        #ReceiverSideA Accepts
        deal['receiverA'] = self.receiverA.DealAccept(deal['receiverA'], self.receiverA.pd)
        deal['receiverA'] = self.receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr': 'Accepted'})['dvh']
        #ReceiverSideB Accepts
        deal['receiverB'] = self.receiverB.DealAccept(deal['receiverB'], self.receiverA.pd)
        deal['receiverB'] = self.receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr': 'Accepted'})['dvh']
        #modify the Private data to have the Clearing Brokers and updated Execution Venue
        self.receiverA.pd = PrivateData(swTradingBookId='Book1',swClearingBrokerId='CLR001BKLEC5',swExecutionVenueType='OffFacility').toxml()
        self.receiverB.pd = PrivateData(swTradingBookId='Book1',swClearingBrokerId='CLR001BKLED5',swExecutionVenueType='OffFacility').toxml()
        #print self.receiverA.pd
        #print self.receiverB.pd
                    
        #Try to Affirm with Clearing broker as private data
        deal['receiverA'] = self.receiverA.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
        try:
            deal['receiverA'] = self.receiverA.DealAffirm(deal['receiverA'], '', self.receiverA.pd,'')  
        except APIError, ex:
            #print ex.return_code
            if ex.return_code == SWERR_InvalidDeal:
                print 'As Expected we are not able to change the Clearing Brokers and Execution Venue'
            else:
                print ex
                print 'Please check the error message'
        # now affirm without Clearing brokers as private data
        deal['receiverA'] = self.receiverA.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
        deal['receiverA'] = self.receiverA.DealAffirm(deal['receiverA'], '',"<PrivateData/>",'')
        deal['receiverA'] = self.receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr': 'Affirm'})['dvh']
        deal['receiverB'] = self.receiverB.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
        deal['receiverB'] = self.receiverB.DealAffirm(deal['receiverB'],'', "<PrivateData/>",'')
        deal['receiverB'] = self.receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr': 'Done'})['dvh']
        print 'Affirm Done from both sides'
        #Release the trade from both Parties
        deal['receiverA'] = self.receiverA.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
        deal['receiverA'] = self.receiverA.DealRelease(deal['receiverA'], "<PrivateData/>")
        deal['receiverA'] = self.receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr':'Released'})['dvh']
        deal['receiverB'] = self.receiverB.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
        deal['receiverB'] = self.receiverB.DealRelease(deal['receiverB'], "<PrivateData/>")
        deal['receiverB'] = self.receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr':'Released'})['dvh']
        print 'Deal Released by both parties'


    
    @gen_curried_tests(trade=tradeD2C)
    def testBrokerSEFD2C_NoAuto_Lockdown(self, trade):
        """
        MWTestName = BrokerSEFD2C_NoAuto_Lockdown
        """
        print "\ntestBrokerSEFD2C_NoAuto_Lockdown"
        self.receiverA.defaultLE, self.receiverB.defaultLE = 'CLR001BKLEA3', 'CLR001BKLEB2'
        self.broker.defaultLE = 'CLR001BRLEA1'
        #self.receiverA.namespace = generateNamespace(self.receiverA.defaultLE)
        #self.receiverB.namespace = generateNamespace(self.receiverA.defaultLE)
        #self.broker.namespace = generateNamespace(self.broker.defaultLE)
        self.receiverA.bic, self.receiverB.bic = self.receiverA.defaultLE, self.receiverB.defaultLE
        self.receiverA.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiverB.pd = PrivateData(swTradingBookId='Book1').toxml()

        # Submit Brokered trade
        deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, trade, submitOnly=True)                
        if type(deal) is list:
            deal = deal[0]
        print deal, trade

        #ReceiverSideA Pick Up
        deal['receiverA'] = self.receiverA.DealPickup(deal['receiverA'], self.receiverA.pd)
        deal['receiverA'] = self.receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})['dvh']
        #ReceiverSideB Pick Up
        deal['receiverB'] = self.receiverB.DealPickup(deal['receiverB'], self.receiverB.pd)
        deal['receiverB'] = self.receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr': 'PickedUp'})['dvh']
        #ReceiverSideA Accepts
        deal['receiverA'] = self.receiverA.DealAccept(deal['receiverA'], self.receiverA.pd)
        deal['receiverA'] = self.receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr': 'Accepted'})['dvh']
        #ReceiverSideB Accepts
        deal['receiverB'] = self.receiverB.DealAccept(deal['receiverB'], self.receiverA.pd)
        deal['receiverB'] = self.receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr': 'Accepted'})['dvh']
        #modify the Private data to have the Clearing Brokers and updated Execution Venue
        #self.receiverA.pd = PrivateData(swTradingBookId='Book1',swClearingBrokerId='CLR001BKLEC5',swExecutionVenueType='OffFacility').toxml()
        self.receiverB.pd = PrivateData(swTradingBookId='Book1',swClearingBrokerId='CLR001BKLED5',swPrivateFundId='CLR001BKLEB2',swExecutionVenueType='OffFacility').toxml()
        #print self.receiverA.pd
        #print self.receiverB.pd
                    
        #Try to Affirm with Clearing broker, fund and the Execution venue as private data
        deal['receiverB'] = self.receiverB.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
        try:
            deal['receiverB'] = self.receiverB.DealAffirm(deal['receiverB'], '', self.receiverB.pd,'')  
        except APIError, ex:
            #print ex.return_code
            if ex.return_code == SWERR_InvalidDeal:
                print 'As Expected we are not able to change the Clearing Brokers and Execution Venue'
            else:
                print ex
                print 'Please check the error message'
        # now affirm without Clearing brokers as private data
        deal['receiverA'] = self.receiverA.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
        deal['receiverA'] = self.receiverA.DealAffirm(deal['receiverA'], '',"<PrivateData/>",'')
        deal['receiverA'] = self.receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr': 'Affirm'})['dvh']
        deal['receiverB'] = self.receiverB.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
        deal['receiverB'] = self.receiverB.DealAffirm(deal['receiverB'],'', "<PrivateData/>",'')
        deal['receiverB'] = self.receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr': 'Done'})['dvh']
        print 'Affirm Done from both sides'
        #Release the trade from both Parties
        deal['receiverA'] = self.receiverA.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
        deal['receiverA'] = self.receiverA.DealRelease(deal['receiverA'], "<PrivateData/>")
        deal['receiverA'] = self.receiverA.waitFor({'dealId':deal['dealId'], 'newStateStr':'Released'})['dvh']
        deal['receiverB'] = self.receiverB.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
        deal['receiverB'] = self.receiverB.DealRelease(deal['receiverB'], "<PrivateData/>")
        deal['receiverB'] = self.receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr':'Released'})['dvh']
        print 'Deal Released by both parties'
        

if __name__ == "__main__":
  main_test()


            
        