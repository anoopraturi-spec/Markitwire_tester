""" A little script to readdress swdml files and submit them """

from pyapi.util import *
from submitAllTradesInFolder import *

directory = 'M:\MarkitWire_QTP\TradeData\SWDML\ClearingEligibilityRules\CMECE\Positive_D2D'
extension = '.xml'

    
class TestSendTradeForClearing_LCH(PyAPITestCase):
    users = { 'sender':    'CMECE1bankAdapi2',
              'receiver':  'CMECE1bankBdapi2'}    

    def testSubmitDeal(self):
        """ auto readdress and submit """
        # self.sender.verbose = True
        self.sender.defaultLE = 'CMECE1BKLEA3'
        self.receiver.defaultLE = 'CMECE1BKLEB3'
        self.receiver.bic, self.receiver.bic = self.receiver.defaultLE, self.receiver.defaultLE
        SubmitDeal(self, directory, extension, self.sender, self.receiver)
                    
if __name__ == '__main__':
    main_test()
