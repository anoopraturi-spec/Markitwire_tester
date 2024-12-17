""" A little script to readdress swdml files and submit them """

from pyapi.util import *
from pyapi.swxml import RemoveNode, Print
from submitAllTradesInFolder import *

directory = 'M:\MarkitWire_QTP\TradeData\SWDML\Clearing\ClearingRules\Execution_Generated\EUX\Positive'
extension = '.xml'

    
class TestSendTradeForClearing_LCH(PyAPITestCase):
    users = { 'sender':    'EUX001bankAdapi1',
              'receiver':  'EUX001bankBdapi1'}    

    def override(self, swdml):
            swdml = RemoveNode(swdml, '//swml:swTradeHeader/swml:swMandatoryClearing[1]')
            swdml = RemoveNode(swdml, '//swml:swTradeHeader/swml:swMandatoryClearing[1]')
            #print Print(swdml)
            return swdml
        
    def testSubmitDeal(self):
        """ auto readdress and submit """
        # self.sender.verbose = True
        self.sender.defaultLE = 'EUX001BKLEA3'
        self.receiver.defaultLE = 'EUX001BKLEB3'
        self.receiver.bic, self.receiver.bic = self.receiver.defaultLE, self.receiver.defaultLE
        SubmitDeal(self, directory, extension, self.sender, self.receiver, override=self.override)
                    
if __name__ == '__main__':
    main_test()
