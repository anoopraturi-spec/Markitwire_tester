""" A little script to readdress swdml files and submit them """

from pyapi.util import *
from submitAllTradesInFolder import *

directory = 'M:\MarkitWire_QTP\TradeData\SWDML\ClearingEligibilityRules\CME\Positive'
extension = '.xml'

    
class TestSendTradeForClearing_LCH(PyAPITestCase):
    users = { 'sender':    'CME001bankAt11',
              'receiver':  'CME001bankBt11'}    

    def testSubmitDeal(self):
        """ auto readdress and submit """
        # self.sender.verbose = True
        self.sender.defaultLE = 'CME001BKLEA3'
        self.receiver.defaultLE = 'CME001BKLEB3'
        self.receiver.bic, self.receiver.bic = self.receiver.defaultLE, self.receiver.defaultLE
        SubmitDeal(self, directory, extension, self.sender, self.receiver)
                    
if __name__ == '__main__':
    main_test()
