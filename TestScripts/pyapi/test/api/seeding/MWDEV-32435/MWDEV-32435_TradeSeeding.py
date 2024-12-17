# Trade Seeding script

import __builtin__
from pyapi.util import *
from pyapi.deal import CompleteBrokeredDeal
from pyapi.mwxml.mwPrivateData import *

def outputToFile(fileName, output):
    with open(fileName, 'a') as f:
        f.write(str(output) + '\n')

class MWDEV_32435_TradeSeeding(PyAPITestCase):
    """ These tests correspond to ALM tests root\QTPTests\00 RegressionTestsByStream\Rates\BAPI\BAPI_Rates
    """
    users = {'broker':           'SWDWS015brokerAbr1',
             'receiverA':        'SWDWS015bankAdapi1',
             'receiverB':        'SWDWS015bankBdapi1'}

    swbml = ('{{M:\MarkitWire_QTP\TradeData\SWBML\IRS\4.2\Valid\IRS_USD_TRADINGBOOK_SWBML_42.xml.swbml.xml}}',)
    trade_count = 2000

    def testSubmitBrokerAPI(self):
        """

        """
        basePath = 'X:\_AutomatedTesting\TradeSeeding\MWDEV-32435'
        logFile = os.path.join(basePath, 'trades.log')

        outputToFile(logFile, "\ntestSubmitBrokerAPI\n")
        self.receiverA.defaultLE, self.receiverB.defaultLE = 'DWS015BKLEA1', 'DWS015BKLEB1'
        self.receiverA.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiverB.pd = PrivateData(swTradingBookId='Book1').toxml()
        for trade in self.swbml:
            for submit in [True]:
                for c in xrange(1397, self.trade_count):
                    print c
                    deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, trade, submitOnly=submit)[0]
                    info = [str(c), str(deal['dealId']), str(deal['brokerId']), 'Released' if submit else 'Submitted']
                    outputToFile(logFile, ','.join(info))

if __name__ == "__main__":
    main_test()
