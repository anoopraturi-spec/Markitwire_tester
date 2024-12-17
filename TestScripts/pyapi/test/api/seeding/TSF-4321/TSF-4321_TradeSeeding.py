# Trade Seeding script

import glob
from pyapi.util import *
from pyapi.mwxml.mwPrivateData import *
from pyapi.swxml import *
import os

def outputToFile(fileName, output):
    with open(fileName, 'a') as f:
        f.write(str(output) + '\n')

directory = ['X:\_AutomatedTesting\Clearing\ReAddress\Rates\FRA',]
             
extension = '.xml.swdml.xml'

def buildTradeList(dir, extension):
    """ Build list of all trades in a dir """
    trades = []
    trades.extend(glob.glob(os.path.join(dir, '*' + extension)))
    return trades

class TSF_4321_TradeSeeding(PyAPITestCase):
    """
    """
    def testReaddressSWDML(self):
        """

        """
        senderMock = MockSession('PC036BKA', 'PC036BKLEA1');
        senderMock.participantId = 'PC036bklegalentityA1'
        receiverMock = MockSession('PC036BKB', 'PC036BKLEB1');
        receiverMock.participantId = 'PC036bklegalentityB1'
        for dir in directory:
            for trade in buildTradeList(dir, extension):
                outFile = os.path.basename(trade)
                outDir = os.path.join(os.path.dirname(trade), 'New_Addressed')
                if not os.path.exists(outDir):
                    os.makedirs(outDir)
                outFile = os.path.join(outDir, outFile)
                print outFile
                try:
                    deal = self.readSrcFile(trade)
                    deal = ReaddressDirectDeal(deal, senderMock, receiverMock)
                    with open(outFile, 'w+') as f:
                        f.write(Print(deal))
                except Exception, e:
                    print e
                    

if __name__ == "__main__":
    main_test()
