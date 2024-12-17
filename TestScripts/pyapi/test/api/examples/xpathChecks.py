# Some example XPath Checks

from pyapi.util import *
from pyapi.swxml import (SetValue, EvalXPath, GetValue, Parse, SampleTradeInfo, GenerateNewBrokeredDealId, ImportFragmentUnder,
                         RemoveNode, SetNovationFee, Print)
from pyapi.deal import CompleteBrokeredDeal
from pyapi.mwxml.mwPrivateData import *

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


class Examples_XPathChecks(PyAPITestCase):
    rates_swbml = ('{{M:\MarkitWire_QTP\TradeData\SWBML\SingleCurrencyInterestRateSwap\4.2\IRS_JPY_LIBOR_VANILLA_PAY_SWBML_42.xml.swbml.xml}}',)

    if os.environ.get('SW_CLIENTFACING', 'no') == 'no':
        # host is not client facing, probably a TnH env
        users = {'broker':         'MWTESTbrokerAbr1',
                 'receiverA':      'MWTESTbankBdapi1',
                 'receiverB':      'MWTESTbankCdapi1'}
    else:
        users = {'broker':         'MWTESTbrokerAbra1',
                 'receiverA':      'MWTESTbankBdapi1',
                 'receiverB':      'MWTESTbankCdapi1'}

    def testExamples_XPathChecks(self):
        """
        """
        for trade in self.rates_swbml:
            inf = SampleTradeInfo(PyAPITestCase.readSrcFile(trade[2:-2])).populate()

            self.receiverA.defaultLE, self.receiverB.defaultLE = 'MWTESTBKLEB1', 'MWTESTBKLEC1'
            self.broker.pd = PrivateData(swTradingBookId='Book1').toxml()
            self.receiverA.pd = PrivateData(swTradingBookId='Book1').toxml()
            self.receiverB.pd = PrivateData(swTradingBookId='Book1').toxml()
            deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, trade, submitOnly=True)[0]
            deal['sender'] = self.sender.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
            swml = self.sender.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
            self.assertEqual(GetValue(swml, '//swml:swPrivateData/swml:swSalesCredit'), salesCredit)

            print '--',trade,'->','brokerId:',deal['brokerId'],'dealId:',deal['dealId']

def SetClearing(swdml, ClientClearing='false'):
    hdr = swTradeHeader(swClearingHouse(partyId='SWTESTCHLE1'),
                        swManualConfirmationRequired='false',
                        swClearingNotRequired='false',
                        swStandardSettlementInstructions='true',
                        swAutoSendForClearing='true',
                        swClientClearing=ClientClearing)
    return ImportFragmentUnder(RemoveNode(swdml, 'swTradeHeader'), '//swml:swExtendedTradeDetails' , hdr.toxml(), namespace='swml')

if __name__ == "__main__":
    main_test()
