
from pyapi.util import *
from datetime import date, timedelta
import calendar
from pyapi.swxml import (SetValue, EvalXPath, GetValue, Parse, SampleTradeInfo, GenerateNewBrokeredDealId, ImportFragmentUnder,
                         RemoveNode, SetNovationFee, Print)
from pyapi.deal import CompleteDirectDeal
from pyapi.mwxml.mwPrivateData import *
from pyapi.mwxml.mwSinkUpdate import *
from pyapi.mwxml.mwSinkQuery import *
from pyapi.mwxml.mwDealInfoQuery import *
from pyapi.mwxml.mwadditionalPayment import *

class Example_partyExist(PyAPITestCase):
    rates_swdml = ('{{M:\MarkitWire_QTP\TradeData\SWDML\FRA\3_0\FRA001_EUR_6m_Spot_Buy_SWDML30.xml.swdml.xml}}',)
    users = {'sender':         'SRTbankAdapi1',
             'receiver':       'SRTbankBdapi1'}

    def testExample_partyExist(self):
        for trade in self.rates_swdml:
            self.sender.defaultLE, self.receiver.defaultLE = 'SRTBKLEA1', 'SRTBKLEB1'
            self.sender.pd = PrivateData(swTradingBookId='Book1').toxml()
            self.receiver.pd = PrivateData(swTradingBookId='Book1').toxml()
            deal = CompleteDirectDeal(self.sender, self.receiver, trade)[0]
            swml = self.sender.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])

            partyLE = 'SRTBKLEA1'
            parties = EvalXPath(swml, '//fpml:trade/fpml:party/fpml:partyId')
            for party in parties:
                if party.text == partyLE:
                    print 'Found: ', party.text
                
            
            print '--',trade,'->','dealId:',deal['dealId']

if __name__ == "__main__":
    main_test()