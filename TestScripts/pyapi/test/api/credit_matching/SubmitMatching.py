'''
Credit Matching

For a given folder - process all files
 - need to readdress swdml
 - need to reverse direction
 - need to update notional to random number
 - verify submission
 - verify matching
 - verify publishing status
'''

from swig_pyapi import *
from pyapi.util import *
from pyapi.swxml import *
from pyapi.deal import CompleteDirectDeal,CompleteMatchDeal
import time
import glob

class TestCase(PyAPITestCase):
    users = {'sender'   : 'VPC038bankAMatching_SS',
             'receiver' : 'VPC038bankBMatching_SS'
            }

    def ReverseDealReceiverPayer(self, deal):
        return ReverseDeal(deal, (('receiverPartyReference', 'payerPartyReference'),))

    def ReverseDealBuyerSeller(self, deal):
        return ReverseDeal(deal, (('sellerPartyReference', 'buyerPartyReference'),))

    def ReverseCalcAgent(self, deal):
        return ReverseDeal(deal, (('calculationAgentPartyReference', None),))

    def _generateNotional(self):
        return str(int(time.strftime('%Y%j%H%M%S')) - 2010000000000) + '.' + str(int(time.time() * 100) % 100)

    def _updateNotional(self, swdml, notional):
        swdml = Parse(swdml)
        product = GetValue(swdml, 'swProductType')
        if product == 'CDS Index' or product == 'CDS Matrix':
            xpath = '//fpml:protectionTerms/fpml:calculationAmount/fpml:amount'
        else:
            raise ValueError('unhandled product type: %s' % product)
    
        for node in EvalXPath(swdml, xpath):
            node.text = unicode(notional)
        return swdml
    
    def _updateNotionalAndSwitchDir(self, swdml, notional):
        # Original SWDML
        #print Print(swdml)
        # Update Notional
        ret_swdml = self._updateNotional(swdml, notional)
        #print Print(ret_swdml)

        # Switch payer/receiver
        ret_swdml = self.ReverseDealReceiverPayer(ret_swdml)
        #print Print(ret_swdml)

        # Switch seller/buyer
        ret_swdml = self.ReverseDealBuyerSeller(ret_swdml)

        # Switch CalculationAgent
        ret_swdml = self.ReverseCalcAgent(ret_swdml)
    
        #print Print(ret_swdml)
        return ret_swdml

    def _buildTradeList(self, dir, extension):
        """ Build list of all trades in a dir """
        trades = []
        trades.extend(glob.glob(os.path.join(dir, '*' + extension)))
        return trades

    def testMatchAndPublished(self):
        '''
        This function will submit 2 trades and match them.
        Improvements
         - log to file?
         - publishing
        '''
        from __main__ import args

        # Check if values are empty
        self.assertNotEmpty(args.tradeDir)
        self.assertNotEmpty(args.tradeExt)

        for trade in self._buildTradeList(args.tradeDir, args.tradeExt):
            print '+++Processing trade data: %s' % trade
            try:
                fnameA = PyAPITestCase.srcFilePath(trade)
                notional = self._generateNotional()

                # Sender submits a matching deal, receiver submits its counterpart               
                deal_a = CompleteDirectDeal(self.sender, self.receiver, '{{'+fnameA+'}}', override=lambda swdml: self._updateNotional(swdml, notional))[0]
                deal_b = CompleteDirectDeal(self.receiver, self.sender, '{{'+fnameA+'}}', override=lambda swdml: self._updateNotionalAndSwitchDir(swdml, notional))[0]
            
                # Get the survivor
                #self.sender.verbose = True
                #self.receiver.verbose = True
                deal = CompleteMatchDeal(self.sender, self.receiver, deal_a, deal_b)[0]
                print '+++Surviving DealId: %s' % deal['dealId']
                self.sender.waitFor({'dealId': deal['dealId'], 'majorVer': 2, 'newState': SWDS_DealUpdated, 'newStateStr': 'SentForPublishing', 'contractState': 'Publishing'})
            
                #CompletePublishingDeal??
            except APIError, e:
                print '+++Error %s' % e

if __name__ == "__main__":
    import sys
    import argparse
    import os
    import os.path

    parser = argparse.ArgumentParser()

    parser.add_argument('--tradeDir', default='C:\\pycom\\sample_trades\\valid\\swdml\\4.9\\CDS_Index\\', help = 'Directory of trades to use. E.g. C:\\pycom\\sample_trades\\valid\\swdml\\4.9\\CDS_Index\\')
    parser.add_argument('--tradeExt', default='.xml.swdml.xml', help = 'Extension of trades to use. E.g. .xml.swdml.xml')
    parser.add_argument('--logFile', default='', help='full path of output log file')

    args = parser.parse_args()
    
    # Make dir for log output
    if args.logFile <> '':
        logDir = os.path.dirname(args.logFile)
        if not os.path.exists(logDir):
            os.makedirs(logDir)
            
        # Redirect stdout and stderr to file
        sys.stdout = open(args.logFile, 'w')
        sys.stderr = open(args.logFile, 'w')  

    main_test(argv=[sys.argv[0]])
    
