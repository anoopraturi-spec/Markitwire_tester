""" A little script to readdress swdml files and submit them """

from pyapi.util import *
from submitAllTradesInFolder import *

directory = 'M:\MarkitWire_QTP\TradeData\SWDML\Clearing\ClearingRules\Execution_Generated\SGX\Positive'
extension = '.xml'

    
class TestSendTradeForClearing_LCH(PyAPITestCase):
    users = { 'sender':    'SGX001bankAdapi1',
              'receiver':  'SGX001bankBdapi1'}    

    def testSubmitDeal(self):
        """ auto readdress and submit """
        # self.sender.verbose = True
        self.sender.defaultLE = 'SGX001BKLEA3'
        self.receiver.defaultLE = 'SGX001BKLEB3'
        self.receiver.bic, self.receiver.bic = self.receiver.defaultLE, self.receiver.defaultLE
        SubmitDeal(self, directory, extension, self.sender, self.receiver)
                    
if __name__ == '__main__':
    main_test()
