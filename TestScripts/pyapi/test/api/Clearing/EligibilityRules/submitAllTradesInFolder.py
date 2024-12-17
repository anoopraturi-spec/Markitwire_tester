""" A little script to readdress swdml files and submit them """

import glob
from pyapi.util import *
from pyapi.deal import CompleteDirectDeal
from pyapi.swxml import RemoveNode, ImportFragmentUnder, GetValue
from pyapi.mwxml.mwXMLObject import XMLObject

class swClearingHouse(XMLObject):
    elements = ['partyId', 'partyName']

class swMandatoryClearing(XMLObject):
    elements = ['swJurisdiction', 'swMandatoryClearingIndicator']

class swClearingBroker(XMLObject):
    elements = ['partyId', 'partyName']
    
class swTradeHeader(XMLObject):
    root = 'swTradeHeader'

    elements = ['swManualConfirmationRequired',
                'swClearingNotRequired',
                'swStandardSettlementInstructions',
                'swAutoSendForClearing',
                ('swMandatoryClearing', swMandatoryClearing()),
                'swClientClearing',
                ('swClearingHouse', swClearingHouse()),
                ('swClearingBroker', swClearingBroker())]

def buildTradeList(dir, extension):
    """ Build list of all trades in a dir """
    trades = []
    trades.extend(glob.glob(os.path.join(dir, '*' + extension)))
    return trades

def SetClearing(swdml, ch_partyId=None):
    hdr = swTradeHeader(swClearingHouse(partyId=ch_partyId),
                        swManualConfirmationRequired='false',
                        swClearingNotRequired='false',
                        swStandardSettlementInstructions='true',
                        swAutoSendForClearing='true',
                        swClientClearing='true')
    return ImportFragmentUnder(RemoveNode(swdml, 'swTradeHeader'), '//swml:swExtendedTradeDetails' , hdr.toxml(), namespace='swml')

def SubmitDeal(testInst, directory, extension, sender, receiver, **kwargs):
    """ auto readdress and submit """
    # self.sender.verbose = True
    for trade in buildTradeList(directory, extension):
        try:
            #self.sender.verbose = True
            #deal = CompleteDirectDeal(self.sender, self.receiver, '{{' + trade + '}}', override=self.SetClearing)[0]
            deal = CompleteDirectDeal(sender, receiver, '{{' + trade + '}}', **kwargs)[0]
            print deal['dealId'], trade
            # Check contract state from notification
            # self.sender.waitFor({'dealId': 1})
                     
            #PyAPITestCase.assertEqual(PyAPITestCase, 'Clearing', sender.waitFor({'dealId': deal['dealId'], 'newStateStr': 'SentForClearing'})['contractState'])
          #  testInst.assertEqual('Clearing', sender.waitFor({'dealId': deal['dealId'], 'newStateStr': 'SentForClearing'})['contractState'])
            # Check contract state from SWML
            deal['sender'] = sender.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
            swml = sender.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
            #print swml
            testInst.assertEqual(GetValue(swml, '//swml:swTradeStatus'), 'Clearing')
            # Check booking state from SWML
            testInst.assertEqual(GetValue(swml, '//swml:swPrivateBookingState'), 'Pending')
            # Check deal overrides from SWML
            print deal, trade
            testInst.assertEqual(GetValue(swml, '//swTradeHeader/swAutoSendForClearing'), 'true')            
        except Exception, e:
            print 'FAIL', trade
            print e
            
if __name__ == '__main__':
    main_test()
