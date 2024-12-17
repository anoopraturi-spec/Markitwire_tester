from pyapi.util import *
from pyapi.swxml import SetValue, GetValue, Parse, NodeDoesNotExist
from pyapi.deal import CompleteBrokeredDeal
from pyapi.mwxml.mwPrivateData import *
from lxml import objectify
from swig_pyapi import FpML_4_2, SWX_Clearing
from pyapi.mwxml.mwSinkUpdate import *
from test_common import disabled

class Test__Broker_MWDEV_40403_AutoP_AutoSend(PyAPITestCase):

    users = {'broker':            'CLR001brokerAbr1',
             'receiverA':         'CLR001bankAdapi1',
             'receiverB':         'CLR001bankBdapi1'}
         
    trades = ('{{M:\MarkitWire_QTP\TradeData\SWBML\Clearing\SEF\MWDEV_40403\CDSIndex_AutoP_AutoSend.xml.swbml.xml}}',)

    def testBroker_MWDEV_40403_AutoP_AutoSend(self):
        """
        MWTestName = MWDEV_40403_AutoP_AutoSend   
        """
        print "\ntestBroker_MWDEV_40403_AutoP_AutoSend"
        for trade in self.trades:
            self.receiverA.defaultLE, self.receiverB.defaultLE = 'CLR001BKLEA3', 'CLR001BKLEB3'
            self.receiverA.bic, self.receiverB.bic = self.receiverA.defaultLE, self.receiverB.defaultLE
            self.receiverA.pd = PrivateData(swTradingBookId='Book1').toxml()
            self.receiverB.pd = PrivateData(swTradingBookId='Book1').toxml()
            # Submit Brokered trade
            deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, trade, submitOnly=True)
            if type(deal) is list:
                deal = deal[0]
            print trade, '-->', deal['dealId']

            deal['receiverA'] = self.receiverA.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
            swmlSideA = self.receiverA.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['receiverA'])
            # print swmlSideA
            self.assertEqual(GetValue(swmlSideA, '//swml:swTradeStatus'), 'Clearing')
            # Check booking state from SWML
            self.assertEqual(GetValue(swmlSideA, '//swml:swPrivateBookingState'), 'Pending')
              #sinkXml = SinkUpdate(swPrivateData(swSendForClearing=True))
             # self.receiverA.DealUpdate(deal['receiverA'], sinkXml)

#This test will FAIL - jira ticket raised: https://msjira.markitserv.com/browse/MWDEV-40754
class Test__Broker_MWDEV_40403_AutoP_AutoSendFalse(PyAPITestCase):

    users = {'broker':            'CLR001brokerAbr1',
             'receiverA':         'CLR001bankAdapi1',
             'receiverB':         'CLR001bankBdapi1'}
         
    trades = ('{{M:\MarkitWire_QTP\TradeData\SWBML\Clearing\SEF\MWDEV_40403\CDSIndex_AutoP_AutoSendFalse.xml.swbml.xml}}',)

    @disabled('Test not run: Jira ticket raised: https://msjira.markitserv.com/browse/MWDEV-40754') 
    def testBroker_MWDEV_40403_AutoP_AutoSendFalse(self):
        """
        MWTestName = MWDEV_40403_AutoP_AutoSendFalse   
        """
        print "\ntestBroker_MWDEV_40403_AutoP_AutoSendFalse"
        for trade in self.trades:
            self.receiverA.defaultLE, self.receiverB.defaultLE = 'CLR001BKLEA3', 'CLR001BKLEB3'
            self.receiverA.bic, self.receiverB.bic = self.receiverA.defaultLE, self.receiverB.defaultLE
            self.receiverA.pd = PrivateData(swTradingBookId='Book1').toxml()
            self.receiverB.pd = PrivateData(swTradingBookId='Book1').toxml()
            # Submit Brokered trade
            deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, trade, submitOnly=True)
            if type(deal) is list:
                deal = deal[0]
            print trade, '-->', deal['dealId']

            deal['receiverA'] = self.receiverA.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
            swmlSideA = self.receiverA.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['receiverA'])
            # print swmlSideA
            self.assertEqual(GetValue(swmlSideA, '//swml:swTradeStatus'), 'New')
            # Check booking state from SWML
            self.assertEqual(GetValue(swmlSideA, '//swml:swPrivateBookingState'), 'Released')
            sinkXml = SinkUpdate(swPrivateData(swSendForClearing=True))
            self.receiverA.DealUpdate(deal['receiverA'], sinkXml)   
            
class Test__Broker_MWDEV_40403_AutoP_NoAutoSend(PyAPITestCase):

    users = {'broker':            'CLR001brokerAbr1',
             'receiverA':         'CLR001bankAdapi1',
             'receiverB':         'CLR001bankBdapi1'}
         
    trades = ('{{M:\MarkitWire_QTP\TradeData\SWBML\Clearing\SEF\MWDEV_40403\CDSIndex_AutoP_NoAutoSend.xml.swbml.xml}}',)

    def testBroker_MWDEV_40403_NoAutoP_NoAutoSend(self):
        """
        MWTestName = MWDEV_40403_AutoP_NoAutoSend   
        """
        print "\ntestBroker_MWDEV_40403_AutoP_NoAutoSend"
        for trade in self.trades:
            self.receiverA.defaultLE, self.receiverB.defaultLE = 'CLR001BKLEA3', 'CLR001BKLEB3'
            self.receiverA.bic, self.receiverB.bic = self.receiverA.defaultLE, self.receiverB.defaultLE
            self.receiverA.pd = PrivateData(swTradingBookId='Book1').toxml()
            self.receiverB.pd = PrivateData(swTradingBookId='Book1').toxml()
            # Submit Brokered trade
            deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, trade, submitOnly=True)
            if type(deal) is list:
                deal = deal[0]
            print trade, '-->', deal['dealId']

            deal['receiverA'] = self.receiverA.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
            swmlSideA = self.receiverA.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['receiverA'])
            # print swmlSideA
            self.assertEqual(GetValue(swmlSideA, '//swml:swTradeStatus'), 'Clearing')
            # Check booking state from SWML
            self.assertEqual(GetValue(swmlSideA, '//swml:swPrivateBookingState'), 'Pending')
                      
if __name__ == "__main__":
    main_test()