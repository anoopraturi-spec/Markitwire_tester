__author__ = 'Stephen.Swannell'

import glob
from pyapi.util import *
from pyapi.swxml import SetValue, EvalXPath, GetValue, Parse, Print
from pyapi.deal import CompleteDirectDeal, CompleteBilateralClearingDeal
from pyapi.mwxml.mwPrivateData import *
from pyapi.mwxml.mwSinkUpdate import *
from pyapi.mwxml.mwSCML import *
from lxml import objectify

directory = ['X:\_AutomatedTesting\Clearing\Clearing Rules\LCH',]
extension = '.xml.swdml.xml'

def buildTradeList(dir, extension):
    """ Build list of all trades in a dir """
    trades = []
    trades.extend(glob.glob(os.path.join(dir, '*' + extension)))
    return trades

class clearingPrincipleModel(PyAPITestCase):
    users = {'sender':           'PC036bankAt12',
             'receiver':         'PC036bankBt12',
             'clearer':          'lch_mktest',}

    def test_ClearingPrincipleModel(self):
        """
        """
        print '\ntest_ClearingPrincipleModel'
        self.sender.defaultLE = 'PC036BKLEA1'
        self.receiver.defaultLE = 'PC036BKLEB1'
        self.clearer.defaultLE = 'LCHLGB22XXX'
        self.sender.pd = PrivateData(swPrivateTradeId='CPM1', swTradingBookId='Book1').toxml()
        self.receiver.pd = PrivateData(swPrivateTradeId='CPM1', swTradingBookId='Book1').toxml()
        for dir in directory:
            for trade in buildTradeList(dir, extension):
                try:
                    swdml = self.readSrcFile(trade)
                    deal = CompleteDirectDeal(self.sender, self.receiver, swdml)[0]
                    print trade + '--->' + str(deal['dealId'])

                    chXml = SCML(Accept(ClearingServicePartyATradeReference='%s_2_2' % deal['dealId'],
                                        ClearingServicePartyBTradeReference='%s_2_2' % deal['dealId'],
                                        AcceptText='Accepted'),
                                 MatchingService='SWIRE',
                                 MatchingServiceTradeReference='%s-2' % deal['dealId'])
                     # Each dealer side sends for clearing
                    sinkXml = SinkUpdate(swPrivateData(swSendForClearing=True, swClearingHouseId=self.clearer.defaultLE))
                    #chXml = SCML(Accept(LchMatchedTradeReference=dealId), MatchingServiceTradeReference=dealId)
                    deal = CompleteBilateralClearingDeal(self.sender, self.receiver, self.clearer, deal, sinkXml, chXml)
                except Exception, e:
                    print trade + '---> ERROR'
                    print e

if __name__ == "__main__":
    main_test()
