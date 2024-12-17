# TSF-4093 AEJ 2009 Related exchange and Final price def election

from pyapi.util import *
from pyapi.swxml import GeneratePositionChangeXML, PrivateData, Print, GetValue, SetValue, Parse
from pyapi.deal import CompleteDirectDeal
from pyapi.swxml import *

class EquityRegression_ForwardStarting_DealSubmit(PyAPITestCase):
    equity_swdml = ('{{M:\MarkitWire_QTP\TradeData\SWDML\EquityIndexSwap\4.9\EIS_Eur2007_RelEx_FPV.xml}}',)
    users = {'sender':         'TST066bankAdapi5',
             'receiver':       'TST066bankBdapi5'}
        
    def testEquityRegression_ForwardStarting_DealSubmit(self):
        """EIS Eur 2007 Related exchange and Final price election
       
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
            self.assertEqual(GetValue(swml, '//swml:underlyer/swml:singleUnderlyer/swml:index/swml:relatedExchangeId'), 'None')
            self.assertEqual(GetValue(swml, '//swml:returnLeg/swml:rateOfReturn/swml:valuationPriceFinal/swml:determinationMethod'), 'AsSpecifiedInMasterConfirmation')
                        
            print '--',trade,'->','dealId:',deal['dealId']
   
if __name__ == "__main__":
    main_test()
