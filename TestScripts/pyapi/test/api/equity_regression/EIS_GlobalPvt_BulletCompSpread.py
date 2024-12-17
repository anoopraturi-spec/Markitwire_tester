# TSF-4645 EIS Global Bullet Compounding Spread

from pyapi.util import *
from pyapi.swxml import GeneratePositionChangeXML, PrivateData, Print, GetValue, SetValue, Parse
from pyapi.deal import CompleteDirectDeal
from pyapi.swxml import *

class EquityRegression_ForwardStarting_DealSubmit(PyAPITestCase):
    equity_swdml = ('{{N:\\Perforce\\testing\\MarkitWire_QTP\\TradeData\\SWDML\\EquityShareSwap\\4.9\\Regression\\ESS_Global_Pvt.xml}}',)
    users = {'sender':         'TST066bankAdapi5',
             'receiver':       'TST066bankBdapi5'}
        
    def testEquityRegression_BulletCompSpread_DealSubmit(self):
        """ESS Global Private with Bullet compounding spread
       
        """
    
        print '\ntestEquityRegression_DealSubmit:'
        for trade in self.equity_swdml:
            self.sender.defaultLE, self.receiver.defaultLE = 'TST066BKLEA1', 'TST066BKLEB1'
            self.sender.pd = PrivateData(swTradingBookId='Book1').toxml()
            self.receiver.pd = PrivateData(swTradingBookId='Book1').toxml()
                      
            deal = CompleteDirectDeal(self.sender, self.receiver, trade)
            if type(deal) is list :
                deal = deal[0]
                   
            print '--',trade,'->','dealId:',deal['dealId']

            swml = self.sender.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])        
            self.assertEqual(GetValue(swml, '//swml:swStructuredTradeDetails/swml:swExtendedTradeDetails/swml:swEquitySwapDetails/swml:swBulletCompoundingSpread'), '0.00453')
                       
            print '--',trade,'->','dealId:',deal['dealId']
   
if __name__ == "__main__":
    main_test()
