# TSF-3626 and TSF-3627 Forward starting Regression tests for Equities

from pyapi.util import *
from pyapi.swxml import GeneratePositionChangeXML, PrivateData, Print, GetValue, SetValue, Parse
from pyapi.deal import CompleteDirectDeal, CompleteAmendment
from pyapi.mwxml.mwSinkUpdate import *
from datetime import *
from pyapi.swxml import *
from time import strftime, gmtime

class EquityRegression_ForwardStarting_DealSubmit(PyAPITestCase):
    equity_swdml = ('{{M:\MarkitWire_QTP\TradeData\SWDML\EquityShareSwap\4.9\Regression\ESS_ForwardStarting_Eur2009.xml.swdml.xml}}',)
    equity_swdml2 = ('{{M:\MarkitWire_QTP\TradeData\SWDML\EquityIndexSwap\4.9\EIS_ForwardStarting_GlobalPvt.xml.swdml.xml}}',)
        
    users = {'sender':         'TST066bankAdapi1',
             'receiver':       'TST066bankBdapi1'}
    strikedate  =   strftime("%Y-%m-%d",gmtime())
#date.today())
    def _updateStrikeDate(self, swdml):
        swdml = Parse(swdml)
        xpathstrikedate = '//fpml:equitySwapTransactionSupplement/fpml:returnLeg/fpml:strikeDate/fpml:adjustableDate/fpml:unadjustedDate'
        for node in EvalXPath(swdml,xpathstrikedate):
            node.text = unicode(self.strikedate)
            print node.text
        return swdml
    def testEquityRegression_ForwardStarting_DealSubmit(self):
        """
        MWTestName = Forward_Starting_Swaps
       
        """
        print '\ntestEquityRegression_DealSubmit:'
        for trade in self.equity_swdml:
            self.sender.defaultLE, self.receiver.defaultLE = 'TST066BKLEA1', 'TST066BKLEB1'
            self.sender.pd = PrivateData(swTradingBookId='Book1').toxml()
            self.receiver.pd = PrivateData(swTradingBookId='Book1').toxml()
            #xml = SetValue(xml, '//swml:swbHeader/swml:swbBrokerTradeId', brokerId)
            
            deal = CompleteDirectDeal(self.sender, self.receiver, trade, override=lambda swdml: self._updateStrikeDate(swdml))
            if type(deal) is list :
                deal = deal[0]
                   
            print '--',trade,'->','dealId:',deal['dealId']

            swml = self.sender.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])        
            self.assertEqual(GetValue(swml, '//swml:equitySwapTransactionSupplement/swml:returnLeg/swml:strikeDate/swml:adjustableDate/swml:unadjustedDate'), self.strikedate)
            self.assertEqual(GetValue(swml, '//swml:equitySwapTransactionSupplement/swml:returnLeg/swml:underlyer/swml:singleUnderlyer/swml:openUnits'), unicode(1000))
                        
            print '--',trade,'->','dealId:',deal['dealId']
    def testEquityRegression_ForwardStarting_Biamend(self):
        amend_swdml = '{{M:\MarkitWire_QTP\TradeData\SWDML\EquityIndexSwap\4.9\EIS_ForwardStarting_GlobalPvt_Amend.xml.swdml.xml}}'
        for trade in self.equity_swdml2:
            self.sender.defaultLE, self.receiver.defaultLE = 'TST066BKLEA1', 'TST066BKLEB1'
            self.sender.pd = PrivateData(swTradingBookId='Book1').toxml()
            self.receiver.pd = PrivateData(swTradingBookId='Book1').toxml()
            deal = CompleteDirectDeal(self.sender, self.receiver, trade)
            if type(deal) is list :
                deal = deal[0]
            print deal
            deal = CompleteAmendment(self.sender, self.receiver, deal['sender'], amend_swdml, override=lambda swdml: self._updateStrikeDate(swdml))
            swml = self.sender.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])        
            self.assertEqual(GetValue(swml, '//swml:equitySwapTransactionSupplement/swml:returnLeg/swml:strikeDate/swml:adjustableDate/swml:unadjustedDate'), self.strikedate)
            self.assertEqual(GetValue(swml, '//swml:equitySwapTransactionSupplement/swml:returnLeg/swml:underlyer/swml:singleUnderlyer/swml:openUnits'), unicode(1000))
            print '--',trade,'->','dealId:',deal['dealId']     
if __name__ == "__main__":
    main_test()
