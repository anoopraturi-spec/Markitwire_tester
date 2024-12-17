# TSF-4959  synthetic EIS with Fully funded and fee in/out details are not allowed

from pyapi.util import *
from pyapi.deal import CompleteDirectDeal
from pyapi.swxml import *
from swig_pyapi import *
class EquityRegression_FullyFunded_InvalidDealSubmit(PyAPITestCase):
    equity_swdml = ('{{N:\\Perforce\\testing\\MarkitWire_QTP\\TradeData\\SWDML\\EquityIndexSwap\\4.9\\EIS_GlobalPvt_Invalid.xml}}',
                    '{{N:\\Perforce\\testing\\MarkitWire_QTP\\TradeData\\SWDML\\EquityIndexSwap\\4.9\\EIS_GlobalPvt_Invalid2.xml}}')
    users = {'sender':         'TST066bankAdapi5',
             'receiver':       'TST066bankBdapi5'}
        
    def testEquityRegression_FullyFunded_InvalidDealSubmit(self):
       
        
        print '\ntestEquityRegression_DealSubmit:'
        for trade in self.equity_swdml:
            self.sender.defaultLE, self.receiver.defaultLE = 'TST066BKLEA1', 'TST066BKLEB1'
            self.sender.pd = PrivateData(swTradingBookId='Book1').toxml()
            self.receiver.pd = PrivateData(swTradingBookId='Book1').toxml()
            try:          
                deal = CompleteDirectDeal(self.sender, self.receiver, trade)
              
                raise CustomError (1, 'Deal was expected to fail with SWERR_InvalidXML error but it passed.Please check!!')
            except APIError, ex:
            
                if ex.return_code == SWERR_InvalidXML:
                    s=str(ex)
                    #print s
                    if s.count("element 'swSpreadDetails' is not allowed for content model") ==1:
                        print 'As exptected - Invalid XML error returned'
                    else:
                        raise
           
class CustomError(Exception):
    def __init__(self,errno,msg):
        self.args = (errno,msg)
        self.errno=errno
        self.errmsg = msg
if __name__ == "__main__":
    main_test()