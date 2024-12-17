""" A little script to readdress swdml files and submit them """

import glob
from pyapi.util import *
from pyapi.deal import CompleteDirectDeal
from pyapi.swxml import RemoveNode, ImportFragmentUnder, GetValue, SetValue, EvalXPath, NodeDoesNotExist
from pyapi.mwxml.mwXMLObject import XMLObject

directory = ['M:\MarkitWire_QTP\TradeData\SWDML\IRS\3.0\Seeding',
             'M:\MarkitWire_QTP\TradeData\SWDML\FRA\3.0\Seeding',
             'M:\MarkitWire_QTP\TradeData\SWDML\OIS\3.0\Seeding',
             'M:\MarkitWire_QTP\TradeData\SWDML\Swaption\3.0\Seeding',
             'M:\MarkitWire_QTP\TradeData\SWDML\BasisSwap\4.2\Seeding',
             'M:\MarkitWire_QTP\TradeData\SWDML\CapFloor\3.0\Seeding',
             'M:\MarkitWire_QTP\TradeData\SWDML\CrossCurrencyBasisSwap\4.2\Seeding',
             'M:\MarkitWire_QTP\TradeData\SWDML\CrossCurrencyIRS\4.2\Seeding',
             'M:\MarkitWire_QTP\TradeData\SWDML\ZCInflationSwap\4.2\Seeding',]

extension = '.xml.swdml.xml'

class swTradeHeader(XMLObject):
    root = 'swTradeHeader'

    elements = ['swManualConfirmationRequired',
                'swMasterAgreementType',
                'swContractualDefinitions',
                'swClearingNotRequired',
                'swStandardSettlementInstructions',
                'swAutoSendForClearing',
                'swClientClearing']
    
def buildTradeList(dir, extension):
    """ Build list of all trades in a dir """
    trades = []
    trades.extend(glob.glob(os.path.join(dir, '*' + extension)))
    return trades

autoSendForClearingProducts = ["Single Currency Interest Rate Swap", "FRA", "OIS", "Single Currency Basis Swap",]
         
def SetClearingOff(swdml):
    try:
        product = GetValue(swdml, '//fpml:swProductType')
        if product in autoSendForClearingProducts:
            swdml = SetValue(swdml, 'swAutoSendForClearing', 'false')
        else:
            swdml = RemoveNode(swdml, 'swAutoSendForClearing')
        return swdml
    except NodeDoesNotExist:
        return swdml

def SubmitDeal(testInst, directory, extension, sender, receiver):
    """ auto readdress and submit """
    # self.sender.verbose = True
    basePath = 'X:\EMIR_Seeding'
    successFile = os.path.join(basePath, 'success.log')
    failureFile = os.path.join(basePath, 'failure.log')
    for trade in buildTradeList(directory, extension):
        try:
            #self.sender.verbose = True
            #deal = CompleteDirectDeal(self.sender, self.receiver, '{{' + trade + '}}', override=self.SetClearing)[0]
            deal = CompleteDirectDeal(sender, receiver, '{{' + trade + '}}', override=SetClearingOff)[0]
            with open(successFile, 'a') as f:
                print deal['dealId'], trade
                f.write(str(deal['dealId']) + ': ' + trade + '\n')
            
        except Exception, e:
            with open(failureFile, 'a') as f:
                print 'FAIL', trade
                print e
                f.write('FAILED: ' + trade + '\n')
                f.write(str(e) + '\n')
            
    
class Test_TradeDataVerification(PyAPITestCase):
    users = { 'sender':    'SRTbankAdapi1',
              'receiver':  'SRTbankBdapi1'}    

    def testSubmitDeal(self):
        """ auto readdress and submit """
        self.sender.defaultLE = 'SRTBKLEA1'
        self.receiver.defaultLE = 'SRTBKLEB1'
        for dir in directory:
            SubmitDeal(self, dir, extension, self.sender, self.receiver)
        
if __name__ == '__main__':
    main_test()
